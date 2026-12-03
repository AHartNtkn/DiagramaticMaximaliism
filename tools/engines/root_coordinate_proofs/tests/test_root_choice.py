import importlib.util
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class RootChoiceTests(unittest.TestCase):
    def test_complete_cad_uses_small_exact_root_definitions(self):
        self.assertIsNotNone(importlib.util.find_spec("cad_producer"), "compact exact root producer missing")
        from cad_producer import construct_cad
        import checker
        # All four roots belong to linear/quadratic input polynomials.
        polynomials = [[["24", 1], ["-121", 0]], [["1", 2], ["-2", 0]],
                       [["3", 1], ["-7", 0]]]
        result = construct_cad({"kind": "cad", "variables": ["q"], "polynomials": polynomials,
                                "formula": {"op": "true"}})
        checker.check_cad(result, ["q"], polynomials, {"op": "true"})
        sections = [c for c in result["cells"] if c["kind"] == "section"]
        self.assertEqual(len(sections), 4)
        descriptors = [c["sample"][0] for c in sections]
        self.assertIn("121/24", descriptors)
        self.assertIn("7/3", descriptors)
        self.assertTrue(all(not isinstance(v, dict) or len(v["defining_polynomial"]) <= 3 for v in descriptors))


if __name__ == "__main__":
    unittest.main()
