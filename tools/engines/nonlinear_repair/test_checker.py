"""Exact examples for the independent certificate verifier."""
import unittest

from fractions import Fraction as F

if __package__:
    from .checker import Checker, Input, Rejected, check, exact_cell, grid_optimum, point, sturm_intervals
else:
    from checker import Checker, Input, Rejected, check, exact_cell, grid_optimum, point, sturm_intervals


def disk_case():
    q = [[1, [2, 0]], [1, [0, 2]]]
    spec = {
        "version": 1, "variables": ["x", "y"], "requests": ["retraction"],
        "legal": {"eq": [q + [[-1, [0, 0]]]], "ge": []},
        "ambient": {"eq": [], "ge": [[[-1, [2, 0]], [-1, [0, 2]], [1, [0, 0]]]]}
    }
    certs = [
        dict(id="g", rule="quadratic_band", center=["0", "0"],
             matrix=[["1", "0"], ["0", "1"]], multiplier="1", lower="0", upper="1"),
        dict(id="n", rule="topological_no_retraction", geometry="g", homology_degree=1),
        dict(id="r", rule="radial_repair", geometry="g", cut_dimension=0,
             cut_cardinality=1, mu="1", Lambda="1", reach_lower_squared="1", safe_margin="1/4")
    ]
    result = dict(version=1, status="CERTIFIED", pareto_scope="policy_catalogue",
                  certificates=certs, decisions={"retraction": dict(status="CERTIFIED",
                  certificates=["n", "r"], reason="After a singleton cut radial normalization fixes the circle.")},
                  plans=[dict(id="p", strategy="radial_plain", geometry="g", retraction="r",
                  enrichment=None, cue=None, chart=None, cost=["0","0","0","0","0","0"])],
                  frontier=["p"])
    return spec, result


