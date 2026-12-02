#!/usr/bin/env python3
"""Independent exact checker for the Q110 certificate grammar.

Only this file and the Python standard library are needed to check a result.
No discovery module, discovery arithmetic, numerical approximation, or domain
name is consulted.  Accepted certificate forms each have a fixed mathematical
contract described in SCHEMA.md and proved in PROOFS.md.
"""
from fractions import Fraction
from itertools import combinations
import argparse
import json
import re
import sys


class InvalidCertificate(ValueError):
    """A specified mathematical certificate is not established."""


def require(condition, message):
    if not condition:
        raise InvalidCertificate(message)


def no_float(value):
    if isinstance(value, float):
        raise InvalidCertificate("Floating-point data are not exact rational data")
    if isinstance(value, dict):
        for entry in value.values():
            no_float(entry)
    elif isinstance(value, (list, tuple)):
        for entry in value:
            no_float(entry)


def rational(value):
    if type(value) is int:
        return Fraction(value)
    require(isinstance(value, str) and
            re.fullmatch(r"[+-]?\d+(?:/[+-]?\d+)?", value) is not None,
            "Expected an integer or rational string")
    return Fraction(value)


def vector(value, size):
    require(isinstance(value, list) and len(value) == size,
            "Vector has the wrong dimension")
    return [rational(x) for x in value]


def matrix(value, rows, columns):
    require(isinstance(value, list) and len(value) == rows,
            "Matrix has the wrong number of rows")
    return [vector(row, columns) for row in value]


def polynomial(value, arity):
    require(isinstance(value, list), "Polynomial must be a list of terms")
    result = {}
    for term in value:
        require(isinstance(term, list) and len(term) == 2,
                "A polynomial term needs a coefficient and exponent vector")
        coefficient = rational(term[0])
        exponents = term[1]
        require(isinstance(exponents, list) and len(exponents) == arity,
                "Polynomial has the wrong arity")
        require(all(type(e) is int and e >= 0 for e in exponents),
                "Polynomial exponents must be nonnegative integers")
        power = tuple(exponents)
        result[power] = result.get(power, Fraction(0)) + coefficient
    return {power: coefficient for power, coefficient in result.items()
            if coefficient}


def constant(value, arity):
    value = Fraction(value)
    return {(0,) * arity: value} if value else {}


def variable(index, arity):
    exponents = [0] * arity
    exponents[index] = 1
    return {tuple(exponents): Fraction(1)}


def add(left, right):
    result = dict(left)
    for power, coefficient in right.items():
        result[power] = result.get(power, Fraction(0)) + coefficient
        if not result[power]:
            del result[power]
    return result


def scale(poly, coefficient):
    coefficient = Fraction(coefficient)
    return {power: value * coefficient for power, value in poly.items()
            if value * coefficient}


def subtract(left, right):
    return add(left, scale(right, -1))


def multiply(left, right):
    result = {}
    for a, ca in left.items():
        for b, cb in right.items():
            power = tuple(x + y for x, y in zip(a, b))
            result[power] = result.get(power, Fraction(0)) + ca * cb
    return {power: value for power, value in result.items() if value}


def power(poly, exponent, arity):
    result = constant(1, arity)
    base = poly
    while exponent:
        if exponent % 2:
            result = multiply(result, base)
        base = multiply(base, base)
        exponent //= 2
    return result


def degree(poly):
    return max((sum(e) for e in poly), default=0)


def derivative(poly, index):
    result = {}
    for exponents, coefficient in poly.items():
        if exponents[index]:
            new = list(exponents)
            new[index] -= 1
            result[tuple(new)] = coefficient * exponents[index]
    return result


def total(polys):
    result = {}
    for poly in polys:
        result = add(result, poly)
    return result


def substitute(poly, coordinates, target_arity):
    result = {}
    for exponents, coefficient in poly.items():
        term = constant(coefficient, target_arity)
        for coordinate, exponent in zip(coordinates, exponents):
            term = multiply(term, power(coordinate, exponent, target_arity))
        result = add(result, term)
    return result


def substitute_rational(poly, coordinates, target_arity):
    """Substitute fractions using an exact polynomial common denominator.

    Each denominator is separately established nonzero on its stated domain.
    This function establishes the numerator identity coefficient by coefficient;
    it does not infer a domain from cancellation in a function field.
    """
    maxima = [max((exponents[i] for exponents in poly), default=0)
              for i in range(len(coordinates))]
    common_denominator = constant(1, target_arity)
    for (_, denominator), exponent in zip(coordinates, maxima):
        common_denominator = multiply(common_denominator, power(denominator, exponent, target_arity))
    numerator = {}
    for exponents, coefficient in poly.items():
        term = constant(coefficient, target_arity)
        for (coordinate_num, coordinate_den), exponent, maximum in zip(coordinates, exponents, maxima):
            term = multiply(term, power(coordinate_num, exponent, target_arity))
            term = multiply(term, power(coordinate_den, maximum - exponent, target_arity))
        numerator = add(numerator, term)
    return numerator, common_denominator


def compose_rational(formula, coordinates, target_arity):
    num_num, num_den = substitute_rational(formula[0], coordinates, target_arity)
    den_num, den_den = substitute_rational(formula[1], coordinates, target_arity)
    require(bool(den_num), "Rational composition has identically zero denominator")
    return multiply(num_num, den_den), multiply(num_den, den_num)


def evaluate(poly, point):
    result = Fraction(0)
    for exponents, coefficient in poly.items():
        value = coefficient
        for coordinate, exponent in zip(point, exponents):
            value *= coordinate ** exponent
        result += value
    return result


def remainder(poly, divisors):
    """Exact multivariate division; zero proves ideal membership."""
    current = dict(poly)
    result = {}
    divisors = [g for g in divisors if g]
    if divisors and all(degree(g) <= 1 for g in divisors):
        divisors = affine_ideal_basis(divisors)
    while current:
        leading = max(current)
        coefficient = current[leading]
        for divisor in divisors:
            divisor_leading = max(divisor)
            if all(x >= y for x, y in zip(leading, divisor_leading)):
                factor = {tuple(x - y for x, y in zip(leading, divisor_leading)):
                          coefficient / divisor[divisor_leading]}
                current = subtract(current, multiply(factor, divisor))
                break
        else:
            result[leading] = coefficient
            del current[leading]
    return result


