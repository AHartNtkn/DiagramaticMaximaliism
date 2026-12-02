"""Run with python -m unittest discover -s q109 -p 'test_exact.py' -v."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, permutations, product
from math import prod
from random import Random
import unittest

if __package__:
    from . import exact as a
else:
    import exact as a


def linear(root):
    return (-root, 1)


def factored(roots):
    p = (1,)
    for root in roots:
        p = a.umul(p, linear(root))
    return p


class RationalsAndSparsePolynomials(unittest.TestCase):
    def test_rational_grammar(self):
        self.assertEqual(a.qs(a.Q("-12/18")), "-2/3")
        self.assertEqual(a.qs(a.Q("+007")), "7")
        self.assertEqual(a.Q(F(6, 5)), F(6, 5))
        for bad in [True, False, 0.5, "1e2", "0.5", " 1", "1_0", "²", "1/-2", "1/+2", [], None]:
            with self.subTest(bad=bad), self.assertRaises((ValueError, TypeError)):
                a.Q(bad)
        with self.assertRaises((ZeroDivisionError, ValueError)):
            a.Q("1/0")

    def test_sparse_arithmetic_and_lines(self):
        p = a.mp([["1/2", [0, 0]], [4, [1, 1]], ["-3/2", [1, 1]],
                  [1, [2, 0]], [-1, [2, 0]]], 2)
        self.assertEqual(a.emit(p), [["1/2", [0, 0]], ["5/2", [1, 1]]])
        self.assertEqual(a.pdegree(p), 2)
        self.assertEqual(a.padd(a.pneg(p), p), {})
        self.assertEqual(a.psub(p, p), {})
        self.assertEqual(a.pscale(p, 0), {})
        self.assertEqual(a.mp(a.emit(p), 2), p)
        psq = a.pmul(p, p)
        line = a.line_substitute(p, (1, 2), (-2, 3))
        self.assertEqual(line, (F(11, 2), F(-5, 2), -15))
        self.assertEqual(a.line_substitute(psq, [1, 2], [-2, 3]), a.umul(line, line))
        for t in [0, F(1, 3), -2]:
            point = [1 - 2*t, 2 + 3*t]
            self.assertEqual(a.ueval(line, t), a.peval(p, point))
            self.assertEqual(a.peval(psq, point), a.peval(p, point)**2)
        self.assertEqual(a.pdegree({}), -1)
        self.assertEqual(a.line_substitute({}, [0], [1]), ())
        for data in [[[1, [0]]], [[1, [0, -1]]], [[1, [True, 0]]], [[1, [0, 0.2]]]]:
            with self.assertRaises((ValueError, TypeError)):
                a.mp(data, 2)


    def test_sparse_dimension_and_rational_invariants(self):
        for f in [lambda: a.padd({(0,): 1}, {(0, 1): 2}),
                  lambda: a.pmul({(1,): 0.25}, {(2,): 2}),
                  lambda: a.pscale({(1,): 0.25}, 2),
                  lambda: a.padd({}, {(1,): 0.25})]:
            with self.assertRaises((ValueError, TypeError)):
                f()
        self.assertEqual(a.padd({(0,): 0}, {}), {})


class UnivariateArithmetic(unittest.TestCase):
    def test_division_gcd_and_derivative(self):
        for common in ((), (2,), (-2, 1), (-2, 0, 1)):
            p = a.umul(common, (1, 2))
            q = a.umul(common, (-1, 3))
            self.assertEqual(a.ugcd(p, q), a.uscale(common, F(1, common[-1])) if common else ())
        divisors = ((1,), (2, -1, 3), (0, 1), (-1, 0, 1))
        for coeffs in product(range(-1, 2), repeat=4):
            p = a.utr(coeffs)
            for q in divisors:
                quotient, rem = a.udivmod(p, q)
                self.assertEqual(a.uadd(a.umul(q, quotient), rem), p)
                self.assertLess(len(rem), len(q))
        self.assertEqual(a.uderiv((4, -1, 3)), (-1, 6))
        with self.assertRaises(ZeroDivisionError):
            a.udivmod((3,), (0, 0))

    def test_open_sturm_counts_with_endpoint_roots(self):
        roots = [-2, -2, 0, 1, 1, 1, F(5, 2)]
        p = a.umul(factored(roots), (1, 0, 1))
        for lo in [-4, -2, -1, 0, 1, 2]:
            for hi in [0, 1, F(5, 2), 4]:
                if lo < hi:
                    self.assertEqual(a.root_count(p, lo, hi),
                                     sum(lo < x < hi for x in set(roots)))
        self.assertEqual(a.root_count((1,), 1, 2), 0)
        with self.assertRaises(ValueError):
            a.root_count((), -1, 1)

    def test_isolation_exact_for_irrational_and_close_roots(self):
        roots = [-1, 0, 0, F(1, 64), F(1, 63)]
        p = a.umul(factored(roots), (-2, 0, 1))
        intervals = a.isolate_roots(p)
        self.assertEqual(len(intervals), 6)
        for lo, hi in intervals:
            self.assertLess(lo, hi)
            self.assertNotEqual(a.ueval(p, lo), 0)
            self.assertNotEqual(a.ueval(p, hi), 0)
            self.assertEqual(a.root_count(p, lo, hi), 1)
        self.assertTrue(all(left[1] < right[0] for left, right in zip(intervals, intervals[1:])))
        for root in set(roots):
            self.assertEqual(sum(lo < root < hi for lo, hi in intervals), 1)
        self.assertEqual(a.isolate_roots((7,)), [])
        self.assertEqual(a.isolate_roots((1, 0, 1)), [])
        with self.assertRaises(ValueError):
            a.isolate_roots((0, 0))
        with self.assertRaises(a.BudgetExceeded):
            a.isolate_roots(p, budget=0)

    def test_sign_at_selected_root_and_shared_roots(self):
        p = a.umul((-2, 0, 1), (-3, 0, 1))
        lo, hi = F(1), F(3, 2)
        for g, sign in [((-2, 0, 1), 0), ((-3, 0, 1), -1), ((), 0),
                        ((-14, 10), 1), ((-14143, 10000), -1), ((-5, 5), 1)]:
            self.assertEqual(a.sign_at_root(p, lo, hi, g), sign)
        for lo, hi in [(-2, 2), (0, 1)]:
            with self.assertRaises(ValueError):
                a.sign_at_root(p, lo, hi, ())
        with self.assertRaises(a.BudgetExceeded):
            a.sign_at_root(p, 1, F(3, 2), (-14143, 10000), budget=0)

    def test_factored_root_properties(self):
        samples = [F(-2), F(-1, 2), F(0), F(1, 3), F(2)]
        for n in range(1, 5):
            for roots in combinations_with_replacement(samples, n):
                p = factored(roots)
                if n % 2:
                    p = a.umul(p, (1, 0, 1))
                intervals = a.isolate_roots(p)
                distinct = sorted(set(roots))
                self.assertEqual(len(intervals), len(distinct))
                for (lo, hi), r in zip(intervals, distinct):
                    self.assertTrue(lo < r < hi)
                    for t in samples:
                        self.assertEqual(a.sign_at_root(p, lo, hi, linear(t)),
                                         (r > t) - (r < t))
                for left, right in zip(intervals, intervals[1:]):
                    self.assertLess(left[1], right[0])

    def test_resultant_and_discriminant(self):
        p = factored([-2, F(1, 2), 7])
        for q in ((-9, 2), (2, -4, 1), (0, 2), (0, 0, 1), (5,)):
            expected = F(1)
            for r in [-2, F(1, 2), 7]:
                expected *= a.ueval(q, r)
            self.assertEqual(a.resultant(p, q), expected)
            self.assertEqual(a.resultant(q, p), (-1)**(3*(len(q)-1))*expected)
        self.assertEqual(a.resultant(p, p), 0)
        self.assertEqual(a.discriminant((3, 0, -2)), 24)
        self.assertEqual(a.discriminant(a.umul(p, p)), 0)
        self.assertEqual(a.discriminant((-8, -3)), 1)


class RationalMatrices(unittest.TestCase):
    def test_inverse_solve_and_transpose(self):
        A = [[0, F(1, 2), 2], [2, 0, 1], [-1, 1, 0]]
        self.assertEqual(a.determinant(A), F(7, 2))
        self.assertEqual(a.matmul(A, a.inverse(A)), a.eye(3))
        self.assertEqual(a.matmul(a.inverse(A), A), a.eye(3))
        self.assertEqual(a.matvec(A, a.solve(A, [1, 2, 3])), [1, 2, 3])
        self.assertEqual(a.transpose(a.transpose(A)), A)
        self.assertEqual(a.determinant([[1, 2], [2, 4]]), 0)
        self.assertEqual(a.determinant([]), 1)
        with self.assertRaises(ValueError):
            a.inverse([[1, 2], [2, 4]])
        with self.assertRaises(ValueError):
            a.solve(A, [2])
        with self.assertRaises(ValueError):
            a.matmul([[1, 2]], [[3, 4]])
        with self.assertRaises((TypeError, ValueError)):
            a.determinant([[0.25]])

    def test_matrix_properties(self):
        random = Random(109)
        for n in range(1, 6):
            for _ in range(30):
                A = [[F(random.randrange(-6, 7), random.randrange(1, 5))
                      for _ in range(n)] for _ in range(n)]
                determinant = F(0)
                for permutation in permutations(range(n)):
                    inversions = sum(permutation[i] > permutation[j]
                                     for i in range(n) for j in range(i + 1, n))
                    term = prod(A[i][permutation[i]] for i in range(n))
                    determinant += (-1)**inversions * term
                self.assertEqual(a.determinant(A), determinant)
                if determinant:
                    self.assertEqual(a.matmul(a.inverse(A), A), a.eye(n))
                gram = a.matmul(a.transpose(A), A)
                self.assertEqual(a.positive_definite(gram), bool(determinant))

    def test_sylvester_criterion(self):
        for A, expected in [([[0, 1], [1, 0]], False), ([[1, 2], [0, 1]], False),
                            ([[1, 2], [2, 4]], False), ([[-1, 0], [0, -1]], False),
                            ([[2, -3], [-3, 5]], True), ([[F(1, 10**50)]], True)]:
            self.assertEqual(a.positive_definite(A), expected)


if __name__ == "__main__":
    unittest.main()
