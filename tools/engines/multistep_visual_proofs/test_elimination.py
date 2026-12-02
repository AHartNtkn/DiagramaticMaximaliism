import unittest

from geometry import RF, atom, formula_value
from model import Oracle, Problem, claim_truth, linear_witness
from test_solver import projection


class EliminationTests(unittest.TestCase):
    def test_constant_pivot_keeps_projection_zero_stratum(self):
        p = Problem(projection(1))
        ctx, names = p.symbolic_outputs()
        values, guard, unique = linear_witness(ctx.predicate(p.raw_predicate), names)
        self.assertTrue(unique)
        self.assertTrue(formula_value(guard, {'t': 0}))
        self.assertEqual(values[names[0]].evaluate({'t': 0}), 0)
        self.assertEqual(values[names[1]].evaluate({'t': 0}), 0)

    def test_univariate_gcd_prevents_denominator_growth(self):
        t = RF.variable('t')
        result = (t * (1 + t ** 2)) / ((1 + t ** 2) * (2 + t ** 2))
        expected = t / (2 + t ** 2)
        self.assertEqual(result.key(), expected.key())

    def test_regular_countermodel_before_singular_fiber_elimination(self):
        spec = projection(1)
        spec['parameters'] = ['s']
        spec['premises']['B']['coordinates'] = [1, 1]
        spec['metric'] = [1, 0, {'param': 's'}]
        class RegularOracle(Oracle):
            def quantified(self, formula, order, kinds):
                raise AssertionError('a regular-cell countermodel suffices without a quantified fallback')
        result = claim_truth(Problem(spec), [], RegularOracle())
        self.assertFalse(result['valid'])
        self.assertEqual(result['method'], 'linear-unique-counterexample')


if __name__ == '__main__':
    unittest.main()