def affine_ideal_basis(divisors):
    """RREF linear equations form a lexicographic Groebner basis.

    Direct division by a supplied list of linear equations need not decide
    membership in their ideal.  Reducing the augmented coefficient matrix
    first makes the zero-membership verdict invariant under coordinate and
    equation permutations.  No discovery arithmetic is used here.
    """
    arity = len(next(iter(divisors[0])))
    rows = []
    for poly in divisors:
        base, linear = linear_data(poly, arity)
        rows.append(linear + [base])
    next_row = 0
    for column in range(arity + 1):
        pivot = next((r for r in range(next_row, len(rows)) if rows[r][column]), None)
        if pivot is None:
            continue
        rows[next_row], rows[pivot] = rows[pivot], rows[next_row]
        divisor = rows[next_row][column]
        rows[next_row] = [entry / divisor for entry in rows[next_row]]
        for r in range(len(rows)):
            if r != next_row:
                coefficient = rows[r][column]
                rows[r] = [a - coefficient * b for a, b in zip(rows[r], rows[next_row])]
        next_row += 1
        if next_row == len(rows):
            break
    return [add(constant(row[-1], arity),
                total(scale(variable(i, arity), row[i]) for i in range(arity)))
            for row in rows if any(row)]


def linear_data(poly, arity):
    require(degree(poly) <= 1, "Expected an affine polynomial")
    linear = [Fraction(0)] * arity
    for i in range(arity):
        exponent = [0] * arity
        exponent[i] = 1
        linear[i] = poly.get(tuple(exponent), Fraction(0))
    return poly.get((0,) * arity, Fraction(0)), linear


def quadratic_data(poly, arity):
    require(degree(poly) <= 2, "Expected a quadratic polynomial")
    quadratic = [[Fraction(0) for _ in range(arity)] for _ in range(arity)]
    linear = [Fraction(0)] * arity
    for i in range(arity):
        exponent = [0] * arity
        exponent[i] = 1
        linear[i] = poly.get(tuple(exponent), Fraction(0))
        exponent[i] = 2
        quadratic[i][i] = poly.get(tuple(exponent), Fraction(0))
        for j in range(i):
            exponent = [0] * arity
            exponent[i] = exponent[j] = 1
            value = poly.get(tuple(exponent), Fraction(0)) / 2
            quadratic[i][j] = quadratic[j][i] = value
    return quadratic, linear, poly.get((0,) * arity, Fraction(0))


def identity(size):
    return [[Fraction(int(i == j)) for j in range(size)] for i in range(size)]


def transpose(value):
    return [list(row) for row in zip(*value)] if value else []


def matrix_product(left, right):
    if not left:
        return []
    if not right:
        require(not left[0], "Incompatible empty matrix product")
        return [[] for _ in left]
    require(len(left[0]) == len(right), "Incompatible matrix product")
    return [[sum((a * b for a, b in zip(row, column)), Fraction(0))
             for column in zip(*right)] for row in left]


def matvec(value, point):
    return [sum((a * b for a, b in zip(row, point)), Fraction(0)) for row in value]


def dot(left, right):
    return sum((a * b for a, b in zip(left, right)), Fraction(0))


def rank(value, columns=None):
    work = [list(row) for row in value]
    if not work:
        return 0
    columns = len(work[0]) if columns is None else columns
    pivot_row = 0
    for column in range(columns):
        found = next((r for r in range(pivot_row, len(work))
                      if work[r][column]), None)
        if found is None:
            continue
        work[pivot_row], work[found] = work[found], work[pivot_row]
        divisor = work[pivot_row][column]
        work[pivot_row] = [entry / divisor for entry in work[pivot_row]]
        for row in range(pivot_row + 1, len(work)):
            coefficient = work[row][column]
            if coefficient:
                work[row] = [a - coefficient * b
                             for a, b in zip(work[row], work[pivot_row])]
        pivot_row += 1
        if pivot_row == len(work):
            break
    return pivot_row


def inverse(value):
    size = len(value)
    require(all(len(row) == size for row in value), "Inverse needs a square matrix")
    work = [list(row) + unit for row, unit in zip(value, identity(size))]
    for column in range(size):
        pivot = next((r for r in range(column, size) if work[r][column]), None)
        require(pivot is not None, "Matrix is singular")
        work[column], work[pivot] = work[pivot], work[column]
        divisor = work[column][column]
        work[column] = [entry / divisor for entry in work[column]]
        for row in range(size):
            if row != column:
                coefficient = work[row][column]
                work[row] = [a - coefficient * b
                             for a, b in zip(work[row], work[column])]
    return [row[size:] for row in work]


def determinant(value):
    if not value:
        return Fraction(1)
    work = [list(row) for row in value]
    result = Fraction(1)
    for column in range(len(work)):
        pivot = next((r for r in range(column, len(work)) if work[r][column]), None)
        if pivot is None:
            return Fraction(0)
        if pivot != column:
            work[column], work[pivot] = work[pivot], work[column]
            result = -result
        divisor = work[column][column]
        result *= divisor
        for row in range(column + 1, len(work)):
            multiplier = work[row][column] / divisor
            work[row] = [a - multiplier * b
                         for a, b in zip(work[row], work[column])]
    return result


def positive_definite(value):
    size = len(value)
    return (value == transpose(value) and
            all(determinant([row[:k] for row in value[:k]]) > 0
                for k in range(1, size + 1)))


def affine_polynomials(value, offset, arity):
    return [add(constant(base, arity),
                total(scale(variable(j, arity), coefficient)
                      for j, coefficient in enumerate(row)))
            for row, base in zip(value, offset)]


def lie_derivative(poly, field):
    return total(multiply(derivative(poly, i), component)
                 for i, component in enumerate(field))


def rational_formula(value, arity):
    require(isinstance(value, dict) and "num" in value and "den" in value,
            "A rational formula requires num and den")
    numerator = polynomial(value["num"], arity)
    denominator = polynomial(value["den"], arity)
    require(bool(denominator), "Rational formula has zero denominator")
    return numerator, denominator


def polynomial_map_check(raw, expected, source_arity, label):
    require(isinstance(raw, list) and len(raw) == len(expected),
            label + " has the wrong target dimension")
    for i, (formula, target) in enumerate(zip(raw, expected)):
        numerator, denominator = rational_formula(formula, source_arity)
        require(degree(denominator) == 0,
                label + " must have constant denominators on its full native domain")
        require(numerator == multiply(target, denominator),
                label + " coordinate " + str(i) + " is not the certified polynomial")


def rational_map_check(raw, expected, source_arity, label):
    require(isinstance(raw, list) and len(raw) == len(expected),
            label + " has the wrong target dimension")
    for i, (formula, (num, den)) in enumerate(zip(raw, expected)):
        actual_num, actual_den = rational_formula(formula, source_arity)
        require(multiply(actual_num, den) == multiply(num, actual_den),
                label + " coordinate " + str(i) + " is not the certified rational function")
        # The only permitted denominator is a nonzero rational multiple of the
        # established safe factor.  Equality in a function field alone does not
        # establish that a submitted formula is defined at every native point.
        exponent = next(iter(den))
        factor = actual_den.get(exponent, Fraction(0)) / den[exponent]
        require(factor != 0 and actual_den == scale(den, factor),
                label + " uses an unproved denominator domain")


