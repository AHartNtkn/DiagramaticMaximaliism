import copy
import importlib.util
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("isolated_q84_checker", ROOT / "checker.py")
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)


def cone(n):
    rim = [f"r{i}" for i in range(n)]
    return {"id":"fan", "title":"Fan", "vertices":["v"] + rim,
            "faces":[{"id":f"f{i}", "vertices":["v", rim[i], rim[(i + 1) % n]],
                      "angles":["1/3"] * 3} for i in range(n)],
            "loops":[{"id":"circle", "kind":"dual_boundary", "vertices":["v"]}]}


def source(*, mesh=None, word=None):
    return {"schema":"q84-input-v1", "meshes":[] if mesh is None else [mesh],
            "maps":[] if word is None else [word]}


def phase(matrix):
    d = len(matrix)
    return {"id":"phase","title":"Phase", "dimension":d, "iterations":1,
            "steps":[{"kind":"affine","matrix":matrix,"translation":["0"] * d}],
            "polygon":[["0","0"],["2","0"],["0","2"]] if d == 2 else None,
            "target":None,"pairs":[] if d == 2 else [
                {"u":["1","0","0","0"],"v":["0","1","0","0"]}]}


class CheckerTest(unittest.TestCase):
    def test_exact_holonomy_and_rejected_claims(self):
        original = source(mesh=cone(7))
        valid = check.evaluate(original)
        self.assertEqual(valid["meshes"][0]["loops"][0]["holonomy"], "5/3")
        for fields, replacement in [
                (("vertices",0,"flat"),True), (("gauss_bonnet","sum"),"0"),
                (("loops",0,"holonomy"),"0"), (("counts","F"),True),
                (("vertices",0,"defect"),"-2/6")]:
            bad = copy.deepcopy(valid)
            value = bad["meshes"][0]
            for field in fields[:-1]:
                value = value[field]
            value[fields[-1]] = replacement
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                check.verify_certificate(bad, original)
        changed = copy.deepcopy(original)
        changed["meshes"][0]["title"] = "Claimed original"
        with self.assertRaises(ValueError):
            check.verify_certificate(valid, changed)

    def test_extra_turn_and_incompatible_metric(self):
        mesh = cone(12)
        result = check.evaluate(source(mesh=mesh))["meshes"][0]
        self.assertEqual((result["vertices"][0]["overlap"],result["loops"][0]["holonomy"]),
                         ("2","0"))
        mesh["faces"][0]["angles"] = ["1/2","1/3","1/6"]
        with self.assertRaises(ValueError):
            check.evaluate(source(mesh=mesh))

    def test_disconnected_dual_region(self):
        # The opposite poles of this octahedron have disjoint dual disks.
        mesh = cone(4)
        mesh["vertices"].append("s")
        mesh["faces"] += [{"id":"s" + str(i), "vertices":["s",f"r{(i+1)%4}",f"r{i}"],
                           "angles":["1/3"]*3} for i in range(4)]
        mesh["loops"][0]["vertices"] = ["v","s"]
        with self.assertRaises(ValueError):
            check.evaluate(source(mesh=mesh))

    def test_2d_and_4d_forged_symplecticity(self):
        for matrix, det in [([["1/2","0"],["0","1"]],"1/2"),
                            ([["2","0","0","0"],["0","1","0","0"],
                              ["0","0","1/2","0"],["0","0","0","1"]],"1")]:
            cert = check.evaluate(source(word=phase(matrix)))
            result = cert["maps"][0]
            self.assertEqual(result["determinant"],det)
            self.assertIs(result["symplectic"],False)
            if len(matrix) == 4:
                self.assertEqual(result["pairings"][0]["after"],"2")
            result["symplectic"] = True
            with self.assertRaises(ValueError):
                check.verify_certificate(cert)

    def test_nonsymplectic_steps_with_symplectic_pl_composite(self):
        word = phase([["2","0"],["0","1"]])
        word["steps"].extend([
            {"kind":"shear_p","knots":[["1","0"]],"left_slope":"-1","right_slope":"1"},
            {"kind":"affine","matrix":[["1/2","0"],["0","1"]],"translation":["0","0"]}])
        result = check.evaluate(source(word=word))["maps"][0]
        self.assertIs(result["symplectic"], True)
        self.assertEqual(result["areas"],["2","2"])
        self.assertEqual(len(result["polygons"][1]),5)

    def test_polygon_rejects_self_touch_and_backtracking(self):
        for vertices in [
                [["0","0"],["2","0"],["1","0"],["2","1"],["0","1"]],
                [["0","0"],["2","0"],["2","2"],["1","0"],["0","2"]]]:
            word = phase([["1","0"],["0","1"]])
            word["polygon"] = vertices
            with self.assertRaises(ValueError):
                check.evaluate(source(word=word))

    def test_metric_identity_needs_algebraic_sine_equality(self):
        # Around this three-triangle fan the scale product is
        # sin(pi/4)^2 / (sin(pi/6) sin(pi/2)) = 1.
        mesh = cone(3)
        mesh["faces"][0]["angles"] = ["7/12", "1/4", "1/6"]
        mesh["faces"][1]["angles"] = ["1/4", "1/4", "1/2"]
        result = check.evaluate(source(mesh=mesh))["meshes"][0]
        self.assertEqual(result["metric"], {"compatible":True,"cyclotomic_order":24})
        self.assertEqual(result["loops"][0]["holonomy"], "5/6")

    def test_torus_dual_homology_and_nondisk(self):
        # Square translation torus. A selected periodic row has annular dual union.
        n = 3
        def name(i,j):
            return f"x{i%n}y{j%n}"
        mesh = {"id":"torus","title":"Torus","vertices":[name(i,j) for i in range(n) for j in range(n)],
                "faces":[{"id":name(i,j),"vertices":[name(i,j),name(i+1,j),name(i+1,j+1),name(i,j+1)],
                          "angles":["1/2"]*4} for i in range(n) for j in range(n)],
                "loops":[{"id":"period","kind":"strip","faces":[name(i,0) for i in range(n+1)]},
                         {"id":"corner","kind":"dual_boundary","vertices":[name(0,0)]}]}
        results = check.evaluate(source(mesh=mesh))["meshes"][0]["loops"]
        self.assertEqual([loop["nonzero_homology"] for loop in results], [True, False])
        self.assertEqual([loop["holonomy"] for loop in results], ["0","0"])
        mesh["loops"][1]["vertices"] = [name(i,0) for i in range(n)]
        with self.assertRaises(ValueError):
            check.evaluate(source(mesh=mesh))

    def test_annulus_boundary_components_enforce_same_zero_potential(self):
        mesh = {"id":"cylinder","title":"Cylinder",
                "vertices":[f"{side}{i}" for side in ("a","b") for i in range(4)],
                "faces":[{"id":f"f{i}", "vertices":[f"a{i}",f"a{(i+1)%4}",
                                                    f"b{(i+1)%4}",f"b{i}"],
                          "angles":["1/2"]*4} for i in range(4)],
                "loops":[{"id":"belt","kind":"strip","faces":["f0","f1","f2","f3","f0"]}]}
        result = check.evaluate(source(mesh=mesh))["meshes"][0]
        self.assertEqual(result["chi"],0)
        self.assertIs(result["loops"][0]["nonzero_homology"],True)
        self.assertEqual(result["loops"][0]["holonomy"],"0")

    def test_reflection_reverses_oriented_area(self):
        word = phase([["-1","0"],["0","1"]])
        word["iterations"] = 2
        result = check.evaluate(source(word=word))["maps"][0]
        self.assertEqual(result["areas"], ["2","-2","2"])
        self.assertIs(result["volume_preserving"],False)

    def test_clean_copy_replay_and_manifest_tamper(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            checker = root / "checker.py"
            shutil.copy(ROOT / "checker.py", checker)
            original = source(mesh=cone(5))
            cert = check.evaluate(original)
            (root / "cert.json").write_text(json.dumps(cert))
            (root / "input.json").write_text(json.dumps(original))
            manifest = {"algorithm":"sha256","files":{"checker.py":sha256(checker.read_bytes()).hexdigest()}}
            (root / "freeze.json").write_text(json.dumps(manifest))
            subprocess.run([sys.executable, "-I", str(checker), "cert.json", "--input","input.json",
                            "--manifest","freeze.json","--states","independent.json"],
                           cwd=root,check=True,capture_output=True)
            self.assertEqual(json.loads((root / "independent.json").read_text()),cert)
            checker.write_bytes(checker.read_bytes()+b"\n")
            with self.assertRaises(ValueError):
                check.verify_manifest(root/"freeze.json")

    def test_two_face_disk_uses_selected_boundary_edges(self):
        mesh = {"id":"glued","title":"Triangle and square glued at two edges",
                "vertices":["c","a","b","d"],
                "faces":[{"id":"f","vertices":["c","a","b"],"angles":["1/3"]*3},
                         {"id":"g","vertices":["c","b","d","a"],"angles":["1/2"]*4}],
                "loops":[{"id":"around-c","kind":"dual_boundary","vertices":["c"]}]}
        loop = check.evaluate(source(mesh=mesh))["meshes"][0]["loops"][0]
        self.assertEqual(loop["faces"],["f","g","f"])
        self.assertEqual([c["edge"] for c in loop["crossings"]],[["b","c"],["a","c"]])
        self.assertEqual(loop["curvature_sum"],"7/6")
        self.assertEqual(loop["holonomy"],"7/6")
        self.assertIs(loop["nonzero_homology"],False)
        mesh["loops"] = [{"id":"ambiguous","kind":"strip","faces":["f","g","f"]}]
        with self.assertRaisesRegex(ValueError, "exactly one"):
            check.evaluate(source(mesh=mesh))

    def test_isolated_cli_duplicate_key(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"cert.json"
            path.write_text('{"schema":"fake","schema":"fake"}')
            result = subprocess.run([sys.executable,"-I",str(ROOT/"checker.py"),str(path)],
                                    capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertIn("duplicate",result.stderr.lower())
            self.assertNotIn("Traceback",result.stderr)
