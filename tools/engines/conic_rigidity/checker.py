#!/usr/bin/env python3
"""Standalone exact verifier for q86-v1 certificates.

Only Python's standard library is used.  Rational arithmetic, Gaussian rank,
determinants, inertia checks, Laurent identities, and characteristic-polynomial
interpolation are implemented here without importing the synthesizer.
Run: python3 -I checker.py bundle.json
"""

import itertools
import json
import re
import sys
from fractions import Fraction


class InvalidCertificate(ValueError):
    """The input or a certificate does not satisfy the declared schema."""


def require(condition, message):
    if not condition:
        raise InvalidCertificate(message)


def mapping(value, where):
    require(type(value) is dict, where + ': expected a JSON object')
    return value


def array(value, where):
    require(type(value) is list, where + ': expected an array')
    return value


def field(value, name, where):
    mapping(value, where)
    require(name in value, where + ': missing ' + name)
    return value[name]


def integer(value, where, minimum=None):
    require(type(value) is int, where + ': expected an integer, not a boolean')
    require(minimum is None or value >= minimum, where + ': integer is below its minimum')
    return value


def boolean(value, where):
    require(type(value) is bool, where + ': expected a boolean')
    return value


def rational(value, where, source=False):
    require(type(value) is str or (source and type(value) is int),
            where + ': expected an exact rational string' + (' or source integer' if source else ''))
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise InvalidCertificate(where + ': invalid rational') from error


def vector(value, length, where, source=False):
    array(value, where)
    require(len(value) == length, where + ': wrong vector length')
    return [rational(x, where + '[' + str(i) + ']', source) for i, x in enumerate(value)]


def matrix(value, where, rows=None, columns=None, source=False):
    array(value, where)
    if rows is None:
        rows = len(value)
    require(len(value) == rows, where + ': wrong row count')
    if columns is None:
        columns = len(array(value[0], where + '[0]')) if rows else 0
    return [vector(row, columns, where + '[' + str(i) + ']', source) for i, row in enumerate(value)]


def symmetric(value, where, dimension=None, source=False):
    array(value, where)
    n = len(value) if dimension is None else dimension
    result = matrix(value, where, n, n, source)
    require(all(result[i][j] == result[j][i] for i in range(n) for j in range(i)),
            where + ': matrix is not symmetric')
    return result


def zero_matrix(rows, columns):
    return [[Fraction(0) for unused in range(columns)] for unused in range(rows)]


def identity(n):
    return [[Fraction(int(i == j)) for j in range(n)] for i in range(n)]


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def transpose(a, columns=None):
    n = len(a[0]) if a else (0 if columns is None else columns)
    return [[row[j] for row in a] for j in range(n)]


def multiply(a, b, columns=None):
    bt = transpose(b, columns)
    return [[dot(row, col) for col in bt] for row in a]


def gaussian_rank(a):
    """Fraction Gaussian elimination; the certificate supplies no pivots."""
    if not a:
        return 0
    work = [row[:] for row in a]
    rows, columns = len(work), len(work[0])
    pivot_row = 0
    for col in range(columns):
        pivot = next((i for i in range(pivot_row, rows) if work[i][col] != 0), None)
        if pivot is None:
            continue
        work[pivot_row], work[pivot] = work[pivot], work[pivot_row]
        divisor = work[pivot_row][col]
        work[pivot_row] = [x / divisor for x in work[pivot_row]]
        for i in range(pivot_row + 1, rows):
            scale = work[i][col]
            if scale:
                work[i] = [x - scale * y for x, y in zip(work[i], work[pivot_row])]
        pivot_row += 1
        if pivot_row == rows:
            break
    return pivot_row


def determinant(a):
    n = len(a)
    work = [row[:] for row in a]
    result = Fraction(1)
    for col in range(n):
        pivot = next((i for i in range(col, n) if work[i][col]), None)
        if pivot is None:
            return Fraction(0)
        if pivot != col:
            work[col], work[pivot] = work[pivot], work[col]
            result = -result
        value = work[col][col]
        result *= value
        for i in range(col + 1, n):
            scale = work[i][col] / value
            for j in range(col + 1, n):
                work[i][j] -= scale * work[col][j]
            work[i][col] = Fraction(0)
    return result


def pairing(a, b):
    return sum((dot(x, y) for x, y in zip(a, b)), Fraction(0))


