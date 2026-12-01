"""Behavioral specification for the independently synthesized exact states."""
import copy
import importlib.util
from fractions import Fraction as F
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load_core():
    path = ROOT / 'exact_core.py'
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location('q84_exact_core', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fan(n):
    return {'id': 'fan', 'title': 'Equilateral cone disk',
            'vertices': ['c'] + ['r' + str(i) for i in range(n)],
            'faces': [{'id': 'f' + str(i),
                       'vertices': ['c', 'r' + str(i), 'r' + str((i + 1) % n)],
                       'angles': ['1/3'] * 3} for i in range(n)],
            'loops': [{'id': 'around-c', 'kind': 'dual_boundary', 'vertices': ['c']}]}


def tetra():
    return {'id': 'tetra', 'title': 'Tetrahedron', 'vertices': list('abcd'),
            'faces': [{'id': 'f' + str(i), 'vertices': list(v), 'angles': ['1/3'] * 3}
                      for i, v in enumerate(['abc', 'adb', 'acd', 'bdc'])],
            'loops': [{'id': 'around-a', 'kind': 'dual_boundary', 'vertices': ['a']}]}


def torus(n=3):
    v = lambda i, j: 'v' + str(i % n) + '_' + str(j % n)
    f = lambda i, j: 'f' + str(i % n) + '_' + str(j % n)
    return {'id': 'torus', 'title': 'Square torus',
            'vertices': [v(i, j) for i in range(n) for j in range(n)],
            'faces': [{'id': f(i, j), 'vertices': [v(i, j), v(i+1, j), v(i+1, j+1), v(i, j+1)],
                       'angles': ['1/2'] * 4} for i in range(n) for j in range(n)],
            'loops': [{'id': 'around-v', 'kind': 'dual_boundary', 'vertices': [v(0, 0)]},
                      {'id': 'horizontal', 'kind': 'strip', 'faces': [f(i, 0) for i in range(n)] + [f(0, 0)]}]}


def affine(matrix, translation=None):
    return {'kind': 'affine', 'matrix': [[str(x) for x in row] for row in matrix],
            'translation': [str(x) for x in (translation if translation is not None else [0] * len(matrix))]}


def plane_map(steps):
    return {'id': 'phase', 'title': 'Phase polygon', 'dimension': 2, 'steps': steps,
            'iterations': 3, 'polygon': [['-1', '-1'], ['1', '-1'], ['1', '1'], ['-1', '1']],
            'target': [['0', '0'], ['1', '0'], ['1', '1'], ['0', '1']], 'pairs': []}


def kink():
    return {'kind': 'shear_q', 'knots': [['-1', '1'], ['0', '0'], ['1', '1']],
            'left_slope': '-1', 'right_slope': '1'}


def digon():
    return {'id': 'digon', 'title': 'Two distinct edge crossings', 'vertices': list('cabd'),
            'faces': [{'id': 'f', 'vertices': list('cab'), 'angles': ['1/3']*3},
                      {'id': 'g', 'vertices': list('cbda'), 'angles': ['1/2']*4}],
            'loops': [{'id': 'around-c', 'kind': 'dual_boundary', 'vertices': ['c']}]}


class ExactCoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = load_core()

    def setUp(self):
        self.assertIsNotNone(self.c, 'exact_core implementation is not present')

    def test_tetra_gauss_bonnet(self):
        r = self.c.analyze_mesh(tetra())
        self.assertEqual(r['counts'], {'V': 4, 'E': 6, 'F': 4, 'boundary_edges': 0, 'boundary_vertices': 0})
        self.assertEqual(r['gauss_bonnet'], {'sum': '4', 'target': '4'})
        self.assertEqual([v['defect'] for v in r['vertices']], ['1'] * 4)

    def test_tetra_transport_is_pi(self):
        r = self.c.analyze_mesh(tetra())['loops'][0]
        self.assertEqual(r['holonomy'], '1')
        self.assertEqual(r['curvature_sum'], '1')
        self.assertTrue(r['disk'])
        self.assertFalse(r['nonzero_homology'])

    def test_dual_boundary_preserves_distinct_parallel_dual_edges(self):
        r = self.c.analyze_mesh(digon())['loops'][0]
        self.assertEqual(r['faces'], ['f', 'g', 'f'])
        self.assertEqual([x['edge'] for x in r['crossings']], [['b', 'c'], ['a', 'c']])
        self.assertEqual(r['prefix_turns'], ['0', '5/3', '7/6'])
        self.assertEqual(r['holonomy'], '7/6')

    def test_face_only_strip_rejects_parallel_dual_ambiguity(self):
        m = digon()
        m['loops'] = [{'id': 'ambiguous', 'kind': 'strip', 'faces': ['f', 'g', 'f']}]
        with self.assertRaises(ValueError):
            self.c.analyze_mesh(m)

    def test_flat_cone_has_no_slit(self):
        v = self.c.analyze_mesh(fan(6))['vertices'][0]
        self.assertEqual((v['defect'], v['slit'], v['overlap'], v['flat']), ('0', '0', '0', True))

    def test_saddle_boundary_gauss_bonnet(self):
        r = self.c.analyze_mesh(fan(7))
        self.assertEqual(r['gauss_bonnet'], {'sum': '2', 'target': '2'})
        self.assertEqual(r['vertices'][0]['defect'], '-1/3')
        self.assertEqual(r['loops'][0]['holonomy'], '5/3')

    def test_integer_turn_holonomy_does_not_imply_flatness(self):
        r = self.c.analyze_mesh(fan(12))
        self.assertEqual(r['vertices'][0]['defect'], '-2')
        self.assertFalse(r['vertices'][0]['flat'])
        self.assertEqual(r['loops'][0]['holonomy'], '0')

    def test_flat_torus_all_defects_zero(self):
        r = self.c.analyze_mesh(torus())
        self.assertEqual(r['chi'], 0)
        self.assertTrue(all(v['defect'] == '0' for v in r['vertices']))

    def test_flat_torus_noncontractible_rotation_zero(self):
        r = self.c.analyze_mesh(torus())['loops'][1]
        self.assertEqual(r['holonomy'], '0')
        self.assertTrue(r['nonzero_homology'])

    def test_general_rational_triangle_metric(self):
        m = {'id': 'rational7', 'title': 'Rational angles', 'vertices': list('abc'),
             'faces': [{'id': 'f', 'vertices': list('abc'), 'angles': ['1/7', '2/7', '4/7']}], 'loops': []}
        r = self.c.analyze_mesh(m)
        self.assertEqual(r['metric'], {'compatible': True, 'cyclotomic_order': 28})
        self.assertEqual(r['gauss_bonnet']['sum'], '2')

    def test_inconsistent_edge_metric_rejected(self):
        m = tetra()
        m['faces'][0]['angles'] = ['1/2', '1/4', '1/4']
        with self.assertRaises(ValueError):
            self.c.analyze_mesh(m)

    def test_wrong_face_angle_sum_rejected(self):
        m = tetra()
        m['faces'][0]['angles'][0] = '1/2'
        with self.assertRaises(ValueError):
            self.c.analyze_mesh(m)

    def test_nonmanifold_edge_rejected(self):
        m = fan(6)
        m['vertices'].append('extra')
        m['faces'].append({'id': 'extra', 'vertices': ['c', 'r0', 'extra'], 'angles': ['1/3'] * 3})
        with self.assertRaises(ValueError):
            self.c.analyze_mesh(m)

    def test_wrong_orientation_rejected(self):
        m = tetra()
        m['faces'][0]['vertices'].reverse()
        with self.assertRaises(ValueError):
            self.c.analyze_mesh(m)

    def test_unused_vertex_rejected(self):
        m = tetra()
        m['vertices'].append('unused')
        with self.assertRaises(ValueError):
            self.c.analyze_mesh(m)

    def test_boundary_vertex_cannot_be_enclosed_dual_cell(self):
        m = fan(7)
        m['loops'][0]['vertices'] = ['r0']
        with self.assertRaises(ValueError):
            self.c.analyze_mesh(m)

    def test_disconnected_dual_region_rejected(self):
        m = torus(5)
        m['loops'] = [{'id': 'bad', 'kind': 'dual_boundary', 'vertices': ['v0_0', 'v2_2']}]
        with self.assertRaises(ValueError):
            self.c.analyze_mesh(m)

    def test_whole_closed_mesh_not_disk(self):
        m = tetra()
        m['loops'][0]['vertices'] = list('abcd')
        with self.assertRaises(ValueError):
            self.c.analyze_mesh(m)

    def test_cat_map_area_invariant(self):
        r = self.c.analyze_map(plane_map([affine([[2, 1], [1, 1]])]))
        self.assertEqual(r['areas'], ['4'] * 4)
        self.assertTrue(r['symplectic'])
        self.assertTrue(r['packing']['symplectic_embedding_obstructed'])

    def test_rational_rotation_preserves_exact_norm_and_area(self):
        r = self.c.analyze_map(plane_map([affine([['3/5', '-4/5'], ['4/5', '3/5']])]))
        self.assertEqual(r['polygons'][1][0], ['1/5', '-7/5'])
        self.assertEqual(r['areas'], ['4'] * 4)

    def test_dissipative_area_decays(self):
        r = self.c.analyze_map(plane_map([affine([[1, 0], [0, '1/2']])]))
        self.assertEqual(r['areas'], ['4', '2', '1', '1/2'])
        self.assertFalse(r['symplectic'])

    def test_translation_does_not_change_area(self):
        r = self.c.analyze_map(plane_map([affine([[1, 0], [0, 1]], ['2/7', '-3/11'])]))
        self.assertEqual(r['areas'], ['4'] * 4)

    def test_pl_shear_subdivides_crossing_edges(self):
        r = self.c.analyze_map(plane_map([kink()]))
        self.assertEqual(len(r['polygons'][1]), 6)
        self.assertEqual(r['areas'], ['4'] * 4)
        self.assertIn(['-1', '0'], r['polygons'][1])
        self.assertIsNone(r['matrix'])

    def test_mixed_word_recovers_symplecticity(self):
        r = self.c.analyze_map(plane_map([affine([[2, 0], [0, 1]]), kink(), affine([['1/2', 0], [0, 1]])]))
        self.assertTrue(r['symplectic'])
        self.assertFalse(r['steps'][0]['symplectic'])
        self.assertEqual(r['areas'], ['4'] * 4)

    def test_affine_word_recovers_symplecticity(self):
        r = self.c.analyze_map(plane_map([affine([[2, 0], [0, 1]]), affine([['1/2', 0], [0, 1]])]))
        self.assertTrue(r['symplectic'])
        self.assertEqual(r['matrix'], [['1', '0'], ['0', '1']])

    def test_orientation_reversal_retains_signed_area(self):
        r = self.c.analyze_map(plane_map([affine([[-1, 0], [0, 1]])]))
        self.assertEqual(r['areas'], ['4', '-4', '4', '-4'])
        self.assertFalse(r['volume_preserving'])

    def test_equal_target_area_is_no_obstruction_certificate(self):
        m = plane_map([affine([[1, 0], [0, 1]])])
        m['target'] = copy.deepcopy(m['polygon'])
        self.assertFalse(self.c.analyze_map(m)['packing']['symplectic_embedding_obstructed'])

    def test_4d_volume_does_not_imply_symplectic(self):
        m = {'id': 'volume4', 'title': 'Volume control', 'dimension': 4, 'iterations': 0,
             'steps': [affine([[2, 0, 0, 0], [0, 1, 0, 0], [0, 0, '1/2', 0], [0, 0, 0, 1]])],
             'polygon': None, 'target': None,
             'pairs': [{'u': ['1', '0', '0', '0'], 'v': ['0', '1', '0', '0']}]}
        r = self.c.analyze_map(m)
        self.assertEqual(r['determinant'], '1')
        self.assertTrue(r['volume_preserving'])
        self.assertFalse(r['symplectic'])
        self.assertEqual((r['pairings'][0]['before'], r['pairings'][0]['after']), ('1', '2'))

    def test_singular_matrix_rejected(self):
        with self.assertRaises(ValueError):
            self.c.analyze_map(plane_map([affine([[1, 0], [0, 0]])]))

    def test_bowtie_polygon_rejected(self):
        m = plane_map([affine([[1, 0], [0, 1]])])
        m['polygon'] = [['0', '0'], ['2', '2'], ['0', '2'], ['2', '0']]
        with self.assertRaises(ValueError):
            self.c.analyze_map(m)

    def test_noncanonical_rational_rejected(self):
        m = plane_map([affine([['2/2', 0], [0, 1]])])
        with self.assertRaises(ValueError):
            self.c.analyze_map(m)

    def test_float_rejected(self):
        m = plane_map([affine([[1, 0], [0, 1]])])
        m['steps'][0]['matrix'][0][0] = 1.0
        with self.assertRaises(ValueError):
            self.c.analyze_map(m)

    def test_boolean_iteration_rejected(self):
        m = plane_map([affine([[1, 0], [0, 1]])])
        m['iterations'] = True
        with self.assertRaises(ValueError):
            self.c.analyze_map(m)

    def test_evaluate_binds_canonical_source(self):
        s = {'schema': 'q84-input-v1', 'meshes': [tetra()], 'maps': []}
        r = self.c.evaluate(s)
        self.assertEqual(r['source'], s)
        self.assertEqual(len(r['input_sha256']), 64)
        self.assertEqual(r['schema'], 'q84-certificate-v1')

    def test_loop_record_type_rejected_as_value_error(self):
        m = tetra()
        m['loops'] = [None]
        with self.assertRaises(ValueError):
            self.c.analyze_mesh(m)

    def test_loop_missing_identifier_rejected_as_value_error(self):
        m = tetra()
        del m['loops'][0]['id']
        with self.assertRaises(ValueError):
            self.c.analyze_mesh(m)

    def test_unhashable_selected_vertex_rejected_as_value_error(self):
        m = tetra()
        m['loops'][0]['vertices'] = [['a']]
        with self.assertRaises(ValueError):
            self.c.analyze_mesh(m)


if __name__ == '__main__':
    unittest.main()
