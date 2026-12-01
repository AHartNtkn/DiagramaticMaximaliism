import copy
import importlib.util
import itertools
import json
from pathlib import Path
import random
import unittest

ROOT=Path(__file__).resolve().parents[1]
def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/(name+".py"))
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

synth=load("synthesizer")
check=load("checker")

def fixture(name):
    return json.loads((ROOT/"examples"/(name+".json")).read_text())

def chain(n):
    return {"kind":"poset","labels":[str(i) for i in range(n)],
            "leq":[[i<=j for j in range(n)] for i in range(n)]}

def diagram(objects,arrows,**obligations):
    return dict(schema="Q77/1",id="general",title="Independent profile exercise",
                objects=objects,arrows=arrows,**obligations)

class GeneralTests(unittest.TestCase):
    def verified(self,spec):
        c=synth.synthesize(spec)
        check.verify(spec,c)
        return c

    def test_smallest_affine_collision_is_sharp(self):
        s=diagram({"A":chain(3),"B":chain(2)},{"f":{"source":"A","target":"B","map":[0,0,1]}},
                  dimension_claims=[{"id":"d","kind":"affine_collision","arrow":"f"}])
        d=self.verified(s)["dimensions"][0]
        self.assertEqual((d["lower"],d["upper"],d["optimal"]),(2,2,True))

    def test_all_100_composites_of_monotone_three_chain_maps(self):
        maps=[list(x) for x in itertools.combinations_with_replacement(range(3),3)]
        self.assertEqual(len(maps),10)
        for f,g in itertools.product(maps,repeat=2):
            with self.subTest(f=f,g=g):
                s=diagram({"A":chain(3)},
                    {"f":{"source":"A","target":"A","map":f},
                     "g":{"source":"A","target":"A","map":g},
                     "h":{"source":"A","target":"A","map":[g[f[i]] for i in range(3)]}},
                    equations=[{"id":"functor","source":"A","left":["f","g"],"right":["h"]}])
                self.assertTrue(self.verified(s)["equations"][0]["valid"])

    def test_nonchain_poset_galois_connection(self):
        b={"kind":"poset","labels":["empty","a","b","ab"],
           "leq":[[(i&j)==i for j in range(4)] for i in range(4)]}
        s=diagram({"B":b,"C":chain(2)},
          {"L":{"source":"B","target":"C","map":[0,1,1,1]},
           "R":{"source":"C","target":"B","map":[0,3]}},
          adjunctions=[{"id":"adj","left":"L","right":"R"}])
        c=self.verified(s)
        self.assertEqual(c["objects"]["B"]["dimension"],4)
        self.assertEqual(c["adjunctions"][0]["closure"],[0,3,3,3])

    def test_empty_coordinate_sets_and_constant_order_maps(self):
        s=diagram({"T":chain(1),"C":chain(2)},
          {"up":{"source":"T","target":"C","map":[1]},
           "down":{"source":"C","target":"T","map":[0,0]}},
          equations=[{"id":"id","source":"T","left":["up","down"],"right":[]}])
        c=self.verified(s)
        self.assertEqual(c["objects"]["T"]["points"],[[]])
        self.assertEqual(c["arrows"]["up"]["matrix"],[[]])
        self.assertEqual(c["arrows"]["up"]["offset"],[1])

    def test_polytope_zero_dimension_composition(self):
        s=diagram({"T":{"kind":"polytope","vertices":[[9,4]]},
                   "I":{"kind":"polytope","vertices":[[0],[1]]}},
          {"up":{"source":"T","target":"I","images":[["1/2"]]},
           "down":{"source":"I","target":"T","images":[[9,4],[9,4]]}},
          equations=[{"id":"id","source":"T","left":["up","down"],"right":[]}])
        c=self.verified(s)
        self.assertEqual(c["objects"]["T"]["dimension"],0)
        self.assertEqual(c["arrows"]["up"]["offset"],["1/2"])

    def test_polytope_intrinsic_affine_normalization(self):
        s=diagram({"A":{"kind":"polytope","vertices":[[2,3],[4,5]]},
                   "B":{"kind":"polytope","vertices":[[7],[11]]}},
          {"f":{"source":"A","target":"B","images":[[8],[10]]}})
        c=self.verified(s)
        self.assertEqual(c["objects"]["A"]["points"],[[0],[1]])
        self.assertEqual(c["arrows"]["f"]["matrix"],[["1/2"]])
        self.assertEqual(c["arrows"]["f"]["offset"],["1/4"])

    def test_polytope_redundant_generator_is_not_a_new_state(self):
        s=diagram({"A":{"kind":"polytope","vertices":[[2],[6],[4]]}},
          {"f":{"source":"A","target":"A","images":[[6],[2],[4]]}},
          equations=[{"id":"reflection","source":"A","left":["f","f"],"right":[]}])
        c=self.verified(s)
        self.assertEqual(c["objects"]["A"]["points"],[[0],[1],["1/2"]])
        self.assertEqual(c["objects"]["A"]["dimension"],1)

    def test_nonaffine_prescription_is_rejected(self):
        s=fixture("world3")
        s["arrows"]["p"]["images"][3]=[0,0]
        with self.assertRaisesRegex(ValueError,"affine dependence"):
            synth.synthesize(s)

    def test_outside_hull_is_rejected(self):
        s=fixture("world3")
        s["arrows"]["p"]["images"][0]=[-1,0]
        with self.assertRaisesRegex(ValueError,"outside target hull"):
            synth.synthesize(s)

    def test_affine_normalization_does_not_change_pullback_verdict(self):
        s=fixture("world3")
        # Inject each original affine space into a higher-dimensional one.
        def embed(v):
            return [2*x+3 for x in v]+[sum(v)+7]
        for o in s["objects"].values():
            o["vertices"]=[embed(v) for v in o["vertices"]]
        for a in s["arrows"].values():
            a["images"]=[embed(v) for v in a["images"]]
        c=self.verified(s)
        self.assertTrue(c["pullbacks"][0]["valid"])
        self.assertEqual(c["objects"]["P"]["dimension"],3)

    def test_group_and_ring_relabeling_preserves_all_obligations(self):
        s=fixture("world1")
        perms={}
        rng=random.Random(77)
        for name,o in s["objects"].items():
            n=len(o["labels"])
            p=list(range(n)); rng.shuffle(p)
            perms[name]=p
            for key in ("add","multiply"):
                if key not in o:
                    continue
                old=o[key]; new=[[0]*n for _ in range(n)]
                for a in range(n):
                    for b in range(n):
                        new[p[a]][p[b]]=p[old[a][b]]
                o[key]=new
            o["labels"]=["opaque_"+str(i) for i in range(n)]
            o["zero"]=p[o["zero"]]
            if "one" in o:
                o["one"]=p[o["one"]]
        for a in s["arrows"].values():
            p=perms[a["source"]]; q=perms[a["target"]]; f=a["map"]
            new=[0]*len(f)
            for i,y in enumerate(f):
                new[p[i]]=q[y]
            a["map"]=new
        c=self.verified(s)
        self.assertEqual(c["status"],"realized")
        self.assertFalse(c["exact_sequences"][1]["split"])

    def test_nonexact_homomorphism_sequence_is_certified_obstructed(self):
        s=fixture("world1")
        s["arrows"]["i_twist"]["map"]=[0,0]
        c=self.verified(s)
        e=c["exact_sequences"][1]
        self.assertFalse(e["valid"])
        self.assertFalse(e["injective"])
        self.assertIsNone(e["split"])
        self.assertEqual(c["status"],"obstructed")

    def test_wrong_cyclic_medium_has_no_isomorphism(self):
        s=fixture("world1")
        s["objects"]["N"]["moduli"]=[2,2]
        with self.assertRaisesRegex(ValueError,"no exact isomorphism"):
            synth.synthesize(s)

    def test_nonhomomorphic_transversal_is_not_an_arrow(self):
        s=fixture("world1")
        s["arrows"]["forged"]={"source":"Q","target":"N","map":[0,1]}
        with self.assertRaisesRegex(ValueError,"preserve addition"):
            synth.synthesize(s)

    def test_ring_unit_is_not_optional(self):
        s=fixture("world1")
        s["arrows"]["crt"]["map"]=[0]*6
        with self.assertRaisesRegex(ValueError,"preserve unit"):
            synth.synthesize(s)

    def test_nonmonotone_map_is_rejected(self):
        s=fixture("world2_adjunction")
        s["arrows"]["L"]["map"]=[0,2,1,3]
        with self.assertRaisesRegex(ValueError,"not monotone"):
            synth.synthesize(s)

    def test_float_is_rejected(self):
        s=fixture("world3")
        s["objects"]["A"]["vertices"][0][0]=0.0
        with self.assertRaises(ValueError):
            synth.synthesize(s)

    def test_unreduced_rational_is_rejected_by_synthesis(self):
        s=fixture("world3")
        s["objects"]["C"]["vertices"][1][0]="2/2"
        with self.assertRaises(ValueError):
            synth.synthesize(s)

    def test_checker_rejects_repeated_labels_even_with_rebound_hash(self):
        for name,obj in (("world1","K"),("world2_adjunction","P")):
            s=fixture(name)
            c=synth.synthesize(s)
            s["objects"][obj]["labels"][1]=s["objects"][obj]["labels"][0]
            c["input_sha256"]=synth.digest(s)
            with self.subTest(kind=s["objects"][obj]["kind"]):
                with self.assertRaises(ValueError):
                    check.verify(s,c)

    def test_empty_poset_is_rejected(self):
        s=diagram({"A":{"kind":"poset","labels":[],"leq":[]}}, {})
        with self.assertRaises(ValueError):
            synth.synthesize(s)

    def test_poset_labels_must_be_an_array(self):
        s=fixture("world2_inflation")
        s["objects"]["C4"]["labels"]="0123"
        with self.assertRaises(ValueError):
            synth.synthesize(s)

    def test_paths_must_be_arrays(self):
        s=fixture("world2_inflation")
        s["equations"]=[{"id":"id","source":"C4","left":"","right":[]}]
        with self.assertRaises(ValueError):
            synth.synthesize(s)

    def test_threshold_arrow_family_must_be_an_array(self):
        s=diagram({"A":chain(2)}, {"f":{"source":"A","target":"A","map":[0,1]}},
          dimension_claims=[{"id":"d","kind":"threshold_family","source":"A","arrows":"f"}])
        with self.assertRaises(ValueError):
            synth.synthesize(s)

    def test_malformed_order_is_rejected(self):
        s=fixture("world2_adjunction")
        s["objects"]["P"]["leq"][3][0]=True
        with self.assertRaises(ValueError):
            synth.synthesize(s)

    def test_unknown_dimension_claim_is_not_accepted(self):
        s=fixture("world2_inflation")
        s["dimension_claims"][0]["kind"]="trust_me"
        with self.assertRaises(ValueError):
            synth.synthesize(s)

    def test_order_envelope_is_not_an_unconstrained_cube(self):
        s=fixture("world2_adjunction")
        c=self.verified(s)
        # Verify the unit on every 0/1 vector satisfying the inclusion envelope.
        p=c["objects"]["P"]; ups=[set(u) for u in p["upsets"]]
        la=c["arrows"]["L"]; ra=c["arrows"]["R"]
        accepted=0; cube_counterexample=False
        for bits in itertools.product((0,1),repeat=p["dimension"]):
            l=synth.evaluate(la["matrix"],la["offset"],bits)
            rl=synth.evaluate(ra["matrix"],ra["offset"],l)
            good=all(bits[i]<=bits[j] for i,u in enumerate(ups) for j,v in enumerate(ups) if u<=v)
            unit=all(a<=b for a,b in zip(bits,rl))
            if good:
                self.assertTrue(unit); accepted+=1
            elif not unit:
                cube_counterexample=True
        self.assertGreater(accepted,0)
        self.assertTrue(cube_counterexample)

if __name__=="__main__":
    unittest.main()

