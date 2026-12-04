import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree

from core import compile_input
from producer import check, compose, load, produce, query
from render import composition_svg
from sympy import Matrix


class ProbeTests(unittest.TestCase):
    def test_rotated_responses_separate_signed_mixed_effects(self):
        spec = {"kind": "response", "p": 2, "q": 2,
                "mixed_basis": [[[1, 0], [0, 2]], [[0, 1], [1, 0]]]}
        algebra, cert = produce(spec)
        check(spec, cert)
        self.assertEqual(cert["selected"], "field_tensor")
        self.assertTrue(query(algebra, cert, "2*x1*y1", "x2*y2")["witness"]["equal"])
        effect = query(algebra, cert, "x1*y2", "0")["permitted_response"]
        self.assertNotEqual(effect["observed_difference"], "0")
        product = compose(algebra, cert, "x1+x2", "y1-y2")
        self.assertEqual(product["source_product"], list(map(str, algebra.vector("-x1*y1"))))

    def test_inputs_and_candidate_scopes(self):
        for name, selected in [("dual-number","square_zero"),("scalar-points","rational_points"),
                               ("operator-dual","square_zero"),("diagonal-relation","merged_diagonal")]:
            with self.subTest(name=name):
                spec = load(Path(__file__).parent / "examples" / (name+".json"))
                algebra, cert = produce(spec)
                self.assertEqual(cert["selected"], selected)
                check(spec, cert)
                self.assertTrue(query(algebra, cert, "1", "1")["witness"]["equal"])

    def test_unspecified_semantics_are_refused(self):
        for bad in [{"kind":"response","p":2,"q":2,"equations":["M11=0"]},
                    {"kind":"operators","size":4,"generators":[[[1,0],[0,1]]]},
                    {"kind":"response","p":True,"q":0},
                    {"kind":"response","p":1,"q":1,"settings":[{"h":[1],"k":[1],"weight":2}]}]:
            with self.subTest(source=bad), self.assertRaises(ValueError):
                compile_input(bad)

    def test_visible_cancellation(self):
        with tempfile.TemporaryDirectory() as directory:
            svg = Path(directory)/"product.svg"
            marked = composition_svg(svg, Matrix([[1,1],[0,1]]), Matrix([[1,0],[-1,1]]),
                                     0, 0, "a", "b")
            self.assertEqual(marked["value"], "0")
            self.assertEqual([p["product"] for p in marked["paths"]], ["1","-1"])
            ElementTree.parse(svg)


if __name__ == "__main__":
    unittest.main()
