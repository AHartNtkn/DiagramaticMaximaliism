"""Exercise the public source, both render paths and the independent checker."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from check import check
from discover import run_request

ROOT = Path(__file__).resolve().parent
EXAMPLE = ROOT / "examples/dials.json"


class SharedViewUsage(unittest.TestCase):
    def setUp(self):
        self.source = json.loads(EXAMPLE.read_text())

    def test_public_source(self):
        for method in ("auto", "exact"):
            with self.subTest(method=method), TemporaryDirectory() as output:
                report = Path(output) / "report.json"
                figure = Path(output) / "figure.svg"
                subprocess.run([sys.executable, ROOT / "discover.py", EXAMPLE, "--out", report,
                                "--method", method, "--svg", figure], check=True)
                proof = subprocess.run([sys.executable, ROOT / "check.py", EXAMPLE, report],
                                       check=True, text=True, capture_output=True)
                self.assertEqual(json.loads(proof.stdout)["finest_witnesses"], 2)
                labels = list(ET.parse(figure).getroot().itertext())
                self.assertIn("ivory / reed   forced", labels)
                self.assertIn("ivory / ash   impossible", labels)
                if method == "auto":
                    self.assertIn("Before selection · 1 bit", labels)
                    self.assertIn("After pairing amber with ash · 2 bits", labels)
                else:
                    self.assertIn("ivory   →   • reed", labels)

    def test_discovery_and_coarser_kernel(self):
        source = {side: self.source[side] for side in ("left", "right")}
        for choice in ({}, {"target_kernel": [[1, 0]], "list_partners": ["amber"]},
                       {"target_kernel": [[1, 0], [0, 1]], "list_forced_pairs": True}):
            request = dict(source, **choice)
            result = json.loads(json.dumps(run_request(request)))
            self.assertTrue(check(request, result)["valid"])
            if "target_kernel" in choice:
                self.assertEqual(result["selection"]["retained_count"], 1)

    def test_checker_requires_the_full_finest_witness_set(self):
        result = json.loads(json.dumps(run_request(self.source)))
        result["finest"].pop()
        result["finest_count"] -= 1
        with self.assertRaisesRegex(ValueError, "finest witnesses"):
            check(self.source, result)

    def test_zero_alphabet_unequal_sides(self):
        source = {"left": {"states": ["a", "b", "c"], "commands": {}},
                  "right": {"states": ["x", "y"], "commands": {}},
                  "target_type": 1, "pairs": [["a", "x"], ["b", "y"]],
                  "queries": [["c", "x"]], "list_forced_pairs": True}
        report = json.loads(json.dumps(run_request(source)))
        self.assertEqual(check(source, report)["finest_witnesses"], 6)

    @unittest.skipUnless(shutil.which("node"), "Node is needed for the browser semantics tests")
    def test_browser_cases(self):
        subprocess.run(["node", ROOT / "test_explorer.js"], capture_output=True, check=True)


if __name__ == "__main__":
    unittest.main()
