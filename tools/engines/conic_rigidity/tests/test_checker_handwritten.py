"""Independent handwritten checker fixtures; no synthesizer import."""
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest


CHECKER = pathlib.Path(__file__).resolve().parents[1] / 'checker.py'


def factor(diagonal, lower=None, perm=None):
    n = len(diagonal)
    return {
        'perm': list(range(n)) if perm is None else perm,
        'L': [[str(int(i == j)) for j in range(n)] for i in range(n)] if lower is None else lower,
        'blocks': [[[str(x)]] for x in diagonal],
        'inertia': [sum(x > 0 for x in diagonal), sum(x < 0 for x in diagonal), sum(x == 0 for x in diagonal)],
    }


def edm_two():
    return {'id': 'two', 'kind': 'edm', 'input': {'D': [[0, 4], [4, 0]], 'target_dimension': 0},
            'certificate': {'gram': [['1', '-1'], ['-1', '1']],
                            'factor': factor([1, 0], [['1', '0'], ['-1', '1']]),
                            'kernel': [['1', '1']], 'rank': 1, 'euclidean': True,
                            'min_dimension': 1, 'cayley_menger': '8',
                            'embedding': {'W': [['1'], ['-1']], 'radicands': ['1']}}}


def edm_negative():
    return {'id': 'negative', 'kind': 'edm', 'input': {'D': [[0, 1, 9], [1, 0, 1], [9, 1, 0]]},
            'certificate': {'gram': [['19/9', '5/18', '-43/18'], ['5/18', '-5/9', '5/18'], ['-43/18', '5/18', '19/9']],
                            'factor': {'perm': [0, 1, 2], 'L': [['1', '0', '0'], ['5/38', '1', '0'], ['-43/38', '-1', '1']],
                                       'blocks': [[['19/9']], [['-45/76']], [['0']]], 'inertia': [1, 1, 1]},
                            'kernel': [['1', '1', '1']], 'rank': 2, 'euclidean': False,
                            'min_dimension': None, 'cayley_menger': '45', 'negative_vector': ['1', '-2', '1']}}


def lmi_strict():
    return {'id': 'strict', 'kind': 'lmi', 'input': {'A': [[[1, 0], [0, 1]], [[0, 1], [1, 0]]], 'point': [0]},
            'certificate': {'status': 'strict', 'point': ['0'], 'matrix': [['1', '0'], ['0', '1']],
                            'factor': factor([1, 1]), 'kernel': []}}


def lmi_weak():
    curve = {'x': [{'2': '1'}], 'factor': [[{'-1': '1'}], [{'1': '1'}]]}
    return {'id': 'weak', 'kind': 'lmi', 'input': {'A': [[[0, 1], [1, 0]], [[0, 0], [0, 1]]], 'curve': copy.deepcopy(curve)},
            'certificate': {'status': 'weak', 'B': [[['1', '0'], ['0', '0']], [['0', '1'], ['1', '0']]],
                            'b': ['0', '2'], 'steps': [{'y': ['1', '0'], 'Y': [['1', '0'], ['0', '0']],
                                                       'factor': factor([1, 0]), 'V': [['0'], ['1']]}],
                            'final': {'y': ['0', '-1'], 'Y': [['0']], 'factor': factor([0])}, 'curve': curve}}


def lmi_zero_face():
    return {'id': 'zero-face', 'kind': 'lmi', 'input': {'A': [[[1, 0], [0, -1]]]},
            'certificate': {'status': 'infeasible', 'B': [[['1', '0'], ['0', '0']], [['0', '1'], ['1', '0']], [['0', '0'], ['0', '1']]],
                            'b': ['1', '0', '-1'], 'steps': [{'y': ['1', '0', '1'], 'Y': [['1', '0'], ['0', '1']],
                                                            'factor': factor([1, 1]), 'V': [[], []]}],
                            'final': {'y': ['-1', '0', '0'], 'Y': [], 'factor': factor([])}}}


def framework(points, edges, rank, flexes, left, laman, conic):
    n = len(points)
    rows = []
    for i, j in edges:
        row = [0] * (2 * n)
        for a in range(2):
            row[2 * i + a] = points[i][a] - points[j][a]
            row[2 * j + a] = -row[2 * i + a]
        rows.append([str(x) for x in row])
    trivial = [[str(int(a == axis)) for unused in points for a in range(2)] for axis in range(2)]
    trivial.append([str(z) for x, y in points for z in (-y, x)])
    return {'id': 'framework', 'kind': 'rigidity', 'input': {'points': points, 'edges': edges},
            'certificate': {'R': rows, 'rank': rank, 'right_kernel': trivial + flexes, 'left_kernel': left,
                            'trivial': trivial, 'flexes': flexes, 'affine_rank': 2, 'conic_rank': conic, 'laman': laman}}


