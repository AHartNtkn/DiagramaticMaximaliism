"""Exact univariate polynomial arithmetic and a one-dimensional CAD.

Polynomials are tuples of ``Fraction`` coefficients in increasing degree;
the unique zero polynomial is ``(Fraction(0),)``.  Every arithmetic decision
uses integers and rational numbers.  An algebraic sample denotes the unique
real zero of its stated polynomial in its *open* rational interval.

The kernel uses three elementary facts:

* Euclidean division computes gcds in Q[x]; dividing by gcd(p, p') removes
  repeated factors in characteristic zero.
* For a squarefree polynomial, the negative-remainder Sturm sequence loses
  exactly one sign variation on crossing each real root.  Positive rescaling
  of a sequence entry preserves these variations.
* A real polynomial has constant nonzero sign on an interval without a root.
  Hence gcd membership decides a zero at an algebraic sample; otherwise
  rational interval refinement eventually certifies its nonzero sign.

The identically zero polynomial contributes no finite CAD cuts: ``isolate``
and ``root_count`` return no isolated roots for it.  It still has sign zero
at every sample.  This explicit convention is not a claim that its real
zero set is empty.

Each public arithmetic call has a deterministic default step limit.  A CAD
instead retains one budget across construction, sign queries, and descriptor
creation.  A step charges an arithmetic loop iteration, coefficient visit,
or refinement operation; it is not a wall-clock or bit-complexity bound.
"""

from contextlib import contextmanager
from contextvars import ContextVar
from fractions import Fraction
from functools import wraps
from math import gcd as integer_gcd


ZERO = (Fraction(0),)
ONE = (Fraction(1),)
DEFAULT_MAX_STEPS = 200000


class LimitExceeded(RuntimeError):
    """An exact arithmetic computation exhausted its deterministic budget."""


class _Budget:
    def __init__(self, max_steps):
        if type(max_steps) is not int:
            raise TypeError("max_steps must be an integer")
        if max_steps < 0:
            raise ValueError("max_steps must be nonnegative")
        self.limit = max_steps
        self.steps = 0

    def spend(self, amount=1):
        self.steps += amount
        if self.steps > self.limit:
            raise LimitExceeded(
                "exact arithmetic step budget exceeded (max_steps="
                + str(self.limit)
                + ")"
            )


_active_budget = ContextVar("q115_arithmetic_budget", default=None)


@contextmanager
def _using_budget(budget):
    token = _active_budget.set(budget)
    try:
        yield
    finally:
        _active_budget.reset(token)


def _tick(amount=1):
    budget = _active_budget.get()
    if budget is not None:
        budget.spend(amount)


def _bounded(function):
    @wraps(function)
    def run(*args, **kwargs):
        if _active_budget.get() is not None:
            _tick()
            return function(*args, **kwargs)
        with _using_budget(_Budget(DEFAULT_MAX_STEPS)):
            _tick()
            return function(*args, **kwargs)

    return run


def _rational(value):
    _tick()
    if isinstance(value, Fraction):
        return value
    if type(value) in (int, str):
        return Fraction(value)
    raise TypeError("exact rational values must be Fraction, int, or str")


def _trim(values):
    # Only a zero leading coefficient may be deleted: lower coefficients
    # retain their degree, including zero coefficients between nonzeros.
    end = len(values)
    while end > 1 and values[end - 1] == 0:
        _tick()
        end -= 1
    return tuple(values[:end]) if end else ZERO


@_bounded
def poly(values):
    """Normalize an iterable of exact coefficients to a canonical tuple."""
    coefficients = []
    for value in values:
        _tick()
        coefficients.append(_rational(value))
    return _trim(coefficients)


@_bounded
def add(a, b):
    a, b = poly(a), poly(b)
    coefficients = []
    for i in range(max(len(a), len(b))):
        _tick()
        coefficients.append(
            (a[i] if i < len(a) else Fraction(0))
            + (b[i] if i < len(b) else Fraction(0))
        )
    return _trim(coefficients)


@_bounded
def neg(a):
    a = poly(a)
    result = []
    for coefficient in a:
        _tick()
        result.append(-coefficient)
    return tuple(result)


@_bounded
def sub(a, b):
    return add(a, neg(b))


@_bounded
def mul(a, b):
    a, b = poly(a), poly(b)
    if a == ZERO or b == ZERO:
        return ZERO
    _tick(len(a) + len(b) - 1)
    coefficients = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, left in enumerate(a):
        _tick()
        for j, right in enumerate(b):
            _tick()
            coefficients[i + j] += left * right
    return _trim(coefficients)


