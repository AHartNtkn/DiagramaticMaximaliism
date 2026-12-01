"""Exact, certificate-producing arithmetic using only the Python standard library.

``solve_system(system)`` accepts a dictionary with ``kind``, ``A`` and ``b``.
``kind`` is ``rational``, ``integer``, ``modular``, or ``polyhedron``.  The first
three kinds mean ``A x = b`` over the named domain; ``polyhedron`` means
``A x <= b`` with unrestricted rational variables.  An empty row list requires
an explicit nonnegative integer ``n``.  If supplied otherwise, ``n`` must agree
with the row lengths.  ``modular`` requires an integer prime ``modulus``.

Coefficients must be integers or integer/fraction strings.  Floats, booleans,
nonfinite values, and nonintegral integer/modular coefficients are rejected
with ValueError.  Input dictionaries and matrices are never mutated.  ``id``
and other metadata have no effect on arithmetic.

A feasible result is exactly ``{"status": "feasible", "x": [...]}``.
An infeasible result has ``status`` and ``y``, with ``modulus`` precisely when
the obstruction is modular.  Rational values are canonical Fraction strings;
integer and residue values are Python integers.  The certificates satisfy:

* rational: y A = 0 and y b != 0;
* integer: either the same exact obstruction, or y A = 0 mod q and
  y b != 0 mod q for an integer q >= 2;
* modular: the latter conditions for the specified prime;
* polyhedron: y >= 0, y A = 0, and y b < 0.

Gaussian elimination retains row provenance.  Integer elimination retains
unimodular U,V with D = U A V diagonal and c = U b; Smith divisibility ordering
is unnecessary.  Fourier--Motzkin elimination retains nonnegative provenance
and all projected bounds needed for rational reconstruction.  All algorithms
are finite and exact, with no search cutoff.  Fourier--Motzkin can generate
exponentially many inequalities; exact trial division validates primality.
"""

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from math import isqrt
import re


_RATIONAL_TEXT = re.compile(r"\s*([+-]?[0-9]+)(?:\s*/\s*([+-]?[0-9]+))?\s*\Z")
_KINDS = ("rational", "integer", "modular", "polyhedron")


def _rational(value, location):
    if type(value) is int:
        return Fraction(value)
    if isinstance(value, str):
        match = _RATIONAL_TEXT.fullmatch(value)
        if match is not None:
            numerator = int(match.group(1))
            denominator = int(match.group(2)) if match.group(2) is not None else 1
            if denominator:
                return Fraction(numerator, denominator)
    raise ValueError(f"{location} must be an integer or an integer/fraction string")


@lru_cache(maxsize=128)
def _is_prime(value):
    if value < 2:
        return False
    if value % 2 == 0:
        return value == 2
    if value % 3 == 0:
        return value == 3
    limit = isqrt(value)
    divisor = 5
    while divisor <= limit:
        if value % divisor == 0 or value % (divisor + 2) == 0:
            return False
        divisor += 6
    return True


def _parse(system):
    if not isinstance(system, dict):
        raise ValueError("system must be a dictionary")
    kind = system.get("kind")
    if kind not in _KINDS:
        raise ValueError(f"kind must be one of {_KINDS}")
    raw_a, raw_b = system.get("A"), system.get("b")
    if not isinstance(raw_a, (list, tuple)) or not isinstance(raw_b, (list, tuple)):
        raise ValueError("A must be a matrix and b must be a vector")
    if len(raw_a) != len(raw_b):
        raise ValueError("A and b must have the same number of rows")
    if any(not isinstance(row, (list, tuple)) for row in raw_a):
        raise ValueError("every row of A must be a sequence")
    if "n" in system:
        n = system["n"]
        if type(n) is not int or n < 0:
            raise ValueError("n must be a nonnegative integer")
    elif raw_a:
        n = len(raw_a[0])
    else:
        raise ValueError("an empty matrix requires the ambient dimension n")
    if any(len(row) != n for row in raw_a):
        raise ValueError("all rows of A must have exactly n entries")

    a = [[_rational(value, f"A[{i}][{j}]") for j, value in enumerate(row)] for i, row in enumerate(raw_a)]
    b = [_rational(value, f"b[{i}]") for i, value in enumerate(raw_b)]
    if kind in ("integer", "modular"):
        if any(value.denominator != 1 for row in a for value in row) or any(value.denominator != 1 for value in b):
            raise ValueError("integer and modular systems require integral coefficients")
        a = [[value.numerator for value in row] for row in a]
        b = [value.numerator for value in b]

    modulus = None
    if kind == "modular":
        modulus = system.get("modulus")
        if type(modulus) is not int or not _is_prime(modulus):
            raise ValueError("modulus must be a prime integer >= 2")
    return kind, a, b, n, modulus


