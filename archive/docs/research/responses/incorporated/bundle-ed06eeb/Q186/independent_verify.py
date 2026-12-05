#!/usr/bin/env python3
"""Independent finite checks for Q186; Python 3 standard library only.

This module does not import the synthesis program.  It independently constructs
the native multiplication tables and checks all products of all actions found.

Conventions:
  * A function on {0,...,k-1} is a tuple t with t[x] equal to its value at x.
  * compose(f, g) is f after g, so compose(f, g)[x] = f[g[x]].
  * Truth tables have entries f(0,0), f(0,1), f(1,0), f(1,1).
  * S3 and C6 labels are b*3+i for (i,b) in Z/3 x Z/2.
  * M4 labels are identity, swap, reset-to-0, reset-to-1.

Run:
    python3 independent_verify.py
    python3 independent_verify.py --json independent_verification.json
"""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path
from typing import Iterable, Sequence

Function = tuple[int, ...]
Table = tuple[tuple[int, ...], ...]


def compose(f: Function, g: Function) -> Function:
    return tuple(f[g[x]] for x in range(len(g)))


def identity(k: int) -> Function:
    return tuple(range(k))


def power(f: Function, exponent: int) -> Function:
    ans = identity(len(f))
    for _ in range(exponent):
        ans = compose(ans, f)
    return ans


def function_order(f: Function) -> int:
    """Return the order of a permutation, with no group-library dependency."""
    if sorted(f) != list(range(len(f))):
        raise ValueError("function_order requires a permutation")
    ans = f
    n = 1
    while ans != identity(len(f)):
        ans = compose(ans, f)
        n += 1
    return n


def semidirect_table(twist: bool) -> Table:
    rows = []
    for a in range(6):
        i, b = a % 3, a // 3
        row = []
        for d in range(6):
            j, c = d % 3, d // 3
            sign = -1 if twist and b else 1
            row.append(3 * (b ^ c) + (i + sign * j) % 3)
        rows.append(tuple(row))
    return tuple(rows)


def m4_table() -> Table:
    native_functions = ((0, 1), (1, 0), (0, 0), (1, 1))
    return tuple(
        tuple(native_functions.index(compose(f, g)) for g in native_functions)
        for f in native_functions
    )


def fixtures() -> dict[str, Table]:
    return {
        "S3": semidirect_table(True),
        "C6": semidirect_table(False),
        "M4": m4_table(),
        "V4": tuple(tuple(a ^ b for b in range(4)) for a in range(4)),
    }


def verify_native_table(table: Table) -> dict:
    n = len(table)
    assert all(len(row) == n for row in table)
    assert all(0 <= value < n for row in table for value in row)
    assert all(table[0][a] == a == table[a][0] for a in range(n))
    assert all(
        table[table[a][b]][c] == table[a][table[b][c]]
        for a in range(n)
        for b in range(n)
        for c in range(n)
    )
    units = [
        a
        for a in range(n)
        if any(table[a][b] == 0 == table[b][a] for b in range(n))
    ]
    return {
        "order": n,
        "identity": 0,
        "associative": True,
        "units": units,
        "table": table,
    }


def induced_blocks(predicates: Sequence[Function], n: int) -> list[list[int]]:
    block_map: dict[tuple[int, ...], list[int]] = {}
    for a in range(n):
        signature = tuple(p[a] for p in predicates)
        block_map.setdefault(signature, []).append(a)
    return sorted(block_map.values(), key=lambda values: values[0])


def smallest_faithful_subfamily(
    predicates: Sequence[Function], n: int
) -> list[Function] | None:
    for size in range(len(predicates) + 1):
        for subset in itertools.combinations(predicates, size):
            if len(induced_blocks(subset, n)) == n:
                return list(subset)
    return None


def all_scalar_evidence(table: Table) -> list[dict]:
    n = len(table)
    evidence = []
    for truth in itertools.product((0, 1), repeat=4):
        predicates = [
            p
            for p in itertools.product((0, 1), repeat=n)
            if all(
                p[table[a][b]] == truth[2 * p[a] + p[b]]
                for a in range(n)
                for b in range(n)
            )
        ]
        nonconstant = [p for p in predicates if len(set(p)) > 1]
        faithful = smallest_faithful_subfamily(nonconstant, n)
        evidence.append(
            {
                "truth": truth,
                "all_homomorphisms": predicates,
                "nonconstant_homomorphisms": nonconstant,
                "joint_distinction_blocks": induced_blocks(predicates, n),
                "minimum_faithful_bits": None if faithful is None else len(faithful),
                "minimum_faithful_family": faithful,
            }
        )
    return evidence


def check_action(table: Table, action: Sequence[Function]) -> bool:
    k = len(action[0])
    if len(action) != len(table) or action[0] != identity(k):
        return False
    return all(
        action[table[a][b]] == compose(action[a], action[b])
        for a in range(len(table))
        for b in range(len(table))
    )


def faithful(action: Sequence[Function]) -> bool:
    return len(set(action)) == len(action)


def action_summary(table: Table, degree: int, actions: Iterable[Sequence[Function]]) -> dict:
    accepted = []
    faithful_actions = []
    for action in actions:
        if check_action(table, action):
            action_tuple = tuple(action)
            accepted.append(action_tuple)
            if faithful(action_tuple):
                faithful_actions.append(action_tuple)
    assert len(set(accepted)) == len(accepted)
    return {
        "degree": degree,
        "all_unital_homomorphisms": len(accepted),
        "faithful_homomorphisms": len(faithful_actions),
        "example_faithful_action": faithful_actions[0] if faithful_actions else None,
        "native_product_equations_checked_on_accepted_actions": len(accepted) * len(table) ** 2,
    }


