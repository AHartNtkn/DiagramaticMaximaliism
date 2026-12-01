"""Exact identities and finite checks for Q83 counterexamples.

Run directly with python3 -I test_refutations.py. This file uses only
stdlib and does not import the analyzer or checker. General proofs are
supplied separately; a sampled parameter family is not a universality proof.
"""

from fractions import Fraction as F
from itertools import combinations, permutations, product
import unittest


# Sparse polynomials with rational coefficients and exponent-tuple keys.
# These small helpers permit coefficient equality, rather than floating-point
# evaluations, for the PSD determinant counterexamples.
def constant(value, variables=1):
    value = F(value)
    return {(0,) * variables: value} if value else {}


def variable(index=0, variables=1):
    if not 0 <= index < variables:
        raise ValueError("variable index outside polynomial ring")
    exponent = tuple(int(i == index) for i in range(variables))
    return {exponent: F(1)}


def add(left, right):
    result = dict(left)
    for exponent, coefficient in right.items():
        result[exponent] = result.get(exponent, F(0)) + coefficient
        if not result[exponent]:
            del result[exponent]
    return result


def scale(polynomial, factor):
    factor = F(factor)
    return {
        exponent: coefficient * factor
        for exponent, coefficient in polynomial.items()
        if coefficient * factor
    }


def multiply(left, right):
    result = {}
    for a, x in left.items():
        for b, y in right.items():
            if len(a) != len(b):
                raise ValueError("polynomial rings do not agree")
            exponent = tuple(i + j for i, j in zip(a, b))
            result = add(result, {exponent: x * y})
    return result


def determinant(matrix, variables=1):
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError("determinant requires a square matrix")
    total = {}
    for permutation in permutations(range(n)):
        inversions = sum(
            permutation[i] > permutation[j]
            for i in range(n)
            for j in range(i + 1, n)
        )
        term = constant((-1) ** inversions, variables)
        for i, j in enumerate(permutation):
            term = multiply(term, matrix[i][j])
        total = add(total, term)
    return total


def evaluate(polynomial, values):
    return sum(
        (
            coefficient
            * _power_product(values, exponent)
            for exponent, coefficient in polynomial.items()
        ),
        F(0),
    )


def _power_product(values, exponent):
    if len(values) != len(exponent):
        raise ValueError("incorrect number of polynomial arguments")
    result = F(1)
    for value, power in zip(values, exponent):
        result *= F(value) ** power
    return result


def matrix_product(left, right):
    if not left or not right:
        raise ValueError("these tests use nonempty matrices")
    if any(len(row) != len(right) for row in left):
        raise ValueError("matrix dimensions do not agree")
    width = len(right[0])
    if any(len(row) != width for row in right):
        raise ValueError("ragged matrix")
    return [
        [
            sum((left[i][k] * right[k][j] for k in range(len(right))), F(0))
            for j in range(width)
        ]
        for i in range(len(left))
    ]


# a + b*sqrt(2), with no approximate square root.
def quadratic(a=0, b=0):
    return (F(a), F(b))


