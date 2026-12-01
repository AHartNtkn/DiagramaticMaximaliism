"""Independent rank-invariant and algebraic property checks."""
from fractions import Fraction
import copy
import importlib.util
import json
from pathlib import Path
import random
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('q82_property_producer', ROOT / 'synthesizer.py')
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


def bit_rank(columns):
    pivots = {}
    for x in columns:
        while x:
            bit = x.bit_length() - 1
            if bit not in pivots:
                pivots[bit] = x
                break
            x ^= pivots[bit]
    return len(pivots)


def bit_kernel(columns):
    pivots, relations = {}, []
    for j, column in enumerate(columns):
        x, coeff = column, 1 << j
        while x:
            bit = x.bit_length() - 1
            if bit not in pivots:
                pivots[bit] = (x, coeff)
                break
            y, c = pivots[bit]
            x, coeff = x ^ y, coeff ^ c
        if not x:
            relations.append(coeff)
    return relations


def independent_rank_invariant(complex_, values, degree, a, b):
    """rank(Z_a+B_b)-rank(B_b), with all chains in one ambient vector space."""
    simplices = complex_['simplices']
    groups = {k: [i for i, s in enumerate(simplices) if len(s) == k + 1] for k in range(3)}
    index = {tuple(s): i for i, s in enumerate(simplices)}
    positions = {i: j for j, i in enumerate(groups[degree])}
    lower = {i: j for j, i in enumerate(groups.get(degree - 1, []))}
    active = [i for i in groups[degree] if values[i] <= a]

    def boundary(i, row_positions):
        s = simplices[i]
        if len(s) == 1:
            return 0
        return sum(1 << row_positions[index[tuple(s[:j] + s[j + 1:])]] for j in range(len(s)))

    kernel = bit_kernel([boundary(i, lower) for i in active])
    cycles = [sum(1 << positions[i] for j, i in enumerate(active) if coeff >> j & 1) for coeff in kernel]
    bounds = [boundary(i, positions) for i in groups.get(degree + 1, []) if values[i] <= b]
    return bit_rank(cycles + bounds) - bit_rank(bounds)


