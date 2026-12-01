"""Independent finite checks of the data-only deferred-acceptance holdout."""
import hashlib
import importlib.util
import itertools
import json
import pathlib
import random
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = ROOT / 'specs' / 'deferred_acceptance.json'
AMBER = '#edb465'
TEAL = '#31848a'


def module(filename):
    loader = importlib.util.spec_from_file_location('holdout_' + filename, ROOT / (filename + '.py'))
    result = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(result)
    return result


engine = module('compiler')


def stable_matchings(profile):
    """Enumerate receiver-to-proposer permutations by the definition of stability."""
    proposers, receivers = profile['proposer_prefs'], profile['receiver_prefs']
    n = len(proposers)
    stable = []
    for held in itertools.permutations(range(n)):
        blocked = any(
            proposers[p].index(r) < proposers[p].index(held.index(p))
            and receivers[r].index(p) < receivers[r].index(held[r])
            for p, r in itertools.product(range(n), repeat=2)
        )
        if not blocked:
            stable.append(held)
    return stable


def independent_prefix_state(profile, log):
    """Compute best proposals and prefix lengths without applying the DSL update."""
    proposer_prefs, receiver_prefs = profile['proposer_prefs'], profile['receiver_prefs']
    n = len(proposer_prefs)
    prefix = [[r for p, r in log if p == k] for k in range(n)]
    for p, targets in enumerate(prefix):
        assert targets == proposer_prefs[p][:len(targets)]
    contenders = [{p for p, r in log if r == j} for j in range(n)]
    held = [next((p for p in order if p in pool), -1)
            for order, pool in zip(receiver_prefs, contenders)]
    return [len(row) for row in prefix], held


BUMP = {'proposer_prefs': [[0, 1], [0, 1]], 'receiver_prefs': [[1, 0], [1, 0]]}
TWO_STABLE = {'proposer_prefs': [[0, 1], [1, 0]], 'receiver_prefs': [[1, 0], [0, 1]]}


class HoldoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not SPEC.is_file():
            raise AssertionError('the post-freeze specification has not been implemented')
        cls.spec = engine.loads(SPEC.read_text())
        cls.digest = hashlib.sha256(SPEC.read_bytes()).hexdigest()

    def exhaust_schedules(self, profile):
        spec = self.spec
        n = len(profile['proposer_prefs'])
        stable = stable_matchings(profile)
        self.assertTrue(stable)
        preferred_rank = [min(profile['proposer_prefs'][p].index(m.index(p)) for m in stable)
                          for p in range(n)]
        leaves = 0

        def visit(state, log):
            nonlocal leaves
            next_rank, held = independent_prefix_state(profile, log)
            self.assertEqual(state, {'next': next_rank, 'held': held, 'proposals': log})
            view = engine.snapshot(spec, profile, state)
            self.assertEqual(view['potential'], n*n-len(log))
            self.assertTrue(all(item['tier'] == 'E' and item['holds'] for item in view['ledger']))
            cells = [e for e in view['scene']['nodes'] if e['tag'] == 'rect']
            links = [e['attrs'] for e in view['scene']['nodes'] if e['tag'] == 'line']
            self.assertEqual(len(cells), n*n)
            self.assertEqual(sum(e['attrs']['fill'] == AMBER for e in cells), n*n-len(log))
            for p in range(n):
                for k in range(n):
                    cell = cells[p*n+k]['attrs']
                    self.assertEqual((cell['x'], cell['y'], cell['width'], cell['height']),
                                     (80+44*k, 85+44*p, 42, 38))
                    self.assertEqual(cell['fill'], TEAL if k < next_rank[p] else AMBER)
            self.assertEqual([(a['y1'], a['y2']) for a in links],
                             [(104+44*p, 104+44*r) for r,p in enumerate(held) if p >= 0])
            choices = [{'p': p, 'r': profile['proposer_prefs'][p][next_rank[p]]}
                       for p in range(n) if p not in held and next_rank[p] < n]
            self.assertEqual(view['choices'], choices)
            self.assertEqual(view['terminal'], -1 not in held)
            if not choices:
                self.assertIn(tuple(held), stable)
                self.assertEqual([profile['proposer_prefs'][p].index(held.index(p)) for p in range(n)],
                                 preferred_rank)
                self.assertEqual(len(log), sum(1+r for r in preferred_rank))
                leaves += 1
            for a in choices:
                child = engine.step(spec, profile, state, a)
                visit(child, log+[[a['p'], a['r']]])
        visit(engine.initial(spec, profile), [])
        return leaves

    def test_every_schedule_for_every_two_by_two_profile(self):
        rows = [[0,1],[1,0]]
        leaves = 0
        for profile in itertools.product(rows, repeat=4):
            leaves += self.exhaust_schedules({'proposer_prefs': list(profile[:2]),
                                             'receiver_prefs': list(profile[2:])})
        self.assertEqual(leaves, 32)

    def test_every_schedule_for_sampled_three_by_three_profiles(self):
        rng = random.Random(76)
        rows = list(itertools.permutations(range(3)))
        counts = []
        for _ in range(5):
            profile = {'proposer_prefs': [list(rng.choice(rows)) for _ in range(3)],
                       'receiver_prefs': [list(rng.choice(rows)) for _ in range(3)]}
            counts.append(self.exhaust_schedules(profile))
        self.assertEqual(counts, [18, 8, 8, 8, 8])

    def test_work_counts_actual_link_and_tile_edits(self):
        for policy, expected in [('first', 7), ('last', 5)]:
            run = engine.execute(self.spec, BUMP, policy)
            moved = 0
            previous = set()
            for view in run['snapshots']:
                current = {(p,r) for r,p in enumerate(view['state']['held']) if p >= 0}
                moved += len(previous ^ current)
                previous = current
            self.assertEqual((len(run['actions']), run['summary']['work']), (3, expected))
            self.assertEqual(expected, moved + len(run['actions']))

    def test_distinct_counterstep_witnesses(self):
        initial = engine.initial(self.spec, BUMP)
        once = engine.step(self.spec, BUMP, initial, {'p':0, 'r':0})
        end = engine.execute(self.spec, BUMP)['snapshots'][-1]['state']
        for state, action, reason in [
                (initial, {'p':0,'r':1}, 'next_receiver_in_order'),
                (once, {'p':0,'r':0}, 'receiver_not_previously_tried'),
                (once, {'p':0,'r':1}, 'free_proposer'),
                (end, {'p':0,'r':0}, 'untried_receiver_available'),
                (initial, {'p':2,'r':0}, 'proposer_domain')]:
            self.assertEqual(engine.attempt(self.spec, BUMP, state, action),
                             {'accepted':False, 'witness':{'code':'guard','id':reason}})

    def test_strict_complete_preconditions(self):
        for profile in [
                {'proposer_prefs':[[0,0],[1,0]],'receiver_prefs':[[1,0],[0,1]]},
                {'proposer_prefs':[[0],[1,0]],'receiver_prefs':[[1,0],[0,1]]},
                {'proposer_prefs':[[0,1],[1,0]],'receiver_prefs':[[1,0]]},
                {'proposer_prefs':[[0,1],[1,0]],'receiver_prefs':[[1,0],[0,2]]}]:
            with self.assertRaises(engine.Rejected):
                engine.initial(self.spec, profile)

    def endpoint_cli(self, run):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'endpoint.json'
            path.write_text(engine.dumps(run))
            call = subprocess.run([sys.executable, '-I', str(ROOT/'checker.py'),
                                  '--spec', str(SPEC), '--run', str(path), '--certificate-only'],
                                   capture_output=True, text=True, check=False)
        self.assertIn(call.returncode, (0, 1), call.stderr)
        return json.loads(call.stdout)

    def test_stable_but_not_proposer_optimal_forged_endpoint(self):
        run = engine.execute(self.spec, TWO_STABLE)
        run['spec_sha256'] = self.digest
        run['actions'] = []
        run['snapshots'] = run['snapshots'][-1:]
        self.assertTrue(self.endpoint_cli(run)['ok'])
        self.assertEqual(stable_matchings(TWO_STABLE), [(0,1), (1,0)])
        # Both proposers put their correct first and second choices in their ledgers.
        # The third event is impossible: its proposer is held at receiver 0.
        forged = {'next':[2,2], 'held':[1,0], 'proposals':[[0,0],[1,1],[0,1],[1,0]]}
        env = engine.environment(self.spec, TWO_STABLE, forged)
        view = run['snapshots'][-1]
        view['state'] = forged
        for key in ('scene','potential','terminal','choices'):
            view[key] = engine.evaluate(self.spec[key], env)
        run['certificate'] = engine.evaluate(self.spec['certificate'], env)
        assertions = {x['id']: engine.evaluate(x['expr'], env | {'c':run['certificate']})
                      for x in self.spec['post']}
        self.assertTrue(assertions['no_blocking_pair'])
        self.assertTrue(assertions['perfect_matching'])
        self.assertFalse(assertions['proposer_optimality_proposal_witness'])
        self.assertEqual(self.endpoint_cli(run)['witness'],
                         {'code':'invariant','id':'lawful_proposal_history'})

    def test_each_predicate_has_a_native_assignment_counterexample(self):
        start = engine.initial(self.spec, TWO_STABLE)
        witnesses = {
            'partial_matching': {'held':[0,0]},
            'proposal_prefixes': {'next':[1,0]},
            'lawful_proposal_history': {'next':[2,0], 'held':[-1,0], 'proposals':[[0,0],[0,1]]},
        }
        for entry in self.spec['invariants']:
            operation = {'op':'assign','values':witnesses[entry['id']]}
            edited = engine.apply_operations(self.spec, TWO_STABLE, start, [operation])
            env = engine.environment(self.spec, TWO_STABLE, edited)
            self.assertFalse(engine.evaluate(entry['expr'], env))

    def test_manifest_matches_selection(self):
        record = json.loads((ROOT/'holdout-selection.json').read_text())
        viewed = module('verify_freeze').verify(ROOT)
        self.assertEqual(viewed['frozen_files'], 21)
        self.assertEqual(viewed['freeze_sha256'], record['freeze_sha256'])
        self.assertEqual(record['algorithm'], 'gale_shapley_deferred_acceptance')


if __name__ == '__main__':
    unittest.main()
