"""Regressions for the two reading mechanisms on a nonabelian operation."""
from itertools import permutations
import json
from pathlib import Path
import unittest

from discovery import discover
from menu import show
from verify_certificate import verify

HERE = Path(__file__).resolve().parent


class ReadingsTest(unittest.TestCase):
    def test_parity_and_one_extra_operation(self):
        source = json.loads((HERE / 'example.json').read_text())
        states = list(permutations(range(3)))
        table = source['operations'][0]['table']
        for i, left in enumerate(states):
            for j, right in enumerate(states):
                self.assertEqual(states[table[6 * i + j]], tuple(left[x] for x in right))
        signs = [sum(a > b for j, a in enumerate(p) for b in p[j+1:]) % 2 for p in states]
        before = discover(source, True)
        self.assertEqual(verify(source, before)['partitions_checked'], 203)
        self.assertEqual([q['classes'] for q in before['quotients']], [1, 2, 6])
        self.assertEqual(before['quotients'][1]['labels'], signs)
        self.assertEqual(len(before['quotients'][1]['lost_pairs']), 6)
        self.assertEqual(len(before['automorphisms']), 6)
        self.assertEqual(len(set(before['actions'][-1]['mutual_labels'])), 1)
        self.assertIn('[[0, 3, 4], [1, 2, 5]]', show(before, 2))
        source['operations'].append({'name':'exchange', 'arity':1, 'table':[1,0,2,3,4,5]})
        after = discover(source)
        self.assertEqual(verify(source, after)['congruences'], 2)
        self.assertEqual(after['budget_profiles'][1]['joint_classes'], 1)
        self.assertEqual(len(set(after['actions'][-1]['mutual_labels'])), 1)

    def test_source_dependent_reachability(self):
        for table in ([0, 0, 1, 3], [0, 0, 1, 2]):
            source = {'n':4, 'operations':[{'name':'step', 'arity':1, 'table':table}]}
            result = discover(source)
            verify(source, result)
            action = result['actions'][0]
            for start in range(4):
                observed = set()
                x = start
                while x not in observed:
                    observed.add(x)
                    x = table[x]
                self.assertEqual(action['reach'][start], [int(x in observed) for x in range(4)])
            self.assertEqual(action['reach'][3][0], int(table[3] == 2))

    def test_incomplete_source_semantics(self):
        source = json.loads((HERE / 'example.json').read_text())
        result = discover(source)
        result['source_properties'][0]['binary_atoms'].pop()
        with self.assertRaisesRegex(ValueError, 'source equations'):
            verify(source, result)


if __name__ == '__main__':
    unittest.main()
