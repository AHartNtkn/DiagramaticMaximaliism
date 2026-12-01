"""Exact rational logarithm bounds for the Q57 mathematical audit.

This is a mathematical verification utility, not a synthesis engine.  It uses
only Python's standard library.  Running this file checks a sign-change bracket
on the XOR/Copy edge and three brackets for the zero curve on an affine slice.
All sign decisions use rational interval endpoints; floats are never used.
"""

from __future__ import annotations

from fractions import Fraction as F
from functools import lru_cache
import json

Interval = tuple[F, F]


def add_intervals(*intervals: Interval) -> Interval:
    return sum((a for a, _ in intervals), F(0)), sum(
        (b for _, b in intervals), F(0)
    )


def scale_interval(c: F, interval: Interval) -> Interval:
    lo, hi = interval
    return (c * lo, c * hi) if c >= 0 else (c * hi, c * lo)


def _unit_ln_bounds(y: F, terms: int) -> Interval:
    """Enclose ln(y) for 1 <= y <= 2 by a finite atanh series."""
    if not F(1) <= y <= F(2) or terms < 1:
        raise ValueError("Require 1 <= y <= 2 and at least one series term")
    z = (y - 1) / (y + 1)
    lo = 2 * sum(
        (z ** (2 * k + 1) / (2 * k + 1) for k in range(terms)), F(0)
    )
    remainder = 2 * z ** (2 * terms + 1) / (
        (2 * terms + 1) * (1 - z * z)
    )
    return lo, lo + remainder


@lru_cache(maxsize=None)
def ln_bounds(x: F, terms: int = 30) -> Interval:
    """Enclose ln(x) exactly for any positive rational x."""
    x = F(x)
    if x <= 0:
        raise ValueError("ln_bounds requires a positive rational")
    y, k = x, 0
    while y < 1:
        y *= 2
        k -= 1
    while y > 2:
        y /= 2
        k += 1
    return add_intervals(
        _unit_ln_bounds(y, terms),
        scale_interval(F(k), _unit_ln_bounds(F(2), terms)),
    )


def entropy_nats_bounds(probabilities: tuple[F, ...]) -> Interval:
    """Enclose finite Shannon entropy, with the exact convention 0 ln 0 = 0."""
    p = tuple(map(F, probabilities))
    if any(x < 0 for x in p) or sum(p) != 1:
        raise ValueError("Require a nonnegative, normalized probability vector")
    return add_intervals(
        *(scale_interval(-x, ln_bounds(x)) for x in p if x > 0)
    )


def marginal(p: tuple[F, ...], mask: int) -> tuple[F, ...]:
    """Binary xyz order; the masks for X, Y, Z are respectively 4, 2, 1."""
    if len(p) != 8 or not 1 <= mask <= 7:
        raise ValueError("Require eight probabilities and a nonempty mask")
    return tuple(
        sum((p[i] for i in range(8) if i & mask == j), F(0))
        for j in range(8)
        if j & ~mask == 0
    )


def coinfo_nats_bounds(p: tuple[F, ...]) -> Interval:
    return add_intervals(
        *(
            scale_interval(F(sign), entropy_nats_bounds(marginal(p, mask)))
            for mask, sign in ((4, 1), (2, 1), (1, 1), (6, -1), (5, -1), (3, -1), (7, 1))
        )
    )


def mi_nats_bounds(p: tuple[F, ...]) -> Interval:
    return add_intervals(
        entropy_nats_bounds(marginal(p, 4)),
        entropy_nats_bounds(marginal(p, 2)),
        scale_interval(F(-1), entropy_nats_bounds(marginal(p, 6))),
    )


def cmi_nats_bounds(p: tuple[F, ...]) -> Interval:
    return add_intervals(
        entropy_nats_bounds(marginal(p, 5)),
        entropy_nats_bounds(marginal(p, 3)),
        scale_interval(F(-1), entropy_nats_bounds(marginal(p, 1))),
        scale_interval(F(-1), entropy_nats_bounds(marginal(p, 7))),
    )


