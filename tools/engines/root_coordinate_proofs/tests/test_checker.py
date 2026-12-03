import copy
import importlib.util
import pathlib
import sys
import unittest
from unittest.mock import patch
import json
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import engine


def square_request():
    return {"format": "root-proof/1", "name": "square sign",
            "variables": ["x"], "units": {"x": "1"},
            "window": {"x": ["-2", "2"]}, "model": {"true": True},
            "task": {"kind": "prove", "claim": {">=": "x*x"}}, "edits": []}


class CheckerTests(unittest.TestCase):
    def checker(self):
        self.assertIsNotNone(importlib.util.find_spec("checker"), "independent checker is missing")
        import checker
        return checker

    def test_checks_valid_atlas_without_running_cad_generator(self):
        check = self.checker()
        request = square_request()
        atlas = engine.synthesize(request)
        with patch("exact.ra_cad", side_effect=AssertionError("checker called producer")):
            self.assertTrue(check.check_atlas(request, atlas)["valid"])

    def test_omitted_final_cells_cannot_hide_a_false_universal_claim(self):
        request = square_request()
        request["model"] = {"false": True}
        atlas = engine.synthesize(request)
        self.assertEqual(atlas["charts"], [])
        atlas["cad"].update(universal=True, satisfying_sample=["0"])
        with self.assertRaisesRegex(ValueError, "summary"):
            self.checker().check_atlas(request, atlas)

    def test_parent_cannot_claim_quantified_truth_on_an_unquantified_atlas(self):
        request = square_request()
        atlas = engine.synthesize(request)
        parent = atlas["cad"]["cells"][0]
        parent.update(truth=True, witness_child=parent["children"][0])
        with self.assertRaisesRegex(ValueError, "level and kind"):
            self.checker().check_atlas(request, atlas)

    def test_boolean_parent_is_not_a_cell_identifier(self):
        request = square_request()
        atlas = engine.synthesize(request)
        atlas["cad"]["cells"][1]["parent"] = False
        with self.assertRaisesRegex(ValueError, "integer parent"):
            self.checker().check_atlas(request, atlas)

    def test_checker_requires_the_original_request_even_for_same_proof_verdict(self):
        import compiler
        original = square_request()
        program = compiler.compile_program(original, engine.synthesize(original))
        other = copy.deepcopy(original)
        other["task"]["claim"] = {">=": "2*x*x"}
        with self.assertRaisesRegex(ValueError, "independently supplied request"):
            self.checker().check_program(other, program)

    def test_checker_cli_rejects_duplicate_subject_fields(self):
        request = square_request()
        with tempfile.TemporaryDirectory() as tmp:
            request_file = pathlib.Path(tmp) / "request.json"
            atlas_file = pathlib.Path(tmp) / "atlas.json"
            request_file.write_text('{"window": {},' + json.dumps(request)[1:])
            atlas_file.write_text(json.dumps(engine.synthesize(request)))
            result = subprocess.run([sys.executable, str(ROOT / "checker.py"), str(request_file),
                                     str(atlas_file)], text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIs(json.loads(result.stdout)["valid"], False)

    def test_rejects_missing_chart_coverage(self):
        check = self.checker()
        request = square_request()
        atlas = engine.synthesize(request)
        atlas["charts"].pop()
        with self.assertRaises(ValueError):
            check.check_atlas(request, atlas)

    def test_rejects_missing_cad_child(self):
        check = self.checker()
        request = square_request()
        atlas = engine.synthesize(request)
        atlas["cad"]["cells"][0]["children"].pop()
        with self.assertRaises(ValueError):
            check.check_atlas(request, atlas)

    def test_rejects_incorrect_task_sign(self):
        check = self.checker()
        request = square_request()
        atlas = engine.synthesize(request)
        atlas["inference"][0]["signs"] = [0] * len(atlas["inference"][0]["signs"])
        with self.assertRaises(ValueError):
            check.check_atlas(request, atlas)

    def test_rejects_narrower_request_and_lost_source_coordinate(self):
        check = self.checker()
        request = square_request()
        atlas = engine.synthesize(request)
        changed = copy.deepcopy(request)
        changed["window"]["x"][1] = "1"
        with self.assertRaises(ValueError):
            check.check_atlas(changed, atlas)
        atlas["views"]["normalized"]["axes"] = []
        with self.assertRaises(ValueError):
            check.check_atlas(request, atlas)

    def test_checks_irrational_sections_and_nullified_fibers(self):
        check = self.checker()
        request = {"format": "root-proof/1", "name": "circle",
                   "variables": ["x", "y"], "units": {"x": "1", "y": "1"},
                   "window": {"x": ["-1", "1"], "y": ["-1", "1"]},
                   "model": {"=": "x*x+y*y-1"},
                   "task": {"kind": "prove", "claim": {"<=": "x*x-1"}}}
        self.assertTrue(check.check_atlas(request, engine.synthesize(request))["valid"])
        request["model"] = {"=": "x*y"}
        request["task"]["claim"] = {"=": "x*y"}
        self.assertTrue(check.check_atlas(request, engine.synthesize(request))["valid"])

    def test_checks_fiber_count_and_rejects_false_count(self):
        check = self.checker()
        request = {"format": "root-proof/1", "name": "square fibers",
                   "variables": ["q", "c"], "units": {"q": "1", "c": "1"},
                   "window": {"q": ["-1", "1"], "c": ["-1", "1"]},
                   "model": {"=": "c*c-q"},
                   "task": {"kind": "fiber_count", "parameter": "q",
                            "classifiers": {"positive": {">": "c"}}}}
        atlas = engine.synthesize(request)
        self.assertTrue(check.check_atlas(request, atlas)["valid"])
        positive_row = next(row for row in atlas["fiber_rows"] if row["total"] == 2)
        positive_row["total"] = 1
        with self.assertRaises(ValueError):
            check.check_atlas(request, atlas)

    def test_rejects_false_source_equation_identity(self):
        check = self.checker()
        request = {"format": "root-proof/1", "name": "source-derived square",
                   "variables": ["x", "y"], "units": {"x": "1", "y": "1"},
                   "window": {"x": ["-2", "2"], "y": ["-1", "5"]},
                   "model": {"=": "y-x*x"},
                   "task": {"kind": "prove", "claim": {">=": "y"}}}
        atlas = engine.synthesize(request)
        self.assertTrue(atlas["reductions"])
        self.assertTrue(check.check_atlas(request, atlas)["valid"])
        for field, false_polynomial in (("multiplier", []),
                                        ("reduced_polynomial", [["-1", 0, 0]])):
            changed = copy.deepcopy(atlas)
            changed["reductions"][0][field] = false_polynomial
            with self.assertRaises(ValueError):
                check.check_atlas(request, changed)


if __name__ == "__main__":
    unittest.main()
