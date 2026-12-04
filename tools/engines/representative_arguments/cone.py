#!/usr/bin/env python3
"""Exact positive-identity synthesis for representative graphical arguments.

Constant rational columns, a polynomial target, and supplied polynomial domain
generators. No native graph or function-specific rule occurs in this module.
The finite basis atlas is complete pointwise. A global CERTIFIED status requires
an explicitly checked positivity identity; absent such an identity the status
is GUARDED_ATLAS, never a claim of mathematical falsehood.
"""
from __future__ import annotations

import itertools
import math
from fractions import Fraction
from typing import Mapping

import sympy as sp

if not __debug__:
    raise RuntimeError("Run the certificate checker without -O or -OO")

SCHEMA = "positive-identity-atlas-v1"


def rational(x):
    """Accept exact rational data; reject binary floating-point input."""
    if isinstance(x, Fraction):
        return sp.Rational(x.numerator, x.denominator)
    if isinstance(x, bool):
        return sp.Integer(int(x))
    if isinstance(x, int):
        return sp.Integer(x)
    if isinstance(x, sp.Rational):
        return x
    raise TypeError(f"Expected an exact rational, received {type(x).__name__}")


def encode_rational(x):
    q = rational(x)
    return [int(q.p), int(q.q)]


def decode_rational(pair):
    assert isinstance(pair, (list, tuple)) and len(pair) == 2
    n, d = pair
    assert isinstance(n, int) and not isinstance(n, bool)
    assert isinstance(d, int) and not isinstance(d, bool) and d > 0
    q = sp.Rational(n, d)
    assert [int(q.p), int(q.q)] == list(pair), "Noncanonical rational"
    return q


def polynomial(expr, parameters):
    if isinstance(expr, Fraction):
        expr = rational(expr)
    if isinstance(expr, int):
        expr = sp.Integer(expr)
    assert isinstance(expr, sp.Expr), "Polynomials must be expressions, not strings"
    assert not expr.atoms(sp.Float), "Floating-point coefficients are not exact"
    assert expr.free_symbols <= set(parameters), "Undeclared polynomial parameter"
    if not parameters:
        return rational(expr)
    return sp.Poly(expr, *parameters, domain=sp.QQ).as_expr().expand()


def encode_polynomial(expr, parameters):
    expr = polynomial(expr, parameters)
    if not parameters:
        terms = [] if expr == 0 else [[[], encode_rational(expr)]]
    else:
        terms = [[list(powers), encode_rational(c)]
                 for powers, c in sp.Poly(expr, *parameters, domain=sp.QQ).terms() if c]
    return {"terms": terms}


def decode_polynomial(data, parameters):
    assert isinstance(data, dict) and set(data) == {"terms"}
    assert isinstance(data["terms"], list)
    expr, seen = sp.Integer(0), set()
    for term in data["terms"]:
        assert isinstance(term, (list, tuple)) and len(term) == 2
        powers, coefficient = term
        assert len(powers) == len(parameters)
        assert all(isinstance(k, int) and not isinstance(k, bool) and k >= 0 for k in powers)
        assert tuple(powers) not in seen
        seen.add(tuple(powers))
        c = decode_rational(coefficient)
        assert c != 0
        expr += c * sp.prod(t ** k for t, k in zip(parameters, powers))
    return polynomial(expr, parameters)


def _inputs(A, b, parameters=(), generators=()):
    parameters = tuple(parameters)
    assert all(isinstance(t, sp.Symbol) for t in parameters)
    assert len(set(parameters)) == len(parameters)
    assert len({str(t) for t in parameters}) == len(parameters)
    A = sp.Matrix(A)
    A = A.applyfunc(rational)
    if isinstance(b, sp.MatrixBase):
        assert b.cols == 1
        b = list(b)
    entries = [polynomial(x, parameters) for x in b]
    b = sp.Matrix(len(entries), 1, entries)
    assert A.rows == b.rows
    generators = tuple(polynomial(g, parameters) for g in generators)
    return A, b, parameters, generators


