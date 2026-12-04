"""Independent boundary and changed-subject controls for the contrast reading."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from subject_contrast import build


class ContrastReading(unittest.TestCase):
    def test_changed_background_and_selected_recovery(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source.json"
            old = root / "first"
            new = root / "second"
            source.write_text('{"kind":"text_contrast", "background":"9/50"}')
            build(source, old)
            source.write_text('{"kind":"text_contrast", "background":"1/5"}')
            record = build(source, new, old)
            cases = json.loads((new / "contrast.json").read_text())["cases"]
            self.assertEqual([row["closed_passing_bands"] for row in cases],
                             [[["0", "1/900"], ["197/200", "1"]], [["0", "1/180"]]])
            self.assertEqual([row["selected_ratio"] for row in cases], ["105/23", "21/5"])
            self.assertEqual([row["selected_passes"] for row in cases], [True, False])
            self.assertIn("background-change", {c["id"] for c in record["claims"]})
            for item in record["artifacts"]:
                self.assertTrue((new / item).is_file(), item)
            self.assertIn("Fail (1/180, 1]", (new / "contrast.svg").read_text())

    def test_singleton_at_equality(self):
        for background, foreground, singleton in [("7/40", "0", ["0", "0"]), ("11/60", "1", ["1", "1"])]:
            with self.subTest(background=background), TemporaryDirectory() as tmp:
                root = Path(tmp)
                source = root / "source.json"
                source.write_text(json.dumps({"kind": "text_contrast", "background": background,
                                              "foreground": foreground}))
                build(source, root / "result")
                row = json.loads((root / "result/contrast.json").read_text())["cases"][0]
                self.assertIn(singleton, row["closed_passing_bands"])
                self.assertEqual((row["selected_passes"], row["selected_ratio"]), (True, "9/2"))


if __name__ == "__main__":
    unittest.main()