FAMILIES = ("affine", "rational", "invariant", "polytope", "spectrahedral", "quadratic")


def read_spec(spec):
    no_float(spec)
    require(isinstance(spec, dict) and spec.get("schema") == "q110.spec.v1",
            "Unknown specification schema")
    names = spec.get("variables")
    require(isinstance(names, list) and names and
            all(isinstance(name, str) and name for name in names) and
            len(names) == len(set(names)), "Variables must have distinct nonempty names")
    n = len(names)
    data = {"n": n, "raw": spec}
    constraints = {}
    for key in ("equations", "inequalities"):
        entries = spec.get(key, [])
        require(isinstance(entries, list), key + " must be a list")
        parsed = []
        for entry in entries:
            require(isinstance(entry, dict) and isinstance(entry.get("id"), str),
                    "A constraint needs a string id")
            require(entry["id"] not in constraints, "Constraint ids must be distinct")
            poly = polynomial(entry["poly"], n)
            constraints[entry["id"]] = poly
            parsed.append(poly)
        data[key] = parsed
    data["constraint_ids"] = set(constraints)
    for key in ("operations", "symmetries", "laws"):
        entries = spec.get(key, [])
        require(isinstance(entries, list), key + " must be a list")
        parsed = {}
        for entry in entries:
            require(isinstance(entry, dict) and isinstance(entry.get("id"), str) and
                    isinstance(entry.get("kind"), str), key + " need id and kind")
            require(entry["id"] not in parsed, key + " ids must be distinct")
            parsed[entry["id"]] = entry
        data[key] = parsed
    for operation in data["operations"].values():
        if operation["kind"] in ("vector_field", "polynomial_map"):
            require(len(operation["components"]) == n, "Operation has wrong arity")
            for poly in operation["components"]:
                polynomial(poly, n)
    for symmetry in data["symmetries"].values():
        if symmetry["kind"] == "linear_flow":
            matrix(symmetry["generator"], n, n)
    for law in data["laws"].values():
        if law["kind"] == "constraint":
            require(law.get("constraint") in data["constraint_ids"],
                    "Constraint law refers to no input constraint")
        if law["kind"] in ("conservation", "mixture"):
            require(law.get("operation") in data["operations"],
                    "Law refers to no input operation")
        if law["kind"] == "conservation":
            polynomial(law["poly"], n)
        if law["kind"] == "orbit_invariance":
            require(law.get("symmetry") in data["symmetries"],
                    "Law refers to no input symmetry")
    policy = spec.get("policy", {})
    data["semantics"] = policy.get("semantics", "states")
    require(data["semantics"] in ("states", "orbits"), "Unknown semantic quotient")
    enabled = policy.get("families", list(FAMILIES))
    require(isinstance(enabled, list) and len(enabled) == len(set(enabled)) and
            all(family in FAMILIES for family in enabled), "Unknown or repeated family")
    data["families"] = enabled
    bound = policy.get("rational_point_bound", 6)
    require(type(bound) is int and bound >= 0, "Rational search bound must be nonnegative")
    return data


def state_hypothesis(data):
    require(data["semantics"] == "states", "This production is not an orbit quotient")


def affine_witness(data, witness):
    n = data["n"]
    require(all(degree(p) <= 1 for p in data["equations"]),
            "Affine certificate requires linear equations")
    offset = vector(witness["offset"], n)
    require(isinstance(witness["basis"], list) and len(witness["basis"]) == n,
            "Affine basis has wrong height")
    k = len(witness["basis"][0])
    basis = matrix(witness["basis"], n, k)
    left = matrix(witness["left_inverse"], k, n)
    require(matrix_product(left, basis) == identity(k), "Affine inverse is not a left inverse")
    decode = affine_polynomials(basis, offset, k)
    encode = affine_polynomials(left, [-x for x in matvec(left, offset)], n)
    for poly in data["equations"]:
        require(not substitute(poly, decode, k), "Affine image violates an equation")
    equations_matrix = [linear_data(p, n)[1] for p in data["equations"]]
    require(rank(equations_matrix) == n - k,
            "Affine image does not cover the full solution space")
    return k, decode, encode, offset, basis, left


def metric_record(intrinsic, ambient, algebraic, decoder, charts=1, singularities=0):
    return {"intrinsic_dimension": intrinsic, "ambient_dimension": ambient,
            "algebraic_degree": algebraic, "decoder_degree": decoder,
            "chart_count": charts, "singularity_count": singularities}


def check_affine(data, carrier):
    state_hypothesis(data)
    require(not data["inequalities"], "Affine-space production cannot drop inequalities")
    k, decode, encode, _, _, _ = affine_witness(data, carrier["witness"])
    require(carrier["native"].get("kind") == "real" and
            carrier["native"].get("dimension") == k, "Wrong native affine space")
    polynomial_map_check(carrier["maps"]["decode"], decode, k, "decode")
    polynomial_map_check(carrier["maps"]["encode"], encode, data["n"], "encode")
    return metric_record(k, k, 1, int(k > 0))


def check_graph(data, carrier):
    state_hypothesis(data)
    n = data["n"]
    require(len(data["equations"]) == 1 and not data["inequalities"],
            "Polynomial graph needs exactly one equation and no inequalities")
    poly = data["equations"][0]
    require(degree(poly) > 0, "A graph equation must be nonconstant")
    witness = carrier["witness"]
    direction = vector(witness["direction"], n)
    frame = matrix(witness["frame"], n, n - 1)
    inverse_frame = matrix(witness["inverse_frame"], n, n)
    full_frame = [row + [entry] for row, entry in zip(frame, direction)]
    require(matrix_product(inverse_frame, full_frame) == identity(n),
            "Graph frame is not invertible")
    require(total(scale(derivative(poly, i), direction[i]) for i in range(n)) == constant(1, n),
            "Graph directional derivative is not identically one")
    linear_part = [poly.get(tuple(int(i == j) for j in range(n)), Fraction(0))
                   for i in range(n)]
    require(inverse_frame[-1] == linear_part, "Graph projection does not match the linear part")
    frame_poly = affine_polynomials(frame, [Fraction(0)] * n, n - 1)
    graph = polynomial(witness["graph"], n - 1)
    require(graph == substitute(poly, frame_poly, n - 1), "Wrong graph polynomial")
    decode = [subtract(p, scale(graph, a)) for p, a in zip(frame_poly, direction)]
    encode = affine_polynomials(inverse_frame[:-1], [Fraction(0)] * (n - 1), n)
    require(not substitute(poly, decode, n - 1), "Polynomial graph violates its equation")
    require(carrier["native"].get("kind") == "real" and
            carrier["native"].get("dimension") == n - 1, "Wrong native graph parameter space")
    polynomial_map_check(carrier["maps"]["decode"], decode, n - 1, "decode")
    polynomial_map_check(carrier["maps"]["encode"], encode, n, "encode")
    decoder_degree = max((degree(p) for p in decode), default=0)
    return metric_record(n - 1, n - 1, 1, decoder_degree)


