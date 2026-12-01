"""Behavioral checks for convex duality, complete envelopes, and cusp strata."""
import copy
import importlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class GeometryProofs(unittest.TestCase):
    def derive(self, filename, disabled=()):
        try:
            module = importlib.import_module('geometry_rules')
            kernel = importlib.import_module('kernel')
        except ImportError as exc:
            self.fail('convex and curve inference is not implemented: ' + str(exc))
        spec = json.loads((ROOT / 'specs' / filename).read_text())
        k = kernel.Kernel(spec, disabled)
        return spec, getattr(module, 'derive_' + spec['kind'])(spec, k), k

    def checker(self):
        try:
            module = importlib.import_module('checker')
        except ImportError as exc:
            self.fail('independent geometric checking is not implemented: ' + str(exc))
        self.assertTrue(hasattr(module, 'check_curve'), 'independent curve checker is not implemented')
        return module

    def test_power_full_dual_keeps_negative_slope_boundary(self):
        _, w, k = self.derive('convex_power.json')
        self.assertEqual(w['dual_branches'][0],
                         {'condition': 'nonpositive', 'value': '0', 'optimizer': '0'})
        self.assertEqual(k.normal(k.p(w['dual_exponent']) - k.p('p/(p-1)')), 0)
        self.assertEqual(w['contact']['zero_primal_dual_upper'], '0')
        self.assertEqual(w['audit']['interval'], ['7/3', '7/3'])

    def test_flat_piece_produces_interval_of_contacts(self):
        _, w, _ = self.derive('convex_flat.json')
        self.assertEqual([piece['slope'] for piece in w['pieces']], ['-1', '0', '1'])
        self.assertEqual(w['dual_domain'], ['-1', '1'])
        self.assertEqual(w['contact_pieces'][1], {'lower': '-1', 'upper': '1', 'slope': '0'})
        self.assertEqual([vertex['x'] for vertex in w['vertices']], ['-1', '1'])

    def test_abs_keeps_boundary_support_rays(self):
        _, w, _ = self.derive('convex_abs.json')
        self.assertEqual(w['dual_domain'], ['-1', '1'])
        self.assertEqual(w['dual_branches'], [{'lower': '-1', 'upper': '1', 'value': '0'}])
        self.assertEqual(w['contact_vertices'], [{'x': '0', 'lower': '-1', 'upper': '1'}])
        self.assertEqual(len(w['contact_pieces']), 2)

    def test_ellipse_has_four_ordinary_cusps_with_nondegenerate_jets(self):
        _, w, k = self.derive('curve_ellipse.json')
        self.assertEqual(w['critical_mode'], 'finite')
        self.assertEqual(w['ordinary_cusp_count'], 4)
        self.assertEqual(len(w['singularities']), 4)
        for item in w['singularities']:
            self.assertEqual(item['kind'], 'ordinary_cusp')
            self.assertEqual(k.p(item['jet_determinant']).subs({k.symbols['a']: 2, k.symbols['b']: 1}), 81)
        self.assertEqual(sorted(item['extremum'] for item in w['singularities']),
                         ['maximum', 'maximum', 'minimum', 'minimum'])

    def test_circle_is_one_image_point_and_zero_ordinary_cusps(self):
        _, w, _ = self.derive('curve_circle.json')
        self.assertEqual(w['center'], ['0', '0'])
        self.assertEqual(w['critical_mode'], 'all')
        self.assertEqual(w['ordinary_cusp_count'], 0)
        self.assertEqual(w['singularities'], [])

    def test_checker_rejects_changed_center_and_missing_cusp(self):
        spec, w, _ = self.derive('curve_ellipse.json')
        checker = self.checker()
        checker.check_curve(spec, w)
        corrupt = copy.deepcopy(w)
        corrupt['center'][0] = '(' + corrupt['center'][0] + ') + 1'
        with self.assertRaises(ValueError):
            checker.check_curve(spec, corrupt)
        corrupt = copy.deepcopy(w)
        corrupt['singularities'].pop()
        with self.assertRaises(ValueError):
            checker.check_curve(spec, corrupt)

    def test_checker_rejects_wrong_dual_and_omitted_contact_ray(self):
        checker = self.checker()
        for filename in ['convex_power.json', 'convex_abs.json']:
            spec, w, _ = self.derive(filename)
            checker.check_convex(spec, w)
            corrupt = copy.deepcopy(w)
            if filename == 'convex_power.json':
                corrupt['dual_branches'][1]['value'] += '+1'
            else:
                corrupt['contact_pieces'].pop()
            with self.assertRaises(ValueError):
                checker.check_convex(spec, corrupt)

    def test_shared_primitive_ablations_disable_actual_derivations(self):
        kernel = importlib.import_module('kernel')
        for operation, fixture in [('eliminate', 'curve_ellipse.json'),
                                   ('differentiate', 'convex_power.json'),
                                   ('interval', 'curve_ellipse.json')]:
            with self.assertRaises(kernel.Unsupported):
                self.derive(fixture, disabled=[operation])

    def test_nonradical_critical_root_cannot_be_silently_omitted(self):
        module=importlib.import_module('geometry_rules')
        kernel=importlib.import_module('kernel')
        spec={'symbols':{'z':{'real':True}},'parameter_domain':[None,None]}
        k=kernel.Kernel(spec)
        z=k.symbols['z']
        with self.assertRaises(kernel.Unsupported):
            module._critical_elimination(spec,k,[z**5-z+1],[z],[],lambda value:value,[])

    def test_circle_algebraization_does_not_assume_one_quadrant(self):
        module=importlib.import_module('geometry_rules')
        kernel=importlib.import_module('kernel')
        spec=json.loads((ROOT/'specs'/'curve_ellipse.json').read_text())
        spec['symbols']['c']={'positive':True}
        with self.assertRaises(kernel.Unsupported):
            module.derive_curve(spec,kernel.Kernel(spec))

    def test_unknown_geometric_query_cannot_receive_a_complete_certificate(self):
        module=importlib.import_module('geometry_rules')
        kernel=importlib.import_module('kernel')
        for filename in ['convex_abs.json','curve_circle.json']:
            spec=json.loads((ROOT/'specs'/filename).read_text())
            spec['query']=['unimplemented_query']
            with self.subTest(kind=spec['kind']),self.assertRaises(kernel.Unsupported):
                getattr(module,'derive_'+spec['kind'])(spec,kernel.Kernel(spec))

    def test_unread_geometry_premise_cannot_be_silently_accepted(self):
        module=importlib.import_module('geometry_rules')
        kernel=importlib.import_module('kernel')
        spec=json.loads((ROOT/'specs'/'convex_abs.json').read_text())
        spec['additional_domain']=['x>10']
        with self.assertRaises(kernel.Unsupported):
            module.derive_convex(spec,kernel.Kernel(spec))

    def test_nonreal_translation_is_not_a_real_plane_curve(self):
        module=importlib.import_module('geometry_rules')
        kernel=importlib.import_module('kernel')
        spec=json.loads((ROOT/'specs'/'curve_circle.json').read_text())
        spec['symbols']['z']={'real':False}
        spec['curve'][0]='a*cos(t)+z'
        with self.assertRaises(ValueError):
            module.derive_curve(spec,kernel.Kernel(spec))

    def test_exact_audit_obeys_integer_parameter_assumption(self):
        module=importlib.import_module('geometry_rules')
        kernel=importlib.import_module('kernel')
        spec=json.loads((ROOT/'specs'/'convex_power.json').read_text())
        spec['symbols']['p']={'positive':True,'integer':True}
        with self.assertRaises(kernel.Unsupported):
            module.derive_convex(spec,kernel.Kernel(spec))


if __name__ == '__main__':
    unittest.main()
