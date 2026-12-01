"""End-to-end build validation and data/script separation."""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from build_viewer import build
from checker import check_hierarchy, check_schematic
from synth import producer_metrics, schematic


class ViewerBuildTests(unittest.TestCase):
    def test_not_bad_render_fixture_is_a_valid_safe_observed_transition_system(self):
        bundle = json.loads((ROOT / "certificates.json").read_text(encoding="utf-8"))
        hierarchy = next(h for h in bundle["hierarchies"] if h["kind"] == "lts")
        hierarchy.pop("refinement", None)
        for level in hierarchy["levels"]:
            level["observations"] = [["not_bad"] for _ in range(level["size"])]
            if "must_observations" in level:
                level["must_observations"] = [["not_bad"] for _ in range(level["size"])]
        hierarchy["metrics"] = producer_metrics(hierarchy)
        check_hierarchy(hierarchy)
        self.assertTrue(all(row["laws"]["safe"]["holds"] for row in hierarchy["ledger"]))

    def test_browser_word_length_limit_is_checked_before_emitting_html(self):
        record = schematic("long-words", "path_swaps", {"east": [0, 9998], "north": [0, 1]})
        check_schematic(record)
        bundle = json.loads((ROOT / "certificates.json").read_text(encoding="utf-8"))
        bundle["schematics"] = [record]
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp) / "words.json", Path(tmp) / "viewer.html"
            source.write_text(json.dumps(bundle), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "[Bb]rowser.*word length"):
                build(source, output)
            self.assertFalse(output.exists())

    def test_a_family_starting_after_the_slider_range_is_rejected_before_html_is_written(self):
        record = schematic("late-base", "cyclic", {"modulus": [0, 2]}, n0=13)
        check_schematic(record)
        bundle = json.loads((ROOT / "certificates.json").read_text(encoding="utf-8"))
        bundle["schematics"] = [record]
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp) / "late.json", Path(tmp) / "viewer.html"
            source.write_text(json.dumps(bundle), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "[Bb]rowser.*1.*12"):
                build(source, output)
            self.assertFalse(output.exists())

    def test_checker_certified_unsafe_browser_integers_are_rejected_before_html_is_written(self):
        cases = [(9007199254740993, 32 - 12 * 9007199254740993, 12),
                 (1000000000000001, -9007199254740990, 11)]
        for a, b, n0 in cases:
            with self.subTest(a=a), tempfile.TemporaryDirectory() as tmp:
                record = schematic("unsafe-browser", "cyclic", {"modulus": [a, b]}, n0=n0)
                check_schematic(record)
                bundle = json.loads((ROOT / "certificates.json").read_text(encoding="utf-8"))
                bundle["schematics"] = [record]
                source, output = Path(tmp) / "unsafe.json", Path(tmp) / "viewer.html"
                source.write_text(json.dumps(bundle), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "[Bb]rowser.*integer|integer.*[Bb]rowser"):
                    build(source, output)
                self.assertFalse(output.exists())

    def test_invalid_certificate_cannot_be_labeled_verified(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp) / "bad.json", Path(tmp) / "viewer.html"
            source.write_text('{"schema":"q68-v1","schematics":[],"hierarchies":[]}', encoding="utf-8")
            with self.assertRaises(ValueError):
                build(source, output)
            self.assertFalse(output.exists())

    def test_labels_remain_json_data_even_when_they_resemble_script_or_template_syntax(self):
        bundle = json.loads((ROOT / "certificates.json").read_text(encoding="utf-8"))
        label = '</script><script>throw Error("injected")</script> @@VIEWER_JS@@'
        bundle["hierarchies"][0]["levels"][0]["labels"][0] = label
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp) / "labels.json", Path(tmp) / "viewer.html"
            source.write_text(json.dumps(bundle), encoding="utf-8")
            build(source, output)
            html = output.read_text(encoding="utf-8")
            payload = re.search(r'<script id="q68-bundle" type="application/json">(.*?)</script>', html, re.S).group(1)
            decoded = json.loads(payload)
            self.assertEqual(decoded["hierarchies"][0]["levels"][0]["labels"][0], label)
            self.assertEqual(len(re.findall(r"<script\b", html)), 3)
            self.assertNotIn('<script>throw Error("injected")', html)


if __name__ == "__main__":
    unittest.main()
