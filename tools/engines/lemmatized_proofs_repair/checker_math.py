"""Independent certificate arithmetic; imports no synthesis implementation."""
from fractions import Fraction
from itertools import product


def need(condition, message):
    if not condition:
        raise ValueError(message)


def q(x):
    need(not isinstance(x, bool) and isinstance(x, (int, str, Fraction)), 'exact rational required')
    return Fraction(x)


def up(a):
    b = [q(v) for v in a] or [Fraction(0)]
    while len(b) > 1 and not b[-1]:
        b.pop()
    return b


def ua(a, b):
    return up([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
               for i in range(max(len(a), len(b)))])


def us(a, b):
    return ua(a, [-x for x in b])


def um(a, b):
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return up(out)


def ud(a, b):
    a, b = up(a), up(b)
    need(any(b), 'division by zero polynomial')
    out = [Fraction(0)] * max(1, len(a)-len(b)+1)
    while any(a) and len(a) >= len(b):
        i, v = len(a)-len(b), a[-1]/b[-1]
        out[i] += v
        for j, x in enumerate(b):
            a[i+j] -= v*x
        a = up(a)
    return up(out), a


def ug(a, b):
    a, b = up(a), up(b)
    while any(b):
        a, b = b, ud(a, b)[1]
    return [x/a[-1] for x in a] if any(a) else [Fraction(0)]


def ue(a, t):
    v = Fraction(0)
    for x in reversed(a):
        v = v*t+x
    return v


def diff(a):
    return up([i*x for i, x in enumerate(a)][1:])


def signchanges(a):
    s = [1 if x > 0 else -1 for x in a if x]
    return sum(x != y for x, y in zip(s, s[1:]))


def count_roots(p, lo, hi):
    p, lo, hi = up(p), q(lo), q(hi)
    need(any(p) and lo < hi and ue(p, lo) and ue(p, hi), 'invalid root interval')
    p = ud(p, ug(p, diff(p)))[0]
    seq = [p]
    if len(p) > 1:
        seq.append(diff(p))
    while len(seq) > 1:
        rem = ud(seq[-2], seq[-1])[1]
        if not any(rem):
            break
        seq.append([-x for x in rem])
    return signchanges([ue(s, lo) for s in seq])-signchanges([ue(s, hi) for s in seq])


class RootField:
    def __init__(self, data):
        p = up(data['polynomial'])
        self.p = ud(p, ug(p, diff(p)))[0]
        self.lo, self.hi = map(q, data['interval'])
        need(count_roots(self.p, self.lo, self.hi) == 1, 'root is not isolated')

    def sign(self, p):
        p = ud(p, self.p)[1]
        if not any(p):
            return 0
        g = ug(p, self.p)
        if len(g) > 1 and count_roots(g, self.lo, self.hi):
            return 0
        lo, hi = self.lo, self.hi
        while True:
            left = right = Fraction(0)
            for c in reversed(p):
                vals = [left*lo, left*hi, right*lo, right*hi]
                left, right = min(vals)+c, max(vals)+c
            if left > 0:
                return 1
            if right < 0:
                return -1
            mid = (lo+hi)/2
            if not ue(self.p, mid):
                v = ue(p, mid)
                return (v > 0)-(v < 0)
            if count_roots(self.p, lo, mid):
                hi = mid
            else:
                lo = mid

    def value(self, data):
        if isinstance(data, K):
            need(data.field is self, 'incompatible fields')
            return data
        if isinstance(data, dict):
            need(set(data) <= {'numerator', 'denominator'} and 'numerator' in data,
                 'invalid algebraic coefficient')
            return K(self, data['numerator'], data.get('denominator', [1]))
        return K(self, [q(data)], [1])


class K:
    def __init__(self, field, num, den):
        self.field = field
        self.n = ud(up(num), field.p)[1]
        self.d = ud(up(den), field.p)[1]
        need(field.sign(self.d) != 0, 'algebraic denominator vanishes')

    def __add__(self, other):
        other = self.field.value(other)
        return K(self.field, ua(um(self.n, other.d), um(other.n, self.d)), um(self.d, other.d))

    __radd__ = __add__

    def __neg__(self):
        return K(self.field, [-x for x in self.n], self.d)

    def __sub__(self, other):
        return self + (-self.field.value(other))

    def __rsub__(self, other):
        return self.field.value(other)-self

    def __mul__(self, other):
        other = self.field.value(other)
        return K(self.field, um(self.n, other.n), um(self.d, other.d))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = self.field.value(other)
        return K(self.field, um(self.n, other.d), um(self.d, other.n))

    def __rtruediv__(self, other):
        return self.field.value(other)/self

    def __pow__(self, n):
        need(isinstance(n, int) and not isinstance(n, bool), 'integer power required')
        if n < 0:
            return (1/self)**(-n)
        out = self.field.value(1)
        for unused in range(n):
            out = out*self
        return out

    def sign(self):
        return self.field.sign(self.n)*self.field.sign(self.d)

    def __bool__(self):
        return self.sign() != 0

    def __eq__(self, other):
        return not (self-other)

    def __lt__(self, other):
        return (self-other).sign() < 0

    def __le__(self, other):
        return (self-other).sign() <= 0

    def __gt__(self, other):
        return (self-other).sign() > 0

    def __ge__(self, other):
        return (self-other).sign() >= 0

    def __abs__(self):
        return -self if self < 0 else self


