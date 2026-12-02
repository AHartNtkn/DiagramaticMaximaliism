"""Exact finite-grammar proof-synthesis behavior tests.

Run: python3 -I synthesis_tests.py
"""

import copy
from pathlib import Path
import unittest


DIRECTORY = Path(__file__).resolve().parent.parent


def policy(parameters, observations, constants=None, depth=1):
    n = len(parameters)
    one = [['1'] + [0] * n]
    return {
        'coordinate_grammar': {'constants': constants or ['0', '1'],
                               'coefficients': ['0', '1'], 'max_terms': len(parameters)},
        'observations': observations,
        'wrappers': {'operations': ['square', 'neg'], 'max_depth': depth},
        'gram': [[one, []], [[], one]],
        'axioms': [], 'active_axioms': [],
    }


def claim(identifier, parameters, target, substrate, domain=True, layout=None):
    return {'schema': 'free_proof_synthesis/1', 'id': identifier,
            'parameters': parameters, 'layout': layout or [],
            'claim': {'domain': domain, 'target': target}, 'policy': substrate}


def weighted_claim(active):
    lam = [['1', 0, 1]]
    substrate = {
        'coordinate_grammar': {'constants': ['0', '1'], 'coefficients': ['0', '1'], 'max_terms': 1},
        'observations': ['quadrance'],
        'wrappers': {'operations': [], 'max_depth': 0},
        'gram': [[lam, []], [[], lam]],
        'axioms': [{'id': 'metric_nonnegative', 'formula': {'op': '>=', 'poly': lam}}],
        'active_axioms': active,
    }
    return claim('weighted-square', ['x'], {'op': '>=', 'poly': [['1', 2, 1]]},
                 substrate, layout=['lambda'])


class SynthesisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.environment = {'__name__':'test_embedded'}
        for filename in ('checker.py',):
            path = DIRECTORY / filename
            if path.is_file():
                exec(compile(path.read_text(), str(path), 'exec'), cls.environment)

    def run_claim(self, spec):
        self.assertTrue(callable(self.environment.get('synthesize_claim')),
                        'complete automatic synthesis implementation is absent')
        evidence = self.environment['Evidence']()
        return self.environment['synthesize_claim'](spec, evidence), evidence

    def test_weak_irrational_square_is_constructed_without_input_certificate(self):
        substrate = policy(['t'], ['orient'], constants=['0', '1', '2'])
        spec = claim('weak-root-square', ['t'],
                     {'op': '>=', 'poly': [['4', 0], ['-4', 2], ['1', 4]]}, substrate)
        report, evidence = self.run_claim(spec)
        self.assertEqual(report['status'], 'CERTIFIED_FREE_THEOREM')
        self.assertEqual(report['minimal_supports'], [[]])
        self.assertEqual(report['construction']['expanded'], spec['claim']['target']['poly'])
        self.assertEqual(report['construction']['identity']['difference'], [])
        self.assertEqual(report['construction']['square_identity']['kind'], 'sos_identity')
        self.assertEqual(report['construction']['square_identity'].get('cone_verification', {}).get('status'),
                         'VERIFIED_RATIONAL_CONE')
        coverage = report['coverage']
        cells = evidence.queries[coverage['query']]['cad']['cells']
        relevant = [cells[i] for i in coverage['active_cell_ids']]
        self.assertTrue(any(c['dimension'] == 0 for c in relevant))
        self.assertTrue(all(c['values'][1] for c in relevant))

    def test_strict_irrational_square_returns_boundary_counterexamples(self):
        substrate = policy(['t'], ['orient'], constants=['0', '1', '2'])
        report, evidence = self.run_claim(claim(
            'strict-root-square', ['t'], {'op': '>', 'poly': [['4', 0], ['-4', 2], ['1', 4]]}, substrate))
        self.assertEqual(report['status'], 'COUNTEREXAMPLE')
        self.assertTrue(report['boundary_only'])
        self.assertEqual(len(report['coverage']['counterexample_cell_ids']), 2)
        cells = evidence.queries[report['coverage']['query']]['cad']['cells']
        self.assertEqual([cells[i]['dimension'] for i in report['coverage']['counterexample_cell_ids']], [0, 0])
        self.assertIsInstance(report['counterexample']['sample'][0], dict)

    def test_curved_orientation_square_retains_all_codimensions(self):
        substrate = policy(['x', 'y'], ['orient'])
        spec = claim('curved-orientation', ['x', 'y'],
                     {'op': '>=', 'poly': [['1', 0, 2], ['-2', 2, 1], ['1', 4, 0]]}, substrate)
        report, evidence = self.run_claim(spec)
        self.assertEqual(report['status'], 'CERTIFIED_FREE_THEOREM')
        self.assertEqual(report['construction']['expanded'], spec['claim']['target']['poly'])
        self.assertEqual(report['construction']['constructor_layout_dependencies'], [])
        cells = evidence.queries[report['coverage']['query']]['cad']['cells']
        dimensions = {cells[i]['dimension'] for i in report['coverage']['active_cell_ids']}
        self.assertEqual(dimensions, {0, 1, 2})

    def test_layout_metric_axiom_is_the_exact_minimal_support(self):
        report, evidence = self.run_claim(weighted_claim(['metric_nonnegative']))
        self.assertEqual(report['status'], 'CERTIFIED_FREE_THEOREM')
        self.assertEqual(report['minimal_supports'], [['metric_nonnegative']])
        self.assertEqual(len(report['support_table']), 2)
        table = {tuple(row['axioms']): row for row in report['support_table']}
        self.assertEqual(table[()]['status'], 'COUNTERMODEL')
        self.assertEqual(table[('metric_nonnegative',)]['status'], 'PROVES')
        self.assertFalse(table[()]['countermodel']['target_holds'])

    def test_dropped_axiom_produces_substrate_preserving_countermodel(self):
        report, evidence = self.run_claim(weighted_claim([]))
        self.assertEqual(report['status'], 'REJECTED_INSUFFICIENT_SUBSTRATE')
        self.assertEqual(report['counterexample']['retained_axioms'], [])
        self.assertTrue(report['counterexample']['domain_holds'])
        self.assertFalse(report['counterexample']['target_holds'])
        self.assertEqual(report['minimal_supports'], [['metric_nonnegative']])

    def test_no_matching_native_observation_reports_complete_grammar_exhaustion(self):
        substrate = policy(['x'], ['orient'], depth=0)
        spec = claim('positive-cubic', ['x'], {'op': '>=', 'poly': [['1', 3]]},
                     substrate, domain={'op': '>=', 'poly': [['1', 1]]})
        report, evidence = self.run_claim(spec)
        self.assertEqual(report['status'], 'REJECTED_NO_CONSTRUCTION')
        self.assertTrue(report['search']['exhaustive'])
        self.assertIsNone(report['construction'])

    def test_oracle_observation_is_rejected_before_semantic_certification(self):
        substrate = policy(['x'], ['oracle'])
        report, evidence = self.run_claim(claim(
            'answer-plot', ['x'], {'op': '>=', 'poly': [['1', 2]]}, substrate))
        self.assertEqual(report['status'], 'REJECTED_POST_HOC_PLOT')
        self.assertNotIn('minimal_supports', report)

    def test_inconsistent_full_catalogue_is_not_a_proof_support(self):
        spec = weighted_claim(['metric_nonnegative', 'metric_negative'])
        spec['policy']['axioms'].append({'id': 'metric_negative', 'formula': {'op': '<', 'poly': [['1', 0, 1]]}})
        report, evidence = self.run_claim(spec)
        self.assertEqual(report['status'], 'REJECTED_INCONSISTENT_SUBSTRATE')
        full = next(r for r in report['support_table'] if len(r['axioms']) == 2)
        self.assertEqual(full['status'], 'VACUOUS')
        self.assertFalse(full['consistent'])
        self.assertNotIn(['metric_negative', 'metric_nonnegative'], report['minimal_supports'])

    def test_empty_domain_is_reported_as_vacuous(self):
        substrate = policy(['x'], ['quadrance'])
        report, evidence = self.run_claim(claim(
            'empty-domain', ['x'], {'op': '>=', 'poly': [['1', 2]]}, substrate, domain=False))
        self.assertEqual(report['status'], 'VACUOUS')
        self.assertEqual(report['minimal_supports'], [])
        self.assertTrue(all(row['status'] == 'VACUOUS' for row in report['support_table']))

    def test_every_inclusion_minimal_support_is_returned(self):
        spec = weighted_claim(['a'])
        nonnegative = {'op': '>=', 'poly': [['1', 0, 1]]}
        spec['policy']['axioms'] = [
            {'id': 'a', 'formula': nonnegative},
            {'id': 'b', 'formula': {'op': 'or', 'args': [nonnegative,
                {'op': '=', 'poly': [['2', 0, 0], ['1', 0, 1]]}]}},
            {'id': 'c', 'formula': {'op': 'or', 'args': [nonnegative,
                {'op': '=', 'poly': [['1', 0, 0], ['1', 0, 1]]}]}},
        ]
        report, evidence = self.run_claim(spec)
        self.assertEqual(report['status'], 'CERTIFIED_FREE_THEOREM')
        self.assertEqual(report['minimal_supports'], [['a'], ['b', 'c']])
        self.assertEqual(len(report['support_table']), 8)
        self.assertTrue(all(row['countermodel'] is not None for row in report['support_table']
                            if row['status'] == 'COUNTERMODEL'))

    def test_observation_catalogue_does_not_depend_on_target_polynomial(self):
        substrate = policy(['t'], ['orient'], constants=['0', '1', '2'])
        first = claim('first', ['t'], {'op': '>=', 'poly': [['4', 0], ['-4', 2], ['1', 4]]}, substrate)
        second = claim('second', ['t'], {'op': '>=', 'poly': [['1', 2]]}, copy.deepcopy(substrate))
        a, unused = self.run_claim(first)
        b, unused = self.run_claim(second)
        self.assertEqual(a['search']['catalogue_sha256'], b['search']['catalogue_sha256'])

    def test_parameter_dependent_ambient_axiom_is_rejected(self):
        spec = weighted_claim(['metric_nonnegative'])
        spec['policy']['axioms'][0]['formula'] = {'op': '>=', 'poly': [['1', 1, 0]]}
        with self.assertRaises(ValueError):
            self.run_claim(spec)

    def test_parameter_dependent_gram_entry_is_rejected(self):
        spec = weighted_claim(['metric_nonnegative'])
        spec['policy']['gram'][0][0] = [['1', 1, 0]]
        with self.assertRaises(ValueError):
            self.run_claim(spec)

    def test_parameter_domain_cannot_hide_a_layout_axiom(self):
        spec = weighted_claim([])
        spec['claim']['domain'] = {'op': '>=', 'poly': [['1', 0, 1]]}
        with self.assertRaises(ValueError):
            self.run_claim(spec)

    def test_empty_active_axiom_conjunction_is_true_outside_parameter_domain(self):
        substrate = policy(['x'], ['quadrance'])
        spec = claim('restricted-domain', ['x'], {'op': '>=', 'poly': [['1', 2]]}, substrate,
                     domain={'op': '>=', 'poly': [['1', 1]]})
        report, unused = self.run_claim(spec)
        outside = [row for row in report['coverage']['strata'] if not row['domain_holds']]
        self.assertTrue(outside)
        self.assertTrue(all(row['active_assumptions_hold'] for row in outside))


if __name__ == '__main__':
    unittest.main()
