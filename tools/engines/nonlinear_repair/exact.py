"""Exact rational algebra for the Q109 certificate engine.

Sparse polynomials map exponent tuples to nonzero coefficients. Univariate
polynomials are ascending coefficient tuples, stripped of trailing zeroes.
Root counts always count distinct real roots in the open interval.
"""
from fractions import Fraction
from decimal import Decimal
from itertools import chain
import re


class BudgetExceeded(RuntimeError):
    """A requested root subdivision would exceed the caller's budget."""


class _Budget:
    def __init__(self, steps):
        if type(steps) is not int or steps < 0:
            raise ValueError("budget must be a nonnegative integer")
        self.remaining = steps

    def spend(self):
        if self.remaining == 0:
            raise BudgetExceeded("rational subdivision budget exhausted")
        self.remaining -= 1


_RATIONAL = re.compile(r"[+-]?[0-9]+(?:/[0-9]+)?")
_ZERO = Fraction(0)
_ONE = Fraction(1)


def Q(value):
    """Read an integer, fraction string, or already exact Fraction."""
    if isinstance(value, Fraction):
        return value
    if type(value) is int:
        return Fraction(value)
    if isinstance(value, str) and _RATIONAL.fullmatch(value):
        numerator, _, denominator = value.partition("/")
        return Fraction(int(Decimal(numerator)), int(Decimal(denominator or "1")))
    raise ValueError("expected an exact rational integer or fraction")


def qs(value):
    value = Q(value)
    numerator = str(Decimal(value.numerator))
    return numerator if value.denominator == 1 else numerator + "/" + str(Decimal(value.denominator))


def _collect(terms, dimension=None):
    poly = {}
    for c, exps in terms:
        if not isinstance(exps, (list, tuple)):
            raise ValueError("expected an exponent tuple")
        if dimension is None:
            dimension = len(exps)
        if len(exps) != dimension:
            raise ValueError("unexpected exponent tuple dimension")
        if any(type(i) is not int or i < 0 for i in exps):
            raise ValueError("exponents must be nonnegative integers")
        key = tuple(exps)
        poly[key] = poly.get(key, _ZERO) + Q(c)
    return {k: c for k, c in poly.items() if c}


def _items(poly):
    return ((c, k) for k, c in poly.items())


def mp(data, n):
    """Read [[coefficient, exponents], ...] over n variables."""
    if type(n) is not int or n < 0:
        raise ValueError("invalid variable count")
    if not isinstance(data, (list, tuple)):
        raise ValueError("expected a list of polynomial terms")
    for term in data:
        if not isinstance(term, (list, tuple)) or len(term) != 2:
            raise ValueError("malformed polynomial term")
    return _collect(data, n)


def emit(poly):
    return [[qs(c), list(k)] for k, c in sorted(_collect(_items(poly)).items())]


def padd(a, b):
    return _collect(chain(_items(a), _items(b)))


def pscale(a, c):
    c = Q(c)
    poly = _collect(_items(a))
    return {k: c * v for k, v in poly.items()} if c else {}


def pneg(a):
    return pscale(a, -1)


def psub(a, b):
    return padd(a, pneg(b))


def pmul(a, b):
    a, b = _collect(_items(a)), _collect(_items(b))
    p = {}
    for ea, ca in a.items():
        for eb, cb in b.items():
            if len(ea) != len(eb):
                raise ValueError("polynomial dimensions differ")
            k = tuple(x + y for x, y in zip(ea, eb))
            p[k] = p.get(k, _ZERO) + ca * cb
    return {k: c for k, c in p.items() if c}


def peval(poly, point):
    point = tuple(map(Q, point))
    total = _ZERO
    for exps, c in _collect(_items(poly), len(point)).items():
        term = c
        for x, e in zip(point, exps):
            if e:
                term *= x**e
        total += term
    return total


def pdegree(poly):
    """Total degree, with -1 as the sentinel for the zero polynomial."""
    return max(map(sum, _collect(_items(poly))), default=-1)


def line_substitute(poly, center, direction):
    """Coefficients of t -> poly(center + t * direction)."""
    center, direction = tuple(map(Q, center)), tuple(map(Q, direction))
    if len(center) != len(direction):
        raise ValueError("line coordinate dimensions differ")
    powers = {}
    total = ()
    for exps, c in _collect(_items(poly), len(center)).items():
        term = (c,)
        for i, e in enumerate(exps):
            if not e:
                continue
            if (i, e) not in powers:
                factor = utr((center[i], direction[i]))
                degree = e
                value = (_ONE,)
                while degree:
                    if degree & 1:
                        value = umul(value, factor)
                    degree >>= 1
                    if degree:
                        factor = umul(factor, factor)
                powers[i, e] = value
            term = umul(term, powers[i, e])
        total = uadd(total, term)
    return total


