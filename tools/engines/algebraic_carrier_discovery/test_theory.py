"""Small exact witnesses for the scope corrections in PROOFS.md."""
from fractions import Fraction
import unittest


class ScopeTheorems(unittest.TestCase):
    def test_congruence_output_lower_bound(self):
        from theory_checks import meet_irreducible_count
        self.assertEqual(meet_irreducible_count(4), 7)
        self.assertEqual(meet_irreducible_count(64), 9223372036854775807)

    def test_complete_distance_table_real_rank(self):
        from theory_checks import euclidean_dimension
        self.assertEqual(euclidean_dimension([[0, 1, 1], [1, 0, 1], [1, 1, 0]]), 2)
        self.assertIsNone(euclidean_dimension([[0, 1, 9], [1, 0, 1], [9, 1, 0]]))

    def test_equilateral_rational_four_dimensions(self):
        from theory_checks import squared_distance
        points = [[0, 0, 0, 0], [1, 0, 0, 0], [Fraction(1, 2)]*4]
        self.assertEqual([squared_distance(points[i], points[j])
                          for i in range(3) for j in range(i)], [1, 1, 1])

    def test_r8_exact_nonlinear_reflections(self):
        from theory_checks import r8_reflection_witness, reflect
        points = r8_reflection_witness()
        for a in range(8):
            for b in range(8):
                self.assertEqual(reflect(points[a], points[b]), points[(2*b-a) % 8])

    def test_subdirect_coupling_witness(self):
        from theory_checks import coupled_counterexample
        witness = coupled_counterexample()
        self.assertFalse(witness['source_membership'])
        self.assertEqual(witness['projected_memberships'], [True, True])


if __name__ == '__main__':
    unittest.main()
