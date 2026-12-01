"""Regression checks for replay isolation, fixture discovery and failure reporting."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PACKAGE = Path(__file__).resolve().parents[1]


def load_script(name):
    entry = importlib.util.spec_from_file_location(name, PACKAGE / (name + ".py"))
    module = importlib.util.module_from_spec(entry)
    entry.loader.exec_module(module)
    return module


class OrchestrationTests(unittest.TestCase):
    def test_required_freeze_and_blind_modes_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for flags, expected in (([], "freeze-manifest"), (["--pre-freeze", "--require-blind"], "blind")):
                p = subprocess.run([sys.executable, "-I", str(PACKAGE / "run_all.py"), "--root", tmp, *flags],
                                   capture_output=True, text=True)
                self.assertNotEqual(p.returncode, 0)
                result = json.loads((root / "reports/verification.json").read_text())
                self.assertIs(result["ok"], False)
                self.assertIn(expected, result["error"])

    def test_discovery_counts_only_input_documents(self):
        runner = load_script("run_all")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture_dir = root / "fixtures"
            fixture_dir.mkdir()
            for name, data in (("x", {"schema": "q85-input-v1"}), ("z", {}), ("a", {"schema": "q85-input-v1"})):
                (fixture_dir / (name + ".json")).write_text(json.dumps(data))
            self.assertEqual([p.stem for p in runner.discover(root)], ["a", "x"])

    def test_expectations_check_all_ids_and_values(self):
        import copy
        fixture = load_script("tests/test_checker")
        _, cert = fixture.fixture()
        runner = load_script("run_all")
        expected = {"roots": {"one": {"order": 2, "mirrors": 1, "weights": {"v": 2}, "tensors": {}}},
                    "invariants": {"mirror": {"order": 2, "degrees": [2], "relation_degrees": [], "free": True}}}
        self.assertEqual(runner.check_expectations(expected, [cert]), {"roots": 1, "invariants": 1})
        for change in (lambda e: e["roots"]["one"]["weights"].clear(),
                       lambda e: e["roots"]["one"].update(mirrors=True),
                       lambda e: e["roots"]["one"].update(mirrors=7),
                       lambda e: e["invariants"].update(unknown=e["invariants"]["mirror"])):
            wrong = copy.deepcopy(expected)
            change(wrong)
            with self.assertRaises(ValueError):
                runner.check_expectations(wrong, [cert])

    def test_selection_evidence_binds_both_files_and_chronology(self):
        runner = load_script("run_all")
        source, _ = load_script("tests/test_checker").fixture()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "fixtures").mkdir()
            blind = root / "fixtures/blind.json"
            manifest = root / "freeze-manifest.json"
            selection = root / "holdout-selection.json"
            blind.write_text(json.dumps(source))
            manifest.write_text(json.dumps({"created_utc": "2025-01-01T10:00:00+00:00"}))
            (root / "HOLDOUT.md").write_text("Selection record for a synthetic test.")
            record = {"input_sha256": runner.digest(blind), "manifest_sha256": runner.digest(manifest),
                      "selected_utc": "2025-01-01T10:00:01+00:00"}
            selection.write_text(json.dumps(record))
            self.assertTrue(runner.blind_status(root, True)["verified"])
            for field, bad in (("input_sha256", "0"*64), ("manifest_sha256", "0"*64),
                               ("selected_utc", "2025-01-01T09:59:59+00:00"),
                               ("selected_utc", "2025-01-01T10:00:01")):
                selection.write_text(json.dumps(dict(record, **{field: bad})))
                with self.assertRaises(ValueError):
                    runner.blind_status(root, True)

    def test_pre_freeze_does_not_skip_existing_manifest(self):
        import shutil
        runner = load_script("run_all")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copyfile(PACKAGE / "freeze.py", root / "freeze.py")
            self.assertFalse(runner.freeze_status(root, True)["valid"])
            runner.py_command(root, "freeze.py", "create", "--root", root)
            self.assertTrue(runner.freeze_status(root, True)["valid"])
            (root / "new.py").write_text("pass")
            with self.assertRaisesRegex(ValueError, "Frozen source mismatch"):
                runner.freeze_status(root, True)

    def test_negative_suite_requires_specific_rejection(self):
        suite = load_script("forgery_suite")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "checker.py"
            for exit_code, text in ((0, '{"valid":true}'), (1, '{"valid":false,"error":"unrelated"}'),
                                    (1, 'crashed')):
                path.write_text(f"print({text!r})\nraise SystemExit({exit_code})\n")
                with self.assertRaises(ValueError):
                    suite.reject_one(path, {}, {}, "reason")


if __name__ == "__main__":
    unittest.main()
