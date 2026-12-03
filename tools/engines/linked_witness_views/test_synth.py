import importlib.util
import unittest


def engine():
    spec = importlib.util.find_spec('synth')
    if spec is None:
        raise AssertionError('The requested runnable synthesis engine is absent')
    import synth
    return synth


def control(repaired=False):
    return {'kind': 'finite', 'name': 'trace-control',
            'W': ['a0', 'a1', 'b0', 'b1', 'c'], 'V': ['A', 'B', 'C'],
            'p': {'a0': 'A', 'a1': 'A', 'b0': 'B', 'b1': 'B', 'c': 'C'},
            'edits': {'e': {'a0': 'b0'},
                      'f': dict({'b1': 'c'}, **({'b0': 'c'} if repaired else {}))},
            'source_readings': {'identity': {x: x for x in ['a0','a1','b0','b1','c']}},
            'target_readings': {'name': {x:x for x in ['A','B','C']}},
            'tasks': {'source': ['identity'], 'target': ['identity'],
                      'retain': ['identity'], 'exact': True}, 'lifts': {}}


SEED = {'A': ['0', '1'], 'B': ['0', '1'], 'q': {'0': '0', '1': '1'},
        'edits': {'up': {'0': '1'}, 'down': {'1': '0'},
                  'flip': {'0': '1', '1': '0'}},
        'readings': {'bit': {'0': '0', '1': '1'}}}


class SynthesisTests(unittest.TestCase):
    def test_false_projected_composition_and_first_failure(self):
        s = engine()
        p = s.preview_finite(control(), {'target': 'A'}, ['e', 'f'], ['A','B','C'])
        self.assertEqual(p['compatible'], [])
        self.assertEqual({x['origin']: x['failure']['step'] for x in p['executions']},
                         {'a0': 2, 'a1': 1})
        self.assertEqual(p['certificate']['kind'], 'incompatible-trace')

    def test_repaired_trace_has_actual_source(self):
        s = engine()
        p = s.preview_finite(control(True), {'target': 'A'}, ['e', 'f'], ['A','B','C'])
        self.assertEqual(p['compatible'], ['a0'])
        self.assertEqual(p['executions'][0]['states'], ['a0', 'b0', 'c'])

    def test_visible_atlas_refuses_identity_descent(self):
        a = engine().compile_finite(control())
        row = a['view']['target_rows'][0]
        self.assertFalse(row['inference']['identity']['descends'])
        self.assertEqual(row['inference']['identity']['counterexample'], ['a0','a1'])
        self.assertEqual(a['view']['source_rows'][0]['ports'], {'e':'b0', 'f':None})

    def test_uniform_trace_preserves_repeated_position(self):
        s = engine()
        a = s.preview_uniform(SEED, 3, [2,1], [[0,'up'],[0,'up']])
        self.assertEqual(a['result']['success']['count'], 0)
        self.assertEqual([f['count'] for f in a['result']['failures']], [1,2])

    def test_uniform_prescribed_trace(self):
        a = engine().preview_uniform(SEED, 3, [2,1], [[0,'up'],[1,'down']],
                                     [[2,1],[1,2],[2,1]])
        self.assertEqual(a['result']['success']['count'], 1)
        self.assertEqual(a['result']['success']['sample']['origin'], ['0','1','0'])

    def test_binary_rank_roundtrip(self):
        s = engine()
        from itertools import product
        from math import comb
        for n in range(1,8):
            ranks = {k:set() for k in range(n+1)}
            for x in product([0,1], repeat=n):
                k = sum(x)
                rank = s.rank_binary(x)
                self.assertEqual(s.unrank_binary(n,k,rank), list(x))
                ranks[k].add(rank)
            for k in range(n+1):
                self.assertEqual(ranks[k], set(range(comb(n,k))))


if __name__ == '__main__':
    unittest.main()
