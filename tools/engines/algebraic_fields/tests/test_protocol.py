"""Manifest tests use disposable files; no holdout entropy or instance is sampled."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("protocol_freeze", ROOT / "freeze.py")
FREEZE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FREEZE)


class ProtocolTests(unittest.TestCase):
    def test_tamper_and_added_source_are_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "sample.py"
            source.write_text("value = 1\n")
            self.assertEqual(FREEZE.create(root)["frozen_files"], 1)
            source.write_text("value = 2\n")
            with self.assertRaisesRegex(ValueError, "changed"):
                FREEZE.verify(root)
            source.write_text("value = 1\n")
            (root / "added.md").write_text("new source")
            with self.assertRaisesRegex(ValueError, "inventory"):
                FREEZE.verify(root)

    def test_refreeze_and_prefreeze_holdout_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "sample.md").write_text("proof")
            FREEZE.create(root)
            with self.assertRaisesRegex(ValueError, "replace"):
                FREEZE.create(root)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "BLIND-SELECTION.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "already exists"):
                FREEZE.create(root)

    def test_generated_evidence_does_not_change_source_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "sample.md").write_text("proof")
            original = FREEZE.create(root)
            (root / "evidence").mkdir()
            (root / "evidence/replay.json").write_text("{}")
            self.assertEqual(FREEZE.verify(root), original)

    def test_selector_refuses_without_freeze_before_sampling(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("freeze.py", "holdout.py"):
                (root / name).write_bytes((ROOT / name).read_bytes())
            completed = subprocess.run([sys.executable, "-I", str(root / "holdout.py")],
                                       capture_output=True, text=True, cwd=root)
            self.assertNotEqual(completed.returncode, 0)
            self.assertIn("FREEZE-SHA256.json", completed.stderr)
            self.assertFalse((root / "BLIND-SELECTION.json").exists())
            self.assertFalse((root / "BLIND-RECEIPT.json").exists())


if __name__ == "__main__":
    unittest.main()