def upper_entries(a):
    return [a[i][j] for i in range(len(a)) for j in range(i, len(a))]


def linear_combination(coefficients, matrices, n):
    result = zero_matrix(n, n)
    for coefficient, a in zip(coefficients, matrices):
        for i in range(n):
            for j in range(n):
                result[i][j] += coefficient * a[i][j]
    return result


def check_kernel(a, value, n, where):
    array(value, where)
    vectors = [vector(v, n, where + '[' + str(i) + ']') for i, v in enumerate(value)]
    expected = n - gaussian_rank(a)
    require(len(vectors) == expected, where + ': wrong kernel dimension')
    require(gaussian_rank(vectors) == expected, where + ': dependent kernel vectors')
    require(all(dot(row, v) == 0 for row in a for v in vectors),
            where + ': a proposed kernel vector is not annihilated')
    return vectors


def block_inertia(block):
    if len(block) == 1:
        value = block[0][0]
        return [int(value > 0), int(value < 0), int(value == 0)]
    a, b, c = block[0][0], block[0][1], block[1][1]
    det = a * c - b * b
    if det < 0:
        return [1, 1, 0]
    trace = a + c
    if det > 0:
        require(trace != 0, 'factor: impossible symmetric block signs')
        return [2, 0, 0] if trace > 0 else [0, 2, 0]
    if a == b == c == 0:
        return [0, 0, 2]
    require(trace != 0, 'factor: singular nonzero symmetric block has zero trace')
    return [1, 0, 1] if trace > 0 else [0, 1, 1]


def check_factor(a, value, where):
    """Verify permutation congruence, then count signs of the rational blocks.

    LDL entries are congruence pivots. They are not claimed to be eigenvalues.
    """
    mapping(value, where)
    n = len(a)
    raw_perm = array(field(value, 'perm', where), where + '.perm')
    perm = [integer(x, where + '.perm', 0) for x in raw_perm]
    require(sorted(perm) == list(range(n)), where + ': permutation is not a bijection')
    lower = matrix(field(value, 'L', where), where + '.L', n, n)
    require(all(lower[i][i] == 1 for i in range(n)), where + ': L is not unit triangular')
    require(all(lower[i][j] == 0 for i in range(n) for j in range(i + 1, n)),
            where + ': L has a nonzero entry above the diagonal')
    diagonal = zero_matrix(n, n)
    signs = [0, 0, 0]
    position = 0
    for i, raw_block in enumerate(array(field(value, 'blocks', where), where + '.blocks')):
        block = symmetric(raw_block, where + '.blocks[' + str(i) + ']')
        size = len(block)
        require(size in (1, 2), where + ': each block must have size one or two')
        require(position + size <= n, where + ': blocks exceed matrix dimension')
        for row in range(size):
            for col in range(size):
                diagonal[position + row][position + col] = block[row][col]
        signs = [x + y for x, y in zip(signs, block_inertia(block))]
        position += size
    require(position == n, where + ': blocks do not cover matrix dimension')
    claimed = array(field(value, 'inertia', where), where + '.inertia')
    require(len(claimed) == 3, where + ': inertia must have three entries')
    claimed = [integer(x, where + '.inertia', 0) for x in claimed]
    require(claimed == signs, where + ': claimed inertia disagrees with block signs')
    reconstructed = multiply(multiply(lower, diagonal), transpose(lower))
    permuted = [[a[i][j] for j in perm] for i in perm]
    require(reconstructed == permuted, where + ': LDL congruence identity fails')
    require(gaussian_rank(a) == signs[0] + signs[1], where + ': rank disagrees with inertia')
    return signs