def check_quadratic_witness(data, witness, body):
    n = data["n"]
    if body:
        require(len(data["inequalities"]) == 1 and not data["equations"],
                "Quadratic body needs exactly one inequality")
        require(rational(witness["sign"]) == -1, "Body certificate must negate p>=0")
        poly = scale(data["inequalities"][0], -1)
    else:
        require(len(data["equations"]) == 1 and not data["inequalities"] and n >= 2,
                "Quadratic shell needs one equation in at least two variables")
        sign = rational(witness["sign"])
        require(sign in (1, -1), "Quadratic sign must be plus or minus one")
        poly = scale(data["equations"][0], sign)
    require(degree(poly) == 2, "Quadratic certificate is not for a degree-two equation")
    center = vector(witness["center"], n)
    frame = matrix(witness["frame"], n, n)
    inv = inverse(frame)
    diagonal = vector(witness["diagonal"], n)
    radius = rational(witness["radius"])
    require(all(d > 0 for d in diagonal) and radius > 0,
            "Quadratic native primitive requires positive diagonal and radius")
    decode = affine_polynomials(frame, center, n)
    normal = add(constant(-radius, n), total(scale(power(variable(i, n), 2, n), d)
                                           for i, d in enumerate(diagonal)))
    require(substitute(poly, decode, n) == normal,
            "Quadratic congruence identity does not hold coefficientwise")
    encode = affine_polynomials(inv, [-x for x in matvec(inv, center)], n)
    return diagonal, radius, decode, encode


def check_quadratic(data, carrier, body):
    state_hypothesis(data)
    n = data["n"]
    diagonal, radius, decode, encode = check_quadratic_witness(data, carrier["witness"], body)
    native = carrier["native"]
    require(native.get("kind") == ("diagonal_ball" if body else "diagonal_shell"),
            "Wrong native quadratic primitive")
    require(vector(native["diagonal"], n) == diagonal and rational(native["radius"]) == radius,
            "Native quadratic coefficients differ from the certificate")
    polynomial_map_check(carrier["maps"]["decode"], decode, n, "decode")
    polynomial_map_check(carrier["maps"]["encode"], encode, n, "encode")
    return metric_record(n if body else n - 1, n, 1 if body else 2, 1)


def check_atlas(data, carrier):
    state_hypothesis(data)
    require(data["n"] == 2 and len(data["equations"]) == 1 and not data["inequalities"],
            "Conic atlas requires one equation in two variables")
    poly = data["equations"][0]
    require(degree(poly) == 2, "Conic atlas requires degree two")
    witness = carrier["witness"]
    center = vector(witness["center"], 2)
    v = vector(witness["v"], 2)
    w = vector(witness["w"], 2)
    h = matrix(witness["quadratic_matrix"], 2, 2)
    a = rational(witness["a"])
    radius = rational(witness["radius"])
    require(positive_definite(h) and a > 0 and radius > 0,
            "Atlas needs a positive definite quadratic form and positive constants")
    source_h, source_l, source_c = quadratic_data(poly, 2)
    require(source_h == h or source_h == [[-x for x in row] for row in h],
            "Atlas quadratic form does not equal the source up to sign")
    sign = 1 if source_h == h else -1
    normalized = scale(poly, sign)
    shifted = affine_polynomials(identity(2), center, 2)
    expected_normal = add(constant(-radius, 2),
                          total(scale(multiply(variable(i, 2), variable(j, 2)), h[i][j])
                                for i in range(2) for j in range(2)))
    require(substitute(normalized, shifted, 2) == expected_normal,
            "Atlas center or radius does not match the equation")
    require(dot(v, matvec(h, v)) == radius and dot(w, matvec(h, w)) == a * radius and
            dot(v, matvec(h, w)) == 0, "Atlas directions are not an orthogonal frame")
    require(determinant([[v[i], w[i]] for i in range(2)]) != 0,
            "Atlas directions fail to span the plane")
    native = carrier["native"]
    require(native.get("kind") == "real_atlas" and native.get("dimensions") == [1, 1] and
            native.get("gluing") == "equal_decoded_state", "Wrong native atlas gluing")
    charts = carrier["maps"].get("charts")
    require(isinstance(charts, list) and len(charts) == 2, "Complete conic atlas needs both charts")
    t = variable(0, 1)
    denominator = add(constant(1, 1), scale(power(t, 2, 1), a))
    direction = subtract(constant(1, 1), scale(power(t, 2, 1), a))
    x_minus_center = [subtract(variable(i, 2), constant(center[i], 2)) for i in range(2)]
    v_form = total(scale(x_minus_center[i], matvec(h, v)[i]) for i in range(2))
    w_form = total(scale(x_minus_center[i], matvec(h, w)[i]) for i in range(2))
    for s, chart in zip((1, -1), charts):
        expected_decode = [(add(scale(denominator, center[i]),
                                scale(add(scale(direction, v[i]), scale(t, 2 * w[i])), s)),
                            denominator) for i in range(2)]
        expected_encode = [(scale(w_form, s),
                            scale(add(constant(radius, 2), scale(v_form, s)), a))]
        rational_map_check(chart["decode"], expected_decode, 1, "atlas decode")
        rational_map_check(chart["encode"], expected_encode, 2, "atlas encode")
        relation_num, relation_den = substitute_rational(poly, expected_decode, 1)
        require(not relation_num and bool(relation_den),
                "Atlas substitution does not annihilate the source equation")
        back_num, back_den = compose_rational(expected_encode[0], expected_decode, 1)
        require(back_num == multiply(t, back_den),
                "Atlas inverse after decode is not the parameter identity")
        for i, coordinate in enumerate(expected_decode):
            forward_num, forward_den = compose_rational(coordinate, expected_encode, 2)
            residual = subtract(forward_num, multiply(variable(i, 2), forward_den))
            require(not remainder(residual, [poly]),
                    "Atlas decode after inverse is not the input identity on the conic")
    # Positivity of 1+a*t^2 certifies full R chart domains.  Orthogonality and
    # R>0 make each inverse fail at precisely c-s*v.  The two exceptional points
    # are distinct and each is the other chart's value at zero.  This proves
    # both full real coverage and the chart-transition quotient criterion.
    return metric_record(1, 1, 1, 2, 2)


