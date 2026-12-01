"""Replay harness must audit isolation and compare actual bytes."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ReplayProtocolTests(unittest.TestCase):
    def setUp(self):
        path = ROOT/'run_all.py'
        self.assertTrue(path.exists(), 'replay harness is missing')
        spec = importlib.util.spec_from_file_location('q84_replay', path)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def test_checker_uses_standard_library_only(self):
        audit = self.module.audit_checker(ROOT/'checker.py')
        self.assertEqual(audit['sibling_imports'], [])
        self.assertIn('fractions', audit['imports'])

    def test_sibling_import_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/'checker.py'
            path.write_text('import exact_core\n')
            with self.assertRaises(ValueError):
                self.module.audit_checker(path)

    def test_dynamic_import_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/'checker.py'
            path.write_text('__import__("exact_core")\n')
            with self.assertRaises(ValueError):
                self.module.audit_checker(path)

    def test_byte_comparison_detects_tampering(self):
        with tempfile.TemporaryDirectory() as td:
            a, b = Path(td)/'a', Path(td)/'b'
            a.write_bytes(b'correct\n')
            b.write_bytes(b'correct\n')
            self.assertEqual(len(self.module.compare_bytes(a, b)), 64)
            b.write_bytes(b'changed\n')
            with self.assertRaises(ValueError):
                self.module.compare_bytes(a, b)


if __name__ == '__main__':
    unittest.main()
