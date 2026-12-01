"""Exact regression tests for the generic finite relational contract."""
import copy
import unittest

import engine


def world_product():
    states = []
    for v in (0, 1):
        for r in (0, 1):
            states.append({'id': f'{v}{r}', 'views': [v, [v, r]],
                           'features': [{'v': v}, {'v': v, 'r': r}],
                           'metric': [v, r]})
    return {'id': 'product', 'panes': [
        {'id': 'base', 'marks': ['v'], 'targets': [0, 1]},
        {'id': 'full', 'marks': ['v', 'r'], 'targets': [[0,0],[0,1],[1,0],[1,1]]}],
        'states': states, 'distance': {'kind': 'l1'}}


class CoreTests(unittest.TestCase):
    def test_nonbijective_lens_has_putput(self):
        w = world_product()
        r = engine.compile_world(w)
        self.assertTrue(r['lenses'][0]['total'])
        self.assertTrue(r['lenses'][0]['PutGet'])
        self.assertTrue(r['lenses'][0]['GetPut'])
        self.assertTrue(r['lenses'][0]['PutPut'])
        self.assertTrue(r['lenses'][0]['total_set_lens_exists'])
        self.assertEqual(engine.classify(w, '01', 0, 1)['selected'], '11')

    def test_unequal_fibers_obstruct_total_lens(self):
        w = world_product()
        w['states'] = w['states'][:-1]
        w['panes'][1]['targets'].pop()
        r = engine.compile_world(w)['lenses'][0]
        self.assertFalse(r['total_set_lens_exists'])
        self.assertFalse(r['PutPut'])
        self.assertIsNotNone(r['putput_counterexample'])

    def test_coupled_infeasible(self):
        w = world_product()
        w['panes'][0]['targets'].append(2)
        c = engine.classify(w, '00', 0, 2)
        self.assertEqual(c['classification'], 'coupled_infeasible')
        self.assertEqual(c['fiber'], [])

    def test_tie_does_not_claim_symmetry_obstruction(self):
        w = world_product()
        w['distance'] = {'kind': 'discrete'}
        c = engine.classify(w, '00', 0, 1)
        self.assertEqual(c['classification'], 'ambiguous_multi_lift')
        self.assertEqual(c['reason'], 'multiple_fixed_minimizers')
        self.assertEqual(c['fixed_minimizers'], ['10', '11'])
        self.assertFalse(c['equivariant_minimum_obstructed'])

    def test_getput_preserves_history(self):
        w = world_product()
        w['distance'] = {'kind': 'discrete'}
        self.assertEqual(engine.classify(w, '01', 0, 0)['selected'], '01')

    def test_provenance_is_exact_and_exposes_hidden_fiber_change(self):
        w = world_product()
        d = engine.dependency(w, '00', 0, 'v', 'strict')
        self.assertEqual(d['targets']['1'], ['r', 'v'])
        self.assertEqual(d['perturbation_count'], 2)
        for mark in ('r', 'v'):
            self.assertIn(mark, d['witnesses']['1'])

    def test_vacuous_single_mark_vs_transaction(self):
        w = world_product()
        for st in w['states']:
            st['features'][0]['copy'] = st['features'][0]['v']
        w['panes'][0]['marks'].append('copy')
        strict = engine.dependency(w, '00', 0, 'v', 'strict')
        anchored = engine.dependency(w, '00', 0, 'v', 'anchored')
        self.assertTrue(strict['vacuous'])
        self.assertFalse(anchored['vacuous'])
        self.assertEqual(strict['targets']['1'], [])

    def test_feature_not_a_view_observation_rejected(self):
        w = world_product()
        w['states'][1]['features'][0]['v'] = 9
        with self.assertRaises(ValueError):
            engine.validate_world(w)

    def test_zero_distance_between_distinct_states_rejected(self):
        w = world_product()
        w['states'][1]['metric'] = w['states'][0]['metric']
        with self.assertRaises(ValueError):
            engine.validate_world(w)

    def test_absorption_separates_raw_and_guarded_edits(self):
        r = engine.compile_world(world_product())
        self.assertEqual(r['absorption']['panes'][0]['raw_coupling_tier'], 'E')
        self.assertTrue(r['absorption']['panes'][0]['every_target_liftable'])
        self.assertEqual(r['absorption']['certified_update_tier'], 'E')

    def test_named_per_law_ledger(self):
        w = world_product()
        w['laws'] = [
            {'id':'base_grammar','kind':'pane_grammar','pane':0},
            {'id':'projection_consistency','kind':'projection_membership','panes':[0,1]},
            {'id':'base_realizability','kind':'projection_membership','panes':[0]}]
        rows = {r['id']: r for r in engine.compile_world(w)['law_ledger']}
        self.assertEqual(rows['base_grammar']['coupled_tier'], 'A')
        self.assertEqual(rows['projection_consistency']['panes'][0]['raw_tier'], 'E')
        self.assertEqual(rows['projection_consistency']['panes'][0]['violations'], 4)
        self.assertEqual(rows['base_realizability']['panes'][0]['raw_tier'], 'A')

    def test_browser_unsafe_semantic_literals_rejected(self):
        for value in (9007199254740992, 0.0):
            w = world_product()
            w['states'][0]['features'][1]['r'] = value
            with self.assertRaises(ValueError):
                engine.validate_world(w)

    def test_semantic_identifiers_ascii(self):
        w = world_product()
        w['states'][0]['id'] = '\U0001f680'
        with self.assertRaises(ValueError):
            engine.validate_world(w)

    def test_rational_whitespace_is_portable_ascii(self):
        for text in ('\u00851\u0085', '1\u0085/2', '\ufeff1\ufeff', '\x1c1\x1c', '1\x1c/2'):
            with self.assertRaises(ValueError):
                engine.rational(text)

    def test_equal_fibers_nearest_policy_can_fail_putput(self):
        w = world_product()
        for st, x in zip(w['states'], (0, 10, 1, 2)):
            st['metric'] = [x]
        report = engine.compile_world(w)['lenses'][0]
        self.assertTrue(report['total_set_lens_exists'])
        self.assertTrue(report['total'])
        self.assertFalse(report['PutPut'])


if __name__ == '__main__':
    unittest.main()
