"""Mathematical tests for chain lattices and separating SI quotients."""

import copy
import importlib
import importlib.util
import itertools
import random
import unittest


def lattice_spec(lengths):
    points = list(itertools.product(*(range(k) for k in lengths)))
    index = {x: i for i, x in enumerate(points)}
    n = len(points)
    meet = [index[tuple(min(a, b) for a, b in zip(x, y))]
            for x in points for y in points]
    join = [index[tuple(max(a, b) for a, b in zip(x, y))]
            for x in points for y in points]
    return {
        'schema': 'q105.spec/1', 'elements': ['a' + str(i) for i in range(n)],
        'operations': [
            {'symbol': 'u', 'arity': 2, 'table': meet},
            {'symbol': 'w', 'arity': 2, 'table': join},
            {'symbol': 'z', 'arity': 0, 'table': [0]},
        ],
        'relations': [{'symbol': 'r', 'arity': 2,
                       'table': [int(meet[a * n + b] == a)
                                 for a in range(n) for b in range(n)]}],
        'equations': [
            {'variables': 3,
             'left': ['op', 'u', ['v', 0], ['op', 'w', ['v', 1], ['v', 2]]],
             'right': ['op', 'w', ['op', 'u', ['v', 0], ['v', 1]],
                       ['op', 'u', ['v', 0], ['v', 2]]]},
            {'variables': 1, 'left': ['op', 'w', ['v', 0], ['op', 'z']],
             'right': ['v', 0]},
        ],
    }


def five_lattice(kind, times_two=False):
    less = lambda a, b: a == b or a == 0 or b == 4 or (
        kind == 'N5' and a == 1 and b == 2)
    points = list(itertools.product(range(5), range(2))) if times_two else [
        (a, 0) for a in range(5)]
    n = len(points)
    le = [[less(a[0], b[0]) and a[1] <= b[1] for b in points] for a in points]
    meet, join = [], []
    for a in range(n):
        for b in range(n):
            lowers = [x for x in range(n) if le[x][a] and le[x][b]]
            uppers = [x for x in range(n) if le[a][x] and le[b][x]]
            meet.append(next(x for x in lowers if all(le[y][x] for y in lowers)))
            join.append(next(x for x in uppers if all(le[x][y] for y in uppers)))
    return {'schema': 'q105.spec/1', 'elements': ['p' + str(i) for i in range(n)],
            'operations': [{'symbol': 'h', 'arity': 2, 'table': meet},
                           {'symbol': 'j', 'arity': 2, 'table': join}],
            'relations': [], 'equations': []}


def vector_group(rank, coupled=False):
    n = 1 << rank
    rels = [{'symbol': 'q', 'arity': 1,
             'table': [int(x in (0, 3)) for x in range(n)]}] if coupled else []
    return {'schema': 'q105.spec/1', 'elements': ['g' + str(i) for i in range(n)],
            'operations': [{'symbol': 'a', 'arity': 2,
                            'table': [x ^ y for x in range(n) for y in range(n)]},
                           {'symbol': 'b', 'arity': 0, 'table': [0]}],
            'relations': rels, 'equations': []}


def renamed(spec, seed):
    rng = random.Random(seed)
    n = len(spec['elements'])
    permutation = list(range(n))
    rng.shuffle(permutation)
    inverse = {old: new for new, old in enumerate(permutation)}
    symbols = [x['symbol'] for x in spec['operations'] + spec['relations']]
    names = dict(zip(symbols, ['opaque_' + str(seed) + '_' + str(i)
                               for i in range(len(symbols))]))
    def term(t):
        return t[:] if t[0] == 'v' else ['op', names[t[1]], *(term(a) for a in t[2:])]
    def table(record, operation):
        vals = []
        for args in itertools.product(range(n), repeat=record['arity']):
            flat = 0
            for a in args:
                flat = flat * n + permutation[a]
            value = record['table'][flat]
            vals.append(inverse[value] if operation else value)
        return {'symbol': names[record['symbol']], 'arity': record['arity'], 'table': vals}
    return {'schema': 'q105.spec/1', 'elements': ['opaque_e_' + str(i) for i in range(n)],
            'operations': [table(x, True) for x in spec['operations']],
            'relations': [table(x, False) for x in spec['relations']],
            'equations': [{'variables': e['variables'], 'left': term(e['left']),
                           'right': term(e['right'])} for e in spec['equations']]}