class PropertyTests(unittest.TestCase):
    def test_every_saved_interval_decomposition_has_correct_rank_invariant(self):
        paths = sorted((ROOT / 'certificates').glob('*.json'))
        self.assertGreaterEqual(len(paths), 4)
        count = 0
        for path in paths:
            c = json.loads(path.read_text())
            for result in c['persistence']:
                values = list(map(Fraction, result['values']))
                critical = sorted(set(values))
                probes = ([critical[0] - 1] + critical + [critical[-1] + 1]) if critical else [Fraction(0)]
                for ai, a in enumerate(probes):
                    for b in probes[ai:]:
                        for degree in range(3):
                            actual = independent_rank_invariant(c['complex'], values, degree, a, b)
                            expected = sum(i['dim'] == degree and Fraction(i['birth']) <= a and
                                           (i['death'] is None or b < Fraction(i['death']))
                                           for i in result['intervals'])
                            self.assertEqual(actual, expected, (path.name, result['name'], degree, str(a), str(b)))
                            count += 1
        self.assertGreater(count, 500)

    def test_new_rational_parameter_samples_have_correct_rank_maps(self):
        for path in sorted((ROOT / 'certificates').glob('*.json')):
            c = json.loads(path.read_text())
            if c['family'] is None:
                continue
            lo, hi = map(Fraction, c['family']['range'])
            affine = [tuple(map(Fraction, pair)) for pair in c['family']['affine']]
            for numerator in range(14):
                t = lo + (hi - lo) * Fraction(numerator, 13)
                values = [a + b * t for a, b in affine]
                result = p.persistence(c['complex'], values, 'test')
                for a in sorted(set(values)):
                    for degree in range(3):
                        expected = sum(i['dim'] == degree and Fraction(i['birth']) <= a and
                                       (i['death'] is None or a < Fraction(i['death'])) for i in result['intervals'])
                        self.assertEqual(independent_rank_invariant(c['complex'], values, degree, a, a), expected)

    def test_field_alternatives_on_random_exact_linear_systems(self):
        rng = random.Random(8211)
        for _ in range(80):
            m, n = rng.randrange(7), rng.randrange(7)
            matrix = [[rng.randrange(-4, 5) for _ in range(n)] for _ in range(m)]
            z = [rng.randrange(-3, 4) for _ in range(m)]
            for field in ('F2', 'Q'):
                out = p.field_alternative(matrix, z, field, n)
                convert = Fraction if field == 'Q' else int
                mod = (lambda x: x) if field == 'Q' else (lambda x: x % 2)
                if out['kind'] == 'bound':
                    x = [convert(x) for x in out['chain']]
                    self.assertEqual([mod(x) for x in p.mv(matrix, x)], [mod(x) for x in z])
                else:
                    alpha = [convert(x) for x in out['alpha']]
                    self.assertTrue(all(mod(sum(alpha[i] * matrix[i][j] for i in range(m))) == 0 for j in range(n)))
                    self.assertEqual(mod(sum(a * b for a, b in zip(alpha, z))), 1)

    def test_known_integer_invariant_factors(self):
        examples = [([[2, 0], [0, 4]], [2, 4]), ([[4, 0], [0, 6]], [2, 12]),
                    ([[6, 0, 0], [0, 10, 0], [0, 0, 15]], [1, 30, 30]),
                    ([[0, 0, 0]], []), ([], [])]
        for matrix, diagonal in examples:
            s = p.smith(matrix)
            self.assertEqual([s['D'][i][i] for i in range(s['rank'])], diagonal)

    def test_arbitrary_vertex_relabeling_preserves_homology(self):
        rng = random.Random(8212)
        for path in sorted((ROOT / 'inputs').glob('*.json')):
            original = json.loads(path.read_text())
            before = p.synthesize(original)
            ids = before['complex']['vertices'][:]
            shuffled = ids[:]
            rng.shuffle(shuffled)
            renaming = {a: 17 + 7 * b for a, b in zip(ids, shuffled)}
            def simplex(s):
                return [renaming[v] for v in s]
            data = copy.deepcopy(original)
            data.pop('positions', None)
            data['facets'] = [simplex(s) for s in data['facets']]
            for q in data.get('queries', []):
                q['chain'] = [[simplex(e), coeff] for e, coeff in q['chain']]
            for q in data.get('field_queries', []):
                q['chain'] = [[simplex(e), coeff] for e, coeff in q['chain']]
            for fil in data['filtrations']:
                fil['values'] = [[simplex(s), value] for s, value in fil.get('values', [])]
            if data.get('family'):
                data['family']['affine'] = [[simplex(s), a, b] for s, a, b in data['family'].get('affine', [])]
            if data.get('cover'):
                for side in ('A', 'B'):
                    data['cover'][side] = [simplex(s) for s in data['cover'][side]]
            after = p.synthesize(data)
            self.assertEqual(after['homology'], before['homology'])

    def test_affine_wall_is_exact_rational_not_float_tolerance(self):
        x = {'schema': 'q82-input-v1', 'id': 'rational-wall', 'title': 'Rational wall',
             'facets': [[0, 1, 2]], 'queries': [], 'filtrations': [
                 {'name': 'f', 'default_by_dimension': ['0', '2', '3'], 'values': []}],
             'family': {'range': ['0', '1/3'],
                        'default_by_dimension': [['-1', '0'], ['2', '0'], ['3', '0']],
                        'affine': [[[0], '0', '1'], [[1], '1/3', '-1']]}}
        c = p.synthesize(x)
        self.assertEqual(c['family']['walls'], ['1/6'])
        self.assertEqual([s['t'] for s in c['family']['samples']], ['0', '1/12', '1/6', '1/4', '1/3'])

    def test_sphere_has_infinite_second_homology_bar(self):
        x = {'schema': 'q82-input-v1', 'id': 'sphere', 'title': 'Tetrahedron boundary',
             'facets': [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]], 'queries': [],
             'filtrations': [{'name': 'f', 'default_by_dimension': ['0', '1', '2'], 'values': []}]}
        c = p.synthesize(x)
        self.assertEqual(c['homology']['betti_Q'], [1, 0, 1])
        bars = [i for i in c['persistence'][0]['intervals'] if i['dim'] == 2]
        self.assertEqual(len(bars), 1)
        self.assertIsNone(bars[0]['death'])
        self.assertEqual(len(bars[0]['cycle']), 4)

    def test_elder_component_representative_changes_at_same_wall(self):
        c = json.loads((ROOT / 'certificates' / 'swap.json').read_text())
        indices = {tuple(s): i for i, s in enumerate(c['complex']['simplices'])}
        expected = {'family:-1/4': [indices[(0,)], indices[(5,)]],
                    'family:1/4': [indices[(0,)], indices[(6,)]]}
        for fil in c['persistence']:
            if fil['name'] in expected:
                bar = next(i for i in fil['intervals'] if i['dim'] == 0 and i['death'] == '5')
                self.assertEqual(bar['cycle'], sorted(expected[fil['name']]))


if __name__ == '__main__':
    unittest.main(verbosity=2)
