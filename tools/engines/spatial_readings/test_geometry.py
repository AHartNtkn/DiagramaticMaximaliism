"""Check task transfer, a facet becoming redundant, and the rendered evidence."""

import copy
import itertools
import json
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from check import check
from reader import read_query
from render import reflow, render
from svg_check import check_svg
from synthesize import compile_source

EXAMPLE = Path(__file__).parent / "examples" / "trimmed_changes.json"


class ChangesWithJointLimit(unittest.TestCase):
    def setUp(self):
        self.source = json.loads(EXAMPLE.read_text())

    def test_changing_the_joint_limit(self):
        # Eliminating the shared auxiliary by hand gives -2 <= dx <= 2,
        # 0 <= dy <= 3 and dx + dy <= limit. Its first contact with the
        # rectangle is the bottom left corner, at limit -2.
        records = self.source["records"]
        for limit in (-3, -2, -1, 0, 1, Fraction(3, 2), 2, 3, 4, 5, 6):
            with self.subTest(limit=limit):
                self.source["inequalities"][-1]["b"] = str(limit)
                self.source["panel_budget"] = 2
                result = compile_source(self.source)
                report = check(self.source, result)
                if limit <= -2:
                    self.assertEqual(report["status"], "empty" if limit < -2 else "lower_dimensional")
                    continue
                self.assertEqual(report["minimum_panels"], 2 if limit >= 5 else 3)
                self.assertEqual(report["budget_feasible"], limit >= 5)
                self.assertEqual(report["facets"], 4 if limit >= 5 else 3 + (limit > 1) + (limit > 2))
                scene = result["scene"]
                ranks = reflow(scene)
                rank_scene = dict(ranks, per_panel=ranks["panels"])
                for left, right in itertools.product(records, repeat=2):
                    dx, dy = [Fraction(y) - Fraction(x)
                              for x, y in zip(left["values"], right["values"])]
                    expected = -2 <= dx <= 2 and 0 <= dy <= 3 and dx + dy <= limit
                    for drawing in (scene, rank_scene):
                        reading = read_query(drawing, left["id"], right["id"])
                        self.assertEqual(reading["answer"], expected)
                        self.assertEqual(len(reading["observations"]), report["facets"] if expected else 1)
                        for cited in reading["observations"]:
                            marks = drawing["per_panel"][cited["panel"]]["marks"]
                            first, second = cited["left_endpoint"], cited["right_endpoint"]
                            ordered = Fraction(marks[first[0]][first[1]]) <= Fraction(marks[second[0]][second[1]])
                            self.assertEqual(ordered, expected)
                            self.assertEqual(cited["relation"], "<=" if ordered else ">")

    def test_rendering_accepts_unnamed_subject(self):
        del self.source["name"]
        self.source["records"][0]["id"] = "line\r<&\""
        result = compile_source(self.source)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "changes.svg"
            render(result, output, rank_mode=True)
            report = check_svg(result, output)
            self.assertEqual(report["scalar_marks_verified"], 42)

    def test_recordless_whole_space(self):
        self.source["inequalities"] = []
        self.source["records"] = []
        result = compile_source(self.source)
        self.assertEqual(check(self.source, result)["minimum_panels"], 0)
        with self.assertRaisesRegex(ValueError, "loaded record"):
            read_query(result["scene"], "origin", "origin")

    def test_minimum_matches_facet_classes(self):
        result = compile_source(self.source)
        result["minimum_panels"] = len(result["facets"])
        with self.assertRaisesRegex(ValueError, "minimum"):
            check(self.source, result)

    def test_source_dimensions_and_budget(self):
        for key, value in (("dimension", 0), ("panel_budget", -1), ("panel_budget", True)):
            source = copy.deepcopy(self.source)
            source[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                compile_source(source)


if __name__ == "__main__":
    unittest.main()