class LatticeTests(unittest.TestCase):
    def modules(self):
        for name in ('lattice', 'verify_lattice', 'structure', 'verify_structure'):
            self.assertIsNotNone(importlib.util.find_spec(name),
                                 'Missing mathematical implementation: ' + name)
        return tuple(importlib.import_module(name) for name in
                     ('lattice', 'verify_lattice', 'structure', 'verify_structure'))

    def test_chain_product_has_minimum_dimension_two(self):
        # A one-coordinate claim loses the incomparable (0,1),(1,0) pair.
        lattice, check, _, _ = self.modules()
        spec = lattice_spec((3, 4))
        report = lattice.discover(spec)
        self.assertTrue(check.verify(spec, report))
        self.assertEqual([c['dimension'] for c in report['candidates']], [2])
        c = report['candidates'][0]
        self.assertEqual(len(c['proof']['antichain']), 2)
        self.assertEqual(c['absorbed'], [0, 1])

    def test_boolean_lattice_minimum_dimensions_four_and_six(self):
        # Counting join-irreducibles alone would fail on the preceding chain-product test.
        lattice, check, _, _ = self.modules()
        for rank in (4, 6):
            spec = lattice_spec((2,) * rank)
            report = lattice.discover(spec)
            self.assertTrue(check.verify(spec, report))
            self.assertEqual(report['candidates'][0]['dimension'], rank)

    def test_nondistributive_obstructions_are_closed_five_element_sublattices(self):
        lattice, check, _, _ = self.modules()
        for kind, product in (('M3', True), ('N5', False)):
            spec = five_lattice(kind, product)
            report = lattice.discover(spec)
            self.assertEqual(report['candidates'], [])
            self.assertEqual(report['obstructions'][0]['kind'], kind)
            self.assertTrue(check.verify(spec, report))

    def test_obfuscation_preserves_the_minimum_dimension(self):
        lattice, check, structure, check_structure = self.modules()
        for seed in range(4):
            spec = renamed(lattice_spec((3, 4)), seed)
            report = lattice.discover(spec)
            self.assertEqual(report['candidates'][0]['dimension'], 2)
            self.assertTrue(check.verify(spec, report))
            self.assertTrue(check_structure.verify(spec, structure.analyze(spec)))

    def test_two_element_lattice_is_compressed_under_the_full_bank_policy(self):
        lattice, check, _, _ = self.modules()
        spec = lattice_spec((2,))
        report = lattice.discover(spec)
        self.assertEqual(report['candidates'][0]['dimension'], 1)
        self.assertTrue(check.verify(spec, report))

    def test_unsupported_extra_operation_does_not_get_silently_omitted(self):
        lattice, check, _, _ = self.modules()
        spec = lattice_spec((3, 4))
        spec['operations'].append({'symbol': 'extra', 'arity': 1,
                                   'table': list(reversed(range(12)))})
        report = lattice.discover(spec)
        self.assertEqual(report['candidates'], [])
        self.assertTrue(any('extra' in str(x) for x in report['notes']))
        self.assertTrue(check.verify(spec, report))

    def test_verifier_rejects_an_incorrect_chain_cover_bound(self):
        lattice, check, _, _ = self.modules()
        spec = lattice_spec((3, 4))
        report = lattice.discover(spec)
        report['candidates'][0]['proof']['antichain'] = [0]
        with self.assertRaises(ValueError):
            check.verify(spec, report)

    def test_false_equation_is_not_marked_absorbed(self):
        lattice, _, _, _ = self.modules()
        spec = lattice_spec((3, 4))
        spec['equations'].append({'variables': 2, 'left': ['v', 0], 'right': ['v', 1]})
        report = lattice.discover(spec)
        self.assertEqual(report['candidates'], [])
        self.assertTrue(any('equation' in str(x) for x in report['notes']))

    def test_si_family_separates_without_listing_all_congruences(self):
        _, _, structure, check = self.modules()
        n = 64
        spec = {'schema': 'q105.spec/1', 'elements': ['e' + str(i) for i in range(n)],
                'operations': [{'symbol': 'i', 'arity': 1, 'table': list(range(n))}],
                'relations': [], 'equations': []}
        report = structure.analyze(spec)
        self.assertLessEqual(len(report['factors']), n - 1)
        self.assertEqual(report['meet'], list(range(n)))
        self.assertTrue(all(f['quotient_size'] == 2 for f in report['factors']))
        self.assertTrue(check.verify(spec, report))

    def test_coupled_diagonal_relation_blocks_coordinate_lifting(self):
        _, _, structure, check = self.modules()
        spec = vector_group(2, True)
        report = structure.analyze(spec)
        result = report['relational_lifting'][0]
        self.assertFalse(result['factorable'])
        self.assertIn(result['witness'], [[1], [2]])
        self.assertTrue(check.verify(spec, report))

    def test_group_and_nondistributive_lattice_quotients_are_si(self):
        _, _, structure, check = self.modules()
        for spec in (vector_group(4), five_lattice('M3', True), five_lattice('N5')):
            report = structure.analyze(spec)
            self.assertTrue(check.verify(spec, report))
            self.assertTrue(report['factors'])

    def test_verifier_rejects_a_nonseparating_family(self):
        _, _, structure, check = self.modules()
        spec = vector_group(2)
        report = structure.analyze(spec)
        report['factors'] = report['factors'][:1]
        with self.assertRaises(ValueError):
            check.verify(spec, report)


if __name__ == '__main__':
    unittest.main()
