"""Behavioral tests for exact semialgebraic decisions and witnesses.

Run with ``python -m unittest discover -s q104 -p 'test_exact.py' -v``.
The fixtures use explicit equations with independently known real solutions.
"""

from fractions import Fraction
import importlib
import json
import unittest


try:
    exact = importlib.import_module("q104.exact")
except ModuleNotFoundError:
    try:
        exact = importlib.import_module("exact")
    except ModuleNotFoundError:
        exact = None


def atom(operation, index):
    return {"op": operation, "poly": index}


def conjunction(*arguments):
    return {"op": "and", "args": list(arguments)}


def algebraic(polynomial, lower, upper, expression=None):
    return {
        "type": "real_algebraic",
        "defining_polynomial": polynomial,
        "isolating_interval": [lower, upper],
        "expression": ["0", "1"] if expression is None else expression,
        "squarefree": True,
    }


class ExactDecisionTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(exact, "the exact algebra decision module is missing")

    def test_positive_irrational_root_is_an_exact_witness(self):
        polynomials = [[["1", 2], ["-2", 0]], [["1", 1]]]
        result = exact.sat(polynomials, conjunction(atom("=", 0), atom(">", 1)), 1)
        self.assertTrue(result["satisfiable"])
        self.assertEqual(result["signs"], [0, 1])
        point = exact.deserialize_sample(json.loads(json.dumps(result["sample"])))
        self.assertEqual(exact.ra_sgn(point[0] * point[0] - 2), 0)
        self.assertEqual(exact.ra_sgn(point[0]), 1)
        self.assertIsInstance(result["sample"][0], dict)

    def test_repeated_root_is_retained_and_has_no_negative_sector(self):
        # (x - 1)^4 is nonnegative, and vanishes only at x = 1.
        fourth_power = [["1", 4], ["-4", 3], ["6", 2], ["-4", 1], ["1", 0]]
        decision = exact.decide([fourth_power], atom(">=", 0), 1)
        self.assertTrue(decision["universal"])
        root = exact.sat([fourth_power], atom("=", 0), 1)
        self.assertEqual(root["sample"], ["1"])
        self.assertFalse(exact.sat([fourth_power], atom("<", 0), 1)["satisfiable"])

    def test_nullification_retains_the_entire_zero_fiber(self):
        # xy specializes to the zero polynomial over the section x = 0.
        polynomials = [
            [["1", 1, 1]],
            [["1", 1, 0]],
            [["1", 0, 1], ["-2", 0, 0]],
        ]
        formula = conjunction(atom("=", 0), atom("=", 1), atom(">", 2))
        decision = exact.decide(polynomials, formula, 2)
        self.assertTrue(decision["existential"])
        sample = exact.deserialize_sample(decision["satisfying_sample"])
        self.assertEqual(sample[0], 0)
        self.assertEqual(exact.ra_sgn(sample[1] - 2), 1)
        zero_parents = [
            cell for cell in decision["cells"]
            if cell["level"] == 1 and cell["sample"] == ["0"]
        ]
        self.assertEqual(len(zero_parents), 1)
        self.assertIn(0, zero_parents[0]["stack_certificate"]["nullified_indices"])

    def test_three_variable_solution_only_on_codimension_three_stratum(self):
        polynomials = [
            [["1", 1, 0, 0]],
            [["1", 0, 1, 0]],
            [["1", 0, 0, 2], ["-2", 0, 0, 0]],
            [["1", 0, 0, 1]],
        ]
        formula = conjunction(atom("=", 0), atom("=", 1), atom("=", 2), atom(">", 3))
        decision = exact.decide(polynomials, formula, 3)
        true_cells = [
            cell for cell in decision["cells"]
            if cell["level"] == 3 and cell["truth"]
        ]
        self.assertEqual(len(true_cells), 1)
        self.assertEqual(true_cells[0]["dimension"], 0)
        sample = exact.deserialize_sample(true_cells[0]["sample"])
        self.assertEqual(sample[:2], [Fraction(0), Fraction(0)])
        self.assertEqual(exact.ra_sgn(sample[2] ** 2 - 2), 0)
        self.assertEqual(exact.ra_sgn(sample[2]), 1)

    def test_four_variables_are_not_restricted_to_planar_input(self):
        polynomials = [[["1", *(int(j == i) for j in range(4))]] for i in range(4)]
        result = exact.sat(polynomials, conjunction(*(atom("=", i) for i in range(4))), 4)
        self.assertEqual(result["sample"], ["0", "0", "0", "0"])

    def test_a_false_strict_inequality_has_the_boundary_counterexample(self):
        decision = exact.decide([[["1", 2]]], atom(">", 0), 1)
        self.assertFalse(decision["universal"])
        self.assertEqual(decision["counterexample_sample"], ["0"])

    def test_no_real_root_can_satisfy_a_positive_square_plus_one(self):
        result = exact.sat([[["1", 2], ["1", 0]]], atom("<=", 0), 1)
        self.assertEqual(result, {"satisfiable": False, "sample": None, "signs": None})

    def test_a_generic_truth_does_not_erase_a_degenerate_counterexample(self):
        # xy = 1 implies x != 0, while xy = 0 does not imply x != 0.
        polynomials = [
            [["1", 1, 1], ["-1", 0, 0]],
            [["1", 1, 0]],
        ]
        implication = {"op": "implies", "args": [atom("=", 0), atom("!=", 1)]}
        self.assertTrue(exact.decide(polynomials, implication, 2)["universal"])
        polynomials[0] = [["1", 1, 1]]
        decision = exact.decide(polynomials, implication, 2)
        self.assertFalse(decision["universal"])
        point = exact.deserialize_sample(decision["counterexample_sample"])
        self.assertEqual(point[0], 0)

    def test_zero_variable_constant_formula(self):
        self.assertEqual(exact.sat([], {"op": "true"}, 0),
                         {"satisfiable": True, "sample": [], "signs": []})
        self.assertFalse(exact.sat([[["-2"]]], atom(">", 0), 0)["satisfiable"])

    def test_noncanonical_numbers_and_invalid_formula_indices_are_rejected(self):
        malformed = [
            ([[[0.5, 1]]], atom("=", 0), 1),
            ([[["2/4", 1]]], atom("=", 0), 1),
            ([[["1", True]]], atom("=", 0), 1),
            ([[["1", 1]]], atom("=", 1), 1),
            ([], {"op": "not", "args": []}, 1),
            ([], {"op": "true"}, -1),
        ]
        for polynomials, formula, dimension in malformed:
            with self.subTest(polynomials=polynomials, formula=formula, dimension=dimension):
                with self.assertRaises((ValueError, TypeError)):
                    exact.sat(polynomials, formula, dimension)

    def test_quantifier_alternation_and_lower_strata(self):
        self.assertTrue(hasattr(exact, "quantified"), "quantified decisions are missing")
        # Every x has a y with y^2 = x^2, including x = 0.
        result = exact.quantified(
            [[["1", 0, 2], ["-1", 2, 0]]], atom("=", 0), 2,
            ["forall", "exists"],
        )
        self.assertTrue(result["truth"])
        self.assertEqual(result["satisfying_sample"], [])
        # No fixed x can make xy = 1 true for every real y.
        result = exact.quantified(
            [[["1", 1, 1], ["-1", 0, 0]]], atom("=", 0), 2,
            ["exists", "forall"],
        )
        self.assertFalse(result["truth"])
        self.assertEqual(result["counterexample_sample"], [])

    def test_quantified_suffix_retains_the_free_variable_cells(self):
        self.assertTrue(hasattr(exact, "quantified"), "quantified decisions are missing")
        # For a fixed x, all y satisfy y^2 - x >= 0 exactly when x <= 0.
        result = exact.quantified(
            [[["1", 0, 2], ["-1", 1, 0]]], atom(">=", 0), 2, ["forall"]
        )
        self.assertIsNone(result["truth"])
        self.assertFalse(result["universal"])
        self.assertTrue(result["existential"])
        self.assertEqual(result["free_dimension"], 1)
        for cell in result["cells"]:
            if cell["level"] == 1:
                x = exact.deserialize_sample(cell["sample"])[0]
                self.assertEqual(cell["truth"], exact.ra_sgn(x) <= 0)

    def test_quantified_constant_and_invalid_suffix(self):
        self.assertTrue(hasattr(exact, "quantified"), "quantified decisions are missing")
        self.assertTrue(exact.quantified([], {"op": "true"}, 0, [])["truth"])
        with self.assertRaises(ValueError):
            exact.quantified([], {"op": "true"}, 1, ["exists", "forall"])
        with self.assertRaises(ValueError):
            exact.quantified([], {"op": "true"}, 1, ["sometimes"])

    def test_cad_algebraic_tower_samples_round_trip_with_all_signs(self):
        # x = sqrt(2), y = fourth-root(2) is one of the zero-dimensional
        # cells of the decomposition; other cells test ordered root choices.
        polynomials = [
            [["1", 2, 0], ["-2", 0, 0]],
            [["1", 0, 2], ["-1", 1, 0]],
            [["1", 1, 0]],
            [["1", 0, 1]],
        ]
        formula = conjunction(atom("=", 0), atom("=", 1), atom(">", 2), atom(">", 3))
        result = exact.decide(polynomials, formula, 2)
        self.assertTrue(result["existential"])
        for cell in result["cells"]:
            if cell["level"] == 2:
                sample = exact.deserialize_sample(json.loads(json.dumps(cell["sample"])))
                self.assertEqual(
                    [exact.ra_sgn(exact.evaluate(polynomial, sample)) for polynomial in polynomials],
                    cell["signs"],
                )
        x, y = exact.deserialize_sample(result["satisfying_sample"])
        self.assertEqual(exact.ra_sgn(x * x - 2), 0)
        self.assertEqual(exact.ra_sgn(y * y - x), 0)


class ExactWitnessTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(exact, "the exact algebra decision module is missing")

    def test_related_algebraic_coordinates_reconstruct_a_common_ordered_tower(self):
        sqrt_two = algebraic(["-2", "0", "1"], "1", "2")
        fourth_root_two = algebraic([
            algebraic(["-2", "0", "1"], "1", "2", ["0", "-1"]),
            "0", "1",
        ], "1", "2")
        coordinates = exact.deserialize_sample([sqrt_two, fourth_root_two, sqrt_two])
        x, y, z = coordinates
        self.assertEqual(exact.ra_sgn(x * x - 2), 0)
        self.assertEqual(exact.ra_sgn(y * y - x), 0)
        self.assertEqual(exact.ra_sgn(x - z), 0)
        self.assertEqual(exact.ra_sgn(y - 1), 1)
        rebuilt = exact.deserialize_sample(exact.serialize_sample(coordinates))
        self.assertEqual(exact.ra_sgn(rebuilt[1] ** 2 - rebuilt[0]), 0)

    def test_two_different_roots_of_one_polynomial_can_be_compared(self):
        positive = algebraic(["-2", "0", "1"], "1", "2")
        negative = algebraic(["-2", "0", "1"], "-2", "-1")
        x, y = exact.deserialize_sample([positive, negative])
        self.assertEqual(exact.ra_sgn(x + y), 0)
        self.assertEqual(exact.ra_sgn(x - y), 1)

    def test_a_linear_root_does_not_discard_a_later_algebraic_extension(self):
        sqrt_two = algebraic(["-2", "0", "1"], "1", "2")
        fourth_root_two = algebraic([
            algebraic(["-2", "0", "1"], "1", "2", ["0", "-1"]),
            "0", "1",
        ], "1", "2")
        two_plus_sqrt_two = algebraic([
            algebraic(["-2", "0", "1"], "1", "2", ["-2", "-1"]), "1"
        ], "3", "4")
        cube_root_three = algebraic(["-3", "0", "0", "1"], "1", "2")
        x, y, shifted, z = exact.deserialize_sample([
            sqrt_two, fourth_root_two, two_plus_sqrt_two, cube_root_three
        ])
        self.assertEqual(exact.ra_sgn(shifted - x - 2), 0)
        self.assertEqual(exact.ra_sgn(y + z), 1)
        self.assertEqual(exact.ra_sgn((y * y - x) + (z ** 3 - 3)), 0)

    def test_reducible_defining_polynomial_uses_the_selected_root(self):
        # alpha = sqrt(2), p = (t^2 - 2)(t - 3); alpha - 3 is invertible
        # at the selected root although gcd(t - 3, p) is nonconstant.
        descriptor = algebraic(["6", "-2", "-3", "1"], "1", "2")
        alpha = exact.deserialize_sample([descriptor])[0]
        self.assertEqual(exact.ra_sgn(alpha ** 2 - 2), 0)
        inverse = exact.ra_inv(alpha - 3)
        self.assertEqual(exact.ra_sgn((alpha - 3) * inverse - 1), 0)

    def test_algebraic_polynomial_evaluation_accepts_serialized_samples(self):
        descriptor = algebraic(["-2", "0", "1"], "1", "2")
        self.assertEqual(exact.ra_sgn(exact.evaluate([["1", 2], ["-2", 0]], [descriptor])), 0)

    def test_invalid_isolators_and_false_squarefree_assertions_are_rejected(self):
        bad = [
            algebraic(["-2", "0", "1"], "-2", "2"),  # two roots
            algebraic(["-2", "0", "1"], "2", "3"),   # no root
            algebraic(["-1", "1"], "1", "2"),       # root at endpoint
            algebraic(["1", "-2", "1"], "0", "2"), # repeated root
            algebraic(["-2", "0", "1"], "2", "1"), # reversed interval
        ]
        for descriptor in bad:
            with self.subTest(descriptor=descriptor):
                with self.assertRaises(ValueError):
                    exact.deserialize_sample([descriptor])

    def test_float_witnesses_are_rejected(self):
        with self.assertRaises((TypeError, ValueError)):
            exact.deserialize_sample([0.5])
        with self.assertRaises((TypeError, ValueError)):
            exact.serialize_sample([0.5])

    def test_nonselected_root_expression_is_not_assumed_zero(self):
        alpha = exact.deserialize_sample([algebraic(["6", "-2", "-3", "1"], "1", "2")])[0]
        self.assertEqual(exact.ra_sgn(alpha - 3), -1)
        self.assertEqual(exact.ra_sgn(alpha + 3), 1)


if __name__ == "__main__":
    unittest.main()

