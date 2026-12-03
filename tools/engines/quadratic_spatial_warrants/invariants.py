"""Discover quadratic scalar measurements invariant under two planar shears.

The unknown is an arbitrary polynomial of total degree at most two in the
coordinates of ``relative_points`` vectors.  Its coefficients are constrained
only by invariance under the two symbolic shears and by its value at zero.
All calculations use integers and fractions from the Python standard library.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from itertools import combinations_with_replacement
import json
from math import comb
from typing import Iterable, Sequence


Powers = tuple[int, ...]
Polynomial = dict[Powers, Fraction]


def _monomials(variable_count: int) -> list[Powers]:
    """Order by degree, then by the indices of the factors."""
    result: list[Powers] = []
    for degree in range(3):
        for factors in combinations_with_replacement(range(variable_count), degree):
            powers = [0] * variable_count
            for variable in factors:
                powers[variable] += 1
            result.append(tuple(powers))
    return result


def _shear_monomial(powers: Powers, changed_axis: int) -> dict[Powers, int]:
    """Substitute one generic shear; the last exponent belongs to its parameter.

    ``changed_axis == 0`` substitutes x_i + s*y_i for every x_i.
    ``changed_axis == 1`` substitutes y_i + s*x_i for every y_i.
    """
    terms = {powers + (0,): 1}
    for point in range(len(powers) // 2):
        changed = 2 * point + changed_axis
        other = 2 * point + 1 - changed_axis
        exponent = powers[changed]
        expanded: dict[Powers, int] = {}
        for term_powers, coefficient in terms.items():
            for transferred in range(exponent + 1):
                new_powers = list(term_powers)
                new_powers[changed] -= transferred
                new_powers[other] += transferred
                new_powers[-1] += transferred
                key = tuple(new_powers)
                expanded[key] = expanded.get(key, 0) + coefficient * comb(
                    exponent, transferred
                )
        terms = expanded
    return terms


def _constraint_rows(monomials: Sequence[Powers]) -> list[list[Fraction]]:
    rows: list[list[Fraction]] = []
    for changed_axis in (0, 1):
        equations: dict[Powers, dict[int, int]] = {}
        for column, powers in enumerate(monomials):
            difference = _shear_monomial(powers, changed_axis)
            original = powers + (0,)
            difference[original] = difference.get(original, 0) - 1
            for output_powers, coefficient in difference.items():
                if coefficient:
                    equations.setdefault(output_powers, {})[column] = coefficient
        for output_powers in sorted(equations):
            sparse_row = equations[output_powers]
            rows.append(
                [Fraction(sparse_row.get(column, 0)) for column in range(len(monomials))]
            )

    # Evaluation at the zero vector is exactly the constant coefficient.
    rows.append(
        [Fraction(int(not any(powers))) for powers in monomials]
    )
    return rows


def _nullspace(
    input_rows: Iterable[Sequence[Fraction]], column_count: int
) -> tuple[int, list[list[Fraction]]]:
    rows = [list(row) for row in input_rows if any(row)]
    pivot_columns: list[int] = []
    for column in range(column_count):
        pivot_row = next(
            (index for index in range(len(pivot_columns), len(rows)) if rows[index][column]),
            None,
        )
        if pivot_row is None:
            continue
        target = len(pivot_columns)
        rows[target], rows[pivot_row] = rows[pivot_row], rows[target]
        pivot = rows[target][column]
        rows[target] = [coefficient / pivot for coefficient in rows[target]]
        for index, row in enumerate(rows):
            if index == target or not row[column]:
                continue
            multiplier = row[column]
            rows[index] = [
                coefficient - multiplier * pivot_coefficient
                for coefficient, pivot_coefficient in zip(row, rows[target])
            ]
        pivot_columns.append(column)

    pivot_set = set(pivot_columns)
    basis: list[list[Fraction]] = []
    for free_column in range(column_count):
        if free_column in pivot_set:
            continue
        vector = [Fraction(0)] * column_count
        vector[free_column] = Fraction(1)
        for row_index, pivot_column in enumerate(pivot_columns):
            vector[pivot_column] = -rows[row_index][free_column]
        first_nonzero = next(coefficient for coefficient in vector if coefficient)
        vector = [coefficient / first_nonzero for coefficient in vector]
        basis.append(vector)
    basis.sort(key=lambda vector: next(i for i, value in enumerate(vector) if value))
    return len(pivot_columns), basis


def _check_basis(monomials: Sequence[Powers], basis: Sequence[Sequence[Fraction]]) -> None:
    """Verify each answer by substitution, independently of row elimination."""
    for vector in basis:
        if len(vector) != len(monomials):
            raise AssertionError("Wrong coefficient-vector length")
        polynomial = {
            powers: coefficient
            for powers, coefficient in zip(monomials, vector)
            if coefficient
        }
        if any(coefficient for powers, coefficient in polynomial.items() if not any(powers)):
            raise AssertionError("Nonzero value at the zero vector")
        for changed_axis in (0, 1):
            difference: Polynomial = {}
            for powers, coefficient in polynomial.items():
                for output_powers, multiplier in _shear_monomial(powers, changed_axis).items():
                    difference[output_powers] = (
                        difference.get(output_powers, Fraction(0)) + coefficient * multiplier
                    )
                original = powers + (0,)
                difference[original] = difference.get(original, Fraction(0)) - coefficient
            if any(difference.values()):
                raise AssertionError("A discovered polynomial fails a symbolic shear check")


def discover(relative_points: int) -> dict:
    """Return the exact nullspace of the stated coefficient constraints.

    Coefficients are rational strings.  Each basis vector is scaled so that its
    first nonzero coefficient in the returned monomial order equals one.
    """
    if isinstance(relative_points, bool) or not isinstance(relative_points, int):
        raise TypeError("relative_points must be an integer")
    if relative_points < 0:
        raise ValueError("relative_points must be nonnegative")
    variables = [
        f"u{point}{axis}"
        for point in range(relative_points)
        for axis in ("x", "y")
    ]
    monomials = _monomials(len(variables))
    rank, basis = _nullspace(_constraint_rows(monomials), len(monomials))
    _check_basis(monomials, basis)
    if rank + len(basis) != len(monomials):
        raise AssertionError("Rank-nullity check failed")
    return {
        "variables": variables,
        "monomials": [list(powers) for powers in monomials],
        "constraint_rank": rank,
        "nullity": len(basis),
        "basis": [
            [
                {"powers": list(powers), "coefficient": str(coefficient)}
                for powers, coefficient in zip(monomials, vector)
                if coefficient
            ]
            for vector in basis
        ],
    }


def self_check() -> None:
    """Check small independently specified dimensions and exact substitution."""
    for relative_points, expected_nullity in ((0, 0), (1, 0), (2, 1), (3, 3)):
        result = discover(relative_points)
        if result["nullity"] != expected_nullity:
            raise AssertionError(
                f"Expected nullity {expected_nullity} for {relative_points} relative points"
            )
    try:
        discover(-1)
    except ValueError:
        pass
    else:
        raise AssertionError("Negative point count was accepted")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("relative_points", type=int, nargs="?", default=3)
    arguments = parser.parse_args()
    self_check()
    print(json.dumps(discover(arguments.relative_points), indent=2))
