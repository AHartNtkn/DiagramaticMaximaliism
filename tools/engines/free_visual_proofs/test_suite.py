"""Replay independent, hand-derived semantic expectations through the CLIs."""
import json
import ast
from fractions import Fraction
import itertools
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parent
EXPECTED = {
    "midpoint": "CERTIFIED_FREE_THEOREM",
    "answer_rail": "REJECTED_POST_HOC_PLOT",
    "answer_lookup": "REJECTED_POST_HOC_PLOT",
    "pythagorean_strong": "CERTIFIED_FREE_THEOREM",
    "pythagorean_weak": "REJECTED_INSUFFICIENT_SUBSTRATE",
    "collapsed_crossing": "REJECTED_INCOMPLETE_STRATA",
    "square_induction": "CERTIFIED_FREE_THEOREM",
    "false_prefix": "REJECTED_INCOMPLETE_STRATA",
}

class Kernel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.k = runpy.run_path(str(ROOT / "checker.py"))

    def test_all_codimension_incidence(self):
        cells = []
        axes = [("point", Fraction(0), Fraction(0)),
                ("open", Fraction(0), Fraction(1)),
                ("point", Fraction(1), Fraction(1))]
        signatures = {}
        for i, j in itertools.product(range(3), repeat=2):
            signatures[len(cells)] = (1,) if (i, j) in ((0, 0), (1, 1)) else (2,)
            cells.append({"indexes": (i, j), "bounds": [axes[i], axes[j]]})
        self.assertEqual(self.k["connected_profile_count"](SimpleNamespace(cells=cells), signatures), 2)

    def test_json_ambiguity_and_inexact_numbers(self):
        for raw in ('{"x":1,"x":2}', '{"x":1.0}', '{"x":NaN}', '{"x":Infinity}'):
            with self.subTest(raw=raw), self.assertRaises(self.k["Invalid"]):
                self.k["load_json"](raw)

    def test_zero_cannot_prove_strict_positivity(self):
        spec = json.loads((ROOT / "probes" / "midpoint.json").read_text())
        ctx = self.k["Context"](spec)
        with self.assertRaises(self.k["Invalid"]):
            self.k["check_cone"](ctx, {}, "gt", [], {"equalities": [], "terms": []})

    def test_standalone_static_contract(self):
        tree = ast.parse((ROOT / "checker.py").read_text())
        permitted = {"argparse", "fractions", "hashlib", "itertools", "json", "math", "pathlib", "re", "sys"}
        for node in ast.walk(tree):
            self.assertNotIsInstance(node, ast.Assert)
            if isinstance(node, ast.Constant):
                self.assertNotIsInstance(node.value, float)
            if isinstance(node, ast.Import):
                self.assertTrue(all(alias.name in permitted for alias in node.names))
            if isinstance(node, ast.ImportFrom):
                self.assertIn(node.module, permitted)
                self.assertEqual(node.level, 0)

