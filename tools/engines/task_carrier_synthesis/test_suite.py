"""Run the mathematical regressions, finite-model properties, and transport tests."""
import copy
import importlib
import importlib.util
import itertools
import json
import random
import unittest
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from make_probes import arg, coord, examples, prim, reader, spec, subj, tab, task, tup


PROBES = Path(__file__).resolve().parent / "probes"


def solve_checked(data):
    from engine import solve
    from checker import verify
    result = solve(data)
    verify(data, result)
    return result


@lru_cache(None)
def example(name):
    data = json.loads((PROBES / f"{name}.json").read_text(encoding="utf-8"))
    return data, solve_checked(data)


def evaluations(result):
    return {(e["id"], e["task"], e["profile"]): e for e in result["evaluations"]}


def family(name="F0", axes=None, operations=None, relations=None, cues=(), primitives=()):
    return {"name": name, "axes": [] if axes is None else axes, "operations": operations or {},
            "relations": relations or {}, "cues": list(cues), "primitives": list(primitives)}


class EntryPoints(unittest.TestCase):
    def test_public_entry_points(self):
        for name, function in [('engine', 'solve'), ('checker', 'verify')]:
            with self.subTest(name=name):
                self.assertIsNotNone(importlib.util.find_spec(name), f'{name}.py is required')
                self.assertTrue(callable(getattr(importlib.import_module(name), function)))

    def test_checked_in_inputs_match_constructors(self):
        recipes = examples()
        self.assertEqual({p.stem for p in PROBES.glob('*.json')}, set(recipes))
        for name, data in recipes.items():
            with self.subTest(name=name):
                self.assertEqual(json.loads((PROBES / f"{name}.json").read_text()), data)