def check_edm(source, certificate, where):
    distances = symmetric(field(source, 'D', where + '.input'), where + '.input.D', source=True)
    n = len(distances)
    require(n >= 1, where + ': EDM input must have at least one point')
    require(all(distances[i][i] == 0 for i in range(n)), where + ': distances are not hollow')
    require(all(x >= 0 for row in distances for x in row), where + ': a squared distance is negative')
    if 'target_dimension' in source:
        integer(source['target_dimension'], where + '.input.target_dimension', 0)
    row_means = [sum(row, Fraction(0)) / n for row in distances]
    grand_mean = sum(row_means, Fraction(0)) / n
    gram = [[-(distances[i][j] - row_means[i] - row_means[j] + grand_mean) / 2
             for j in range(n)] for i in range(n)]
    submitted = symmetric(field(certificate, 'gram', where), where + '.gram', n)
    require(submitted == gram, where + ': centered Gram matrix is not -JDJ/2')
    inertia = check_factor(gram, field(certificate, 'factor', where), where + '.factor')
    rank = gaussian_rank(gram)
    require(integer(field(certificate, 'rank', where), where + '.rank', 0) == rank,
            where + ': claimed Gram rank is wrong')
    check_kernel(gram, field(certificate, 'kernel', where), n, where + '.kernel')
    euclidean = inertia[1] == 0
    require(boolean(field(certificate, 'euclidean', where), where + '.euclidean') == euclidean,
            where + ': Euclidean classification disagrees with inertia')
    minimum = field(certificate, 'min_dimension', where)
    if euclidean:
        require(integer(minimum, where + '.min_dimension', 0) == rank,
                where + ': minimal Euclidean dimension disagrees with Gram rank')
        require('embedding' in certificate, where + ': a Euclidean certificate requires an embedding')
    else:
        require(minimum is None, where + ': a non-Euclidean certificate must have null minimal dimension')
        require('negative_vector' in certificate, where + ': a non-Euclidean certificate needs an obstruction')
    if 'embedding' in certificate:
        embedding = mapping(certificate['embedding'], where + '.embedding')
        weights = vector(field(embedding, 'radicands', where), rank, where + '.embedding.radicands')
        require(all(q > 0 for q in weights), where + ': embedding radicands are not positive')
        w = matrix(field(embedding, 'W', where), where + '.embedding.W', n, rank)
        rebuilt = [[sum((w[i][k] * weights[k] * w[j][k] for k in range(rank)), Fraction(0))
                    for j in range(n)] for i in range(n)]
        require(rebuilt == gram, where + ': embedding does not factor the Gram matrix')
        require(gaussian_rank(w) == rank, where + ': embedding columns are dependent')
    if 'negative_vector' in certificate:
        v = vector(certificate['negative_vector'], n, where + '.negative_vector')
        require(any(v) and sum(v, Fraction(0)) == 0, where + ': obstruction is zero or not centered')
        require(sum((v[i] * dot(gram[i], v) for i in range(n)), Fraction(0)) < 0,
                where + ': obstruction has no negative Gram quadratic form')
    bordered = [[Fraction(0)] + [Fraction(1)] * n]
    bordered.extend([[Fraction(1)] + row[:] for row in distances])
    cayley = determinant(bordered)
    require(rational(field(certificate, 'cayley_menger', where), where + '.cayley_menger') == cayley,
            where + ': full Cayley-Menger determinant is wrong')
    return {'rank': rank, 'inertia': inertia, 'euclidean': euclidean,
            'min_dimension': rank if euclidean else None, 'cayley_menger': str(cayley)}


def laurent(value, where, source=False):
    mapping(value, where)
    result = {}
    for exponent, coefficient in value.items():
        require(type(exponent) is str and re.fullmatch(r'-?(0|[1-9][0-9]*)', exponent) is not None,
                where + ': Laurent exponent is not an integer string')
        power = int(exponent)
        require(str(power) == exponent, where + ': Laurent exponent is not canonical')
        q = rational(coefficient, where + '[' + exponent + ']', source)
        require(q != 0, where + ': a Laurent coefficient must be nonzero')
        result[power] = q
    return result


def polynomial_add(a, b, scale=Fraction(1)):
    result = a.copy()
    for exponent, coefficient in b.items():
        result[exponent] = result.get(exponent, Fraction(0)) + scale * coefficient
        if result[exponent] == 0:
            del result[exponent]
    return result


def polynomial_multiply(a, b):
    result = {}
    for ea, ca in a.items():
        for eb, cb in b.items():
            exponent = ea + eb
            result[exponent] = result.get(exponent, Fraction(0)) + ca * cb
    return {exponent: coefficient for exponent, coefficient in result.items() if coefficient}


def parse_curve(value, m, k, where, source=False):
    mapping(value, where)
    raw_x = array(field(value, 'x', where), where + '.x')
    require(len(raw_x) == k, where + ': wrong number of Laurent coordinates')
    x = [laurent(p, where + '.x[' + str(i) + ']', source) for i, p in enumerate(raw_x)]
    raw_factor = array(field(value, 'factor', where), where + '.factor')
    require(len(raw_factor) == m, where + ': wrong Laurent factor row count')
    columns = len(array(raw_factor[0], where + '.factor[0]')) if m else 0
    factor = []
    for i, row in enumerate(raw_factor):
        array(row, where + '.factor[' + str(i) + ']')
        require(len(row) == columns, where + ': ragged Laurent factor')
        factor.append([laurent(p, where + '.factor[' + str(i) + '][' + str(j) + ']', source)
                       for j, p in enumerate(row)])
    return x, factor


