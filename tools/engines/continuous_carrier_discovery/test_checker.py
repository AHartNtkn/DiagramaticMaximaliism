"""Independent, hand-derived checks for the certificate checker."""
import importlib.util
from pathlib import Path
import unittest


class CheckerCertificateTests(unittest.TestCase):
    def checker(self):
        path = Path(__file__).with_name("checker.py")
        self.assertTrue(path.exists(), "Independent checker has not been implemented")
        loader = importlib.util.spec_from_file_location("independent_checker_test", path)
        module = importlib.util.module_from_spec(loader)
        loader.loader.exec_module(module)
        return module

    def test_line_certificate_accepts_exact_inverse(self):
        checker = self.checker()
        spec, result = line_case()
        checked = checker.check_result(spec, result)
        self.assertTrue(checked["valid"], checked["errors"])

    def test_line_certificate_requires_inverse(self):
        checker = self.checker()
        spec, result = line_case()
        result["carriers"][0]["witness"]["left_inverse"] = [["0", "0"]]
        self.assertFalse(checker.check_result(spec, result)["valid"])

    def test_false_constraint_absorption_is_rejected(self):
        checker = self.checker()
        spec, result = line_case()
        result["carriers"][0]["maps"]["decode"][1]["num"] = [["2", [1]]]
        self.assertFalse(checker.check_result(spec, result)["valid"])

    def test_scaled_anchor_equation_has_the_same_orbit_quotient(self):
        checker = self.checker()
        spec, result = anchored_case()
        checked = checker.check_result(spec, result)
        self.assertTrue(checked["valid"], checked["errors"])

    def test_orbit_result_cannot_be_labelled_as_a_state_representation(self):
        spec, result = anchored_case()
        result["semantics"] = "states"
        self.assertFalse(self.checker().check_result(spec, result)["valid"])

    def test_zero_lie_residual_requires_legal_flow(self):
        checker = self.checker()
        spec, result = line_case()
        spec["operations"] = [{"id": "flow", "kind": "vector_field",
                               "components": [[["1", [0, 0]]], []]}]
        spec["laws"].append({"id": "energy", "kind": "conservation", "operation": "flow",
                             "poly": [["1", [2, 0]], ["-2", [1, 1]], ["1", [0, 2]]]})
        carrier = result["carriers"][0]
        carrier["operation_support"] = {"flow": "INCONCLUSIVE"}
        carrier["fully_verified"] = False
        carrier["laws"]["energy"] = {"tier": "E", "reason": "Field leaves the legal line.",
                                      "certificate": {"method": "lie_derivative", "residual": []}}
        checked = checker.check_result(spec, result)
        self.assertTrue(checked["valid"], checked["errors"])
        carrier["laws"]["energy"]["tier"] = "A"
        carrier["absorbed_laws_A"] = ["energy", "legal"]
        self.assertFalse(checker.check_result(spec, result)["valid"])

    def test_affine_ideal_reduction_is_not_equation_order_dependent(self):
        checker = self.checker()
        x = checker.polynomial([["1", [1, 0]]], 2)
        sum_xy = checker.polynomial([["1", [1, 0]], ["1", [0, 1]]], 2)
        self.assertEqual(checker.remainder(x, [sum_xy, x]), {})

    def test_source_curve_obstruction_is_not_a_quotient_obstruction(self):
        checker = self.checker()
        spec, result = cubic_case()
        checked = checker.check_result(spec, result)
        self.assertTrue(checked["valid"], checked["errors"])
        spec["policy"]["semantics"] = "orbits"
        spec["symmetries"] = [{"id": "quotient", "kind": "sign_action", "coordinate": 1}]
        self.assertFalse(checker.check_result(spec, result)["valid"])

    def test_quotient_equivariance_is_required_on_the_legal_locus(self):
        checker = self.checker()
        spec, result = anchored_case()
        spec["operations"] = [{"id": "flow", "kind": "vector_field", "components": [
            [["1", [2, 0, 0, 0]], ["1", [0, 2, 0, 0]], ["-1", [0, 0, 0, 0]]],
            [], [], []]}]
        # This vector field is zero at every legal point.  Away from the
        # anchor locus it need not commute with the rotation action.
        result["carriers"][0]["operation_support"] = {"flow": "CERTIFIED"}
        checked = checker.check_result(spec, result)
        self.assertTrue(checked["valid"], checked["errors"])

    def test_declared_symmetry_must_preserve_the_legal_locus(self):
        checker = self.checker()
        spec, result = line_case()
        spec["symmetries"] = [{"id": "shear", "kind": "linear_flow",
                              "generator": [["0", "1"], ["0", "0"]]}]
        carrier = result["carriers"][0]
        carrier["symmetry_support"] = {"shear": "INCONCLUSIVE"}
        carrier["fully_verified"] = False
        checked = checker.check_result(spec, result)
        self.assertTrue(checked["valid"], checked["errors"])
        carrier["fully_verified"] = True
        self.assertFalse(checker.check_result(spec, result)["valid"])

    def test_cubic_resultant_has_the_exact_sylvester_sign(self):
        checker = self.checker()
        spec, result = cubic_case()
        self.assertTrue(checker.check_result(spec, result)["valid"])
        result["obstructions"][0]["witness"]["resultant"] = "4"
        self.assertFalse(checker.check_result(spec, result)["valid"])

    def test_rational_substitution_checks_coefficients_exactly(self):
        checker = self.checker()
        self.assertTrue(hasattr(checker, "substitute_rational"),
                        "Direct rational substitution verifier is required")
        relation = checker.polynomial([["1", [2, 0]], ["1", [0, 2]], ["-1", [0, 0]]], 2)
        first = checker.polynomial([["1", [0]], ["-1", [2]]], 1)
        second = checker.polynomial([["2", [1]]], 1)
        denominator = checker.polynomial([["1", [0]], ["1", [2]]], 1)
        numerator, common = checker.substitute_rational(relation, [(first, denominator), (second, denominator)], 1)
        self.assertEqual(numerator, {})
        self.assertNotEqual(common, {})
        second = checker.polynomial([["3", [1]]], 1)
        numerator, common = checker.substitute_rational(relation, [(first, denominator), (second, denominator)], 1)
        self.assertNotEqual(numerator, {})