def triangle():
    return framework([[0, 0], [1, 0], [0, 1]], [[0, 1], [0, 2], [1, 2]], 3, [], [], True, 3)


def square():
    return framework([[0, 0], [1, 0], [1, 1], [0, 1]], [[0, 1], [0, 3], [1, 2], [2, 3]],
                     4, [['1', '1', '1', '-1', '-1', '-1', '-1', '1']], [], False, 2)


def kfour(sign=1):
    weights = [sign * x for x in [1, -1, 1, 1, -1, 1]]
    c = framework([[0, 0], [1, 0], [1, 1], [0, 1]], [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]],
                  5, [], [[str(x) for x in weights]], False, 3)
    v = [1, -1, 1, -1]
    c['input']['stress_weights'] = weights
    c['certificate']['stress'] = {'weights': [str(x) for x in weights],
                                  'omega': [[str(sign * a * b) for b in v] for a in v],
                                  'factor': factor([sign, 0, 0, 0], [['1', '0', '0', '0'], ['-1', '1', '0', '0'], ['1', '0', '1', '0'], ['-1', '0', '0', '1']]),
                                  'kernel': [['1', '1', '1', '1'], ['0', '1', '1', '0'], ['0', '0', '1', '1']],
                                  'charpoly': ['1', str(-4 * sign), '0', '0', '0'], 'universal': sign > 0}
    return c


