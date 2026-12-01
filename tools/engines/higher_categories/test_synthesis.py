"""Exact behavioral tests for the independent synthesis executable."""
import copy
import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent


def engine():
    path = ROOT / "synthesizer.py"
    if not path.exists():
        raise AssertionError("synthesizer.py is not implemented")
    spec = importlib.util.spec_from_file_location("q79_synthesis_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def request(job):
    return {"schema": "q79.request.v1", "id": "test", "title": "Exact test", "jobs": [dict(id="job", **job)]}


class SynthesisTests(unittest.TestCase):
    def result(self, **job):
        return engine().synthesize(request(job))["jobs"][0]

    def test_k4_pentagon(self):
        r = self.result(kind="associahedron", leaves=list("abcd"))
        self.assertEqual((len(r["states"]), len(r["geometry"]["edges"]), len(r["faces"])), (5, 5, 1))

    def test_k5_convex_combinatorics(self):
        r = self.result(kind="associahedron", leaves=list("abcde"))
        self.assertEqual((len(r["states"]), len(r["geometry"]["edges"]), len(r["faces"])), (14, 21, 9))
        self.assertEqual(r["claims"]["face_sizes"], {"4": 3, "5": 6})
        self.assertTrue(all(sum(s["data"]["coords"]) == 10 for s in r["states"]))

    def test_k6_generic_extension(self):
        r = self.result(kind="associahedron", leaves=list("abcdef"))
        self.assertEqual(len(r["states"]), 42)
        self.assertEqual(len(r["geometry"]["edges"]), 84)
        self.assertEqual(r["claims"]["face_sizes"], {"4": 28, "5": 28})

    def test_p4_coherence_sphere(self):
        r = self.result(kind="permutohedron", n=4)
        self.assertEqual((len(r["states"]), len(r["geometry"]["edges"]), len(r["faces"])), (24, 36, 14))
        self.assertEqual(r["claims"]["face_sizes"], {"4": 6, "6": 8})

    def test_rank_three_filler_is_explicit_presentation_data(self):
        plain = self.result(kind="permutohedron", n=4)
        self.assertNotIn("rank3_cell", plain["geometry"])
        extended = self.result(kind="permutohedron", n=4, higher_coherence="adjoin_rank3_cell")
        cell = extended["geometry"]["rank3_cell"]
        self.assertEqual(cell["basis"], "E3_generator")
        self.assertEqual(cell["vertex_dimension"], 0)
        self.assertEqual(cell["direction"], [6, -11, 4, 1])
        self.assertEqual([len(disk) for disk in cell["disks"]], [7, 7])
        self.assertEqual(len(cell["oriented_faces"]), 14)
        faces = {f["id"]: f for f in extended["faces"]}
        for disk in cell["disks"]:
            self.assertEqual(sorted(len(faces[f]["boundary"]) for f in disk), [4, 4, 4, 6, 6, 6, 6])
        directed_edges = []
        for item in cell["oriented_faces"]:
            cycle = faces[item["face"]]["boundary"]
            if item["orientation"] == -1:
                cycle = cycle[::-1]
            directed_edges.extend(zip(cycle, cycle[1:] + cycle[:1]))
        self.assertEqual(len(directed_edges), 72)
        self.assertEqual(set(directed_edges), {(b, a) for a, b in directed_edges})
        self.assertEqual(len(cell["boundary"]), len(set(cell["boundary"])))
        self.assertEqual(len(cell["movies"]), 2)
        move_map = {m["id"]: m for m in extended["moves"]}
        for disk, movie in zip(cell["disks"], cell["movies"]):
            self.assertEqual(len(movie["paths"]), 8)
            self.assertEqual(set(movie["faces"]), set(disk))
            self.assertEqual(len(movie["faces"]), 7)
            for path in movie["paths"]:
                self.assertEqual(len(path), 6)
                self.assertTrue(all(move_map[mid]["witness"]["sign"] == 1 for mid in path))
            for a, b, fid in zip(movie["paths"], movie["paths"][1:], movie["faces"]):
                left, right = faces[fid]["paths"]
                valid = any(a[:pos] + dst + a[pos + len(src):] == b for src, dst in [(left, right), (right, left)] for pos in range(len(a) - len(src) + 1) if a[pos:pos + len(src)] == src)
                self.assertTrue(valid)
        self.assertEqual(cell["movies"][0]["paths"][0], cell["movies"][1]["paths"][0])
        self.assertEqual(cell["movies"][0]["paths"][-1], cell["movies"][1]["paths"][-1])

    def test_rank_three_extension_rejects_wrong_rank(self):
        with self.assertRaises(ValueError):
            self.result(kind="permutohedron", n=3, higher_coherence="adjoin_rank3_cell")

    def test_braid_yang_baxter(self):
        r = self.result(kind="braid", strands=["A"] * 3, mode=3, start=[1, 2, 1], goal=[2, 1, 2], max_steps=2)
        self.assertEqual(r["claims"]["status"], "movie")
        self.assertEqual(r["moves"][0]["rule"], "R3")

    def test_braid_nonidentity_square(self):
        r = self.result(kind="braid", strands=["A"] * 3, mode=3, start=[1, 1], goal=[], max_steps=2)
        self.assertEqual(r["claims"]["status"], "separated")
        self.assertNotEqual(r["states"][0]["data"]["artin"], r["states"][1]["data"]["artin"])

    def test_symmetric_square_has_fan(self):
        r = self.result(kind="braid", strands=["A"] * 3, mode=4, start=[1, 1], goal=[], max_steps=2)
        self.assertEqual(r["claims"]["status"], "movie")
        self.assertEqual(r["moves"][0]["witness"]["fan"]["apex"], [0, 0, 1])

    def test_planar_crossing_obstructed(self):
        r = self.result(kind="braid", strands=["A"] * 2, mode=2, start=[1], goal=[-1], max_steps=1)
        self.assertEqual(r["claims"]["status"], "no_planar_embedding")
        self.assertEqual(r["states"][0]["data"]["strands"], [])

    def test_cochain_defect_is_four(self):
        r = self.result(kind="cochain", table=[[0, 1], [1, 0]], omega=["1"] * 7 + ["2"], probe=[1] * 4)
        self.assertFalse(r["claims"]["coherent"])
        self.assertEqual(r["claims"]["probe_defect"], "4")

    def test_nontrivial_cocycle_is_coherent(self):
        r = self.result(kind="cochain", table=[[0, 1], [1, 0]], omega=["1"] * 7 + ["-1"], probe=[1] * 4)
        self.assertTrue(r["claims"]["coherent"])
        self.assertTrue(all(x["value"] == "1" for x in r["claims"]["defects"]))

    def test_joined_critical_peak(self):
        rules = [{"id": "aa", "lhs": list("aa"), "rhs": ["b"]}, {"id": "ba", "lhs": list("ba"), "rhs": ["c"]}, {"id": "ab", "lhs": list("ab"), "rhs": ["c"]}]
        r = self.result(kind="rewrite", alphabet=list("abc"), rules=rules, start=list("aaa"), coherence="adjoin_joining_faces")
        self.assertTrue(r["claims"]["confluent_from_start"])
        self.assertEqual(len(r["faces"]), 1)
        self.assertEqual(r["faces"][0]["basis"], "E3_generator")

    def test_joinability_does_not_create_equations(self):
        rules = [{"id": "aa", "lhs": list("aa"), "rhs": ["b"]}, {"id": "ba", "lhs": list("ba"), "rhs": ["c"]}, {"id": "ab", "lhs": list("ab"), "rhs": ["c"]}]
        r = self.result(kind="rewrite", alphabet=list("abc"), rules=rules, start=list("aaa"))
        self.assertTrue(r["claims"]["confluent_from_start"])
        self.assertEqual(r["faces"], [])
        self.assertEqual(r["claims"]["coherence_basis"], "none")

    def test_unknown_coherence_policy_rejected(self):
        with self.assertRaises(ValueError):
            self.result(kind="rewrite", alphabet=["a"], rules=[{"id": "r", "lhs": ["a"], "rhs": []}], start=["a"], coherence="infer_equations_from_endpoints")

    def test_divergent_normal_forms(self):
        rules = [{"id": "left", "lhs": list("ab"), "rhs": ["a"]}, {"id": "right", "lhs": list("ab"), "rhs": ["b"]}]
        r = self.result(kind="rewrite", alphabet=list("ab"), rules=rules, start=list("ab"))
        self.assertFalse(r["claims"]["confluent_from_start"])
        self.assertEqual(len(r["claims"]["nonjoinable_normal_forms"]), 2)

    def test_ribbon_both_signs(self):
        for sign in [-1, 1]:
            r = self.result(kind="ribbon", delta=sign, twist=3)
            self.assertEqual([s["data"]["writhe"] for s in r["states"]], [0, sign, sign])
            self.assertEqual([s["data"]["self_linking"] for s in r["states"]], [3, 3 + sign, 3])

    def test_scalars_clearance(self):
        r = self.result(kind="scalars", labels=["alpha", "beta"])
        self.assertEqual([m["witness"]["minimum_distance2"] for m in r["moves"]], ["7200", "7200"])

    def test_planar_typing_and_interchange(self):
        r = self.result(kind="planar", types=["A", "B", "C"], generators={"f": {"in": ["A"], "out": ["B"]}, "g": {"in": ["C"], "out": ["C"]}}, lanes=["A", "C"], events=[{"id": "f1", "gen": "f", "lane": 0}, {"id": "g1", "gen": "g", "lane": 1}])
        self.assertEqual(len(r["states"]), 2)
        self.assertEqual(r["claims"]["end_types"], ["B", "C"])

    def test_bad_wire_types_rejected(self):
        with self.assertRaises(ValueError):
            self.result(kind="planar", types=["A", "B"], generators={"f": {"in": ["B"], "out": ["A"]}}, lanes=["A"], events=[{"id": "f1", "gen": "f", "lane": 0}])

    def test_non_decreasing_rule_rejected(self):
        with self.assertRaises(ValueError):
            self.result(kind="rewrite", alphabet=["a"], rules=[{"id": "r", "lhs": ["a"], "rhs": ["a"]}], start=["a"])

    def test_zero_cochain_rejected(self):
        with self.assertRaises(ValueError):
            self.result(kind="cochain", table=[[0]], omega=["0"], probe=[0] * 4)

    def test_duplicate_job_id_rejected(self):
        req = request({"kind": "scalars", "labels": ["a", "b"]})
        req["jobs"].append(copy.deepcopy(req["jobs"][0]))
        with self.assertRaises(ValueError):
            engine().synthesize(req)

    def test_ids_do_not_change_semantics(self):
        m = engine()
        a = request({"kind": "associahedron", "leaves": list("abcd")})
        b = copy.deepcopy(a)
        b["id"], b["title"] = "independent", "renamed"
        self.assertEqual(m.synthesize(a)["jobs"], m.synthesize(b)["jobs"])

    def test_artin_inverse_and_negative_yang_baxter(self):
        m = engine()
        word = [1, 2, -1, 2, 1]
        self.assertEqual(m.artin(3, word + m.inverse_word(word)), [[1], [2], [3]])
        self.assertEqual(m.artin(3, [-1, -2, -1]), m.artin(3, [-2, -1, -2]))

    def test_bounded_search_is_unknown_not_obstruction(self):
        r = self.result(kind="braid", strands=["A"] * 3, mode=3, start=[1, 2, 1], goal=[2, 1, 2], max_steps=0)
        self.assertEqual(r["claims"]["status"], "unknown")
        self.assertTrue(r["claims"]["equivalent"])
        self.assertNotIn("obstruction", r["claims"])

    def test_one_strand_identity(self):
        r = self.result(kind="braid", strands=["A"], mode=3, start=[], goal=[], max_steps=0)
        self.assertEqual(len(r["states"]), 1)
        self.assertEqual(r["states"][0]["data"]["strands"][0]["points"], [[40, 0, 0], [40, 40, 0]])

    def test_boolean_braid_index_rejected(self):
        with self.assertRaises(ValueError):
            self.result(kind="braid", strands=["A"] * 2, mode=3, start=[True], goal=[], max_steps=1)

    def test_invalid_group_table_rejected(self):
        with self.assertRaises(ValueError):
            self.result(kind="cochain", table=[[0, 1], [1, 1]], omega=["1"] * 8, probe=[1] * 4)

    def test_non_normalized_cochain_rejected(self):
        with self.assertRaises(ValueError):
            self.result(kind="cochain", table=[[0, 1], [1, 0]], omega=["2"] + ["1"] * 7, probe=[1] * 4)

    def test_same_lane_cannot_interchange(self):
        r = self.result(kind="planar", types=["A", "B", "C"], generators={"f": {"in": ["A"], "out": ["B"]}, "g": {"in": ["B"], "out": ["C"]}}, lanes=["A"], events=[{"id": "f1", "gen": "f", "lane": 0}, {"id": "g1", "gen": "g", "lane": 0}])
        self.assertEqual(len(r["states"]), 1)
        self.assertEqual(r["moves"], [])

    def test_equal_targets_retain_distinct_actions(self):
        r = self.result(kind="rewrite", alphabet=["a"], rules=[{"id": "r", "lhs": ["a", "a"], "rhs": ["a"]}], start=["a"] * 3)
        alternatives = r["d2"][0]["targets"]
        self.assertEqual(len(alternatives), 2)
        self.assertEqual(alternatives[0]["target"], alternatives[1]["target"])
        self.assertNotEqual(alternatives[0]["move"], alternatives[1]["move"])
        self.assertNotEqual(alternatives[0]["anchor"], alternatives[1]["anchor"])

    def test_empty_word_target_has_identity_wire(self):
        r = self.result(kind="rewrite", alphabet=["a"], rules=[{"id": "erase", "lhs": ["a"], "rhs": []}], start=["a"])
        data = r["states"][-1]["data"]
        self.assertEqual(data["boxes"], [])
        self.assertEqual(data["wires"], [{"type": "A", "points": [[100, 0], [100, 60]]}])

    def test_fresh_certificates_bind_exact_request(self):
        import hashlib
        m = engine()
        req = request({"kind": "scalars", "labels": ["left", "right"]})
        cert = m.synthesize(req)
        expected = hashlib.sha256(json.dumps(req, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
        self.assertEqual(cert["request_sha256"], expected)


if __name__ == "__main__":
    unittest.main()
