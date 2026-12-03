"""Check language recognition, source witnesses, and minimum-state budgets."""
import copy
import itertools
import unittest

from automaton_check import verify
from automaton_synth import synthesize


class MonitorTests(unittest.TestCase):
    def test_runs_of_one_letter_require_a_state_for_each_unbroken_length(self):
        for bound in range(1, 8):
            spec = {"alphabet": ["b", "a"], "forbidden": ["a" * bound], "state_budget": bound}
            monitor = synthesize(spec)
            result = verify(spec, monitor)
            self.assertEqual(result["minimum_states"], bound + 1)
            self.assertFalse(result["budget_feasible"])
            self.assertTrue(verify({**spec, "state_budget": bound + 1}, monitor)["budget_feasible"])

    def test_overlap_agrees_with_direct_word_membership(self):
        spec = {"alphabet": ["x", "y"], "forbidden": ["xyx", "yy", "xxyy"]}
        monitor = synthesize(spec)
        verify(spec, monitor)
        for size in range(9):
            for word in itertools.product(spec["alphabet"], repeat=size):
                state = monitor["start"]
                for letter in word:
                    state = monitor["transition"][state][spec["alphabet"].index(letter)]
                expected = not any(factor in "".join(word) for factor in spec["forbidden"])
                self.assertEqual(monitor["accepting"][state], expected, word)

    def test_new_description_is_checked_by_meaning(self):
        brief = {"alphabet": ["a", "b"], "forbidden": ["ba"]}
        monitor = synthesize(brief)
        self.assertEqual(verify({**brief, "forbidden": ["aba", "ba", "baa"]}, monitor)["minimum_states"], 3)
        with self.assertRaisesRegex(ValueError, "disagrees"):
            verify({**brief, "forbidden": ["ab"]}, monitor)

    def test_empty_language_and_empty_alphabet(self):
        for alphabet in ([], ["a"]):
            for forbidden in ([], [""]):
                spec = {"alphabet": alphabet, "forbidden": forbidden}
                monitor = synthesize(spec)
                self.assertEqual(verify(spec, monitor)["minimum_states"], 1)
                self.assertEqual(monitor["accepting"], [not forbidden])

    def test_uncertified_pair_and_incorrect_size_are_rejected(self):
        brief = {"alphabet": ["a", "b"], "forbidden": ["ab"]}
        monitor = synthesize(brief)
        broken = copy.deepcopy(monitor)
        broken["distinguishing_suffixes"].pop()
        with self.assertRaisesRegex(ValueError, "minimality"):
            verify(brief, broken)
        broken = synthesize({"alphabet": [], "forbidden": []})
        broken["minimum_states"] = True
        with self.assertRaises(ValueError):
            verify({"alphabet": [], "forbidden": []}, broken)

    def test_budget_and_input_are_not_silently_ignored(self):
        brief = {"alphabet": ["a"], "forbidden": [], "state_budget": 1}
        monitor = synthesize(brief)
        with self.assertRaises(ValueError):
            verify(brief, monitor, 0)
        for change in ({"state_budget": False}, {"forbidden": ["b"]}, {"edits": ["undo"]}):
            malformed = {**brief, **change}
            with self.assertRaises(ValueError):
                synthesize(malformed)
            with self.assertRaises(ValueError):
                verify(malformed, monitor)


if __name__ == "__main__":
    unittest.main()
