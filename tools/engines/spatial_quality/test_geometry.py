"""Exact-geometry regression tests; run: python -m unittest test_geometry."""
import unittest

import geometry


def scene(points, segments=None, polygons=None, groups=None):
    return {"points": points, "segments": segments or {},
            "polygons": polygons or {}, "groups": groups or {}}


class GeometryTests(unittest.TestCase):
    def truth(self, s, **p):
        return geometry.evaluate_scene(s, [{"id": "p", **p}])["p"]

    def test_exact_collinearity_with_repeated_start_point(self):
        s = scene({"a": [0, 0], "b": [0, 0], "c": [1, 0], "d": [0, 1]})
        self.assertFalse(self.truth(s, kind="collinear", points=list(s["points"])))
        self.assertTrue(self.truth(s, kind="collinear", points=["a", "b", "c"]))

    def test_zero_length_segment_is_not_parallel(self):
        s = scene({"a": [0, 0], "b": [1, 0], "c": [2, 0]},
                  {"zero": ["a", "a"], "ab": ["a", "b"], "bc": ["b", "c"]})
        self.assertFalse(self.truth(s, kind="parallel", segments=["zero", "ab"]))
        self.assertTrue(self.truth(s, kind="parallel", segments=["ab", "bc"]))

    def test_closed_and_strict_polygon_containment(self):
        s = scene({"a": [0, 0], "b": [2, 0], "c": [2, 2], "d": [0, 2],
                   "x": [1, 0], "y": [1, 1]}, polygons={"square": ["a", "b", "c", "d"]})
        self.assertTrue(self.truth(s, kind="contains", polygon="square", points=["x", "y"]))
        self.assertFalse(self.truth(s, kind="contains", polygon="square", points=["x"], boundary="strict"))
        self.assertTrue(self.truth(s, kind="contains", polygon="square", points=["y"], boundary="strict"))

    def test_concave_polygon_winding_and_invalid_bowtie(self):
        s = scene({"a": [0, 0], "b": [3, 0], "c": [3, 3], "d": [1, 1], "e": [0, 3],
                   "in": ["1/2", 1], "out": ["3/2", "5/2"]},
                  polygons={"notch": ["a", "b", "c", "d", "e"],
                            "bow": ["a", "c", "b", "e"]})
        self.assertTrue(self.truth(s, kind="contains", polygon="notch", points=["in"]))
        self.assertFalse(self.truth(s, kind="contains", polygon="notch", points=["out"]))
        self.assertFalse(self.truth(s, kind="contains", polygon="bow", points=["in"]))
        self.assertFalse(self.truth(s, kind="convex", polygon="notch"))
        self.assertFalse(self.truth(s, kind="convex", polygon="bow"))

    def test_weak_convexity_and_backtracking_degeneracy(self):
        s = scene({"a": [0, 0], "b": [1, 0], "c": [2, 0], "d": [2, 2], "e": [0, 2]},
                  polygons={"weak": ["a", "b", "c", "d", "e"],
                            "back": ["a", "c", "b", "d", "e"]})
        self.assertTrue(self.truth(s, kind="convex", polygon="weak", strict=False))
        self.assertFalse(self.truth(s, kind="convex", polygon="weak", strict=True))
        self.assertFalse(self.truth(s, kind="convex", polygon="back", strict=False))

    def test_finite_set_reflection_and_rotation(self):
        s = scene({"a": [-1, -1], "b": [1, -1], "c": [1, 1], "d": [-1, 1]})
        self.assertTrue(self.truth(s, kind="symmetry", points=list(s["points"]),
                                  matrix=[[-1, 0], [0, 1]], offset=[0, 0]))
        self.assertTrue(self.truth(s, kind="symmetry", points=list(s["points"]),
                                  matrix=[[0, -1], [1, 0]], offset=[0, 0]))
        self.assertFalse(self.truth(s, kind="symmetry", points=["a", "b", "c"],
                                   matrix=[[0, -1], [1, 0]], offset=[0, 0]))
        with self.assertRaises(ValueError):
            self.truth(s, kind="symmetry", points=["a"], matrix=[[2, 0], [0, 1]], offset=[0, 0])

    def test_connectivity_uses_geometric_intersections(self):
        s = scene({"a": [-1, 0], "b": [1, 0], "c": [0, -1], "d": [0, 1],
                   "e": [3, 3], "f": [4, 4], "o": [0, 0]},
                  {"h": ["a", "b"], "v": ["c", "d"], "far": ["e", "f"], "dot": ["o", "o"]},
                  groups={"cross": ["h", "v", "dot"], "apart": ["h", "far"], "empty": []})
        self.assertTrue(self.truth(s, kind="connected", group="cross"))
        self.assertFalse(self.truth(s, kind="connected", group="apart"))
        self.assertFalse(self.truth(s, kind="connected", group="empty"))

    def test_literal_reflection_and_rotation_reject_glide_and_translation(self):
        s = scene({"a": [0, 0]})
        with self.assertRaises(ValueError):
            self.truth(s, kind="reflection", points=["a"], matrix=[[-1, 0], [0, 1]], offset=[0, 1])
        with self.assertRaises(ValueError):
            self.truth(s, kind="rotation", points=["a"], matrix=[[1, 0], [0, 1]], offset=[1, 0])
        self.assertTrue(self.truth(s, kind="reflection", points=["a"], matrix=[[-1, 0], [0, 1]], offset=[0, 0]))
        self.assertTrue(self.truth(s, kind="rotation", points=["a"], matrix=[[1, 0], [0, 1]], offset=[0, 0]))

    def test_crossings_exclude_endpoint_touches_and_overlap(self):
        s = scene({"a": [0, 0], "b": [2, 0], "c": [1, -1], "d": [1, 1],
                   "e": [2, 1], "f": [1, 0], "g": [3, 0]},
                  {"h": ["a", "b"], "v": ["c", "d"], "touch": ["b", "e"],
                   "overlap": ["f", "g"]})
        self.assertTrue(self.truth(s, kind="crossings", segments=["h", "v"], relation="eq", count=1))
        self.assertTrue(self.truth(s, kind="crossings", segments=["h", "touch", "overlap"], relation="eq", count=0))

    def test_rejects_unsafe_or_inexact_coordinate_syntax(self):
        for value in [0.5, "1.5", "__import__('os').system('false')", "sqrt(2)", True, []]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                geometry.evaluate_scene(scene({"a": [value, 0]}), [])
        with self.assertRaises(ValueError):
            geometry.exact_sign("sqrt(4)")


if __name__ == "__main__":
    unittest.main()
