"""Mathematical contracts for equation-derived planar-flow certificates."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import unittest

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def read_spec(name):
    return json.loads((ROOT / 'specs' / ('flow_' + name + '.json')).read_text())


def independent_fragment():
    namespace = {'__name__': 'flow_fragment_under_test'}
    source = (ROOT / 'checker_base.fragment').read_text() + '\n' + (ROOT / 'check_flow.fragment').read_text()
    exec(compile(source, 'independent_flow_checker', 'exec'), namespace)
    return namespace['check_flow']


class FlowContract(unittest.TestCase):
    def synthesize(self, name, disabled=()):
        self.assertTrue((ROOT / 'flow_rules.py').is_file(),
                        'planar-flow derivation has not been implemented')
        self.assertTrue((ROOT / 'check_flow.fragment').is_file(),
                        'independent planar-flow checking has not been implemented')
        from kernel import Kernel
        from flow_rules import derive_flow
        spec = read_spec(name)
        kernel = Kernel(spec, disabled=disabled)
        witness = derive_flow(spec, kernel)
        return spec, kernel, witness

    def test_radial_identity_and_three_exact_parameter_strata(self):
        spec, k, w = self.synthesize('radial')
        self.assertEqual(k.normal(k.p(w['quadratic']) - k.p('x**2+y**2')), 0)
        self.assertEqual(k.normal(k.p(w['lie_quadratic']) -
                                 k.p('2*(x**2+y**2)*(mu-x**2-y**2)')), 0)
        self.assertEqual(w['bifurcation']['critical_value'], '0')
        self.assertEqual([row['sign'] for row in w['bifurcation']['strata']], [-1, 0, 1])
        result = independent_fragment()(spec, w)
        self.assertIn('unique_equilibrium', result['claims'])
        self.assertIn('exact_periodic_circle_when_growth_positive_and_anisotropy_zero', result['claims'])

    def test_broken_rotation_has_elliptic_trap_and_no_circular_orbit(self):
        spec, k, w = self.synthesize('anisotropic')
        self.assertEqual(k.normal(k.p(w['quadratic']) -
                                 k.p('(1-eps)*x**2+(1+eps)*y**2')), 0)
        annulus = w['annulus']
        for field, expected in [('lower_level', 'mu/4'), ('upper_level', '3*mu'),
                                ('inner_lie_lower', 'mu**2/4'),
                                ('outer_lie_upper', '-6*mu**2')]:
            self.assertEqual(k.normal(k.p(annulus[field]) - k.p(expected)), 0)
        result = independent_fragment()(spec, w)
        self.assertIn('unique_attracting_periodic_orbit_when_growth_positive', result['claims'])
        self.assertIn('noncircular_when_anisotropy_nonzero', result['claims'])
        self.assertEqual([s['dimension'] for s in w['linear_symmetry']['strata']], [1, 0])

    def test_positive_logarithmic_integral_is_derived_with_complete_equilibrium(self):
        spec, k, w = self.synthesize('conservative')
        self.assertEqual(k.normal(k.p(w['potential']) -
                                 k.p('c*u-d*log(u)+b*v-a*log(v)')), 0)
        self.assertEqual(k.p(w['lie_potential']), 0)
        self.assertEqual([k.p(x) for x in w['equilibrium']], [k.p('d/c'), k.p('a/b')])
        result = independent_fragment()(spec, w)
        self.assertIn('every_positive_regular_level_is_periodic', result['claims'])
        self.assertEqual(w['level_box']['normalized_bounds'], [['1/8', '4'], ['1/8', '4']])

    def test_logistic_perturbation_has_exact_dissipation_and_single_invariant_zero(self):
        spec, k, w = self.synthesize('logistic')
        self.assertEqual(k.normal(k.p(w['lie_potential']) -
                                 k.p('-k*(c*u-d)**2/c')), 0)
        result = independent_fragment()(spec, w)
        self.assertIn('global_positive_quadrant_convergence_when_damping_positive', result['claims'])
        self.assertIn('no_positive_quadrant_cycles_when_damping_positive', result['claims'])
        self.assertEqual(w['dissipation']['zero_set_coordinate'], 'u')

    def test_independent_checker_rejects_changed_equation_and_changed_witness(self):
        spec, k, w = self.synthesize('anisotropic')
        checker = independent_fragment()
        bad = copy.deepcopy(w)
        bad['lie_quadratic'] = '(' + bad['lie_quadratic'] + ')+1'
        with self.assertRaises(ValueError):
            checker(spec, bad)
        bad = copy.deepcopy(w)
        bad['annulus']['lower_level'] = bad['annulus']['upper_level']
        with self.assertRaises(ValueError):
            checker(spec, bad)
        changed = copy.deepcopy(spec)
        changed['equations'][0] += '+x**3'
        with self.assertRaises(ValueError):
            checker(changed, w)
        bad = copy.deepcopy(w)
        del bad['equilibrium_ideal']
        with self.assertRaises(ValueError):
            checker(spec, bad)

    def test_dissipation_sign_corruption_is_rejected(self):
        spec, k, w = self.synthesize('logistic')
        bad = copy.deepcopy(w)
        bad['lie_potential'] = '-(' + bad['lie_potential'] + ')'
        with self.assertRaises(ValueError):
            independent_fragment()(spec, bad)

    def test_symmetry_basis_cannot_vanish_on_its_equality_stratum(self):
        spec, kernel, witness = self.synthesize('anisotropic')
        bad = copy.deepcopy(witness)
        basis = bad['linear_symmetry']['strata'][0]['basis']
        bad['linear_symmetry']['strata'][0]['basis'] = [
            ['eps*(' + entry + ')' for entry in vector] for vector in basis]
        with self.assertRaises(ValueError):
            independent_fragment()(spec, bad)

    def test_every_shared_operation_is_causal_for_radial_proof(self):
        from kernel import Unsupported
        for operation in ['differentiate', 'nullspace', 'eliminate', 'interval']:
            with self.subTest(operation=operation):
                with self.assertRaises(Unsupported):
                    self.synthesize('radial', [operation])

    def test_labels_do_not_affect_derivation(self):
        spec, k, w = self.synthesize('radial')
        from kernel import Kernel
        from flow_rules import derive_flow
        spec['title'] = 'Unrelated arbitrary label'
        spec['id'] = 'a-label-is-not-a-rule'
        self.assertEqual(w, derive_flow(spec, Kernel(spec)))

    def test_full_plane_and_continuous_growth_assumptions_cannot_be_narrowed(self):
        spec, kernel, witness = self.synthesize('radial')
        from kernel import Kernel
        from flow_rules import derive_flow
        for name, flags in [('x', {'positive': True}), ('mu', {'nonzero': True}),
                            ('mu', {'integer': True})]:
            changed = copy.deepcopy(spec)
            changed['symbols'][name] = flags
            with self.subTest(name=name, flags=flags):
                with self.assertRaises(ValueError):
                    derive_flow(changed, Kernel(changed))
                with self.assertRaises(ValueError):
                    independent_fragment()(changed, witness)

    def test_view_specialization_must_satisfy_integer_parameter_assumptions(self):
        self.assertTrue((ROOT / 'flow_rules.py').is_file())
        from kernel import Kernel
        from flow_rules import derive_flow
        spec = read_spec('conservative')
        spec['view']['parameters']['a'] = '1/2'
        witness = derive_flow(spec, Kernel(spec))
        changed = copy.deepcopy(spec)
        changed['symbols']['a'] = {'positive': True, 'integer': True}
        with self.assertRaises(ValueError):
            derive_flow(changed, Kernel(changed))
        with self.assertRaises(ValueError):
            independent_fragment()(changed, witness)

    def test_unknown_flow_domain_field_cannot_be_silently_ignored(self):
        spec, kernel, witness = self.synthesize('radial')
        from kernel import Kernel
        from flow_rules import derive_flow
        spec['additional_domain'] = ['x>10']
        with self.assertRaises(ValueError):
            derive_flow(spec, Kernel(spec))
        with self.assertRaises(ValueError):
            independent_fragment()(spec, witness)


if __name__ == '__main__':
    unittest.main()
