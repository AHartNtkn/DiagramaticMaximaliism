"""Exercise witness gallery applicability and source readback through the public CLI."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / "docs/domain-problems/witness_layouts.py"


class WitnessSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.work = Path(tmp.name)
        cls.bundle = cls.work / "gallery"
        cls.original = ROOT / "tools/examples/briefs/auxiliary-witnesses.json"
        cls.brief = json.loads(cls.original.read_text())
        subprocess.run([sys.executable, WORKFLOW, "build", cls.original, cls.bundle, "--resolution", "3"],
                       capture_output=True, text=True, check=True)

    def replay(self, brief=None):
        args = [sys.executable, WORKFLOW, "check", self.bundle]
        if brief is not None:
            incoming = self.work / "current.json"
            incoming.write_text(json.dumps(brief))
            args.extend(["--against", incoming])
        return subprocess.run(args, capture_output=True, text=True)

    def test_source_and_replay_have_separate_claims(self):
        for replay in (self.replay(), self.replay(self.brief)):
            self.assertEqual(replay.returncode, 0, replay.stderr)
        data = json.loads((self.bundle / "readings.json").read_text())
        for family in data["families"]:
            for name, design in family["designs"].items():
                readings = {tuple(row["states"]): row["related"] for row in design["source_pairs"]}
                if name == "Incidence matrix":
                    self.assertIs(readings["s1", "s2"], False)
                    self.assertIs(readings["s1", "s3"], True)
                else:
                    self.assertEqual(set(readings.values()), {None})
        changed = deepcopy(self.brief)
        table = changed["subject"]["matrix"]
        table[0][1] = table[1][0] = 1
        outcome = self.replay(changed)
        self.assertNotEqual(outcome.returncode, 0)
        self.assertIn("'v00', 'v01': saved false, current true", outcome.stderr)

    def test_row_order_and_boolean_encoding_preserve_meaning(self):
        reordered = deepcopy(self.brief)
        spec = reordered["subject"]
        spec["name"] = "Another title"
        spec["states"].reverse()
        spec["matrix"] = [[bool(cell) for cell in reversed(row)] for row in reversed(spec["matrix"])]
        reordered["task"]["unique_evidence"] = False
        checked = self.replay(reordered)
        self.assertEqual(checked.returncode, 0, checked.stderr)

    def test_changed_task_and_ill_formed_relation(self):
        changed = deepcopy(self.brief)
        changed["task"]["unique_evidence"] = True
        task = self.replay(changed)
        self.assertNotEqual(task.returncode, 0)
        self.assertIn("unique_evidence changed from False to True", task.stderr)
        changed = deepcopy(self.brief)
        changed["subject"]["matrix"][0][1] = 1
        asymmetric = self.replay(changed)
        self.assertNotEqual(asymmetric.returncode, 0)
        self.assertIn("irreflexive symmetric Boolean relation", asymmetric.stderr)


if __name__ == "__main__":
    unittest.main()
