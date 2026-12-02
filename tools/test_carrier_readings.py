"""Window transport and two-stage certificate checks for polynomial state charts."""

from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import carrier_readings as bridge
EXAMPLE = TOOLS / "examples" / "calibration_readings.json"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class CarrierReadingTests(unittest.TestCase):
    def test_swapped_affine_axes_with_signed_scales_and_offsets(self):
        # x = 3 - 2v and y = (1 + u)/2. Window order is independent of chart order.
        axes = 2
        unit = [[1, [0, 0]]]
        carrier = {
            "kind": "affine_space", "fully_verified": True, "semantics": "states",
            "native": {"kind": "real", "dimension": axes},
            "maps": {"decode": [
                {"num": [[3, [0, 0]], [-2, [0, 1]]], "den": unit},
                {"num": [[1, [0, 0]], [1, [1, 0]]], "den": [[2, [0, 0]]]},
            ]},
        }
        brief = {
            "subject": {"variables": ["x", "y"]}, "window": {"x": [0, 1], "y": [2, 4]},
            "tasks": [{"id": "product", "observables": [[[1, [1, 1]]]], "tolerance": 0}],
            "profiles": [{"id": "exact", "h": 0}],
        }
        spec = bridge.chart_input(brief, carrier)
        self.assertEqual(spec["domain"]["boxes"], [[["3", "7"], ["1", "3/2"]]])
        product = bridge.Poly.from_json(spec["tasks"][0]["observables"][0], axes)
        for u in (3, 5, 7):
            for v in (1, Fraction(5, 4), Fraction(3, 2)):
                self.assertEqual(product.evaluate([u, v]), (3 - 2*v) * Fraction(1 + u, 2))

        brief["window"] = {"y": [2, 4]}
        self.assertIsNone(bridge.chart_input(brief, carrier))
        brief["window"]["x"] = [0, 1]
        carrier["maps"]["decode"][0]["num"].append([1, [1, 0]])
        self.assertIsNone(bridge.chart_input(brief, carrier))  # x couples both axes
        carrier["maps"]["decode"][0]["num"] = [[1, [1, 0]]]
        self.assertIsNone(bridge.chart_input(brief, carrier))  # both cuts bound u only
        carrier["maps"]["decode"][0]["num"] = [[1, [0, 2]]]
        self.assertIsNone(bridge.chart_input(brief, carrier))  # nonlinear window
        carrier["maps"]["decode"][0]["den"] = [[1, [0, 1]]]
        self.assertIsNone(bridge.chart_input(brief, carrier))  # rational instead of polynomial

    def test_only_global_state_carriers_are_eligible(self):
        brief = read(EXAMPLE)
        for kind, native, semantics, verified in [
            ("affine_space", {"kind": "real", "dimension": 0}, "states", True),
            ("polynomial_graph", {"kind": "real", "dimension": 1}, "orbits", True),
            ("affine_space", {"kind": "real", "dimension": 1}, "states", False),
            ("rational_atlas", {"kind": "atlas"}, "states", True),
        ]:
            with self.subTest(kind=kind, native=native, semantics=semantics, verified=verified):
                self.assertIsNone(bridge.chart_input(brief, {
                    "kind": kind, "native": native, "semantics": semantics, "fully_verified": verified}))

    def test_malformed_bounds_are_errors_even_if_no_chart_will_match(self):
        brief = read(EXAMPLE)
        for bad in ({"x": [0, 1]}, {"setting": "01"}, {"setting": [2, 0]}):
            with self.subTest(window=bad), self.assertRaises(ValueError):
                bridge.source_window({**brief, "window": bad})

    def test_published_calibration_and_narrow_window_through_both_checkers(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            brief = read(EXAMPLE)
            results = []
            for index, window in enumerate(([0, 2], [0, "1/2"])):
                brief["window"] = {"setting": window}
                spec = root / "brief.json"
                spec.write_text(json.dumps(brief), encoding="utf-8")
                out = root / str(index)
                subprocess.run([sys.executable, TOOLS / "carrier_readings.py", spec, out],
                               capture_output=True, check=True)
                summary = read(out / "summary.json")
                self.assertEqual(summary["status"], "CHECKED_CHART_REPORTS")
                self.assertEqual(len(summary["comparisons"]), 1)
                comparison = summary["comparisons"][0]
                answer = read(out / comparison["readings"])
                certificate = read(out / "carrier-result.json")
                self.assertIn(comparison["carrier"], [c["id"] for c in certificate["carriers"]])
                self.assertEqual(comparison["frontiers"], answer["frontiers"])
                chart = read(out / "readings-0-input.json")
                expected_lower = "-4" if index == 0 else "-1"
                self.assertEqual(chart["domain"]["boxes"], [[[expected_lower, "0"]]])
                results.append(next(r["status"] for r in answer["chart_analysis"]
                                    if r["task"] == "read_setting" and r["chart"] == "source:loss"))
            self.assertEqual(results[0], "FIBRE_COLLISION")
            # The smaller window excludes the other branch. Bounded proof search
            # may decline to infer a nonlinear inverse, but cannot certify a collision.
            self.assertNotEqual(results[1], "FIBRE_COLLISION")


if __name__ == "__main__":
    unittest.main()
