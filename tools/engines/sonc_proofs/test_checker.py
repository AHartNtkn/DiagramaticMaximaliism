"""Independent, hand-derived acceptance and forgery tests for checker.py."""

import copy
from fractions import Fraction
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
CHECKER_PATH = HERE / "checker.py"
_CHECKER = None


def motzkin(tail="-3"):
    return {
        "schema": "q70.v1",
        "problem": {"nvars": 2, "domain": "R", "terms": [
            [[4, 2], "1"], [[2, 4], "1"], [[0, 0], "1"], [[2, 2], tail]]},
        "status": "proved_sonc",
        "certificate": {"circuits": [{
            "outer": [
                {"exp": [4, 2], "coeff": "1", "weight": "1/3"},
                {"exp": [2, 4], "coeff": "1", "weight": "1/3"},
                {"exp": [0, 0], "coeff": "1", "weight": "1/3"}],
            "inner": {"exp": [2, 2], "coeff": tail}}], "remainder": []}}


def simple_document(terms, status, certificate, domain="R", nvars=1):
    return {"schema": "q70.v1", "problem": {
        "nvars": nvars, "domain": domain, "terms": terms},
        "status": status, "certificate": certificate}


def formula_at(formula, point):
    """Independent direct semantics for the checker's public equality formula."""
    if "all" in formula:
        return all(formula_at(part, point) for part in formula["all"])
    if "any" in formula:
        return any(formula_at(part, point) for part in formula["any"])
    value = Fraction(0)
    for exponent, coefficient in formula["terms"]:
        term = Fraction(coefficient)
        for coordinate, power in zip(point, exponent):
            term *= Fraction(coordinate) ** power
        value += term
    return {"polynomial_zero": value == 0,
            "polynomial_nonzero": value != 0,
            "polynomial_nonpositive": value <= 0}[formula["kind"]]


