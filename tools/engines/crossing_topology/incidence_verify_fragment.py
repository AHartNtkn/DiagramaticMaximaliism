"""Exact incidence certificates. Self-contained; concatenate into checker.py.

Only verify_incidence is public. Every helper/import is prefixed inc_.
The checker accepts certificates, never constructs coordinates or trusts a name.
"""
from collections import Counter as inc_Counter
from fractions import Fraction as inc_Fraction
from itertools import combinations as inc_combinations, product as inc_product
import re as inc_re
from math import isqrt as inc_isqrt


def inc_need(condition, message):
    if not condition:
        raise ValueError("incidence: " + message)


def inc_keys(value, required, optional=()):
    inc_need(type(value) is dict, "expected an object")
    inc_need(set(required) <= set(value) <= set(required) | set(optional),
             "missing or unknown object key")


def inc_int(value, low=0):
    inc_need(type(value) is int and value >= low, "invalid integer")
    return value


def inc_name(value):
    inc_need(type(value) is str and 1 <= len(value) <= 128, "invalid identifier")
    return value


def inc_rat(value):
    inc_need(type(value) is str and len(value) <= 128 and
             inc_re.fullmatch(r"-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?", value),
             "rational must be a canonical integer or fraction string")
    out = inc_Fraction(value)
    inc_need(str(out) == value, "rational is not in canonical form")
    return out



def inc_sign(value):
    return (value > 0) - (value < 0)


def inc_radical_sign(a, b, d):
    """Sign of a+b*sqrt(d), using ordered-field arithmetic only; d >= 0."""
    inc_need(d >= 0, "negative squared radical")
    if d == 0 or b == 0:
        return inc_sign(a)
    if a == 0:
        return inc_sign(b)
    if inc_sign(a) == inc_sign(b):
        return inc_sign(a)
    comparison = inc_sign(a * a - b * b * d)
    return inc_sign(a) * comparison


class inc_Quadratic:
    """Exact a+b*sqrt(d) in a fixed real quadratic field."""
    __slots__ = ("a", "b", "d")

    def __init__(self, a, b, d):
        self.a, self.b, self.d = inc_Fraction(a), inc_Fraction(b), d

    def inc_coerce(self, other):
        if isinstance(other, inc_Quadratic):
            inc_need(other.d == self.d, "mixed quadratic fields")
            return other
        if type(other) is int or isinstance(other, inc_Fraction):
            return inc_Quadratic(other, 0, self.d)
        return NotImplemented

    def __add__(self, other):
        other = self.inc_coerce(other)
        if other is NotImplemented:
            return NotImplemented
        return inc_Quadratic(self.a + other.a, self.b + other.b, self.d)

    __radd__ = __add__

    def __neg__(self):
        return inc_Quadratic(-self.a, -self.b, self.d)

    def __sub__(self, other):
        other = self.inc_coerce(other)
        return NotImplemented if other is NotImplemented else self + (-other)

    def __rsub__(self, other):
        other = self.inc_coerce(other)
        return NotImplemented if other is NotImplemented else other + (-self)

    def __mul__(self, other):
        other = self.inc_coerce(other)
        if other is NotImplemented:
            return NotImplemented
        return inc_Quadratic(self.a * other.a + self.d * self.b * other.b,
                             self.a * other.b + self.b * other.a, self.d)

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = self.inc_coerce(other)
        if other is NotImplemented:
            return NotImplemented
        denominator = other.a * other.a - self.d * other.b * other.b
        inc_need(denominator != 0, "division by zero in quadratic field")
        return inc_Quadratic((self.a * other.a - self.d * self.b * other.b) / denominator,
                             (self.b * other.a - self.a * other.b) / denominator, self.d)

    def __rtruediv__(self, other):
        other = self.inc_coerce(other)
        return NotImplemented if other is NotImplemented else other / self

    def __pow__(self, exponent):
        inc_need(type(exponent) is int and exponent >= 0, "unsupported quadratic-field power")
        value = inc_Quadratic(1, 0, self.d)
        for _ in range(exponent):
            value = value * self
        return value

    def __eq__(self, other):
        other = self.inc_coerce(other)
        return False if other is NotImplemented else self.a == other.a and self.b == other.b

    def __hash__(self):
        if self.b == 0:
            return hash(self.a)
        return hash((self.a, self.b, self.d))

    def inc_compare(self, other):
        other = self.inc_coerce(other)
        if other is NotImplemented:
            return NotImplemented
        return inc_radical_sign(self.a - other.a, self.b - other.b, self.d)

    def __lt__(self, other):
        value = self.inc_compare(other)
        return NotImplemented if value is NotImplemented else value < 0

    def __le__(self, other):
        value = self.inc_compare(other)
        return NotImplemented if value is NotImplemented else value <= 0

    def __gt__(self, other):
        value = self.inc_compare(other)
        return NotImplemented if value is NotImplemented else value > 0

    def __ge__(self, other):
        value = self.inc_compare(other)
        return NotImplemented if value is NotImplemented else value >= 0

    def __bool__(self):
        return self.a != 0 or self.b != 0