class Semantics(unittest.TestCase):
    def audit(self, spec):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "spec.json"
            certificate = Path(tmp) / "certificate.json"
            source.write_text(json.dumps(spec))
            proc = subprocess.run([sys.executable, "-I", str(ROOT / "engine.py"),
                str(source), "-o", str(certificate)], capture_output=True, text=True, timeout=30)
            result = json.loads(proc.stdout)
            if proc.returncode == 0:
                checked = subprocess.run([sys.executable, "-I", str(ROOT / "checker.py"), str(certificate)],
                    capture_output=True, text=True, timeout=30)
                self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
                self.assertEqual(json.loads(checked.stdout), result)
            else:
                self.assertFalse(certificate.exists(), "inconclusive search emitted a certificate")
            return proc.returncode, result

    def test_declared_contract(self):
        self.assertTrue((ROOT / "engine.py").is_file(), "auditor implementation is missing")
        self.assertTrue((ROOT / "checker.py").is_file(), "standalone checker implementation is missing")

    def test_public_probes(self):
        for name, expected in EXPECTED.items():
            with self.subTest(probe=name), tempfile.TemporaryDirectory() as tmp:
                certificate = Path(tmp) / "certificate.json"
                generated = subprocess.run([sys.executable, "-I", str(ROOT / "engine.py"),
                    str(ROOT / "probes" / (name + ".json")), "-o", str(certificate)],
                    capture_output=True, text=True, timeout=30)
                self.assertEqual(generated.returncode, 0, generated.stdout + generated.stderr)
                checked = subprocess.run([sys.executable, "-I", str(ROOT / "checker.py"), str(certificate)],
                    capture_output=True, text=True, timeout=30)
                self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
                result = json.loads(checked.stdout)
                self.assertEqual(result["verdict"], expected)
                if name == "midpoint":
                    self.assertEqual(result["minimum_support_size"], 1)
                    self.assertEqual(result["minimum_profile_classes"], 2)
                    self.assertEqual(result["minimum_connected_strata"], 3)
                    self.assertEqual(len(result["all_inclusion_minimal_supports"]), 3)
                if name == "pythagorean_strong":
                    self.assertEqual(result["all_inclusion_minimal_supports"], [["orthogonal_axes"]])
                if name == "collapsed_crossing":
                    self.assertEqual(result["counterexample"]["t"], "0")
                if name == "false_prefix":
                    self.assertEqual(result["counterexample"]["n"], "4")
                    self.assertEqual(result["actual_count"], "16")
                    self.assertEqual(result["claimed_count"], "52")

    def test_missing_true_boundary_is_not_a_refutation(self):
        spec = json.loads((ROOT / "probes" / "midpoint.json").read_text())
        spec["cover"] = [0, 2]
        code, result = self.audit(spec)
        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "INCONCLUSIVE")

    def test_true_claim_without_uniform_profile_is_inconclusive(self):
        spec = json.loads((ROOT / "probes" / "midpoint.json").read_text())
        spec["family"]["parameters"][0]["cuts"] = []
        code, result = self.audit(spec)
        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "INCONCLUSIVE")

    def test_irrational_refutation_is_not_mistaken_for_proof(self):
        spec = {"version": 1, "name": "Irrational equality locus",
            "family": {"kind": "real", "parameters": [
                {"name": "t", "lower": None, "upper": None, "cuts": []}]},
            "layout": [], "gram": ["1", "0", "1"], "axioms": [],
            "construction": [{"id": "O", "op": "point", "xy": ["0", "0"]},
                             {"id": "P", "op": "point", "xy": ["t", "0"]}],
            "observations": {"squared_gap": ["pow", ["-", ["q", "O", "P"], "2"], 2]},
            "claim": [{"expr": "squared_gap", "relation": "gt"}],
            "profile": ["squared_gap"], "cover": "all"}
        code, result = self.audit(spec)
        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "INCONCLUSIVE")

    def test_domain_label_has_no_semantic_effect(self):
        spec = json.loads((ROOT / "probes" / "midpoint.json").read_text())
        code, first = self.audit(spec)
        self.assertEqual(code, 0)
        spec["name"] = "A previously unused arbitrary descriptive label"
        code, second = self.audit(spec)
        self.assertEqual(code, 0)
        del first["name"]
        del second["name"]
        self.assertEqual(first, second)

    def test_multivariate_boundary_faces_and_connected_fibers(self):
        spec = {"version": 1, "name": "Area of a unit-bounded rectangle",
            "family": {"kind": "real", "parameters": [
                {"name": x, "lower": "0", "upper": "1", "cuts": []} for x in ("x", "y")]},
            "layout": [], "gram": ["1", "0", "1"], "axioms": [],
            "construction": [{"id": "O", "op": "point", "xy": ["0", "0"]},
                             {"id": "P", "op": "point", "xy": ["x", "y"]}],
            "observations": {"area": ["area", "O", "P"]},
            "claim": [{"expr": "area", "relation": "ge"}],
            "profile": ["area"], "cover": "all"}
        code, result = self.audit(spec)
        self.assertEqual(code, 0)
        self.assertEqual(result["canonical_cells"], 9)
        self.assertEqual(result["minimum_profile_classes"], 2)
        self.assertEqual(result["minimum_connected_strata"], 2)

    def test_inclusion_minimum_is_not_minimum_cardinality(self):
        spec = {"version": 1, "name": "Alternative calibrations",
            "family": {"kind": "real", "parameters": [
                {"name": "t", "lower": None, "upper": None, "cuts": []}]},
            "layout": ["h", "k"], "gram": ["h", "0", "1"],
            "axioms": [
                {"id": "direct", "expr": "h", "relation": "eq"},
                {"id": "sum", "expr": ["+", "h", "k"], "relation": "eq"},
                {"id": "other", "expr": "k", "relation": "eq"}],
            "construction": [{"id": "O", "op": "point", "xy": ["0", "0"]},
                             {"id": "P", "op": "point", "xy": ["1", "0"]}],
            "observations": {"value": ["q", "O", "P"]},
            "claim": [{"expr": "value", "relation": "eq"}],
            "profile": ["value"], "cover": "all"}
        code, result = self.audit(spec)
        self.assertEqual(code, 0)
        self.assertEqual(result["all_inclusion_minimal_supports"], [["direct"], ["sum", "other"]])
        self.assertEqual(result["minimum_cardinality_supports"], [["direct"]])

if __name__ == "__main__":
    unittest.main(verbosity=2)
