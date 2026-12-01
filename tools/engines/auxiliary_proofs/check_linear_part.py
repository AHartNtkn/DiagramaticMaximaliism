"""Standalone exact checks for linear and exposed-face certificates.

This file is designed to be copied verbatim into the isolated checker.
It does not import, replay, or trust the discovery algorithm.
"""

from fractions import Fraction as _LCFraction
import re as _lcre


def _lc_require(condition, message):
    if not condition:
        raise ValueError(message)


def _lc_number(value):
    if type(value) is int:
        return _LCFraction(value)
    if isinstance(value, str) and _lcre.fullmatch(r"-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?", value, _lcre.ASCII):
        return _LCFraction(value)
    raise ValueError("invalid exact rational")


def _lc_vector(value, length):
    _lc_require(isinstance(value, list) and len(value) == length, "vector dimension mismatch")
    return [_lc_number(entry) for entry in value]


def _lc_matrix(value, rows, columns):
    _lc_require(isinstance(value, list) and len(value) == rows, "matrix row count mismatch")
    return [_lc_vector(row, columns) for row in value]


def _lc_inner(left, right):
    _lc_require(len(left) == len(right), "dot product dimension mismatch")
    total = _LCFraction(0)
    for i in range(len(left)):
        total += left[i] * right[i]
    return total


def _lc_outcome(claim, actual, status):
    conclusion = claim.get("conclusion")
    _lc_require(isinstance(conclusion, dict), "missing conclusion")
    desired = conclusion.get("rel")
    _lc_require(desired in ("feasible", "infeasible"), "invalid conclusion")
    expected = "proved" if desired == actual else "counterexample"
    _lc_require(status == expected, "certificate does not justify the reported outcome")


def verify_linear(claim, cert, status):
    """Check Ax=b,x>=0 or A^T y>=0,b^T y<0 and every plotted coordinate."""
    _lc_require(isinstance(claim, dict) and claim.get("kind") == "linear", "wrong claim kind")
    _lc_require(isinstance(cert, dict) and cert.get("kind") == "linear", "wrong certificate kind")
    raw = claim.get("A")
    _lc_require(isinstance(raw, list), "missing matrix")
    m = len(raw)
    _lc_require(not m or isinstance(raw[0], list), "invalid matrix row")
    n = len(raw[0]) if m else 0
    a = _lc_matrix(raw, m, n)
    b = _lc_vector(claim.get("b"), m)
    columns = [[a[i][j] for i in range(m)] for j in range(n)]
    mode = cert.get("mode")
    if mode == "primal":
        weights = _lc_vector(cert.get("weights"), n)
        _lc_require(all(weight >= 0 for weight in weights), "negative cone coefficient")
        _lc_require([_lc_inner(row, weights) for row in a] == b, "primal equality fails")
        actual = "feasible"
    elif mode == "dual":
        normal = _lc_vector(cert.get("normal"), m)
        _lc_require(all(_lc_inner(normal, column) >= 0 for column in columns), "a ray crosses the separating halfspace")
        _lc_require(_lc_inner(normal, b) < 0, "target is not strictly separated")
        actual = "infeasible"
    else:
        raise ValueError("unknown linear certificate mode")
    geometry = cert.get("geometry")
    _lc_require(isinstance(geometry, dict), "missing geometric construction")
    _lc_require(_lc_matrix(geometry.get("rays"), n, m) == columns, "rays are not the source equation columns")
    _lc_require(_lc_vector(geometry.get("target"), m) == b, "target is not the source right-hand side")
    projection = geometry.get("projection")
    _lc_require(isinstance(projection, dict), "missing linear projection")
    plane_map = _lc_matrix(projection.get("map"), 2, m)
    projected_rays = _lc_matrix(projection.get("rays"), n, 2)
    projected_target = _lc_vector(projection.get("target"), 2)
    for j in range(n):
        _lc_require(projected_rays[j] == [_lc_inner(row, columns[j]) for row in plane_map], "ray projection is unbound")
    _lc_require(projected_target == [_lc_inner(row, b) for row in plane_map], "target projection is unbound")
    expected_horizontal = [_LCFraction(0)] * m
    expected_vertical = [_LCFraction(0)] * m
    if mode == "dual":
        expected_vertical = normal
        if m:
            horizontal_index = 1 if m > 1 and all(value == 0 for value in normal[1:]) else 0
            expected_horizontal[horizontal_index] = _LCFraction(1)
        _lc_require(plane_map == [expected_horizontal, expected_vertical], "projection differs from the declared canonical display map")
        _lc_require(plane_map[1] == normal, "vertical projection is not the separating functional")
        _lc_require(all(point[1] >= 0 for point in projected_rays) and projected_target[1] < 0,
                    "projected separation fails")
    else:
        if m:
            expected_horizontal[0] = _LCFraction(1)
        if m > 1:
            expected_vertical[1] = _LCFraction(1)
        _lc_require(plane_map == [expected_horizontal, expected_vertical], "projection differs from the declared canonical display map")
        _lc_require([sum((weights[j] * projected_rays[j][axis] for j in range(n)), _LCFraction(0))
                     for axis in range(2)] == projected_target, "projected cone equality fails")
        strips = geometry.get("coordinate_sums")
        _lc_require(isinstance(strips, list) and len(strips) == m, "missing source-coordinate addition strips")
        for i, strip in enumerate(strips):
            _lc_require(isinstance(strip, dict), "invalid coordinate addition strip")
            increments = _lc_vector(strip.get("increments"), n)
            endpoints = _lc_vector(strip.get("endpoints"), n + 1)
            target = _lc_number(strip.get("target"))
            _lc_require(increments == [weights[j] * a[i][j] for j in range(n)], "strip increments are not bound to common ray weights")
            _lc_require(endpoints[0] == 0, "addition strip does not start at zero")
            for j in range(n):
                _lc_require(endpoints[j + 1] == endpoints[j] + increments[j], "addition strip has a false partial sum")
            _lc_require(target == b[i] and endpoints[-1] == target, "addition strip does not reach the source-coordinate target")
    _lc_outcome(claim, actual, status)


