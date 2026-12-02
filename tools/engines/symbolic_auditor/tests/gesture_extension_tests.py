"""Exact tests for declared continuous piecewise-rational gesture families."""

from fractions import Fraction
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent


class GestureExtensionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = {'__name__': 'gesture_test_implementation'}
        checker = HERE.parent / 'checker.py'
        if checker.is_file():
            cls.ns['__file__'] = str(checker)
            exec(compile(checker.read_text(), str(checker), 'exec'), cls.ns)
        else:
            for filename in ('kernel.py', 'common.py', 'candidate.py', 'gesture_extensions.py'):
                path = HERE / filename
                if path.is_file():
                    exec(compile(path.read_text(), str(path), 'exec'), cls.ns)

    def audit(self, family, n, legal=True, semantics=None, cues=None):
        self.assertTrue(callable(self.ns.get('audit_gesture_families')),
                        'declared gesture-family auditor is absent')
        evidence = self.ns['Evidence']()
        legal = self.ns['formula'](legal, n)
        meanings = [self.ns['poly'](p, n) for p in (semantics or [])]
        report = self.ns['audit_gesture_families'](
            [family], True, legal, meanings, cues or [], n, 2, evidence)[0]
        return report, evidence

    def cue(self, terms, op='>'):
        return {'id': 'cue', 'predicate': {'op': op, 'poly': terms}, 'meaning': True}

    def fixed(self, values, **extra):
        return dict({'id': 'fixed', 'parameters': [], 'domain': True,
                     'path': [{'when': True, 'value': values}]}, **extra)

    def equal_exact_sample(self, sample, expected):
        values = self.ns['gesture_read_sample'](sample)
        self.assertEqual(len(values), len(expected))
        self.assertTrue(all(self.ns['ra_zero'](value - Fraction(want))
                            for value, want in zip(values, expected)))

    def test_fixed_curved_command_refutes_cue_and_preserves_legal_task(self):
        family = self.fixed([[['1', 1]], [['1', 2]]])
        parabola = {'op': '=', 'poly': [['1', 0, 1], ['-1', 2, 0]]}
        report, unused = self.audit(family, 2, legal=parabola,
                                   semantics=[[['1', 0, 1], ['-1', 2, 0]]],
                                   cues=[self.cue([['1/2', 0, 0], ['-1', 1, 0]])])
        self.assertEqual(report['status'], 'VALID_GESTURE_FAMILY')
        self.assertTrue(report['validation']['task_preservation']['holds'])
        refutation = report['refutations'][0]
        self.assertTrue(refutation['exists'])
        self.assertEqual(refutation['rational_instance']['start'], ['0', '0'])
        self.assertEqual(refutation['rational_instance']['end'], ['1', '1'])
        sigma = report['commanded_events'][0]['state_locus']
        self.assertTrue(sigma['complete'])
        self.assertEqual(sigma['dimension'], 0)
        self.assertEqual(sigma['legal_dimension'], 1)
        self.assertEqual(len(sigma['strata']), 1)
        self.equal_exact_sample(sigma['strata'][0]['sample'], ['1/2', '1/4'])
        self.assertEqual(sigma['strata'][0]['relative_codimension'], 1)

    def test_isolated_touch_is_a_commanded_event_without_endpoint_refutation(self):
        family = self.fixed([[['1/4', 0], ['-1', 1], ['1', 2]]])
        report, unused = self.audit(family, 1, cues=[self.cue([['1', 1]])])
        self.assertFalse(report['refutations'][0]['exists'])
        events = report['commanded_events'][0]
        self.assertEqual(events['state_locus']['dimension'], 0)
        self.equal_exact_sample(events['state_locus']['strata'][0]['sample'], ['0'])
        self.assertEqual(len(events['parameter_time_locus']['strata']), 1)

    def test_original_cancelled_pole_invalidates_the_family(self):
        denominator = [['-1/2', 0], ['1', 1]]
        family = self.fixed([{'numerator': denominator, 'denominator': denominator}])
        report, unused = self.audit(family, 1, cues=[self.cue([['1', 1]])])
        self.assertEqual(report['status'], 'INVALID_GESTURE_FAMILY')
        self.assertFalse(report['validation']['continuous_map']['holds'])
        self.assertEqual(report['commanded_events'], [])

    def test_closed_piece_overlap_disagreement_invalidates_the_family(self):
        family = {'id': 'jump', 'parameters': [], 'domain': True, 'path': [
            {'when': {'op': '<=', 'poly': [['-1/2', 0], ['1', 1]]}, 'value': [[]]},
            {'when': {'op': '>=', 'poly': [['-1/2', 0], ['1', 1]]}, 'value': [[['1', 0]]]},
        ]}
        report, unused = self.audit(family, 1)
        self.assertEqual(report['status'], 'INVALID_GESTURE_FAMILY')
        self.assertFalse(report['validation']['continuous_map']['holds'])

    def test_legal_endpoints_do_not_excuse_an_illegal_interior(self):
        family = self.fixed([[['4', 1], ['-4', 2]]])
        legal = {'op': '=', 'poly': [['1', 1]]}
        report, unused = self.audit(family, 1, legal=legal)
        self.assertEqual(report['status'], 'INVALID_GESTURE_FAMILY')
        self.assertFalse(report['validation']['legality']['holds'])

    def test_inactive_endpoint_branch_with_zero_denominator_is_handled_exactly(self):
        family = {'id': 'piecewise', 'parameters': [], 'domain': True, 'path': [
            {'when': {'op': '<=', 'poly': [['-1/2', 0], ['1', 1]]}, 'value': [[]]},
            {'when': {'op': '>=', 'poly': [['-1/2', 0], ['1', 1]]},
             'value': [{'numerator': [['-1', 0], ['2', 1]], 'denominator': [['1', 1]]}]},
        ]}
        report, unused = self.audit(family, 1, cues=[self.cue([['1', 1]], '<=')])
        self.assertEqual(report['status'], 'VALID_GESTURE_FAMILY')
        self.assertTrue(report['refutations'][0]['exists'])
        self.assertEqual(report['refutations'][0]['rational_instance']['end'], ['1'])

    def test_algebraic_controls_are_witnessed_when_no_rational_control_exists(self):
        family = {'id': 'irrational-control', 'parameters': ['u'],
                  'domain': {'op': 'and', 'args': [
                      {'op': '=', 'poly': [['-2', 0], ['1', 2]]},
                      {'op': '>', 'poly': [['1', 1]]}]},
                  'path': [{'when': True, 'value': [[['1', 0, 0], ['-2', 0, 1]]]}]}
        report, unused = self.audit(family, 1, cues=[self.cue([['1', 1]])])
        refutation = report['refutations'][0]
        self.assertTrue(refutation['exists'])
        self.assertIsInstance(refutation['control_witness']['sample'][0], dict)
        self.assertIsNone(refutation['rational_instance'])
        self.assertEqual(report['commanded_events'][0]['state_locus']['dimension'], 0)

    def test_stationary_family_has_no_commanded_events_on_a_state_cue_boundary(self):
        family = {'id': 'stationary', 'parameters': ['u'], 'domain': True,
                  'path': [{'when': True, 'value': [[['1', 1, 0]]]}]}
        report, unused = self.audit(family, 1, cues=[self.cue([['1', 1]])])
        self.assertEqual(report['status'], 'VALID_GESTURE_FAMILY')
        self.assertFalse(report['refutations'][0]['exists'])
        self.assertEqual(report['commanded_events'][0]['state_locus']['dimension'], -1)
        self.assertEqual(report['commanded_events'][0]['state_locus']['strata'], [])

    def test_actual_parameterized_event_locus_has_all_relative_codimensions(self):
        family = {'id': 'vertical', 'parameters': ['u'],
                  'domain': {'op': 'and', 'args': [
                      {'op': '>=', 'poly': [['1', 1]]},
                      {'op': '>=', 'poly': [['1', 0], ['-1', 1]]}]},
                  'path': [{'when': True, 'value': [[['1', 1, 0]], [['1', 0, 1]]]}]}
        report, unused = self.audit(family, 2,
                                   cues=[self.cue([['1/2', 0, 0], ['-1', 0, 1]])])
        sigma = report['commanded_events'][0]['state_locus']
        self.assertEqual(sigma['dimension'], 1)
        self.assertEqual(sigma['legal_dimension'], 2)
        self.assertEqual({s['dimension'] for s in sigma['strata']}, {0, 1})
        self.assertEqual({s['relative_codimension'] for s in sigma['strata']}, {1, 2})
        self.assertEqual(sigma['method'], 'injective_affine_image')
        self.assertTrue(sigma['left_inverse']['identity_verified'])

    def test_task_changing_families_keep_events_and_refute_only_at_preserving_controls(self):
        family = {'id': 'selective', 'parameters': ['u'], 'domain': True,
                  'path': [{'when': True, 'value': [[['1', 1, 0]], [['1', 0, 1]]]}],
                  'base': [[['1', 1, 0]]], 'observation': [[['1', 0, 1]]]}
        report, unused = self.audit(family, 2, semantics=[[['1', 1, 1]]],
                                   cues=[self.cue([['1/2', 0, 0], ['-1', 0, 1]])])
        self.assertEqual(report['status'], 'VALID_GESTURE_FAMILY')
        self.assertFalse(report['validation']['task_preservation']['holds'])
        self.assertTrue(report['refutations'][0]['exists'])
        self.assertEqual(report['refutations'][0]['rational_instance']['controls'], ['0'])
        self.assertEqual(report['commanded_events'][0]['state_locus']['dimension'], 1)
        self.assertTrue(report['memory']['exists'])
        self.assertTrue(report['memory']['task_preserving_return']['exists'])

    def test_automatic_base_return_finds_a_nonconstant_base_loop(self):
        family = self.fixed([[['4', 1], ['-4', 2]], [['1', 1]]],
                            base=[[['1', 1, 0]]], observation=[[['1', 0, 1]]])
        report, unused = self.audit(family, 2)
        memory = report['memory']
        self.assertEqual(memory['status'], 'OBSERVABLE_BASE_RETURN')
        self.assertTrue(memory['exists'])
        instance = memory['rational_instance']
        self.assertEqual(instance['base_start'], ['0'])
        self.assertEqual(instance['base_end'], ['0'])
        self.assertEqual(instance['observation_start'], ['0'])
        self.assertEqual(instance['observation_end'], ['1'])

    def test_empty_control_domain_is_not_a_nonempty_family(self):
        family = self.fixed([[['1', 1]]])
        family['domain'] = False
        report, unused = self.audit(family, 1)
        self.assertEqual(report['status'], 'EMPTY_CONTROL_DOMAIN')
        self.assertEqual(report['commanded_events'], [])

    def test_control_dependent_event_times_use_the_fixed_control_quantifier_order(self):
        family = {'id': 'diagonal-event', 'parameters': ['u'],
                  'domain': {'op': 'and', 'args': [
                      {'op': '>=', 'poly': [['1', 0], ['1', 1]]},
                      {'op': '<=', 'poly': [['1', 1]]}]},
                  'path': [{'when': True, 'value': [[['1', 1, 0]], [['1', 0, 1]]]}]}
        report, unused = self.audit(family, 2,
                                   cues=[self.cue([['1', 0, 1], ['1', 1, 0]])])
        event = report['commanded_events'][0]
        self.assertEqual(event['parameter_time_locus']['method'], 'exact_one_sided_polynomial_signs')
        self.assertEqual(event['state_locus']['dimension'], 1)
        for stratum in event['state_locus']['strata']:
            values = self.ns['gesture_read_sample'](stratum['sample'])
            self.assertTrue(self.ns['ra_zero'](values[0] + values[1]))

    def test_nullified_time_polynomial_does_not_create_events_for_zero_control(self):
        family = {'id': 'nullified-cue', 'parameters': ['u'], 'domain': True,
                  'path': [{'when': True, 'value': [[['1', 1, 0]], [['1', 0, 1]]]}]}
        report, unused = self.audit(family, 2, cues=[self.cue([['1', 1, 1]])])
        event = report['commanded_events'][0]
        self.assertEqual(event['parameter_time_locus']['method'], 'exact_one_sided_polynomial_signs')
        self.assertEqual(event['state_locus']['dimension'], 1)
        for s in event['state_locus']['strata']:
            x, t = self.ns['gesture_read_sample'](s['sample'])
            self.assertEqual(self.ns['ra_sgn'](x), 1)
            self.assertTrue(self.ns['ra_zero'](t))

    def test_parameterized_even_order_touch_is_retained(self):
        family = {'id': 'moving-touch', 'parameters': ['u'],
                  'domain': {'op': 'and', 'args': [
                      {'op': '>=', 'poly': [['1', 1]]},
                      {'op': '>=', 'poly': [['1', 0], ['-1', 1]]}]},
                  'path': [{'when': True, 'value': [[['1', 1, 0]], [['1', 0, 1]]]}]}
        report, unused = self.audit(family, 2,
                                   cues=[self.cue([['1', 0, 2], ['-2', 1, 1], ['1', 2, 0]])])
        sigma = report['commanded_events'][0]['state_locus']
        self.assertEqual(sigma['dimension'], 1)
        for s in sigma['strata']:
            x, t = self.ns['gesture_read_sample'](s['sample'])
            self.assertTrue(self.ns['ra_zero'](x - t))

    def test_noninjective_path_uses_exact_existential_state_image(self):
        family = {'id': 'translation-family', 'parameters': ['u'],
                  'domain': {'op': 'and', 'args': [
                      {'op': '>=', 'poly': [['1', 0], ['1', 1]]},
                      {'op': '<=', 'poly': [['1', 1]]}]},
                  'path': [{'when': True, 'value': [[['1', 0, 1], ['1', 1, 0]]]}]}
        report, unused = self.audit(family, 1, cues=[self.cue([['1', 1]])])
        sigma = report['commanded_events'][0]['state_locus']
        self.assertEqual(sigma['method'], 'commanded_state_locus_QE')
        self.assertEqual(sigma['dimension'], 0)
        self.assertEqual(len(sigma['strata']), 1)
        self.equal_exact_sample(sigma['strata'][0]['sample'], ['0'])

    def test_finite_jet_formula_agrees_with_direct_neighborhood_quantifiers(self):
        self.assertTrue(callable(self.ns.get('gesture_event_time_locus_rcf')))
        path = self.ns['map_read']([{'when': True, 'value': [[['1', 1]]]}], 1, 1)
        cue = self.ns['formula']({'op': '>', 'poly': [['1', 1]]}, 1)
        evidence = self.ns['Evidence']()
        direct = self.ns['gesture_event_time_locus_rcf'](path, True, cue, 0, 1, evidence)
        finite = self.ns['gesture_event_formula'](path, True, cue, 0, 1)
        unused, cells, unused = evidence.cad([finite['formula']], 1)
        samples = [c['sample'] for c in cells if c['values'][0]]
        self.assertEqual(samples, [['0']])
        self.assertEqual([s['sample'] for s in direct['strata']], [['0']])


if __name__ == '__main__':
    unittest.main()
