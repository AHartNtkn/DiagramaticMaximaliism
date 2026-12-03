import json
import unittest

import sympy as sp

from check import certify_path, verify
from choose import matching_actions
from discover import discover
from expressions import read_expression
from view import make_data


def from_real_roots(a, b):
    return {"degree": 2, "coefficients": [[a*b, 0], [-a-b, 0]]}


def run(source):
    report = json.loads(json.dumps(discover(source)))
    return report, verify(source, report)


class EditDiscoveryTests(unittest.TestCase):
    def test_coincident_modes_and_translation(self):
        # At zero, a fixed constant term can preserve a root even in coefficient coordinates.
        zero = from_real_roots(0, 3)
        charts, checked = run(zero)
        keep_zero = matching_actions(checked, root=0)
        self.assertEqual(keep_zero, matching_actions(checked, coefficient=0))
        self.assertEqual(len(keep_zero), 3)
        self.assertEqual({r["direction"] for r in keep_zero}, {"X"})
        self.assertEqual(len({r["chart"] for r in keep_zero}), 2)
        self.assertEqual(len(make_data(charts, checked)["charts"]), 2)

        # Translating the polynomial by one changes the derivative of a coefficient drag
        # at the named root. Only factor coordinates can now hold that root fixed.
        _, checked = run(from_real_roots(1, 4))
        keep_one = matching_actions(checked, root=1)
        self.assertEqual(len(keep_one), 2)
        self.assertEqual({r["direction"] for r in keep_one}, {"X - 1"})
        self.assertEqual(len({r["chart"] for r in keep_one}), 1)
        self.assertEqual(matching_actions(checked, root=1, coefficient=0), [])
        with self.assertRaisesRegex(ValueError, "absent"):
            matching_actions(checked, root=0)

    def test_gaussian_root_and_source_meaning(self):
        x = sp.Symbol("X")
        first, second = 2+sp.I, -1+2*sp.I
        source = {"degree": 2, "coefficients": [[-4, 3], [-1, -3]]}
        charts, checked = run(source)
        expected = (x-first)*(x-second)
        self.assertEqual(sp.expand(read_expression(checked["polynomial"])-expected), 0)
        paths = matching_actions(checked, root=second)
        self.assertEqual(len(paths), 2)
        self.assertEqual({sp.expand(read_expression(p["direction"])) for p in paths}, {x-second})
        self.assertEqual(sum(len(c["branches"]) for c in charts["charts"]), 3)

    def test_small_separation_and_declared_path_budget(self):
        x = sp.Symbol("X")
        s, t = sp.symbols("s t")
        epsilon = sp.Rational(1, 512)
        polynomial = x*x+s*x+t
        # Moving the constant term upward reaches a collision at epsilon**2/4.
        with self.assertRaisesRegex(ValueError, "Inconclusive"):
            certify_path(polynomial, (s,t), (-epsilon,0), 1, sp.Integer(1), 8)
        path = certify_path(polynomial, (s,t), (-epsilon,0), 1, sp.Integer(1), 30)
        self.assertLess(sp.Rational(path["dyadic_step"]), epsilon**2/4)
        self.assertEqual(path["fixed_factor"], "1")

    def test_polynomial_and_chart_requirements(self):
        with self.assertRaisesRegex(ValueError, "square-free"):
            discover(from_real_roots(1, 1))
        bad_input = {"degree": 2, "coefficients": [[0.25, 0], [1, 0]]}
        with self.assertRaises(ValueError):
            discover(bad_input)
        with self.assertRaisesRegex(ValueError, "degrees two and three"):
            verify({"degree": 4}, {})


if __name__ == "__main__":
    unittest.main()
