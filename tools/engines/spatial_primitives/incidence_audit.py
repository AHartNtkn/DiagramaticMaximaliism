#!/usr/bin/env python3
"""Independent exact determinant and integer-polynomial audit."""
import itertools
import json
from pathlib import Path
import sys


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0]]


def det(a, b, c):
    return sum(x * y for x, y in zip(a, cross(b, c)))


def variable(i):
    exponents = [0] * 18
    exponents[i] = 1
    return {tuple(exponents): 1}


def add(*polynomials):
    result = {}
    for polynomial in polynomials:
        for monomial, coefficient in polynomial.items():
            result[monomial] = result.get(monomial, 0) + coefficient
    return {m: c for m, c in result.items() if c}


def negative(polynomial):
    return {m: -c for m, c in polynomial.items()}


def multiply(p, q):
    result = {}
    for a, x in p.items():
        for b, y in q.items():
            monomial = tuple(u + v for u, v in zip(a, b))
            result[monomial] = result.get(monomial, 0) + x * y
    return {m: c for m, c in result.items() if c}


def polynomial_cross(a, b):
    return [add(multiply(a[j], b[k]), negative(multiply(a[k], b[j])))
            for j, k in [(1, 2), (2, 0), (0, 1)]]


def polynomial_det(a, b, c):
    return add(*(multiply(x, y)
                 for x, y in zip(a, polynomial_cross(b, c))))


def product4(a, b, c, d):
    return multiply(multiply(a, b), multiply(c, d))


if len(sys.argv) != 2:
    raise SystemExit('usage: python audit.py incidence_data.json')
data = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
for configuration in data['configurations']:
    points = configuration['points']
    if points is None:
        continue
    modulus = 2 if configuration['field'] == 'F2' else None
    reduce_value = (lambda n: n % modulus) if modulus else (lambda n: n)
    if any(not any(map(reduce_value, p)) for p in points):
        raise ValueError('zero vector')
    for a, b in itertools.combinations(points, 2):
        if not any(map(reduce_value, cross(a, b))):
            raise ValueError('projective collision')
    truth = {tuple(t) for t in configuration['collinear']}
    falsehood = {tuple(t) for t in configuration['noncollinear']}
    triples = set(itertools.combinations(range(len(points)), 3))
    if truth & falsehood or truth | falsehood != triples:
        raise ValueError('incomplete or inconsistent truth table')
    recorded = {tuple(r['triple']): r for r in configuration['determinants']}
    if set(recorded) != triples:
        raise ValueError('incomplete determinant audit')
    for t in triples:
        raw = det(*(points[i] for i in t))
        value = reduce_value(raw)
        if (value == 0) != (t in truth):
            raise ValueError('wrong determinant truth value')
        if recorded[t]['determinant'] != value:
            raise ValueError('wrong field determinant')
        if recorded[t]['integer_determinant'] != raw:
            raise ValueError('wrong integer determinant')
    print(configuration['name'], configuration['field'], len(triples), 'verified')

A, B, C, a, b, c = [[variable(3 * i + j) for j in range(3)]
                    for i in range(6)]
pc = polynomial_cross
pd = polynomial_det
X, Y, Z = pc(pc(A, b), pc(B, a)), pc(pc(A, c), pc(C, a)), pc(pc(B, c), pc(C, b))
left = pd(X, Y, Z)
right = add(product4(pd(A, B, c), pd(A, b, C), pd(a, B, C), pd(a, b, c)),
            negative(product4(pd(A, b, c), pd(a, B, c), pd(a, b, C), pd(A, B, C))))
if add(left, negative(right)) or len(left) != 720:
    raise ValueError('Pappus polynomial identity failed')
print('Pappus polynomial identity verified: 720 monomials, zero residual')
X, Y, Z = pc(pc(A, B), pc(a, b)), pc(pc(A, C), pc(a, c)), pc(pc(B, C), pc(b, c))
left = pd(X, Y, Z)
right = negative(multiply(multiply(pd(A, B, C), pd(a, b, c)),
                          pd(pc(A, a), pc(B, b), pc(C, c))))
if add(left, negative(right)) or len(left) != 1290:
    raise ValueError('Desargues polynomial identity failed')
print('Desargues polynomial identity verified: 1290 monomials, zero residual')
