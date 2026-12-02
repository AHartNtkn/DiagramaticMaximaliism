"""Exact convex-intersection retractions and rational plane-curve certificates.

All dispatch is by algebraic input structure.  Rational-curve certification has
explicit scope limits; in particular a complex or missing real normalization
fiber is never silently treated as a parametrization of the whole real curve.
"""
from fractions import Fraction as Q
from itertools import combinations
from math import gcd as integer_gcd, isqrt

try:
    from . import algebra as a
except ImportError:
    import algebra as a


class Unsupported(Exception):
    def __init__(self, code, reason, witness=None):
        super().__init__(reason)
        self.code, self.reason, self.witness = code, reason, witness


def _no_floats(value):
    if isinstance(value, float):
        raise ValueError("floating-point values are not exact input")
    if isinstance(value, dict):
        for child in value.values():
            _no_floats(child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            _no_floats(child)


def _s(value):
    return value.to_data() if isinstance(value, a.Element) else str(value)


def _ps(polynomial):
    return [str(x) for x in polynomial]


def _coordinates(spec, dimension=None):
    names = spec["coordinates"]
    if not isinstance(names, list) or not names or any(not isinstance(x, str) or not x for x in names):
        raise ValueError("coordinates must be a nonempty list of nonempty names")
    if len(set(names)) != len(names) or (dimension is not None and len(names) != dimension):
        raise ValueError("distinct coordinates of the specified dimension are required")
    return names


def _ldl(matrix):
    n = len(matrix)
    zero = matrix[0][0] * 0
    lower = [[zero + int(i == j) for j in range(n)] for i in range(n)]
    diagonal = []
    for j in range(n):
        pivot = matrix[j][j] - sum(lower[j][k] ** 2 * diagonal[k] for k in range(j))
        if pivot < 0:
            raise Unsupported("uncertified_convexity", "a negative exact LDL pivot disproves positive semidefiniteness",
                              {"pivot_index": j, "pivot": _s(pivot)})
        diagonal.append(pivot)
        for i in range(j + 1, n):
            residual = matrix[i][j] - sum(lower[i][k] * diagonal[k] * lower[j][k] for k in range(j))
            if not pivot:
                if residual:
                    raise Unsupported("uncertified_convexity", "a zero LDL pivot has a nonzero residual row",
                                      {"pivot_index": j, "row": i, "residual": _s(residual)})
                lower[i][j] = zero
            else:
                lower[i][j] = residual / pivot
    return lower, diagonal


def _convex(spec):
    coordinates = _coordinates(spec)
    n = len(coordinates)
    field = a.field_from_data(spec["field"]) if "field" in spec else None
    read = (lambda value: a.from_data(field, value)) if field else a.rational
    center = [read(x) for x in spec["center"]]
    if len(center) != n:
        raise ValueError("center dimension does not match coordinates")
    if not isinstance(spec["constraints"], list) or not spec["constraints"]:
        raise ValueError("at least one inequality is required")
    records, slacks, gradients, norms = [], [], [], []
    for index, constraint in enumerate(spec["constraints"]):
        matrix = [[read(x) for x in row] for row in constraint["quadratic"]]
        linear = [read(x) for x in constraint["linear"]]
        constant = read(constraint["constant"])
        if len(matrix) != n or any(len(row) != n for row in matrix) or len(linear) != n:
            raise ValueError("constraint dimensions do not match coordinates")
        if any(matrix[i][j] != matrix[j][i] for i in range(n) for j in range(n)):
            raise ValueError("quadratic matrices must be symmetric")
        lower, diagonal = _ldl(matrix)
        slack = -(sum(center[i] * matrix[i][j] * center[j] for i in range(n) for j in range(n))
                  + sum(linear[i] * center[i] for i in range(n)) + constant)
        if slack <= 0:
            raise Unsupported("no_common_strict_center", "the supplied center is not strict for every inequality",
                              {"constraint": index, "slack": _s(slack)})
        gradient = [2 * sum(matrix[i][j] * center[j] for j in range(n)) + linear[i] for i in range(n)]
        gradient_l1 = sum(abs(x) for x in gradient)
        quadratic_l1 = sum(abs(x) for row in matrix for x in row)
        slacks.append(slack)
        gradients.append(gradient_l1)
        norms.append(quadratic_l1)
        records.append({
            "quadratic": [[_s(x) for x in row] for row in matrix],
            "linear": [_s(x) for x in linear], "constant": _s(constant),
            "ldl": {"lower": [[_s(x) for x in row] for row in lower], "diagonal": [_s(x) for x in diagonal]},
            "slack": _s(slack), "gradient": [_s(x) for x in gradient],
            "gradient_l1": _s(gradient_l1), "quadratic_l1": _s(quadratic_l1),
        })
    radius = Q(1)
    while any(s - g * radius - h * radius * radius < s / 2 for s, g, h in zip(slacks, gradients, norms)):
        radius /= 2
    residuals = [s - g * radius - h * radius * radius for s, g, h in zip(slacks, gradients, norms)]
    cert = {
        "coordinates": coordinates, "center": [_s(x) for x in center], "constraints": records,
        "inradius": {"radius": str(radius), "norm": "euclidean", "residuals": [_s(x) for x in residuals],
                     "bound": "q_i(center+h)<=-slack_i+gradient_l1_i*r+quadratic_l1_i*r^2"},
        "retraction": {
            "rule": "radial_max_gauge", "direction": "v=x-center",
            "A": "v^T*Q_i*v", "B": "gradient_i^T*v", "s": "slack_i",
            "gauge_equation": "s*g^2-B*g-A=0", "root_choice": "largest_nonnegative",
            "gauge_formula": "(B+sqrt(B^2+4*s*A))/(2*s)",
            "scale": "max(1,g_1(v),...,g_m(v))", "map": "center+v/scale",
            "unbounded_ray_gauge": "0_when_A=0_and_B<=0",
        },
        "seams": {"rule": "max_agreement", "identities": "g_i=g_j>=1_implies_v/g_i=v/g_j"},
        "reach": {"closed_convex_set": "infinite", "boundary": "not_claimed",
                  "metric_projection_identity": "not_claimed"},
    }
    if field:
        cert["field"] = field.to_data()
    return {"kind": "convex_repair", "status": "CERTIFIED", "certificate": cert}


# Sparse bivariate polynomials use exponent pairs as keys.  No coordinate name
# appears in an algebraic decision.
def _bp(data):
    out = {}
    if not isinstance(data, list):
        raise ValueError("a sparse bivariate polynomial must be a list of terms")
    for item in data:
        powers = item["powers"]
        if len(powers) != 2 or any(not isinstance(i, int) or isinstance(i, bool) or i < 0 for i in powers):
            raise ValueError("bivariate powers must be two nonnegative integers")
        key = tuple(powers)
        out[key] = out.get(key, Q(0)) + a.rational(item["coefficient"])
    return {k: v for k, v in out.items() if v}


def _bs(polynomial):
    return [{"powers": list(k), "coefficient": str(polynomial[k])}
            for k in sorted(polynomial, key=lambda key: (sum(key), -key[0])) if polynomial[k]]


def _badd(left, right):
    out = dict(left)
    for k, v in right.items():
        out[k] = out.get(k, Q(0)) + v
        if not out[k]:
            del out[k]
    return out


def _bscale(polynomial, scalar):
    return {k: v * scalar for k, v in polynomial.items() if v * scalar}


def _bmul(left, right):
    out = {}
    for (i, j), c in left.items():
        for (k, l), d in right.items():
            p = (i + k, j + l)
            out[p] = out.get(p, Q(0)) + c * d
    return {p: v for p, v in out.items() if v}


def _bpow(polynomial, exponent):
    out = {(0, 0): Q(1)}
    while exponent:
        if exponent % 2:
            out = _bmul(out, polynomial)
        exponent //= 2
        if exponent:
            polynomial = _bmul(polynomial, polynomial)
    return out


def _bder(polynomial, variable):
    out = {}
    for powers, c in polynomial.items():
        if powers[variable]:
            q = list(powers)
            q[variable] -= 1
            out[tuple(q)] = c * powers[variable]
    return out


def _beval(polynomial, point):
    return sum(c * point[0] ** i * point[1] ** j for (i, j), c in polynomial.items())


def _bdegree(polynomial):
    return max((sum(k) for k in polynomial), default=-1)


def _blead(polynomial):
    return max(polynomial, key=lambda k: (sum(k), k))


def _bdiv(dividend, divisor):
    if not divisor:
        raise ZeroDivisionError("zero bivariate divisor")
    work, quotient, remainder = dict(dividend), {}, {}
    lead = _blead(divisor)
    while work:
        k = _blead(work)
        if all(k[i] >= lead[i] for i in range(2)):
            power = tuple(k[i] - lead[i] for i in range(2))
            scalar = work[k] / divisor[lead]
            quotient[power] = quotient.get(power, Q(0)) + scalar
            work = _badd(work, _bscale(_bmul({power: Q(1)}, divisor), -scalar))
        else:
            remainder[k] = work.pop(k)
    return quotient, remainder


def _rf(numerator, denominator=(Q(1),)):
    numerator, denominator = a.poly(numerator), a.poly(denominator)
    if not any(denominator):
        raise ValueError("a rational-function denominator cannot vanish identically")
    g = a.gcd(numerator, denominator)
    numerator, denominator = a.divrem(numerator, g)[0], a.divrem(denominator, g)[0]
    scale = denominator[-1]
    return a.poly([x / scale for x in numerator]), a.poly([x / scale for x in denominator])


def _rfadd(left, right):
    n, d = left
    p, q = right
    return _rf(a.add(a.mul(n, q), a.mul(p, d)), a.mul(d, q))


def _rfder(function):
    n, d = function
    return _rf(a.sub(a.mul(a.derivative(n), d), a.mul(n, a.derivative(d))), a.mul(d, d))


def _rfeval(function, t):
    return a.evaluate(function[0], t) / a.evaluate(function[1], t)


def _pullback(polynomial, functions):
    if not polynomial:
        return a.poly([0]), a.poly([1])
    dx = max(k[0] for k in polynomial)
    dy = max(k[1] for k in polynomial)
    (nx, qx), (ny, qy) = functions
    total = a.poly([0])
    for (i, j), coefficient in polynomial.items():
        value = a.mul(a.mul(a.power(nx, i), a.power(qx, dx - i)),
                      a.mul(a.power(ny, j), a.power(qy, dy - j)))
        total = a.add(total, [coefficient * x for x in value])
    return _rf(total, a.mul(a.power(qx, dx), a.power(qy, dy)))


def _monomials(degree):
    return [(i, d - i) for d in range(degree + 1) for i in range(d, -1, -1)]


def _columns(degree, functions):
    (nx, dx), (ny, dy) = functions
    return [a.mul(a.mul(a.power(nx, i), a.power(dx, degree - i)),
                  a.mul(a.power(ny, j), a.power(dy, degree - j))) for i, j in _monomials(degree)]


def _coefficient_matrix(columns):
    height = max(map(len, columns))
    return [[p[i] if i < len(p) else Q(0) for p in columns] for i in range(height)]


def _rref(matrix):
    result = [list(row) for row in matrix]
    if not result:
        return result, []
    pivot_columns, row = [], 0
    for column in range(len(result[0])):
        pivot = next((j for j in range(row, len(result)) if result[j][column]), None)
        if pivot is None:
            continue
        result[row], result[pivot] = result[pivot], result[row]
        scale = result[row][column]
        result[row] = [x / scale for x in result[row]]
        for j in range(len(result)):
            if j != row and result[j][column]:
                scale = result[j][column]
                result[j] = [x - scale * y for x, y in zip(result[j], result[row])]
        pivot_columns.append(column)
        row += 1
        if row == len(result):
            break
    return result, pivot_columns


def _nullspace(matrix):
    rr, pivots = _rref(matrix)
    width = len(matrix[0])
    basis = []
    for free in range(width):
        if free in pivots:
            continue
        vector = [Q(0)] * width
        vector[free] = Q(1)
        for row, column in enumerate(pivots):
            vector[column] = -rr[row][free]
        basis.append(vector)
    return basis


def _inverse(functions, supplied=None):
    if supplied is not None:
        candidates = [(_bp(supplied["numerator"]), _bp(supplied["denominator"]), "supplied")]
    else:
        candidates = []
        for degree in range(1, 5):
            mons, columns = _monomials(degree), _columns(degree, functions)
            matrix = _coefficient_matrix(columns + [a.neg(a.mul([0, 1], p)) for p in columns])
            for vector in _nullspace(matrix):
                n = {k: c for k, c in zip(mons, vector[:len(mons)]) if c}
                d = {k: c for k, c in zip(mons, vector[len(mons):]) if c}
                if any(_pullback(d, functions)[0]):
                    candidates.append((n, d, "synthesized"))
                    break
            if candidates:
                break
    for numerator, denominator, source in candidates:
        pn, pd = _pullback(numerator, functions), _pullback(denominator, functions)
        residual = a.sub(a.mul(pn[0], pd[1]), a.mul([0, 1], a.mul(pd[0], pn[1])))
        if any(pd[0]) and not any(residual):
            scale = next(denominator[k] for k in sorted(denominator, key=lambda key: (sum(key), -key[0])))
            return _bscale(numerator, 1 / scale), _bscale(denominator, 1 / scale), source
    raise Unsupported("no_birational_inverse", "no degree-at-most-four rational inverse was certified; a multiple cover is not normalization")


def _divisors(number):
    number = abs(number)
    if isqrt(number) > 1000000:
        raise Unsupported("exact_factorization_budget", "integer divisor enumeration exceeds the declared exact budget")
    out = set()
    for d in range(1, isqrt(number) + 1):
        if number % d == 0:
            out.update((d, number // d))
    return sorted(out)


def _infinite_variations(chain, negative):
    signs = [((-1) ** (len(p) - 1) if negative else 1) * (1 if p[-1] > 0 else -1) for p in chain]
    return sum(x != y for x, y in zip(signs, signs[1:]))


def _real_roots(polynomial, purpose):
    polynomial = a.poly(polynomial)
    if not any(polynomial):
        raise Unsupported("positive_dimensional_event", "an event polynomial vanishes identically", {"purpose": purpose})
    squarefree = a.squarefree(polynomial)
    remainder, roots = squarefree, []
    if len(remainder) > 1 and not remainder[0]:
        roots.append(Q(0))
        remainder = a.divrem(remainder, [0, 1])[0]
    if len(remainder) == 2:
        roots.append(-remainder[0] / remainder[1])
        remainder = a.poly([remainder[1]])
    elif len(remainder) > 2:
        denominator = 1
        for coefficient in remainder:
            denominator = denominator * coefficient.denominator // integer_gcd(denominator, coefficient.denominator)
        integers = [int(x * denominator) for x in remainder]
        common = 0
        for coefficient in integers:
            common = integer_gcd(common, coefficient)
        integers = [x // common for x in integers]
        numerators, denominators = _divisors(integers[0]), _divisors(integers[-1])
        if len(numerators) * len(denominators) > 100000:
            raise Unsupported("exact_factorization_budget", "rational-root candidates exceed the declared exact budget")
        candidates = {sign * Q(n, d) for n in numerators for d in denominators for sign in (-1, 1)}
        for root in sorted(candidates):
            if len(remainder) > 1 and not a.evaluate(remainder, root):
                roots.append(root)
                remainder = a.divrem(remainder, [-root, 1])[0]
    chain = a.sturm(remainder)
    negative, positive = _infinite_variations(chain, True), _infinite_variations(chain, False)
    unresolved = negative - positive
    certificate = {"polynomial": _ps(polynomial), "squarefree": _ps(squarefree),
                   "rational_roots": [str(x) for x in sorted(roots)], "remaining": _ps(remainder),
                   "sturm_chain": [_ps(p) for p in chain], "variations_at_infinity": [negative, positive],
                   "unresolved_real_root_count": unresolved}
    if unresolved:
        raise Unsupported("nonrational_curve_event", "a real event parameter or coordinate is not rational in the implemented curve slice",
                          {"purpose": purpose, "root_certificate": certificate,
                           "isolating_intervals": [[str(lo), str(hi)] for lo, hi in a.isolate_roots(remainder)]})
    return sorted(roots), certificate


def _polynomial_determinant(rows):
    n = len(rows)
    if n == 0:
        return a.poly([1])
    matrix = [[a.poly(x) for x in row] for row in rows]
    previous, sign = a.poly([1]), 1
    for k in range(n - 1):
        pivot = next((i for i in range(k, n) if any(matrix[i][k])), None)
        if pivot is None:
            return a.poly([0])
        if pivot != k:
            matrix[k], matrix[pivot] = matrix[pivot], matrix[k]
            sign = -sign
        value = matrix[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                numerator = a.sub(a.mul(value, matrix[i][j]), a.mul(matrix[i][k], matrix[k][j]))
                quotient, residual = a.divrem(numerator, previous)
                if any(residual):
                    raise ArithmeticError("fraction-free resultant division was not exact")
                matrix[i][j] = quotient
            matrix[i][k] = a.poly([0])
        previous = value
    return a.poly([sign * x for x in matrix[-1][-1]])


def _resultant(left, right, eliminated):
    def coefficients(polynomial):
        count = max((k[eliminated] for k in polynomial), default=-1) + 1
        values = [[Q(0)] for _ in range(count)]
        for powers, c in polynomial.items():
            i, j = powers[eliminated], powers[1 - eliminated]
            values[i] += [Q(0)] * max(0, j + 1 - len(values[i]))
            values[i][j] += c
        return [a.poly(p) for p in values]
    left, right = coefficients(left), coefficients(right)
    if not left or not right:
        return a.poly([0])
    m, n = len(left) - 1, len(right) - 1
    if m == n == 0:
        # A unit resultant for two parameter-dependent constants would not
        # imply absence of simultaneous zeros after specialization.
        return a.poly([0])
    if m == 0:
        return a.power(left[0], n)
    if n == 0:
        return a.power(right[0], m)
    zero = a.poly([0])
    rows = [[zero] * i + list(reversed(left)) + [zero] * (n - i - 1) for i in range(n)]
    rows += [[zero] * i + list(reversed(right)) + [zero] * (m - i - 1) for i in range(m)]
    return _polynomial_determinant(rows)


def _fiber(polynomial, fixed_variable, value):
    degree = max((k[1 - fixed_variable] for k in polynomial), default=0)
    out = [Q(0)] * (degree + 1)
    for powers, c in polynomial.items():
        out[powers[1 - fixed_variable]] += c * value ** powers[fixed_variable]
    return a.poly(out)


def _common_points(polynomials, purpose):
    for index, polynomial in enumerate(polynomials):
        if polynomial and set(polynomial) == {(0, 0)}:
            return [], {"method": "nonzero_constant", "polynomial_index": index}
    selected = None
    for left, right in combinations(range(len(polynomials)), 2):
        for eliminated in (1, 0):
            result = _resultant(polynomials[left], polynomials[right], eliminated)
            if any(result):
                selected = (left, right, eliminated, result)
                break
        if selected:
            break
    if selected is None:
        raise Unsupported("unresolved_plane_elimination", "no nonzero pairwise resultant certifies a finite real event set",
                          {"purpose": purpose})
    left, right, eliminated, resultant = selected
    values, root_certificate = _real_roots(resultant, purpose + ":eliminant")
    points, fibers = [], []
    for value in values:
        univariates = [_fiber(p, 1 - eliminated, value) for p in polynomials]
        common = a.poly([0])
        for p in univariates:
            common = a.gcd(common, p)
        roots, root_cert = _real_roots(common, purpose + ":fiber")
        fibers.append({"fixed": str(value), "polynomials": [_ps(p) for p in univariates],
                       "gcd": _ps(common), "roots": root_cert})
        for root in roots:
            point = (value, root) if eliminated == 1 else (root, value)
            if all(not _beval(p, point) for p in polynomials):
                points.append(point)
    certificate = {"method": "resultant_fibers", "pair": [left, right], "eliminated_variable": eliminated,
                   "resultant": _ps(resultant), "roots": root_certificate, "fibers": fibers}
    return sorted(set(points)), certificate


def _inverse_composition(numerator, denominator, polynomial):
    degree = len(polynomial) - 1
    out = {}
    for i, coefficient in enumerate(polynomial):
        out = _badd(out, _bscale(_bmul(_bpow(numerator, i), _bpow(denominator, degree - i)), coefficient))
    return out


def _recovery_identity(implicit, inverse_n, inverse_d, function, coordinate):
    n, d = function
    degree = max(len(n), len(d)) - 1
    nn = _bmul(_inverse_composition(inverse_n, inverse_d, n), _bpow(inverse_d, degree - len(n) + 1))
    dd = _bmul(_inverse_composition(inverse_n, inverse_d, d), _bpow(inverse_d, degree - len(d) + 1))
    key = (1, 0) if coordinate == 0 else (0, 1)
    residual = _badd(nn, _bscale(_bmul({key: Q(1)}, dd), -1))
    quotient, remainder = _bdiv(residual, implicit)
    if remainder:
        raise Unsupported("inverse_recovery_identity_failed", "the rational inverse does not recover the affine coordinate modulo the implicit equation")
    return {"coordinate": coordinate, "cleared_degree": degree, "quotient": _bs(quotient), "remainder": []}


def _jets(functions, t, count=3):
    values, current, factorial = [], list(functions), 1
    for order in range(1, count + 1):
        current = [_rfder(f) for f in current]
        factorial *= order
        values.append(tuple(_rfeval(f, t) / factorial for f in current))
    return values


def _det(left, right):
    return left[0] * right[1] - left[1] * right[0]


def _limit(function, endpoint, side):
    n, d = function
    if isinstance(endpoint, str):
        difference = len(n) - len(d)
        if difference < 0:
            return "0"
        ratio = n[-1] / d[-1]
        if difference == 0:
            return str(ratio)
        sign = (1 if ratio > 0 else -1) * ((-1) ** difference if endpoint == "-infinity" else 1)
        return "+infinity" if sign > 0 else "-infinity"
    dn = a.evaluate(d, endpoint)
    if dn:
        return str(a.evaluate(n, endpoint) / dn)
    power = 0
    work = d
    while not a.evaluate(work, endpoint):
        work = a.divrem(work, [-endpoint, 1])[0]
        power += 1
    coefficient = a.evaluate(n, endpoint) / a.evaluate(work, endpoint)
    sign = (1 if coefficient > 0 else -1) * ((-1) ** power if side < 0 else 1)
    return "+infinity" if sign > 0 else "-infinity"


def _curve(spec):
    coordinates = _coordinates(spec, 2)
    if "field" in spec:
        raise Unsupported("curve_coefficient_field", "the implemented rational-curve slice uses rational coefficients")
    implicit = _bp(spec["implicit"])
    degree = _bdegree(implicit)
    if degree not in (2, 3, 4):
        raise Unsupported("implicit_degree_scope", "the implemented implicit curve degrees are two, three, and four")
    parameterization = spec["parameterization"]
    numerators, denominators = parameterization["numerators"], parameterization["denominators"]
    if len(numerators) != 2 or len(denominators) != 2:
        raise ValueError("two rational coordinate functions are required")
    functions = [_rf(n, d) for n, d in zip(numerators, denominators)]
    if any(max(len(n), len(d)) > 5 for n, d in functions):
        raise Unsupported("parameter_degree_scope", "reduced coordinate numerator and denominator degrees must be at most four")
    substituted = _pullback(implicit, functions)
    if any(substituted[0]):
        raise Unsupported("parameterization_identity_failed", "the implicit polynomial does not vanish identically under substitution",
                          {"numerator": _ps(substituted[0])})
    lower_columns = _columns(degree - 1, functions)
    _, pivots = _rref(_coefficient_matrix(lower_columns))
    if len(pivots) != len(lower_columns):
        raise Unsupported("implicit_not_minimal", "a lower-degree polynomial vanishes on the parametrization; the supplied equation is not the minimal irreducible curve")
    inverse_n, inverse_d, inverse_source = _inverse(functions, spec.get("normalization_inverse"))
    inverse_pulled_n, inverse_pulled_d = _pullback(inverse_n, functions), _pullback(inverse_d, functions)
    inverse_identity = a.sub(a.mul(inverse_pulled_n[0], inverse_pulled_d[1]),
                             a.mul([0, 1], a.mul(inverse_pulled_d[0], inverse_pulled_n[1])))
    recovery = [_recovery_identity(implicit, inverse_n, inverse_d, f, i) for i, f in enumerate(functions)]
    poles, pole_certificate = _real_roots(a.mul(functions[0][1], functions[1][1]), "parameter poles")
    # A finite image at t=infinity needs an additional chart, outside this slice.
    if all(len(n) <= len(d) for n, d in functions):
        raise Unsupported("finite_point_at_parameter_infinity", "the real affine normalization needs an additional chart at parameter infinity")
    exceptional_parameters, exceptional_root_certificate = _real_roots(inverse_pulled_d[0], "inverse denominator")
    exceptional_parameters = [t for t in exceptional_parameters if all(a.evaluate(d, t) for n, d in functions)]
    exceptional_points, exceptional_elimination = _common_points([implicit, inverse_d], "exceptional real curve points")
    fibers = []
    for point in exceptional_points:
        preimages = [t for t in exceptional_parameters if tuple(_rfeval(f, t) for f in functions) == point]
        if not preimages:
            raise Unsupported("uncovered_real_point", "a real point of the implicit curve has no real affine normalization parameter",
                              {"point": [str(x) for x in point]})
        fibers.append({"point": [str(x) for x in point], "parameters": [str(t) for t in preimages]})
    fx, fy = _bder(implicit, 0), _bder(implicit, 1)
    singular_points, singular_elimination = _common_points([implicit, fx, fy], "real curve singularities")
    singularities = []
    for point in singular_points:
        if _beval(inverse_d, point):
            candidates = [_beval(inverse_n, point) / _beval(inverse_d, point)]
        else:
            candidates = [t for t in exceptional_parameters if tuple(_rfeval(f, t) for f in functions) == point]
        jets = [_jets(functions, t) for t in candidates]
        base = {"point": [str(x) for x in point], "parameters": [str(t) for t in candidates],
                "jets": [[[str(x) for x in jet] for jet in branch] for branch in jets]}
        if len(candidates) == 1 and jets[0][0] == (0, 0) and _det(jets[0][1], jets[0][2]):
            base.update({"classification": "ordinary_cusp", "jet_determinant": str(_det(jets[0][1], jets[0][2])),
                         "inverse_continuity": "continuous", "regular_immersion": False})
        elif len(candidates) == 2 and _det(jets[0][0], jets[1][0]):
            base.update({"classification": "transverse_node", "tangent_determinant": str(_det(jets[0][0], jets[1][0])),
                         "inverse_continuity": "no_continuous_inverse_at_node", "regular_immersion": True})
        else:
            raise Unsupported("unclassified_curve_singularity", "a real singular fiber is neither an ordinary cusp nor a transverse real node", base)
        singularities.append(base)
    for fiber in fibers:
        if len(fiber["parameters"]) != 1 and not any(
                singular["classification"] == "transverse_node" and singular["point"] == fiber["point"]
                and singular["parameters"] == fiber["parameters"] for singular in singularities):
            raise Unsupported("unclassified_multiple_fiber", "a multiple real normalization fiber was not certified as a transverse node", fiber)
    projection = spec["projection"]
    linear, constant = [a.rational(x) for x in projection["linear"]], a.rational(projection.get("constant", 0))
    if len(linear) != 2:
        raise ValueError("a plane projection needs two linear coefficients")
    view = (a.poly([constant]), a.poly([1]))
    for coefficient, (n, d) in zip(linear, functions):
        view = _rfadd(view, (a.poly([coefficient * x for x in n]), d))
    derivative = _rfder(view)
    critical, critical_certificate = _real_roots(derivative[0], "projection critical parameters")
    critical = [t for t in critical if all(a.evaluate(d, t) for n, d in functions)]
    critical_records = []
    for t in critical:
        point = tuple(_rfeval(f, t) for f in functions)
        jets = _jets(functions, t)
        first, second = jets[0], tuple(2 * x for x in jets[1])
        projected_second = sum(linear[i] * second[i] for i in range(2))
        ambient_singular = not _beval(fx, point) and not _beval(fy, point)
        if first == (0, 0):
            classification = "singular_nonimmersion"
        elif projected_second:
            classification = "branch_fold_at_singularity" if ambient_singular else "smooth_fold"
        else:
            raise Unsupported("higher_projection_ramification", "a regular branch has a projection critical point of order greater than two",
                              {"parameter": str(t), "point": [str(x) for x in point]})
        critical_records.append({"parameter": str(t), "point": [str(x) for x in point],
                                 "tangent": [str(x) for x in first], "projection_second_derivative": str(projected_second),
                                 "classification": classification, "ambient_singular": ambient_singular})
    breaks = sorted(set(poles + critical))
    endpoints = ["-infinity"] + breaks + ["+infinity"]
    sheets = []
    for index, (lower, upper) in enumerate(zip(endpoints, endpoints[1:])):
        sample = (Q(0) if isinstance(lower, str) and isinstance(upper, str) else
                  upper - 1 if isinstance(lower, str) else lower + 1 if isinstance(upper, str) else (lower + upper) / 2)
        slope = _rfeval(derivative, sample)
        if not slope:
            raise ArithmeticError("a sheet sample lies on an unlisted critical parameter")
        sheets.append({"id": index, "parameter_interval": [str(lower), str(upper)], "open": True,
                       "sample": str(sample), "derivative_sign": 1 if slope > 0 else -1,
                       "view_endpoint_limits": [_limit(view, lower, 1), _limit(view, upper, -1)]})
    has_node = any(s["classification"] == "transverse_node" for s in singularities)
    has_cusp = any(s["classification"] == "ordinary_cusp" for s in singularities)
    root_equation = [{"constant": str(view[0][i] if i < len(view[0]) else 0),
                      "view_coefficient": str(-view[1][i] if i < len(view[1]) else 0)}
                     for i in range(max(len(view[0]), len(view[1])))]
    cert = {
        "coordinates": coordinates, "implicit": _bs(implicit), "implicit_degree": degree,
        "parameterization": {"numerators": [_ps(f[0]) for f in functions], "denominators": [_ps(f[1]) for f in functions],
                             "poles": pole_certificate, "infinity_maps_to_infinity": True},
        "identity": {"substituted_numerator": _ps(substituted[0])},
        "minimal_degree": {"lower_degree": degree - 1, "monomials": [list(m) for m in _monomials(degree - 1)],
                           "pullback_columns": [_ps(p) for p in lower_columns], "rank": len(pivots), "pivot_columns": pivots},
        "normalization_inverse": {"source": inverse_source, "numerator": _bs(inverse_n), "denominator": _bs(inverse_d),
                                  "identity": _ps(inverse_identity), "recovery_identities": recovery,
                                  "exceptional_parameter_roots": exceptional_root_certificate,
                                  "exceptional_points": fibers, "exceptional_elimination": exceptional_elimination},
        "coverage": "entire_real_affine_curve", "singularity_elimination": singular_elimination,
        "singularities": singularities,
        "normalization": {"domain": "real_parameter_line_minus_poles",
                          "inverse_continuity": "no_continuous_inverse_at_node" if has_node else "continuous",
                          "regular_immersion": not has_cusp,
                          "topology": "parameter_line_topology;distinct_node_parameters_remain_distinct"},
        "enriched_repair": {
            "rule": "retained_parameter_graph_retraction",
            "domain": "D_times_R^2;D=real_parameter_line_minus_poles",
            "target": "{(t,phi(t)):t_in_D}",
            "map": "(t,w)->(t,phi(t))",
            "view": "(t,w)->(t,linear*w+constant)",
            "repaired_view": "(t,u)->(t,linear*phi(t)+constant)",
            "commutation": "v(R(t,w))=r(v(t,w))=(t,h(t))",
            "fixes_target": True,
            "parameter_recovery_from_original_curve": "not_claimed",
        },
        "projection": {"linear": [str(x) for x in linear], "constant": str(constant),
                       "numerator": _ps(view[0]), "denominator": _ps(view[1]),
                       "derivative_numerator": _ps(derivative[0]), "derivative_denominator": _ps(derivative[1]),
                       "critical_root_certificate": critical_certificate, "critical_points": critical_records,
                       "sheets": sheets, "reconstruction_polynomial": root_equation,
                       "reconstruction_rule": "unique_root_in_named_open_parameter_interval",
                       "endpoint_rule": "include_finite_critical_parameters;glue_adjacent_sheet_endpoints_by_parameter_identity",
                       "faithful_unenriched_recovery": "impossible_at_smooth_folds" if any(p["classification"] == "smooth_fold" for p in critical_records) else "not_claimed"},
    }
    return {"kind": "curve", "status": "CERTIFIED", "certificate": cert}


def solve(spec):
    """Return a complete certificate or an explicit exact scope boundary."""
    kind = spec.get("kind") if isinstance(spec, dict) else None
    try:
        _no_floats(spec)
        if not isinstance(spec, dict):
            raise ValueError("the specification must be a JSON record")
        if kind == "convex_repair":
            return _convex(spec)
        if kind == "curve":
            return _curve(spec)
        raise Unsupported("unsupported_kind", "this module decides convex_repair and curve specifications")
    except Unsupported as exc:
        result = {"kind": kind, "status": "INCONCLUSIVE", "code": exc.code, "reason": exc.reason}
        if exc.witness is not None:
            result["witness"] = exc.witness
        return result
    except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError) as exc:
        return {"kind": kind, "status": "INVALID", "code": "invalid_specification", "reason": str(exc)}
    except ArithmeticError as exc:
        return {"kind": kind, "status": "INCONCLUSIVE", "code": "exact_arithmetic_boundary", "reason": str(exc)}
