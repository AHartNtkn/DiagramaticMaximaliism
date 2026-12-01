"""Adversarial checks of the independently implemented count proof kernel."""

from copy import deepcopy
import importlib
import unittest

import combinatorial as proposer

try:
    kernel = importlib.import_module("check_count_part")
except ModuleNotFoundError:
    kernel = None


def count_claim(left, right, variables=None):
    return {"kind": "count", "variables": variables or {"n": "positive_integer"},
            "conclusion": {"rel": "eq", "left": left, "right": right}}


def profile_claim(height=1, tiles=None, coefficients=None, initial=None, coloring=None):
    board = {"height": height, "length": "n",
             "tiles": tiles if tiles is not None else [[[0, 0]], [[0, 0], [1, 0]]]}
    if coloring is not None:
        board["coloring"] = coloring
    return {"kind": "tiling_recurrence", "variables": {"n": "nonnegative_integer"},
            "board": board,
            "conclusion": {"coefficients": coefficients if coefficients is not None else [1, 1],
                           "initial": initial if initial is not None else [1, 1]}}


def odd_claim(parameter="n", index="k"):
    return count_claim(["sum", index, 1, parameter, ["add", ["mul", 2, index], -1]],
                       ["pow", parameter, 2], {parameter: "nonnegative_integer"})


def grid_claim(names=("a", "b"), domain="nonnegative_real"):
    right = ["add", *[["pow", name, 2] for name in names],
             *[["mul", 2, names[i], names[j]] for i in range(len(names))
               for j in range(i + 1, len(names))]]
    return count_claim(["pow", ["add", *names], 2], right,
                       {name: domain for name in names})


