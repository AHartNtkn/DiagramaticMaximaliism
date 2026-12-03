"""One integration check for SVG escaping and finite drawing coordinates."""
import importlib
import math
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET


class RendererTests(unittest.TestCase):
    def test_untrusted_labels_remain_text_and_positions_are_finite(self):
        try:
            render_svg = importlib.import_module("render").render_svg
        except (ImportError, AttributeError):
            self.fail("render.py must supply render_svg(snapshot, path)")
        long_root = 'root <0> & "quoted": ' + "a" * 180
        title = 'Proof <script>alert("unsafe")</script> & exact labels'
        assumptions = 'Source/model: y = (x - 1)^2 + 2; hypotheses: 0 <= x <= 2 & ' + 'W' * 260
        identity = 'Generated reduction: source_task - chart_task = (' + 'x + ' * 90 + '1) * source_equation'
        snapshot = {
            "title": title,
            "source": {"x<&>": "1/3"},
            "chart_id": 7,
            "current_hypotheses": True,
            "current_claim": False,
            "theorem_status": "REFUTED on the supplied domain",
            "view_coordinates": {"z": "<exact> & 3"},
            "note": "Text must escape <tags> & retain the exact labels.\x00",
            "assumptions": assumptions,
            "uniform_cells": [
                {"chart": 2, "parameters": 1, "hypotheses": True,
                 "claim": True, "task_signs": [-1, 0, 1]},
                {"chart": 9, "parameters": 0, "hypotheses": False,
                 "claim": None, "task_signs": [0]},
            ],
            "evidence": [{
                "polynomial": "p(u) = <symbol> & coefficient",
                "variable": "u",
                "point_label": "u = 0",
                "point_approx": -1e308,
                "leading_sign": 1,
                "zero_polynomial": False,
                "roots": [
                    {"label": long_root, "approx": -1e308, "multiplicity": 1},
                    {"label": "distinct exact root, same approximation",
                     "approx": -1e308, "multiplicity": 2},
                ],
                "sign": -1,
                "odd_crossings": 1,
                "point_root_index": None,
                "sturm_variations": [3, 1],
                "identity": identity,
            }, {
                "polynomial": "q(v) = 0",
                "variable": "v",
                "point_label": "any v",
                "point_approx": float("inf"),
                "leading_sign": 0,
                "zero_polynomial": True,
                "roots": [],
                "sign": 0,
                "odd_crossings": 0,
                "point_root_index": None,
                "sturm_variations": [0, 0],
                "identity": "q(v) = 0",
            }],
            "fiber_counts": [{
                "parameter_cell": "0 < t < 1",
                "total": 2,
                "class_counts": {"negative & <0": 1, "positive": 1},
            }],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "proof.svg"
            render_svg(snapshot, str(path))
            raw = path.read_text(encoding="utf-8")
            root = ET.fromstring(raw)
        ns = {"s": "http://www.w3.org/2000/svg"}
        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
        self.assertEqual(root.attrib["width"], "1100")
        self.assertEqual(root.findall(".//s:script", ns), [])
        self.assertNotIn("<script>", raw)
        self.assertIn("&lt;script&gt;", raw)
        self.assertNotIn("\x00", raw)
        titles = [element.text or "" for element in root.findall(".//s:title", ns)]
        self.assertIn(title, titles)
        self.assertIn(assumptions, titles)
        self.assertIn(identity, titles)
        self.assertTrue(any(long_root in value for value in titles))
        text = " ".join(root.itertext())
        self.assertIn("r1", text)
        self.assertIn("r2", text)
        self.assertIn("illustrative", text)
        self.assertIn("odd", text.lower())
        self.assertIn("REFUTED", text)
        self.assertIn("0 < t < 1", text)
        self.assertIn("Coverage certified by all CAD root stacks", text)
        self.assertIn("Free coordinates", text)
        self.assertIn("Task signs", text)
        for element in root.iter():
            for name in ("x", "y", "x1", "x2", "y1", "y2", "cx", "cy", "r", "width", "height"):
                if name in element.attrib:
                    number = float(element.attrib[name])
                    self.assertTrue(math.isfinite(number), (name, element.attrib[name]))
                    self.assertLess(abs(number), 100000)


    def test_rail_encodes_checked_order_and_coincidence(self):
        from render import _ordered_positions
        row = {"roots": [{"approx": 1.0}, {"approx": 1.0}],
               "point_approx": 1.0, "roots_left_of_point": 1}
        roots, point = _ordered_positions(row)
        self.assertLess(roots[0], point)
        self.assertLess(point, roots[1])
        row["point_root_index"] = 1
        roots, point = _ordered_positions(row)
        self.assertEqual(point, roots[1])
        del row["point_root_index"], row["roots_left_of_point"]
        self.assertIsNone(_ordered_positions(row)[1])

    def test_value_reading_comes_from_current_source_not_chart_representative(self):
        from compiler import compile_program
        from engine import synthesize
        from runtime import Session
        request = {"format":"root-proof/1","variables":["u"],"units":{"u":"1"},
                   "window":{"u":["0","1"]},"model":{"true":True},
                   "task":{"kind":"value","expression":"u*u"},
                   "edits":[{"id":"halve","kind":"map","updates":{"u":"u/2"}}]}
        session = Session(request,compile_program(request,synthesize(request)))
        before = session.set_state({"u":"1/2"})
        for selector in ({"choice":0}, {"witness":{"u":"1/4"}}, {"choice":0,"witness":{"u":"1/4"}}):
            with self.assertRaises(ValueError):
                session.edit("halve",**selector)
            self.assertEqual(session.snapshot()["source"],before["source"])
        after = session.edit("halve")["after"]
        self.assertEqual(before["chart_id"],after["chart_id"])
        self.assertEqual(after["value"],"1/16")
        self.assertIn("at this state: 1/16", self.visible_text(after))
        self.assertIn("displayed window", self.visible_text(after))

    @staticmethod
    def visible_text(snapshot):
        from render import render_svg
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"diagram.svg"
            render_svg(snapshot,path)
            tree = ET.parse(path)
            return " ".join(node.text or "" for node in tree.iter("{http://www.w3.org/2000/svg}text"))

    def test_rendered_fibre_at_branch_collision_and_two_witness_fibre(self):
        from compiler import compile_program
        from engine import synthesize
        from runtime import Session
        r = {"format":"root-proof/1","variables":["a","s"],"units":{"a":"1","s":"1"},
             "window":{"a":["0","1"],"s":["-1","1"]},"model":{"=":"s*s-a*a"},
             "task":{"kind":"fiber_count","parameter":"a",
                     "classifiers":{"positive":{">":"s"}},"select":{"class":"positive","count":1}},
             "edits":[{"id":"join","kind":"map","updates":{"a":"0","s":"0"}}]}
        session = Session(r,compile_program(r,synthesize(r)))
        two = session.set_state({"a":"1","s":"-1"})
        one = session.edit("join")["after"]
        self.assertEqual([s["fiber_counts"][0]["total"] for s in (two,one)],[2,1])
        self.assertIn("positive = false",self.visible_text(two))
        self.assertIn("Meets requested count.",self.visible_text(two))
        self.assertIn("Does not meet requested count.",self.visible_text(one))
        self.assertEqual(one["fiber_counts"][0]["class_counts"],{"positive":0})
        session.atlas["cad"]["cells"].reverse()
        self.assertEqual(session.fiber_at("0")["total"],1)


if __name__ == "__main__":
    unittest.main()
