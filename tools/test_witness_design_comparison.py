"""End-to-end checks for complete-design frontiers and the effect of changing layout."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
DOMAIN = ROOT / "docs/domain-problems"
WORKFLOW = DOMAIN / "witness_layouts.py"
PROBE = DOMAIN / "witness-layout-example.json"


def invoke(*args):
    subprocess.run([sys.executable, *args], check=True, capture_output=True, text=True)


def read(path):
    return json.loads(path.read_text())


class CompleteDesignTests(unittest.TestCase):
    def test_larger_family_and_layout_scope(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "comparison"
            invoke(WORKFLOW, "compare", PROBE, out)
            report = read(out / "comparison.json")
            self.assertEqual((report["positive_pairs"], report["negative_pairs"]), (5, 5))
            self.assertEqual(len(report["designs"]), 9)
            source = read(PROBE)["subject"]
            for row in report["designs"].values():
                self.assertTrue(row["decision_complete"])
                for pair in row["source_pairs"]:
                    i, j = [int(alias[1:]) - 1 for alias in pair["states"]]
                    self.assertIs(pair["related"], bool(source["matrix"][i][j]))
            direct = report["designs"]["direct/Incidence matrix"]
            self.assertEqual(direct["witnessed_positives"], 0)
            self.assertFalse(direct["shared_witness_complete"])
            self.assertEqual(direct["worst_reading_premises"], 1)
            for task in ("decision", "shared_witness"):
                self.assertEqual(report["frontiers"][task]["tradeoffs_lost_without_larger_families"],
                                 ["pair-witnesses/Listed order"])
            extended = Path(tmp) / "extra-order"
            invoke(WORKFLOW, "compare", PROBE, extended, "--order-by-support")
            expanded = read(extended / "comparison.json")
            order = read(extended / "minimum-1/mean-order/incidence.json")["right"]
            self.assertEqual(order, ["m1", "m3", "m2"])
            alternative = expanded["designs"]["minimum-1/Mean source position"]
            self.assertTrue(alternative["shared_witness_complete"])
            self.assertEqual((alternative["incidental_events"], alternative["inspection_sites"]), (2, 7))
            for task in ("decision", "shared_witness"):
                self.assertEqual(expanded["frontiers"][task]["tradeoffs_lost_without_larger_families"], [])

    def test_complete_source_comparison_at_coarser_resolution(self):
        six = ROOT / "tools/examples/briefs/auxiliary-witnesses.json"
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            invoke(WORKFLOW, "build", six, folder / "witnesses")
            out = folder / "comparison"
            invoke(WORKFLOW, "compare", six, out, "--bundle", folder / "witnesses", "--resolution", "3")
            report = read(out / "comparison.json")
            self.assertEqual(len(report["designs"]), 12)
            self.assertEqual(report["frontiers"]["decision"]["tradeoffs_lost_without_larger_families"], [])
            self.assertIn("direct/Incidence matrix", report["frontiers"]["decision"]["nondominated"])
            self.assertNotIn("direct/Incidence matrix", report["frontiers"]["shared_witness"]["adequate_designs"])
            for layout, row in report["designs"].items():
                if layout.endswith("Incidence matrix"):
                    self.assertEqual((row["positive_decisions"], row["negative_decisions"]), (12, 3))
                else:
                    self.assertEqual((row["positive_decisions"], row["negative_decisions"]), (0, 0))
                    self.assertTrue(all(p["related"] is None for p in row["source_pairs"]))


if __name__ == "__main__":
    unittest.main()