def _solve_field(a, b, n, modulus=None):
    """Gauss--Jordan on [A | b | I], retaining exact row multipliers."""
    m = len(a)
    zero = Fraction(0) if modulus is None else 0
    one = Fraction(1) if modulus is None else 1

    def reduced(value):
        return value if modulus is None else value % modulus

    rows = [[reduced(value) for value in row + [b[i]]] + [one if i == j else zero for j in range(m)] for i, row in enumerate(a)]
    pivots = []
    for column in range(n):
        rank = len(pivots)
        pivot = next((i for i in range(rank, m) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        inverse = one / rows[rank][column] if modulus is None else pow(rows[rank][column], -1, modulus)
        rows[rank] = [reduced(value * inverse) for value in rows[rank]]
        for i in range(m):
            if i != rank and rows[i][column]:
                factor = rows[i][column]
                rows[i] = [reduced(value - factor * pivot_value) for value, pivot_value in zip(rows[i], rows[rank])]
        pivots.append(column)

    for row in rows[len(pivots):]:
        if row[n]:
            if modulus is None:
                return {"status": "infeasible", "y": [str(value) for value in row[n + 1:]]}
            return {"status": "infeasible", "y": row[n + 1:], "modulus": modulus}
    x = [zero] * n
    for i, column in enumerate(pivots):
        x[column] = rows[i][n]
    return {"status": "feasible", "x": [str(value) for value in x] if modulus is None else x}


def _solve_integer(a, b, n):
    """Produce D=U A V by integer elementary operations and solve D z=U b.

    At stage k, earlier diagonal rows and columns remain fixed.  Each nonzero
    Euclidean remainder strictly decreases the absolute pivot.  When there is
    no remainder, subtraction clears the selected entry.  Therefore each
    stage terminates, including for rectangular and rank-deficient matrices.
    """
    m = len(a)
    d = [row[:] for row in a]
    c = b[:]
    u = [[int(i == j) for j in range(m)] for i in range(m)]
    v = [[int(i == j) for j in range(n)] for i in range(n)]

    def swap_rows(first, second):
        d[first], d[second] = d[second], d[first]
        u[first], u[second] = u[second], u[first]
        c[first], c[second] = c[second], c[first]

    def subtract_row(target, source, factor):
        d[target] = [x - factor * y for x, y in zip(d[target], d[source])]
        u[target] = [x - factor * y for x, y in zip(u[target], u[source])]
        c[target] -= factor * c[source]

    def swap_columns(first, second):
        for matrix in (d, v):
            for row in matrix:
                row[first], row[second] = row[second], row[first]

    def subtract_column(target, source, factor):
        for matrix in (d, v):
            for row in matrix:
                row[target] -= factor * row[source]

    rank = 0
    while rank < min(m, n):
        k = rank
        pivot = next(((i, j) for i in range(k, m) for j in range(k, n) if d[i][j]), None)
        if pivot is None:
            break
        swap_rows(k, pivot[0])
        swap_columns(k, pivot[1])
        while True:
            for i in range(k + 1, m):
                while d[i][k]:
                    subtract_row(i, k, d[i][k] // d[k][k])
                    if d[i][k]:
                        swap_rows(i, k)
            for j in range(k + 1, n):
                while d[k][j]:
                    subtract_column(j, k, d[k][j] // d[k][k])
                    if d[k][j]:
                        swap_columns(j, k)
            if all(d[i][k] == 0 for i in range(k + 1, m)):
                break
        if d[k][k] < 0:
            d[k] = [-value for value in d[k]]
            u[k] = [-value for value in u[k]]
            c[k] = -c[k]
        rank += 1

    # A zero row of U A V also gives a zero row of U A because V is invertible.
    for i in range(rank, m):
        if c[i]:
            return {"status": "infeasible", "y": [str(value) for value in u[i]]}
    for i in range(rank):
        q = d[i][i]
        if c[i] % q:
            # U_i A = q e_i V^{-1}; V^{-1} has integer entries.
            return {"status": "infeasible", "y": [value % q for value in u[i]], "modulus": q}
    z = [0] * n
    for i in range(rank):
        z[i] = c[i] // d[i][i]
    x = [sum(value * z[j] for j, value in enumerate(row)) for row in v]
    return {"status": "feasible", "x": x}


@dataclass(frozen=True)
class _Constraint:
    a: tuple
    b: Fraction
    y: tuple


def _simplify_constraints(constraints):
    """Drop true constant inequalities and keep the tightest parallel bounds.

    Positive normalization preserves nonnegative provenance.  Each surviving
    row is exactly y times the original system in the variables not yet
    eliminated; all eliminated coefficients are zero.
    """
    tightest = {}
    for row in constraints:
        first = next((value for value in row.a if value), None)
        if first is None:
            if row.b < 0:
                return [], row.y
            continue
        scale = abs(first)
        normalized = _Constraint(tuple(value / scale for value in row.a), row.b / scale, tuple(value / scale for value in row.y))
        previous = tightest.get(normalized.a)
        if previous is None or normalized.b < previous.b:
            tightest[normalized.a] = normalized
    return list(tightest.values()), None


def _project_last_variable(constraints):
    """Eliminate the last variable using every lower/upper bound pair."""
    positive, negative = [], []
    for row in constraints:
        if row.a[-1] > 0:
            positive.append(row)
        elif row.a[-1] < 0:
            negative.append(row)
        else:
            yield _Constraint(row.a[:-1], row.b, row.y)
    for upper in positive:
        upper_scale = Fraction(1) / upper.a[-1]
        for lower in negative:
            lower_scale = Fraction(-1) / lower.a[-1]
            yield _Constraint(
                tuple(upper_scale * x + lower_scale * y for x, y in zip(upper.a[:-1], lower.a[:-1])),
                upper_scale * upper.b + lower_scale * lower.b,
                tuple(upper_scale * x + lower_scale * y for x, y in zip(upper.y, lower.y)),
            )


def _solve_polyhedron(a, b, n):
    m = len(a)
    initial = (_Constraint(tuple(row), b[i], tuple(Fraction(int(i == j)) for j in range(m))) for i, row in enumerate(a))
    rows, obstruction = _simplify_constraints(initial)
    if obstruction is not None:
        return {"status": "infeasible", "y": [str(value) for value in obstruction]}
    stages = []
    for _ in range(n):
        stages.append(rows)
        rows, obstruction = _simplify_constraints(_project_last_variable(rows))
        if obstruction is not None:
            return {"status": "infeasible", "y": [str(value) for value in obstruction]}

    # The stage for variable k has only variables 0,...,k.  Projected feasibility
    # ensures its lower and upper bounds intersect after fixing the prefix.
    x = []
    for k, stage in enumerate(reversed(stages)):
        lower, upper = None, None
        for row in stage:
            coefficient = row.a[k]
            if not coefficient:
                continue
            residual = row.b - sum((row.a[j] * x[j] for j in range(k)), Fraction(0))
            bound = residual / coefficient
            if coefficient > 0:
                upper = bound if upper is None else min(upper, bound)
            else:
                lower = bound if lower is None else max(lower, bound)
        if lower is not None and upper is not None and lower > upper:
            raise ArithmeticError("Fourier--Motzkin reconstruction invariant failed")
        value = Fraction(0)
        if lower is not None and value < lower:
            value = lower
        if upper is not None and value > upper:
            value = upper
        x.append(value)
    return {"status": "feasible", "x": [str(value) for value in x]}


def solve_system(system: dict) -> dict:
    """Return an exact primal solution or a separating certificate.

    Invalid input raises ValueError.  See the module docstring for the four
    domains, scalar grammar, empty-system convention, and certificate types.
    """
    kind, a, b, n, modulus = _parse(system)
    if kind == "integer":
        return _solve_integer(a, b, n)
    if kind == "polyhedron":
        return _solve_polyhedron(a, b, n)
    return _solve_field(a, b, n, modulus)