class CheckerTests(unittest.TestCase):
    def run_bundle(self, cases, raw=None):
        with tempfile.TemporaryDirectory() as temp:
            source = pathlib.Path(temp) / 'bundle.json'
            source.write_text(json.dumps({'schema': 'q86-v1', 'cases': cases}) if raw is None else raw)
            result = subprocess.run([sys.executable, '-I', str(CHECKER), str(source)], capture_output=True, text=True)
        self.assertTrue(result.stdout.strip(), 'standalone checker must produce JSON, stderr=' + result.stderr)
        try:
            output = json.loads(result.stdout)
        except ValueError as e:
            self.fail('checker emitted invalid JSON: ' + str(e))
        self.assertEqual(output['ok'], result.returncode == 0)
        return output

    def accept(self, case):
        output = self.run_bundle([case])
        self.assertTrue(output['ok'], output)
        return output['cases'][0]

    def reject(self, case):
        output = self.run_bundle([case])
        self.assertFalse(output['ok'], output)
        self.assertTrue(output['error'])

    def test_edm_rank_and_cayley(self):
        summary = self.accept(edm_two())
        self.assertEqual((summary['rank'], summary['cayley_menger']), (1, '8'))

    def test_negative_edm(self):
        summary = self.accept(edm_negative())
        self.assertEqual(summary['inertia'], [1, 1, 1])
        self.assertIsNone(summary['min_dimension'])

    def test_strict_lmi(self):
        self.assertEqual(self.accept(lmi_strict())['face_dimensions'], [2])

    def test_weak_lmi_symbolic_curve(self):
        self.assertEqual(self.accept(lmi_weak())['face_dimensions'], [2, 1])

    def test_zero_dimensional_terminal_face(self):
        self.assertEqual(self.accept(lmi_zero_face())['face_dimensions'], [2, 0])

    def test_triangle(self):
        self.assertEqual(self.accept(triangle())['flex_dimension'], 0)

    def test_square_flex(self):
        self.assertEqual(self.accept(square())['flex_dimension'], 1)

    def test_psd_stress_charpoly_distinct_from_pivots(self):
        summary = self.accept(kfour())
        self.assertEqual(summary['stress_charpoly'], ['1', '-4', '0', '0', '0'])
        self.assertTrue(summary['universal'])

    def test_negative_stress_reported_without_universal_claim(self):
        summary = self.accept(kfour(-1))
        self.assertEqual(summary['stress_inertia'], [0, 1, 3])
        self.assertFalse(summary['universal'])

    def test_psd_two_by_two_block(self):
        case = lmi_strict()
        case['input'] = {'A': [[[2, 1], [1, 2]]]}
        case['certificate'].update(point=[], matrix=[['2', '1'], ['1', '2']],
                                   factor={'perm': [0, 1], 'L': [['1', '0'], ['0', '1']],
                                           'blocks': [[['2', '1'], ['1', '2']]], 'inertia': [2, 0, 0]})
        self.accept(case)

    def test_singular_two_by_two_block(self):
        case = lmi_strict()
        case['input'] = {'A': [[[1, 1], [1, 1]]]}
        case['certificate'].update(status='boundary', point=[], matrix=[['1', '1'], ['1', '1']], kernel=[['1', '-1']],
                                   factor={'perm': [0, 1], 'L': [['1', '0'], ['0', '1']],
                                           'blocks': [[['1', '1'], ['1', '1']]], 'inertia': [1, 0, 1]})
        self.accept(case)

    def test_nonidentity_permutation(self):
        case = lmi_strict()
        case['input'] = {'A': [[[1, 0], [0, 2]]]}
        case['certificate'].update(point=[], matrix=[['1', '0'], ['0', '2']], factor=factor([2, 1], perm=[1, 0]))
        self.accept(case)

    def test_reject_indefinite_two_by_two_block(self):
        case = lmi_strict()
        case['input'] = {'A': [[[0, 1], [1, 0]]]}
        case['certificate'].update(point=[], matrix=[['0', '1'], ['1', '0']],
                                   factor={'perm': [0, 1], 'L': [['1', '0'], ['0', '1']],
                                           'blocks': [[['0', '1'], ['1', '0']]], 'inertia': [1, 1, 0]})
        self.reject(case)

    def test_three_dimensional_tetrahedron(self):
        points = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]]
        edges = [[i, j] for i in range(4) for j in range(i + 1, 4)]
        rows = []
        for i, j in edges:
            row = [0] * 12
            for a in range(3):
                row[3 * i + a] = points[i][a] - points[j][a]
                row[3 * j + a] = -row[3 * i + a]
            rows.append([str(x) for x in row])
        trivial = [[str(int(a == axis)) for p in points for a in range(3)] for axis in range(3)]
        for a, b in [(0, 1), (0, 2), (1, 2)]:
            trivial.append([str(-p[b] if c == a else p[a] if c == b else 0) for p in points for c in range(3)])
        case = {'id': 'tetrahedron', 'kind': 'rigidity', 'input': {'points': points, 'edges': edges},
                'certificate': {'R': rows, 'rank': 6, 'right_kernel': trivial, 'left_kernel': [], 'trivial': trivial,
                                'flexes': [], 'affine_rank': 3, 'conic_rank': 6, 'laman': None}}
        summary = self.accept(case)
        self.assertEqual(summary['rank'], 6)
        self.assertIsNone(summary['laman'])

    def test_edgeless_framework_empty_matrix_dimensions(self):
        case = triangle()
        case['input']['edges'] = []
        case['certificate'].update(R=[], rank=0, right_kernel=[[str(int(i == j)) for i in range(6)] for j in range(6)],
                                   flexes=[['-1', '0', '1', '0', '0', '0'], ['-1', '-1', '0', '1', '1', '0'], ['0', '-1', '0', '0', '0', '1']],
                                   conic_rank=0, laman=False)
        self.assertEqual(self.accept(case)['flex_dimension'], 3)

    def test_alternate_certifies_distinct_nonedge_distance(self):
        case = framework([[0, 0], [2, 0], [0, 1], [2, 1]], [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3]], 5, [], [], True, 3)
        case['input']['alternate'] = [[0, 0], [2, 0], [0, 1], [2, -1]]
        case['certificate']['alternate'] = [[str(x) for x in p] for p in case['input']['alternate']]
        self.accept(case)

    def test_reject_forged_gram(self):
        case = edm_two(); case['certificate']['gram'][0][0] = '2'; self.reject(case)

    def test_reject_forged_factor(self):
        case = edm_two(); case['certificate']['factor']['L'][1][0] = '1'; self.reject(case)

    def test_reject_forged_factor_permutation(self):
        case = edm_two(); case['certificate']['factor']['perm'] = [0, 0]; self.reject(case)

    def test_reject_forged_factor_inertia(self):
        case = edm_negative(); case['certificate']['factor']['inertia'] = [2, 0, 1]; self.reject(case)

    def test_reject_nonnegative_obstruction(self):
        case = edm_negative(); case['certificate']['negative_vector'] = ['1', '0', '-1']; self.reject(case)

    def test_reject_noncentered_obstruction(self):
        case = edm_negative(); case['certificate']['negative_vector'] = ['0', '-2', '0']; self.reject(case)

    def test_reject_incomplete_kernel(self):
        case = edm_two(); case['certificate']['kernel'] = []; self.reject(case)

    def test_reject_wrong_embedding(self):
        case = edm_two(); case['certificate']['embedding']['radicands'] = ['2']; self.reject(case)

    def test_reject_wrong_cayley(self):
        case = edm_two(); case['certificate']['cayley_menger'] = '-8'; self.reject(case)

    def test_reject_wrong_min_dimension(self):
        case = edm_two(); case['certificate']['min_dimension'] = 2; self.reject(case)

    def test_reject_fake_one_step_dual(self):
        case = lmi_weak(); case['certificate']['steps'] = []; case['certificate']['status'] = 'strong'; self.reject(case)

    def test_reject_bad_facial_annihilation(self):
        case = lmi_weak(); case['certificate']['steps'][0]['y'] = ['1', '1']; self.reject(case)

    def test_reject_wrong_facial_kernel(self):
        case = lmi_weak(); case['certificate']['steps'][0]['V'] = [['1'], ['0']]; self.reject(case)

    def test_reject_wrong_annihilator_basis(self):
        case = lmi_weak(); case['certificate']['B'][0][1][1] = '1'; self.reject(case)

    def test_reject_incomplete_annihilator_basis(self):
        case = lmi_weak(); case['certificate']['B'].pop(); self.reject(case)

    def test_reject_curve_constant_error(self):
        case = lmi_weak(); case['certificate']['curve']['x'] = [{'2': '1', '0': '1'}]; case['input'].pop('curve'); self.reject(case)

    def test_reject_curve_positive_error(self):
        case = lmi_weak(); case['certificate']['curve']['x'] = [{'3': '1'}]; case['input'].pop('curve'); self.reject(case)

    def test_reject_fake_rigidity_rank(self):
        case = square(); case['certificate']['rank'] = 5; self.reject(case)

    def test_reject_missing_flex(self):
        case = square(); case['certificate']['flexes'] = []; self.reject(case)

    def test_reject_fake_trivial_space(self):
        case = square(); case['certificate']['trivial'][0] = case['certificate']['flexes'][0]; self.reject(case)

    def test_reject_wrong_laman(self):
        case = triangle(); case['certificate']['laman'] = False; self.reject(case)

    def test_reject_wrong_conic_rank(self):
        case = square(); case['certificate']['conic_rank'] = 3; self.reject(case)

    def test_reject_wrong_stress_charpoly(self):
        case = kfour(); case['certificate']['stress']['charpoly'][1] = '-1'; self.reject(case)

    def test_reject_negative_stress_universal_claim(self):
        case = kfour(-1); case['certificate']['stress']['universal'] = True; self.reject(case)

    def test_reject_wrong_stress_corank(self):
        case = kfour(); case['input']['stress_weights'] = [0] * 6
        case['certificate']['stress'] = {'weights': ['0'] * 6, 'omega': [['0'] * 4 for _ in range(4)],
                                        'factor': factor([0] * 4), 'kernel': [[str(int(i == j)) for i in range(4)] for j in range(4)],
                                        'charpoly': ['1', '0', '0', '0', '0'], 'universal': True}
        self.reject(case)

    def test_reject_duplicate_points(self):
        case = triangle(); case['input']['points'][2] = [1, 0]; self.reject(case)

    def test_reject_nonfull_affine_span(self):
        case = triangle(); case['input']['points'][2] = [2, 0]; self.reject(case)

    def test_reject_bool_scalar(self):
        case = edm_two(); case['input']['D'][0][1] = True; self.reject(case)

    def test_reject_float_scalar(self):
        case = edm_two(); case['input']['D'][0][1] = 4.0; self.reject(case)

    def test_reject_bool_rank(self):
        case = edm_two(); case['certificate']['rank'] = True; self.reject(case)

    def test_reject_ragged_matrix(self):
        case = edm_two(); case['certificate']['gram'][0].pop(); self.reject(case)

    def test_reject_duplicate_json_keys(self):
        result = self.run_bundle([], '{"schema":"q86-v1","schema":"q86-v1","cases":[]}')
        self.assertFalse(result['ok'])


if __name__ == '__main__':
    unittest.main()
