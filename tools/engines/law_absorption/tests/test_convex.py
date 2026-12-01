import importlib.util
import os
import pathlib
import unittest

PATH = pathlib.Path(os.environ.get('Q67_VERIFIER_PATH', pathlib.Path(__file__).with_name('convex_code.py')))
if not PATH.exists():
    PATH = pathlib.Path(__file__).resolve().parents[1] / 'Q67-verifier.py'
if PATH.exists():
    SPEC = importlib.util.spec_from_file_location('convex_code', PATH)
    MOD = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(MOD)
else:
    MOD = None


class ConvexTests(unittest.TestCase):
    def analyze(self, spec):
        self.assertIsNotNone(MOD, 'Exact convex analyzer is not implemented')
        return MOD.p_analyze(dict(kind='convex', **spec))

    def test_affine_dependence_distinguishes_means_and_distributions(self):
        r = self.analyze({'model':'affine_points','points':[[0],[1],[2]]})
        self.assertEqual(r['minimum_mean_dimension'], 1)
        self.assertEqual(r['minimum_distribution_dimension'], 2)
        self.assertFalse(r['distribution_readout_injective'])
        self.assertEqual(r['dependence']['same_mean'], ['1'])

    def test_binary_probability_simplex_requires_seven_dimensions(self):
        points = [[int(i == j) for j in range(8)] for i in range(8)]
        r = self.analyze({'model':'affine_points','points':points})
        self.assertEqual(r['minimum_mean_dimension'], 7)
        self.assertTrue(r['distribution_readout_injective'])

    def test_face_mixture_adds_incomplete_multivalued_assignment(self):
        r = self.analyze({'model':'faces','incidence':[[1,0],[0,1]]})
        self.assertEqual(r['new_signatures'], [[0,0]])
        self.assertEqual(r['minimum_dimension'], 1)
        self.assertTrue(r['right_inverse_verified'])

    def test_four_complement_faces_force_dimension_three(self):
        b = [[int(i != j) for j in range(4)] for i in range(4)]
        r = self.analyze({'model':'faces','incidence':b})
        self.assertEqual(r['minimum_dimension'], 3)

    def test_four_singleton_faces_fit_plane(self):
        b = [[int(i == j) for j in range(4)] for i in range(4)]
        r = self.analyze({'model':'faces','incidence':b})
        self.assertEqual(r['minimum_dimension'], 2)

    def test_wrong_slack_support_is_rejected(self):
        with self.assertRaises(ValueError):
            self.analyze({'model':'faces','incidence':[[1],[0]],'slack':[[1],[0]]})

    def test_xor_polymatroid_greedy_hull(self):
        r = self.analyze({'model':'polymatroid','values':[0,1,1,2,1,2,2,2]})
        self.assertTrue(r['submodular'])
        self.assertEqual(r['base_affine_dimension'], 2)
        self.assertEqual(r['greedy_vertices'], [['0','1','1'],['1','0','1'],['1','1','0']])
        self.assertTrue(r['support_recovered'])

    def test_polytope_inverse_recovers_xor_support_and_root_edges(self):
        points = [[1,1,0], [1,0,1], [0,1,1]]
        r = self.analyze({'model':'submodular_polytope','points':points})
        self.assertTrue(r['prefix_compatible'])
        self.assertTrue(r['edge_directions_are_roots'])
        self.assertTrue(r['canonical_base_equals_input_hull'])
        self.assertEqual(r['support_values'], ['0','1','1','2','1','2','2','2'])
        self.assertEqual(r['minimum_affine_dimension'], 2)
        self.assertEqual(len(r['edges']), 3)

    def test_submodular_support_values_do_not_certify_the_input_hull(self):
        r = self.analyze({'model':'submodular_polytope',
                          'points':[[0,0,4],[1,1,2]]})
        self.assertTrue(r['support_function_submodular'])
        self.assertFalse(r['prefix_compatible'])
        self.assertFalse(r['edge_directions_are_roots'])
        self.assertFalse(r['canonical_base_equals_input_hull'])
        self.assertEqual(r['edges'][0]['direction'], ['1','1','-2'])
        self.assertEqual(r['prefix_obstruction']['common_marked_indices'], [])

    def test_polytope_inverse_ignores_repeated_and_nonvertex_markings(self):
        r = self.analyze({'model':'submodular_polytope',
                          'points':[[0,1],[1,0],['1/2','1/2'],[1,0]]})
        self.assertTrue(r['prefix_compatible'])
        self.assertEqual(r['minimum_affine_dimension'], 1)
        self.assertEqual(len(r['edges']), 1)
        self.assertEqual(r['edges'][0]['marked_indices_on_edge'], [0,1,2])

    def test_polytope_inverse_has_zero_dimensional_and_total_sum_controls(self):
        point = self.analyze({'model':'submodular_polytope','points':[[1,1,1]]})
        self.assertTrue(point['prefix_compatible'])
        self.assertEqual(point['minimum_affine_dimension'], 0)
        self.assertEqual(point['edges'], [])
        empty = self.analyze({'model':'submodular_polytope','points':[[]]})
        self.assertTrue(empty['prefix_compatible'])
        self.assertEqual(empty['support_values'], ['0'])
        bad = self.analyze({'model':'submodular_polytope','points':[[0,0],[1,0]]})
        self.assertFalse(bad['constant_total'])
        self.assertEqual(bad['obstruction']['kind'], 'unequal_total_sum')

    def test_polytope_inverse_excludes_a_polygon_diagonal(self):
        points = [[1,0,1,0], [1,0,0,1], [0,1,1,0], [0,1,0,1]]
        r = self.analyze({'model':'submodular_polytope','points':points})
        self.assertTrue(r['prefix_compatible'])
        self.assertEqual(len(r['edges']), 4)
        self.assertEqual(len(r['nonedge_certificates']), 2)
        self.assertTrue(all(MOD.p_Q(c['farkas']['rhs']) < 0 for c in r['nonedge_certificates']))

    def test_supermodular_table_is_rejected_by_exact_witness(self):
        r = self.analyze({'model':'polymatroid','values':[0,1,1,3]})
        self.assertFalse(r['submodular'])
        self.assertEqual(r['submodularity_witness'], {'A':1,'B':2,'gap':'-1'})

    def test_xor_has_negative_venn_atom(self):
        r = self.analyze({'model':'entropy_three','probabilities':['1/4',0,0,'1/4',0,'1/4','1/4',0]})
        self.assertEqual(r['entropy_bits'], ['1','1','2','1','2','2','2'])
        self.assertEqual(r['venn_atoms_bits'], ['0','0','1','0','1','1','-1'])
        self.assertFalse(r['nonnegative_venn'])
        self.assertEqual(r['full_probability_dimension'], 7)

    def test_copy_has_positive_triple_atom(self):
        r = self.analyze({'model':'entropy_three','probabilities':['1/2',0,0,0,0,0,0,'1/2']})
        self.assertEqual(r['venn_atoms_bits'], ['0','0','0','0','0','0','1'])
        self.assertTrue(r['nonnegative_venn'])

    def test_non_dyadic_entropy_has_exact_logarithmic_form(self):
        r = self.analyze({'model':'entropy_three','probabilities':['1/3',0,0,0,0,0,0,'2/3']})
        self.assertIsNone(r['entropy_bits'])
        self.assertEqual(r['entropy_log2_primes'][0], {'2':'-2/3','3':'1'})
        self.assertTrue(r['nonnegative_venn'])

    def test_half_xor_is_shannon_but_not_entropic(self):
        r = self.analyze({'model':'entropy_ray','scale':'1/2'})
        self.assertTrue(r['shannon'])
        self.assertFalse(r['finite_valued_entropic'])
        self.assertFalse(r['binary_entropic'])

    def test_shannon_cone_decomposition_has_xor_ray(self):
        r = self.analyze({'model':'shannon_three','entropy':['1/2','1/2',1,'1/2',1,1,1]})
        self.assertTrue(r['cone_membership'])
        self.assertEqual(r['eight_ray_coefficients'], ['0','0','0','0','0','0','0','1/2'])
        self.assertEqual(r['cone_affine_dimension'], 7)

    def test_shannon_cone_rejects_negative_conditional_entropy(self):
        r = self.analyze({'model':'shannon_three','entropy':[1,1,2,1,2,2,1]})
        self.assertFalse(r['cone_membership'])

    def test_double_xor_needs_larger_than_binary_alphabets(self):
        r = self.analyze({'model':'entropy_ray','scale':2})
        self.assertTrue(r['finite_valued_entropic'])
        self.assertFalse(r['binary_entropic'])
        self.assertEqual(r['required_alphabet_size'], 4)

    def test_rational_polyhedron_produces_farkas_certificate(self):
        r = self.analyze({'model':'polyhedron','A':[[1],[-1]],'b':[0,-1]})
        self.assertFalse(r['feasible'])
        self.assertEqual(r['farkas']['multipliers'], ['1','1'])
        self.assertEqual(r['farkas']['rhs'], '-1')

    def test_rational_polyhedron_produces_exact_point(self):
        r = self.analyze({'model':'polyhedron','A':[[1],[-1]],'b':[2,-1]})
        self.assertTrue(r['feasible'])
        self.assertEqual(r['point'], ['1'])

    def test_empty_polyhedron_inequalities_preserve_declared_dimension(self):
        r = self.analyze({'model':'polyhedron','A':[],'b':[],'dimension':3})
        self.assertTrue(r['feasible'])
        self.assertEqual(r['point'], ['0','0','0'])
        r = self.analyze({'model':'polyhedron','A':[],'b':[],'dimension':0})
        self.assertEqual(r['point'], [])
        with self.assertRaises(ValueError):
            self.analyze({'model':'polyhedron','A':[],'b':[]})
        with self.assertRaises(ValueError):
            self.analyze({'model':'polyhedron','A':[[1]],'b':[0],'dimension':2})

    def test_invalid_probability_is_rejected(self):
        with self.assertRaises(ValueError):
            self.analyze({'model':'entropy_three','probabilities':[1,1,0,0,0,0,0,0]})

    def test_floating_point_specs_are_rejected(self):
        with self.assertRaises(ValueError):
            self.analyze({'model':'affine_points','points':[[0.1],[1]]})


if __name__ == '__main__':
    unittest.main()
