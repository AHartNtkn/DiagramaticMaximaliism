import unittest
from fractions import Fraction as Q
import algebra as a


class AlgebraTests(unittest.TestCase):
    def test_resultant(self):
        self.assertEqual(a.resultant([-2, 0, 1], [-3, 0, 1]), 1)
        self.assertEqual(a.resultant([-2, 0, 1], [0, 1]), -2)
        self.assertEqual(a.resultant([2], [1, 2, 1]), 4)

    def test_sturm_quartic(self):
        p = [4, 0, -5, 0, 1]
        intervals = a.isolate_roots(p)
        self.assertEqual(len(intervals), 4)
        self.assertTrue(all(a.root_count(p, lo, hi) == 1 for lo, hi in intervals))
        self.assertEqual(a.root_count([1, 0, 1], -4, 4), 0)

    def test_ordered_field(self):
        field = a.RealField([-2, 0, 1], 1, 2)
        alpha = field.element([0, 1])
        self.assertEqual(alpha * alpha, field.element([2]))
        self.assertTrue(alpha > field.element(['7/5']))
        self.assertTrue(alpha < field.element(['3/2']))
        self.assertEqual((alpha + 1) * (alpha - 1), 1)
        self.assertEqual((1 / (alpha + 1)), alpha - 1)

    def test_reducible_defining_polynomial(self):
        field = a.RealField([-2, 0, -1, 0, 1], 1, 2)
        alpha = field.element([0, 1])
        self.assertEqual(alpha * alpha, 2)
        self.assertEqual(1 / (alpha * alpha + 1), Q(1, 3))
        self.assertEqual(field.sign([-2, 0, 1]), 0)
        with self.assertRaises(ZeroDivisionError):
            1 / (alpha * alpha - 2)

    def test_repeated_roots(self):
        intervals = a.isolate_roots([1, -2, 1])
        self.assertEqual(len(intervals), 1)
        self.assertEqual(a.root_count([1, -2, 1], *intervals[0]), 1)

    def test_float_rejection(self):
        with self.assertRaises(ValueError):
            a.rational(0.5)
        with self.assertRaises(ValueError):
            a.RealField([-2, 0, 1], -2, 2)


if __name__ == '__main__':
    unittest.main()
