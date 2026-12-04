import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

if __package__:
    from .subject_actions import build
else:
    from subject_actions import build


class CommandSubjectTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def run_route(self, source, name, previous=None):
        brief = self.root / "brief.json"
        brief.write_text(json.dumps(source), encoding="utf-8")
        directory = self.root / name
        directory.mkdir()
        record = build(brief, directory, previous)
        claims = {c["id"]: c for c in record["claims"]}
        for c in claims.values():
            self.assertTrue((directory / c["evidence"]).is_file())
        self.assertEqual(ET.parse(directory / "selection.svg").getroot().tag,
                         "{http://www.w3.org/2000/svg}svg")
        readings = json.loads((directory / "action-readings.json").read_text())
        return directory, claims, readings

    def test_missing_purpose_and_history_and_changed_source(self):
        source = {"states": ["-<a>", "b"], "commands": [{"name": "-go", "table": [0, 0]}]}
        first, claims, r = self.run_route(source, "first")
        case = r["selected_image"]
        self.assertEqual((case["start"], case["output"]), ("-<a>", "-<a>"))
        self.assertEqual(set(case["separation"]["outputs"]), {"-<a>", "b"})
        self.assertEqual(claims["actual-history"]["status"], "partial")
        self.assertEqual(claims["reading-choice"]["status"], "choice")
        self.assertEqual({tuple(w["history"]) for w in r["illustrative_histories"]["examples"]},
                         {("-go",), ("-go", "-go")})
        _, same, _ = self.run_route(source, "repeat", first)
        self.assertIn("unchanged", same["source-review"]["detail"])
        source["commands"][0]["table"] = [1, 0]
        _, changed, r = self.run_route(source, "changed", first)
        self.assertIn("changed", changed["source-review"]["detail"])
        self.assertEqual(len(r["selected_image"]["compatible_effects"]), 1)
        self.assertNotIn("separation", r["selected_image"])
        self.assertEqual(r["illustrative_histories"]["examples"][0], {"history": [], "undo_prefix": None})
        self.assertEqual(r["illustrative_histories"]["examples"][1]["undo_prefix"], ["-go"])

    def test_alias_commands_produce_a_real_undo_ambiguity(self):
        source = {"states": ["a", "b"], "commands": [
            {"name": "x", "table": [1, 0]}, {"name": "y", "table": [1, 0]}]}
        _, _, readings = self.run_route(source, "aliases")
        a, b = readings["illustrative_histories"]["examples"]
        self.assertNotEqual(a["undo_prefix"], b["undo_prefix"])

    def test_empty_commands(self):
        _, claims, r = self.run_route({"states": ["a"], "commands": []}, "only")
        self.assertEqual(claims["actual-history"]["status"], "covered")
        self.assertEqual(r["illustrative_histories"]["examples"], [{"history": [], "undo_prefix": None}])
        self.assertEqual(r["whole_effect"]["images"], [{"start": "a", "output": "a"}])


if __name__ == "__main__":
    unittest.main()
