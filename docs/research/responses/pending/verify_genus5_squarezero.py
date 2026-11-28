#!/usr/bin/env python3
"""Certify all S5-invariant square-zero subspaces of H^2(F_5; Q).

Run with: python verify_genus5_squarezero.py
Dependencies: NumPy and SymPy. No input files, randomness, or network.

The output proves the finite algebra statement used in Section 9 of Q23-results-and-remaining-gap.md:
every invariant square-zero subspace lies in one of three explicit invariant
square-zero spaces of dimensions 26, 9, and 11. This program verifies that
classification; it does not evaluate the subsequent Postnikov obstructions
for a subgroup H.

All arithmetic is exact. Modular elimination only selects columns, and the
number selected is checked against the exact trace rank of a scaled Young
idempotent. Polynomial gcds and nullspaces are computed over Q. Products
using int64 have an explicit conservative bound check.
"""

from functools import lru_cache, reduce
from itertools import combinations, permutations, product
from math import factorial, gcd

import numpy as np
import sympy as sp

N = 5
EDGES = tuple((i, j) for j in range(1, N) for i in range(j))
EDGEIX = {edge: i for i, edge in enumerate(EDGES)}
PERMS = tuple(permutations(range(N)))


def multiply(A, B):
    bound = int(abs(A).max(initial=0))*int(abs(B).max(initial=0))*A.shape[-1]
    assert bound < 2**62
    return A @ B


def pivots_mod(A, prime=7):
    A = A.copy() % prime
    row, pivots = 0, []
    for col in range(A.shape[1]):
        nonzero = np.flatnonzero(A[row:, col])
        if not len(nonzero):
            continue
        j = row + int(nonzero[0])
        A[[row, j]] = A[[j, row]]
        A[row] = A[row]*pow(int(A[row, col]), -1, prime) % prime
        ids = np.flatnonzero(A[row+1:, col]) + row + 1
        A[ids] = (A[ids]-A[ids, col, None]*A[row][None, :]) % prime
        pivots.append(col)
        row += 1
        if row == A.shape[0]:
            break
    return pivots


