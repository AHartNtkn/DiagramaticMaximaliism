"""Rational affine preconditioning with the baseline finite-label grid semantics.

The diagonal obstruction for a central two-by-two grid quantifies over every
positive real diagonal matrix.  Affine search is a finite rational catalogue;
no unsuccessful finite search is called a universal affine obstruction.
"""
from fractions import Fraction
from itertools import combinations
import re


def _q(value):
    if type(value) is int or isinstance(value, Fraction):
        return Fraction(value)
    if isinstance(value, str) and re.fullmatch(r"[+-]?\d+(?:/[1-9]\d*)?", value):
        return Fraction(value)
    raise ValueError("numbers must be exact integers or rational strings")


def _vector(values):
    if not isinstance(values, list) or len(values) != 2:
        raise ValueError("a two-dimensional vector is required")
    return tuple(map(_q, values))


def _matrix(values):
    if not isinstance(values, list) or len(values) != 2:
        raise ValueError("a two-by-two matrix is required")
    return tuple(_vector(row) for row in values)


def _det(a):
    return a[0][0] * a[1][1] - a[0][1] * a[1][0]


def _inverse(a):
    determinant = _det(a)
    if not determinant:
        raise ValueError("the chart matrix is singular")
    return ((a[1][1] / determinant, -a[0][1] / determinant),
            (-a[1][0] / determinant, a[0][0] / determinant))


def _dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def _quadratic(a, vector):
    return _dot(vector, tuple(_dot(row, vector) for row in a))


def _parse(spec):
    matrix = _matrix(spec["matrix"])
    if matrix[0][1] != matrix[1][0] or matrix[0][0] <= 0 or _det(matrix) <= 0:
        raise ValueError("the quadratic matrix must be symmetric positive definite")
    center = _vector(spec.get("center", [0, 0]))
    widths, steps = _vector(spec["half_widths"]), _vector(spec["steps"])
    if any(x <= 0 for x in widths + steps):
        raise ValueError("viewport widths and grid steps must be positive")
    counts_q = tuple(2 * h / step for h, step in zip(widths, steps))
    if any(count.denominator != 1 for count in counts_q):
        raise ValueError("each viewport axis must have an integral number of cells")
    counts = tuple(count.numerator for count in counts_q)
    points = [_vector(point) for point in spec["points"]]
    labels = spec["labels"]
    if (not points or not isinstance(labels, list) or len(points) != len(labels)
            or any(type(label) not in (str, int) for label in labels)):
        raise ValueError("nonempty task points and matching string/integer labels are required")
    variables = spec.get("variables")
    if variables is not None and (not isinstance(variables, list) or len(variables) != 2
                                  or any(not isinstance(v, str) or not v for v in variables)
                                  or len(set(variables)) != 2):
        raise ValueError("variables must be two distinct nonempty coordinate labels")
    budget = spec.get("budget", 4096)
    if type(budget) is not int or budget < 1:
        raise ValueError("budget must be a positive integer")
    offsets = [tuple(x - c for x, c in zip(point, center)) for point in points]
    return matrix, widths, steps, counts, offsets, labels, budget


