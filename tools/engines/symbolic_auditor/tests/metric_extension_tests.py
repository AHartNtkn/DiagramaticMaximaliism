"""Behavior tests for exact infima, observation adequacy, and quantizers."""
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent
API = {'__name__': 'metric_test_embedded'}
STANDALONE = HERE.parent / 'checker.py'
if STANDALONE.is_file():
    exec(compile(STANDALONE.read_text(), str(STANDALONE), 'exec'), API)
else:
    for filename in ('kernel.py', 'common.py', 'metric_extensions.py'):
        path = HERE / filename
        if path.is_file():
            exec(compile(path.read_text(), str(path), 'exec'), API)


def form(terms, op='>=', n=1):
    return API['formula']({'op': op, 'poly': terms}, n)


def interval():
    return API['AND'](form([['1', 1]], '>'), form([['1', 0], ['-1', 1]], '>'))


def threshold_quantizer():
    return {'id': 'sign', 'pieces': [
        {'when': {'op': '<', 'poly': [['1', 1]]}, 'label': '0'},
        {'when': {'op': '>=', 'poly': [['1', 1]]}, 'label': '1'},
    ]}


class MetricExtensions(unittest.TestCase):
    def call(self, name, *args):
        self.assertTrue(callable(API.get(name)), name + ' is not implemented')
        return API[name](*args)

    def test_open_interval_has_unattained_zero_infimum(self):
        report = self.call('audit_slack_infimum',
                           {'id': 'open', 'poly': [['1', 1]], 'exact_infimum': True},
                           interval(), 1, API['Evidence']())
        self.assertEqual(report['status'], 'ZERO_INFIMUM_UNATTAINED')
        self.assertTrue(report['pointwise_positive']['holds'])
        self.assertFalse(report['zero_attainment']['exists'])
        self.assertTrue(report['zero_infimum_certified'])
        self.assertFalse(report['uniform_positive_bound']['exists'])
        self.assertEqual(report['infimum']['value'], '0')

    def test_positive_unattained_infimum_and_lower_bound_witness(self):
        report = self.call('audit_slack_infimum',
                           {'id': 'offset', 'poly': [['1', 0], ['1', 1]],
                            'exact_infimum': True}, interval(), 1, API['Evidence']())
        self.assertEqual(report['status'], 'POSITIVE_INFIMUM')
        self.assertTrue(report['uniform_positive_bound']['exists'])
        self.assertIsNotNone(report['uniform_positive_bound']['bound_witness'])
        self.assertEqual(report['infimum']['value'], '1')
        self.assertFalse(report['infimum']['attainment']['exists'])

    def test_exact_algebraic_infimum_is_not_assumed_attained(self):
        domain = API['AND'](form([['1', 1]], '>'),
                            form([['-2', 0], ['1', 2]], '>'))
        report = self.call('audit_slack_infimum',
                           {'id': 'algebraic', 'poly': [['1', 1]], 'exact_infimum': True},
                           domain, 1, API['Evidence']())
        self.assertEqual(report['status'], 'POSITIVE_INFIMUM')
        self.assertIsInstance(report['infimum']['value'], dict)
        self.assertFalse(report['infimum']['attainment']['exists'])

    def test_algebraic_infimum_attainment_is_checked_on_its_exact_fiber(self):
        domain = API['AND'](form([['1', 1]], '>'),
                            form([['-2', 0], ['1', 2]], '>='))
        report = self.call('audit_slack_infimum',
                           {'id': 'closed-algebraic', 'poly': [['1', 1]], 'exact_infimum': True},
                           domain, 1, API['Evidence']())
        self.assertIsInstance(report['infimum']['value'], dict)
        self.assertTrue(report['infimum']['attainment']['exists'])
        self.assertIsNotNone(report['infimum']['attainment']['witness'])

    def test_empty_domain_has_no_finite_zero_or_positive_infimum_claim(self):
        report = self.call('audit_slack_infimum',
                           {'id': 'empty', 'poly': [['1', 1]], 'exact_infimum': True},
                           False, 1, API['Evidence']())
        self.assertEqual(report['status'], 'EMPTY_DOMAIN')
        self.assertFalse(report['zero_infimum_certified'])
        self.assertIsNone(report['uniform_positive_bound']['exists'])
        self.assertEqual(report['infimum']['kind'], 'empty_domain')

    def test_negative_slack_is_not_reported_as_zero_infimum(self):
        report = self.call('audit_slack_infimum',
                           {'id': 'negative', 'poly': [['-1', 0]]},
                           True, 1, API['Evidence']())
        self.assertEqual(report['status'], 'NOT_NONNEGATIVE')
        self.assertFalse(report['zero_infimum_certified'])
        self.assertFalse(report['uniform_positive_bound']['exists'])

    def test_unbounded_below_is_distinguished_from_empty_domain(self):
        report = self.call('audit_slack_infimum',
                           {'id': 'unbounded', 'poly': [['1', 1]], 'exact_infimum': True},
                           True, 1, API['Evidence']())
        self.assertTrue(report['domain_nonempty']['exists'])
        self.assertEqual(report['status'], 'NOT_NONNEGATIVE')
        self.assertEqual(report['infimum']['kind'], 'unbounded_below')

    def test_square_observation_loses_sign_task(self):
        report = self.call('audit_observation_adequacy',
                           {'id': 'square', 'observations': [[['1', 2]]]},
                           True, [API['poly']([['1', 1]], 1)], 1, API['Evidence']())
        self.assertFalse(report['task_factors_through_observation']['holds'])
        self.assertTrue(report['observation_factors_through_task']['holds'])
        collision = report['task_factors_through_observation']['counterexample']
        self.assertNotEqual(collision['left'], collision['right'])
        self.assertTrue(collision['observations_equal'])
        self.assertFalse(collision['task_equal'])

    def test_identity_observation_refines_square_task(self):
        report = self.call('audit_observation_adequacy',
                           {'id': 'identity', 'observations': [[['1', 1]]]},
                           True, [API['poly']([['1', 2]], 1)], 1, API['Evidence']())
        self.assertTrue(report['task_factors_through_observation']['holds'])
        self.assertFalse(report['observation_factors_through_task']['holds'])

    def test_cubic_observation_has_factorization_without_polynomial_inverse_claim(self):
        report = self.call('audit_observation_adequacy',
                           {'id': 'cubic', 'observations': [[['1', 3]]]},
                           True, [API['poly']([['1', 1]], 1)], 1, API['Evidence']())
        self.assertTrue(report['task_factors_through_observation']['holds'])
        self.assertTrue(report['observation_factors_through_task']['holds'])
        self.assertEqual(report['factorization_scope'], 'semialgebraic functions on attained images')

    def test_strict_threshold_quantizer_reports_exact_collision(self):
        report = self.call('audit_quantizer', threshold_quantizer(), True,
                           [API['poly']([['1', 1]], 1)], 1, API['Evidence']())
        self.assertTrue(report['coverage']['holds'])
        self.assertTrue(report['determinism']['holds'])
        self.assertFalse(report['task_adequacy']['holds'])
        collision = report['task_adequacy']['counterexample']
        self.assertFalse(collision['task_equal'])
        self.assertEqual(collision['left_label'], collision['right_label'])

    def test_quantizer_is_adequate_on_two_continuous_legal_fibers(self):
        legal = form([['-1', 0, 0], ['1', 2, 0]], '=', n=2)
        item = {'id': 'fiber', 'pieces': [
            {'when': {'op': '<', 'poly': [['1', 1, 0]]}, 'label': '0'},
            {'when': {'op': '>=', 'poly': [['1', 1, 0]]}, 'label': '1'},
        ]}
        report = self.call('audit_quantizer', item, legal,
                           [API['poly']([['1', 1, 0]], 2)], 2, API['Evidence']())
        self.assertEqual(report['status'], 'TASK_ADEQUATE_QUANTIZER')
        self.assertTrue(report['task_adequacy']['holds'])

    def test_quantizer_rejects_ambiguous_tie_and_missing_tie(self):
        ambiguous = threshold_quantizer()
        ambiguous['pieces'][0]['when']['op'] = '<='
        report = self.call('audit_quantizer', ambiguous, True, [], 1, API['Evidence']())
        self.assertEqual(report['status'], 'INVALID_QUANTIZER')
        self.assertFalse(report['determinism']['holds'])
        missing = threshold_quantizer()
        missing['pieces'][1]['when']['op'] = '>'
        report = self.call('audit_quantizer', missing, True, [], 1, API['Evidence']())
        self.assertEqual(report['status'], 'INVALID_QUANTIZER')
        self.assertFalse(report['coverage']['holds'])

    def test_same_label_overlaps_are_deterministic(self):
        item = threshold_quantizer()
        item['pieces'][0]['when']['op'] = '<='
        item['pieces'][1]['label'] = '0'
        report = self.call('audit_quantizer', item, True, [], 1, API['Evidence']())
        self.assertTrue(report['determinism']['holds'])
        self.assertTrue(report['task_adequacy']['holds'])

    def test_task_separation_can_have_unattained_zero_infimum(self):
        item = {'id': 'open-separation',
                'squared_distance': [['1', 0, 2], ['-2', 1, 1], ['1', 2, 0]],
                'lower_bound_squared': '0'}
        report = self.call('audit_task_separation', item, interval(),
                           [API['poly']([['1', 1]], 1)], 1, API['Evidence']())
        self.assertEqual(report['status'], 'ZERO_INFIMUM_UNATTAINED')
        self.assertTrue(report['infimum_analysis']['zero_infimum_certified'])
        self.assertFalse(report['infimum_analysis']['zero_attainment']['exists'])

    def test_generic_pair_quantity_uses_full_epsilon_quantifiers(self):
        item = {'id': 'generic-pair-quantity', 'squared_distance': [['1', 1, 0]],
                'lower_bound_squared': '0'}
        report = self.call('audit_task_separation', item, interval(),
                           [API['poly']([['1', 1]], 1)], 1, API['Evidence']())
        self.assertEqual(report['status'], 'ZERO_INFIMUM_UNATTAINED')
        self.assertEqual(report['distance_kind'], 'declared_polynomial_quantity')
        self.assertEqual(report['infimum_analysis']['zero_approachability']['quantifiers'],
                         ['forall', 'exists', 'exists'])

    def test_positive_task_separation_and_exact_bound_refutation(self):
        domain = form([['-1', 0], ['1', 2]], '=')
        item = {'id': 'separated',
                'squared_distance': [['1', 0, 2], ['-2', 1, 1], ['1', 2, 0]],
                'lower_bound_squared': '4', 'exact_infimum': True}
        evidence = API['Evidence']()
        semantics = [API['poly']([['1', 1]], 1)]
        report = self.call('audit_task_separation', item, domain, semantics, 1, evidence)
        self.assertEqual(report['status'], 'POSITIVE_INFIMUM')
        self.assertTrue(report['lower_bound_proof']['holds'])
        self.assertEqual(report['infimum_analysis']['infimum']['value'], '4')
        self.assertTrue(report['infimum_analysis']['infimum']['attainment']['exists'])
        item['lower_bound_squared'] = '5'
        report = self.call('audit_task_separation', item, domain, semantics, 1, evidence)
        self.assertFalse(report['lower_bound_proof']['holds'])

    def test_constant_task_has_no_task_distinct_pairs(self):
        item = {'id': 'no-distinct-task',
                'squared_distance': [['1', 0, 2], ['-2', 1, 1], ['1', 2, 0]],
                'lower_bound_squared': '1'}
        report = self.call('audit_task_separation', item, True, [], 1, API['Evidence']())
        self.assertEqual(report['status'], 'NO_TASK_DISTINCT_PAIRS')
        self.assertFalse(report['infimum_analysis']['domain_nonempty']['exists'])
        self.assertFalse(report['infimum_analysis']['zero_infimum_certified'])
        self.assertIsNone(report['infimum_analysis']['uniform_positive_bound']['exists'])

    def test_negative_pair_quantity_is_not_accepted_as_squared_distance(self):
        item = {'id': 'signed-difference', 'squared_distance': [['-1', 0, 1], ['1', 1, 0]],
                'lower_bound_squared': '0'}
        report = self.call('audit_task_separation', item, interval(),
                           [API['poly']([['1', 1]], 1)], 1, API['Evidence']())
        self.assertEqual(report['status'], 'INVALID_SQUARED_DISTANCE')
        self.assertFalse(report['nonnegative_on_legal_pairs']['holds'])


if __name__ == '__main__':
    unittest.main()