def check_curve(pencil, curve, where):
    x, factor = curve
    m = len(pencil[0])
    columns = len(factor[0])
    for i in range(m):
        for j in range(m):
            residual = {}
            for col in range(columns):
                residual = polynomial_add(residual, polynomial_multiply(factor[i][col], factor[j][col]))
            if pencil[0][i][j]:
                residual = polynomial_add(residual, {0: pencil[0][i][j]}, Fraction(-1))
            for direction, coordinate in zip(pencil[1:], x):
                residual = polynomial_add(residual, coordinate, -direction[i][j])
            require(all(exponent < 0 for exponent in residual),
                    where + ': Z(t)-A(x(t)) has a nondecaying Laurent coefficient at entry '
                    + str(i) + ',' + str(j))


def check_lmi(source, certificate, where):
    raw_pencil = array(field(source, 'A', where + '.input'), where + '.input.A')
    require(len(raw_pencil) >= 1, where + ': affine pencil needs A0')
    first = symmetric(raw_pencil[0], where + '.input.A[0]', source=True)
    m, k = len(first), len(raw_pencil) - 1
    require(m >= 1, where + ': matrix dimension must be positive')
    pencil = [first] + [symmetric(a, where + '.input.A[' + str(i) + ']', m, True)
                        for i, a in enumerate(raw_pencil[1:], 1)]
    hint_point = vector(source['point'], k, where + '.input.point', True) if 'point' in source else None
    hint_curve = parse_curve(source['curve'], m, k, where + '.input.curve', True) if 'curve' in source else None
    curve = parse_curve(certificate['curve'], m, k, where + '.curve') if 'curve' in certificate else None
    if curve is not None:
        require(hint_curve is None or hint_curve == curve, where + ': certificate curve differs from input curve')
        check_curve(pencil, curve, where + '.curve')
    status = field(certificate, 'status', where)
    require(type(status) is str and status in ('strict', 'boundary', 'strong', 'weak', 'infeasible'),
            where + ': unrecognized LMI status')
    if status in ('strict', 'boundary'):
        point = vector(field(certificate, 'point', where), k, where + '.point')
        require(hint_point is None or point == hint_point, where + ': certificate point differs from input point')
        evaluated = linear_combination([Fraction(1)] + point, pencil, m)
        submitted = symmetric(field(certificate, 'matrix', where), where + '.matrix', m)
        require(submitted == evaluated, where + ': evaluated affine pencil is wrong')
        inertia = check_factor(evaluated, field(certificate, 'factor', where), where + '.factor')
        require(inertia[1] == 0, where + ': feasible witness is not PSD')
        require((inertia[0] == m) == (status == 'strict'), where + ': strict/boundary classification is wrong')
        check_kernel(evaluated, field(certificate, 'kernel', where), m, where + '.kernel')
        return {'status': status, 'face_dimensions': [m]}
    raw_bmatrices = array(field(certificate, 'B', where), where + '.B')
    bmatrices = [symmetric(a, where + '.B[' + str(i) + ']', m) for i, a in enumerate(raw_bmatrices)]
    p = len(bmatrices)
    expected = m * (m + 1) // 2 - gaussian_rank([upper_entries(a) for a in pencil[1:]])
    require(p == expected, where + ': annihilator basis has the wrong cardinality')
    require(gaussian_rank([upper_entries(a) for a in bmatrices]) == p, where + ': annihilator basis is dependent')
    require(all(pairing(b, a) == 0 for b in bmatrices for a in pencil[1:]),
            where + ': B does not annihilate every affine direction')
    b = vector(field(certificate, 'b', where), p, where + '.b')
    require(b == [pairing(a, first) for a in bmatrices], where + ': equality right hand side is wrong')
    steps = array(field(certificate, 'steps', where), where + '.steps')
    require(status != 'strong' or len(steps) == 0, where + ': strong status requires a separation on the original cone')
    require(status != 'weak' or curve is not None, where + ': weak status requires a symbolic approach curve')
    u = identity(m)
    dimension = m
    face_dimensions = [m]
    sequence = steps + [field(certificate, 'final', where)]
    for index, step in enumerate(sequence):
        terminal = index == len(steps)
        label = where + ('.final' if terminal else '.steps[' + str(index) + ']')
        mapping(step, label)
        y = vector(field(step, 'y', label), p, label + '.y')
        compressed = [multiply(multiply(transpose(u), a), u, dimension) for a in bmatrices]
        expected_y = linear_combination(y, compressed, dimension)
        submitted_y = symmetric(field(step, 'Y', label), label + '.Y', dimension)
        require(submitted_y == expected_y, label + ': exposing matrix does not equal the compressed constraint combination')
        inertia = check_factor(submitted_y, field(step, 'factor', label), label + '.factor')
        require(inertia[1] == 0, label + ': exposing/separating matrix is not PSD')
        if terminal:
            require(dot(y, b) < 0, label + ': final separator has no strict negative right hand side')
        else:
            require(dot(y, b) == 0, label + ': face reduction has a nonzero right hand side')
            require(inertia[0] > 0, label + ': face reduction matrix is zero')
            v = matrix(field(step, 'V', label), label + '.V', rows=dimension)
            next_dimension = len(v[0]) if dimension else 0
            require(next_dimension < dimension, label + ': face dimension does not decrease')
            raw_vectors = [[str(q) for q in column] for column in transpose(v, next_dimension)]
            check_kernel(submitted_y, raw_vectors, dimension, label + '.V columns')
            u = multiply(u, v, next_dimension)
            dimension = next_dimension
            face_dimensions.append(dimension)
    return {'status': status, 'face_dimensions': face_dimensions}