class IndependentChecks(unittest.TestCase):
    def test_handmade_disk(self):
        s,r=disk_case()
        self.assertTrue(check(s,r)["ok"], check(s,r))

    def test_mixed_input(self):
        s,r=disk_case()
        s["legal"]["eq"][0][0][0]=True
        self.assertFalse(check(s,r)["ok"])

    def test_repeated_root_exhaustion(self):
        # (x+2)^2 (x-1), roots -2 and 1.
        polynomial=tuple(map(F,[-4,0,3,1]))
        intervals=[[-3,-1],[0,2]]
        self.assertEqual(sturm_intervals(polynomial,intervals),[0,1])
        for wrong in ([[-3,-1]],[[-2,0],[0,2]],[[-3,2]],[[-3,-1],[-3,2]]):
            with self.subTest(wrong=wrong), self.assertRaises(Rejected):
                sturm_intervals(polynomial,wrong)

    def test_quadratic_grid_floor_on_boundaries(self):
        chart=((F(1),),(F(1),),(F(1,2),),(4,),F(1,10),(),())
        def cell(x,v,D):
            pt=point({"base":[x],"direction":[v],"radicand":D},1)
            return exact_cell(chart,(F(0),),(F(1),),pt)[0]
        self.assertEqual(cell(0,1,1),3)
        self.assertEqual(cell(0,-1,1),0)
        self.assertEqual(cell(1,-1,1),2)
        self.assertEqual(cell(1,-1,2),1)
        self.assertEqual(cell(-1,1,2),2)
        with self.assertRaises(Rejected):
            cell(0,1,2)

    def test_grid_optimum_excludes_open_upper_edge(self):
        # The first point enters cell 3 at a=1/2. The second joins it at a=5/7.
        # Equality at 5/7 thus fails even though the supremum is rational.
        w=(F(1),F(1))
        points=((F(1),F(0)),(F(7,10),F(0)))
        chart=(w,w,(F(1,2),F(1,2)),(4,4),F(1,100),points,("a","b"))
        self.assertEqual(grid_optimum(chart,(0,0),w),((6,2),12,F(25,49),False))
        # Equal locations with different task labels have no feasible chart.
        chart=chart[:5]+((points[0],points[0]),chart[6])
        self.assertEqual(grid_optimum(chart,(0,0),w),((4,2),8,None,False))

    def test_fixed_chart_cannot_enclose_legal_level_or_task_point(self):
        s,_=disk_case()
        s["requests"]=["chart"]
        s["policy"]={"allow_chart":False}
        s["chart"]={"half_widths":["1/2",1],"weights":[1,1],"steps":["1/2",1],
                    "points":[[0,-2]],"labels":["a"]}
        verifier=Checker(Input(s))
        g=dict(id="g",rule="quadratic_level",center=[0,0],matrix=[[1,0],[0,1]],multiplier=1)
        verifier.data["g"]=verifier.verify(g)
        verifier.certs["g"]=g
        verifier.verify(dict(rule="fixed_chart_viewport_obstruction",geometry="g",axis=0,
                             source="legal_support",value_squared=1))
        verifier.verify(dict(rule="fixed_chart_viewport_obstruction",geometry="g",axis=1,
                             source="task_point",index=0,value_squared=4))

    def test_legal_level_chart_without_ambient(self):
        s,_=disk_case()
        del s["ambient"]
        s["requests"]=["chart"]
        s["chart"]={"half_widths":[1,1],"weights":[1,1],"steps":[1,1]}
        verifier=Checker(Input(s))
        g=dict(id="g",rule="quadratic_level",center=[0,0],matrix=[[1,0],[0,1]],multiplier=1)
        bound=dict(id="b",rule="chart_bound",geometry="g",support_squared=[1,1],supremum_squared=1,attained=True)
        joint=dict(id="j",rule="grid_chart_optimum",geometry="g",bound="b",feasible=True,
                   supremum_squared=1,attained=True,axis_atom_counts=[2,2],boxes_checked=4)
        for cert in (g,bound,joint):
            verifier.data[cert["id"]]=verifier.verify(cert)
            verifier.certs[cert["id"]]=cert
        verifier.verify(dict(rule="diagonal_chart",geometry="g",bound="b",grid_bound="j",
                             scales=[1,1],margin=1,optimal=True,epsilon="1/100",purpose="identity",cells=[]))

    def test_unchanged_exact_quadratic_cue_without_permission_to_edit(self):
        legal=[[1,[0,0]],[-1,[2,0]],[-1,[0,2]]]
        target=[["1/4",[0,0]],[-1,[2,0]],[-1,[0,2]]]
        candidate=[["3/4",[0,0]],[-3,[2,0]],[-3,[0,2]]]
        s={"version":1,"variables":["x","y"],"requests":["cue"],"legal":{"ge":[legal]},
           "cue":{"vocabulary":"single_threshold","candidate":candidate,"target":target,"degree_limit":2},
           "policy":{"allow_cue":False}}
        verifier=Checker(Input(s))
        geometry=dict(rule="quadratic_body",id="g",center=[0,0],matrix=[[1,0],[0,1]],multiplier=1)
        nested=dict(rule="nested_target",id="t",geometry="g",tau="1/4",multiplier=1)
        for cert in (geometry,nested):
            verifier.data[cert["id"]]=verifier.verify(cert)
            verifier.certs[cert["id"]]=cert
        verifier.verify(dict(rule="cue_repair",geometry="g",target="t",polynomial=candidate,
                             changed=False,degree=2))

    def test_curve_audit_binds_raw_equation_and_view(self):
        s,_=disk_case()
        s["requests"]=["fold"]
        s["view"]=[[1,[1,0]]]
        cert=dict(rule="quadratic_discriminant",view_coordinate=0,eliminated_coordinate=1,
                  a="1",b=[],c=["-1","0","1"],discriminant=["4","0","-4"],
                  intervals=[[-2,0],[0,2]],degenerate=False,
                  derivative_signs=[1,-1],resultant=["-4","0","4"])
        checker=Checker(Input(s))
        checker.verify(cert)
 
    def test_irrational_fold_signed_on_each_sheet_endpoint(self):
        # Discriminant 2-x² at the endpoints ±sqrt(2), in reverse interval order.
        self.assertEqual(sturm_intervals(tuple(map(F,[2,0,-1])),[[1,2],[-2,-1]]),[-1,1])
        self.assertEqual(sturm_intervals((),[]),[])
        self.assertEqual(sturm_intervals((F(3),),[]),[])


if __name__=="__main__":
    unittest.main()
