"""Exact minimal infeasible supports, rational Farkas weights, and signed rail lengths."""
from __future__ import annotations

from fractions import Fraction
from functools import reduce
from itertools import combinations
from math import gcd, lcm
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