def line_case():
    spec = {"schema": "q110.spec.v1", "variables": ["u", "v"],
            "equations": [{"id": "e", "poly": [["1", [1, 0]], ["-1", [0, 1]]]}],
            "inequalities": [], "operations": [], "symmetries": [],
            "laws": [{"id": "legal", "kind": "constraint", "constraint": "e"}],
            "policy": {"semantics": "states", "families": ["affine"]}}
    one1 = [["1", [0]]]
    one2 = [["1", [0, 0]]]
    carrier = {"id": "affine_space", "family": "affine", "kind": "affine_space",
               "semantics": "states", "native": {"kind": "real", "dimension": 1},
               "maps": {"decode": [{"num": [["1", [1]]], "den": one1},
                                    {"num": [["1", [1]]], "den": one1}],
                        "encode": [{"num": [["1", [1, 0]]], "den": one2}]},
               "witness": {"offset": ["0", "0"], "basis": [["1"], ["1"]],
                           "left_inverse": [["1", "0"]]},
               "metrics": {"intrinsic_dimension": 1, "ambient_dimension": 1,
                           "algebraic_degree": 1, "decoder_degree": 1,
                           "chart_count": 1, "singularity_count": 0},
               "laws": {"legal": {"tier": "A", "reason": "Native affine solution space.",
                                  "certificate": {"method": "native_constraint"}}},
               "absorbed_laws_A": ["legal"], "operation_support": {},
               "symmetry_support": {}, "fully_verified": True}
    result = {"schema": "q110.result.v1", "status": "CERTIFIED", "carriers": [carrier],
              "obstructions": [], "pareto_frontier": ["affine_space"],
              "family_reports": {"affine": {"status": "WITNESS", "scope": "Affine equations."}}}
    return spec, result


