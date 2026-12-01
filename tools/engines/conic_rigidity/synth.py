#!/usr/bin/env python3
"""Exact rational certificate synthesis. Search exhaustion is never a decision."""
import argparse
import itertools
import json
from fractions import Fraction as F
from pathlib import Path


def rat(x):
    if isinstance(x, bool) or not isinstance(x, (int, str, F)):
        raise ValueError('rational scalar must be an integer or fraction string')
    return F(x)


def mat(a):
    if not isinstance(a, (list, tuple)) or any(not isinstance(row, (list, tuple)) for row in a):
        raise ValueError('a matrix must be an array of row arrays')
    if a and any(len(row) != len(a[0]) for row in a):
        raise ValueError('ragged matrix')
    return [[rat(x) for x in row] for row in a]


def zeros(n, m):
    return [[F(0) for _ in range(m)] for _ in range(n)]


def eye(n):
    return [[F(i == j) for j in range(n)] for i in range(n)]


def tr(a):
    return [list(x) for x in zip(*a)] if a else []


def mm(a, b):
    bt = tr(b)
    return [[sum((x*y for x, y in zip(row, col)), F(0)) for col in bt] for row in a]


def dot(a, b):
    return sum((x*y for x, y in zip(a, b)), F(0))


def quad(a, v):
    return dot(v, [dot(row, v) for row in a])


def inner(a, b):
    return sum((dot(x, y) for x, y in zip(a, b)), F(0))


def lincomb(coeff, matrices, n):
    return [[sum((c*a[i][j] for c, a in zip(coeff, matrices)), F(0))
             for j in range(n)] for i in range(n)]


def rref(a, ncols=None):
    a = mat(a)
    n = len(a[0]) if a else (ncols or 0)
    pivots = []
    row = 0
    for col in range(n):
        p = next((i for i in range(row, len(a)) if a[i][col]), None)
        if p is None:
            continue
        a[row], a[p] = a[p], a[row]
        scale = a[row][col]
        a[row] = [x/scale for x in a[row]]
        for i in range(len(a)):
            if i != row and a[i][col]:
                scale = a[i][col]
                a[i] = [x-scale*y for x, y in zip(a[i], a[row])]
        pivots.append(col)
        row += 1
        if row == len(a):
            break
    return a, pivots


def rank(a):
    return len(rref(a)[1])


def null(a, ncols=None):
    rr, pivots = rref(a, ncols)
    n = len(a[0]) if a else (ncols or 0)
    answer = []
    for j in range(n):
        if j not in pivots:
            v = [F(int(i == j)) for i in range(n)]
            for i, p in enumerate(pivots):
                v[p] = -rr[i][j]
            answer.append(v)
    return answer


def determinant(a):
    a = mat(a)
    n = len(a)
    result = F(1)
    for j in range(n):
        k = next((k for k in range(j, n) if a[k][j]), None)
        if k is None:
            return F(0)
        if k != j:
            a[j], a[k] = a[k], a[j]
            result = -result
        pivot = a[j][j]
        result *= pivot
        for k in range(j+1, n):
            q = a[k][j]/pivot
            for l in range(j+1, n):
                a[k][l] -= q*a[j][l]
    return result


def inverse(a):
    n = len(a)
    rr, pivots = rref([row+unit for row, unit in zip(mat(a), eye(n))])
    if pivots[:n] != list(range(n)):
        raise ValueError('singular inverse')
    return [row[n:] for row in rr]


