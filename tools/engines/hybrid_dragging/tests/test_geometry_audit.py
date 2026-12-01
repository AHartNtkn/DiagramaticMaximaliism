"""Domain audits from exact coordinates, independent of producer algebra.

The production checker is domain-independent. These tests separately check that
the raw controls encode the intended geometry, rather than merely checking their
internal consistency. Numeric determinant elimination, convex clipping, hulls,
and crossing extraction here do not call either polynomial implementation.
"""
import copy
from fractions import Fraction as F
import itertools
import json
from pathlib import Path
import unittest

import checker


ROOT = Path(__file__).resolve().parents[1]


def read_world(name):
    return json.loads((ROOT / "worlds" / (name + ".json")).read_text())


def numeric_det(matrix):
    rows = [list(row) for row in matrix]
    answer = F(1)
    for col in range(len(rows)):
        pivot = next((r for r in range(col, len(rows)) if rows[r][col]), None)
        if pivot is None:
            return F(0)
        if pivot != col:
            rows[col], rows[pivot] = rows[pivot], rows[col]
            answer = -answer
        diagonal = rows[col][col]
        answer *= diagonal
        for r in range(col + 1, len(rows)):
            multiplier = rows[r][col] / diagonal
            for c in range(col + 1, len(rows)):
                rows[r][c] -= multiplier * rows[col][c]
            rows[r][col] = F(0)
    return answer


def scalar(expr, environment):
    if type(expr) is int:
        return F(expr)
    if type(expr) is str:
        return environment[expr] if expr in environment else F(expr)
    op, *args = expr
    if op == "add":
        return sum((scalar(arg, environment) for arg in args), F(0))
    if op == "mul":
        value = F(1)
        for arg in args:
            value *= scalar(arg, environment)
        return value
    if op == "neg":
        return -scalar(args[0], environment)
    if op == "sub":
        return scalar(args[0], environment) - scalar(args[1], environment)
    if op == "pow":
        return scalar(args[0], environment) ** args[1]
    if op == "det":
        return numeric_det([[scalar(entry, environment) for entry in row] for row in args[0]])
    raise AssertionError("unrecognized audit expression " + op)


def sign(value):
    return (value > 0) - (value < 0)


def condition(guard, signs):
    if type(guard) is bool:
        return guard
    if "wall" in guard:
        return signs[guard["wall"]] in guard["in"]
    if "all" in guard:
        return all(condition(child, signs) for child in guard["all"])
    if "any" in guard:
        return any(condition(child, signs) for child in guard["any"])
    return not condition(guard["not"], signs)


def coordinates(spec, parameter):
    env = dict(zip(spec["variables"], map(F, parameter)))
    return {point["id"]: tuple(scalar(e, env) for e in point["xy"]) for point in spec["scene"]["points"]}


def wall_signs(spec, parameter):
    env = dict(zip(spec["variables"], map(F, parameter)))
    return {wall["id"]: sign(scalar(wall["expr"], env)) for wall in spec["walls"]}


def turn(a, b, c):
    return (b[0]-a[0]) * (c[1]-a[1]) - (b[1]-a[1]) * (c[0]-a[0])


def twice_area(polygon):
    return sum((a[0]*b[1] - a[1]*b[0] for a, b in zip(polygon, polygon[1:] + polygon[:1])), F(0))


def hull(points):
    points = sorted(set(points))
    lower, upper = [], []
    for point in points:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    for point in reversed(points):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def convex_intersection(subject, clip):
    output = list(subject)
    for a, b in zip(clip, clip[1:] + clip[:1]):
        vertices, output = output, []
        if not vertices:
            break
        for p, q in zip(vertices, vertices[1:] + vertices[:1]):
            dp, dq = turn(a, b, p), turn(a, b, q)
            if dp >= 0:
                output.append(p)
            if (dp >= 0) != (dq >= 0):
                t = dp / (dp-dq)
                output.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
    return output


def active_faces(spec, parameter):
    signs = wall_signs(spec, parameter)
    return [fact["vertices"] for fact in spec["facts"]
            if "vertices" in fact and condition(fact["guard"], signs)]


def incircle(a, b, c, d):
    return numeric_det([[x, y, x*x+y*y, F(1)] for x, y in (a, b, c, d)])


def affine(a, b, t):
    return [F(x) + t*(F(y)-F(x)) for x, y in zip(a, b)]


