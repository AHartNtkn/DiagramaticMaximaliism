"""Exact behavioral tests for the generic producer (standard library only)."""
import importlib.util
import copy
import json
from pathlib import Path
import random
import unittest

ROOT = Path(__file__).resolve().parent


class CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / 'synthesizer.py'
        cls.producer_exists = path.is_file()
        if cls.producer_exists:
            spec = importlib.util.spec_from_file_location('q82_producer_test', path)
            cls.p = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.p)

    def need_producer(self):
        self.assertTrue(self.producer_exists, 'the exact synthesizer has not been implemented')
        return self.p

    def test_smith_diagonal_and_inverse_witnesses(self):
        p = self.need_producer()
        for a in ([[2, 4], [6, 8]], [[0, 3], [2, 0]], [[2, 0], [0, 3]],
                  [[0, 0], [0, 0]], [[-6, 9, 3]], [[], []], []):
            n = len(a[0]) if a else 0
            s = p.smith(a, n)
            self.assertEqual(p.mm(p.mm(s['U'], a, n), s['V'], n), s['D'])
            self.assertEqual(p.mm(s['U'], s['Uinv'], len(a)), p.eye(len(a)))
            self.assertEqual(p.mm(s['V'], s['Vinv'], n), p.eye(n))
            diag = [s['D'][i][i] for i in range(s['rank'])]
            self.assertTrue(all(x > 0 for x in diag))
            self.assertTrue(all(b % a == 0 for a, b in zip(diag, diag[1:])))

    def test_random_integer_smith_certificates(self):
        p = self.need_producer()
        rng = random.Random(8201)
        for _ in range(80):
            m, n = rng.randrange(0, 7), rng.randrange(0, 7)
            a = [[rng.randrange(-9, 10) for _ in range(n)] for _ in range(m)]
            s = p.smith(a, n)
            self.assertEqual(p.mm(p.mm(s['U'], a, n), s['V'], n), s['D'])
            self.assertEqual(p.mm(s['Uinv'], s['U'], m), p.eye(m))
            self.assertEqual(p.mm(s['Vinv'], s['V'], n), p.eye(n))
            self.assertEqual(s['rank'], p.rank(a, n, 'Q'))

    def test_field_alternative_detects_torsion_change(self):
        p = self.need_producer()
        q = p.field_alternative([[2]], [1], 'Q', 1)
        f = p.field_alternative([[2]], [1], 'F2', 1)
        self.assertEqual(q, {'kind': 'bound', 'chain': ['1/2']})
        self.assertEqual(f, {'kind': 'separate', 'alpha': [1], 'pairing': 1})

    def test_empty_complex_and_isolated_vertices(self):
        p = self.need_producer()
        for facets, expected in (([], [0, 0, 0]), ([[4], [9]], [2, 0, 0])):
            x = {'schema': 'q82-input-v1', 'id': 'empty-test', 'title': 'Empty test',
                 'facets': facets, 'queries': [], 'filtrations': [
                     {'name': 'f', 'default_by_dimension': ['0', '1', '2'], 'values': []}]}
            c = p.synthesize(x)
            self.assertEqual(c['homology']['betti_Q'], expected)
            self.assertEqual(c['homology']['betti_F2'], expected)

    def test_noncycle_and_nonmonotone_inputs_rejected(self):
        p = self.need_producer()
        x = {'schema': 'q82-input-v1', 'id': 'bad', 'title': 'Bad', 'facets': [[0, 1, 2]],
             'queries': [{'name': 'not a cycle', 'chain': [[[0, 1], 1]]}],
             'filtrations': [{'name': 'f', 'default_by_dimension': ['0', '1', '2'], 'values': []}]}
        with self.assertRaises(ValueError):
            p.synthesize(x)
        x['queries'] = []
        x['filtrations'][0]['values'] = [[[0, 1, 2], '-1']]
        with self.assertRaises(ValueError):
            p.synthesize(x)

    def test_triangle_boundary_cancels_twice(self):
        p = self.need_producer()
        c = p.complex_from_facets([[0, 1, 2]])
        d1, d2 = p.boundaries(c)
        self.assertEqual(p.mm(d1, d2, 1), [[0], [0], [0]])
        self.assertEqual([row[0] for row in d2], [1, -1, 1])

    def test_bottleneck_diagonal_and_essential_matching(self):
        p = self.need_producer()
        def interval(b, d, dim=1):
            return {'birth': str(b), 'death': None if d is None else str(d), 'dim': dim, 'zero': False}
        a = {'name': 'a', 'values': ['0'], 'intervals': [interval(0, 2)]}
        b = {'name': 'b', 'values': ['1'], 'intervals': []}
        c = p.matching_certificate(a, b)
        self.assertEqual(c['distance'], '1')
        self.assertLess(len(c['strict_hall']['neighbors']), len(c['strict_hall']['left']))
        a['intervals'] = [interval(0, None, 0)]
        b['intervals'] = [interval(1, None, 0)]
        self.assertEqual(p.matching_certificate(a, b)['distance'], '1')

    def test_field_specific_cycles_do_not_require_an_integral_lift(self):
        p = self.need_producer()
        x = {'schema': 'q82-input-v1', 'id': 'field-cycles', 'title': 'Field cycles',
             'facets': [[0, 1, 2]], 'queries': [], 'filtrations': [
                 {'name': 'f', 'default_by_dimension': ['0', '1', '2'], 'values': []}],
             'field_queries': [
                 {'name': 'positive parity triangle', 'ring': 'F2',
                  'chain': [[[0, 1], 1], [[0, 2], 1], [[1, 2], 1]]},
                 {'name': 'half triangle', 'ring': 'Q',
                  'chain': [[[0, 1], '1/2'], [[0, 2], '-1/2'], [[1, 2], '1/2']]}]}
        c = p.synthesize(x)
        self.assertEqual(c['field_queries'][0]['z'], [1, 1, 1])
        self.assertEqual(c['field_queries'][0]['witness'], {'kind': 'bound', 'chain': [1]})
        self.assertEqual(c['field_queries'][1]['witness'], {'kind': 'bound', 'chain': ['1/2']})
        self.assertNotEqual(p.mv(c['boundaries']['d1'], [1, 1, 1]), [0, 0, 0])

    def test_noncycles_are_rejected_in_each_requested_field(self):
        p = self.need_producer()
        for ring, coeff in (('F2', 1), ('Q', '1/2')):
            x = {'schema': 'q82-input-v1', 'id': 'bad-field', 'title': 'Bad field query',
                 'facets': [[0, 1, 2]], 'filtrations': [
                     {'name': 'f', 'default_by_dimension': ['0', '1', '2'], 'values': []}],
                 'field_queries': [{'name': 'noncycle', 'ring': ring, 'chain': [[[0, 1], coeff]]}]}
            with self.assertRaises(ValueError):
                p.synthesize(x)

    def test_malformed_filtration_records_are_rejected_before_synthesis(self):
        p = self.need_producer()
        base = {'schema': 'q82-input-v1', 'id': 'validation', 'title': 'Validation',
                'facets': [[0, 1, 2]], 'filtrations': [
                    {'name': 'f', 'default_by_dimension': ['0', '1', '2'], 'values': []}]}
        invalid = []
        x = copy.deepcopy(base); del x['filtrations'][0]['values']; invalid.append(x)
        x = copy.deepcopy(base); x['filtrations'][0]['unknown'] = 0; invalid.append(x)
        x = copy.deepcopy(base); x['filtrations'][0]['values'] = [[[True], '0']]; invalid.append(x)
        x = copy.deepcopy(base); x['facets'] = [[0]]; x['filtrations'][0]['default_by_dimension'] = ['0', 'bad', 'bad']; invalid.append(x)
        x = copy.deepcopy(base); x['family'] = {'range': ['0', '1'], 'default_by_dimension': [['0', '0'], ['1', '0'], ['2', '0']], 'affine': [[[True], '0', '0']]}; invalid.append(x)
        x = copy.deepcopy(base); x['queries'] = [{'name': 'zero', 'chain': [], 'unknown': 1}]; invalid.append(x)
        x = copy.deepcopy(base); x['facets'] = [[0]]; x['positions'] = {'0': None}; invalid.append(x)
        for data in invalid:
            with self.subTest(data=data), self.assertRaises(ValueError):
                p.synthesize(data)

    def test_matching_augmenting_path_exceeds_python_recursion_limit(self):
        p = self.need_producer()
        size = 1100
        adjacency = [[0]] + [[i - 1, i] for i in range(1, size)]
        left, right = p.bipartite_match(adjacency)
        self.assertNotIn(-1, left)
        self.assertEqual(sorted(left), list(range(size)))
        self.assertTrue(all(left[i] in adjacency[i] and right[left[i]] == i for i in range(size)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
