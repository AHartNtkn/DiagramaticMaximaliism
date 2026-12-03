#!/usr/bin/env python3
"""Compare independent enumerators, selections and structural witnesses."""

from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import random
import subprocess
import sys
import unittest

from partitions import (
    Model,
    Selection,
    analyze,
    command_cycles,
    common_partitions,
    cycle_surjections,
    forward_roots,
    partitions_via_cycles,
    partitions_via_homs,
    refines,
    run_request,
    surjective_homs,
)


def permutation(lengths, prefix):
    table = []
    for length in lengths:
        first = len(table)
        table.extend(first + (i + 1) % length for i in range(length))
    return Model.from_json({
        "states": [f"{prefix}{i}" for i in range(len(table))],
        "commands": {"s": table},
    })


def joint(change=False, prefix="x"):
    return Model.from_json({
        "states": [f"{prefix}{i}" for i in range(4)],
        "commands": {"t": [0, 0, 2, 2] if change else [0, 1, 0, 1],
                     "s": [1, 2, 3, 0]},
    })


def cycle_signature(model):
    return tuple(sorted(map(len, command_cycles(model))))


def direct_bell(left, right):
    """Enumerate all equivalences of the tagged union before testing them."""
    size = left.size + right.size

    def assignments(prefix, blocks):
        if len(prefix) == size:
            yield prefix
            return
        for label in range(blocks + 1):
            yield from assignments(prefix + (label,), max(blocks, label + 1))

    lifted = [
        ltable + tuple(left.size + target for target in rtable)
        for ltable, rtable in zip(left.tables, right.tables)
    ]
    result = set()
    for partition in assignments((0,), 1):
        if set(partition[:left.size]) != set(partition[left.size:]):
            continue
        if all(
            partition[table[i]] == partition[table[j]]
            for i, j in combinations(range(size), 2)
            if partition[i] == partition[j]
            for table in lifted
        ):
            result.add(partition)
    return result


def direct_surjections(source, target):
    return {
        values
        for values in product(range(target.size), repeat=source.size)
        if len(set(values)) == target.size
        and all(
            values[stable[i]] == ttable[values[i]]
            for stable, ttable in zip(source.tables, target.tables)
            for i in range(source.size)
        )
    }


def forward_closure(model, roots):
    seen = set(roots)
    stack = list(roots)
    while stack:
        state = stack.pop()
        for table in model.tables:
            target = table[state]
            if target not in seen:
                seen.add(target)
                stack.append(target)
    return seen


def renamed_partition(partition, left_order, right_order):
    raw = (
        tuple(partition[i] for i in left_order)
        + tuple(partition[len(left_order) + i] for i in right_order)
    )
    order = list(dict.fromkeys(raw))
    return tuple(order.index(label) for label in raw)


def competing_choices(case):
    setups = {
        "six-four": ((6,), (4,)),
        "two-three": ((2, 3), (1, 6)),
        "split": ((2, 3), (1, 2, 4)),
    }
    left, right = setups[case]
    return permutation(left, "l"), permutation(right, "r")


