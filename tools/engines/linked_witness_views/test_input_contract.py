import json
from pathlib import Path
import unittest

import semantic_checker
import synth


class LinkedInputTests(unittest.TestCase):
    def test_every_example_answers_its_original_queries(self):
        for path in Path(__file__).with_name("inputs").glob("*.json"):
            with self.subTest(path=path.name):
                spec = json.loads(path.read_text())
                answer = synth.generate(spec)
                report = semantic_checker.check_artifact(answer, subject=spec)
                self.assertTrue(report["ok"], report["errors"])

    def test_omitting_an_original_query_leaves_the_result_incomplete(self):
        path = Path(__file__).with_name("inputs") / "nonproduct.json"
        spec = json.loads(path.read_text())
        answer = synth.generate(spec)
        answer["requests"].pop()
        report = semantic_checker.check_artifact(answer, subject=spec)
        self.assertFalse(report["ok"])
        self.assertIn("requests", report["errors"][0])

    def test_unrecognized_task_obligation_is_reported(self):
        spec = json.loads((Path(__file__).with_name("inputs") / "count-only.json").read_text())
        spec["brief"]["tasks"]["universal_lift"] = True
        result = semantic_checker.check_artifact(synth.generate(spec), subject=spec)
        self.assertFalse(result["ok"])
        self.assertIn("universal_lift", result["errors"][0])

    def test_equal_spellings_can_represent_different_reading_values(self):
        names = ["first", "second"]
        relabelling = {"W": {"first": "second", "second": "first"},
                       "values": {"label": [[1, "1"], ["1", 1]]}}
        brief = {"kind": "finite", "W": names, "V": ["same"], "p": dict.fromkeys(names, "same"),
                 "source_readings": {"label": dict(zip(names, [1, "1"]))}, "relabellings": [relabelling]}
        source = {"kind": "finite", "brief": brief}
        result = synth.generate(source)
        self.assertTrue(semantic_checker.check_artifact(result, subject=source)["ok"])
        relabelling["values"]["label"] = {"1": 1}
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            synth.generate(source)
        result["brief"] = brief
        self.assertFalse(semantic_checker.check_artifact(result, subject=source)["ok"])