def characteristic_polynomial(a):
    """Recover det(lambda I-A) by exact interpolation at 0,...,n.

    Forward differences multiply the polynomial binomial(lambda,k). This uses
    only the independent rational determinant implementation above.
    """
    n = len(a)
    differences = [determinant([[Fraction(x if i == j else 0) - a[i][j]
                                 for j in range(n)] for i in range(n)]) for x in range(n + 1)]
    result = [Fraction(0)] * (n + 1)
    basis = [Fraction(1)]
    for k in range(n + 1):
        for degree, coefficient in enumerate(basis):
            result[degree] += differences[0] * coefficient
        differences = [differences[i + 1] - differences[i] for i in range(len(differences) - 1)]
        if k < n:
            updated = [Fraction(0)] * (len(basis) + 1)
            for degree, coefficient in enumerate(basis):
                updated[degree] -= coefficient * k / (k + 1)
                updated[degree + 1] += coefficient / (k + 1)
            basis = updated
    return list(reversed(result))


def squared_distance(a, b):
    return sum(((x - y) * (x - y) for x, y in zip(a, b)), Fraction(0))


def laman_predicate(n, edges):
    if len(edges) != 2 * n - 3:
        return False
    for size in range(2, n + 1):
        for vertices in itertools.combinations(range(n), size):
            chosen = set(vertices)
            count = sum(i in chosen and j in chosen for i, j in edges)
            if count > 2 * size - 3:
                return False
    return True


def canonical_trivial(points, d):
    vectors = [[Fraction(int(axis == coordinate)) for unused in points for coordinate in range(d)]
               for axis in range(d)]
    for a in range(d):
        for b in range(a + 1, d):
            v = []
            for point in points:
                v.extend(-point[b] if coordinate == a else point[a] if coordinate == b else Fraction(0)
                         for coordinate in range(d))
            vectors.append(v)
    return vectors


def vector_list(value, length, where):
    return [vector(v, length, where + '[' + str(i) + ']') for i, v in enumerate(array(value, where))]


