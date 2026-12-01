"""Q73 exact rational two-dimensional primal/dual LP and provenance.

Primal: maximize c*x subject to A*x <= b, x in R^2.
Dual: minimize b*y subject to transpose(A)*y=c, y >= 0.
Coefficients and certificates are rational; solution faces denote real sets.
Only Python's standard library is used. All public data are JSON serializable.
"""
from fractions import Fraction
from itertools import combinations
import re


def _q(value):
    if isinstance(value, (bool, float)):
        raise ValueError("Exact rationals must be safe integers or rational strings")
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        if abs(value) > 9007199254740991:
            raise ValueError("Numeric literals must be safe integers; use a rational string")
        return Fraction(value)
    if not isinstance(value, str):
        raise ValueError("Invalid rational parameter")
    if not value.isascii():
        raise ValueError("Rational input strings must be ASCII")
    text = value.strip(" \t\n\r\f\v")
    try:
        if re.fullmatch(r"[+-]?[0-9]+[ \t\n\r\f\v]*/[ \t\n\r\f\v]*[+-]?[0-9]+", text):
            numerator, denominator = text.split("/")
            return Fraction(int(numerator), int(denominator))
        if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", text):
            raise ValueError("Invalid rational syntax")
        return Fraction(text)
    except (ValueError, ZeroDivisionError, TypeError) as exc:
        raise ValueError("Invalid rational parameter: " + repr(value)) from exc


def _model(model):
    if not isinstance(model, dict) or not all(k in model for k in ("A", "b", "c")):
        raise ValueError("Expected model with A, b, c")
    A = [list(map(_q, row)) for row in model["A"]]
    b, c = list(map(_q, model["b"])), list(map(_q, model["c"]))
    if any(len(row) != 2 for row in A) or len(b) != len(A) or len(c) != 2:
        raise ValueError("Expected A with two columns, one b per row, and c of length two")
    return A, b, c


def _json(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, (tuple, list)):
        return [_json(x) for x in value]
    if isinstance(value, dict):
        return {k: _json(v) for k, v in value.items()}
    return value