def check_polytope(data, carrier):
    state_hypothesis(data)
    n = data["n"]
    require(all(degree(p) <= 1 for p in data["inequalities"]),
            "Polytope certificate requires affine inequalities")
    witness = carrier["witness"]
    k, decode, encode, _, _, _ = affine_witness(data, witness)
    reduced = [linear_data(substitute(p, decode, k), k) for p in data["inequalities"]]
    submitted = witness["reduced_inequalities"]
    require(len(submitted) == len(reduced), "Wrong number of reduced inequalities")
    for raw, (base, row) in zip(submitted, reduced):
        require(rational(raw["constant"]) == base and vector(raw["linear"], k) == row,
                "Reduced inequality is not the affine substitution")
    vertices = [tuple(vector(row, k)) for row in witness["vertices"]]
    require(vertices and len(vertices) == len(set(vertices)), "Vertices must be distinct and nonempty")
    for vertex in vertices:
        require(all(base + dot(row, vertex) >= 0 for base, row in reduced),
                "A purported vertex violates an inequality")
    bounds = witness["bounds"]
    require(isinstance(bounds, list) and len(bounds) == 2 * k,
            "Boundedness needs both signs of every coordinate")
    seen = set()
    for bound in bounds:
        j, s = bound["coordinate"], bound["sign"]
        require(type(j) is int and 0 <= j < k and type(s) is int and s in (-1, 1),
                "Malformed coordinate boundedness certificate")
        require((j, s) not in seen, "Repeated coordinate bound")
        seen.add((j, s))
        weights = vector(bound["weights"], len(reduced))
        require(all(w >= 0 for w in weights), "A Farkas weight is negative")
        summed = [sum((w * row[i] for w, (_, row) in zip(weights, reduced)), Fraction(0))
                  for i in range(k)]
        require(summed == [Fraction(s if i == j else 0) for i in range(k)],
                "Boundedness conic-combination identity fails")
    # Verification enumerates active bases independently.  Boundedness plus
    # this exhaustive finite check proves the supplied vertex hull is exact.
    expected_vertices = set()
    if k == 0:
        require(all(base >= 0 for base, _ in reduced), "Unique affine point is illegal")
        expected_vertices.add(())
    else:
        for indices in combinations(range(len(reduced)), k):
            a = [reduced[i][1] for i in indices]
            if determinant(a) == 0:
                continue
            vertex = tuple(matvec(inverse(a), [-reduced[i][0] for i in indices]))
            if all(base + dot(row, vertex) >= 0 for base, row in reduced):
                expected_vertices.add(vertex)
    require(set(vertices) == expected_vertices, "Vertex list is not the complete active-basis list")
    base_vertex = vertices[0]
    require(rank([[a - b for a, b in zip(vertex, base_vertex)] for vertex in vertices]) == k,
            "Polytope has lower affine dimension than reported")
    native = carrier["native"]
    require(native.get("kind") == "convex_hull" and
            {tuple(vector(row, k)) for row in native["vertices"]} == set(vertices),
            "Native convex hull differs from certified vertices")
    polynomial_map_check(carrier["maps"]["decode"], decode, k, "decode")
    polynomial_map_check(carrier["maps"]["encode"], encode, n, "encode")
    return metric_record(k, k, 1, int(k > 0))


def check_lmi(data, carrier):
    state_hypothesis(data)
    n = data["n"]
    diagonal, radius, decode, encode = check_quadratic_witness(data, carrier["witness"], True)
    matrices = []
    base = [[Fraction(0) for _ in range(n + 1)] for _ in range(n + 1)]
    base[0][0] = radius
    for i, d in enumerate(diagonal):
        base[i + 1][i + 1] = d
    matrices.append(base)
    for i, d in enumerate(diagonal):
        coefficient = [[Fraction(0) for _ in range(n + 1)] for _ in range(n + 1)]
        coefficient[0][i + 1] = coefficient[i + 1][0] = d
        matrices.append(coefficient)
    raw = carrier["witness"]["lmi"]
    require(len(raw) == n + 1 and [matrix(m, n + 1, n + 1) for m in raw] == matrices,
            "LMI is not the certified rational Schur-complement pencil")
    native = carrier["native"]
    require(native.get("kind") == "spectrahedron" and len(native["lmi"]) == n + 1 and
            [matrix(m, n + 1, n + 1) for m in native["lmi"]] == matrices,
            "Native LMI differs from its Schur-complement certificate")
    polynomial_map_check(carrier["maps"]["decode"], decode, n, "decode")
    polynomial_map_check(carrier["maps"]["encode"], encode, n, "encode")
    return metric_record(n, n, 1, 1)


def rotation_generator():
    return [[Fraction(x) for x in row] for row in
            ((0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 0, -1), (0, 0, 1, 0))]


