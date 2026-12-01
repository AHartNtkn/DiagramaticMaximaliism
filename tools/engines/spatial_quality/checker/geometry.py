"""Domain-independent exact planar predicates for Q58.

Input coordinates are JSON integers or rational strings, never binary floats.
For a polynomial scene, a coordinate may instead be a nonempty list of rational
coefficients in ascending parameter degree. No expression strings are executed.

Scene schema::

    {"points": {"a": [0, "1/2"]},
     "segments": {"s": ["a", "b"]},
     "polygons": {"p": ["a", "b", "c"]},
     "groups": {"g": ["s", "u"]}}

Every primitive has a unique string ``id`` and one of these signatures::

    collinear(points=[point ids])
    parallel(segments=[two segment ids])
    contains(polygon=polygon id, points=[point ids], boundary="closed"|"strict")
    convex(polygon=polygon id, strict=False|True)
    symmetry(points=[point ids], matrix=[[a,b],[c,d]], offset=[u,v])
    connected(group=group id)
    crossings(segments=[segment ids], relation="eq"|"ge"|"le", count=integer)

``contains`` and ``convex`` are false for nonsimple or zero-area polygons.
Polygon boundaries are closed straight-segment cycles; repeated coordinate
vertices and adjacent backtracking make a cycle nonsimple. Weak convexity permits
straight boundary vertices. Parallelism excludes zero-length segments and permits
coincident supporting lines. Symmetry means equality of the finite marked point
set with its image under the specified rational orthogonal affine map. The
``reflection`` requires determinant -1 and an involutive affine map; ``rotation``
requires determinant +1 and excludes nonzero translations. Duplicate point
coordinates denote one point for symmetry.

``connected`` means that the nonempty union of its closed segments is path
connected. Segment intersections, endpoint contacts, overlaps, and isolated
zero-length segments are handled geometrically. ``crossings`` counts unordered
pairs of segment records with a transverse intersection strictly interior to both
segments. Endpoint contacts and overlaps do not count. Three segments crossing at
one location contribute three pairs, not one location.

The same evaluator accepts a sign callback for polynomial scenes. All tests it
performs concern coordinate differences, orientation determinants, polygon signed
areas, direction determinants, and symmetry-image differences. ``sign_polynomials``
returns a finite root-equivalent list covering all of these tests; constant and
identically zero polynomials are omitted. This supports exact sign-cell analysis.
"""

from dataclasses import dataclass
from itertools import combinations
import re
from typing import Callable, Optional

import sympy as sp


_RATIONAL = re.compile(r"^[+-]?[0-9]+(?:/[+-]?[0-9]+)?$")


def rational(value):
    """Parse a rational without calling sympify on user text."""
    if isinstance(value, bool):
        raise ValueError("booleans are not coordinates")
    if isinstance(value, (int, sp.Integer, sp.Rational)):
        return sp.Rational(value)
    if isinstance(value, str) and _RATIONAL.fullmatch(value):
        parts = value.split("/")
        numerator = int(parts[0])
        denominator = int(parts[1]) if len(parts) == 2 else 1
        if denominator == 0:
            raise ValueError("rational denominator must be nonzero")
        return sp.Rational(numerator, denominator)
    raise ValueError("expected an integer or a rational string 'p/q'")


def expression(value, t=None):
    """Parse a rational or an ascending rational-coefficient polynomial list."""
    if isinstance(value, (list, tuple)):
        if t is None or not isinstance(t, sp.Symbol) or not value:
            raise ValueError("polynomial coefficients require a parameter and a nonempty list")
        return sp.Add(*(rational(coefficient) * t**degree
                        for degree, coefficient in enumerate(value)))
    return rational(value)


def exact_sign(value):
    """Sign of a rational value; symbolic callers must supply their own callback."""
    value = rational(value)
    return 0 if value == 0 else (1 if value > 0 else -1)


def _identifier(value, description):
    if not isinstance(value, str) or not value:
        raise ValueError(description + " must be a nonempty string")
    return value


def _mapping(value, description):
    if not isinstance(value, dict):
        raise ValueError(description + " must be a dictionary")
    for name in value:
        _identifier(name, description + " key")
    return value


def _references(value, dictionary, description, count=None, minimum=None):
    if not isinstance(value, (list, tuple)):
        raise ValueError(description + " must be a list of identifiers")
    if count is not None and len(value) != count:
        raise ValueError(description + " must have length " + str(count))
    if minimum is not None and len(value) < minimum:
        raise ValueError(description + " has too few identifiers")
    for name in value:
        if not isinstance(name, str) or name not in dictionary:
            raise ValueError(description + " refers to an unknown identifier: " + repr(name))
    return tuple(value)


