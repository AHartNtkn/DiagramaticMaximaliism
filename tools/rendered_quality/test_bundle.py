"""Integration regressions at the subject-to-rendered-comparison entry point."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1]


class RenderedComparisonBundleTests(unittest.TestCase):
    def test_generated_labels_and_imported_replay(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            brief = {"kind": "relation", "left": ["reed", "silt", "clay"],
                     "right": ["iris", "moss", "rush"],
                     "pairs": [["reed", "rush"], ["silt", "moss"], ["clay", "iris"]],
                     "resolution": 1}
            source = root / "relation.json"
            source.write_text(json.dumps(brief), encoding="utf-8")

            def compare(input_path, target):
                call = subprocess.run([sys.executable, TOOLS / "dm.py", "compare", input_path,
                                       "--out", target, "--json"], capture_output=True, text=True)
                self.assertEqual(call.returncode, 0, call.stderr)
                result = json.loads((target / "report.json").read_text(encoding="utf-8"))
                return json.loads(call.stdout)["status"], result

            output = root / "original"
            status, report = compare(source, output)
            self.assertEqual(status, "CHECKED")
            figures = report["designs"]
            for result in figures.values():
                self.assertTrue(result["adequate"])
                self.assertEqual(len(result["readings"]), 9)
            self.assertEqual(figures["Listed order"]["metrics"]["incidental_events"], 3)
            self.assertEqual(figures["Reversed order"]["metrics"]["incidental_events"], 0)

            replay = json.loads((output / "replay.json").read_text(encoding="utf-8"))
            replay["designs"]["Outside reader"] = "curve.svg"
            (output / "curve.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40">'
                '<path d="M 0 0 Q 5 5 20 0"/></svg>', encoding="utf-8")
            extended = output / "extended.json"
            extended.write_text(json.dumps(replay), encoding="utf-8")
            imported = root / "imported"
            status, mixed = compare(extended, imported)
            self.assertEqual(status, "PARTIAL")
            self.assertEqual(mixed["designs"]["Outside reader"]["status"], "unsupported")
            status, again = compare(imported / "replay.json", root / "replayed")
            self.assertEqual(status, "PARTIAL")
            self.assertEqual(mixed, again)


if __name__ == "__main__":
    unittest.main()
