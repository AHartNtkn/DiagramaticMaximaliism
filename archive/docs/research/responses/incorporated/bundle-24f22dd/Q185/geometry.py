"""Exact rational planar geometry for finite unions of convex polytopes.

A Point is a pair of Fractions.  A Convex is its lexicographically canonical
convex hull: () is empty, one point is dimension zero, two endpoints are a
segment, and three or more vertices run counterclockwise with no collinear
consecutive vertices.  A finite Region is a tuple of Convex values.  None
denotes the entire plane, needed for the intersection of an empty family.

No native subject, target case, drawing template, or learned predicate occurs
in this module.  It uses only the Python standard library.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Iterable, TypeAlias

Point: TypeAlias = tuple[Fraction, Fraction]
Convex: TypeAlias = tuple[Point, ...]
Region: TypeAlias = tuple[Convex, ...] | None


def rational(value) -> Fraction:
    """Accept exact integers, Fractions and rational strings; reject floats."""
    if isinstance(value, float):
        raise TypeError("Supply an integer, Fraction, or rational string, not float")
    return Fraction(value)


def point(x, y=None) -> Point:
    if y is None:
        x, y = x
    return rational(x), rational(y)


def add(a: Point, b: Point) -> Point:
    return a[0] + b[0], a[1] + b[1]


def subtract(a: Point, b: Point) -> Point:
    return a[0] - b[0], a[1] - b[1]


def scale(k, a: Point) -> Point:
    k = rational(k)
    return k * a[0], k * a[1]


def determinant(a: Point, b: Point) -> Fraction:
    return a[0] * b[1] - a[1] * b[0]


def orientation(origin: Point, a: Point, b: Point) -> Fraction:
    return determinant(subtract(a, origin), subtract(b, origin))


def convex_hull(points: Iterable[Point]) -> Convex:
    """Monotone-chain hull, retaining only extreme vertices, exactly."""
    ordered = sorted(set(point(p) for p in points))
    if len(ordered) <= 1:
        return tuple(ordered)
    lower = []
    for p in ordered:
        while len(lower) >= 2 and orientation(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(ordered):
        while len(upper) >= 2 and orientation(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return tuple(lower[:-1] + upper[:-1])


hull = convex_hull


def convex_dimension(polytope: Iterable[Point]) -> int:
    count = len(convex_hull(polytope))
    return -1 if count == 0 else 0 if count == 1 else 1 if count == 2 else 2


def _point_on_segment(p: Point, a: Point, b: Point) -> bool:
    return (orientation(a, b, p) == 0
            and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
            and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))


def point_on_segment(p, a, b) -> bool:
    return _point_on_segment(point(p), point(a), point(b))


def _contains(polytope: Convex, p: Point) -> bool:
    count = len(polytope)
    if count == 0:
        return False
    if count == 1:
        return p == polytope[0]
    if count == 2:
        return _point_on_segment(p, *polytope)
    return all(orientation(a, b, p) >= 0
               for a, b in zip(polytope, polytope[1:] + polytope[:1]))


def contains(polytope: Iterable[Point], p) -> bool:
    """Closed membership; polygon boundaries and segment endpoints count."""
    return _contains(convex_hull(polytope), point(p))


def edges(polytope: Iterable[Point]) -> tuple[tuple[Point, Point], ...]:
    canonical = convex_hull(polytope)
    if len(canonical) < 2:
        return ()
    if len(canonical) == 2:
        return ((canonical[0], canonical[1]),)
    return tuple(zip(canonical, canonical[1:] + canonical[:1]))


def intersect_segments(a, b, c, d) -> Convex:
    """The exact empty set, crossing point, or collinear overlap segment."""
    a, b, c, d = (point(p) for p in (a, b, c, d))
    if a == b:
        return (a,) if _point_on_segment(a, c, d) else ()
    if c == d:
        return (c,) if _point_on_segment(c, a, b) else ()
    r, s, offset = subtract(b, a), subtract(d, c), subtract(c, a)
    denominator = determinant(r, s)
    if denominator:
        t = determinant(offset, s) / denominator
        u = determinant(offset, r) / denominator
        if 0 <= t <= 1 and 0 <= u <= 1:
            return (add(a, scale(t, r)),)
        return ()
    if determinant(offset, r):
        return ()
    return convex_hull(p for p in (a, b, c, d)
                       if _point_on_segment(p, a, b) and _point_on_segment(p, c, d))


def intersect_convex(first: Iterable[Point], second: Iterable[Point]) -> Convex:
    """Exact intersection, allowing every degeneracy in dimensions -1..2.

    Every extreme point of a bounded planar convex intersection is a vertex
    of one input lying in the other, or an intersection of input edges.
    Gathering these points and taking their hull therefore suffices.  The
    point and segment cases use the same formula and closed predicates.
    """
    a, b = convex_hull(first), convex_hull(second)
    if not a or not b:
        return ()
    candidates = [p for p in a if _contains(b, p)]
    candidates.extend(p for p in b if _contains(a, p))
    for (a0, a1), (b0, b1) in product(edges(a), edges(b)):
        candidates.extend(intersect_segments(a0, a1, b0, b1))
    return convex_hull(candidates)


intersection = intersect_convex


def canonical_region(pieces: Iterable[Iterable[Point]]) -> tuple[Convex, ...]:
    """Discard empty, duplicate, or individually subsumed convex pieces.

    Overlapping pieces are NOT replaced by their convex hull; doing that
    would fill gaps and could change the denoted set.
    """
    polytopes = sorted({convex_hull(polytope) for polytope in pieces} - {()})
    return tuple(a for a in polytopes
                 if not any(a != b and all(_contains(b, p) for p in a) for b in polytopes))


def region(*pieces: Iterable[Point]) -> tuple[Convex, ...]:
    return canonical_region(pieces)


def union_regions(*regions: Region) -> Region:
    if any(value is None for value in regions):
        return None
    return canonical_region(polytope for value in regions for polytope in value)


def intersect_regions(first: Region, second: Region) -> Region:
    if first is None:
        return None if second is None else canonical_region(second)
    if second is None:
        return canonical_region(first)
    return canonical_region(intersect_convex(a, b) for a, b in product(first, second))


def intersect_all(regions: Iterable[Region]) -> Region:
    """Distribute intersection over finite unions; empty family gives plane."""
    result = None
    for value in regions:
        result = intersect_regions(result, value)
        if result == ():
            return ()
    return result


common_intersection = intersect_all


def region_dimension(value: Region) -> int:
    """Maximum piece dimension, -1 for empty, 2 for the entire plane."""
    if value is None:
        return 2
    return max((convex_dimension(piece) for piece in value), default=-1)


def common_dimension(regions: Iterable[Region]) -> int:
    return region_dimension(intersect_all(regions))


def pairwise_min_dimension(regions: Iterable[Region]) -> int:
    """Minimum dimension over distinct pairs; 2 when there are no pairs.

    This is the vacuous pairwise convention.  A caller that requires each
    singleton to pass must additionally check its region_dimension.
    """
    values = tuple(regions)
    return min((region_dimension(intersect_regions(a, b)) for a, b in combinations(values, 2)),
               default=2)


def contains_region_point(value: Region, p) -> bool:
    p = point(p)
    return value is None or any(_contains(convex_hull(piece), p) for piece in value)


def affine_convex(polytope: Iterable[Point], a=1, b=0, c=0, d=1, tx=0, ty=0) -> Convex:
    """Image under (x,y) ↦ (a*x+b*y+tx, c*x+d*y+ty), including singular maps."""
    a, b, c, d, tx, ty = map(rational, (a, b, c, d, tx, ty))
    return convex_hull((a*x + b*y + tx, c*x + d*y + ty) for x, y in polytope)


def affine_region(value: Region, a=1, b=0, c=0, d=1, tx=0, ty=0) -> Region:
    a, b, c, d, tx, ty = map(rational, (a, b, c, d, tx, ty))
    if value is None:
        if a*d == b*c:
            raise ValueError("A singular image of the whole plane is unbounded and not a finite Region")
        return None
    return canonical_region(affine_convex(piece, a, b, c, d, tx, ty) for piece in value)


def rectangle(x0, y0, x1, y1) -> Convex:
    x0, y0, x1, y1 = map(rational, (x0, y0, x1, y1))
    if x0 > x1 or y0 > y1:
        raise ValueError("Rectangle endpoints must be ordered")
    return convex_hull(((x0, y0), (x1, y0), (x1, y1), (x0, y1)))


def offset_convex(polytope: Iterable[Point], dx=0, dy=0) -> Convex:
    """Minkowski sum with the closed rectangle [-dx,dx] × [-dy,dy]."""
    dx, dy = rational(dx), rational(dy)
    if dx < 0 or dy < 0:
        raise ValueError("Offset half-widths must be nonnegative")
    return convex_hull((x + sx, y + sy) for x, y in polytope
                       for sx in (-dx, dx) for sy in (-dy, dy))


def offset_region(value: Region, dx=0, dy=0) -> Region:
    dx, dy = rational(dx), rational(dy)
    if dx < 0 or dy < 0:
        raise ValueError("Offset half-widths must be nonnegative")
    if value is None:
        return None
    return canonical_region(offset_convex(piece, dx, dy) for piece in value)


def area(polytope: Iterable[Point]) -> Fraction:
    canonical = convex_hull(polytope)
    if len(canonical) < 3:
        return Fraction(0)
    return sum((determinant(a, b) for a, b in zip(canonical, canonical[1:] + canonical[:1])),
               Fraction(0)) / 2


def witness_point(value: Region) -> Point | None:
    """A rational point in the region, or None precisely for the empty set."""
    if value is None:
        return point(0, 0)
    normal = canonical_region(value)
    if not normal:
        return None
    piece = normal[0]
    size = len(piece)
    return sum((p[0] for p in piece), Fraction(0)) / size, sum((p[1] for p in piece), Fraction(0)) / size


def encode_region(value: Region):
    """JSON-compatible exact coordinates; None denotes the entire plane."""
    if value is None:
        return None
    return [[[str(x), str(y)] for x, y in piece] for piece in canonical_region(value)]


def decode_region(value) -> Region:
    return None if value is None else canonical_region(tuple(point(p) for p in piece) for piece in value)


def intersection_certificate(regions: Iterable[Region]) -> dict:
    values = tuple(regions)
    result = intersect_all(values)
    witness = witness_point(result)
    if witness is not None:
        assert all(contains_region_point(value, witness) for value in values)
    return {"intersection": encode_region(result), "dimension": region_dimension(result),
            "witness": None if witness is None else [str(v) for v in witness]}