def inc_coordinate(value, quadratic_field):
    if quadratic_field is None:
        return inc_rat(value)
    inc_need(type(value) is list and len(value) == 2, "quadratic coordinate must be [a,b]")
    return inc_Quadratic(inc_rat(value[0]), inc_rat(value[1]), quadratic_field)


def inc_roots_in_unit_interval(a, b, c):
    """Return (transverse roots, tangent roots) of a*t^2+b*t+c, a>0."""
    inc_need(a > 0, "quadratic leading coefficient must be positive")
    discriminant = b * b - 4 * a * c
    if discriminant < 0:
        return 0, 0
    if discriminant == 0:
        root = -b / (2 * a)
        return 0, int(0 <= root <= 1)
    count = 0
    for radical_sign in (-1, 1):
        if inc_radical_sign(-b, radical_sign, discriminant) >= 0 and \
           inc_radical_sign(-b - 2 * a, radical_sign, discriminant) <= 0:
            count += 1
    return count, 0


def inc_intersections(coords, primitives, blocks):
    """Count unmarked primitive-pair intersections, not distinct locations."""
    out = {"segment_segment_crossings": 0, "segment_circle_crossings": 0,
           "segment_circle_tangencies": 0, "circle_circle_crossings": 0,
           "circle_circle_tangencies": 0, "marked_pair_intersections": 0}
    for i, j in inc_combinations(range(len(primitives)), 2):
        first, second = primitives[i], primitives[j]
        marked = len(blocks[i] & blocks[j])
        out["marked_pair_intersections"] += marked
        if first[0] == second[0] == "segment":
            a, b = (coords[k] for k in first[1])
            c, d = (coords[k] for k in second[1])
            vx, vy, wx, wy = b[0] - a[0], b[1] - a[1], d[0] - c[0], d[1] - c[1]
            denominator = vx * wy - vy * wx
            if denominator == 0:
                inc_need(inc_det(a, b, c) != 0, "coincident straight supports")
                total = 0
            else:
                t = ((c[0] - a[0]) * wy - (c[1] - a[1]) * wx) / denominator
                u = ((c[0] - a[0]) * vy - (c[1] - a[1]) * vx) / denominator
                total = int(0 <= t <= 1 and 0 <= u <= 1)
            inc_need(total >= marked, "marked line intersection missing from segments")
            out["segment_segment_crossings"] += total - marked
        elif first[0] == second[0] == "circle":
            u1, v1, w1 = first[1]
            u2, v2, w2 = second[1]
            lx, ly, lc = u1 - u2, v1 - v2, w1 - w2
            if lx == ly == 0:
                inc_need(lc != 0, "coincident circles")
                cross, touch = 0, 0
            else:
                x, y = (-lc / lx, 0) if lx != 0 else (0, -lc / ly)
                dx, dy = -ly, lx
                qa = dx * dx + dy * dy
                qb = 2 * x * dx + 2 * y * dy + u1 * dx + v1 * dy
                qc = x * x + y * y + u1 * x + v1 * y + w1
                discriminant = qb * qb - 4 * qa * qc
                cross, touch = (2, 0) if discriminant > 0 else ((0, 1) if discriminant == 0 else (0, 0))
            inc_need(cross + touch >= marked, "missing marked circle intersection")
            out["circle_circle_crossings"] += cross - marked if cross else 0
            out["circle_circle_tangencies"] += touch - marked if touch else 0
        else:
            seg, circle = (first, second) if first[0] == "segment" else (second, first)
            a, b = (coords[k] for k in seg[1])
            dx, dy = b[0] - a[0], b[1] - a[1]
            x, y = a
            u, v, w = circle[1]
            qa = dx * dx + dy * dy
            qb = 2 * x * dx + 2 * y * dy + u * dx + v * dy
            qc = x * x + y * y + u * x + v * y + w
            cross, touch = inc_roots_in_unit_interval(qa, qb, qc)
            inc_need(cross + touch >= marked, "missing marked line-circle intersection")
            out["segment_circle_crossings"] += cross - marked if cross else 0
            out["segment_circle_tangencies"] += touch - marked if touch else 0
    out["unmarked_pair_crossings"] = sum(out[k] for k in ("segment_segment_crossings", "segment_circle_crossings", "circle_circle_crossings"))
    out["unmarked_pair_tangencies"] = out["segment_circle_tangencies"] + out["circle_circle_tangencies"]
    return out