def check_rigidity(source, certificate, where):
    points = matrix(field(source, 'points', where + '.input'), where + '.input.points', source=True)
    n = len(points)
    require(n >= 1, where + ': no framework vertices')
    d = len(points[0])
    require(d in (2, 3), where + ': only dimensions two and three are supported')
    require(n >= d + 1, where + ': not enough vertices for full affine span')
    require(len({tuple(p) for p in points}) == n, where + ': framework points are not distinct')
    affine_rank = gaussian_rank([[x - y for x, y in zip(p, points[0])] for p in points[1:]])
    require(affine_rank == d, where + ': framework does not affinely span its ambient space')
    require(integer(field(certificate, 'affine_rank', where), where + '.affine_rank', 0) == affine_rank,
            where + ': affine rank claim is wrong')
    edges = []
    for index, edge in enumerate(array(field(source, 'edges', where + '.input'), where + '.input.edges')):
        array(edge, where + '.input.edges[' + str(index) + ']')
        require(len(edge) == 2, where + ': each edge needs two indices')
        i, j = [integer(x, where + '.input.edges', 0) for x in edge]
        require(i < j < n, where + ': edge indices must satisfy 0 <= i < j < n')
        edges.append((i, j))
    require(len(set(edges)) == len(edges), where + ': duplicate edges')
    edge_count, width = len(edges), n * d
    rigidity = zero_matrix(edge_count, width)
    conic = []
    for row, (i, j) in enumerate(edges):
        direction = [points[i][axis] - points[j][axis] for axis in range(d)]
        for axis, q in enumerate(direction):
            rigidity[row][d * i + axis] = q
            rigidity[row][d * j + axis] = -q
        conic.append([direction[a] * direction[b] * (1 if a == b else 2)
                      for a in range(d) for b in range(a, d)])
    submitted = matrix(field(certificate, 'R', where), where + '.R', edge_count, width)
    require(submitted == rigidity, where + ': rigidity matrix disagrees with framework')
    rank = gaussian_rank(rigidity)
    require(integer(field(certificate, 'rank', where), where + '.rank', 0) == rank,
            where + ': rigidity rank claim is wrong')
    check_kernel(rigidity, field(certificate, 'right_kernel', where), width, where + '.right_kernel')
    right_transpose = transpose(rigidity, width)
    check_kernel(right_transpose, field(certificate, 'left_kernel', where), edge_count, where + '.left_kernel')
    expected_trivial = canonical_trivial(points, d)
    trivial_count = d * (d + 1) // 2
    require(gaussian_rank(expected_trivial) == trivial_count, where + ': trivial motions have deficient rank')
    trivial = vector_list(field(certificate, 'trivial', where), width, where + '.trivial')
    require(len(trivial) == trivial_count and gaussian_rank(trivial) == trivial_count,
            where + ': trivial-motion basis has wrong dimension')
    require(gaussian_rank(expected_trivial + trivial) == trivial_count,
            where + ': a claimed trivial motion is not a translation or rotation')
    require(all(dot(row, v) == 0 for row in rigidity for v in trivial),
            where + ': a trivial motion is not in the rigidity kernel')
    flex_dimension = width - rank - trivial_count
    flexes = vector_list(field(certificate, 'flexes', where), width, where + '.flexes')
    require(len(flexes) == flex_dimension and gaussian_rank(flexes) == flex_dimension,
            where + ': nontrivial flex basis is incomplete or dependent')
    require(all(dot(row, v) == 0 for row in rigidity for v in flexes), where + ': a flex is not in ker R')
    require(all(dot(t, v) == 0 for t in expected_trivial for v in flexes),
            where + ': a flex is not orthogonal to trivial motions')
    conic_rank = gaussian_rank(conic)
    require(integer(field(certificate, 'conic_rank', where), where + '.conic_rank', 0) == conic_rank,
            where + ': conic-at-infinity rank claim is wrong')
    laman = laman_predicate(n, edges) if d == 2 else None
    claimed_laman = field(certificate, 'laman', where)
    if d == 2:
        require(boolean(claimed_laman, where + '.laman') == laman, where + ': exact Laman predicate is wrong')
    else:
        require(claimed_laman is None, where + ': Laman predicate must be null in dimension three')
    hint_weights = vector(source['stress_weights'], edge_count, where + '.input.stress_weights', True) if 'stress_weights' in source else None
    hint_alternate = matrix(source['alternate'], where + '.input.alternate', n, d, True) if 'alternate' in source else None
    universal, stress_inertia, stress_charpoly = False, None, None
    if 'stress' in certificate:
        stress = mapping(certificate['stress'], where + '.stress')
        weights = vector(field(stress, 'weights', where + '.stress'), edge_count, where + '.stress.weights')
        require(hint_weights is None or weights == hint_weights, where + ': stress weights differ from input weights')
        require(all(dot(row, weights) == 0 for row in right_transpose), where + ': edge weights are not an equilibrium stress')
        omega = zero_matrix(n, n)
        for (i, j), weight in zip(edges, weights):
            omega[i][i] += weight
            omega[j][j] += weight
            omega[i][j] -= weight
            omega[j][i] -= weight
        submitted_omega = symmetric(field(stress, 'omega', where + '.stress'), where + '.stress.omega', n)
        require(submitted_omega == omega, where + ': stress matrix disagrees with graph weights')
        require(all(sum(row, Fraction(0)) == 0 for row in omega), where + ': stress row sums are nonzero')
        require(all(q == 0 for row in multiply(omega, points) for q in row), where + ': stress matrix does not annihilate coordinates')
        stress_inertia = check_factor(omega, field(stress, 'factor', where + '.stress'), where + '.stress.factor')
        check_kernel(omega, field(stress, 'kernel', where + '.stress'), n, where + '.stress.kernel')
        polynomial = characteristic_polynomial(omega)
        claimed_polynomial = vector(field(stress, 'charpoly', where + '.stress'), n + 1, where + '.stress.charpoly')
        require(claimed_polynomial == polynomial, where + ': stress characteristic polynomial is wrong')
        stress_charpoly = [str(q) for q in polynomial]
        universal = stress_inertia[1] == 0 and gaussian_rank(omega) == n - d - 1 and conic_rank == d * (d + 1) // 2
        require(boolean(field(stress, 'universal', where + '.stress'), where + '.stress.universal') == universal,
                where + ': universal-rigidity flag does not match the checked stress criterion')
    if 'alternate' in certificate:
        require(hint_alternate is not None, where + ': alternate certificate requires corresponding source coordinates')
        alternate = matrix(certificate['alternate'], where + '.alternate', n, d)
        require(alternate == hint_alternate, where + ': alternate coordinates differ from source')
        require(all(squared_distance(points[i], points[j]) == squared_distance(alternate[i], alternate[j])
                    for i, j in edges), where + ': alternate changes an edge squared length')
        edge_set = set(edges)
        require(any(squared_distance(points[i], points[j]) != squared_distance(alternate[i], alternate[j])
                    for i in range(n) for j in range(i + 1, n) if (i, j) not in edge_set),
                where + ': alternate is not certified noncongruent by a non-edge distance')
    return {'rank': rank, 'flex_dimension': flex_dimension, 'self_stress_dimension': edge_count - rank,
            'affine_rank': affine_rank, 'conic_rank': conic_rank, 'laman': laman,
            'universal': universal, 'stress_inertia': stress_inertia, 'stress_charpoly': stress_charpoly}


