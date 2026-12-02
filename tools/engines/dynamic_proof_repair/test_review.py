"""Independent engine review regressions; no checker implementation is imported."""

from fractions import Fraction
import importlib
from pathlib import Path
import sys
import unittest


HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

E = importlib.import_module("engine")
A = importlib.import_module("arith")
T = ["var", "t"]
OUT = ["var", "out"]


def simple_spec():
    return {
        "schema": "q115-v1", "parameters": ["t"],
        "base_domain": True, "axioms": {}, "claim": True,
        "witness_condition": ["eq", OUT, 1], "terminals": {},
        "constructors": {"c": {"args": [], "value": 1, "requires": True}},
        "policies": [{"id": "base", "constructors": ["c"]}],
        "candidate": {"nodes": [{"op": "c", "args": []}]},
        "hypothesis_atoms": {}, "hypotheses": [], "guards": {},
        "limits": {"max_nodes": 1, "max_branches": 0},
    }


class ReviewTests(unittest.TestCase):
    def certified(self, spec):
        answer = E.solve(spec)
        self.assertEqual(answer["status"], "CERTIFIED", answer)
        return answer

    def test_malformed_mapping_fields_return_invalid_without_exceptions(self):
        for field in ("limits", "axioms", "terminals", "guards", "hypothesis_atoms"):
            for malformed in ([], None, True):
                with self.subTest(field=field, malformed=malformed):
                    spec = simple_spec()
                    spec[field] = malformed
                    answer = E.solve(spec)
                    self.assertEqual(answer["status"], "INVALID_INPUT", answer)
                    self.assertNotIn("frontier", answer)
                    self.assertNotIn("obstruction", answer)

    def test_malformed_hypothesis_containers_and_records_are_global_errors(self):
        for malformed in ({}, "", [1], [None], [True]):
            with self.subTest(malformed=malformed):
                spec = simple_spec()
                spec["hypotheses"] = malformed
                self.assertEqual(E.solve(spec)["status"], "INVALID_INPUT")

    def test_policy_constructor_set_requires_a_list(self):
        for malformed in ("c", {"c": True}):
            with self.subTest(malformed=malformed):
                spec = simple_spec()
                spec["policies"][0]["constructors"] = malformed
                self.assertEqual(E.solve(spec)["status"], "INVALID_INPUT")

    def test_witness_syntax_is_validated_when_no_program_is_available(self):
        spec = simple_spec()
        spec.pop("candidate")
        spec["constructors"] = {}
        spec["policies"][0]["constructors"] = []
        spec["witness_condition"] = ["malformed"]
        self.assertEqual(E.solve(spec)["status"], "INVALID_INPUT")

    def test_budget_charges_guard_lists_even_when_every_effective_arm_is_empty(self):
        spec = simple_spec()
        spec.pop("candidate")
        spec["constructors"] = {}
        spec["policies"][0]["constructors"] = []
        spec["guards"] = {"a": False, "b": False}
        spec["limits"].update(max_branches=10, max_steps=100)
        # There are 2 + 4 + ... + 1024 = 2046 guard lists.  Rejecting their
        # empty first arms must still consume the finite-search budget.
        answer = E.solve(spec)
        self.assertEqual(answer["status"], "INCONCLUSIVE", answer)
        self.assertNotIn("frontier", answer)
        self.assertNotIn("obstruction", answer)

    def test_strict_disjunction_does_not_hide_undefined_claim(self):
        spec = simple_spec()
        spec["claim"] = ["or", True, ["eq", ["div", 1, 0], 1]]
        answer = self.certified(spec)
        self.assertEqual(answer["claim_cells"], [])
        self.assertEqual(answer["diagnosis"]["refutation_cells"], answer["domain_cells"])
        self.assertEqual(answer["frontier"], [])
        self.assertEqual(answer["obstruction"]["kind"], "SEMANTIC_VOCABULARY")

    def test_zero_power_retains_division_definedness(self):
        spec = simple_spec()
        spec["constructors"]["c"]["value"] = ["pow", ["div", 1, T], 0]
        answer = self.certified(spec)
        self.assertEqual(len(answer["diagnosis"]["singularity_cells"]), 1)
        point = answer["cells"][answer["diagnosis"]["singularity_cells"][0]]["sample"]
        self.assertEqual(A.evaluate(A.poly(point["poly"]), Fraction(0)), 0)
        self.assertLess(Fraction(point["lo"]), 0)
        self.assertGreater(Fraction(point["hi"]), 0)
        self.assertEqual(len(answer["candidate"]["valid_cells"]), 2)

    def test_strict_constructor_requirement_preserves_undefined_branch(self):
        spec = simple_spec()
        spec["constructors"]["c"]["requires"] = ["or", True, ["eq", ["div", 1, T], 0]]
        answer = self.certified(spec)
        self.assertEqual(len(answer["diagnosis"]["singularity_cells"]), 1)
        self.assertEqual(answer["diagnosis"]["proof_failure_cells"], [])

    def test_all_inclusion_minimal_supports_survive_different_cardinalities(self):
        spec = simple_spec()
        spec["claim"] = ["ge", T, 0]
        spec["axioms"] = {
            "A": ["ge", T, 0],
            "B": ["ge", T, -1],
            "C": ["or", ["le", T, -2], ["ge", T, 0]],
        }
        answer = self.certified(spec)
        self.assertEqual(
            {tuple(r["axiom_support"]) for r in answer["frontier"]},
            {("A",), ("B", "C")},
        )
        self.assertEqual(answer["search"]["repair_count"], 2)

    def test_r1_keeps_all_equal_maximal_domains_and_prunes_strict_subsets(self):
        spec = simple_spec()
        spec["constructors"]["c"]["value"] = ["div", T, T]
        spec["hypothesis_atoms"] = {
            "nz": ["ne", T, 0], "pos": ["gt", T, 0], "neg": ["lt", T, 0],
        }
        spec["hypotheses"] = [
            {"id": "all_nonzero", "formula": ["atom", "nz"]},
            {"id": "nonzero_alias", "formula": ["or", ["atom", "pos"], ["atom", "neg"]]},
            {"id": "positive", "formula": ["atom", "pos"]},
            {"id": "negative", "formula": ["atom", "neg"]},
        ]
        answer = self.certified(spec)
        self.assertEqual(answer["r1_maximal"], ["all_nonzero", "nonzero_alias"])
        self.assertEqual({r["hypothesis"] for r in answer["frontier"]}, {"all_nonzero", "nonzero_alias"})
        self.assertTrue(all(h["success"] for h in answer["hypotheses"]))

    def test_a_single_bad_point_prevents_r1_success_despite_full_dimension(self):
        spec = simple_spec()
        spec["constructors"]["c"]["value"] = ["div", T, T]
        spec["hypothesis_atoms"] = {
            "zero": ["eq", T, 0], "large": ["gt", T, 1],
        }
        spec["hypotheses"] = [
            {"id": "with_bad_point", "formula": ["or", ["atom", "zero"], ["atom", "large"]]},
            {"id": "without_bad_point", "formula": ["atom", "large"]},
        ]
        answer = self.certified(spec)
        records = {h["id"]: h for h in answer["hypotheses"]}
        self.assertEqual(records["with_bad_point"]["status"], "ADMISSIBLE")
        self.assertFalse(records["with_bad_point"]["success"])
        self.assertEqual(len(records["with_bad_point"]["counterexample_cells"]), 1)
        self.assertEqual(answer["r1_maximal"], ["without_bad_point"])

    def test_pareto_compares_exact_loss_sets_instead_of_cell_counts(self):
        spec = simple_spec()
        spec["constructors"]["c"]["value"] = ["div", T, T]
        spec["hypothesis_atoms"] = {"pos": ["gt", T, 0], "neg": ["lt", T, 0]}
        spec["hypotheses"] = [
            {"id": "positive", "formula": ["atom", "pos"]},
            {"id": "negative", "formula": ["atom", "neg"]},
        ]
        # These extra cuts change cell counts but not inclusion of loss sets.
        spec["guards"] = {"one": ["eq", T, 1], "two": ["eq", T, 2]}
        answer = self.certified(spec)
        repairs = {r["hypothesis"]: r for r in answer["frontier"]}
        self.assertEqual(set(repairs), {"positive", "negative"})
        positive = set(repairs["positive"]["loss_cells"])
        negative = set(repairs["negative"]["loss_cells"])
        self.assertNotEqual(len(positive), len(negative))
        self.assertFalse(positive <= negative)
        self.assertFalse(negative <= positive)

    def test_repeated_guard_with_an_empty_effective_arm_is_not_a_repair(self):
        spec = simple_spec()
        spec["base_domain"] = ["ne", T, 0]
        spec["constructors"] = {
            "neg": {"args": [], "value": 1, "requires": ["lt", T, 0]},
            "pos": {"args": [], "value": 1, "requires": ["gt", T, 0]},
        }
        spec["policies"][0]["constructors"] = ["neg", "pos"]
        spec["candidate"]["nodes"][0]["op"] = "neg"
        spec["guards"] = {"positive": ["gt", T, 0]}
        spec["limits"]["max_branches"] = 2
        answer = self.certified(spec)
        self.assertEqual(answer["search"]["repair_count"], 1)
        self.assertEqual(len(answer["frontier"]), 1)
        self.assertEqual(answer["frontier"][0]["family"], "R2")
        self.assertEqual(answer["frontier"][0]["branches"], 1)

    def test_live_dag_enumeration_has_the_expected_finite_grammar_count(self):
        spec = simple_spec()
        spec.pop("candidate")
        spec["witness_condition"] = True
        spec["terminals"] = {"zero": 0}
        spec["constructors"] = {
            "f": {"args": ["a"], "value": ["add", ["var", "a"], 1]},
            "g": {"args": ["a"], "value": ["add", ["var", "a"], 2]},
        }
        spec["policies"][0]["constructors"] = ["f", "g"]
        spec["limits"]["max_nodes"] = 2
        answer = self.certified(spec)
        # Two length-one DAGs and four length-two live chains; dead first
        # nodes are excluded, while equal-cost syntaxes remain distinct.
        self.assertEqual(answer["search"]["program_count"], 6)
        self.assertEqual(answer["search"]["repair_count"], 6)
        self.assertEqual(len(answer["frontier"]), 6)
        for program in answer["programs"]:
            if len(program["nodes"]) == 2:
                self.assertEqual(program["nodes"][1]["args"], [{"node": 0}])

    def test_supplied_rational_start_is_used_exactly(self):
        spec = simple_spec()
        spec["base_domain"] = ["and", ["ge", T, 0], ["le", T, 1]]
        spec["constructors"]["c"]["value"] = ["div", T, T]
        spec["start"] = "1/3"
        answer = self.certified(spec)
        self.assertEqual(len(answer["drags"]), 1)
        drag = answer["drags"][0]
        self.assertEqual(drag["kind"], "SEGMENT")
        self.assertEqual(drag["coefficients"], ["1/3", "-1/3"])
        self.assertEqual(drag["end"], "0")
        self.assertEqual(drag["event"], {"kind": "rational", "value": "0"})
        self.assertTrue(drag["event_at_endpoint"])

    def test_rational_start_on_a_valid_section_is_located_exactly(self):
        spec = simple_spec()
        spec["base_domain"] = ["and", ["ge", T, -1], ["le", T, 1]]
        spec["claim"] = ["ge", T, 0]
        spec["start"] = "0"
        answer = self.certified(spec)
        self.assertTrue(answer["drags"])
        self.assertTrue(all(drag["kind"] == "SEGMENT" for drag in answer["drags"]))
        self.assertTrue(all(drag["start"] == "0" for drag in answer["drags"]))

    def test_disconnected_domain_prevents_an_affine_drag_across_a_missing_point(self):
        spec = simple_spec()
        spec["base_domain"] = ["ne", T, 0]
        denominator = ["sub", T, 1]
        spec["constructors"]["c"]["value"] = ["div", denominator, denominator]
        spec["start"] = "-1"
        answer = self.certified(spec)
        self.assertEqual(len(answer["drags"]), 1)
        self.assertEqual(answer["drags"][0]["kind"], "DISCONNECTED")

    def test_irrational_interior_walls_are_exact_interior_segment_events(self):
        spec = simple_spec()
        spec["base_domain"] = ["and", ["ge", T, -2], ["le", T, 2]]
        wall = ["sub", ["pow", T, 2], 2]
        spec["constructors"]["c"]["value"] = ["div", wall, wall]
        spec["start"] = "0"
        answer = self.certified(spec)
        self.assertEqual(len(answer["drags"]), 2)
        for drag in answer["drags"]:
            self.assertEqual(drag["kind"], "SEGMENT")
            self.assertFalse(drag["event_at_endpoint"])
            event = drag["event"]
            self.assertEqual(event["kind"], "algebraic")
            self.assertEqual(A.root_count(A.poly([-2, 0, 1]), Fraction(event["lo"]), Fraction(event["hi"])), 1)
            endpoint = Fraction(drag["end"])
            self.assertGreater(endpoint * endpoint, 2)
            self.assertLessEqual(abs(endpoint), 2)

    def test_closed_irrational_boundary_has_no_rational_affine_endpoint(self):
        spec = simple_spec()
        spec["base_domain"] = ["le", ["pow", T, 2], 2]
        wall = ["sub", ["pow", T, 2], 2]
        spec["constructors"]["c"]["value"] = ["div", wall, wall]
        spec["start"] = "0"
        answer = self.certified(spec)
        self.assertEqual(len(answer["drags"]), 2)
        self.assertTrue(all(drag["kind"] == "IRRATIONAL_BOUNDARY" for drag in answer["drags"]))
        self.assertTrue(all(drag["event"]["kind"] == "algebraic" for drag in answer["drags"]))

    def test_rational_section_extraction_handles_nonintegral_roots(self):
        spec = simple_spec()
        wall = ["sub", ["mul", 3, T], 2]
        spec["constructors"]["c"]["value"] = ["div", wall, wall]
        spec["start"] = "0"
        answer = self.certified(spec)
        self.assertEqual(len(answer["drags"]), 1)
        drag = answer["drags"][0]
        self.assertEqual(drag["kind"], "SEGMENT")
        self.assertEqual(drag["end"], "2/3")
        self.assertTrue(drag["event_at_endpoint"])

    def test_absent_candidate_does_not_assert_construction_diagnoses(self):
        spec = simple_spec()
        spec.pop("candidate")
        spec["claim"] = ["gt", T, 0]
        spec["hypothesis_atoms"] = {"large": ["gt", T, 1]}
        spec["hypotheses"] = [{"id": "large", "formula": ["atom", "large"]}]
        answer = self.certified(spec)
        self.assertIsNone(answer["candidate"])
        for key in ("singularity_cells", "proof_failure_cells", "valid_cells", "overlap_cells"):
            self.assertEqual(answer["diagnosis"][key], [])
        self.assertTrue(answer["diagnosis"]["refutation_cells"])
        self.assertEqual(answer["hypotheses"][0]["counterexample_cells"], answer["hypotheses"][0]["cells"])
        self.assertTrue(all(drag["kind"] == "NO_VALID_GENERIC_START" for drag in answer["drags"]))


if __name__ == "__main__":
    unittest.main()