def _source(A, b, parameters, generators):
    return {"shape": [A.rows, A.cols],
            "matrix": [[encode_rational(A[i, j]) for j in range(A.cols)] for i in range(A.rows)],
            "parameters": [str(t) for t in parameters],
            "target": [encode_polynomial(x, parameters) for x in b],
            "generators": [encode_polynomial(g, parameters) for g in generators]}


def _read_source(source):
    m, n = source["shape"]
    assert isinstance(m, int) and isinstance(n, int) and m >= 0 and n >= 0
    assert len(source["matrix"]) == m
    assert all(len(row) == n for row in source["matrix"])
    parameters = tuple(sp.Symbol(name) for name in source["parameters"])
    assert all(isinstance(name, str) for name in source["parameters"])
    assert len(set(parameters)) == len(parameters)
    A = sp.zeros(m, n)
    for i in range(m):
        for j in range(n):
            A[i, j] = decode_rational(source["matrix"][i][j])
    assert len(source["target"]) == m
    b = sp.Matrix(m, 1, [decode_polynomial(x, parameters) for x in source["target"]])
    gs = tuple(decode_polynomial(g, parameters) for g in source["generators"])
    return A, b, parameters, gs


def _faces(A, b):
    """Only mathematically forced zero-weight exclusions, with their proofs."""
    active = list(range(A.cols))
    steps = []
    while True:
        changed = False
        for i in range(A.rows):
            if b[i] != 0 or not all(A[i, j] >= 0 for j in active):
                continue
            removed = [j for j in active if A[i, j] > 0]
            if removed:
                steps.append({"row": i, "removed": removed})
                remove = set(removed)
                active = [j for j in active if j not in remove]
                changed = True
        if not changed:
            break
    return {"steps": steps, "active": active,
            "excluded": sorted(set(range(A.cols)) - set(active))}


def _groups(A, active):
    by_column = {}
    for j in active:
        column = tuple(A[:, j])
        by_column.setdefault(column, []).append(j)
    groups, zero = [], []
    for column, alternatives in by_column.items():
        if all(x == 0 for x in column):
            zero.extend(alternatives)
        else:
            groups.append({"representative": alternatives[0], "alternatives": alternatives})
    groups.sort(key=lambda g: g["representative"])
    return groups, sorted(zero)


def _columns(A, indices):
    return A[:, list(indices)] if indices else sp.zeros(A.rows, 0)


def _bases(A, groups):
    representatives = [g["representative"] for g in groups]
    rank = _columns(A, representatives).rank()
    for choice in itertools.combinations(representatives, rank):
        matrix = _columns(A, choice)
        if matrix.rank() == rank:
            yield list(choice), matrix


def _proportional(left, right, parameters):
    """Return q when left=q*right for a nonzero rational q."""
    if right == 0 or left == 0:
        return None
    if not parameters:
        return rational(left / right)
    l, r = sp.Poly(left, *parameters, domain=sp.QQ), sp.Poly(right, *parameters, domain=sp.QQ)
    q = l.LC() / r.LC()
    return rational(q) if (l.as_expr() - q * r.as_expr()).expand() == 0 else None


def _positive_product(weight, parameters, generators):
    """Synthesize q*prod(g_i**e_i), q>=0, by exact factor matching."""
    weight = polynomial(weight, parameters)
    if weight == 0:
        return {"kind": "generator_product", "coefficient": [0, 1], "powers": []}
    if not weight.free_symbols:
        return ({"kind": "generator_product", "coefficient": encode_rational(weight), "powers": []}
                if weight >= 0 else None)
    for i, g in enumerate(generators):
        q = _proportional(weight, g, parameters)
        if q is not None and q >= 0:
            return {"kind": "generator_product", "coefficient": encode_rational(q), "powers": [[i, 1]]}
    coefficient, factors = sp.factor_list(weight, *parameters)
    coefficient = rational(coefficient)
    # Alternative generators may be opposite scalar multiples of a factor.
    # Retain one exact identity for each attainable coefficient sign: later
    # factors depend only on this sign, so at most two states are necessary.
    states = {1 if coefficient > 0 else -1: (coefficient, {})}
    for factor, exponent in factors:
        matches = []
        for i, g in enumerate(generators):
            q = _proportional(factor, g, parameters)
            if q is not None:
                matches.append((i, q))
        if not matches:
            return None
        following = {}
        for previous_coefficient, previous_powers in states.values():
            for i, q in matches:
                next_coefficient = previous_coefficient * q ** exponent
                sign = 1 if next_coefficient > 0 else -1
                if sign not in following:
                    next_powers = dict(previous_powers)
                    next_powers[i] = next_powers.get(i, 0) + exponent
                    following[sign] = (next_coefficient, next_powers)
        states = following
    if 1 not in states:
        return None
    coefficient, powers = states[1]
    proof = {"kind": "generator_product", "coefficient": encode_rational(coefficient),
             "powers": [[i, powers[i]] for i in sorted(powers)]}
    assert _check_positive(weight, proof, parameters, generators)
    return proof


