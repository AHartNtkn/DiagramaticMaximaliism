#!/usr/bin/env python3
"""Exact finite context-partition synthesis. Python standard library.

The input has only element names, a multiplication table, and optional native
observations. No rendering, action, group name, predicates, or switch rule is
accepted. A certificate records the complete scalar and partition searches.

Product a*b is displayed by following b first and a second.
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path
from typing import Iterable


class MeteredRow(list):
    def __init__(self, values, owner):
        super().__init__(values)
        self.owner = owner

    def __getitem__(self, index):
        self.owner.reads += 1
        return super().__getitem__(index)


class MeteredTable(list):
    def __init__(self, rows):
        self.reads = 0
        super().__init__(MeteredRow(row, self) for row in rows)


def partitions(n: int) -> Iterable[tuple[int, ...]]:
    """Every equivalence on n indexed elements, as a restricted growth string."""
    if n == 0:
        yield ()
        return
    def grow(prefix: tuple[int, ...], maximum: int):
        if len(prefix) == n:
            yield prefix
        else:
            for value in range(maximum + 2):
                yield from grow(prefix + (value,), max(maximum, value))
    yield from grow((0,), 0)


def validate(spec: dict) -> tuple[list[str], list[list[int]], int, list[tuple[int, int]]]:
    if set(spec) - {"elements", "multiplication", "observations"}:
        raise ValueError("Only native elements, multiplication, observations are accepted")
    names, table = spec["elements"], spec["multiplication"]
    n = len(names)
    if n == 0 or len(set(names)) != n or not all(isinstance(x, str) for x in names):
        raise ValueError("Need a nonempty set of distinct string element names")
    if len(table) != n or any(len(row) != n for row in table):
        raise ValueError("Multiplication must be a square table")
    if any(type(x) is not int or not 0 <= x < n for row in table for x in row):
        raise ValueError("Table entries must be native element indices")
    table = MeteredTable(table)
    identities = [e for e in range(n)
                  if all(table[e][a] == a == table[a][e] for a in range(n))]
    if len(identities) != 1:
        raise ValueError("This construction requires a monoid identity")
    for a, b, c in itertools.product(range(n), repeat=3):
        if table[table[a][b]][c] != table[a][table[b][c]]:
            raise ValueError(f"Associativity fails at {(a, b, c)}")
    observations = spec.get("observations", [list(range(n))])
    if any(len(o) != n for o in observations):
        raise ValueError("Each observation must give one answer per native value")
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)
             if any(o[a] != o[b] for o in observations)]
    return names, table, identities[0], pairs


def cover_mask(signatures: list | tuple, pairs: list[tuple[int, int]]) -> int:
    return sum(1 << i for i, (a, b) in enumerate(pairs)
               if signatures[a] != signatures[b])


def minimum_cover(candidates: list[dict], full: int) -> dict:
    """Exact weighted set cover; keep one lexicographic optimal witness."""
    dp: dict[int, tuple[int, tuple[int, ...]]] = {0: (0, ())}
    transitions = 0
    for i, candidate in enumerate(candidates):
        previous = list(dp.items())
        for covered, (cost, family) in previous:
            transitions += 1
            enlarged = covered | candidate["cover"]
            if enlarged == covered:
                continue
            new_cost = cost + candidate["weight"]
            current = dp.get(enlarged)
            proposal = (new_cost, family + (i,))
            if current is None or proposal < current:
                dp[enlarged] = proposal
    answer = dp.get(full)
    return {"minimum": answer[0] if answer else None,
            "families": [list(answer[1])] if answer else [],
            "reachable_cover_masks": len(dp), "cover_transitions": transitions}


def scalar_search(table: list[list[int]], pairs: list[tuple[int, int]]) -> dict:
    n, full = len(table), (1 << len(pairs)) - 1
    grouped: dict[tuple[int, ...], list[int]] = {
        truth: [] for truth in itertools.product((0, 1), repeat=4)}
    rejected = []
    for mask in range(1, (1 << n) - 1):
        bits = [(mask >> a) & 1 for a in range(n)]
        fibers: dict[int, dict[int, tuple[int, int]]] = {i: {} for i in range(4)}
        for a, b in itertools.product(range(n), repeat=2):
            code = 2 * bits[a] + bits[b]
            output = bits[table[a][b]]
            fibers[code].setdefault(output, (a, b))
        conflict = next((key for key, values in fibers.items() if len(values) > 1), None)
        if conflict is None:
            truth = tuple(next(iter(fibers[key])) for key in range(4))
            grouped[truth].append(mask)
        else:
            rejected.append({"predicate_mask": mask, "input_bits": [conflict // 2, conflict % 2],
                             "opposite_output_witnesses": [list(fibers[conflict][z]) for z in (0, 1)]})
    entries, choices, initial_choices = [], [], []
    for truth, masks in grouped.items():
        candidates = [{"weight": 1, "cover": cover_mask(
            [(mask >> a) & 1 for a in range(n)], pairs)} for mask in masks]
        optimum = minimum_cover(candidates, full)
        best_cover = 0
        for candidate in candidates:
            best_cover |= candidate["cover"]
        strongest = minimum_cover(candidates, best_cover)
        basis_masks = [[masks[i] for i in family] for family in optimum["families"]]
        strongest_bases = [[masks[i] for i in family] for family in strongest["families"]]
        collectively = [tuple((mask >> a) & 1 for mask in masks) for a in range(n)]
        blocks: dict[tuple[int, ...], list[int]] = {}
        for a, signature in enumerate(collectively):
            blocks.setdefault(signature, []).append(a)
        entry = {"truth": list(truth), "predicates": masks,
                 "joint_blocks": list(blocks.values()),
                 "minimum_bits": optimum["minimum"], "minimum_bases": basis_masks,
                 "strongest_coverage": best_cover,
                 "strongest_minimum_bases": strongest_bases,
                 "unseparated_required_pairs": [[a, b] for a, b in pairs
                                                if collectively[a] == collectively[b]],
                 "cover_transitions": optimum["cover_transitions"] + strongest["cover_transitions"]}
        entries.append(entry)
        for basis in strongest_bases:
            initial_choices.append((-best_cover.bit_count(), len(basis), truth, tuple(basis)))
        if optimum["minimum"] is not None:
            for basis in basis_masks:
                choices.append((optimum["minimum"], truth, tuple(basis)))
    choices.sort()
    selected = None
    if choices:
        count, truth, basis = choices[0]
        selected = {"bits": count, "truth": list(truth), "basis": list(basis),
                    "codes": [[(mask >> a) & 1 for mask in basis] for a in range(n)]}
    initial_choices.sort()
    _, count, truth, basis = initial_choices[0]
    initial = {"bits": count, "truth": list(truth), "basis": list(basis),
               "codes": [[(mask >> a) & 1 for mask in basis] for a in range(n)]}
    return {"selected": selected, "initial": initial, "signatures": entries, "rejections": rejected,
            "predicate_candidates": (1 << n) - 2,
            "native_multiplication_evaluations": ((1 << n) - 2) * n * n,
            "cover_transitions": sum(e["cover_transitions"] for e in entries)}


def quotient_profile(table: list[list[int]], partition: tuple[int, ...]) -> list[tuple[int, ...]] | None:
    n, k = len(table), max(partition) + 1
    action: list[tuple[int, ...]] = []
    stable = True
    for a in range(n):
        row = [-1] * k
        for x in range(n):
            source, target = partition[x], partition[table[a][x]]
            if row[source] != -1 and row[source] != target:
                stable = False
            row[source] = target
        action.append(tuple(row))
    return action if stable else None


def profile_search(table: list[list[int]], pairs: list[tuple[int, int]], known: list[dict] | None = None) -> dict:
    n, full = len(table), (1 << len(pairs)) - 1
    candidates = []
    count = 0
    for partition in partitions(n) if known is None else ():
        count += 1
        action = quotient_profile(table, partition)
        if action is None:
            continue
        k = max(partition) + 1
        right_stable = all(partition[table[x][a]] == partition[table[y][a]]
                           for a, x, y in itertools.product(range(n), repeat=3)
                           if partition[x] == partition[y])
        candidates.append({"partition": list(partition), "weight": k,
                           "blocks": [[x for x in range(n) if partition[x] == j] for j in range(k)],
                           "maps": [list(f) for f in action],
                           "right_stable": right_stable,
                           "cover": cover_mask(action, pairs)})
    if known is not None:
        candidates = [dict(candidate, cover=cover_mask(candidate["maps"], pairs)) for candidate in known]
    useful = [c for c in candidates if c["cover"]]
    optimum = minimum_cover(useful, full)
    if optimum["minimum"] is None:
        raise AssertionError("The discrete context partition must suffice")
    chosen_indices = optimum["families"][0]
    chosen = [useful[i] for i in chosen_indices]
    maps = [[] for _ in range(n)]
    ports, offset = [], 0
    for j, quotient in enumerate(chosen):
        for a in range(n):
            maps[a].extend(offset + z for z in quotient["maps"][a])
        for block in quotient["blocks"]:
            ports.append({"partition_copy": j, "native_contexts": block})
        offset += quotient["weight"]
    return {"minimum_ports": optimum["minimum"],
            "selected_partitions": [q["partition"] for q in chosen],
            "selected_blocks": [q["blocks"] for q in chosen],
            "ports": ports, "maps": maps,
            "relations": [[[i, f[i]] for i in range(len(f))] for f in maps],
            "minimum_partition_families_returned": [[useful[i]["partition"] for i in fam]
                                                    for fam in optimum["families"]],
            "tie_policy": "one lexicographic optimal witness; no uniqueness claim",
            "all_left_stable_partitions": candidates,
            "partitions_examined": count,
            "stable_partitions": len(candidates),
            "native_multiplication_evaluations": count * n * n,
            "cover_transitions": optimum["cover_transitions"],
            "reachable_cover_masks": optimum["reachable_cover_masks"]}


def compose(f: list[int], g: list[int]) -> list[int]:
    return [f[g[i]] for i in range(len(g))]


def synthesize(spec: dict) -> dict:
    names, table, identity, pairs = validate(spec)
    validation_reads = table.reads
    scalar = scalar_search(table, pairs)
    scalar_reads = table.reads - validation_reads
    profiles = profile_search(table, pairs)
    profile_reads = table.reads - validation_reads - scalar_reads
    maps, n = profiles["maps"], len(names)
    assert maps[identity] == list(range(profiles["minimum_ports"]))
    for a, b in itertools.product(range(n), repeat=2):
        assert compose(maps[a], maps[b]) == maps[table[a][b]]
    assert all(maps[a] != maps[b] for a, b in pairs)
    selected = scalar["selected"]
    if selected is not None:
        for a, b in itertools.product(range(n), repeat=2):
            assert [selected["truth"][2*x+y] for x, y in zip(selected["codes"][a], selected["codes"][b])] == selected["codes"][table[a][b]]
    initial = scalar["initial"]
    residual_pairs = [(a, b) for a, b in pairs if initial["codes"][a] == initial["codes"][b]]
    repair = profile_search(table, residual_pairs, profiles["all_left_stable_partitions"])
    remaining_pairs = [(a, b) for a, b in pairs if repair["maps"][a] == repair["maps"][b]]
    candidates = [{"weight": 1, "cover": cover_mask([(mask >> a) & 1 for a in range(n)], remaining_pairs)}
                  for mask in initial["basis"]]
    retention = minimum_cover(candidates, (1 << len(remaining_pairs)) - 1)
    assert retention["minimum"] is not None
    retained = [initial["basis"][i] for i in retention["families"][0]]
    repair["residual_required_pairs"] = residual_pairs
    repair["initial_bits"] = initial["bits"]
    repair["retained_bits"] = len(retained)
    repair["retained_basis"] = retained
    repair["truth"] = initial["truth"]
    repair["codes"] = [[(mask >> a) & 1 for mask in retained] for a in range(n)]
    repair["scalar_retention_cover_transitions"] = retention["cover_transitions"]
    for a, b in itertools.product(range(n), repeat=2):
        assert compose(repair["maps"][a], repair["maps"][b]) == repair["maps"][table[a][b]]
        assert [repair["truth"][2*x+y] for x, y in zip(repair["codes"][a], repair["codes"][b])] == repair["codes"][table[a][b]]
    assert all((repair["maps"][a], repair["codes"][a]) != (repair["maps"][b], repair["codes"][b]) for a, b in pairs)
    group = all(any(table[a][b] == identity == table[b][a] for b in range(n)) for a in range(n))
    selected_kind = ("hybrid" if repair["minimum_ports"] and retained else
                     "incidence" if repair["minimum_ports"] else "scalar")
    return {"schema": "finite-monoid-context-profiles-v1", "elements": names,
            "identity": identity, "is_group": group, "required_pairs": pairs,
            "policy": "maximize original scalar pair distinctions, repair only residual pairs by minimum context profiles, discard redundant scalar sites",
            "selected_kind": selected_kind,
            "scalar": scalar, "profiles": profiles, "repair": repair,
            "design_table_reads": {"input_entries": n*n, "validation": validation_reads,
                                   "scalar_search": scalar_reads, "context_search": profile_reads,
                                   "certificate_checks_and_group_audit": table.reads-validation_reads-scalar_reads-profile_reads,
                                   "total_after_input_loading": table.reads},
            "validation": {"associativity_triples": n**3, "profile_product_equations": n*n,
                           "all_required_pairs_separated": True}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = synthesize(json.loads(args.input.read_text()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"output": str(args.output), "selected_kind": result["selected_kind"],
                      "scalar_bits": result["scalar"]["selected"]["bits"] if result["scalar"]["selected"] else None,
                      "context_ports": result["profiles"]["minimum_ports"]}))


if __name__ == "__main__":
    main()
