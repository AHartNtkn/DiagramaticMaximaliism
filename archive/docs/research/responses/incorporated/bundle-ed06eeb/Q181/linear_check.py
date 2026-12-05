#!/usr/bin/env python3
"""Exact native certificates and signed-length data for Q181.

The native problem is feasibility of A x <= b over the real numbers, with
rational A and b.  No drawing, source-specific visual vocabulary, or answer
is an input to ``analyze``.  Fractions are accepted as integers, Fraction
values, or strings such as "3/7"; binary floating-point inputs are rejected.

The enumerator returns all primitive negative extreme rays of
    {w >= 0 : A.T w = 0}.
Their supports are precisely the inclusion-minimal infeasible row subsets.
It does not enumerate every nonnegative combination of rays and does not
claim that restricting figure optimization to extreme rays is always sound.
In particular, a combination can improve a nonlinear layout objective.

Why the enumeration is finite and complete: an extreme ray with positive
support S has nullity one on S (otherwise a small positive and negative
perturbation splits it), hence |S| <= rank(A) + 1 <= d + 1.  Conversely a
one-dimensional nullspace with a strictly positive generator gives an
extreme ray.  Farkas' alternative says that the native system is infeasible
iff this cone has a ray w with w.b < 0.  Every negative certificate has a
negative extreme-ray summand.  Therefore each minimal infeasible support is
found, and no returned support has a proper infeasible subset.

Usage:
    python3 linear_check.py
    python3 linear_check.py --self-test
    python3 linear_check.py --input system.json --width-bound 4

An input JSON has keys A, b and optional variable_names, row_names.  The
default command prints the fully checked examples and exact strip lengths.
Importable functions return Fraction values; the CLI writes them as strings.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from functools import reduce
from itertools import combinations, product
import json
from math import gcd, lcm
from pathlib import Path
from typing import Any, Iterable, Sequence


def rational(value: Any) -> Fraction:
    if isinstance(value, float):
        raise TypeError("Use a rational string instead of a binary float")
    return Fraction(value)


def native_system(
    A: Sequence[Sequence[Any]],
    b: Sequence[Any],
    variable_names: Sequence[str] | None = None,
    row_names: Sequence[str] | None = None,
) -> dict[str, Any]:
    matrix = tuple(tuple(rational(a) for a in row) for row in A)
    bounds = tuple(rational(value) for value in b)
    if len(matrix) != len(bounds):
        raise ValueError("A and b must have the same number of rows")
    dimension = len(matrix[0]) if matrix else len(variable_names or ())
    if any(len(row) != dimension for row in matrix):
        raise ValueError("Every row of A must have the same length")
    variables = tuple((f"x{j + 1}" for j in range(dimension)) if variable_names is None else variable_names)
    rows = tuple((f"r{i + 1}" for i in range(len(matrix))) if row_names is None else row_names)
    if len(variables) != dimension or len(set(variables)) != dimension:
        raise ValueError("Variable names must be distinct and match A")
    if len(rows) != len(matrix) or len(set(rows)) != len(matrix):
        raise ValueError("Row names must be distinct and match A")
    if any(not isinstance(name, str) or not name for name in variables + rows):
        raise ValueError("Names must be nonempty strings")
    return {"A": matrix, "b": bounds, "variable_names": variables, "row_names": rows}


def rref(matrix: Sequence[Sequence[Fraction]], ncols: int) -> tuple[list[list[Fraction]], list[int]]:
    work = [list(row) for row in matrix]
    if any(len(row) != ncols for row in work):
        raise ValueError("Incorrect matrix width")
    pivots: list[int] = []
    pivot_row = 0
    for col in range(ncols):
        candidate = next((i for i in range(pivot_row, len(work)) if work[i][col]), None)
        if candidate is None:
            continue
        work[pivot_row], work[candidate] = work[candidate], work[pivot_row]
        divisor = work[pivot_row][col]
        work[pivot_row] = [value / divisor for value in work[pivot_row]]
        for i in range(len(work)):
            if i != pivot_row and work[i][col]:
                multiplier = work[i][col]
                work[i] = [x - multiplier * y for x, y in zip(work[i], work[pivot_row])]
        pivots.append(col)
        pivot_row += 1
        if pivot_row == len(work):
            break
    return work, pivots


def positive_kernel_ray(matrix: Sequence[Sequence[Fraction]], ncols: int) -> tuple[Fraction, ...] | None:
    """Return the primitive positive generator iff the nullspace is one-dimensional."""
    reduced, pivots = rref(matrix, ncols)
    free = [col for col in range(ncols) if col not in pivots]
    if len(free) != 1:
        return None
    vector = [Fraction(0)] * ncols
    vector[free[0]] = Fraction(1)
    for row, pivot in enumerate(pivots):
        vector[pivot] = -reduced[row][free[0]]
    if all(value < 0 for value in vector):
        vector = [-value for value in vector]
    if not all(value > 0 for value in vector):
        return None
    denominator = lcm(*(value.denominator for value in vector))
    integers = [int(value * denominator) for value in vector]
    divisor = reduce(gcd, integers)
    return tuple(Fraction(value // divisor) for value in integers)


def exact_certificate(system: dict[str, Any], weights: Sequence[Any]) -> Fraction:
    weights = tuple(rational(value) for value in weights)
    if len(weights) != len(system["A"]) or not any(weights) or any(value < 0 for value in weights):
        raise ValueError("Certificate weights must be nonnegative, nonzero, and match the rows")
    for j in range(len(system["variable_names"])):
        if sum((weight * row[j] for weight, row in zip(weights, system["A"])), Fraction(0)):
            raise ValueError("The weighted variable coefficients do not cancel")
    rhs = sum((weight * bound for weight, bound in zip(weights, system["b"])), Fraction(0))
    if rhs >= 0:
        raise ValueError("The weighted right side is not strictly negative")
    return rhs


def extreme_certificate_weights(system: dict[str, Any]) -> list[tuple[Fraction, ...]]:
    matrix, bounds = system["A"], system["b"]
    m, d = len(matrix), len(system["variable_names"])
    result: list[tuple[Fraction, ...]] = []
    for size in range(1, min(m, d + 1) + 1):
        for indices in combinations(range(m), size):
            transpose = [[matrix[i][j] for i in indices] for j in range(d)]
            ray = positive_kernel_ray(transpose, size)
            if ray is None:
                continue
            if sum((ray[k] * bounds[i] for k, i in enumerate(indices)), Fraction(0)) >= 0:
                continue
            full = [Fraction(0)] * m
            for i, value in zip(indices, ray):
                full[i] = value
            exact_certificate(system, full)
            result.append(tuple(full))
    return result


def signed_strip_runs(system: dict[str, Any], weights: Sequence[Any]) -> list[dict[str, Any]]:
    """Group signed source products by the variable they eliminate, then by the right side."""
    weights = tuple(rational(value) for value in weights)
    exact_certificate(system, weights)
    columns = [
        ("variable", name, tuple(row[j] for row in system["A"]))
        for j, name in enumerate(system["variable_names"])
    ]
    columns.append(("constant", "rhs", system["b"]))
    strips: list[dict[str, Any]] = []
    for kind, name, coefficients in columns:
        positive: list[dict[str, Any]] = []
        negative: list[dict[str, Any]] = []
        for index, (weight, coefficient) in enumerate(zip(weights, coefficients)):
            signed_product = weight * coefficient
            if not signed_product:
                continue
            run = {
                "row": index + 1,
                "row_id": system["row_names"][index],
                "weight": weight,
                "source_coefficient": coefficient,
                "signed_product": signed_product,
                "length": abs(signed_product),
            }
            (positive if signed_product > 0 else negative).append(run)
        if kind == "variable" and not positive and not negative:
            continue
        positive_total = sum((run["length"] for run in positive), Fraction(0))
        negative_total = sum((run["length"] for run in negative), Fraction(0))
        if kind == "variable" and positive_total != negative_total:
            raise AssertionError("A displayed variable does not cancel")
        strips.append({
            "kind": kind,
            "name": name,
            "positive": positive,
            "negative": negative,
            "positive_total": positive_total,
            "negative_total": negative_total,
        })
    return strips


def rational_gcd(values: Iterable[Fraction]) -> Fraction:
    values = tuple(abs(value) for value in values if value)
    if not values:
        raise ValueError("A rational gcd requires a nonzero value")
    denominator = lcm(*(value.denominator for value in values))
    return Fraction(reduce(gcd, (int(value * denominator) for value in values)), denominator)


def exact_counts_and_width(
    strips: Sequence[dict[str, Any]],
    support_size: int,
    width_bound: Any | None = None,
    minimum_unit: Any = 1,
) -> dict[str, Any]:
    """Price exact signed strips, without a schematic break or affine recentering.

    Each nonzero segment and the strict final gap must have physical length
    at least minimum_unit.  A single uniform scale applies to all strips.
    The continuous bound is exact under these stated rules.  The grid bound
    additionally requires every length to be a multiple of minimum_unit.
    """
    unit = rational(minimum_unit)
    bound = None if width_bound is None else rational(width_bound)
    if unit <= 0 or (bound is not None and bound < 0):
        raise ValueError("minimum_unit must be positive and width_bound nonnegative")
    if not strips or strips[-1]["kind"] != "constant":
        raise ValueError("The final strip must be the right side")
    lengths = [run["length"] for strip in strips for sign in ("positive", "negative") for run in strip[sign]]
    gap = strips[-1]["negative_total"] - strips[-1]["positive_total"]
    if gap <= 0:
        raise ValueError("There is no strict negative right-side gap")
    widest = max(max(strip["positive_total"], strip["negative_total"]) for strip in strips)
    least = min(lengths)
    scale = max(unit / least, unit / gap)
    quantum = rational_gcd(lengths + [gap])
    grid_scale = unit / quantum
    width, grid_width = widest * scale, widest * grid_scale
    return {
        "support_rows": support_size,
        "variable_shelves": sum(strip["kind"] == "variable" for strip in strips),
        "total_shelves": len(strips),
        "lanes": 2 * len(strips),
        "segments": len(lengths),
        "endpoint_comparisons": len(strips),
        "extra_alignments_after_independent_strip_translation": len(strips),
        "sum_of_segment_lengths": sum(lengths, Fraction(0)),
        "max_lane_length": widest,
        "minimum_segment_length": least,
        "strict_gap": gap,
        "minimum_unit": unit,
        "minimum_uniform_scale": scale,
        "minimum_width": width,
        "fits_width_bound": None if bound is None else width <= bound,
        "rational_quantum": quantum,
        "integer_grid_scale": grid_scale,
        "integer_grid_width": grid_width,
        "fits_integer_grid_width_bound": None if bound is None else grid_width <= bound,
        "width_bound": bound,
    }


def analyze(
    A: Sequence[Sequence[Any]],
    b: Sequence[Any],
    variable_names: Sequence[str] | None = None,
    row_names: Sequence[str] | None = None,
    width_bound: Any | None = None,
    minimum_unit: Any = 1,
) -> dict[str, Any]:
    system = native_system(A, b, variable_names, row_names)
    certificates: list[dict[str, Any]] = []
    for weights in extreme_certificate_weights(system):
        support = [i + 1 for i, weight in enumerate(weights) if weight]
        strips = signed_strip_runs(system, weights)
        certificates.append({
            "support": support,
            "row_ids": [system["row_names"][i - 1] for i in support],
            "weights": weights,
            "rhs": exact_certificate(system, weights),
            "strips": strips,
            "counts_and_width": exact_counts_and_width(strips, len(support), width_bound, minimum_unit),
        })
    return {
        "native_system": system,
        "feasible": not certificates,
        "minimal_infeasible_certificates": certificates,
        "guarantee": "all primitive negative extreme rays; all minimal infeasible row supports; not all certificate mixtures",
    }


def satisfies(system: dict[str, Any], point: Sequence[Any], omitted_rows: Iterable[int] = ()) -> bool:
    point = tuple(rational(value) for value in point)
    if len(point) != len(system["variable_names"]):
        raise ValueError("The point has the wrong dimension")
    omitted = set(omitted_rows)
    return all(
        i + 1 in omitted or sum((a * x for a, x in zip(row, point)), Fraction(0)) <= bound
        for i, (row, bound) in enumerate(zip(system["A"], system["b"]))
    )


def example_inputs() -> dict[str, dict[str, Any]]:
    A = [[-1, 0], [0, -1], [1, 1], [1, 0]]
    return {
        "G": {"A": A, "b": [-2, -2, 3, 10], "variable_names": ["x", "y"]},
        "L": {"A": A, "b": [-2, 0, 3, 1], "variable_names": ["x", "y"]},
        "G_repair_cap4": {"A": A, "b": [-2, -2, 4, 10], "variable_names": ["x", "y"]},
        "joint_M9": {
            "A": [[0, 0, -1], [0, 0, 1], [-1, 0, 0], [0, -1, 0], [1, 1, 0]],
            "b": [-10, 9, -2, -2, 3],
            "variable_names": ["x", "y", "z"],
        },
    }


def self_check() -> dict[str, Any]:
    inputs = example_inputs()
    results = {name: analyze(**data, width_bound=4) for name, data in inputs.items()}
    supports = lambda result: [tuple(cert["support"]) for cert in result["minimal_infeasible_certificates"]]
    assert supports(results["G"]) == [(1, 2, 3)]
    assert supports(results["L"]) == [(1, 4)]
    assert supports(results["G_repair_cap4"]) == []
    assert supports(results["joint_M9"]) == [(1, 2), (3, 4, 5)]
    deletion_witnesses = {"G": {1: [1, 2], 2: [2, 1], 3: [2, 2]}, "L": {1: [1, 0], 4: [2, 0]}}
    for name, witnesses in deletion_witnesses.items():
        for deleted, point in witnesses.items():
            assert satisfies(results[name]["native_system"], point, [deleted])
    assert satisfies(results["G_repair_cap4"]["native_system"], [2, 2])
    joint = results["joint_M9"]["minimal_infeasible_certificates"]
    assert joint[0]["counts_and_width"]["minimum_width"] == 10
    assert joint[1]["counts_and_width"]["minimum_width"] == 4
    assert not joint[0]["counts_and_width"]["fits_width_bound"]
    assert joint[1]["counts_and_width"]["fits_width_bound"]
    original = inputs["G"]
    renamed = analyze(A=[list(reversed(row)) for row in original["A"]], b=original["b"], variable_names=["renamed_y", "renamed_x"], row_names=["u", "v", "w", "s"], width_bound=4)
    assert len(renamed["minimal_infeasible_certificates"]) == len(results["G"]["minimal_infeasible_certificates"])
    for old, new in zip(results["G"]["minimal_infeasible_certificates"], renamed["minimal_infeasible_certificates"]):
        assert old["weights"] == new["weights"]
        assert old["support"] == new["support"]
        assert old["rhs"] == new["rhs"]
        assert old["counts_and_width"] == new["counts_and_width"]
    fractional = analyze([["1/2", 0], [0, "1/3"], [-1, -1]], [0, 0, -1])
    assert fractional["minimal_infeasible_certificates"][0]["weights"] == (2, 3, 1)
    duplicated = analyze([[1], [-1], [-1]], [0, -1, -2])
    assert supports(duplicated) == [(1, 2), (1, 3)]
    assert supports(analyze([[], []], [-1, 2])) == [(1,)]
    assert analyze([], [])["feasible"]
    checked_1d = 0
    row_choices = tuple(product((-1, 0, 1), repeat=2))
    for count in range(4):
        for rows in product(row_choices, repeat=count):
            lower: Fraction | None = None
            upper: Fraction | None = None
            feasible = True
            for a, bound in rows:
                if not a:
                    feasible = feasible and bound >= 0
                elif a > 0:
                    value = Fraction(bound, a)
                    upper = value if upper is None else min(upper, value)
                else:
                    value = Fraction(bound, a)
                    lower = value if lower is None else max(lower, value)
            feasible = feasible and (lower is None or upper is None or lower <= upper)
            found = analyze([[a] for a, _ in rows], [bound for _, bound in rows], variable_names=["x"])
            assert found["feasible"] == feasible
            checked_1d += 1
    return {"passed": True, "exact_one_variable_systems_checked": checked_1d, "deletion_feasibility_witnesses": deletion_witnesses, "repaired_feasibility_witness": [2, 2], "renaming_and_column_permutation_invariant": True}


def json_value(value: Any) -> Any:
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {str(key): json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_value(item) for item in value]
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="JSON rational system; omitted means the Q181 examples")
    parser.add_argument("--width-bound", default="4", help="maximum signed-strip width in physical units")
    parser.add_argument("--minimum-unit", default="1", help="minimum visible segment and strict gap")
    parser.add_argument("--self-test", action="store_true", help="run exact checks without printing figures' data")
    args = parser.parse_args()
    checks = self_check()
    if args.self_test:
        output: Any = checks
    elif args.input is not None:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        permitted = {"A", "b", "variable_names", "row_names"}
        if not isinstance(data, dict) or set(data) - permitted or not {"A", "b"} <= set(data):
            raise ValueError("Input keys must be A, b and optionally variable_names, row_names")
        output = analyze(**data, width_bound=args.width_bound, minimum_unit=args.minimum_unit)
    else:
        output = {"checks": checks, "examples": {name: analyze(**data, width_bound=args.width_bound, minimum_unit=args.minimum_unit) for name, data in example_inputs().items()}}
    print(json.dumps(json_value(output), indent=2))


if __name__ == "__main__":
    main()