def verify_faces(claim, cert, status):
    """Check rational planar slacks or a layout-independent diagonal minor."""
    _lc_require(isinstance(claim, dict) and claim.get("kind") == "exposed_faces", "wrong claim kind")
    _lc_require(isinstance(cert, dict) and cert.get("kind") == "exposed_faces", "wrong certificate kind")
    _lc_require(type(claim.get("dimension")) is int and claim["dimension"] == 2, "unsupported dimension bound")
    table = claim.get("table")
    _lc_require(isinstance(table, list) and bool(table) and isinstance(table[0], list), "invalid predicate table")
    m, p = len(table), len(table[0])
    for row in table:
        _lc_require(isinstance(row, list) and len(row) == p, "nonrectangular predicate table")
        _lc_require(all(type(value) in (bool, int) and value in (0, 1) for value in row), "non-Boolean predicate")
    mode = cert.get("mode")
    if mode == "realization":
        points = _lc_matrix(cert.get("points"), m, 2)
        functionals = _lc_matrix(cert.get("functionals"), p, 3)
        slacks = _lc_matrix(cert.get("slacks"), m, p)
        for i in range(m):
            for j in range(p):
                f = functionals[j]
                value = f[0] + f[1] * points[i][0] + f[2] * points[i][1]
                _lc_require(value == slacks[i][j], "slack does not equal the affine functional at its point")
                _lc_require(value >= 0, "negative supporting slack")
                _lc_require((value == 0) == bool(table[i][j]), "face incidence differs from the source table")
        actual = "feasible"
    elif mode == "rank_obstruction":
        rows, columns = cert.get("rows"), cert.get("columns")
        _lc_require(isinstance(rows, list) and isinstance(columns, list), "missing minor indices")
        k = len(rows)
        _lc_require(k == len(columns) and k >= 4, "minor is too small for a planar obstruction")
        _lc_require(all(type(i) is int and 0 <= i < m for i in rows) and len(set(rows)) == k, "invalid minor rows")
        _lc_require(all(type(j) is int and 0 <= j < p for j in columns) and len(set(columns)) == k, "invalid minor columns")
        for i in range(k):
            for j in range(k):
                _lc_require(table[rows[i]][columns[j]] == int(i != j), "minor does not force positive diagonal slacks")
        _lc_require(type(cert.get("dimension_lower_bound")) is int and cert["dimension_lower_bound"] == k - 1,
                    "incorrect dimension lower bound")
        actual = "infeasible"
    else:
        raise ValueError("unknown exposed-face certificate mode")
    _lc_outcome(claim, actual, status)