def quadratic_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def quadratic_multiply(x, y):
    return (x[0] * y[0] + 2 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def quadratic_matrix_product(left, right):
    if not left or not right:
        raise ValueError("these tests use nonempty matrices")
    if any(len(row) != len(right) for row in left):
        raise ValueError("matrix dimensions do not agree")
    width = len(right[0])
    if any(len(row) != width for row in right):
        raise ValueError("ragged matrix")
    result = []
    for row in left:
        output = []
        for j in range(width):
            entry = quadratic()
            for k, value in enumerate(row):
                entry = quadratic_add(
                    entry, quadratic_multiply(value, right[k][j])
                )
            output.append(entry)
        result.append(output)
    return result


def transpose(matrix):
    return [list(column) for column in zip(*matrix)]


def dominates_min(left, right):
    return all(a <= b for a, b in zip(left, right)) and any(
        a < b for a, b in zip(left, right)
    )


def finite_front(values):
    return {
        tuple(value)
        for value in values
        if not any(dominates_min(other, value) for other in values)
    }


class ConicRefutations(unittest.TestCase):
    def test_infeasible_psd_affine_slice_has_constant_negative_determinant(self):
        zero, one, t = constant(0), constant(1), variable()
        self.assertEqual(
            determinant([[zero, one], [one, t]]),
            constant(-1),
        )

    def test_ordinary_psd_dual_forces_zero_evaluation(self):
        u, v = variable(0, 2), variable(1, 2)
        zero = constant(0, 2)
        adjoint = [[u, scale(v, F(1, 2))], [scale(v, F(1, 2)), zero]]
        self.assertEqual(
            determinant(adjoint, 2),
            scale(multiply(v, v), F(-1, 4)),
        )
        # The determinant is -v^2/4, so PSD requires v=0. Evaluation
        # against b=(0,1) is v, and substituting zero gives zero.
        evaluation = add(multiply(u, zero), multiply(v, constant(1, 2)))
        self.assertEqual(evaluation, v)
        for a in (0, 1, 7, F(3, 2)):
            self.assertEqual(evaluate(evaluation, (a, 0)), 0)

    def test_weak_infeasibility_sequence_has_exact_rank_one_factorization(self):
        n = variable()
        one = constant(1)
        self.assertEqual(
            determinant([[one, n], [n, multiply(n, n)]]),
            {},
        )
        previous_error = None
        for n in (1, 2, 3, 10, 1000):
            vector = [[F(1)], [F(n)]]
            outer = matrix_product(vector, transpose(vector))
            x = [[entry / n for entry in row] for row in outer]
            self.assertEqual(x, [[F(1, n), F(1)], [F(1), F(n)]])
            self.assertEqual(x[0][0] * x[1][1] - x[0][1] ** 2, 0)
            residual = (x[0][0], x[0][1] - 1)
            self.assertEqual(residual, (F(1, n), F(0)))
            if previous_error is not None:
                self.assertLess(residual[0], previous_error)
            previous_error = residual[0]

    def test_irrational_only_psd_slice_polynomial_identities(self):
        x = variable()
        zero, one, two = constant(0), constant(1), constant(2)
        t = [[x, one, one], [one, x, zero], [one, zero, x]]
        u = [[one, x], [x, two]]
        determinant_t = determinant(t)
        determinant_u = determinant(u)
        self.assertEqual(determinant_t, {(3,): F(1), (1,): F(-2)})
        self.assertEqual(determinant_u, {(0,): F(2), (2,): F(-1)})
        self.assertEqual(
            add(determinant_t, multiply(x, determinant_u)), {}
        )
        # T(0) is excluded by a principal 2x2 minor, so PSD implies x>0.
        principal_minor = determinant([[x, one], [one, x]])
        self.assertEqual(evaluate(principal_minor, (0,)), -1)
        # PSD of both matrices and det(T)=-x*det(U), with x>0,
        # forces x^2=2. The possible rational roots of the monic
        # integer polynomial x^2-2 are its integer divisors of 2.
        polynomial = {(2,): F(1), (0,): F(-2)}
        self.assertEqual(
            {candidate: evaluate(polynomial, (candidate,))
             for candidate in (-2, -1, 1, 2)},
            {-2: F(2), -1: F(-1), 1: F(-1), 2: F(2)},
        )

    def test_irrational_endpoint_has_exact_positive_gram_certificates(self):
        zero, one = quadratic(), quadratic(1)
        root = quadratic(0, 1)
        inverse_root = quadratic(0, F(1, 2))
        self.assertEqual(quadratic_multiply(root, root), quadratic(2))
        self.assertEqual(quadratic_multiply(root, inverse_root), one)
        # T(sqrt(2)) = L diag(sqrt(2),sqrt(2)) L^T.
        # Both diagonal weights are positive for the positive root.
        l = [[inverse_root, inverse_root], [one, zero], [zero, one]]
        diagonal = [[root, zero], [zero, root]]
        t = quadratic_matrix_product(
            quadratic_matrix_product(l, diagonal), transpose(l)
        )
        self.assertEqual(t, [[root, one, one], [one, root, zero], [one, zero, root]])
        vector = [[one], [root]]
        u = quadratic_matrix_product(vector, transpose(vector))
        self.assertEqual(u, [[one, root], [root, quadratic(2)]])


class IntegralRefutations(unittest.TestCase):
    def test_semigroup_hole_is_feasible_in_both_relaxations(self):
        coefficients, rhs = (2, 3), 1
        # Nonnegative coordinates of an integral solution would satisfy
        # x<=floor(1/2), y<=floor(1/3); this is the entire possible set.
        possible = list(product(*(range(rhs // a + 1) for a in coefficients)))
        self.assertEqual(possible, [(0, 0)])
        self.assertEqual(
            [x for x in possible if sum(a * b for a, b in zip(coefficients, x)) == rhs],
            [],
        )
        self.assertEqual(2 * F(1, 2) + 3 * F(0), rhs)
        self.assertEqual(2 * (-1) + 3 * 1, rhs)
        # A modular annihilator of both columns annihilates their difference 1.
        u = variable()
        self.assertEqual(add(scale(u, 3), scale(u, -2)), u)
        for modulus in range(2, 25):
            annihilators = [
                u for u in range(modulus)
                if (2 * u) % modulus == 0 and (3 * u) % modulus == 0
            ]
            self.assertEqual(annihilators, [0])

    def test_prime_moduli_miss_the_class_two_modulo_four(self):
        for prime in (2, 3, 5, 7, 11, 13):
            witnesses = [
                u for u in range(prime)
                if 4 * u % prime == 0 and 2 * u % prime != 0
            ]
            self.assertEqual(witnesses, [])
        self.assertEqual(4 * 1 % 4, 0)
        self.assertEqual(2 * 1 % 4, 2)
        self.assertEqual(4 * F(1, 2), 2)

    def test_finite_simplicial_cycle_has_exact_order_two(self):
        vertices = list(range(1, 7))
        edges = list(combinations(vertices, 2))
        faces = [
            (1, 2, 3), (1, 2, 6), (1, 3, 5), (1, 4, 5), (1, 4, 6),
            (2, 3, 4), (2, 4, 5), (2, 5, 6), (3, 4, 6), (3, 5, 6),
        ]
        d1 = [[0] * len(edges) for _ in vertices]
        for column, (a, b) in enumerate(edges):
            d1[a - 1][column] = -1
            d1[b - 1][column] = 1
        d2 = [[0] * len(faces) for _ in edges]
        for column, (a, b, c) in enumerate(faces):
            for edge, coefficient in (((b, c), 1), ((a, c), -1), ((a, b), 1)):
                d2[edges.index(edge)][column] = coefficient
        self.assertEqual(matrix_product(d1, d2), [[0] * len(faces) for _ in vertices])
        z = [[0] for _ in edges]
        for edge, coefficient in (((1, 2), 1), ((2, 5), 1), ((1, 5), -1)):
            z[edges.index(edge)][0] = coefficient
        self.assertEqual(matrix_product(d1, z), [[0] for _ in vertices])
        filling_two = [[a] for a in (1, 1, 1, 1, -1, -1, -1, 1, 1, -1)]
        self.assertEqual(
            matrix_product(d2, filling_two), [[2 * entry[0]] for entry in z]
        )
        filling_rational = [[F(entry[0], 2)] for entry in filling_two]
        self.assertEqual(matrix_product(d2, filling_rational), z)
        marked = {(2, 4), (2, 5), (3, 4), (3, 6), (5, 6)}
        cochain = [[int(edge in marked) for edge in edges]]
        pairing_boundary = matrix_product(cochain, d2)[0]
        self.assertEqual([int(value) % 2 for value in pairing_boundary], [0] * len(faces))
        self.assertEqual(int(matrix_product(cochain, z)[0][0]) % 2, 1)


class FiniteDescentAndRelationRefutations(unittest.TestCase):
    def test_compatible_local_injections_need_not_glue_to_an_injection(self):
        source, target = ("a", "b", "c"), (0, 1)
        chart_a = {"a": 0, "b": 1}
        chart_b = {"b": 1, "c": 0}
        self.assertEqual(len(set(chart_a.values())), len(chart_a))
        self.assertEqual(len(set(chart_b.values())), len(chart_b))
        overlap = set(chart_a) & set(chart_b)
        self.assertEqual(overlap, {"b"})
        self.assertEqual(
            {x: chart_a[x] for x in overlap},
            {x: chart_b[x] for x in overlap},
        )
        maps = [dict(zip(source, values)) for values in product(target, repeat=3)]
        compatible = [
            mapping for mapping in maps
            if all(mapping[x] == value for chart in (chart_a, chart_b)
                   for x, value in chart.items())
        ]
        self.assertEqual(compatible, [{"a": 0, "b": 1, "c": 0}])
        self.assertEqual(
            [mapping for mapping in maps if len(set(mapping.values())) == len(source)],
            [],
        )

    def test_countermodel_to_a_law_does_not_mean_absence_of_models(self):
        domain = (0, 1)
        assumptions = lambda value: value in domain
        law = lambda value: value == 0
        models = [value for value in domain if assumptions(value)]
        countermodels = [value for value in models if not law(value)]
        self.assertEqual(models, [0, 1])
        self.assertEqual(countermodels, [1])
        self.assertEqual([value for value in models if law(value)], [0])

    def test_finite_infeasibility_requires_covering_every_assignment(self):
        domain = (0, 1)
        constraints = (lambda value: value == 0, lambda value: value == 1)
        rejection = {0: 1, 1: 0}
        self.assertEqual(set(rejection), set(domain))
        self.assertEqual(
            [(value, index, constraints[index](value)) for value, index in rejection.items()],
            [(0, 1, False), (1, 0, False)],
        )
        self.assertEqual(
            [value for value in domain if all(predicate(value) for predicate in constraints)],
            [],
        )
        # Rejecting one candidate supplies no evidence about the other.
        incomplete_rejection = {0: 1}
        self.assertEqual(set(domain) - set(incomplete_rejection), {1})

    def test_nonconvex_finite_relation_has_no_affine_separator_at_midpoint(self):
        slope, intercept = variable(0, 2), variable(1, 2)
        value_zero = intercept
        value_two = add(scale(slope, 2), intercept)
        value_one = add(slope, intercept)
        self.assertEqual(scale(add(value_zero, value_two), F(1, 2)), value_one)
        self.assertEqual([value for value in (0, 2) if value == 1], [])

    def test_noninjective_product_lens_satisfies_all_three_laws(self):
        views = (0, 1)
        states = list(product(views, (0, 1)))
        get = lambda state: state[0]
        put = lambda state, view: (view, state[1])
        for state in states:
            self.assertEqual(put(state, get(state)), state)
            for first in views:
                self.assertEqual(get(put(state, first)), first)
                for second in views:
                    self.assertEqual(put(put(state, first), second), put(state, second))
        self.assertNotEqual((0, 0), (0, 1))
        self.assertEqual(get((0, 0)), get((0, 1)))
        self.assertNotEqual(put((0, 0), 1), put((0, 1), 1))


class MetricAndParetoRefutations(unittest.TestCase):
    def test_compact_rational_discrete_metrics_have_no_cardinality_decay(self):
        for n in (2, 3, 5, 17):
            distances = [[F(i != j) for j in range(n)] for i in range(n)]
            for i, j, k in product(range(n), repeat=3):
                self.assertLessEqual(distances[i][k], distances[i][j] + distances[j][k])
            delta = min(distances[i][j] for i, j in combinations(range(n), 2))
            diameter = max(max(row) for row in distances)
            self.assertEqual((delta, diameter, delta / (2 * diameter)), (1, 1, F(1, 2)))
            # The actual failure distance is one; there are no midpoint inputs.
            radii = []
            for i in range(n):
                failures = [
                    x for x in range(n)
                    if any(distances[x][j] <= distances[x][i] for j in range(n) if j != i)
                ]
                radii.append(min(distances[i][x] for x in failures))
            self.assertEqual(radii, [1] * n)
            if n > 2:
                one_dimensional_cube_bound = F(1, 2 * (n - 1))
                self.assertGreater(delta / (2 * diameter), one_dimensional_cube_bound)

    def test_rational_seam_family_has_constant_local_and_vanishing_global_margin(self):
        previous_margin = None
        for n in (2, 3, 7, 101):
            epsilon = F(1, n)
            sites = (F(0), F(1), epsilon, F(1) + epsilon)
            charts = (0, 0, 1, 1)
            pairs = list(combinations(range(4), 2))
            local = min(
                abs(sites[i] - sites[j]) for i, j in pairs if charts[i] == charts[j]
            )
            cross = min(
                abs(sites[i] - sites[j]) for i, j in pairs if charts[i] != charts[j]
            )
            global_delta = min(abs(sites[i] - sites[j]) for i, j in pairs)
            scale_length = max(sites) - min(sites)
            self.assertEqual(local, 1)
            self.assertEqual(cross, epsilon)
            self.assertEqual(global_delta, min(local, cross))
            self.assertEqual(global_delta, epsilon)
            margin = global_delta / (2 * scale_length)
            self.assertEqual(margin, F(1, 2 * (n + 1)))
            if previous_margin is not None:
                self.assertLess(margin, previous_margin)
            previous_margin = margin
        aliased_sites = (F(0), F(1), F(0), F(1))
        self.assertEqual(
            min(abs(aliased_sites[i] - aliased_sites[j]) for i, j in combinations(range(4), 2)),
            0,
        )

    def test_finite_cost_margin_antichains_have_actual_geometric_realizations(self):
        requested = [(F(1), F(1, 10)), (F(3), F(1, 4)), (F(10), F(2, 5))]
        realized = []
        for cost, margin in requested:
            sites, viewport = (F(0), 2 * margin), (F(0), F(1))
            self.assertGreater(sites[1], sites[0])
            self.assertLessEqual(sites[1], viewport[1])
            measured_margin = abs(sites[1] - sites[0]) / (2 * (viewport[1] - viewport[0]))
            self.assertEqual(measured_margin, margin)
            realized.append((cost, -measured_margin))
        self.assertEqual(finite_front(realized), set(realized))
        dominated = (F(4), -F(1, 10))
        self.assertEqual(finite_front(realized + [dominated]), set(realized))
        self.assertTrue(dominates_min(realized[0], dominated))

    def test_scaling_family_has_no_minimum_cost_at_fixed_normalized_margin(self):
        for n in range(1, 33):
            length = F(1, n)
            smaller = length / 2
            original_objectives = (length, -length / (2 * length))
            smaller_objectives = (smaller, -smaller / (2 * smaller))
            self.assertEqual(original_objectives[1], -F(1, 2))
            self.assertEqual(smaller_objectives[1], original_objectives[1])
            self.assertEqual(original_objectives[0] - smaller_objectives[0], length / 2)
            self.assertTrue(dominates_min(smaller_objectives, original_objectives))

    def test_positive_scalarization_omits_a_finite_pareto_point(self):
        values = [(F(0), F(2)), (F(1), F(3, 2)), (F(2), F(0))]
        self.assertEqual(finite_front(values), set(values))
        w1, w2 = variable(0, 2), variable(1, 2)
        # Middle-point objective minus each endpoint's objective.
        left_difference = add(w1, scale(w2, F(-1, 2)))
        right_difference = add(scale(w1, -1), scale(w2, F(3, 2)))
        self.assertEqual(add(left_difference, right_difference), w2)
        # Both differences <=0 would imply w2<=0, excluding positive weights.
        self.assertEqual(evaluate(add(left_difference, right_difference), (7, F(2, 3))), F(2, 3))


if __name__ == "__main__":
    unittest.main()
