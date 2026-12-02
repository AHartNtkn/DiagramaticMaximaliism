"""Independent exact-boundary and repair-conditioning regressions."""
from fractions import Fraction
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent.parent
API = {'__name__':'test_embedded'}
exec((HERE/'checker.py').read_text(),API)

def formula(terms, relation='=', n=2):
    return API['formula']({'op': relation, 'poly': terms}, n)


class BoundaryAndConditioning(unittest.TestCase):
    def test_graph_boundary_recovers_parabola_origin(self):
        legal = formula([['1', 0, 1], ['-1', 2, 0]])
        cue = formula([['1', 1, 0]], '>')
        repair = API['map_read']([{'when': True, 'value':
                                  [[['1', 1, 0]], [['1', 2, 0]]]}], 2, 2)
        report = API['global_boundary'](legal, cue, repair, True, 2, API['Evidence']())
        self.assertTrue(report['complete'])
        self.assertEqual(report['method'], 'graph_homeomorphism')
        self.assertEqual([s['sample'] for s in report['strata']], [['0']])
        self.assertEqual(report['parametrization'][1]['numerator'], [['1', 2]])

    def test_graph_boundary_respects_removed_parameter_point(self):
        legal = formula([['-1', 0, 0], ['1', 1, 1]])
        cue = formula([['1', 1, 0]], '>')
        repair = API['map_read']([{'when': True, 'value': [
            [['1', 1, 0]], {'numerator': [['1', 0, 0]], 'denominator': [['1', 1, 0]]},
        ]}], 2, 2)
        report = API['global_boundary'](legal, cue, repair, True, 2, API['Evidence']())
        self.assertEqual(report['method'], 'graph_homeomorphism')
        self.assertEqual(report['strata'], [])

    def test_product_boundary_with_discrete_other_factor(self):
        legal = formula([['-1', 0, 0], ['1', 0, 2]])
        cue = formula([['1', 1, 0]], '>')
        report = API['global_boundary'](legal, cue, [], False, 2, API['Evidence']())
        self.assertEqual(report['method'], 'product_relative_boundary')
        self.assertEqual(sorted(s['sample'] for s in report['strata']),
                         [['0', '-1'], ['0', '1']])
        self.assertTrue(all(s['dimension'] == 0 for s in report['strata']))

    def test_regular_zero_shortcut_requires_full_plane(self):
        x, y = API['variable'](0, 2), API['variable'](1, 2)
        p = API['mul'](API['add'](x, y),
                      API['sub'](API['add'](x, y), API['constant'](1, 2)))
        legal = API['AND'](API['atom'](x, '>='), API['atom'](y, '>='),
                           API['atom'](API['sub'](API['constant'](2, 2), x), '>='),
                           API['atom'](API['sub'](API['constant'](2, 2), y), '>='))
        cue = API['atom'](p, '>')
        original_cad = API['ra_cad']
        requested = []

        def stop_before_expensive_qe(job):
            if len(job['variables']) > 2:
                requested.append(job)
                raise RuntimeError('new quantified CAD requested')
            return original_cad(job)

        API['ra_cad'] = stop_before_expensive_qe
        try:
            with self.assertRaisesRegex(RuntimeError, 'new quantified CAD requested'):
                API['global_boundary'](legal, cue, [], False, 2, API['Evidence']())
        finally:
            API['ra_cad'] = original_cad
        self.assertEqual(len(requested), 1)
        self.assertEqual(len(requested[0]['variables']), 5)
        self.assertEqual([q['kind'] for q in requested[0]['quantifiers']],
                         ['forall', 'exists', 'exists'])

    def test_five_variable_epsilon_closure_of_half_plane(self):
        n = 5
        x, z, eps, u, v = [API['variable'](i, n) for i in range(n)]
        opposite = API['OR'](
            API['AND'](API['atom'](x, '>'), API['atom'](u, '<=')),
            API['AND'](API['atom'](x, '<='), API['atom'](u, '>')))
        near = []
        for a, b in ((x, u), (z, v)):
            delta = API['sub'](b, a)
            near.extend([API['atom'](API['sub'](eps, delta), '>'),
                         API['atom'](API['add'](eps, delta), '>')])
        f = API['IMPLIES'](API['atom'](eps, '>'), API['AND'](opposite, *near))
        ps, fs = API['compile_formulas']([f], n)
        result = API['ra_cad']({
            'kind': 'cad', 'variables': ['x', 'z', 'epsilon', 'u', 'v'],
            'polynomials': ps, 'formula': fs[0], 'quantifiers': [
                {'var': 'epsilon', 'kind': 'forall'},
                {'var': 'u', 'kind': 'exists'}, {'var': 'v', 'kind': 'exists'},
            ],
        })
        free_cells = [c for c in result['cells'] if c['level'] == 2]
        self.assertTrue(any(c['truth'] for c in free_cells))
        self.assertTrue(any(not c['truth'] for c in free_cells))
        for cell in free_cells:
            self.assertEqual(cell['truth'], cell['sample'][0] == '0')

    def test_rational_jacobian_bound_is_exact(self):
        repair = API['map_read']([{'when': True, 'value': [
            [['1', 1, 0]], {'numerator': [['1', 0, 0]],
                            'denominator': [['1', 0, 0], ['1', 2, 0]]},
        ]}], 2, 2)
        exact = API['audit_repair_conditioning'](
            repair, True, True, '91/64', 2, API['Evidence']())
        too_small = API['audit_repair_conditioning'](
            repair, True, True, '7/5', 2, API['Evidence']())
        self.assertTrue(exact['proof']['holds'])
        self.assertFalse(too_small['proof']['holds'])

    def test_closed_branch_switch_preserves_conditioning_certificate(self):
        repair = API['map_read']([
            {'when': {'op': '<=', 'poly': [['1', 1]]}, 'value': [[['-1', 1]]]},
            {'when': {'op': '>=', 'poly': [['1', 1]]}, 'value': [[['1', 1]]]},
        ], 1, 1)
        report = API['audit_repair_conditioning'](
            repair, True, True, '1', 1, API['Evidence']())
        self.assertTrue(report['proof']['holds'])

    def test_cancelled_rational_derivative_uses_declared_domain(self):
        repair = API['map_read']([{'when': True, 'value': [
            {'numerator': [['1', 2]], 'denominator': [['1', 1]]},
        ]}], 1, 1)
        ambient = formula([['1', 1]], '!=', n=1)
        report = API['audit_repair_conditioning'](
            repair, True, ambient, '1', 1, API['Evidence']())
        self.assertTrue(report['proof']['holds'])

    def test_history_rejects_legal_endpoints_with_illegal_interior(self):
        circle = formula([['-1', 0, 0], ['1', 0, 2], ['1', 2, 0]])
        history = {
            'id': 'diameter',
            'path': [{'when': True, 'value': [[['1', 0], ['-2', 1]], []]}],
            'base': [[['-1', 0, 2], ['1', 2, 0]], [['2', 1, 1]]],
            'observation': [[['1', 1, 0]]],
        }
        report = API['audit_history_path'](history, circle, [], 2, API['Evidence']())
        self.assertEqual(report['status'], 'ILLEGAL_PATH')
        self.assertTrue(report['continuous']['holds'])
        self.assertFalse(report['legality']['holds'])
        self.assertNotIn('base_return', report)

    def test_history_rejects_discontinuous_jump_between_legal_states(self):
        circle = formula([['-1', 0, 0], ['1', 0, 2], ['1', 2, 0]])
        history = {
            'id': 'jump',
            'path': [
                {'when': {'op': '<=', 'poly': [['-1/2', 0], ['1', 1]]},
                 'value': [[['1', 0]], []]},
                {'when': {'op': '>=', 'poly': [['-1/2', 0], ['1', 1]]},
                 'value': [[['-1', 0]], []]},
            ],
            'base': [[['-1', 0, 2], ['1', 2, 0]], [['2', 1, 1]]],
            'observation': [[['1', 1, 0]]],
        }
        report = API['audit_history_path'](history, circle, [], 2, API['Evidence']())
        self.assertEqual(report['status'], 'INVALID_PATH')
        self.assertFalse(report['continuous']['holds'])
        self.assertNotIn('base_return', report)


if __name__ == '__main__':
    unittest.main()
