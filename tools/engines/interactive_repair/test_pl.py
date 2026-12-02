import copy
import json
import unittest
from fractions import Fraction as Q
from random import Random
from pathlib import Path

import pl_checker
import pl_engine


def example():
    path = Path(__file__).parent / "probes" / "continuous_interval.json"
    return json.loads(path.read_text())


class ContinuousTests(unittest.TestCase):
    def audit(self, spec):
        report = pl_engine.solve(spec)
        self.assertTrue(pl_checker.check(spec, report))
        return report

    def test_continuous_joint_repair(self):
        r = self.audit(example())
        bad = r["trials"][0]
        self.assertIn("view.0.commute", bad["failures"])
        self.assertIn("grid_adequate", bad["failures"])
        self.assertEqual(r["frontier"], [[0, 1, 1, 0]])
        fixed = r["trials"][-1]
        self.assertTrue(fixed["lawful"])
        self.assertEqual(fixed["relation"], "dominates")
        self.assertEqual(fixed["quality"]["grid_margin"], "0")
        self.assertEqual(fixed["quality"]["task_radius"], "0")

    def test_blank_box(self):
        s = example()
        for key in ("baseline", "charts", "repairs"):
            del s[key]
        del s["views"][0]["repairs"]
        self.assertTrue(any(row["lawful"] for row in self.audit(s)["trials"]))

    def test_coverage_gap_and_discontinuity(self):
        for pieces in [
            [{"when": [{"le": [1, 0]}], "map": [[0, 0]]}],
            [{"when": [{"le": [1, 0]}], "map": [[0, 0]]},
             {"when": [{"le": [-1, 0]}], "map": [[0, 1]]}],
        ]:
            s = example()
            s["repairs"] = [{"pieces": pieces}]
            with self.assertRaises(ValueError):
                pl_engine.solve(s)

    def test_polytope_diagonal_and_nonaxis_view(self):
        s = {"schema":"q103.pl/1", "ambient":{"box":[[0,1],[0,1]]},
             "legal":{"box":[[0,1],[0,1]], "where":[{"le":[1,1,-1]}]},
             "tasks":[{"id":"only","when":[]}], "grid":1,"viewport":[[0,1]],
             "geometry":[[1,1,0]], "views":[{"id":"sum","map":[[1,1,0]],
             "repairs":[{"clamp":[[0,1]]}]}],
             "repairs":[{"pieces":[
                 {"when":[{"le":[1,1,-1]}],"map":[[1,0,0],[0,1,0]]},
                 {"when":[{"le":[-1,-1,1]}],"map":[[1,0,0],[-1,0,1]]}]}],
             "charts":[{"map":[[1,0]]}]}
        result = self.audit(s)["trials"][0]
        self.assertTrue(result["lawful"])
        self.assertEqual(result["quality"]["task_radius"], "inf")

    def test_interior_gap_and_task_partition(self):
        s = example()
        s["tasks"][1]["when"] = [{"lt": [-1,"1/2"]}]
        with self.assertRaises(ValueError):
            pl_engine.solve(s)

    def test_triangle_joint_repair(self):
        path = Path(__file__).parent / "probes" / "continuous_triangle.json"
        result = self.audit(json.loads(path.read_text()))
        self.assertEqual(result["frontier"], [[0,1,1,1,0]])
        after = result["trials"][-1]
        self.assertEqual(after["delta"]["cue.separates.0.1"], "1")
        self.assertEqual(after["delta"]["law.0"], "0")
        self.assertEqual(after["delta"]["grid_adequate"], "1")

    def test_open_task_straddling_interior_only(self):
        s = example()
        s["tasks"] = [
            {"id":"neg","when":[{"le":[1,"-1/3"]}]},
            {"id":"open","when":[{"lt":[-1,"1/3"]},{"lt":[1,"-2/3"]}]},
            {"id":"pos","when":[{"le":[-1,"2/3"]}]},
        ]
        result = self.audit(s)
        self.assertFalse(result["frontier"])
        self.assertTrue(all(r["quality"]["grid_adequate"] == 0 for r in result["trials"]))

    def test_negative_midpoint_and_degenerate_box(self):
        for coord,expected in [("-1/2","0"),("-3/2","0"),("-1/4","1/4"),("0","1/2")]:
            s = {"schema":"q103.pl/1","ambient":{"box":[[coord,coord]]},
                 "legal":{"box":[[coord,coord]]},"tasks":[{"id":"t","when":[]}],
                 "grid":1,"viewport":[[-2,1]],"charts":[{"map":[[1,0]]}]}
            row = self.audit(s)["trials"][0]
            self.assertEqual(row["quality"]["grid_margin"],expected)
            self.assertTrue(row["lawful"])
        self.assertEqual(pl_engine.snap(Q(-3,2),Q(1)),-1)
        self.assertEqual(pl_checker.quant(Q(1),(Q(-1,2),)),(0,))

    def test_law_and_invalid_gesture(self):
        s = example()
        s["laws"] = [{"id":"too_strong","when":[{"lt":[-1,"1/3"]}],
                      "then":[{"lt":[0,1,"-1/2"]}]}]
        s["gestures"] = [{"targets":[{"map":[[1,1]]}]}]
        report = self.audit(s)
        for row in report["trials"]:
            self.assertIn("law.0",row["failures"])
            self.assertIn("gesture.legal",row["failures"])

    def test_projected_lower_dimensional_legal_range(self):
        s = {"schema":"q103.pl/1","ambient":{"box":[[0,1],[0,1]]},
             "legal":{"box":[[0,1],[0,1]],"where":[{"le":[1,-1,0]},{"le":[-1,1,0]}]},
             "repairs":[{"map":[[1,0,0],[1,0,0]]}],"tasks":[{"id":"all","when":[]}],
             "views":[{"id":"full","map":[[1,0,0],[0,1,0]],
                       "repairs":[{"map":[[1,0,0],[0,1,0]]},
                                  {"map":[[1,0,0],[1,0,0]]}]}],
             "grid":1,"viewport":[[0,1],[0,1]],"baseline":[0,0,0,0]}
        report = self.audit(s)
        self.assertIn("view.0.range",report["trials"][0]["failures"])
        self.assertEqual(report["frontier"],[[0,1,0,0]])

    def test_independent_halfspace_decisions(self):
        # Compare the two distinct kernels on open/closed rational slices of a square.
        from pl_input import boxrows
        rng = Random(103)
        box = boxrows(((Q(-1),Q(1)),)*2)
        for _ in range(100):
            domain = box + tuple(
                (tuple(Q(rng.randrange(-3,4)) for _ in range(3)), bool(rng.randrange(2)))
                for _ in range(4))
            point = pl_engine.feasible(2,domain)
            corners = pl_checker.vertices(2,domain)
            self.assertEqual(point is not None, bool(corners))
            if corners:
                self.assertTrue(pl_checker.holds(domain,point))
                row = tuple(Q(rng.randrange(-2,3)) for _ in range(3))
                values = [pl_checker.evaluate(row,v) for v in corners]
                self.assertEqual(pl_engine.bounds(2,domain,row),(min(values),max(values)))

    def test_gesture_capability_inclusion(self):
        s=example()
        s["gestures"]=[{"all_segments":True},{"targets":[{"map":[[1,0]]}]},
                       {"targets":[{"map":[[1,0]]},{"map":[[0,0]]}]}]
        result=self.audit(s)
        for r in result["trials"]:
            bits=[r["quality"][f"gesture.covers.{i}"] for i in range(3)]
            self.assertEqual(bits,[[1,1,1],[0,1,0],[0,1,1]][r["choice"][-1]])
        last=result["trials"][-1]
        self.assertEqual(last["relation"],"incomparable")

    def test_viewport_is_a_fixed_resource(self):
        s = example()
        s["viewport"] = [[0,"1/2"]]
        s["charts"][1]["viewport"] = [[0,1]]
        with self.assertRaises(ValueError):
            pl_engine.solve(s)
        with self.assertRaises(ValueError):
            pl_checker.check(s,{})
        s["charts"][1] = {"map":[[2,0],[2,0]],"viewport":[[0,"1/2"],[0,"1/2"]]}
        self.assertEqual(self.audit(s)["trials"][-1]["quality"]["dimension"],2)

    def test_boolean_is_not_a_dimension(self):
        s = example()
        r = pl_engine.solve(s)
        r["trials"][0]["quality"]["dimension"] = True
        with self.assertRaises(ValueError):
            pl_checker.check(s,r)

    def test_exhaustion_and_incorrect_evidence(self):
        s = example()
        del s["charts"][1]
        r = self.audit(s)
        self.assertIsNotNone(r["obstruction"])
        wrong = copy.deepcopy(r)
        wrong["trials"][0]["failures"]["grid_adequate"] = ["0","0"]
        with self.assertRaises(ValueError):
            pl_checker.check(s, wrong)


if __name__ == "__main__":
    unittest.main()
