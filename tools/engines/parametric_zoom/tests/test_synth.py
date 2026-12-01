"""Semantic tests for Q68 synthesis; no expected table copied from synthesis."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SynthesisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = importlib.util.spec_from_file_location("q68_synth", ROOT / "synth.py")
        cls.synth = None
        if cls.spec is not None and (ROOT / "synth.py").exists():
            cls.synth = importlib.util.module_from_spec(cls.spec)
            cls.spec.loader.exec_module(cls.synth)

    def module(self):
        self.assertIsNotNone(self.synth, "complete synthesis implementation is required")
        return self.synth

    def test_cyclic_ring_operations(self):
        m = self.module().cyclic_ring(24)
        self.assertEqual(m["size"], 24)
        self.assertEqual(m["ops"]["mul"]["table"][6 * 24 + 4], 0)
        self.assertEqual(m["ops"]["add"]["table"][23 * 24 + 2], 1)

    def test_symmetric_group_is_noncommutative(self):
        m = self.module().symmetric_group(4)
        n = m["size"]
        self.assertEqual(n, 24)
        table = m["ops"]["mul"]["table"]
        self.assertTrue(any(table[a*n+b] != table[b*n+a] for a in range(n) for b in range(n)))

    def test_s4_hierarchy_discovers_v4(self):
        h = self.module().synthesize("s4", "group", self.module().symmetric_group(4))
        self.assertEqual([x["size"] for x in h["levels"]][:3], [24, 6, 2])
        self.assertEqual(sorted(len(x) for x in h["levels"][1]["members"]), [4]*6)

    def test_ring_hierarchy_and_crt_are_discovered(self):
        s = self.module()
        for n, factor_sizes in [(24,[3,8]),(36,[4,9])]:
            h = s.synthesize("r"+str(n), "ring", s.cyclic_ring(n))
            self.assertEqual(h["levels"][0]["size"], n)
            self.assertLess(h["levels"][-1]["size"], n)
            self.assertEqual(sorted(f["size"] for f in h["factorization"]["factors"]), factor_sizes)

    def test_finite_circle_has_four_point_core(self):
        s = self.module()
        h = s.synthesize("circle", "poset", s.finite_circle(20))
        self.assertEqual(h["levels"][0]["size"],20)
        self.assertEqual(h["levels"][-1]["size"],4)
        leq = h["levels"][-1]["leq"]
        self.assertEqual(sum(sum(row) for row in leq),8)

    def test_lts_hierarchy_preserves_observations(self):
        s = self.module()
        h = s.synthesize("lanes", "lts", s.modular_lts(5,6))
        self.assertEqual(h["levels"][0]["size"],30)
        self.assertEqual(h["levels"][-1]["size"],12)
        for level, step in zip(h["levels"], h["steps"]):
            for a in range(level["size"]):
                for b in range(level["size"]):
                    if step["map"][a] == step["map"][b]:
                        self.assertEqual(level["observations"][a],level["observations"][b])

    def test_refinement_exhibits_spurious_and_eliminated_trace(self):
        s = self.module()
        r = s.refinement_example(s.modular_lts(5,6))
        self.assertTrue(r["coarse_reachable"])
        self.assertFalse(r["fine_reachable"])
        self.assertFalse(r["refined_reachable"])
        self.assertEqual(r["concrete_endpoints"],[])

    def test_relabeling_does_not_change_quotient_sizes(self):
        s = self.module()
        base = s.symmetric_group(4)
        perm = [(7*i+3)%24 for i in range(24)]
        renamed = s.relabel(base,"group",perm)
        h = s.synthesize("permuted", "group", renamed)
        self.assertEqual([x["size"] for x in h["levels"]][:3],[24,6,2])

    def test_development_bundle_passes_independent_checker(self):
        s = self.module()
        data = s.development_bundle()
        proc = subprocess.run([sys.executable,"-I",str(ROOT/"checker.py"),"-"],
                              input=json.dumps(data),text=True,capture_output=True)
        self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)

    def test_warrant_separates_quotient_from_source_equality(self):
        s=self.module()
        self.assertTrue(hasattr(s,"pair_warrant"),"finite cue certificates must be computed")
        h=s.synthesize("s4","group",s.symmetric_group(4))
        q=h["steps"][0]["map"]
        a,b=next((a,b) for a in range(len(q)) for b in range(a+1,len(q)) if q[a]==q[b])
        coarse=s.pair_warrant(h,0,"coarse_equality",[a,b])
        fine=s.pair_warrant(h,0,"fine_equality",[a,a])
        self.assertEqual(coarse["classes"][0],"Discriminative")
        self.assertEqual(fine["classes"][0],"Incidental")
        self.assertEqual(fine["semantic_bridge"],[False,True])

    def test_all_original_indices_have_bounded_zoom_addresses(self):
        s=self.module()
        self.assertTrue(hasattr(s,"zoom_actions"),"indexed navigation is required")
        oracle_spec=importlib.util.spec_from_file_location("q68_test_oracle",ROOT/"viewer_oracle.py")
        oracle=importlib.util.module_from_spec(oracle_spec);oracle_spec.loader.exec_module(oracle)
        bundle=s.development_bundle()
        for h in bundle["hierarchies"]:
            for index in range(h["levels"][0]["size"]):
                actions=s.zoom_actions(h,index)
                self.assertEqual(len(actions)-1,len(h["steps"]))
                state=oracle.oracle_state(bundle,actions)
                self.assertEqual(state["level"],0)
                self.assertIn(index,state["scope"])

    def test_fine_queries_cross_fiber_boundaries(self):
        s=self.module()
        self.assertTrue(hasattr(s,"fine_query"),"exact source query API is required")
        h=s.synthesize("ring24","ring",s.cyclic_ring(24))
        result=s.fine_query(h,{"operation":"mul","arguments":[6,4]})
        self.assertEqual(result["value"],0)
        self.assertEqual(result["source_indices"],[6,4])
        self.assertEqual(len(result["addresses"]),2)
        p=s.synthesize("circle","poset",s.finite_circle(20))
        self.assertTrue(s.fine_query(p,{"relation":"leq","arguments":[0,19]})["value"])
        l=s.synthesize("workflow","lts",s.modular_lts(5,6))
        self.assertFalse(s.fine_query(l,{"relation":"reachable","arguments":[0,29]})["value"])
        self.assertTrue(s.fine_query(l,{"relation":"edge","action":"next","arguments":[0,1]})["value"])

    def test_verification_resource_is_separate_from_minimum_native_tier(self):
        s=self.module()
        ledger=s.producer_ledger("group",s.cyclic_group(2))
        self.assertIn("verification_tier",ledger)
        self.assertNotIn("native_tier",ledger)
        self.assertEqual(ledger["verification_tier"],"E")
        self.assertEqual(ledger["native_membership_tier"],"A")

    def test_crt_factors_have_checked_prime_power_towers(self):
        s=self.module();bundle=s.development_bundle()
        hs={h["id"]:h for h in bundle["hierarchies"]}
        for name in ("ring24","ring36"):
            factorization=hs[name]["factorization"]
            self.assertIn("hierarchy_ids",factorization)
            for factor,identifier in zip(factorization["factors"],factorization["hierarchy_ids"]):
                tower=hs[identifier]
                self.assertEqual(tower["levels"][0]["ops"],factor["ops"])
                self.assertEqual(tower["levels"][-1]["size"],1)
                self.assertGreater(len(tower["levels"]),1)


if __name__ == "__main__":
    unittest.main()
