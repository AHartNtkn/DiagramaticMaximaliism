import unittest
from fractions import Fraction as F
try:
    import algebra as a
except ImportError:
    a = None


class AlgebraTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(a, 'The exact producer algebra must be implemented')

    def test_determinant_identity_and_cancellation(self):
        p = a.parse(['det', [['x', '1'], ['1', 'x']]], ['x'])
        self.assertEqual(a.terms(p), [['-1', [0]], ['1', [2]]])
        self.assertEqual(a.parse(['sub', ['pow', 'x', 2], ['pow', 'x', 2]], ['x']), {})

    def test_incircle_and_orientation(self):
        rows = [[x, y, ['add', ['pow', x, 2], ['pow', y, 2]], 1]
                for x, y in [(0, 0), (2, 0), (0, 2), ('x', 'y')]]
        p = a.parse(['det', rows], ['x', 'y'])
        self.assertEqual(a.evaluate(p, [F(1), F(1)]), 8)
        self.assertEqual(a.evaluate(p, [F(2), F(2)]), 0)
        self.assertEqual(a.evaluate(p, [F(3), F(3)]), -24)

    def test_exact_affine_substitution(self):
        p = a.parse(['add', ['pow', 'x', 2], ['mul', 2, 'y']], ['x', 'y'])
        self.assertEqual(a.restrict(p, [F(-1), F(0)], [F(1), F(3)]), [F(1), F(2), F(4)])

    def test_lipschitz_bound_is_scale_aware(self):
        p = a.parse(['add', ['pow', 'x', 2], ['mul', 3, 'y']], ['x', 'y'])
        self.assertEqual(a.lipschitz(p, [[F(-2), F(2)], [F(-3), F(3)]]), 7)

    def test_float_and_unknown_operator_rejected(self):
        for value in [0.5, ['sin', 'x'], ['pow', 'x', -1]]:
            with self.assertRaises((ValueError, TypeError)):
                a.parse(value, ['x'])


if __name__ == '__main__':
    unittest.main()
