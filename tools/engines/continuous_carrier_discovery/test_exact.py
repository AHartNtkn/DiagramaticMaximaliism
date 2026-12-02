"""Hand-derived exact-arithmetic regression tests."""
import unittest
from fractions import Fraction as Q

try:
    import exact
except ImportError:
    exact = None


class ExactArithmeticTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(exact, "exact arithmetic implementation is required")

    def test_sparse_polynomial_identity(self):
        x, y = exact.variables(2)
        self.assertEqual((x+y)**2 - x*x - 2*x*y - y*y, exact.Poly.zero(2))
        self.assertEqual(((x+y)**3).derivative(0), 3*(x+y)**2)

    def test_polynomial_division_is_certificate(self):
        x, y = exact.variables(2)
        q, r = ((x*x+y*y-1)*(x+y)+2*y).divide([x*x+y*y-1])
        self.assertEqual(q, [x+y])
        self.assertEqual(r, 2*y)

    def test_rational_substitution_circle(self):
        x, y = exact.variables(2)
        (t,) = exact.variables(1)
        a = exact.Rat(1-t*t, 1+t*t)
        b = exact.Rat(2*t, 1+t*t)
        self.assertFalse((x*x+y*y-1).substitute_rational([a,b]).num)

    def test_matrix_inverse_and_rank(self):
        matrix = [[Q(1),Q(2)],[Q(3),Q(5)]]
        self.assertEqual(exact.inverse(matrix), [[Q(-5),Q(2)],[Q(3),Q(-1)]])
        self.assertEqual(exact.rank([[1,2,3],[2,4,6]]),1)

    def test_affine_solution_all_solutions(self):
        offset, basis = exact.affine_solve([[1,2,3]],[4],3)
        self.assertEqual(exact.matvec([[1,2,3]],offset),[Q(4)])
        self.assertEqual(exact.matmul([[1,2,3]],basis),[[Q(0),Q(0)]])
        self.assertIsNone(exact.affine_solve([[0,0]],[1],2))

    def test_indefinite_congruence_with_zero_diagonal(self):
        a = [[Q(0),Q(1)],[Q(1),Q(0)]]
        frame, diagonal = exact.diagonalize(a)
        self.assertEqual(exact.matmul(exact.transpose(frame),exact.matmul(a,frame)),
                         [[diagonal[0],Q(0)],[Q(0),diagonal[1]]])
        self.assertEqual(sum(d>0 for d in diagonal),1)
        self.assertEqual(sum(d<0 for d in diagonal),1)

    def test_bezout_and_resultant_cubic(self):
        f=[Q(0),Q(-1),Q(0),Q(1)]
        fp=exact.u_derivative(f)
        g,u,v=exact.u_xgcd(f,fp)
        self.assertEqual(g,[Q(1)])
        self.assertEqual(exact.u_add(exact.u_mul(u,f),exact.u_mul(v,fp)),[Q(1)])
        self.assertEqual(exact.resultant(f,fp),Q(-4))

    def test_no_float_conversion(self):
        with self.assertRaises(ValueError):
            exact.rational(0.5)
        with self.assertRaises(ValueError):
            exact.Poly.from_json([["1",[True]]],1)


if __name__ == "__main__":
    unittest.main()
