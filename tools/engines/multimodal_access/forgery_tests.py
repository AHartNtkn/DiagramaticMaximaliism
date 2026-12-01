"""Adversarial certificate rejection through isolated standalone subprocesses."""
import ast
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent


class ForgeryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix="q88-independent-")
        cls.work=Path(cls.temp.name)
        (cls.work/"checker.py").write_bytes((ROOT/"checker.py").read_bytes())
        cls.names=["world1_boolean_lattice","world2_colored_triangle","world3_diamond_proofs"]
        cls.specs=[json.loads((ROOT/"worlds"/(n+".json")).read_text()) for n in cls.names]
        cls.certs=[json.loads((ROOT/"certificates"/(n+".json")).read_text()) for n in cls.names]
        cls.env=dict(os.environ,PYTHONPATH=str(cls.work))
        (cls.work/"fractions.py").write_text('raise RuntimeError("sibling import attempted")\n')

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def run_case(self,world,mutate=None):
        cert=copy.deepcopy(self.certs[world])
        if mutate: mutate(cert)
        (self.work/"subject.json").write_text(json.dumps(self.specs[world]))
        (self.work/"certificate.json").write_text(json.dumps(cert))
        return subprocess.run([sys.executable,"-I",str(self.work/"checker.py"),
            str(self.work/"subject.json"),str(self.work/"certificate.json")],cwd=self.work,
            env=self.env,text=True,capture_output=True,timeout=30)

    def reject(self,world,mutate):
        r=self.run_case(world,mutate)
        self.assertNotEqual(r.returncode,0,"forged certificate accepted: "+r.stdout)
        self.assertNotIn("Traceback",r.stderr,"rejection must be controlled, not a runtime crash")

    def test_clean_room_isolated_acceptance(self):
        for i in range(3):
            r=self.run_case(i); self.assertEqual(r.returncode,0,r.stdout+r.stderr)
            self.assertEqual(json.loads(r.stdout)["producer_modules_imported"],[])

    def test_checker_imports_only_stdlib(self):
        tree=ast.parse((ROOT/"checker.py").read_text())
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                for a in node.names: self.assertIn(a.name.split(".")[0],sys.stdlib_module_names)
            elif isinstance(node,ast.ImportFrom):
                self.assertEqual(node.level,0); self.assertIn(node.module.split(".")[0],sys.stdlib_module_names)

    def test_forged_warrant_under_collapsed_channel(self):
        self.reject(1,lambda c:c["layouts"][0]["audits"]["hue/raw"].update(adequate=True,collisions=[]))

    def test_forged_projected_partition(self):
        self.reject(1,lambda c:c["layouts"][0]["audits"]["both/raw"].update(partition=[[i] for i in range(8)]))

    def test_forged_original_cue_recovery(self):
        self.reject(1,lambda c:c["layouts"][0]["audits"]["hue/repaired"]["claims"][0].update(sound=True,counterexample=None))

    def test_false_simultaneous_optimum(self):
        self.reject(0,lambda c:c["pareto"].update(simultaneous=["height_grid"]))

    def test_forged_pareto_front(self):
        self.reject(0,lambda c:c["pareto"].update(front=["height_grid"]))

    def test_forged_traversal_cost(self):
        def change(c):
            c["layouts"][0]["costs"]["seq"][0]=2
            c["layouts"][0]["vector"][1]=45
        self.reject(0,change)

    def test_forged_policy_leaf(self):
        self.reject(0,lambda c:c["layouts"][0]["policies"]["vis"].__setitem__(0,{"answer":True,"cost":0}))

    def test_forged_policy_probe(self):
        self.reject(0,lambda c:c["layouts"][0]["policies"]["vis"][0].update(probe="ref_shape"))

    def test_boolean_is_not_integer_cost(self):
        self.reject(0,lambda c:c["layouts"][0]["costs"]["vis"].__setitem__(0,True))

    def test_forged_redundancy_minimum(self):
        self.reject(1,lambda c:c["layouts"][0].update(repair=["shape_a"],minimal_repairs=[["shape_a"]]))

    def test_forged_shape_observation(self):
        self.reject(1,lambda c:c["layouts"][0]["scenes"]["repaired"][0]["a"].update(shape=1))

    def test_lossy_summary_claimed_bridge(self):
        self.reject(2,lambda c:c["layouts"][0]["bridge"][4].update(linear={"summary":[2,"t"]}))

    def test_dropped_witness_record(self):
        self.reject(2,lambda c:c["layouts"][0]["bridge"][4]["linear"]["children"][1]["children"].pop())

    def test_false_witness_activity_both_panes(self):
        def change(c):
            row=c["layouts"][0]["bridge"][4]
            row["visual"]["witnesses"][3]["active"]=False
            row["linear"]["children"][1]["children"][3]["fields"]["active"]=False
        self.reject(2,change)

    def test_broken_visual_linear_state_sync(self):
        self.reject(2,lambda c:c["layouts"][0]["bridge"][3]["linear"]["context"].update(state=4,values={"phase":2,"route":1}))

    def test_reordered_witness_incidence(self):
        self.reject(2,lambda c:c["layouts"][0]["bridge"][3]["linear"]["children"][1]["children"][2]["fields"]["incidence"].reverse())

    def test_forged_edit_target_both_panes(self):
        def change(c):
            row=c["layouts"][0]["bridge"][0]
            row["visual"]["actions"][0]["target"]=4
            row["linear"]["children"][2]["children"][0]["fields"]["target"]=4
        self.reject(2,change)

    def test_forged_lens_put(self):
        self.reject(2,lambda c:c["layouts"][0]["lens"]["put"][0].__setitem__(4,3))

    def test_colliding_action_anchors(self):
        def change(c):
            row=c["layouts"][0]["bridge"][0]
            a=row["visual"]["actions"][0]["anchor"]
            row["visual"]["actions"][1]["anchor"]=a
            row["linear"]["children"][2]["children"][1]["fields"]["anchor"]=a
        self.reject(2,change)

    def test_erased_summary_failure(self):
        self.reject(2,lambda c:c["summary"].update(collisions=[]))

    def test_forged_input_binding(self):
        self.reject(0,lambda c:c.update(subject_hash="0"*64))

    def test_duplicate_certificate_key(self):
        (self.work/"subject.json").write_text(json.dumps(self.specs[0]))
        text=json.dumps(self.certs[0]); text=text[:-1]+',"states":[]} '
        (self.work/"certificate.json").write_text(text)
        r=subprocess.run([sys.executable,"-I",str(self.work/"checker.py"),str(self.work/"subject.json"),
            str(self.work/"certificate.json")],capture_output=True,text=True,timeout=30)
        self.assertNotEqual(r.returncode,0)


if __name__=="__main__":
    unittest.main()
