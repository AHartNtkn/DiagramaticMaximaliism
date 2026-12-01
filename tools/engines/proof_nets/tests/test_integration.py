"""End-to-end contract tests, including a checker with no sibling files."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def axiom_record():
    state = {"nodes": {"p": {"op": "atom", "name": "P", "pol": "+"},
                       "q": {"op": "atom", "name": "P", "pol": "-"}},
             "axioms": {"a": ["p", "q"]}, "cuts": {}, "conclusions": ["p", "q"]}
    return {"name": "axiom", "kind": "mll", "input": state,
            "certificate": {"status": "valid", "states": [state], "steps": [],
                            "checks": [{"switchings": 1, "trees": 1}], "witness": None}}


class IntegrationTests(unittest.TestCase):
    def run_checker(self, value, isolated=False):
        self.assertTrue((ROOT / "checker.py").is_file(), "standalone checker must exist")
        with tempfile.TemporaryDirectory() as folder:
            where = Path(folder)
            source = where / "case.json"
            source.write_text(json.dumps(value), encoding="utf-8")
            script = ROOT / "checker.py"
            if isolated:
                script = where / "checker.py"
                shutil.copy2(ROOT / "checker.py", script)
            return subprocess.run([sys.executable, "-I", str(script), str(source)],
                                  cwd=where, capture_output=True, text=True, timeout=30)

    def test_standalone_checker_accepts_axiom_without_siblings(self):
        result = self.run_checker(axiom_record(), isolated=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])

    def test_false_switching_total_is_rejected(self):
        record = copy.deepcopy(axiom_record())
        record["certificate"]["checks"][0]["trees"] = 2
        result = self.run_checker(record)
        self.assertNotEqual(result.returncode, 0)

    def test_empty_bundle_is_rejected(self):
        result = self.run_checker({"schema": "q65-v1", "records": []})
        self.assertNotEqual(result.returncode, 0)

    def test_duplicate_record_names_are_rejected(self):
        result = self.run_checker({"schema": "q65-v1", "records": [axiom_record(), axiom_record()]})
        self.assertNotEqual(result.returncode, 0)

    def test_false_comparison_is_rejected(self):
        result = self.run_checker({"schema": "q65-v1", "records": [axiom_record()],
                                  "comparisons": [{"left": "axiom", "right": "axiom",
                                                   "same_unfolding": True, "same_normal_form": True,
                                                   "isomorphic": False}]})
        self.assertNotEqual(result.returncode, 0)

    def test_unfinished_trace_does_not_prove_unequal_normal_forms(self):
        import sharing_engine
        spec = copy.deepcopy(sharing_engine.demo_inputs()["sharing-shared"])
        spec["actions"] = []
        a = dict(sharing_engine.synthesize(spec), name="a")
        b = dict(copy.deepcopy(a), name="b")
        document = {"schema": "q65-v1", "records": [a,b], "comparisons": [
            {"left":"a","right":"b","same_unfolding":True,"same_normal_form":False,"isomorphic":True}]}
        self.assertNotEqual(self.run_checker(document).returncode, 0)

    def test_comparison_requires_a_common_typed_signature(self):
        import sharing_engine
        graph = {"root":"C","nodes":{"C":{"op":"ctor","name":"c","ports":[]}}}
        a = dict(sharing_engine.synthesize({"graph":graph,"signature":{"c":{"args":[],"result":"o"}},"actions":[]}),name="a")
        b = dict(sharing_engine.synthesize({"graph":graph,"signature":{"c":{"args":[],"result":["o","o"]}},"actions":[]}),name="b")
        document = {"schema":"q65-v1","records":[a,b],"comparisons":[
            {"left":"a","right":"b","same_unfolding":True,"same_normal_form":True,"isomorphic":True}]}
        self.assertNotEqual(self.run_checker(document).returncode, 0)


if __name__ == "__main__":
    unittest.main()
