"""Independent verifier regressions, with hand-derived expectations."""
from fractions import Fraction
import importlib.util
from pathlib import Path
import unittest


class CheckerArithmeticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).with_name("checker.py")
        cls.present = path.exists()
        if cls.present:
            import checker
            cls.c = checker

    def require_checker(self):
        self.assertTrue(self.present, "Independent checker implementation is missing")

    def test_sturm_counts_repeated_and_irrational_roots(self):
        """Squaring a polynomial must not double its distinct root count."""
        self.require_checker()
        c = self.c
        p = c.pmultiply((-2, 0, 1), (-2, 0, 1))
        self.assertEqual(c.root_count(p, None, None), 2)
        self.assertEqual(c.root_count(p, Fraction(0), Fraction(2)), 1)
        self.assertEqual(c.root_count((1, 0, 1), None, None), 0)

    def test_cancelled_division_is_still_undefined_at_zero(self):
        """Cancelling t/t must retain t != 0 as a definedness obligation."""
        self.require_checker()
        c = self.c
        e = c.compile_expression(["div", ["var", "t"], ["var", "t"]], {"t": c.parameter()})
        self.assertEqual(c.evaluate_expression(e, Fraction(3)), Fraction(1))
        self.assertIsNone(c.evaluate_expression(e, Fraction(0)))

    def test_strict_disjunction_checks_all_expression_definedness(self):
        """A true left disjunct must not conceal division by zero on the right."""
        self.require_checker()
        c = self.c
        f = c.compile_formula(["or", True, ["eq", ["div", 1, ["var", "t"]], 0]], {"t": c.parameter()})
        self.assertFalse(c.evaluate_formula(f, Fraction(0)))
        self.assertTrue(c.evaluate_formula(f, Fraction(1)))

    def test_float_and_boolean_rationals_are_rejected(self):
        self.require_checker()
        c = self.c
        for value in (0.5, True, "0.5", "1/0"):
            with self.subTest(value=value):
                with self.assertRaises((ValueError, TypeError, ZeroDivisionError)):
                    c.rational(value)


def identity_spec():
    return {
        "schema": "q115-v1", "parameters": ["t"], "base_domain": True,
        "axioms": {}, "claim": ["ge", ["var", "t"], 0],
        "witness_condition": ["eq", ["var", "out"], ["var", "t"]],
        "terminals": {"t": ["var", "t"]},
        "constructors": {"id": {"args": ["x"], "value": ["var", "x"], "requires": True}},
        "policies": [{"id": "base", "constructors": ["id"]}],
        "candidate": {"nodes": [{"op": "id", "args": [{"terminal": "t"}]}]},
        "hypothesis_atoms": {"positive": ["gt", ["var", "t"], 0]},
        "hypotheses": [{"id": "positive", "formula": ["atom", "positive"]}],
        "guards": {}, "limits": {"max_nodes": 1, "max_branches": 0},
    }


def identity_certificate():
    nodes = [{"op": "id", "args": [{"terminal": "t"}]}]
    return {
        "schema": "q115-certificate-v1", "status": "CERTIFIED",
        "cells": [
            {"id": 0, "kind": "sector", "sample": {"kind": "rational", "value": "-2"}},
            {"id": 1, "kind": "section", "sample": {"kind": "algebraic", "poly": ["0", "1"], "lo": "-1", "hi": "1"}},
            {"id": 2, "kind": "sector", "sample": {"kind": "rational", "value": "2"}},
        ],
        "domain_cells": [0, 1, 2], "claim_cells": [1, 2],
        "candidate": {"nodes": nodes, "defined_cells": [0, 1, 2], "valid_cells": [1, 2]},
        "programs": [{"id": "p0", "nodes": nodes, "policy": "base", "defined_cells": [0, 1, 2], "valid_cells": [1, 2]}],
        "hypotheses": [{"id": "positive", "cells": [2], "status": "ADMISSIBLE", "reason": None, "success": True, "counterexample_cells": []}],
        "diagnosis": {"refutation_cells": [0], "singularity_cells": [], "proof_failure_cells": [], "valid_cells": [1, 2], "overlap_cells": []},
        "r1_maximal": ["positive"],
        "frontier": [{"family": "R1", "hypothesis": "positive", "programs": ["candidate"], "guards": [], "coverage_cells": [2], "loss_cells": [0, 1], "branches": 0, "policy": "base", "axiom_support": []}],
        "obstruction": None,
        "drags": [{"failure": "SEMANTIC_REFUTATION", "target_cell": 0,
                   "kind": "SEGMENT", "start": "2", "end": "-2", "coefficients": ["2", "-4"],
                   "event": {"kind": "rational", "value": "-2"}, "event_at_endpoint": True}],
        "search": {"program_count": 1, "repair_count": 1},
    }


