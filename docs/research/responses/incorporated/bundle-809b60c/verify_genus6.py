#!/usr/bin/env python3
"""Exact algebra certificate for g(6,S_5) >= 4.

Run: python verify_genus6.py
Dependencies: numpy, sympy. No input files, network, or random choices.

Notation:
  G=S_6; I=ker(Z^6 -> Z), b_i=e_i-e_5 for 0<=i<5; V=I^tensor3.
  C^2 has cells (i,j), 0<=i<j<5, in lexicographic order, and each
  coefficient block has basis b_a tensor b_b tensor b_c, lexicographically.
  A=H^*(F_6;Q) is the Orlik--Solomon algebra; a_ij has degree one.

The program verifies:
  1. Every G-invariant subspace U<=A^2 with U*U=0 lies in a particular
     40-dimensional subspace S (defined and exhaustively certified below).
  2. An explicit matrix L spans all rational 2-cochains whose cohomology
     image V^* -> A^2 lies in S, together with all 2-coboundaries.
  3. An integral row lambda satisfies lambda L=0 and lambda(6q)=22,
     where dq=beta^3. Thus q+image_Q(L) has no integral point.

The final implication for genus uses the chain-level join identification
explained in the accompanying proof. All matrix and polynomial certificates
here are exact. Modular pivots only select candidate bases; every selected
basis used for a completeness claim is also checked over Q.
"""

from functools import lru_cache, reduce
from itertools import combinations, permutations, product
from math import factorial, gcd

import numpy as np
import sympy as sp

N = 6
D = 125
PERMS = sorted(permutations(range(N)), key=lambda w: sum(
    w[i] > w[j] for i in range(N) for j in range(i+1, N)))


def pivots_mod(A, prime=7):
    A = A.copy() % prime
    row, pivots = 0, []
    for col in range(A.shape[1]):
        nz = np.flatnonzero(A[row:, col])
        if not len(nz):
            continue
        j = row + int(nz[0])
        A[[row, j]] = A[[j, row]]
        A[row] = A[row] * pow(int(A[row, col]), -1, prime) % prime
        ids = np.flatnonzero(A[row+1:, col]) + row + 1
        if len(ids):
            A[ids] = (A[ids] - A[ids, col, None] * A[row][None, :]) % prime
        pivots.append(col)
        row += 1
        if row == A.shape[0]:
            break
    return pivots


def primitive(v):
    v = np.asarray(v, dtype=np.int64)
    g = reduce(gcd, (abs(int(x)) for x in v.flat), 0)
    return v // g if g else v


def integral_columns(M):
    columns = []
    for j in range(M.cols):
        v = M[:, j]
        den = sp.ilcm(*[sp.denom(x) for x in v])
        columns.append(primitive(np.array(v*den, dtype=np.int64).ravel()))
    return np.column_stack(columns) if columns else np.zeros((M.rows, 0), dtype=np.int64)


def transposition(i):
    w = list(range(N))
    w[i], w[i+1] = w[i+1], w[i]
    return tuple(w)


def parity(w):
    return (-1) ** sum(w[i] > w[j] for i in range(N) for j in range(i+1, N))


def partitions(m, upper=None):
    if m == 0:
        yield ()
        return
    if upper is None:
        upper = m
    for x in range(min(m, upper), 0, -1):
        for tail in partitions(m-x, x):
            yield (x,) + tail


def partition_group(blocks):
    for choices in product(*(permutations(block) for block in blocks)):
        w = list(range(N))
        for block, images in zip(blocks, choices):
            for old, new in zip(block, images):
                w[old] = new
        yield tuple(w)


# Salvetti cochains with the indicated integral local coefficients.
@lru_cache(None)
def cells(k):
    return tuple(combinations(range(N-1), k))


@lru_cache(None)
def parabolic(J):
    blocks, start = [], 0
    for i in range(N-1):
        if i not in J:
            blocks.append(tuple(range(start, i+1)))
            start = i+1
    blocks.append(tuple(range(start, N)))
    return tuple(partition_group(blocks))


@lru_cache(None)
def boundary_terms(J):
    terms = []
    for pos, s in enumerate(J):
        K = tuple(t for t in J if t != s)
        for w in parabolic(J):
            if all(w[t] < w[t+1] for t in K):
                terms.append((K, w, (-1)**pos * parity(w)))
    return tuple(terms)


@lru_cache(None)
def tensor_action(w, power):
    if power == 0:
        return np.ones((1, 1), dtype=np.int64)
    A = np.zeros((N-1, N-1), dtype=np.int64)
    for i in range(N-1):
        if w[i] < N-1:
            A[w[i], i] += 1
        if w[N-1] < N-1:
            A[w[N-1], i] -= 1
    return np.kron(tensor_action(w, power-1), A)


