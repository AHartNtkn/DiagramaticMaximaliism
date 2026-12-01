"""Behavioral regression tests for the exact producer, independent of its code."""
import importlib.util
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction

ROOT = Path(__file__).resolve().parent

def base():
    return dict(schema="q87.enforcement/1", id="test", rewrites=[], regions=[], discrete=[], ledgers=[], pareto=[])

def triangle():
    return {"bounds": [[0, 2], [0, 2]], "inequalities": [{"a": [1, 1], "b": 2, "law": "sum"}]}

class CompilerTests(unittest.TestCase):
    def compile(self, source):
        with tempfile.TemporaryDirectory() as d:
            inp, out = Path(d)/"in.json", Path(d)/"out.json"
            inp.write_text(json.dumps(source))
            run = subprocess.run([sys.executable, str(ROOT/"compiler.py"), str(inp), "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            return json.loads(out.read_text())

    def test_unique_euclidean_triangle_projection(self):
        s = base()
        s["regions"] = [{"id": "triangle", "pieces": [triangle()], "queries": [{"id": "outside", "x": [2, 2], "metric": "l2sq"}]}]
        q = self.compile(s)["regions"][0]["queries"][0]
        self.assertEqual(q["points"], [["1", "1"]])
        self.assertEqual(q["value"], "2")
        self.assertTrue(q["unique"])

    def test_minimum_one_rule_capped_monoid(self):
        s = base()
        s["rewrites"] = [{"id": "cap", "alphabet": ["a"], "mode": "synthesize", "basis": [{"lhs": "aaa", "rhs": "aa"}], "monoid": {"table": [[min(2,i+j) for j in range(3)] for i in range(3)], "identity": 0, "generators": {"a": 1}}}]
        r = self.compile(s)["rewrites"][0]
        self.assertEqual(r["selected"], [0])
        self.assertEqual(len(r["candidates"]), 2)
        self.assertEqual(r["candidates"][-1]["normal_forms"], ["", "a", "aa"])

    def test_convex_l1_and_linf_ambiguity(self):
        s = base()
        s["regions"] = [{"id": "triangle", "pieces": [triangle()], "queries": [{"id": "taxicab", "x": [2,2], "metric": "l1"}, {"id": "sup", "x": [1,-2], "metric": "linf"}]}]
        qs = self.compile(s)["regions"][0]["queries"]
        self.assertEqual(qs[0]["points"], [["0","2"],["2","0"]])
        self.assertEqual(qs[1]["points"], [["0","0"],["2","0"]])
        self.assertTrue(all(not q["unique"] for q in qs))

    def test_graph_tie_and_unreachable(self):
        s = base()
        s["discrete"] = [{"id":"g","states":[{"id":x,"coordinates":[i]} for i,x in enumerate("abcd")],"edges":[["a","b"],["b","c"]],"legal":["a","c"],"queries":["a","b","d"],"metric":"graph"}]
        q = self.compile(s)["discrete"][0]["queries"]
        self.assertEqual(q[1]["nearest"],["a","c"])
        self.assertEqual(q[2]["distance"],None)
        self.assertEqual(q[2]["nearest"],[])

    def reject(self, source):
        with tempfile.TemporaryDirectory() as d:
            inp, out = Path(d)/"in.json", Path(d)/"out.json"
            inp.write_text(source if type(source) is str else json.dumps(source))
            run=subprocess.run([sys.executable,str(ROOT/"compiler.py"),str(inp),"--out",str(out)],capture_output=True,text=True)
            self.assertNotEqual(run.returncode,0,"invalid input accepted")

    def test_duplicate_json_keys_are_rejected(self):
        s=json.dumps(base())
        self.reject(s.replace('"id": "test"','"id": "wrong", "id": "test"'))

    def test_html_template_tokens_in_user_labels_are_literal_data(self):
        source=base()
        source["id"]="__CERT_JSON__ __WORKBENCH_JS__ __SOURCE_JSON__ </script>"
        spec=importlib.util.spec_from_file_location("q87_producer_test",ROOT/"compiler.py")
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        report=module.compile_document(source)
        html=module.render_workbench(source,report)
        payloads=re.findall(r'<script[^>]*type="application/json"[^>]*>(.*?)</script>',html,re.S)
        self.assertEqual(len(payloads),2)
        self.assertEqual(json.loads(payloads[0]),source)
        self.assertEqual(json.loads(payloads[1]),report)

    def test_large_integer_source_agrees_with_node_engine(self):
        source=base()
        n=9007199254740993
        source["regions"]=[{"id":"large","pieces":[{"bounds":[[n,n]],"inequalities":[]}],"queries":[{"id":"q","x":[n-1],"metric":"l2sq"}]}]
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            inp,out,html=root/"in.json",root/"cert.json",root/"workbench.html"
            inp.write_text(json.dumps(source))
            compiled=subprocess.run([sys.executable,str(ROOT/"compiler.py"),str(inp),"--out",str(out),"--html",str(html)],capture_output=True,text=True)
            self.assertEqual(compiled.returncode,0,compiled.stderr)
            checked=subprocess.run([sys.executable,"-I",str(ROOT/"checker.py"),str(inp),str(out)],capture_output=True,text=True)
            self.assertEqual(checked.returncode,0,checked.stderr)
            node=subprocess.run(["node",str(ROOT/"test_workbench.js"),str(inp),str(out),str(html)],capture_output=True,text=True)
            self.assertEqual(node.returncode,0,node.stderr)

    def test_exact_rationals_beyond_default_decimal_digit_limit(self):
        source=base()
        n="1"+"0"*5000
        source["regions"]=[{"id":"large-string","pieces":[{"bounds":[[n,n]],"inequalities":[]}],"queries":[{"id":"q","x":[n],"metric":"l2sq"}]}]
        certificate=self.compile(source)
        q=certificate["regions"][0]["queries"][0]
        self.assertEqual(q["value"],"0")
        self.assertEqual(q["selected"],[n])
        with tempfile.TemporaryDirectory() as directory:
            inp,out=Path(directory)/"in.json",Path(directory)/"cert.json"
            inp.write_text(json.dumps(source))
            out.write_text(json.dumps(certificate))
            checked=subprocess.run([sys.executable,"-I",str(ROOT/"checker.py"),str(inp),str(out)],capture_output=True,text=True)
            self.assertEqual(checked.returncode,0,checked.stderr)

    def test_pareto_coverage_and_geometry_bindings(self):
        source=json.loads((ROOT/"worlds/world3.json").read_text())
        p=self.compile(source)["pareto"][0]
        self.assertEqual(p["frontier"],["A","E","L"])
        self.assertEqual(p["dominance"],[])
        source["pareto"][0]["designs"][0]["cost"][3]="3/4"
        self.reject(source)

    def test_known_worlds_all_four_tiers(self):
        source=json.loads((ROOT/"worlds/world1.json").read_text())
        report=self.compile(source)
        self.assertEqual([x["tier"] for x in report["ledgers"][0]["laws"]],["A","L","E","U"])
        self.assertEqual(report["rewrites"][0]["selected"],[0,1,2])
        self.assertIsNone(report["rewrites"][1]["selected"])
        self.assertIsNone(report["rewrites"][2]["selected"])
        self.assertIsNone(report["rewrites"][3]["selected"])
        q={q["id"]:q for q in report["discrete"][0]["queries"]}
        self.assertEqual(q["20"]["nearest"],["10"])
        self.assertGreater(len(q["00"]["nearest"]),1)

    def test_nonconvex_tie_and_side_jump(self):
        s=base()
        s["regions"]=[{"id":"split","pieces":[{"bounds":[[-3,-1],[-1,1]],"inequalities":[]},{"bounds":[[1,3],[-1,1]],"inequalities":[]}],"queries":[{"id":"tie","x":[0,0],"metric":"l2sq"},{"id":"left","x":["-1/1000",0],"metric":"l2sq"},{"id":"right","x":["1/1000",0],"metric":"l2sq"}]}]
        q=self.compile(s)["regions"][0]["queries"]
        self.assertEqual(q[0]["points"],[["-1","0"],["1","0"]])
        self.assertEqual(q[1]["selected"],["-1","0"])
        self.assertEqual(q[2]["selected"],["1","0"])

    def test_overlapping_pieces_do_not_create_false_tie(self):
        s=base()
        p={"bounds":[[0,2],[0,2]],"inequalities":[]}
        s["regions"]=[{"id":"duplicate","pieces":[p,p],"queries":[{"id":"p","x":[1,3],"metric":"l2sq"}]}]
        self.assertTrue(self.compile(s)["regions"][0]["queries"][0]["unique"])

    def test_lower_dimensional_and_singleton_all_metrics(self):
        s=base()
        s["regions"]=[{"id":"point","pieces":[{"bounds":[[1,1],[2,2],[3,3]],"inequalities":[]}],"queries":[{"id":m,"x":[0,0,0],"metric":m} for m in ("l2sq","l1","linf")]}]
        q=self.compile(s)["regions"][0]["queries"]
        self.assertEqual([x["value"] for x in q],["14","6","3"])
        self.assertTrue(all(x["unique"] and x["selected"]==["1","2","3"] for x in q))

    def test_convex_projection_idempotent_and_nonexpansive(self):
        s=base()
        points=[[-1,0],[0,0],[2,2],[3,-1],["1/3","5/3"],["5/2","1/2"]]
        s["regions"]=[{"id":"t","pieces":[triangle()],"queries":[{"id":str(i),"x":x,"metric":"l2sq"} for i,x in enumerate(points)]}]
        qs=self.compile(s)["regions"][0]["queries"]
        sq=lambda x,y:sum((Fraction(a)-Fraction(b))**2 for a,b in zip(x,y))
        for i in range(len(points)):
            for j in range(len(points)):
                self.assertLessEqual(sq(qs[i]["selected"],qs[j]["selected"]),sq(points[i],points[j]))
        s["regions"][0]["queries"]=[{"id":str(i),"x":q["selected"],"metric":"l2sq"} for i,q in enumerate(qs)]
        self.assertTrue(all(q["value"]=="0" for q in self.compile(s)["regions"][0]["queries"]))

    def test_empty_legal_discrete_set_is_unavailable(self):
        s=base()
        s["discrete"]=[{"id":"none","states":[{"id":"x","coordinates":[0]}],"edges":[],"legal":[],"queries":["x"],"metric":"hamming"}]
        q=self.compile(s)["discrete"][0]["queries"][0]
        self.assertIsNone(q["distance"])
        self.assertFalse(q["unique"])

    def test_empty_polytope_is_rejected(self):
        s=base()
        s["regions"]=[{"id":"empty","pieces":[{"bounds":[[0,1]],"inequalities":[{"a":[1],"b":-1,"law":"impossible"}]}],"queries":[{"id":"q","x":[0],"metric":"l2sq"}]}]
        self.reject(s)

    def test_soundness_is_separate_from_confluence(self):
        s=base()
        s["rewrites"]=[{"id":"wrong","alphabet":["a"],"mode":"synthesize","basis":[{"lhs":"aa","rhs":"a"}],"monoid":{"table":[[0,1],[1,0]],"identity":0,"generators":{"a":1}}}]
        r=self.compile(s)["rewrites"][0]
        self.assertIsNone(r["selected"])
        self.assertTrue(r["candidates"][-1]["confluent"])
        self.assertFalse(r["candidates"][-1]["sound"])

    def test_shortlex_uses_declared_alphabet_order(self):
        s=base()
        s["rewrites"]=[{"id":"reversed","alphabet":["b","a"],"mode":"verify","basis":[{"lhs":"ab","rhs":"ba"}]}]
        self.assertEqual(self.compile(s)["rewrites"][0]["selected"],[0])

    def test_inclusion_and_self_overlaps_are_enumerated(self):
        s=base()
        s["rewrites"]=[{"id":"overlap","alphabet":["a","b","c"],"mode":"verify","basis":[{"lhs":"abc","rhs":"a"},{"lhs":"b","rhs":""},{"lhs":"aa","rhs":"a"}]}]
        p=self.compile(s)["rewrites"][0]["candidates"][0]["critical_pairs"]
        self.assertTrue(any(x["i"]==0 and x["j"]==1 and x["offset"]==1 for x in p))
        self.assertTrue(any(x["i"]==2 and x["j"]==2 and x["offset"]==1 for x in p))

    def test_pareto_strict_law_inclusion_and_equal_rows(self):
        s=base()
        s["pareto"]=[{"id":"p","designs":[{"id":"a","coverage":["x","y"],"cost":[1,0,0,1]},{"id":"b","coverage":["x"],"cost":[1,0,0,1]},{"id":"c","coverage":["x","y"],"cost":[1,0,0,1]}]}]
        p=self.compile(s)["pareto"][0]
        self.assertEqual(p["frontier"],["a","c"])
        self.assertEqual(p["dominance"],[{"better":"a","worse":"b"},{"better":"c","worse":"b"}])

    def test_boolean_rational_is_rejected(self):
        s=base()
        s["regions"]=[{"id":"t","pieces":[triangle()],"queries":[{"id":"q","x":[True,0],"metric":"l2sq"}]}]
        self.reject(s)

    def test_float_rational_is_rejected(self):
        s=base()
        s["regions"]=[{"id":"t","pieces":[triangle()],"queries":[{"id":"q","x":[0.5,0],"metric":"l2sq"}]}]
        self.reject(s)

    def test_unknown_field_is_rejected(self):
        s=base()
        s["claim"]="trust me"
        self.reject(s)

    def test_capped_algebra_three_protocols_agree(self):
        anchors=[(0,0),(1,0),(1,1)]
        for i in range(3):
            for j in range(3):
                u,v=anchors[i],anchors[j]
                native=(max(u[0],v[0]),max(u[1],v[1],min(u[0],v[0])))
                self.assertEqual(native,anchors[min(2,i+j)])
                word="a"*(i+j)
                while "aaa" in word:
                    word=word.replace("aaa","aa",1)
                self.assertEqual(len(word),min(2,i+j))
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    self.assertEqual(min(2,min(2,i+j)+k),min(2,i+min(2,j+k)))

if __name__ == "__main__":
    unittest.main()
