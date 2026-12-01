"""Exact nonmembership claims, with hand-derived positive and forged controls."""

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
CHECKER_PATH = HERE / "obstruction_checker.py"
_CHECKER = None


def problem(nvars, terms):
    return {"nvars": nvars, "domain": "R", "terms": terms}


def nonsos_doc(raw, basis, flips=(), zeros=()):
    return {"schema": "q70.obstruction.v1", "problem": raw, "kind": "not_sos",
            "certificate": {"half_newton_basis": basis, "sign_flips": list(flips),
                            "zeros": list(zeros)}}


def motzkin():
    return nonsos_doc(problem(2, [
        [[4, 2], "1"], [[2, 4], "1"], [[0, 0], "1"], [[2, 2], "-3"]]),
        [[0, 0], [1, 1], [1, 2], [2, 1]])


def choi_lam():
    return nonsos_doc(problem(3, [
        [[2, 2, 0], "1"], [[2, 0, 2], "1"], [[0, 2, 2], "1"],
        [[0, 0, 0], "1"], [[1, 1, 1], "-4"]]),
        [[0, 0, 0], [0, 1, 1], [1, 0, 1], [1, 1, 0]])


def multiple():
    return nonsos_doc(problem(2, [
        [[0, 0], "1"], [[4, 2], "2"], [[2, 4], "2"], [[6, 6], "1"],
        [[2, 2], "-3"], [[4, 4], "-3"]]),
        [[0, 0], [1, 1], [1, 2], [2, 1], [2, 2], [3, 3]],
        flips=[0, 1], zeros=[["1", "1"]])


def nons_onc():
    return {"schema": "q70.obstruction.v1", "problem": problem(3, [
        [[2, 0, 0], "1"], [[0, 2, 0], "1"], [[0, 0, 2], "1"],
        [[1, 1, 0], "2"], [[1, 0, 1], "2"], [[0, 1, 1], "2"]]),
        "kind": "not_sonc_quadratic", "certificate": {
            "diagonal_weights": ["1", "1", "1"],
            "cross_weights": [[[0, 1], "-1"], [[0, 2], "-1"], [[1, 2], "-1"]]}}