def check_rotation(data, carrier, syzygy):
    n = data["n"]
    require(data["semantics"] == "orbits" and n == 4 and
            len(data["equations"]) == 1 and not data["inequalities"] and
            len(data["symmetries"]) == 1, "Anchored rotation hypotheses do not hold")
    symmetry = next(iter(data["symmetries"].values()))
    require(symmetry["kind"] == "linear_flow", "Anchored quotient needs a linear flow action")
    generator = matrix(symmetry["generator"], 4, 4)
    witness = carrier["witness"]
    require(matrix(witness["generator"], 4, 4) == generator, "Witness changes the declared action")
    frame = matrix(witness["frame"], 4, 4)
    inv = matrix(witness["inverse_frame"], 4, 4)
    require(matrix_product(inv, frame) == identity(4), "Quotient frame has no claimed inverse")
    require(matrix_product(matrix_product(inv, generator), frame) == rotation_generator(),
            "Declared action is not conjugate to the certified simultaneous rotations")
    h = matrix(witness["H"], 4, 4)
    source_h, source_l, source_c = quadratic_data(data["equations"][0], 4)
    require(source_c != 0 and source_l == [0] * 4 and
            source_h == [[-source_c * entry for entry in row] for row in h],
            "Anchor equation is not a nonzero scalar multiple of x^T H x = 1")
    h_normal = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    h_normal[0][0] = h_normal[1][1] = 1
    require(matrix_product(matrix_product(transpose(frame), h), frame) == h_normal,
            "Anchor quadratic does not become the unit first vector")
    z = affine_polynomials(inv, [Fraction(0)] * 4, 4)
    c = add(multiply(z[0], z[2]), multiply(z[1], z[3]))
    d = subtract(multiply(z[0], z[3]), multiply(z[1], z[2]))
    b = add(multiply(z[2], z[2]), multiply(z[3], z[3]))
    invariants = [c, d, b]
    require(len(witness["invariants"]) == 3 and
            [polynomial(p, 4) for p in witness["invariants"]] == invariants,
            "Invariant coordinates do not match the certified orbit quotient")
    relation = subtract(variable(2, 3),
                        add(power(variable(0, 3), 2, 3), power(variable(1, 3), 2, 3)))
    require(polynomial(witness["syzygy"], 3) == relation, "Wrong syzygy")
    require(not remainder(substitute(relation, invariants, 4), data["equations"]),
            "Syzygy does not hold on the whole legal locus")
    infinitesimal = affine_polynomials(generator, [Fraction(0)] * 4, 4)
    require(all(not lie_derivative(p, infinitesimal) for p in invariants),
            "A purported invariant varies along the symmetry")
    k = 3 if syzygy else 2
    section_z = [constant(1, k), {}, variable(0, k), variable(1, k)]
    decode = [total(scale(p, a) for p, a in zip(section_z, row)) for row in frame]
    encode = invariants if syzygy else invariants[:2]
    require(not substitute(data["equations"][0], decode, k), "Orbit section is not legal")
    native = carrier["native"]
    if syzygy:
        require(native.get("kind") == "paraboloid" and
                polynomial(native["equation"], 3) == relation,
                "Native quotient does not impose the exact real syzygy")
    else:
        require(native.get("kind") == "real" and native.get("dimension") == 2,
                "Free quotient has the wrong native domain")
    polynomial_map_check(carrier["maps"]["decode"], decode, k, "decode")
    polynomial_map_check(carrier["maps"]["encode"], encode, 4, "encode")
    # If u is a real unit vector, [[u0,u1],[-u1,u0]] is the unique rotation
    # sending u to (1,0).  Its action sends v to (c,d).  Therefore these
    # invariant coordinates separate every orbit, including v=0, and the
    # displayed section realizes every real pair (c,d), hence every point
    # of b=c^2+d^2.  No complex-only image inference is used.
    return metric_record(2, k, 2 if syzygy else 1, 1)


def check_foliation(data, carrier):
    state_hypothesis(data)
    require(not data["equations"] and not data["inequalities"],
            "Foliation certificate cannot ignore a legal-locus constraint")
    n = data["n"]
    witness = carrier["witness"]
    law = data["laws"].get(witness["law"])
    require(law is not None and law["kind"] == "conservation", "Unknown foliation invariant")
    operation = data["operations"][law["operation"]]
    require(operation["kind"] == "vector_field", "Foliation needs a declared vector field")
    invariant = polynomial(law["poly"], n)
    require(degree(invariant) == 2, "Foliation invariant must be quadratic")
    center = vector(witness["center"], n)
    frame = matrix(witness["frame"], n, n)
    inv = inverse(frame)
    diagonal = vector(witness["diagonal"], n)
    constant_term = rational(witness["constant"])
    require(all(diagonal), "Foliation certificate requires a nonsingular quadratic form")
    affine_decode = affine_polynomials(frame, center, n)
    normal = add(constant(constant_term, n),
                 total(scale(power(variable(i, n), 2, n), value)
                       for i, value in enumerate(diagonal)))
    require(substitute(invariant, affine_decode, n) == normal,
            "Foliation normal form identity fails")
    field = [polynomial(p, n) for p in operation["components"]]
    require(not lie_derivative(invariant, field), "Foliation energy is not conserved")
    native = carrier["native"]
    require(native.get("kind") == "quadratic_graph" and
            vector(native["diagonal"], n) == diagonal and
            rational(native["constant"]) == constant_term,
            "Native foliation graph differs from certified normal form")
    extended_frame = [row + [Fraction(0)] for row in frame]
    decode = affine_polynomials(extended_frame, center, n + 1)
    encode = affine_polynomials(inv, [-x for x in matvec(inv, center)], n) + [invariant]
    polynomial_map_check(carrier["maps"]["decode"], decode, n + 1, "decode")
    polynomial_map_check(carrier["maps"]["encode"], encode, n, "encode")
    return metric_record(n, n + 1, 2, 1)


PRODUCTIONS = {
    "affine_space": ("affine", check_affine),
    "polynomial_graph": ("rational", check_graph),
    "quadratic_shell": ("quadratic", lambda d, c: check_quadratic(d, c, False)),
    "quadratic_body": ("quadratic", lambda d, c: check_quadratic(d, c, True)),
    "conic_atlas": ("rational", check_atlas),
    "polytope_hull": ("polytope", check_polytope),
    "ellipsoid_lmi": ("spectrahedral", check_lmi),
    "anchored_rotation_free": ("invariant", lambda d, c: check_rotation(d, c, False)),
    "anchored_rotation_syzygy": ("invariant", lambda d, c: check_rotation(d, c, True)),
    "quadratic_foliation": ("quadratic", check_foliation),
}


def convex_production(carrier, data):
    return (carrier["kind"] in ("affine_space", "polytope_hull", "quadratic_body", "ellipsoid_lmi") or
            carrier["kind"] == "polynomial_graph" and degree(data["equations"][0]) <= 1)


def operation_status(data, carrier, operation):
    n = data["n"]
    kind = operation["kind"]
    if kind == "mixture":
        return "CERTIFIED" if convex_production(carrier, data) else "INCONCLUSIVE"
    if kind not in ("vector_field", "polynomial_map"):
        return "UNSUPPORTED"
    coordinates = [polynomial(p, n) for p in operation["components"]]
    if kind == "vector_field":
        legal = all(not remainder(lie_derivative(p, coordinates), data["equations"])
                    for p in data["equations"] + data["inequalities"])
    else:
        legal = (all(not remainder(substitute(p, coordinates, n), data["equations"])
                     for p in data["equations"]) and
                 all(not remainder(subtract(substitute(p, coordinates, n), p), data["equations"])
                     for p in data["inequalities"]))
    if not legal:
        return "INCONCLUSIVE"
    if data["semantics"] == "orbits":
        symmetry = next(iter(data["symmetries"].values()))
        generator = matrix(symmetry["generator"], n, n)
        action_field = affine_polynomials(generator, [Fraction(0)] * n, n)
        for i, coordinate in enumerate(coordinates):
            left = lie_derivative(coordinate, action_field)
            right = total(scale(p, generator[i][j]) for j, p in enumerate(coordinates))
            if remainder(subtract(left, right), data["equations"]):
                return "INCONCLUSIVE"
    return "CERTIFIED"