def _positive_value(proof, parameters, generators):
    if proof["kind"] == "nonnegative_sum":
        assert isinstance(proof["terms"], list)
        return polynomial(sum((_positive_value(p, parameters, generators)
                               for p in proof["terms"]), sp.Integer(0)), parameters)
    assert proof["kind"] == "generator_product"
    coefficient = decode_rational(proof["coefficient"])
    assert coefficient >= 0
    value, seen = coefficient, set()
    for i, exponent in proof["powers"]:
        assert isinstance(i, int) and 0 <= i < len(generators) and i not in seen
        assert isinstance(exponent, int) and exponent > 0
        seen.add(i)
        value *= generators[i] ** exponent
    return polynomial(value, parameters)


def _check_positive(weight, proof, parameters, generators):
    value = _positive_value(proof, parameters, generators)
    assert polynomial(value - weight, parameters) == 0, "False nonnegative-combination identity"
    return True


def _cube_combination(A, b, parameters, generators, atlas):
    """A generic target-map law, used only after its degree test succeeds.

    It does not assume that the supplied native observations are box corners.
    Corner witnesses are derived from the existing cone atlas, then combined.
    The resulting coefficient identity is checked independently below.
    """
    if not parameters:
        return None
    if any(any(sp.Poly(x, *parameters, domain=sp.QQ).degree(t) > 1 for t in parameters)
           for x in b if x != 0):
        return None
    combined = [sp.Integer(0)] * A.cols
    positive_terms = [[] for _ in range(A.cols)]
    corner_witnesses = []
    for bits in itertools.product((0, 1), repeat=len(parameters)):
        substitution = dict(zip(parameters, bits))
        choices = []
        for index, panel in enumerate(atlas):
            ws = [rational(decode_polynomial(w, parameters).subs(substitution)) for w in panel["weights"]]
            rs = [rational(decode_polynomial(r, parameters).subs(substitution)) for r in panel["residuals"]]
            if any(r != 0 for r in rs) or any(w < 0 for w in ws):
                continue
            full = [sp.Integer(0)] * A.cols
            for j, w in zip(panel["columns"], ws):
                full[j] = w
            support = tuple(j for j, w in enumerate(full) if w > 0)
            choices.append((len(support), support, index, full))
        if not choices:
            return None
        _, support, index, full = min(choices, key=lambda c: c[:3])
        mass = sp.prod(t if bit else 1 - t for t, bit in zip(parameters, bits))
        for j, w in enumerate(full):
            if w:
                term = polynomial(w * mass, parameters)
                proof = _positive_product(term, parameters, generators)
                if proof is None:
                    return None
                combined[j] += term
                positive_terms[j].append(proof)
        corner_witnesses.append({"point": list(bits), "basis": index, "support": list(support),
                                 "weights": [encode_rational(w) for w in full]})
    combined = [polynomial(w, parameters) for w in combined]
    vector = sp.Matrix(A.cols, 1, combined)
    assert all(polynomial(x, parameters) == 0 for x in A * vector - b)
    return {"kind": "cube_interpolation", "corner_witnesses": corner_witnesses,
            "weights": [encode_polynomial(w, parameters) for w in combined],
            "positivity": [{"kind": "nonnegative_sum", "terms": ps} for ps in positive_terms],
            "identity": "Coefficientwise equality A*weights=target"}


