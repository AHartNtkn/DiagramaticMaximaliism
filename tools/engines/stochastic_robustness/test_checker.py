"""Mathematical unit tests for the independently implemented verifier."""

from fractions import Fraction as F
import unittest

import checker


class ExactArithmeticTests(unittest.TestCase):
    def test_json_rationals_have_no_float_or_bool_coercion(self):
        self.assertEqual(checker.rational("-3/7"), F(-3, 7))
        self.assertEqual(checker.rational(4), F(4))
        for value in [0.5, True, False, "0.5", "1e2", "1/0", None]:
            with self.subTest(value=value), self.assertRaises(checker.Invalid):
                checker.rational(value)

    def test_stochastic_rows_are_exact(self):
        self.assertEqual(checker.stochastic_matrix([["1/3", "2/3"], [1, 0]], 2),
                         [[F(1, 3), F(2, 3)], [F(1), F(0)]])
        with self.assertRaises(checker.Invalid):
            checker.stochastic_matrix([["1/3", "1/3"], [1, 0]], 2)
        with self.assertRaises(checker.Invalid):
            checker.stochastic_matrix([[2, -1], [1, 0]], 2)

    def test_signed_denominators_are_normalized_exactly(self):
        self.assertEqual(checker.rational("1/+2"), F(1, 2))
        self.assertEqual(checker.rational("1/-2"), F(-1, 2))
        self.assertEqual(checker.rational("+1/-2"), F(-1, 2))
        self.assertEqual(checker.rational("-1/-2"), F(1, 2))
        for value in ["1/0", "1/+0", "1/-0"]:
            with self.subTest(value=value), self.assertRaises(checker.Invalid):
                checker.rational(value)


class FiniteSemanticsTests(unittest.TestCase):
    def setUp(self):
        self.observations = ["start", "start", "red", "blue"]
        self.kernels = {"step": [
            [F(0), F(0), F(1, 3), F(2, 3)],
            [F(0), F(0), F(2, 3), F(1, 3)],
            [F(0), F(0), F(1), F(0)],
            [F(0), F(0), F(0), F(1)],
        ]}

    def test_support_equivalence_does_not_imply_probability_equivalence(self):
        self.assertTrue(checker.support_equal(
            0, 1, self.observations, checker.kernel_support(self.kernels)))
        self.assertFalse(checker.probabilistic_equal(
            0, 1, self.observations, self.kernels))
        self.assertEqual(checker.trace_probability(
            0, self.observations, self.kernels, "start", [("step", "red")]), F(1, 3))
        self.assertEqual(checker.trace_probability(
            1, self.observations, self.kernels, "start", [("step", "red")]), F(2, 3))

    def test_static_observations_are_observed_at_time_zero(self):
        self.assertFalse(checker.probabilistic_equal(2, 3, self.observations, {}))
        self.assertFalse(checker.support_equal(2, 3, self.observations, {}))
        self.assertEqual(checker.trace_probability(2, self.observations, {}, "blue", []), 0)

    def test_identical_unobservable_dynamics_agree_for_every_word(self):
        kernels = {"move": [[F(1, 4), F(3, 4)], [F(5, 6), F(1, 6)]]}
        self.assertTrue(checker.probabilistic_equal(0, 1, ["same", "same"], kernels))
        self.assertTrue(checker.support_equal(
            0, 1, ["same", "same"], checker.kernel_support(kernels)))

    def test_support_subset_automaton_observes_deadlock(self):
        relations = {"move": [frozenset([0]), frozenset()]}
        self.assertFalse(checker.support_equal(0, 1, ["same", "same"], relations))

    def test_least_refinement_requires_multiple_rounds(self):
        matrix = [[F(int(j == target)) for j in range(4)] for target in [2, 3, 2, 0]]
        initial = [frozenset([0, 1]), frozenset([2, 3])]
        result = checker.stable_refinement(initial, [matrix])
        self.assertEqual(result, frozenset(frozenset([i]) for i in range(4)))

    def test_partition_validation_is_order_independent(self):
        self.assertEqual(checker.partition_indices([["b"], ["c", "a"]], ["a", "b", "c"]),
                         frozenset([frozenset([1]), frozenset([0, 2])]))
        with self.assertRaises(checker.Invalid):
            checker.partition_indices([["a"], ["a", "b"]], ["a", "b"])

    def test_row_span_reduction_preserves_independence(self):
        basis = {}
        self.assertTrue(checker.insert_basis([F(0), F(2), F(1)], basis))
        self.assertTrue(checker.insert_basis([F(1), F(1), F(0)], basis))
        self.assertFalse(checker.insert_basis([F(2), F(4), F(1)], basis))