def coboundary(k, power):
    low, high = cells(k), cells(k+1)
    ix = {J: i for i, J in enumerate(low)}
    d = (N-1)**power
    M = np.zeros((len(high)*d, len(low)*d), dtype=np.int64)
    for hi, J in enumerate(high):
        for K, w, sign in boundary_terms(J):
            lo = ix[K]
            M[hi*d:(hi+1)*d, lo*d:(lo+1)*d] += sign*tensor_action(w, power)
    return M


beta = {(): np.ones(1, dtype=np.int64)}
betas = {0: beta}
for power in (1, 2, 3):
    out = {J: np.zeros((N-1)**power, dtype=np.int64) for J in cells(power)}
    d = (N-1)**(power-1)
    for J in out:
        for K, w, sign in boundary_terms(J):
            i = w[N-1]
            if i < N-1:
                out[J][i*d:(i+1)*d] += sign*(tensor_action(w, power-1) @ beta[K])
    beta = out
    betas[power] = beta
M1, M2 = coboundary(1, 3), coboundary(2, 3)
sixq = np.concatenate([-np.kron(np.ones(5, dtype=np.int64), betas[2][J]) for J in cells(2)])
beta3 = np.concatenate([betas[3][J] for J in cells(3)])
assert not np.any(M2 @ M1)
assert np.array_equal(M2 @ sixq, 6*beta3)
print('Salvetti identities and d(6q)=6 beta^3 verified.', flush=True)


# Orlik--Solomon algebra. The chosen NBC basis has distinct larger endpoints.
EDGES = tuple((i, j) for j in range(1, N) for i in range(j))
EDGEIX = {e: i for i, e in enumerate(EDGES)}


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
            ans = {}
            # a_ak a_bk = a_ab a_bk - a_ab a_ak.
            for factor, last in ((1, (b, k)), (-1, (a, k))):
                new = word[:t] + (EDGEIX[(a, b)], EDGEIX[last]) + word[t+2:]
                sign, sorted_word = normal_form(new)
                if sign:
                    for key, value in reduce_sorted(sorted_word).items():
                        ans[key] = ans.get(key, 0) + factor*sign*value
            return {key: value for key, value in ans.items() if value}
    return {word: 1}


def reduce_word(word):
    sign, sorted_word = normal_form(tuple(word))
    return {key: sign*value for key, value in reduce_sorted(sorted_word).items()} if sign else {}


def os_basis(k):
    return tuple(w for w in combinations(range(15), k) if len({EDGES[e][1] for e in w}) == k)


B2, B4 = os_basis(2), os_basis(4)
IX2, IX4 = {w: i for i, w in enumerate(B2)}, {w: i for i, w in enumerate(B4)}
assert (len(B2), len(B4)) == (85, 274)
CUP = np.zeros((274, 85, 85), dtype=np.int64)
for i, x in enumerate(B2):
    for j, y in enumerate(B2):
        for w, c in reduce_word(x+y).items():
            CUP[IX4[w], i, j] += c
assert np.array_equal(CUP, CUP.swapaxes(1, 2))


@lru_cache(None)
def os_action(w):
    A = np.zeros((85, 85), dtype=np.int64)
    for col, word in enumerate(B2):
        new = tuple(EDGEIX[tuple(sorted((w[EDGES[e][0]], w[EDGES[e][1]])))] for e in word)
        for ww, c in reduce_word(new).items():
            A[IX2[ww], col] += c
    return A


# P15 = 15*P, where P is induced by a_e -> a_e-theta/15.
P15 = 15*np.eye(85, dtype=np.int64)
for j, (a, b) in enumerate(B2):
    for e in range(15):
        for sign, f in ((1, b), (-1, a)):
            for word, c in reduce_word((e, f)).items():
                P15[IX2[word], j] -= sign*c
assert np.array_equal(P15 @ P15, 15*P15)
assert int(np.trace(P15)) == 15*71


def hook_product(shape):
    value = 1
    for i, size in enumerate(shape):
        for j in range(size):
            value *= size-j + sum(shape[ii] > j for ii in range(i+1, len(shape)))
    return value


def young_matrix(shape):
    rows, used = [], 0
    for size in shape:
        rows.append(tuple(range(used, used+size)))
        used += size
    cols = [tuple(row[j] for row in rows if len(row) > j) for j in range(shape[0])]
    R = sum((os_action(w) for w in partition_group(rows)), np.zeros((85, 85), dtype=np.int64))
    A = sum((parity(w)*os_action(w) for w in partition_group(cols)), np.zeros((85, 85), dtype=np.int64))
    return R @ A @ P15


def contraction(v):
    # This bound also ensures the following int64 products cannot overflow.
    assert int(abs(v).max()) < 10000
    assert int(abs(CUP).max()) <= 4
    return np.einsum('kij,i->kj', CUP, v, optimize=True)


