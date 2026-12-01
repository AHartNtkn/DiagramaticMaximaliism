"""Independent small exact controls and adversarial cases for the isolated checker."""
import ast
import copy
import os
import shutil
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as Q

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("detached_checker", HERE / "checker.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def blank():
    return dict(version=1, relations=[], operations=[], actions=[], algebras=[],
                pairings=[], linear_maps=[], maps=[])


def c2():
    return dict(id="g", elements=["e", "t"], table=[[0, 1], [1, 0]])


class WitnessTests(unittest.TestCase):
    def test_group_and_field(self):
        raw = blank()
        raw["operations"] = [c2()]
        raw["algebras"] = [dict(id="a", operation="g", basis=["u", "v"],
            unit=["1", "0"], product=[[["1","0"], ["0","1"]],
            [["0","1"], ["2","0"]]], matrices=[[["1","0"],["0","1"]],
            [["1","0"],["0","-1"]]], primitive=["0","1"],
            roots=[["0","1"],["0","-1"]], root_polynomial=[["-2","0"],["0","0"],["1","0"]])]
        result = checker.derive(raw)
        self.assertEqual(result["groups"][0]["normal"], [1,3])
        field = result["algebras"][0]
        self.assertEqual(field["primitive_polynomial"], ["-2","0","1"])
        self.assertEqual([s["degree"] for s in field["fixed_spaces"]], [2,1])
        raw["algebras"][0]["product"][1][1][0] = "1"
        with self.assertRaises(ValueError):
            checker.derive(raw)

    def test_fca_and_non_t0(self):
        raw = blank()
        raw["relations"] = [dict(id="r",left=["a","b"],right=["e","u"],matrix=[[0,1],[0,1]])]
        raw["maps"] = [dict(id="m",source="r",target="r",table=[0,0])]
        result = checker.derive(raw)
        self.assertEqual(result["relations"][0]["concepts"], [[0,3],[3,2]])
        self.assertEqual(result["topologies"][0]["quotient"], [3])
        m = result["maps"][0]
        self.assertTrue(m["continuous"])
        self.assertEqual(m["quotient_opens"], [0,1,2,3])
        self.assertFalse(m["quotient_map"])

    def test_strict_types_and_forgery(self):
        raw = blank()
        raw["operations"] = [c2()]
        cert = dict(version=1,input_sha256=checker.digest(raw),results=checker.derive(raw))
        checker.check(raw,cert)
        bad = copy.deepcopy(cert)
        bad["results"]["groups"][0]["identity"] = False
        with self.assertRaises(ValueError):
            checker.check(raw,bad)
        raw["operations"][0]["table"][0][0] = False
        with self.assertRaises(ValueError):
            checker.derive(raw)

    def test_kronecker(self):
        for p, expected in [([1,0,1],True), ([1,0,2,0,1],False),
                             ([Q(-1,4),0,1],False), ([Q(1,4),0,1],True),
                             ([-1,0,0,0,0,0,1],False)]:
            self.assertEqual(checker.irreducible(list(map(Q,p))), expected)

    def test_cyclotomic_character_projectors_and_complex_adjoint(self):
        raw = blank()
        raw["operations"] = [dict(id="g", elements=["e","u","v"],
                                  table=[[(i+j)%3 for j in range(3)] for i in range(3)])]
        one,z,z2 = ["1","0"],["0","1"],["-1","-1"]
        zero = ["0","0"]
        roots = [one,z,z2]
        rows = [[roots[(i*j)%3] for j in range(3)] for i in range(3)]
        p = dict(id="p",operation="g",rows=["a","b","c"],cols=["d","e","f"],
                 cyclotomic=3,values=rows,weights=["1/3"]*3,class_map=[0,1,2],
                 representations=[[[[v]] for v in row] for row in rows],
                 samples=[dict(id="s",values=[z,z,z],action=None)])
        raw["pairings"] = [p]
        raw["linear_maps"] = [dict(id="m",source="p",target="p",
                              matrix=[[z if i==j else zero for j in range(3)] for i in range(3)],
                              embedding=[])]
        r = checker.derive(raw)
        a = r["pairings"][0]
        self.assertTrue(a["characters"])
        self.assertEqual(a["central_idempotents"][1],
                         [["1/3","0"],["-1/3","-1/3"],["0","1/3"]])
        self.assertEqual(a["samples"][0]["coefficients"], [z,zero,zero])
        m = r["linear_maps"][0]
        self.assertEqual(m["coefficients"][1][1], z)
        self.assertEqual(m["adjoint"][1][1], z2)
        self.assertTrue(m["reciprocity"])
        # A row-sign change preserves both Grams and destroys trace status.
        p["values"] = copy.deepcopy(rows)
        p["values"][0] = [["-1","0"]]*3
        a = checker.derive(raw)["pairings"][0]
        self.assertTrue(a["complete"])
        self.assertFalse(a["characters"])
        self.assertEqual(a["central_idempotents"], [])
        # A nonreal off-diagonal Gram entry fixes the conjugation convention.
        p["values"][0] = [z,zero,zero]
        a = checker.derive(raw)["pairings"][0]
        self.assertEqual(a["row_gram"][0][1],["0","1/3"])
        self.assertEqual(a["row_gram"][1][0],["-1/3","-1/3"])
        self.assertFalse(a["complete"])

    def test_invalid_raw_and_conditional_deductions(self):
        raw = blank()
        raw["operations"] = [dict(id="g",elements=["a","b"],table=[[0,0],[0,0]])]
        raw["actions"] = [dict(id="a",operation="g",points=["x"],table=[[0],[0]])]
        raw["relations"] = [dict(id="r",left=["x"],right=["a","b"],matrix=[[1,1]])]
        raw["maps"] = [dict(id="m",source="r",target="r",table=[0])]
        r = checker.derive(raw)
        for name in ("groups","actions","topologies","maps"):
            self.assertFalse(r[name][0]["valid"])
        self.assertEqual(r["relations"][0]["concepts"], [[1,3]])
        for path,v in [(("maps",0,"table"),[1]),(("actions",0,"operation"),"missing"),
                       (("relations",0,"matrix"),[[True,1]]),(("operations",0,"elements"),["a","a"]),
                       (("actions",0,"table"),[[]])]:
            mutated=copy.deepcopy(raw)
            dest=mutated
            for k in path[:-1]:
                dest=dest[k]
            dest[path[-1]]=v
            with self.subTest(path=path), self.assertRaises(ValueError):
                checker.derive(mutated)

    def test_layout_memberships_and_dominance(self):
        for kind,a,b,out in [("equal",["1/2","1/3"],["1/2","1/3"],True),
                             ("equal",["1/2"],["-1/2"],False),
                             ("subset",["0","1"],["1","0"],False),
                             ("subset",[],[],True)]:
            s=checker.spatial(dict(id="t",kind=kind,a=a,b=b))
            self.assertIs(s["truth"],out)
            if not a:
                self.assertEqual(s["frontier"],["paired","spatial","summary"])
            else:
                self.assertEqual(s["layouts"][2]["parallel"],1)
        s=checker.spatial(dict(id="t",kind="equal",a=["1/2"],b=["-1/2"]))
        self.assertEqual(s["layouts"][2]["points"], [["-2","0"],["1","0"]])
        self.assertEqual(s["layouts"][2]["area"],"4")

    def test_all_control_sections_reject_forged_or_missing_entries(self):
        raw=checker.read(HERE/"fixtures"/"controls.json")
        expected=checker.derive(raw)
        cert=dict(version=1,input_sha256=checker.digest(raw),results=expected)
        for name,value in list(expected.items()):
            self.assertTrue(value,name)
            with self.subTest(section=name), self.assertRaises(ValueError):
                checker.check(raw,dict(cert,results={**expected,name:value[:-1]}))

    def test_detached_replay_with_hostile_sibling_and_environment(self):
        # The standalone distribution has one executable file. Discover every
        # static import and restrict it to the exact standard-library set.
        imports=set()
        tree=ast.parse((HERE/"checker.py").read_text())
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node,ast.ImportFrom):
                self.assertEqual(node.level,0)
                imports.add(node.module)
        self.assertLessEqual(imports,{"hashlib","itertools","json","math","re","sys","fractions","functools"})
        with tempfile.TemporaryDirectory() as d:
            tmp=pathlib.Path(d)
            shutil.copyfile(HERE/"checker.py",tmp/"checker.py")
            # A certificate from the separately implemented producer.
            raw=HERE/"fixtures"/"controls.json"
            cert=HERE/"controls.cert.json"
            self.assertTrue(cert.is_file())
            trap="raise RuntimeError('hostile module loaded')"
            for name in ("engine","gallery","fixtures","sitecustomize","fractions"):
                (tmp/(name+".py")).write_text(trap)
            env=dict(os.environ,PYTHONPATH=str(tmp))
            run=subprocess.run([sys.executable,"-I","-O","checker.py",str(raw),str(cert)],
                               cwd=tmp,env=env,text=True,capture_output=True)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertTrue(json.loads(run.stdout)["valid"])

    def test_cli_isolated_optimized(self):
        raw = blank()
        cert = dict(version=1,input_sha256=checker.digest(raw),results=checker.derive(raw))
        with tempfile.TemporaryDirectory() as d:
            a,b = (pathlib.Path(d)/s for s in ("a","b"))
            a.write_text(json.dumps(raw))
            b.write_text(json.dumps(cert))
            cmd = [sys.executable,"-I","-O",str(HERE/"checker.py"),str(a),str(b)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            b.write_text('{"version":1,"version":1}')
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)


if __name__ == "__main__":
    unittest.main()
