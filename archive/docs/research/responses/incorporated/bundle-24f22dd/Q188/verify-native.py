#!/usr/bin/env python3
"""Independent exact checker for the Q188 spanning-tree construction.

Run: python3 verify-native.py
Optionally: python3 verify-native.py --cases native-cases.json
Only the Python standard library is required. This does not import the producer.
"""
from __future__ import annotations
import argparse
from collections import Counter, deque
from itertools import combinations
import json
from pathlib import Path

VERTICES = tuple("ABCDE")
EDGES = ("AB", "BC", "CD", "DE", "AC", "BD", "CE", "AE")
ALL = (1 << len(EDGES)) - 1
INITIAL = 15


def edge_names(mask: int) -> list[str]:
    return [name for i, name in enumerate(EDGES) if mask & (1 << i)]


def is_tree(mask: int) -> bool:
    if type(mask) is not int or mask < 0 or mask > ALL:
        return False
    names = edge_names(mask)
    if len(names) != len(VERTICES) - 1:
        return False
    reached = {VERTICES[0]}
    while True:
        expanded = reached | {
            b if a in reached else a
            for a, b in names if a in reached or b in reached
        }
        if expanded == reached:
            return len(reached) == len(VERTICES)
        reached = expanded


def legal(mask: int, required: int = 0, forbidden: int = 0) -> bool:
    return is_tree(mask) and mask & required == required and not mask & forbidden


TREES = tuple(mask for mask in range(ALL + 1) if is_tree(mask))


def all_subsets(mask: int):
    subset = mask
    while True:
        yield subset
        if subset == 0:
            return
        subset = (subset - 1) & mask


def minimal_outcomes(start: int, desired: int, required: int = 0,
                     forbidden: int = 0) -> list[int]:
    """Complete predicate search; no tree-exchange rule is used here."""
    candidates = [target for target in TREES
                  if legal(target, required, forbidden) and target & desired]
    differences = [(target, start ^ target) for target in candidates]
    return sorted(target for target, support in differences
                  if not any(smaller != support and smaller & support == smaller
                             for _, smaller in differences))


def path_edges(start: int, source: str, destination: str) -> list[str]:
    """Native graph traversal, separate from the outcome enumerator."""
    adjacency = {v: [] for v in VERTICES}
    for name in edge_names(start):
        a, b = name
        adjacency[a].append((b, name))
        adjacency[b].append((a, name))
    todo = deque([(source, [])])
    visited = {source}
    while todo:
        v, route = todo.popleft()
        if v == destination:
            return route
        for w, edge in adjacency[v]:
            if w not in visited:
                visited.add(w)
                todo.append((w, route + [edge]))
    raise AssertionError("A tree must connect the requested endpoints")


def exchange_outcomes(start: int, edge_index: int,
                      required: int = 0, forbidden: int = 0) -> list[int]:
    desired = 1 << edge_index
    a, b = EDGES[edge_index]
    return sorted(target for name in path_edges(start, a, b)
                  if legal(target := (start | desired) & ~(1 << EDGES.index(name)),
                           required, forbidden))


def shortest_exchange_distance(start: int, target: int) -> int:
    seen = {start}
    todo = deque([(start, 0)])
    while todo:
        current, distance = todo.popleft()
        if current == target:
            return distance
        for i, _ in enumerate(EDGES):
            if not current & (1 << i):
                for nxt in exchange_outcomes(current, i):
                    if nxt not in seen:
                        seen.add(nxt)
                        todo.append((nxt, distance + 1))
    raise AssertionError("Exchange graph is disconnected")


def verify() -> tuple[dict, list]:
    cases = []
    histogram = Counter()
    baseline_choices = 0
    exact_choices = 0
    baseline_pairs = 0
    policy_pairs = 0
    impossible = 0
    for start in TREES:
        absent = ALL ^ start
        for i, name in enumerate(EDGES):
            desired = 1 << i
            if start & desired:
                continue
            basic = minimal_outcomes(start, desired)
            assert basic == exchange_outcomes(start, i)
            assert all((start ^ end).bit_count() == 2 for end in basic)
            cycle = path_edges(start, *name) + [name]
            histogram[len(cycle)] += 1
            baseline_pairs += 1
            baseline_choices += len(basic)
            for required in all_subsets(start):
                for forbidden in all_subsets(absent):
                    assert legal(start, required, forbidden)
                    expected = minimal_outcomes(start, desired, required, forbidden)
                    derived = exchange_outcomes(start, i, required, forbidden)
                    assert expected == derived, (start, name, required, forbidden)
                    for end in derived:
                        assert legal(end, required, forbidden)
                        assert end & desired
                        assert (start ^ end).bit_count() == 2
                    policy_pairs += 1
                    exact_choices += len(derived)
                    impossible += not derived
                    cases.append([start, required, forbidden, name, expected])
    distances = Counter()
    for start in TREES:
        for target in TREES:
            distance = shortest_exchange_distance(start, target)
            expected = (target & ~start).bit_count()
            assert distance == expected
            distances[distance] += 1
    report = {
        "status": "PASS",
        "all_edge_subsets_checked": ALL + 1,
        "spanning_trees": len(TREES),
        "spanning_trees_containing_AE": sum(bool(t & 128) for t in TREES),
        "baseline_state_intent_pairs": baseline_pairs,
        "baseline_legal_exchanges": baseline_choices,
        "derived_cycle_lengths": dict(sorted(histogram.items())),
        "all_valid_required_forbidden_policies_state_intent_pairs": policy_pairs,
        "legal_exchanges_across_policies": exact_choices,
        "impossible_state_policy_intents": impossible,
        "ordered_start_target_pairs": len(TREES) ** 2,
        "minimum_gesture_distances": dict(sorted(distances.items())),
        "initial_AE_minimal_outcomes": [edge_names(t) for t in minimal_outcomes(15, 128)],
        "coverage": "Every state of the fixed graph; every compatible required/forbidden edge policy; every missing desired edge."
    }
    return report, cases


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report, cases = verify()
    if args.cases:
        args.cases.write_text(json.dumps(cases, separators=(",", ":")) + "\n")
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
