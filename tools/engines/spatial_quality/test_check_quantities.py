"""Independent signed-area certificate checks, including tampering controls."""
import copy
import importlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from quantities import quantity_report


def dissection_family():
    t = [0, 1]
    return {"scene": {
        "points": {"O": [0, 0], "A": [1, 0], "B": [1, 1], "C": [0, 1],
                   "X": [t, 0], "Y": [t, 1], "H0": [0, t], "H1": [1, t], "P": [t, t]},
        "polygons": {"a2": ["O", "X", "P", "H0"], "ab1": ["X", "A", "H1", "P"],
                     "ab2": ["H0", "P", "Y", "C"], "b2": ["P", "H1", "B", "Y"],
                     "whole": ["O", "A", "B", "C"]}},
        "primitives": [], "interval": [0, 1],
        "gestures": [{"id": "full", "interval": [0, 1]}, {"id": "locked", "interval": ["1/2", "1/2"]}]}


QUANTITIES = [
    {"id": "area_identity", "terms": [[1, "a2"], [1, "ab1"], [1, "ab2"], [1, "b2"], [-1, "whole"]]},
    {"id": "equal_rectangles", "terms": [[1, "ab1"], [-1, "ab2"]]},
    {"id": "rectangle_area", "terms": [[1, "ab1"]]},
]


class QuantityCheckerTests(unittest.TestCase):
    def setUp(self):
        self.family = dissection_family()
        self.report = quantity_report(self.family, QUANTITIES)

    def checker(self):
        self.assertIsNotNone(importlib.util.find_spec("check_quantities"), "independent quantity checker is missing")
        return importlib.import_module("check_quantities").check_quantities

    def test_accepts_area_identities_and_equal_endpoint_variation(self):
        checker = self.checker()
        self.assertEqual(self.report["polygon_areas"]["ab1"], ["0", "1", "-1"])
        self.assertEqual(self.report["quantities"][0]["coefficients"], ["0"])
        self.assertFalse(self.report["quantities"][2]["globally_constant"])
        self.assertTrue(self.report["quantities"][2]["gestures"][1]["invariant"])
        self.assertEqual(checker(self.family, QUANTITIES, self.report)["quantities"], 3)

    def test_rejects_tampered_polygon_area_and_quantity_polynomial(self):
        checker = self.checker()
        for key in ("polygon", "quantity"):
            bad = copy.deepcopy(self.report)
            if key == "polygon":
                bad["polygon_areas"]["ab1"] = ["0", "2", "-1"]
            else:
                bad["quantities"][0]["coefficients"] = ["1"]
            with self.subTest(key=key), self.assertRaises(ValueError):
                checker(self.family, QUANTITIES, bad)

    def test_rejects_false_constancy_and_constant_value(self):
        checker = self.checker()
        for index, key, value in [(2, "globally_constant", True), (2, "polynomial_constant", True),
                                   (0, "constant_value", "1")]:
            bad = copy.deepcopy(self.report)
            bad["quantities"][index][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                checker(self.family, QUANTITIES, bad)

    def test_rejects_false_variation_witness_values_or_equal_endpoint_pair(self):
        checker = self.checker()
        for witness in [{"parameters": ["0", "1/2"], "values": ["0", "1/2"]},
                        {"parameters": ["0", "1"], "values": ["0", "0"]},
                        {"parameters": ["0", "2"], "values": ["0", "-2"]}]:
            bad = copy.deepcopy(self.report)
            bad["quantities"][2]["counterexample"] = witness
            with self.subTest(witness=witness), self.assertRaises(ValueError):
                checker(self.family, QUANTITIES, bad)

    def test_rejects_altered_family_or_gesture_interval_and_locked_value(self):
        checker = self.checker()
        bad = copy.deepcopy(self.report)
        bad["interval"] = ["0", "2"]
        with self.assertRaises(ValueError):
            checker(self.family, QUANTITIES, bad)
        for key, value in [("interval", ["0", "1"]), ("constant_value", "0"), ("invariant", False)]:
            bad = copy.deepcopy(self.report)
            bad["quantities"][2]["gestures"][1][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                checker(self.family, QUANTITIES, bad)

    def test_singleton_family_and_clockwise_area_keep_exact_semantics(self):
        checker = self.checker()
        family = copy.deepcopy(self.family)
        family["interval"] = ["1/2", "1/2"]
        family.pop("gestures")
        family["scene"]["polygons"]["ab1"].reverse()
        report = quantity_report(family, QUANTITIES)
        self.assertEqual(report["polygon_areas"]["ab1"], ["0", "-1", "1"])
        self.assertFalse(report["quantities"][2]["polynomial_constant"])
        self.assertTrue(report["quantities"][2]["globally_constant"])
        self.assertEqual(report["quantities"][2]["constant_value"], "-1/4")
        self.assertEqual(checker(family, QUANTITIES, report)["quantities"], 3)

    def test_quantity_checker_runs_without_producer(self):
        self.checker()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("check_quantities.py", "geometry.py"):
                shutil.copyfile(Path(__file__).with_name(name), root / name)
            data = root / "input.json"
            data.write_text(json.dumps({"family": self.family, "quantities": QUANTITIES, "report": self.report}), encoding="utf-8")
            program = ("import json,sys; sys.path.insert(0,sys.argv[1]); "
                       "from check_quantities import check_quantities; d=json.load(open(sys.argv[2])); "
                       "print(check_quantities(d['family'],d['quantities'],d['report'])['quantities'])")
            result = subprocess.run([sys.executable, "-I", "-c", program, str(root), str(data)],
                                    check=True, capture_output=True, text=True)
            self.assertEqual(result.stdout.strip(), "3")

    def test_motion_wrapper_checks_quantity_records(self):
        from motion import analyze_motion
        from check import check
        spec = {"mode": "continuous", "name": "quantity wrapper control", "family": self.family,
                "quantities": QUANTITIES, "query_formula": True, "site_observations": []}
        report = analyze_motion(spec)
        self.assertEqual(check(spec, report)["quantities"], 3)
        report["quantities"]["quantities"][2]["globally_constant"] = True
        with self.assertRaises(ValueError):
            check(spec, report)


if __name__ == "__main__":
    unittest.main()