def number_parser(spec):
    if 'field' in spec:
        field = RootField(spec['field'])
        return field.value
    return q


def matrix_rank(matrix):
    if not matrix:
        return 0
    a = [list(row) for row in matrix]
    need(all(len(row) == len(a[0]) for row in a), 'ragged matrix')
    rank = 0
    for col in range(len(a[0])):
        pivot = next((i for i in range(rank, len(a)) if a[i][col]), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        pivot_value = a[rank][col]
        a[rank] = [v/pivot_value for v in a[rank]]
        for i in range(len(a)):
            if i != rank:
                multiple = a[i][col]
                a[i] = [x-multiple*y for x, y in zip(a[i], a[rank])]
        rank += 1
        if rank == len(a):
            break
    return rank


def nullspace(matrix, columns=None):
    n = columns if columns is not None else (len(matrix[0]) if matrix else 0)
    a = [[q(x) for x in row] for row in matrix]
    need(all(len(row) == n for row in a), 'ragged nullspace matrix')
    pivots = []
    for j in range(n):
        r = len(pivots)
        k = next((i for i in range(r, len(a)) if a[i][j]), None)
        if k is None:
            continue
        a[r], a[k] = a[k], a[r]
        p = a[r][j]
        a[r] = [x/p for x in a[r]]
        for i in range(len(a)):
            if i != r:
                t = a[i][j]
                a[i] = [x-t*y for x, y in zip(a[i], a[r])]
        pivots.append(j)
    basis = []
    for j in range(n):
        if j in pivots:
            continue
        v = [Fraction(0)]*n
        v[j] = Fraction(1)
        for i, p in enumerate(pivots):
            v[p] = -a[i][j]
        basis.append(v)
    return basis


def transpose(a, columns=None):
    if not a:
        return [[] for unused in range(columns or 0)]
    return [list(col) for col in zip(*a)]


def clean(p):
    return {m:q(c) for m, c in p.items() if c}


def ma(a, b):
    c = dict(a)
    for m, x in b.items():
        c[m] = c.get(m, Fraction(0))+x
    return clean(c)


def ms(a, b):
    return ma(a, {m:-x for m, x in b.items()})


def mm(a, b):
    c = {}
    for m, x in a.items():
        for n, y in b.items():
            k = tuple(i+j for i, j in zip(m, n))
            c[k] = c.get(k, Fraction(0))+x*y
    return clean(c)


def mp(a, n, dimensions):
    need(isinstance(n, int) and not isinstance(n, bool) and n >= 0, 'invalid polynomial power')
    c = {(0,)*dimensions:Fraction(1)}
    for unused in range(n):
        c = mm(c, a)
    return c


def mterms(rows, dimensions):
    p = {}
    for row in rows:
        m = tuple(row['powers'])
        need(len(m) == dimensions and all(type(i) is int and i >= 0 for i in m), 'invalid monomial')
        p[m] = p.get(m, Fraction(0))+q(row['coefficient'])
    return clean(p)


def mderivative(p, index):
    out = {}
    for m, c in p.items():
        if m[index]:
            n = list(m)
            n[index] -= 1
            out[tuple(n)] = c*m[index]
    return clean(out)


def meval(p, values):
    return sum(c * product_values([x**i for x, i in zip(values, m)]) for m, c in p.items())


def product_values(values):
    out = Fraction(1)
    for v in values:
        out *= v
    return out


def expression(expr, variables):
    n = len(variables)
    one = {(0,)*n:Fraction(1)}
    if isinstance(expr, str) and expr in variables:
        m = [0]*n
        m[variables.index(expr)] = 1
        return {tuple(m):Fraction(1)}, one
    if isinstance(expr, (int, str, Fraction)) and not isinstance(expr, bool):
        c = q(expr)
        return ({(0,)*n:c} if c else {}), one
    need(isinstance(expr, dict) and len(expr) == 1, 'invalid scalar expression')
    op, args = next(iter(expr.items()))
    if op in ('add', 'mul'):
        num, den = ({}, one) if op == 'add' else (one, one)
        for arg in args:
            a, b = expression(arg, variables)
            if op == 'add':
                num, den = ma(mm(num, b), mm(a, den)), mm(den, b)
            else:
                num, den = mm(num, a), mm(den, b)
        return num, den
    if op in ('sub', 'div'):
        need(len(args) == 2, 'binary scalar operator expected')
        a, b = expression(args[0], variables)
        c, d = expression(args[1], variables)
        if op == 'sub':
            return ms(mm(a, d), mm(c, b)), mm(b, d)
        need(bool(c), 'identically zero denominator')
        return mm(a, d), mm(b, c)
    if op == 'neg':
        a, b = expression(args, variables)
        return {m:-c for m, c in a.items()}, b
    if op == 'pow':
        a, b = expression(args[0], variables)
        exponent = args[1]
        need(type(exponent) is int, 'integer power required')
        if exponent < 0:
            a, b, exponent = b, a, -exponent
            need(bool(b), 'identically zero denominator')
        return mp(a, exponent, n), mp(b, exponent, n)
    raise ValueError('unsupported scalar expression operator')


def rational_function_equal(left, right):
    return not ms(mm(left[0], right[1]), mm(right[0], left[1]))