def inc_perm_list(obj, n):
    inc_keys(obj, ("order", "permutations"))
    inc_int(obj["order"], 1)
    inc_need(type(obj["permutations"]) is list, "permutations must be a list")
    found = []
    for p in obj["permutations"]:
        inc_need(type(p) is list and len(p) == n and
                 all(type(i) is int for i in p) and set(p) == set(range(n)),
                 "not a point permutation")
        found.append(tuple(p))
    inc_need(len(set(found)) == len(found) == obj["order"],
             "duplicate permutations or incorrect group order")
    inc_need(found == sorted(found), "permutation list must be lexicographically sorted")
    return found


def inc_all_automorphisms(n, blocks):
    """Exact backtracking using restricted-block multisets at every depth."""
    inc_need(n <= 12, "automorphism enumeration supports at most 12 points")
    family = [frozenset(b) for b in blocks]
    signatures = [tuple(sorted(len(b) for b in family if i in b)) for i in range(n)]
    mapping = {}
    used = set()
    result = []

    def inc_recurse():
        if len(mapping) == n:
            result.append(tuple(mapping[i] for i in range(n)))
            return
        # This ordering changes only the search, not the accepted permutations.
        i = min((j for j in range(n) if j not in mapping),
                key=lambda j: (sum(signatures[j] == signatures[k] for k in range(n)
                                   if k not in used), j))
        for image in range(n):
            if image in used or signatures[i] != signatures[image]:
                continue
            mapping[i] = image
            used.add(image)
            left = inc_Counter((len(b), tuple(sorted(mapping[p] for p in b if p in mapping)))
                               for b in family)
            right = inc_Counter((len(b), tuple(sorted(p for p in b if p in used)))
                                for b in family)
            if left == right:
                inc_recurse()
            used.remove(image)
            del mapping[i]

    inc_recurse()
    return sorted(result)