def ldl(a):
    a = mat(a)
    n = len(a)
    if any(len(row) != n for row in a) or a != tr(a):
        raise ValueError('LDL needs a symmetric square matrix')
    perm, L, blocks = list(range(n)), eye(n), []
    counts = [0, 0, 0]
    k = 0

    def swap(i, j, stage):
        if i == j:
            return
        a[i], a[j] = a[j], a[i]
        for row in a:
            row[i], row[j] = row[j], row[i]
        perm[i], perm[j] = perm[j], perm[i]
        for c in range(stage):
            L[i][c], L[j][c] = L[j][c], L[i][c]

    while k < n:
        p = next((i for i in range(k, n) if a[i][i]), None)
        if p is not None:
            swap(k, p, k)
            size = 1
            B = [[a[k][k]]]
            inv = [[1/a[k][k]]]
            counts[0 if a[k][k] > 0 else 1] += 1
        else:
            ij = next(((i, j) for i in range(k, n) for j in range(i+1, n) if a[i][j]), None)
            if ij is None:
                for _ in range(k, n):
                    blocks.append([[F(0)]])
                    counts[2] += 1
                break
            i, j = ij
            swap(k, i, k)
            swap(k+1, j, k)
            size = 2
            b = a[k][k+1]
            B = [[F(0), b], [b, F(0)]]
            inv = [[F(0), 1/b], [1/b, F(0)]]
            counts[0] += 1
            counts[1] += 1
        blocks.append(B)
        for i in range(k+size, n):
            for j in range(size):
                L[i][k+j] = sum((a[i][k+h]*inv[h][j] for h in range(size)), F(0))
        for i in range(k+size, n):
            for j in range(k+size, n):
                a[i][j] -= sum((L[i][k+h]*B[h][l]*L[j][k+l]
                               for h in range(size) for l in range(size)), F(0))
        k += size
    return {'perm': perm, 'L': L, 'blocks': blocks, 'inertia': counts}


def negative_vector(factor):
    n = len(factor['perm'])
    w = [F(0)]*n
    k = 0
    for b in factor['blocks']:
        if len(b) == 1 and b[0][0] < 0:
            w[k] = 1
            break
        if len(b) == 2:
            w[k], w[k+1] = F(1), F(-1 if b[0][1] > 0 else 1)
            break
        k += len(b)
    z = [dot(row, w) for row in inverse(tr(factor['L']))]
    v = [F(0)]*n
    for i, p in enumerate(factor['perm']):
        v[p] = z[i]
    return v


def squared_distances(points):
    p = mat(points)
    return [[sum(((x-y)**2 for x, y in zip(a, b)), F(0)) for b in p] for a in p]


def schoenberg(d):
    n = len(d)
    J = [[F(int(i == j))-F(1, n) for j in range(n)] for i in range(n)]
    return [[-x/2 for x in row] for row in mm(mm(J, d), J)]


def edm(inp):
    if 'target_dimension' in inp and (type(inp['target_dimension']) is not int or inp['target_dimension'] < 0):
        raise ValueError('target dimension must be a nonnegative integer')
    d = mat(inp['D'])
    n = len(d)
    if n < 1 or any(len(row) != n for row in d) or d != tr(d):
        raise ValueError('invalid distance matrix shape or symmetry')
    if any(d[i][i] for i in range(n)) or any(x < 0 for row in d for x in row):
        raise ValueError('squared distances must be nonnegative and hollow')
    g = schoenberg(d)
    f = ldl(g)
    r = f['inertia'][0]+f['inertia'][1]
    psd = f['inertia'][1] == 0
    cm = [[F(0)]+[F(1)]*n]+[[F(1)]+row for row in d]
    c = {'gram': g, 'factor': f, 'kernel': null(g), 'rank': r,
         'euclidean': psd, 'min_dimension': r if psd else None,
         'cayley_menger': determinant(cm)}
    if not psd:
        v = negative_vector(f)
        avg = sum(v)/n
        c['negative_vector'] = [x-avg for x in v]
    else:
        diag = [b[0][0] for b in f['blocks']]
        ix = [i for i in range(n) if diag[i] > 0]
        W = zeros(n, len(ix))
        for i, p in enumerate(f['perm']):
            W[p] = [f['L'][i][j] for j in ix]
        c['embedding'] = {'W': W, 'radicands': [diag[i] for i in ix]}
    return c