class CountCheckerTests(unittest.TestCase):
    def function(self, name):
        self.assertIsNotNone(kernel, "The independent count checker has not been implemented")
        self.assertTrue(hasattr(kernel, name), "Missing proof-checking entry point " + name)
        return getattr(kernel, name)

    def accept(self, claim, expected="proved"):
        result = proposer.discover(claim)
        self.assertEqual(result["status"], expected)
        method = self.function("verify_profile" if claim["kind"] == "tiling_recurrence" else "verify_count")
        method(claim, result["certificate"], result["status"])
        return result["certificate"]

    def reject(self, claim, cert, status="proved"):
        method = self.function("verify_profile" if claim["kind"] == "tiling_recurrence" else "verify_count")
        with self.assertRaises(ValueError):
            method(claim, cert, status)

    def test_universal_borders_include_empty_and_nonunit_cases(self):
        claims = [
            odd_claim(),
            odd_claim("z", "j"),
            count_claim(["mul", 2, ["sum", "k", 1, "n", "k"]],
                        ["mul", "n", ["add", "n", 1]], {"n": "nonnegative_integer"}),
            count_claim(["sum", "k", 1, "n", ["add", ["mul", 12, "k"], -6]],
                        ["mul", 6, ["pow", "n", 2]]),
        ]
        for claim in claims:
            with self.subTest(claim=claim):
                self.accept(claim)

    def test_wrong_border_cut_map_inverse_or_base_is_rejected(self):
        claim = odd_claim()
        cert = self.accept(claim)
        mutations = []
        for field, replacement in (("cut", 0), ("base_rectangle", [1, 1])):
            altered = deepcopy(cert)
            altered[field] = replacement
            mutations.append(altered)
        altered = deepcopy(cert)
        altered["pieces"][0]["forward"][0] = ["add", altered["pieces"][0]["forward"][0], 1]
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["pieces"][1]["inverse"] = 0
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["copy_flatten"]["forward"] = 0
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["scope"]["parameter_lower_bound"] = 1
        mutations.append(altered)
        for altered in mutations:
            with self.subTest(altered=altered):
                self.reject(claim, altered)

    def test_wrong_source_or_unbound_expression_is_rejected(self):
        claim = odd_claim()
        cert = self.accept(claim)
        changed = deepcopy(claim)
        changed["conclusion"]["right"] = ["add", ["pow", "n", 2], 1]
        self.reject(changed, cert)
        changed = deepcopy(claim)
        changed["conclusion"]["right"] = ["add", ["pow", "n", 2], "missing", ["mul", -1, "missing"]]
        self.reject(changed, cert)
        changed = deepcopy(claim)
        changed["variables"]["n"] = "real"
        self.reject(changed, cert)

    def test_continuous_and_discrete_grid_bijections(self):
        self.accept(grid_claim())
        self.accept(grid_claim(("a", "b", "c"), "nonnegative_integer"))
        self.accept(grid_claim(("x", "y", "u")))

    def test_missing_grid_tile_or_wrong_copy_cut_or_map_is_rejected(self):
        claim = grid_claim()
        cert = self.accept(claim)
        mutations = []
        altered = deepcopy(cert)
        altered["pieces"].pop()
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["cuts"][0][1] = 0
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["pieces"][2]["target_copy"] = altered["pieces"][1]["target_copy"]
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["pieces"][1]["forward"][0] = 0
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["pieces"][1]["inverse"][0] = 0
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["target_multiplicities"][0]["count"] += 1
        mutations.append(altered)
        for altered in mutations:
            with self.subTest(altered=altered):
                self.reject(claim, altered)

    def test_exact_leftover_requires_legal_assignment_and_bound_geometry(self):
        claim = odd_claim()
        claim["conclusion"]["right"] = ["add", ["pow", "n", 2], 1]
        cert = self.accept(claim, "counterexample")
        for field, value in (("matched_count", cert["matched_count"] + 1),
                             ("left_count", cert["left_count"] + 1)):
            altered = deepcopy(cert)
            altered[field] = value
            self.reject(claim, altered, "counterexample")
        altered = deepcopy(cert)
        altered["unmatched"]["first_cell"][0] += 1
        self.reject(claim, altered, "counterexample")
        altered = deepcopy(cert)
        altered["assignment"]["n"] = -1
        self.reject(claim, altered, "counterexample")
        altered_claim = deepcopy(claim)
        altered_claim["hypotheses"] = [{"rel": "ge", "left": "n", "right": 100}]
        self.reject(altered_claim, cert, "counterexample")
        self.reject(claim, cert, "proved")

    def test_finite_profile_edges_matrix_and_initial_values_are_checked(self):
        self.accept(profile_claim())
        self.accept(profile_claim(2, [[[0, 0], [1, 0]], [[0, 0], [0, 1]]], coloring="checkerboard"))
        self.accept(profile_claim(1, [[[0, 0]]], [1], [1]))

    def test_profile_missing_edge_cannot_change_a_finite_language(self):
        monomino = profile_claim(1, [[[0, 0]]], [1], [1])
        cert = self.accept(monomino)
        rebound = deepcopy(monomino)
        rebound["board"]["tiles"].append([[0, 0], [1, 0]])
        # Every matrix identity still holds for the forged singleton graph;
        # completeness against the actual allowed placements must reject it.
        self.reject(rebound, cert)

    def test_profile_duplicate_or_forged_edges_and_matrices_are_rejected(self):
        claim = profile_claim()
        cert = self.accept(claim)
        mutations = []
        altered = deepcopy(cert)
        altered["edges"].append(deepcopy(altered["edges"][0]))
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["edges"][0]["to"] = 63
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["adjacency"][0][0] += 1
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["matrix_powers"][2][0][0] += 1
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["initial"][0] = 0
        mutations.append(altered)
        altered = deepcopy(cert)
        altered["scope"]["end_mask"] = 1
        mutations.append(altered)
        for altered in mutations:
            with self.subTest(altered=altered):
                self.reject(claim, altered)

    def test_profile_counterexample_recounts_and_checks_leftover(self):
        claim = profile_claim(coefficients=[1, 2])
        cert = self.accept(claim, "counterexample")
        self.assertEqual((cert["n"], cert["actual_count"], cert["claimed_count"]), (2, 2, 3))
        altered = deepcopy(cert)
        altered["counts"][-1] += 1
        self.reject(claim, altered, "counterexample")
        altered = deepcopy(cert)
        altered["unmatched"]["cell_count"] += 1
        self.reject(claim, altered, "counterexample")
        altered = deepcopy(cert)
        altered["board_size"][1] += 1
        self.reject(claim, altered, "counterexample")

    def test_malformed_or_outside_profile_scope_is_rejected(self):
        claim = profile_claim()
        cert = self.accept(claim)
        mutations = []
        altered = deepcopy(claim)
        altered["board"]["tiles"].append(deepcopy(altered["board"]["tiles"][0]))
        mutations.append(altered)
        altered = deepcopy(claim)
        altered["board"]["tiles"][1][1][0] = 2
        mutations.append(altered)
        altered = deepcopy(claim)
        altered["board"]["height"] = True
        mutations.append(altered)
        altered = deepcopy(claim)
        altered["board"]["coloring"] = "constraints-not-rendering"
        mutations.append(altered)
        for altered in mutations:
            with self.subTest(altered=altered):
                self.reject(altered, cert)

    def test_degree_obstruction_is_exact_and_grammar_relative(self):
        method = self.function("verify_count_obstruction")
        claim = count_claim(["pow", "a", 3], ["mul", "a", "a", "a"], {"a": "nonnegative_real"})
        cert = {"type": "count_degree_obstruction", "degrees": [3, 3],
                "constructors": ["lattice_border", "lattice_grid"]}
        method(claim, cert, "no_proof_in_grammar")
        for alteration in (dict(cert, degrees=[4, 3]), dict(cert, constructors=["lattice_grid"])):
            with self.assertRaises(ValueError):
                method(claim, alteration, "no_proof_in_grammar")
        with self.assertRaises(ValueError):
            method(claim, cert, "proved")
        low_degree = count_claim(["pow", "a", 2], ["mul", "a", "a"], {"a": "nonnegative_real"})
        with self.assertRaises(ValueError):
            method(low_degree, cert, "no_proof_in_grammar")

    def test_non_ascii_numbers_and_undeclared_local_names_are_rejected(self):
        claim = grid_claim()
        cert = self.accept(claim)
        changed = deepcopy(claim)
        changed["conclusion"]["right"] = ["mul", "١/٢", changed["conclusion"]["right"]]
        self.reject(changed, cert)
        changed = deepcopy(claim)
        changed["variables"]["@x"] = "nonnegative_real"
        self.reject(changed, cert)

    def test_cancellation_cannot_hide_an_out_of_scope_euclidean_argument(self):
        claim = odd_claim()
        claim["variables"]["unused_real"] = "nonnegative_real"
        cert = self.accept(claim)
        altered = deepcopy(cert)
        altered["pieces"][0]["forward"][0] = [
            "add", altered["pieces"][0]["forward"][0],
            ["mul", 0, ["floordiv", "unused_real", 1]],
        ]
        self.reject(claim, altered)

    def test_unknown_claim_constraints_cannot_be_silently_ignored(self):
        claim = odd_claim()
        cert = self.accept(claim)
        claim["additional_constraints"] = [{"rel": "eq", "left": "n", "right": -1}]
        self.reject(claim, cert)


if __name__ == "__main__":
    unittest.main()