def synthesize(A, b, parameters=(), generators=()):
    A, b, parameters, generators = _inputs(A, b, parameters, generators)
    faces = _faces(A, b)
    groups, zero = _groups(A, faces["active"])
    rank = _columns(A, [g["representative"] for g in groups]).rank()
    atlas = []
    for columns, matrix in _bases(A, groups):
        if columns:
            left_inverse = (matrix.T * matrix).inv() * matrix.T
            weights = [polynomial(x, parameters) for x in left_inverse * b]
        else:
            weights = []
        residual = b - matrix * sp.Matrix(weights) if columns else b
        residual = [polynomial(x, parameters) for x in residual]
        positivity = [_positive_product(w, parameters, generators) for w in weights]
        uniform = all(x == 0 for x in residual) and all(p is not None for p in positivity)
        atlas.append({"columns": columns,
                      "weights": [encode_polynomial(w, parameters) for w in weights],
                      "residuals": [encode_polynomial(x, parameters) for x in residual],
                      "positivity": positivity, "uniform_certificate": uniform})
    cert = {"schema": SCHEMA, "source": _source(A, b, parameters, generators),
            "face_pruning": faces, "column_groups": groups, "zero_columns": zero,
            "span_rank": int(rank), "atlas": atlas,
            "status": "CERTIFIED" if any(a["uniform_certificate"] for a in atlas) else "GUARDED_ATLAS",
            "statistics": {"input_rows": A.rows, "input_columns": A.cols,
                           "face_excluded_columns": len(faces["excluded"]),
                           "observational_column_groups": len(groups), "span_rank": int(rank),
                           "basis_candidates": math.comb(len(groups), rank),
                           "independent_bases": len(atlas),
                           "uniformly_certified_bases": sum(a["uniform_certificate"] for a in atlas)},
            "semantics": {"domain": "Every supplied generator is nonnegative",
                          "groups": "Identical observation columns remain alternative native choices, not native identities",
                          "coverage": "Complete pointwise basis atlas; global coverage only when explicitly certified",
                          "general_quantifier_elimination": False}}
    if cert["status"] != "CERTIFIED" and parameters:
        combined = _cube_combination(A, b, parameters, generators, atlas)
        if combined is not None:
            cert["global_combination"] = combined
            cert["status"] = "CERTIFIED"
    if cert["status"] != "CERTIFIED" and not parameters and all(g >= 0 for g in generators):
        separator = separate(A, list(b))
        if separator["status"] == "SEPARATOR":
            cert["status"] = "REFUTED"
            cert["counterexample"] = {"point": [], "separator": separator}
    return cert


def _point(parameters, point):
    if isinstance(point, Mapping):
        named = {str(key): value for key, value in point.items() if isinstance(key, (str, sp.Symbol))}
        values = []
        for p in parameters:
            if p in point:
                values.append(rational(point[p]))
            elif str(p) in point:
                values.append(rational(point[str(p)]))
            elif str(p) in named:
                values.append(rational(named[str(p)]))
            else:
                raise ValueError(f"Missing parameter {p}")
    else:
        assert len(point) == len(parameters)
        values = list(map(rational, point))
    return values, dict(zip(parameters, values))


def evaluate(cert, point):
    assert cert["schema"] == SCHEMA
    A, b, parameters, generators = _read_source(cert["source"])
    values, substitution = _point(parameters, point)
    gs = [rational(g.subs(substitution)) for g in generators]
    if any(g < 0 for g in gs):
        return {"status": "OUTSIDE_DOMAIN", "point": [encode_rational(x) for x in values],
                "generator_values": [encode_rational(x) for x in gs]}
    feasible = []
    for at, panel in enumerate(cert["atlas"]):
        weights = [rational(decode_polynomial(w, parameters).subs(substitution)) for w in panel["weights"]]
        residuals = [rational(decode_polynomial(r, parameters).subs(substitution)) for r in panel["residuals"]]
        if any(r != 0 for r in residuals) or any(w < 0 for w in weights):
            continue
        full = [sp.Integer(0)] * A.cols
        for j, w in zip(panel["columns"], weights):
            full[j] = w
        assert A * sp.Matrix(A.cols, 1, full) == b.subs(substitution)
        support = [j for j, w in enumerate(full) if w > 0]
        feasible.append((len(support), tuple(support), at, full))
    if not feasible:
        return {"status": "NO_CERTIFIED_WITNESS", "point": [encode_rational(x) for x in values],
                "reason": "No basis satisfies its exact residual and nonnegative-weight guards at this point"}
    _, support, at, full = min(feasible, key=lambda item: item[:3])
    alternatives = {str(g["representative"]): g["alternatives"] for g in cert["column_groups"]
                    if g["representative"] in support}
    return {"status": "WITNESS", "point": [encode_rational(x) for x in values],
            "weights": [encode_rational(x) for x in full], "support": list(support),
            "basis": at, "alternatives": alternatives,
            "generator_values": [encode_rational(x) for x in gs]}


