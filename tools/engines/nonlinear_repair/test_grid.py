"""Exact finite-grid optimization over positive rational diagonal charts."""
from fractions import Fraction as F
from math import prod
import unittest

if __package__:
    from .exact import BudgetExceeded
    from .grid import optimize_grid
else:
    from exact import BudgetExceeded
    from grid import optimize_grid


def chart(half_widths, weights, steps, points, labels, epsilon=F(1, 100)):
    return dict(half_widths=half_widths, weights=weights, steps=steps,
                counts=[int(2*F(h)/s) for h, s in zip(half_widths, steps)],
                points=points, labels=labels, epsilon=epsilon)


def cell(x, a, c, h, step):
    z = a * (x-c)
    assert -h <= z <= h
    return min((z+h)//step, (2*h)//step-1)


class ExactFiniteGrid(unittest.TestCase):
    def verify_chart(self, center, support, data, expected, attained):
        result = optimize_grid(center, support, data)
        self.assertTrue(result["feasible"])
        self.assertEqual(result["supremum_squared"], expected)
        self.assertIs(result["attained"], attained)
        self.assertEqual(result["boxes_checked"], prod(result["axis_atom_counts"]))
        scales = result["scales"]
        self.assertTrue(all(isinstance(a, F) and a > 0 for a in scales))
        self.assertTrue(all(a*a*k <= h*h for a, k, h in zip(scales, support, data["half_widths"])))
        colors = {}
        for point, label in zip(data["points"], data["labels"]):
            indices = tuple(cell(x, a, c, h, s) for x, a, c, h, s in
                            zip(point, scales, center, data["half_widths"], data["steps"]))
            self.assertEqual(colors.setdefault(indices, label), label)
        m = min(w*a for w, a in zip(data["weights"], scales))
        self.assertEqual(result["margin"], m)
        if attained:
            self.assertEqual(m*m, expected)
        else:
            self.assertLess(m*m, expected)
            self.assertGreater((m+data["epsilon"])**2, expected)
        return result

    def test_rational_unattained_half_open_grid_boundary(self):
        data = chart([1, 1], [1, 1], [F(1, 2)]*2,
                     [[F(49, 100), 0], [F(51, 100), 0]], ["A", "B"])
        result = self.verify_chart([0, 0], [F(1, 2)]*2, data, F(50, 49)**2, False)
        self.assertTrue(F(50, 51) <= result["scales"][0] < F(50, 49))
        self.assertEqual(cell(F(49, 100), F(50, 49), 0, 1, F(1, 2)),
                         cell(F(51, 100), F(50, 49), 0, 1, F(1, 2)))

    def test_anisotropic_chart_with_closed_viewport_endpoint(self):
        data = chart([1, 1], [F(1, 8), F(1, 2)], [F(1, 4)]*2,
                     [[F(1, 8), 0], [F(15, 136), F(4, 17)], [F(-1, 8), 0]], [0, 1, 2])
        result = self.verify_chart([0, 0], [F(1, 64), F(1, 4)], data, F(1), True)
        self.assertEqual(result["scales"], [8, 2])

    def test_translated_three_dimensional_chart(self):
        center = [F(1, 2), -1, F(1, 3)]
        data = chart([1]*3, [F(1, 2), 1, F(1, 3)], [F(1, 2)]*3,
                     [[1, F(-1, 2), F(1, 3)], [0, F(-3, 2), F(1, 3)],
                      [F(1, 2), -1, F(2, 3)]], ["east", "west", "upper"])
        result = self.verify_chart(center, [F(1, 4), 1, F(1, 9)], data, F(1), True)
        self.assertEqual(result["scales"], [2, 1, 3])

    def test_irrational_supremum_no_points(self):
        data = chart([1, 1], [1, 1], [F(1, 2)]*2, [], [], epsilon=F(1, 10**60))
        self.verify_chart([0, 0], [F(1, 2)]*2, data, F(2), False)

    def test_packing_impossibility(self):
        data = chart([1, 1], [1, 1], [1, 1], [[1, 0], [0, 1], [-1, 0], [0, -1],
                                                    [F(3, 5), F(4, 5)]], list(range(5)))
        result = optimize_grid([0, 0], [1, 1], data)
        self.assertFalse(result["feasible"])
        self.assertIsNone(result["supremum_squared"])
        self.assertIsNone(result["scales"])
        self.assertIsNone(result["margin"])
        self.assertFalse(result["attained"])

    def test_task_viewport_can_bind_more_tightly_than_geometry(self):
        data = chart([1, 1], [1, 1], [F(1, 2)]*2, [[2, 0], [-2, 0]], [0, 1])
        result = self.verify_chart([0, 0], [1, 1], data, F(1, 4), True)
        self.assertEqual(result["scales"][0], F(1, 2))

    def test_separation_requires_two_axes_and_checked_budget(self):
        data = chart([1, 1], [1, 1], [1, 1], [[-1, -1], [1, -1], [-1, 1], [1, 1]],
                     ["SW", "SE", "NW", "NE"])
        self.verify_chart([0, 0], [1, 1], data, F(1), True)
        with self.assertRaises(BudgetExceeded):
            optimize_grid([0, 0], [1, 1], data, budget=1)

    def test_identical_points_different_labels(self):
        data = chart([1, 1], [1, 1], [1, 1], [[0, 0], [0, 0]], [1, 2])
        self.assertFalse(optimize_grid([0, 0], [1, 1], data)["feasible"])
        data["labels"] = [1, 1]
        self.verify_chart([0, 0], [1, 1], data, F(1), True)


    def test_only_a_singleton_scale_separates_four_ordered_points(self):
        # The positive pair separates only for a>=1, the negative pair only for a<=1
        # within the viewport cap 4/3. Both use the exact interior boundary at a=1.
        data = chart([1, 1], [1, 1], [F(1, 2), 1],
                     [[F(1, 4), 0], [F(1, 2), 0], [F(-1, 2), 0], [F(-3, 4), 0]],
                     ["inner+", "outer+", "inner-", "outer-"])
        result = self.verify_chart([0, 0], [F(1, 2), 1], data, F(1), True)
        self.assertEqual(result["scales"], [1, 1])

    def test_cartesian_budget_can_bind_after_all_axes_fit(self):
        data = chart([1]*4, [1]*4, [1]*4, [], [])
        with self.assertRaisesRegex(BudgetExceeded, "Cartesian"):
            optimize_grid([0]*4, [1]*4, data, budget=9)
        result = optimize_grid([0]*4, [1]*4, data, budget=16)
        self.assertEqual(result["axis_atom_counts"], [2]*4)
        self.assertEqual(result["boxes_checked"], 16)


if __name__ == "__main__":
    unittest.main()