# Exhaustive rational classification via primitive Young symmetrizers.
# Their images identify the multiplicity spaces, so every irreducible
# invariant subspace gives a projective line in the corresponding image.
expected = {(5, 1): 1, (4, 2): 1, (4, 1, 1): 2, (3, 3): 1, (3, 2, 1): 2}
kept, total = {}, 0
t = sp.Symbol('t')
for shape in partitions(6):
    Y = young_matrix(shape)
    scale = 15*hook_product(shape)
    assert np.array_equal(Y @ Y, scale*Y)
    assert int(np.trace(Y)) % scale == 0
    multiplicity = int(np.trace(Y)) // scale
    assert multiplicity == expected.get(shape, 0)
    piv = pivots_mod(Y)
    assert len(piv) == multiplicity
    total += factorial(6)//hook_product(shape)*multiplicity
    if not multiplicity:
        continue
    vectors = [Y[:, j].copy() for j in piv]
    common = reduce(gcd, (abs(int(x)) for x in np.concatenate(vectors)), 0)
    vectors = [v//common for v in vectors]
    if multiplicity == 1:
        assert np.any(contraction(vectors[0]) @ vectors[0])
        print('Excluded square-zero irreducible', shape, '(nonzero self-square).', flush=True)
        continue
    v1, v2 = vectors
    C1, C2 = contraction(v1), contraction(v2)
    coefficients = [C1 @ v1, C1 @ v2 + C2 @ v1, C2 @ v2]
    polynomial = None
    for aa, bb, cc in zip(*coefficients):
        if not (aa or bb or cc):
            continue
        f = sp.Poly(int(aa)+int(bb)*t+int(cc)*t*t, t)
        polynomial = f if polynomial is None else sp.gcd(polynomial, f)
    roots = sp.solve(polynomial.as_expr(), t)
    assert all(root.is_Rational for root in roots)
    candidates = []
    for root in roots:
        num, den = map(int, sp.fraction(root))
        candidates.append((str(root), den*v1+num*v2))
    if not np.any(coefficients[2]):
        candidates.append(('infinity', v2))
    accepted = []
    for root, v in candidates:
        Cv = contraction(v)
        if all(not np.any(Cv @ (os_action(g) @ v)) for g in PERMS):
            accepted.append(root)
            kept[shape] = v
    assert accepted == {(4, 1, 1): ['-1/2'], (3, 2, 1): ['-1']}[shape]
    print('Square-zero multiplicity lines', shape, 'gcd', polynomial.as_expr(), 'accepted', accepted, flush=True)
assert total == 71

W = np.zeros((85, 15), dtype=np.int64)
for e in range(15):
    for f in range(15):
        for word, c in reduce_word((f, e)).items():
            W[IX2[word], e] += c
source = np.column_stack([W] + [os_action(g) @ kept[shape] for shape in ((4, 1, 1), (3, 2, 1)) for g in PERMS])
S = source[:, pivots_mod(source)]
assert S.shape[1] == 40
left_kernel = sp.Matrix(S.T.tolist()).nullspace()
Q = integral_columns(sp.Matrix.hstack(*left_kernel)).T
assert Q.shape == (45, 85)
assert not np.any(Q @ source)
print('Every invariant square-zero subspace lies in the certified 40-dimensional S.', flush=True)


# Generate all coefficient homomorphisms F:Lambda^2 E -> V.
WEDGE = tuple(combinations(range(15), 2))
WEDGEIX = {pair: i for i, pair in enumerate(WEDGE)}


def edge_action(w, e):
    i, j = EDGES[e]
    return EDGEIX[tuple(sorted((w[i], w[j])))]


def wedge_action(w, pair):
    i, j = [edge_action(w, e) for e in pair]
    return ((i, j), 1) if i < j else ((j, i), -1)


allF = []
for ref, required_rank in (((EDGEIX[(0, 1)], EDGEIX[(0, 2)]), 16), ((EDGEIX[(0, 1)], EDGEIX[(2, 3)]), 13)):
    stabilizer, representatives = [], {}
    for g in PERMS:
        dest, sign = wedge_action(g, ref)
        representatives.setdefault(dest, (g, sign))
        if dest == ref:
            stabilizer.append((g, sign))
    projector = sum((sign*tensor_action(g, 3) for g, sign in stabilizer), np.zeros((D, D), dtype=np.int64))
    assert np.array_equal(projector @ projector, len(stabilizer)*projector)
    exact_rank = int(np.trace(projector)) // len(stabilizer)
    piv = pivots_mod(projector)
    assert len(piv) == exact_rank == required_rank
    for j in piv:
        v = primitive(projector[:, j])
        F = np.zeros((D, 105), dtype=np.int64)
        for dest, (g, sign) in representatives.items():
            F[:, WEDGEIX[dest]] = sign*(tensor_action(g, 3) @ v)
        for i in range(5):
            g = transposition(i)
            for col, pair in enumerate(WEDGE):
                dest, sign = wedge_action(g, pair)
                assert np.array_equal(tensor_action(g, 3) @ F[:, col], sign*F[:, WEDGEIX[dest]])
        allF.append(F)
assert len(allF) == 29


# Negative exterior cup square of c(sigma_i)=e_{i,i+1} in our Salvetti
# orientations (degree-k cells differ from the standard choice by (-1)^k).
def add_wedge(v, e, f, weight):
    if e < f:
        v[WEDGEIX[(e, f)]] += weight
    elif f < e:
        v[WEDGEIX[(f, e)]] -= weight


universal_cups = []
for i, j in cells(2):
    v = np.zeros(105, dtype=np.int64)
    ei, ej = EDGEIX[(i, i+1)], EDGEIX[(j, j+1)]
    if j > i+1:
        add_wedge(v, ei, ej, -2)
    else:
        em = EDGEIX[(i, j+1)]
        add_wedge(v, ei, em, -2)
        add_wedge(v, ei, ej, -2)
        add_wedge(v, em, ej, -2)
    universal_cups.append(v)
universal_cups = np.stack(universal_cups)
cochains = np.stack([(universal_cups @ F.T).ravel() for F in allF], axis=1)
assert not np.any(M2 @ cochains)

# R is OS multiplication Lambda^2 E -> A^2. The restriction of F(c wedge c)
# to the pure braid group is -8 R F^T, which determines its rational class.
R = np.zeros((85, 105), dtype=np.int64)
for col, word in enumerate(WEDGE):
    for w, c in reduce_word(word).items():
        R[IX2[w], col] = c
images = np.stack([R @ F.T for F in allF])
constraints = np.einsum('ab,mbc->acm', Q, images, optimize=True).reshape(-1, 29)
independent_rows = pivots_mod(constraints.T)
small = sp.Matrix(constraints[independent_rows].tolist())
kernel = small.nullspace()
Z = integral_columns(sp.Matrix.hstack(*kernel))
assert len(independent_rows) == 13 and Z.shape == (29, 16)
assert not np.any(constraints @ Z)
# The selected rows are independent over Q (they are independent mod7).
# The 16 independent nullspace columns satisfy every row, so they are the
# complete rational kernel of all constraints, not just the selected rows.
allowed_cups = cochains @ Z
L = np.column_stack([M1, allowed_cups])
assert len(pivots_mod(L)) == 505
print('All rational cohomology classes allowed by S are generated; rank witness 505.', flush=True)


# Exact integral separating functional. Its support uses the C^2 ordering
# specified in the module docstring. It can be verified without saturation,
# Smith normal form, numerical tolerances, or a rational-rank assumption.
SPARSE_LAMBDA = {
    3: -180, 8: -360, 12: 40, 13: 160, 16: 500, 17: -20, 18: -20,
    25: -40, 27: 220, 28: -520, 35: -220, 37: 40, 38: 520, 40: 520,
    42: -520, 50: -40, 53: -160, 58: 360, 63: 180, 65: 20,
    66: -500, 68: 20, 77: -40, 78: 200, 80: 40, 82: -40,
    85: 40, 88: -200, 127: 240, 128: 240, 132: 805, 133: 640,
    136: -1045, 141: -880, 152: 475, 153: 640, 157: 240, 158: 240,
    160: -715, 165: -880, 176: 165, 180: -165, 258: 110, 266: -110,
    278: -110, 290: 110, 326: 110, 330: -110, 384: 55, 396: -55,
    404: -55, 420: 55, 476: 55, 480: -55, 507: -132, 511: 132,
    527: 132, 535: -132, 551: -132, 555: 132, 633: -176, 641: 176,
    653: 176, 665: -176, 701: -176, 705: 176, 759: -88, 771: 88,
    779: 88, 795: -88, 851: -88, 855: 88, 888: -66, 892: 66,
    928: 66, 940: -66, 952: -66, 960: 66, 1014: -66, 1022: 66,
    1054: 66, 1070: -66, 1102: -66, 1110: 66, 1144: -22,
    1148: 22, 1204: 22, 1220: -22, 1228: -22, 1240: 22,
}
lam = np.array([SPARSE_LAMBDA.get(i, 0) for i in range(1250)], dtype=object)
assert not np.any(lam @ L.astype(object))
value = int(lam @ sixq.astype(object))
assert value == 22
print('EXACT CERTIFICATE VERIFIED: lambda L=0; lambda(6q)=22; lambda q=11/3.', flush=True)
print('Therefore q+image_Q(L) has no integral point.', flush=True)