def symmetry_status(data, symmetry):
    n = data["n"]
    if symmetry["kind"] == "linear_flow":
        generator = matrix(symmetry["generator"], n, n)
        field = affine_polynomials(generator, [Fraction(0)] * n, n)
    elif symmetry["kind"] == "positive_scaling":
        field = [variable(i, n) for i in range(n)]
    else:
        return "UNSUPPORTED"
    preserved = all(not remainder(lie_derivative(p, field), data["equations"])
                    for p in data["equations"] + data["inequalities"])
    return "CERTIFIED" if preserved else "INCONCLUSIVE"


def check_audits(data, carrier):
    operation_support = {key: operation_status(data, carrier, operation)
                         for key, operation in data["operations"].items()}
    require(carrier.get("operation_support") == operation_support,
            "Operation support does not match the exact closure/descent audit")
    symmetry_support = {key: symmetry_status(data, symmetry)
                        for key, symmetry in data["symmetries"].items()}
    require(carrier.get("symmetry_support") == symmetry_support,
            "Symmetry support does not match the exact legal-locus invariance audit")
    if data["semantics"] == "orbits":
        require(all(status == "CERTIFIED" for status in operation_support.values()),
                "Orbit quotient has an operation without a certified descent")
        require(all(status == "CERTIFIED" for status in symmetry_support.values()),
                "Orbit quotient has no certified action on its legal locus")
    reports = carrier.get("laws")
    require(isinstance(reports, dict) and set(reports) == set(data["laws"]),
            "Every declared law needs exactly one tier")
    absorbed = []
    for key, law in data["laws"].items():
        report = reports[key]
        tier = report.get("tier")
        require(tier in ("A", "E", "U"), "No local enforcement production certifies tier L")
        require(isinstance(report.get("reason"), str) and report["reason"],
                "Law report needs an explicit reason")
        kind = law["kind"]
        automatic = False
        known = kind in ("constraint", "conservation", "mixture", "orbit_invariance")
        if kind == "constraint":
            automatic = True
        elif kind == "conservation":
            operation = data["operations"][law["operation"]]
            if operation["kind"] == "vector_field":
                observable = polynomial(law["poly"], data["n"])
                field = [polynomial(p, data["n"]) for p in operation["components"]]
                residual = remainder(lie_derivative(observable, field), data["equations"])
                invariant = True
                if data["semantics"] == "orbits":
                    symmetry = next(iter(data["symmetries"].values()))
                    generator = matrix(symmetry["generator"], data["n"], data["n"])
                    action = affine_polynomials(generator, [Fraction(0)] * data["n"], data["n"])
                    invariant = not remainder(lie_derivative(observable, action), data["equations"])
                automatic = (not residual and invariant and
                             operation_support[law["operation"]] == "CERTIFIED")
                if tier == "A":
                    certificate = report.get("certificate", {})
                    require(certificate.get("method") == "lie_derivative" and
                            polynomial(certificate.get("residual"), data["n"]) == residual,
                            "Conservation certificate does not record the exact zero residual")
            else:
                known = False
        elif kind == "mixture":
            operation = data["operations"][law["operation"]]
            automatic = operation["kind"] == "mixture" and convex_production(carrier, data)
            known = operation["kind"] == "mixture"
        elif kind == "orbit_invariance":
            automatic = (data["semantics"] == "orbits" and
                         carrier["family"] == "invariant" and
                         law["symmetry"] in data["symmetries"])
        if automatic:
            require(tier == "A", "An automatic law was assigned an incorrect lower tier")
        else:
            require(tier != "A", "A law lacks the claimed full-domain absorption proof")
            if not known:
                require(tier == "U", "Unsupported law syntax must have tier U")
        if tier == "A":
            absorbed.append(key)
    require(carrier.get("absorbed_laws_A") == sorted(absorbed),
            "Absorbed-law set differs from independently checked tiering")
    fully = (all(status == "CERTIFIED" for status in operation_support.values()) and
             all(status == "CERTIFIED" for status in symmetry_support.values()) and
             len(absorbed) == len(data["laws"]))
    require(carrier.get("fully_verified") is fully,
            "Full-theory verification flag differs from operation and law audits")


def check_carrier(data, carrier):
    require(isinstance(carrier, dict) and isinstance(carrier.get("id"), str),
            "Carrier requires an id")
    kind = carrier.get("kind")
    require(kind in PRODUCTIONS, "Unknown carrier certificate production")
    family, verifier = PRODUCTIONS[kind]
    require(carrier.get("family") == family and family in data["families"],
            "Carrier family is wrong or disallowed by policy")
    require(carrier.get("semantics") == data["semantics"],
            "Carrier changes the declared semantic quotient")
    expected_metrics = verifier(data, carrier)
    metrics = carrier.get("metrics")
    require(isinstance(metrics, dict) and all(type(metrics.get(key)) is int and metrics[key] >= 0
                                            for key in expected_metrics),
            "Carrier metrics must be exact nonnegative integers")
    require(all(metrics[key] == value for key, value in expected_metrics.items()),
            "Carrier metrics differ from their mathematical certificates")
    check_audits(data, carrier)


def dense_polynomial(values):
    require(isinstance(values, list), "Univariate coefficients must be a list")
    return {(i,): rational(value) for i, value in enumerate(values) if rational(value)}


def check_cubic_obstruction(data, witness):
    state_hypothesis(data)
    require(data["n"] == 2 and len(data["equations"]) == 1 and not data["inequalities"],
            "Cubic obstruction requires exactly one equation in two variables")
    i, j = witness["x_index"], witness["y_index"]
    require(type(i) is int and type(j) is int and {i, j} == {0, 1},
            "Cubic coordinate indices must be distinct")
    f = dense_polynomial(witness["f"])
    require(degree(f) == 3, "Obstruction polynomial must be cubic")
    source = data["equations"][0]
    exponent_y = [0, 0]
    exponent_y[j] = 2
    a = source.get(tuple(exponent_y), Fraction(0))
    require(a != 0, "Cubic equation lacks a nonzero square coefficient")
    expected = scale(subtract(power(variable(j, 2), 2, 2),
                              substitute(f, [variable(i, 2)], 2)), a)
    require(source == expected, "Cubic is not exactly y^2=f(x) up to a scalar")
    bezout = witness["gcd_bezout"]
    require(isinstance(bezout, list) and len(bezout) == 2, "Cubic needs a Bezout pair")
    u, v = (dense_polynomial(p) for p in bezout)
    require(add(multiply(u, f), multiply(v, derivative(f, 0))) == constant(1, 1),
            "Squarefreeness Bezout identity fails")
    d, c, b, a = (f.get((i,), Fraction(0)) for i in range(4))
    sylvester = [[a, b, c, d, 0], [0, a, b, c, d],
                 [3*a, 2*b, c, 0, 0], [0, 3*a, 2*b, c, 0],
                 [0, 0, 3*a, 2*b, c]]
    resultant = determinant(sylvester)
    require(resultant != 0 and rational(witness["resultant"]) == resultant,
            "Cubic resultant does not equal the exact Sylvester determinant")
    # For nonconstant rational r,s with s^2=f(r), dr/s has no finite or
    # infinite pole.  At a root of f, ord(r-a)=2m and ord(dr/s)=m-1;
    # at a pole of r, orders are -2m,-3m and again m-1.  A regular
    # differential on P^1 is zero, contradiction in characteristic zero.


