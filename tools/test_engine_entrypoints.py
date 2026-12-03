"""Exercise unified CLI routes whose native modules have more than one entry point."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().with_name("dm.py")


def invoke(*args):
    return subprocess.run(
        [sys.executable, str(CLI), *map(str, args)], capture_output=True, text=True
    )


class EngineEntrypointTests(unittest.TestCase):
    def test_linked_witness_trace_uses_the_same_source_at_each_step(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result.json"
            html = Path(directory) / "view.html"
            source = "inputs/trace-impossible.json"
            compiled = invoke("run", "linked_witness_views", source, "-o", output, "--html", html)
            self.assertEqual(compiled.returncode, 0, compiled.stderr)
            self.assertTrue(html.read_text().startswith("<!doctype html>"))
            preview = json.loads(output.read_text())["previews"][0]["result"]
            self.assertEqual(preview["certificate"]["kind"], "incompatible-trace")
            checked = invoke("check", "linked_witness_views", source, output)
            self.assertTrue(json.loads(checked.stdout)["ok"], checked.stderr)

    def test_lens_compiler_writes_a_checkable_certificate(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.json"
            output = Path(directory) / "certificate.json"
            source.write_text(json.dumps({"schema": "q73-source-v1", "worlds": [], "lp_models": []}))
            compiled = invoke("run", "bidirectional_lenses", source, output)
            self.assertEqual(compiled.returncode, 0, compiled.stderr)
            self.assertTrue(output.is_file(), "compiler returned success without a certificate")
            result = invoke("check", "bidirectional_lenses", source, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "verified")

    def test_absorption_checker_reads_the_supplied_certificate(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "certificate.json"
            output.write_text("{}")
            result = invoke("check", "law_absorption", output)
            self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
