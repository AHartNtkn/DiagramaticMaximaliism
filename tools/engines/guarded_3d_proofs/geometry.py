"""Typed native geometry, exact rational expressions, and semialgebraic syntax.

This module is the public mathematical signature used by both executables.
It has no theorem names, search strategy, callbacks, or target-driven constructors.
"""
from dataclasses import dataclass
from fractions import Fraction
from math import isqrt
import re

try:
    from .exact import ra_sgn, ra_p_gcd, ra_p_exact
except ImportError:
    from exact import ra_sgn, ra_p_gcd, ra_p_exact


RELATIONS = ('=', '!=', '<', '<=', '>', '>=')
REVERSE = {'=': '=', '!=': '!=', '<': '>', '<=': '>=', '>': '<', '>=': '<='}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def keys(value, required, optional=()):
    require(isinstance(value, dict), 'a record is required')
    require(set(required) <= set(value) <= set(required) | set(optional),
            'missing or undeclared record fields: ' + repr(sorted(value)))


def exact_data(value):
    if type(value) is float:
        raise ValueError('floating-point input is forbidden; use a rational string')
    if isinstance(value, dict):
        for key, item in value.items():
            require(isinstance(key, str), 'record keys must be strings')
            exact_data(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            exact_data(item)


def rational(value):
    require(type(value) is int or isinstance(value, (str, Fraction)), 'exact rational required')
    if isinstance(value, str):
        require(re.fullmatch(r'-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?', value) is not None,
                'rational strings must be integers or integer fractions')
    return Fraction(value)


def identifier(value):
    require(isinstance(value, str) and re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*', value),
            'names must be ASCII identifiers')
    return value


def clean(p):
    return {m: q for m, q in p.items() if q}


def pc(q):
    q = rational(q)
    return {(): q} if q else {}


def pv(name):
    return {((name, 1),): Fraction(1)}


def pa(p, q):
    result = dict(p)
    for m, c in q.items():
        result[m] = result.get(m, Fraction(0)) + c
    return clean(result)


def ps(p, q):
    return clean({m: c * q for m, c in p.items()})


def mm(a, b):
    result = dict(a)
    for v, e in b:
        result[v] = result.get(v, 0) + e
    return tuple(sorted((v, e) for v, e in result.items() if e))


def pm(p, q):
    result = {}
    for m, c in p.items():
        for n, d in q.items():
            key = mm(m, n)
            result[key] = result.get(key, Fraction(0)) + c * d
    return clean(result)


def variables(p):
    return {v for m in p for v, e in m if e}


def leading(p, order):
    return max(p, key=lambda m: tuple(dict(m).get(v, 0) for v in order))


def pdiv(p, q):
    """Exact multivariate polynomial division; None means nonzero remainder."""
    if not q:
        raise ZeroDivisionError('zero polynomial divisor')
    order = sorted(variables(p) | variables(q))
    lm = leading(q, order)
    le = dict(lm)
    out, rest = {}, dict(p)
    while rest:
        top = leading(rest, order)
        te = dict(top)
        diff = {v: te.get(v, 0) - le.get(v, 0) for v in order}
        if any(e < 0 for e in diff.values()):
            return None
        mon = tuple((v, e) for v, e in diff.items() if e)
        coeff = rest[top] / q[lm]
        out[mon] = out.get(mon, Fraction(0)) + coeff
        rest = pa(rest, ps(pm({mon: coeff}, q), -1))
    return clean(out)


def pvalue(p, values):
    out = Fraction(0)
    for m, c in p.items():
        term = c
        for v, e in m:
            term *= values[v] ** e
        out += term
    return out


def pkey(p):
    return tuple(sorted(p.items()))


def pjson(p):
    return [[str(c), [[v, e] for v, e in m]] for m, c in sorted(p.items())]


class RF:
    __slots__ = ('p', 'q')

    def __init__(self, p=0, q=None):
        if isinstance(p, RF) and q is None:
            self.p, self.q = p.p, p.q
            return
        p = clean(p) if isinstance(p, dict) else pc(p)
        q = pc(1) if q is None else clean(q) if isinstance(q, dict) else pc(q)
        if not q:
            raise ZeroDivisionError('zero rational-function denominator')
        if not p:
            self.p, self.q = {}, pc(1)
            return
        if len(q) == 1 and () in q:
            self.p, self.q = ps(p, 1 / q[()]), pc(1)
            return
        # Cancel common monomial factors and exact polynomial quotients.
        all_monomials = list(p) + list(q)
        common = {}
        for v in variables(p) | variables(q):
            e = min(dict(m).get(v, 0) for m in all_monomials)
            if e:
                common[v] = e
        if common:
            def cancel(poly):
                return {tuple((v, e - common.get(v, 0)) for v, e in m
                              if e - common.get(v, 0)): c for m, c in poly.items()}
            p, q = cancel(p), cancel(q)
        quotient = pdiv(p, q)
        if quotient is not None:
            self.p, self.q = quotient, pc(1)
            return
        indeterminates = variables(p) | variables(q)
        if len(indeterminates) == 1:
            name = next(iter(indeterminates))
            def dense(poly):
                degree = max((dict(m).get(name, 0) for m in poly), default=0)
                result = [Fraction(0)] * (degree + 1)
                for m, c in poly.items():
                    result[dict(m).get(name, 0)] = c
                return result
            def sparse(coefficients):
                return {(() if i == 0 else ((name, i),)): c for i, c in enumerate(coefficients) if c}
            pd, qd = dense(p), dense(q)
            divisor = ra_p_gcd(pd, qd)
            if len(divisor) > 1:
                p, q = sparse(ra_p_exact(pd, divisor)), sparse(ra_p_exact(qd, divisor))
        order = sorted(variables(q))
        coeff = q[leading(q, order)]
        self.p, self.q = ps(p, 1 / coeff), ps(q, 1 / coeff)

    @staticmethod
    def variable(name):
        return RF(pv(name))

    def __add__(self, other):
        other = RF(other)
        if self.q == other.q:
            return RF(pa(self.p, other.p), self.q)
        return RF(pa(pm(self.p, other.q), pm(other.p, self.q)), pm(self.q, other.q))

    __radd__ = __add__

    def __neg__(self):
        return RF(ps(self.p, -1), self.q)

    def __sub__(self, other):
        return self + -RF(other)

    def __rsub__(self, other):
        return RF(other) + -self

    def __mul__(self, other):
        other = RF(other)
        return RF(pm(self.p, other.p), pm(self.q, other.q))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = RF(other)
        return RF(pm(self.p, other.q), pm(self.q, other.p))

    def __pow__(self, exponent):
        require(type(exponent) is int and exponent >= 0, 'nonnegative integer exponent required')
        result, base = RF(1), self
        while exponent:
            if exponent % 2:
                result = result * base
            exponent //= 2
            if exponent:
                base = base * base
        return result

    def evaluate(self, values):
        return pvalue(self.p, values) / pvalue(self.q, values)

    def key(self):
        return pkey(self.p), pkey(self.q)

    def dump(self):
        return {'numerator': pjson(self.p), 'denominator': pjson(self.q)}


def comparison(sign, op):
    return {'=': sign == 0, '!=': sign != 0, '<': sign < 0,
            '<=': sign <= 0, '>': sign > 0, '>=': sign >= 0}[op]


def atom(value, op):
    require(op in RELATIONS, 'unknown relation')
    value = RF(value)
    p = value.p if op in ('=', '!=') else pm(value.p, value.q)
    if not variables(p):
        q = p.get((), Fraction(0))
        return comparison((q > 0) - (q < 0), op)
    coeff = p[leading(p, sorted(variables(p)))]
    if coeff < 0:
        op = REVERSE[op]
    return ('atom', op, pkey(ps(p, 1 / coeff)))


def AND(*formulas):
    terms = set()
    for f in formulas:
        if f is False:
            return False
        if f is not True:
            terms.update(f[1] if f[0] == 'and' else (f,))
    if any(NOT(f) in terms for f in terms):
        return False
    seq = tuple(sorted(terms, key=repr))
    return True if not seq else seq[0] if len(seq) == 1 else ('and', seq)


def OR(*formulas):
    terms = set()
    for f in formulas:
        if f is True:
            return True
        if f is not False:
            terms.update(f[1] if f[0] == 'or' else (f,))
    if any(NOT(f) in terms for f in terms):
        return True
    seq = tuple(sorted(terms, key=repr))
    return False if not seq else seq[0] if len(seq) == 1 else ('or', seq)


def NOT(f):
    if type(f) is bool:
        return not f
    if f[0] == 'not':
        return f[1]
    if f[0] == 'atom':
        return ('atom', {'=': '!=', '!=': '=', '<': '>=', '<=': '>', '>': '<=', '>=': '<'}[f[1]], f[2])
    return ('not', f)


def implies(a, b):
    return OR(NOT(a), b)


def formula_variables(f):
    if type(f) is bool:
        return set()
    if f[0] == 'atom':
        return variables(dict(f[2]))
    if f[0] == 'not':
        return formula_variables(f[1])
    return set().union(*(formula_variables(x) for x in f[1]))


def formula_value(f, values):
    if type(f) is bool:
        return f
    if f[0] == 'atom':
        q = pvalue(dict(f[2]), values)
        return comparison(ra_sgn(q), f[1])
    if f[0] == 'not':
        return not formula_value(f[1], values)
    vals = [formula_value(a, values) for a in f[1]]
    return all(vals) if f[0] == 'and' else any(vals)


def formula_dump(f):
    if type(f) is bool:
        return f
    if f[0] == 'atom':
        return {'op': f[1], 'polynomial': pjson(dict(f[2]))}
    if f[0] == 'not':
        return {'op': 'not', 'args': [formula_dump(f[1])]}
    return {'op': f[0], 'args': [formula_dump(a) for a in f[1]]}


def compile_formula(f, order=None):
    if order is None:
        order = sorted(formula_variables(f))
    require(isinstance(order, list) and all(isinstance(name, str) for name in order),
            'variable order must be a list of string names')
    require(len(set(order)) == len(order), 'variable order names must be distinct')
    require(formula_variables(f) <= set(order), 'variable order omits a variable')
    polynomials, indices = [], {}

    def visit(node):
        if type(node) is bool:
            return {'op': 'true' if node else 'false'}
        if node[0] == 'atom':
            key = node[2]
            if key not in indices:
                indices[key] = len(polynomials)
                polynomials.append([[str(c), *(dict(m).get(v, 0) for v in order)] for m, c in key])
            return {'op': node[1], 'poly': indices[key]}
        args = [node[1]] if node[0] == 'not' else node[1]
        return {'op': node[0], 'args': [visit(a) for a in args]}
    formula = visit(f)
    return list(order), polynomials, formula


@dataclass(frozen=True)
class Geometric:
    sort: str
    data: tuple

    def key(self):
        return self.sort, tuple(v.key() for v in self.data)


SORT_COORDS = {'Point': 2, 'Line': 3, 'Circle': 3, 'Conic': 6,
               'Point3': 3, 'Line3': 6, 'Plane': 4}


def dot3(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross3(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def displacement(start, end):
    return tuple(b - a for a, b in zip(start, end))


SIGNATURES = {
    'midpoint': (('Point', 'Point'), 'Point'),
    'affine': (('Point', 'Point'), 'Point'),
    'join': (('Point', 'Point'), 'Line'),
    'meet': (('Line', 'Line'), 'Point'),
    'parallel': (('Point', 'Line'), 'Line'),
    'perpendicular': (('Point', 'Line'), 'Line'),
    'project': (('Point', 'Line'), 'Point'),
    'reflect': (('Point', 'Line'), 'Point'),
    'circle': (('Point', 'Point'), 'Circle'),
    'line_circle': (('Line', 'Circle'), 'Point'),
    'circle_circle': (('Circle', 'Circle'), 'Point'),
    'line_conic': (('Line', 'Conic'), 'Point'),
    'line_conic_linear': (('Line', 'Conic'), 'Point'),
    'line_circle_linear': (('Line', 'Circle'), 'Point'),
    'polar': (('Point', 'Conic'), 'Line'),
    'lift': (('Point',), 'Point3'),
    'paraboloid': (('Point',), 'Point3'),
    'power_plane': (('Circle',), 'Plane'),
    'project_base': (('Point3',), 'Point'),
    'project_xz': (('Point3',), 'Point'),
    'project_line_base': (('Line3',), 'Line'),
    'restrict_plane': (('Plane',), 'Line'),
    'join3': (('Point3', 'Point3'), 'Line3'),
    'midpoint3': (('Point3', 'Point3'), 'Point3'),
    'join_plane': (('Point3', 'Point3', 'Point3'), 'Plane'),
    'meet_plane_plane': (('Plane', 'Plane'), 'Line3'),
    'meet_line_plane': (('Line3', 'Plane'), 'Point3'),
    'meet_line_line3': (('Line3', 'Line3'), 'Point3'),
    'perpendicular3': (('Point3', 'Plane'), 'Line3'),
    'project3': (('Point3', 'Plane'), 'Point3'),
}


class Context:
    def __init__(self, spec):
        exact_data(spec)
        self.parameters = list(spec.get('parameters', []))
        require(len(set(self.parameters)) == len(self.parameters), 'duplicate parameters')
        for name in self.parameters:
            identifier(name)
        self.roots, self.obligations = [], []
        self.premises, self.bindings = {}, {}
        self.current_node = 'premises'
        self.metric = tuple(self.scalar(v) for v in spec.get('metric', [1, 0, 1]))
        require(len(self.metric) == 3, 'metric is [g00,g01,g11]')
        seeds = dict(spec.get('premises', {}))
        for name, raw in spec.get('ambient_constants', {}).items():
            require(name not in seeds, 'ambient seed name collides with premise')
            seeds[name] = raw
        for name, raw in seeds.items():
            identifier(name)
            require(name not in self.parameters, 'geometric and parameter names must differ')
            self.premises[name] = self.read_geometric(raw)
        self.premise_obligations = len(self.obligations)

    def read_geometric(self, raw):
        require(isinstance(raw, dict) and 'sort' in raw, 'typed premise required')
        sort = raw['sort']
        if sort in ('Point', 'Point3'):
            keys(raw, ('sort', 'coordinates'))
            data = self.coordinate_tuple(raw['coordinates'], SORT_COORDS[sort])
        elif sort == 'Line3':
            keys(raw, ('sort', 'point', 'direction'))
            base = self.coordinate_tuple(raw['point'], 3)
            direction = self.coordinate_tuple(raw['direction'], 3)
            self.need(atom(dot3(direction, direction), '!='), 'premise-line3-nonzero')
            data = base + direction
        elif sort == 'Plane':
            keys(raw, ('sort', 'coefficients'))
            data = self.coordinate_tuple(raw['coefficients'], 4)
            self.need(atom(dot3(data[:3], data[:3]), '!='), 'premise-plane-nonzero')
        elif sort == 'Line':
            keys(raw, ('sort', 'coefficients'))
            data = tuple(self.scalar(x) for x in raw['coefficients'])
            require(len(data) == 3, 'a Line needs three coefficients')
            self.need(atom(data[0] ** 2 + data[1] ** 2, '!='), 'premise-line-nonzero')
        elif sort == 'Circle':
            keys(raw, ('sort', 'center', 'radius_squared'))
            center = tuple(self.scalar(x) for x in raw['center'])
            require(len(center) == 2, 'a circle center needs two coordinates')
            data = center + (self.scalar(raw['radius_squared']),)
        elif sort == 'Conic':
            keys(raw, ('sort', 'coefficients'))
            data = tuple(self.scalar(x) for x in raw['coefficients'])
            require(len(data) == 6, 'Conic coefficients are [xx,xy,yy,x,y,constant]')
            self.need(OR(*(atom(x, '!=') for x in data)), 'premise-conic-nonzero')
        else:
            raise ValueError('unknown geometric sort: ' + repr(sort))
        return Geometric(sort, data)

    def coordinate_tuple(self, raw, count):
        require(isinstance(raw, (list, tuple)) and len(raw) == count,
                'expected exactly ' + str(count) + ' coordinate entries')
        return tuple(self.scalar(v) for v in raw)

    def ref(self, name, sort=None):
        require(isinstance(name, str), 'geometric reference must be a declared name')
        value = self.bindings.get(name, self.premises.get(name))
        require(value is not None, 'unknown geometric reference: ' + name)
        require(sort is None or value.sort == sort, 'geometric reference has wrong sort')
        return value

    def need(self, f, reason):
        if f is not True:
            item = {'formula': f, 'roots_before': len(self.roots),
                    'reason': reason, 'node': self.current_node}
            self.obligations.append(item)

    def divide(self, a, b, reason):
        b = RF(b)
        self.need(atom(b, '!='), reason)
        # An impossible constructor still has a symbolic result; its failed
        # obligation prevents that result from being a certified construction.
        return RF(0) if not b.p else RF(a) / b

    def sqrt(self, radicand):
        radicand = RF(radicand)
        self.need(atom(radicand, '>='), 'quadratic-discriminant-nonnegative')
        if not variables(radicand.p) and not variables(radicand.q):
            q = radicand.evaluate({})
            if q >= 0:
                a, b = isqrt(q.numerator), isqrt(q.denominator)
                if a * a == q.numerator and b * b == q.denominator:
                    return RF(Fraction(a, b))
        name = '@root' + str(len(self.roots))
        root = RF.variable(name)
        self.roots.append({'name': name, 'radicand': radicand,
                           'formula': AND(atom(root ** 2 - radicand, '='), atom(root, '>=')),
                           'node': self.current_node})
        return root

    def graph(self, count=None):
        return AND(*(r['formula'] for r in self.roots[:count]))

    def scalar(self, raw):
        if type(raw) is int or isinstance(raw, (str, Fraction)):
            return RF(rational(raw))
        if isinstance(raw, dict):
            keys(raw, ('param',))
            require(raw['param'] in self.parameters, 'undeclared scalar parameter')
            return RF.variable(raw['param'])
        require(isinstance(raw, list) and raw and isinstance(raw[0], str), 'scalar expression required')
        op, args = raw[0], raw[1:]
        if op in ('+', '*'):
            require(len(args) >= 1, 'arithmetic operation needs arguments')
            out = RF(0 if op == '+' else 1)
            for a in args:
                out = out + self.scalar(a) if op == '+' else out * self.scalar(a)
            return out
        if op in ('-', '/'):
            require(len(args) == 2, 'binary arithmetic arity')
            a, b = map(self.scalar, args)
            return a - b if op == '-' else self.divide(a, b, 'expression-denominator')
        if op in ('neg', 'square'):
            require(len(args) == 1, 'unary arithmetic arity')
            a = self.scalar(args[0])
            return -a if op == 'neg' else a ** 2
        if op == 'pow':
            require(len(args) == 2, 'power arity')
            return self.scalar(args[0]) ** args[1]
        if op in ('coord', 'coord3', 'entry'):
            require(len(args) == 2, 'coordinate accessor needs reference and index')
            value = self.ref(args[0], {'coord': 'Point', 'coord3': 'Point3'}.get(op))
            require(type(args[1]) is int and 0 <= args[1] < SORT_COORDS[value.sort],
                    'coordinate index out of bounds')
            return value.data[args[1]]
        if op == 'quadrance3':
            require(len(args) == 2, 'quadrance3 uses two spatial points')
            a, b = (self.ref(x, 'Point3').data for x in args)
            d = displacement(a, b)
            return dot3(d, d)
        if op == 'plane_value':
            require(len(args) == 2, 'plane_value uses plane, spatial point')
            plane = self.ref(args[0], 'Plane').data
            point = self.ref(args[1], 'Point3').data
            return dot3(plane[:3], point) + plane[3]
        if op == 'line3_residual':
            require(len(args) == 3 and type(args[2]) is int and 0 <= args[2] < 3,
                    'line3_residual uses spatial line, spatial point and index 0 to 2')
            line = self.ref(args[0], 'Line3').data
            point = self.ref(args[1], 'Point3').data
            return cross3(displacement(line[:3], point), line[3:])[args[2]]
        if op == 'quadrance':
            require(len(args) == 2, 'quadrance arity')
            return self.quadrance(self.ref(args[0], 'Point'), self.ref(args[1], 'Point'))
        if op == 'orient':
            require(len(args) == 3, 'orientation arity')
            a, b, c = (self.ref(x, 'Point').data for x in args)
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if op == 'dot':
            require(len(args) == 4, 'dot uses four endpoints')
            a, b, c, d = (self.ref(x, 'Point').data for x in args)
            return self.dot(tuple(y - x for x, y in zip(a, b)), tuple(y - x for x, y in zip(c, d)))
        if op == 'line_value':
            require(len(args) == 2, 'line_value uses line, point')
            return self.line_value(self.ref(args[0], 'Line'), self.ref(args[1], 'Point'))
        if op == 'conic_value':
            require(len(args) == 2, 'conic_value uses conic, point')
            return self.conic_value(self.ref(args[0], 'Conic'), self.ref(args[1], 'Point'))
        if op == 'circle_value':
            require(len(args) == 2, 'circle_value uses circle, point')
            c, p = self.ref(args[0], 'Circle'), self.ref(args[1], 'Point')
            return self.quadrance(Geometric('Point', c.data[:2]), p) - c.data[2]
        raise ValueError('undeclared scalar/native observation operation: ' + op)

    def predicate(self, raw):
        before = len(self.obligations)

        def visit(f):
            if type(f) is bool:
                return f
            require(isinstance(f, dict) and 'op' in f, 'predicate record required')
            op = f['op']
            if op in RELATIONS:
                keys(f, ('op', 'lhs', 'rhs'))
                return atom(self.scalar(f['lhs']) - self.scalar(f['rhs']), op)
            keys(f, ('op', 'args'))
            require(isinstance(f['args'], list), 'predicate args list required')
            args = [visit(a) for a in f['args']]
            if op == 'and':
                return AND(*args)
            if op == 'or':
                return OR(*args)
            if op == 'not' and len(args) == 1:
                return NOT(args[0])
            if op == 'implies' and len(args) == 2:
                return implies(*args)
            if op == 'iff' and len(args) == 2:
                return AND(implies(*args), implies(args[1], args[0]))
            raise ValueError('unknown predicate operation or arity')
        out = visit(raw)
        guards = self.obligations[before:]
        del self.obligations[before:]
        return AND(*(g['formula'] for g in guards), out)

    def dot(self, a, b):
        g, h, j = self.metric
        return g * a[0] * b[0] + h * (a[0] * b[1] + a[1] * b[0]) + j * a[1] * b[1]

    def quadrance(self, a, b):
        d = tuple(x - y for x, y in zip(a.data, b.data))
        return self.dot(d, d)

    def line_value(self, line, point):
        a, b, c = line.data
        x, y = point.data
        return a * x + b * y + c

    def conic_value(self, conic, point):
        a, b, c, d, e, f = conic.data
        x, y = point.data
        return a * x * x + b * x * y + c * y * y + d * x + e * y + f

    def circle_conic(self, circle):
        x, y, r = circle.data
        g, h, j = self.metric
        return Geometric('Conic', (g, 2 * h, j, -2 * (g * x + h * y),
                                   -2 * (h * x + j * y), self.dot((x, y), (x, y)) - r))

    def line_conic(self, line, conic, branch, linear=False):
        a, b, c = line.data
        den = a * a + b * b
        base = (self.divide(-c * a, den, 'line-nonzero'), self.divide(-c * b, den, 'line-nonzero'))
        v = (-b, a)
        xx, xy, yy, x, y, z = conic.data
        aa = xx * v[0] ** 2 + xy * v[0] * v[1] + yy * v[1] ** 2
        bb = 2 * xx * base[0] * v[0] + xy * (base[0] * v[1] + base[1] * v[0]) + 2 * yy * base[1] * v[1] + x * v[0] + y * v[1]
        cc = self.conic_value(conic, Geometric('Point', base))
        if linear:
            self.need(atom(aa, '='), 'quadratic-coefficient-zero')
            parameter = self.divide(-cc, bb, 'linear-coefficient-nonzero')
        else:
            require(branch in ('+', '-'), 'quadratic branch must be + or -')
            self.need(atom(aa, '!='), 'quadratic-coefficient-nonzero')
            root = self.sqrt(bb * bb - 4 * aa * cc)
            parameter = self.divide(-bb + (root if branch == '+' else -root), 2 * aa, 'quadratic-denominator')
        return Geometric('Point', tuple(s + parameter * d for s, d in zip(base, v)))

    def construct(self, op, args, option=None):
        if op == 'barycenter':
            require(isinstance(option, (tuple, list)) and len(option) == len(args) and len(args) >= 2,
                    'barycenter needs its declared coefficient tuple')
            coeffs = [rational(x) for x in option]
            require(sum(coeffs) == 1 and all(a.sort == 'Point' for a in args), 'affine weights must sum to one')
            return Geometric('Point', tuple(sum((q * a.data[i] for q, a in zip(coeffs, args)), RF(0)) for i in (0, 1)))
        require(op in SIGNATURES, 'unknown constructor: ' + op)
        sorts, result = SIGNATURES[op]
        require(tuple(a.sort for a in args) == sorts, 'constructor type mismatch for ' + op)
        if op in ('lift', 'paraboloid'):
            p = args[0].data
            height = RF(0) if op == 'lift' else self.dot(p, p)
            return Geometric('Point3', p + (height,))
        if op == 'power_plane':
            # z = 2 c^T G x - c^T G c + r^2. Substituting z=x^T G x
            # in the plane's defining form gives (x-c)^T G (x-c) - r^2.
            cx, cy, radius_squared = args[0].data
            g, h, j = self.metric
            c = (cx, cy)
            return Geometric('Plane', (-2 * (g * cx + h * cy), -2 * (h * cx + j * cy),
                                       RF(1), self.dot(c, c) - radius_squared))
        if op in ('project_base', 'project_xz'):
            x, y, z = args[0].data
            return Geometric('Point', (x, y if op == 'project_base' else z))
        if op == 'project_line_base':
            x, y, _, u, v, _ = args[0].data
            self.need(atom(u * u + v * v, '!='), 'projected-line-nonzero')
            return Geometric('Line', (-v, u, v * x - u * y))
        if op == 'restrict_plane':
            a, b, _, d = args[0].data
            self.need(atom(a * a + b * b, '!='), 'plane-base-trace-is-line')
            return Geometric('Line', (a, b, d))
        if op == 'join3':
            a, b = (p.data for p in args)
            direction = displacement(a, b)
            self.need(atom(dot3(direction, direction), '!='), 'join3-distinct-points')
            return Geometric('Line3', a + direction)
        if op == 'midpoint3':
            a, b = (p.data for p in args)
            return Geometric('Point3', tuple((x + y) * Fraction(1, 2) for x, y in zip(a, b)))
        if op == 'join_plane':
            a, b, c = (p.data for p in args)
            n = cross3(displacement(a, b), displacement(a, c))
            self.need(atom(dot3(n, n), '!='), 'plane-points-noncollinear')
            return Geometric('Plane', n + (-dot3(n, a),))
        if op == 'meet_plane_plane':
            first, second = (plane.data for plane in args)
            n, m = first[:3], second[:3]
            direction = cross3(n, m)
            reciprocal = self.divide(1, dot3(direction, direction), 'planes-nonparallel')
            vector = tuple(second[3] * a - first[3] * b for a, b in zip(n, m))
            base = tuple(reciprocal * x for x in cross3(vector, direction))
            return Geometric('Line3', base + direction)
        if op == 'meet_line_plane':
            line, plane = (v.data for v in args)
            base, direction, normal = line[:3], line[3:], plane[:3]
            parameter = self.divide(-(dot3(normal, base) + plane[3]), dot3(normal, direction),
                                    'line-transverse-to-plane')
            return Geometric('Point3', tuple(a + parameter * d for a, d in zip(base, direction)))
        if op == 'meet_line_line3':
            first, second = (line.data for line in args)
            origin, u, v = first[:3], first[3:], second[3:]
            offset = displacement(origin, second[:3])
            normal = cross3(u, v)
            self.need(atom(dot3(offset, normal), '='), 'lines-coplanar')
            parameter = self.divide(dot3(cross3(offset, v), normal), dot3(normal, normal),
                                    'spatial-lines-nonparallel')
            return Geometric('Point3', tuple(a + parameter * d for a, d in zip(origin, u)))
        if op in ('perpendicular3', 'project3'):
            p, plane = (v.data for v in args)
            normal = plane[:3]  # Ambient 3D metric is the identity in this chart.
            if op == 'perpendicular3':
                self.need(atom(dot3(normal, normal), '!='), 'plane-normal-nonzero')
                return Geometric('Line3', p + normal)
            ratio = self.divide(dot3(normal, p) + plane[3], dot3(normal, normal), 'plane-normal-nonzero')
            return Geometric('Point3', tuple(x - ratio * n for x, n in zip(p, normal)))
        if op in ('midpoint', 'affine'):
            t = Fraction(1, 2) if op == 'midpoint' else rational(option)
            return Geometric('Point', tuple(t * x + (1 - t) * y for x, y in zip(args[0].data, args[1].data)))
        if op == 'join':
            (x, y), (u, v) = (p.data for p in args)
            a, b = y - v, u - x
            self.need(atom(a * a + b * b, '!='), 'join-distinct-points')
            return Geometric('Line', (a, b, x * v - y * u))
        if op == 'meet':
            (a, b, c), (d, e, f) = (line.data for line in args)
            den = a * e - b * d
            return Geometric('Point', (self.divide(b * f - c * e, den, 'meet-nonparallel'),
                                       self.divide(c * d - a * f, den, 'meet-nonparallel')))
        if op in ('parallel', 'perpendicular'):
            p, line = args
            a, b, unused = line.data
            if op == 'perpendicular':
                g, h, j = self.metric
                a, b = -g * b + h * a, -h * b + j * a
            self.need(atom(a * a + b * b, '!='), op + '-line-nonzero')
            return Geometric('Line', (a, b, -(a * p.data[0] + b * p.data[1])))
        if op in ('project', 'reflect'):
            p, line = args
            a, b, c = line.data
            g, h, j = self.metric
            normal = (j * a - h * b, g * b - h * a)
            denominator = a * normal[0] + b * normal[1]
            ratio = self.divide(self.line_value(line, p), denominator, 'projection-nonisotropic-line')
            foot = tuple(x - ratio * y for x, y in zip(p.data, normal))
            return Geometric('Point', foot if op == 'project' else tuple(2 * x - y for x, y in zip(foot, p.data)))
        if op == 'circle':
            center, through = args
            return Geometric('Circle', center.data + (self.quadrance(center, through),))
        if op in ('line_circle', 'line_conic', 'line_circle_linear', 'line_conic_linear'):
            line, curve = args
            conic = self.circle_conic(curve) if curve.sort == 'Circle' else curve
            return self.line_conic(line, conic, option, op.endswith('_linear'))
        if op == 'circle_circle':
            one, two = args
            c, d = self.circle_conic(one), self.circle_conic(two)
            line = Geometric('Line', tuple(x - y for x, y in zip(c.data[3:], d.data[3:])))
            self.need(atom(line.data[0] ** 2 + line.data[1] ** 2, '!='), 'circle-radical-axis-nonzero')
            return self.line_conic(line, c, option)
        if op == 'polar':
            p, conic = args
            x, y = p.data
            a, b, c, d, e, f = conic.data
            line = (2 * a * x + b * y + d, b * x + 2 * c * y + e, d * x + e * y + 2 * f)
            self.need(atom(line[0] ** 2 + line[1] ** 2, '!='), 'polar-finite-line')
            return Geometric('Line', line)
        raise ValueError('constructor definition is missing')

