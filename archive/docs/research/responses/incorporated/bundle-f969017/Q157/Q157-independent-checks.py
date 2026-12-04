#!/usr/bin/env python3
"""Independent finite checks for Q157. Requires only Python 3.10+ and q157.py.

Run:
    python3 Q157-independent-checks.py --out Q157-independent-checks.json

The truth-table check tests every proper subset rather than using immediate
one-element deletions. The rational check obtains ranks from determinants of
all candidate minors rather than Gaussian elimination.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
from itertools import combinations, permutations
import json
from pathlib import Path

from q157 import Source, generate


def all_subsets(mask: int, n: int) -> list[int]:
    return [subset for subset in range(1 << n) if subset & mask == subset]


def check_truth_models() -> dict:
    target_checks = 0
    for model in range(256):
        rows = [[int(valuation >> i & 1) for i in range(3)]
                for valuation in range(8) if model >> valuation & 1]
        source = Source({"type": "truth", "atoms": ["a", "b", "c"],
                         "valuations": rows})
        families, _, statuses = generate(source)
        status_map = {item["target"]: item["status"] for item in statuses}
        for family in families:
            target = family["target_index"]
            universe = 7 ^ (1 << target)

            def entails(premises: int) -> bool:
                return all(
                    not all(row[i] for i in range(3) if premises >> i & 1)
                    or bool(row[target])
                    for row in rows
                )

            positive = {
                premises for premises in all_subsets(universe, 3)
                if entails(premises)
                and all(not entails(smaller)
                        for smaller in all_subsets(premises, 3)
                        if smaller != premises)
            }
            negative = {
                deletion for deletion in all_subsets(universe, 3)
                if not entails(universe ^ deletion)
                and all(entails(universe ^ smaller)
                        for smaller in all_subsets(deletion, 3)
                        if smaller != deletion)
            }
            assert set(family["positive"]) == positive, (model, target, "positive")
            assert set(family["negative"]) == negative, (model, target, "negative")
            expected_status = (
                "no_alternative_entailment" if not positive else
                "entailed_without_premises" if positive == {0} else None
            )
            assert status_map.get(family["target"]) == expected_status
            target_checks += 1
    return {"name": "all proper subsets in every three-atom truth model",
            "truth_models": 256, "target_checks": target_checks,
            "minimality_method": "enumerate every proper subset",
            "status_normalization_checked": True}


def determinant(matrix: list[list[Fraction]]) -> Fraction:
    dimension = len(matrix)
    total = Fraction(0)
    for permutation in permutations(range(dimension)):
        inversions = sum(permutation[i] > permutation[j]
                         for i in range(dimension) for j in range(i + 1, dimension))
        term = Fraction((-1) ** inversions)
        for i in range(dimension):
            term *= matrix[i][permutation[i]]
        total += term
    return total


def rank_by_minors(rows: list[list[Fraction]]) -> int:
    if not rows:
        return 0
    nrows, ncols = len(rows), len(rows[0])
    for size in range(min(nrows, ncols), 0, -1):
        for selected_rows in combinations(range(nrows), size):
            for selected_columns in combinations(range(ncols), size):
                minor = [[rows[i][j] for j in selected_columns] for i in selected_rows]
                if determinant(minor):
                    return size
    return 0


def check_rationals() -> dict:
    coordinates = [["1/2", "1/3", 0], [0, "2/5", "1/7"],
                   ["1/2", "11/15", "1/7"], ["-1/2", "7/15", "2/7"],
                   [0, 0, 0]]
    source = Source({"type": "vectors", "p": 0,
                     "vectors": [{"id": str(i), "coords": vector}
                                 for i, vector in enumerate(coordinates)]})
    vectors = [[Fraction(str(x)) for x in vector] for vector in coordinates]
    target_checks = positive_checks = negative_checks = 0
    for mask in range(32):
        retained = [vectors[i] for i in range(5) if mask >> i & 1]
        base_rank = rank_by_minors(retained)
        expected = sum((rank_by_minors(retained + [vectors[i]]) == base_rank) << i
                       for i in range(5))
        assert source.closure(mask) == expected, (mask, "closure")
        for target in range(5):
            if expected >> target & 1:
                witness = source.positive_witness(mask, target)
                actual = [sum(Fraction(str(coefficient)) * vectors[int(label)][j]
                              for label, coefficient in witness["coefficients"].items())
                          for j in range(3)]
                assert actual == vectors[target], (mask, target, "combination")
                positive_checks += 1
            else:
                witness = source.countermodel(mask, target)
                functional = [Fraction(str(x)) for x in witness["coordinates"]]
                assert all(sum(a * b for a, b in zip(vector, functional)) == 0
                           for vector in retained), (mask, target, "annihilation")
                assert sum(a * b for a, b in zip(vectors[target], functional)) == 1
                negative_checks += 1
            target_checks += 1
    return {"name": "exact rational ranks and native witnesses",
            "premise_subsets": 32, "target_checks": target_checks,
            "positive_witnesses": positive_checks,
            "negative_witnesses": negative_checks,
            "rank_method": "Leibniz determinants of all candidate minors",
            "coordinates": coordinates}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = {"status": "passed", "check_groups": 2,
              "checks": [check_truth_models(), check_rationals()]}
    content = json.dumps(result, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(content, encoding="utf-8")
        print(json.dumps({"status": "passed", "path": str(args.out.resolve())}))
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