def candidates(dim, bound=1):
    seen = set()
    for support_size in (1, 2):
        for support in itertools.combinations(range(dim), support_size):
            for signs in itertools.product((1, -1), repeat=support_size):
                v = tuple(signs[support.index(i)] if i in support else 0 for i in range(dim))
                if v not in seen:
                    seen.add(v)
                    yield list(map(F, v))
    if dim <= 10:
        for v in itertools.product(range(-bound, bound+1), repeat=dim):
            if any(v) and v not in seen:
                yield list(map(F, v))


def equality_cone(A):
    n = len(A[0])
    pairs = [(i, j) for i in range(n) for j in range(i, n)]
    rows = [[a[i][j] for i, j in pairs] for a in A[1:]]
    basis = null(rows, len(pairs))
    B = []
    for v in basis:
        b = zeros(n, n)
        for x, (i, j) in zip(v, pairs):
            b[i][j] = b[j][i] = x if i == j else x/2
        B.append(b)
    return B, [inner(b, A[0]) for b in B]


def validate_curve(A, curve):
    def poly(p):
        if type(p) is not dict:
            raise ValueError('Laurent polynomial must be an exponent map')
        result = {}
        for exponent, coefficient in p.items():
            if type(exponent) is not str or str(int(exponent)) != exponent:
                raise ValueError('invalid Laurent exponent')
            q = rat(coefficient)
            if not q:
                raise ValueError('zero Laurent coefficient')
            result[int(exponent)] = q
        return result

    def add_to(result, exponent, q):
        result[exponent] = result.get(exponent, F(0))+q
        if not result[exponent]:
            del result[exponent]

    if type(curve) is not dict or type(curve.get('x')) is not list or type(curve.get('factor')) is not list:
        raise ValueError('invalid Laurent curve')
    x = [poly(p) for p in curve['x']]
    raw = curve['factor']
    n = len(A[0])
    if len(x) != len(A)-1 or len(raw) != n or any(type(row) is not list for row in raw):
        raise ValueError('Laurent curve dimensions')
    if any(len(row) != len(raw[0]) for row in raw):
        raise ValueError('ragged Laurent factor')
    W = [[poly(p) for p in row] for row in raw]
    for i in range(n):
        for j in range(n):
            r = {}
            for a,b in zip(W[i],W[j]):
                for e,c in a.items():
                    for f,d in b.items():
                        add_to(r,e+f,c*d)
            add_to(r,0,-A[0][i][j])
            for a,p in zip(A[1:],x):
                for e,c in p.items():
                    add_to(r,e,-a[i][j]*c)
            if any(e >= 0 for e in r):
                raise ValueError('Laurent PSD approximation has a nondecaying residual')