def _separator_data(A, b, vector, kind, faces):
    observations = A.T * vector
    target = (b.T * vector)[0]
    assert all(x >= 0 for x in observations) and target < 0
    result = {"status": "SEPARATOR", "method": kind,
              "vector": [encode_rational(x) for x in vector],
              "observations": [encode_rational(x) for x in observations],
              "target": encode_rational(target), "face_pruning": faces}
    # A common constant evaluation column supplies a strictly positive-margin
    # version. This is generic linear solving, not a polynomial-specific shift.
    system = A.T.col_join(b.T)
    rhs = sp.ones(system.rows, 1)
    if system.rank() == system.row_join(rhs).rank():
        unknowns = sp.symbols(f"u0:{A.rows}")
        solution = sp.linsolve((system, rhs), unknowns)
        if solution is not sp.EmptySet:
            candidate = next(iter(solution))
            free = set().union(*(x.free_symbols for x in candidate))
            u = sp.Matrix([rational(x.subs({s: 0 for s in free})) for x in candidate])
            strict = vector + sp.Rational(1, 2) * u
            obs2, target2 = A.T * strict, (b.T * strict)[0]
            if all(x > 0 for x in obs2) and target2 < 0:
                result["strict"] = {"vector": [encode_rational(x) for x in strict],
                                    "observations": [encode_rational(x) for x in obs2],
                                    "target": encode_rational(target2)}
    return result


def separate(A, b_at_point):
    """Return an exact dual certificate when row-span/face separation finds one.

    This is not a complete general LP solver. UNKNOWN is returned when b lies
    in the remaining linear span but outside a cone not resolved by zero faces.
    It is complete for the empty-compatible-walk and outside-span controls.
    """
    A, b, _, _ = _inputs(A, b_at_point)
    if all(x == 0 for x in b):
        return {"status": "UNKNOWN", "reason": "Zero target belongs to every cone"}
    faces = _faces(A, b)
    remaining = _columns(A, faces["active"])
    vector = next((v for v in remaining.T.nullspace() if (b.T * v)[0] != 0), None)
    if vector is None:
        return {"status": "UNKNOWN", "reason": "No row-span separator after forced zero-face exclusions"}
    vector = -vector / (b.T * vector)[0]
    assert (b.T * vector)[0] == -1
    for step in reversed(faces["steps"]):
        row = step["row"]
        needed = [max(sp.Integer(0), -(A[:, j].T * vector)[0] / A[row, j])
                  for j in step["removed"]]
        amount = max(needed, default=sp.Integer(0))
        vector[row] += amount
    return _separator_data(A, b, vector, "row_span_plus_zero_face_lifting", faces)


def check_separator(A, b_at_point, data):
    A, b, _, _ = _inputs(A, b_at_point)
    assert data["status"] == "SEPARATOR"
    vector = sp.Matrix([decode_rational(x) for x in data["vector"]])
    assert vector.rows == A.rows
    observations, target = A.T * vector, (b.T * vector)[0]
    assert all(x >= 0 for x in observations) and target < 0
    assert data["observations"] == [encode_rational(x) for x in observations]
    assert data["target"] == encode_rational(target)
    if "strict" in data:
        strict = data["strict"]
        v = sp.Matrix([decode_rational(x) for x in strict["vector"]])
        obs, value = A.T * v, (b.T * v)[0]
        assert all(x > 0 for x in obs) and value < 0
        assert strict["observations"] == [encode_rational(x) for x in obs]
        assert strict["target"] == encode_rational(value)
    return {"checked": "SEPARATOR", "observations": A.cols}


