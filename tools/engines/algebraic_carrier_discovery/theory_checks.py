"""Executable exact witnesses accompanying the proofs, independent of discovery."""
from fractions import Fraction
from itertools import product
import json


def meet_irreducible_count(n):
    if type(n) is not int or n < 2:
        raise ValueError('n must be an integer at least two')
    # Every coatom in the partition lattice has two nonempty blocks.
    # Choose the block containing 0: 2^(n-1) choices, except the whole set.
    return 2**(n-1)-1


def euclidean_dimension(squared_distances):
    """Return the minimum REAL Euclidean dimension, or None if unrealizable.

    This does not assert a rational X with G=XX^T in that dimension. Input
    numbers and elimination use exact rational arithmetic exclusively.
    """
    n = len(squared_distances)
    if n == 0 or any(len(row) != n for row in squared_distances):
        raise ValueError('a nonempty square squared-distance matrix is required')
    d = [[Fraction(x) for x in row] for row in squared_distances]
    if any(d[i][i] != 0 or any(d[i][j] != d[j][i] or d[i][j] < 0 for j in range(n))
           for i in range(n)):
        return None
    g = [[(d[0][i]+d[0][j]-d[i][j])/2 for j in range(1, n)] for i in range(1, n)]
    rank = 0
    while g:
        if any(g[i][i] < 0 for i in range(len(g))):
            return None
        pivot = next((i for i in range(len(g)) if g[i][i] > 0), None)
        if pivot is None:
            return rank if all(x == 0 for row in g for x in row) else None
        rest = [i for i in range(len(g)) if i != pivot]
        diagonal = g[pivot][pivot]
        g = [[g[i][j]-g[i][pivot]*g[pivot][j]/diagonal for j in rest] for i in rest]
        rank += 1
    return rank


def squared_distance(left, right):
    if len(left) != len(right):
        raise ValueError('coordinate dimensions differ')
    return sum((Fraction(x)-Fraction(y))**2 for x, y in zip(left, right))


def reflect(vector, axis):
    """Reflection in the rational line spanned by a nonzero axis, on vectors."""
    if len(vector) != len(axis):
        raise ValueError('coordinate dimensions differ')
    norm = sum(Fraction(x)**2 for x in axis)
    if not norm:
        raise ValueError('reflection axis must be nonzero')
    factor = 2*sum(Fraction(x)*Fraction(y) for x, y in zip(vector, axis))/norm
    return [factor*Fraction(y)-Fraction(x) for x, y in zip(vector, axis)]


def r8_reflection_witness():
    return [[Fraction(x), Fraction(y)] for x, y in
            [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]]


def coupled_counterexample():
    relation = {(0, 0), (1, 1)}
    bad = (0, 1)
    projections = [{x[i] for x in relation} for i in range(2)]
    return {'source_membership': bad in relation,
            'projected_memberships': [bad[i] in projections[i] for i in range(2)],
            'tuple': list(bad)}


def main():
    points = r8_reflection_witness()
    if not all(reflect(points[a], points[b]) == points[(2*b-a) % 8] for a, b in product(range(8), repeat=2)):
        raise ArithmeticError('R8 reflection witness failed')
    print(json.dumps({
        'meet_irreducibles_identity_algebra_n64': meet_irreducible_count(64),
        'equilateral_real_minimum': euclidean_dimension([[0, 1, 1], [1, 0, 1], [1, 1, 0]]),
        'r8_rational_reflection_tuples_verified': 64,
        'coupled_relation': coupled_counterexample()}, indent=2))


if __name__ == '__main__':
    main()
