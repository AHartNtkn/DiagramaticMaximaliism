import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]

class SynthesisTests(unittest.TestCase):
    def synth(self,name):
        proc=subprocess.run([sys.executable,"-I",str(ROOT/"synthesizer.py"),str(ROOT/"examples"/name)],capture_output=True,text=True)
        self.assertEqual(proc.returncode,0,proc.stderr+proc.stdout)
        return json.loads(proc.stdout)

    def test_split_and_carry_are_distinct(self):
        c=self.synth("world1.json")
        by={x["id"]:x for x in c["exact_sequences"]}
        self.assertTrue(by["split"]["split"])
        self.assertFalse(by["twisted"]["split"])
        self.assertEqual(by["twisted"]["cocycle"],[[0,0],[0,1]])
        self.assertTrue(by["twisted"]["twist_verified"])
        self.assertEqual(by["twisted"]["kernel"],[0,2])

    def test_crt_is_ring_isomorphism(self):
        c=self.synth("world1.json")
        self.assertEqual(c["status"],"realized")
        self.assertTrue(all(x["valid"] for x in c["equations"]))
        self.assertEqual(c["objects"]["R6"]["dimension"],1)
        self.assertEqual(c["objects"]["R23"]["dimension"],2)

    def test_sharp_dimension_inflation(self):
        c=self.synth("world2_inflation.json")
        d=c["dimensions"][0]
        self.assertEqual((d["individual_max"],d["lower"],d["upper"],d["optimal"]),(1,3,3,True))

    def test_adjunction_closure(self):
        c=self.synth("world2_adjunction.json")
        a=c["adjunctions"][0]
        self.assertTrue(a["valid"])
        self.assertEqual(a["closure"],[0,2,2,3])
        self.assertEqual(a["fixed_source"],[0,2,3])
        self.assertEqual(a["image_right"],a["fixed_source"])

    def test_bad_adjunction_witness(self):
        c=self.synth("world2_bad_adjunction.json")
        self.assertEqual(c["status"],"obstructed")
        self.assertEqual(c["adjunctions"][0]["witness"],{"x":2,"y":1,"left_leq":True,"right_leq":False})

    def test_whole_convex_pullback(self):
        c=self.synth("world3.json")
        self.assertEqual(c["status"],"realized")
        p=c["pullbacks"][0]
        self.assertTrue(p["valid"])
        self.assertEqual(p["comparison_rank"],3)
        self.assertEqual(len(p["fiber_generators"]),5)

    def test_commuting_cone_need_not_be_pullback(self):
        c=self.synth("world3_false_pullback.json")
        self.assertTrue(c["equations"][0]["valid"])
        self.assertFalse(c["pullbacks"][0]["injective"])
        self.assertEqual(c["status"],"obstructed")

    def test_noncommuting_affine_witness(self):
        c=self.synth("world3_noncommuting.json")
        self.assertEqual(c["status"],"obstructed")
        self.assertFalse(c["equations"][0]["valid"])
        self.assertNotEqual(c["equations"][0]["witness"]["left"],c["equations"][0]["witness"]["right"])

    def test_synthesis_output_deterministic(self):
        self.assertEqual(self.synth("world1.json"),self.synth("world1.json"))

if __name__=="__main__":
    unittest.main()