def lmi(inp):
    if type(inp['A']) is not list or not inp['A']:
        raise ValueError('pencil needs a nonempty matrix array')
    A = [mat(a) for a in inp['A']]
    n, k = len(A[0]), len(A)-1
    if n < 1 or any(len(a) != n or any(len(row) != n for row in a) or a != tr(a) for a in A):
        raise ValueError('invalid pencil')
    if 'curve' in inp:
        validate_curve(A,inp['curve'])
    points = [[rat(x) for x in inp['point']]] if 'point' in inp else [[F(0)]*k]
    for p in points:
        if len(p) != k:
            raise ValueError('point dimension')
        X = lincomb([F(1)]+p, A, n)
        f = ldl(X)
        if f['inertia'][1] == 0:
            return {'status': 'strict' if f['inertia'][2] == 0 else 'boundary',
                    'point': p, 'matrix': X, 'factor': f, 'kernel': null(X)}
    B, b = equality_cone(A)
    U, steps = eye(n), []
    f0 = ldl(A[0])
    if f0['inertia'][1]:
        v = negative_vector(f0)
        Y = [[x*y for y in v] for x in v]
        if all(inner(a, Y) == 0 for a in A[1:]):
            pairing = [[inner(a, q) for q in B] for a in B]
            rhs = [inner(a, Y) for a in B]
            y = [dot(row, rhs) for row in inverse(pairing)]
            return {'status': 'strong', 'B': B, 'b': b, 'steps': [],
                    'final': {'y': y, 'Y': Y, 'factor': ldl(Y)}}
    bound = inp.get('search_bound', 1)
    if type(bound) is not int or bound < 1:
        raise ValueError('search_bound must be a positive integer')
    for stage in range(n+1):
        dim = len(U[0]) if U else 0
        red = [mm(mm(tr(U), a), U) for a in B]
        for y in candidates(len(b), bound):
            if dot(y, b) >= 0:
                continue
            Y = lincomb(y, red, dim)
            f = ldl(Y)
            if f['inertia'][1] == 0:
                c = {'status': 'strong' if not steps else 'infeasible', 'B': B, 'b': b,
                     'steps': steps, 'final': {'y': y, 'Y': Y, 'factor': f}}
                if 'curve' in inp:
                    c['curve'] = inp['curve']
                    c['status'] = 'weak'
                return c
        homogeneous = null([b], len(b))
        reduced = False
        for coeff in candidates(len(homogeneous), bound):
            y = [sum((a*v[j] for a, v in zip(coeff, homogeneous)), F(0)) for j in range(len(b))]
            Y = lincomb(y, red, dim)
            f = ldl(Y)
            if f['inertia'][1] or not f['inertia'][0]:
                continue
            basis = null(Y)
            V = tr(basis) if basis else [[] for _ in range(dim)]
            steps.append({'y': y, 'Y': Y, 'factor': f, 'V': V})
            U = mm(U, V)
            reduced = True
            break
        if not reduced:
            raise ValueError('no certificate found within rational search bounds; feasibility is undecided')
    raise ValueError('facial dimension bound exceeded')


def rigidity_matrix(p, edges):
    n, d = len(p), len(p[0])
    R = []
    for i, j in edges:
        row = [F(0)]*(n*d)
        for a in range(d):
            row[d*i+a] = p[i][a]-p[j][a]
            row[d*j+a] = -row[d*i+a]
        R.append(row)
    return R


def trivial_motions(p):
    n, d = len(p), len(p[0])
    motions = [[F(a == j) for _ in range(n) for a in range(d)] for j in range(d)]
    for a in range(d):
        for b in range(a+1, d):
            v = [F(0)]*(n*d)
            for i in range(n):
                v[d*i+a] = -p[i][b]
                v[d*i+b] = p[i][a]
            motions.append(v)
    return motions


def conic_rows(p, edges):
    d = len(p[0])
    rows = []
    for i, j in edges:
        v = [p[i][a]-p[j][a] for a in range(d)]
        rows.append([v[a]*v[b]*(1 if a == b else 2) for a in range(d) for b in range(a, d)])
    return rows


def laman(n, edges):
    if len(edges) != 2*n-3:
        return False
    for k in range(2, n+1):
        for vertices in itertools.combinations(range(n), k):
            S = set(vertices)
            if sum(i in S and j in S for i, j in edges) > 2*k-3:
                return False
    return True


def stress_matrix(n, edges, weights):
    O = zeros(n, n)
    for (i, j), w in zip(edges, weights):
        O[i][j] -= w
        O[j][i] -= w
        O[i][i] += w
        O[j][j] += w
    return O


def charpoly(a):
    n = len(a)
    B = eye(n)
    coeffs = [F(1)]
    for k in range(1, n+1):
        B = mm(a, B)
        c = -sum(B[i][i] for i in range(n))/k
        coeffs.append(c)
        for i in range(n):
            B[i][i] += c
    return coeffs