class GeometryAudit(unittest.TestCase):
    def assert_partition(self, spec, parameter, triangular):
        points = coordinates(spec, parameter)
        faces = active_faces(spec, parameter)
        self.assertTrue(faces)
        self.assertEqual(len({frozenset(face) for face in faces}), len(faces))
        polygons = [[points[ident] for ident in face] for face in faces]
        for face, polygon in zip(faces, polygons):
            if triangular:
                self.assertEqual(len(face), 3)
            self.assertGreater(twice_area(polygon), 0)
            self.assertTrue(all(turn(polygon[i-1], polygon[i], polygon[(i+1) % len(polygon)]) > 0
                                for i in range(len(polygon))))
            for ident, point in points.items():
                if ident not in face:
                    self.assertLessEqual(incircle(*polygon[:3], point), 0)
        for p, q in itertools.combinations(polygons, 2):
            self.assertEqual(twice_area(convex_intersection(p, q)), 0)
        self.assertEqual(sum(map(twice_area, polygons)), twice_area(hull(points.values())))
        signs = wall_signs(spec, parameter)
        drawn = [p["vertices"] for p in spec["scene"]["polygons"] if condition(p.get("guard", True), signs)]
        self.assertEqual(drawn, faces)
        return faces

    def test_all_generic_delaunay_samples_are_positive_empty_nonoverlapping_hull_triangulations(self):
        audited = {}
        for name in ("delaunay4", "delaunay5"):
            spec = read_world(name)
            count = 0
            for sample in spec["samples"]:
                if 0 in wall_signs(spec, sample["point"]).values():
                    continue
                with self.subTest(world=name, sample=sample["id"]):
                    self.assert_partition(spec, sample["point"], triangular=True)
                count += 1
            audited[name] = count
        self.assertEqual(audited, {"delaunay4": 7, "delaunay5": 19})

    def test_cocircular_ties_are_maximal_cells_not_overlapping_triangles(self):
        four = read_world("delaunay4")
        faces = self.assert_partition(four, [0, -2], triangular=False)
        self.assertEqual({frozenset(face) for face in faces}, {frozenset("ABCD")})
        five = read_world("delaunay5")
        faces = self.assert_partition(five, [0, 2], triangular=False)
        self.assertEqual({frozenset(face) for face in faces}, {frozenset("ABCD"), frozenset("CDE")})

    def test_four_site_circle_collinearity_intersections_force_repeated_sites(self):
        spec = read_world("delaunay4")
        raw_circle = next(w["expr"] for w in spec["walls"] if w["id"] == "i0_1_2_3")
        fixed = [coordinates(spec, [0, 0])[name] for name in "ABC"]
        for a, b in itertools.combinations(fixed, 2):
            values = [scalar(raw_circle, dict(zip(spec["variables"], affine(a, b, F(t))))) for t in (0, 1, 2)]
            c0 = values[0]
            c2 = (values[2]-2*values[1]+values[0]) / 2
            c1 = values[1]-c0-c2
            self.assertEqual(c0, 0)
            self.assertNotEqual(c2, 0)
            self.assertEqual(c1, -c2)  # Exactly c2*t*(t-1), roots only the two repeated-site endpoints.
        certificate = checker.derive(spec)
        corner = next(s for s in certificate["samples"] if s["id"] == "excluded_corner")
        self.assertIn("collision_A_D", corner["facts"])
        self.assertEqual(corner["patch_radius"], "0")
        self.assertFalse(next(p for p in certificate["paths"] if p["id"] == "excluded_collision_corner")["legal"])

    def test_five_site_cocircular_collinear_corner_is_transverse_and_collision_free(self):
        spec = read_world("delaunay5")
        points = coordinates(spec, [0, 2])
        self.assertEqual(len(set(points.values())), 5)
        self.assertEqual(incircle(*(points[i] for i in "ABCD")), 0)
        self.assertEqual(turn(*(points[i] for i in "ADE")), 0)
        self.assertLess(incircle(*(points[i] for i in "ABCE")), 0)
        walls = {w["id"]: w["expr"] for w in spec["walls"]}
        gradients = []
        for ident in ("i0_1_2_4", "o0_3_4"):
            row = []
            for coordinate in range(2):
                plus, minus = [F(0), F(2)], [F(0), F(2)]
                plus[coordinate] += 1
                minus[coordinate] -= 1
                row.append((scalar(walls[ident], dict(zip(spec["variables"], plus))) -
                            scalar(walls[ident], dict(zip(spec["variables"], minus)))) / 2)
            gradients.append(row)
        self.assertEqual(gradients, [[F(0), F(-32)], [F(-3), F(3)]])
        self.assertNotEqual(numeric_det(gradients), 0)

    def audit_signed_path(self, spec, raw_path, path_certificate):
        point_ids = [p["id"] for p in spec["scene"]["points"]]
        derived_word = []
        for a, b, edge in zip(raw_path["vertices"], raw_path["vertices"][1:], path_certificate["edges"]):
            start, end = coordinates(spec, a), coordinates(spec, b)
            events = {}
            for i, j in itertools.combinations(point_ids, 2):
                initial = start[i][0] - start[j][0]
                slope = end[i][0] - end[j][0] - initial
                if slope:
                    t = -initial / slope
                    if 0 < t < 1:
                        events.setdefault(t, []).append((i, j))
            times = sorted(events)
            self.assertEqual(len(times), len(edge["joint"]["events"]))
            for index, (t, event) in enumerate(zip(times, edge["joint"]["events"])):
                lo, hi = map(F, event["root"]["interval"])
                self.assertTrue(lo == t == hi if event["root"]["exact"] is not None else lo < t < hi)
                before_t = ((times[index-1] if index else F(0)) + t) / 2
                after_t = (t + (times[index+1] if index+1 < len(times) else F(1))) / 2
                before = coordinates(spec, affine(a, b, before_t))
                after = coordinates(spec, affine(a, b, after_t))
                at = coordinates(spec, affine(a, b, t))
                before_order = sorted(point_ids, key=lambda ident: before[ident][0])
                after_order = sorted(point_ids, key=lambda ident: after[ident][0])
                self.assertEqual(event["at_signs"], list(wall_signs(spec, affine(a, b, t)).values()))
                self.assertEqual(event["before_signs"], list(wall_signs(spec, affine(a, b, before_t)).values()))
                self.assertEqual(event["after_signs"], list(wall_signs(spec, affine(a, b, after_t)).values()))
                if len(events[t]) > 1:
                    self.assertEqual(event["action_status"], "ambiguous_simultaneous")
                    continue
                i, j = events[t][0]
                rank = min(before_order.index(i), before_order.index(j))
                self.assertEqual(abs(before_order.index(i)-before_order.index(j)), 1)
                left, right = before_order[rank:rank+2]
                swapped = before_order[:]
                swapped[rank:rank+2] = [right, left]
                self.assertEqual(after_order, swapped)
                self.assertNotEqual(at[left][1], at[right][1])
                action = ("s" if at[left][1] > at[right][1] else "S") + str(rank+1)
                self.assertEqual(event["actions"], [action])
                self.assertEqual(event["action_status"], "ordered")
                derived_word.append(action)
        return derived_word

    def test_strand_action_rank_and_sign_follow_coordinates_in_both_directions(self):
        for name in ("strands3", "strands4"):
            spec = read_world(name)
            originals = copy.deepcopy(spec["paths"])
            for path in originals:
                reverse = copy.deepcopy(path)
                reverse["id"] = path["id"] + "_audit_reverse"
                reverse["vertices"].reverse()
                spec["paths"].append(reverse)
            certificate = checker.derive(spec)
            cert_paths = {p["id"]: p for p in certificate["paths"]}
            for path in spec["paths"]:
                with self.subTest(world=name, path=path["id"]):
                    self.audit_signed_path(spec, path, cert_paths[path["id"]])

    def test_cover_cut_action_has_the_correct_signed_winding_for_three_sheets(self):
        spec = read_world("branch_cover")
        original = next(p for p in spec["paths"] if p["id"] == "one_turn")
        reverse = copy.deepcopy(original)
        reverse["id"] = "audit_reverse_turn"
        reverse["vertices"].reverse()
        spec["paths"].append(reverse)
        certificate = checker.derive(spec)
        corner = next(c for c in spec["corners"] if c["degree"] == 3)
        generators = corner["generators"]
        for path in (original, reverse):
            winding = 0
            for a, b in zip(path["vertices"], path["vertices"][1:]):
                a, b = list(map(F, a)), list(map(F, b))
                if a[1]*b[1] < 0:
                    t = -a[1] / (b[1]-a[1])
                    if affine(a, b, t)[0] < 0:
                        winding += 1 if a[1] > 0 else -1
            cert_path = next(p for p in certificate["paths"] if p["id"] == path["id"])
            actions = [a for edge in cert_path["edges"] for event in edge["joint"]["events"] for a in event["actions"]]
            permutation = list(range(3))
            for action in actions:
                self.assertIn(action, generators)
                permutation = [generators[action][i] for i in permutation]
            self.assertEqual(permutation, [(i+winding) % 3 for i in range(3)])

    def test_independent_wall_latches_can_forge_an_impossible_sign_vector(self):
        spec = {"schema": "q72-1", "variables": ["x", "y"], "bounds": [[-2, 2], [-2, 2]], "eta": "1/4",
                "walls": [{"id": "x", "expr": "x", "scale": 1}, {"id": "y", "expr": "y", "scale": 1},
                          {"id": "sum", "expr": ["add", "x", "y"], "scale": 1}],
                "facts": [{"id": "impossible", "guard": {"all": [
                    {"wall": "x", "in": [1]}, {"wall": "y", "in": [1]}, {"wall": "sum", "in": [-1]}]}}],
                "traces": [{"id": "witness", "points": [["1/2", "-1"], ["-1/8", "1/4"]]}]}
        certificate = checker.derive(spec)
        states = certificate["traces"][0]["states"]
        self.assertEqual(states[0]["actual_signs"], [1, -1, -1])
        self.assertEqual(states[1]["actual_signs"], [-1, 1, 1])
        self.assertEqual(states[1]["retained_signs"], [1, -1, -1])
        actual_values = [F(-1, 8), F(1, 4), F(1, 8)]
        independent = [sign(value) if abs(value) >= F(1, 4) else old
                       for value, old in zip(actual_values, states[0]["retained_signs"])]
        self.assertEqual(independent, [1, 1, -1])
        states[1]["retained_signs"] = independent
        states[1]["retained_state"] = ["impossible"]
        with self.assertRaises(checker.CheckError):
            checker.verify(spec, certificate)


if __name__ == "__main__":
    unittest.main()