class ContrastingProbes(unittest.TestCase):
    def test_compression_and_refinement(self):
        _, r = example("01-compression")
        parts = {tuple(q["tasks"]): q["partition"] for q in r["quotients"]}
        self.assertEqual(parts[("T0",)], [0, 0, 1, 1])
        self.assertEqual(parts[("T1",)], [0, 1, 2, 3])
        self.assertEqual(parts[("T0", "T1")], [0, 1, 2, 3])
        cs = {c["id"]: c for c in r["candidates"]}
        for f in r["frontiers"]:
            dims = {cs[i]["dimension"] for i in f["single_members"]}
            self.assertEqual(dims, {1} if f["task"] == "T0" else {2})
        by = evaluations(r)
        self.assertTrue(all(not by[i, "T1", "P0"]["task_soundness"]
                            for i, c in cs.items() if c["family"] == "F0"))

    def test_three_media(self):
        _, r = example("02-three-media")
        cs = {c["family"]: c for c in r["candidates"]}
        self.assertEqual(len(r["candidates"]), 3)
        self.assertEqual([cs[f"F{i}"]["map"] for i in range(3)],
                         [[0, 2, 3, 1], [3, 2, 0, 1], [0, 1, 2, 3]])
        by = evaluations(r)
        for i, j in itertools.product(range(3), repeat=2):
            c = cs[f"F{i}"]
            e = by[c["id"], f"T{j}", "P0"]
            self.assertEqual((e["C_P"], e["dimension"], e["absorbed_laws"]),
                             ("1/1" if i == j else "2/1", 2, ["L0"]))
            self.assertTrue(all(e[k] for k in ("task_soundness", "kernel_adequacy", "cue_warrant")))
        for j, f in enumerate(sorted(r["frontiers"], key=lambda f: f["task"])):
            self.assertEqual(f["members"], [cs[f"F{j}"]["id"]])
        shifts = r["comparisons"]["task_shifts"]
        self.assertTrue(shifts and all(not s["common"] for s in shifts))
        nw = r["comparisons"]["no_single_winner"][0]
        self.assertEqual((nw["minimum_costs"], nw["common"]), (["1/1"] * 3, []))
        self.assertEqual({row["worst_cost"] for row in r["briefs"][0]["scores"]}, {"2/1"})

    def test_modality_flip(self):
        _, r = example("03-modality-flip")
        self.assertEqual(len(r["candidates"]), 6)
        maps = {tuple(c["map"]): c["id"] for c in r["candidates"]}
        a, b = maps[0, 1, 2, 3], maps[0, 3, 2, 1]
        by = evaluations(r)
        self.assertEqual([by[i, "T0", p]["C_P"] for p in ["P0", "P1"] for i in (a, b)],
                         ["1/1", "2/1", "2/1", "1/1"])
        self.assertEqual([by[i, "T0", "P0"]["C_seq"] for i in (a, b)], ["2/1", "1/1"])
        self.assertTrue(any(f["a"] == a and f["b"] == b and
                            f["costs"] == ["1/1", "2/1", "2/1", "1/1"]
                            for f in r["comparisons"]["modality_flips"]))
        self.assertTrue(all(e["kernel_adequacy"] and e["primitive_adequacy"] for e in by.values()))

    def test_linked_dominance(self):
        data, r = example("04-linked")
        media, _ = example("02-three-media")
        self.assertEqual((data["subject"], data["families"]), (media["subject"], media["families"]))
        self.assertEqual(len(r["links"]), 6)
        cs = {c["id"]: c for c in r["candidates"]}
        wanted = set()
        for link in r["links"]:
            left, right = (cs[link[k]] for k in ("left", "right"))
            self.assertEqual(dict(link["forward"]), dict(zip(left["map"], right["map"])))
            self.assertEqual(dict(link["backward"]), dict(zip(right["map"], left["map"])))
            if {left["family"], right["family"]} == {"F0", "F1"}:
                wanted.add(link["id"])
        self.assertEqual(len(wanted), 2)
        brief = r["briefs"][0]
        self.assertEqual(set(brief["frontier"]), wanted)
        wins = brief["linked_strictly_better_than_all_singles"]
        self.assertEqual({s["id"] for s in wins}, wanted)
        self.assertTrue(all((s["single_lower_bound"], s["linked_cost"]) == ("2/1", "3/2")
                            for s in wins))
        for i in wanted:
            costs = {e["C_P"] for e in r["evaluations"] if e["id"] == i}
            self.assertEqual(costs, {"5/4", "3/2"})

    def test_obstruction_reasons_and_witnesses(self):
        data, r = example("05-obstructions")
        self.assertEqual(len(r["obstructions"]), 3)
        cs = {c["id"]: c for c in r["candidates"]}
        D = r["enumeration"]["family_domains"]["F0"]
        self.assertEqual(len(cs), 6)
        for obs in r["obstructions"]:
            p = obs["profile"]
            self.assertEqual(len(obs["coverage"]), len(cs))
            for row in obs["coverage"]:
                reason = {"P0": "observation_kernel", "P1": "primitive_kernel", "P2": "budget"}[p]
                self.assertEqual(row["reason"], reason)
                if p == "P2":
                    self.assertEqual(row["lower_bound"], "3/1")
                    self.assertGreater(Fraction(row["lower_bound"]), Fraction(obs["budget"]))
                else:
                    a, b = row["witness"]
                    self.assertNotEqual(data["tasks"][0]["table"][a], data["tasks"][0]["table"][b])
                    if p == "P1":
                        phi = cs[row["id"]]["map"]
                        self.assertEqual(D[phi[a]][0], D[phi[b]][0])
        for frontier in r["frontiers"]:
            self.assertEqual(frontier["budget_members"], [])
            self.assertEqual(len(frontier["members"]), 6 if frontier["profile"] == "P2" else 0)

    def test_nonembeddable_coarsest_quotient(self):
        _, r = example("06-refinement-trap")
        self.assertEqual(r["quotients"][0]["partition"], [0, 0])
        self.assertEqual({tuple(c["map"]) for c in r["candidates"]}, {(0, 1), (1, 0)})
        self.assertTrue(all(e["C_P"] == "0/1" for e in r["evaluations"]))


