"""Exact producer-side polynomial arithmetic. No checker imports this file."""
from fractions import Fraction
from itertools import permutations
from math import comb
import re


def rational(value):
    if isinstance(value, bool) or not isinstance(value, (int, str, Fraction)):
        raise ValueError('expected an integer or rational string')
    if isinstance(value, str) and not re.fullmatch(r'[+-]?\d+(?:/[+-]?\d+)?', value):
        raise ValueError('nonrational literal: ' + value)
    return Fraction(value)


def ratstr(value):
    value = rational(value)
    return str(value.numerator) if value.denominator == 1 else str(value.numerator) + '/' + str(value.denominator)


def clean(p):
    return {k: v for k, v in p.items() if v}


def add(*polys):
    out = {}
    for p in polys:
        for k, v in p.items():
            out[k] = out.get(k, Fraction(0)) + v
    return clean(out)


def scale(p, c):
    return clean({k: v * c for k, v in p.items()})


def mul(a, b):
    out = {}
    for i, c in a.items():
        for j, d in b.items():
            k = tuple(x + y for x, y in zip(i, j))
            out[k] = out.get(k, Fraction(0)) + c * d
    return clean(out)


def power(p, k, n):
    out = {(0,) * n: Fraction(1)}
    while k:
        if k & 1:
            out = mul(out, p)
        p = mul(p, p)
        k >>= 1
    return out


def parse(expr, variables):
    n = len(variables)
    if isinstance(expr, str) and expr in variables:
        exp = [0] * n
        exp[variables.index(expr)] = 1
        return {tuple(exp): Fraction(1)}
    if isinstance(expr, (int, str, Fraction)) and not isinstance(expr, bool):
        c = rational(expr)
        return {(0,) * n: c} if c else {}
    if not isinstance(expr, list) or not expr or not isinstance(expr[0], str):
        raise ValueError('malformed polynomial expression')
    op, args = expr[0], expr[1:]
    if op == 'add':
        return add(*(parse(a, variables) for a in args))
    if op == 'mul':
        ans = {(0,) * n: Fraction(1)}
        for arg in args:
            ans = mul(ans, parse(arg, variables))
        return ans
    if op == 'sub' and len(args) == 2:
        return add(parse(args[0], variables), scale(parse(args[1], variables), -1))
    if op == 'neg' and len(args) == 1:
        return scale(parse(args[0], variables), -1)
    if op == 'pow' and len(args) == 2 and type(args[1]) is int and args[1] >= 0:
        return power(parse(args[0], variables), args[1], n)
    if op == 'det' and len(args) == 1:
        mat = args[0]
        if not isinstance(mat, list) or not mat or any(not isinstance(row, list) or len(row) != len(mat) for row in mat):
            raise ValueError('determinant requires a nonempty square matrix')
        # Leibniz expansion is intentionally independent of the checker's minors.
        mat = [[parse(e, variables) for e in row] for row in mat]
        ans = {}
        for perm in permutations(range(len(mat))):
            inversions = sum(perm[i] > perm[j] for i in range(len(mat)) for j in range(i + 1, len(mat)))
            term = {(0,) * n: Fraction(-1 if inversions % 2 else 1)}
            for i, j in enumerate(perm):
                term = mul(term, mat[i][j])
            ans = add(ans, term)
        return ans
    raise ValueError('unknown operator or invalid arity: ' + op)


def terms(p):
    return [[ratstr(c), list(e)] for e, c in sorted(p.items()) if c]


def evaluate(p, point):
    return sum((c * product(x ** k for x, k in zip(point, e)) for e, c in p.items()), Fraction(0))


def product(xs):
    out = Fraction(1)
    for x in xs:
        out *= x
    return out


def derivative(p, index):
    out = {}
    for exp, c in p.items():
        if exp[index]:
            e = list(exp)
            e[index] -= 1
            out[tuple(e)] = c * exp[index]
    return out


def lipschitz(p, bounds):
    maxabs = [max(abs(lo), abs(hi)) for lo, hi in bounds]
    return sum((sum((abs(c) * product(x ** k for x, k in zip(maxabs, e))
                     for e, c in derivative(p, j).items()), Fraction(0))
                for j in range(len(bounds))), Fraction(0))


def utrim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def uadd(a, b):
    out = [Fraction(0)] * max(len(a), len(b))
    for i, c in enumerate(a):
        out[i] += c
    for i, c in enumerate(b):
        out[i] += c
    return utrim(out)


def umul(a, b):
    if not a or not b:
        return []
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, c in enumerate(a):
        for j, d in enumerate(b):
            out[i + j] += c * d
    return utrim(out)


def upow(p, k):
    out = [Fraction(1)]
    while k:
        if k & 1:
            out = umul(out, p)
        p = umul(p, p)
        k >>= 1
    return out


def restrict(p, a, b):
    out = []
    for exp, c in p.items():
        term = [c]
        for start, end, k in zip(a, b, exp):
            term = umul(term, upow([start, end - start], k))
        out = uadd(out, term)
    return out


def ueval(p, x):
    ans = Fraction(0)
    for c in reversed(p):
        ans = ans * x + c
    return ans


def uderivative(p):
    return utrim([i * c for i, c in enumerate(p)][1:])


def udivmod(a, b):
    a, b = utrim(a), utrim(b)
    if not b:
        raise ZeroDivisionError('zero polynomial')
    q = [Fraction(0)] * max(0, len(a) - len(b) + 1)
    while a and len(a) >= len(b):
        k, c = len(a) - len(b), a[-1] / b[-1]
        q[k] += c
        for i, d in enumerate(b):
            a[i + k] -= c * d
        a = utrim(a)
    return utrim(q), a


def ugcd(a, b):
    while b:
        a, b = b, udivmod(a, b)[1]
    return [c / a[-1] for c in a] if a else []


def squarefree(p):
    if len(p) < 2:
        return p
    return udivmod(p, ugcd(p, uderivative(p)))[0]


def sturm(p):
    p = utrim(p)
    if len(p) < 2:
        return [p] if p else []
    out = [p, uderivative(p)]
    while out[-1]:
        rem = udivmod(out[-2], out[-1])[1]
        if not rem:
            break
        out.append([-c for c in rem])
    return out


def sign(x):
    return (x > 0) - (x < 0)


def variations(sequence, x):
    sigs = [sign(ueval(p, x)) for p in sequence]
    sigs = [s for s in sigs if s]
    return sum(a != b for a, b in zip(sigs, sigs[1:]))


def roots_open(p, a, b):
    """Number of distinct roots strictly between a and b, including repeated input roots once."""
    q = squarefree(utrim(p))
    if len(q) < 2:
        return 0
    seq = sturm(q)
    # V(a)-V(b) counts (a,b]; subtract a root at b.
    return variations(seq, a) - variations(seq, b) - int(ueval(q, b) == 0)


def bernstein(p):
    """Power-to-Bernstein coefficients on [0,1], useful independent positivity tests."""
    if not p:
        return [Fraction(0)]
    d = len(p) - 1
    return [sum((p[j] * Fraction(comb(k, j), comb(d, j)) for j in range(k + 1)), Fraction(0)) for k in range(d + 1)]