@_bounded
def power(a, n):
    """Raise a polynomial to a nonnegative integer exponent, with p^0 = 1."""
    if type(n) is not int:
        raise TypeError("polynomial exponent must be an integer")
    if n < 0:
        raise ValueError("polynomial exponent must be nonnegative")
    a = poly(a)
    result = ONE
    while n:
        _tick()
        if n & 1:
            result = mul(result, a)
        n //= 2
        if n:
            a = mul(a, a)
    return result


@_bounded
def derivative(a):
    a = poly(a)
    result = []
    for degree in range(1, len(a)):
        _tick()
        result.append(degree * a[degree])
    return _trim(result)


@_bounded
def divmod_poly(a, b):
    """Return q, r such that a = b*q + r and r = 0 or degree(r) < degree(b)."""
    a, b = poly(a), poly(b)
    if b == ZERO:
        raise ZeroDivisionError("polynomial division by zero")
    if a == ZERO or len(a) < len(b):
        return ZERO, a
    _tick(len(a) + len(a) - len(b) + 1)
    remainder = list(a)
    quotient = [Fraction(0)] * (len(a) - len(b) + 1)
    while remainder and len(remainder) >= len(b):
        _tick()
        shift = len(remainder) - len(b)
        factor = remainder[-1] / b[-1]
        quotient[shift] = factor
        for j, coefficient in enumerate(b):
            _tick()
            remainder[shift + j] -= factor * coefficient
        # The leading term cancels exactly in Q.  Each division iteration
        # therefore strictly decreases the degree of the remainder.
        while remainder and remainder[-1] == 0:
            _tick()
            remainder.pop()
    return _trim(quotient), _trim(remainder)


def _monic(a):
    if a == ZERO:
        return ZERO
    leading = a[-1]
    result = []
    for coefficient in a:
        _tick()
        result.append(coefficient / leading)
    return tuple(result)


