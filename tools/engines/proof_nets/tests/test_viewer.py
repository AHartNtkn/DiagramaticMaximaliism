"""Test the semantic states actually rendered by the offline viewer."""
import json
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ViewerTests(unittest.TestCase):
    def test_javascript_reconstructs_an_axiom_switching(self):
        self.assertTrue((ROOT / "viewer.js").is_file(), "viewer semantic implementation must exist")
        record = {"kind": "mll", "input": {}, "certificate": {"states": [{
            "nodes": {"a": {"op": "atom", "name": "P", "pol": "+"},
                      "b": {"op": "atom", "name": "P", "pol": "-"}},
            "axioms": {"A": ["a", "b"]}, "cuts": {}, "conclusions": ["a", "b"]}],
            "witness": None}}
        script = "const V=require('./viewer.js');process.stdout.write(JSON.stringify(V.view(JSON.parse(process.argv[1]),{})));"
        result = subprocess.run(["node", "-e", script, json.dumps(record)], cwd=ROOT,
                                text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        view = json.loads(result.stdout)
        self.assertEqual(view["edges"], [{"id": "ax:A", "u": "a", "v": "b"}])
        self.assertEqual(view["diagnostic"], {"connected": True, "acyclic": True,
                                               "components": [["a", "b"]]})

    def test_javascript_unfolds_binding_without_variable_names(self):
        self.assertTrue((ROOT / "viewer.js").is_file(), "viewer semantic implementation must exist")
        graph = {"root": "L", "nodes": {"L": {"op": "lam", "param": "o", "ports": ["v"]},
                                          "v": {"op": "var", "binder": "L", "ports": []}}}
        script = "const V=require('./viewer.js');process.stdout.write(JSON.stringify(V.unfold(JSON.parse(process.argv[1]))));"
        result = subprocess.run(["node", "-e", script, json.dumps(graph)], cwd=ROOT,
                                text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), ["lam", "o", ["var", 0]])


if __name__ == "__main__":
    unittest.main()