def rigidity(inp):
    p = mat(inp['points'])
    edges = inp['edges']
    n, d = len(p), len(p[0]) if p else 0
    if d not in (2, 3) or any(len(row) != d for row in p) or n < d+1:
        raise ValueError('dimension or point count')
    if len({tuple(x) for x in p}) != n:
        raise ValueError('vertices must have distinct positions')
    if type(edges) is not list or any(type(e) is not list or len(e) != 2 or
                                    any(type(i) is not int for i in e) for e in edges):
        raise ValueError('edges must be pairs of integer indices')
    if any(not (0 <= i < j < n) for i, j in edges) or len(set(map(tuple, edges))) != len(edges):
        raise ValueError('invalid edges')
    affine = rank([[p[i][a]-p[0][a] for a in range(d)] for i in range(1, n)])
    if affine != d:
        raise ValueError('full affine span required; change ambient dimension first')
    R = rigidity_matrix(p, edges)
    T = trivial_motions(p)
    right, left = null(R, n*d), null(tr(R), len(edges))
    conic = rank(conic_rows(p, edges))
    c = {'R': R, 'rank': rank(R), 'right_kernel': right, 'left_kernel': left,
         'trivial': T, 'flexes': null(R+T, n*d), 'affine_rank': affine,
         'conic_rank': conic, 'laman': laman(n, edges) if d == 2 else None}
    weights = [rat(x) for x in inp['stress_weights']] if 'stress_weights' in inp else None
    if weights is None and left:
        best = None
        for coeff in candidates(len(left)):
            w = [sum((a*v[j] for a, v in zip(coeff, left)), F(0)) for j in range(len(edges))]
            O = stress_matrix(n, edges, w)
            f = ldl(O)
            if best is None:
                best = w
            if f['inertia'][1] == 0 and f['inertia'][0] == n-d-1:
                best = w
                break
        weights = best
    if weights is not None:
        if len(weights) != len(edges) or any(dot(row, weights) for row in tr(R)):
            raise ValueError('supplied weights are not an equilibrium stress')
        O = stress_matrix(n, edges, weights)
        f = ldl(O)
        c['stress'] = {'weights': weights, 'omega': O, 'factor': f, 'kernel': null(O),
                       'charpoly': charpoly(O), 'universal': f['inertia'][1] == 0 and
                       f['inertia'][0] == n-d-1 and conic == d*(d+1)//2}
    if 'alternate' in inp:
        alt = mat(inp['alternate'])
        if len(alt) != n or any(len(row) != d for row in alt):
            raise ValueError('alternate coordinates have wrong shape')
        old, new = squared_distances(p), squared_distances(alt)
        if any(old[i][j] != new[i][j] for i,j in edges) or old == new:
            raise ValueError('alternate must preserve edges and change a nonedge distance')
        c['alternate'] = alt
    return c


def encode(x):
    if isinstance(x, F):
        return str(x)
    if isinstance(x, dict):
        return {k: encode(v) for k, v in x.items()}
    if isinstance(x, (tuple, list)):
        return [encode(v) for v in x]
    return x


def synthesize(source):
    result = []
    for case in source['cases']:
        kind = case['kind']
        if kind not in ('edm', 'lmi', 'rigidity'):
            raise ValueError('unknown kind')
        c = {k: v for k, v in case.items() if k != 'certificate'}
        c['certificate'] = globals()[kind](case['input'])
        result.append(c)
    return encode({'schema': 'q86-v1', 'cases': result})


def parse_json(text):
    def reject(value):
        raise ValueError('noninteger JSON numeric value forbidden: '+value)

    def unique(pairs):
        result={}
        for key,value in pairs:
            if key in result:
                raise ValueError('duplicate JSON key: '+key)
            result[key]=value
        return result
    return json.loads(text,parse_float=reject,parse_constant=reject,object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    source = parse_json(args.input.read_text())
    result = synthesize(source)
    args.output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'written': str(args.output), 'cases': len(result['cases'])}))


if __name__ == '__main__':
    main()
