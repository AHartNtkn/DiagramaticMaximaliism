"""Behavioral synthesis and independent replay tests; no third-party packages."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F
import random

ROOT = Path(__file__).resolve().parents[1]


def load_module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def synthesize(system):
    source = {"schema": "q78-input-v1", "systems": [system]}
    with tempfile.TemporaryDirectory() as td:
        src, dst = Path(td) / "input.json", Path(td) / "certificate.json"
        src.write_text(json.dumps(source), encoding="utf-8")
        run = subprocess.run([sys.executable, str(ROOT / "synth.py"), str(src), str(dst)],
                             text=True, capture_output=True)
        if run.returncode:
            raise AssertionError("Synthesis failed: " + run.stderr + run.stdout)
        return json.loads(dst.read_text(encoding="utf-8"))


class SynthesisTests(unittest.TestCase):
    def test_large_exact_integer_in_a_fresh_process(self):
        large="1"+"0"*5000
        r=synthesize(dict(id="large",kind="martingale",nodes=[
            dict(id="root",parent=None,prob="1",value=large)]))["results"][0]
        self.assertEqual(r["levels"][0]["mean"],large)

    def test_independent_mosaic_has_exact_aligned_heights(self):
        d = synthesize({"id": "t", "kind": "table", "joint": [
            [["1/12"], ["1/6"]], [["1/4"], ["1/2"]]]})
        r = d["results"][0]
        self.assertTrue(r["independences"][0]["independent"])
        self.assertEqual([q["height"] for q in r["views"][0]["rectangles"]],
                         ["1/3", "2/3", "1/3", "2/3"])
        self.assertEqual(sum(__import__('fractions').Fraction(q["area"])
                             for q in r["views"][0]["rectangles"]), 1)

    def test_strict_monge_optimum_and_uncrossing(self):
        d = synthesize({"id": "t", "kind": "transport", "x": ["0", "1"],
            "y": ["0", "1"], "mu": ["1/2", "1/2"], "nu": ["1/2", "1/2"],
            "cost": [["0", "1"], ["1", "0"]],
            "candidate": [["0", "1/2"], ["1/2", "0"]]})
        r = d["results"][0]
        self.assertEqual(r["plan"], [["1/2", "0"], ["0", "1/2"]])
        self.assertEqual((r["primal"], r["dual"], r["crossings"]), ("0", "0", []))
        self.assertEqual(r["candidate"]["uncrossing"]["improvement"], "1")
        self.assertTrue(r["unique"])

    def test_nonmonge_requires_crossing(self):
        d = synthesize({"id": "t", "kind": "transport", "x": ["0", "1"],
            "y": ["0", "1"], "mu": ["1/2", "1/2"], "nu": ["1/2", "1/2"],
            "cost": [["2", "0"], ["0", "2"]]})
        r = d["results"][0]
        self.assertEqual(r["plan"], [["0", "1/2"], ["1/2", "0"]])
        self.assertEqual(r["primal"], "0")
        self.assertEqual(r["monotone_cost"], "2")
        self.assertEqual(len(r["crossings"]), 1)
        self.assertFalse(r["weak_monge"])
        self.assertTrue(r["unique"])

    def test_stationary_flux_does_not_imply_reversibility(self):
        r = synthesize({"id": "m", "kind": "markov", "transition": [
            ["0", "1", "0"], ["0", "0", "1"], ["1", "0", "0"]],
            "stationary": ["1/3"] * 3})["results"][0]
        self.assertTrue(r["stationary"])
        self.assertFalse(r["reversible"])
        self.assertEqual(r["witness"], {"i": 0, "j": 1, "current": "1/3"})

    def test_barycenter_all_finite_cuts(self):
        r = synthesize({"id": "w", "kind": "martingale", "nodes": [
            {"id": "r", "parent": None, "prob": "1", "value": "0"},
            {"id": "a", "parent": "r", "prob": "1/3", "value": "-2"},
            {"id": "b", "parent": "r", "prob": "2/3", "value": "1"}]})["results"][0]
        self.assertEqual(r["cut_count"], "2")
        self.assertEqual([c["mean"] for c in r["levels"]], ["0", "0"])
        self.assertEqual([c["mass"] for c in r["levels"]], ["1", "1"])


class IntegratedWorldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.synth = load_module("synth")
        cls.checker = load_module("checker")
        cls.make = load_module("make_demo")
        cls.source = cls.make.demo()
        cls.doc = cls.synth.synthesize(cls.source)
        cls.results = {r["id"]:r for r in cls.doc["results"]}

    def test_all_worlds_are_independently_verified(self):
        report = self.checker.validate(self.doc, self.source)
        self.assertTrue(report["ok"])

    def test_chain_and_collider_obey_opposite_independences(self):
        chain = self.results["chain"]
        collider = self.results["collider"]
        self.assertEqual([r["independent"] for r in chain["independences"][:2]], [False, True])
        self.assertEqual([r["independent"] for r in collider["independences"][:2]], [True, False])
        self.assertTrue(chain["dag"]["factorizes"])
        self.assertTrue(collider["dag"]["factorizes"])
        self.assertEqual([r["separated"] for r in chain["dag"]["d_separation"][:2]], [False,True])
        self.assertEqual([r["separated"] for r in collider["dag"]["d_separation"][:2]], [True,False])

    def test_simpson_is_strict_in_every_stratum(self):
        s = self.results["simpson"]["simpson"]
        self.assertEqual(s,dict(defined=True,marginal_odds_ratio="729/5329",
            conditional_odds_ratios=["9/4","9/4"],reversal=True,direction=1))

    def test_quadratic_cost_and_exact_dual(self):
        q = self.results["quadratic"]
        self.assertEqual(q["primal"],"17/12")
        self.assertEqual(q["dual"],"17/12")
        self.assertEqual(q["candidate"]["cost"],"53/12")
        self.assertEqual(q["plan"],[["1/4","0","0"],["1/12","1/3","1/12"],["0","0","1/4"]])
        self.assertEqual(q["candidate"]["uncrossing"]["improvement"],"1/3")

    def test_weak_convex_cost_does_not_imply_zero_crossings(self):
        q = self.results["weak-tie"]
        self.assertTrue(q["weak_monge"])
        self.assertFalse(q["strict_monge"])
        self.assertEqual(q["candidate"]["cost"],q["primal"])
        self.assertEqual(len(q["candidate"]["crossings"]),1)
        self.assertIsNone(q["unique"])

    def test_mass_conservation_and_reversibility_are_distinct(self):
        self.assertTrue(self.results["reversible"]["reversible"])
        self.assertFalse(self.results["cyclic"]["reversible"])
        self.assertTrue(self.results["cyclic"]["stationary"])

    def test_tail_first_moment_defect_is_exact(self):
        q = self.results["doubling"]
        self.assertEqual(q["tail"][-1],dict(n=8,tail_mass="1/256",tail_value="256",
            tail_moment="1",stopped_mass="255/256",stopped_value="0",
            truncated_mean="1",limit_mean="0",defect="1"))
        self.assertTrue(all(c["balanced"] for c in q["levels"]))
        self.assertEqual(self.results["fair-walk"]["cut_count"],"677")

    def test_isolated_checker_with_hostile_siblings(self):
        with tempfile.TemporaryDirectory() as td:
            td=Path(td)
            (td/"checker.py").write_bytes((ROOT/"checker.py").read_bytes())
            for name in ("fractions.py","synth.py","sitecustomize.py"):
                (td/name).write_text("raise RuntimeError('UNTRUSTED SIBLING IMPORTED')\n")
            (td/"source.json").write_text(json.dumps(self.source))
            (td/"certificate.json").write_text(json.dumps(self.doc))
            run=subprocess.run([sys.executable,"-I",str(td/"checker.py"),str(td/"certificate.json"),
                "--input",str(td/"source.json")],capture_output=True,text=True,cwd=td)
            self.assertEqual(run.returncode,0,run.stdout+run.stderr)
            self.assertTrue(json.loads(run.stdout)["ok"])

    def test_zero_mass_null_conditioning_and_zero_width_rows(self):
        source={"schema":"q78-input-v1","systems":[dict(id="null",kind="table",joint=[
            [["0","0"],["0","0"]],[["1/3","0"],["2/3","0"]]],dag=[["X","Z"],["Z","Y"]])]}
        d=self.synth.synthesize(source)
        self.checker.validate(d,source)
        view=d["results"][0]["views"][4]
        self.assertTrue(view["null"])
        self.assertIsNone(view["independent"])
        self.assertEqual(view["rectangles"],[])
        self.assertEqual(len(d["results"][0]["views"][0]["rectangles"]),2)

    def test_dag_nonfaithfulness_is_not_called_dependence(self):
        source={"schema":"q78-input-v1","systems":[dict(id="unfaithful",kind="table",
            joint=[[["1/8"]*2 for _ in range(2)] for _ in range(2)],dag=[["X","Z"],["Z","Y"]])]}
        d=self.synth.synthesize(source)
        self.checker.validate(d,source)
        r=d["results"][0]
        self.assertTrue(r["dag"]["factorizes"])
        self.assertFalse(r["dag"]["d_separation"][0]["separated"])
        self.assertTrue(r["dag"]["d_separation"][0]["independent"])

    def test_asymmetric_rational_tail_family(self):
        source={"schema":"q78-input-v1","systems":[dict(id="asymmetric",kind="martingale",
            nodes=self.make.survival_tree(F(2,3),F(5,7),5),tail=dict(survival="2/3",initial="5/7",horizon=5))]}
        d=self.synth.synthesize(source)
        self.checker.validate(d,source)
        r=d["results"][0]["tail"][-1]
        self.assertEqual((r["tail_mass"],r["tail_value"],r["tail_moment"]),("32/243","1215/224","5/7"))

    def test_negative_cost_and_zero_marginal_coordinates(self):
        source={"schema":"q78-input-v1","systems":[dict(id="zeros",kind="transport",
            x=["0","1","2"],y=["0","1"],mu=["0","1","0"],nu=["1/3","2/3"],
            cost=[["-9","4"],["-2","-5"],["3","-10"]])]}
        d=self.synth.synthesize(source)
        self.checker.validate(d,source)
        self.assertEqual(d["results"][0]["primal"],"-4")
        self.assertEqual(d["results"][0]["plan"],[["0","0"],["1/3","2/3"],["0","0"]])

    def test_two_by_two_solver_against_interval_endpoints(self):
        # Every feasible matrix is [[t,a-t],[b-t,1-a-b+t]] on a closed interval.
        rng=random.Random(7801)
        for iteration in range(64):
            a,b=F(iteration%9,8),F((iteration*5)%9,8)
            cost=[[F(rng.randrange(-9,10)) for _ in range(2)] for _ in range(2)]
            lo,hi=max(F(0),a+b-1),min(a,b)
            slope=cost[0][0]-cost[0][1]-cost[1][0]+cost[1][1]
            t=lo if slope>=0 else hi
            expected=t*cost[0][0]+(a-t)*cost[0][1]+(b-t)*cost[1][0]+(1-a-b+t)*cost[1][1]
            s=dict(id="small",kind="transport",x=["0","1"],y=["0","1"],
                mu=list(map(str,[a,1-a])),nu=list(map(str,[b,1-b])),cost=[list(map(str,row)) for row in cost])
            source={"schema":"q78-input-v1","systems":[s]}
            d=self.synth.synthesize(source)
            self.checker.validate(d,source)
            self.assertEqual(F(d["results"][0]["primal"]),expected)

    def test_three_by_three_solver_against_exhaustive_integral_flows(self):
        # Enumerate all integer flows with mass denominator 6, independently of shortest paths.
        flows=[]
        for a in range(2):
            for b in range(3):
                c=2-a-b
                if c<0: continue
                for d in range(2-a):
                    for e in range(3-b):
                        f=3-d-e
                        g,h,i=1-a-d,2-b-e,3-c-f
                        if min(f,g,h,i)>=0 and g+h+i==1:
                            flows.append([[a,b,c],[d,e,f],[g,h,i]])
        self.assertTrue(flows)
        rng=random.Random(7813)
        for _ in range(20):
            cost=[[rng.randrange(-12,13) for _ in range(3)] for _ in range(3)]
            expected=min(F(sum(p[i][j]*cost[i][j] for i in range(3) for j in range(3)),6) for p in flows)
            s=dict(id="small",kind="transport",x=["0","1","2"],y=["0","1","2"],
                mu=["1/3","1/2","1/6"],nu=["1/6","1/3","1/2"],cost=[list(map(str,row)) for row in cost])
            source={"schema":"q78-input-v1","systems":[s]}
            d=self.synth.synthesize(source)
            self.checker.validate(d,source)
            self.assertEqual(F(d["results"][0]["primal"]),expected)

    def test_invalid_sources_rejected_by_synthesizer(self):
        cases=[]
        x=copy.deepcopy(self.source); x["systems"][0]["joint"][0][0][0]="-1"; cases.append(x)
        x=copy.deepcopy(self.source); x["systems"][0]["joint"][0][0][0]=0.3; cases.append(x)
        x=copy.deepcopy(self.source); x["systems"][0]["dag"].append(["Y","X"]); cases.append(x)
        x=copy.deepcopy(self.source); x["systems"][3]["candidate"][0][0]="1"; cases.append(x)
        x=copy.deepcopy(self.source); x["systems"][6]["stationary"]=["1/3"]*3; cases.append(x)
        x=copy.deepcopy(self.source); x["systems"][8]["nodes"][1]["value"]="-2"; cases.append(x)
        x=copy.deepcopy(self.source); x["systems"][9]["tail"]["survival"]="2/3"; cases.append(x)
        for x in cases:
            with self.subTest(source=x["systems"][0]["id"]),self.assertRaises(ValueError):
                self.synth.synthesize(x)

    def test_dag_vertex_names_are_exact_tokens(self):
        for invalid in ("", "XY", "YZ", "XYZ"):
            source={"schema":"q78-input-v1","systems":[dict(id="bad-dag",kind="table",
                joint=[[["1/4"] for _ in range(2)] for _ in range(2)],dag=[[invalid,"Z"]])]}
            with self.subTest(vertex=invalid),self.assertRaises(ValueError):
                self.synth.synthesize(source)

    def test_huge_tail_metadata_rejected_before_range_allocation(self):
        source=copy.deepcopy(self.source)
        source["systems"]=source["systems"][-1:]
        source["systems"][0]["tail"]["horizon"]=2**53
        with tempfile.TemporaryDirectory() as td:
            src=Path(td)/"source.json"
            src.write_text(json.dumps(source))
            try:
                run=subprocess.run([sys.executable,str(ROOT/"synth.py"),str(src),str(Path(td)/"out.json")],
                    capture_output=True,text=True,timeout=1)
            except subprocess.TimeoutExpired:
                self.fail("Impossible tail metadata expanded before rejection")
            self.assertNotEqual(run.returncode,0)
            self.assertFalse(json.loads(run.stderr)["ok"])


if __name__ == "__main__":
    unittest.main()
