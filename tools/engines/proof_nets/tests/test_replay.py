"""Replay must certify the submitted subjects, not merely some valid evidence."""
import copy
import unittest

import run_all


class ReplayBindingTests(unittest.TestCase):
    def test_exact_subject_and_comparison_binding(self):
        entry = {"name": "fresh", "kind": "mll", "input": {"count": 1}}
        specification = {"schema": "q65-input-v1", "inputs": [entry], "comparisons": []}
        evidence = {"schema": "q65-v1", "records": [dict(copy.deepcopy(entry), certificate={})], "comparisons": []}
        self.assertTrue(run_all.bind_subjects(specification, evidence)["ok"])
        for key, value in (("name", "stale"), ("kind", "sharing"), ("input", {"count": True})):
            altered = copy.deepcopy(evidence)
            altered["records"][0][key] = value
            with self.assertRaises(ValueError):
                run_all.bind_subjects(specification, altered)
        evidence["comparisons"] = [{"false_claim": True}]
        with self.assertRaises(ValueError):
            run_all.bind_subjects(specification, evidence)


if __name__ == "__main__":
    unittest.main()