def _cell(point, widths, steps, counts):
    return [min(int((coordinate + h) // step), count - 1)
            for coordinate, h, step, count in zip(point, widths, steps, counts)]


def _same_label(first, second):
    return type(first) is type(second) and first == second


def _separated(cells, labels):
    return all(cells[i] != cells[j] or _same_label(labels[i], labels[j])
               for i, j in combinations(range(len(labels)), 2))


def _candidate(matrix, radius_bounds, inverse_quadric, widths, steps, counts, offsets, labels):
    if not _det(matrix):
        return None
    support = [_quadratic(inverse_quadric, row) for row in matrix]
    transformed = [[_dot(row, point) for row in matrix] for point in offsets]
    if any(radius < 0 or radius * radius < q or radius > h
           for radius, q, h in zip(radius_bounds, support, widths)):
        return None
    if any(abs(value) > h for point in transformed for value, h in zip(point, widths)):
        return None
    cells = [_cell(point, widths, steps, counts) for point in transformed]
    if not _separated(cells, labels):
        return None
    margin = min(min(coordinate - (-h + cell * step),
                     (-h + (cell + 1) * step) - coordinate)
                 for point, indices in zip(transformed, cells)
                 for coordinate, cell, h, step in zip(point, indices, widths, steps))
    task_max = [max(abs(point[i]) for point in transformed) for i in range(2)]
    viewport_margin = min(h - max(radius, task)
                          for h, radius, task in zip(widths, radius_bounds, task_max))
    inverse = _inverse(matrix)
    conorm = 1 / max(sum(abs(value) for value in row) for row in inverse)
    identity = ((Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)))
    changed = int(matrix != identity)
    return {"matrix": [[str(value) for value in row] for row in matrix],
            "row_support_squared": list(map(str, support)),
            "row_radius_bounds": list(map(str, radius_bounds)),
            "transformed_points": [[str(value) for value in point] for point in transformed],
            "cells": cells, "viewport_margin": str(viewport_margin),
            "grid_margin": str(margin), "conorm_inf": str(conorm),
            "cost": [str(changed), str(-conorm), str(-margin)]}


def _scale_rows(base, inverse_quadric, widths, offsets):
    rows = []
    radii = []
    for row, width in zip(base, widths):
        support = _quadratic(inverse_quadric, row)
        task_max = max(abs(_dot(row, point)) for point in offsets)
        upper = max(Fraction(1), support, task_max)
        scale = width / (2 * upper)
        rows.append(tuple(scale * value for value in row))
        radii.append(scale * max(Fraction(1), support))
    return tuple(rows), radii


def _base_catalogue(quadric, offsets, labels):
    one, zero = Fraction(1), Fraction(0)
    identity = ((one, zero), (zero, one))
    a, b, c = quadric[0][0], quadric[0][1], quadric[1][1]
    yield identity
    yield ((one, b / a), (zero, one))
    yield ((one, zero), (b / c, one))
    for i, j in combinations(range(len(offsets)), 2):
        if _same_label(labels[i], labels[j]):
            continue
        p, q = offsets[i], offsets[j]
        determinant = p[0] * q[1] - p[1] * q[0]
        if determinant:
            separating = ((q[1] + p[1]) / determinant,
                          -(q[0] + p[0]) / determinant)
        elif not any(p) and any(q):
            norm = _dot(q, q)
            separating = tuple(-value / norm for value in q)
        elif not any(q) and any(p):
            norm = _dot(p, p)
            separating = tuple(-value / norm for value in p)
        else:
            continue
        perpendicular = (-separating[1], separating[0])
        for first, second in ((separating, perpendicular),
                              (separating, identity[0]),
                              (separating, identity[1]),
                              (identity[0], separating),
                              (identity[1], separating)):
            if _det((first, second)):
                yield (first, second)


def _dominates(first, second):
    return all(a <= b for a, b in zip(first, second)) and any(a < b for a, b in zip(first, second))


def solve_chart(spec):
    """Synthesize and check a finite rational affine catalogue exactly."""
    try:
        quadric, widths, steps, counts, offsets, labels, budget = _parse(spec)
        inverse_quadric = _inverse(quadric)
        certificates = []
        diagonal_status = "INCONCLUSIVE"
        if counts == (2, 2):
            diagonal_cells = [[int(value >= 0) for value in point] for point in offsets]
            pair = next(([i, j] for i, j in combinations(range(len(offsets)), 2)
                         if not _same_label(labels[i], labels[j])
                         and diagonal_cells[i] == diagonal_cells[j]), None)
            if pair is not None:
                diagonal_status = "OBSTRUCTED"
                certificates.append({"rule": "central_grid_diagonal_obstruction", "pair": pair,
                                     "cell": diagonal_cells[pair[0]], "counts": [2, 2]})
            else:
                diagonal_status = "CERTIFIED"
                certificates.append({"rule": "central_grid_diagonal_feasibility",
                                     "cells": diagonal_cells, "counts": [2, 2]})
        candidates, seen = [], set()
        identity = ((Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)))
        identity_candidate = _candidate(identity, widths, inverse_quadric, widths, steps,
                                        counts, offsets, labels)
        if identity_candidate is not None:
            candidates.append(identity_candidate)
            seen.add(identity)
        examined, exhausted = 0, False
        for base in _base_catalogue(quadric, offsets, labels):
            if examined >= budget:
                exhausted = True
                break
            examined += 1
            matrix, radii = _scale_rows(base, inverse_quadric, widths, offsets)
            if matrix in seen:
                continue
            seen.add(matrix)
            candidate = _candidate(matrix, radii, inverse_quadric, widths, steps,
                                   counts, offsets, labels)
            if candidate is not None:
                candidates.append(candidate)
        costs = [list(map(_q, candidate["cost"])) for candidate in candidates]
        frontier = [i for i, cost in enumerate(costs)
                    if not any(_dominates(other, cost) for other in costs)]
        if candidates:
            conclusion = ("STRICT_AFFINE_SEPARATION" if diagonal_status == "OBSTRUCTED"
                          else "AFFINE_GRID_CHART_FOUND")
            status = "CERTIFIED"
        else:
            conclusion, status = "NO_AFFINE_CHART_FOUND", "INCONCLUSIVE"
        return {"status": status, "conclusion": conclusion,
                "certificates": certificates, "diagonal_status": diagonal_status,
                "point_quadratic_values": [str(_quadratic(quadric, p)) for p in offsets],
                "candidates": candidates, "frontier_indices": frontier,
                "pareto_scope": "listed_finite_rational_affine_catalogue",
                "search": {"base_matrices_examined": examined, "budget_exhausted": exhausted},
                "scope": "finite labelled task points; no separation claim for every point on opposite sides of a curved wall"}
    except (ValueError, TypeError, KeyError, ZeroDivisionError) as error:
        return {"status": "INVALID_INPUT", "conclusion": "INVALID_CHART_SPECIFICATION",
                "certificates": [], "candidates": [], "frontier_indices": [], "scope": str(error)}


solve = solve_chart
