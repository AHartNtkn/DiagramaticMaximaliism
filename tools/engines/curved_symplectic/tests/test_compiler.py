"""The rendering entry point must enforce the independent admission check."""
import json
import importlib.util
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


class CompilerAdmissionTests(unittest.TestCase):
    def compile(self, source, output):
        return subprocess.run([sys.executable, str(ROOT/'compile_explorer.py'), str(source), '--out', str(output)],
                              capture_output=True, text=True)

    def test_metric_incompatible_certificate_cannot_be_rendered(self):
        source = ROOT/'tests/fixtures/incompatible-metric-certificate.json'
        with tempfile.TemporaryDirectory() as td:
            output = Path(td)/'forged.html'
            result = self.compile(source, output)
            self.assertNotEqual(result.returncode, 0, 'compiler bypassed exact metric admission')
            self.assertFalse(output.exists())

    def test_changed_claim_cannot_be_rendered(self):
        data = json.loads((ROOT/'certificates/training.json').read_text())
        data['meshes'][0]['vertices'][0]['flat'] = True
        with tempfile.TemporaryDirectory() as td:
            source, output = Path(td)/'bad.json', Path(td)/'bad.html'
            source.write_text(json.dumps(data))
            result = self.compile(source, output)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(output.exists())

    def test_verified_certificate_renders_offline(self):
        with tempfile.TemporaryDirectory() as td:
            output = Path(td)/'good.html'
            result = self.compile(ROOT/'certificates/training.json', output)
            self.assertEqual(result.returncode, 0, result.stderr)
            text = output.read_text()
            self.assertIn('explorer-code', text)
            self.assertNotIn('https://', text)
            self.assertNotIn('http://', text.replace('http://www.w3.org/2000/svg', ''))

    def test_compiler_embeds_the_verified_snapshot(self):
        spec = importlib.util.spec_from_file_location('snapshot_compiler', ROOT/'compile_explorer.py')
        compiler = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(compiler)
        original = json.loads((ROOT/'certificates/training.json').read_text())
        with tempfile.TemporaryDirectory() as td:
            source, output = Path(td)/'input.json', Path(td)/'output.html'
            source.write_text(json.dumps(original))
            actual_run = subprocess.run

            def replace_after_actual_check(command, **kwargs):
                result = actual_run(command, **kwargs)
                self.assertEqual(result.returncode, 0, result.stderr)
                source.write_text('{}')
                return result

            with mock.patch.object(sys, 'argv', ['compile_explorer.py', str(source), '--out', str(output)]), \
                 mock.patch.object(compiler.subprocess, 'run', side_effect=replace_after_actual_check):
                compiler.main()
            payload = re.search(r'<script type="application/json" id="source-data">(.*?)</script>',
                                output.read_text(), flags=re.S).group(1)
            self.assertEqual(json.loads(payload), [original])


if __name__ == '__main__':
    unittest.main()
