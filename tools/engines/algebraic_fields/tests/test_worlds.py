"""Workflow contracts and mathematical oracles independent of certificate claims."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class WorldWorkflowTests(unittest.TestCase):
    def test_three_worlds_are_reproducible_and_cover_required_claims(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "input.json"
            process = subprocess.run([sys.executable, "-I", str(ROOT / "build_worlds.py"),
                                      "--output", str(destination)], capture_output=True, text=True)
            self.assertEqual(process.returncode, 0, process.stderr)
            raw = destination.read_bytes()
            document = json.loads(raw)
            kinds = {case["kind"] for case in document["cases"]}
            self.assertTrue({"field", "matrix", "lmi", "dual", "facial", "edm", "incidence", "degree", "isometry"} <= kinds)
            self.assertEqual({case["id"].split("_")[0] for case in document["cases"]}, {"w1", "w2", "w3"})
            process = subprocess.run([sys.executable, "-I", str(ROOT / "build_worlds.py"),
                                      "--output", str(destination)], capture_output=True, text=True)
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertEqual(raw, destination.read_bytes())

    def test_cubic_singleton_and_exact_quadratic_congruence(self):
        spec = importlib.util.spec_from_file_location("worlds_test", ROOT / "build_worlds.py")
        self.assertIsNotNone(spec)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        document = module.worlds()
        spec = importlib.util.spec_from_file_location("core_test", ROOT / "synth.py")
        core = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(core)
        by_id = {case["id"]: case for case in document["cases"]}
        for name, expected in [("w1_quadratic_primal", [2, 0, 2]), ("w1_cubic_primal", [4, 0, 2])]:
            self.assertEqual(core.certificate(by_id[name])["ldl"]["inertia"], expected)
        self.assertEqual(core.certificate(by_id["w1_quadratic_dual"])["pairing"], ["-3", "-3"])
        for name in ("w1_quadratic_primal", "w1_cubic_primal"):
            case = by_id[name]
            for rational in ("0", "1", "2", "3"):
                forged = json.loads(json.dumps(case))
                forged["input"]["point"] = [rational]
                with self.assertRaises(ValueError):
                    core.certificate(forged)


if __name__ == "__main__":
    unittest.main()