UNIFORM = (F(1, 8),) * 8
XOR = tuple(F(1, 4) if i in (0, 3, 5, 6) else F(0) for i in range(8))
COPY = tuple(F(1, 2) if i in (0, 7) else F(0) for i in range(8))
AND = tuple(F(1, 4) if i in (0, 2, 4, 7) else F(0) for i in range(8))


def affine_mix(s: F, t: F, first: tuple[F, ...], second: tuple[F, ...]) -> tuple[F, ...]:
    s, t = F(s), F(t)
    if s < 0 or t < 0 or s + t > 1:
        raise ValueError("Require s >= 0, t >= 0, s + t <= 1")
    first, second = tuple(map(F, first)), tuple(map(F, second))
    for distribution in (first, second):
        if len(distribution) != 8 or any(x < 0 for x in distribution) or sum(distribution) != 1:
            raise ValueError("Require eight nonnegative probabilities summing to one")
    return tuple(
        (1 - s - t) * u + s * a + t * b
        for u, a, b in zip(UNIFORM, first, second)
    )


def edge_coinfo_nats_bounds(t: F) -> Interval:
    """Co-information of (1-t) XOR + t Copy, in natural-log units."""
    t = F(t)
    if not 0 <= t <= 1:
        raise ValueError("Require 0 <= t <= 1")
    if t == 0:
        return scale_interval(F(-1), ln_bounds(F(2)))
    if t == 1:
        return ln_bounds(F(2))
    return add_intervals(
        scale_interval(5 * (1 + t) / 4, ln_bounds(1 + t)),
        scale_interval(3 * (1 - t) / 4, ln_bounds(1 - t)),
        scale_interval(-t / 2, ln_bounds(t)),
        scale_interval(-(1 + t / 2), ln_bounds(F(2))),
    )


def outward(interval: Interval, denominator: int = 10**12) -> Interval:
    """Shorten an exact enclosure by rounding outwards to a rational grid."""
    lo, hi = interval
    low_integer = lo.numerator * denominator // lo.denominator
    high_integer = -((-hi.numerator * denominator) // hi.denominator)
    return F(low_integer, denominator), F(high_integer, denominator)


def strings(interval: Interval) -> list[str]:
    return [str(x) for x in outward(interval)]


def main() -> None:
    left, right = F(6662678, 10**7), F(6662679, 10**7)
    lower_interval = edge_coinfo_nats_bounds(left)
    upper_interval = edge_coinfo_nats_bounds(right)
    assert lower_interval[1] < 0 < upper_interval[0]

    # These are root enclosures in s.  The mathematical audit proves strict
    # decrease in s, so positive-left and negative-right signs enclose one root.
    root_boxes = (
        (F(3, 5), F(33916, 10**5), F(33917, 10**5)),
        (F(16, 25), F(34073, 10**5), F(34074, 10**5)),
        (F(33, 50), F(33655, 10**5), F(33656, 10**5)),
    )
    certificates = []
    for t, s_lo, s_hi in root_boxes:
        lo_value = coinfo_nats_bounds(affine_mix(s_lo, t, XOR, COPY))
        hi_value = coinfo_nats_bounds(affine_mix(s_hi, t, XOR, COPY))
        assert lo_value[0] > 0 > hi_value[1]
        certificates.append(
            {
                "t": str(t),
                "s_lower": str(s_lo),
                "s_upper": str(s_hi),
                "coinfo_nats_at_s_lower": strings(lo_value),
                "coinfo_nats_at_s_upper": strings(hi_value),
            }
        )
    assert root_boxes[0][2] < root_boxes[1][1]
    assert root_boxes[1][1] > root_boxes[2][2]

    print(
        json.dumps(
            {
                "series_terms": 30,
                "edge_root": {
                    "lower": str(left),
                    "upper": str(right),
                    "coinfo_nats_at_lower": strings(lower_interval),
                    "coinfo_nats_at_upper": strings(upper_interval),
                },
                "sigma_root_boxes": certificates,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