class ExactChecks(unittest.TestCase):
    def test_six_vs_four_partners_and_phase(self):
        for case in ("six-four", "two-three", "split"):
            with self.subTest(case=case):
                left, right = competing_choices(case)
                result = analyze(left, right)
                self.assertEqual(set(result.partitions), set(partitions_via_cycles(left, right)))
                for kind in result.types:
                    self.compare_methods(result, kind, cycle=True)
                left_order = tuple(reversed(range(left.size)))
                right_order = tuple(range(1, right.size)) + (0,)
                renamed_left = left.renamed(left_order, tuple(f"x{i}" for i in range(left.size)))
                renamed_right = right.renamed(right_order, tuple(f"y{i}" for i in range(right.size)))
                renamed = analyze(renamed_left, renamed_right)
                self.assertEqual(set(renamed.partitions), {
                    renamed_partition(part, left_order, right_order) for part in result.partitions
                })

        left, right = competing_choices("six-four")
        result = analyze(left, right)
        kind, = result.maximal_types
        self.assertEqual(cycle_signature(kind.model), (2,))
        self.assertEqual((len(result.partitions), len(result.finest)), (3, 2))
        selection = Selection.start(result, kind.id)
        for i in range(6):
            self.assertEqual(selection.partners(i), (0, 1, 2, 3))
        selection = selection.retain(0, 0)
        self.assertIsNotNone(selection)
        for i in range(6):
            self.assertEqual(selection.partners(i), tuple(j for j in range(4) if j % 2 == i % 2))
        self.assertEqual(selection.forced_pairs(),
                         tuple((i, j) for i in range(6) for j in range(4) if i % 2 == j % 2))
        self.assertIsNone(selection.retain(1, 2))
        explanation = selection.refusal(1, 2)
        self.assertEqual(explanation.reason, "conflicts_with_selections")
        self.assertEqual(explanation.prior_pairs, ((0, 0),))

    def test_competing_periods_and_split(self):
        cases = [
            ("two-three", {(1,): 1, (1, 1): 2, (1, 2): 2, (1, 3): 3},
             {(1, 2), (1, 3)}, 5),
            ("split", {(1,): 1, (1, 1): 6, (1, 2): 8}, {(1, 2)}, 11),
        ]
        for case, expected_counts, expected_maximal, expected_finest in cases:
            with self.subTest(case=case):
                left, right = competing_choices(case)
                result = analyze(left, right)
                self.assertEqual(
                    {cycle_signature(kind.model): len(kind.partitions) for kind in result.types},
                    expected_counts,
                )
                self.assertEqual({cycle_signature(kind.model) for kind in result.maximal_types},
                                 expected_maximal)
                self.assertEqual(len(result.finest), expected_finest)
        self.assertEqual(Counter(
            cycle_signature(kind.model)
            for kind in result.types for part in kind.partitions if part in result.finest
        ), {(1, 1): 3, (1, 2): 8})
        for kind in result.types:
            if cycle_signature(kind.model) == (1, 1):
                for part in kind.partitions:
                    self.assertEqual(part in result.finest, part[0] == part[left.size])

    def test_joint_commands_keep_nonfactoring_phase(self):
        left = joint(prefix="a")
        right = joint(prefix="b")
        result = analyze(left, right)
        self.assertEqual(Counter(map(lambda part: len(set(part)), result.partitions)),
                         {1: 1, 2: 2, 4: 1})
        self.assertEqual(len(result.finest), 2)
        full, = result.maximal_types
        full_part, = full.partitions
        alternating, = [kind for kind in result.types if kind.model.size == 2]
        retained = Selection.start(result, alternating.id)
        self.assertEqual(len(retained.partitions), 2)
        self.assertEqual(sum(refines(full_part, part) for part in alternating.partitions), 1)
        self.assertTrue(any(part in result.finest for part in alternating.partitions))
        self.assertEqual(retained.retain(0, 1).partners(1), (0, 2))
        for kind in result.types:
            self.compare_methods(result, kind)

        changed = analyze(left, joint(change=True, prefix="b"))
        self.assertEqual(changed.partitions, ((0,) * 8,))
        self.compare_methods(changed, changed.types[0])
        self.assertEqual(set(changed.partitions), direct_bell(left, changed.right))

    def test_refusal_requires_same_map_pair(self):
        quiet = Model(("x", "y", "z"), (), ())
        result = analyze(quiet, quiet)
        kind, = [kind for kind in result.types if kind.model.size == 2]
        selection = Selection.start(result, kind.id)
        for pair in ((0, 0), (0, 1), (1, 0)):
            selection = selection.retain(*pair)
            self.assertIsNotNone(selection)
        explanation = selection.refusal(0, 2)
        self.assertEqual(explanation.reason, "conflicts_with_selections")
        self.assertEqual(explanation.prior_pairs, ((0, 0), (0, 1)))
        for pair in explanation.prior_pairs:
            self.assertIsNotNone(Selection.start(result, kind.id).retain(*pair).retain(0, 2))

        full_result = analyze(joint(), joint(prefix="b"))
        full, = full_result.maximal_types
        full_selection = Selection.start(full_result, full.id)
        self.assertEqual(full_selection.refusal(0, 1).reason, "unsupported_for_target")
        self.assertEqual(full_selection.refusal(0, 1).prior_pairs, ())

    def test_affine_interacting_commands_have_two_maximal_types(self):
        states = tuple(map(str, range(8)))
        symbols = ("f", "t0", "t1", "t2")
        translations = tuple(tuple(x ^ bit for x in range(8)) for bit in (1, 2, 4))
        first = tuple(x ^ ((x >> 1) & 1) for x in range(8))
        second = tuple(y ^ 4 for y in first)
        left = Model(states, symbols, (first,) + translations)
        right = Model(tuple(f"B{x}" for x in range(8)), symbols, (second,) + translations)
        result = analyze(left, right)
        self.assertEqual(len(result.maximal_types), 2)
        self.assertEqual(len(result.finest), 4)
        self.assertEqual({len(kind.partitions) for kind in result.maximal_types}, {2})
        self.assertEqual({kind.model.size for kind in result.maximal_types}, {4})
        self.assertEqual(
            {tuple(i for i in range(8) if part[i] == part[0]) for part in result.finest},
            {(0, 4), (0, 5)},
        )
        for kind in result.types:
            expected = set(partitions_via_homs(left, right, kind.model))
            self.assertEqual(set(kind.partitions), expected)
        for source in (left, right):
            self.assertEqual(len(forward_roots(source)), 1)

    def test_affine_view_matches_exact_selection_and_renaming(self):
        from affine import (
            AffineView,
            family,
            maximal_kernels,
            recognize,
            structural_finest,
            structural_partitions,
            witness_partition,
        )

        left, right = family(2)
        rng = random.Random(137)
        rename = []
        for side in (left, right):
            order = rng.sample(range(side.size), side.size)
            rename.append(side.renamed(order, tuple(f"U{j * 5}" for j in range(side.size))))

        for left, right in ((left, right), tuple(rename)):
            result = analyze(left, right)
            certificate = recognize(left, right)
            self.assertIsNotNone(certificate)
            self.assertEqual(set(structural_partitions(certificate)), set(result.partitions))
            self.assertEqual(set(structural_finest(certificate)), set(result.finest))
            exact_by_maps = {frozenset(kind.partitions): kind for kind in result.maximal_types}
            for kernel in maximal_kernels(certificate):
                view = AffineView.build(certificate, kernel)
                map_set = frozenset(witness_partition(certificate, witness)
                                    for witness in view.witnesses())
                kind = exact_by_maps.pop(map_set)
                affine = view.start()
                exact = Selection.start(result, kind.id)
                self.compare_selections(left, right, affine, exact)
                for a, b in product(range(left.size), range(right.size)):
                    candidate = affine.retain(a, b)
                    expected = exact.retain(a, b)
                    if expected is None:
                        self.assertIsNone(candidate)
                    else:
                        self.assertIsNotNone(candidate)
                        self.compare_selections(left, right, candidate, expected)
            self.assertEqual(exact_by_maps, {})

    def test_affine_nonmatching_linear_parts_against_exact(self):
        from affine import recognize, structural_finest, structural_partitions

        rng = random.Random(871)
        for trial in range(30):
            p, rank = (2, 2) if trial % 2 == 0 else (3, 1)
            coords = tuple(product(range(p), repeat=rank))
            size = len(coords)
            indices = {x: i for i, x in enumerate(coords)}
            commands = ("f", "g") + tuple(f"t{j}" for j in range(rank))
            translation = tuple(
                tuple(indices[tuple((u + (j == t)) % p for j, u in enumerate(x))]
                      for x in coords)
                for t in range(rank)
            )

            def make_model(prefix):
                def extra_table():
                    offset = rng.choice(coords)
                    matrix = rng.choices(coords, k=rank)
                    return tuple(
                        indices[tuple((a + sum(u * v for u, v in zip(row, x))) % p
                                      for a, row in zip(offset, matrix))]
                        for x in coords
                    )

                raw = Model(tuple(f"{prefix}{i}" for i in range(size)), commands,
                            (extra_table(), extra_table()) + translation)
                return raw.renamed(rng.sample(range(size), size), raw.states)

            with self.subTest(trial=trial):
                left, right = make_model("L"), make_model("R")
                certificate = recognize(left, right)
                self.assertIsNotNone(certificate)
                result = analyze(left, right)
                self.assertEqual(set(structural_partitions(certificate)), set(result.partitions))
                self.assertEqual(set(structural_finest(certificate)), set(result.finest))

    def test_renaming_and_changed_json_use_same_entry_point(self):
        left_order = (2, 0, 3, 1)
        right_order = (1, 3, 0, 2)
        left = joint(prefix="a")
        right = joint(prefix="b")
        a = left.renamed(left_order, ("south", "alpha", "f", "delta"))
        b = right.renamed(right_order, ("Q9", "Q4", "Q3", "Q8"))
        before = analyze(left, right)
        after = analyze(a, b)
        self.assertEqual(set(after.partitions),
                         {renamed_partition(part, left_order, right_order)
                          for part in before.partitions})
        self.assertEqual(set(after.finest),
                         {renamed_partition(part, left_order, right_order)
                          for part in before.finest})
        alternating, = [kind for kind in after.types if kind.model.size == 2]
        request = {
            "left": a.to_json(), "right": b.to_json(), "target_type": alternating.id,
            "pairs": [["alpha", "Q9"]], "queries": [["delta", "Q3"], ["delta", "Q9"]],
        }
        response = self.run_cli(request)
        self.assertEqual(len(response["types"]), 3)
        self.assertEqual([event["accepted"] for event in response["selection"]["attempts"]], [True])
        self.assertEqual([query["possible"] for query in response["selection"]["queries"]],
                         [True, False])
        request["right"]["commands"]["t"] = [2, 3, 2, 3]
        # The raw replacement commutes with the original second command under a
        # local row permutation as a one-command model. The joint tables decide.
        request.pop("target_type")
        request.pop("pairs")
        request.pop("queries")
        b_changed = Model.from_json(request["right"])
        response = self.run_cli(request)
        self.assertEqual(len(response["types"]), 1)
        self.assertEqual(response["types"][0]["target"]["states"], ["0"])
        self.assertEqual(set(common_partitions(a, b_changed)), direct_bell(a, b_changed))
        request["right"]["commands"]["t"] = list(range(4))
        edited_response = self.run_cli(request)
        self.assertEqual(edited_response["partition_count"], 3)
        self.assertEqual(edited_response["finest_count"], 2)
        self.assertEqual({len(kind["target"]["states"]) for kind in edited_response["types"]},
                         {1, 2})

    def test_random_low_order_baselines_independently(self):
        rng = random.Random(137)
        for trial in range(80):
            symbols = ("s", "t")[:rng.randrange(3)]

            def model(prefix):
                size = rng.randint(1, 4)
                return Model(tuple(f"{prefix}{i}" for i in range(size)), symbols,
                             tuple(tuple(rng.randrange(size) for _ in range(size))
                                   for _ in symbols))

            with self.subTest(trial=trial):
                left, right = model("a"), model("b")
                result = analyze(left, right)
                self.assertEqual(set(result.partitions), direct_bell(left, right))
                for source in (left, right):
                    roots = forward_roots(source)
                    self.assertEqual(len(forward_closure(source, roots)), source.size)
                    self.assertFalse(any(
                        len(forward_closure(source, candidate)) == source.size
                        for size in range(len(roots))
                        for candidate in combinations(range(source.size), size)
                    ))
                for kind in result.types:
                    self.compare_methods(result, kind)

    def test_input_validation(self):
        with self.assertRaises(ValueError):
            Model.from_json({"states": [], "commands": {}})
        with self.assertRaises(ValueError):
            Model.from_json({"states": ["x"], "commands": {"t": [1]}})
        with self.assertRaises(ValueError):
            Model.from_json({"states": ["x"], "commands": {"t": [True]}})
        with self.assertRaises(ValueError):
            analyze(Model(("x",), (), ()), Model(("x",), ("t",), ((0,),)))

    def test_selective_exact_query_and_partner_listing(self):
        left, right = competing_choices("six-four")
        request = {
            "left": left.to_json(), "right": right.to_json(), "target_type": 1,
            "pairs": [["l0", "r0"]],
            "queries": [["l1", "r1"], ["l1", "r2"]],
            "list_partners": ["l1"],
        }
        selected = run_request(request, True, requested_partners_only=True)["selection"]
        self.assertEqual(selected["possible_partners"], {"l1": ["r1", "r3"]})
        self.assertEqual([q["forced"] for q in selected["queries"]], [True, False])
        self.assertEqual([q["possible"] for q in selected["queries"]], [True, False])
        self.assertEqual(selected["retained_count"], 1)
        self.assertEqual(selected["literal_count"], 2)
        self.assertNotIn("forced_pairs", selected)

        request["list_forced_pairs"] = True
        selected = run_request(request, requested_partners_only=True)["selection"]
        self.assertEqual(len(selected["forced_pairs"]), 12)
        with self.assertRaises(ValueError):
            run_request(dict(request, list_partners=["absent"]), requested_partners_only=True)
        with self.assertRaises(ValueError):
            run_request(dict(request, target_type=None), requested_partners_only=True)

    def test_unified_entrypoint_renamed_affine_and_command_edit(self):
        from affine import family

        left, right = family(2)
        left = left.renamed((4, 0, 7, 1, 3, 2, 6, 5),
                            ("m", "z", "q", "v", "s", "d", "r", "t"))
        right = right.renamed((6, 3, 7, 0, 2, 4, 5, 1),
                              ("S", "D", "V", "R", "M", "Q", "T", "Z"))
        request = {"left": left.to_json(), "right": right.to_json()}
        discovered = self.run_unified(request)
        self.assertEqual(discovered["method"], "affine")
        self.assertEqual(discovered["finest_count"], 4)
        self.assertEqual(len(discovered["maximal_target_type_ids"]), 2)
        self.assertEqual({(kind["state_count"], kind["phase_count"])
                          for kind in discovered["types"] if kind["maximal"]}, {(4, 2)})
        type_id = discovered["maximal_target_type_ids"][0]
        all_queries = [[left.states[0], s] for s in right.states]
        initial_request = dict(request, target_type=type_id, queries=all_queries)
        initial = self.run_unified(initial_request)["selection"]
        self.assertEqual(initial["possible_partners"], {})
        self.assertEqual(initial["retained_count"], 2)
        self.assertEqual(initial["literal_count"], 4)
        self.assertFalse(any(q["forced"] for q in initial["queries"]))
        initial_partners = tuple(b for b, q in enumerate(initial["queries"]) if q["possible"])
        self.assertEqual(len(initial_partners), 4)

        result = analyze(left, right)
        exact, = [Selection.start(result, kind.id) for kind in result.maximal_types
                  if Selection.start(result, kind.id).partners(0) == initial_partners]
        b = initial_partners[0]
        anchor = [left.states[0], right.states[b]]
        competing_b = right.tables[right.commands.index("t0")][b]
        competing = [left.states[0], right.states[competing_b]]
        self.assertIn(competing_b, initial_partners)
        a1 = left.tables[left.commands.index("t1")][0]
        b1 = right.tables[right.commands.index("t1")][b]
        successor = [left.states[a1], right.states[b1]]
        anchored_request = dict(request, target_type=type_id, pairs=[anchor, competing],
                                queries=[successor, competing], list_partners=[left.states[a1]])
        anchored = self.run_unified(anchored_request)["selection"]
        self.assertEqual([a["accepted"] for a in anchored["attempts"]], [True, False])
        self.assertEqual(anchored["retained_pairs"], [anchor])
        self.assertEqual(anchored["retained_count"], 1)
        self.assertEqual(anchored["literal_count"], 2)
        self.assertEqual([q["forced"] for q in anchored["queries"]], [True, False])
        self.assertEqual([q["possible"] for q in anchored["queries"]], [True, False])
        self.assertEqual(anchored["queries"][1]["refusal"]["prior_pairs"], [anchor])
        exact_anchored = exact.retain(0, b)
        self.assertEqual(anchored["possible_partners"], {
            left.states[a1]: [right.states[j] for j in exact_anchored.partners(a1)]
        })

        request["right"]["commands"]["f"] = [0] * right.size
        changed_affine = self.run_unified(request)
        changed_exact = self.run_unified(request, "exact")
        self.assertEqual(changed_affine["method"], "affine")
        self.assertEqual(changed_exact["method"], "exact")
        self.assertEqual([k["state_count"] for k in changed_affine["types"]], [1])
        self.assertEqual(changed_exact["partition_count"], 1)
        self.assertEqual(changed_exact["types"][0]["target"]["states"], ["0"])
        self.assertEqual(changed_affine["finest_count"], changed_exact["finest_count"])

    def test_unified_entrypoint_exact_fallback_and_selective_answers(self):
        left, right = competing_choices("six-four")
        request = {
            "left": left.to_json(), "right": right.to_json(), "target_type": 1,
            "pairs": [["l0", "r0"], ["l1", "r2"]],
            "queries": [["l1", "r1"], ["l1", "r2"]],
            "list_partners": ["l1"],
        }
        result = self.run_unified(request)
        self.assertEqual(result["method"], "exact")
        self.assertEqual(result["partition_count"], 3)
        self.assertEqual(result["maximal_target_type_ids"], [1])
        selection = result["selection"]
        self.assertEqual([a["accepted"] for a in selection["attempts"]], [True, False])
        self.assertEqual(selection["retained_pairs"], [["l0", "r0"]])
        self.assertEqual(selection["retained_count"], 1)
        self.assertEqual(selection["literal_count"], 2)
        self.assertEqual(selection["possible_partners"], {"l1": ["r1", "r3"]})
        self.assertEqual([q["possible"] for q in selection["queries"]], [True, False])
        self.assertEqual([q["forced"] for q in selection["queries"]], [True, False])
        self.assertEqual(selection["queries"][1]["refusal"]["prior_pairs"], [["l0", "r0"]])
        self.assertNotIn("forced_pairs", selection)

    def compare_methods(self, result, kind, cycle=False):
        left, right = result.left, result.right
        self.assertEqual(set(kind.partitions), set(partitions_via_homs(left, right, kind.model)))
        for source in (left, right):
            direct = direct_surjections(source, kind.model)
            self.assertEqual(direct, set(surjective_homs(source, kind.model)))
            if cycle:
                self.assertEqual(direct, set(cycle_surjections(source, kind.model)))

    def compare_selections(self, left, right, affine, exact):
        self.assertEqual(affine.remaining, len(exact.partitions))
        forced = set(exact.forced_pairs())
        for a in range(left.size):
            partners = exact.partners(a)
            self.assertEqual(affine.partners(a), partners)
            for b in range(right.size):
                self.assertEqual(affine.possible(a, b), b in partners)
                self.assertEqual(affine.forced(a, b), (a, b) in forced)

    def run_cli(self, request):
        command = [sys.executable, str(Path(__file__).with_name("partitions.py")), "--cross-check"]
        completed = subprocess.run(command, input=json.dumps(request), text=True,
                                   capture_output=True, check=True)
        return json.loads(completed.stdout)

    def run_unified(self, request, method="auto"):
        command = [sys.executable, str(Path(__file__).with_name("discover.py")),
                   "--cross-check", "--method", method]
        completed = subprocess.run(command, input=json.dumps(request), text=True,
                                   capture_output=True)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        return json.loads(completed.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