def _trim(p):
    while p and p[-1] == 0:
        p.pop()
    return tuple(p)


def utr(p):
    return _trim(list(map(Q, p)))


def uadd(a, b):
    a, b = utr(a), utr(b)
    if len(b) > len(a):
        a, b = b, a
    values = list(a)
    for i, c in enumerate(b):
        values[i] += c
    return _trim(values)


def uscale(a, c):
    c = Q(c)
    a = utr(a)
    return tuple(x * c for x in a) if c else ()


def usub(a, b):
    return uadd(a, uscale(b, -1))


def umul(a, b):
    a, b = utr(a), utr(b)
    if not a or not b:
        return ()
    coeffs = [_ZERO] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            coeffs[i+j] += x*y
    return tuple(coeffs)


def udivmod(a, b):
    a, b = utr(a), utr(b)
    if not b:
        raise ZeroDivisionError("division by zero polynomial")
    if len(a) < len(b):
        return (), a
    remainder = list(a)
    quotient = [_ZERO] * (len(a) - len(b) + 1)
    for k in reversed(range(len(quotient))):
        coeff = remainder[k + len(b) - 1] / b[-1]
        quotient[k] = coeff
        if coeff:
            for j, y in enumerate(b):
                remainder[k+j] -= coeff*y
    return _trim(quotient), _trim(remainder)


def ugcd(a, b):
    a, b = utr(a), utr(b)
    while b:
        a, b = b, udivmod(a, b)[1]
    return uscale(a, _ONE / a[-1]) if a else ()


def uderiv(p):
    p = utr(p)
    return tuple(i * p[i] for i in range(1, len(p)))


def ueval(p, x):
    x = Q(x)
    value = _ZERO
    for c in reversed(p):
        value = value*x + Q(c)
    return value


def _squarefree(p):
    p = utr(p)
    if not p:
        raise ValueError("zero polynomial has infinitely many real roots")
    return udivmod(p, ugcd(p, uderiv(p)))[0]


def _sturm_squarefree(p):
    chain = [p]
    derivative = uderiv(p)
    if derivative:
        chain.append(derivative)
        while True:
            remainder = udivmod(chain[-2], chain[-1])[1]
            if not remainder:
                break
            # Positive rescaling preserves Sturm variations.
            chain.append(uscale(remainder, -_ONE / abs(remainder[-1])))
    return tuple(chain)


def sturm(p):
    """Sturm chain of p/gcd(p,p'), for counting distinct real roots."""
    return _sturm_squarefree(_squarefree(p))


def _sgn(x):
    return (x > 0) - (x < 0)


def _variations(chain, x):
    previous = 0
    count = 0
    for p in chain:
        sign = _sgn(ueval(p, x))
        if sign:
            if previous and sign != previous:
                count += 1
            previous = sign
    return count


def _open_count(chain, lo, hi):
    # At a simple root, ignoring the vanishing first entry gives the
    # right-hand variation. V(lo)-V(hi) therefore includes a root at hi.
    return (_variations(chain, lo) - _variations(chain, hi)
            - int(ueval(chain[0], hi) == 0))


def root_count(p, lo, hi):
    lo, hi = Q(lo), Q(hi)
    chain = sturm(p)
    if lo > hi:
        raise ValueError("reversed interval")
    return _open_count(chain, lo, hi) if lo < hi else 0


def _split(p, lo, hi, budget):
    """A nonroot splitting point. Distinct dyadic probes force termination."""
    upper = hi
    while True:
        budget.spend()
        mid = (lo + upper) / 2
        if ueval(p, mid):
            return mid
        upper = mid


def isolate_roots(p, budget=10000):
    """Strictly separated rational intervals, each enclosing one distinct root.

    Budget counts attempts to split an interval, including probes at roots.
    """
    budget = _Budget(budget)
    squarefree = _squarefree(p)
    if len(squarefree) == 1:
        return []
    bound = 2 + max(abs(c / squarefree[-1]) for c in squarefree[:-1])
    chain = _sturm_squarefree(squarefree)
    total = _open_count(chain, -bound, bound)
    todo = [(-bound, bound, total)]
    answer = []
    while todo:
        lo, hi, n = todo.pop()
        if not n:
            continue
        if n == 1:
            # Earlier intervals were processed left to right. Move this left
            # endpoint inward if its closed interval touches its predecessor.
            if answer and answer[-1][1] == lo:
                while True:
                    mid = _split(squarefree, lo, hi, budget)
                    if _open_count(chain, lo, mid):
                        hi = mid
                    else:
                        lo = mid
                        break
            answer.append((lo, hi))
            continue
        mid = _split(squarefree, lo, hi, budget)
        n_left = _open_count(chain, lo, mid)
        todo.append((mid, hi, n - n_left))
        todo.append((lo, mid, n_left))
    return answer


