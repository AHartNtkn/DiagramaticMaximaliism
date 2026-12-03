import itertools
import json
import random
import unittest
from pathlib import Path

from semantic_cut import recognize, verify_coordinate


def single(names, rows):
    return {'nodes': [{'id': 'A', 'vars': list(names), 'rows': list(rows)}], 'edges': []}


def possible_relations(names):
    """Generate drawings first, independently of source solving or endpoint search."""
    result = set()
    for h in range(1, len(names) + 1):
        for states in itertools.permutations(names, h):
            rest = [var for var in names if var not in states]
            choices = list(itertools.product((0, 1), range(1, h)))
            for flags in itertools.product(choices, repeat=len(rest)):
                relation = []
                for cut in range(h + 1):
                    row = {v: int(j < cut) for j, v in enumerate(states)}
                    row.update({v: b ^ int(cut == p) for v, (b, p) in zip(rest, flags)})
                    relation.append(''.join(str(row[v]) for v in names))
                result.add(frozenset(relation))
    return result


class SemanticRecognition(unittest.TestCase):
    def test_all_small_relations(self):
        for names in ('a', 'ab', 'abc'):
            width = len(names)
            universe = [format(i, f'0{width}b') for i in range(1 << width)]
            legal = possible_relations(names)
            for subset in range(1 << len(universe)):
                rows = frozenset(row for i, row in enumerate(universe) if subset >> i & 1)
                raw = single(names, rows)
                result = recognize(raw)
                if not rows:
                    expected = 'unsatisfiable'
                elif len(rows) > width + 1:
                    expected = 'too_many_completions'
                elif rows in legal:
                    expected = 'recognized'
                else:
                    expected = 'no_representation'
                self.assertEqual(result['status'], expected, (names, rows))
                if expected == 'recognized':
                    self.assertTrue(verify_coordinate(raw, result['coordinate']))

    def test_redundant_interior_leaf(self):
        source = Path(__file__).with_name('examples') / 'mixed_4.json'
        raw = json.loads(source.read_text())
        original = recognize(raw)
        self.assertEqual(original['status'], 'recognized')
        raw['nodes'].append({'id': 'leaf', 'vars': ['z2'], 'rows': ['1', '0', '0']})
        raw['edges'].append(['leaf', 'O2'])
        self.assertTrue(verify_coordinate(raw, original['coordinate']))
        result = recognize(raw)
        self.assertEqual(result['completion_count'], original['completion_count'])
        self.assertTrue(verify_coordinate(raw, result['coordinate']))

    def test_four_bit_grammars_include_ties_and_repeated_flags(self):
        for rows in possible_relations('abcd'):
            raw = single('abcd', rows)
            result = recognize(raw)
            self.assertEqual(result['status'], 'recognized', rows)
            self.assertTrue(verify_coordinate(raw, result['coordinate']))

    def test_branching_count_and_search_against_raw_assignments(self):
        rng = random.Random(1229)
        legal = possible_relations('abcd')
        universe = list(itertools.product('01', repeat=4))
        for _ in range(120):
            scopes = ['abc', 'ab', 'bc', 'cd']
            nodes = []
            for i, scope in enumerate(scopes):
                rows = [''.join(bits) for bits in itertools.product('01', repeat=len(scope))
                        if rng.random() < .7]
                nodes.append({'id': str(i), 'vars': list(scope), 'rows': rows})
            raw = {'nodes': nodes, 'edges': [['0', '1'], ['0', '2'], ['0', '3']]}
            solutions = frozenset(''.join(bits) for bits in universe
                                  if all(''.join(bits['abcd'.index(v)] for v in node['vars'])
                                         in node['rows'] for node in nodes))
            result = recognize(raw)
            self.assertEqual(result['status'] == 'recognized', solutions in legal)
            if len(solutions) > 5:
                self.assertEqual(result['completion_count_at_least'], 6)
            else:
                self.assertEqual(result['completion_count'], len(solutions))

    def test_count_stops_at_capacity(self):
        size = 50
        raw = {'nodes': [{'id': str(i), 'vars': [str(i)], 'rows': ['0', '1']}
                         for i in range(size)],
               'edges': [['0', str(i)] for i in range(1, size)]}
        result = recognize(raw)
        self.assertEqual(result['status'], 'too_many_completions')
        self.assertEqual(result['completion_count_at_least'], size + 2)

    def test_checker_needs_both_directions_and_legal_flag_positions(self):
        source = single('abc', ['000', '110', '101'])
        coordinate = {'states': ['a', 'c'], 'flags': {'b': {'rhs': 0, 'position': 1}}}
        self.assertTrue(verify_coordinate(source, coordinate))
        source['nodes'][0]['rows'].append('111')
        self.assertFalse(verify_coordinate(source, coordinate))
        endpoint = {'states': ['a', 'c'], 'flags': {'b': {'rhs': 0, 'position': 0}}}
        self.assertFalse(verify_coordinate(single('abc', ['010', '100', '101']), endpoint))


if __name__ == '__main__':
    unittest.main()