class CheckerCoreTests(unittest.TestCase):
    def setUp(self):
        import checker
        self.c = checker

    def test_checker_accepts_exact_semialgebraic_repair(self):
        self.assertTrue(hasattr(self.c, "check"), "Public verifier is missing")
        result = self.c.check(identity_spec(), identity_certificate())
        self.assertTrue(result["valid"], result["errors"])

    def test_checker_rejects_omitted_real_section(self):
        self.assertTrue(hasattr(self.c, "check"), "Public verifier is missing")
        cert = identity_certificate()
        cert["cells"] = [cert["cells"][0]]
        result = self.c.check(identity_spec(), cert)
        self.assertFalse(result["valid"])

    def test_checker_rejects_false_root_interval(self):
        self.assertTrue(hasattr(self.c, "check"), "Public verifier is missing")
        cert = identity_certificate()
        cert["cells"][1]["sample"].update(lo="1", hi="3")
        self.assertFalse(self.c.check(identity_spec(), cert)["valid"])

    def test_checker_rejects_missing_live_dag(self):
        self.assertTrue(hasattr(self.c, "check"), "Public verifier is missing")
        cert = identity_certificate()
        cert["programs"] = []
        cert["search"]["program_count"] = 0
        self.assertFalse(self.c.check(identity_spec(), cert)["valid"])

    def test_checker_rejects_disappearing_r1_frontier(self):
        self.assertTrue(hasattr(self.c, "check"), "Public verifier is missing")
        cert = identity_certificate()
        cert["frontier"] = []
        cert["obstruction"] = {"kind": "FINITE_GRAMMAR", "scope": {"max_nodes": 1, "max_branches": 0}}
        self.assertFalse(self.c.check(identity_spec(), cert)["valid"])

    def test_live_dag_grammar_includes_zeroary_and_repeated_syntax(self):
        """Pruning dead nodes must retain both live two-node constructor chains."""
        spec = identity_spec()
        spec["constructors"]["a"] = {"args": [], "value": 1, "requires": True}
        spec["policies"][0]["constructors"] = ["a", "id"]
        spec["limits"]["max_nodes"] = 2
        problem = self.c.Problem(spec)
        self.assertEqual([p.nodes for p in problem.programs], [
            [{"op": "a", "args": []}],
            [{"op": "id", "args": [{"terminal": "t"}]}],
            [{"op": "a", "args": []}, {"op": "id", "args": [{"node": 0}]}],
            [{"op": "id", "args": [{"terminal": "t"}]}, {"op": "id", "args": [{"node": 0}]}],
        ])

    def test_axiom_supports_are_all_inclusion_minimal(self):
        """Supports {a} and {b,c} must both survive despite different sizes."""
        spec = identity_spec()
        spec["claim"] = ["ge", ["var", "t"], 0]
        spec["axioms"] = {
            "a": ["ge", ["var", "t"], 0],
            "b": ["ge", ["var", "t"], -1],
            "c": ["or", ["lt", ["var", "t"], -1], ["ge", ["var", "t"], 0]],
        }
        spec["hypotheses"] = []
        problem = self.c.Problem(spec)
        descriptors = [
            {"id": 0, "kind": "sector", "sample": {"kind": "rational", "value": "-3"}},
            {"id": 1, "kind": "section", "sample": {"kind": "algebraic", "poly": ["0", "1", "1"], "lo": "-3/2", "hi": "-1/2"}},
            {"id": 2, "kind": "sector", "sample": {"kind": "rational", "value": "-1/2"}},
            {"id": 3, "kind": "section", "sample": {"kind": "algebraic", "poly": ["0", "1", "1"], "lo": "-1/4", "hi": "1/4"}},
            {"id": 4, "kind": "sector", "sample": {"kind": "rational", "value": "1"}},
        ]
        polynomials = [p for f in problem.all_formulas() for p in self.c.formula_polynomials(f)]
        cells = self.c.Cells(descriptors, polynomials, 1000)
        result = self.c.reconstruct(problem, cells)
        self.assertEqual(result["domain_cells"], [3, 4])
        self.assertEqual(result["search"], {"program_count": 1, "repair_count": 2})
        self.assertEqual([r["axiom_support"] for r in result["frontier"]], [["a"], ["b", "c"]])

    def test_guarded_repair_enumerates_both_complementary_orders(self):
        """Both guard syntaxes realizing the same absolute-value function survive."""
        spec = identity_spec()
        spec.pop("candidate")
        spec["claim"] = True
        spec["witness_condition"] = ["eq", ["var", "out"], ["mul", ["var", "t"], ["var", "t"]]]
        spec["terminals"] = {}
        spec["constructors"] = {
            "negative": {"args": [], "value": ["pow", ["var", "t"], 2], "requires": ["lt", ["var", "t"], 0]},
            "positive": {"args": [], "value": ["pow", ["var", "t"], 2], "requires": ["ge", ["var", "t"], 0]},
        }
        spec["policies"] = [{"id": "base", "constructors": ["negative", "positive"]}]
        spec["hypotheses"] = []
        spec["guards"] = {"ge": ["ge", ["var", "t"], 0], "lt": ["lt", ["var", "t"], 0]}
        spec["limits"]["max_branches"] = 2
        problem = self.c.Problem(spec)
        descriptors = identity_certificate()["cells"]
        polynomials = [p for f in problem.all_formulas() for p in self.c.formula_polynomials(f)]
        cells = self.c.Cells(descriptors, polynomials, 1000)
        result = self.c.reconstruct(problem, cells)
        self.assertEqual(result["search"], {"program_count": 2, "repair_count": 2})
        self.assertEqual([(r["guards"], r["programs"]) for r in result["frontier"]], [
            (["ge"], ["p1", "p0"]), (["lt"], ["p0", "p1"]),
        ])

    def test_leakage_and_dimension_barriers_apply_in_priority_order(self):
        spec = identity_spec()
        spec["hypothesis_atoms"].update({
            "conclusion": ["ge", ["var", "t"], 0],
            "point": ["eq", ["var", "t"], 0],
        })
        spec["hypotheses"] = [
            {"id": "leaked", "formula": ["atom", "conclusion"]},
            {"id": "point", "formula": ["atom", "point"]},
            {"id": "claim", "formula": ["claim"]},
            {"id": "all", "formula": True},
            {"id": "empty", "formula": False},
        ]
        problem = self.c.Problem(spec)
        polynomials = [p for f in problem.all_formulas() for p in self.c.formula_polynomials(f)]
        cells = self.c.Cells(identity_certificate()["cells"], polynomials, 1000)
        result = self.c.reconstruct(problem, cells)
        self.assertEqual([r["reason"] for r in result["hypotheses"]], [
            "CONCLUSION_EQUIVALENT", "ZERO_DIMENSION", "UNAPPROVED_SYNTAX", "NO_RESTRICTION", "EMPTY",
        ])

    def test_candidate_dead_nodes_are_validated_without_grammar_membership(self):
        """A submitted candidate may have dead nodes, all subject to definedness."""
        spec = identity_spec()
        spec["candidate"]["nodes"] *= 2
        problem = self.c.Problem(spec)
        self.assertEqual(len(problem.candidate.nodes), 2)
        self.assertEqual(len(problem.programs), 1)

    def test_supplied_start_must_be_valid(self):
        spec = identity_spec()
        spec["start"] = "-2"
        with self.assertRaises(self.c.InputError):
            self.c.Problem(spec)

    def test_missing_failure_drag_is_rejected(self):
        cert = identity_certificate()
        cert["drags"] = []
        self.assertFalse(self.c.check(identity_spec(), cert)["valid"])

    def test_incorrect_segment_coefficients_are_rejected(self):
        cert = identity_certificate()
        cert["drags"][0]["coefficients"] = ["2", "4"]
        self.assertFalse(self.c.check(identity_spec(), cert)["valid"])