class CheckerTests(unittest.TestCase):
    def check(self, document, expected_problem=None):
        global _CHECKER
        self.assertTrue(CHECKER_PATH.is_file(),
                        "The independent checker has not been implemented")
        if _CHECKER is None:
            spec = importlib.util.spec_from_file_location("q70_test_checker_impl", CHECKER_PATH)
            _CHECKER = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(_CHECKER)
        return _CHECKER.check_document(document, expected_problem=expected_problem)

    def reject(self, document, expected_problem=None):
        with self.assertRaises(ValueError):
            self.check(document, expected_problem)

    def test_motzkin_exact_circuit_is_accepted(self):
        result = self.check(motzkin())
        self.assertTrue(result["verified"])
        self.assertEqual(result["status"], "proved_sonc")
        self.assertEqual(result["circuit_checks"][0]["power"], 3)
        self.assertEqual(result["circuit_checks"][0]["left"], "27")
        self.assertEqual(result["circuit_checks"][0]["right"], "27")
        self.assertFalse(result["equality"]["definitely_empty"])

    def test_strict_motzkin_has_verified_empty_zero_locus(self):
        result = self.check(motzkin("-2"))
        self.assertTrue(result["equality"]["definitely_empty"])
        self.assertEqual(result["circuit_checks"][0]["left"], "8")
        self.assertEqual(result["circuit_checks"][0]["right"], "27")

    def test_motzkin_equality_formula_has_the_four_real_sign_choices(self):
        formula = self.check(motzkin())["equality"]["formula"]
        for point in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
            with self.subTest(point=point):
                self.assertTrue(formula_at(formula, point))
        for point in [(0, 0), (0, 1), (1, 0), (1, 2), (2, 1)]:
            with self.subTest(point=point):
                self.assertFalse(formula_at(formula, point))

    def test_choi_lam_odd_inner_exponent_is_accepted(self):
        exponents = [[2, 2, 0], [0, 2, 2], [2, 0, 2], [0, 0, 0]]
        doc = simple_document([[e, "1"] for e in exponents] + [[[1, 1, 1], "-4"]],
                              "proved_sonc", {"circuits": [{
                                  "outer": [{"exp": e, "coeff": "1", "weight": "1/4"}
                                            for e in exponents],
                                  "inner": {"exp": [1, 1, 1], "coeff": "-4"}}],
                                  "remainder": []}, nvars=3)
        result = self.check(doc)
        self.assertEqual(result["circuit_checks"][0]["right"], "256")
        self.assertIn("polynomial_nonpositive", json.dumps(result["equality"]))

    def test_positive_odd_tail_on_real_domain_is_accepted(self):
        doc = simple_document([[[0], "1"], [[2], "1"], [[1], "2"]], "proved_sonc", {
            "circuits": [{"outer": [
                {"exp": [0], "coeff": "1", "weight": "1/2"},
                {"exp": [2], "coeff": "1", "weight": "1/2"}],
                "inner": {"exp": [1], "coeff": "2"}}], "remainder": []})
        result = self.check(doc)
        self.assertTrue(result["verified"])
        self.assertTrue(formula_at(result["equality"]["formula"], [-1]))
        self.assertFalse(formula_at(result["equality"]["formula"], [1]))

    def test_strict_circuit_equality_retains_coordinate_boundary(self):
        # x^2+x^4-x^3 has a strict circuit bound and its only real zero is 0.
        doc = simple_document([[[2], "1"], [[4], "1"], [[3], "-1"]], "proved_sonc", {
            "circuits": [{"outer": [
                {"exp": [2], "coeff": "1", "weight": "1/2"},
                {"exp": [4], "coeff": "1", "weight": "1/2"}],
                "inner": {"exp": [3], "coeff": "-1"}}], "remainder": []})
        equality = self.check(doc)["equality"]
        self.assertFalse(equality["definitely_empty"])
        self.assertTrue(formula_at(equality["formula"], [0]))
        self.assertFalse(formula_at(equality["formula"], [1]))

    def test_odd_outer_exponent_is_allowed_only_on_nonnegative_domain(self):
        doc = simple_document([[[0], "2"], [[3], "1"], [[1], "-3"]], "proved_sonc", {
            "circuits": [{"outer": [
                {"exp": [0], "coeff": "2", "weight": "2/3"},
                {"exp": [3], "coeff": "1", "weight": "1/3"}],
                "inner": {"exp": [1], "coeff": "-3"}}], "remainder": []},
                domain="nonnegative")
        self.assertTrue(self.check(doc)["verified"])
        doc["problem"]["domain"] = "R"
        self.reject(doc)

    def test_wrong_barycenter_is_rejected(self):
        doc = motzkin()
        for term, weight in zip(doc["certificate"]["circuits"][0]["outer"],
                                ["1/2", "1/3", "1/6"]):
            term["weight"] = weight
        self.reject(doc)

    def test_wrong_weight_sum_is_rejected(self):
        doc = motzkin()
        doc["certificate"]["circuits"][0]["outer"][0]["weight"] = "1/2"
        self.reject(doc)

    def test_wrong_inner_exponent_is_rejected(self):
        doc = motzkin()
        doc["certificate"]["circuits"][0]["inner"]["exp"] = [2, 1]
        self.reject(doc)

    def test_wrong_target_exponent_is_rejected(self):
        doc = motzkin()
        doc["problem"]["terms"][0][0] = [4, 4]
        self.reject(doc)

    def test_circuit_bound_forgery_is_rejected(self):
        self.reject(motzkin("-31/10"))

    def test_dependent_outer_exponents_are_rejected(self):
        doc = simple_document([[[0, 0], "1"], [[2, 0], "-1"], [[4, 0], "1"]],
                              "proved_sonc", {"circuits": [{
                                  "outer": [
                                      {"exp": [0, 0], "coeff": "1", "weight": "1/4"},
                                      {"exp": [2, 0], "coeff": "1", "weight": "1/2"},
                                      {"exp": [4, 0], "coeff": "1", "weight": "1/4"}],
                                  "inner": {"exp": [2, 0], "coeff": "-2"}}],
                                  "remainder": []}, nvars=2)
        self.reject(doc)

    def test_duplicate_outer_exponents_are_rejected(self):
        doc = motzkin()
        doc["certificate"]["circuits"][0]["outer"][1]["exp"] = [4, 2]
        self.reject(doc)

    def test_nonpositive_outer_coefficients_and_weights_are_rejected(self):
        for field, value in [("coeff", "-1"), ("coeff", "0"),
                             ("weight", "-1/3"), ("weight", "0")]:
            with self.subTest(field=field, value=value):
                doc = motzkin()
                doc["certificate"]["circuits"][0]["outer"][0][field] = value
                self.reject(doc)

    def test_benign_tail_must_be_encoded_as_remainder(self):
        self.reject(motzkin("3"))

    def test_multiple_circuits_exactly_split_a_vertex_coefficient(self):
        # (1+x^4-2x^2)+(1+y^4-2y^2), constant coefficient split 1+1.
        doc = simple_document([[[0, 0], "2"], [[4, 0], "1"], [[0, 4], "1"],
                               [[2, 0], "-2"], [[0, 2], "-2"]], "proved_sonc", {
            "circuits": [
                {"outer": [{"exp": [0, 0], "coeff": "1", "weight": "1/2"},
                           {"exp": [4, 0], "coeff": "1", "weight": "1/2"}],
                 "inner": {"exp": [2, 0], "coeff": "-2"}},
                {"outer": [{"exp": [0, 0], "coeff": "1", "weight": "1/2"},
                           {"exp": [0, 4], "coeff": "1", "weight": "1/2"}],
                 "inner": {"exp": [0, 2], "coeff": "-2"}}], "remainder": []}, nvars=2)
        self.assertTrue(self.check(doc)["verified"])
        doc["problem"]["terms"][0][1] = "1"
        self.reject(doc)

    def test_positive_monomial_remainder_respects_domain(self):
        doc = simple_document([[[1], "2"]], "proved_sonc", {
            "circuits": [], "remainder": [[[1], "2"]]}, domain="nonnegative")
        self.assertTrue(self.check(doc)["verified"])
        doc["problem"]["domain"] = "R"
        self.reject(doc)

    def test_negative_remainder_is_rejected(self):
        self.reject(simple_document([[[2], "-1"]], "proved_sonc", {
            "circuits": [], "remainder": [[[2], "-1"]]}))

    def test_zero_polynomial_is_accepted(self):
        result = self.check(simple_document([], "proved_sonc", {
            "circuits": [], "remainder": []}))
        self.assertTrue(result["verified"])
        self.assertFalse(result["equality"]["definitely_empty"])

    def test_rational_weighted_sos_identity_is_accepted(self):
        doc = simple_document([[[2], "1/2"], [[1], "1"], [[0], "1/2"]],
                              "proved_sos", {"squares": [{
                                  "weight": "1/2", "terms": [[[1], "1"], [[0], "1"]]}]})
        result = self.check(doc)
        self.assertTrue(result["verified"])
        self.assertEqual(result["equality"]["formula"]["all"][0]["terms"],
                         [[[0], "1"], [[1], "1"]])

    def test_sos_wrong_cross_coefficient_is_rejected(self):
        doc = simple_document([[[2], "1"], [[1], "1"], [[0], "1"]],
                              "proved_sos", {"squares": [{
                                  "weight": "1", "terms": [[[1], "1"], [[0], "1"]]}]})
        self.reject(doc)

    def test_nonpositive_sos_weight_is_rejected(self):
        for value in ["0", "-1"]:
            with self.subTest(value=value):
                self.reject(simple_document([[[2], value]] if value != "0" else [],
                                            "proved_sos", {"squares": [{
                                                "weight": value, "terms": [[[1], "1"]]}]}))

    def test_nonzero_denominator_with_a_real_zero_is_accepted(self):
        doc = simple_document([[[2], "1"]], "proved_rational_sos", {
            "denominator": [[[1], "1"]],
            "squares": [{"weight": "1", "terms": [[[2], "1"]]}]})
        result = self.check(doc)
        self.assertTrue(result["verified"])
        branches = result["equality"]["formula"]["any"]
        self.assertEqual(len(branches), 2)
        self.assertEqual(branches[1]["all"][1], {
            "kind": "polynomial_zero", "terms": [[[2], "1"]]})
        self.assertTrue(formula_at(result["equality"]["formula"], [0]))
        self.assertFalse(formula_at(result["equality"]["formula"], [1]))

    def test_denominator_zero_does_not_create_false_target_zero(self):
        doc = simple_document([[[0], "1"]], "proved_rational_sos", {
            "denominator": [[[1], "1"]],
            "squares": [{"weight": "1", "terms": [[[1], "1"]]}]})
        formula = self.check(doc)["equality"]["formula"]
        self.assertFalse(formula_at(formula, [0]))
        self.assertFalse(formula_at(formula, [1]))

    def test_zero_denominator_is_rejected(self):
        self.reject(simple_document([[[0], "-1"]], "proved_rational_sos", {
            "denominator": [], "squares": []}))

    def test_wrong_rational_sos_identity_is_rejected(self):
        self.reject(simple_document([[[0], "1"], [[2], "1"]], "proved_rational_sos", {
            "denominator": [[[1], "1"]],
            "squares": [{"weight": "1", "terms": [[[2], "1"]]}]}))

    def test_negative_counterexample_is_accepted(self):
        doc = motzkin("-31/10")
        doc["status"] = "counterexample"
        doc["certificate"] = {"point": ["1", "1"], "value": "-1/10"}
        result = self.check(doc)
        self.assertTrue(result["verified"])
        self.assertEqual(result["value"], "-1/10")

    def test_wrong_counterexample_value_is_rejected(self):
        doc = simple_document([[[1], "1"]], "counterexample", {
            "point": ["-1"], "value": "-2"})
        self.reject(doc)

    def test_nonnegative_counterexample_value_is_rejected(self):
        doc = simple_document([[[2], "1"]], "counterexample", {
            "point": ["1"], "value": "1"})
        self.reject(doc)

    def test_counterexample_outside_requested_domain_is_rejected(self):
        doc = simple_document([[[1], "1"]], "counterexample", {
            "point": ["-1"], "value": "-1"}, domain="nonnegative")
        self.reject(doc)

    def test_unknown_is_validated_without_claiming_a_proof(self):
        doc = simple_document([[[2], "1"]], "unknown", {
            "reason": "Circuit budget exhausted", "limits": {"circuits": 0}})
        result = self.check(doc)
        self.assertFalse(result["verified"])
        self.assertEqual(result["status"], "unknown")

    def test_expected_problem_binding_accepts_reordered_terms(self):
        expected = copy.deepcopy(motzkin()["problem"])
        expected["terms"].reverse()
        self.assertTrue(self.check(motzkin(), expected)["verified"])

    def test_expected_problem_binding_rejects_different_target(self):
        expected = copy.deepcopy(motzkin()["problem"])
        expected["terms"][-1][1] = "-31/10"
        self.reject(motzkin(), expected)

    def test_expected_problem_binding_rejects_different_domain(self):
        expected = copy.deepcopy(motzkin()["problem"])
        expected["domain"] = "nonnegative"
        self.reject(motzkin(), expected)

    def test_noncanonical_rationals_and_numeric_values_are_rejected(self):
        for value in ["2/2", "01", "1/1", "-0", "1e0", "0.5", "+1", 1, 1.0, True]:
            with self.subTest(value=value):
                doc = motzkin()
                doc["problem"]["terms"][0][1] = value
                self.reject(doc)

    def test_zero_coefficient_term_is_rejected(self):
        doc = motzkin()
        doc["problem"]["terms"].append([[1, 0], "0"])
        self.reject(doc)

    def test_duplicate_target_exponents_are_rejected(self):
        doc = motzkin()
        doc["problem"]["terms"].append([[0, 0], "1"])
        self.reject(doc)

    def test_float_boolean_negative_and_wrong_length_exponents_are_rejected(self):
        for exponent in [[True, 2], [4.0, 2], [-4, 2], [4], [257, 2]]:
            with self.subTest(exponent=exponent):
                doc = motzkin()
                doc["problem"]["terms"][0][0] = exponent
                self.reject(doc)

    def test_boolean_nvars_is_rejected(self):
        doc = motzkin()
        doc["problem"]["nvars"] = True
        self.reject(doc)

    def test_unrecognized_certificate_claim_is_rejected(self):
        doc = motzkin()
        doc["certificate"]["not_sos"] = True
        self.reject(doc)

    def test_unrecognized_top_level_key_is_rejected(self):
        doc = motzkin()
        doc["equality"] = {"empty": True}
        self.reject(doc)

    def test_wrong_schema_and_status_are_rejected(self):
        for key, value in [("schema", "q70.v2"), ("status", "proved_not_sos")]:
            with self.subTest(key=key):
                doc = motzkin()
                doc[key] = value
                self.reject(doc)

    def test_unknown_limits_reject_nested_claims(self):
        self.reject(simple_document([], "unknown", {
            "reason": "No proof", "limits": {"hidden_claim": {"proved": True}}}))

    def run_cli(self, text, expected_problem=None, isolated_copy=False):
        self.assertTrue(CHECKER_PATH.is_file(),
                        "The independent checker has not been implemented")
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            document = folder / "certificate.json"
            document.write_text(text, encoding="utf-8")
            checker = CHECKER_PATH
            if isolated_copy:
                checker = folder / "checker.py"
                checker.write_bytes(CHECKER_PATH.read_bytes())
                (folder / "fractions.py").write_text("raise RuntimeError('Sibling import')\n")
                (folder / "json.py").write_text("raise RuntimeError('Sibling import')\n")
            command = [sys.executable, "-I", str(checker), str(document)]
            if expected_problem is not None:
                problem = folder / "problem.json"
                problem.write_text(json.dumps(expected_problem), encoding="utf-8")
                command.extend(["--problem", str(problem)])
            return subprocess.run(command, cwd=folder, text=True, capture_output=True,
                                  timeout=15)

    def test_isolated_cli_requires_only_checker_and_stdlib(self):
        result = self.run_cli(json.dumps(motzkin()), isolated_copy=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["verified"])

    def test_cli_duplicate_json_keys_are_rejected(self):
        text = json.dumps(motzkin()).replace('"schema": "q70.v1"',
                                            '"schema": "wrong", "schema": "q70.v1"')
        result = self.run_cli(text)
        self.assertEqual(result.returncode, 1)
        self.assertFalse(json.loads(result.stdout)["verified"])

    def test_cli_unknown_exits_two(self):
        doc = simple_document([], "unknown", {"reason": "Search budget", "limits": {}})
        result = self.run_cli(json.dumps(doc))
        self.assertEqual(result.returncode, 2)
        self.assertFalse(json.loads(result.stdout)["verified"])

    def test_cli_binding_rejects_different_problem(self):
        expected = motzkin("-31/10")["problem"]
        result = self.run_cli(json.dumps(motzkin()), expected)
        self.assertEqual(result.returncode, 1)

    def test_cli_nonfinite_json_is_rejected(self):
        text = json.dumps(motzkin()).replace('"nvars": 2', '"nvars": NaN')
        result = self.run_cli(text)
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
