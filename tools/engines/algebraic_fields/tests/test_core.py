import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from synth import Field, certificate, synthesize
from checker import verify


Q = dict(polynomial=["0", "1"], interval=["-1", "1"])
QUAD = dict(polynomial=["-2", "0", "1"], interval=["1", "2"])


class CoreTests(unittest.TestCase):
    def test_arithmetic_and_near_root(self):
        f = Field(QUAD)
        a = f.el(["0", "1"])
        self.assertEqual(f.mul(a, a), f.el("2"))
        self.assertEqual(f.inv(a), f.el(["0", "1/2"]))
        self.assertEqual(f.sign(f.sub(a, f.el("665857/470832"))), -1)
        self.assertEqual(f.sign(f.el("0")), 0)
        with self.assertRaises(ValueError):
            f.inv(f.el("0"))

    def test_irreducibility_and_isolation(self):
        # Splitting field has Galois group V4, hence no inert prime.
        f = Field(dict(polynomial=["1", "0", "-10", "0", "1"], interval=["3", "4"]))
        self.assertEqual(f.sign(f.el(["-3", "1"])), 1)
        for p, bounds in [(["4", "0", "-5", "0", "1"], ["3/2", "3"]),
                          (["-2", "0", "1"], ["-2", "2"]),
                          (["0", "1"], ["0", "1"]),
                          (["1", "-2", "1"], ["0", "2"])]:
            with self.subTest(p=p), self.assertRaises(ValueError):
                Field(dict(polynomial=p, interval=bounds))

    def test_isolated_replay_of_pivots_and_strict_input(self):
        m = [["0", "0", "2", "0"], ["0", "0", "0", "0"],
             ["2", "0", "0", "0"], ["0", "0", "0", "-1"]]
        x = dict(id="test", kind="matrix", field=Q, input=dict(matrix=m))
        cert = certificate(x)
        self.assertIn(2, cert["ldl"]["blocks"])
        self.assertEqual(cert["ldl"]["inertia"], [1, 2, 1])
        self.assertEqual(len(cert["ldl"]["kernel"]), 1)
        doc = dict(schema="q93-v1", cases=[dict(x, certificate=cert)])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "bundle.json")
            def check(data):
                path.write_text(data)
                return subprocess.run([sys.executable, "-I", str(ROOT / "checker.py"), str(path)],
                                      cwd=tmp, capture_output=True).returncode
            self.assertEqual(check(json.dumps(doc)), 0)
            broken = copy.deepcopy(doc)
            broken["cases"][0]["certificate"]["ldl"]["kernel"][0] = ["0"] * 4
            self.assertNotEqual(check(json.dumps(broken)), 0)
            self.assertNotEqual(check('{"schema":"q93-v1","cases":[],"cases":[]}'), 0)
            self.assertNotEqual(check('{"schema":"q93-v1","cases":[1.0]}'), 0)

    def test_face_restriction(self):
        actions = [[["1","0"],["0","0"]], [["0","0"],["0","1"]]]
        case = dict(id="steps", field=Q, kind="facial",
                    input=dict(B=actions,b=["0","0"],steps=[["1","0"],["0","1"]]))
        self.assertEqual(len(certificate(case)["steps"]), 2)
        case["input"]["b"][1] = "1"
        with self.assertRaises(ValueError):
            certificate(case)

    def test_empty_face_terminal_and_lost_equality(self):
        q = [["1","0"],["0","1"]]
        z = [["0","0"],["0","0"]]
        base = dict(id="terminal",field=Q,kind="facial",
                    input=dict(B=[q,z],b=["0","1"],steps=[["1","0"]],terminal=["0","-1"]))
        def bundle(case):
            return synthesize(dict(schema="q93-input-v1",cases=[case]))
        doc = bundle(base)
        verify(doc)
        c = doc["cases"][0]["certificate"]
        self.assertEqual(c["terminal"]["matrix"],[])
        self.assertEqual(c["steps"][0]["basis"],[[],[]])
        self.assertEqual(c["terminal"]["ldl"]["inertia"],[0,0,0])
        c["terminal"]["ldl"]["blocks"] = [1]
        with self.assertRaises(ValueError):
            verify(doc)

    def test_isometry_order_and_degree(self):
        grid = [["1","0"],["0","1"]]
        cases = [
            dict(id="rotation",field=Q,kind="isometry",input=dict(
                metric=grid,map=[["0","-1"],["1","0"]],order=4)),
            dict(id="subfield",field=dict(polynomial=["-2","0","0","0","1"],interval=["1","2"]),
                 kind="degree",input=dict(element=["0","0","1"],polynomial=["-2","0","1"],
                                         quadratic_tower_obstruction=False))]
        doc = synthesize(dict(schema="q93-input-v1",cases=cases))
        verify(doc)
        self.assertEqual(doc["cases"][1]["certificate"]["powers"],[["1","0","0","0"],["0","0","1","0"]])
        malicious = copy.deepcopy(doc)
        malicious["cases"][0]["input"]["order"] = 8
        malicious["cases"][0]["certificate"]["powers"] *= 2
        with self.assertRaises(ValueError):
            verify(malicious)
        doc["cases"][1]["input"]["quadratic_tower_obstruction"] = True
        with self.assertRaises(ValueError):
            verify(doc)

    def test_exact_decimal_and_large_linear_field(self):
        n = 10**5000 + 7
        case = dict(id="wide",field=dict(polynomial=[str(-n),"1"],interval=[str(n-1),str(n+1)]),
                    kind="field",input=dict(a=str(n),b="-1"))
        source = dict(schema="q93-input-v1",cases=[case])
        doc = synthesize(source)
        self.assertEqual(doc["cases"][0]["certificate"]["product"], [str(-n)])
        verify(doc,source)

    def test_repeated_schur_swaps_over_quadratic_field(self):
        import random
        rng = random.Random(1987)
        for n in range(1,8):
            for k in range(8):
                m = [["0"]*n for _ in range(n)]
                for i in range(n):
                    for j in range(i+1):
                        if i == j and k % 2 == 0:
                            continue
                        m[i][j] = m[j][i] = [str(rng.randrange(-2,3)),str(rng.randrange(-1,2))]
                case = dict(id="symmetric",field=QUAD,kind="matrix",input=dict(matrix=m))
                with self.subTest(n=n,k=k):
                    verify(synthesize(dict(schema="q93-input-v1",cases=[case])))

    def test_schema_rejections(self):
        valid = dict(id="operation",field=QUAD,kind="field",input=dict(a=["0","1"],b="1"))
        for bad in ["1/1", [], ["1","0","0"], True, 1, [1], None]:
            case = copy.deepcopy(valid)
            case["input"]["a"] = bad
            with self.subTest(a=bad), self.assertRaises((TypeError,ValueError)):
                certificate(case)
        instance = dict(schema="q93-input-v1",cases=[valid])
        doc = synthesize(instance)
        source = copy.deepcopy(instance)
        source["cases"][0]["input"]["b"] = "2"
        with self.assertRaises(ValueError):
            verify(doc,source)
        doc["cases"][0]["certificate"]["signs"][1] = True
        with self.assertRaises(ValueError):
            verify(doc)

    def test_conjugate_orderings(self):
        cases = []
        for i, bracket in enumerate([["-2","-1"],["1","2"]]):
            cases.append(dict(id=str(i),kind="field",field=dict(polynomial=QUAD["polynomial"],
                        interval=bracket),input=dict(a=["0","1"],b=["-1","1"])))
        doc = synthesize(dict(schema="q93-input-v1",cases=cases))
        verify(doc)
        self.assertEqual([c["certificate"]["signs"] for c in doc["cases"]],[[-1,-1],[1,1]])
