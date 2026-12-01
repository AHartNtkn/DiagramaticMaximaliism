import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("q84_forgery_suite", ROOT/"forgery_suite.py")
suite = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(suite)


class ForgeryHarnessTest(unittest.TestCase):
    def test_bad_baseline_does_not_count_as_negative_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            empty = Path(folder)/"unverified.json"
            empty.write_text(json.dumps({"schema":"unverified"}))
            with self.assertRaisesRegex(ValueError, "baseline"):
                suite.run_forgeries(empty, empty)

    def test_missing_world_fixture_is_diagnostic(self):
        with self.assertRaisesRegex(ValueError, "positive curved"):
            suite.claim_edits({"meshes":[], "maps":[]})

    def test_process_crash_is_not_a_verifier_rejection(self):
        for status, stderr in [(0,""),(1,"Traceback (most recent call last):"),
                               (2,"unrecognized arguments"),(1,"verification failed: unrelated")]:
            with self.subTest(status=status), self.assertRaises(ValueError):
                suite.rejection_reason("test", status, stderr, "incorrect certificate")

    def test_valid_rejection_returns_diagnostic(self):
        reason = "verification failed: incorrect certificate maps"
        self.assertEqual(suite.rejection_reason("test",1,reason, "incorrect certificate maps"),reason)
