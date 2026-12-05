#!/usr/bin/env python3
"""Independent verification in the original distance-function semantics.

No imports from make_native_inputs.py or from the diagram compiler are used.
Legality is checked on all ordered triples of the 3 x 3 distance matrix.
"""

from collections import deque
from hashlib import sha256
from itertools import product
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parent
NAMES = ("d_AB", "d_AC", "d_BC")
POINTS = range(3)
DOMAIN = (1, 2, 3)
FOCUS = (2, 3, 3)


def distance_matrix(t):
    ab, ac, bc = t
    return ((0, ab, ac), (ab, 0, bc), (ac, bc, 0))


def native_ultrametric(t):
    d = distance_matrix(t)
    return (
        all(d[p][q] >= 0 and ((d[p][q] == 0) == (p == q))
            for p, q in product(POINTS, repeat=2))
        and all(d[p][q] == d[q][p]
                for p, q in product(POINTS, repeat=2))
        and all(d[p][r] <= max(d[p][q], d[q][r])
                for p, q, r in product(POINTS, repeat=3))
    )


def native_one_distance_step(s, t):
    return native_ultrametric(s) and native_ultrametric(t) and sum(
        x != y for x, y in zip(s, t)
    ) == 1


def tuple_of_assignment(a):
    assert set(a) == set(NAMES)
    return tuple(int(a[n]) for n in NAMES)


def row_to_tuple(row):
    assert len(row) == 3
    return tuple(int(x) for x in row)


def all_routes(legal):
    routes = {FOCUS: [FOCUS]}
    pending = deque([FOCUS])
    while pending:
        s = pending.popleft()
        for t in sorted(legal):
            if t not in routes and native_one_distance_step(s, t):
                routes[t] = routes[s] + [t]
                pending.append(t)
    return routes


def completing(legal, pins):
    return sorted(t for t in legal if all(t[i] == value for i, value in pins.items()))


def encode(t):
    return list(t)


