"""Behavioral tests for the exact univariate arithmetic kernel.

Run with ``python -m unittest q115.test_arith -v``.
All numerical expectations are exact rationals or independently known roots.
"""

from fractions import Fraction
import importlib
import importlib.util
import json
import unittest


class ArithmeticTests(unittest.TestCase):
    def setUp(self):
        module_name = (__package__ + ".arith") if __package__ else "arith"
        self.assertIsNotNone(
            importlib.util.find_spec(module_name),
            "the exact arithmetic module must exist",
        )
        self.a = importlib.import_module(module_name)

    def test_polynomial_normalization_retains_exact_rationals(self):
        self.assertEqual(self.a.poly([]), (Fraction(0),))
        self.assertEqual(self.a.poly([0, 0]), (Fraction(0),))
        self.assertEqual(
            self.a.poly(["2/6", -2, 0]), (Fraction(1, 3), Fraction(-2))
        )
        self.assertTrue(all(type(c) is Fraction for c in self.a.poly([1, 2])))

    def test_inexact_coefficient_and_argument_types_are_rejected(self):
        from decimal import Decimal

        with self.assertRaises(TypeError):
            self.a.poly([Decimal("0.1")])
        with self.assertRaises(TypeError):
            self.a.evaluate((Fraction(1), Fraction(2)), Decimal("0.1"))
        with self.assertRaises(TypeError):
            self.a.poly([True])

    def test_addition_negation_subtraction_and_multiplication(self):
        a, b = self.a.poly([1, 2]), self.a.poly([3, 0, -1])
        self.assertEqual(self.a.add(a, b), self.a.poly([4, 2, -1]))
        self.assertEqual(self.a.neg(a), self.a.poly([-1, -2]))
        self.assertEqual(self.a.sub(a, b), self.a.poly([-2, 2, 1]))
        self.assertEqual(self.a.mul(a, b), self.a.poly([3, 6, -1, -2]))
        self.assertEqual(self.a.mul(a, (Fraction(0),)), (Fraction(0),))
        self.assertEqual(self.a.add(a, self.a.neg(a)), (Fraction(0),))

    def test_power_derivative_and_horner_evaluation(self):
        a = self.a.poly([1, -1])
        self.assertEqual(self.a.power(a, 4), self.a.poly([1, -4, 6, -4, 1]))
        self.assertEqual(self.a.power(a, 0), self.a.poly([1]))
        self.assertEqual(self.a.power(self.a.poly([0]), 3), self.a.poly([0]))
        self.assertEqual(self.a.derivative(self.a.poly([3, 2, -1])), self.a.poly([2, -2]))
        self.assertEqual(self.a.derivative(self.a.poly([3])), self.a.poly([0]))
        self.assertEqual(self.a.evaluate(self.a.poly([3, 2, -1]), Fraction(1, 2)), Fraction(15, 4))
        with self.assertRaises(ValueError):
            self.a.power(a, -1)
        with self.assertRaises(TypeError):
            self.a.power(a, Fraction(1, 2))

    def test_polynomial_division_has_exact_quotient_and_remainder(self):
        numerator = self.a.poly([1, -2, 0, 1])
        denominator = self.a.poly([-1, 1])
        q, r = self.a.divmod_poly(numerator, denominator)
        self.assertEqual(q, self.a.poly([-1, 1, 1]))
        self.assertEqual(r, self.a.poly([0]))
        q, r = self.a.divmod_poly(self.a.poly([1, 0, 1]), self.a.poly([1, 1]))
        self.assertEqual(q, self.a.poly([-1, 1]))
        self.assertEqual(r, self.a.poly([2]))
        self.assertEqual(
            self.a.divmod_poly(self.a.poly([1, 2]), self.a.poly(["1/2"])),
            (self.a.poly([2, 4]), self.a.poly([0])),
        )
        with self.assertRaises(ZeroDivisionError):
            self.a.divmod_poly(numerator, self.a.poly([0]))

    def test_gcd_and_squarefree_remove_multiplicity_and_scalar(self):
        p = self.a.poly([2, -3, 0, 1])  # (x - 1)^2 (x + 2)
        self.assertEqual(self.a.gcd_poly(p, self.a.derivative(p)), self.a.poly([-1, 1]))
        self.assertEqual(self.a.squarefree(p), self.a.poly([-2, 1, 1]))
        self.assertEqual(self.a.squarefree(self.a.neg(p)), self.a.poly([-2, 1, 1]))
        self.assertEqual(self.a.gcd_poly(self.a.poly([0]), self.a.poly([2, 2])), self.a.poly([1, 1]))
        self.assertEqual(self.a.gcd_poly(self.a.poly([0]), self.a.poly([0])), self.a.poly([0]))
        self.assertEqual(self.a.squarefree(self.a.poly([-7])), self.a.poly([1]))
        self.assertEqual(self.a.squarefree(self.a.poly([0])), self.a.poly([0]))

    def test_sturm_variations_count_known_irrational_roots(self):
        p = self.a.poly([-2, 0, 1])
        chain = self.a.sturm(p)
        self.assertEqual(self.a.variation(chain, Fraction(-2)), 2)
        self.assertEqual(self.a.variation(chain, Fraction(0)), 1)
        self.assertEqual(self.a.variation(chain, Fraction(2)), 0)
        self.assertEqual(self.a.root_count(p, Fraction(-2), Fraction(2)), 2)
        self.assertEqual(self.a.root_count(p, Fraction(1), Fraction(3, 2)), 1)
        self.assertEqual(self.a.root_count(p, Fraction(-1), Fraction(1)), 0)
        self.assertEqual(self.a.root_count(p, Fraction(2), Fraction(2)), 0)

    def test_sturm_handles_repeated_roots_and_intermediate_zero_values(self):
        p = self.a.poly([0, 0, -1, 0, 1])  # x^2 (x - 1) (x + 1)
        self.assertEqual(self.a.root_count(p, Fraction(-2), Fraction(2)), 3)
        self.assertEqual(self.a.root_count(self.a.neg(p), Fraction(-2), Fraction(2)), 3)
        self.assertEqual(self.a.variation((self.a.poly([1]), self.a.poly([0]), self.a.poly([-2])), Fraction(0)), 1)

    def test_root_count_rejects_root_endpoints_and_reversed_intervals(self):
        p = self.a.poly([-1, 1])
        with self.assertRaises(ValueError):
            self.a.root_count(p, Fraction(1), Fraction(2))
        with self.assertRaises(ValueError):
            self.a.root_count(p, Fraction(0), Fraction(1))
        with self.assertRaises(ValueError):
            self.a.root_count(p, Fraction(3), Fraction(2))

    def test_constant_polynomials_induce_no_isolated_roots(self):
        for p in (self.a.poly([0]), self.a.poly([7]), self.a.poly([-7])):
            with self.subTest(p=p):
                self.assertEqual(self.a.isolate(p), [])
                self.assertEqual(self.a.root_count(p, Fraction(-2), Fraction(2)), 0)

    def check_intervals(self, p, expected_count):
        intervals = self.a.isolate(p)
        self.assertEqual(len(intervals), expected_count)
        previous_hi = None
        for record in intervals:
            q = self.a.poly(record["poly"])
            lo, hi = Fraction(record["lo"]), Fraction(record["hi"])
            self.assertLess(lo, hi)
            self.assertNotEqual(self.a.evaluate(p, lo), 0)
            self.assertNotEqual(self.a.evaluate(p, hi), 0)
            self.assertEqual(self.a.root_count(q, lo, hi), 1)
            self.assertEqual(self.a.root_count(p, lo, hi), 1)
            self.assertEqual(record["lo"], str(lo))
            self.assertEqual(record["hi"], str(hi))
            self.assertEqual(record["poly"], [str(c) for c in q])
            if previous_hi is not None:
                self.assertLess(previous_hi, lo)
            previous_hi = hi
        return intervals

    def test_isolation_covers_irrational_and_repeated_roots(self):
        p = self.a.poly([4, 0, -4, 0, 1])  # (x^2 - 2)^2
        roots = self.check_intervals(p, 2)
        self.assertLess(Fraction(roots[0]["hi"]), 0)
        self.assertGreater(Fraction(roots[1]["lo"]), 0)
        self.check_intervals(self.a.poly([1, 0, 1]), 0)

    def test_isolation_does_not_lose_root_at_split_midpoint(self):
        roots = self.check_intervals(self.a.poly([0, -1, 0, 1]), 3)
        for record, exact in zip(roots, (-1, 0, 1)):
            self.assertLess(Fraction(record["lo"]), exact)
            self.assertGreater(Fraction(record["hi"]), exact)

    def test_close_roots_have_strictly_separated_intervals(self):
        denominator = 1 << 35
        p = self.a.poly([0, Fraction(-1, denominator), 1])
        roots = self.check_intervals(p, 2)
        self.assertLess(Fraction(roots[0]["lo"]), 0)
        self.assertGreater(Fraction(roots[0]["hi"]), 0)
        self.assertLess(Fraction(roots[1]["lo"]), Fraction(1, denominator))
        self.assertGreater(Fraction(roots[1]["hi"]), Fraction(1, denominator))

    def test_single_root_and_large_root_are_bounded(self):
        self.check_intervals(self.a.poly([0, 1]), 1)
        root = Fraction(10**20, 3)
        record = self.check_intervals(self.a.poly([-root, 1]), 1)[0]
        self.assertLess(Fraction(record["lo"]), root)
        self.assertGreater(Fraction(record["hi"]), root)

    def test_cad_orders_sections_and_sectors_over_entire_line(self):
        p, q = self.a.poly([-2, 0, 1]), self.a.poly([0, 1])
        cad = self.a.CAD([p, q])
        self.assertEqual([c["kind"] for c in cad.cells], ["sector", "section", "sector", "section", "sector", "section", "sector"])
        self.assertEqual([c["id"] for c in cad.cells], list(range(7)))
        self.assertEqual([cad.sign(p, i) for i in range(7)], [1, 0, -1, -1, -1, 0, 1])
        self.assertEqual([cad.sign(q, i) for i in range(7)], [-1, -1, -1, 0, 1, 1, 1])
        for i, cell in enumerate(cad.json_cells()):
            self.assertEqual(cell["sample"], cad.sample(i))
        json.dumps(cad.json_cells(), allow_nan=False)

    def test_cad_samples_bracket_every_sector(self):
        cad = self.a.CAD([self.a.poly([0, -1, 0, 1])])
        for i in range(len(cad.cells)):
            sample = cad.sample(i)
            if i % 2:
                self.assertEqual(sample["kind"], "algebraic")
                lo, hi = Fraction(sample["lo"]), Fraction(sample["hi"])
                self.assertEqual(self.a.root_count(self.a.poly(sample["poly"]), lo, hi), 1)
                self.assertLess(Fraction(cad.sample(i - 1)["value"]), lo)
                self.assertGreater(Fraction(cad.sample(i + 1)["value"]), hi)
            else:
                self.assertEqual(sample["kind"], "rational")
                self.assertEqual(sample["value"], str(Fraction(sample["value"])))

    def test_cad_ignores_constants_and_duplicate_factors(self):
        cad = self.a.CAD([self.a.poly([0]), self.a.poly([5]), self.a.poly([-1, 1]), self.a.poly([1, -2, 1])])
        self.assertEqual(len(cad.cells), 3)
        self.assertEqual([cad.sign(self.a.poly([-3]), i) for i in range(3)], [-1, -1, -1])
        self.assertEqual([cad.sign(self.a.poly([0]), i) for i in range(3)], [0, 0, 0])
        self.assertEqual([cad.sign(self.a.poly([1, -2, 1]), i) for i in range(3)], [1, 0, 1])

    def test_empty_cad_has_one_rational_sample(self):
        cad = self.a.CAD([])
        self.assertEqual(cad.json_cells(), [{"id": 0, "kind": "sector", "sample": {"kind": "rational", "value": "0"}}])
        self.assertEqual(cad.sign(self.a.poly([-7, 1]), 0), -1)

    def test_section_sign_refines_for_arbitrary_nonmember_polynomials(self):
        p = self.a.poly([-2, 0, 1])
        cad = self.a.CAD([p])
        # 140/99 < sqrt(2) < 99/70: squaring proves both inequalities.
        self.assertEqual(cad.sign(self.a.poly([Fraction(-140, 99), 1]), 3), 1)
        self.assertEqual(cad.sign(self.a.poly([Fraction(-99, 70), 1]), 3), -1)
        self.assertEqual(cad.sign(self.a.poly([Fraction(140, 99), 1]), 1), -1)
        self.assertEqual(cad.sign(self.a.poly([Fraction(99, 70), 1]), 1), 1)
        # Sharing another master root must not make the target root a zero.
        mixed = self.a.CAD([self.a.poly([-2, 1, 1])])
        self.assertEqual(mixed.sign(self.a.poly([-1, 1]), 1), -1)
        self.assertEqual(mixed.sign(self.a.poly([-1, 1]), 3), 0)

    def test_section_sign_detects_zero_by_gcd_without_rational_approximation(self):
        p = self.a.poly([-2, 0, 1])
        cad = self.a.CAD([p])
        q = self.a.poly([4, 0, -4, 0, 1])
        self.assertEqual(cad.sign(q, 1), 0)
        self.assertEqual(cad.sign(q, 3), 0)
        self.assertEqual(cad.sign(self.a.neg(q), 1), 0)

    def test_section_sign_handles_query_root_equal_to_interval_endpoint(self):
        cad = self.a.CAD([self.a.poly([-2, 0, 1])])
        sample = cad.sample(3)
        lo, hi = Fraction(sample["lo"]), Fraction(sample["hi"])
        self.assertEqual(cad.sign(self.a.poly([-lo, 1]), 3), 1)
        self.assertEqual(cad.sign(self.a.poly([-hi, 1]), 3), -1)

    def test_sample_descriptors_cannot_mutate_cad(self):
        cad = self.a.CAD([self.a.poly([-2, 0, 1])])
        sample = cad.sample(1)
        sample["poly"][0] = "123"
        self.assertEqual(cad.sign(self.a.poly([-2, 0, 1]), 1), 0)
        self.assertEqual(cad.sample(1)["poly"][0], "-2")
        with self.assertRaises(IndexError):
            cad.sample(-1)
        with self.assertRaises(IndexError):
            cad.sign(self.a.poly([1]), len(cad.cells))

    def test_budget_limits_construction_deterministically(self):
        failures = []
        for _ in range(2):
            with self.assertRaises(self.a.LimitExceeded) as error:
                self.a.CAD([self.a.poly([-2, 0, 1])], max_steps=1)
            failures.append(str(error.exception))
        self.assertEqual(failures[0], failures[1])
        with self.assertRaises(self.a.LimitExceeded):
            self.a.CAD([], max_steps=0)

    def test_budget_also_limits_sign_refinement(self):
        cad = self.a.CAD([self.a.poly([-2, 0, 1])], max_steps=12000)
        # A rational convergent this close to sqrt(2) requires many exact
        # refinement steps; a construction-only budget would miss the limit.
        numerator, denominator = 1, 1
        for _ in range(800):
            numerator, denominator = numerator + 2 * denominator, numerator + denominator
        with self.assertRaises(self.a.LimitExceeded):
            cad.sign(self.a.poly([-Fraction(numerator, denominator), 1]), 3)


if __name__ == "__main__":
    unittest.main()