class CheckerScopeAndStatusTests(unittest.TestCase):
    def setUp(self):
        import checker
        self.c = checker

    def test_domain_and_claim_are_required_input_fields(self):
        for field in ("base_domain", "claim"):
            with self.subTest(field=field):
                spec = identity_spec()
                del spec[field]
                with self.assertRaises(self.c.InputError):
                    self.c.Problem(spec)

    def test_float_metadata_is_rejected_globally(self):
        spec = identity_spec()
        spec["metadata"] = {"nested": ["label", {"value": 0.5}]}
        with self.assertRaises(self.c.InputError):
            self.c.Problem(spec)

    def test_empty_program_is_invalid_input(self):
        spec = identity_spec()
        spec["candidate"]["nodes"] = []
        with self.assertRaises(self.c.InputError):
            self.c.Problem(spec)

    def test_constructor_requires_defaults_to_true(self):
        spec = identity_spec()
        del spec["constructors"]["id"]["requires"]
        self.assertTrue(self.c.check(spec, identity_certificate())["valid"])

    def test_empty_or_point_domain_cannot_receive_certified_status(self):
        for domain, domain_cells in ((False, []), (["eq", ["var", "t"], 0], [1])):
            with self.subTest(domain=domain):
                spec = identity_spec()
                spec["base_domain"] = domain
                spec["claim"] = True
                spec["hypotheses"] = []
                cert = identity_certificate()
                cert["domain_cells"] = domain_cells
                cert["claim_cells"] = [0, 1, 2]
                cert["candidate"]["valid_cells"] = [0, 1, 2]
                cert["programs"][0]["valid_cells"] = [0, 1, 2]
                cert["hypotheses"] = []
                cert["r1_maximal"] = []
                cert["diagnosis"] = {"refutation_cells": [], "singularity_cells": [],
                                     "proof_failure_cells": [], "valid_cells": domain_cells, "overlap_cells": []}
                cert["frontier"] = [{"family": "R3", "hypothesis": None, "programs": ["p0"],
                                     "guards": [], "coverage_cells": domain_cells, "loss_cells": [],
                                     "branches": 0, "policy": "base", "axiom_support": []}]
                cert["drags"] = []
                result = self.c.check(spec, cert)
                self.assertFalse(result["valid"], "A zero-dimensional profile was certified")
                self.assertEqual(result.get("status"), "INCONCLUSIVE")
                self.assertFalse(result.get("claims_verified", True))

    def test_verified_certificate_explicitly_marks_claims_verified(self):
        result = self.c.check(identity_spec(), identity_certificate())
        self.assertEqual(result, {"valid": True, "status": "VERIFIED", "claims_verified": True, "errors": []})

    def test_inconclusive_envelope_does_not_mark_claims_verified(self):
        result = self.c.check(identity_spec(), {
            "schema": "q115-certificate-v1", "status": "INCONCLUSIVE", "reason": "Declared budget exhausted",
        })
        self.assertEqual(result, {"valid": True, "status": "INCONCLUSIVE", "claims_verified": False, "errors": []})

    def test_invalid_input_envelope_verifies_only_invalidity(self):
        spec = identity_spec()
        spec["metadata"] = {"value": 0.5}
        result = self.c.check(spec, {
            "schema": "q115-certificate-v1", "status": "INVALID_INPUT", "reason": "Floating-point input",
        })
        self.assertEqual(result, {"valid": True, "status": "VERIFIED", "claims_verified": False, "errors": []})

    def test_rejected_mathematical_claims_are_explicit(self):
        cert = identity_certificate()
        cert["claim_cells"] = [0, 1, 2]
        result = self.c.check(identity_spec(), cert)
        self.assertFalse(result["valid"])
        self.assertEqual(result.get("status"), "REJECTED")
        self.assertFalse(result.get("claims_verified", True))

    def test_unsupported_dimension_returns_inconclusive_verification(self):
        spec = identity_spec()
        spec["parameters"] = ["t", "u"]
        result = self.c.check(spec, identity_certificate())
        self.assertFalse(result["valid"])
        self.assertEqual(result.get("status"), "INCONCLUSIVE")
        self.assertFalse(result.get("claims_verified", True))

    def test_false_no_valid_start_claim_is_rejected(self):
        cert = identity_certificate()
        cert["drags"][0] = {"failure": "SEMANTIC_REFUTATION", "target_cell": 0,
                               "kind": "NO_VALID_GENERIC_START"}
        self.assertFalse(self.c.check(identity_spec(), cert)["valid"])


