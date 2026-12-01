"""Adversarial verification tests for the independent continuous checker."""
import copy
import importlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from continuous import analyze_continuous
from check_motion import check_continuous


class MotionCheckerTests(unittest.TestCase):
    def setUp(self):
        self.spec = {
            "scene": {"points": {"a": [0, 0], "b": [[-2, 0, 1], 0], "c": [-3, 1], "d": [-2, 1]},
                      "segments": {"first": ["a", "b"], "second": ["c", "d"]}},
            "primitives": [{"id": "parallel", "kind": "parallel", "segments": ["first", "second"]}],
            "interval": [1, 2], "extra_polynomials": [[-2, 0, 1]],
            "gestures": [{"id": "full", "interval": [1, 2]}, {"id": "locked", "interval": [1, 1]}],
        }
        self.cert = analyze_continuous(self.spec)

    def test_accepts_exact_certificate_and_algebraic_counterexample(self):
        checked = check_continuous(self.spec, self.cert)
        self.assertEqual(checked["critical_parameters"], 1)
        self.assertEqual(checked["boundary_strata"], 1)
        self.assertEqual(checked["cells"], 5)

    def test_rejects_deleted_root_even_if_cells_are_relabelled(self):
        cert = copy.deepcopy(self.cert)
        cert["critical_parameters"] = []
        cert["cells"] = [cert["cells"][0], cert["cells"][1], cert["cells"][-1]]
        cert["cells"][1]["right"] = cert["cells"][-1]["sample"]
        cert["cells"][-1]["id"] = "c2"
        with self.assertRaises(ValueError):
            check_continuous(self.spec, cert)

    def test_rejects_false_geometry_and_polynomial_sign(self):
        for field, wrong in [("truth", {"parallel": False}), ("signs", [0]), ("extras", [0])]:
            cert = copy.deepcopy(self.cert)
            cert["cells"][0][field] = wrong
            with self.subTest(field=field), self.assertRaises(ValueError):
                check_continuous(self.spec, cert)

    def test_rejects_omitted_singularity_and_bad_isolator(self):
        cert = copy.deepcopy(self.cert)
        cert["boundaries"] = []
        with self.assertRaises(ValueError):
            check_continuous(self.spec, cert)
        cert = copy.deepcopy(self.cert)
        cert["critical_parameters"][0]["isolating_interval"] = ["3", "4"]
        with self.assertRaises(ValueError):
            check_continuous(self.spec, cert)

    def test_rejects_forged_gesture_invariance_and_exposure(self):
        for index, field, wrong in [(0, "invariant", {"parallel": True}),
                                    (1, "nonuniversal_cue_exposure_complete", True),
                                    (1, "reachable_cells", ["c0", "c1"])]:
            cert = copy.deepcopy(self.cert)
            cert["gestures"][index][field] = wrong
            with self.subTest(field=field), self.assertRaises(ValueError):
                check_continuous(self.spec, cert)

    def test_rejects_false_counterexample_and_wrong_open_sample(self):
        cert = copy.deepcopy(self.cert)
        cert["counterexamples"]["parallel"] = {"kind": "rational", "value": "1"}
        with self.assertRaises(ValueError):
            check_continuous(self.spec, cert)
        cert = copy.deepcopy(self.cert)
        cert["cells"][1]["sample"] = cert["cells"][0]["sample"]
        with self.assertRaises(ValueError):
            check_continuous(self.spec, cert)

    def test_verifies_singleton_domain_and_zero_polynomial(self):
        spec = {"scene": {"points": {}}, "primitives": [], "interval": [0, 0],
                "extra_polynomials": [[0], [0, 1]]}
        cert = analyze_continuous(spec)
        self.assertEqual(check_continuous(spec, cert)["cells"], 1)

    def test_wrapper_checks_reading_proofs_classifications_and_metrics(self):
        from motion import analyze_motion
        wrapper = {"mode": "continuous", "name": "isolated degeneracy", "family": self.spec,
                   "query_formula": {"extra": 0, "relation": "eq", "value": 0},
                   "site_observations": [{"id": "height-sign", "extra": 0}]}
        report = analyze_motion(wrapper)
        checker = getattr(importlib.import_module("check_motion"), "check_motion", None)
        self.assertIsNotNone(checker, "continuous wrapper checker is missing")
        self.assertEqual(checker(wrapper, report)["cases"], 5)
        report["metrics"]["primitive_jump_count"] = 0
        with self.assertRaises(ValueError):
            checker(wrapper, report)

    def test_core_runs_with_producer_and_optimizers_absent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("check_motion.py", "geometry.py"):
                shutil.copyfile(Path(__file__).with_name(name), root / name)
            data = root / "input.json"
            data.write_text(json.dumps({"spec": self.spec, "cert": self.cert}), encoding="utf-8")
            program = ("import json,sys; sys.path.insert(0,sys.argv[1]); "
                       "from check_motion import check_continuous; "
                       "d=json.load(open(sys.argv[2])); print(check_continuous(d['spec'],d['cert'])['cells'])")
            result = subprocess.run([sys.executable, "-I", "-c", program, str(root), str(data)],
                                    check=True, text=True, capture_output=True)
            self.assertEqual(result.stdout.strip(), "5")

    def test_checks_relative_gesture_boundaries_including_locked_root(self):
        spec = {"scene": {"points": {"a": [0, 0], "b": [1, 0], "c": [0, [-1, 2]]}},
                "primitives": [{"id": "collinear", "kind": "collinear", "points": ["a", "b", "c"]}],
                "interval": [0, 1],
                "gestures": [{"id": "full", "interval": [0, 1]},
                             {"id": "locked", "interval": ["1/2", "1/2"]},
                             {"id": "one-sided", "interval": ["1/2", "3/4"]}]}
        cert = analyze_continuous(spec)
        self.assertEqual(check_continuous(spec, cert)["boundary_strata"], 1)
        for index, forged in [(0, []), (1, cert["boundaries"]), (2, cert["boundaries"])]:
            bad = copy.deepcopy(cert)
            bad["gestures"][index]["boundaries"] = copy.deepcopy(forged)
            with self.subTest(gesture=index), self.assertRaises(ValueError):
                check_continuous(spec, bad)

    def test_wrapper_distinguishes_parameter_from_geometric_dimension(self):
        from motion import analyze_motion
        from check import check
        spec = {"mode": "continuous", "name": "constant geometry dimension", "family": {
            "scene": {"points": {"a": [[1, 0, 0], [2, 0]]}},
            "primitives": [], "interval": [0, 1]}, "query_formula": True}
        report = analyze_motion(spec)
        self.assertEqual(report["metrics"]["degrees_of_freedom"], 0)
        self.assertEqual(report["metrics"]["parameter_degrees_of_freedom"], 1)
        self.assertEqual(report["continuous"]["gestures"][0]["degrees_of_freedom"], 0)
        check(spec, report)
        for key, forged in [("degrees_of_freedom", 1), ("parameter_degrees_of_freedom", 0)]:
            bad = copy.deepcopy(report)
            bad["metrics"][key] = forged
            with self.subTest(key=key), self.assertRaises(ValueError):
                check(spec, bad)

    @staticmethod
    def equality_motion(query):
        return {"mode": "continuous", "name": "task-relative collinearity exposure", "family": {
            "scene": {"points": {"a": [0, 0], "b": [1, 0], "c": [0, [0, 1]]}},
            "primitives": [{"id": "p", "kind": "collinear", "points": ["a", "b", "c"]}],
            "interval": [-1, 1], "extra_polynomials": [[0, 1]],
            "gestures": [{"id": "full", "interval": [-1, 1]}, {"id": "locked", "interval": [0, 0]}]},
            "query_formula": query, "site_observations": [{"id": "sign", "extra": 0}]}

    def test_discriminative_cue_is_not_an_incidental_artifact_under_lock(self):
        from motion import analyze_motion
        from check import check
        spec = self.equality_motion({"extra": 0, "relation": "eq", "value": 0})
        report = analyze_motion(spec)
        locked_core = next(g for g in report["continuous"]["gestures"] if g["id"] == "locked")
        self.assertEqual(locked_core["unfalsified_nonuniversal_cues"], ["p"])
        self.assertFalse(locked_core["nonuniversal_cue_exposure_complete"])
        locked = next(g for g in report["task_exposure"] if g["id"] == "locked")
        self.assertEqual(len(locked["cases"]), 1)
        case = locked["cases"][0]
        classified = next(c for c in report["classification"] if c["case"] == case["case"])
        self.assertEqual(classified["cues"][0]["class"], "discriminative")
        self.assertEqual(classified["unwarranted_burden"], 0)
        self.assertEqual(case["artifacts"], 0)
        self.assertEqual(case["exposed"], 0)
        self.assertEqual(case["unrefuted"], [])
        self.assertEqual(case["witnesses"], [])
        self.assertTrue(locked["exposure_complete"])
        check(spec, report)
        forged = copy.deepcopy(report)
        forged_locked = forged["task_exposure"][1]
        forged_locked["cases"][0].update({
            "artifacts": 1, "exposed": 0, "unrefuted": ["geom:p"],
            "witnesses": [{"primitive": "geom:p", "counterexample": None}]})
        forged_locked["exposure_complete"] = False
        with self.assertRaises(ValueError):
            check(spec, forged)

    def test_incidental_artifact_requires_a_false_reachable_cell(self):
        from motion import analyze_motion
        from check import check
        spec = self.equality_motion(True)
        report = analyze_motion(spec)
        full, locked = report["task_exposure"]
        self.assertEqual(full["id"], "full")
        self.assertEqual(locked["id"], "locked")
        locked_case = locked["cases"][0]
        self.assertEqual(locked_case["artifacts"], 1)
        self.assertEqual(locked_case["exposed"], 0)
        self.assertEqual(locked_case["unrefuted"], ["geom:p"])
        self.assertEqual(locked_case["witnesses"], [{"primitive": "geom:p", "counterexample": None}])
        self.assertFalse(locked["exposure_complete"])
        full_case = next(c for c in full["cases"] if c["case"] == locked_case["case"])
        self.assertEqual(full_case["artifacts"], 1)
        self.assertEqual(full_case["exposed"], 1)
        self.assertEqual(full_case["unrefuted"], [])
        self.assertEqual(full_case["witnesses"], [{"primitive": "geom:p", "counterexample": "c0"}])
        self.assertTrue(full["exposure_complete"])
        check(spec, report)
        for field, value in [("artifacts", 0), ("exposed", 1), ("unrefuted", []),
                             ("witnesses", [{"primitive": "geom:p", "counterexample": "c0"}])]:
            bad = copy.deepcopy(report)
            bad["task_exposure"][1]["cases"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                check(spec, bad)
        forged = copy.deepcopy(report)
        forged_locked = forged["task_exposure"][1]
        forged_locked["cases"][0].update({
            "artifacts": 1, "exposed": 1, "unrefuted": [],
            "witnesses": [{"primitive": "geom:p", "counterexample": "c0"}]})
        forged_locked["exposure_complete"] = True
        with self.assertRaises(ValueError):
            check(spec, forged)


if __name__ == "__main__":
    unittest.main()
