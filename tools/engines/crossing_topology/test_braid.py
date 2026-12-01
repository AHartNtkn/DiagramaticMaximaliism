#!/usr/bin/env python3
"""Braid algebra, semantic-edit, closure, and forged-certificate tests."""

import copy
import itertools
import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest


BRAID_TEST_ROOT = Path(__file__).resolve().parent
BRAID_PRODUCER = runpy.run_path(str(BRAID_TEST_ROOT / "braid_generate.py"))
BRAID_VERIFIER = runpy.run_path(str(BRAID_TEST_ROOT / "braid_verify_fragment.py"))


class BraidExactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = BRAID_PRODUCER["braid_generate"]()

    def test_generated_report_replays(self):
        result = BRAID_VERIFIER["verify_braid"](self.data)
        self.assertEqual(result, {"examples": 10, "rewrites": 13, "rewrite_steps": 15,
                                  "semantic_crossing_probes": 27, "permutation_controls": 5,
                                  "closure_linking_controls": 5, "counterexamples": 4})

    def test_saved_report_matches_regeneration(self):
        saved = json.loads((BRAID_TEST_ROOT / "braid_data.json").read_text())
        self.assertEqual(saved, self.data)

    def test_isolated_checker_uses_no_sibling_imports(self):
        code = ("import json,runpy,sys; "
                "v=runpy.run_path(sys.argv[1]); "
                "r=v['verify_braid'](json.load(open(sys.argv[2]))); "
                "assert not any(k.endswith('braid_generate') for k in sys.modules); "
                "print(json.dumps(r,sort_keys=True))")
        proc = subprocess.run([sys.executable, "-I", "-c", code,
                               str(BRAID_TEST_ROOT / "braid_verify_fragment.py"),
                               str(BRAID_TEST_ROOT / "braid_data.json")], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["counterexamples"], 4)

    def test_independent_artin_algorithms_on_600_words(self):
        count = 0
        for n, maximum in ((3, 4), (4, 3)):
            alphabet = list(range(1, n)) + list(range(-1, -n, -1))
            for length in range(maximum + 1):
                for word in itertools.product(alphabet, repeat=length):
                    word = list(word)
                    self.assertEqual(BRAID_PRODUCER["braid_artin"](n, word), BRAID_VERIFIER["_br_action"](n, word))
                    count += 1
        self.assertEqual(count, 600)

    def test_independent_burau_algorithms_and_t_one(self):
        count = 0
        for n in (3, 4):
            alphabet = list(range(1, n)) + list(range(-1, -n, -1))
            for word in itertools.product(alphabet, repeat=3):
                word = list(word)
                matrix = BRAID_PRODUCER["braid_burau"](n, word)
                self.assertEqual(matrix, BRAID_VERIFIER["_br_burau"](n, word))
                perm = BRAID_PRODUCER["braid_permutation"](n, word)
                for column in range(n):
                    self.assertEqual([sum(matrix[row][column].values()) for row in range(n)],
                                     [int(row + 1 == perm[column]) for row in range(n)])
                count += 1
        self.assertEqual(count, 280)

    def test_generator_inverse_relations(self):
        for n in (3, 4):
            for i in range(1, n):
                for sign in (1, -1):
                    word = [sign * i, -sign * i]
                    self.assertEqual(BRAID_VERIFIER["_br_action"](n, word), [[j] for j in range(1, n + 1)])
                    self.assertEqual(BRAID_VERIFIER["_br_burau"](n, word), BRAID_VERIFIER["_br_burau"](n, []))

    def test_signed_R3_all_eight_patterns_in_context(self):
        for n in (3, 4):
            for i in range(1, n - 1):
                for signs in itertools.product((1, -1), repeat=3):
                    a, b, c = signs
                    prefix, suffix = [n - 1, -1], [1, -n + 1]
                    left = prefix + [a * i, b * (i + 1), c * i] + suffix
                    right = prefix + [c * (i + 1), b * i, a * (i + 1)] + suffix
                    valid = a == b or b == c
                    self.assertEqual(BRAID_VERIFIER["_br_action"](n, left) == BRAID_VERIFIER["_br_action"](n, right), valid)
                    self.assertEqual(BRAID_VERIFIER["_br_burau"](n, left) == BRAID_VERIFIER["_br_burau"](n, right), valid)

    def test_far_commutation_all_signs_with_context(self):
        for a, b in itertools.product((1, -1), repeat=2):
            left, right = [2, a, 3 * b, -2], [2, 3 * b, a, -2]
            self.assertEqual(BRAID_VERIFIER["_br_action"](4, left), BRAID_VERIFIER["_br_action"](4, right))
            self.assertEqual(BRAID_VERIFIER["_br_burau"](4, left), BRAID_VERIFIER["_br_burau"](4, right))

    def test_each_atomic_braid_edit_changes_writhe(self):
        for example in self.data["examples"]:
            word = example["word"]
            old = BRAID_VERIFIER["_br_writhe"](word)
            for k, a in enumerate(word):
                self.assertEqual(old - BRAID_VERIFIER["_br_writhe"](word[:k] + word[k + 1:]), 1 if a > 0 else -1)
                self.assertEqual(old - BRAID_VERIFIER["_br_writhe"](word[:k] + [-a] + word[k + 1:]), 2 if a > 0 else -2)

    def test_R2_batch_removal_and_each_singleton_sensitive(self):
        identity = BRAID_VERIFIER["_br_action"](3, [])
        self.assertEqual(BRAID_VERIFIER["_br_action"](3, [1, -1]), identity)
        for word in ([1], [-1], [1, 1], [-1, -1]):
            self.assertNotEqual(BRAID_VERIFIER["_br_action"](3, word), identity)

    def test_all_30_permutation_minima(self):
        count = 0
        for n in (3, 4):
            for perm in itertools.permutations(range(1, n + 1)):
                perm = list(perm)
                word = BRAID_PRODUCER["braid_shortest_permutation_word"](perm)
                self.assertEqual(BRAID_VERIFIER["_br_perm"](n, word), perm)
                self.assertEqual(len(word), BRAID_VERIFIER["_br_inv_count"](perm))
                count += 1
        self.assertEqual(count, 30)

    def test_symmetric_sign_is_incidental_but_swap_semantic(self):
        for record in self.data["permutation_controls"]:
            self.assertFalse(any(record["sign_flip_semantic"]))
            self.assertTrue(all(record["deletion_semantic"]))
        self.assertEqual(BRAID_VERIFIER["_br_perm"](4, [2, 2]), [1, 2, 3, 4])
        self.assertNotEqual(BRAID_VERIFIER["_br_action"](4, [2, 2]), [[1], [2], [3], [4]])

    def test_linking_requires_closure_cycles(self):
        hopf = BRAID_VERIFIER["_br_closure"](3, [1, 1])
        self.assertEqual(hopf, {"cycles": [[1], [2], [3]], "pairwise_linking": [[0, 1, 0], [1, 0, 0], [0, 0, 0]]})
        one_component = BRAID_VERIFIER["_br_closure"](3, [1, 2])
        self.assertEqual(one_component, {"cycles": [[1, 2, 3]], "pairwise_linking": [[0]]})

    def test_writhe_permutation_and_linking_are_incomplete(self):
        word = [1, 1, 2, 2, -1, -1, -2, -2]
        self.assertEqual(BRAID_VERIFIER["_br_writhe"](word), 0)
        self.assertEqual(BRAID_VERIFIER["_br_perm"](3, word), [1, 2, 3])
        self.assertEqual(BRAID_VERIFIER["_br_closure"](3, word), BRAID_VERIFIER["_br_closure"](3, []))
        self.assertNotEqual(BRAID_VERIFIER["_br_action"](3, word), [[1], [2], [3]])

    def test_commutator_minimum_exhaustively_certified(self):
        commutator = next(r for r in self.data["examples"] if r["id"] == "B3_pure_commutator")
        bounds = commutator["crossing_bounds"]
        self.assertEqual((bounds["lower"], bounds["upper"], bounds["exact"]), (6, 6, True))
        self.assertEqual(bounds["lower_method"], "bounded_exhaustion")
        self.assertEqual(bounds["upper_witness"], [1, -2, 1, -2, 1, -2])

    def test_capped_synthesis_returns_unknown_and_sound_lower_bound(self):
        word = [1, 1, 2, 2, -1, -1, -2, -2]
        result = BRAID_PRODUCER["braid_synthesize_shortest"](3, word, cap=4)
        self.assertEqual((result["status"], result["lower"], result["upper"]), ("UNKNOWN", 6, 8))
        self.assertEqual(result, BRAID_VERIFIER["_br_exhaust_minimum"](3, word, 4))

    def test_all_forged_certificate_mutations_rejected(self):
        mutations = [
            lambda d: d["examples"][1]["artin_images"].__setitem__(0, [1]),
            lambda d: d["examples"][1]["burau_matrix"][0][0].__setitem__("1", 1),
            lambda d: d["examples"][1].__setitem__("writhe", 0),
            lambda d: d["examples"][1].__setitem__("crossing_count", 0),
            lambda d: d["examples"][3]["edit_probes"][0].__setitem__("deletion_semantic", False),
            lambda d: d["examples"][3]["edit_probes"][1].__setitem__("sign_flip_semantic", False),
            lambda d: d["examples"][6]["crossing_bounds"].__setitem__("exact", False),
            lambda d: d["examples"][6]["crossing_bounds"]["exhaustion"].__setitem__("candidate_count", 0),
            lambda d: d["examples"][6]["crossing_bounds"].__setitem__("upper_witness", []),
            lambda d: d["rewrites"][0]["steps"][0].__setitem__("tier", "L"),
            lambda d: d["rewrites"][4]["steps"][0].__setitem__("tier", "A"),
            lambda d: d["rewrites"][4]["steps"][0]["after"].__setitem__(0, -3),
            lambda d: d["rewrites"][4]["steps"][0].__setitem__("offset", 0),
            lambda d: d["permutation_controls"][0]["sign_flip_semantic"].__setitem__(0, True),
            lambda d: d["permutation_controls"][1].__setitem__("minimum_crossings", 2),
            lambda d: d["closure_linking"][1]["pairwise_linking"][0].__setitem__(1, 0),
            lambda d: d["closure_linking"][1].__setitem__("closure", "undeclared"),
            lambda d: d["counterexamples"][0].__setitem__("batch_semantic", True),
            lambda d: d["counterexamples"][3].__setitem__("writhe_after", 0),
            lambda d: d["boundaries"].__setitem__("Artin_action_complete_for_link_closure_equivalence", True),
            lambda d: d["boundaries"].__setitem__("Burau_equality_used_as_complete_decider", True),
            lambda d: d["contracts"][0]["native_word_rules"].append("r3"),
            lambda d: d["law_ledger"][1].__setitem__("tier", "A"),
            lambda d: d["examples"].pop(3),
            lambda d: d["rewrites"].pop(0),
            lambda d: d["counterexamples"].pop(),
            lambda d: d.__setitem__("unaudited_claim", "closed"),
            lambda d: d["examples"][1].__setitem__("writhe", 1.0),
            lambda d: d["examples"][1].__setitem__("crossing_count", True),
            lambda d: d["examples"][1]["burau_matrix"][0][0].__setitem__("0", True),
            lambda d: d["examples"][3]["edit_probes"][0].__setitem__("deletion_semantic", 1),
        ]
        for index, mutation in enumerate(mutations):
            with self.subTest(forgery=index):
                forged = copy.deepcopy(self.data)
                mutation(forged)
                with self.assertRaises((ValueError, TypeError, KeyError, IndexError)):
                    BRAID_VERIFIER["verify_braid"](forged)

    def test_bad_local_patterns_rejected_even_when_redundant_fields_changed(self):
        for bad in ([1, -2, 1], [-1, 2, -1]):
            signs = [(q > 0) - (q < 0) for q in bad]
            after = [signs[2] * 2, signs[1], signs[0] * 2]
            forged = {"id": "forged_R3", "n": 3, "medium": "plane_signed_projection", "initial": bad,
                      "steps": [{"rule": "r3", "offset": 0, "after": after, "tier": "L"}], "final": after,
                      "artin_images": BRAID_VERIFIER["_br_action"](3, bad), "burau_matrix": BRAID_VERIFIER["_br_burau"](3, bad)}
            with self.assertRaises(ValueError):
                BRAID_VERIFIER["_br_check_rewrite"](forged)
        adjacent = {"id": "forged_far", "n": 3, "medium": "plane_signed_projection", "initial": [1, 2],
                    "steps": [{"rule": "far_commute", "offset": 0, "after": [2, 1], "tier": "A"}], "final": [2, 1],
                    "artin_images": BRAID_VERIFIER["_br_action"](3, [1, 2]), "burau_matrix": BRAID_VERIFIER["_br_burau"](3, [1, 2])}
        with self.assertRaises(ValueError):
            BRAID_VERIFIER["_br_check_rewrite"](adjacent)

    def test_invalid_word_alphabet_rejected(self):
        for n, word in ((1, []), (3, [0]), (3, [3]), (3, [True]), (3, [1.0]), (False, [])):
            with self.assertRaises(ValueError):
                BRAID_VERIFIER["_br_action"](n, word)


if __name__ == "__main__":
    unittest.main(verbosity=2)