def check_certificate(A, b, parameters, generators, cert):
    """Recompute algebra and coverage claims; do not trust stored status flags."""
    A, b, parameters, generators = _inputs(A, b, parameters, generators)
    assert cert["schema"] == SCHEMA
    assert cert["source"] == _source(A, b, parameters, generators), "Certificate source mismatch"
    faces = _faces(A, b)
    assert cert["face_pruning"] == faces
    groups, zero = _groups(A, faces["active"])
    assert cert["column_groups"] == groups and cert["zero_columns"] == zero
    expected = [(indices, matrix) for indices, matrix in _bases(A, groups)]
    assert len(cert["atlas"]) == len(expected), "Incomplete basis atlas"
    uniforms = 0
    for panel, (indices, matrix) in zip(cert["atlas"], expected):
        assert panel["columns"] == indices, "Wrong or omitted independent support"
        assert len(panel["weights"]) == len(indices)
        weights = sp.Matrix([decode_polynomial(w, parameters) for w in panel["weights"]])
        residual = b - matrix * weights if indices else b
        residual = [polynomial(x, parameters) for x in residual]
        given = [decode_polynomial(r, parameters) for r in panel["residuals"]]
        assert given == residual, "False residual identity"
        # The residual is the orthogonal projection residual of b to this span.
        # This also prevents arbitrary weights from silently omitting feasible
        # points of an advertised complete atlas.
        assert not indices or all(x == 0 for x in matrix.T * sp.Matrix(residual)), "Noncanonical basis solution"
        assert len(panel["positivity"]) == len(indices)
        for w, proof in zip(weights, panel["positivity"]):
            if proof is not None:
                _check_positive(w, proof, parameters, generators)
        uniform = all(x == 0 for x in residual) and all(p is not None for p in panel["positivity"])
        assert panel["uniform_certificate"] == uniform
        uniforms += int(uniform)
    rank = _columns(A, [g["representative"] for g in groups]).rank()
    assert cert["span_rank"] == rank
    global_valid = False
    if "global_combination" in cert:
        combined = cert["global_combination"]
        assert combined["kind"] == "cube_interpolation" and parameters
        assert not any(any(sp.Poly(x, *parameters, domain=sp.QQ).degree(t) > 1 for t in parameters)
                       for x in b if x != 0)
        assert len(combined["weights"]) == A.cols and len(combined["positivity"]) == A.cols
        weights = [decode_polynomial(w, parameters) for w in combined["weights"]]
        vector = sp.Matrix(A.cols, 1, weights)
        assert all(polynomial(x, parameters) == 0 for x in A * vector - b), "False combined identity"
        for w, proof in zip(weights, combined["positivity"]):
            _check_positive(w, proof, parameters, generators)
        expected_corners = list(itertools.product((0, 1), repeat=len(parameters)))
        assert len(combined["corner_witnesses"]) == len(expected_corners)
        reconstructed = sp.zeros(A.cols, 1)
        for record, bits in zip(combined["corner_witnesses"], expected_corners):
            assert record["point"] == list(bits)
            w = sp.Matrix(A.cols, 1, [decode_rational(x) for x in record["weights"]])
            assert all(x >= 0 for x in w)
            assert A * w == b.subs(dict(zip(parameters, bits)))
            mass = sp.prod(t if bit else 1 - t for t, bit in zip(parameters, bits))
            reconstructed += mass * w
        assert all(polynomial(x, parameters) == 0 for x in reconstructed - vector)
        global_valid = True
    if cert["status"] == "CERTIFIED":
        assert uniforms > 0 or global_valid, "Global coverage was not certified"
    elif cert["status"] == "REFUTED":
        assert not parameters and uniforms == 0 and all(g >= 0 for g in generators)
        assert cert["counterexample"]["point"] == []
        check_separator(A, list(b), cert["counterexample"]["separator"])
    else:
        assert cert["status"] == "GUARDED_ATLAS"
        assert uniforms == 0 and not global_valid
    return {"checked": cert["status"], "independent_bases": len(expected),
            "uniformly_certified_bases": uniforms, "global_combination_checked": global_valid,
            "excluded_columns": len(faces["excluded"]), "column_groups": len(groups)}