def partition_oracle(n, functions, observations):
    """Intersect no candidates: test every partition and take the largest by inclusion."""
    valid = []
    def restricted(prefix):
        if len(prefix) == n:
            yield prefix
        else:
            for x in range(max(prefix, default=-1) + 2):
                yield from restricted(prefix + (x,))
    for partition in restricted(()):
        def descends(t, op):
            induced = {}
            for xs, value in zip(itertools.product(range(n), repeat=t["arity"]), t["table"]):
                key = tuple(partition[x] for x in xs)
                answer = partition[value] if op else (type(value), value)
                if key in induced and induced[key] != answer:
                    return False
                induced[key] = answer
            return True
        if all(descends(t, True) for t in functions) and all(descends(t, False) for t in observations):
            valid.append(partition)
    def refines(p, q):
        return all(p[i] != p[j] or q[i] == q[j] for i in range(n) for j in range(i))
    maxima = [q for q in valid if all(refines(p, q) for p in valid)]
    if len(maxima) != 1:
        raise AssertionError(f"no unique greatest admissible partition: {maxima}")
    return list(maxima[0])


class MathematicalEdges(unittest.TestCase):
    def test_random_contexts_against_all_partitions(self):
        # Deliberately generate both trivial and nontrivial congruences by choosing
        # operations respecting a sampled quotient first, then changing selected entries.
        for seed in range(30):
            rng = random.Random(101 + seed)
            n = rng.randrange(2, 5)
            k = rng.randrange(1, n + 1)
            blocks = list(range(k)) + [rng.randrange(k) for _ in range(n-k)]
            rng.shuffle(blocks)
            f_arity, r_arity, t_arity = seed % 3, (seed // 2) % 3, (seed // 3) % 4
            def induced(arity, choose):
                values = {xs: choose() for xs in itertools.product(range(k), repeat=arity)}
                return tab(n, arity, lambda *xs: values[tuple(blocks[x] for x in xs)])
            op = induced(f_arity, lambda: rng.randrange(k))
            op["table"] = [rng.choice([i for i, b in enumerate(blocks) if b == z]) for z in op["table"]]
            if seed % 3 == 0:
                op["table"][0] = rng.randrange(n)
            rel = induced(r_arity, lambda: bool(rng.randrange(2)))
            t = induced(t_arity, lambda: rng.choice([False, True, 0, 1, "a"]))
            data = spec(subj(n, {"o": op}, {"r": rel}), [task("t", t, ["o"], ["r"])],
                        [family()], [reader()])
            with self.subTest(seed=seed):
                q = solve_checked(data)["quotients"][0]
                self.assertEqual(q["partition"], partition_oracle(n, [op], [rel, t]))
                self.assertEqual(q["refinement_trace"][-1], q["partition"])

    def test_relation_saturation_and_operation_refinement(self):
        op = tab(4, 1, lambda a: min(a + 1, 3))
        rel = tab(4, 2, lambda a, b: b == 3)
        constant = tab(4, 1, lambda a: True)
        data = spec(subj(4, {"o": op}, {"r": rel}), [task("t", constant, ["o"], ["r"])],
                    [family()], [reader()])
        q = solve_checked(data)["quotients"][0]
        self.assertEqual(q["refinement_trace"][0], [0, 0, 0, 1])
        self.assertEqual(q["partition"], [0, 1, 2, 3])
        self.assertEqual(q["relations"]["r"]["table"], rel["table"])

    def test_zero_dimensions_nullary_operations_tasks_and_actions(self):
        s = subj(2, {"e": tab(2, 0, lambda: 1)}, {"r": tab(2, 0, lambda: True)})
        t = task("t", tab(2, 0, lambda: "fixed"), ["e"], ["r"])
        f = family(operations={"e": tup()}, relations={"r": True}, cues=["r"],
                   primitives=[prim("p", True, "1/2", 0, arity=0)])
        r = solve_checked(spec(s, [t], [f], [reader()]))
        self.assertEqual(r["enumeration"]["family_domains"]["F0"], [[]])
        self.assertEqual(r["quotients"][0]["operations"]["e"]["table"], [0])
        self.assertEqual(r["candidates"][0]["map"], [0, 0])
        e = r["evaluations"][0]
        self.assertEqual(e["C_P"], "0/1")
        self.assertEqual(e["certificate_P"]["actions"][0]["blocks"], [1])
        self.assertEqual(e["certificate_P"]["states"][0]["choice"], None)

    def test_type_sensitive_task_and_formula_equality(self):
        s = subj(2, {}, {})
        t = task("t", {"arity": 1, "table": [True, 1]})
        result_expr = ["if", ["eq", coord(0), 0], True, 1]
        eq_expr = ["eq", tup(result_expr), tup(1)]
        f = family(axes=[[0, 1]], primitives=[prim("p", eq_expr, "1/2", "3/2")])
        r = solve_checked(spec(s, [t], [f], [reader()]))
        self.assertEqual(r["quotients"][0]["partition"], [0, 1])
        self.assertEqual(len(r["candidates"]), 2)
        self.assertTrue(all((e["C_P"], e["C_seq"]) == ("1/2", "3/2") for e in r["evaluations"]))

    def test_false_and_image_only_identities(self):
        s = subj(1, {"o": tab(1, 1, lambda a: a)}, {})
        f = family(axes=[[0, 1]], operations={"o": tup(0)})
        v = ["var", 0]
        law = {"name": "L", "variables": 1, "tier": 9, "lhs": ["call", "o", v], "rhs": v}
        r = solve_checked(spec(s, [task("t", tab(1, 1, lambda a: 0), ["o"])], [f], [reader()], [law]))
        self.assertEqual([(c["map"], c["absorbed_laws"]) for c in r["candidates"]], [([0], [])])

    def test_false_subject_law(self):
        s = subj(2, {"o": tab(2, 1, lambda a: 1-a)}, {})
        f = family(operations={"o": tup()})
        v = ["var", 0]
        law = {"name": "L", "variables": 1, "tier": 1, "lhs": ["call", "o", v], "rhs": v}
        r = solve_checked(spec(s, [task("t", tab(2, 1, lambda a: 0), ["o"])], [f], [reader()], [law]))
        self.assertEqual(r["candidates"][0]["absorbed_laws"], [])

    def test_unmeasurable_checkerboard_readout_is_excluded(self):
        data = examples()["05-obstructions"]
        data["profiles"] = [reader(observations={"F0": coord(0)})]
        r = solve_checked(data)
        for e in r["evaluations"]:
            self.assertFalse(e["kernel_adequacy"])
            self.assertEqual([a["id"] for a in e["certificate_P"]["actions"]], ["v0:p0:0"])
            self.assertIsNone(e["C_P"])

    def test_binary_and_repeated_argument_placements(self):
        s = subj(2, {}, {})
        t = task("t", tab(2, 2, lambda a, b: a < b))
        p = prim("p", ["lt", coord(0), coord(0, 1)], "2/3", 1, arity=2)
        r = solve_checked(spec(s, [t], [family(axes=[[0, 1]], primitives=[p])], [reader()]))
        for e in r["evaluations"]:
            self.assertEqual(e["C_P"], "2/3")
            actions = {a["id"]: a["blocks"] for a in e["certificate_P"]["actions"]}
            self.assertEqual(set(actions), {"v0:p0:0,0", "v0:p0:0,1", "v0:p0:1,0", "v0:p0:1,1"})
            self.assertEqual(actions["v0:p0:0,0"], [15])
            self.assertEqual(actions["v0:p0:1,1"], [15])

    def test_adaptive_reader_beats_all_fixed_two_query_lists(self):
        data = examples()["02-three-media"]
        data["tasks"] = [task("t", tab(4, 1, lambda i: i), ["o0", "o1"], ["r0"])]
        f = data["families"][2]
        data["families"] = [f]
        f["primitives"] = [prim("p0", ["lt", coord(0), 2]),
                           prim("p1", ["eq", coord(0), 0]), prim("p2", ["eq", coord(0), 2])]
        r = solve_checked(data)
        e = r["evaluations"][0]
        self.assertEqual(e["C_P"], "2/1")
        fibers = [a["blocks"] for a in e["certificate_P"]["actions"]]
        for p, q in itertools.combinations(fibers, 2):
            self.assertLess(len({a & b for a in p for b in q if a & b}), 4)
        policy = {s["mask"]: s["choice"] for s in e["certificate_P"]["states"]}
        self.assertEqual([policy[m] for m in (15, 3, 12)], ["v0:p0:0", "v0:p1:0", "v0:p2:0"])

    def test_two_inadequate_views_can_jointly_answer(self):
        data = examples()["04-linked"]
        data["tasks"] = [task("T0", tab(4, 1, lambda i: i), ["o0", "o1"], ["r0"]),
                         task("T1", tab(4, 1, lambda i: i % 2), ["o0", "o1"], ["r0"])]
        data["families"] = data["families"][:2]
        for f in data["families"]:
            f["primitives"] = f["primitives"][:1]
            data["profiles"][0].setdefault("observations", {})[f["name"]] = f["primitives"][0]["expr"]
        r = solve_checked(data)
        rows = [e for e in r["evaluations"] if e["task"] == "T0"]
        self.assertEqual([e["C_P"] for e in rows if e["kind"] == "single"], [None, None])
        pairs = [e for e in rows if e["kind"] == "linked"]
        self.assertEqual(len(pairs), 2)
        self.assertTrue(all(e["C_P"] == "5/2" and e["kernel_adequacy"] for e in pairs))
        self.assertTrue(all(row["single_lower_bound"] is None for row in
                            r["briefs"][0]["linked_strictly_better_than_all_singles"]))

    def test_aggregate_dominance_over_unsound_zero_read_cost_single(self):
        data = examples()["04-linked"]
        data["tasks"][0]["required_operations"] = ["o1"]
        cheap = copy.deepcopy(data["families"][0])
        cheap["name"] = "cheap"
        del cheap["operations"]["o0"]
        next(p for p in cheap["primitives"] if p["name"] == "p1")["resources"] = {}
        data["families"].append(cheap)
        r = solve_checked(data)
        brief = r["briefs"][0]
        scores = {s["id"]: s for s in brief["scores"]}
        singles = [s for s in scores.values() if s["kind"] == "single"]
        cheap_ids = {c["id"] for c in r["candidates"] if c["family"] == "cheap"}
        self.assertTrue(cheap_ids)
        for i in cheap_ids:
            rows = [e for e in r["evaluations"] if e["id"] == i]
            self.assertEqual({e["C_P"] for e in rows}, {"0/1"})
            self.assertFalse(scores[i]["sound"])
            self.assertIsNone(scores[i]["worst_cost"])
        wins = brief["linked_strictly_better_than_all_singles"]
        self.assertTrue(wins)
        for win in wins:
            pair = scores[win["id"]]
            for single in singles:
                a, b = pair["worst_cost"], single["worst_cost"]
                self.assertIsNotNone(a)
                cost_le = b is None or Fraction(a) <= Fraction(b)
                cost_lt = b is None or Fraction(a) < Fraction(b)
                self.assertTrue(pair["sound"] >= single["sound"] and
                                pair["cue_warrant"] >= single["cue_warrant"] and cost_le)
                self.assertTrue(pair["sound"] > single["sound"] or
                                pair["cue_warrant"] > single["cue_warrant"] or cost_lt)

    def test_diagonal_instantiation_measurable_under_constant_observation(self):
        f = family(axes=[[0, 1]], primitives=[prim("p", ["eq", arg(), arg(1)], arity=2)])
        data = spec(subj(2, {}, {}), [task("t", tab(2, 2, lambda a, b: a == b))], [f],
                    [reader(observation=0)])
        r = solve_checked(data)
        self.assertEqual(len(r["candidates"]), 2)
        for e in r["evaluations"]:
            aids = {a["id"]: a["blocks"] for a in e["certificate_P"]["actions"]}
            self.assertEqual(aids, {"v0:p0:0,0": [15], "v0:p0:1,1": [15]})
            self.assertFalse(e["primitive_adequacy"])
            self.assertIsNone(e["C_P"])

    def test_empty_filtered_domain(self):
        f = family(axes=[[0, 1]])
        f["filter"] = False
        r = solve_checked(spec(subj(1, {}, {}), [task("t", tab(1, 0, lambda: 0))], [f], [reader()]))
        self.assertEqual(r["candidates"], [])
        self.assertEqual(r["obstructions"][0]["coverage"], [])
        self.assertEqual(r["obstructions"][0]["empty_families"], ["F0"])

    def test_law_vs_dimension_pareto_tradeoff_and_equal_vector_ties(self):
        s = subj(1, {"o": tab(1, 1, lambda i: 0)}, {})
        v = ["var", 0]
        law = {"name": "L", "variables": 1, "tier": 1, "lhs": ["call", "o", v], "rhs": v}
        fs = [family("small"), family("large", [[0, 1]], operations={"o": arg()})]
        r = solve_checked(spec(s, [task("t", tab(1, 1, lambda i: 0))], fs, [reader()], [law]))
        self.assertEqual({(c["dimension"], c["absorbed_law_tier"]) for c in r["candidates"]}, {(0,0), (1,1)})
        self.assertEqual(len(r["frontiers"][0]["members"]), 3)

    def test_invalid_input_tables_missing_required_symbols_and_floats(self):
        base = examples()["06-refinement-trap"]
        def bad_table(d):
            d["subject"]["operations"]["o0"]["table"].pop()
        def bad_range(d):
            d["subject"]["operations"]["o0"]["table"][0] = 2
        def bad_symbol(d):
            d["tasks"][0]["required_operations"] = ["unknown"]
        def bad_cost(d):
            d["profiles"][0]["budget"] = -1
        def float_cost(d):
            d["profiles"][0]["budget"] = float("0.5")
        def float_axis(d):
            d["families"][0]["axes"][0][1] = float("1")
        def decimal_cost(d):
            d["profiles"][0]["budget"] = "0.5"
        for mutation in (bad_table, bad_range, bad_symbol, bad_cost, float_cost, float_axis, decimal_cost):
            from engine import solve
            data = copy.deepcopy(base)
            mutation(data)
            with self.subTest(mutation=mutation.__name__), self.assertRaises((ValueError, TypeError)):
                solve(data)


def permute_spec(original, seed):
    """Transport all input symbols, source indices and table arguments coherently."""
    data = copy.deepcopy(original)
    rng = random.Random(seed)
    s = data["subject"]
    n = len(s["elements"])
    old_at_new = list(range(n))
    rng.shuffle(old_at_new)
    new_at_old = tuple(old_at_new.index(i) for i in range(n))
    labels = set(s["elements"]) | set(s["operations"]) | set(s["relations"])
    for field in ("families", "profiles", "tasks", "laws"):
        labels.update(row["name"] for row in data[field])
    for f in data["families"]:
        for p in f["primitives"]:
            labels.add(p["name"])
            labels.update(p["resources"])
    for p in data["profiles"]:
        labels.update(p["weights"])
        labels.update(p["sequential_weights"])
    permutation = list(range(len(labels)))
    rng.shuffle(permutation)
    names = {old: f"q{seed}_{j}" for old, j in zip(sorted(labels), permutation)}
    def renamed_dict(mapping):
        return {names[label]: value for label, value in mapping.items()}
    def rename_list(seq):
        return [names[x] for x in seq]
    def transport_table(row, operation=False):
        arity = row["arity"]
        old_values = dict(zip(itertools.product(range(n), repeat=arity), row["table"]))
        row["table"] = []
        for args in itertools.product(old_at_new, repeat=arity):
            value = old_values[args]
            row["table"].append(new_at_old[value] if operation else value)
    s["elements"] = [names[s["elements"][old]] for old in old_at_new]
    for category in ("operations", "relations"):
        for table in s[category].values():
            transport_table(table, category == "operations")
        s[category] = renamed_dict(s[category])
    for t in data["tasks"]:
        transport_table(t)
        for field in ("required_operations", "required_relations"):
            t[field] = rename_list(t[field])
    for f in data["families"]:
        f["operations"], f["relations"] = renamed_dict(f["operations"]), renamed_dict(f["relations"])
        f["cues"] = rename_list(f["cues"])
        for p in f["primitives"]:
            p["name"] = names[p["name"]]
            p["resources"] = renamed_dict(p["resources"])
        rng.shuffle(f["primitives"])
        for axis in f["axes"]:
            rng.shuffle(axis)
    def rename_term(term):
        if term[0] == "var":
            return term
        return ["call", names[term[1]], *(rename_term(t) for t in term[2:])]
    for law in data["laws"]:
        law["lhs"], law["rhs"] = rename_term(law["lhs"]), rename_term(law["rhs"])
    for p in data["profiles"]:
        for field in ("weights", "sequential_weights"):
            p[field] = renamed_dict(p[field])
        if "enabled_primitives" in p:
            p["enabled_primitives"] = rename_list(p["enabled_primitives"])
        if "observations" in p:
            p["observations"] = renamed_dict(p["observations"])
    for field in ("families", "profiles", "tasks", "laws"):
        for row in data[field]:
            row["name"] = names[row["name"]]
        rng.shuffle(data[field])
    return data, {new: old for old, new in names.items()}, new_at_old


def invariants(specification, result, old_names, new_at_old):
    """Use original source indices, actual points and symbol labels as semantic keys."""
    def name(label):
        return old_names.get(label, label)
    def names(seq):
        return frozenset(map(name, seq))
    cs, links = result["candidates"], result["links"]
    domains = result["enumeration"]["family_domains"]
    keys = {}
    by_id = {}
    for c in cs:
        by_id[c["id"]] = c
        points = domains[c["family"]]
        keys[c["id"]] = ("single", name(c["family"]), tuple(tuple(points[c["map"][i]]) for i in new_at_old))
    for link in links:
        by_id[link["id"]] = link
        keys[link["id"]] = ("linked", keys[link["left"]], keys[link["right"]])
    def ids(seq):
        return frozenset(keys[i] for i in seq)
    def partition(part):
        return frozenset(frozenset(i for i, j in enumerate(new_at_old) if part[j] == b) for b in set(part))
    single_traits = {keys[c["id"]]: (partition(c["kernel"]), names(c["preserved_operations"]),
                                     names(c["preserved_relations"]), names(c["absorbed_laws"]),
                                     c["absorbed_law_tier"], c["dimension"], c["cue_warrant"]) for c in cs}
    pair_traits = {}
    for link in links:
        left, right = (domains[by_id[link[k]]["family"]] for k in ("left", "right"))
        fs = frozenset((tuple(left[i]), tuple(right[j])) for i, j in link["forward"])
        bs = frozenset((tuple(right[i]), tuple(left[j])) for i, j in link["backward"])
        pair_traits[keys[link["id"]]] = (fs, bs, partition(link["kernel"]), names(link["absorbed_laws"]),
                                         link["absorbed_law_tier"], link["dimension"], link["cue_warrant"])
    quotients = {}
    for q in result["quotients"]:
        quotients[names(q["tasks"])] = (partition(q["partition"]), tuple(map(partition, q["refinement_trace"])))

    n = len(new_at_old)
    task_arities = {t["name"]: t["arity"] for t in specification["tasks"]}
    families = {f["name"]: f for f in specification["families"]}
    def world_index(xs):
        index = 0
        for x in xs:
            index = index * n + new_at_old[x]
        return index
    arity_indices = {r: tuple(world_index(xs) for xs in itertools.product(range(n), repeat=r))
                     for r in set(task_arities.values())}
    def normalize_certificate(cert, world_indices, views):
        def world_set(mask):
            return frozenset(i for i, j in enumerate(world_indices) if mask & (1 << j))
        actions = {}
        for action in cert["actions"]:
            view, primitive, positions = action["id"].split(":")
            primitive_idx = int(primitive[1:])
            primitive_name = families[views[int(view[1:])]["family"]]["primitives"][primitive_idx]["name"]
            key = (view, name(primitive_name), positions)
            actions[key] = (action["cost"], frozenset(world_set(b) for b in action["blocks"]))
        # Several optimal policies may attain the same subset cost.
        states = {(world_set(s["mask"]), s["view"]): s["cost"] for s in cert["states"]}
        return (actions, states, world_set(cert["root_mask"]), cert["root_view"], cert["overhead"])
    evals = {}
    for e in result["evaluations"]:
        record = by_id[e["id"]]
        views = ([record] if e["kind"] == "single" else [by_id[record[k]] for k in ("left", "right")])
        ws = arity_indices[task_arities[e["task"]]]
        traits = tuple(e[k] for k in ("kind", "C_P", "C_seq", "task_soundness", "operational_soundness",
                                      "primitive_adequacy", "kernel_adequacy", "cue_warrant", "within_budget"))
        certs = tuple(normalize_certificate(e[k], ws, views) for k in ("certificate_P", "certificate_seq"))
        evals[keys[e["id"]], name(e["task"]), name(e["profile"])] = (traits, certs)
    frontiers = {(name(f["task"]), name(f["profile"])):
                 tuple(ids(f[k]) for k in ("members", "single_members", "budget_members", "single_budget_members"))
                 for f in result["frontiers"]}
    briefs = {}
    for b in result["briefs"]:
        scores = {keys[s["id"]]: (s["kind"], s["sound"], s["cue_warrant"], s["worst_cost"]) for s in b["scores"]}
        wins = {keys[s["id"]]: (s["single_lower_bound"], s["linked_cost"])
                for s in b["linked_strictly_better_than_all_singles"]}
        briefs[name(b["profile"])] = (names(b["tasks"]), scores, ids(b["frontier"]), wins)
    obs = {(name(o["task"]), name(o["profile"])):
           (o["budget"], names(o["empty_families"]),
            frozenset((keys[row["id"]], row["reason"], row["lower_bound"]) for row in o["coverage"]))
           for o in result["obstructions"]}
    comparison = result["comparisons"]
    shifts = set()
    for c in comparison["task_shifts"]:
        pair = frozenset((name(c[k+"_task"]), ids(c[k+"_frontier"])) for k in ("from", "to"))
        shifts.add((name(c["profile"]), pair, ids(c["common"])))
    flips = set()
    for c in comparison["modality_flips"]:
        pa, pb = (name(c["profile_"+k]) for k in ("a", "b"))
        a, b = keys[c["a"]], keys[c["b"]]
        caa, cba, cab, cbb = c["costs"]
        flips.add((name(c["task"]), frozenset([(pa, a, b, caa, cba), (pb, b, a, cbb, cab)])))
    minima = {name(c["profile"]): (frozenset((name(t), amount, ids(group)) for t, amount, group in
                                              zip(c["tasks"], c["minimum_costs"], c["minimizers"])), ids(c["common"]))
              for c in comparison["no_single_winner"]}
    return {"candidate_traits": single_traits, "linked_traits": pair_traits, "quotients": quotients,
            "evaluations": evals, "frontiers": frontiers, "briefs": briefs, "obstructions": obs,
            "task_shifts": shifts, "modality_flips": flips, "minimum_costs": minima}


class RandomRelabelings(unittest.TestCase):
    def test_transport_all_probes(self):
        for path in sorted(PROBES.glob("*.json")):
            data, result = example(path.stem)
            canonical = invariants(data, result, {}, tuple(range(len(data["subject"]["elements"]))))
            for seed in (7, 31, 97, 167):
                with self.subTest(probe=path.stem, seed=seed):
                    moved, names, permutation = permute_spec(data, seed)
                    computed = invariants(moved, solve_checked(moved), names, permutation)
                    for field in canonical:
                        self.assertEqual(computed[field], canonical[field], field)


if __name__ == "__main__":
    unittest.main(verbosity=2)
