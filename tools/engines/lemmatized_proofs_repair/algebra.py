"""Exact univariate algebra and an ordered evaluation field Q(alpha).

No irreducibility promise is required: equality is equality at the selected
real root, not equality in the possibly non-field quotient Q[T]/(p).
All public numeric inputs are integers, rational strings, or Fractions.
"""
from fractions import Fraction as Q


def rational(value):
    if isinstance(value, bool) or not isinstance(value, (int, str, Q)):
        raise ValueError('an integer or exact rational string is required')
    return Q(value)


def poly(values):
    out = [rational(x) for x in values]
    if not out:
        out = [Q(0)]
    while len(out) > 1 and not out[-1]:
        out.pop()
    return tuple(out)


def add(a, b):
    return poly([(a[i] if i < len(a) else 0) +
                 (b[i] if i < len(b) else 0)
                 for i in range(max(len(a), len(b)))])


def neg(a):
    return poly([-x for x in a])


def sub(a, b):
    return add(a, neg(b))


def mul(a, b):
    a, b = poly(a), poly(b)
    out = [Q(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return poly(out)


def power(a, n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError('nonnegative integer exponent required')
    out = poly([1])
    while n:
        if n % 2:
            out = mul(out, a)
        n //= 2
        if n:
            a = mul(a, a)
    return out


def divrem(a, b):
    a, b = list(poly(a)), poly(b)
    if b == (Q(0),):
        raise ZeroDivisionError('zero polynomial')
    if len(a) < len(b):
        return poly([0]), poly(a)
    out = [Q(0)] * (len(a) - len(b) + 1)
    while len(a) >= len(b) and any(a):
        k, c = len(a) - len(b), a[-1] / b[-1]
        out[k] = c
        for i, x in enumerate(b):
            a[k + i] -= c * x
        a = list(poly(a))
    return poly(out), poly(a)


def gcd(a, b):
    a, b = poly(a), poly(b)
    while any(b):
        a, b = b, divrem(a, b)[1]
    return poly([x / a[-1] for x in a]) if any(a) else poly([0])


def derivative(a):
    return poly([i * rational(a[i]) for i in range(1, len(a))])


def evaluate(a, x):
    out = Q(0)
    for v in reversed(a):
        out = out * x + rational(v)
    return out


def squarefree(a):
    a = poly(a)
    if not any(a):
        raise ValueError('zero polynomial has no finite root list')
    return divrem(a, gcd(a, derivative(a)))[0]


def determinant(rows):
    n = len(rows)
    if any(len(row) != n for row in rows):
        raise ValueError('square matrix required')
    a = [[rational(x) for x in row] for row in rows]
    out = Q(1)
    for c in range(n):
        pivot = next((r for r in range(c, n) if a[r][c]), None)
        if pivot is None:
            return Q(0)
        if pivot != c:
            a[c], a[pivot] = a[pivot], a[c]
            out = -out
        p = a[c][c]
        out *= p
        for r in range(c + 1, n):
            f = a[r][c] / p
            for j in range(c + 1, n):
                a[r][j] -= f * a[c][j]
    return out


def resultant(a, b):
    a, b = poly(a), poly(b)
    if not any(a) or not any(b):
        return Q(0)
    m, n = len(a) - 1, len(b) - 1
    if m == 0:
        return a[0] ** n
    if n == 0:
        return b[0] ** m
    rows = []
    for i in range(n):
        rows.append([Q(0)] * i + list(reversed(a)) + [Q(0)] * (n - i - 1))
    for i in range(m):
        rows.append([Q(0)] * i + list(reversed(b)) + [Q(0)] * (m - i - 1))
    return determinant(rows)


def sturm(a):
    a = squarefree(a)
    seq = [a]
    if len(a) == 1:
        return seq
    seq.append(derivative(a))
    while any(seq[-1]):
        rem = neg(divrem(seq[-2], seq[-1])[1])
        if not any(rem):
            break
        seq.append(rem)
    return seq


def variations(values):
    signs = [(x > 0) - (x < 0) for x in values if x]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def root_count(a, lower, upper):
    a, lower, upper = poly(a), rational(lower), rational(upper)
    if lower >= upper or not evaluate(a, lower) or not evaluate(a, upper):
        raise ValueError('ordered nonroot endpoints required')
    seq = sturm(a)
    return variations([evaluate(p, lower) for p in seq]) - variations([evaluate(p, upper) for p in seq])


def isolate_roots(a, budget=100000):
    a = squarefree(a)
    if len(a) == 1:
        return []
    maximum = max(abs(x / a[-1]) for x in a[:-1])
    bound = Q(2 + maximum.numerator // maximum.denominator)
    pending = [(-bound, bound)]
    answer = []
    work = 0
    while pending:
        work += 1
        if work > budget:
            raise ArithmeticError('root isolation budget exhausted')
        lo, hi = pending.pop()
        count = root_count(a, lo, hi)
        if count == 0:
            continue
        if count == 1:
            answer.append((lo, hi))
            continue
        mid = (lo + hi) / 2
        if evaluate(a, mid):
            pending.extend([(lo, mid), (mid, hi)])
            continue
        delta = (hi - lo) / 4
        while True:
            work += 1
            if work > budget:
                raise ArithmeticError('root isolation budget exhausted')
            left, right = mid - delta, mid + delta
            if evaluate(a, left) and evaluate(a, right) and root_count(a, left, right) == 1:
                break
            delta /= 2
        answer.append((left, right))
        pending.extend([(lo, left), (right, hi)])
    return sorted(answer)


def interval_evaluate(a, lower, upper):
    lo = hi = Q(0)
    for c in reversed(poly(a)):
        products = (lo * lower, lo * upper, hi * lower, hi * upper)
        lo, hi = min(products) + c, max(products) + c
    return lo, hi


class RealField:
    """Q(alpha), alpha the unique root of p in the open rational interval."""

    def __init__(self, polynomial, lower, upper):
        self.polynomial = squarefree(polynomial)
        self.lower, self.upper = rational(lower), rational(upper)
        if root_count(self.polynomial, self.lower, self.upper) != 1:
            raise ValueError('interval must isolate exactly one real root')

    def compatible(self, other):
        return (self.polynomial, self.lower, self.upper) == (other.polynomial, other.lower, other.upper)

    def sign(self, coefficients):
        h = divrem(poly(coefficients), self.polynomial)[1]
        if not any(h):
            return 0
        common = gcd(self.polynomial, h)
        if len(common) > 1 and root_count(common, self.lower, self.upper):
            return 0
        lo, hi = self.lower, self.upper
        while True:
            left, right = interval_evaluate(h, lo, hi)
            if left > 0:
                return 1
            if right < 0:
                return -1
            mid = (lo + hi) / 2
            value = evaluate(self.polynomial, mid)
            if not value:
                q = evaluate(h, mid)
                return (q > 0) - (q < 0)
            if root_count(self.polynomial, lo, mid):
                hi = mid
            else:
                lo = mid

    def element(self, numerator, denominator=(1,)):
        if isinstance(numerator, Element):
            if not self.compatible(numerator.field):
                raise ValueError('different selected real roots')
            return numerator
        if isinstance(numerator, (int, str, Q)):
            numerator = [numerator]
        return Element(self, numerator, denominator)

    def to_data(self):
        return {'polynomial': [str(x) for x in self.polynomial],
                'interval': [str(self.lower), str(self.upper)]}


class Element:
    def __init__(self, field, numerator, denominator=(1,)):
        self.field = field
        n = divrem(poly(numerator), field.polynomial)[1]
        d = divrem(poly(denominator), field.polynomial)[1]
        if not field.sign(d):
            raise ZeroDivisionError('denominator vanishes at the selected root')
        common = gcd(n, d)
        n, d = divrem(n, common)[0], divrem(d, common)[0]
        leading = d[-1]
        self.numerator = poly([x / leading for x in n])
        self.denominator = poly([x / leading for x in d])

    def coerce(self, other):
        return self.field.element(other)

    def __add__(self, other):
        other = self.coerce(other)
        return Element(self.field,
                       add(mul(self.numerator, other.denominator), mul(other.numerator, self.denominator)),
                       mul(self.denominator, other.denominator))

    __radd__ = __add__

    def __neg__(self):
        return Element(self.field, neg(self.numerator), self.denominator)

    def __sub__(self, other):
        return self + (-self.coerce(other))

    def __rsub__(self, other):
        return self.coerce(other) - self

    def __mul__(self, other):
        other = self.coerce(other)
        return Element(self.field, mul(self.numerator, other.numerator), mul(self.denominator, other.denominator))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = self.coerce(other)
        return Element(self.field, mul(self.numerator, other.denominator), mul(self.denominator, other.numerator))

    def __rtruediv__(self, other):
        return self.coerce(other) / self

    def __pow__(self, exponent):
        if not isinstance(exponent, int) or isinstance(exponent, bool):
            raise ValueError('integer exponent required')
        if exponent < 0:
            return (1 / self) ** (-exponent)
        return Element(self.field, power(self.numerator, exponent), power(self.denominator, exponent))

    def sign(self):
        return self.field.sign(self.numerator) * self.field.sign(self.denominator)

    def __bool__(self):
        return self.sign() != 0

    def __eq__(self, other):
        try:
            return not (self - other)
        except (ValueError, TypeError):
            return False

    def __lt__(self, other):
        return (self - other).sign() < 0

    def __le__(self, other):
        return (self - other).sign() <= 0

    def __gt__(self, other):
        return (self - other).sign() > 0

    def __ge__(self, other):
        return (self - other).sign() >= 0

    def __abs__(self):
        return -self if self.sign() < 0 else self

    def to_data(self):
        return {'numerator': [str(x) for x in self.numerator],
                'denominator': [str(x) for x in self.denominator]}

    def __repr__(self):
        return 'Element(' + repr(self.to_data()) + ')'


def from_data(field, value):
    if isinstance(value, dict):
        if set(value) - {'numerator', 'denominator'} or 'numerator' not in value:
            raise ValueError('invalid field element record')
        return field.element(value['numerator'], value.get('denominator', [1]))
    return field.element(value)


def field_from_data(data):
    return RealField(data['polynomial'], *data['interval'])
