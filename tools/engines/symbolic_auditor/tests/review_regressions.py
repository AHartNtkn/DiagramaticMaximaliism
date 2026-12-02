"""Independent exact-arithmetic regressions; never imports a holdout input."""
from fractions import Fraction
from pathlib import Path
import copy
import random
import unittest


HERE = Path(__file__).resolve().parent.parent
API = {'__name__':'test_embedded'}
exec((HERE/'checker.py').read_text(),API)

def line_candidate():
    return {
        'schema': 'symbolic_candidate/1', 'id': 'line', 'contract': 'line-task',
        'variables': ['x'], 'ambient': True, 'legal': True, 'semantics': [],
        'repair': None, 'gestures': ['segment'], 'search_height': 1,
        'cues': [], 'views': [], 'margins': [],
    }


class ReviewRegressions(unittest.TestCase):
    def test_exact_rational_substitution_and_relations(self):
        rng = random.Random(102)
        evaluated = 0
        for unused in range(60):
            p = {e: Fraction(rng.randint(-3, 3)) for e in
                 ((0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (0, 2))}
            p = {e: q for e, q in p.items() if q}
            values = [
                ({(1,): Fraction(rng.randint(-3, 3)),
                  (0,): Fraction(rng.randint(-3, 3))},
                 {(1,): Fraction(rng.randint(-2, 2)), (0,): Fraction(3)})
                for unused_coordinate in range(2)
            ]
            composition = API['compose'](p, values, 1)
            for point in (Fraction(-2), Fraction(-1, 2), Fraction(0),
                          Fraction(1, 3), Fraction(2)):
                denominators = [API['peval'](q, [point]) for a, q in values]
                if 0 in denominators:
                    continue
                coordinates = [API['peval'](a, [point]) / d
                               for (a, b), d in zip(values, denominators)]
                expected = API['peval'](p, coordinates)
                actual = (API['peval'](composition[0], [point]) /
                          API['peval'](composition[1], [point]))
                self.assertEqual(expected, actual)
                for operation in API['RELATIONS']:
                    formula = API['atom'](p, operation)
                    composed = API['fcompose'](formula, values, 2, 1)
                    self.assertEqual(API['feval'](formula, coordinates),
                                     API['feval'](composed, [point]))
                evaluated += 1
        self.assertEqual(evaluated, 300)

    def test_valid_map_with_inactive_pole_can_compose_constant_path(self):
        pieces = API['map_read']([
            {'when': {'op': '<=', 'poly': [['-1', 0], ['1', 1]]},
             'value': [[]]},
            {'when': {'op': '>=', 'poly': [['-1', 0], ['1', 1]]},
             'value': [{'numerator': [['-1', 0], ['1', 1]],
                        'denominator': [['1', 1]]}]},
        ], 1, 1)
        evidence = API['Evidence']()
        self.assertTrue(API['map_valid'](pieces, True, 1, evidence)['holds'])
        self.assertEqual(API['map_evaluate'](pieces, [Fraction(0)]), [Fraction(0)])
        composed = API['map_compose_path'](
            pieces, [({}, {(0,): Fraction(1)})], 1)
        self.assertEqual(API['map_evaluate'](composed, [Fraction(0)]), [Fraction(0)])

    def test_search_budget_does_not_change_pareto_quality(self):
        left = line_candidate()
        left['cues'] = [{'id': 'edge', 'predicate':
                        {'op': '<', 'poly': [['-3', 0], ['1', 1]]},
                        'meaning': True}]
        right = copy.deepcopy(left)
        right['id'] = 'line-larger-search'
        right['search_height'] = 3
        a = API['audit_candidate'](left, API['Evidence']())
        b = API['audit_candidate'](right, API['Evidence']())
        self.assertEqual(a['cues'][0]['reachability_status'],
                         'NO_WITNESS_IN_BOUNDED_GESTURE_SEARCH')
        self.assertEqual(b['cues'][0]['reachability_status'], 'REFUTED_BY_LEGAL_DRAG')
        self.assertEqual(API['compare_candidates'](a, b)['verdict'], 'equivalent')

    def test_repair_segment_must_remain_in_declared_ambient(self):
        parabola = API['formula']({'op': '=', 'poly':
                                  [['1', 0, 1], ['-1', 2, 0]]}, 2)
        repair = API['map_read']([{'when': True, 'value':
                                  [[['1', 1, 0]], [['1', 2, 0]]]}], 2, 2)
        cue = API['formula']({'op': '<', 'poly': [['1', 1, 0]]}, 2)
        result = API['path_certificate'](
            'repair_segment', [Fraction(-1), Fraction(1)],
            [Fraction(1), Fraction(1)], repair, parabola, parabola,
            [], cue, 2, API['Evidence']())
        self.assertIsNone(result)

    def test_cancelled_denominator_still_invalidates_map(self):
        pieces = API['map_read']([{'when': True, 'value':
                                 [{'numerator': [['1', 1]],
                                   'denominator': [['1', 1]]}]}], 1, 1)
        result = API['map_valid'](pieces, True, 1, API['Evidence']())
        self.assertFalse(result['holds'])

    def test_overlapping_unequal_piece_values_are_rejected(self):
        pieces = API['map_read']([
            {'when': {'op': '<=', 'poly': [['1', 1]]}, 'value': [[]]},
            {'when': {'op': '>=', 'poly': [['1', 1]]}, 'value': [[['1', 0]]]},
        ], 1, 1)
        self.assertFalse(API['map_valid'](pieces, True, 1, API['Evidence']())['holds'])

    def test_pointwise_positive_does_not_imply_uniform_margin(self):
        domain = API['formula']({'op': 'and', 'args': [
            {'op': '>', 'poly': [['1', 1]]},
            {'op': '<', 'poly': [['-1', 0], ['1', 1]]},
        ]}, 1)
        margin = API['audit_margin']({
            'id': 'open-edge', 'poly': [['1', 1]], 'lower_bound': '0',
            'gradient_bound_squared': '1', 'perturbation': '1/100',
        }, domain, domain, 1, API['Evidence']())
        self.assertTrue(margin['pointwise_positive']['holds'])
        self.assertFalse(margin['zero_attainment']['exists'])
        self.assertFalse(margin['zero_infimum_certified'])
        self.assertFalse(margin['uniform_positive_certified'])
        self.assertFalse(margin['quantization_safe'])

    def test_path_events_include_isolated_false_time_and_endpoint(self):
        cue = API['formula']({'op': '>', 'poly':
                              [['1/4', 0], ['-5/4', 1], ['2', 2], ['-1', 3]]}, 1)
        proof = API['path_certificate'](
            'segment', [Fraction(0)], [Fraction(1)], [], True, True,
            [], cue, 1, API['Evidence']())
        self.assertIsNotNone(proof)
        self.assertEqual(len(proof['events']), 2)
        self.assertTrue(all(event['cue'] is False for event in proof['events']))
        self.assertTrue(any(len(event['adjacent']) == 2 for event in proof['events']))
        self.assertTrue(any(len(event['adjacent']) == 1 for event in proof['events']))

    def test_commutation_failure_uses_algebraic_witness_when_no_rational_state_exists(self):
        candidate = line_candidate()
        candidate['ambient'] = {'op': '=', 'poly': [['-2', 0], ['1', 2]]}
        candidate['legal'] = {'op': '>', 'poly': [['1', 1]]}
        candidate['repair'] = [
            {'when': {'op': '>=', 'poly': [['1', 1]]}, 'value': [[['1', 1]]]},
            {'when': {'op': '<=', 'poly': [['1', 1]]}, 'value': [[['-1', 1]]]},
        ]
        candidate['views'] = [{'id': 'identity', 'coordinates': [0],
                               'domain': candidate['ambient'],
                               'repair': [{'when': True, 'value': [[['1', 1]]]}]}]
        report = API['audit_candidate'](candidate, API['Evidence']())
        self.assertTrue(report['repair']['valid'])
        view = report['views'][0]
        self.assertFalse(view['commutes'])
        self.assertEqual(view['witness']['kind'], 'real_algebraic_cell')
        self.assertIsInstance(view['witness']['certificate']['sample'][0], dict)


if __name__ == '__main__':
    unittest.main()
