"""Behavioral tests for the exact standalone tools; no third-party dependencies."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent


def command(name, data):
    return subprocess.run([sys.executable, '-I', str(ROOT / name)],
                          input=json.dumps(data), text=True, capture_output=True)


def packet(instance, target, certificate):
    return {'schema': 'q92.certificate/1', 'instance': instance,
            'target': target, 'certificate': certificate}


def midpoint():
    return {'type': 'algebra', 'size': 3,
            'op': [[(2*a+2*b) % 3 for b in range(3)] for a in range(3)]}


class ExactContract(unittest.TestCase):
    def solve(self, instance, target, expected):
        request = {'schema': 'q92.request/1', 'instance': instance, 'target': target}
        solved = command('engine.py', request)
        self.assertEqual(solved.returncode, 0, solved.stderr + solved.stdout)
        data = json.loads(solved.stdout)
        checked = command('checker.py', data)
        self.assertEqual(checked.returncode, 0, checked.stderr + checked.stdout)
        result = json.loads(checked.stdout)
        self.assertEqual(result['status'], expected)
        return data, result

    def test_unrestricted_rational_midpoint_has_exhaustive_negative_certificate(self):
        data, _ = self.solve(midpoint(), {'primitive': 'scalar_affine', 'field': 'Q',
                                         'coefficients': None}, 'impossible')
        self.assertEqual(data['certificate']['kind'], 'scalar_exhaustion')
        self.assertEqual(len(data['certificate']['branches']), 5)

    def test_rectangular_band_separates_scalar_from_commuting_matrix(self):
        instance = {'type': 'algebra', 'size': 4,
                    'op': [[2*(a//2)+(b%2) for b in range(4)] for a in range(4)]}
        self.solve(instance, {'primitive': 'scalar_affine', 'field': 'Q',
                              'coefficients': None}, 'impossible')
        self.solve(instance, {'primitive': 'matrix_affine', 'field': 'Q',
                              'commuting': True}, 'realizable')

    def test_noncommuting_matrix_has_nonmedial_finite_realization(self):
        vectors = [(0,0), (0,1), (1,0), (1,1)]
        def op(x, y):
            return ((x[0]+x[1]+y[0])%2, (x[1]+y[0]+y[1])%2)
        instance = {'type': 'algebra', 'size': 4,
                    'op': [[vectors.index(op(a,b)) for b in vectors] for a in vectors]}
        self.solve(instance, {'primitive': 'matrix_affine', 'field': 2,
                              'commuting': False}, 'realizable')
        self.solve(instance, {'primitive': 'matrix_affine', 'field': 2,
                              'commuting': True}, 'impossible')

    def test_matrix_collapse_for_nonabelian_group(self):
        from itertools import permutations
        group = list(permutations(range(3)))
        instance = {'type': 'algebra', 'size': 6, 'op': [
            [group.index(tuple(a[b[i]] for i in range(3))) for b in group] for a in group]}
        data, _ = self.solve(instance, {'primitive': 'matrix_affine', 'field': 3,
                                       'commuting': False}, 'impossible')
        self.assertEqual(data['certificate']['kind'], 'matrix_collapse')

    def test_boolean_lattice_minimum_dimension(self):
        instance = {'type': 'lattice', 'size': 8,
                    'meet': [[a&b for b in range(8)] for a in range(8)],
                    'join': [[a|b for b in range(8)] for a in range(8)]}
        _, checked = self.solve(instance, {'primitive': 'minmax', 'field': 'Q'}, 'realizable')
        self.assertEqual(checked['minimum_dimension'], 3)

    def test_point_reflection_characteristic_boundary(self):
        self.solve(midpoint(), {'primitive': 'point_reflection', 'field': 3}, 'realizable')
        self.solve(midpoint(), {'primitive': 'point_reflection', 'field': 'Q'}, 'impossible')

    def test_point_reflection_wrong_finite_characteristic(self):
        self.solve(midpoint(), {'primitive': 'point_reflection', 'field': 5}, 'impossible')

    def test_finite_projective_exhaustion(self):
        from itertools import combinations
        instance = {'type': 'incidence', 'size': 4,
                    'collinear': [list(t) for t in combinations(range(4),3)]}
        data, _ = self.solve(instance, {'primitive': 'incidence', 'field': 2}, 'impossible')
        self.assertEqual(data['certificate']['kind'], 'finite_projective_exhaustion')

    def test_fano_characteristic_boundary(self):
        from itertools import combinations
        bits = [4,2,1,6,5,3,7]
        instance = {'type': 'incidence', 'size': 7, 'collinear': [list(t)
                    for t in combinations(range(7),3) if bits[t[0]]^bits[t[1]]^bits[t[2]] == 0]}
        self.solve(instance, {'primitive': 'incidence', 'field': 2}, 'realizable')
        self.solve(instance, {'primitive': 'incidence', 'field': 'Q'}, 'impossible')

    def test_all_two_element_matrix_tables_against_direct_coordinates(self):
        from itertools import product
        for field in ('Q', 2):
            for bits in product(range(2), repeat=4):
                instance = {'type': 'algebra', 'size': 2,
                            'op': [list(bits[:2]), list(bits[2:])]}
                residual = bits[3] - bits[2] - bits[1] + bits[0]
                possible = residual == 0 if field == 'Q' else residual % field == 0
                _, checked = self.solve(instance, {'primitive': 'matrix_affine',
                    'field': field, 'commuting': False}, 'realizable' if possible else 'impossible')
                if possible:
                    self.assertEqual(checked['dimension'], 1)

    def test_chain_antichain_certificates_for_all_forward_four_point_posets(self):
        from itertools import combinations
        edges = list(combinations(range(4), 2))
        seen = set()
        for edge_mask in range(1 << len(edges)):
            leq = [[a == b for b in range(4)] for a in range(4)]
            for k, (a,b) in enumerate(edges):
                if edge_mask & (1 << k):
                    leq[a][b] = True
            for k in range(4):
                for a in range(4):
                    for b in range(4):
                        leq[a][b] = leq[a][b] or (leq[a][k] and leq[k][b])
            key = tuple(tuple(row) for row in leq)
            if key in seen:
                continue
            seen.add(key)
            ideals = [mask for mask in range(16) if all(
                not (mask & (1 << b)) or not leq[a][b] or (mask & (1 << a))
                for a in range(4) for b in range(4))]
            instance = {'type':'lattice', 'size':len(ideals),
                'meet':[[ideals.index(a&b) for b in ideals] for a in ideals],
                'join':[[ideals.index(a|b) for b in ideals] for a in ideals]}
            width = max(mask.bit_count() for mask in range(16) if all(
                not ((mask & (1 << a)) and (mask & (1 << b)))
                or (not leq[a][b] and not leq[b][a])
                for a,b in combinations(range(4),2)))
            _, checked = self.solve(instance, {'primitive':'minmax','field':'Q'}, 'realizable')
            self.assertEqual(checked['minimum_dimension'], width)
        self.assertEqual(len(seen), 40)

    def test_unknown_is_not_a_certificate(self):
        instance = {'type':'incidence','size':5,'collinear':[]}
        solved = command('engine.py', {'schema':'q92.request/1','instance':instance,
                                      'target':{'primitive':'incidence','field':'Q'}})
        self.assertEqual(solved.returncode, 0, solved.stderr)
        result = json.loads(solved.stdout)
        self.assertEqual(result.get('status'), 'unknown')
        checked = command('checker.py', result)
        self.assertNotEqual(checked.returncode, 0)
        self.assertFalse(json.loads(checked.stdout)['accepted'])

    def test_exact_rational_values_beyond_default_decimal_parser_limit(self):
        huge = '1' * 5000
        instance = {'type':'algebra','size':1,'op':[[0]]}
        data = packet(instance, {'primitive':'scalar_affine','field':'Q','coefficients':[0,0]},
            {'kind':'realization','coordinates':[[huge]],
             'parameters':{'alpha':0,'beta':0,'c':[huge]}})
        checked = command('checker.py', data)
        self.assertEqual(checked.returncode, 0, checked.stderr+checked.stdout)
        self.solve(instance, {'primitive':'scalar_affine','field':'Q',
                              'coefficients':[huge,0]}, 'realizable')

    def test_modular_midpoint_verified_without_lookup_parameters(self):
        data = packet(midpoint(), {'primitive': 'scalar_affine', 'field': 3,
                      'coefficients': [2, 2]},
                      {'kind': 'realization', 'coordinates': [[0], [1], [2]],
                       'parameters': {'alpha': 2, 'beta': 2, 'c': [0]}})
        result = command('checker.py', data)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(json.loads(result.stdout)['status'], 'realizable')

    def test_fixed_scalar_solver_preserves_injectivity(self):
        request = {'schema': 'q92.request/1', 'instance': midpoint(),
                   'target': {'primitive': 'scalar_affine', 'field': 3,
                              'coefficients': [2, 2]}}
        solved = command('engine.py', request)
        self.assertEqual(solved.returncode, 0, solved.stderr + solved.stdout)
        checked = command('checker.py', json.loads(solved.stdout))
        self.assertEqual(checked.returncode, 0, checked.stderr + checked.stdout)
        self.assertEqual(json.loads(checked.stdout)['status'], 'realizable')

    def test_rational_midpoint_is_impossible_all_dimensions(self):
        request = {'schema': 'q92.request/1', 'instance': midpoint(),
                   'target': {'primitive': 'scalar_affine', 'field': 'Q',
                              'coefficients': ['1/2', '1/2']}}
        solved = command('engine.py', request)
        self.assertEqual(solved.returncode, 0, solved.stderr + solved.stdout)
        checked = command('checker.py', json.loads(solved.stdout))
        self.assertEqual(checked.returncode, 0, checked.stderr + checked.stdout)
        self.assertEqual(json.loads(checked.stdout)['status'], 'impossible')


if __name__ == '__main__':
    unittest.main(verbosity=2)