def main():
    seal = json.loads((ROOT / "SELECTION-COMMIT.json").read_text())
    for filename, digest in seal["files"].items():
        assert sha256((ROOT / filename).read_bytes()).hexdigest() == digest
    assert sha256((ROOT.parent / "METHOD-FREEZE.md").read_bytes()).hexdigest() == \
        seal["frozen_method_sha256"]

    all_assignments = tuple(product(DOMAIN, repeat=3))
    legal = {t for t in all_assignments if native_ultrametric(t)}
    assert len(all_assignments) == 27
    assert len(legal) == 12
    assert all(native_ultrametric(t) == (sum(x == max(t) for x in t) >= 2)
               for t in all_assignments)

    native_edges = {(s, t) for s in legal for t in legal
                    if native_one_distance_step(s, t)}
    assert len(native_edges) == 24
    assert all(max(s) == max(t) for s, t in native_edges)
    routes = all_routes(legal)
    reachable = set(routes)
    assert len(reachable) == 7
    assert reachable == {t for t in legal if max(t) == 3}
    assert all(native_one_distance_step(s, t)
               for route in routes.values() for s, t in zip(route, route[1:]))

    source_reports = {}
    for filename, variation_kind in (
        ("ultrametric-replacement.json", "valid_replacement"),
        ("ultrametric-steps.json", "native_steps"),
    ):
        source = json.loads((ROOT / filename).read_text())
        assert set(source) == {
            "name", "variables", "constraints", "focus", "variation", "device"
        }
        assert source["variables"] == [
            {"name": n, "values": ["1", "2", "3"]} for n in NAMES
        ]
        assert source["device"] == {"max_scope": 2, "allow_witness_ids": True}
        assert tuple_of_assignment(source["focus"]) == FOCUS
        assert len(source["constraints"]) == 1
        constraint = source["constraints"][0]
        assert constraint["scope"] == list(NAMES)
        rows = [row_to_tuple(t) for t in constraint["allowed"]]
        assert len(rows) == len(set(rows))
        assert set(rows) == legal
        assert source["variation"]["kind"] == variation_kind
        assert source["variation"]["editable"] == list(NAMES)
        if variation_kind == "native_steps":
            edges = [(tuple_of_assignment(e["from"]), tuple_of_assignment(e["to"]))
                     for e in source["variation"]["steps"]]
            assert len(edges) == len(set(edges))
            assert set(edges) == native_edges
        alternatives = reachable if variation_kind == "native_steps" else legal
        pin_counts = []
        for pin_pattern in product((None,) + DOMAIN, repeat=3):
            pins = {i: v for i, v in enumerate(pin_pattern) if v is not None}
            completions = completing(alternatives, pins)
            pin_counts.append({
                "pins": {NAMES[i]: v for i, v in pins.items()},
                "completions": [encode(t) for t in completions],
            })
        assert len(pin_counts) == 64
        source_reports[filename] = {
            "legal_count": len(legal),
            "alternative_count": len(alternatives),
            "alternatives": [encode(t) for t in sorted(alternatives)],
            "all_64_pin_contexts": pin_counts,
        }

    q1_replacement = completing(legal, {0: 1})
    q1_steps = completing(reachable, {0: 1})
    assert q1_replacement == [(1, 1, 1), (1, 2, 2), (1, 3, 3)]
    assert q1_steps == [(1, 3, 3)]
    assert completing(legal, {0: 1, 1: 2}) == [(1, 2, 2)]
    assert completing(reachable, {0: 1, 1: 2}) == []

    incompatible = (1, 2, 3)
    assert not native_ultrametric(incompatible)
    partial_witnesses = {(0, 1): (1, 2, 2),
                         (0, 2): (1, 3, 3),
                         (1, 2): (3, 2, 3)}
    for indices, witness in partial_witnesses.items():
        assert native_ultrametric(witness)
        assert all(witness[i] == incompatible[i] for i in indices)

    selected = (3, 1, 3)
    selected_route = [FOCUS, (3, 3, 3), selected]
    assert all(native_one_distance_step(s, t)
               for s, t in zip(selected_route, selected_route[1:]))
    target = (1, 2, 2)
    assert native_ultrametric(target) and target not in reachable
    interval = sorted(t for t in product(*[sorted({x, y}) for x, y in zip(FOCUS, target)])
                      if native_ultrametric(t))
    assert interval == [(1, 2, 2), (1, 3, 3), (2, 2, 2), (2, 3, 3)]
    atomic_patches = [((2, 3, 3), (2, 2, 2)), ((1, 3, 3), (1, 2, 2))]
    for s, t in atomic_patches:
        middle = [u for u in product(*[sorted({x, y}) for x, y in zip(s, t)])
                  if native_ultrametric(u) and u not in (s, t)]
        assert middle == []

    report = {
        "verified": True,
        "verification_method": "Full 3 by 3 distance matrices; all ordered point triples; no diagram compiler imports.",
        "coordinate_order": list(NAMES),
        "assignments_examined": 27,
        "legal_ultrametrics": [encode(t) for t in sorted(legal)],
        "legal_counts_by_diameter": {str(m): sum(max(t) == m for t in legal)
                                     for m in DOMAIN},
        "native_directed_step_count": len(native_edges),
        "every_native_step_preserves_diameter": True,
        "routes_from_focus": [{"target": encode(t), "path": [encode(s) for s in route]}
                              for t, route in sorted(routes.items())],
        "sources": source_reports,
        "reading_answers": {
            "d_AB_1_replacement": [encode(t) for t in q1_replacement],
            "d_AB_1_steps": [encode(t) for t in q1_steps],
            "d_AB_1_d_AC_2_replacement": [[1, 2, 2]],
            "d_AB_1_d_AC_2_steps": [],
            "illegal_joint_distances": [1, 2, 3],
            "failed_inequality": "d(B,C)=3 > max(d(B,A),d(A,C))=2",
            "partial_distance_witnesses": [
                {"prescribed_coordinates": [NAMES[i] for i in indices],
                 "native_witness": encode(witness)}
                for indices, witness in partial_witnesses.items()
            ],
            "selected_distance_function": encode(selected),
            "selected_closest_pair": ["A", "C"],
            "selected_route": [encode(t) for t in selected_route],
            "legal_but_step_unreachable_target": encode(target),
            "native_reason_for_unreachability": "Every permitted one-distance step preserves diameter 3; target diameter is 2.",
            "endpoint_value_interval_legal_metrics": [encode(t) for t in interval],
            "two_indivisible_distance_patches": [
                {"from": encode(s), "to": encode(t),
                 "changed_distances": [NAMES[i] for i in range(3) if s[i] != t[i]]}
                for s, t in atomic_patches
            ],
        },
    }
    output = ROOT / "native-verification.json"
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({
        "verified": True,
        "assignments": len(all_assignments),
        "legal_ultrametrics": len(legal),
        "native_directed_steps": len(native_edges),
        "step_reachable_from_focus": len(reachable),
        "pin_contexts_per_use": 64,
        "report": str(output),
    }, indent=2))


if __name__ == "__main__":
    main()
