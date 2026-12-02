import unittest
import json
from pathlib import Path
from fractions import Fraction as Q

import affine_check
import affine_search


def request(features, tasks, viewport=((0,1),), **options):
    return dict(schema="q103.affine/1", points=[{"at":list(x),"task":t}
                for x,t in zip(features,tasks)], viewport=[list(v) for v in viewport],
                grid=1, **options)


class AffineSearchTests(unittest.TestCase):
    def solve(self,s):
        r = affine_search.solve(s)
        self.assertTrue(affine_check.check(s,r))
        return r

    def test_true_affine_obstruction_despite_capacity(self):
        r = self.solve(request([[0],[1],[2],[3]],["a","b","a","b"]))
        self.assertEqual(r["obstruction"]["kind"],"affine_exhaustion")

    def test_witness_two_dimensions_unbounded_coefficients(self):
        r = self.solve(request([[0,0],["1/400",0],[0,"1/400"]],
                               ["a","b","c"],((0,1),(0,1)),
                               min_grid_margin="1/2",min_task_radius="1/2"))
        self.assertEqual(r["status"],"feasible")
        self.assertEqual(r["quality"],{"grid_margin":"1/2","task_radius":"1/2"})

    def test_rounded_midpoint_lower_side_is_closed(self):
        s = request([[0],[1]],["a","b"],(("1/2","3/2"),),min_task_radius="1/2")
        self.assertEqual(self.solve(s)["status"],"feasible")
        s["min_grid_margin"]="1/10"
        self.assertEqual(self.solve(s)["status"],"infeasible")

    def test_separation_threshold_alone(self):
        r=self.solve(request([[0],[1]],["a","b"],min_task_radius="3/5"))
        self.assertEqual(r["obstruction"]["kind"],"affine_exhaustion")

    def test_entire_infinite_frontier(self):
        s = request([[0],[1]],["a","b"],(("-1/4","5/4"),), objectives="frontier")
        obj = self.solve(s)["objectives"]
        def member(regions,*coords):
            for region in regions:
                satisfied = True
                for atom in region:
                    op,raw = next(iter(atom.items()))
                    *row,offset = map(Q,raw)
                    value = sum(a*b for a,b in zip(row,coords))+offset
                    satisfied &= value<0 if op=="lt" else value<=0
                if satisfied:
                    return True
            return False
        for m in [Q(1,4),Q(2,7),Q(3,8),Q(13,29),Q(1,2)]:
            self.assertTrue(member(obj["feasible"],m,1-m))
            self.assertFalse(member(obj["dominated"],m,1-m))
            self.assertTrue(member(obj["dominated"],m,1-m-Q(1,100)))
            self.assertFalse(member(obj["feasible"],m,1-m+Q(1,100)))
        self.assertEqual(obj["suprema"]["task_radius"],{"value":"3/4","attained":True})

    def test_simultaneous_optimum_and_constant_task(self):
        s = request([[0],[1]],["a","b"],objectives="frontier")
        o = self.solve(s)["objectives"]
        self.assertEqual(o["suprema"]["grid_margin"],{"value":"1/2","attained":True})
        self.assertEqual(o["suprema"]["task_radius"],{"value":"1/2","attained":True})
        s["points"][1]["task"]="a"
        o=self.solve(s)["objectives"]
        self.assertEqual(o["variables"],["grid_margin"])
        self.assertEqual(o["suprema"]["task_radius"],{"value":"inf","attained":True})

    def test_unattained_supremum(self):
        s=json.loads((Path(__file__).parent/"probes"/"affine_open_endpoint.json").read_text())
        obj=self.solve(s)["objectives"]
        self.assertEqual(obj["suprema"]["task_radius"],{"value":"1/20","attained":False})
        self.assertEqual(obj["suprema"]["grid_margin"],{"value":"1/22","attained":True})
        del s["objectives"]
        s["min_task_radius"]="1/20"
        self.assertEqual(self.solve(s)["status"],"infeasible")

    def test_empty_objective_set(self):
        s=request([[0],[1],[2]],["a","b","c"],objectives="frontier")
        out=self.solve(s)["objectives"]
        self.assertEqual(out["feasible"],[])
        self.assertEqual(out["dominated"],[])
        self.assertEqual(out["suprema"],{"grid_margin":None,"task_radius":None})

    def test_obstructions(self):
        self.assertEqual(self.solve(request([[0],[0]],["a","b"]))
                         ["obstruction"]["kind"],"feature_fiber")
        self.assertEqual(self.solve(request([[0],[1],[2]],["a","b","c"]))
                         ["obstruction"]["kind"],"packing")
        self.assertEqual(self.solve(request([[0]],["a"],min_grid_margin="3/5"))
                         ["obstruction"]["kind"],"packing")


if __name__ == "__main__":
    unittest.main()