def anchored_case():
    one4 = [["1", [0, 0, 0, 0]]]
    one2 = [["1", [0, 0]]]
    c = [["1", [1, 0, 1, 0]], ["1", [0, 1, 0, 1]]]
    d = [["1", [1, 0, 0, 1]], ["-1", [0, 1, 1, 0]]]
    b = [["1", [0, 0, 2, 0]], ["1", [0, 0, 0, 2]]]
    generator = [["0", "-1", "0", "0"], ["1", "0", "0", "0"],
                 ["0", "0", "0", "-1"], ["0", "0", "1", "0"]]
    frame = [[str(int(i == j)) for j in range(4)] for i in range(4)]
    spec = {"schema": "q110.spec.v1", "variables": ["u", "v", "r", "s"],
            "equations": [{"id": "p", "poly": [["2", [2, 0, 0, 0]],
                                                     ["2", [0, 2, 0, 0]],
                                                     ["-2", [0, 0, 0, 0]]]}],
            "symmetries": [{"id": "g", "kind": "linear_flow", "generator": generator}],
            "laws": [{"id": "legal", "kind": "constraint", "constraint": "p"},
                     {"id": "orbit", "kind": "orbit_invariance", "symmetry": "g"}],
            "policy": {"semantics": "orbits", "families": ["invariant"]}}
    carrier = {"id": "anchored_rotation_free", "kind": "anchored_rotation_free",
               "family": "invariant", "semantics": "orbits",
               "native": {"kind": "real", "dimension": 2},
               "maps": {"decode": [{"num": one2, "den": one2}, {"num": [], "den": one2},
                                    {"num": [["1", [1, 0]]], "den": one2},
                                    {"num": [["1", [0, 1]]], "den": one2}],
                        "encode": [{"num": c, "den": one4}, {"num": d, "den": one4}]},
               "witness": {"frame": frame, "inverse_frame": frame, "generator": generator,
                           "H": [["1", "0", "0", "0"], ["0", "1", "0", "0"],
                                 ["0", "0", "0", "0"], ["0", "0", "0", "0"]],
                           "invariants": [c, d, b],
                           "syzygy": [["1", [0, 0, 1]], ["-1", [2, 0, 0]], ["-1", [0, 2, 0]]]},
               "metrics": {"intrinsic_dimension": 2, "ambient_dimension": 2,
                           "algebraic_degree": 1, "decoder_degree": 1,
                           "chart_count": 1, "singularity_count": 0},
               "laws": {key: {"tier": "A", "reason": "Exact quotient certificate.", "certificate": {}}
                        for key in ("legal", "orbit")},
               "absorbed_laws_A": ["legal", "orbit"], "operation_support": {},
               "symmetry_support": {"g": "CERTIFIED"}, "fully_verified": True}
    result = {"schema": "q110.result.v1", "status": "CERTIFIED", "carriers": [carrier],
              "obstructions": [], "pareto_frontier": [carrier["id"]],
              "family_reports": {"invariant": {"status": "WITNESS", "scope": "Anchored rotation quotient."}}}
    return spec, result


def cubic_case():
    spec = {"schema": "q110.spec.v1", "variables": ["x", "y"],
            "equations": [{"id": "p", "poly": [["1", [0, 2]], ["-1", [3, 0]], ["1", [1, 0]]]}],
            "policy": {"semantics": "states", "families": ["rational"]}}
    obstruction = {"id": "cubic", "family": "rational", "kind": "squarefree_cubic",
                   "statement": "No nonconstant rational parameterization of the source curve.",
                   "witness": {"x_index": 0, "y_index": 1, "f": ["0", "-1", "0", "1"],
                               "gcd_bezout": [["0", "-9/2"], ["-1", "0", "3/2"]],
                               "resultant": "-4"}}
    result = {"schema": "q110.result.v1", "status": "OBSTRUCTED", "carriers": [],
              "obstructions": [obstruction], "pareto_frontier": [],
              "family_reports": {"rational": {"status": "OBSTRUCTED", "scope": "Source-curve parameterization."}}}
    return spec, result


if __name__ == "__main__":
    unittest.main()