def inc_finite_model(model, points, blocks):
    inc_keys(model, ("geometry", "modulus", "point_coordinates"))
    p = inc_int(model["modulus"], 2)
    inc_need(p <= 31 and all(p % d for d in range(2, p) if d * d <= p),
             "finite-model modulus must be a prime at most 31")
    geom = model["geometry"]
    inc_need(geom in ("affine_plane", "projective_plane"), "unknown finite model")
    dimension = 2 if geom == "affine_plane" else 3
    coords = model["point_coordinates"]
    inc_need(type(coords) is list and len(coords) == len(points), "finite point count mismatch")
    vectors = []
    for v in coords:
        inc_need(type(v) is list and len(v) == dimension and
                 all(type(a) is int and 0 <= a < p for a in v),
                 "invalid finite-field coordinate")
        vectors.append(tuple(v))
    inc_need(len(set(vectors)) == len(vectors), "duplicate finite-field points")
    if geom == "affine_plane":
        expected_points = set(inc_product(range(p), repeat=2))
        normals = [(0, 1)] + [(1, a) for a in range(p)]
        expected_blocks = {frozenset(i for i, v in enumerate(vectors)
                                    if sum(a * b for a, b in zip(normal, v)) % p == c)
                           for normal in normals for c in range(p)}
    else:
        def inc_normalized(v):
            return any(v) and next(a for a in v if a) == 1
        expected_points = {v for v in inc_product(range(p), repeat=3) if inc_normalized(v)}
        expected_blocks = {frozenset(i for i, v in enumerate(vectors)
                                    if sum(a * b for a, b in zip(normal, v)) % p == 0)
                           for normal in expected_points}
    inc_need(set(vectors) == expected_points, "finite-model point list is incomplete")
    inc_need(set(map(frozenset, blocks)) == expected_blocks, "finite-model lines do not match")


def inc_sg(cert, points, block_names, blocks):
    inc_keys(cert, ("pair_cover", "noncollinear"))
    pindex = {p: i for i, p in enumerate(points)}
    bindex = {b: i for i, b in enumerate(block_names)}
    inc_need(type(cert["pair_cover"]) is list, "SG pair cover must be a list")
    covered = set()
    for entry in cert["pair_cover"]:
        inc_need(type(entry) is list and len(entry) == 3, "invalid SG cover entry")
        a, b, line = entry
        inc_need(type(a) is str and type(b) is str and type(line) is str and
                 a in pindex and b in pindex and line in bindex, "unknown SG identifier")
        i, j = pindex[a], pindex[b]
        inc_need(i < j and (i, j) not in covered, "duplicate or unordered SG pair")
        block = blocks[bindex[line]]
        inc_need(i in block and j in block and len(block) >= 3,
                 "SG pair lacks a third collinear point")
        covered.add((i, j))
    inc_need(covered == set(inc_combinations(range(len(points)), 2)), "SG cover is incomplete")
    witness = cert["noncollinear"]
    inc_keys(witness, ("block", "on", "off"))
    inc_need(type(witness["block"]) is str and witness["block"] in bindex,
             "unknown SG noncollinearity block")
    on = witness["on"]
    off = witness["off"]
    inc_need(type(on) is list and len(on) == 2 and all(type(a) is str for a in on)
             and on[0] != on[1] and all(a in pindex for a in on)
             and type(off) is str and off in pindex, "invalid noncollinearity witness")
    block = blocks[bindex[witness["block"]]]
    inc_need(all(pindex[a] in block for a in on) and pindex[off] not in block,
             "noncollinearity is not forced by exact supporting-line incidence")
    return {"method": "sylvester_gallai", "pair_count": len(covered),
            "straight_realizable": False}


def inc_pseudoline(cert, points, blocks):
    inc_keys(cert, ("point_count", "edge_count", "euler_characteristic", "simple_edge_bound"))
    for key in cert:
        inc_int(cert[key], 0)
    n = len(points)
    inc_need(n >= 3 and all(len(b) >= 3 for b in blocks),
             "pseudoline subdivision needs at least three points per line")
    inc_need(all(len(a & b) == 1 for a, b in inc_combinations(blocks, 2)),
             "each two projective pseudolines must meet at exactly one declared point")
    inc_need(all(sum(i in b for b in blocks) >= 2 for i in range(n)),
             "every declared point must be an intersection")
    edges = sum(map(len, blocks))
    inc_need(cert == {"point_count": n, "edge_count": edges,
                      "euler_characteristic": 1, "simple_edge_bound": 3 * n - 3},
             "incorrect projective-plane Euler arithmetic")
    inc_need(edges > 3 * n - 3, "projective-plane edge bound is not violated")
    return {"method": "projective_pseudoline_simple_graph_euler", "vertices": n,
            "edges": edges, "upper_edge_bound": 3 * n - 3, "realizable": False}