def sign_at_root(p, lo, hi, g, budget=10000):
    """Sign of g at the unique distinct real zero of p in (lo, hi)."""
    budget = _Budget(budget)
    lo, hi = Q(lo), Q(hi)
    chain = sturm(p)
    if lo >= hi or _open_count(chain, lo, hi) != 1:
        raise ValueError("expected exactly one distinct root in open interval")
    g = utr(g)
    if not g:
        return 0
    common = ugcd(chain[0], g)
    if len(common) > 1 and root_count(common, lo, hi):
        return 0
    g_chain = sturm(g)
    while _open_count(g_chain, lo, hi):
        mid = _split(chain[0], lo, hi, budget)
        if _open_count(chain, lo, mid):
            hi = mid
        else:
            lo = mid
    return _sgn(ueval(g, (lo + hi) / 2))


def _rows(A):
    rows = [list(map(Q, row)) for row in A]
    if rows and any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("ragged matrix")
    return rows


def _square(A):
    rows = _rows(A)
    if any(len(row) != len(rows) for row in rows):
        raise ValueError("expected a square matrix")
    return rows


def eye(n):
    if type(n) is not int or n < 0:
        raise ValueError("invalid matrix size")
    return [[_ONE if i == j else _ZERO for j in range(n)] for i in range(n)]


def transpose(A):
    A = _rows(A)
    return [list(col) for col in zip(*A)]


def matmul(A, B):
    A, B = _rows(A), _rows(B)
    if A and len(A[0]) != len(B):
        raise ValueError("matrix product dimensions differ")
    columns = list(zip(*B))
    return [[sum((x*y for x, y in zip(row, col)), _ZERO) for col in columns]
            for row in A]


def matvec(A, x):
    A, x = _rows(A), list(map(Q, x))
    if A and len(A[0]) != len(x):
        raise ValueError("matrix-vector product dimensions differ")
    return [sum((v*w for v, w in zip(row, x)), _ZERO) for row in A]


def determinant(A):
    A = _square(A)
    det = _ONE
    for col in range(len(A)):
        pivot = next((j for j in range(col, len(A)) if A[j][col]), None)
        if pivot is None:
            return _ZERO
        if pivot != col:
            A[col], A[pivot] = A[pivot], A[col]
            det = -det
        divisor = A[col][col]
        det *= divisor
        for i in range(col + 1, len(A)):
            factor = A[i][col] / divisor
            if factor:
                for j in range(col + 1, len(A)):
                    A[i][j] -= factor * A[col][j]
    return det


def _eliminate(A, rhs):
    n = len(A)
    rows = [a + b for a, b in zip(A, rhs)]
    for col in range(n):
        pivot = next((j for j in range(col, n) if rows[j][col]), None)
        if pivot is None:
            raise ValueError("singular linear system")
        rows[col], rows[pivot] = rows[pivot], rows[col]
        divisor = rows[col][col]
        rows[col] = [x / divisor for x in rows[col]]
        for i in range(n):
            if i != col and rows[i][col]:
                factor = rows[i][col]
                rows[i] = [x - factor*y for x, y in zip(rows[i], rows[col])]
    return [row[n:] for row in rows]


def inverse(A):
    A = _square(A)
    return _eliminate(A, eye(len(A)))


def solve(A, b):
    A, b = _square(A), list(map(Q, b))
    if len(A) != len(b):
        raise ValueError("linear system dimensions differ")
    return [row[0] for row in _eliminate(A, [[x] for x in b])]


def positive_definite(A):
    """Sylvester's criterion via symmetric Schur complements."""
    A = _square(A)
    if A != transpose(A):
        return False
    for k in range(len(A)):
        pivot = A[k][k]
        if pivot <= 0:
            return False
        for i in range(k+1, len(A)):
            factor = A[i][k] / pivot
            for j in range(k+1, len(A)):
                A[i][j] -= factor*A[k][j]
    return True


def resultant(p, q):
    """Sylvester determinant. A zero input has resultant zero by convention."""
    p, q = utr(p), utr(q)
    if not p or not q:
        return _ZERO
    m, n = len(p)-1, len(q)-1
    rows = []
    for poly, shifts in ((p, n), (q, m)):
        for i in range(shifts):
            rows.append([_ZERO]*i + list(reversed(poly)) + [_ZERO]*(shifts-i-1))
    return determinant(rows)


def discriminant(p):
    """Discriminant of a nonzero polynomial, equal to one in degrees 0 and 1."""
    p = utr(p)
    if not p:
        raise ValueError("discriminant of zero polynomial is undefined")
    degree = len(p) - 1
    if degree < 2:
        return _ONE
    parity = degree*(degree-1)//2
    return (-1)**parity * resultant(p, uderiv(p)) / p[-1]