def check_obstruction(data, obstruction):
    require(isinstance(obstruction, dict) and isinstance(obstruction.get("id"), str),
            "Obstruction needs an id")
    kind = obstruction.get("kind")
    family = obstruction.get("family")
    require(family in data["families"], "Obstruction family is disallowed by policy")
    require(isinstance(obstruction.get("statement"), str) and obstruction["statement"],
            "Obstruction needs an explicit scope statement")
    witness = obstruction["witness"]
    if kind == "squarefree_cubic":
        require(family == "rational", "Cubic obstruction does not rule out this family")
        check_cubic_obstruction(data, witness)
    elif kind == "curved_not_polyhedral":
        state_hypothesis(data)
        require(family == "polytope" and data["n"] >= 2,
                "Curved obstruction concerns polyhedra in dimension at least two")
        body = len(data["inequalities"]) == 1 and not data["equations"]
        check_quadratic_witness(data, witness, body)
        # A positive definite ball has infinitely many exposed points.  An
        # affine image of a finite polyhedron is polyhedral; a bounded one
        # has finitely many vertices.  Its shell is not convex at all.
    elif kind == "scaling_nonseparation":
        require(family == "invariant" and data["semantics"] == "orbits" and
                not data["equations"] and not data["inequalities"] and
                len(data["symmetries"]) == 1 and
                next(iter(data["symmetries"].values()))["kind"] == "positive_scaling",
                "Scaling nonseparation hypotheses do not hold")
        first = vector(witness["first"], data["n"])
        second = vector(witness["second"], data["n"])
        require(any(first) and not any(second), "Scaling witnesses are not a nonzero point and zero")
        # p(s*x)=p(x) for all positive s forces each positive-degree
        # homogeneous part of p to be zero.  Constants cannot distinguish
        # the zero orbit from the orbit of the certified nonzero point.
    else:
        raise InvalidCertificate("Unknown obstruction certificate production")


def dominates(left, right):
    coordinates = ("intrinsic_dimension", "algebraic_degree", "chart_count", "singularity_count")
    smaller = all(left["metrics"][key] <= right["metrics"][key] for key in coordinates)
    laws_left, laws_right = set(left["absorbed_laws_A"]), set(right["absorbed_laws_A"])
    strict = (any(left["metrics"][key] < right["metrics"][key] for key in coordinates) or
              laws_left > laws_right)
    return smaller and laws_left >= laws_right and strict


def check_result(spec, result):
    """Return an independent exact verification report, without raising on bad input."""
    errors = []
    checked_carriers = 0
    checked_obstructions = 0
    try:
        data = read_spec(spec)
        no_float(result)
        require(isinstance(result, dict) and result.get("schema") == "q110.result.v1",
                "Unknown result schema")
        if "semantics" in result:
            require(result["semantics"] == data["semantics"],
                    "Result changes the declared state or orbit semantics")
        carriers = result.get("carriers")
        obstructions = result.get("obstructions")
        require(isinstance(carriers, list) and isinstance(obstructions, list),
                "Carriers and obstructions must be lists")
        ids = [c.get("id") for c in carriers if isinstance(c, dict)]
        require(len(ids) == len(carriers) and len(ids) == len(set(ids)),
                "Carrier ids must be distinct")
        obstruction_ids = [o.get("id") for o in obstructions if isinstance(o, dict)]
        require(len(obstruction_ids) == len(obstructions) and
                len(obstruction_ids) == len(set(obstruction_ids)), "Obstruction ids must be distinct")
        for carrier in carriers:
            try:
                check_carrier(data, carrier)
                checked_carriers += 1
            except (InvalidCertificate, KeyError, TypeError, ValueError, ZeroDivisionError, IndexError) as error:
                errors.append("carrier " + str(carrier.get("id")) + ": " + str(error))
        for obstruction in obstructions:
            try:
                check_obstruction(data, obstruction)
                checked_obstructions += 1
            except (InvalidCertificate, KeyError, TypeError, ValueError, ZeroDivisionError, IndexError) as error:
                errors.append("obstruction " + str(obstruction.get("id")) + ": " + str(error))
        if not errors:
            expected_frontier = {c["id"] for c in carriers
                                 if not any(dominates(other, c) for other in carriers)}
            frontier = result.get("pareto_frontier")
            require(isinstance(frontier, list) and len(frontier) == len(set(frontier)) and
                    set(frontier) == expected_frontier,
                    "Pareto frontier is not exactly the non-dominated candidate set")
        expected_status = "CERTIFIED" if carriers else "OBSTRUCTED" if obstructions else "INCONCLUSIVE"
        require(result.get("status") == expected_status, "Overall status contradicts the certificate lists")
        reports = result.get("family_reports")
        require(isinstance(reports, dict) and set(reports) == set(data["families"]),
                "Every enabled family needs exactly one scope report")
        for family in data["families"]:
            has_carrier = any(c.get("family") == family for c in carriers)
            has_obstruction = any(o.get("family") == family for o in obstructions)
            expected = "WITNESS" if has_carrier else "OBSTRUCTED" if has_obstruction else "INCONCLUSIVE"
            require(reports[family].get("status") == expected,
                    "Family status contradicts checked certificates: " + family)
            require(isinstance(reports[family].get("scope"), str) and reports[family]["scope"],
                    "Family report needs an explicit scope")
    except (InvalidCertificate, KeyError, TypeError, ValueError, ZeroDivisionError, IndexError) as error:
        errors.append(str(error))
    return {"valid": not errors, "errors": errors, "checked_carriers": checked_carriers,
            "checked_obstructions": checked_obstructions}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", help="q110.spec.v1 JSON file")
    parser.add_argument("result", help="q110.result.v1 JSON file")
    args = parser.parse_args(argv)
    try:
        with open(args.specification, encoding="utf-8") as source:
            spec = json.load(source)
        with open(args.result, encoding="utf-8") as source:
            result = json.load(source)
        report = check_result(spec, result)
    except (OSError, ValueError) as error:
        report = {"valid": False, "errors": [str(error)], "checked_carriers": 0,
                  "checked_obstructions": 0}
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
