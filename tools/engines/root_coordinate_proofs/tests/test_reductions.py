import importlib.util
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.test_pipeline import parabola


class ReductionTests(unittest.TestCase):
    def test_source_equation_generates_a_square_reason(self):
        self.assertIsNotNone(importlib.util.find_spec("reductions"), "equation reduction synthesis missing")
        import engine, checker
        from contract import parse_poly, pjson
        atlas = engine.synthesize(parabola())
        checker.check_atlas(parabola(), atlas)
        wanted = pjson(parse_poly("(x-1)**2", atlas["problem"]["variables"]))
        self.assertTrue(any(r["reduced_polynomial"] == wanted for r in atlas["reductions"]))
        self.assertFalse(any(f.get("op") == ">=" and f.get("poly") == atlas["problem"]["claim"]["poly"]
                             for f in atlas["problem"]["source"]["args"]))


if __name__ == "__main__":
    unittest.main()
