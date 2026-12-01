"""Certified continuous-cell and gesture regressions."""
import unittest

import sympy as sp

import continuous
import geometry


class ContinuousTests(unittest.TestCase):
    def test_irrational_root_is_not_missed_and_is_safe_to_decode(self):
        spec = {
            "scene": {"points": {"a": [0, 0], "b": [1, 0], "c": [0, [-2, 0, 1]]}},
            "primitives": [{"id": "line", "kind": "collinear", "points": ["a", "b", "c"]}],
            "interval": [1, 2], "extra_polynomials": [[-2, 0, 1]],
            "gestures": [{"id": "all", "interval": [1, 2]}],
        }
        report = continuous.analyze_continuous(spec)
        zero = [c for c in report["cells"] if c["truth"]["line"]]
        self.assertEqual(len(zero), 1)
        self.assertEqual(zero[0]["kind"], "point")
        r = continuous.decode_parameter(zero[0]["sample"])
        self.assertEqual(sp.simplify(r**2 - 2), 0)
        self.assertEqual(zero[0]["sample"]["kind"], "algebraic")
        self.assertEqual(zero[0]["extras"], [0])
        self.assertFalse(report["universal"]["line"])
        self.assertEqual(len(report["boundaries"]), 1)
        self.assertFalse(report["gestures"][0]["invariant"]["line"])
        for cell in report["cells"]:
            if cell["kind"] == "open":
                self.assertEqual(cell["sample"]["kind"], "rational")

    def test_locked_gesture_fails_to_expose_accidental_symmetry(self):
        spec = {
            "scene": {"points": {"a": [-1, 0], "b": [[1, 1], 0], "o": [0, 0]}},
            "primitives": [
                {"id": "sym", "kind": "symmetry", "points": ["a", "b"],
                 "matrix": [[-1, 0], [0, 1]], "offset": [0, 0]},
                {"id": "line", "kind": "collinear", "points": ["a", "b", "o"]},
            ], "interval": [-1, 1],
            "gestures": [{"id": "full", "interval": [-1, 1]},
                         {"id": "locked", "interval": [0, 0]}],
        }
        report = continuous.analyze_continuous(spec)
        self.assertTrue(report["universal"]["line"])
        full, locked = report["gestures"]
        self.assertTrue(full["nonuniversal_cue_exposure_complete"])
        self.assertFalse(locked["nonuniversal_cue_exposure_complete"])
        self.assertEqual(locked["unfalsified_nonuniversal_cues"], ["sym"])
        self.assertEqual(locked["degrees_of_freedom"], 0)
        self.assertEqual(full["degrees_of_freedom"], 1)

    def test_geometric_connectivity_change_at_endpoint_contact(self):
        spec = {
            "scene": {"points": {"a": [0, 0], "b": [1, 0], "c": [[0, 1], 0], "d": [[0, 1], 1]},
                      "segments": {"h": ["a", "b"], "v": ["c", "d"]},
                      "groups": {"g": ["h", "v"]}},
            "primitives": [{"id": "join", "kind": "connected", "group": "g"},
                           {"id": "proper", "kind": "crossings", "segments": ["h", "v"], "relation": "ge", "count": 1}],
            "interval": [-1, 2], "gestures": [],
        }
        report = continuous.analyze_continuous(spec)
        self.assertEqual(len(report["boundaries"]), 2)
        self.assertTrue(all(not c["truth"]["proper"] for c in report["cells"]))
        joined = [continuous.decode_parameter(c["sample"]) for c in report["cells"] if c["truth"]["join"]]
        self.assertIn(sp.Rational(0), joined)
        self.assertIn(sp.Rational(1), joined)

    def test_convexity_loss_and_strict_containment_event(self):
        spec = {
            "scene": {"points": {"a": [0, 0], "b": [2, 0], "c": [2, 2], "d": [0, [0, 1]], "p": [1, 1]},
                      "polygons": {"poly": ["a", "b", "c", "d"]}},
            "primitives": [{"id": "convex", "kind": "convex", "polygon": "poly", "strict": True},
                           {"id": "within", "kind": "contains", "polygon": "poly", "points": ["p"], "boundary": "strict"}],
            "interval": [-1, 3],
        }
        report = continuous.analyze_continuous(spec)
        at_zero = next(c for c in report["cells"] if c["kind"] == "point" and continuous.decode_parameter(c["sample"]) == 0)
        self.assertFalse(at_zero["truth"]["convex"])
        self.assertFalse(at_zero["truth"]["within"])
        at_two = geometry.evaluate_scene({"points": {"a": [0, 0], "b": [2, 0], "c": [2, 2], "d": [0, 2], "p": [1, 1]},
                                          "polygons": {"poly": ["a", "b", "c", "d"]}}, spec["primitives"])
        self.assertEqual(at_two, {"convex": True, "within": True})

    def test_even_multiplicity_event_and_close_distinct_roots(self):
        report = continuous.analyze_continuous({"scene": {"points": {}}, "primitives": [],
                                               "interval": [0, 1], "extra_polynomials": [[1, -4, 4], [-1, 1000000], [-2, 1000001]]})
        zeros = [(c["sample"], c["extras"]) for c in report["cells"] if c["kind"] == "point" and 0 in c["extras"]]
        self.assertEqual(len(zeros), 3)
        middle = next(signs for point, signs in zeros if continuous.decode_parameter(point) == sp.Rational(1, 2))
        self.assertEqual(middle[0], 0)

    def test_rejects_out_of_domain_gesture_and_code_injection(self):
        base = {"scene": {"points": {}}, "primitives": [], "interval": [0, 1]}
        with self.assertRaises(ValueError):
            continuous.analyze_continuous({**base, "gestures": [{"id": "bad", "interval": [-1, 0]}]})
        with self.assertRaises(ValueError):
            continuous.decode_parameter({"kind": "algebraic", "polynomial": ["__import__('os')", 1], "root_index": 0,
                                         "isolating_interval": [0, 1]})
        with self.assertRaises(ValueError):
            continuous.sign_at("t + 1", {"kind": "rational", "value": "0"})

    def test_algebraic_counterexample_for_isolated_parallel_degeneracy(self):
        spec = {"scene": {"points": {"a": [0, 0], "b": [[-2, 0, 1], 0], "c": [0, 1], "d": [1, 1]},
                          "segments": {"first": ["a", "b"], "second": ["c", "d"]}},
                "primitives": [{"id": "parallel", "kind": "parallel", "segments": ["first", "second"]}],
                "interval": [1, 2]}
        report = continuous.analyze_continuous(spec)
        encoded = report["counterexamples"]["parallel"]
        self.assertEqual(encoded["kind"], "algebraic")
        self.assertEqual(sp.simplify(continuous.decode_parameter(encoded)**2 - 2), 0)
        self.assertEqual(len([c for c in report["cells"] if not c["truth"]["parallel"]]), 1)

    def test_close_irrational_roots_receive_a_certified_rational_separator(self):
        report = continuous.analyze_continuous({"scene": {"points": {}}, "primitives": [],
                                               "interval": [1, 2],
                                               "extra_polynomials": [[-2, 0, 1], [-2000001, 0, 1000000]]})
        zeros = [c for c in report["cells"] if c["kind"] == "point" and 0 in c["extras"]]
        self.assertEqual(len(zeros), 2)
        self.assertTrue(any(c["kind"] == "open" and c["extras"] == [1, -1] for c in report["cells"]))
        for cell in zeros:
            value = continuous.decode_parameter(cell["sample"])
            self.assertTrue(value > 1)
            self.assertTrue(value < 2)

    def test_rejects_forged_root_index_and_nonisolating_interval(self):
        good = {"kind": "algebraic", "polynomial": [-2, 0, 1], "root_index": 1,
                "isolating_interval": [1, 2]}
        self.assertEqual(sp.simplify(continuous.decode_parameter(good)**2 - 2), 0)
        for bad in [{**good, "root_index": 0}, {**good, "isolating_interval": [-2, 2]},
                    {**good, "polynomial": [-2, 0, -1, 0, 1]}]:
            with self.assertRaises(ValueError):
                continuous.decode_parameter(bad)

    def test_gesture_boundaries_are_relative_to_legal_motion(self):
        spec = {"scene": {"points": {"a": [0, 0], "b": [1, 0], "c": [0, [-1, 2]]}},
                "primitives": [{"id": "collinear", "kind": "collinear", "points": ["a", "b", "c"]}],
                "interval": [0, 1],
                "gestures": [{"id": "full", "interval": [0, 1]},
                             {"id": "locked", "interval": ["1/2", "1/2"]},
                             {"id": "one-sided", "interval": ["1/2", "3/4"]}]}
        report = continuous.analyze_continuous(spec)
        self.assertEqual(len(report["boundaries"]), 1)
        full, locked, one_sided = report["gestures"]
        self.assertEqual(len(full["boundaries"]), 1)
        self.assertEqual(locked["boundaries"], [])
        self.assertEqual(len(one_sided["boundaries"]), 1)
        event = one_sided["boundaries"][0]
        self.assertEqual(continuous.decode_parameter(event["parameter"]), sp.Rational(1, 2))
        self.assertIsNone(event["left_truth"])
        self.assertEqual(event["at_truth"], {"collinear": True})
        self.assertEqual(event["right_truth"], {"collinear": False})


if __name__ == "__main__":
    unittest.main()
