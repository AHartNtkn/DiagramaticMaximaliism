#!/usr/bin/env python3
"""Independent native verification for the committed affine-congruence case.

This checker imports no method modules, including native.py.  It checks the
public formula syntax against the four stated equations, then evaluates those
equations directly in two independent elementary forms: equalities of bits
and integer sums reduced modulo two.  It evaluates every nonempty subfamily.

Run:
  python3 check_native.py --out native_checks.json
"""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path


IDS = ("C0", "C1", "C2", "C3")
VARS = ("x0", "x1", "x2", "x3")
ASSIGNMENTS = tuple(product((0, 1), repeat=4))
QUERIES = tuple(q for size in range(1, 5) for q in combinations(range(4), size))


def expected_formulas(final_constant):
    constants = (0, 0, 0, final_constant)
    return [
        {
            "id": IDS[i],
            "formula": [
                "eq",
                ["mod", ["add", ["var", VARS[i]], ["var", VARS[(i + 1) % 4]]], 2],
                constants[i],
            ],
        }
        for i in range(4)
    ]


def direct_truth(values, final_constant):
    x0, x1, x2, x3 = values
    return (
        x0 == x1,
        x1 == x2,
        x2 == x3,
        (x3 == x0) if final_constant == 0 else (x3 != x0),
    )


def modular_truth(values, final_constant):
    constants = (0, 0, 0, final_constant)
    return tuple(
        (values[i] + values[(i + 1) % 4]) % 2 == constants[i]
        for i in range(4)
    )


def verify_packet(path, final_constant):
    packet = json.loads(path.read_text(encoding="utf-8"))
    assert list(packet["variables"]) == list(VARS)
    assert all(packet["variables"][v] == [0, 1] for v in VARS)
    assert packet["items"] == expected_formulas(final_constant)
    assert packet["goal"] == list(IDS)

    rows = []
    for values in ASSIGNMENTS:
        truth = direct_truth(values, final_constant)
        assert truth == modular_truth(values, final_constant)
        assert (sum(truth) % 2) == final_constant
        rows.append({"assignment": dict(zip(VARS, values)), "truth": dict(zip(IDS, truth))})

    predicate_sets = [
        frozenset(values for values in ASSIGNMENTS if direct_truth(values, final_constant)[i])
        for i in range(4)
    ]
    assert all(len(satisfying) == 8 for satisfying in predicate_sets)
    assert len(set(predicate_sets)) == 4

    facts = []
    for query in QUERIES:
        witnesses = [
            values for values in ASSIGNMENTS
            if all(direct_truth(values, final_constant)[i] for i in query)
        ]
        if len(query) < 4:
            assert len(witnesses) == 2 ** (4 - len(query))
        elif final_constant == 1:
            assert witnesses == []
        else:
            assert witnesses == [(0, 0, 0, 0), (1, 1, 1, 1)]
        facts.append({
            "query": [IDS[i] for i in query],
            "answer": bool(witnesses),
            "witness_count": len(witnesses),
            "witnesses": [dict(zip(VARS, values)) for values in witnesses],
        })

    maximal = [
        fact["query"] for fact in facts
        if fact["answer"] and not any(
            other["answer"] and set(fact["query"]) < set(other["query"])
            for other in facts
        )
    ]
    profiles = Counter(tuple(row["truth"][identifier] for identifier in IDS) for row in rows)
    assert len(profiles) == 8 and set(profiles.values()) == {2}
    return {
        "packet": path.name,
        "final_constant": final_constant,
        "assignment_count": len(ASSIGNMENTS),
        "native_queries_checked": len(QUERIES),
        "all_predicates_individually_satisfiable": True,
        "all_native_predicate_truth_sets_distinct": True,
        "every_proper_nonempty_subfamily_satisfiable": True,
        "maximal_satisfiable_subfamilies": maximal,
        "facts": facts,
        "assignment_truth_rows": rows,
        "exact_truth_profiles": [
            {"truth": dict(zip(IDS, profile)), "assignment_count": count}
            for profile, count in sorted(profiles.items())
        ],
    }


def run(public_directory):
    primary = verify_packet(public_directory / "primary.json", 1)
    changed = verify_packet(public_directory / "changed.json", 0)
    assert len(primary["maximal_satisfiable_subfamilies"]) == 4
    assert changed["maximal_satisfiable_subfamilies"] == [list(IDS)]

    differences = [
        before["query"]
        for before, after in zip(primary["facts"], changed["facts"])
        if before["answer"] != after["answer"]
    ]
    assert differences == [list(IDS)]

    explicit_triple_witnesses = {
        "C0": (0, 1, 1, 1),
        "C1": (0, 0, 1, 1),
        "C2": (0, 0, 0, 1),
        "C3": (0, 0, 0, 0),
    }
    for omitted, values in explicit_triple_witnesses.items():
        truth = dict(zip(IDS, direct_truth(values, 1)))
        assert truth[omitted] is False
        assert all(truth[identifier] for identifier in IDS if identifier != omitted)

    return {
        "verification": "all assertions passed",
        "method_modules_imported": [],
        "public_packets": [primary, changed],
        "total_assignments_checked": 32,
        "total_native_query_answers_checked": 30,
        "query_answers_changed_by_constant_change": differences,
        "primary_explicit_witnesses_when_one_equation_is_omitted": {
            omitted: dict(zip(VARS, values))
            for omitted, values in explicit_triple_witnesses.items()
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--public", type=Path, default=Path(__file__).resolve().parent.parent / "public")
    parser.add_argument("--out", type=Path)
    arguments = parser.parse_args()
    result = run(arguments.public)
    encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if arguments.out:
        arguments.out.write_text(encoded, encoding="utf-8")
    else:
        print(encoded, end="")
