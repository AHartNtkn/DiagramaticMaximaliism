"""Executable checks of the constructions; finite checks do not assert scope."""

from copy import deepcopy
from fractions import Fraction
import unittest

import combinatorial as c


def count(left, right, variables=None):
    return {"kind": "count", "variables": variables or {"n": "positive_integer"},
            "conclusion": {"rel": "eq", "left": left, "right": right}}


def tilings(height, tiles, coefficients=(1, 1), initial=(1, 1), checkerboard=False):
    board = {"height": height, "length": "n", "tiles": tiles}
    if checkerboard:
        board["coloring"] = "checkerboard"
    return {"kind": "tiling_recurrence", "variables": {"n": "nonnegative_integer"},
            "board": board, "conclusion": {"coefficients": list(coefficients), "initial": list(initial)}}


class CombinatorialTests(unittest.TestCase):
    def test_odd_border_affine_maps_and_inverse(self):
        claim = count(["sum", "k", 1, "n", ["add", ["mul", 2, "k"], -1]], ["pow", "n", 2])
        result = c.discover(claim)
        self.assertEqual(result["status"], "proved")
        certificate = result["certificate"]
        self.assertEqual(certificate["axes"], [[1, 0], [1, 0]])
        for n in (1, 2, 7):
            image = []
            for k in range(1, n + 1):
                for tile in range(2 * k - 1):
                    point = c.border_forward(certificate, k, 0, tile)
                    self.assertEqual(c.border_inverse(certificate, *point), (k, 0, tile))
                    image.append(point)
            self.assertEqual(len(image), len(set(image)))
            self.assertEqual(set(image), {(x, y) for x in range(n) for y in range(n)})

    def test_two_copies_are_flattened_before_border_cut(self):
        claim = count(["mul", 2, ["sum", "k", 1, "n", "k"]], ["mul", "n", ["add", "n", 1]])
        result = c.discover(claim)
        self.assertEqual(result["status"], "proved")
        certificate = result["certificate"]
        self.assertEqual(certificate["axes"], [[1, 0], [1, 1]])
        for n in (1, 4):
            image = set()
            for k in range(1, n + 1):
                for copy in range(2):
                    for tile in range(k):
                        point = c.border_forward(certificate, k, copy, tile)
                        self.assertEqual(c.border_inverse(certificate, *point), (k, copy, tile))
                        image.add(point)
            self.assertEqual(image, {(x, y) for x in range(n) for y in range(n + 1)})
        self.assertEqual(c.border_forward(certificate, 2, 1, 0), (1, 2))
        self.assertEqual(c.border_forward(certificate, 2, 1, 1), (0, 2))

    def test_nonunit_border_growth_is_derived(self):
        claim = count(["sum", "k", 1, "n", ["add", ["mul", 12, "k"], -6]], ["mul", 6, ["pow", "n", 2]])
        result = c.discover(claim)
        self.assertEqual(result["status"], "proved")
        certificate = result["certificate"]
        self.assertEqual(certificate["axes"], [[2, 0], [3, 0]])
        for k in range(1, 4):
            for tile in range(12 * k - 6):
                point = c.border_forward(certificate, k, 0, tile)
                self.assertEqual(c.border_inverse(certificate, *point), (k, 0, tile))

    def test_empty_parameter_and_empty_border_pieces(self):
        claim = count(["mul", 2, ["sum", "k", 1, "n", "k"]], ["add", ["pow", "n", 2], "n"],
                      {"n": "nonnegative_integer"})
        result = c.discover(claim)
        self.assertEqual(result["status"], "proved")
        self.assertEqual(c.evaluate(claim["conclusion"]["left"], {"n": 0}), 0)
        self.assertEqual(result["certificate"]["base_rectangle"], [0, 1])

    def test_grid_distributivity_two_and_three_dimensions(self):
        for names in (("a", "b"), ("a", "b", "c")):
            right = ["add", *[["pow", name, 2] for name in names],
                     *[["mul", 2, names[i], names[j]] for i in range(len(names)) for j in range(i + 1, len(names))]]
            claim = count(["pow", ["add", *names], 2], right, {name: "nonnegative_integer" for name in names})
            result = c.discover(claim)
            self.assertEqual(result["status"], "proved")
            certificate = result["certificate"]
            self.assertEqual(len(certificate["pieces"]), len(names) ** 2)
            self.assertEqual(certificate["measure"], "cardinality")
            self.assertEqual(sum(term["count"] for term in certificate["target_multiplicities"]), len(names) ** 2)
            assignment = {name: index for index, name in enumerate(names)}
            for piece in certificate["pieces"]:
                offset = [c.evaluate(value, assignment) for value in piece["offset"]]
                size = [assignment[name] for name in piece["size"]]
                for x in range(size[0]):
                    for y in range(size[1]):
                        source = dict(assignment, **{"@x": offset[0] + x, "@y": offset[1] + y})
                        u, v = [c.evaluate(formula, source) for formula in piece["forward"]]
                        restored = [c.evaluate(formula, dict(assignment, **{"@u": u, "@v": v})) for formula in piece["inverse"]]
                        self.assertEqual(restored, [offset[0] + x, offset[1] + y])

    def test_continuous_grid_with_zero_dimension(self):
        claim = count(["pow", ["add", "a", "b"], 2],
                      ["add", ["pow", "a", 2], ["mul", 2, "a", "b"], ["pow", "b", 2]],
                      {"a": "nonnegative_real", "b": "nonnegative_real"})
        result = c.discover(claim)
        self.assertEqual(result["status"], "proved")
        self.assertEqual(result["certificate"]["measure"], "area")
        self.assertEqual(c.evaluate(claim["conclusion"]["left"], {"a": 0, "b": Fraction(2, 3)}), Fraction(4, 9))

    def test_perturbed_count_returns_actual_leftover(self):
        claim = count(["sum", "k", 1, "n", ["add", ["mul", 2, "k"], -1]], ["add", ["pow", "n", 2], 1])
        result = c.discover(claim)
        self.assertEqual(result["status"], "counterexample")
        certificate = result["certificate"]
        self.assertEqual(certificate["assignment"], {"n": 1})
        self.assertEqual(certificate["unmatched"], {"side": "right", "first_cell": [1, 0], "cell_count": 1})

    def test_profile_path_bijection_monomino_and_horizontal(self):
        claim = tilings(1, [[[0, 0]], [[0, 0], [1, 0]]])
        result = c.discover(claim)
        self.assertEqual(result["status"], "proved")
        certificate = result["certificate"]
        self.assertEqual(certificate["states"], [0, 1])
        self.assertEqual(certificate["adjacency"], [[1, 1], [1, 0]])
        self.assertEqual(certificate["matrix_powers"][2], [[2, 1], [1, 1]])
        self.assertEqual(c.profile_counts(certificate, 7), [1, 1, 2, 3, 5, 8, 13, 21])

    def test_checkerboard_dominoes_use_same_structural_rules(self):
        claim = tilings(2, [[[0, 0], [1, 0]], [[0, 0], [0, 1]]], checkerboard=True)
        result = c.discover(claim)
        self.assertEqual(result["status"], "proved")
        certificate = result["certificate"]
        self.assertEqual(certificate["states"], [0, 3])
        self.assertEqual(certificate["adjacency"], [[1, 1], [1, 0]])
        self.assertEqual(certificate["scope"]["color_at"], ["mod", ["add", "@x", "@y"], 2])
        self.assertEqual(c.profile_counts(certificate, 0), [1])
        self.assertEqual(c.profile_counts(certificate, 1), [1, 1])

    def test_profile_recurrence_and_initial_mutations(self):
        for coefficients, initial, expected_width in (((1, 2), (1, 1), 2), ((1, 1), (1, 2), 1)):
            claim = tilings(1, [[[0, 0]], [[0, 0], [1, 0]]], coefficients, initial)
            result = c.discover(claim)
            self.assertEqual(result["status"], "counterexample")
            self.assertEqual(result["certificate"]["n"], expected_width)
            self.assertNotEqual(result["certificate"]["actual_count"], result["certificate"]["claimed_count"])

    def test_matrix_identity_is_required_after_finite_counts(self):
        # Width-three dominoes have a larger transfer matrix; this tests an
        # unsupported recurrence, not a bounded-sample substitute for induction.
        claim = tilings(3, [[[0, 0], [1, 0]], [[0, 0], [0, 1]]], (0, 4, 0, -1), (1, 0, 3, 0))
        result = c.discover(claim)
        self.assertIn(result["status"], ("proved", "unknown"))
        if result["status"] == "proved":
            self.assertEqual(result["certificate"]["matrix_powers"][4], result["certificate"]["matrix_linear_combination"])

    def test_ablations_remove_the_uniform_construction(self):
        border = count(["sum", "k", 1, "n", ["add", ["mul", 2, "k"], -1]], ["pow", "n", 2])
        profile = tilings(1, [[[0, 0]], [[0, 0], [1, 0]]])
        for rule in c.RULES:
            self.assertEqual(c.discover(border, {rule})["status"], "unknown")
            self.assertEqual(c.discover(profile, {rule})["status"], "unknown")

    def test_titles_and_variable_renaming_do_not_dispatch(self):
        claim = count(["sum", "j", 1, "z", ["add", ["mul", 2, "j"], -1]], ["pow", "z", 2],
                      {"z": "positive_integer"})
        baseline = c.discover(claim)
        claim["title"] = "A completely unrelated theorem name"
        self.assertEqual(c.discover(claim), baseline)
        self.assertEqual(baseline["status"], "proved")

    def test_map_binders_cannot_capture_input_variables(self):
        for names in (("x", "y"), ("u", "v"), ("copy", "tile"), ("z", "x")):
            a, b = names
            claim = count(["pow", ["add", a, b], 2],
                          ["add", ["pow", a, 2], ["mul", 2, a, b], ["pow", b, 2]],
                          {a: "nonnegative_integer", b: "nonnegative_integer"})
            result = c.discover(claim)
            self.assertEqual(result["status"], "proved")
            piece = result["certificate"]["pieces"][-1]
            assignment = {a: 2, b: 3, "@x": 3, "@y": 4}
            u, v = [c.evaluate(formula, assignment) for formula in piece["forward"]]
            restored = [c.evaluate(formula, dict(assignment, **{"@u": u, "@v": v})) for formula in piece["inverse"]]
            self.assertEqual(restored, [3, 4])
        malformed = count(["pow", "@x", 2], ["pow", "@x", 2], {"@x": "nonnegative_integer"})
        self.assertEqual(c.discover(malformed)["status"], "unknown")

    def test_negative_proposed_count_does_not_forge_unsigned_leftover(self):
        claim = tilings(1, [[[0, 0]], [[0, 0], [1, 0]]], coefficients=(-1,), initial=(1,))
        result = c.discover(claim)
        self.assertEqual(result["status"], "unknown")
        self.assertIn("negative target counts", result["reason"])

    def test_unsupported_shapes_and_negative_dimensions_fail_honestly(self):
        malformed = tilings(1, [[[0, 0], [2, 0]]])
        self.assertEqual(c.discover(malformed)["status"], "unknown")
        malformed = tilings(1, [[[0, 0]], [[0, 0]]])
        self.assertEqual(c.discover(malformed)["status"], "unknown")
        claim = count(["pow", ["add", "a", "b"], 2],
                      ["add", ["pow", "a", 2], ["mul", 2, "a", "b"], ["pow", "b", 2]],
                      {"a": "real", "b": "real"})
        self.assertEqual(c.discover(claim)["status"], "unknown")


if __name__ == "__main__":
    unittest.main()