class ObstructionTests(unittest.TestCase):
    def check(self, doc, expected_problem=None):
        global _CHECKER
        self.assertTrue(CHECKER_PATH.is_file(), "Standalone obstruction checker is not implemented")
        if _CHECKER is None:
            spec = importlib.util.spec_from_file_location("q70_test_obstruction_impl", CHECKER_PATH)
            _CHECKER = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(_CHECKER)
        return _CHECKER.check_document(doc, expected_problem)

    def reject(self, doc, expected_problem=None):
        with self.assertRaises(ValueError):
            self.check(doc, expected_problem)

    def test_motzkin_forces_a_negative_gram_diagonal(self):
        result = self.check(motzkin())
        self.assertTrue(result["verified"])
        self.assertEqual(result["obstruction"]["type"], "negative_diagonal")
        self.assertEqual(result["obstruction"]["exponent"], [1, 1])
        self.assertEqual(result["obstruction"]["value"], "-3")
        self.assertTrue(result["obstruction"]["linear_witness"])

    def test_choi_lam_has_inconsistent_coefficient_equations(self):
        result = self.check(choi_lam())
        self.assertTrue(result["verified"])
        self.assertEqual(result["obstruction"]["type"], "linear_inconsistency")
        self.assertNotEqual(result["obstruction"]["right"], "0")

    def test_multicircuit_parity_and_zero_kernel_are_inconsistent(self):
        result = self.check(multiple())
        self.assertTrue(result["verified"])
        self.assertEqual(result["obstruction"]["type"], "linear_inconsistency")
        self.assertEqual(result["basis_size"], 6)
        self.assertEqual(result["kernel_points"], 1)

    def test_reported_linear_witnesses_replay_without_elimination(self):
        for document in [motzkin(), choi_lam(), multiple()]:
            result = self.check(document)
            left = [Fraction(0)] * len(result["gram_variables"])
            right = Fraction(0)
            obstruction = result["obstruction"]
            for equation_index, weight in obstruction["linear_witness"]:
                equation = result["gram_equations"][equation_index]
                weight = Fraction(weight)
                right += weight * Fraction(equation["right"])
                for variable_index, coefficient in equation["left"]:
                    left[variable_index] += weight * Fraction(coefficient)
            if obstruction["type"] == "linear_inconsistency":
                self.assertTrue(all(value == 0 for value in left))
                self.assertEqual(right, Fraction(obstruction["right"]))
                self.assertNotEqual(right, 0)
            else:
                entry = result["gram_variables"].index(obstruction["entry"])
                self.assertEqual(left[entry], 1)
                self.assertTrue(all(value == 0 for index, value in enumerate(left) if index != entry))
                self.assertEqual(right, Fraction(obstruction["value"]))
                self.assertLess(right, 0)

    def test_basis_omission_cannot_forge_a_smaller_gram_problem(self):
        doc = motzkin()
        doc["certificate"]["half_newton_basis"].remove([1, 1])
        self.reject(doc)

    def test_spurious_basis_exponent_is_rejected(self):
        doc = motzkin()
        doc["certificate"]["half_newton_basis"].append([1, 0])
        self.reject(doc)

    def test_duplicate_basis_exponent_is_rejected(self):
        doc = motzkin()
        doc["certificate"]["half_newton_basis"].append([1, 1])
        self.reject(doc)

    def test_basis_order_does_not_change_the_claim(self):
        doc = motzkin()
        doc["certificate"]["half_newton_basis"].reverse()
        self.assertTrue(self.check(doc)["verified"])

    def test_false_zero_is_rejected_before_kernel_inference(self):
        doc = multiple()
        doc["certificate"]["zeros"] = [["0", "0"]]
        self.reject(doc)

    def test_false_sign_symmetry_is_rejected(self):
        doc = choi_lam()
        doc["certificate"]["sign_flips"] = [0]
        self.reject(doc)

    def test_duplicate_sign_symmetry_is_rejected(self):
        doc = multiple()
        doc["certificate"]["sign_flips"] = [0, 0]
        self.reject(doc)

    def test_real_sos_cannot_pass_as_a_gram_obstruction(self):
        doc = nonsos_doc(problem(2, [[[2, 0], "1"], [[1, 1], "2"], [[0, 2], "1"]]),
                         [[0, 1], [1, 0]], zeros=[["1", "-1"]])
        self.reject(doc)

    def test_quadratic_dual_separates_the_three_variable_square(self):
        result = self.check(nons_onc())
        self.assertTrue(result["verified"])
        self.assertEqual(result["functional_value"], "-3")

    def test_invalid_quadratic_dual_bound_is_rejected(self):
        doc = nons_onc()
        doc["certificate"]["cross_weights"][0][1] = "-2"
        self.reject(doc)

    def test_negative_dual_diagonal_weight_is_rejected(self):
        doc = nons_onc()
        doc["certificate"]["diagonal_weights"][0] = "-1"
        self.reject(doc)

    def test_nonseparating_functional_is_rejected(self):
        doc = nons_onc()
        for term in doc["certificate"]["cross_weights"]:
            term[1] = "1"
        self.reject(doc)

    def test_missing_cross_weight_is_rejected(self):
        doc = nons_onc()
        doc["certificate"]["cross_weights"].pop()
        self.reject(doc)

    def test_duplicate_cross_weight_is_rejected(self):
        doc = nons_onc()
        doc["certificate"]["cross_weights"][1][0] = [0, 1]
        self.reject(doc)

    def test_nonquadratic_source_is_rejected(self):
        doc = nons_onc()
        doc["problem"]["terms"][0][0] = [4, 0, 0]
        self.reject(doc)

    def test_orthant_domain_does_not_use_real_sonc_duality(self):
        doc = nons_onc()
        doc["problem"]["domain"] = "nonnegative"
        self.reject(doc)

    def test_independent_problem_binding_rejects_another_polynomial(self):
        expected = copy.deepcopy(motzkin()["problem"])
        expected["terms"][-1][1] = "-2"
        self.reject(motzkin(), expected)

    def test_malformed_coefficient_exponent_and_keys_are_rejected(self):
        for kind in ["float", "boolean", "duplicate", "key"]:
            with self.subTest(kind=kind):
                doc = motzkin()
                if kind == "float":
                    doc["problem"]["terms"][0][1] = 1.0
                elif kind == "boolean":
                    doc["certificate"]["half_newton_basis"][0][0] = False
                elif kind == "duplicate":
                    doc["problem"]["terms"].append([[0, 0], "1"])
                else:
                    doc["certificate"]["trust_me"] = "non-SOS"
                self.reject(doc)

    def test_true_sonc_quadratic_cannot_be_separated(self):
        doc = nons_onc()
        doc["problem"] = problem(3, [
            [[2, 0, 0], "1"], [[0, 2, 0], "1"], [[1, 1, 0], "2"]])
        self.reject(doc)

    def run_cli(self, content, expected=None):
        self.assertTrue(CHECKER_PATH.is_file(), "Standalone obstruction checker is not implemented")
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            checker = folder / "obstruction_checker.py"
            checker.write_bytes(CHECKER_PATH.read_bytes())
            (folder / "checker.py").write_text("raise RuntimeError('Sibling import')\n")
            (folder / "fractions.py").write_text("raise RuntimeError('Sibling import')\n")
            docfile = folder / "document.json"
            docfile.write_text(content, encoding="utf-8")
            command = [sys.executable, "-I", str(checker), str(docfile)]
            if expected is not None:
                inputfile = folder / "problem.json"
                inputfile.write_text(json.dumps(expected), encoding="utf-8")
                command.extend(["--problem", str(inputfile)])
            return subprocess.run(command, cwd=folder, text=True, capture_output=True, timeout=20)

    def test_isolated_cli_verifies_all_four_controls(self):
        bundle = {"schema": "q70.obstruction_bundle.v1", "documents": [
            motzkin(), choi_lam(), multiple(), nons_onc()]}
        result = self.run_cli(json.dumps(bundle))
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        parsed = json.loads(result.stdout)
        self.assertTrue(parsed["verified"])
        self.assertEqual(len(parsed["results"]), 4)

    def test_cli_binding_is_enforced(self):
        result = self.run_cli(json.dumps(motzkin()), choi_lam()["problem"])
        self.assertEqual(result.returncode, 1)

    def test_duplicate_json_keys_are_rejected(self):
        content = json.dumps(motzkin()).replace('"kind": "not_sos"',
                                                '"kind": "wrong", "kind": "not_sos"')
        result = self.run_cli(content)
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
