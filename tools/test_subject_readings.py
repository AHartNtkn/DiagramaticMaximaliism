"""Selective mathematical replay on polynomial state charts and reading windows."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import subject_readings as route

EXAMPLE = TOOLS / "examples" / "briefs" / "calibration.json"
LOSS = "reading/polynomial_graph/read_setting/coordinate/source%3Aloss"
FULL = "reading/polynomial_graph/read_setting/coordinate/full_parameter"


def read(path):
    return json.loads(path.read_text())


class ReadingWorkspaceTests(unittest.TestCase):
    def build(self, root, name, brief, previous=None):
        source, target = root / (name + ".json"), root / name
        source.write_text(json.dumps(brief))
        target.mkdir()
        result = route.build(source, target, previous)
        for item in result["artifacts"] + [c["evidence"] for c in result["claims"]]:
            self.assertTrue((target / item).is_file())
        return target, {claim["id"]: claim for claim in result["claims"]}

    def test_narrowing_reuses_carrier_and_identifies_the_excluded_source_states(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief = read(EXAMPLE)
            wide, claims = self.build(root, "wide", brief)
            self.assertIn("Exact recovery fails", claims[LOSS]["detail"])
            brief["task"]["window"]["setting"] = [0, "1/2"]
            with patch.object(route.bridge, "run_checked", wraps=route.bridge.run_checked) as producer:
                narrow, claims = self.build(root, "narrow", brief, wide)
                self.assertEqual([c.args[0] for c in producer.call_args_list], ["continuous_task_charts"])
            change = read(narrow / "refresh.json")
            self.assertEqual(change["carrier"], "replayed")
            self.assertEqual(change["excluded_witnesses"][0]["outside"], [{"setting": "5/4"}, {"setting": "3/4"}])
            self.assertEqual(claims[LOSS]["status"], "partial")
            self.assertIn("decoder valid throughout", claims[LOSS]["detail"])
            self.assertEqual(claims[FULL]["status"], "covered")
            self.assertEqual(claims["global-state-chart"]["status"], "covered")
            with patch.object(route.bridge, "run_checked", side_effect=AssertionError("Unexpected rediscovery")):
                again, claims = self.build(root, "again", brief, narrow)
            self.assertEqual(read(again / "refresh.json")["readings"], {"polynomial_graph": "replayed"})

    def test_changed_model_discovers_new_chart_and_witness_in_source_terms(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief = read(EXAMPLE)
            wide, _ = self.build(root, "initial", brief)
            # Change the constant in the model, retaining all task and coordinate names.
            brief["subject"]["equations"][0]["poly"][-1][0] = -7
            changed, claims = self.build(root, "shift", brief, wide)
            record = read(changed / "refresh.json")
            self.assertEqual(record["carrier"], "computed")
            self.assertEqual(record["readings"], {"polynomial_graph": "computed"})
            self.assertIn("loss=97/16", claims[LOSS]["detail"])

    def test_unsupported_window_and_incompatible_sensor_keep_their_own_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief = read(EXAMPLE)
            brief["task"]["profiles"][0]["sensor"] = [[1, 0]]
            first, claims = self.build(root, "bad-dimension", brief)
            self.assertEqual(claims[LOSS]["status"], "missing")
            brief["task"]["window"] = {"loss": [1, 2]}
            second, claims = self.build(root, "nonlinear-window", brief, first)
            self.assertEqual(claims["global-state-chart"]["status"], "covered")
            self.assertEqual(claims["reading-handoff"]["status"], "missing")
            self.assertEqual(read(second / "refresh.json")["readings"], {})


if __name__ == "__main__":
    unittest.main()
