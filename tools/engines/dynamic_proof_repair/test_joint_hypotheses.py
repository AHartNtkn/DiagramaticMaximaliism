"""A stronger premise can reduce axiom support at the cost of losing states."""
import copy
import unittest

import checker
import engine


class JointHypothesisTests(unittest.TestCase):
    def test_domain_and_support_tradeoff(self):
        t = ["var", "t"]
        spec = {
            "schema": "q115-v1", "parameters": ["t"],
            "base_domain": ["and", ["ge", t, -2], ["le", t, 2]],
            "axioms": {"nonnegative": ["ge", t, 0]},
            "claim": True, "witness_condition": ["gt", ["var", "out"], 0],
            "constructors": {"read": {"args": [], "value": t}},
            "candidate": {"nodes": [{"op": "read", "args": []}]},
            "policies": [{"id": "base", "constructors": ["read"]}],
            "hypothesis_atoms": {"nonzero": ["ne", t, 0], "one_or_more": ["ge", t, 1]},
            "hypotheses": [{"id": h, "formula": ["atom", h]} for h in ("nonzero", "one_or_more")],
            "limits": {"max_nodes": 1, "max_branches": 0},
        }
        narrow = engine.solve(spec)
        self.assertEqual(narrow["r1_maximal"], ["nonzero"])
        self.assertEqual(len(narrow["frontier"]), 1)
        self.assertTrue(checker.check(spec, narrow)["claims_verified"])

        spec["r1_candidates"] = "all_successful"
        full = engine.solve(spec)
        self.assertEqual(full["r1_maximal"], narrow["r1_maximal"])
        self.assertEqual({(row["hypothesis"], tuple(row["axiom_support"])) for row in full["frontier"]},
                         {("nonzero", ("nonnegative",)), ("one_or_more", ())})
        self.assertTrue(checker.check(spec, full)["claims_verified"])
        incomplete = copy.deepcopy(full)
        incomplete["frontier"] = narrow["frontier"]
        self.assertFalse(checker.check(spec, incomplete)["claims_verified"])
