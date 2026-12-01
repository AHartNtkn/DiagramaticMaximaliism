"""Hand-computed values and adversarial claims for the isolated Q81 verifier."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECK = Path(__file__).with_name("checker.py")
module_spec = importlib.util.spec_from_file_location("isolated_checker", CHECK)
checker = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(checker)


def declaration():
    identity = {"matrix": [[1, 0], [0, 1]], "offset": [0, 0]}
    return {
        "schema": "q81-1", "id": "test", "title": "Test",
        "components": [
            {"id": "a", "family": "finite", "states": ["o", "p"],
             "anchors": {"o": [0, 0], "p": [2, 0]}, "order_edges": [["o", "p"]]},
            {"id": "b", "family": "convex", "states": ["q", "r"],
             "anchors": {"q": [0, 0], "r": [2, 0]}, "simplex": ["q", "r"]}],
        "interface": [{"id": "origin", "left": "o", "right": "q"}],
        "bridges": [
            {"id": "collision", "kind": "explicit",
             "maps": [copy.deepcopy(identity), copy.deepcopy(identity)],
             "contract": "affine", "reader_probes": []},
            {"id": "opposite", "kind": "frame", "maps": [
                {"frame": ["o", "p", "y"], **copy.deepcopy(identity)},
                {"frame": ["q", "r", "t"], **copy.deepcopy(identity)}],
             "contract": "affine", "reader_probes": []}],
        "queries": [{"id": "e", "semantic": "equality", "native": ["coincident"],
                     "local": True, "external": True}]
    }


def world():
    spec = declaration()
    b = spec["bridges"][1]
    b["kind"] = "explicit"
    for transform in b["maps"]:
        del transform["frame"]
    b["maps"][1]["matrix"][0][0] = -1
    return spec


def envelope(spec):
    encoded = json.dumps(spec, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    return {"schema": "q81-certificate-1", "input_sha256": hashlib.sha256(encoded.encode()).hexdigest(),
            "analysis": checker.analyze(spec)}


class IsolatedCheckerTests(unittest.TestCase):
    def test_hidden_collision_and_gain(self):
        s = world()
        report = checker.analyze(s)
        naive, repaired = report["candidates"]
        self.assertEqual(report["pushout"]["classes"], [["0:o", "1:q"], ["0:p"], ["1:r"]])
        self.assertEqual(report["affine"], {"relation_rank": 1, "dimension": 4, "left_kernel_dim": 0,
                                            "right_kernel_dim": 0, "faithful": True})
        self.assertEqual(naive["metrics"]["mu"], "0")
        self.assertEqual(naive["ledger"], [{"id": "e", "tier": "L", "protocol": "path_search"}])
        self.assertEqual(repaired["metrics"], {"delta2": "4", "radius2": "1", "rho": "1",
                                              "scale": "4", "mu": "1/4", "sensitivity": "4"})
        self.assertTrue(repaired["gain"]["from_zero"])
        self.assertEqual(report["intrinsic_condition"], "4")
        self.assertEqual(report["pareto"], ["opposite"])
        for key, value in [("delta2", "4"), ("mu", "1")]:
            cert = envelope(s)
            cert["analysis"]["candidates"][0]["metrics"][key] = value
            self.assertFalse(checker.verify(s, cert))
        q = checker.query(s, envelope(s), [{"candidate":"collision", "point":[2, 0]}])
        self.assertEqual(q, [{"ties":[1, 2], "distance2":"0", "selected":None}])

    def test_no_gain_by_uniform_scaling(self):
        s = world()
        s["bridges"].pop(0)
        zoom = copy.deepcopy(s["bridges"][0])
        zoom["id"] = "zoom"
        for mat in (t["matrix"] for t in zoom["maps"]):
            mat[0][0] *= 9
            mat[1][1] *= 9
        s["bridges"].append(zoom)
        cert = envelope(s)
        self.assertEqual(cert["analysis"]["candidates"][1]["gain"]["ratio"], "1")
        cert["analysis"]["candidates"][1]["gain"]["ratio"] = "9"
        self.assertFalse(checker.verify(s, cert))

    def test_holonomy_and_invalid_face(self):
        s = world()
        s["atlas"] = {"dimension": 1, "charts": ["x","y","z"], "metric":"euclidean",
                      "edges":[{"id": k, "source": a, "target": b, "matrix":[[m]], "offset":[v]}
                               for k,a,b,m,v in [("xy","x","y",1,2),("yz","y","z",1,-2),("zx","z","x",-1,0)]],
                      "faces":[[{"edge": k, "reverse": False} for k in ("xy","yz","zx")]]}
        cert = envelope(s)
        atlas = cert["analysis"]["atlas"]
        self.assertFalse(atlas["flat"])
        self.assertFalse(atlas["face_valid"])
        self.assertEqual(atlas["minimum_blocks"], [["x","y"],["z"]])
        self.assertEqual(atlas["faces"][0]["matrix"], [["-1"]])
        self.assertEqual(atlas["defects"], [{"edge":"yz","matrix":[["-1"]],"offset":["0"]}])
        atlas["global_affine"] = True
        self.assertFalse(checker.verify(s, cert))

    def test_strict_order_reflection_and_interfaces(self):
        s = world()
        s["interface"].append({"id":"end","left":"p","right":"r"})
        r = checker.analyze(s)
        self.assertEqual(r["pushout"]["order_reflection"], [True,False])
        self.assertEqual(r["pushout"]["order_reflection_witnesses"], [None,["q","r"]])
        self.assertIn("order_extension", r["candidates"][0]["reasons"])
        s["components"][1]["order_edges"] = [["q","r"]]
        s["interface_equivalence"] = [["origin","end"]]
        r = checker.analyze(s)
        self.assertEqual(r["pushout"]["order_reflection"], [True,True])
        self.assertIn("interface_unsaturated", r["candidates"][0]["reasons"])

    def test_block_frames_carry_cut_transitions(self):
        s = world()
        s["atlas"] = {"dimension":1,"charts":["x","y","z"],"metric":"euclidean","edges":[
            {"id":e,"source":a,"target":b,"matrix":[[m]],"offset":[k]} for e,a,b,m,k in [
                ("xy","x","y",1,2),("yz","y","z",1,-2),("zx","z","x",-1,0)]],
            "faces":[]}
        a = checker.analyze(s)["atlas"]
        self.assertEqual(a["block_gauges"],[
            {"chart":"x","block":0,"matrix":[["1"]],"offset":["0"]},
            {"chart":"y","block":0,"matrix":[["1"]],"offset":["-2"]},
            {"chart":"z","block":1,"matrix":[["1"]],"offset":["0"]}])
        self.assertEqual(a["block_bridges"],[
            {"edge":"yz","source_block":0,"target_block":1,"matrix":[["1"]],"offset":["0"]},
            {"edge":"zx","source_block":1,"target_block":0,"matrix":[["-1"]],"offset":["0"]}])
        s["atlas"]["faces"] = [[{"edge":e,"reverse":False} for e in ("xy","yz","zx")]]
        self.assertIn("atlas_invalid",checker.analyze(s)["candidates"][0]["reasons"])

    def test_continuous_collision_away_from_all_vertices(self):
        s = world()
        a,b = s["components"]
        a["anchors"]["p"] = [1,0]
        c = checker.analyze(s)["candidates"][0]
        self.assertGreater(int(c["metrics"]["delta2"]),0)
        self.assertEqual(c["continuous"], {"faithful":False, "hull_intersection":None, "mark_collisions":[
            {"side":0,"state":"p","simplex_side":1,"point":["1","0"],"barycentric":["1/2","1/2"]}]})
        self.assertIn("continuous_collision", c["reasons"])
        cert = envelope(s)
        cert["analysis"]["candidates"][0]["continuous"]["mark_collisions"].clear()
        self.assertFalse(checker.verify(s,cert))

    def test_closed_triangle_intersection_and_segment_crossing(self):
        s = world()
        a,b = s["components"]
        a.update(states=["o","p","t"],anchors={"o":[0,0],"p":[4,0],"t":[0,4]},simplex=["o","p","t"])
        b.update(states=["q","r","v"],anchors={"q":[1,1],"r":[5,1],"v":[1,5]},simplex=["q","r","v"])
        s["interface"] = []
        h = checker.analyze(s)["candidates"][0]["continuous"]
        self.assertEqual(h["hull_intersection"], {"vertices":[["1","1"],["1","3"],["3","1"]],
                                                  "dimension":2,"allowed":False})
        self.assertEqual(h["mark_collisions"], [
            {"side":1,"state":"q","simplex_side":0,"point":["1","1"],"barycentric":["1/2","1/4","1/4"]}])
        a.update(states=["o","p"],anchors={"o":[0,0],"p":[2,2]},simplex=["o","p"])
        b.update(states=["q","r"],anchors={"q":[2,0],"r":[0,2]},simplex=["q","r"])
        h = checker.analyze(s)["candidates"][0]["continuous"]
        self.assertEqual(h,{"faithful":False,"mark_collisions":[],"hull_intersection":{
            "vertices":[["1","1"]],"dimension":0,"allowed":False}})
        b["anchors"]["q"] = [0,0]
        s["interface"] = [{"id":"a","left":"o","right":"q"}]
        h = checker.analyze(s)["candidates"][0]["continuous"]
        self.assertEqual(h,{"faithful":True,"mark_collisions":[],"hull_intersection":{
            "vertices":[["0","0"]],"dimension":0,"allowed":True}})
        b["anchors"]["r"] = [1,1]
        h = checker.analyze(s)["candidates"][0]["continuous"]
        self.assertEqual(h["hull_intersection"],{"vertices":[["0","0"],["1","1"]],"dimension":1,"allowed":False})

    def test_zero_dimensional_and_separated_simplexes(self):
        s = world()
        a,b = s["components"]
        s["interface"] = []
        a["simplex"] = ["o"]
        a["anchors"]["o"] = ["1/3","1/3"]
        a["anchors"]["p"] = [10,10]
        b.update(states=["q","r","v"],anchors={"q":[0,0],"r":[0,2],"v":[2,0]},simplex=["q","r","v"])
        r = checker.analyze(s)["candidates"][0]["continuous"]
        self.assertEqual(r["hull_intersection"], {"vertices":[["1/3","1/3"]],"dimension":0,"allowed":False})
        self.assertEqual(r["mark_collisions"][0]["barycentric"], ["2/3","1/6","1/6"])
        a["anchors"]["o"] = [9,0]
        r = checker.analyze(s)["candidates"][0]["continuous"]
        self.assertEqual(r, {"faithful":True, "mark_collisions":[],
                             "hull_intersection":{"vertices":[],"dimension":-1,"allowed":True}})
        b["simplex"] = ["q"]
        a["anchors"]["o"] = [0,0]
        r = checker.analyze(s)["candidates"][0]["continuous"]
        self.assertEqual([v["barycentric"] for v in r["mark_collisions"]], [["1"],["1"]])
        s["components"][1]["simplex"] = ["q","r","v"]
        s["components"][1]["anchors"]["v"] = [0,5]
        self.assertIsNone(checker.analyze(s)["candidates"][0]["continuous"])

    def test_coupling_indices_exclude_boolean_values(self):
        s = world()
        s["lenses"] = [{"id":"x","states":["a"],"views":["v"],"get":[0],"put":[[0]]}]
        c = {"id":"cap","left":0,"right":0,"pairs":[[0,0]],"view_pairs":[[0,0]],"put":[[0]]}
        for key in ("pairs","view_pairs","put"):
            s["couplings"] = [{**c, key:([[False]] if key == "put" else [[False,0]])}]
            with self.assertRaises(ValueError):
                checker.analyze(s)

    def test_unsynchronized_putput(self):
        s = world()
        lens = {"id":"left","states":["a","b","c","d"],"views":["0","1"],
                "get":[0,1,0,1],"put":[[0,1],[0,1],[2,3],[2,3]]}
        other = {**copy.deepcopy(lens), "id":"right"}
        s["lenses"] = [lens, other]
        s["couplings"] = [{"id":"bad","left":0,"right":1, "pairs":[[i,i] for i in range(4)],
                           "view_pairs":[[0,0],[1,1]],"put":[[0,3],[0,1],[2,3],[2,3]]}]
        cert = envelope(s)
        out = cert["analysis"]["couplings"][0]
        self.assertTrue(out["closed"])
        self.assertFalse(out["synchronized"])
        self.assertEqual(out["sync_witness"], [0,1])
        self.assertEqual(out["laws"]["witnesses"], {"PutGet":None,"GetPut":None,"PutPut":[0,1,0]})
        out["laws"]["PutPut"] = True
        self.assertFalse(checker.verify(s, cert))

    def test_bleed_and_simplex_rank(self):
        s = world()
        s["interface"].append({"id":"extra","left":"o","right":"r"})
        c = checker.analyze(s)
        self.assertEqual(c["pushout"]["bleed"], [[], [["q","r"]]])
        self.assertEqual(c["pushout"]["kernel_left"], [["origin","extra"]])
        self.assertFalse(c["pushout"]["interface_exact"])
        self.assertEqual(c["affine"]["right_kernel_dim"], 1)
        self.assertIsNone(c["candidates"][0]["anchors"])
        self.assertEqual(c["components"][1]["simplex"], {"dimension":1,"rank":1,"independent":True})

    def test_invalid_indices_rationals_and_query(self):
        for val in [True, 0.5, "3.5", "1/0"]:
            s = world()
            s["components"][0]["anchors"]["o"][1] = val
            with self.assertRaises(ValueError):
                checker.analyze(s)
        s = world()
        s["lenses"] = [{"id":"a","states":["a"],"views":["b"],"get":[False],"put":[[0]]}]
        with self.assertRaises(ValueError):
            checker.analyze(s)
        s = world()
        with self.assertRaises(ValueError):
            checker.query(s, envelope(s), [{"candidate":"collision","point":[0,0],"coupling":-1,"view":0,"state":0}])

    def test_refuse_type_confusion_and_extra_certificate_fields(self):
        s = world()
        for fn in [
            lambda c: c["analysis"]["pushout"].update(faithful=1),
            lambda c: c.update(extra=2),
            lambda c: c.update(input_sha256="0"*64)]:
            cert = envelope(s)
            fn(cert)
            self.assertFalse(checker.verify(s, cert))

    def test_adaptive_and_spatial_reader(self):
        s = world()
        s["reader"] = {
            "cases":[{"id":f"{x}{y}", "answer":x ^ y, "points":{"0:a":[x,0],"0:b":[y,0]}}
                     for x in (0,1) for y in (0,1)],
            "probes":[{"id":"a","kind":"coordinate","points":["0:a"],"axis":0},
                      {"id":"b","kind":"coordinate","points":["0:b"],"axis":0},
                      {"id":"eq","kind":"coincident","points":["0:a","0:b"]}]}
        for bridge in s["bridges"]:
            bridge["reader_probes"] = ["eq","a","b"]
        report = checker.analyze(s)
        self.assertEqual(report["candidates"][0]["reader"], {
            "depth":1,"sequential_depth":2,"probe_ids":["eq","a","b"],
            "outputs":[[True,False,False,True],["0","0","1","1"],["0","1","0","1"]]})
        s["bridges"][1]["reader_probes"] = ["a"]
        report = checker.analyze(s)
        self.assertIsNone(report["candidates"][1]["reader"]["depth"])
        self.assertEqual(report["pareto"], [])
        self.assertEqual(report["intrinsic_condition"], "4")

    def test_frames_and_singleton(self):
        s = declaration()
        a,b = s["components"]
        a["states"].append("y")
        a["anchors"]["y"] = [1,3]
        b["states"].append("t")
        b["anchors"]["t"] = [-1,1]
        bridge = s["bridges"][1]
        bridge["maps"][0]["offset"] = [1,-2]
        report = checker.analyze(s)["candidates"][1]
        self.assertEqual(report["maps"][0], {"matrix":[["1/2","-1/6"],["0","1/3"]],"offset":["1","-2"]})
        self.assertEqual(report["maps"][1], {"matrix":[["1/2","1/2"],["0","1"]],"offset":["0","0"]})
        self.assertEqual(report["condition_inf"][0], "2")
        self.assertEqual(report["reasons"], ["seam_mismatch"])
        self.assertIsNone(report["anchors"])
        a["anchors"]["y"] = [1,0]
        self.assertEqual(checker.analyze(s)["candidates"][1]["reasons"], ["singular_frame"])
        s = world()
        for side in s["components"]:
            side["states"] = side["states"][:1]
            side["anchors"] = {side["states"][0]:[0,0]}
            side.pop("simplex",None)
            side.pop("order_edges",None)
        c = checker.analyze(s)["candidates"][0]
        self.assertEqual(c["metrics"], {"scale":"1","mu":"1","sensitivity":"1",
                                         "delta2":None,"radius2":None,"rho":None})

    def test_undefined_lens_and_missing_lifts(self):
        s = world()
        lens = {"id":"x","states":["a","b"],"views":["a","b"],"get":[0,1],"put":[[0,None],[0,1]]}
        s["lenses"] = [lens]
        s["couplings"] = [{"id":"cap","left":0,"right":0,"pairs":[[0,0]],"view_pairs":[[0,0],[1,1]],
                           "put":[[0,None]]}]
        s["sequential"] = [{"id":"twice","first":0,"second":0}]
        r = checker.analyze(s)
        self.assertEqual(r["sequential"][0]["lens"]["put"], [[0,None],[0,1]])
        self.assertEqual(r["lenses"][0]["witnesses"], {"GetPut":None,"PutGet":[0,1],"PutPut":[0,0,1]})
        self.assertTrue(r["lenses"][0]["constant_complement"])
        self.assertFalse(r["couplings"][0]["closed"])
        self.assertTrue(r["couplings"][0]["synchronized"])
        self.assertEqual(r["couplings"][0]["closure_witness"],[0,1])
        req = [{"candidate":"opposite","point":[1,0],"state":0,"coupling":0,"view":1}]
        self.assertEqual(checker.query(s, envelope(s),req),[{"ties":[0,1],"distance2":"1","selected":None,"put":None}])

    def test_crossing_and_invalid_order(self):
        s = world()
        s["interface"] = []
        a,b = s["components"]
        a["anchors"] = {"o":[0,0],"p":[2,2]}
        b["anchors"] = {"q":[2,0],"r":[0,2]}
        a["draw_edges"] = [["o","p"]]
        b["draw_edges"] = [["q","r"]]
        b["order_edges"] = [["q","r"],["r","q"]]
        s["queries"].append({"id":"ord","semantic":"order","native":["edge"],"local":True,"external":True})
        c = checker.analyze(s)
        self.assertEqual(c["candidates"][0]["spatial_crossings"],1)
        self.assertEqual(c["candidates"][0]["reasons"],["component_contract","order_extension"])
        self.assertEqual(c["candidates"][0]["ledger"][1],{"id":"ord","tier":"U","protocol":None})

    def test_nonempty_input_identity_and_freeform_title(self):
        s = world()
        s["title"] = ""
        cert = envelope(s)
        self.assertTrue(checker.verify(s,cert))
        s["id"] = ""
        with self.assertRaises(ValueError):
            checker.analyze(s)

    def test_malformed_declarations(self):
        mutations = [
            lambda d: d.update(atlaz={}),
            lambda d: d["components"][0].update(equalities=[["o","p"]]),
            lambda d: d["components"][0].update(anchors={"p":[0,0]}),
            lambda d: d["components"][1].update(simplex=[]),
            lambda d: d["components"][0].update(order_edges=[["o","other"]]),
            lambda d: d["bridges"][0]["maps"][0].update(matrix=[[1,0]]),
            lambda d: d["bridges"][0].update(id=d["bridges"][1]["id"]),
            lambda d: d["queries"][0].update(local=0),
            lambda d: d.update(interface_equivalence=[["origin","absent"]]),
            lambda d: d["bridges"][1].update(reader_probes=["absent"]),
            lambda d: d.update(lenses=[{"id":"m","states":["x"],"views":["y"],"get":[0],"put":[[-1]]}]),
            lambda d: d.update(atlas={"dimension":True,"charts":["x"],"faces":[],"edges":[],"metric":"affine"}),
        ]
        for mutate in mutations:
            s = world()
            mutate(s)
            with self.assertRaises(ValueError):
                checker.analyze(s)

    def test_self_holonomy_and_flat_disconnected_charts(self):
        s = world()
        a = {"dimension":1, "charts":["u","v","w"], "metric":"affine","faces":[[]],
             "edges":[{"id":"b","source":"u","target":"w","matrix":[[2]],"offset":[3]}]}
        s["atlas"] = a
        r = checker.analyze(s)["atlas"]
        self.assertEqual(r["minimum_blocks"], [["u","w"],["v"]])
        self.assertEqual(r["gauges"][2], {"chart":"w","matrix":[["1/2"]],"offset":["-3/2"]})
        self.assertTrue(r["global_affine"])
        self.assertFalse(r["global_euclidean"])
        a["edges"].append({"id":"s","source":"u","target":"u","matrix":[[1]],"offset":[1]})
        r = checker.analyze(s)["atlas"]
        self.assertFalse(r["global_affine"])
        self.assertEqual(r["minimum_blocks"], [])
        self.assertIsNone(r["minimum_block_count"])

    def test_rational_query_above_machine_precision(self):
        s = world()
        a = 10**80
        for side in s["components"]:
            for xy in side["anchors"].values():
                xy[0] += a
        r = checker.query(s, envelope(s), [{"candidate":"collision","point":[f"{3*a+4}/3",0]}])
        self.assertEqual(r,[{"ties":[1,2],"distance2":"4/9","selected":None}])

    def test_execute_in_empty_directory(self):
        s = world()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path/"check.py").write_bytes(CHECK.read_bytes())
            (path/"s.json").write_text(json.dumps(s))
            (path/"c.json").write_text(json.dumps(envelope(s)))
            command = [sys.executable, "-I", str(path/"check.py"), str(path/"s.json"), str(path/"c.json")]
            child = subprocess.run(command, cwd=path, text=True, capture_output=True)
            self.assertEqual(child.returncode, 0, child.stderr)
            self.assertEqual(json.loads(child.stdout), {"ok":True,"id":"test"})
            query_command = command[:3] + ["--query"] + command[3:]
            child = subprocess.run(query_command, cwd=path, text=True, capture_output=True,
                                   input='[{"candidate":"opposite","point":[-2,0]}]')
            self.assertEqual(child.returncode, 0, child.stderr)
            self.assertEqual(json.loads(child.stdout), [{"ties":[2],"selected":2,"distance2":"0"}])
            altered = envelope(s)
            altered["analysis"]["candidates"][1]["metrics"]["mu"] = "1"
            (path/"c.json").write_text(json.dumps(altered))
            child = subprocess.run(command, cwd=path, text=True, capture_output=True)
            self.assertEqual(child.returncode, 1, child.stderr)
            s["components"][0]["anchors"]["o"] = [0.125,0]
            (path/"s.json").write_text(json.dumps(s))
            child = subprocess.run(command, cwd=path, text=True, capture_output=True)
            self.assertEqual(child.returncode, 2, child.stderr)


if __name__ == "__main__":
    unittest.main()
