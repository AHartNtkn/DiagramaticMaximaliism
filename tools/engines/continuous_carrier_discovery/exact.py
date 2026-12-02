"""Exact arithmetic used by discovery, never imported by checker.py.

Sparse multivariate polynomials, rational formulas, rational linear algebra,
and dense univariate Euclidean/resultant arithmetic. No evaluation of source
strings and no floating-point arithmetic.
"""
from fractions import Fraction as Q
from itertools import combinations
import re


def rational(value):
    if isinstance(value, Q):
        return value
    if type(value) is int:
        return Q(value)
    if isinstance(value, str) and re.fullmatch(r"[+-]?\d+(?:/[+-]?\d+)?", value):
        try:
            return Q(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise ValueError("invalid exact rational") from exc
    raise ValueError("coefficients must be integers or exact rational strings")


def no_floats(value):
    if isinstance(value, float):
        raise ValueError("floating-point data is forbidden")
    if isinstance(value, dict):
        for item in value.values():
            no_floats(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            no_floats(item)


def serial(value):
    if isinstance(value, Q):
        return str(value)
    if isinstance(value, (Poly, Rat)):
        return value.to_json()
    if isinstance(value, dict):
        return {key: serial(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [serial(item) for item in value]
    return value


class Poly:
    __slots__ = ("n", "terms")

    def __init__(self, n, terms=None):
        if type(n) is not int or n < 0:
            raise ValueError("invalid polynomial arity")
        self.n = n
        self.terms = {}
        for exponent, coefficient in (terms or {}).items():
            exponent = tuple(exponent)
            if len(exponent) != n or any(type(e) is not int or e < 0 for e in exponent):
                raise ValueError("invalid exponent vector")
            c = rational(coefficient)
            if c:
                self.terms[exponent] = c

    @classmethod
    def from_json(cls, data, n):
        if not isinstance(data, list):
            raise ValueError("a polynomial must be a list of terms")
        result = {}
        for term in data:
            if not isinstance(term, list) or len(term) != 2 or not isinstance(term[1], list):
                raise ValueError("invalid polynomial term")
            coefficient, exponent = term
            if len(exponent) != n or any(type(e) is not int or e < 0 for e in exponent):
                raise ValueError("invalid exponent vector")
            key = tuple(exponent)
            result[key] = result.get(key, Q(0)) + rational(coefficient)
        return cls(n, result)

    @classmethod
    def zero(cls, n):
        return cls(n)

    @classmethod
    def constant(cls, n, value):
        return cls(n, {(0,) * n: rational(value)})

    @classmethod
    def variable(cls, n, index):
        exponent = [0] * n
        exponent[index] = 1
        return cls(n, {tuple(exponent): Q(1)})

    def to_json(self):
        return [[str(c), list(e)] for e, c in sorted(self.terms.items(), reverse=True)]

    def __repr__(self):
        return "Poly(%r,%r)" % (self.n, self.terms)

    def __bool__(self):
        return bool(self.terms)

    def __eq__(self, other):
        try:
            other = self._coerce(other)
        except (ValueError, TypeError):
            return False
        return self.n == other.n and self.terms == other.terms

    def _coerce(self, other):
        if isinstance(other, Poly):
            if other.n != self.n:
                raise ValueError("polynomial rings differ")
            return other
        return Poly.constant(self.n, other)

    def __add__(self, other):
        other = self._coerce(other)
        terms = dict(self.terms)
        for e, c in other.terms.items():
            terms[e] = terms.get(e, Q(0)) + c
        return Poly(self.n, terms)

    __radd__ = __add__

    def __neg__(self):
        return Poly(self.n, {e: -c for e, c in self.terms.items()})

    def __sub__(self, other):
        return self + -self._coerce(other)

    def __rsub__(self, other):
        return self._coerce(other) - self

    def __mul__(self, other):
        other = self._coerce(other)
        terms = {}
        for e, c in self.terms.items():
            for f, d in other.terms.items():
                power = tuple(a+b for a, b in zip(e, f))
                terms[power] = terms.get(power, Q(0)) + c*d
        return Poly(self.n, terms)

    __rmul__ = __mul__

    def __truediv__(self, scalar):
        scalar = rational(scalar)
        if not scalar:
            raise ZeroDivisionError("polynomial scalar division")
        return self * (Q(1)/scalar)

    def __pow__(self, exponent):
        if type(exponent) is not int or exponent < 0:
            raise ValueError("polynomial powers must be nonnegative integers")
        out, base = Poly.constant(self.n, 1), self
        while exponent:
            if exponent & 1:
                out = out * base
            exponent //= 2
            if exponent:
                base = base * base
        return out

    @property
    def degree(self):
        return max((sum(e) for e in self.terms), default=-1)

    @property
    def constant_term(self):
        return self.terms.get((0,)*self.n, Q(0))

    def linear_coefficients(self):
        result = []
        for j in range(self.n):
            e = tuple(int(i == j) for i in range(self.n))
            result.append(self.terms.get(e, Q(0)))
        return result

    def coefficient(self, exponent):
        return self.terms.get(tuple(exponent), Q(0))

    def derivative(self, index):
        terms = {}
        for e, c in self.terms.items():
            if e[index]:
                f = list(e)
                f[index] -= 1
                terms[tuple(f)] = c*e[index]
        return Poly(self.n, terms)

    def evaluate(self, values):
        if len(values) != self.n:
            raise ValueError("evaluation arity mismatch")
        values = [rational(v) for v in values]
        return sum((c * product(v**a for v, a in zip(values, e))
                    for e, c in self.terms.items()), Q(0))

    def substitute(self, values, target_n=None):
        if len(values) != self.n:
            raise ValueError("substitution arity mismatch")
        m = values[0].n if values else (0 if target_n is None else target_n)
        if any(p.n != m for p in values):
            raise ValueError("substitution rings differ")
        out = Poly.zero(m)
        powers = [{} for _ in values]
        for e, c in self.terms.items():
            term = Poly.constant(m, c)
            for j, a in enumerate(e):
                if a not in powers[j]:
                    powers[j][a] = values[j]**a
                term *= powers[j][a]
            out += term
        return out

    def substitute_rational(self, values, target_n=None):
        if len(values) != self.n:
            raise ValueError("rational substitution arity mismatch")
        m = values[0].num.n if values else (0 if target_n is None else target_n)
        highest = [max((e[j] for e in self.terms), default=0) for j in range(self.n)]
        denominator = Poly.constant(m, 1)
        for r, a in zip(values, highest):
            denominator *= r.den**a
        numerator = Poly.zero(m)
        for e, c in self.terms.items():
            term = Poly.constant(m, c)
            for r, a, b in zip(values, e, highest):
                term *= r.num**a * r.den**(b-a)
            numerator += term
        return Rat(numerator, denominator)

    def divide(self, divisors):
        divisors = [self._coerce(d) for d in divisors]
        if any(not d for d in divisors):
            raise ValueError("zero divisor in polynomial division")
        quotients = [Poly.zero(self.n) for _ in divisors]
        remainder, current = Poly.zero(self.n), self
        leading = [(max(d.terms), d.terms[max(d.terms)]) for d in divisors]
        while current:
            exponent = max(current.terms)
            coefficient = current.terms[exponent]
            for j, (lead, coeff) in enumerate(leading):
                if all(a >= b for a, b in zip(exponent, lead)):
                    term = Poly(self.n, {tuple(a-b for a, b in zip(exponent, lead)): coefficient/coeff})
                    quotients[j] += term
                    current -= term*divisors[j]
                    break
            else:
                term = Poly(self.n, {exponent: coefficient})
                remainder += term
                current -= term
        return quotients, remainder


def product(values):
    result = Q(1)
    for value in values:
        result *= value
    return result


def variables(n):
    return [Poly.variable(n, j) for j in range(n)]


class Rat:
    __slots__ = ("num", "den")

    def __init__(self, numerator, denominator=None):
        if not isinstance(numerator, Poly):
            raise ValueError("rational numerator must be a polynomial")
        denominator = Poly.constant(numerator.n, 1) if denominator is None else denominator
        if not isinstance(denominator, Poly) or denominator.n != numerator.n or not denominator:
            raise ValueError("invalid rational denominator")
        if denominator.degree == 0:
            numerator = numerator/denominator.constant_term
            denominator = Poly.constant(numerator.n, 1)
        elif not numerator:
            denominator = Poly.constant(numerator.n, 1)
        self.num, self.den = numerator, denominator

    @classmethod
    def from_json(cls, value, n):
        if not isinstance(value, dict) or set(value) != {"num", "den"}:
            raise ValueError("invalid rational expression")
        return cls(Poly.from_json(value["num"], n), Poly.from_json(value["den"], n))

    def to_json(self):
        return {"num": self.num.to_json(), "den": self.den.to_json()}

    @property
    def degree(self):
        return max(self.num.degree, self.den.degree)

    def evaluate(self, values):
        return self.num.evaluate(values)/self.den.evaluate(values)


def identity(n):
    return [[Q(int(i == j)) for j in range(n)] for i in range(n)]


def transpose(a):
    return [list(row) for row in zip(*a)] if a else []


def matmul(a, b):
    if not a:
        return []
    k = len(a[0])
    if len(b) != k:
        raise ValueError("matrix product dimensions")
    columns = transpose(b)
    return [[sum((rational(x)*rational(y) for x, y in zip(row, col)), Q(0))
             for col in columns] for row in a]


def matvec(a, v):
    return [sum((rational(x)*rational(y) for x, y in zip(row, v)), Q(0)) for row in a]


def dot(a, b):
    if len(a) != len(b):
        raise ValueError("dot product dimensions")
    return sum((rational(x)*rational(y) for x, y in zip(a, b)), Q(0))


def rref(a, ncols=None):
    a = [[rational(x) for x in row] for row in a]
    width = len(a[0]) if a else (0 if ncols is None else ncols)
    if any(len(row) != width for row in a):
        raise ValueError("ragged matrix")
    pivots, r = [], 0
    for col in range(width):
        pivot = next((i for i in range(r, len(a)) if a[i][col]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        scale = a[r][col]
        a[r] = [x/scale for x in a[r]]
        for i in range(len(a)):
            if i != r and a[i][col]:
                scale = a[i][col]
                a[i] = [x-scale*y for x, y in zip(a[i], a[r])]
        pivots.append(col)
        r += 1
        if r == len(a):
            break
    return a, pivots


def rank(a):
    return len(rref(a)[1])


def inverse(a):
    n = len(a)
    if any(len(row) != n for row in a):
        raise ValueError("inverse requires square matrix")
    if n == 0:
        return []
    augmented = [list(row)+unit for row, unit in zip(a, identity(n))]
    reduced, pivots = rref(augmented)
    if pivots[:n] != list(range(n)):
        raise ValueError("singular matrix")
    return [row[n:] for row in reduced]


def determinant(a):
    n = len(a)
    if any(len(row) != n for row in a):
        raise ValueError("determinant requires square matrix")
    a = [[rational(x) for x in row] for row in a]
    out = Q(1)
    for j in range(n):
        k = next((i for i in range(j, n) if a[i][j]), None)
        if k is None:
            return Q(0)
        if k != j:
            a[j], a[k] = a[k], a[j]
            out = -out
        out *= a[j][j]
        for i in range(j+1, n):
            scale = a[i][j]/a[j][j]
            for k in range(j+1, n):
                a[i][k] -= scale*a[j][k]
            a[i][j] = Q(0)
    return out


def affine_solve(a, b, n):
    if len(a) != len(b) or any(len(row) != n for row in a):
        raise ValueError("linear system dimensions")
    reduced, pivots = rref([list(row)+[value] for row, value in zip(a, b)], n+1)
    if n in pivots:
        return None
    free = [i for i in range(n) if i not in pivots]
    offset = [Q(0)]*n
    basis = [[Q(0)]*len(free) for _ in range(n)]
    for j, col in enumerate(free):
        basis[col][j] = Q(1)
    for row, pivot in zip(reduced, pivots):
        offset[pivot] = row[n]
        for j, col in enumerate(free):
            basis[pivot][j] = -row[col]
    return offset, basis


def nullspace(a, n):
    return affine_solve(a, [Q(0)]*len(a), n)[1]


def left_inverse(basis):
    n = len(basis)
    k = len(basis[0]) if n else 0
    if k == 0:
        return []
    for rows in combinations(range(n), k):
        minor = [basis[i] for i in rows]
        if determinant(minor):
            inv = inverse(minor)
            result = [[Q(0)]*n for _ in range(k)]
            for j in range(k):
                for l, i in enumerate(rows):
                    result[j][i] = inv[j][l]
            return result
    raise ValueError("columns are linearly dependent")


def diagonalize(a):
    n = len(a)
    if any(len(row) != n for row in a) or a != transpose(a):
        raise ValueError("symmetric matrix required")
    columns = identity(n)
    diagonal = []
    def bilinear(v, w):
        return dot(v, matvec(a, w))
    for j in range(n):
        pivot = next((i for i in range(j, n) if bilinear(columns[i], columns[i])), None)
        if pivot is None:
            pair = next(((i, k) for i in range(j, n) for k in range(i+1, n)
                         if bilinear(columns[i], columns[k])), None)
            if pair is not None:
                i, k = pair
                columns[i] = [u+v for u, v in zip(columns[i], columns[k])]
                pivot = i
        if pivot is None:
            diagonal.extend([Q(0)]*(n-j))
            break
        columns[j], columns[pivot] = columns[pivot], columns[j]
        d = bilinear(columns[j], columns[j])
        diagonal.append(d)
        for i in range(j+1, n):
            scale = bilinear(columns[j], columns[i])/d
            columns[i] = [u-scale*v for u, v in zip(columns[i], columns[j])]
    return transpose(columns), diagonal


def affine_polys(offset, basis, k=None):
    k = len(basis[0]) if basis else (0 if k is None else k)
    z = variables(k)
    return [sum((c*v for c, v in zip(row, z)), Poly.constant(k, b))
            for b, row in zip(offset, basis)]


def quadratic_matrix(poly):
    if poly.degree > 2:
        return None
    n = poly.n
    h = [[Q(0)]*n for _ in range(n)]
    for e, c in poly.terms.items():
        if sum(e) == 2:
            positions = [i for i, a in enumerate(e) for _ in range(a)]
            i, j = positions
            if i == j:
                h[i][i] += c
            else:
                h[i][j] += c/2
                h[j][i] += c/2
    return h, poly.linear_coefficients(), poly.constant_term


def u_trim(p):
    p = [rational(x) for x in p]
    while p and not p[-1]:
        p.pop()
    return p


def u_add(a, b):
    return u_trim([(a[i] if i < len(a) else Q(0))+(b[i] if i < len(b) else Q(0))
                   for i in range(max(len(a), len(b)))])


def u_scale(a, c):
    return u_trim([rational(c)*x for x in a])


def u_mul(a, b):
    if not a or not b:
        return []
    out = [Q(0)]*(len(a)+len(b)-1)
    for i, c in enumerate(a):
        for j, d in enumerate(b):
            out[i+j] += c*d
    return u_trim(out)


def u_divmod(a, b):
    a, b = u_trim(a), u_trim(b)
    if not b:
        raise ZeroDivisionError("univariate zero divisor")
    q = [Q(0)]*max(0, len(a)-len(b)+1)
    while a and len(a) >= len(b):
        shift, c = len(a)-len(b), a[-1]/b[-1]
        q[shift] += c
        a = u_add(a, [Q(0)]*shift+u_scale(b, -c))
    return u_trim(q), a


def u_derivative(p):
    return u_trim([i*rational(p[i]) for i in range(1, len(p))])


def u_xgcd(a, b):
    old_r, r = u_trim(a), u_trim(b)
    old_s, s, old_t, t = [Q(1)], [], [], [Q(1)]
    while r:
        q, new_r = u_divmod(old_r, r)
        old_r, r = r, new_r
        old_s, s = s, u_add(old_s, u_scale(u_mul(q, s), -1))
        old_t, t = t, u_add(old_t, u_scale(u_mul(q, t), -1))
    if not old_r:
        return [], [], []
    scale = Q(1)/old_r[-1]
    return u_scale(old_r, scale), u_scale(old_s, scale), u_scale(old_t, scale)


def resultant(a, b):
    a, b = u_trim(a), u_trim(b)
    if not a or not b:
        return Q(0)
    m, n = len(a)-1, len(b)-1
    if not m:
        return a[0]**n
    if not n:
        return b[0]**m
    rows = []
    for i in range(n):
        rows.append([Q(0)]*i+list(reversed(a))+[Q(0)]*(n-i-1))
    for i in range(m):
        rows.append([Q(0)]*i+list(reversed(b))+[Q(0)]*(m-i-1))
    return determinant(rows)