def integer_columns(columns, row_count):
    out = []
    for column in columns:
        denominator = sp.ilcm(*[sp.denom(x) for x in column])
        v = np.array(column*denominator, dtype=np.int64).ravel()
        common = reduce(gcd, (abs(int(x)) for x in v), 0)
        out.append(v//common)
    return np.column_stack(out) if out else np.zeros((row_count, 0), dtype=np.int64)


def normal_form(word):
    if len(set(word)) < len(word):
        return 0, ()
    sign = (-1)**sum(word[i] > word[j] for i in range(len(word)) for j in range(i+1, len(word)))
    return sign, tuple(sorted(word))


@lru_cache(None)
def reduce_sorted(word):
    for t in range(len(word)-1):
        a, k = EDGES[word[t]]
        b, l = EDGES[word[t+1]]
        if k == l:
            assert a < b
            result = {}
            # a_ak*a_bk = a_ab*a_bk - a_ab*a_ak, for a<b<k.
            for factor, last in ((1, (b, k)), (-1, (a, k))):
                new = word[:t]+(EDGEIX[(a, b)], EDGEIX[last])+word[t+2:]
                sign, sorted_word = normal_form(new)
                if sign:
                    for key, value in reduce_sorted(sorted_word).items():
                        result[key] = result.get(key, 0)+factor*sign*value
            return {key: value for key, value in result.items() if value}
    return {word: 1}


def reduce_word(word):
    sign, sorted_word = normal_form(tuple(word))
    return {key: sign*value for key, value in reduce_sorted(sorted_word).items()} if sign else {}


def os_basis(degree):
    return tuple(word for word in combinations(range(10), degree)
                 if len({EDGES[e][1] for e in word}) == degree)


B2, B4 = os_basis(2), os_basis(4)
IX2 = {word: i for i, word in enumerate(B2)}
IX4 = {word: i for i, word in enumerate(B4)}
assert (len(B2), len(B4)) == (35, 24)
CUP = np.zeros((24, 35, 35), dtype=np.int64)
for i, u in enumerate(B2):
    for j, v in enumerate(B2):
        for word, coefficient in reduce_word(u+v).items():
            CUP[IX4[word], i, j] += coefficient
assert np.array_equal(CUP, CUP.swapaxes(1, 2))


@lru_cache(None)
def action(g):
    A = np.zeros((35, 35), dtype=np.int64)
    for j, word in enumerate(B2):
        new = tuple(EDGEIX[tuple(sorted((g[EDGES[e][0]], g[EDGES[e][1]])))] for e in word)
        for key, coefficient in reduce_word(new).items():
            A[IX2[key], j] += coefficient
    return A


def partition_group(blocks):
    for images in product(*(permutations(block) for block in blocks)):
        g = list(range(N))
        for block, image in zip(blocks, images):
            for a, b in zip(block, image):
                g[a] = b
        yield tuple(g)


def parity(g):
    return (-1)**sum(g[i] > g[j] for i in range(N) for j in range(i+1, N))


def partitions(n, upper=None):
    if n == 0:
        yield ()
        return
    if upper is None:
        upper = n
    for x in range(min(n, upper), 0, -1):
        for tail in partitions(n-x, x):
            yield (x,)+tail


def hook_product(shape):
    result = 1
    for i, size in enumerate(shape):
        for j in range(size):
            result *= size-j+sum(shape[ii] > j for ii in range(i+1, len(shape)))
    return result


def young_matrix(shape):
    rows, used = [], 0
    for size in shape:
        rows.append(tuple(range(used, used+size)))
        used += size
    cols = [tuple(row[j] for row in rows if len(row) > j) for j in range(shape[0])]
    R = sum((action(g) for g in partition_group(rows)), np.zeros((35, 35), dtype=np.int64))
    A = sum((parity(g)*action(g) for g in partition_group(cols)), np.zeros((35, 35), dtype=np.int64))
    return multiply(R, A)


def contract(v):
    assert int(abs(CUP).max())*int(abs(v).max())*35 < 2**62
    return np.einsum('kij,i->kj', CUP, v, optimize=True)


# Partial(a*b)=b-a; W consists of theta*a with theta=sum_e a_e.
PARTIAL = np.zeros((10, 35), dtype=np.int64)
W = np.zeros((35, 10), dtype=np.int64)
for j, (a, b) in enumerate(B2):
    PARTIAL[b, j] += 1
    PARTIAL[a, j] -= 1
for e in range(10):
    for f in range(10):
        for word, coefficient in reduce_word((f, e)).items():
            W[IX2[word], e] += coefficient
P10 = 10*np.eye(35, dtype=np.int64)-multiply(W, PARTIAL)
assert np.array_equal(multiply(P10, P10), 10*P10)
assert int(np.trace(P10)) == 260


def tag_line(v):
    if not np.any(multiply(PARTIAL, v)):
        return 'primitive'
    if not np.any(multiply(P10, v)):
        return 'central'
    return 'mixed'


expected_multiplicities = {(4, 1): 2, (3, 2): 2, (3, 1, 1): 2, (2, 2, 1): 1}
vectors, lines = {}, {}
t = sp.Symbol('t')
total = 0
for shape in partitions(N):
    Y = young_matrix(shape)
    h = hook_product(shape)
    assert np.array_equal(multiply(Y, Y), h*Y)
    assert int(np.trace(Y)) % h == 0
    multiplicity = int(np.trace(Y))//h
    assert multiplicity == expected_multiplicities.get(shape, 0)
    pivots = pivots_mod(Y)
    assert len(pivots) == multiplicity
    total += factorial(N)//h*multiplicity
    if not multiplicity:
        continue
    basis = [Y[:, j].copy() for j in pivots]
    common = reduce(gcd, (abs(int(x)) for x in np.concatenate(basis)), 0)
    basis = [v//common for v in basis]
    vectors[shape] = basis
    print('Specht type', shape, 'dimension', factorial(N)//h, 'multiplicity', multiplicity, flush=True)
    if shape in ((3, 1, 1), (2, 2, 1)):
        assert all(not np.any(multiply(contract(v), multiply(action(g), w)))
                   for v in basis for w in basis for g in PERMS)
        assert all(not np.any(multiply(PARTIAL, v)) for v in basis)
        print('  Entire isotypic subspace is square-zero and primitive.', flush=True)
        continue

    v1, v2 = basis
    C1, C2 = contract(v1), contract(v2)
    common_polynomial = None
    infinity_allowed = True
    for g in PERMS:
        gv1, gv2 = multiply(action(g), v1), multiply(action(g), v2)
        coefficients = (multiply(C1, gv1), multiply(C1, gv2)+multiply(C2, gv1), multiply(C2, gv2))
        for aa, bb, cc in zip(*coefficients):
            if cc:
                infinity_allowed = False
            if not (aa or bb or cc):
                continue
            f = sp.Poly(int(aa)+int(bb)*t+int(cc)*t*t, t)
            common_polynomial = f if common_polynomial is None else sp.gcd(common_polynomial, f)
    assert common_polynomial is not None and not infinity_allowed
    roots = sp.solve(common_polynomial.as_expr(), t)
    assert len(roots) == 2 and all(root.is_Rational for root in roots)
    lines[shape] = {}
    for root in roots:
        num, den = map(int, sp.fraction(root))
        v = den*v1+num*v2
        assert all(not np.any(multiply(contract(v), multiply(action(g), v))) for g in PERMS)
        name = tag_line(v)
        assert name in ('primitive', 'central') and name not in lines[shape]
        lines[shape][name] = v
    assert set(lines[shape]) == {'primitive', 'central'}
    print('  Exactly the primitive and central multiplicity lines are square-zero.', flush=True)
assert total == 35


# Determine all multiplicity directions annihilated by each central module.
annihilators = {}
for shape in ((4, 1), (3, 2)):
    central = lines[shape]['central']
    Ccentral = contract(central)
    for other, basis in vectors.items():
        equations = np.stack([
            np.concatenate([multiply(Ccentral, multiply(action(g), v)) for g in PERMS])
            for v in basis], axis=1)
        nullspace = sp.Matrix(equations.tolist()).nullspace()
        Z = integer_columns(nullspace, len(basis))
        assert not np.any(multiply(equations, Z))
        annihilators[(shape, other)] = Z
        expected = 1 if other in ((4, 1), (3, 2)) else int(shape == (3, 2) and other == (3, 1, 1))
        assert Z.shape[1] == expected
        if other in ((4, 1), (3, 2)):
            v = multiply(np.column_stack(basis), Z[:, 0])
            assert sp.Matrix(np.column_stack([v, lines[other]['central']]).tolist()).rank() == 1
        print('Central', shape, 'annihilator multiplicity in', other, '=', expected, flush=True)


def verify_space(name, spanning_columns, expected_dimension):
    # An exact nullspace verifies that the modularly selected columns span
    # the entire supplied rational space, not just its reduction modulo7.
    selected = spanning_columns[:, pivots_mod(spanning_columns)]
    assert selected.shape[1] == expected_dimension
    annihilator = integer_columns(sp.Matrix(selected.T.tolist()).nullspace(), 35).T
    assert annihilator.shape == (35-expected_dimension, 35)
    assert not np.any(multiply(annihilator, spanning_columns))
    for j in range(selected.shape[1]):
        assert not np.any(multiply(contract(selected[:, j]), selected))
    for i in range(N-1):
        g = list(range(N))
        g[i], g[i+1] = g[i+1], g[i]
        assert not np.any(multiply(annihilator, multiply(action(tuple(g)), selected)))
    print(name, ': dimension', expected_dimension, '; invariant; every pairwise cup product zero.', flush=True)


A0 = integer_columns(sp.Matrix(PARTIAL.tolist()).nullspace(), 35)
Ucoeff = annihilators[((3, 2), (3, 1, 1))][:, 0]
Uvector = multiply(np.column_stack(vectors[(3, 1, 1)]), Ucoeff)
T = np.column_stack([multiply(action(g), lines[(3, 2)]['central']) for g in PERMS]
                    + [multiply(action(g), Uvector) for g in PERMS])
verify_space('S0 = ker(partial) in degree2', A0, 26)
verify_space('S1 = theta times degree1', W, 9)
verify_space('S2 = central(3,2) plus its primitive(3,1,1) annihilator', T, 11)

print('CLASSIFICATION VERIFIED: every S5-invariant square-zero subspace lies in S0, S1, or S2.', flush=True)
