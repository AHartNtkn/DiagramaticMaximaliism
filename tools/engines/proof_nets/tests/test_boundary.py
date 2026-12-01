import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BoundaryTests(unittest.TestCase):
    def test_protected_context_breaks_endpoint_joining(self):
        path = ROOT / "port_boundary.py"
        self.assertTrue(path.exists(), "graph boundary verifier must exist")
        spec = importlib.util.spec_from_file_location("port_boundary", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        result = module.verify()
        self.assertEqual(result["extended_normal_forms"], 2)
        self.assertFalse(result["extended_normal_forms_isomorphic"])
        self.assertTrue(result["bare_peak_joinable_modulo_isomorphism"])
        self.assertFalse(result["bare_peak_strongly_joinable"])


if __name__ == "__main__":
    unittest.main()
