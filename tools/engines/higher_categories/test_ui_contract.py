"""Compiler tests: deterministic output and safe standalone HTML serialization."""
import importlib.util
import json
import pathlib
import re
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("q79_build_explorer", ROOT / "build_explorer.py")
COMPILER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(COMPILER)


class ExplorerCompilerTests(unittest.TestCase):
    def test_untrusted_labels_cannot_terminate_json_script(self):
        item = {"schema": "q79.certificate.v1", "request": {"title": "</script><script>forged()</script>"}, "jobs": []}
        html = COMPILER.compile_html([item], "var safe = 1;")
        data = re.search(r'<script id="certificate-data" type="application/json">(.*?)</script>', html, re.S).group(1)
        self.assertEqual(json.loads(data), [item])
        self.assertNotIn("</script>", data)
        self.assertNotIn("<script>forged()", html)

    def test_empty_package_rejected(self):
        with self.assertRaisesRegex(ValueError, "no q79.certificate"):
            COMPILER.compile_html([], "")

    def test_sorted_files_and_deterministic_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = pathlib.Path(directory)
            certificates = []
            for filename in ["b", "a"]:
                item = {"schema": "q79.certificate.v1", "request": {"id": filename}, "jobs": []}
                (directory / (filename + ".json")).write_text(json.dumps(item), encoding="utf-8")
                certificates.append(item)
            (directory / "ignored.json").write_text('{"schema":"other"}', encoding="utf-8")
            first, second = directory / "one.html", directory / "two.html"
            COMPILER.build(directory, first)
            COMPILER.build(directory, second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            data = re.search(r'<script id="certificate-data" type="application/json">(.*?)</script>', first.read_text(), re.S).group(1)
            self.assertEqual([c["request"]["id"] for c in json.loads(data)], ["a", "b"])

    def test_offline_resources_and_control_ids(self):
        html = COMPILER.compile_html([{"schema": "q79.certificate.v1", "jobs": []}], "var safe = 1;")
        self.assertEqual(set(re.findall(r'https?://[^\s"<>]+', html)), {"http://www.w3.org/2000/svg"})
        self.assertIsNone(re.search(r'<(?:script|link|img|iframe)\b[^>]*(?:src|href)\s*=', html, re.I))
        for control in ["world", "job", "mode2", "mode3", "mode4", "face", "route0", "route1", "scene", "detail", "scrub"]:
            self.assertIn('id="' + control + '"', html)


if __name__ == "__main__":
    unittest.main()