def _primitive_positive_scale(a):
    """Clear denominators and positive integer content without changing signs."""
    if a == ZERO:
        return ZERO
    denominator = 1
    for coefficient in a:
        _tick()
        denominator = denominator // integer_gcd(denominator, coefficient.denominator) * coefficient.denominator
    integers = []
    content = 0
    for coefficient in a:
        _tick()
        value = coefficient.numerator * (denominator // coefficient.denominator)
        integers.append(value)
        content = integer_gcd(content, abs(value))
    result = []
    for value in integers:
        _tick()
        result.append(Fraction(value // content))
    return tuple(result)


@_bounded
def gcd_poly(a, b):
    """Return the monic gcd, with gcd(0, 0) = 0."""
    a = _primitive_positive_scale(poly(a))
    b = _primitive_positive_scale(poly(b))
    while b != ZERO:
        _tick()
        _, remainder = divmod_poly(a, b)
        a, b = b, _primitive_positive_scale(remainder)
    return _monic(a)


@_bounded
def squarefree(a):
    """Return the monic squarefree part; zero maps to zero, constants to one."""
    a = poly(a)
    if a == ZERO:
        return ZERO
    if len(a) == 1:
        return ONE
    divisor = gcd_poly(a, derivative(a))
    quotient, remainder = divmod_poly(a, divisor)
    if remainder != ZERO:
        raise ArithmeticError("gcd did not divide its polynomial")
    return _monic(quotient)


def _evaluate(a, x):
    result = Fraction(0)
    for coefficient in reversed(a):
        _tick()
        result = result * x + coefficient
    return result


@_bounded
def evaluate(a, x):
    """Evaluate a polynomial at an exact rational using Horner's rule."""
    return _evaluate(poly(a), _rational(x))


def _sturm_squarefree(a):
    if a == ZERO:
        return ()
    first = _primitive_positive_scale(a)
    if len(first) == 1:
        return (first,)
    second = _primitive_positive_scale(derivative(first))
    chain = [first, second]
    while len(chain[-1]) > 1:
        _tick()
        _, remainder = divmod_poly(chain[-2], chain[-1])
        if remainder == ZERO:
            raise ArithmeticError("squarefree Sturm sequence ended before a constant")
        chain.append(_primitive_positive_scale(neg(remainder)))
    return tuple(chain)


@_bounded
def sturm(a):
    """Return a Sturm sequence for the distinct roots of a.

    Each entry is rescaled only by a positive rational, so the usual
    sign-variation theorem applies unchanged.
    """
    return _sturm_squarefree(squarefree(a))


def _sign(value):
    return (value > 0) - (value < 0)


def _variation(chain, x):
    previous = 0
    changes = 0
    for polynomial in chain:
        _tick()
        current = _sign(_evaluate(polynomial, x))
        if current:
            if previous and current != previous:
                changes += 1
            previous = current
    return changes


@_bounded
def variation(chain, rational):
    """Count adjacent nonzero sign changes; zero entries are omitted."""
    point = _rational(rational)
    polynomials = []
    for item in chain:
        _tick()
        polynomials.append(poly(item))
    return _variation(polynomials, point)


def _count_chain(chain, lo, hi):
    _tick()
    return _variation(chain, lo) - _variation(chain, hi)


@_bounded
def root_count(a, lo, hi):
    """Count distinct roots in (lo, hi), requiring nonroot endpoints.

    Equal nonroot endpoints give zero.  The zero polynomial has zero
    isolated roots by the finite-cut convention described above.
    """
    a = poly(a)
    lo, hi = _rational(lo), _rational(hi)
    if lo > hi:
        raise ValueError("root interval endpoints are reversed")
    if a == ZERO:
        return 0
    if _evaluate(a, lo) == 0 or _evaluate(a, hi) == 0:
        raise ValueError("root_count requires nonroot endpoints")
    if lo == hi or len(a) == 1:
        return 0
    return _count_chain(sturm(a), lo, hi)


def _root_bound(a):
    largest = Fraction(0)
    for coefficient in a[:-1]:
        _tick()
        largest = max(largest, abs(coefficient / a[-1]))
    # For |x| >= 1 + max_i |a_i/a_n|, the leading monomial strictly
    # dominates the finite geometric sum of all lower monomials.
    return Fraction(1 + (largest.numerator + largest.denominator - 1) // largest.denominator)


def _nonroot_split(a, lo, hi):
    midpoint = (lo + hi) / 2
    # At most degree(a) distinct candidate points can be roots.  Moving
    # left therefore finds a nonroot without discarding a midpoint root.
    while True:
        _tick()
        if _evaluate(a, midpoint) != 0:
            return midpoint
        midpoint = (lo + midpoint) / 2


def _refine(a, chain, lo, hi):
    """Shrink an interval with exactly one a-root and nonroot endpoints."""
    _tick()
    midpoint = _nonroot_split(a, lo, hi)
    count = _count_chain(chain, lo, midpoint)
    if count == 1:
        return lo, midpoint
    if count == 0:
        return midpoint, hi
    raise ArithmeticError("refinement interval does not isolate one root")


def _isolate_intervals(a, chain):
    if len(a) <= 1:
        return []
    bound = _root_bound(a)
    lo, hi = -bound, bound
    total = _count_chain(chain, lo, hi)
    stack = [(lo, hi, total)]
    intervals = []
    while stack:
        _tick()
        lo, hi, count = stack.pop()
        if count == 0:
            continue
        if count == 1:
            intervals.append((lo, hi))
            continue
        midpoint = _nonroot_split(a, lo, hi)
        left = _count_chain(chain, lo, midpoint)
        # Pushing the right interval first makes the traversal increasing.
        if count - left:
            stack.append((midpoint, hi, count - left))
        if left:
            stack.append((lo, midpoint, left))
    separated = []
    for lo, hi in intervals:
        _tick()
        original_lo, original_hi = lo, hi
        # Moving both endpoints inward leaves a positive rational gap even
        # when two initial isolating intervals had a common endpoint.
        while lo == original_lo or hi == original_hi:
            _tick()
            lo, hi = _refine(a, chain, lo, hi)
        separated.append((lo, hi))
    return separated


def _coefficient_strings(a):
    result = []
    for coefficient in a:
        _tick()
        result.append(str(coefficient))
    return result


@_bounded
def isolate(a):
    """Return ordered, strictly separated open intervals for every real root.

    Each record has ``poly`` (canonical coefficient strings), ``lo``, and
    ``hi``.  Rational roots deliberately use the same interval format.
    """
    a = squarefree(a)
    intervals = _isolate_intervals(a, _sturm_squarefree(a))
    records = []
    for lo, hi in intervals:
        _tick()
        records.append({"poly": _coefficient_strings(a), "lo": str(lo), "hi": str(hi)})
    return records


class CAD:
    """The ordered sign-invariant decomposition induced by input polynomials.

    Cells have consecutive integer IDs.  Even IDs are open sectors with a
    rational sample; odd IDs are one-point sections with an algebraic sample.
    ``sign(p, i)`` computes p at that sample exactly.  Its sign is constant on
    the entire cell whenever every real root of p is a cut of this CAD, in
    particular for each input polynomial.  New query polynomials are allowed;
    their sector result is the sign at the stated rational sample only.

    Returned dictionaries and coefficient lists are fresh copies.  Section
    intervals may become narrower after a sign query; their denoted roots and
    all cell IDs remain fixed.  ``steps`` reports the cumulative budget use.
    """

    def __init__(self, polynomials, max_steps=DEFAULT_MAX_STEPS):
        self._budget = _Budget(max_steps)
        self._sign_cache = {}
        self._gcd_chains = {}
        self._query_chains = {}
        with _using_budget(self._budget):
            _tick()
            inputs = []
            master = ONE
            for polynomial in polynomials:
                _tick()
                p = poly(polynomial)
                inputs.append(p)
                if len(p) <= 1:
                    continue
                p = squarefree(p)
                # lcm(master, p) is the monic squarefree part of the product;
                # dividing before multiplication avoids repeated factors.
                common = gcd_poly(master, p)
                additional, remainder = divmod_poly(p, common)
                if remainder != ZERO:
                    raise ArithmeticError("gcd did not divide an input")
                master = mul(master, additional)
            self.polynomials = tuple(inputs)
            self.master = master
            self._chain = _sturm_squarefree(master)
            self._roots = _isolate_intervals(master, self._chain)
            self._sectors = []
            if not self._roots:
                self._sectors.append(Fraction(0))
            else:
                self._sectors.append(self._roots[0][0] - 1)
                for left, right in zip(self._roots, self._roots[1:]):
                    _tick()
                    self._sectors.append((left[1] + right[0]) / 2)
                self._sectors.append(self._roots[-1][1] + 1)

    @property
    def steps(self):
        return self._budget.steps

    @property
    def cells(self):
        """Return fresh ordered cell descriptors."""
        return self.json_cells()

    def _check_index(self, cell_index):
        _tick()
        if type(cell_index) is not int:
            raise TypeError("cell index must be an integer")
        if cell_index < 0 or cell_index >= 2 * len(self._roots) + 1:
            raise IndexError("cell index is outside the CAD")

    def _sample(self, cell_index):
        self._check_index(cell_index)
        if cell_index % 2 == 0:
            return {"kind": "rational", "value": str(self._sectors[cell_index // 2])}
        lo, hi = self._roots[cell_index // 2]
        return {
            "kind": "algebraic",
            "poly": _coefficient_strings(self.master),
            "lo": str(lo),
            "hi": str(hi),
        }

    def sample(self, cell_index):
        """Return an exact JSON descriptor of the selected sample."""
        with _using_budget(self._budget):
            _tick()
            return self._sample(cell_index)

    def json_cells(self):
        """Return JSON-serializable dictionaries with id, kind, and sample."""
        with _using_budget(self._budget):
            _tick()
            result = []
            for i in range(2 * len(self._roots) + 1):
                _tick()
                result.append({
                    "id": i,
                    "kind": "section" if i % 2 else "sector",
                    "sample": self._sample(i),
                })
            return result

    def sign(self, polynomial, cell_index):
        """Return -1, 0, or 1 for the exact value at a cell's sample."""
        with _using_budget(self._budget):
            _tick()
            self._check_index(cell_index)
            q = poly(polynomial)
            key = (q, cell_index)
            if key in self._sign_cache:
                return self._sign_cache[key]
            if len(q) == 1:
                result = _sign(q[0])
            elif cell_index % 2 == 0:
                result = _sign(_evaluate(q, self._sectors[cell_index // 2]))
            else:
                result = self._section_sign(q, cell_index // 2)
            self._sign_cache[key] = result
            return result

    def _section_sign(self, q, root_index):
        _tick()
        lo, hi = self._roots[root_index]
        if q not in self._gcd_chains:
            common = gcd_poly(self.master, q)
            self._gcd_chains[q] = _sturm_squarefree(common) if len(common) > 1 else ()
        common_chain = self._gcd_chains[q]
        # gcd(master, q) divides master.  Thus its endpoints are nonroots,
        # and a root in this interval must be the unique master root there.
        if common_chain and _count_chain(common_chain, lo, hi) == 1:
            return 0
        if q not in self._query_chains:
            self._query_chains[q] = sturm(q)
        query_chain = self._query_chains[q]
        while True:
            _tick()
            at_lo, at_hi = _evaluate(q, lo), _evaluate(q, hi)
            if at_lo and at_hi and _count_chain(query_chain, lo, hi) == 0:
                return _sign(at_lo)
            lo, hi = _refine(self.master, self._chain, lo, hi)
            self._roots[root_index] = (lo, hi)
            # There is no common root.  Refinement contracts the interval by
            # at least a quarter each time, so it eventually excludes every
            # q-root, which proves termination absent budget exhaustion.
