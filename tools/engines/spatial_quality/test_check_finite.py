"""Adversarial finite-certificate checks, including optimizer-free isolation."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from analyze import analyze_finite
from check import check


def decision_specification():
    cases = []
    for u in (0, 1):
        for v in (0, 1):
            cases.append({"id": str(u) + str(v), "instance": {"u": u, "v": v},
                          "scene": {"points": {"a": [0, 0], "b": [1, 1], "c": [u, v]}},
                          "symbols": {"u": u, "v": v}})
    return {"mode": "finite", "name": "finite equality verifier control", "cases": cases,
            "query": {"op": "eq", "args": [{"path": ["u"]}, {"path": ["v"]}]},
            "primitives": [{"id": "diagonal", "kind": "collinear", "points": ["a", "b", "c"]}],
            "site_selectors": [{"id": "u", "kind": "symbol", "name": "u"},
                               {"id": "v", "kind": "symbol", "name": "v"}],
            "edges": [["00", "01"], ["01", "11"], ["11", "10"], ["10", "00"]]}


def artifact_specification():
    cases = []
    for name, instance, height in [("special", 0, 0), ("layout", 0, 1), ("other", 1, 1)]:
        cases.append({"id": name, "instance": {"x": instance},
                      "scene": {"points": {"a": [0, 0], "b": [1, 0], "c": [2, height]}}})
    return {"mode": "finite", "name": "artifact verifier control", "cases": cases, "query": True,
            "primitives": [{"id": "line", "kind": "collinear", "points": ["a", "b", "c"]}],
            "site_selectors": [], "edges": [["special", "layout"], ["layout", "other"]]}


class FiniteCheckerTests(unittest.TestCase):
    def setUp(self):
        self.spec = decision_specification()
        self.report = analyze_finite(self.spec)

    def test_accepts_exact_two_to_one_reading_costs(self):
        self.assertEqual(self.report["sequential"]["cost"], 2)
        self.assertEqual(self.report["parallel"]["cost"], 1)
        self.assertEqual(check(self.spec, self.report)["cases"], 4)

    def test_rejects_forged_optimal_cost_and_omitted_better_alternative(self):
        report = copy.deepcopy(self.report)
        report["sequential"]["cost"] = 1
        with self.assertRaises(ValueError):
            check(self.spec, report)
        report = copy.deepcopy(self.report)
        proof = report["parallel"]
        root = proof["states"][proof["root"]]
        root["splits"] = [split for split in root["splits"] if split["test"] != "geom:diagonal"]
        with self.assertRaises(ValueError):
            check(self.spec, report)

    def test_rejects_boolean_in_place_of_integer_cost(self):
        report = copy.deepcopy(self.report)
        report["parallel"]["cost"] = True
        report["metrics"]["parallel_cost"] = True
        with self.assertRaises(ValueError):
            check(self.spec, report)

    def test_rejects_wrong_leaf_answer_and_visible_geometry(self):
        report = copy.deepcopy(self.report)
        leaf = next(node for node in report["sequential"]["states"].values() if node["cost"] == 0)
        leaf["answer"] = not leaf["answer"]
        with self.assertRaises(ValueError):
            check(self.spec, report)
        report = copy.deepcopy(self.report)
        report["data"]["primitive_rows"][0][0] = False
        with self.assertRaises(ValueError):
            check(self.spec, report)

    def test_rejects_missing_minimal_certificate(self):
        report = copy.deepcopy(self.report)
        self.assertGreater(len(report["classification"][0]["certificates"]), 1)
        report["classification"][0]["certificates"].pop()
        with self.assertRaises(ValueError):
            check(self.spec, report)

    def test_rejects_wrong_specialization_layout_and_exposure_witnesses(self):
        spec = artifact_specification()
        good = analyze_finite(spec)
        self.assertEqual(check(spec, good)["cases"], 3)
        cue = good["classification"][0]["cues"][0]
        self.assertEqual(cue["specialization_counterexample"], "other")
        self.assertEqual(cue["layout_counterexample"], "layout")
        for field in ("specialization_counterexample", "layout_counterexample"):
            report = copy.deepcopy(good)
            report["classification"][0]["cues"][0][field] = "special"
            with self.subTest(field=field), self.assertRaises(ValueError):
                check(spec, report)
        report = copy.deepcopy(good)
        report["gestures"]["exposure"][0]["witnesses"][0]["counterexample"] = "special"
        with self.assertRaises(ValueError):
            check(spec, report)

    def test_rejects_false_edit_invariant_reachability_and_change_locus(self):
        for field, wrong in [("invariant", {"geom:diagonal": True}),
                              ("reachable", {"00": ["00"]}), ("change_edges", [])]:
            report = copy.deepcopy(self.report)
            report["gestures"][field] = wrong
            with self.subTest(field=field), self.assertRaises(ValueError):
                check(self.spec, report)

    def test_verifies_true_impossibility_and_empty_constant_certificate(self):
        spec = {"mode": "finite", "name": "unreadable control", "primitives": [], "site_selectors": [],
                "query": {"op": "eq", "args": [{"path": ["x"]}, 0]},
                "cases": [{"id": str(i), "instance": {"x": i}, "scene": {"points": {}}} for i in (0, 1)]}
        report = analyze_finite(spec)
        self.assertIsNone(report["sequential"]["cost"])
        self.assertIsNone(report["parallel"]["cost"])
        self.assertEqual(check(spec, report)["cases"], 2)
        constant = artifact_specification()
        report = analyze_finite(constant)
        self.assertEqual(report["classification"][0]["certificates"], [[]])
        self.assertEqual(check(constant, report)["cases"], 3)

    def test_finite_checker_runs_without_analyzer_or_optimizer(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("check.py", "specification.py", "geometry.py"):
                shutil.copyfile(Path(__file__).with_name(name), root / name)
            data = root / "input.json"
            data.write_text(json.dumps({"spec": self.spec, "report": self.report}), encoding="utf-8")
            program = ("import json,sys; sys.path.insert(0,sys.argv[1]); "
                       "from check import check; d=json.load(open(sys.argv[2])); "
                       "print(check(d['spec'],d['report'])['cases'])")
            result = subprocess.run([sys.executable, "-I", "-c", program, str(root), str(data)],
                                    check=True, capture_output=True, text=True)
            self.assertEqual(result.stdout.strip(), "4")


if __name__ == "__main__":
    unittest.main()