def verify_bundle(bundle):
    mapping(bundle, 'bundle')
    require(field(bundle, 'schema', 'bundle') == 'q86-v1', 'bundle: unsupported schema')
    results = []
    for index, case in enumerate(array(field(bundle, 'cases', 'bundle'), 'bundle.cases')):
        where = 'case[' + str(index) + ']'
        mapping(case, where)
        identifier = field(case, 'id', where)
        require(type(identifier) is str, where + ': id must be a string')
        kind = field(case, 'kind', where)
        require(type(kind) is str and kind in ('edm', 'lmi', 'rigidity'), where + ': unsupported case kind')
        source = mapping(field(case, 'input', where), where + '.input')
        certificate = mapping(field(case, 'certificate', where), where + '.certificate')
        verifier = {'edm': check_edm, 'lmi': check_lmi, 'rigidity': check_rigidity}[kind]
        summary = verifier(source, certificate, where)
        results.append(dict(id=identifier, kind=kind, **summary))
    return {'ok': True, 'cases': results}


def reject_float(text):
    raise InvalidCertificate('JSON floating-point values and nonfinite constants are forbidden: ' + text)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON object key: ' + key)
        result[key] = value
    return result


def main(arguments=None):
    arguments = sys.argv[1:] if arguments is None else arguments
    try:
        require(len(arguments) == 1, 'usage: python3 -I checker.py bundle.json')
        with open(arguments[0], 'r', encoding='utf-8') as handle:
            bundle = json.load(handle, parse_float=reject_float, parse_constant=reject_float, object_pairs_hook=unique_keys)
        result = verify_bundle(bundle)
    except (InvalidCertificate, OSError, UnicodeError, ValueError, TypeError, KeyError, IndexError,
            ZeroDivisionError, OverflowError, RecursionError) as error:
        print(json.dumps({'ok': False, 'error': str(error)}, separators=(',', ':'), allow_nan=False))
        return 1
    print(json.dumps(result, separators=(',', ':'), allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
