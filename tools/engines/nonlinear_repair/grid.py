"""Exact grid-constrained optimization of the minimum weighted diagonal scale.

The variables are positive rational scales. Each axis is partitioned into
rational singletons and open intervals with rational lower endpoints and
rational squared upper endpoints. A Cartesian product of such atoms has
constant cell assignments for every finite task point.
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import isqrt, prod

if __package__:
    from .exact import Q, BudgetExceeded
else:
    from exact import Q, BudgetExceeded


def _sqrt_floor(value):
    """Integer floor of the positive rational's square root."""
    return isqrt(value.numerator // value.denominator)


def _sqrt_rational(value):
    n = isqrt(value.numerator)
    d = isqrt(value.denominator)
    if n*n == value.numerator and d*d == value.denominator:
        return Fraction(n, d)
    return None


def _interior(lower, upper2):
    """A rational strictly between lower >= 0 and sqrt(upper2)."""
    k = _sqrt_floor(upper2) + 1
    # k > sqrt(upper2), so the added displacement is strictly smaller
    # than (upper2-lower²)/(sqrt(upper2)+lower) = sqrt(upper2)-lower.
    return lower + (upper2 - lower*lower)/(k + lower)


@dataclass(frozen=True)
class _Atom:
    lower: Fraction
    upper2: Fraction
    singleton: bool
    cells: tuple


def _axis_atoms(offsets, support, h, step, count, remaining_budget):
    cap2 = h*h/support
    nonzero = set(x for x in offsets if x)
    for x in nonzero:
        cap2 = min(cap2, (h/x)**2)
    cap = _sqrt_rational(cap2)
    cuts = set() if cap is None else {cap}
    # Starting at the first grid line strictly ahead of the chart center
    # avoids scanning an enormous grid when only a few lines are reachable.
    center_index = h/step
    for x in nonzero:
        stride = 1 if x > 0 else -1
        if stride == 1:
            k = center_index.numerator // center_index.denominator + 1
        else:
            k = -((-center_index.numerator) // center_index.denominator) - 1
        while 0 <= k <= count:
            a = (k*step-h)/x
            if a*a > cap2:
                break
            cuts.add(a)
            if 2*len(cuts) + int(cap is None) > remaining_budget:
                raise BudgetExceeded("axis atom count exceeds the grid budget")
            k += stride
    if 2*len(cuts) + int(cap is None) > remaining_budget:
        raise BudgetExceeded("axis atom count exceeds the grid budget")

    def atom(lower, upper2, singleton):
        a = lower if singleton else _interior(lower, upper2)
        cells = tuple(min((a*x+h)//step, count-1) for x in offsets)
        return _Atom(lower, upper2, singleton, cells)

    atoms = []
    lo = Q(0)
    for a in sorted(cuts):
        atoms.append(atom(lo, a*a, False))
        atoms.append(atom(a, a*a, True))
        lo = a
    if cap is None:
        atoms.append(atom(lo, cap2, False))
    return atoms


def _separates(box, labels):
    occupied = {}
    for i, label in enumerate(labels):
        cell = tuple(axis.cells[i] for axis in box)
        if occupied.setdefault(cell, label) != label:
            return False
    return True


def _box_attains(box, weights, margin):
    if margin is None:
        return False
    # margin <= w_i*sup(atom_i) on every axis. Equality on an open axis
    # excludes every point of the box. All strictly smaller thresholds can
    # be exceeded by rational density, including at irrational upper limits.
    for axis, weight in zip(box, weights):
        if not axis.singleton and margin*margin == weight*weight*axis.upper2:
            return False
    return True


def _near_below(upper2, epsilon):
    """A nonnegative rational strictly below sqrt(upper2), within epsilon."""
    denominator = (2*epsilon.denominator)//epsilon.numerator + 1
    numerator = _sqrt_floor(upper2 * denominator**2)
    if numerator**2 == upper2 * denominator**2:
        numerator -= 1
    return Fraction(numerator, denominator)


def optimize_grid(center, support_squared, chart, budget=4096):
    """Decide finite-label feasibility and optimize the weighted co-norm.

    The caller supplies a parsed chart. Both total axis atoms and Cartesian
    products are bounded by budget. An incomplete enumeration raises
    BudgetExceeded. Infeasibility is returned only after exhaustive search.
    """
    if type(budget) is not int or budget < 1:
        raise ValueError("a positive grid budget is required")
    center, support = tuple(map(Q, center)), tuple(map(Q, support_squared))
    widths, weights, steps = (tuple(map(Q, chart[name])) for name in
                              ("half_widths", "weights", "steps"))
    counts = tuple(chart["counts"])
    n = len(center)
    if not n or any(len(values) != n for values in (support, widths, weights, steps, counts)):
        raise ValueError("invalid grid dimensions")
    if any(v <= 0 for values in (support, widths, weights, steps) for v in values):
        raise ValueError("nonpositive co-norm, support or grid datum")
    if any(type(k) is not int or k != 2*h/s for k, h, s in zip(counts, widths, steps)):
        raise ValueError("invalid grid cell counts")
    epsilon = Q(chart["epsilon"])
    if epsilon <= 0:
        raise ValueError("nonpositive grid tolerance")
    points = [tuple(map(Q, p)) for p in chart["points"]]
    labels = chart["labels"]
    if len(labels) != len(points) or any(len(p) != n for p in points):
        raise ValueError("inconsistent point or label dimensions")
    if any(type(label) not in (str, int) for label in labels):
        raise ValueError("task label must be a string or integer")

    axes = []
    remaining = budget
    for i in range(n):
        offsets = [p[i]-center[i] for p in points]
        atoms = _axis_atoms(offsets, support[i], widths[i], steps[i], counts[i], remaining)
        axes.append(atoms)
        remaining -= len(atoms)
    axis_counts = [len(axis) for axis in axes]
    box_count = prod(axis_counts)
    if box_count > budget:
        raise BudgetExceeded("Cartesian box count exceeds the grid budget")

    best2 = best_box = None
    attained = False
    for box in product(*axes):
        if not _separates(box, labels):
            continue
        value2 = min(w*w*axis.upper2 for w, axis in zip(weights, box))
        if best2 is not None and (value2 < best2 or (value2 == best2 and attained)):
            continue
        has_max = _box_attains(box, weights, _sqrt_rational(value2))
        if best2 is None or value2 > best2 or has_max:
            best2, best_box, attained = value2, box, has_max

    scales = margin = None
    if best_box is not None:
        target = _sqrt_rational(best2) if attained else _near_below(best2, epsilon)
        scales = [axis.lower if axis.singleton else _interior(max(axis.lower, target/w), axis.upper2)
                  for w, axis in zip(weights, best_box)]
        margin = min(w*a for w, a in zip(weights, scales))
    return dict(feasible=best_box is not None, supremum_squared=best2, attained=attained,
                scales=scales, margin=margin, axis_atom_counts=axis_counts, boxes_checked=box_count)
