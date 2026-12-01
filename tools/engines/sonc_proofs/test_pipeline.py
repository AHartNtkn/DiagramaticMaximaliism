"""End-to-end source binding, replay, and source-freeze tests."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

try:
    import run_all
    import manifest_tool
except ModuleNotFoundError:
    run_all = manifest_tool = None


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(run_all, "benchmark replay runner is not implemented")
        self.assertIsNotNone(manifest_tool, "source-freeze verifier is not implemented")

    def test_manifest_detects_mutation_and_extra_executable_source(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root/"synthesizer.py").write_text("print('exact')\n")
            manifest_tool.freeze(root)
            self.assertEqual(manifest_tool.verify(root)["status"],"ok")
            (root/"synthesizer.py").write_text("print('different')\n")
            with self.assertRaises(ValueError):
                manifest_tool.verify(root)
            (root/"synthesizer.py").write_text("print('exact')\n")
            (root/"extra.py").write_text("print('extra')\n")
            with self.assertRaises(ValueError):
                manifest_tool.verify(root)

    def test_benchmark_expectation_is_not_passed_to_synthesizer(self):
        root = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as td:
            result = run_all.run(root,Path(td),case_ids={"motzkin","motzkin_false","degree_limit_unknown"},include_ablations=False)
            self.assertEqual([r["status"] for r in result["controls"]], ["proved_sonc","counterexample","unknown"])
            self.assertEqual(result["isolated_checker_replays"],3)
            self.assertEqual(result["controls"][1]["value"],"-1/10")

    def test_holdout_runner_rejects_unbound_execution_root(self):
        import holdout_runner
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaisesRegex(ValueError,"execution root"):
                holdout_runner.run(Path(td))

    def test_archived_holdout_artifacts_are_compared_before_reporting_success(self):
        import replay
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            a,b = root/"saved",root/"fresh"
            a.mkdir();b.mkdir()
            for name in ["certificate.json","checked.json","geometry.json","result.json"]:
                (a/name).write_text('{"status":"ok"}')
                (b/name).write_text('{"status":"ok"}')
            self.assertTrue(hasattr(replay,"compare_holdout_artifacts"),"holdout archival comparator is missing")
            replay.compare_holdout_artifacts(a,b)
            (a/"certificate.json").write_text('{"status":"forged"}')
            with self.assertRaisesRegex(ValueError,"certificate.json"):
                replay.compare_holdout_artifacts(a,b)


if __name__ == "__main__":
    unittest.main()
