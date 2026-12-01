import copy
import json
from fractions import Fraction
from pathlib import Path
import unittest

import sympy as sp

from kernel import Kernel, Unsupported
from distribution_rules import derive_distribution


ROOT = Path(__file__).resolve().parents[1]


def specification(name):
    return json.loads((ROOT / 'specs' / ('distribution_' + name + '.json')).read_text())


def checked_functions():
    namespace = {'__name__': 'isolated_distribution_fragment'}
    text = (ROOT / 'checker_base.fragment').read_text() + '\n' + (ROOT / 'check_distribution.fragment').read_text()
    exec(compile(text, '<independent distribution checker>', 'exec'), namespace)
    return namespace


class DistributionCertificates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {}
        for name in ('uniform', 'biased', 'asymmetric'):
            spec = specification(name)
            kernel = Kernel(spec)
            cls.cases[name] = (spec, derive_distribution(spec, kernel), kernel.trace)
        cls.check = checked_functions()

    def test_uniform_full_fiber_includes_both_zero_mass_boundaries(self):
        _, witness, _ = self.cases['uniform']
        self.assertEqual(witness['fiber']['feasible_lower'], '-1')
        self.assertEqual(witness['fiber']['feasible_upper'], '1')
        self.assertEqual(witness['entropy']['global']['H_range'], ['2', '3'])
        self.assertEqual(witness['entropy']['global']['I_range'], ['-1', '0'])
        points = witness['entropy']['points']
        for endpoint in (points[0], points[-1]):
            self.assertEqual(endpoint['probabilities'].count('0'), 4)
            self.assertEqual(endpoint['H_interval'], ['2', '2'])
            self.assertEqual(endpoint['I_interval'], ['-1', '-1'])
        self.assertEqual(points[2]['H_interval'], ['3', '3'])
        self.assertEqual(points[2]['I_interval'], ['0', '0'])

    def test_all_pairwise_projections_are_fixed_and_fiber_complete(self):
        _, witness, _ = self.cases['uniform']
        matrix = sp.Matrix(witness['projection_matrix'])
        vector = sp.Matrix([sp.Rational(x) for x in witness['marginal_kernel']])
        self.assertEqual(matrix.rank(), 7)
        self.assertEqual(matrix * vector, sp.zeros(12, 1))
        for key in ('01', '02', '12'):
            self.assertEqual(witness['marginals'][key], ['1/4'] * 4)

    def test_every_conditional_independence_intersection_is_complete(self):
        for _, witness, _ in self.cases.values():
            self.assertEqual(len(witness['markov']), 3)
            for locus in witness['markov']:
                self.assertEqual(locus['basis'], ['t'])
                self.assertEqual(locus['root'], '0')

    def test_biased_domain_is_four_dimensional_and_positive(self):
        _, witness, _ = self.cases['biased']
        self.assertEqual(set(witness['parameter_bounds']), {'a', 'b', 'c', 't'})
        self.assertEqual(len(witness['entropy']['global']['vertices']), 16)
        self.assertEqual(min(Fraction(x[0]) for x in witness['atom_box_ranges']), Fraction(1, 120))
        self.assertEqual(witness['entropy']['global']['I_range'][1], '0')
        self.assertTrue(witness['entropy']['global']['H_upper']['attainment'])

    def test_asymmetric_endpoint_entropies_are_distinct_and_certified(self):
        spec, witness, trace = self.cases['asymmetric']
        left, right = witness['entropy']['points'][0], witness['entropy']['points'][-1]
        self.assertLess(Fraction(right['H_interval'][1]), Fraction(left['H_interval'][0]))
        self.assertIn('0', left['probabilities'])
        self.assertIn('0', right['probabilities'])
        self.check['check_trace'](spec, trace)
        summary = self.check['check_distribution'](spec, witness)
        self.assertTrue(summary['claims'])

    def test_subinterval_bounds_use_continuum_monotonicity(self):
        _, witness, _ = self.cases['uniform']
        left = witness['entropy']['boxes'][0]
        self.assertEqual(left['method'], 'fiber-monotonicity')
        self.assertLess(Fraction(left['H_range'][1]), Fraction(3))
        self.assertLess(Fraction(left['I_range'][1]), Fraction(0))

    def test_checker_rejects_changed_entropy_projection_and_markov_witnesses(self):
        spec, witness, _ = self.cases['uniform']
        alterations = []
        bad = copy.deepcopy(witness)
        bad['entropy']['global']['H_range'][0] = '5/2'
        alterations.append(bad)
        bad = copy.deepcopy(witness)
        bad['marginals']['01'][0] = '1/3'
        alterations.append(bad)
        bad = copy.deepcopy(witness)
        bad['markov'][0]['basis'] = ['t+1']
        alterations.append(bad)
        bad = copy.deepcopy(witness)
        del bad['entropy']['interaction_curvature_squares']['t']
        alterations.append(bad)
        for bad in alterations:
            with self.subTest(mutation=bad):
                with self.assertRaises(ValueError):
                    self.check['check_distribution'](spec, bad)

    def test_checker_binds_witness_to_raw_atom_equations(self):
        spec, witness, _ = self.cases['uniform']
        bad = copy.deepcopy(spec)
        bad['p'][0] = '(1+t)/8+1/100'
        bad['p'][1] = '(1-t)/8-1/100'
        with self.assertRaises(ValueError):
            self.check['check_distribution'](bad, witness)

    def test_false_assumption_cannot_simplify_away_negative_masses(self):
        spec,witness,_=self.cases['uniform']
        bad=copy.deepcopy(spec)
        bad['symbols']['t']['positive']=False
        bad['p'][0]+='+Abs(t)+t'
        bad['p'][1]+='-Abs(t)-t'
        with self.assertRaises(Unsupported):derive_distribution(bad,Kernel(bad))
        with self.assertRaises(ValueError):self.check['check_distribution'](bad,witness)

    def test_every_false_flag_is_validated_over_whole_parameter_box(self):
        spec,witness,_=self.cases['uniform']
        for flag in ['positive','nonnegative','negative','nonzero','integer']:
            bad=copy.deepcopy(spec);bad['symbols']['t'][flag]=False
            with self.subTest(flag=flag),self.assertRaises(ValueError):
                self.check['check_distribution'](bad,witness)

    def test_all_four_shared_operations_are_causal(self):
        spec = specification('uniform')
        for operation in ('nullspace', 'differentiate', 'eliminate', 'interval'):
            with self.subTest(operation=operation):
                with self.assertRaises(Unsupported):
                    derive_distribution(spec, Kernel(spec, disabled=[operation]))

    def test_query_points_outside_domain_are_rejected(self):
        spec = specification('uniform')
        spec['queries']['entropy_points'] = [{'t': '2'}]
        with self.assertRaises((Unsupported, ValueError)):
            derive_distribution(spec, Kernel(spec))

    def test_shifted_reversed_and_renamed_fiber_is_derived_from_equations(self):
        spec = specification('uniform')
        spec['symbols'] = {'u': {'real': True}}
        spec['p'] = [expression.replace('t', '(1-2*u)') for expression in spec['p']]
        spec['parameter_bounds'] = {'u': ['0', '1']}
        spec['queries'] = {'entropy_points': [{'u': '0'}, {'u': '1/2'}, {'u': '1'}],
                           'entropy_boxes': [{'u': ['0', '1/4']}]}
        kernel = Kernel(spec)
        witness = derive_distribution(spec, kernel)
        self.assertEqual(witness['fiber']['parameter'], 'u')
        self.assertEqual(witness['fiber']['scale'], '-1/4')
        self.assertEqual(witness['fiber']['independent_value'], '1/2')
        self.assertEqual(witness['entropy']['global']['H_range'], ['2', '3'])
        self.check['check_distribution'](spec, witness)

    def test_algebraic_markov_root_outside_parameter_interval_is_excluded(self):
        spec = specification('uniform')
        spec['parameter_bounds'] = {'t': ['1/4', '3/4']}
        spec['queries'] = {'entropy_points': [{'t': '1/4'}, {'t': '3/4'}],
                           'entropy_boxes': [{'t': ['1/4', '3/4']}]}
        witness = derive_distribution(spec, Kernel(spec))
        self.assertTrue(all(not record['in_parameter_domain'] for record in witness['markov']))
        self.assertLess(Fraction(witness['entropy']['global']['I_range'][1]), 0)
        self.assertEqual(witness['entropy']['global']['I_upper']['attainment'], {'t': '1/4'})
        self.check['check_distribution'](spec, witness)
        bad = copy.deepcopy(witness)
        bad['markov'][0]['in_parameter_domain'] = True
        with self.assertRaises(ValueError):
            self.check['check_distribution'](spec, bad)


if __name__ == '__main__':
    unittest.main()
