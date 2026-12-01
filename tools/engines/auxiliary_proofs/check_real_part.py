"""Independent stdlib verifier for exact real-expression certificates.

No discovery module is imported.  Sparse generalized polynomials check
identities; sign rules are conservative and justified by the source domains.
"""

from fractions import Fraction as _RF
import re as _rr


def _rneed(test, message):
    if not test:
        raise ValueError(message)


def _rnum(value):
    if type(value) is int:
        return _RF(value)
    if isinstance(value, str) and _rr.fullmatch(r"-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?", value, _rr.ASCII):
        return _RF(value)
    raise ValueError("invalid rational scalar")


def _risnum(value):
    try:
        _rnum(value)
        return True
    except ValueError:
        return False


def _rroot(value, degree):
    _rneed(type(degree) is int and degree > 0 and value >= 0, "invalid integer root")
    if value in (0, 1) or degree == 1:
        return value
    lower, upper = 0, 1 << ((value.bit_length() + degree - 1) // degree)
    while lower + 1 < upper:
        mid = (lower + upper) // 2
        if mid ** degree <= value:
            lower = mid
        else:
            upper = mid
    for candidate in (lower, upper):
        if candidate ** degree == value:
            return candidate
    raise ValueError("power has no exact rational value")


def _rpower(value, exponent):
    if exponent == 0:
        return _RF(1)
    _rneed(value != 0 or exponent > 0, "division by zero in a power")
    _rneed(value >= 0 or exponent.denominator % 2 == 1, "even root of a negative value")
    sign = -1 if value < 0 else 1
    root = _RF(sign * _rroot(abs(value.numerator), exponent.denominator),
               _rroot(value.denominator, exponent.denominator))
    return root ** exponent.numerator


def _rconst(value):
    return {(): value} if value else {}


def _rvar(name, exponent=_RF(1)):
    return {((name, exponent),): _RF(1)} if exponent else _rconst(_RF(1))


def _radd(left, right):
    result = dict(left)
    for monomial, coefficient in right.items():
        result[monomial] = result.get(monomial, _RF(0)) + coefficient
        if not result[monomial]:
            del result[monomial]
    return result


def _rscale(poly, scalar):
    return {monomial: coefficient * scalar for monomial, coefficient in poly.items() if coefficient * scalar}


def _rmul(left, right):
    result = {}
    for lm, lc in left.items():
        for rm, rc in right.items():
            powers = dict(lm)
            for variable, exponent in rm:
                powers[variable] = powers.get(variable, _RF(0)) + exponent
            monomial = tuple(sorted((v, e) for v, e in powers.items() if e))
            result[monomial] = result.get(monomial, _RF(0)) + lc * rc
            if not result[monomial]:
                del result[monomial]
    return result


def _rpowpoly(poly, exponent):
    _rneed(exponent >= 0, "negative polynomial exponent")
    result = _rconst(_RF(1))
    while exponent:
        if exponent % 2:
            result = _rmul(result, poly)
        exponent //= 2
        if exponent:
            poly = _rmul(poly, poly)
    return result


def _rsubstitute(poly, values, domains):
    result = {}
    for monomial, coefficient in poly.items():
        term = _rconst(coefficient)
        for variable, exponent in monomial:
            if variable not in values:
                factor = _rvar(variable, exponent)
            else:
                base = values[variable]
                _rneed(exponent.denominator == 1 and exponent >= 0, "substitution needs polynomial exponents")
                factor = _rpowpoly(base, exponent.numerator)
            term = _rmul(term, factor)
        result = _radd(result, term)
    return result


def _rpoly(expression, domains):
    if _risnum(expression):
        return _rconst(_rnum(expression))
    if isinstance(expression, str):
        _rneed(expression in domains, "undeclared variable")
        return _rvar(expression)
    _rneed(isinstance(expression, list) and bool(expression), "invalid expression")
    op = expression[0]
    if op in ("add", "mul"):
        result = {} if op == "add" else _rconst(_RF(1))
        for argument in expression[1:]:
            term = _rpoly(argument, domains)
            result = _radd(result, term) if op == "add" else _rmul(result, term)
        return result
    if op == "sqrt":
        _rneed(len(expression) == 2, "sqrt arity")
        return _rpoly(["pow", expression[1], "1/2"], domains)
    _rneed(op == "pow" and len(expression) == 3, "unknown operation or arity")
    base, exponent = expression[1], _rnum(expression[2])
    if exponent == 0:
        return _rconst(_RF(1))
    if isinstance(base, list) and base and exponent.denominator == 1 and exponent >= 0:
        if base[0] == "sqrt" and len(base) == 2:
            return _rpoly(["pow", base[1], str(exponent / 2)], domains)
        if base[0] == "pow" and len(base) == 3:
            return _rpoly(["pow", base[1], str(_rnum(base[2]) * exponent)], domains)
        if base[0] == "mul":
            return _rpoly(["mul"] + [["pow", part, str(exponent)] for part in base[1:]], domains)
    if isinstance(base, str) and base in domains:
        return _rvar(base, exponent)
    poly = _rpoly(base, domains)
    if exponent.denominator == 1 and exponent >= 0:
        return _rpowpoly(poly, exponent.numerator)
    if not poly:
        return _rconst(_rpower(_RF(0), exponent))
    _rneed(len(poly) == 1, "nonpolynomial radical identity is outside the checker fragment")
    monomial, coefficient = next(iter(poly.items()))
    new_monomial = []
    for variable, power in monomial:
        updated = power * exponent
        lo, _ = domains[variable]
        if lo is None or lo < 0:
            # Even roots may remove a sign, so sqrt(x^2)=x is never used.
            _rneed(exponent.denominator % 2 == 1 or
                   (updated.denominator == 1 and updated.numerator % 2 == 0),
                   "unsafe distribution of an even root")
        if updated:
            new_monomial.append((variable, updated))
    return {tuple(new_monomial): _rpower(coefficient, exponent)}


def _rbounds(expression, domains):
    if _risnum(expression):
        value = _rnum(expression)
        return value, value
    if isinstance(expression, str):
        _rneed(expression in domains, "undeclared variable")
        return domains[expression]
    op = expression[0]
    if op == "add":
        pairs = [_rbounds(part, domains) for part in expression[1:]]
        return (sum((pair[0] for pair in pairs), _RF(0)) if all(pair[0] is not None for pair in pairs) else None,
                sum((pair[1] for pair in pairs), _RF(0)) if all(pair[1] is not None for pair in pairs) else None)
    if op == "mul":
        low, high = _RF(1), _RF(1)
        for part in expression[1:]:
            a, b = _rbounds(part, domains)
            if (low == high == 0) or (a == b == 0):
                low = high = _RF(0)
            elif None in (low, high, a, b):
                return None, None
            else:
                products = (low * a, low * b, high * a, high * b)
                low, high = min(products), max(products)
        return low, high
    base = expression[1]
    exponent = _RF(1, 2) if op == "sqrt" else _rnum(expression[2])
    if exponent == 0:
        return _RF(1), _RF(1)
    low, high = _rbounds(base, domains)
    if exponent > 0 and exponent.numerator % 2 == 0:
        # Every positive even-numerator real power has its minimum at zero.
        # Endpoint-only bounds would be false for x^(2/3) on [-1,1].
        values = None
        if low is not None and high is not None:
            try:
                values = (_rpower(low, exponent), _rpower(high, exponent))
            except ValueError:
                pass
        lower = _RF(0) if low is None or high is None or low <= 0 <= high or values is None else min(values)
        return lower, max(values) if values is not None else None
    if low is not None and high is not None:
        try:
            values = (_rpower(low, exponent), _rpower(high, exponent))
            if exponent < 0 and low <= 0 <= high:
                return None, None
            return min(values), max(values)
        except ValueError:
            pass
    if exponent > 0 and low is not None and low >= 0:
        try:
            return _rpower(low, exponent), None
        except ValueError:
            return _RF(0), None
    return None, None


def _rterm_nonnegative(monomial, coefficient, domains):
    if not coefficient:
        return True
    negative = coefficient < 0
    for variable, exponent in monomial:
        lo, hi = domains[variable]
        if exponent == 0:
            continue
        if exponent.numerator % 2 == 0:
            continue
        if lo is not None and lo >= 0:
            continue
        if hi is not None and hi <= 0 and exponent.denominator % 2 == 1:
            negative = not negative
            continue
        return False
    return not negative


def _rpoly_nonnegative(poly, domains):
    if all(_rterm_nonnegative(m, c, domains) for m, c in poly.items()):
        return True
    for variable, (low, high) in domains.items():
        if low is None or high is None:
            continue
        exponents = [dict(m).get(variable, _RF(0)) for m in poly]
        if not any(exponents) or any(exponent not in (0, 1) for exponent in exponents):
            continue
        endpoint_polys = [_rsubstitute(poly, {variable: _rconst(endpoint)}, domains) for endpoint in (low, high)]
        if all(_rpoly_nonnegative(endpoint, domains) for endpoint in endpoint_polys):
            return True
    return False


def _rsigns(expression, domains):
    low, high = _rbounds(expression, domains)
    nn, np = low is not None and low >= 0, high is not None and high <= 0
    if nn or np:
        return nn, np
    if isinstance(expression, list):
        op = expression[0]
        if op == "sqrt":
            return True, False
        if op == "pow":
            exponent = _rnum(expression[2])
            if exponent == 0 or exponent.numerator % 2 == 0 or exponent.denominator % 2 == 0:
                return True, False
            return _rsigns(expression[1], domains)
        signs = [_rsigns(part, domains) for part in expression[1:]]
        if op == "add":
            nn, np = all(s[0] for s in signs), all(s[1] for s in signs)
        elif op == "mul":
            if any(a and b for a, b in signs):
                return True, True
            if all(a or b for a, b in signs):
                negative = sum(b for a, b in signs) % 2
                return not negative, bool(negative)
        if nn or np:
            return nn, np
    try:
        poly = _rpoly(expression, domains)
        return _rpoly_nonnegative(poly, domains), _rpoly_nonnegative(_rscale(poly, _RF(-1)), domains)
    except ValueError:
        return False, False


def _rvalidate(expression, domains, universal=True):
    if _risnum(expression):
        return
    if isinstance(expression, str):
        _rneed(expression in domains, "undeclared variable")
        return
    _rneed(isinstance(expression, list) and bool(expression) and isinstance(expression[0], str), "invalid AST")
    op = expression[0]
    if op in ("add", "mul"):
        for part in expression[1:]:
            _rvalidate(part, domains, universal)
        return
    _rneed((op == "sqrt" and len(expression) == 2) or (op == "pow" and len(expression) == 3), "invalid operation or arity")
    _rvalidate(expression[1], domains, universal)
    exponent = _RF(1, 2) if op == "sqrt" else _rnum(expression[2])
    if universal:
        if exponent.denominator % 2 == 0:
            _rneed(_rsigns(expression[1], domains)[0], "even-root radicand is not nonnegative on the source domain")
        if exponent < 0:
            low, high = _rbounds(expression[1], domains)
            _rneed((low is not None and low > 0) or (high is not None and high < 0), "negative power is not defined throughout the domain")


def _rrelation(relation, domains, universal=True):
    _rneed(isinstance(relation, dict) and relation.get("rel") in ("ge", "le", "eq", "gt", "lt", "ne"), "invalid relation")
    _rneed("left" in relation and "right" in relation, "relation lacks sides")
    _rvalidate(relation["left"], domains, universal)
    _rvalidate(relation["right"], domains, universal)


def _rread(claim, universal):
    _rneed(isinstance(claim, dict) and claim.get("kind") == "real", "wrong claim kind")
    variables = claim.get("variables")
    _rneed(isinstance(variables, dict), "missing variable domains")
    domains = {}
    for name, domain in variables.items():
        _rneed(isinstance(name, str) and bool(name) and not name.startswith("@") and not _risnum(name), "invalid source variable name")
        if domain == "real":
            domains[name] = (None, None)
        elif domain == "nonnegative":
            domains[name] = (_RF(0), None)
        else:
            _rneed(isinstance(domain, list) and len(domain) == 3 and domain[0] == "interval", "invalid domain")
            low, high = _rnum(domain[1]), _rnum(domain[2])
            _rneed(low <= high, "reversed interval")
            domains[name] = low, high
    hypotheses = claim.get("hypotheses", [])
    _rneed(isinstance(hypotheses, list), "hypotheses must be a list")
    for relation in hypotheses:
        _rrelation(relation, domains, universal)
    conclusion = claim.get("conclusion")
    _rrelation(conclusion, domains, universal)
    _rneed(conclusion["rel"] in ("ge", "le", "eq"), "unsupported conclusion relation")
    return domains, hypotheses, conclusion


def _reqpoly(left, right, domains, message):
    _rvalidate(left, domains)
    _rvalidate(right, domains)
    _rneed(_rpoly(left, domains) == _rpoly(right, domains), message)


def _rpythagorean(geometry, left, right, residual, pieces, lifting, domains):
    _rneed(isinstance(geometry, dict) and geometry.get("kind") == "pythagorean", "missing Pythagorean geometry")
    long = ["pow", left, 2] if lifting == "square" else left
    leg = ["pow", right, 2] if lifting == "square" else right
    _rneed(_rsigns(long, domains)[0] and _rsigns(leg, domains)[0], "squared lengths are not nonnegative")
    _reqpoly(geometry.get("long_squared"), long, domains, "long length is unbound")
    _reqpoly(geometry.get("leg_squared"), leg, domains, "leg length is unbound")
    _reqpoly(geometry.get("altitude_squared"), residual, domains, "altitude is unbound")
    _rneed(geometry.get("legs") == pieces, "drawn square pieces differ from the checked decomposition")


def _rrootbase(expression):
    if isinstance(expression, list) and expression:
        if expression[0] == "sqrt" and len(expression) == 2:
            return expression[1]
        if expression[0] == "pow" and len(expression) == 3 and _rnum(expression[2]) == _RF(1, 2):
            return expression[1]
    return None


def _rroots(expression):
    if not isinstance(expression, list):
        return []
    result = []
    base = _rrootbase(expression)
    if base is not None:
        result.append(base)
    for part in expression[1:]:
        if isinstance(part, list):
            result.extend(_rroots(part))
    return result


def _rconic(geometry, left, right, residual, pieces, lifting, domains):
    _rneed(isinstance(geometry, dict) and geometry.get("kind") == "conic", "invalid conic construction")
    _rpythagorean(geometry.get("pythagorean"), left, right, residual, pieces, lifting, domains)
    axes = geometry.get("input_axes")
    _rneed(isinstance(axes, list) and len(axes) == 2 and all(isinstance(v, str) and v in domains for v in axes) and axes[0] != axes[1], "invalid conic input axes")
    a, b = axes
    roots = _rroots(left) + _rroots(right)
    _rneed(len(roots) == 1, "conic needs exactly one source square root")
    if _rrootbase(left) is not None:
        nonroot = right
    else:
        _rneed(_rrootbase(right) is not None, "source root is not a complete side")
        nonroot = left
    radicand = geometry.get("root_radicand")
    _reqpoly(radicand, roots[0], domains, "conic radicand is unbound")
    mapping, inverse = geometry.get("coordinate_map"), geometry.get("inverse_map")
    _rneed(isinstance(mapping, list) and len(mapping) == 2 and isinstance(inverse, list) and len(inverse) == 2, "invalid coordinate maps")
    _reqpoly(mapping[0], nonroot, domains, "mean coordinate differs from source side")
    _reqpoly(mapping[1], ["mul", "1/2", ["add", a, ["mul", -1, b]]], domains, "difference coordinate is unbound")
    mean, difference = [_rpoly(expression, domains) for expression in mapping]
    alpha = _rsubstitute(mean, {a: _rconst(_RF(1)), b: {}}, domains)
    beta = _rsubstitute(mean, {a: {}, b: _rconst(_RF(1))}, domains)
    _rneed(mean == _radd(_rmul(alpha, _rvar(a)), _rmul(beta, _rvar(b))), "mean is not homogeneous affine in the input axes")
    _rneed(_radd(alpha, beta) == _rconst(_RF(1)), "mean weights do not sum to one")
    _rneed(_rpoly_nonnegative(alpha, domains) and _rpoly_nonnegative(beta, domains), "mean weights have no nonnegative domain proof")
    aux = {name: interval for name, interval in domains.items() if name not in (a, b)}
    aux.update({"@m": (None, None), "@d": (None, None)})
    for expression in inverse:
        _rvalidate(expression, aux)
    inv = [_rpoly(expression, aux) for expression in inverse]
    expected_inv = [_radd(_rvar("@m"), _rscale(_rmul(beta, _rvar("@d")), _RF(2))),
                    _radd(_rvar("@m"), _rscale(_rmul(alpha, _rvar("@d")), _RF(-2)))]
    _rneed(inv == expected_inv, "inverse shear is unbound")
    for poly, expected in ((mean, _rvar("@m")), (difference, _rvar("@d"))):
        _rneed(_rsubstitute(poly, {a: inv[0], b: inv[1]}, aux) == expected, "forward/inverse composition fails")
    for poly, expected in ((inv[0], _rvar(a)), (inv[1], _rvar(b))):
        _rneed(_rsubstitute(poly, {"@m": mean, "@d": difference}, domains) == expected, "inverse/forward composition fails")
    transformed = geometry.get("transformed")
    _rvalidate(transformed, aux)
    actual = _rpoly(transformed, aux)
    _rneed(actual == _rsubstitute(_rpoly(radicand, domains), {a: inv[0], b: inv[1]}, aux), "transformed locus differs from source radicand")
    m2, d2 = _rvar("@m", _RF(2)), _rvar("@d", _RF(2))
    symmetric = alpha == beta == _rconst(_RF(1, 2))
    if symmetric:
        if actual == _radd(m2, _rscale(d2, _RF(-1))):
            family = "circle"
        else:
            _rneed(actual == _radd(m2, d2), "unclassified symmetric conic")
            family = "hyperbola"
    else:
        _rneed(actual == _radd(m2, _rscale(_rmul(_rmul(alpha, beta), d2), _RF(4))), "unclassified weighted conic")
        family = "weighted_hyperbola"
    _rneed(geometry.get("family") == family and type(geometry.get("sheared")) is bool and geometry["sheared"] == (not symmetric), "conic classification is false")


def _rsos(claim, cert, status, domains, conclusion):
    _rneed(status == "proved", "SOS certificate cannot justify a counterexample")
    left, right = conclusion["left"], conclusion["right"]
    if conclusion["rel"] == "le":
        left, right = right, left
    lifting = cert.get("lifting")
    _rneed(lifting in ("direct", "square"), "invalid lifting mode")
    if lifting == "square":
        _rneed(_rsigns(left, domains)[0] and _rsigns(right, domains)[0], "squaring is not order-reflecting on the source domain")
        expected = _radd(_rpoly(["pow", left, 2], domains), _rscale(_rpoly(["pow", right, 2], domains), _RF(-1)))
    else:
        expected = _radd(_rpoly(left, domains), _rscale(_rpoly(right, domains), _RF(-1)))
    residual = cert.get("residual")
    _rvalidate(residual, domains)
    _rneed(_rpoly(residual, domains) == expected, "residual is not the oriented source difference")
    if conclusion["rel"] == "eq":
        _rneed(not expected, "one-sided nonnegativity does not prove equality")
    pieces = cert.get("pieces")
    _rneed(isinstance(pieces, list), "missing square decomposition")
    total = {}
    for piece in pieces:
        _rneed(isinstance(piece, dict) and "weight" in piece and "length" in piece, "invalid square piece")
        weight, length = piece["weight"], piece["length"]
        _rvalidate(weight, domains)
        _rvalidate(length, domains)
        _rneed(_rsigns(weight, domains)[0], "square weight lacks a nonnegative domain proof")
        total = _radd(total, _rmul(_rpoly(weight, domains), _rpoly(["pow", length, 2], domains)))
    _rneed(total == expected, "square decomposition does not sum to the residual")
    geometry = cert.get("geometry")
    _rneed(isinstance(geometry, dict), "missing geometry")
    if geometry.get("kind") == "conic":
        _rconic(geometry, left, right, residual, pieces, lifting, domains)
    else:
        _rpythagorean(geometry, left, right, residual, pieces, lifting, domains)


def _rpower_partition(cert, status, domains, conclusion):
    _rneed(status == "proved" and conclusion["rel"] != "eq", "power partition proves a non-strict inequality")
    variables = cert.get("variables")
    _rneed(isinstance(variables, list) and len(variables) == 2 and variables[0] != variables[1] and all(isinstance(v, str) and v in domains for v in variables), "invalid power-partition variables")
    x, y = variables
    _rneed(all(_rsigns(v, domains)[0] for v in variables), "power-partition inputs are not nonnegative")
    p, q = _rnum(cert.get("p")), _rnum(cert.get("q"))
    _rneed(p > 1 and q > 1 and 1 / p + 1 / q == 1, "powers are not conjugate")
    coordinates = cert.get("coordinate_exponents")
    _rneed(isinstance(coordinates, list) and len(coordinates) == 2, "missing coordinate power map")
    u, v = [_rnum(value) for value in coordinates]
    _rneed(u > 0 and v > 0, "coordinate powers must be positive")
    n, k = p.numerator, p.denominator
    _rneed(q == _RF(n, n - k), "lift exponents disagree")
    expected = _radd(_radd(_rscale(_rvar(x, u * p), 1 / p), _rscale(_rvar(y, v * q), 1 / q)),
                     _rscale(_rmul(_rvar(x, u), _rvar(y, v)), _RF(-1)))
    left, right = conclusion["left"], conclusion["right"]
    if conclusion["rel"] == "le":
        left, right = right, left
    _rneed(_radd(_rpoly(left, domains), _rscale(_rpoly(right, domains), _RF(-1))) == expected, "partition is not bound to the source target")
    lift = cert.get("lift")
    _rneed(isinstance(lift, dict), "missing power lift")
    powers = lift.get("powers")
    _rneed(isinstance(powers, list) and all(type(power) is int for power in powers) and powers == [k, n - k]
           and type(lift.get("degree")) is int and lift["degree"] == n, "incorrect power lift")
    aux = {"@u": (_RF(0), None), "@v": (_RF(0), None)}
    residual, quotient = lift.get("residual"), lift.get("quotient")
    _rvalidate(residual, aux)
    _rvalidate(quotient, aux)
    rp, qp = _rpoly(residual, aux), _rpoly(quotient, aux)
    expected_lift = _radd(_radd(_rscale(_rvar("@u", _RF(n)), _RF(k)),
                              _rscale(_rvar("@v", _RF(n)), _RF(n - k))),
                          _rscale(_rmul(_rvar("@u", _RF(k)), _rvar("@v", _RF(n - k))), _RF(-n)))
    _rneed(rp == expected_lift, "lift residual is false")
    _rneed(all(c >= 0 and all(e.denominator == 1 and e >= 0 for _, e in monomial) for monomial, c in qp.items()), "lift quotient lacks nonnegative polynomial coefficients")
    difference = _radd(_rvar("@u"), _rscale(_rvar("@v"), _RF(-1)))
    _rneed(rp == _rmul(_rpowpoly(difference, 2), qp), "lift factorization is false")
    geometry = cert.get("geometry")
    _rneed(isinstance(geometry, dict) and geometry.get("kind") == "monotone_curve_partition", "missing curve partition")
    _rneed(geometry.get("partition") == {"below": "y<=x^(p-1)", "above": "y>=x^(p-1)"},
           "curve partition predicates differ from the declared complementary regions")
    _rneed(_rnum(geometry.get("curve_exponent")) == p - 1 and _rnum(geometry.get("inverse_exponent")) == q - 1, "curve and inverse exponents are wrong")
    rectangle = geometry.get("rectangle")
    _rneed(isinstance(rectangle, list) and len(rectangle) == 2, "missing rectangle coordinates")
    _reqpoly(rectangle[0], ["pow", x, str(u)], domains, "first rectangle side is unbound")
    _reqpoly(rectangle[1], ["pow", y, str(v)], domains, "second rectangle side is unbound")
    areas = geometry.get("areas")
    _rneed(isinstance(areas, list) and len(areas) == 2, "missing partition areas")
    _reqpoly(areas[0], ["mul", str(1 / p), ["pow", x, str(u * p)]], domains, "first curve area is wrong")
    _reqpoly(areas[1], ["mul", str(1 / q), ["pow", y, str(v * q)]], domains, "second curve area is wrong")


def _reval(expression, point):
    if _risnum(expression):
        return _rnum(expression)
    if isinstance(expression, str):
        _rneed(expression in point, "point lacks a variable")
        return point[expression]
    if expression[0] == "add":
        return sum((_reval(part, point) for part in expression[1:]), _RF(0))
    if expression[0] == "mul":
        value = _RF(1)
        for part in expression[1:]:
            value *= _reval(part, point)
        return value
    exponent = _RF(1, 2) if expression[0] == "sqrt" else _rnum(expression[2])
    return _rpower(_reval(expression[1], point), exponent)


def _rholds(relation, left, right):
    return {"ge": left >= right, "le": left <= right, "eq": left == right,
            "gt": left > right, "lt": left < right, "ne": left != right}[relation]


def _rlegal_point(cert, domains, hypotheses):
    raw = cert.get("point")
    _rneed(isinstance(raw, dict) and set(raw) == set(domains), "counterexample point has wrong variables")
    point = {name: _rnum(value) for name, value in raw.items()}
    for name, value in point.items():
        low, high = domains[name]
        _rneed((low is None or value >= low) and (high is None or value <= high), "counterexample violates a source domain")
    for hypothesis in hypotheses:
        _rneed(_rholds(hypothesis["rel"], _reval(hypothesis["left"], point), _reval(hypothesis["right"], point)), "counterexample violates a source hypothesis")
    return point


def _rcounterexample(cert, status, domains, hypotheses, conclusion):
    _rneed(status == "counterexample", "point certificate has the wrong outcome")
    point = _rlegal_point(cert, domains, hypotheses)
    left, right = _reval(conclusion["left"], point), _reval(conclusion["right"], point)
    _rneed(_rnum(cert.get("left")) == left and _rnum(cert.get("right")) == right, "evaluated sides are unbound")
    _rneed(not _rholds(conclusion["rel"], left, right), "point does not refute the conclusion")
    geometry = cert.get("geometry")
    _rneed(isinstance(geometry, dict) and geometry.get("kind") == "ordered_segments", "missing counterexample segments")
    for key, expected in (("left", [[_RF(0), _RF(0)], [left, _RF(0)]]),
                          ("right", [[_RF(0), _RF(1)], [right, _RF(1)]])):
        raw_segment = geometry.get(key)
        _rneed(isinstance(raw_segment, list) and len(raw_segment) == 2 and all(isinstance(row, list) and len(row) == 2 for row in raw_segment), "malformed segment")
        _rneed([[_rnum(v) for v in row] for row in raw_segment] == expected, "segment endpoint is unbound")


def _rsquared_value(expression, point):
    radicand = _rrootbase(expression)
    if radicand is not None:
        value = _reval(radicand, point)
        _rneed(value >= 0, "counterexample has a negative square-root radicand")
        return value
    value = _reval(expression, point)
    _rneed(value >= 0, "squared counterexample side is negative before squaring")
    return value * value


def _rsquare_counterexample(cert, status, domains, hypotheses, conclusion):
    _rneed(status == "counterexample", "squared point certificate has the wrong outcome")
    point = _rlegal_point(cert, domains, hypotheses)
    left = _rsquared_value(conclusion["left"], point)
    right = _rsquared_value(conclusion["right"], point)
    _rneed(_rnum(cert.get("left_squared")) == left and _rnum(cert.get("right_squared")) == right,
           "counterexample squared values are unbound")
    _rneed(not _rholds(conclusion["rel"], left, right), "squared values do not refute the conclusion")
    geometry = cert.get("geometry")
    _rneed(isinstance(geometry, dict) and geometry.get("kind") == "ordered_square_roots", "missing ordered square-root geometry")
    _rneed(_rnum(geometry.get("left_squared")) == left and _rnum(geometry.get("right_squared")) == right,
           "drawn square-root values are unbound")


def verify_real(claim, cert, status):
    """Verify a universal construction or an exact legal refuting point."""
    _rneed(isinstance(cert, dict), "missing real certificate")
    kind = cert.get("type")
    _rneed(kind in ("real_sos", "power_partition", "real_counterexample", "real_square_counterexample"), "unknown real certificate type")
    domains, hypotheses, conclusion = _rread(claim, kind not in ("real_counterexample", "real_square_counterexample"))
    if kind == "real_sos":
        _rsos(claim, cert, status, domains, conclusion)
    elif kind == "power_partition":
        _rpower_partition(cert, status, domains, conclusion)
    elif kind == "real_counterexample":
        _rcounterexample(cert, status, domains, hypotheses, conclusion)
    else:
        _rsquare_counterexample(cert, status, domains, hypotheses, conclusion)