def inc_det(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def inc_distance2(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def inc_local_relations(coords, primitives, blocks):
    """Necessary topological invariants, not a complete isotopy decision."""
    endpoint_flags = set()
    intersection_flags = set()
    for j, primitive in enumerate(primitives):
        if primitive[0] == "segment":
            for i in primitive[1]:
                endpoint_flags.add((j, i))
    for a, b in inc_combinations(range(len(primitives)), 2):
        pa, pb = primitives[a], primitives[b]
        if pa[0] == "segment" and pb[0] == "segment":
            continue
        for i in blocks[a] & blocks[b]:
            x, y = coords[i]
            if pa[0] == "circle" and pb[0] == "circle":
                u1, v1, _ = pa[1]
                u2, v2, _ = pb[1]
                derivative = (2 * x + u1) * (2 * y + v2) - (2 * y + v1) * (2 * x + u2)
            else:
                seg = pa if pa[0] == "segment" else pb
                circ = pb if pa[0] == "segment" else pa
                if i in seg[1]:
                    continue
                s, t = (coords[k] for k in seg[1])
                dx, dy = t[0] - s[0], t[1] - s[1]
                u, v, _ = circ[1]
                derivative = (2 * x + u) * dx + (2 * y + v) * dy
            intersection_flags.add((min(a, b), max(a, b), i,
                                    "touch" if derivative == 0 else "cross"))
    return endpoint_flags, intersection_flags


def inc_realization(realization, points, block_names, blocks, automorphisms, has_sg):
    inc_keys(realization, ("id", "decoder", "points", "primitives", "curved_count",
                           "noncollinear", "symmetry", "intersection_counts"), ("curve_minimum", "quadratic_field"))
    inc_name(realization["id"])
    inc_need(realization["decoder"] == "marked_point_on_support", "unsupported incidence decoder")
    inc_keys(realization["points"], points)
    quadratic_field = realization.get("quadratic_field")
    if quadratic_field is not None:
        inc_need(type(quadratic_field) is int and 2 <= quadratic_field <= 31 and
                 inc_isqrt(quadratic_field) ** 2 != quadratic_field, "invalid real quadratic field")
    coords = []
    for name in points:
        xy = realization["points"][name]
        inc_need(type(xy) is list and len(xy) == 2, "coordinate must be a rational pair")
        coords.append(tuple(inc_coordinate(value, quadratic_field) for value in xy))
    inc_need(len(set(coords)) == len(coords), "geometric points must be distinct")
    pindex = {p: i for i, p in enumerate(points)}
    noncollinear = realization["noncollinear"]
    inc_need(type(noncollinear) is list and len(noncollinear) == 3 and
             all(type(p) is str and p in pindex for p in noncollinear),
             "invalid geometric noncollinearity triple")
    inc_need(inc_det(*(coords[pindex[p]] for p in noncollinear)) != 0,
             "geometric witness is collinear")
    inc_keys(realization["primitives"], block_names)
    primitive_data = []
    for name, members in zip(block_names, blocks):
        p = realization["primitives"][name]
        inc_need(type(p) is dict and p.get("kind") in ("segment", "circle"),
                 "unsupported primitive kind")
        if p["kind"] == "segment":
            inc_keys(p, ("kind", "endpoints"))
            endpoints = p["endpoints"]
            inc_need(type(endpoints) is list and len(endpoints) == 2 and
                     all(type(a) is str and a in pindex for a in endpoints)
                     and endpoints[0] != endpoints[1], "invalid segment endpoints")
            ends = tuple(pindex[a] for a in endpoints)
            inc_need(set(ends) <= members, "segment endpoints must be incident marked points")
            a, b = (coords[i] for i in ends)
            length2 = inc_distance2(a, b)
            for i, point in enumerate(coords):
                on_support = inc_det(a, b, point) == 0
                inc_need(on_support == (i in members), "false or missing supporting-line incidence")
                if i in members:
                    tnum = sum((point[k] - a[k]) * (b[k] - a[k]) for k in range(2))
                    inc_need(0 <= tnum <= length2, "segment fails to span an incident point")
            primitive_data.append(("segment", ends))
        else:
            inc_keys(p, ("kind", "equation"))
            eq = p["equation"]
            inc_need(type(eq) is list and len(eq) == 3, "circle needs three normalized coefficients")
            u, v, w = map(inc_rat, eq)
            inc_need(u * u + v * v - 4 * w > 0, "circle radius must be positive")
            inc_need(len(members) >= 3 and any(inc_det(*(coords[i] for i in triple)) != 0
                                             for triple in inc_combinations(sorted(members), 3)),
                     "circle must have three noncollinear incident points")
            for i, (x, y) in enumerate(coords):
                inc_need((x * x + y * y + u * x + v * y + w == 0) == (i in members),
                         "false or missing circle incidence")
            primitive_data.append(("circle", (u, v, w)))
    intersection_counts = inc_intersections(coords, primitive_data, blocks)
    inc_keys(realization["intersection_counts"], intersection_counts)
    inc_need(all(type(v) is int and v >= 0 for v in realization["intersection_counts"].values())
             and realization["intersection_counts"] == intersection_counts,
             "incorrect unmarked primitive-pair intersection counts")
    curved = sum(p[0] == "circle" for p in primitive_data)
    inc_need(type(realization["curved_count"]) is int and realization["curved_count"] == curved,
             "incorrect curved primitive count")
    family_index = {b: i for i, b in enumerate(blocks)}
    kinds = [p[0] for p in primitive_data]
    distances = [[inc_distance2(a, b) for b in coords] for a in coords]
    endpoints, local = inc_local_relations(coords, primitive_data, blocks)
    colored, metric, topology_upper = [], [], []
    for perm in automorphisms:
        line_perm = [family_index[frozenset(perm[i] for i in block)] for block in blocks]
        if any(kinds[j] != kinds[line_perm[j]] for j in range(len(blocks))):
            continue
        colored.append(perm)
        endpoint_image = {(line_perm[j], perm[i]) for j, i in endpoints}
        local_image = {(min(line_perm[a], line_perm[b]), max(line_perm[a], line_perm[b]),
                        perm[i], kind) for a, b, i, kind in local}
        if endpoint_image == endpoints and local_image == local:
            topology_upper.append(perm)
        if endpoint_image == endpoints and all(distances[i][j] == distances[perm[i]][perm[j]]
                                               for i in range(len(points)) for j in range(i)):
            metric.append(perm)
    symmetry = realization["symmetry"]
    inc_keys(symmetry, ("primitive_colored", "euclidean"), ("topological",))
    inc_need(inc_perm_list(symmetry["primitive_colored"], len(points)) == colored,
             "incorrect primitive-colored combinatorial subgroup")
    inc_need(inc_perm_list(symmetry["euclidean"], len(points)) == metric,
             "incorrect Euclidean visual automorphism subgroup")
    topology_result = {"status": "not_certified", "lower_bound": len(metric),
                       "upper_bound": len(topology_upper)}
    if "topological" in symmetry:
        top = symmetry["topological"]
        inc_keys(top, ("order", "permutations", "proof"))
        inc_need(top["proof"] == "local_invariants_equal_isometries", "unknown topological-group proof")
        inc_need(topology_upper == metric, "topological bounds do not coincide")
        inc_need(inc_perm_list({"order": top["order"], "permutations": top["permutations"]},
                              len(points)) == metric, "incorrect topological visual group")
        topology_result = {"status": "exact", "order": len(metric)}
    minimum_result = None
    if "curve_minimum" in realization:
        minimum = realization["curve_minimum"]
        inc_keys(minimum, ("method", "value"))
        inc_int(minimum["value"], 0)
        if minimum["method"] == "sg_plus_upper":
            inc_need(has_sg and minimum["value"] == curved == 1,
                     "SG lower bound and curved upper bound do not meet at one")
        else:
            inc_need(minimum["method"] == "nonnegative_plus_upper" and minimum["value"] == curved == 0,
                     "invalid zero-curvature optimum proof")
        minimum_result = minimum["value"]
    return {"id": realization["id"], "curved_count": curved,
            "curve_minimum": minimum_result, "exact_incidence": True,
            "coordinate_field": "Q" if quadratic_field is None else "Q(sqrt(" + str(quadratic_field) + "))",
            "intersection_counts": intersection_counts,
            "primitive_colored_order": len(colored), "euclidean_order": len(metric),
            "topological": topology_result}


def verify_incidence(c):
    """Validate a q63.incidence.v1 certificate; return only recomputed facts."""
    inc_keys(c, ("schema", "kind", "id", "points", "blocks", "automorphisms", "realizations"),
             ("finite_model", "sg_obstruction", "pseudoline_obstruction"))
    inc_need(c["schema"] == "q63.incidence.v1" and c["kind"] == "incidence", "wrong schema or kind")
    inc_name(c["id"])
    points = c["points"]
    inc_need(type(points) is list and 3 <= len(points) <= 12, "point count must lie between 3 and 12")
    for point in points:
        inc_name(point)
    inc_need(len(set(points)) == len(points), "duplicate point identifier")
    index = {p: i for i, p in enumerate(points)}
    inc_need(type(c["blocks"]) is list and len(c["blocks"]) >= 2, "at least two blocks required")
    block_names, blocks = [], []
    seen_pairs = set()
    for block in c["blocks"]:
        inc_keys(block, ("id", "points"))
        name = inc_name(block["id"])
        inc_need(name not in block_names, "duplicate block identifier")
        members = block["points"]
        inc_need(type(members) is list and len(members) >= 2 and
                 all(type(p) is str and p in index for p in members) and
                 len(set(members)) == len(members), "invalid block point list")
        b = frozenset(index[p] for p in members)
        pairs = set(inc_combinations(sorted(b), 2))
        inc_need(not (pairs & seen_pairs), "two blocks cannot contain the same point pair")
        seen_pairs |= pairs
        block_names.append(name)
        blocks.append(b)
    if "finite_model" in c:
        inc_finite_model(c["finite_model"], points, blocks)
    automorphisms = inc_all_automorphisms(len(points), blocks)
    inc_need(inc_perm_list(c["automorphisms"], len(points)) == automorphisms,
             "claimed automorphism group is not exhaustive and exact")
    sg = inc_sg(c["sg_obstruction"], points, block_names, blocks) if "sg_obstruction" in c else None
    pseudoline = inc_pseudoline(c["pseudoline_obstruction"], points, blocks) if "pseudoline_obstruction" in c else None
    inc_need(type(c["realizations"]) is list, "realizations must be a list")
    ids, realizations = set(), []
    for r in c["realizations"]:
        result = inc_realization(r, points, block_names, blocks, automorphisms, sg is not None)
        inc_need(result["id"] not in ids, "duplicate realization identifier")
        ids.add(result["id"])
        realizations.append(result)
    inc_need(sg is not None or pseudoline is not None or realizations,
             "certificate makes no checked mathematical claim")
    return {"id": c["id"], "point_count": len(points), "block_count": len(blocks),
            "automorphism_order": len(automorphisms), "sg_obstruction": sg,
            "pseudoline_obstruction": pseudoline, "realizations": realizations}
