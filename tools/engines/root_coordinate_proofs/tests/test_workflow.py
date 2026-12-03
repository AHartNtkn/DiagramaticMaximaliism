"""Exercise production, source-bound checking and edits from the registered entry point."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ENGINE = Path(__file__).resolve().parents[1]
DM = ENGINE.parents[1] / "dm.py"


def invoke(*args):
    return subprocess.run([sys.executable, "-B", str(DM), *map(str, args)], capture_output=True, text=True)


class RootProofWorkflowTests(unittest.TestCase):
    def test_registered_run_and_check_bind_the_source_and_edit(self):
        with tempfile.TemporaryDirectory() as temporary:
            out = Path(temporary) / "bundle"
            call = invoke("run", "root_coordinate_proofs", "examples/parabola.json", "--out", out,
                          "--commands", "examples/parabola.commands.jsonl")
            self.assertEqual(call.returncode, 0, call.stderr)
            self.assertEqual(json.loads(call.stdout)["status"], "PROVED")
            self.assertEqual(json.loads((out / "after.json").read_text())["source"], {"x": "1", "y": "2"})
            self.assertIn("<svg", (out / "diagram.svg").read_text())
            check = invoke("check", "root_coordinate_proofs", "examples/parabola.json", out / "program.json")
            self.assertEqual(check.returncode, 0, check.stderr)
            self.assertTrue(json.loads(check.stdout)["valid"])
            other = invoke("check", "root_coordinate_proofs", "examples/false_claim.json", out / "program.json")
            self.assertNotEqual(other.returncode, 0)
            self.assertFalse(json.loads(other.stdout)["valid"])

    def test_fresh_empty_model_reports_vacuity_without_selecting_a_state(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            spec = {"format": "root-proof/1", "variables": ["z"], "units": {"z": "1"}, "window": {"z": [3, 4]},
                    "model": {"<": "z-1"}, "task": {"kind": "prove", "claim": {">": "z"}}}
            source = root / "subject.json"
            source.write_text(json.dumps(spec))
            out = root / "result"
            run = invoke("run", "root_coordinate_proofs", source, "--out", out)
            self.assertEqual(run.returncode, 0, run.stderr)
            report = json.loads(run.stdout)
            self.assertFalse(report["verdict"]["nonvacuous"])
            self.assertFalse((out / "diagram.svg").exists())
            self.assertTrue((out / "program.json").exists())

    def test_malformed_command_leaves_output_available_for_a_corrected_replay(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "subject.json"
            source.write_text(json.dumps({"format": "root-proof/1", "variables": ["z"], "units": {"z": "1"},
                "window": {"z": [0, 1]}, "task": {"kind": "value", "expression": "z"}, "initial": {"z": "1/2"}}))
            commands = root / "commands.jsonl"
            commands.write_text('{"op":"show","new_condition":true}\n')
            args = ("run", "root_coordinate_proofs", source, "--out", root / "result", "--commands", commands)
            invalid = invoke(*args)
            self.assertEqual(invalid.returncode, 2)
            self.assertIn("new_condition", invalid.stderr)
            self.assertFalse((root / "result").exists())
            commands.write_text('{"op":"show"}\n')
            valid = invoke(*args)
            self.assertEqual(valid.returncode, 0, valid.stderr)
            self.assertEqual(json.loads(valid.stdout)["status"], "VALUE_RULE")