class ExactPathTests(unittest.TestCase):
    def setUp(self):
        import checker
        self.c = checker
        self.spec = identity_spec()
        t = ["var", "t"]
        self.wall = ["sub", ["pow", t, 2], 2]
        self.spec["claim"] = True
        self.spec["witness_condition"] = True
        self.spec["constructors"] = {"recip": {"args": [], "value": ["div", 1, self.wall], "requires": True}}
        self.spec["policies"] = [{"id": "base", "constructors": ["recip"]}]
        self.spec["candidate"] = {"nodes": [{"op": "recip", "args": []}]}
        self.spec["hypotheses"] = []
        self.spec["start"] = "0"
        self.descriptors = [
            {"id": 0, "kind": "sector", "sample": {"kind": "rational", "value": "-3"}},
            {"id": 1, "kind": "section", "sample": {"kind": "algebraic", "poly": ["-2", "0", "1"], "lo": "-2", "hi": "-1"}},
            {"id": 2, "kind": "sector", "sample": {"kind": "rational", "value": "0"}},
            {"id": 3, "kind": "section", "sample": {"kind": "algebraic", "poly": ["-2", "0", "1"], "lo": "1", "hi": "2"}},
            {"id": 4, "kind": "sector", "sample": {"kind": "rational", "value": "3"}},
        ]

    def model(self):
        problem = self.c.Problem(self.spec)
        ps = [p for f in problem.all_formulas() for p in self.c.formula_polynomials(f)]
        cells = self.c.Cells(self.descriptors, ps, 1000)
        return problem, cells, self.c.reconstruct(problem, cells)

    def test_rational_segment_crosses_irrational_failure_wall(self):
        problem, cells, expected = self.model()
        drags = [{"failure": "CONSTRUCTION_FAILURE", "target_cell": target,
                  "kind": "SEGMENT", "start": "0", "end": end, "coefficients": ["0", end],
                  "event": self.descriptors[target]["sample"], "event_at_endpoint": False}
                 for target, end in ((1, "-2"), (3, "2"))]
        self.assertEqual(self.c.rational_root(self.c.parse_point(drags[0]["event"])), None)
        self.assertIsNone(self.c.verify_drags(problem, cells, expected, drags))
        drags[1]["event_at_endpoint"] = True
        with self.assertRaises(self.c.VerificationError):
            self.c.verify_drags(problem, cells, expected, drags)

    def test_irrational_terminal_boundary_excludes_rational_endpoint(self):
        self.spec["base_domain"] = ["le", self.wall, 0]
        problem, cells, expected = self.model()
        drags = [{"failure": "CONSTRUCTION_FAILURE", "target_cell": target,
                  "kind": "IRRATIONAL_BOUNDARY", "start": "0", "event": self.descriptors[target]["sample"]}
                 for target in (1, 3)]
        self.assertIsNone(self.c.verify_drags(problem, cells, expected, drags))
        expected["domain_cells"].append(4)
        with self.assertRaises(self.c.VerificationError):
            self.c.verify_drags(problem, cells, expected, drags)

    def test_exact_point_comparison_detects_equal_roots_from_different_polynomials(self):
        left = self.c.parse_point({"kind": "algebraic", "poly": ["-2", "0", "1"], "lo": "1", "hi": "2"})
        right = self.c.parse_point({"kind": "algebraic", "poly": ["-6", "-2", "3", "1"], "lo": "7/5", "hi": "3/2"})
        self.assertEqual(self.c.compare_points(left, right), 0)
        smaller = self.c.parse_point({"kind": "algebraic", "poly": ["-3", "0", "2"], "lo": "1", "hi": "3/2"})
        self.assertEqual(self.c.compare_points(smaller, left), -1)

    def test_disconnected_drag_requires_an_excluded_intermediate_cell(self):
        self.spec["base_domain"] = ["ne", self.wall, 0]
        self.spec["claim"] = ["lt", ["var", "t"], 0]
        self.spec["start"] = "-3"
        # Claim adds the rational root zero to the exact sign decomposition.
        p = ["0", "-2", "0", "1"]
        self.descriptors = [
            {"id": 0, "kind": "sector", "sample": {"kind": "rational", "value": "-3"}},
            {"id": 1, "kind": "section", "sample": {"kind": "algebraic", "poly": p, "lo": "-2", "hi": "-1"}},
            {"id": 2, "kind": "sector", "sample": {"kind": "rational", "value": "-1"}},
            {"id": 3, "kind": "section", "sample": {"kind": "algebraic", "poly": p, "lo": "-1/2", "hi": "1/2"}},
            {"id": 4, "kind": "sector", "sample": {"kind": "rational", "value": "1"}},
            {"id": 5, "kind": "section", "sample": {"kind": "algebraic", "poly": p, "lo": "1", "hi": "2"}},
            {"id": 6, "kind": "sector", "sample": {"kind": "rational", "value": "3"}},
        ]
        problem, cells, expected = self.model()
        drags = [{"failure": "SEMANTIC_REFUTATION", "target_cell": target,
                  "kind": "DISCONNECTED", "start": "-3"}
                 for target in (3, 4, 6)]
        self.assertIsNone(self.c.verify_drags(problem, cells, expected, drags))
        expected["domain_cells"] = list(range(7))
        with self.assertRaises(self.c.VerificationError):
            self.c.verify_drags(problem, cells, expected, drags)


if __name__ == "__main__":
    unittest.main()
