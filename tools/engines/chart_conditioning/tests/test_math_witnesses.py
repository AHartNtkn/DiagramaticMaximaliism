"""Constructive rational witnesses independent of certificate field matching.

The triangle test constructs actual collinear point perturbations and measures
their coordinate displacement. The LP test uses the known optimum of a box
and independently verifies primal feasibility and every dual identity.
"""

from fractions import Fraction
from itertools import combinations
from pathlib import Path
from random import Random
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from exact import maximize
from geometry import triangle_radius


F = Fraction


def signed_double_area(points):
    """Shoelace determinant, without calling the producer's orientation code."""
    return sum(
        points[i][0] * points[(i + 1) % 3][1]
        - points[(i + 1) % 3][0] * points[i][1]
        for i in range(3)
    )


def inner(left, right):
    return sum((a * b for a, b in zip(left, right)), F(0))


def exact_cases():
    """Reproduce the independent review's 98 triangles and 30 box programs."""
    random = Random(75)
    triangles = []
    for trial in range(100):
        points = tuple(
            (F(random.randrange(17), 16), F(random.randrange(17), 16))
            for unused in range(3)
        )
        if signed_double_area(points) != 0:
            triangles.append((trial, points))

    programs = []
    for dimension in (2, 3, 4):
        for trial in range(10):
            objective = tuple(F(random.randrange(-5, 6)) for unused in range(dimension))
            programs.append((dimension, trial, objective))
    return triangles, programs


class IndependentMathWitnessTests(unittest.TestCase):
    def test_98_actual_collinear_failure_perturbations(self):
        triangles, unused_programs = exact_cases()
        self.assertEqual(len(triangles), 98)

        for trial, points in triangles:
            with self.subTest(trial=trial, points=points):
                returned_radius = triangle_radius(points)
                self.assertIsInstance(returned_radius, F)
                self.assertGreater(returned_radius, 0)

                # Select a line, then move each point onto that line using an
                # attaining L-infinity displacement. The subsequent checks
                # measure the actual points; they do not compare only formulas.
                normals = [(F(1), F(0)), (F(0), F(1))]
                normals.extend(
                    (left[1] - right[1], right[0] - left[0])
                    for left, right in combinations(points, 2)
                )
                lines = []
                for normal in normals:
                    size = abs(normal[0]) + abs(normal[1])
                    if size == 0:
                        continue
                    projections = [inner(normal, point) for point in points]
                    center = (min(projections) + max(projections)) / 2
                    width_budget = (max(projections) - min(projections)) / (2 * size)
                    lines.append((width_budget, normal, center))

                unused_budget, normal, center = min(lines)
                size = abs(normal[0]) + abs(normal[1])
                direction = tuple(F((value > 0) - (value < 0)) for value in normal)
                moved = []
                halfway = []
                displacements = []
                for point in points:
                    multiplier = (center - inner(normal, point)) / size
                    displacement = tuple(multiplier * sign for sign in direction)
                    moved_point = tuple(point[axis] + displacement[axis] for axis in range(2))
                    halfway_point = tuple(point[axis] + displacement[axis] / 2 for axis in range(2))
                    moved.append(moved_point)
                    halfway.append(halfway_point)
                    displacements.extend(abs(moved_point[axis] - point[axis]) for axis in range(2))
                    self.assertEqual(inner(normal, moved_point), center)

                self.assertEqual(max(displacements), returned_radius)
                self.assertTrue(all(distance <= returned_radius for distance in displacements))
                self.assertEqual(signed_double_area(moved), 0)
                self.assertGreater(signed_double_area(halfway) * signed_double_area(points), 0)

    def test_30_box_optima_and_all_primal_dual_identities(self):
        unused_triangles, programs = exact_cases()
        self.assertEqual(len(programs), 30)

        for dimension, trial, objective in programs:
            with self.subTest(dimension=dimension, trial=trial, objective=objective):
                rows = []
                bounds = []
                for axis in range(dimension):
                    positive = [F(coordinate == axis) for coordinate in range(dimension)]
                    rows.extend((positive, [-value for value in positive]))
                    bounds.extend((F(1), F(0)))

                primal, dual, reported_value = maximize(rows, bounds, objective)
                self.assertEqual(len(primal), dimension)
                self.assertEqual(len(dual), len(rows))
                self.assertTrue(all(isinstance(value, F) for value in primal + dual))
                self.assertIsInstance(reported_value, F)

                # Each coordinate is independently in [0,1]; its maximizing
                # endpoint is 1 for a positive coefficient and 0 for a negative
                # coefficient. This oracle needs no LP or active-basis search.
                known_optimum = sum((max(coefficient, F(0)) for coefficient in objective), F(0))
                self.assertEqual(reported_value, known_optimum)
                self.assertTrue(all(F(0) <= coordinate <= F(1) for coordinate in primal))

                slacks = [bound - inner(row, primal) for row, bound in zip(rows, bounds)]
                self.assertTrue(all(slack >= 0 for slack in slacks))
                self.assertTrue(all(multiplier >= 0 for multiplier in dual))

                for column, coefficient in enumerate(objective):
                    dual_column = sum(
                        (dual[row] * rows[row][column] for row in range(len(rows))), F(0)
                    )
                    self.assertEqual(dual_column, coefficient)

                primal_value = inner(objective, primal)
                dual_value = inner(bounds, dual)
                self.assertEqual(primal_value, known_optimum)
                self.assertEqual(dual_value, known_optimum)
                self.assertEqual(primal_value, dual_value)
                self.assertTrue(all(multiplier * slack == 0 for multiplier, slack in zip(dual, slacks)))


if __name__ == '__main__':
    unittest.main()
