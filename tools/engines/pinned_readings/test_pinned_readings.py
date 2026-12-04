from copy import deepcopy
import json
from pathlib import Path
import unittest

import sympy as sp

from engine import CheckError, InvalidQuery, Unsupported, compile_source, number, query_fields, release_certificate, solve, verify
from figure import render


EXAMPLES = Path(__file__).parent / "examples"


class PinnedReadingsTests(unittest.TestCase):
    def test_one_specimen_three_certified_verdicts(self):
        source = json.loads((EXAMPLES / "calibration.json").read_text())
        query = json.loads((EXAMPLES / "locked.json").read_text())
        result = release_certificate(source, query)
        self.assertTrue(verify(source, result, query))
        cases = {tuple(row["released"]): row["certificate"] for row in result["cases"]}
        self.assertEqual(cases[()]["verdict"], "forced")
        other = cases["load",]
        self.assertEqual(other["verdict"], "component")
        a, b, _ = map(number, other["witness"]["point"])
        self.assertEqual((a*a, (a+b)**2, (a+b/2)**2), (1, 1, 0))
        move = cases["at_one",]
        self.assertEqual(move["verdict"], "movable")
        self.assertEqual(move["witness"]["path"]["segments"][0]["kind"], "radial_arc")
        self.assertEqual(result["minimal_releases_to_at_least"]["movable"], [["at_one"],["at_zero"]])
        html = render(source, result)
        self.assertEqual(html.count('<section id="case-'), 8)
        self.assertIn("radial", str(move))
        self.assertIn("Branch equations", html)
        changed = deepcopy(move)
        changed["witness"]["path"]["composition"] = "Traverse in reverse order"
        with self.assertRaises(CheckError):
            verify(source, changed)
        with self.assertRaises(CheckError):
            verify(source, move, query)

    def test_cooperating_pins_and_arbitrary_native_coordinates(self):
        source = {"coordinates": ["x", "y"], "laws": ["y-3*x-2"],
                  "readings": {"p": "x", "r": "y", "candidate": "x+y"}}
        query = {"point": ["1/3", 3], "pins": ["r","p"], "challenge": "candidate"}
        group = release_certificate(source,query)
        self.assertTrue(verify(source,group,query))
        self.assertEqual(group["minimal_releases_to_at_least"]["movable"], [["p","r"]])
        group["cases"][2]["released"] = []
        with self.assertRaises(CheckError):
            verify(source, group)

    def test_reflection_and_tangent_limit(self):
        # Circle pairs on an affine slice with a non-unit native coordinate.
        source = {"coordinates": ["u","x","y"], "laws": ["u-2*x"],
                  "readings": {"left": "(x+2)**2+y**2", "right": "(x-2)**2+y**2", "height":"y"}}
        for height,expected in [(sp.Rational(2,3),"component"),(0,"forced")]:
            query = {"point": [0,0,str(height)], "pins":["left","right"],"challenge":"height"}
            result = solve(source,*query_fields(query))
            self.assertEqual(result["verdict"], expected)
            self.assertTrue(verify(source,result,query))
            if height:
                self.assertEqual(number(result["witness"]["value"]), -height)

    def test_growing_polynomial_pins_and_algebraic_specimen(self):
        source = {"coordinates":["a","b","c"],"readings":{
            str(j):f"a+({j})*b+({j*j})*c" for j in range(5)}}
        point = [{"poly":[1,0,-2],"interval":[1,2]},0,0]
        for pins,expected in [(["0","1","2"],"forced"),(["1","2"],"movable")]:
            query={"point":point,"pins":pins,"challenge":"4"}
            certificate=solve(source,*query_fields(query))
            self.assertEqual(certificate["verdict"],expected)
            self.assertTrue(verify(source,certificate,query))

    def test_respects_source_and_query_contract(self):
        src={"coordinates":["x","y"],"readings":{"x":"x"}}
        for extra in [{"inequalities":["x"]},{"window":{"x":[0,1]}},
                      {"readings":{"x":"x/x"}},{"laws":["x*y"]},
                      {"readings":{"x":"x**2+y**2","other":"x**2+2*y**2"}}]:
            with self.subTest(extra=extra), self.assertRaises(Unsupported):
                compile_source({**src,**extra})
        with self.assertRaises(InvalidQuery):
            query_fields({"point":[0,0],"pins":"x","challenge":"x"})


if __name__ == "__main__":
    unittest.main()
