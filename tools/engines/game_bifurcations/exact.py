"""Exact ordered-field linear algebra and bounded rational polytope vertices.

Constraints are pairs ``(coefficients, rhs)``.  Inequalities mean >=.
The simplex path uses incremental edge clipping; the general path enumerates
active bases.  No floating point arithmetic or external solver is used.
"""
from fractions import Fraction
from itertools import combinations


def scalar(value):
    """Convert built-in rational inputs, preserving exact field extensions."""
    if isinstance(value, bool) or isinstance(value, float):
        raise ValueError("exact rational scalars cannot be bool or float")
    if isinstance(value, (int, str)):
        return Fraction(value)
    return value


def encode(value):
    """JSON encoding with structural integer indices and exact scalar strings."""
    if isinstance(value, Fraction):
        return str(value)
    if hasattr(value, "to_json"):
        return value.to_json()
    if isinstance(value, dict):
        return {key: encode(val) for key, val in value.items()}
    if isinstance(value, (list, tuple)):
        return [encode(val) for val in value]
    return value


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def _rref(matrix, ncols=None):
    rows = [[scalar(x) for x in row] for row in matrix]
    if not rows:
        return rows, []
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("ragged linear system")
    limit = width if ncols is None else ncols
    pivots, r = [], 0
    for c in range(limit):
        pivot = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        pivot_value = rows[r][c]
        rows[r] = [v / pivot_value for v in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] != 0:
                factor = rows[i][c]
                rows[i] = [x - factor * y for x, y in zip(rows[i], rows[r])]
        pivots.append(c)
        r += 1
        if r == len(rows):
            break
    return rows, pivots


def rank(matrix):
    return len(_rref(matrix)[1]) if matrix else 0


def solve_linear(matrix, rhs):
    """Return the unique solution, or None for inconsistent/nonunique systems."""
    if len(matrix) != len(rhs):
        raise ValueError("linear system row count mismatch")
    if not matrix:
        return [] if not rhs else None
    n = len(matrix[0])
    rows, pivots = _rref([list(row) + [v] for row, v in zip(matrix, rhs)], n)
    if any(all(v == 0 for v in row[:n]) and row[n] != 0 for row in rows):
        return None
    if len(pivots) != n:
        return None
    answer = [Fraction(0)] * n
    for i, c in enumerate(pivots):
        answer[c] = rows[i][n]
    return answer


def affine_dimension(points):
    if not points:
        return -1
    first = points[0]
    return rank([[x - y for x, y in zip(p, first)] for p in points[1:]])


def unique_sorted(points):
    result = []
    for point in sorted(points):
        if not result or point != result[-1]:
            result.append(point)
    return result


def _simplex_vertices(d, eqs, ineqs):
    """Return None unless an explicit simplex bound is available."""
    sum_index = next((i for i, (a, b) in enumerate(eqs)
                      if b == 1 and all(v == 1 for v in a)), None)
    if sum_index is None:
        return None
    units = [[Fraction(i == j) for j in range(d)] for i in range(d)]
    nonnegative_indices = []
    for unit in units:
        found = next((i for i, (a, b) in enumerate(ineqs)
                      if b == 0 and a == unit), None)
        if found is None:
            return None
        nonnegative_indices.append(found)
    if d == 0:
        return []
    # A bit denotes an active processed halfspace.  At a simplex vertex all
    # nonnegativity constraints except its own coordinate are active.
    current = [(unit, ((1 << d) - 1) ^ (1 << i)) for i, unit in enumerate(units)]
    constraints = []
    for i, (a, b) in enumerate(eqs):
        if i != sum_index:
            constraints.extend([(a, b), ([-v for v in a], -b)])
    used = set(nonnegative_indices)
    constraints.extend(pair for i, pair in enumerate(ineqs) if i not in used)
    bit_index = d
    for a, b in constraints:
        if not current:
            break
        new_bit = 1 << bit_index
        bit_index += 1
        values = [dot(a, p) - b for p, _ in current]
        positive = [i for i, value in enumerate(values) if value > 0]
        negative = [i for i, value in enumerate(values) if value < 0]
        retained = [(p, mask | (new_bit if value == 0 else 0))
                    for (p, mask), value in zip(current, values) if value >= 0]
        if negative and positive:
            for i in positive:
                p, p_mask = current[i]
                for j in negative:
                    q, q_mask = current[j]
                    common = p_mask & q_mask
                    # The minimal face through p and q is an edge exactly
                    # when it has no third vertex. This is valid with ties,
                    # redundant inequalities and dimension-lowering cuts.
                    if any(k != i and k != j and mask & common == common
                           for k, (_, mask) in enumerate(current)):
                        continue
                    ratio = values[i] / (values[i] - values[j])
                    point = [x + ratio * (y - x) for x, y in zip(p, q)]
                    retained.append((point, common | new_bit))
        retained.sort(key=lambda pair: pair[0])
        current = []
        for point, mask in retained:
            if current and point == current[-1][0]:
                current[-1] = (point, current[-1][1] | mask)
            else:
                current.append((point, mask))
    return [point for point, _ in current]


def vertices(d, eqs, ineqs):
    """Exhaustive vertices of a bounded polytope over an exact ordered field.

    An empty polytope returns []. Unbounded H-representations are outside this
    function's contract; callers provide simplex or explicit box bounds.
    """
    if not isinstance(d, int) or d < 0:
        raise ValueError("dimension must be a nonnegative integer")
    eqs = [([scalar(x) for x in a], scalar(b)) for a, b in eqs]
    ineqs = [([scalar(x) for x in a], scalar(b)) for a, b in ineqs]
    if any(len(a) != d for a, _ in eqs + ineqs):
        raise ValueError("constraint dimension mismatch")
    if d == 0:
        return [[]] if all(b == 0 for _, b in eqs) and all(b <= 0 for _, b in ineqs) else []
    fast = _simplex_vertices(d, eqs, ineqs)
    if fast is not None:
        return fast
    reduced, pivots = _rref([a + [b] for a, b in eqs], d)
    if any(all(v == 0 for v in row[:d]) and row[d] != 0 for row in reduced):
        return []
    independent = reduced[:len(pivots)]
    need = d - len(independent)
    answer = []
    for active in combinations(range(len(ineqs)), need):
        rows = independent + [ineqs[i][0] + [ineqs[i][1]] for i in active]
        point = solve_linear([row[:d] for row in rows], [row[d] for row in rows])
        if point is not None and all(dot(a, point) >= b for a, b in ineqs):
            answer.append(point)
    return unique_sorted(answer)