@dataclass(frozen=True)
class CompiledScene:
    points: dict
    segments: dict
    polygons: dict
    groups: dict
    primitives: tuple
    parameter: Optional[sp.Symbol] = None


def compile_scene(scene, primitives, t=None):
    """Validate scene references and primitive signatures, then parse coordinates."""
    _mapping(scene, "scene")
    unexpected = set(scene) - {"points", "segments", "polygons", "groups"}
    if unexpected:
        raise ValueError("unknown scene fields: " + ", ".join(sorted(unexpected)))
    raw_points = _mapping(scene.get("points", {}), "points")
    points = {}
    for name, xy in raw_points.items():
        if not isinstance(xy, (list, tuple)) or len(xy) != 2:
            raise ValueError("each point requires exactly two coordinates")
        points[name] = tuple(expression(coordinate, t) for coordinate in xy)
    segments = {name: _references(ends, points, "segment " + name, count=2)
                for name, ends in _mapping(scene.get("segments", {}), "segments").items()}
    polygons = {name: _references(vertices, points, "polygon " + name, minimum=3)
                for name, vertices in _mapping(scene.get("polygons", {}), "polygons").items()}
    groups = {name: _references(strokes, segments, "group " + name)
              for name, strokes in _mapping(scene.get("groups", {}), "groups").items()}
    if not isinstance(primitives, (list, tuple)):
        raise ValueError("primitives must be a list")
    parsed = []
    seen = set()
    signatures = {
        "collinear": {"points"}, "parallel": {"segments"},
        "contains": {"polygon", "points", "boundary"},
        "convex": {"polygon", "strict"},
        "symmetry": {"points", "matrix", "offset"},
        "reflection": {"points", "matrix", "offset"},
        "rotation": {"points", "matrix", "offset"},
        "connected": {"group"}, "crossings": {"segments", "relation", "count"},
    }
    for primitive in primitives:
        if not isinstance(primitive, dict):
            raise ValueError("each primitive must be a dictionary")
        p = dict(primitive)
        name = _identifier(p.get("id"), "primitive id")
        if name in seen:
            raise ValueError("duplicate primitive id: " + name)
        seen.add(name)
        kind = p.get("kind")
        if not isinstance(kind, str) or kind not in signatures:
            raise ValueError("unsupported primitive kind: " + repr(kind))
        unknown = set(p) - signatures[kind] - {"id", "kind", "cost"}
        if unknown:
            raise ValueError("unknown primitive fields: " + ", ".join(sorted(unknown)))
        if "cost" in p and rational(p["cost"]) <= 0:
            raise ValueError("primitive cost must be positive")
        if kind in {"collinear", "contains", "symmetry", "reflection", "rotation"}:
            p["points"] = _references(p.get("points"), points, "primitive points")
        if kind in {"parallel", "crossings"}:
            p["segments"] = _references(p.get("segments"), segments, "primitive segments",
                                         count=2 if kind == "parallel" else None)
            if len(set(p["segments"])) != len(p["segments"]):
                raise ValueError("primitive segment identifiers must be distinct")
        if kind in {"contains", "convex"}:
            if p.get("polygon") not in polygons:
                raise ValueError("primitive refers to an unknown polygon")
        if kind == "contains":
            p.setdefault("boundary", "closed")
            if p["boundary"] not in {"closed", "strict"}:
                raise ValueError("containment boundary must be closed or strict")
        if kind == "convex":
            p.setdefault("strict", False)
            if not isinstance(p["strict"], bool):
                raise ValueError("strict must be a boolean")
        if kind in {"symmetry", "reflection", "rotation"}:
            matrix = p.get("matrix")
            offset = p.get("offset", [0, 0])
            if (not isinstance(matrix, (list, tuple)) or len(matrix) != 2
                    or any(not isinstance(row, (list, tuple)) or len(row) != 2 for row in matrix)):
                raise ValueError("symmetry matrix must be two by two")
            if not isinstance(offset, (list, tuple)) or len(offset) != 2:
                raise ValueError("symmetry offset must have two entries")
            p["matrix"] = tuple(tuple(rational(x) for x in row) for row in matrix)
            p["offset"] = tuple(rational(x) for x in offset)
            a, b = p["matrix"][0]
            c, d = p["matrix"][1]
            if a*a + c*c != 1 or b*b + d*d != 1 or a*b + c*d != 0:
                raise ValueError("symmetry matrix must be exactly orthogonal")
            determinant = a*d - b*c
            if kind == "reflection" and determinant != -1:
                raise ValueError("reflection requires determinant -1")
            if kind == "rotation" and determinant != 1:
                raise ValueError("rotation requires determinant +1")
            u, v = p["offset"]
            if kind == "reflection" and (a*u + b*v + u != 0 or c*u + d*v + v != 0):
                raise ValueError("reflection must be involutive; glide reflections are excluded")
            if kind == "rotation" and (a, b, c, d) == (1, 0, 0, 1) and (u != 0 or v != 0):
                raise ValueError("rotation excludes a nonzero translation")
        if kind == "connected" and p.get("group") not in groups:
            raise ValueError("primitive refers to an unknown group")
        if kind == "crossings":
            p.setdefault("relation", "ge")
            p.setdefault("count", 1)
            if p["relation"] not in {"eq", "ge", "le"}:
                raise ValueError("crossing relation must be eq, ge, or le")
            if isinstance(p["count"], bool) or not isinstance(p["count"], int) or p["count"] < 0:
                raise ValueError("crossing count must be a nonnegative integer")
        parsed.append(p)
    return CompiledScene(points, segments, polygons, groups, tuple(parsed), t)


