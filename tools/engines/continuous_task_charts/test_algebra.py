"""Exact symbolic arithmetic and semantic boundary tests."""
import importlib.util
import unittest
from fractions import Fraction as F


class AlgebraTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('engine'), 'engine is implemented')
        import engine
        self.e = engine

    def test_polynomial_product_and_derivative(self):
        e = self.e
        x, y = e.variable(2, 0), e.variable(2, 1)
        q = e.pmul(e.padd(x, y), e.padd(x, e.pscale(y, -1)))
        self.assertEqual(q, {(2, 0): F(1), (0, 2): F(-1)})
        self.assertEqual(e.pderivative(q, 0), {(1, 0): F(2)})

    def test_even_power_interval_does_not_cross_zero(self):
        self.assertEqual(self.e.pinterval({(2,): F(1)}, [(F(-2), F(3))]), (F(0), F(9)))

    def test_rational_factorization(self):
        e = self.e
        x, y = e.variable(2, 0), e.variable(2, 1)
        one = e.constant(2, 1)
        maps = [e.Rat(x, e.padd(one, y), 2), e.Rat(y, one, 2)]
        decoder = e.factor(x, maps, 2)
        self.assertIsNotNone(decoder)
        self.assertEqual(e.compose(decoder, maps).num, e.pmul(x, e.padd(one, y)))
        self.assertTrue(e.rat_equal(e.compose(decoder, maps), e.Rat(x, one, 2)))

    def test_degree_failure_does_not_mean_fibre_collision(self):
        e = self.e
        x = e.variable(1, 0)
        maps = [e.Rat({(3,): F(1)}, e.constant(1, 1), 1)]
        self.assertIsNone(e.factor(x, maps, 3))

    def test_rref_consistency(self):
        e = self.e
        self.assertEqual(e.linear_solve([[F(1), F(1)], [F(2), F(2)]], [F(1), F(2)]), [F(1), F(0)])
        self.assertIsNone(e.linear_solve([[F(1)], [F(1)]], [F(0), F(1)]))

    def test_floats_rejected(self):
        import json
        with self.assertRaises(ValueError):
            self.e.no_floats(json.loads('{"bad": [0.5]}'))

    def test_sensor_cancellation_cannot_make_a_pole_a_valid_chart(self):
        data = {'version': 1, 'variables': ['x'],
                'domain': {'boxes': [[['-1', '1']]]},
                'tasks': [{'id': 'zero', 'observables': [[]], 'tolerance': '1'}],
                'charts': [{'id': 'pole', 'map': [
                    {'num': [['1', [0]]], 'den': [['1', [1]]]},
                    {'num': [['1', [0]]], 'den': [['1', [1]]]}]}],
                'profiles': [{'id': 'cancel', 'sensor': [['1', '-1']], 'h': '1/8'}]}
        row = self.e.solve(data)['rows'][0]
        self.assertEqual(row['status'], 'INCONCLUSIVE')

    def test_jacobian_certificate_uses_regular_interior_point(self):
        import json
        from pathlib import Path
        data = json.loads(Path('probes/04_linked_atlas.json').read_text())
        certificate = next(c for c in self.e.solve(data)['universal'] if c['type'] == 'task_jacobian_rank')
        self.assertEqual(certificate['rank'], 2)

    def test_zero_numerator_does_not_remove_declared_pole(self):
        e = self.e
        r = e.parse_rat({'num': [], 'den': [['1', [1]]]}, 1)
        with self.assertRaises(ArithmeticError):
            r.interval([(F(-1), F(1))])

    def test_unknown_candidate_prevents_optimality_divergence_claim(self):
        data = {'version': 1, 'variables': ['x', 'y'],
                'domain': {'boxes': [[['-1', '1'], ['-1', '1']]]},
                'tasks': [{'id': 'x', 'observables': [[['1', [1, 0]]]], 'tolerance': '1'},
                          {'id': 'y', 'observables': [[['1', [0, 1]]]], 'tolerance': '1'}],
                'charts': [{'id': 'x', 'map': [[['1', [1, 0]]]]},
                           {'id': 'y', 'map': [[['1', [0, 1]]]]},
                           {'id': 'unknown', 'map': [[['1', [5, 0]]], [['1', [0, 1]]]]}],
                'profiles': [{'id': 'reader', 'h': '1/8'}]}
        result = self.e.solve(data)
        self.assertTrue(all(not row['complete'] for row in result['frontiers']))
        self.assertEqual(result['task_divergences'], [])

    def test_atlas_switch_cost_boundary_is_included(self):
        import json
        from pathlib import Path
        data = json.loads(Path('probes/04_linked_atlas.json').read_text())
        data['profiles'][0]['switch_cost'] = '2'
        result = self.e.solve(data)
        self.assertTrue(any(c['type'] == 'shear_atlas_bound' for c in result['universal']))
        self.assertEqual(len(result['frontiers'][0]['candidates']), 1)

    def test_user_chart_label_cannot_collide_with_atlas_identifier(self):
        import checker
        x, y = [['1', [1, 0]]], [['1', [0, 1]]]
        data = {'version': 1, 'variables': ['x', 'y'],
                'domain': {'boxes': [[['-1', '1'], ['-1', '1']]]},
                'tasks': [{'id': 'joint', 'observables': [x, y], 'tolerance': '1'}],
                'charts': [{'id': 'A', 'map': [x, y]},
                           {'id': 'B', 'map': [[['2', [1, 0]]], [['2', [0, 1]]]]},
                           {'id': 'atlas:["A","B",[0,1]]', 'map': [x]}],
                'profiles': [{'id': 'reader', 'h': '1/8'}], 'atlas': True}
        self.assertTrue(checker.check(data, self.e.solve(data)))

    def test_family_references_require_unique_identifiers(self):
        data = {'version': 1, 'variables': ['x', 'y'],
                'domain': {'boxes': [[['-1', '1'], ['-1', '1']]]},
                'tasks': [{'id': 'x', 'observables': [[['1', [1, 0]]]], 'tolerance': '1'}],
                'families': [{'id': 'f', 'kind': 'coordinate_subsets', 'dimensions': [1]},
                             {'id': 'f', 'kind': 'coordinate_subsets', 'dimensions': [2]}],
                'profiles': [{'id': 'reader', 'h': '1/8'}]}
        with self.assertRaises(ValueError):
            self.e.solve(data)


if __name__ == '__main__':
    unittest.main()