class LinearCertificateTests(unittest.TestCase):
    def test_exact_primal_and_dual_certify_global_optimum(self):
        solution, objective = checker.verify_lp(
            {"A": [], "b": [], "E": [[F(1), F(1)]], "f": [F(1)], "c": [F(2), F(3)]},
            {"status": "optimal", "x": [1, 0], "lambda": [], "eta": [-2], "value": 2})
        self.assertEqual(solution, [F(1), F(0)])
        self.assertEqual(objective, F(2))

    def test_farkas_certificate_proves_nonnegative_system_infeasible(self):
        self.assertEqual(checker.verify_lp(
            {"A": [], "b": [], "E": [[F(-1)]], "f": [F(1)], "c": [F(0)]},
            {"status": "infeasible", "lambda": [], "eta": [-1]}), (None, None))

    def test_primal_feasibility_alone_does_not_certify_optimum(self):
        with self.assertRaises(checker.Invalid):
            checker.verify_lp(
                {"A": [], "b": [], "E": [[F(1), F(1)]], "f": [F(1)], "c": [F(2), F(3)]},
                {"status": "optimal", "x": [0, 1], "lambda": [], "eta": [-2], "value": 3})

    def test_inequality_multipliers_have_the_correct_sign(self):
        problem = {"A": [[F(-1)]], "b": [F(-2)], "E": [], "f": [], "c": [F(1)]}
        self.assertEqual(checker.verify_lp(problem,
                         {"status": "optimal", "x": [2], "lambda": [1], "eta": [], "value": 2}),
                         ([F(2)], F(2)))
        with self.assertRaises(checker.Invalid):
            checker.verify_lp(problem,
                              {"status": "optimal", "x": [2], "lambda": [-1], "eta": [], "value": 2})


class FiniteLawScopeTests(unittest.TestCase):
    def test_declared_local_protocol_has_explicit_unverified_locality_scope(self):
        specification = {"version": 1, "law_catalogs": [{
            "name": "finite_family", "distributions": [[1, 0], [0, 1]],
            "summary": [[1, 1]],
            "laws": [{"name": "first", "coefficients": [1, 0], "sense": "eq", "rhs": 1}],
            "local_repairs": {"first": [[1, 0], [1, 0]]},
        }]}
        report = {"version": 1, "law_catalogs": [{
            "name": "finite_family", "summaries": [["1"], ["1"]], "summary_partition": [[0, 1]],
            "tier_scope": "finite_catalog_declared_protocols", "locality_verified": False,
            "laws": [{"name": "first", "values": ["1", "0"], "truth": [True, False],
                      "ambient": False, "descends": False, "tier": "L",
                      "witness": {"indices": [0, 1], "summary": ["1"], "truth": [True, False]}}],
        }]}
        self.assertEqual(checker.verify(specification, report), [])


class ExactBoxTests(unittest.TestCase):
    def box(self, lo, hi, low=None, high=None):
        raw = {"lo": lo, "hi": hi}
        if low is not None:
            raw["lo_closed"] = low
        if high is not None:
            raw["hi_closed"] = high
        return checker.read_box(raw)

    def test_linf_only_requires_attainment_on_maximal_gap_axes(self):
        a = self.box([0, 0], [1, 1], [True, False], [True, False])
        b = self.box([3, 1], [4, 2], [True, False], [True, False])
        self.assertEqual(checker.box_distance(a, b, "linf"), (F(2), True))
        self.assertEqual(checker.box_distance(a, b, "l2_squared"), (F(4), False))

    def test_zero_distance_need_not_be_attained(self):
        a = self.box([0], [1], high=[False])
        b = self.box([1], [2])
        self.assertEqual(checker.box_distance(a, b, "linf"), (F(0), False))
        self.assertFalse(checker.balls_meet(F(0), False, F(0)))
        self.assertTrue(checker.balls_meet(F(0), False, F(1, 1000)))

    def test_finite_union_endpoint_gap_is_detected(self):
        whole = self.box([0], [1])
        left = self.box([0], ["1/2"], high=[False])
        right = self.box(["1/2"], [1], low=[False])
        self.assertFalse(checker.union_covers_box([left, right], whole))
        closed_left = self.box([0], ["1/2"])
        self.assertTrue(checker.union_covers_box([closed_left, right], whole))

    def test_empty_union_has_infinite_margin(self):
        box = self.box([0], [1])
        self.assertEqual(checker.union_distance([box], [], "linf"), (None, False))
        checker.check_distance_record(
            {"value": "infinity", "attained": False, "endpoint_safe": True},
            (None, False), "threshold")

    def test_closed_ball_boundary_is_unsafe_only_if_attained(self):
        self.assertTrue(checker.balls_meet(F(1), True, F(1)))
        self.assertFalse(checker.balls_meet(F(1), False, F(1)))
        self.assertTrue(checker.balls_meet(F(1), False, F(2)))

    def test_squared_l2_uses_no_square_root(self):
        self.assertEqual(checker.point_distance([F(0), F(0)], [F(1), F(1)], "l2_squared"), F(2))

    def test_empty_intervals_are_rejected(self):
        with self.assertRaises(checker.Invalid):
            self.box([1], [1], [False], [True])


if __name__ == "__main__":
    unittest.main()
