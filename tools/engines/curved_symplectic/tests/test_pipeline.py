"""End-to-end CLI contracts; the checker and synthesizer are independent."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def test_training_generation_and_isolated_verification(self):
        self.assertTrue((ROOT/'make_inputs.py').is_file(), 'training generator is missing')
        self.assertTrue((ROOT/'synthesizer.py').is_file(), 'synthesizer CLI is missing')
        with tempfile.TemporaryDirectory() as td:
            source, cert = Path(td)/'source.json', Path(td)/'cert.json'
            result = subprocess.run([sys.executable, str(ROOT/'make_inputs.py'), '--out', str(source)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            input_data = json.loads(source.read_text())
            self.assertGreaterEqual(len(input_data['meshes']), 10)
            self.assertGreaterEqual(len(input_data['maps']), 12)
            result = subprocess.run([sys.executable, str(ROOT/'synthesizer.py'), str(source), '--out', str(cert)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            result = subprocess.run([sys.executable, '-I', str(ROOT/'checker.py'), str(cert), '--input', str(source)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_invalid_source_cli_has_no_partial_certificate(self):
        self.assertTrue((ROOT/'synthesizer.py').is_file(), 'synthesizer CLI is missing')
        with tempfile.TemporaryDirectory() as td:
            source, cert = Path(td)/'bad.json', Path(td)/'cert.json'
            source.write_text('{"schema":"q84-input-v1","meshes":[],"maps":[]}')
            result = subprocess.run([sys.executable, str(ROOT/'synthesizer.py'), str(source), '--out', str(cert)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(cert.exists())

    def test_synthesis_is_deterministic(self):
        self.assertTrue((ROOT/'make_inputs.py').is_file(), 'training generator is missing')
        with tempfile.TemporaryDirectory() as td:
            source = Path(td)/'source.json'
            result = subprocess.run([sys.executable, str(ROOT/'make_inputs.py'), '--out', str(source)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            paths = [Path(td)/'one.json', Path(td)/'two.json']
            for path in paths:
                result = subprocess.run([sys.executable, str(ROOT/'synthesizer.py'), str(source), '--out', str(path)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(paths[0].read_bytes(), paths[1].read_bytes())


if __name__ == '__main__':
    unittest.main()
