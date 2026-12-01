#!/usr/bin/env python3
"""Exact adaptive scalar-reading cost on an open rational box.

Input variables x range over |x_i-center_i| < radius_i.  The task is the
Boolean predicate A(x-center)=0, where A is query_rows.  Site j returns the
entire exact scalar B_j x + constant_j.  This module does not replace real
values by a finite sample or finite truth table.

The optimum is min {|J| : row(A) is a subspace of row(B_J)}.  Reading such
a J and forming exact linear combinations is an upper bound.  Conversely,
follow any adaptive reader on the center.  If its selected rows do not span
row(A), a sufficiently small rational displacement in ker(B_J) outside
ker(A) yields precisely the same answers and the opposite task value.

Reports give every subset's two ranks, a reconstructing matrix for one
optimum, and a rational counterexample for every smaller subset.  If the
task is unreadable, every subset receives a counterexample.  Enumeration
and the output can be exponential in the number of sites.

Run: python linear.py specification.json [report.json]
Only the Python standard library is required.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
from itertools import combinations
import json
import sys


def _rational(value, field):
    if isinstance(value, bool) or not isinstance(value, (int, str, Fraction)):
        raise ValueError(f"{field} must be an integer or exact rational string")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError(f"{field} is not a valid rational") from error


def _vector(values, dimension, field):
    if not isinstance(values, (list, tuple)) or len(values) != dimension:
        raise ValueError(f"{field} must have {dimension} entries")
    return [_rational(value, f"{field}[{i}]") for i, value in enumerate(values)]


def _dot(left, right):
    return sum((a * b for a, b in zip(left, right)), Fraction(0))


def _rref(rows, columns):
    """RREF in the first columns positions; preserve any augmented columns."""
    matrix = [list(row) for row in rows]
    pivots = []
    next_row = 0
    for column in range(columns):
        pivot = next((r for r in range(next_row, len(matrix)) if matrix[r][column]), None)
        if pivot is None:
            continue
        matrix[next_row], matrix[pivot] = matrix[pivot], matrix[next_row]
        factor = matrix[next_row][column]
        matrix[next_row] = [value / factor for value in matrix[next_row]]
        for r in range(len(matrix)):
            if r != next_row and matrix[r][column]:
                factor = matrix[r][column]
                matrix[r] = [value - factor * pivot_value
                             for value, pivot_value in zip(matrix[r], matrix[next_row])]
        pivots.append(column)
        next_row += 1
        if next_row == len(matrix):
            break
    return matrix, pivots


def _rank(rows, dimension):
    return len(_rref(rows, dimension)[1])


def _combination(rows, target, dimension):
    """Return weights whose exact weighted sum of rows is target."""
    count = len(rows)
    equations = [[rows[j][i] for j in range(count)] + [target[i]]
                 for i in range(dimension)]
    reduced, pivots = _rref(equations, count)
    if any(not any(row[:count]) and row[count] for row in reduced):
        raise ArithmeticError("selected rows do not span the requested query row")
    weights = [Fraction(0)] * count
    for row_index, column in enumerate(pivots):
        weights[column] = reduced[row_index][count]
    return weights


def _escaping_direction(rows, query_rows, dimension):
    """Find rational v with rows*v=0 and query_rows*v nonzero."""
    reduced, pivots = _rref(rows, dimension)
    pivot_set = set(pivots)
    for free in range(dimension):
        if free in pivot_set:
            continue
        direction = [Fraction(0)] * dimension
        direction[free] = Fraction(1)
        for row_index, pivot in enumerate(pivots):
            direction[pivot] = -reduced[row_index][free]
        if any(_dot(row, direction) for row in query_rows):
            return direction
    raise ArithmeticError("a nonspanning subset had no escaping kernel direction")


def _encoded(values):
    return [str(value) for value in values]


def analyze_linear(spec):
    """Return an exact JSON-safe optimum and independently checkable witnesses.

    Required fields: variables, center, radius, site_forms, query_rows.
    Each site form has id, coefficients, and optional constant (default 0).
    All coordinates and coefficients are integers or rational strings.  The
    return value uses cost=None and readable=False for infinite reading cost.
    """
    if not isinstance(spec, dict):
        raise ValueError("linear specification must be a dictionary")
    variables = spec.get("variables")
    if not isinstance(variables, list) or any(not isinstance(name, str) for name in variables):
        raise ValueError("variables must be a list of distinct names")
    if len(set(variables)) != len(variables):
        raise ValueError("variables must be distinct")
    dimension = len(variables)
    center = _vector(spec.get("center"), dimension, "center")
    radius = _vector(spec.get("radius"), dimension, "radius")
    if any(value <= 0 for value in radius):
        raise ValueError("every open-box radius must be positive")
    raw_sites = spec.get("site_forms")
    if not isinstance(raw_sites, list):
        raise ValueError("site_forms must be a list")
    names, site_rows, constants = [], [], []
    for j, site in enumerate(raw_sites):
        if not isinstance(site, dict) or not isinstance(site.get("id"), str):
            raise ValueError(f"site_forms[{j}] must have a string id")
        names.append(site["id"])
        site_rows.append(_vector(site.get("coefficients"), dimension, f"site_forms[{j}].coefficients"))
        constants.append(_rational(site.get("constant", 0), f"site_forms[{j}].constant"))
    if len(set(names)) != len(names):
        raise ValueError("site ids must be distinct")
    raw_query_rows = spec.get("query_rows")
    if not isinstance(raw_query_rows, list):
        raise ValueError("query_rows must be a list")
    query_rows = [_vector(row, dimension, f"query_rows[{i}]")
                  for i, row in enumerate(raw_query_rows)]

    subset_ranks = []
    chosen = None
    site_count = len(site_rows)
    for size in range(site_count + 1):
        for selected in combinations(range(site_count), size):
            rows = [site_rows[j] for j in selected]
            rank_sites = _rank(rows, dimension)
            rank_augmented = _rank(rows + query_rows, dimension)
            spans = rank_sites == rank_augmented
            subset_ranks.append({"indices": list(selected), "rank_sites": rank_sites,
                                 "rank_augmented": rank_augmented, "spans_query": spans})
            if chosen is None and spans:
                chosen = selected

    readable = chosen is not None
    cost = len(chosen) if readable else None
    upper_bound = None
    if readable:
        selected_rows = [site_rows[j] for j in chosen]
        upper_bound = {
            "center_readings": _encoded([_dot(site_rows[j], center) + constants[j] for j in chosen]),
            "query_combinations": [_encoded(_combination(selected_rows, row, dimension))
                                   for row in query_rows],
            "decision_rule": "Subtract center_readings from the selected exact scalar readings; "
                             "multiply by query_combinations; answer true exactly when every result is zero.",
        }

    lower_bound_witnesses = []
    for record in subset_ranks:
        selected = record["indices"]
        if readable and len(selected) >= cost:
            continue
        rows = [site_rows[j] for j in selected]
        direction = _escaping_direction(rows, query_rows, dimension)
        scale = min([Fraction(1)] + [r / (2 * abs(v)) for r, v in zip(radius, direction) if v])
        displacement = [scale * value for value in direction]
        point = [value + delta for value, delta in zip(center, displacement)]
        lower_bound_witnesses.append({
            "indices": selected,
            "direction": _encoded(direction),
            "scale": str(scale),
            "point": _encoded(point),
            "query_values": _encoded([_dot(row, displacement) for row in query_rows]),
            "site_values": _encoded([_dot(site_rows[j], point) + constants[j] for j in selected]),
        })

    return {
        "schema": "q58-linear-cost/1",
        "model": "exact_scalar_observations_on_open_box",
        "readable": readable,
        "cost": cost,
        "selected_indices": list(chosen) if readable else [],
        "selected_sites": [names[j] for j in chosen] if readable else [],
        "query_rank": _rank(query_rows, dimension),
        "upper_bound": upper_bound,
        "subset_ranks": subset_ranks,
        "lower_bound_witnesses": lower_bound_witnesses,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", help="JSON input specification")
    parser.add_argument("report", nargs="?", help="JSON report path; stdout if omitted")
    args = parser.parse_args()
    with open(args.specification, encoding="utf-8") as stream:
        spec = json.load(stream)
    result = analyze_linear(spec)
    if args.report:
        with open(args.report, "w", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write("\n")
    else:
        json.dump(result, sys.stdout, indent=2, sort_keys=True, allow_nan=False)
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
