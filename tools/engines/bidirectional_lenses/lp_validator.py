"""Standalone arithmetic validation of Q73 LP certificates; no producer imports.

Dual generators are derived independently by generic Gaussian elimination.
"""
from fractions import Fraction
from itertools import combinations
import re


class LPValidationError(ValueError):
    pass


def _lpv_require(condition, message):
    if not condition:
        raise LPValidationError(message)


def _lpv_q(value):
    if isinstance(value, Fraction):
        return value
    _lpv_require(type(value) is int or isinstance(value, str), "Rational input must be integer or string")
    if type(value) is int:
        _lpv_require(abs(value) <= 9007199254740991, "Numeric literals must be safe integers; use a rational string")
        return Fraction(value)
    _lpv_require(value.isascii(), "Rational input strings must be ASCII")
    text = value.strip(" \t\n\r\f\v")
    try:
        if re.fullmatch(r"[+-]?[0-9]+[ \t\n\r\f\v]*/[ \t\n\r\f\v]*[+-]?[0-9]+", text):
            numerator, denominator = text.split("/")
            return Fraction(int(numerator), int(denominator))
        _lpv_require(re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", text) is not None, "Invalid rational parameter syntax")
        return Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise LPValidationError("Invalid rational parameter") from exc


def _lpv_vector(value):
    return tuple(map(_lpv_q, value))


def _lpv_dot(a, b):
    _lpv_require(len(a) == len(b), "Dot-product dimension mismatch")
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def _lpv_unique_solution(rows, rhs, variables):
    matrix = [list(a) + [b] for a, b in zip(rows, rhs)]
    pivots, next_row = [], 0
    for j in range(variables):
        pivot = next((i for i in range(next_row, len(matrix)) if matrix[i][j]), None)
        if pivot is None:
            continue
        matrix[pivot], matrix[next_row] = matrix[next_row], matrix[pivot]
        scale = matrix[next_row][j]
        matrix[next_row] = [v / scale for v in matrix[next_row]]
        for i in range(len(matrix)):
            if i != next_row:
                scale = matrix[i][j]
                matrix[i] = [x - scale * y for x, y in zip(matrix[i], matrix[next_row])]
        pivots.append(j)
        next_row += 1
    if any(not any(row[:-1]) and row[-1] for row in matrix) or len(pivots) != variables:
        return None
    solution = [Fraction(0)] * variables
    for i, j in enumerate(pivots):
        solution[j] = matrix[i][-1]
    return tuple(solution)


def _lpv_rank(rows):
    if not rows:
        return 0
    matrix, pivot_row = [list(a) for a in rows], 0
    for column in range(len(matrix[0])):
        row = next((i for i in range(pivot_row, len(matrix)) if matrix[i][column]), None)
        if row is None:
            continue
        matrix[row], matrix[pivot_row] = matrix[pivot_row], matrix[row]
        for i in range(pivot_row + 1, len(matrix)):
            scale = matrix[i][column] / matrix[pivot_row][column]
            matrix[i] = [a - scale * b for a, b in zip(matrix[i], matrix[pivot_row])]
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    return pivot_row


def _lpv_dual_generators(A, c):
    m, vertices, rays = len(A), set(), set()
    for count in range(3):
        for support in combinations(range(m), count):
            rows = [[A[j][k] for j in support] for k in range(2)]
            weights = _lpv_unique_solution(rows, c, count)
            if weights is not None and all(w >= 0 for w in weights):
                vector = [Fraction(0)] * m
                for j, w in zip(support, weights):
                    vector[j] = w
                vertices.add(tuple(vector))
    for count in range(1, 4):
        for support in combinations(range(m), count):
            rows = [[A[j][k] for j in support] for k in range(2)] + [[Fraction(1)] * count]
            weights = _lpv_unique_solution(rows, [Fraction(0), Fraction(0), Fraction(1)], count)
            if weights is not None and all(w > 0 for w in weights):
                vector = [Fraction(0)] * m
                for j, w in zip(support, weights):
                    vector[j] = w
                rays.add(tuple(vector))
    return sorted(vertices), sorted(rays)


def _lpv_cone_member(generators, target):
    if not any(target):
        return True
    for count in (1, 2):
        for support in combinations(range(len(generators)), count):
            coefficients = _lpv_unique_solution([[generators[j][k] for j in support] for k in range(2)], target, count)
            if coefficients is not None and all(t >= 0 for t in coefficients):
                return True
    return False


def _lpv_primal_point(A, b, x):
    x = _lpv_vector(x)
    _lpv_require(len(x) == 2 and all(_lpv_dot(a, x) <= z for a, z in zip(A, b)), "Invalid primal feasible point")
    return x


def _lpv_dual_point(A, c, y):
    y = _lpv_vector(y)
    _lpv_require(len(y) == len(A) and all(v >= 0 for v in y), "Invalid nonnegative dual point")
    _lpv_require(tuple(sum((a[k] * v for a, v in zip(A, y)), Fraction(0)) for k in range(2)) == tuple(c), "Dual equations fail")
    return y


def _lpv_pair(A, b, c, x, y):
    x, y = _lpv_primal_point(A, b, x), _lpv_dual_point(A, c, y)
    _lpv_require(_lpv_dot(c, x) == _lpv_dot(b, y), "Duality gap is nonzero")
    return x, y


def _lpv_polyhedron(A, b, face):
    _lpv_require([_lpv_vector(a) for a in face["A"]] == list(A) and _lpv_vector(face["b"]) == tuple(b), "Wrong polyhedron inequalities")
    anchor = _lpv_primal_point(A, b, face["anchor"])
    generators = [_lpv_primal_point(A, b, x) for x in face["generators"]]
    _lpv_require(bool(generators), "Missing polyhedron generator points")
    rays = [_lpv_vector(v) for v in face["rays"]]
    _lpv_require(all(len(v) == 2 and any(v) and all(_lpv_dot(a, v) <= 0 for a in A) for v in rays), "Invalid primal recession ray")
    vertices = set()
    for i, j in combinations(range(len(A)), 2):
        x = _lpv_unique_solution([A[i], A[j]], [b[i], b[j]], 2)
        if x is not None and all(_lpv_dot(a, x) <= z for a, z in zip(A, b)):
            vertices.add(x)
    _lpv_require([_lpv_vector(x) for x in face["vertices"]] == sorted(vertices), "Incomplete or spurious primal vertex list")
    rank = _lpv_rank(A)
    if rank == 2:
        _lpv_require(bool(vertices), "Nonempty pointed polyhedron must have a vertex")
        _lpv_require(vertices <= set(generators), "Missing extreme-point generator")
        for a in A:
            if any(a):
                for direction in ((-a[1], a[0]), (a[1], -a[0])):
                    if all(_lpv_dot(row, direction) <= 0 for row in A):
                        _lpv_require(_lpv_cone_member(rays, direction), "Missing extreme recession direction")
    elif rank == 1:
        normal = next(a for a in A if any(a))
        coordinate = next(j for j in range(2) if normal[j])
        lower, upper = [], []
        for a, bound in zip(A, b):
            ratio = a[coordinate] / normal[coordinate]
            if ratio > 0:
                upper.append(bound / ratio)
            elif ratio < 0:
                lower.append(bound / ratio)
        tangent = (-normal[1], normal[0])
        _lpv_require(_lpv_cone_member(rays, tangent) and _lpv_cone_member(rays, tuple(-v for v in tangent)), "Missing lineality direction")
        projections = [_lpv_dot(normal, x) for x in generators]
        if lower:
            _lpv_require(min(projections) == max(lower), "Missing lower quotient endpoint")
        else:
            _lpv_require(any(_lpv_dot(normal, v) < 0 for v in rays), "Missing lower unbounded quotient direction")
        if upper:
            _lpv_require(max(projections) == min(upper), "Missing upper quotient endpoint")
        else:
            _lpv_require(any(_lpv_dot(normal, v) > 0 for v in rays), "Missing upper unbounded quotient direction")
    else:
        for direction in ((Fraction(1), Fraction(0)), (Fraction(-1), Fraction(0)), (Fraction(0), Fraction(1)), (Fraction(0), Fraction(-1))):
            _lpv_require(_lpv_cone_member(rays, direction), "Full-plane recession cone is incomplete")
    dimension = _lpv_rank([tuple(v[k] - anchor[k] for k in range(2)) for v in generators] + rays)
    _lpv_require(face["dimension"] == dimension and face["bounded"] == (not rays), "Wrong face dimension or boundedness")
    _lpv_require(face["generator_semantics"] == "conv(generators)+cone(rays)", "Wrong primal generator semantics")
    return dimension


def _lpv_verify_result(model, result):
    """Verify statuses, complete real solution faces, and certificates directly."""
    A, b, c = [_lpv_vector(a) for a in model["A"]], _lpv_vector(model["b"]), _lpv_vector(model["c"])
    _lpv_require(result["model"] == {"A": [[str(x) for x in a] for a in A], "b": list(map(str, b)), "c": list(map(str, c))}, "Model changed")
    p, d, coupling = result["primal"], result["dual"], result["coupling"]
    dv, dr = _lpv_dual_generators(A, c)
    _lpv_require([_lpv_vector(v) for v in d["vertices"]] == dv, "Dual vertex enumeration is incomplete")
    _lpv_require([_lpv_vector(v) for v in d["rays"]] == dr, "Dual recession enumeration is incomplete")
    _lpv_require(p["status"] in ("optimal", "infeasible", "unbounded") and d["status"] in ("optimal", "infeasible", "unbounded"), "Unknown LP status")
    if p["status"] == "infeasible":
        y = _lpv_dual_point(A, (Fraction(0), Fraction(0)), p["farkas"])
        _lpv_require(_lpv_dot(b, y) < 0, "Farkas scalar is not negative")
    else:
        _lpv_primal_point(A, b, p["feasible_point"])
        _lpv_polyhedron(A, b, p["feasible_region"])
    if d["status"] == "infeasible":
        direction = _lpv_vector(d["infeasibility_witness"])
        _lpv_require(len(direction) == 2 and all(_lpv_dot(a, direction) <= 0 for a in A) and _lpv_dot(c, direction) > 0, "Invalid dual separating witness")
        _lpv_require(not dv, "Feasible dual mislabeled infeasible")
    else:
        _lpv_dual_point(A, c, d["feasible_point"])
    if p["status"] == "unbounded":
        direction = _lpv_vector(p["improving_ray"])
        _lpv_require(len(direction) == 2 and all(_lpv_dot(a, direction) <= 0 for a in A) and _lpv_dot(c, direction) > 0, "Invalid primal improving ray")
        _lpv_require(d["status"] == "infeasible", "Unbounded primal requires infeasible dual")
    if d["status"] == "unbounded":
        ray = _lpv_dual_point(A, (Fraction(0), Fraction(0)), d["improving_ray"])
        _lpv_require(_lpv_dot(b, ray) < 0 and p["status"] == "infeasible", "Invalid dual improving ray")
    if p["status"] != "optimal":
        _lpv_require(d["status"] != "optimal" and coupling["status"] == "infeasible" and coupling["fiber_cardinality"] == "zero" and coupling["classification"] == "coupled_infeasible", "Invalid empty optimal-pair fiber")
        return True
    _lpv_require(d["status"] == "optimal", "One-sided optimal status")
    x, y = _lpv_pair(A, b, c, p["optimal_point"], d["optimal_point"])
    value = _lpv_dot(c, x)
    _lpv_require(_lpv_q(p["value"]) == value == _lpv_q(d["value"]), "Incorrect optimal value")
    pdim = _lpv_polyhedron(A + [c, tuple(-v for v in c)], b + (value, -value), p["optimal_face"])
    expected_vertices = [v for v in dv if _lpv_dot(b, v) == value]
    expected_rays = [v for v in dr if not _lpv_dot(b, v)]
    df = d["optimal_face"]
    _lpv_require([_lpv_vector(v) for v in df["vertices"]] == expected_vertices and [_lpv_vector(v) for v in df["rays"]] == expected_rays, "Incomplete dual optimal face")
    anchor = _lpv_dual_point(A, c, df["anchor"])
    _lpv_require(_lpv_dot(b, anchor) == value, "Dual optimal-face anchor is suboptimal")
    ddim = _lpv_rank([tuple(a - v for a, v in zip(z, anchor)) for z in expected_vertices] + expected_rays)
    _lpv_require(df["dimension"] == ddim and df["bounded"] == (not expected_rays), "Wrong dual optimal-face dimension")
    dimension = pdim + ddim
    _lpv_require(coupling["status"] == "feasible" and coupling["fiber_dimension"] == dimension and coupling["fiber_cardinality"] == ("one" if dimension == 0 else "continuum") and coupling["classification"] == ("unique_sync" if dimension == 0 else "ambiguous_multi_lift"), "Incorrect optimal-pair cardinality")
    _lpv_require(len(result["complementary_slackness"]) == len(A), "Missing complementary-slackness rows")
    for i, row in enumerate(result["complementary_slackness"]):
        slack = b[i] - _lpv_dot(A[i], x)
        _lpv_require(row == {"index": i, "slack": str(slack), "dual": str(y[i]), "active": slack == 0, "positive": y[i] > 0, "product": "0"}, "Incorrect complementary-slackness predicate")
    return True


def _lpv_strict_certificate(rows, bounds, strict, certificate):
    weights = _lpv_vector(certificate["multipliers"])
    _lpv_require(len(weights) == len(rows) and all(w >= 0 for w in weights), "Invalid Farkas multiplier vector")
    for j in range(3):
        _lpv_require(sum((w * a[j] for w, a in zip(weights, rows)), Fraction(0)) == 0, "Farkas linear combination is not zero")
    rhs = _lpv_dot(weights, bounds)
    has_strict = any(w > 0 and s for w, s in zip(weights, strict))
    _lpv_require(rhs < 0 or (rhs == 0 and has_strict), "Strict Farkas alternative does not contradict feasibility")
    _lpv_require(_lpv_q(certificate["rhs"]) == rhs and certificate["strict"] == has_strict, "Incorrect derived Farkas bound")


def _lpv_in_cell(t, cell):
    lower = None if cell["lower"] is None else _lpv_q(cell["lower"])
    upper = None if cell["upper"] is None else _lpv_q(cell["upper"])
    if cell["kind"] == "point":
        return t == lower == upper
    return (lower is None or lower < t) and (upper is None or t < upper)


def _lpv_verify_dependencies(model, index, certificate):
    """Verify full parameter partition and both directions of exact provenance.

    Every positive dependency needs an actual changed optimal pair. Every absent
    primal mark needs strict Farkas certificates for all variation alternatives;
    absent dual marks follow from independently reconstructed vertex/ray ranges.
    """
    A, b, c = [_lpv_vector(a) for a in model["A"]], _lpv_vector(model["b"]), _lpv_vector(model["c"])
    _lpv_require(certificate["scope"] == "all_rational_fixed_complement_optimal_pairs", "Wrong dependency scope")
    _lpv_require(certificate["source"] == {"parameter": "b", "index": index, "baseline": str(b[index])}, "Wrong dependency source")
    vertices, rays = _lpv_dual_generators(A, c)
    _lpv_require([_lpv_vector(v) for v in certificate["dual_vertices"]] == vertices and [_lpv_vector(v) for v in certificate["dual_rays"]] == rays, "Parametric generator enumeration incomplete")
    vertex_costs = [(_lpv_dot(b, v) - b[index] * v[index], v[index]) for v in vertices]
    ray_costs = [(_lpv_dot(b, v) - b[index] * v[index], v[index]) for v in rays]
    for key, costs in (("vertex_costs", vertex_costs), ("ray_costs", ray_costs)):
        _lpv_require(certificate[key] == [{"constant": str(a), "slope": str(d)} for a, d in costs], "Wrong affine objective")
    roots = {-a / slope for a, slope in ray_costs if slope}
    for (a, slope), (aa, ss) in combinations(vertex_costs, 2):
        if slope != ss:
            roots.add((aa - a) / (slope - ss))
    roots = sorted(roots)
    _lpv_require(_lpv_vector(certificate["critical_values"]) == tuple(roots), "Missing critical parameter value")
    expected_cells, limits = [], [None] + roots + [None]
    for lo, hi in zip(limits, limits[1:]):
        expected_cells.append(("open_interval", lo, hi))
        if hi is not None:
            expected_cells.append(("point", hi, hi))
    cells = certificate["cells"]
    _lpv_require(len(cells) == len(expected_cells), "Missing sign-arrangement cell")
    eligible = []
    for i, (cell, (kind, lo, hi)) in enumerate(zip(cells, expected_cells)):
        _lpv_require((cell["kind"], None if cell["lower"] is None else _lpv_q(cell["lower"]), None if cell["upper"] is None else _lpv_q(cell["upper"])) == (kind, lo, hi), "Malformed sign cell")
        t = _lpv_q(cell["sample"])
        _lpv_require(_lpv_in_cell(t, cell), "Sample outside sign cell")
        negative = [j for j, (a, slope) in enumerate(ray_costs) if a + slope * t < 0]
        if not vertices or negative:
            _lpv_require(cell["coupled_status"] == "infeasible" and cell["negative_ray_indices"] == negative and cell["reason"] == ("dual_infeasible" if not vertices else "primal_infeasible"), "False coupled infeasibility")
            continue
        values = [a + slope * t for a, slope in vertex_costs]
        value = min(values)
        iv = [j for j, v in enumerate(values) if v == value]
        ir = [j for j, (a, slope) in enumerate(ray_costs) if a + slope * t == 0]
        _lpv_require(cell["coupled_status"] == "feasible" and cell["optimal_vertex_indices"] == iv and cell["zero_ray_indices"] == ir, "False optimal-face sign cell")
        a, slope = vertex_costs[iv[0]]
        _lpv_require(cell["value_affine"] == {"constant": str(a), "slope": str(slope)}, "Incorrect affine value on cell")
        expected_ranges = []
        for k in range(len(A)):
            low = min(vertices[j][k] for j in iv)
            high = None if any(rays[j][k] > 0 for j in ir) else max(vertices[j][k] for j in iv)
            expected_ranges.append({"min": str(low), "max": None if high is None else str(high), "max_unbounded": high is None, "can_be_positive": high is None or high > 0, "can_be_zero": low == 0})
        _lpv_require(cell["dual_coordinate_ranges"] == expected_ranges, "False coordinate range on sign cell")
        if kind != "point" or t != b[index]:
            _lpv_require(t != b[index], "Changed parameter witness uses unchanged baseline")
            eligible.append(i)
    if certificate["base_status"] == "no_optimal_pair":
        _lpv_require(certificate["base_witness"] is None and all(not indices for indices in certificate["dependent"].values()), "Dependency without base state")
        _lpv_require(not any(cell["coupled_status"] == "feasible" and _lpv_in_cell(b[index], cell) for cell in cells), "Base optimal pair incorrectly omitted")
        return True
    x0, y0 = _lpv_pair(A, b, c, certificate["base_witness"]["x"], certificate["base_witness"]["y"])
    _lpv_require(certificate["perturbations_exist"] == bool(eligible), "Wrong empty-perturbation classification")
    expected_objective = [index] if eligible else []
    _lpv_require(certificate["dependent"]["dual_objective"] == expected_objective, "Wrong coefficient dependency")
    active0 = [_lpv_dot(a, x0) == z for a, z in zip(A, b)]
    positive0 = [v > 0 for v in y0]
    expected_dual = {"dual_coordinates": [], "dual_positive": []}
    for j in range(len(A)):
        for mark in expected_dual:
            for k in eligible:
                bounds = cells[k]["dual_coordinate_ranges"][j]
                lo = _lpv_q(bounds["min"])
                hi = None if bounds["max"] is None else _lpv_q(bounds["max"])
                varied = (lo != y0[j] or hi is None or hi != y0[j]) if mark == "dual_coordinates" else ((lo == 0) if positive0[j] else (hi is None or hi > 0))
                if varied:
                    expected_dual[mark].append(j)
                    break
    for key, indices in expected_dual.items():
        _lpv_require(certificate["dependent"][key] == indices, "False complete dual dependency map")
    mark_counts = {"primal_coordinates": 2, "dual_coordinates": len(A), "primal_active": len(A), "dual_positive": len(A)}
    for mark, count in mark_counts.items():
        indices = certificate["dependent"][mark]
        _lpv_require(indices == sorted(set(indices)) and all(0 <= j < count for j in indices), "Malformed dependent index set")
        for j in range(count):
            key = mark + ":" + str(j)
            if j in indices:
                w = certificate["witnesses"][key]
                t = _lpv_q(w["parameter"])
                _lpv_require(w["cell"] in eligible and t != b[index] and _lpv_in_cell(t, cells[w["cell"]]), "Invalid counterfactual parameter witness")
                bb = list(b)
                bb[index] = t
                x, y = _lpv_pair(A, bb, c, w["x"], w["y"])
                varied = {"primal_coordinates": lambda: x[j] != x0[j], "dual_coordinates": lambda: y[j] != y0[j], "primal_active": lambda: (_lpv_dot(A[j], x) == bb[j]) != active0[j], "dual_positive": lambda: (y[j] > 0) != positive0[j]}[mark]()
                _lpv_require(varied, "Highlighted mark does not change")
                continue
            invariant = certificate["invariance_certificates"][key]
            if mark in expected_dual:
                _lpv_require(invariant == {"kind": "all_parametric_dual_face_ranges", "cells": eligible}, "Incorrect dual invariance coverage")
                continue
            _lpv_require(invariant["kind"] == "strict_fourier_motzkin_alternatives", "Missing strict primal invariance certificate")
            records = {(t["cell"], t["baseline_side"], t["variation"]): t["certificate"] for t in invariant["tests"]}
            _lpv_require(len(records) == len(invariant["tests"]), "Duplicate invariance alternative")
            expected_keys = set()
            for cell_index in eligible:
                cell = cells[cell_index]
                rows = [(Fraction(-int(k == index)),) + a for k, a in enumerate(A)]
                rhs = [Fraction(0) if k == index else z for k, z in enumerate(b)]
                strict = [False] * len(rows)
                alpha, beta = _lpv_q(cell["value_affine"]["constant"]), _lpv_q(cell["value_affine"]["slope"])
                rows.extend([(-beta,) + c, (beta,) + tuple(-v for v in c)])
                rhs.extend([alpha, -alpha])
                strict.extend([False, False])
                if cell["lower"] is not None:
                    rows.append((Fraction(-1), Fraction(0), Fraction(0)))
                    rhs.append(-_lpv_q(cell["lower"]))
                    strict.append(cell["kind"] == "open_interval")
                if cell["upper"] is not None:
                    rows.append((Fraction(1), Fraction(0), Fraction(0)))
                    rhs.append(_lpv_q(cell["upper"]))
                    strict.append(cell["kind"] == "open_interval")
                exclusions = [(None, [], [], [])] if cell["kind"] == "point" else [(0, [(Fraction(1), Fraction(0), Fraction(0))], [b[index]], [True]), (1, [(Fraction(-1), Fraction(0), Fraction(0))], [-b[index]], [True])]
                if mark == "primal_coordinates":
                    row = tuple(Fraction(int(k == j + 1)) for k in range(3))
                    variations = [([row], [x0[j]], [True]), ([tuple(-v for v in row)], [-x0[j]], [True])]
                else:
                    row = (Fraction(-int(j == index)),) + A[j]
                    bound = Fraction(0) if j == index else b[j]
                    variations = [([row], [bound], [True])] if active0[j] else [([row, tuple(-v for v in row)], [bound, -bound], [False, False])]
                for side, erows, erhs, estrict in exclusions:
                    for variation, (vrows, vrhs, vstrict) in enumerate(variations):
                        test_key = (cell_index, side, variation)
                        expected_keys.add(test_key)
                        _lpv_require(test_key in records, "Missing universal primal invariance alternative")
                        _lpv_strict_certificate(rows + erows + vrows, rhs + erhs + vrhs, strict + estrict + vstrict, records[test_key])
            _lpv_require(set(records) == expected_keys, "Spurious universal invariance alternatives")
    return True


def _lpv_keys(value, keys, label):
    _lpv_require(isinstance(value, dict) and set(value) == set(keys), label + ": unexpected or missing fields")


def _lpv_canonical(value):
    _lpv_require(isinstance(value, str), "Expected canonical rational string")
    try:
        parsed = Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise LPValidationError("Invalid rational string") from exc
    _lpv_require(str(parsed) == value, "Noncanonical rational string")


def _lpv_canonical_vector(value, size=None):
    _lpv_require(isinstance(value, list) and (size is None or len(value) == size), "Rational vector has wrong shape")
    for x in value:
        _lpv_canonical(x)


def _lpv_int(value):
    _lpv_require(type(value) is int, "Expected integer index or dimension")


def _lpv_bool(value):
    _lpv_require(type(value) is bool, "Expected Boolean predicate")


def _lpv_indices(value, maximum=None):
    _lpv_require(isinstance(value, list), "Expected index list")
    for i in value:
        _lpv_int(i)
        _lpv_require(i >= 0 and (maximum is None or i < maximum), "Index out of range")
    _lpv_require(value == sorted(set(value)), "Index list must be sorted without duplicates")


def _lpv_matrix(value, rows=None, columns=None):
    _lpv_require(isinstance(value, list) and (rows is None or len(value) == rows), "Matrix has wrong row count")
    for row in value:
        _lpv_canonical_vector(row, columns)


def _lpv_optional_vector(value, size):
    if value is not None:
        _lpv_canonical_vector(value, size)


def _lpv_model_schema(model, canonical=False):
    _lpv_keys(model, ("A", "b", "c"), "LP model")
    _lpv_require(isinstance(model["A"], list) and isinstance(model["b"], list) and isinstance(model["c"], list), "LP model arrays required")
    _lpv_require(len(model["A"]) == len(model["b"]) and len(model["c"]) == 2, "LP model dimensions disagree")
    _lpv_require(all(isinstance(a, list) and len(a) == 2 for a in model["A"]), "Primal dimension must equal two")
    for value in [x for a in model["A"] for x in a] + model["b"] + model["c"]:
        _lpv_require(type(value) is int or isinstance(value, str), "Rational input must be integer or string")
        _lpv_q(value)
        if canonical:
            _lpv_canonical(value)


def _lpv_primal_face_schema(face):
    _lpv_keys(face, ("A", "b", "anchor", "vertices", "generators", "rays", "dimension", "bounded", "generator_semantics"), "Primal face")
    _lpv_matrix(face["A"], columns=2)
    _lpv_canonical_vector(face["b"], len(face["A"]))
    _lpv_canonical_vector(face["anchor"], 2)
    for key in ("vertices", "generators", "rays"):
        _lpv_matrix(face[key], columns=2)
    _lpv_int(face["dimension"])
    _lpv_bool(face["bounded"])
    _lpv_require(face["generator_semantics"] == "conv(generators)+cone(rays)", "Wrong primal face semantics")


def _lpv_dual_face_schema(face, size):
    _lpv_keys(face, ("vertices", "rays", "anchor", "dimension", "bounded", "generator_semantics"), "Dual face")
    _lpv_matrix(face["vertices"], columns=size)
    _lpv_matrix(face["rays"], columns=size)
    _lpv_canonical_vector(face["anchor"], size)
    _lpv_int(face["dimension"])
    _lpv_bool(face["bounded"])
    _lpv_require(face["generator_semantics"] == "conv(vertices)+cone(rays)", "Wrong dual face semantics")


def _lpv_analysis_schema(model, result):
    _lpv_model_schema(model)
    m = len(model["A"])
    _lpv_keys(result, ("model", "convention", "primal", "dual", "coupling", "complementary_slackness", "selection"), "LP analysis")
    _lpv_model_schema(result["model"], canonical=True)
    _lpv_require(result["convention"] == "primal_max_dual_min", "Wrong primal/dual convention")
    _lpv_require(result["selection"] == "Displayed witnesses are deterministic computational choices, not canonical or equivariant lifts.", "Wrong witness selection claim")
    p, d = result["primal"], result["dual"]
    _lpv_require(isinstance(p, dict) and p.get("status") in ("optimal", "infeasible", "unbounded"), "Invalid primal status")
    _lpv_require(isinstance(d, dict) and d.get("status") in ("optimal", "infeasible", "unbounded"), "Invalid dual status")
    pkeys = ("status", "feasible_point", "vertices", "optimal_point", "value", "improving_ray", "farkas", "optimal_face")
    _lpv_keys(p, pkeys + (("feasible_region",) if p["status"] != "infeasible" else ()), "Primal certificate")
    _lpv_keys(d, ("status", "feasible_point", "vertices", "rays", "optimal_point", "value", "improving_ray", "infeasibility_witness", "optimal_face"), "Dual certificate")
    _lpv_matrix(p["vertices"], columns=2)
    _lpv_matrix(d["vertices"], columns=m)
    _lpv_matrix(d["rays"], columns=m)
    for side, size in ((p, 2), (d, m)):
        for key in ("feasible_point", "optimal_point", "improving_ray"):
            _lpv_optional_vector(side[key], size)
        if side["value"] is not None:
            _lpv_canonical(side["value"])
        _lpv_require((side["feasible_point"] is None) == (side["status"] == "infeasible"), "Wrong feasible-base presence")
        _lpv_require((side["optimal_point"] is not None) == (side["status"] == "optimal"), "Wrong optimum witness presence")
        _lpv_require((side["value"] is not None) == (side["status"] == "optimal"), "Wrong optimal-value presence")
        _lpv_require((side["optimal_face"] is not None) == (side["status"] == "optimal"), "Wrong optimal-face presence")
        _lpv_require((side["improving_ray"] is not None) == (side["status"] == "unbounded"), "Wrong improving-ray presence")
    _lpv_optional_vector(p["farkas"], m)
    _lpv_optional_vector(d["infeasibility_witness"], 2)
    _lpv_require((p["farkas"] is not None) == (p["status"] == "infeasible"), "Wrong primal Farkas presence")
    _lpv_require((d["infeasibility_witness"] is not None) == (d["status"] == "infeasible"), "Wrong dual separation presence")
    if p["status"] != "infeasible":
        _lpv_primal_face_schema(p["feasible_region"])
        _lpv_require(p["vertices"] == p["feasible_region"]["vertices"], "Mismatched primal vertex summaries")
    else:
        _lpv_require(p["vertices"] == [], "Infeasible primal has vertices")
    if p["status"] == "optimal":
        _lpv_primal_face_schema(p["optimal_face"])
        _lpv_dual_face_schema(d["optimal_face"], m)
    coupling = result["coupling"]
    _lpv_keys(coupling, ("status", "classification", "law", "fiber_cardinality", "fiber_dimension", "reason"), "LP coupling")
    _lpv_require(coupling["law"] == "primal_dual_optimal_pair", "Wrong coupling law")
    if coupling["fiber_dimension"] is not None:
        _lpv_int(coupling["fiber_dimension"])
    _lpv_require((coupling["fiber_dimension"] is not None) == (p["status"] == "optimal"), "Wrong fiber dimension presence")
    reason = "All optimal lifts are the Cartesian product of the stated primal and dual optimal faces." if p["status"] == "optimal" else "No feasible primal point; Farkas multiplier names the inconsistent constraint combination." if p["status"] == "infeasible" else "The primal objective improves along a feasible recession ray; no dual feasible vector exists."
    _lpv_require(coupling["reason"] == reason, "Incorrect coupled diagnostic")
    _lpv_require(isinstance(result["complementary_slackness"], list), "Complementary-slackness list required")
    if p["status"] != "optimal":
        _lpv_require(result["complementary_slackness"] == [], "No optimal-pair witnesses exist")
    for row in result["complementary_slackness"]:
        _lpv_keys(row, ("index", "slack", "dual", "active", "positive", "product"), "Complementary-slackness row")
        _lpv_int(row["index"])
        for key in ("slack", "dual", "product"):
            _lpv_canonical(row[key])
        _lpv_bool(row["active"])
        _lpv_bool(row["positive"])


def _lpv_dependency_schema(model, index, certificate):
    _lpv_model_schema(model)
    m = len(model["A"])
    _lpv_int(index)
    _lpv_require(0 <= index < m, "Dependency source out of range")
    _lpv_keys(certificate, ("scope", "source", "semantics", "base_witness", "perturbations_exist", "dependent", "witnesses", "invariance_certificates", "critical_values", "dual_vertices", "dual_rays", "vertex_costs", "ray_costs", "cells", "base_status"), "LP global dependency")
    _lpv_keys(certificate["source"], ("parameter", "index", "baseline"), "LP source mark")
    _lpv_int(certificate["source"]["index"])
    _lpv_canonical(certificate["source"]["baseline"])
    _lpv_require(certificate["semantics"] == "A mark is dependent iff some rational t != baseline and some optimal pair at t changes that mark relative to the stated base pair.", "Incorrect dependency quantification")
    _lpv_require(certificate["base_status"] in ("no_optimal_pair", "optimal_pair"), "Invalid base-pair status")
    _lpv_bool(certificate["perturbations_exist"])
    if certificate["base_status"] == "optimal_pair":
        _lpv_keys(certificate["base_witness"], ("x", "y"), "Base optimal pair")
        _lpv_canonical_vector(certificate["base_witness"]["x"], 2)
        _lpv_canonical_vector(certificate["base_witness"]["y"], m)
    else:
        _lpv_require(certificate["base_witness"] is None and not certificate["perturbations_exist"], "No-base dependency must be undefined")
    counts = {"dual_objective": m, "primal_coordinates": 2, "dual_coordinates": m, "primal_active": m, "dual_positive": m}
    _lpv_keys(certificate["dependent"], counts, "Dependency mark families")
    for key, size in counts.items():
        _lpv_indices(certificate["dependent"][key], size)
    _lpv_canonical_vector(certificate["critical_values"])
    _lpv_matrix(certificate["dual_vertices"], columns=m)
    _lpv_matrix(certificate["dual_rays"], columns=m)
    for key in ("vertex_costs", "ray_costs"):
        _lpv_require(isinstance(certificate[key], list), "Affine cost list required")
        for item in certificate[key]:
            _lpv_keys(item, ("constant", "slope"), "Affine cost")
            _lpv_canonical(item["constant"])
            _lpv_canonical(item["slope"])
    _lpv_require(isinstance(certificate["cells"], list), "Sign-cell list required")
    ncell, nv, nr = len(certificate["cells"]), len(certificate["dual_vertices"]), len(certificate["dual_rays"])
    for cell in certificate["cells"]:
        _lpv_require(isinstance(cell, dict) and cell.get("coupled_status") in ("feasible", "infeasible"), "Invalid sign-cell status")
        keys = ("kind", "lower", "upper", "sample", "coupled_status", "reason", "negative_ray_indices", "optimal_vertex_indices", "zero_ray_indices", "value_affine")
        _lpv_keys(cell, keys + (("dual_coordinate_ranges",) if cell["coupled_status"] == "feasible" else ()), "Parametric sign cell")
        _lpv_require(cell["kind"] in ("point", "open_interval"), "Invalid sign-cell kind")
        for key in ("lower", "upper"):
            if cell[key] is not None:
                _lpv_canonical(cell[key])
        _lpv_canonical(cell["sample"])
        _lpv_indices(cell["negative_ray_indices"], nr)
        _lpv_indices(cell["optimal_vertex_indices"], nv)
        _lpv_indices(cell["zero_ray_indices"], nr)
        if cell["coupled_status"] == "infeasible":
            _lpv_require(cell["value_affine"] is None and cell["optimal_vertex_indices"] == [] and cell["zero_ray_indices"] == [], "Infeasible cell has optimal witnesses")
        else:
            _lpv_require(cell["reason"] is None and cell["negative_ray_indices"] == [], "Feasible cell has an infeasibility claim")
            _lpv_keys(cell["value_affine"], ("constant", "slope"), "Affine optimal value")
            _lpv_canonical(cell["value_affine"]["constant"])
            _lpv_canonical(cell["value_affine"]["slope"])
            _lpv_require(isinstance(cell["dual_coordinate_ranges"], list) and len(cell["dual_coordinate_ranges"]) == m, "Wrong dual coordinate-range count")
            for bounds in cell["dual_coordinate_ranges"]:
                _lpv_keys(bounds, ("min", "max", "max_unbounded", "can_be_positive", "can_be_zero"), "Dual coordinate range")
                _lpv_canonical(bounds["min"])
                if bounds["max"] is not None:
                    _lpv_canonical(bounds["max"])
                for key in ("max_unbounded", "can_be_positive", "can_be_zero"):
                    _lpv_bool(bounds[key])
    expected_witnesses = {mark + ":" + str(j) for mark in counts if mark != "dual_objective" for j in certificate["dependent"][mark]}
    expected_invariants = {mark + ":" + str(j) for mark, size in counts.items() if mark != "dual_objective" for j in range(size) if j not in certificate["dependent"][mark]} if certificate["base_status"] == "optimal_pair" else set()
    _lpv_keys(certificate["witnesses"], expected_witnesses, "Changed-mark witnesses")
    _lpv_keys(certificate["invariance_certificates"], expected_invariants, "Unchanged-mark certificates")
    for w in certificate["witnesses"].values():
        _lpv_keys(w, ("cell", "parameter", "x", "y"), "Changed optimal pair")
        _lpv_int(w["cell"])
        _lpv_require(0 <= w["cell"] < ncell, "Counterfactual cell index out of range")
        _lpv_canonical(w["parameter"])
        _lpv_canonical_vector(w["x"], 2)
        _lpv_canonical_vector(w["y"], m)
    for key, invariant in certificate["invariance_certificates"].items():
        if key.startswith("dual_"):
            _lpv_keys(invariant, ("kind", "cells"), "Dual invariance certificate")
            _lpv_indices(invariant["cells"], ncell)
        else:
            _lpv_keys(invariant, ("kind", "tests"), "Primal invariance certificate")
            _lpv_require(isinstance(invariant["tests"], list), "Alternative list required")
            for test in invariant["tests"]:
                _lpv_keys(test, ("cell", "baseline_side", "variation", "certificate"), "Strict Farkas alternative")
                _lpv_int(test["cell"])
                _lpv_require(0 <= test["cell"] < ncell, "Alternative cell out of range")
                _lpv_require(test["baseline_side"] is None or type(test["baseline_side"]) is int and test["baseline_side"] in (0, 1), "Invalid baseline exclusion")
                _lpv_int(test["variation"])
                _lpv_require(test["variation"] in (0, 1), "Invalid witness variation")
                f = test["certificate"]
                _lpv_keys(f, ("multipliers", "rhs", "strict"), "Strict Farkas multiplier certificate")
                _lpv_canonical_vector(f["multipliers"])
                _lpv_canonical(f["rhs"])
                _lpv_bool(f["strict"])


def validate_lp_analysis(model, analysis):
    """Validate exact schema and the complete primal/dual certificate."""
    _lpv_analysis_schema(model, analysis)
    return _lpv_verify_result(model, analysis)


def validate_lp_dependencies(model, index, dependency):
    """Validate exact schema and all existential/universal provenance claims."""
    _lpv_dependency_schema(model, index, dependency)
    return _lpv_verify_dependencies(model, index, dependency)


def validate_lp_certificate(model, analysis, dependencies, dependency_indices):
    """Entrypoint for static embedding in an isolated checker.

    `dependencies` is either a list aligned with `dependency_indices`, or a JSON
    object with exactly their canonical decimal-string keys. No producer import
    or feasibility solver is used during validation.
    """
    validate_lp_analysis(model, analysis)
    _lpv_indices(dependency_indices, len(model["A"]))
    if isinstance(dependencies, dict):
        _lpv_keys(dependencies, {str(i) for i in dependency_indices}, "LP dependency coverage")
        dependency_list = [dependencies[str(i)] for i in dependency_indices]
    else:
        _lpv_require(isinstance(dependencies, list) and len(dependencies) == len(dependency_indices), "LP dependency list coverage mismatch")
        dependency_list = dependencies
    for index, dependency in zip(dependency_indices, dependency_list):
        validate_lp_dependencies(model, index, dependency)
    return True


def _lpv_projection_kkt(B, d, E, f, reference, point, certificate):
    _lpv_keys(certificate, ("point", "equality_multipliers", "inequality_multipliers", "distance_squared"), "Euclidean projection KKT")
    _lpv_canonical_vector(certificate["point"], len(reference))
    _lpv_canonical_vector(certificate["equality_multipliers"], len(E))
    _lpv_canonical_vector(certificate["inequality_multipliers"], len(B))
    _lpv_canonical(certificate["distance_squared"])
    _lpv_require(_lpv_vector(certificate["point"]) == tuple(point), "KKT point differs from selected pair")
    equality = _lpv_vector(certificate["equality_multipliers"])
    inequality = _lpv_vector(certificate["inequality_multipliers"])
    _lpv_require(all(mult >= 0 for mult in inequality), "Negative KKT inequality multiplier")
    for row, bound, mult in zip(B, d, inequality):
        slack = bound - _lpv_dot(row, point)
        _lpv_require(slack >= 0 and mult * slack == 0, "KKT primal feasibility or complementarity fails")
    _lpv_require(all(_lpv_dot(row, point) == target for row, target in zip(E, f)), "KKT equality fails")
    for k in range(len(reference)):
        residual = point[k] - reference[k]
        residual += sum((mult * row[k] for mult, row in zip(equality, E)), Fraction(0))
        residual += sum((mult * row[k] for mult, row in zip(inequality, B)), Fraction(0))
        _lpv_require(residual == 0, "Euclidean KKT stationarity fails")
    distance = sum(((value - origin) ** 2 for value, origin in zip(point, reference)), Fraction(0))
    _lpv_require(_lpv_q(certificate["distance_squared"]) == distance, "Incorrect squared projection distance")
    return distance


def validate_lp_lift(model, analysis, baseline_witness, claim):
    """Independently certify the unique Euclidean nearest optimal pair.

    KKT sufficiency plus strict convexity proves global optimality and
    uniqueness; the validator never enumerates QP active sets or calls a solver.
    Equivariance of the selected pair is conditional on Euclidean isometries
    preserving the coupling relation. Multipliers need not be unique.
    """
    validate_lp_analysis(model, analysis)
    A, b, c = [_lpv_vector(a) for a in model["A"]], _lpv_vector(model["b"]), _lpv_vector(model["c"])
    m = len(A)
    _lpv_keys(baseline_witness, ("x", "y"), "Euclidean reference pair")
    for name, size in (("x", 2), ("y", m)):
        vector = baseline_witness[name]
        _lpv_require(isinstance(vector, list) and len(vector) == size, "Euclidean reference dimension mismatch")
        for value in vector:
            _lpv_require(type(value) is int or isinstance(value, str), "Euclidean reference must be rational")
            _lpv_q(value)
    x0, y0 = _lpv_vector(baseline_witness["x"]), _lpv_vector(baseline_witness["y"])
    _lpv_keys(claim, ("policy", "model", "baseline_witness", "status", "classification", "fiber_dimension", "witness", "distance_squared", "primal_kkt", "dual_kkt"), "Euclidean lift")
    _lpv_require(claim["policy"] == "euclidean", "Unsupported distance policy")
    _lpv_model_schema(claim["model"], canonical=True)
    _lpv_require(claim["model"] == analysis["model"], "Euclidean target model changed")
    _lpv_keys(claim["baseline_witness"], ("x", "y"), "Euclidean reference certificate")
    _lpv_canonical_vector(claim["baseline_witness"]["x"], 2)
    _lpv_canonical_vector(claim["baseline_witness"]["y"], m)
    _lpv_require(claim["baseline_witness"] == {"x": list(map(str, x0)), "y": list(map(str, y0))}, "Euclidean reference pair changed")
    _lpv_require(claim["status"] == analysis["coupling"]["status"] and claim["fiber_dimension"] == analysis["coupling"]["fiber_dimension"], "Euclidean target fiber mislabeled")
    if claim["status"] == "infeasible":
        _lpv_require(claim["classification"] == "coupled_infeasible" and all(claim[key] is None for key in ("witness", "distance_squared", "primal_kkt", "dual_kkt")), "Empty optimal fiber has a nearest-point claim")
        return True
    _lpv_int(claim["fiber_dimension"])
    _lpv_require(claim["classification"] == ("unique_sync" if claim["fiber_dimension"] == 0 else "canonical_equivariant_lift"), "Wrong explicit-metric lift classification")
    _lpv_keys(claim["witness"], ("x", "y"), "Nearest optimal pair")
    _lpv_canonical_vector(claim["witness"]["x"], 2)
    _lpv_canonical_vector(claim["witness"]["y"], m)
    _lpv_canonical(claim["distance_squared"])
    x, y = _lpv_pair(A, b, c, claim["witness"]["x"], claim["witness"]["y"])
    value = _lpv_q(analysis["primal"]["value"])
    primal_distance = _lpv_projection_kkt(A, b, [c], [value], x0, x, claim["primal_kkt"])
    dual_B = [tuple(Fraction(-int(i == j)) for j in range(m)) for i in range(m)]
    dual_E = [tuple(a[k] for a in A) for k in range(2)] + [b]
    dual_distance = _lpv_projection_kkt(dual_B, [Fraction(0)] * m, dual_E, c + (value,), y0, y, claim["dual_kkt"])
    _lpv_require(_lpv_q(claim["distance_squared"]) == primal_distance + dual_distance, "Wrong total squared distance")
    return True