def all_s3_actions(table: Table, k: int) -> dict:
    """Exhaustive by generators r=(1,0), s=(0,1) of S3.

    Every action sends r and s to permutations satisfying r^3=s^2=e and
    s*r*s=r^2.  Those equations suffice, and all 36 product equations are
    nevertheless checked independently by action_summary.
    """
    permutations = tuple(itertools.permutations(range(k)))

    def candidates() -> Iterable[tuple[Function, ...]]:
        for r in permutations:
            if power(r, 3) != identity(k):
                continue
            for s in permutations:
                if power(s, 2) != identity(k):
                    continue
                if compose(compose(s, r), s) != power(r, 2):
                    continue
                yield tuple(compose(power(r, i), power(s, b)) for b in range(2) for i in range(3))

    return action_summary(table, k, candidates())


def all_c6_actions(table: Table, k: int) -> dict:
    """Exhaustive because h=(1,1), label 4, generates C6.

    Label b*3+i equals h^t for the unique t in [0,5] with
    t mod 3 = i and t mod 2 = b.
    """
    exponent_of_label = tuple(next(t for t in range(6) if t % 3 == a % 3 and t % 2 == a // 3) for a in range(6))

    def candidates() -> Iterable[tuple[Function, ...]]:
        for h in itertools.permutations(range(k)):
            if power(h, 6) == identity(k):
                yield tuple(power(h, t) for t in exponent_of_label)

    summary = action_summary(table, k, candidates())
    summary["permutations_of_order_six"] = sum(
        function_order(p) == 6 for p in itertools.permutations(range(k))
    )
    assert summary["faithful_homomorphisms"] == summary["permutations_of_order_six"]
    return summary


def all_m4_actions(table: Table, k: int) -> dict:
    """Enumerate every assignment of nonidentity elements into End(k)."""
    transformations = tuple(itertools.product(range(k), repeat=k))
    candidates = (
        (identity(k),) + images
        for images in itertools.product(transformations, repeat=len(table) - 1)
    )
    summary = action_summary(table, k, candidates)
    summary["assignments_examined"] = len(transformations) ** (len(table) - 1)
    return summary


def run_verification() -> dict:
    tables = fixtures()
    native = {name: verify_native_table(table) for name, table in tables.items()}
    scalar = {name: all_scalar_evidence(table) for name, table in tables.items()}
    assert scalar["S3"] == scalar["C6"]

    expected_parity = (0, 0, 0, 1, 1, 1)
    parity_complement = tuple(1 - value for value in expected_parity)
    for name in ("S3", "C6"):
        actual = {
            tuple(p)
            for entry in scalar[name]
            for p in entry["nonconstant_homomorphisms"]
        }
        assert actual == {expected_parity, parity_complement}
        assert max(len(entry["joint_distinction_blocks"]) for entry in scalar[name]) == 2

    m4_nonconstant = {
        tuple(p)
        for entry in scalar["M4"]
        for p in entry["nonconstant_homomorphisms"]
    }
    assert m4_nonconstant == {(0, 0, 1, 1), (1, 1, 0, 0)}
    assert max(len(entry["joint_distinction_blocks"]) for entry in scalar["M4"]) == 2

    v4_minimum = min(
        entry["minimum_faithful_bits"]
        for entry in scalar["V4"]
        if entry["minimum_faithful_bits"] is not None
    )
    assert v4_minimum == 2

    s3_actions = [all_s3_actions(tables["S3"], k) for k in range(1, 4)]
    c6_actions = [all_c6_actions(tables["C6"], k) for k in range(1, 6)]
    m4_actions = [all_m4_actions(tables["M4"], k) for k in range(1, 3)]
    assert [row["faithful_homomorphisms"] for row in s3_actions] == [0, 0, 6]
    assert [row["faithful_homomorphisms"] for row in c6_actions] == [0, 0, 0, 0, 20]
    assert [row["faithful_homomorphisms"] for row in m4_actions] == [0, 2]

    witness = {
        "left_label": 3,
        "right_label": 1,
        "S3_product_label": tables["S3"][3][1],
        "C6_product_label": tables["C6"][3][1],
    }
    assert witness["S3_product_label"] == 5
    assert witness["C6_product_label"] == 4
    assert expected_parity[witness["S3_product_label"]] == expected_parity[witness["C6_product_label"]]

    return {
        "status": "all independent checks passed",
        "conventions": {
            "composition": "f after g",
            "truth_table_order": ["00", "01", "10", "11"],
            "S3_C6_label": "3*b+i for (i,b) in Z/3 x Z/2",
            "M4_labels": ["identity", "swap", "reset0", "reset1"],
            "actions_are_unital": True,
        },
        "native_fixtures": native,
        "scalar_evidence": scalar,
        "S3_C6_scalar_evidence_identical": True,
        "S3_C6_native_distinguishing_witness": witness,
        "S3_permutation_actions": s3_actions,
        "C6_permutation_actions": c6_actions,
        "M4_transformation_actions": m4_actions,
        "minimum_faithful_degrees": {"S3": 3, "C6": 5, "M4": 2},
        "V4_minimum_independent_binary_sites": v4_minimum,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, help="also write the complete verification record")
    args = parser.parse_args()
    result = run_verification()
    if args.json is not None:
        args.json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(result["status"])
    print("All 16 truth functions and all binary predicates checked on each native fixture.")
    print("S3 and C6 have identical complete scalar evidence; products 3*1 differ (5 versus 4).")
    for key in ("S3_permutation_actions", "C6_permutation_actions", "M4_transformation_actions"):
        rows = result[key]
        print(key + ": " + ", ".join(f"degree {row['degree']}: {row['faithful_homomorphisms']} faithful" for row in rows))
    print("V4 requires and admits exactly 2 independent binary sites.")


if __name__ == "__main__":
    main()
