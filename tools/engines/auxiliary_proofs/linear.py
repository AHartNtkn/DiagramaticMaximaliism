"""Exact cone membership search and source-bound geometric certificates.

The sole mathematical input is ``A x = b, x >= 0`` together with a
feasibility or infeasibility conclusion.  A deterministic Phase-I simplex
search derives a nonnegative ray combination or a separating functional.
All arithmetic, including every pivot and projected coordinate, is rational.
There are no names of benchmark claims in the discovery implementation.
"""

from fractions import Fraction
from itertools import combinations
import re


_RATIONAL = re.compile(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?\Z", re.ASCII)


def _q(value):
    if type(value) is int:
        return Fraction(value)
    if isinstance(value, str) and _RATIONAL.fullmatch(value):
        return Fraction(value)
    raise ValueError("linear coefficients must be integers or ASCII rational strings with positive denominators")


def _dot(left, right):
    return sum((a * b for a, b in zip(left, right)), Fraction(0))


def _strings(values):
    return [str(value) for value in values]


def _matrix_strings(matrix):
    return [_strings(row) for row in matrix]


def _read(claim):
    if not isinstance(claim, dict) or claim.get("kind") != "linear":
        raise ValueError("a linear claim is required")
    raw_a, raw_b = claim.get("A"), claim.get("b")
    if not isinstance(raw_a, list) or not isinstance(raw_b, list):
        raise ValueError("A and b must be lists")
    if any(not isinstance(row, list) for row in raw_a):
        raise ValueError("each row of A must be a list")
    n = len(raw_a[0]) if raw_a else 0
    if len(raw_a) != len(raw_b) or any(len(row) != n for row in raw_a):
        raise ValueError("A must be rectangular and have one row per entry of b")
    conclusion = claim.get("conclusion")
    if not isinstance(conclusion, dict) or conclusion.get("rel") not in ("feasible", "infeasible"):
        raise ValueError("linear conclusion must be feasible or infeasible")
    return [[_q(v) for v in row] for row in raw_a], [_q(v) for v in raw_b], conclusion["rel"]


def _phase_one(a, b):
    """Return an exact primal/dual alternative and an auditable pivot record.

    Artificial columns form the initial feasible basis after making every
    right-hand side nonnegative.  Bland's index rule chooses both entering
    variables and ratio-tied leaving variables.  At a positive terminal
    objective the negative objective row, expressed in the original equation
    coordinates, is a Farkas functional.  Redundant source rows are allowed;
    the artificial columns keep the tableau basis nonsingular.
    """
    m, n = len(a), len(a[0]) if a else 0
    signs = [Fraction(1 if value >= 0 else -1) for value in b]
    rows = [[signs[i] * v for v in a[i]] +
            [Fraction(int(i == j)) for j in range(m)] for i in range(m)]
    rhs = [signs[i] * b[i] for i in range(m)]
    transform = [[signs[i] * int(i == j) for j in range(m)] for i in range(m)]
    basis = list(range(n, n + m))
    costs = [Fraction(0)] * n + [Fraction(1)] * m
    pivots = []
    while True:
        basic_costs = [costs[j] for j in basis]
        reduced = [costs[j] - sum((basic_costs[i] * rows[i][j] for i in range(m)), Fraction(0))
                   for j in range(n + m)]
        entering = next((j for j, value in enumerate(reduced) if value < 0), None)
        if entering is None:
            objective = _dot(basic_costs, rhs)
            audit = {"row_signs": _strings(signs), "initial_basis": list(range(n, n + m)),
                     "pivots": pivots, "terminal_basis": list(basis),
                     "terminal_cost": str(objective)}
            if objective == 0:
                weights = [Fraction(0)] * n
                for i, j in enumerate(basis):
                    if j < n:
                        weights[j] = rhs[i]
                return "primal", weights, audit
            normal = [-sum((basic_costs[i] * transform[i][j] for i in range(m)), Fraction(0))
                      for j in range(m)]
            return "dual", normal, audit
        candidates = [(rhs[i] / rows[i][entering], basis[i], i)
                      for i in range(m) if rows[i][entering] > 0]
        if not candidates:
            raise ArithmeticError("Phase-I objective cannot be unbounded below")
        ratio, leaving, pivot_row = min(candidates)
        pivots.append({"enter": entering, "leave": leaving, "step": str(ratio),
                       "reduced_cost": str(reduced[entering])})
        divisor = rows[pivot_row][entering]
        rows[pivot_row] = [value / divisor for value in rows[pivot_row]]
        rhs[pivot_row] /= divisor
        transform[pivot_row] = [value / divisor for value in transform[pivot_row]]
        for i in range(m):
            if i == pivot_row:
                continue
            factor = rows[i][entering]
            if factor:
                rows[i] = [x - factor * y for x, y in zip(rows[i], rows[pivot_row])]
                rhs[i] -= factor * rhs[pivot_row]
                transform[i] = [x - factor * y for x, y in zip(transform[i], transform[pivot_row])]
        basis[pivot_row] = entering


def _geometry(a, b, mode, witness):
    m, n = len(a), len(a[0]) if a else 0
    columns = [[a[i][j] for i in range(m)] for j in range(n)]
    horizontal = [Fraction(0)] * m
    vertical = [Fraction(0)] * m
    if mode == "dual":
        vertical = list(witness)
        if m:
            index = 1 if m > 1 and all(value == 0 for value in vertical[1:]) else 0
            horizontal[index] = Fraction(1)
    else:
        if m:
            horizontal[0] = Fraction(1)
        if m > 1:
            vertical[1] = Fraction(1)
    projection = [horizontal, vertical]
    geometry = {"rays": _matrix_strings(columns), "target": _strings(b),
                "projection": {"map": _matrix_strings(projection),
                               "rays": [[str(_dot(row, ray)) for row in projection] for ray in columns],
                               "target": [str(_dot(row, b)) for row in projection]}}
    if mode == "primal":
        strips = []
        for i, row in enumerate(a):
            increments = [witness[j] * row[j] for j in range(n)]
            endpoints = [Fraction(0)]
            for increment in increments:
                endpoints.append(endpoints[-1] + increment)
            strips.append({"increments": _strings(increments), "endpoints": _strings(endpoints),
                           "target": str(b[i])})
        geometry["coordinate_sums"] = strips
    return geometry


def discover(claim, disabled=frozenset()):
    """Discover a certificate, or report exactly which disabled rule blocks it.

    ``proved`` means the derived alternative agrees with the requested
    conclusion. ``counterexample`` carries the opposite alternative; for
    a false feasibility conclusion this is a separating hyperplane, while
    for a false infeasibility conclusion it is a concrete nonnegative vector.
    ``unknown`` makes no mathematical feasibility claim.
    """
    for rule in ("R_NORMALIZE", "R_DUAL"):
        if rule in disabled:
            return {"status": "unknown", "certificate": None, "trace": [],
                    "reason": "required discovery rule disabled: " + rule}
    a, b, conclusion = _read(claim)
    mode, witness, audit = _phase_one(a, b)
    actual = "feasible" if mode == "primal" else "infeasible"
    certificate = {"kind": "linear", "mode": mode,
                   "geometry": _geometry(a, b, mode, witness)}
    certificate["weights" if mode == "primal" else "normal"] = _strings(witness)
    trace = [
        {"rule": "R_NORMALIZE",
         "trigger": "nonnegative unknowns satisfy rational linear equalities",
         "derived": {"A": _matrix_strings(a), "b": _strings(b)}},
        {"rule": "R_DUAL",
         "trigger": "test target membership in the cone generated by the equation columns",
         "derived": "nonnegative ray combination" if mode == "primal" else "separating linear functional",
         **audit},
    ]
    return {"status": "proved" if actual == conclusion else "counterexample",
            "certificate": certificate, "trace": trace}


def _read_faces(claim):
    if not isinstance(claim, dict) or claim.get("kind") != "exposed_faces":
        raise ValueError("an exposed_faces claim is required")
    table = claim.get("table")
    if not isinstance(table, list) or not table or any(not isinstance(row, list) for row in table):
        raise ValueError("the predicate table must have at least one row")
    n = len(table[0])
    if any(len(row) != n for row in table):
        raise ValueError("the predicate table must be rectangular")
    if any(type(v) not in (bool, int) or v not in (0, 1) for row in table for v in row):
        raise ValueError("predicate table entries must be Boolean values or integer bits")
    dimension = claim.get("dimension")
    if type(dimension) is not int or dimension < 0:
        raise ValueError("dimension must be a nonnegative integer")
    conclusion = claim.get("conclusion")
    if not isinstance(conclusion, dict) or conclusion.get("rel") not in ("feasible", "infeasible"):
        raise ValueError("face conclusion must be feasible or infeasible")
    return [[int(v) for v in row] for row in table], dimension, conclusion["rel"]


def _row_classes(table):
    unique, classes, index = [], [], {}
    for i, row in enumerate(table):
        key = tuple(row)
        if key not in index:
            index[key] = len(unique)
            unique.append(row)
            classes.append([])
        classes[index[key]].append(i)
    return unique, classes


def _diagonal_slack_minor(table, representatives):
    """Search zero-pattern certificates, never rank a selected coordinate layout."""
    if len(representatives) < 4 or len(table[0]) < 4:
        return None
    for rows in combinations(representatives, 4):
        columns = []
        for i in range(4):
            column = next((j for j in range(len(table[0]))
                           if all(table[rows[h]][j] == int(h != i) for h in range(4))), None)
            if column is None:
                break
            columns.append(column)
        if len(columns) == 4:
            return list(rows), columns
    return None


def discover_faces(claim, disabled=frozenset()):
    """Search two disclosed fragments of planar exposed-face realization.

    Constant or singleton supports admit a parabola lift.  A four-by-four
    false-diagonal/true-off-diagonal subtable forces a rank-four slack minor
    for *every* realization and hence affine dimension at least three.
    Other support patterns are explicitly unsearched, not proved impossible.
    Empty and whole-hull predicates are allowed as improper faces.
    """
    if "R_NORMALIZE" in disabled:
        return {"status": "unknown", "certificate": None, "trace": [],
                "reason": "required discovery rule disabled: R_NORMALIZE"}
    table, dimension, conclusion = _read_faces(claim)
    if dimension != 2:
        return {"status": "unknown", "certificate": None, "trace": [],
                "reason": "the exposed-face search fragment handles dimension at most two only"}
    unique, classes = _row_classes(table)
    representatives = [group[0] for group in classes]
    trace = [{"rule": "R_NORMALIZE", "trigger": "equal predicate rows have identical incidence requirements",
              "derived": {"row_classes": classes, "representatives": representatives}}]
    obstruction = _diagonal_slack_minor(table, representatives) if "R_DUAL" not in disabled else None
    if obstruction is not None:
        rows, columns = obstruction
        certificate = {"kind": "exposed_faces", "mode": "rank_obstruction",
                       "rows": rows, "columns": columns, "dimension_lower_bound": 3}
        trace.append({"rule": "R_DUAL", "trigger": "four strict slacks are isolated by off-diagonal face incidences",
                      "derived": {"rows": rows, "columns": columns,
                                  "slack_rank_lower_bound": 4, "affine_dimension_lower_bound": 3}})
        return {"status": "proved" if conclusion == "infeasible" else "counterexample",
                "certificate": certificate, "trace": trace}
    supports = [[i for i, row in enumerate(unique) if row[j]] for j in range(len(table[0]))]
    if "R_LIFT" not in disabled and all(len(support) in (0, 1, len(unique)) for support in supports):
        points = [[Fraction(0), Fraction(0)] for _ in table]
        for i, group in enumerate(classes):
            for source_index in group:
                points[source_index] = [Fraction(i), Fraction(i * i)]
        functionals = []
        for support in supports:
            if not support:
                functionals.append([Fraction(1), Fraction(0), Fraction(0)])
            elif len(support) == len(unique):
                functionals.append([Fraction(0), Fraction(0), Fraction(0)])
            else:
                i = support[0]
                functionals.append([Fraction(i * i), Fraction(-2 * i), Fraction(1)])
        slacks = [[f[0] + _dot(f[1:], point) for f in functionals] for point in points]
        certificate = {"kind": "exposed_faces", "mode": "realization",
                       "points": _matrix_strings(points), "functionals": _matrix_strings(functionals),
                       "slacks": _matrix_strings(slacks)}
        trace.append({"rule": "R_LIFT", "trigger": "each nonconstant predicate selects one distinct row class",
                      "derived": {"points": certificate["points"], "functionals": certificate["functionals"],
                                  "singleton_slack_identity": "j^2-2*i*j+i^2=(j-i)^2"}})
        return {"status": "proved" if conclusion == "feasible" else "counterexample",
                "certificate": certificate, "trace": trace}
    inactive = [rule for rule in ("R_DUAL", "R_LIFT") if rule in disabled]
    reason = "no realization or obstruction in the declared singleton-lift/diagonal-minor grammar"
    if inactive:
        reason += "; disabled rules: " + ", ".join(inactive)
    return {"status": "unknown", "certificate": None, "trace": trace, "reason": reason}