def _dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def _det(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _rank(rows):
    rows = [list(row) for row in rows if any(row)]
    if not rows:
        return 0
    k = 0
    for j in range(len(rows[0])):
        pivot = next((i for i in range(k, len(rows)) if rows[i][j]), None)
        if pivot is None:
            continue
        rows[k], rows[pivot] = rows[pivot], rows[k]
        scale = rows[k][j]
        rows[k] = [x / scale for x in rows[k]]
        for i in range(k + 1, len(rows)):
            scale = rows[i][j]
            rows[i] = [x - scale * y for x, y in zip(rows[i], rows[k])]
        k += 1
        if k == len(rows):
            break
    return k


def _feasible(A, b, strict=None, dimension=None):
    """Fourier--Motzkin, with exact points or strict/weak Farkas certificates.

    Strict rows mean A_i*x < b_i. An infeasibility certificate is lambda>=0,
    lambda*A=0 and either lambda*b<0, or lambda*b=0 with positive weight on
    a strict row. No epsilon substitution is used.
    """
    n = len(A[0]) if A else (0 if dimension is None else dimension)
    m = len(A)
    strict = [False] * m if strict is None else list(strict)
    rows = [(tuple(a), z, strict[i], tuple(Fraction(int(i == j)) for j in range(m))) for i, (a, z) in enumerate(zip(A, b))]

    def reduce_rows(current):
        kept = {}
        for a, z, s, w in current:
            nonzero = next((abs(x) for x in a if x), None)
            if nonzero is None:
                if z < 0 or (z == 0 and s):
                    return None, {"multipliers": w, "rhs": z, "strict": s}
                continue
            a, z, w = tuple(x / nonzero for x in a), z / nonzero, tuple(x / nonzero for x in w)
            old = kept.get(a)
            if old is None or z < old[1] or (z == old[1] and s and not old[2]):
                kept[a] = (a, z, s, w)
        return list(kept.values()), None

    def solve(current, dim):
        current, contradiction = reduce_rows(current)
        if contradiction is not None:
            return None, contradiction
        if dim == 0:
            return [], None
        pos = [r for r in current if r[0][-1] > 0]
        neg = [r for r in current if r[0][-1] < 0]
        projected = [(a[:-1], z, s, w) for a, z, s, w in current if not a[-1]]
        for a, z, s, w in pos:
            for aa, zz, ss, ww in neg:
                p, q = a[-1], -aa[-1]
                projected.append((tuple(x / p + y / q for x, y in zip(a[:-1], aa[:-1])), z / p + zz / q, s or ss, tuple(x / p + y / q for x, y in zip(w, ww))))
        point, contradiction = solve(projected, dim - 1)
        if contradiction is not None:
            return None, contradiction
        lows, highs = [], []
        for a, z, s, _ in current:
            if a[-1]:
                bound = (z - _dot(a[:-1], point)) / a[-1]
                (highs if a[-1] > 0 else lows).append((bound, s))
        low = max((z for z, _ in lows), default=None)
        high = min((z for z, _ in highs), default=None)
        ls = any(s for z, s in lows if z == low)
        hs = any(s for z, s in highs if z == high)
        zero_ok = (low is None or low < 0 or (low == 0 and not ls)) and (high is None or high > 0 or (high == 0 and not hs))
        if zero_ok:
            value = Fraction(0)
        elif low is not None and high is not None:
            value = (low + high) / 2
        elif low is not None:
            value = low + int(ls)
        elif high is not None:
            value = high - int(hs)
        else:
            value = Fraction(0)
        return point + [value], None

    point, contradiction = solve(rows, n)
    return {"point": point, "infeasibility": contradiction}


def _unique_vectors(vectors):
    return [list(v) for v in sorted(set(tuple(v) for v in vectors))]


def _rays2(A):
    candidates = [[Fraction(1), Fraction(0)], [Fraction(-1), Fraction(0)], [Fraction(0), Fraction(1)], [Fraction(0), Fraction(-1)]]
    for a in A:
        candidates.extend([[-a[1], a[0]], [a[1], -a[0]], [-a[0], -a[1]]])
    rays = []
    for d in candidates:
        if any(d) and all(_dot(a, d) <= 0 for a in A):
            scale = sum(map(abs, d))
            rays.append([x / scale for x in d])
    return _unique_vectors(rays)


def _polyhedron(A, b, known_point=None):
    point = _feasible(A, b, dimension=2)["point"] if known_point is None else known_point
    if point is None:
        return None
    vertices = []
    for i, j in combinations(range(len(A)), 2):
        delta = _det(A[i], A[j])
        if not delta:
            continue
        x = [(b[i] * A[j][1] - A[i][1] * b[j]) / delta, (A[i][0] * b[j] - b[i] * A[j][0]) / delta]
        if all(_dot(a, x) <= z for a, z in zip(A, b)):
            vertices.append(x)
    vertices = _unique_vectors(vertices)
    generators = list(vertices) + [point]
    for a, z in zip(A, b):
        if any(a):
            boundary = _feasible(A + [[-v for v in a]], b + [-z], dimension=2)["point"]
            if boundary is not None:
                generators.append(boundary)
    generators = _unique_vectors(generators)
    rays = _rays2(A)
    dim = _rank([[v[k] - point[k] for k in range(2)] for v in generators] + rays)
    return {"A": A, "b": b, "anchor": point, "vertices": vertices, "generators": generators, "rays": rays, "dimension": dim, "bounded": not rays, "generator_semantics": "conv(generators)+cone(rays)"}


def _dual_vertices(A, c):
    m = len(A)
    points = []
    if not any(c):
        return [[Fraction(0)] * m]
    for i, a in enumerate(A):
        k = next((k for k in range(2) if a[k]), None)
        if k is not None:
            t = c[k] / a[k]
            if t >= 0 and [t * x for x in a] == c:
                y = [Fraction(0)] * m
                y[i] = t
                points.append(y)
    for i, j in combinations(range(m), 2):
        delta = _det(A[i], A[j])
        if delta:
            u, v = _det(c, A[j]) / delta, _det(A[i], c) / delta
            if u >= 0 and v >= 0:
                y = [Fraction(0)] * m
                y[i], y[j] = u, v
                points.append(y)
    return _unique_vectors(points)


def _dual_rays(A):
    m, rays = len(A), []

    def add(indices, values):
        if all(x < 0 for x in values):
            values = [-x for x in values]
        if not all(x > 0 for x in values):
            return
        total = sum(values)
        y = [Fraction(0)] * m
        for i, x in zip(indices, values):
            y[i] = x / total
        rays.append(y)

    for i, a in enumerate(A):
        if not any(a):
            add([i], [Fraction(1)])
    for i, j in combinations(range(m), 2):
        if not _det(A[i], A[j]) and any(A[i]) and any(A[j]):
            k = 0 if A[i][0] else 1
            if A[i][k] * A[j][k] < 0:
                add([i, j], [abs(A[j][k]), abs(A[i][k])])
    for i, j, k in combinations(range(m), 3):
        add([i, j, k], [_det(A[j], A[k]), _det(A[k], A[i]), _det(A[i], A[j])])
    return _unique_vectors(rays)


def _analyze(model):
    A, b, c = _model(model)
    normalized = {"A": A, "b": b, "c": c}
    primal_feas = _feasible(A, b, dimension=2)
    dv, dr = _dual_vertices(A, c), _dual_rays(A)
    p = {"status": None, "feasible_point": primal_feas["point"], "vertices": [], "optimal_point": None, "value": None, "improving_ray": None, "farkas": None, "optimal_face": None}
    d = {"status": None, "feasible_point": dv[0] if dv else None, "vertices": dv, "rays": dr, "optimal_point": None, "value": None, "improving_ray": None, "infeasibility_witness": None, "optimal_face": None}
    coupling = {"status": "infeasible", "classification": "coupled_infeasible", "law": "primal_dual_optimal_pair", "fiber_cardinality": "zero", "fiber_dimension": None}
    result = {"model": normalized, "convention": "primal_max_dual_min", "primal": p, "dual": d, "coupling": coupling, "complementary_slackness": [], "selection": "Displayed witnesses are deterministic computational choices, not canonical or equivariant lifts."}
    if not dv:
        sep = _feasible(A + [[-v for v in c]], [Fraction(0)] * len(A) + [Fraction(-1)], dimension=2)["point"]
        if sep is None:
            raise ArithmeticError("Dual cone alternative failed")
        d["status"], d["infeasibility_witness"] = "infeasible", sep
    if primal_feas["point"] is None:
        p["status"] = "infeasible"
        p["farkas"] = list(primal_feas["infeasibility"]["multipliers"])
        if dv:
            d["status"], d["improving_ray"] = "unbounded", p["farkas"]
        coupling["reason"] = "No feasible primal point; Farkas multiplier names the inconsistent constraint combination."
        return result
    poly = _polyhedron(A, b, primal_feas["point"])
    p["vertices"], p["feasible_region"] = poly["vertices"], poly
    if not dv:
        p["status"], p["improving_ray"] = "unbounded", d["infeasibility_witness"]
        coupling["reason"] = "The primal objective improves along a feasible recession ray; no dual feasible vector exists."
        return result
    value = min(_dot(b, y) for y in dv)
    optimal_dv = [y for y in dv if _dot(b, y) == value]
    optimal_dr = [r for r in dr if _dot(b, r) == 0]
    x = _feasible(A + [c, [-v for v in c]], b + [value, -value], dimension=2)["point"]
    if x is None:
        raise ArithmeticError("Primal/dual attainment failed")
    y = optimal_dv[0]
    pface = _polyhedron(A + [c, [-v for v in c]], b + [value, -value], x)
    ddim = _rank([[z[j] - y[j] for j in range(len(A))] for z in optimal_dv] + optimal_dr)
    dface = {"vertices": optimal_dv, "rays": optimal_dr, "anchor": y, "dimension": ddim, "bounded": not optimal_dr, "generator_semantics": "conv(vertices)+cone(rays)"}
    p.update(status="optimal", optimal_point=x, value=value, optimal_face=pface)
    d.update(status="optimal", optimal_point=y, value=value, optimal_face=dface)
    fdim = pface["dimension"] + ddim
    coupling.update(status="feasible", classification="unique_sync" if not fdim else "ambiguous_multi_lift", fiber_cardinality="one" if not fdim else "continuum", fiber_dimension=fdim, reason="All optimal lifts are the Cartesian product of the stated primal and dual optimal faces.")
    result["complementary_slackness"] = [{"index": i, "slack": z - _dot(a, x), "dual": y[i], "active": _dot(a, x) == z, "positive": y[i] > 0, "product": y[i] * (z - _dot(a, x))} for i, (a, z) in enumerate(zip(A, b))]
    return result


def analyze(model):
    """Return exact primal/dual status, witnesses, complete optimal faces."""
    return _json(_analyze(model))


analysis = analyze


def membership(model, x, y):
    """Check a supplied optimal-pair lift without choosing any other lift."""
    A, b, c = _model(model)
    x, y = list(map(_q, x)), list(map(_q, y))
    if len(x) != 2 or len(y) != len(A):
        return {"valid": False, "reason": "Witness dimensions disagree with the model"}
    slacks = [z - _dot(a, x) for a, z in zip(A, b)]
    equations = [sum((a[k] * yy for a, yy in zip(A, y)), Fraction(0)) - c[k] for k in range(2)]
    gap = _dot(b, y) - _dot(c, x)
    valid = all(s >= 0 for s in slacks) and all(yy >= 0 for yy in y) and not any(equations) and not gap
    return _json({"valid": valid, "slacks": slacks, "dual_equation_residual": equations, "duality_gap": gap, "products": [s * yy for s, yy in zip(slacks, y)]})


def edit(model, pane, index, value):
    """Parameter bijection: primal RHS and dual objective are the same b.

    pane='primal'/'dual'/'primal.b'/'dual.objective' changes b[index].
    pane='objective'/'c' changes c[index]; pane='A' uses index=[row,column].
    """
    A, b, c = _model(model)
    value = _q(value)
    if pane in ("primal", "dual", "primal.b", "dual.objective", "b"):
        if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(b):
            raise ValueError("Constraint index out of range")
        b[index] = value
    elif pane in ("objective", "c"):
        if type(index) is not int or index not in (0, 1):
            raise ValueError("Objective index out of range")
        c[index] = value
    elif pane == "A":
        if not isinstance(index, (tuple, list)) or len(index) != 2 or any(type(v) is not int for v in index) or not 0 <= index[0] < len(A) or index[1] not in (0, 1):
            raise ValueError("Matrix index out of range")
        A[index[0]][index[1]] = value
    else:
        raise ValueError("Unknown LP pane")
    return _json({"A": A, "b": b, "c": c})


def _changes(before, after):
    keys = {"dual_objective": [], "primal_coordinates": [], "dual_coordinates": [], "primal_active": [], "dual_positive": []}
    keys["dual_objective"] = [j for j, (a, b) in enumerate(zip(before["model"]["b"], after["model"]["b"])) if a != b]
    if before["coupling"]["status"] != "feasible" or after["coupling"]["status"] != "feasible":
        return keys
    for name, side in (("primal_coordinates", "primal"), ("dual_coordinates", "dual")):
        keys[name] = [j for j, (a, b) in enumerate(zip(before[side]["optimal_point"], after[side]["optimal_point"])) if a != b]
    for name, field in (("primal_active", "active"), ("dual_positive", "positive")):
        keys[name] = [j for j, (a, b) in enumerate(zip(before["complementary_slackness"], after["complementary_slackness"])) if a[field] != b[field]]
    return keys


def counterfactual(model, index, value):
    before = analyze(model)
    after = analyze(edit(model, "primal", index, value))
    return {"scope": "specified_rational_intervention", "source": {"parameter": "b", "index": index, "before": before["model"]["b"][index], "after": after["model"]["b"][index]}, "before": before, "after": after, "changed": _changes(before, after), "witness_loss": before["coupling"]["status"] == "feasible" and after["coupling"]["status"] != "feasible", "selection_scope": "Changes compare the displayed deterministic witnesses; global relational dependence is returned by dependencies()."}


def _affine_cost(v, b, index):
    return _dot(v, b) - v[index] * b[index], v[index]


def _cell_sample(lower, upper, baseline=None):
    if lower is None and upper is None:
        t = Fraction(0)
    elif lower is None:
        t = upper - 1
    elif upper is None:
        t = lower + 1
    else:
        t = (lower + upper) / 2
    if t == baseline:
        t = t + 1 if upper is None else (t + upper) / 2
    return t


def _parametric_faces(A, b, c, index):
    vertices, rays = _dual_vertices(A, c), _dual_rays(A)
    costs = [_affine_cost(v, b, index) for v in vertices]
    rcosts = [_affine_cost(v, b, index) for v in rays]
    roots = set()
    for alpha, beta in rcosts:
        if beta:
            roots.add(-alpha / beta)
    for i, j in combinations(range(len(costs)), 2):
        alpha, beta = costs[i][0] - costs[j][0], costs[i][1] - costs[j][1]
        if beta:
            roots.add(-alpha / beta)
    roots = sorted(roots)
    cells = []
    bounds = [None] + roots + [None]
    for j in range(len(bounds) - 1):
        cells.append({"kind": "open_interval", "lower": bounds[j], "upper": bounds[j + 1], "sample": _cell_sample(bounds[j], bounds[j + 1], b[index])})
        if bounds[j + 1] is not None:
            t = bounds[j + 1]
            cells.append({"kind": "point", "lower": t, "upper": t, "sample": t})
    for cell in cells:
        t = cell["sample"]
        negative = [j for j, (alpha, beta) in enumerate(rcosts) if alpha + beta * t < 0]
        if not vertices or negative:
            cell.update(coupled_status="infeasible", reason="dual_infeasible" if not vertices else "primal_infeasible", negative_ray_indices=negative, optimal_vertex_indices=[], zero_ray_indices=[], value_affine=None)
            continue
        values = [alpha + beta * t for alpha, beta in costs]
        best = min(values)
        iv = [j for j, value in enumerate(values) if value == best]
        ir = [j for j, (alpha, beta) in enumerate(rcosts) if alpha + beta * t == 0]
        cell.update(coupled_status="feasible", reason=None, negative_ray_indices=[], optimal_vertex_indices=iv, zero_ray_indices=ir, value_affine={"constant": costs[iv[0]][0], "slope": costs[iv[0]][1]})
        ranges = []
        for k in range(len(A)):
            lo = min(vertices[j][k] for j in iv)
            hi = None if any(rays[j][k] > 0 for j in ir) else max(vertices[j][k] for j in iv)
            ranges.append({"min": lo, "max": hi, "max_unbounded": hi is None, "can_be_positive": hi is None or hi > 0, "can_be_zero": lo == 0})
        cell["dual_coordinate_ranges"] = ranges
    return {"critical_values": roots, "dual_vertices": vertices, "dual_rays": rays, "vertex_costs": [{"constant": a, "slope": k} for a, k in costs], "ray_costs": [{"constant": a, "slope": k} for a, k in rcosts], "cells": cells}


def _cell_system(A, b, c, index, cell):
    """Variables are (t,x0,x1); the optimal value is affine on this cell."""
    rows = [[Fraction(-int(j == index))] + a for j, a in enumerate(A)]
    rhs = [Fraction(0) if j == index else z for j, z in enumerate(b)]
    strict = [False] * len(rows)
    alpha, beta = cell["value_affine"]["constant"], cell["value_affine"]["slope"]
    rows.extend([[-beta] + c, [beta] + [-v for v in c]])
    rhs.extend([alpha, -alpha])
    strict.extend([False, False])
    lo, hi = cell["lower"], cell["upper"]
    is_open = cell["kind"] == "open_interval"
    if lo is not None:
        rows.append([Fraction(-1), Fraction(0), Fraction(0)])
        rhs.append(-lo)
        strict.append(is_open)
    if hi is not None:
        rows.append([Fraction(1), Fraction(0), Fraction(0)])
        rhs.append(hi)
        strict.append(is_open)
    return rows, rhs, strict


def dependencies(model, index, witness=None):
    """Exact global fixed-complement may-change provenance for one b coordinate.

    Perturbations range over ALL rational t != b[index] with an optimal pair.
    A target is dependent iff some allowed pair differs from the explicit base
    pair in its coordinate or Boolean active/positive predicate. Thus ambiguity
    is existentially quantified rather than silently resolved by a selector.
    """
    A, b, c = _model(model)
    if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(A):
        raise ValueError("Constraint index out of range")
    base = _analyze(model)
    partition = _parametric_faces(A, b, c, index)
    result = {"scope": "all_rational_fixed_complement_optimal_pairs", "source": {"parameter": "b", "index": index, "baseline": b[index]}, "semantics": "A mark is dependent iff some rational t != baseline and some optimal pair at t changes that mark relative to the stated base pair.", "base_witness": None, "perturbations_exist": False, "dependent": {"dual_objective": [], "primal_coordinates": [], "dual_coordinates": [], "primal_active": [], "dual_positive": []}, "witnesses": {}, "invariance_certificates": {}, **partition}
    if base["coupling"]["status"] != "feasible":
        result["base_status"] = "no_optimal_pair"
        return _json(result)
    if witness is None:
        x0, y0 = base["primal"]["optimal_point"], base["dual"]["optimal_point"]
    else:
        x0, y0 = list(map(_q, witness["x"])), list(map(_q, witness["y"]))
        if not membership(model, x0, y0)["valid"]:
            raise ValueError("Base witness is not an optimal pair")
    result["base_witness"] = {"x": x0, "y": y0}
    result["base_status"] = "optimal_pair"
    active0 = [_dot(a, x0) == z for a, z in zip(A, b)]
    positive0 = [v > 0 for v in y0]
    vertices, rays = partition["dual_vertices"], partition["dual_rays"]
    cells = partition["cells"]
    eligible = [(k, cell) for k, cell in enumerate(cells) if cell["coupled_status"] == "feasible" and not (cell["kind"] == "point" and cell["sample"] == b[index])]
    result["perturbations_exist"] = bool(eligible)
    if not eligible:
        return _json(result)
    result["dependent"]["dual_objective"] = [index]

    def put_witness(mark, target, cell_index, t, x, y):
        result["dependent"][mark].append(target)
        result["witnesses"][mark + ":" + str(target)] = {"cell": cell_index, "parameter": t, "x": x, "y": y}

    for mark in ("dual_coordinates", "dual_positive"):
        for j in range(len(A)):
            for cell_index, cell in eligible:
                candidates = [vertices[k] for k in cell["optimal_vertex_indices"]]
                candidates += [[v + r for v, r in zip(candidates[0], rays[k])] for k in cell["zero_ray_indices"]]
                y = next((v for v in candidates if (v[j] != y0[j] if mark == "dual_coordinates" else (v[j] > 0) != positive0[j])), None)
                if y is not None:
                    t = cell["sample"]
                    bb = list(b)
                    bb[index] = t
                    val = _dot(bb, y)
                    x = _feasible(A + [c, [-v for v in c]], bb + [val, -val], dimension=2)["point"]
                    put_witness(mark, j, cell_index, t, x, y)
                    break
            else:
                result["invariance_certificates"][mark + ":" + str(j)] = {"kind": "all_parametric_dual_face_ranges", "cells": [k for k, _ in eligible]}

    for mark, count in (("primal_coordinates", 2), ("primal_active", len(A))):
        for j in range(count):
            failures = []
            found = False
            for cell_index, cell in eligible:
                rows, rhs, strict = _cell_system(A, b, c, index, cell)
                exclusions = [([Fraction(1), Fraction(0), Fraction(0)], b[index]), ([Fraction(-1), Fraction(0), Fraction(0)], -b[index])]
                if cell["kind"] == "point":
                    exclusions = [None]
                variations = []
                if mark == "primal_coordinates":
                    vector = [Fraction(0), Fraction(0), Fraction(0)]
                    vector[j + 1] = Fraction(1)
                    variations = [([vector], [x0[j]], [True]), ([[-v for v in vector]], [-x0[j]], [True])]
                else:
                    vector = [Fraction(-int(j == index))] + A[j]
                    bound = Fraction(0) if j == index else b[j]
                    if active0[j]:
                        variations = [([vector], [bound], [True])]
                    else:
                        variations = [([vector, [-v for v in vector]], [bound, -bound], [False, False])]
                for side, exclusion in enumerate(exclusions):
                    erows, erhs, estrict = ([], [], []) if exclusion is None else ([exclusion[0]], [exclusion[1]], [True])
                    for variation, (vrows, vrhs, vstrict) in enumerate(variations):
                        rr, bb, ss = rows + erows + vrows, rhs + erhs + vrhs, strict + estrict + vstrict
                        feasible = _feasible(rr, bb, ss, dimension=3)
                        if feasible["point"] is not None:
                            t, *x = feasible["point"]
                            y = vertices[cell["optimal_vertex_indices"][0]]
                            put_witness(mark, j, cell_index, t, x, y)
                            found = True
                            break
                        failures.append({"cell": cell_index, "baseline_side": side if exclusion is not None else None, "variation": variation, "certificate": feasible["infeasibility"]})
                    if found:
                        break
                if found:
                    break
            if not found:
                result["invariance_certificates"][mark + ":" + str(j)] = {"kind": "strict_fourier_motzkin_alternatives", "tests": failures}
    return _json(result)


def verify_infeasibility(A, b, strict, certificate):
    """Direct certificate arithmetic, independent of Fourier--Motzkin search."""
    A = [list(map(_q, a)) for a in A]
    b = list(map(_q, b))
    weights = list(map(_q, certificate["multipliers"]))
    if len(weights) != len(A) or any(w < 0 for w in weights):
        return False
    n = len(A[0]) if A else 0
    if any(sum((weights[i] * A[i][j] for i in range(len(A))), Fraction(0)) for j in range(n)):
        return False
    bound = _dot(weights, b)
    return bound < 0 or (bound == 0 and any(w > 0 and s for w, s in zip(weights, strict)))


def _square_solve(matrix, rhs):
    """Exact Gaussian elimination for the positive-definite Gram systems."""
    n = len(matrix)
    rows = [list(a) + [z] for a, z in zip(matrix, rhs)]
    for k in range(n):
        pivot = next((j for j in range(k, n) if rows[j][k]), None)
        if pivot is None:
            return None
        rows[k], rows[pivot] = rows[pivot], rows[k]
        scale = rows[k][k]
        rows[k] = [x / scale for x in rows[k]]
        for j in range(n):
            if j != k:
                scale = rows[j][k]
                rows[j] = [x - scale * y for x, y in zip(rows[j], rows[k])]
    return [rows[j][-1] for j in range(n)]


def _euclidean_project(B, d, E, f, reference):
    """Project onto Bz<=d, Ez=f; certify stationarity and complementarity.

    Supports are independent modulo the equality-row span. Their enumeration
    is complete by conic support reduction in that quotient. Runtime can be
    exponential in the number of inequalities; no numerical QP is used.
    """
    n, independent, equality_indices = len(reference), [], []
    for i, row in enumerate(E):
        if _rank(independent + [row]) > len(independent):
            independent.append(row)
            equality_indices.append(i)
    rank = len(independent)
    for count in range(min(len(B), n - rank) + 1):
        for support in combinations(range(len(B)), count):
            H = independent + [B[i] for i in support]
            if _rank(H) != len(H):
                continue
            h = [f[i] for i in equality_indices] + [d[i] for i in support]
            gram = [[_dot(a, b) for b in H] for a in H]
            multipliers = _square_solve(gram, [_dot(a, reference) - z for a, z in zip(H, h)])
            if multipliers is None or any(v < 0 for v in multipliers[rank:]):
                continue
            point = [reference[k] - sum((mult * row[k] for mult, row in zip(multipliers, H)), Fraction(0)) for k in range(n)]
            if any(_dot(a, point) > z for a, z in zip(B, d)) or any(_dot(a, point) != z for a, z in zip(E, f)):
                continue
            eqmult, ineqmult = [Fraction(0)] * len(E), [Fraction(0)] * len(B)
            for i, mult in zip(equality_indices, multipliers[:rank]):
                eqmult[i] = mult
            for i, mult in zip(support, multipliers[rank:]):
                ineqmult[i] = mult
            distance = sum(((a - z) ** 2 for a, z in zip(point, reference)), Fraction(0))
            return {"point": point, "equality_multipliers": eqmult, "inequality_multipliers": ineqmult, "distance_squared": distance}
    raise ArithmeticError("Nonempty closed polyhedron has no enumerated Euclidean KKT projection")


def lift(model, baseline_witness, options=None):
    """Unique nearest optimal pair under an explicitly selected Euclidean metric.

    The reference pair need not be feasible at the target model. An editor uses
    its previously accepted pair as the reference. Equivariance is conditional
    on the supplied symmetry preserving this Euclidean metric and relation.
    """
    if not isinstance(options, dict) or options != {"metric": "euclidean"}:
        raise ValueError("Explicit options {'metric': 'euclidean'} are required")
    A, b, c = _model(model)
    if not isinstance(baseline_witness, dict) or set(baseline_witness) != {"x", "y"}:
        raise ValueError("Expected baseline_witness with x and y")
    x0, y0 = list(map(_q, baseline_witness["x"])), list(map(_q, baseline_witness["y"]))
    if len(x0) != 2 or len(y0) != len(A):
        raise ValueError("Reference-pair dimensions disagree with the target model")
    analysis_result = _analyze(model)
    dim = analysis_result["coupling"]["fiber_dimension"]
    result = {"policy": "euclidean", "model": {"A": A, "b": b, "c": c}, "baseline_witness": {"x": x0, "y": y0}, "status": analysis_result["coupling"]["status"], "classification": "coupled_infeasible", "fiber_dimension": dim, "witness": None, "distance_squared": None, "primal_kkt": None, "dual_kkt": None}
    if result["status"] != "feasible":
        return _json(result)
    value = analysis_result["primal"]["value"]
    p = _euclidean_project(A, b, [c], [value], x0)
    m = len(A)
    B = [[Fraction(-int(i == j)) for j in range(m)] for i in range(m)]
    E = [[a[k] for a in A] for k in range(2)] + [b]
    d = _euclidean_project(B, [Fraction(0)] * m, E, c + [value], y0)
    result.update(classification="unique_sync" if dim == 0 else "canonical_equivariant_lift", witness={"x": p["point"], "y": d["point"]}, distance_squared=p["distance_squared"] + d["distance_squared"], primal_kkt=p, dual_kkt=d)
    return _json(result)


if __name__ == "__main__":
    import json
    import sys
    request = json.load(sys.stdin)
    operation = request.get("operation", "analyze")
    if operation == "analyze":
        response = analyze(request.get("model", request))
    elif operation == "dependencies":
        response = dependencies(request["model"], request["index"], request.get("witness"))
    elif operation == "counterfactual":
        response = counterfactual(request["model"], request["index"], request["value"])
    elif operation == "membership":
        response = membership(request["model"], request["x"], request["y"])
    elif operation == "lift":
        response = lift(request["model"], request["witness"], request.get("options"))
    else:
        raise ValueError("Unknown operation")
    json.dump(response, sys.stdout, sort_keys=True, separators=(",", ":"))
    sys.stdout.write("\n")
