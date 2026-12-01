"""Verifier unit tests and independent hand-computed negative controls."""
import copy
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction as F
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("standalone_checker", ROOT / "checker.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

Z, O = ["0","0"], ["1","0"]
E1, E2 = ["1","0"], ["0","1"]
P0, P1, T = ["0"], ["1"], ["0","1"]


def shear():
    # A maps (x,y) to (2y,0). At z=0, x=e1 and no perturbation is necessary.
    a = [["0","2"],["0","0"]]
    input_data = {"id":"shear", "label":"shear", "world":1, "A":a, "epsilon":"0",
                  "v0":E2, "steps":2, "probes":[Z],
                  "grid":{"xmin":"-1","xmax":"1","ymin":"-1","ymax":"1","nx":1,"ny":1}}
    normals = [["1","0"],["3/5","4/5"],["0","1"],["-3/5","4/5"],["-1","0"],
               ["-3/5","-4/5"],["0","-1"],["3/5","-4/5"]]
    gp = ["0","-4","1"]
    return {"input":input_data,"charpoly":["0","0","1"],"minpoly":["0","0","1"],
            "invariant_factors":[P1,["0","0","1"]],"rank":1,"kernel":[E1],
            "normal_defect2":"32","diagonalizable":False,"stable":True,"contractive":False,
            "orientation":0,"gram":{"right":[["0","0"],["0","4"]],"left":[["4","0"],["0","0"]],
            "trace":"4","det":"0","charpoly":gp,"axes":{"polynomial":gp,"denominator":["-4","2"],
            "intervals":[["-1","1"],["3","5"]],"numerator":[[["-4","1"],P0],[P0,T]]}},
            "flags":[{"lambda":"0","algebraic":2,"geometric":1,"bases":[[E1],[E1,E2]]}],
            "numerical_range":{"ellipse":{"center":"0","discriminant":"0","major2":"4","minor2":"4","axis":"real"},
            "supports":[{"normal":s,"charpoly":["-1","0","1"],"interval":["0","2"]} for s in normals]},
            "orbit":{"vectors":[E2,["2","0"],["0","0"]],"norm2":["1","4","0"],"peak_index":1,"amplifies":True},
            "perturbations":[{"z":Z,"epsilon":"0","x":[O,Z],"E":[[Z,Z],[Z,Z]],"norm2":"0"}],
            "grid":dict(input_data["grid"],radius="2",cells=[{"status":"boundary"}])}


def passage():
    # Delta = 4u. Both segments cross zero halfway between their vertices.
    return {"input":{"id":"cross","world":3,"label":"cross","matrix":[[[],[[0,0,"1","0"]]],
                [[[1,0,"1","0"]],[]]],"vertices":[["-1","0"],["1","0"],["-1","0"]]},
            "discriminant":[[1,0,"4","0"]],"segments":[{"real":["-4","8"],"imag":P0,
            "zero_intervals":[["0","1"]],"crossings":[]},{"real":["4","-8"],"imag":P0,
            "zero_intervals":[["0","1"]],"crossings":[]}],"valid":False,"rotation":None,
            "winding":None,"swap":None,"vertex_zeros":[],"samples":[]}


class Arithmetic(unittest.TestCase):
    def test_nonleading_psd_minor(self):
        # Both leading principal determinants are zero. The other diagonal is negative.
        self.assertFalse(v.semidefinite([[0,0],[0,-1]]))

    def test_unit_circle_and_repeated_schur(self):
        for p, expected in [([1,0,1],False),([0,-1,1],False),([0,0,0,1],True),
                            ([F(1,4),0,1],True),([0,2,1],False)]:
            self.assertEqual(v.schur(p),expected)

    def test_mixed_cubic_rational_roots(self):
        for a,b in [(7,53),(-21,131),(0,1),
                    ((1 << 137)+17,(1 << 113)-1),(-((1 << 151)+3),1)]:
            r = F(a,b)
            self.assertEqual(v.rational_roots(v.mul([-r,1],[-2,0,1])),{r})

    def test_invariant_factors_repeated(self):
        self.assertEqual(v.smith([[F(2),0,0],[0,F(2),0],[0,0,F(2)]]),[[-2,1]]*3)

    def test_odd_and_even_crossings(self):
        self.assertEqual(v.at_root_sign([F(-1,3),1],[-2,0,1],F(0),F(2)),1)
        p = [F(1,4),-1,1]
        self.assertEqual(v.count(v.sturm(p),0,1),1)
        self.assertEqual(v.sign(v.ev(p,0)),v.sign(v.ev(p,1)))


class Forgeries(unittest.TestCase):
    def test_hand_computed_records(self):
        v.verify_record(shear())
        v.verify_family(passage())

    def test_cleanroom_cli(self):
        cert = {"schema":"q80.certificate.v1","records":[shear()],"families":[passage()]}
        inputs = {"schema":"q80.input.v1","matrices":[cert["records"][0]["input"]],
                  "families":[cert["families"][0]["input"]]}
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp)
            shutil.copyfile(ROOT/"checker.py",dest/"checker.py")
            for name, doc in (("cert.json",cert),("input.json",inputs)):
                (dest/name).write_text(json.dumps(doc), encoding="utf-8")
            command = [sys.executable,"-I","checker.py","cert.json","--input","input.json"]
            result = subprocess.run(command,cwd=dest,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(json.loads(result.stdout)["families"],1)
            cert["records"][0]["contractive"] = True
            (dest/"cert.json").write_text(json.dumps(cert),encoding="utf-8")
            result = subprocess.run(command,cwd=dest,capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertIn("contractivity",result.stderr)

    def test_actual_winding_and_parity_forgery(self):
        # Delta=4(u+iv), positive circuit along the four sides of a square.
        points = [["1","1"],["-1","1"],["-1","-1"],["1","-1"],["1","1"]]
        entries = [[1,0,"1","0"],[0,1,"0","1"]]
        f = {"input":{"id":"square","world":3,"label":"square","vertices":points,
                     "matrix":[[[],[[0,0,"1","0"]]],[entries,[]]]},
             "discriminant":[[1,0,"4","0"],[0,1,"0","4"]],"samples":[],
             "valid":True,"swap":True,"winding":1,"rotation":0,"vertex_zeros":[],
             "segments":[]}
        for real,imag,direction,xsign in [
                (["4","-8"],["4"],0,0),(["-4"],["4","-8"],-1,-1),
                (["-4","8"],["-4"],0,0),(["4"],["-4","8"],1,1)]:
            crossings = [{"interval":["0","1"],"direction":direction,"real_sign":xsign}] if direction else []
            f["segments"].append({"real":real,"imag":imag,"zero_intervals":[],"crossings":crossings})
        v.verify_family(f)
        for path, value in [(("winding",),-1),(("swap",),False),
                            (("segments",3,"crossings",0,"direction"),-1),
                            (("segments",1,"crossings",0,"real_sign"),1),
                            (("segments",3,"crossings"),[])]:
            bad = copy.deepcopy(f)
            cursor = bad
            for key in path[:-1]:
                cursor = cursor[key]
            cursor[path[-1]] = value
            with self.assertRaises(ValueError):
                v.verify_family(bad)

    def test_matrix_mutations(self):
        mutations = [
            (("charpoly",0),"1"), (("minpoly",1),"1"), (("invariant_factors",0),T),
            (("gram","det"),"1"), (("gram","axes","numerator",0,0),P0),
            (("gram","axes","intervals",1),["1","3"]), (("diagonalizable",),True),
            (("flags",0,"bases",0),[E2]), (("flags",0,"algebraic"),1),
            (("stable",),False), (("contractive",),True), (("orbit","amplifies"),False),
            (("orbit","peak_index"),0), (("numerical_range","ellipse","minor2"),"1"),
            (("numerical_range","supports",0,"interval"),["-2","0"]),
            (("grid","cells"),[]), (("grid","cells",0,"status"),"inside"),
            (("perturbations",0,"norm2"),"1"), (("perturbations",0,"E",0,0),O),
            (("perturbations",),[]), (("rank",),True),
        ]
        for path,value in mutations:
            with self.subTest(path=path):
                rec = copy.deepcopy(shear())
                cursor = rec
                for key in path[:-1]:
                    cursor = cursor[key]
                cursor[path[-1]] = value
                with self.assertRaises(ValueError):
                    v.verify_record(rec)

    def test_norm_exceeds_tolerance_even_with_zero_determinant(self):
        # E = [[0,-2],[0,0]] makes A+E=0 but ||E||=2>1.
        w = {"z":Z,"epsilon":"1","x":[Z,O],"E":[[Z,["-2","0"]],[Z,Z]],"norm2":"4"}
        with self.assertRaisesRegex(ValueError,"perturbation exceeds bound"):
            v.verify_witness([[0,2],[0,0]],w,v.C(),F(1))

    def test_interior_degeneracy(self):
        f = passage()
        f["segments"][0]["zero_intervals"] = []
        with self.assertRaisesRegex(ValueError,"root intervals"):
            v.verify_family(f)

    def test_equal_term_sums_and_canonical_rationals(self):
        f = passage()
        f["discriminant"] = [[1,0,"3","0"],[1,0,"1","0"]]
        v.verify_family(f)
        f["discriminant"][0][2] = "6/2"
        with self.assertRaisesRegex(ValueError, "noncanonical"):
            v.verify_family(f)

    def test_reject_string_instead_of_array(self):
        f = passage()
        f["segments"][0]["imag"] = "0"
        with self.assertRaisesRegex(ValueError, "JSON array"):
            v.verify_family(f)
        f = passage()
        f["segments"][0]["zero_intervals"] = ["01"]
        with self.assertRaisesRegex(ValueError, "JSON array"):
            v.verify_family(f)

    def test_multiple_hidden_roots_and_vertex_zero(self):
        # Delta = 4u(u-1/4)(u-3/4); both segment endpoints and interior roots
        # are treated separately. The open origin is the first polygon vertex.
        f = passage()
        f["input"]["matrix"][1][0] = [[1,0,"3/16","0"],[2,0,"-1","0"],[3,0,"1","0"]]
        f["input"]["vertices"] = [["0","0"],["1","0"],["0","0"]]
        f["discriminant"] = [[1,0,"3/4","0"],[2,0,"-4","0"],[3,0,"4","0"]]
        f["vertex_zeros"] = [0]
        for seg,r in zip(f["segments"], (["0","3/4","-4","4"],["3/4","-19/4","8","-4"])):
            seg["real"] = r
            seg["zero_intervals"] = [["0","1/2"],["1/2","1"]]
        v.verify_family(f)
        for bad in [[["0","1"]],[["0","1/2"],["1/2","2/3"]],
                    [["0","1/2"],["0","1/2"]]]:
            altered = copy.deepcopy(f)
            altered["segments"][0]["zero_intervals"] = bad
            with self.assertRaises(ValueError):
                v.verify_family(altered)

    def test_fake_monodromy(self):
        f = passage()
        f["swap"] = True
        with self.assertRaisesRegex(ValueError,"degenerate loop"):
            v.verify_family(f)

    def test_bound_input(self):
        certificate = {"schema":"q80.certificate.v1","records":[shear()],"families":[]}
        original = {"schema":"q80.input.v1","matrices":[copy.deepcopy(certificate["records"][0]["input"])],"families":[]}
        v.verify(certificate, original)
        original["matrices"][0]["A"][0][1] = "3"
        with self.assertRaisesRegex(ValueError,"does not bind"):
            v.verify(certificate, original)


if __name__ == "__main__":
    unittest.main()
