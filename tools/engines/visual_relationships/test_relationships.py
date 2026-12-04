import json
import tempfile
import unittest
from pathlib import Path

from atlas import load
from check import check
from derive import build


class RelationshipTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.source = Path(self.temp.name) / "input.json"
        self.result = Path(self.temp.name) / "readings.json"
        fixture = Path(__file__).parent / "examples/three-relays.json"
        self.data = json.loads(fixture.read_text())

    def run_atlas(self):
        self.source.write_text(json.dumps(self.data))
        result = build(*load(self.source))
        self.result.write_text(json.dumps(result))
        self.assertEqual(check(self.source, self.result), len(self.data["designs"]))
        return result

    def test_changed_task(self):
        result = self.run_atlas()
        self.assertEqual([len(r["sites"]) for r in result.values()], [3, 2])
        self.data["query"] = ["north"]
        result = self.run_atlas()
        self.assertEqual([len(r["sites"]) for r in result.values()], [1, 2])
        self.data["query"] = []
        self.assertTrue(all(r["sites"] == [] for r in self.run_atlas().values()))

    def test_task_hidden(self):
        design = self.data["designs"]["Position chart"]
        # Remove the observation responding jointly to north and east.
        design["samples"] = [s[:s.rindex("<circle")]+"</svg>" for s in design["samples"]]
        self.assertIn("ambiguous", self.run_atlas()["Position chart"])

    def test_nonlinearity_and_moving_sites(self):
        design = self.data["designs"]["Position chart"]
        old = design["samples"][3]
        design["samples"][3] = design["samples"][0]
        with self.assertRaisesRegex(ValueError, "affine"):
            self.run_atlas()
        design["samples"][3] = old.replace('cx="8"', 'cx="9"')
        with self.assertRaisesRegex(ValueError, "addresses"):
            self.run_atlas()
