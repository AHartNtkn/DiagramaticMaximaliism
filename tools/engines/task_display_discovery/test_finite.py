"""Check finite discovery bounds and the public certificate contract."""
import copy
import io
import json
import unittest

import finite_check
import finite_synth


def task(states, queries, updates, bits, reads, edit_reads, writes):
    return {"states": states, "queries": queries, "updates": updates,
            "budget": {"bits": bits, "query_reads": reads, "update_reads": edit_reads,
                       "update_writes": writes}}


class FiniteDiscoveryTests(unittest.TestCase):
    def test_flip_requires_a_read_even_with_many_writes(self):
        subject = task(["a", "b"], {"read": [1, True]}, {"flip": [1, 0]}, 1, 1, 0, 2000)
        result = finite_synth.synthesize(subject)
        self.assertEqual(finite_check.verify(subject, result)["interpretations"], 2)
        self.assertEqual(result["status"], "infeasible")
        altered = copy.deepcopy(result)
        altered["refutations"].pop()
        with self.assertRaisesRegex(ValueError, "missing admissible"):
            finite_check.verify(subject, altered)
        bad = copy.deepcopy(result)
        bad["refutations"][0]["proof"]["nodes"].append({"pairs": [], "reads": 1, "writes": 0, "actions": []})
        with self.assertRaisesRegex(ValueError, "unreachable"):
            finite_check.verify(subject, bad)

    def test_ignoring_a_state_dependent_channel_would_change_the_verdict(self):
        subject = task(["a", "b"], {"read": [1, True]}, {}, 1, 0, 0, 0)
        self.assertEqual(finite_synth.synthesize(subject)["status"], "infeasible")
        subject["budget"]["query_reads"] = 1
        result = finite_synth.synthesize(subject)
        self.assertEqual(finite_check.verify(subject, result)["status"], "verified_feasible")
        subject["queries"]["read"] = [True, 1]
        with self.assertRaisesRegex(ValueError, "bound"):
            finite_check.verify(subject, result)

    def test_one_blind_write_can_reset_three_states_using_two_codes_for_the_target(self):
        # A single constant bit write has at most two preimages per output word.
        # Resetting three states therefore needs more than one allowed target code.
        subject = task(["a", "b", "c"], {"was_b": [False, True, False]},
                       {"reset": [2, 2, 2]}, 2, 2, 0, 1)
        result = finite_synth.synthesize(subject)
        self.assertEqual(result["status"], "feasible")
        self.assertEqual(result["decoder"].count(2), 2)
        self.assertEqual(finite_check.verify(subject, result)["checked_source_cases"], 8)

    def test_program_grammar_even_on_unused_physical_state(self):
        subject = task(["only"], {"name": ["ok"]}, {}, 1, 1, 0, 0)
        result = finite_synth.synthesize(subject)
        branch = [["return", "ok"], ["return", "ok"]]
        branch[result["decoder"].index(-1)] = ["unknown"]
        result["programs"]["query"]["name"] = ["read", 0, *branch]
        with self.assertRaisesRegex(ValueError, "invalid instruction"):
            finite_check.verify(subject, result)

    def test_refutations_do_not_alias_booleans_and_integer_labels(self):
        subject = task(["a", "b"], {"name": [0, 1]}, {}, 1, 0, 0, 0)
        result = finite_synth.synthesize(subject)
        result["refutations"][0]["proof"]["nodes"][0]["pairs"][0][0] = False
        with self.assertRaisesRegex(ValueError, "pair"):
            finite_check.verify(subject, result)
        capacity = task(["a", "b"], {}, {}, 0, 0, 0, 0)
        certificate = finite_synth.synthesize(capacity)
        certificate["configurations"] = True
        with self.assertRaisesRegex(ValueError, "capacity"):
            finite_check.verify(capacity, certificate)

    def test_subject_tables_are_arrays_and_resources_are_exhaustive(self):
        subject = task(["A", "B"], {"q": ["0", "1"]}, {}, 1, 1, 0, 0)
        for bad in (dict(subject, states="AB"), dict(subject, queries={"q": "01"}),
                    dict(subject, budget=dict(subject["budget"], layout_bits=0))):
            with self.assertRaises(ValueError):
                finite_synth.synthesize(bad)

    def test_normalization_does_not_build_a_tree_at_unused_depth(self):
        subject = task(["a", "b"], {"read": [0, 1]}, {"flip": [1, 0]}, 11, 1, 2000, 1)
        result = finite_synth.synthesize(subject)
        output = io.StringIO()
        json.dump(result, output)
        self.assertEqual(finite_check.verify(subject, json.loads(output.getvalue()))["status"], "verified_feasible")
        self.assertEqual(next(finite_check.all_decoders(1, 1500)), (-1,) * 1499 + (0,))


if __name__ == "__main__":
    unittest.main()
