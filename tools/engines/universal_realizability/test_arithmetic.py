"""Behavior and independent certificate checks for the exact arithmetic API."""

import copy
from fractions import Fraction
import itertools
import random
import unittest

try:
    from .arithmetic import solve_system
except ImportError:
    try:
        from arithmetic import solve_system
    except ModuleNotFoundError:
        solve_system = None


class ArithmeticTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(callable(solve_system), "arithmetic.solve_system is not implemented")

    def check_certificate(self, system, result, expected=None):
        """Check the equations directly, without solver implementation helpers."""
        self.assertIn(result.get("status"), ("feasible", "infeasible"))
        if expected is not None:
            self.assertEqual(result["status"], expected)
        kind = system["kind"]
        a = [[Fraction(value) for value in row] for row in system["A"]]
        b = [Fraction(value) for value in system["b"]]
        m = len(a)
        n = len(a[0]) if m else system["n"]

        if result["status"] == "feasible":
            self.assertEqual(set(result), {"status", "x"})
            self.assertEqual(len(result["x"]), n)
            if kind in ("integer", "modular"):
                self.assertTrue(all(type(value) is int for value in result["x"]))
            else:
                self.assertTrue(all(type(value) is str for value in result["x"]))
                self.assertTrue(all(str(Fraction(value)) == value for value in result["x"]))
            x = [Fraction(value) for value in result["x"]]
            ax = [sum((value * x[j] for j, value in enumerate(row)), Fraction(0)) for row in a]
            if kind == "polyhedron":
                self.assertTrue(all(lhs <= rhs for lhs, rhs in zip(ax, b)))
            elif kind == "modular":
                p = system["modulus"]
                self.assertTrue(all(0 <= value < p for value in result["x"]))
                self.assertTrue(all((lhs - rhs) % p == 0 for lhs, rhs in zip(ax, b)))
            else:
                self.assertEqual(ax, b)
            return

        q = result.get("modulus")
        self.assertEqual(set(result), {"status", "y"} | ({"modulus"} if q is not None else set()))
        self.assertEqual(len(result["y"]), m)
        if q is not None:
            self.assertIn(kind, ("integer", "modular"))
            self.assertIs(type(q), int)
            self.assertGreaterEqual(q, 2)
            self.assertTrue(all(type(value) is int for value in result["y"]))
            if kind == "modular":
                self.assertEqual(q, system["modulus"])
                self.assertTrue(all(0 <= value < q for value in result["y"]))
        else:
            self.assertNotEqual(kind, "modular")
            self.assertTrue(all(type(value) is str for value in result["y"]))
            self.assertTrue(all(str(Fraction(value)) == value for value in result["y"]))
        y = [Fraction(value) for value in result["y"]]
        ya = [sum((y[i] * a[i][j] for i in range(m)), Fraction(0)) for j in range(n)]
        yb = sum((y[i] * b[i] for i in range(m)), Fraction(0))
        if q is not None:
            self.assertTrue(all(value % q == 0 for value in ya))
            self.assertNotEqual(yb % q, 0)
        else:
            self.assertEqual(ya, [0] * n)
            if kind == "polyhedron":
                self.assertTrue(all(value >= 0 for value in y))
                self.assertLess(yb, 0)
            else:
                self.assertNotEqual(yb, 0)

    def solve_and_check(self, system, expected=None):
        before = copy.deepcopy(system)
        result = solve_system(system)
        self.assertEqual(system, before, "the solver changed its input")
        self.check_certificate(system, result, expected)
        return result

    def test_rational_unique_solution_and_canonical_fractions(self):
        system = {"kind": "rational", "A": [[2, 1], [1, -1]], "b": [1, 0]}
        self.assertEqual(self.solve_and_check(system, "feasible")["x"], ["1/3", "1/3"])

    def test_rational_fractional_coefficients(self):
        self.solve_and_check({"kind": "rational", "A": [["-2/3", "5/7"], ["1/2", "-1/3"]], "b": ["1/11", "3/13"]}, "feasible")

    def test_rational_rectangular_rank_defect(self):
        self.solve_and_check({"kind": "rational", "A": [[0, 2, 4, 0], [0, -3, -6, 0], [0, 0, 0, 0]], "b": [6, -9, 0]}, "feasible")

    def test_rational_inconsistency_requires_row_combination(self):
        self.solve_and_check({"kind": "rational", "A": [[1, 2], [-3, -6], [2, 4]], "b": [1, -3, 3]}, "infeasible")

    def test_integer_coupled_parity_obstruction(self):
        result = self.solve_and_check({"kind": "integer", "A": [[1, 1], [1, -1]], "b": [1, 0]}, "infeasible")
        self.assertIn("modulus", result)

    def test_integer_composite_divisibility_obstruction(self):
        result = self.solve_and_check({"kind": "integer", "A": [[4]], "b": [2]}, "infeasible")
        self.assertIn("modulus", result)

    def test_integer_rational_inconsistency(self):
        result = self.solve_and_check({"kind": "integer", "A": [[2, 4], [-3, -6]], "b": [1, 0]}, "infeasible")
        self.assertNotIn("modulus", result)

    def test_integer_solution_outside_small_search_bounds(self):
        result = self.solve_and_check({"kind": "integer", "A": [[1000000007, 1000000009]], "b": [1]}, "feasible")
        self.assertGreaterEqual(max(map(abs, result["x"])), 500000003)

    def test_integer_euclidean_reduction_across_three_columns(self):
        self.solve_and_check({"kind": "integer", "A": [[6, 10, 15]], "b": [1]}, "feasible")

    def test_integer_negative_rectangular_system(self):
        self.solve_and_check({"kind": "integer", "A": [[-6, 10, 15, 0], [4, -6, 10, 0], [0, 0, 0, 0]], "b": [-66, 66, 0]}, "feasible")

    def test_integer_accepts_integral_rational_strings(self):
        self.solve_and_check({"kind": "integer", "A": [["6/3", "-4/2"]], "b": ["10/5"]}, "feasible")

    def test_modular_prime_field_solution(self):
        self.solve_and_check({"kind": "modular", "modulus": 7, "A": [[-2, 3], [4, 1]], "b": [-1, 2]}, "feasible")

    def test_modular_inconsistent_dependent_rows(self):
        self.solve_and_check({"kind": "modular", "modulus": 5, "A": [[1, 2, 3], [2, 4, 6]], "b": [1, 3]}, "infeasible")

    def test_modular_characteristic_two(self):
        self.solve_and_check({"kind": "modular", "modulus": 2, "A": [[1, 1], [1, -1]], "b": [1, 0]}, "infeasible")

    def test_modular_larger_prime(self):
        self.solve_and_check({"kind": "modular", "modulus": 2147483647, "A": [[3, 4]], "b": [-17]}, "feasible")

    def test_polyhedron_variables_are_unrestricted(self):
        result = self.solve_and_check({"kind": "polyhedron", "A": [[1]], "b": [-7]}, "feasible")
        self.assertLessEqual(Fraction(result["x"][0]), -7)

    def test_polyhedron_infeasibility_requires_three_rows(self):
        self.solve_and_check({"kind": "polyhedron", "A": [[1, 1], [-1, 0], [0, -1]], "b": [1, -1, -1]}, "infeasible")

    def test_polyhedron_parallel_rows_keep_the_tightest_bound(self):
        self.solve_and_check({"kind": "polyhedron", "A": [[1, 1], [2, 2], [-1, -1]], "b": [3, 4, -3]}, "infeasible")

    def test_polyhedron_exact_narrow_interval(self):
        denominator = 10**50 + 151
        result = self.solve_and_check({"kind": "polyhedron", "A": [[1], [-1]], "b": [f"1/{denominator}", f"-1/{denominator}"]}, "feasible")
        self.assertEqual(result["x"], [f"1/{denominator}"])

    def test_polyhedron_equality_with_free_directions(self):
        self.solve_and_check({"kind": "polyhedron", "A": [[2, -3, 1], [-2, 3, -1]], "b": ["1/3", "-1/3"]}, "feasible")

    def test_polyhedron_one_sided_bounds_and_missing_variables(self):
        self.solve_and_check({"kind": "polyhedron", "A": [[0, -1, 2, 0], [0, -3, 4, 0]], "b": [-5, -8]}, "feasible")

    def test_empty_equation_sets_preserve_ambient_dimension(self):
        for kind in ("rational", "integer", "modular", "polyhedron"):
            for n in (0, 3):
                with self.subTest(kind=kind, n=n):
                    system = {"kind": kind, "A": [], "b": [], "n": n}
                    if kind == "modular":
                        system["modulus"] = 3
                    self.solve_and_check(system, "feasible")

    def test_zero_variable_equations(self):
        for kind in ("rational", "integer", "modular"):
            for b, status in (([0, 0], "feasible"), ([0, 1], "infeasible")):
                with self.subTest(kind=kind, b=b):
                    system = {"kind": kind, "A": [[], []], "b": b}
                    if kind == "modular":
                        system["modulus"] = 3
                    self.solve_and_check(system, status)

    def test_zero_variable_inequalities(self):
        self.solve_and_check({"kind": "polyhedron", "A": [[], []], "b": [0, 2]}, "feasible")
        self.solve_and_check({"kind": "polyhedron", "A": [[], []], "b": [0, -2]}, "infeasible")

    def test_zero_rows_with_nonzero_ambient_dimension(self):
        for kind in ("rational", "integer", "modular", "polyhedron"):
            with self.subTest(kind=kind):
                system = {"kind": kind, "A": [[0, 0], [0, 0]], "b": [0, -1]}
                if kind == "modular":
                    system["modulus"] = 3
                self.solve_and_check(system, "infeasible")

    def test_input_ids_do_not_change_arithmetic(self):
        base = {"kind": "integer", "A": [[6, 10]], "b": [1]}
        expected = self.solve_and_check(base, "infeasible")
        for label in ("", "Q83", "feasible", "polyhedron", 17):
            self.assertEqual(solve_system(dict(base, id=label)), expected)

    def test_malformed_dimensions_are_rejected(self):
        invalid = [
            {"kind": "rational", "A": [], "b": []},
            {"kind": "rational", "A": [[1], [1, 2]], "b": [0, 0]},
            {"kind": "rational", "A": [[1]], "b": []},
            {"kind": "rational", "A": [[1]], "b": [0], "n": 2},
            {"kind": "rational", "A": [], "b": [], "n": -1},
            {"kind": "rational", "A": [], "b": [], "n": True},
            {"kind": "rational", "A": [], "b": [], "n": 1.0},
            {"kind": "rational", "A": None, "b": []},
            {"kind": "rational", "A": [1], "b": [0]},
            {"kind": "rational", "A": [[1]], "b": None},
            {"kind": "unknown", "A": [[1]], "b": [0]},
            {"A": [[1]], "b": [0]},
            [],
        ]
        for system in invalid:
            with self.subTest(system=system), self.assertRaises(ValueError):
                solve_system(system)

    def test_floats_booleans_and_malformed_scalars_are_rejected(self):
        for kind in ("rational", "integer", "modular", "polyhedron"):
            for value in (True, False, 0.0, 1.5, None, "1/0", "nan", "inf", "", [], {}):
                for location in ("A", "b"):
                    with self.subTest(kind=kind, value=value, location=location):
                        system = {"kind": kind, "A": [[1]], "b": [0]}
                        if kind == "modular":
                            system["modulus"] = 3
                        if location == "A":
                            system["A"] = [[value]]
                        else:
                            system["b"] = [value]
                        with self.assertRaises(ValueError):
                            solve_system(system)

    def test_nonintegral_domain_coefficients_are_rejected(self):
        for kind in ("integer", "modular"):
            for a, b in (([["1/2"]], [0]), ([[1]], ["-1/2"])):
                system = {"kind": kind, "A": a, "b": b}
                if kind == "modular":
                    system["modulus"] = 5
                with self.subTest(system=system), self.assertRaises(ValueError):
                    solve_system(system)

    def test_modular_modulus_must_be_a_prime_integer(self):
        for modulus in (None, True, 2.0, "3", -3, 0, 1, 4, 9, 25, 49, 561, 3215031751):
            with self.subTest(modulus=modulus), self.assertRaises(ValueError):
                solve_system({"kind": "modular", "A": [[1]], "b": [0], "modulus": modulus})
        with self.assertRaises(ValueError):
            solve_system({"kind": "modular", "A": [[1]], "b": [0]})

    def test_random_rational_certificates(self):
        rng = random.Random(8301)
        for case in range(160):
            m, n = rng.randrange(6), rng.randrange(6)
            a = [[str(Fraction(rng.randrange(-5, 6), rng.randrange(1, 6))) for _ in range(n)] for _ in range(m)]
            b = [str(Fraction(rng.randrange(-5, 6), rng.randrange(1, 6))) for _ in range(m)]
            with self.subTest(case=case):
                self.solve_and_check({"kind": "rational", "A": a, "b": b, "n": n})

    def test_random_integer_certificates(self):
        rng = random.Random(8302)
        for case in range(240):
            m, n = rng.randrange(6), rng.randrange(6)
            a = [[rng.randrange(-8, 9) for _ in range(n)] for _ in range(m)]
            b = [rng.randrange(-12, 13) for _ in range(m)]
            with self.subTest(case=case):
                self.solve_and_check({"kind": "integer", "A": a, "b": b, "n": n})

    def test_random_known_feasible_integer_systems(self):
        rng = random.Random(8303)
        for case in range(160):
            m, n = rng.randrange(7), rng.randrange(7)
            a = [[rng.randrange(-20, 21) for _ in range(n)] for _ in range(m)]
            x = [rng.randrange(-100, 101) for _ in range(n)]
            b = [sum(value * x[j] for j, value in enumerate(row)) for row in a]
            with self.subTest(case=case):
                self.solve_and_check({"kind": "integer", "A": a, "b": b, "n": n}, "feasible")

    def test_random_modular_status_against_exhaustive_field_search(self):
        rng = random.Random(8304)
        for case in range(160):
            p = rng.choice((2, 3, 5, 7))
            m, n = rng.randrange(4), rng.randrange(4)
            a = [[rng.randrange(-8, 9) for _ in range(n)] for _ in range(m)]
            b = [rng.randrange(-8, 9) for _ in range(m)]
            feasible = any(all((sum(value * x[j] for j, value in enumerate(row)) - b[i]) % p == 0 for i, row in enumerate(a)) for x in itertools.product(range(p), repeat=n))
            with self.subTest(case=case):
                self.solve_and_check({"kind": "modular", "A": a, "b": b, "n": n, "modulus": p}, "feasible" if feasible else "infeasible")

    def test_random_polyhedron_certificates(self):
        rng = random.Random(8305)
        for case in range(120):
            m, n = rng.randrange(7), rng.randrange(4)
            a = [[rng.randrange(-4, 5) for _ in range(n)] for _ in range(m)]
            b = [rng.randrange(-6, 7) for _ in range(m)]
            with self.subTest(case=case):
                self.solve_and_check({"kind": "polyhedron", "A": a, "b": b, "n": n})

    def test_random_known_feasible_polyhedra(self):
        rng = random.Random(8306)
        for case in range(80):
            m, n = rng.randrange(7), rng.randrange(5)
            a = [[rng.randrange(-5, 6) for _ in range(n)] for _ in range(m)]
            x = [Fraction(rng.randrange(-10, 11), rng.randrange(1, 8)) for _ in range(n)]
            b = [str(sum((value * x[j] for j, value in enumerate(row)), Fraction(0)) + Fraction(rng.randrange(4), rng.randrange(1, 5))) for row in a]
            with self.subTest(case=case):
                self.solve_and_check({"kind": "polyhedron", "A": a, "b": b, "n": n}, "feasible")


if __name__ == "__main__":
    unittest.main()