def orientation(a, b, c):
    """Twice the signed area of triangle (a,b,c)."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _same(a, b, sign):
    return sign(a[0] - b[0]) == 0 and sign(a[1] - b[1]) == 0


def _between(value, left, right, sign):
    return sign(value - left) * sign(value - right) <= 0


def _on_segment(p, a, b, sign):
    return (sign(orientation(a, b, p)) == 0
            and _between(p[0], a[0], b[0], sign)
            and _between(p[1], a[1], b[1], sign))


def segments_intersect(a, b, c, d, sign=exact_sign, proper=False):
    """Exact closed intersection, or strict transverse interior intersection."""
    ab_c, ab_d = sign(orientation(a, b, c)), sign(orientation(a, b, d))
    cd_a, cd_b = sign(orientation(c, d, a)), sign(orientation(c, d, b))
    if ab_c * ab_d < 0 and cd_a * cd_b < 0:
        return True
    if proper:
        return False
    return ((ab_c == 0 and _on_segment(c, a, b, sign))
            or (ab_d == 0 and _on_segment(d, a, b, sign))
            or (cd_a == 0 and _on_segment(a, c, d, sign))
            or (cd_b == 0 and _on_segment(b, c, d, sign)))


def _area2(vertices):
    return sum(a[0]*b[1] - a[1]*b[0]
               for a, b in zip(vertices, vertices[1:] + vertices[:1]))


def polygon_is_simple(vertices, sign=exact_sign):
    """Test an ordered polygonal cycle, including adjacent-overlap degeneracy."""
    if len(vertices) < 3 or sign(_area2(vertices)) == 0:
        return False
    if any(_same(a, b, sign) for a, b in combinations(vertices, 2)):
        return False
    n = len(vertices)
    for i in range(n):
        a, b, c = vertices[i-1], vertices[i], vertices[(i+1) % n]
        if sign(orientation(a, b, c)) == 0:
            if _on_segment(a, b, c, sign) or _on_segment(c, a, b, sign):
                return False
    for i, j in combinations(range(n), 2):
        if j == i + 1 or (i == 0 and j == n - 1):
            continue
        if segments_intersect(vertices[i], vertices[(i+1) % n],
                              vertices[j], vertices[(j+1) % n], sign):
            return False
    return True


def _point_in_polygon(point, vertices, sign, strict):
    winding = 0
    for a, b in zip(vertices, vertices[1:] + vertices[:1]):
        if _on_segment(point, a, b, sign):
            return not strict
        ay, by = sign(a[1] - point[1]), sign(b[1] - point[1])
        turn = sign(orientation(a, b, point))
        if ay <= 0 < by and turn > 0:
            winding += 1
        elif by <= 0 < ay and turn < 0:
            winding -= 1
    return winding != 0


def _transform(point, primitive):
    matrix, offset = primitive["matrix"], primitive["offset"]
    return (matrix[0][0]*point[0] + matrix[0][1]*point[1] + offset[0],
            matrix[1][0]*point[0] + matrix[1][1]*point[1] + offset[1])


def _evaluate_primitive(compiled, p, sign):
    points = compiled.points
    kind = p["kind"]
    if kind == "collinear":
        return all(sign(orientation(points[a], points[b], points[c])) == 0
                   for a, b, c in combinations(p["points"], 3))
    if kind == "parallel":
        a, b = (points[x] for x in compiled.segments[p["segments"][0]])
        c, d = (points[x] for x in compiled.segments[p["segments"][1]])
        return (not _same(a, b, sign) and not _same(c, d, sign)
                and sign((b[0]-a[0])*(d[1]-c[1]) - (b[1]-a[1])*(d[0]-c[0])) == 0)
    if kind in {"contains", "convex"}:
        vertices = [points[x] for x in compiled.polygons[p["polygon"]]]
        if not polygon_is_simple(vertices, sign):
            return False
        if kind == "contains":
            return all(_point_in_polygon(points[x], vertices, sign, p["boundary"] == "strict")
                       for x in p["points"])
        n = len(vertices)
        turns = [sign(orientation(vertices[i-1], vertices[i], vertices[(i+1) % n]))
                 for i in range(n)]
        if p["strict"]:
            return all(x > 0 for x in turns) or all(x < 0 for x in turns)
        return all(x >= 0 for x in turns) or all(x <= 0 for x in turns)
    if kind in {"symmetry", "reflection", "rotation"}:
        marked = [points[x] for x in p["points"]]
        return all(any(_same(_transform(a, p), b, sign) for b in marked) for a in marked)
    if kind == "connected":
        strokes = [tuple(points[x] for x in compiled.segments[s])
                   for s in compiled.groups[p["group"]]]
        if not strokes:
            return False
        reached = {0}
        frontier = [0]
        while frontier:
            i = frontier.pop()
            for j in range(len(strokes)):
                if j not in reached and segments_intersect(*strokes[i], *strokes[j], sign):
                    reached.add(j)
                    frontier.append(j)
        return len(reached) == len(strokes)
    if kind == "crossings":
        strokes = [tuple(points[x] for x in compiled.segments[s]) for s in p["segments"]]
        count = sum(segments_intersect(*a, *b, sign, proper=True)
                    for a, b in combinations(strokes, 2))
        if p["relation"] == "eq":
            return count == p["count"]
        return count >= p["count"] if p["relation"] == "ge" else count <= p["count"]
    raise AssertionError("compile_scene admitted an unsupported primitive")


def evaluate_compiled(compiled, sign: Callable = exact_sign):
    """Compute primitive truth from parsed geometry and certified sign decisions."""
    cache = {}

    def cached_sign(value):
        value = sp.expand(value)
        if value not in cache:
            result = sign(value)
            if result not in {-1, 0, 1}:
                raise ValueError("sign callback must return -1, 0, or 1")
            cache[value] = result
        return cache[value]

    return {p["id"]: bool(_evaluate_primitive(compiled, p, cached_sign))
            for p in compiled.primitives}


def evaluate_scene(scene, primitives):
    """Evaluate a rational-coordinate scene; no precomputed truth is accepted."""
    return evaluate_compiled(compile_scene(scene, primitives))


def sign_polynomials(compiled):
    """Return nonconstant polynomials whose signs determine all primitive values.

    Coordinate differences and all point-triple orientations are included even
    when a particular execution branch does not inspect them. This conservative
    list is what makes root-cell completeness independent of branching.
    """
    t = compiled.parameter
    if t is None:
        return []
    polys = {}

    def add(value):
        poly = sp.Poly(sp.expand(value), t, domain=sp.QQ)
        if poly.is_zero or poly.degree() <= 0:
            return
        _, integral = poly.clear_denoms()
        _, integral = integral.primitive()
        if integral.LC() < 0:
            integral = -integral
        polys[tuple(integral.all_coeffs())] = integral.as_expr()

    points = list(compiled.points.values())
    for a, b in combinations(points, 2):
        add(a[0] - b[0])
        add(a[1] - b[1])
    for a, b, c in combinations(points, 3):
        add(orientation(a, b, c))
    for names in compiled.polygons.values():
        add(_area2([compiled.points[x] for x in names]))
    for p in compiled.primitives:
        if p["kind"] == "parallel":
            a, b = (compiled.points[x] for x in compiled.segments[p["segments"][0]])
            c, d = (compiled.points[x] for x in compiled.segments[p["segments"][1]])
            add((b[0]-a[0])*(d[1]-c[1]) - (b[1]-a[1])*(d[0]-c[0]))
        if p["kind"] in {"symmetry", "reflection", "rotation"}:
            marked = [compiled.points[x] for x in p["points"]]
            for a in marked:
                image = _transform(a, p)
                for b in marked:
                    add(image[0] - b[0])
                    add(image[1] - b[1])
    return [polys[key] for key in sorted(polys, key=lambda k: (len(k), k))]
