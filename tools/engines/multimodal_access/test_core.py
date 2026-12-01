"""Behavioral regressions: exact independently derived answers and malicious edits."""
import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent


class CompilerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ready=(ROOT/"compiler.py").exists()
        if cls.ready:
            spec=importlib.util.spec_from_file_location("q88_producer_test",ROOT/"compiler.py")
            cls.engine=importlib.util.module_from_spec(spec); spec.loader.exec_module(cls.engine)
            cls.specs=[json.loads(p.read_text()) for p in sorted((ROOT/"worlds").glob("world[123]_*.json"))]
            cls.certs=[cls.engine.compile_subject(s) for s in cls.specs]

    def setUp(self):
        self.assertTrue(self.ready,"The required compiler has not yet been implemented")

    def test_boolean_lattice_exact_vectors_and_unique_optima(self):
        c=self.certs[0]
        self.assertEqual([l["vector"] for l in c["layouts"]],[[7,46,12],[12,29,12]])
        self.assertEqual(c["pareto"]["front"],["height_grid","numeric_outline"])
        self.assertEqual(c["pareto"]["minimizers"]["vis"],["height_grid"])
        self.assertEqual(c["pareto"]["minimizers"]["seq"],["numeric_outline"])
        self.assertEqual(c["pareto"]["simultaneous"],[])

    def test_boolean_lattice_every_task_cost(self):
        a,b=self.certs[0]["layouts"]
        self.assertEqual(a["costs"]["vis"],[1,1,1,1,1,1,1])
        self.assertEqual(a["costs"]["seq"],[3,5,7,6,8,8,9])
        self.assertEqual(b["costs"]["seq"],[2,3,4,4,5,5,6])
        self.assertEqual(b["costs"]["vis"],[1,1,1,2,2,2,3])

    def test_minimum_redundant_channels(self):
        a,b=self.certs[0]["layouts"]
        self.assertEqual(a["repair"],["shape_a","shape_b","shape_c"])
        self.assertEqual(b["repair"],[])
        for l in self.certs[1]["layouts"]:
            self.assertEqual(l["repair"],["shape_a","shape_b","shape_c"])

    def test_hue_collapse_and_explicit_false_inference(self):
        l=self.certs[1]["layouts"][0]
        self.assertTrue(l["audits"]["full/raw"]["adequate"])
        self.assertFalse(l["audits"]["hue/raw"]["adequate"])
        self.assertEqual(l["audits"]["hue/raw"]["partition"],[list(range(8))])
        self.assertFalse(l["audits"]["hue/raw"]["claims"][0]["sound"])
        self.assertTrue(l["audits"]["both/repaired"]["adequate"])

    def test_grid_collapse_is_exact(self):
        l=self.certs[1]["layouts"][1]
        self.assertEqual(l["audits"]["grid/raw"]["partition"],[list(range(8))])
        self.assertFalse(l["audits"]["grid/raw"]["claims"][0]["sound"])

    def test_old_cue_is_not_revalidated_by_new_channel(self):
        l=self.certs[1]["layouts"][0]
        self.assertTrue(l["audits"]["hue/repaired"]["adequate"])
        self.assertFalse(l["audits"]["hue/repaired"]["claims"][0]["sound"])

    def test_diamond_equal_endpoints_distinct_witnesses(self):
        c=self.certs[2]
        self.assertEqual(len(c["states"]),5)
        self.assertIs(c["summary"].get("state_injective"),False)
        self.assertEqual(c["summary"].get("state_collisions"),[{"left":3,"right":4}])
        self.assertEqual(c["summary"]["collisions"],[{"left":3,"right":4,
            "tasks":["branch","left_proof","right_proof"],
            "witnesses":["prefix_left","prefix_right","proof_left","proof_right"]}])
        pair=c["layouts"][0]["bridge"]
        self.assertNotEqual(pair[3]["linear"],pair[4]["linear"])

    def test_every_bridge_roundtrip_and_legal_action(self):
        for c in self.certs:
            for l in c["layouts"]:
                for record in l["bridge"]:
                    self.assertEqual(self.engine.from_linear(record["linear"]),record["visual"])
                self.assertTrue(l["lens"]["actions_commute"])
                self.assertEqual(l["lens"]["put"],[list(range(len(c["states"])))]*len(c["states"]))

    def test_expression_types_and_exact_negative_floor(self):
        from fractions import Fraction
        self.assertFalse(self.engine.evaluate(["eq",True,1],{}))
        self.assertFalse(self.engine.evaluate(["eq","1/2",["rat",1,2]],{}))
        self.assertEqual(self.engine.semantic_json(Fraction(1,2)),{"rational":"1/2"})
        scene={"a":{"x":"-1/4","y":"1/4","hue":"red","number":None,"shape":0}}
        self.assertEqual(self.engine.project(scene,"both",Fraction(1)),
            {"a":{"x":"-1/1","y":"0/1","hue":"merged","number":None,"shape":0}})

    def test_branching_navigation_charges_scan(self):
        a={"root":"r","nodes":[{"id":"r","children":["a","b","c"]},
            {"id":"a","children":[]},{"id":"b","children":[]},{"id":"c","children":[]}],"entity_sites":{}}
        d=self.engine.distances(a)
        self.assertEqual(d["r"]["c"],3)
        self.assertEqual(d["c"]["r"],1)
        self.assertEqual(d["a"]["c"],2)

    def test_invalid_dangling_reference(self):
        s=copy.deepcopy(self.specs[0]); s["layouts"][0]["visual"][0]["entities"].append("missing")
        with self.assertRaises((ValueError,KeyError)): self.engine.compile_subject(s)

    def test_false_declared_law_rejected(self):
        s=copy.deepcopy(self.specs[0]); s["laws"].append({"id":"false","expr":False})
        with self.assertRaises(ValueError): self.engine.compile_subject(s)

    def test_illegal_update_rejected(self):
        s=copy.deepcopy(self.specs[0]); s["actions"][0]["updates"]={"a":7}
        with self.assertRaises(ValueError): self.engine.compile_subject(s)

    def test_missing_repair_rejected(self):
        s=copy.deepcopy(self.specs[1]); s["layouts"][0]["redundancy"]=[]
        with self.assertRaises(ValueError): self.engine.compile_subject(s)

    def test_duplicate_ids_rejected(self):
        s=copy.deepcopy(self.specs[0]); s["tasks"].append(s["tasks"][0])
        with self.assertRaises(ValueError): self.engine.compile_subject(s)

    def test_unknown_operation_rejected(self):
        s=copy.deepcopy(self.specs[0]); s["tasks"][0]["expr"]=["task_answer",0]
        with self.assertRaises(ValueError): self.engine.compile_subject(s)

    def test_zero_epsilon_rejected(self):
        s=copy.deepcopy(self.specs[0]); s["layouts"][0]["epsilon"]=0
        with self.assertRaises(ValueError): self.engine.compile_subject(s)

    def test_compilation_is_deterministic(self):
        self.assertEqual(self.engine.compile_subject(self.specs[0]),self.certs[0])

    def test_explicit_math_empirical_scope(self):
        self.assertIn("scope",self.certs[0])
        self.assertEqual(self.certs[0]["scope"]["empirical_claims"],[])
        self.assertEqual(self.certs[0]["scope"]["empirical_assumptions"],[])

    def test_points_have_no_incidence(self):
        s=copy.deepcopy(self.specs[0]); s["entities"][0]["incidence"]=["a"]
        with self.assertRaises(ValueError): self.engine.compile_subject(s)

    def test_labels_and_witness_kind_are_strings(self):
        for group in ("entities","witnesses","actions","tasks","layouts"):
            s=copy.deepcopy(self.specs[0]); s[group][0]["label"]=13
            with self.subTest(group=group),self.assertRaises(ValueError): self.engine.compile_subject(s)
        s=copy.deepcopy(self.specs[0]); s["witnesses"][0]["kind"]=None
        with self.assertRaises(ValueError): self.engine.compile_subject(s)

    def test_summary_and_selector_containers(self):
        for bad in ("abc",{"a":0,"b":0,"c":0}):
            s=copy.deepcopy(self.specs[0]); s["summary"]=bad
            with self.subTest(summary=bad),self.assertRaises(ValueError): self.engine.compile_subject(s)
            s=copy.deepcopy(self.specs[0]); s["layouts"][0]["visual"][0]["entities"]=bad
            with self.subTest(selectors=bad),self.assertRaises(ValueError): self.engine.compile_subject(s)

    def test_claim_constants_have_canonical_types(self):
        for bad in (1.0,{"unexpected":1},{"rational":"2/4"},{"rational":"2/1"}):
            s=copy.deepcopy(self.specs[0]); s["layouts"][0]["claims"][0]["answer"]=bad
            with self.subTest(value=bad),self.assertRaises(ValueError): self.engine.compile_subject(s)

    def test_rectangle_checks_both_bounds_before_membership(self):
        scene={"p":{"x":"-1/1","y":"0/1"},"lo":{"x":"0/1","y":"2/1"},"hi":{"x":"1/1","y":"1/1"}}
        with self.assertRaises(ValueError):
            self.engine.read_probe({"op":"in_rect","point":"p","low":"lo","high":"hi"},scene)

    def test_integral_rational_shape_is_supported(self):
        s=copy.deepcopy(self.specs[0]); s["layouts"][0]["attrs"]["ref"]["shape"]=["rat",2,1]
        self.assertEqual(self.engine.compile_subject(s)["layouts"][0]["scenes"]["raw"][0]["ref"]["shape"],2)

    def test_state_loss_can_exceed_task_or_witness_loss(self):
        s=copy.deepcopy(self.specs[0]); s["variables"].append({"name":"z","domain":[0,1]})
        s["summary"]=[["var",n] for n in ("a","b","c")]
        for a in s["actions"]: a["updates"]["z"]=0
        c=self.engine.compile_subject(s)
        self.assertIs(c["summary"].get("state_injective"),False)
        self.assertEqual(c["summary"]["state_collisions"],[{"left":i,"right":i+1} for i in range(0,16,2)])
        self.assertEqual(c["summary"]["collisions"],[])


if __name__=="__main__":
    unittest.main()
