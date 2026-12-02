"""Behavior tests for the exact one- and two-variable algebra kernel.

Run from any directory: python3 -I /absolute/path/kernel_tests.py
The only implementation dependency is kernel.py beside this file.
"""

from fractions import Fraction
import importlib.util
from pathlib import Path
import unittest


KERNEL_PATH = Path(__file__).resolve().parent.parent / "checker.py"


class ExactKernelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = None
        if KERNEL_PATH.is_file():
            spec = importlib.util.spec_from_file_location("q102_exact_kernel", KERNEL_PATH)
            cls.kernel = importlib.util.module_from_spec(spec)
            exec(compile(KERNEL_PATH.read_text(), str(KERNEL_PATH), "exec"), cls.kernel.__dict__)

    def setUp(self):
        self.assertIsNotNone(self.kernel, "exact kernel implementation is absent")

    def decide(self, polynomials, formula, n):
        self.assertTrue(callable(getattr(self.kernel, "decide", None)),
                        "the complete exact decision entry point is absent")
        return self.kernel.decide(polynomials, formula, n)

    def test_strict_square_retains_both_irrational_counterexamples(self):
        # Omitting root sections would incorrectly certify this strict inequality.
        result = self.decide([[['4', 0], ['-4', 2], ['1', 4]]],
                             {'op': '>', 'poly': 0}, 1)
        self.assertFalse(result['universal'])
        self.assertTrue(result['existential'])
        false = [c for c in result['cells'] if c['level'] == 1 and not c['truth']]
        self.assertEqual(len(false), 2)
        self.assertEqual([c['dimension'] for c in false], [0, 0])
        self.assertEqual([c['signs'] for c in false], [[0], [0]])

    def test_nonstrict_square_is_universal_on_sections_and_sectors(self):
        result = self.decide([[['4', 0], ['-4', 2], ['1', 4]]],
                             {'op': '>=', 'poly': 0}, 1)
        self.assertTrue(result['universal'])
        self.assertTrue(result['existential'])
        self.assertEqual(len(result['final_cells']), 5)

    def test_exact_sturm_and_hermite_agree_for_two_irrational_roots(self):
        result = self.kernel.ra_univariate({'kind': 'univariate',
                                           'f': ['-2', '0', '1'], 'g': ['0', '1']})
        self.assertEqual(result['real_root_count'], 2)
        self.assertEqual([r['g_sign'] for r in result['roots']], [-1, 1])
        self.assertEqual(result['hermite']['signature'], 0)
        self.assertEqual(result['real_root_hermite']['signature'], 2)

    def test_complex_hermite_rank_does_not_become_real_root_count(self):
        result = self.kernel.ra_univariate({'kind': 'univariate', 'f': ['1', '0', '1']})
        self.assertEqual(result['hermite']['inertia'], [1, 1, 0])
        self.assertEqual(result['real_root_count'], 0)

    def test_parabolic_wall_keeps_zero_dimensional_and_one_dimensional_sections(self):
        result = self.decide([[['1', 0, 1], ['-1', 2, 0]]],
                             {'op': '=', 'poly': 0}, 2)
        true = [c for c in result['cells'] if c['level'] == 2 and c['truth']]
        self.assertEqual([c['dimension'] for c in true], [1, 0, 1])
        self.assertEqual([c['signs'] for c in true], [[0], [0], [0]])
        self.assertFalse(result['universal'])

    def test_isolated_real_point_is_not_lost_with_empty_adjacent_fibers(self):
        result = self.decide([[['1', 2, 0], ['1', 0, 2]]],
                             {'op': '=', 'poly': 0}, 2)
        true = [c for c in result['cells'] if c['level'] == 2 and c['truth']]
        self.assertEqual(len(true), 1)
        self.assertEqual(true[0]['sample'], ['0', '0'])
        self.assertEqual(true[0]['dimension'], 0)

    def test_nullification_retains_entire_vertical_fiber(self):
        result = self.decide([[['1', 1, 1]]], {'op': '=', 'poly': 0}, 2)
        fibers = [c for c in result['cells'] if c['level'] == 1 and c['sample'] == ['0']]
        self.assertEqual(len(fibers), 1)
        fiber = fibers[0]
        self.assertEqual(fiber['stack_certificate']['nullified_indices'], [0])
        self.assertEqual(len(fiber['children']), 1)
        child = result['cells'][fiber['children'][0]]
        self.assertEqual((child['kind'], child['dimension'], child['signs']), ('sector', 1, [0]))
        self.assertTrue(child['truth'])

    def test_rational_coefficients_produce_exact_rational_root(self):
        result = self.decide([[['-1/3', 0], ['1', 1]]], {'op': '=', 'poly': 0}, 1)
        true = [c for c in result['cells'] if c['level'] == 1 and c['truth']]
        self.assertEqual(len(true), 1)
        self.assertEqual(true[0]['sample'], ['1/3'])

    def test_coincident_roots_receive_single_section(self):
        result = self.decide([[['-2', 0], ['1', 2]], [['4', 0], ['-4', 2], ['1', 4]]],
                             {'op': 'iff', 'args': [{'op': '=', 'poly': 0}, {'op': '=', 'poly': 1}]}, 1)
        final = [c for c in result['cells'] if c['level'] == 1]
        self.assertEqual(len(final), 5)
        self.assertEqual([c['signs'] for c in final], [[1, 1], [0, 0], [-1, 1], [0, 0], [1, 1]])
        self.assertTrue(result['universal'])

    def test_degree_drop_uses_specialized_linear_fiber(self):
        result = self.decide([[['1', 1, 2], ['1', 0, 1], ['-1', 0, 0]]],
                             {'op': '=', 'poly': 0}, 2)
        parent = next(c for c in result['cells'] if c['level'] == 1 and c['sample'] == ['0'])
        sections = [result['cells'][i] for i in parent['children'] if result['cells'][i]['kind'] == 'section']
        self.assertEqual(len(sections), 1)
        self.assertEqual(sections[0]['sample'], ['0', '1'])

    def test_reducible_defining_polynomial_inverse_at_selected_root(self):
        # P=(t^2-2)(t^2-3); t^2-3 is not a unit modulo P but equals -1 at sqrt(2).
        field = self.kernel.ra_Field(None, [Fraction(6), Fraction(0), Fraction(-5), Fraction(0), Fraction(1)],
                                     Fraction(1), Fraction(3, 2))
        alpha = field.generator()
        value = alpha * alpha - 3
        inverse = self.kernel.ra_inv(value)
        self.assertEqual(self.kernel.ra_sgn(inverse), -1)
        self.assertTrue(self.kernel.ra_zero(value * inverse - 1))
        self.assertTrue(self.kernel.ra_zero(alpha * alpha - 2))

    def test_two_irrational_coordinate_tower_preserves_two_points(self):
        result = self.decide([[['1', 2, 0], ['-2', 0, 0]], [['1', 0, 2], ['-1', 1, 0]]],
                             {'op': 'and', 'args': [{'op': '=', 'poly': 0}, {'op': '=', 'poly': 1}]}, 2)
        true = [c for c in result['cells'] if c['level'] == 2 and c['truth']]
        self.assertEqual(len(true), 2)
        self.assertEqual([c['dimension'] for c in true], [0, 0])
        self.assertTrue(all(isinstance(v, dict) for c in true for v in c['sample']))

    def test_quantifier_alternation_evaluates_the_root_cell(self):
        job = {'kind': 'cad', 'variables': ['x', 'y'],
               'polynomials': [[['1', 0, 2], ['-1', 1, 0]]],
               'formula': {'op': '=', 'poly': 0},
               'quantifiers': [{'var': 'x', 'kind': 'forall'}, {'var': 'y', 'kind': 'exists'}]}
        result = self.kernel.ra_cad(job)
        self.assertFalse(result['cells'][0]['truth'])
        self.assertEqual(result['false_cells'], [0])
        job['quantifiers'][0]['kind'] = 'exists'
        job['quantifiers'][1]['kind'] = 'forall'
        result = self.kernel.ra_cad(job)
        self.assertFalse(result['cells'][0]['truth'])
        job['formula'] = {'op': '>=', 'poly': 0}
        result = self.kernel.ra_cad(job)
        self.assertTrue(result['cells'][0]['truth'])

    def test_universal_two_variable_formula_checks_every_leaf(self):
        result = self.decide([[['1', 2, 0], ['1', 0, 2]]], {'op': '>', 'poly': 0}, 2)
        self.assertFalse(result['universal'])
        self.assertEqual(result['counterexample_sample'], ['0', '0'])

    def test_empty_polynomial_family_covers_entire_plane(self):
        result = self.decide([], {'op': 'true'}, 2)
        self.assertTrue(result['universal'])
        final = [result['cells'][i] for i in result['final_cells']]
        self.assertEqual(len(final), 1)
        self.assertEqual((final[0]['dimension'], final[0]['sample']), (2, ['0', '0']))

    def test_noncanonical_or_float_coefficients_are_rejected(self):
        for coefficient in ('2/2', '-0', '01', '0.5', 1, True, 0.5):
            with self.subTest(coefficient=coefficient):
                with self.assertRaises(ValueError):
                    self.decide([[[coefficient, 0]]], {'op': 'true'}, 1)

    def test_unsupported_dimension_is_explicitly_rejected(self):
        for n in (0, True, -1):
            with self.subTest(n=n):
                with self.assertRaises(ValueError):
                    self.decide([], {'op': 'true'}, n)

    def auxiliary_cad(self, job):
        try:
            return self.kernel.ra_cad(job)
        except ValueError as error:
            self.fail('exact auxiliary CAD rejected its valid input: ' + str(error))

    def test_three_coordinate_algebraic_tower_retains_all_exact_points(self):
        result = self.auxiliary_cad({
            'kind': 'cad', 'variables': ['x', 'y', 'z'],
            'polynomials': [
                [['-2', 0, 0, 0], ['1', 2, 0, 0]],
                [['1', 0, 2, 0], ['-1', 1, 0, 0]],
                [['1', 0, 0, 2], ['-1', 0, 1, 0]],
            ],
            'formula': {'op': 'and', 'args': [{'op': '=', 'poly': i} for i in range(3)]},
        })
        points = [c for c in result['cells'] if c['level'] == 3 and c['truth']]
        self.assertEqual(len(points), 2)
        self.assertEqual([c['dimension'] for c in points], [0, 0])
        self.assertTrue(all(isinstance(v, dict) for c in points for v in c['sample']))

    def test_four_variable_nullification_on_positive_dimensional_base_cell(self):
        result = self.auxiliary_cad({
            'kind': 'cad', 'variables': ['a', 'b', 'c', 'd'],
            'polynomials': [[['1', 1, 1, 1, 1]]],
            'formula': {'op': '=', 'poly': 0},
            'quantifiers': [{'var': 'a', 'kind': 'forall'}, {'var': 'b', 'kind': 'forall'},
                            {'var': 'c', 'kind': 'exists'}, {'var': 'd', 'kind': 'forall'}],
        })
        self.assertTrue(result['cells'][0]['truth'])
        bases = [c for c in result['cells'] if c['level'] == 3 and c['dimension'] == 2
                 and c['sample'][0] == '0']
        self.assertTrue(bases)
        for base in bases:
            self.assertEqual(base['stack_certificate']['nullified_indices'], [0])
            self.assertEqual(len(base['children']), 1)
            child = result['cells'][base['children'][0]]
            self.assertEqual((child['dimension'], child['signs']), (3, [0]))

    def test_five_variable_suffix_quantifier_order_preserves_free_plane(self):
        result = self.auxiliary_cad({
            'kind': 'cad', 'variables': ['x', 'z', 'eps', 'y', 'w'],
            'polynomials': [
                [['-1', 1, 0, 0, 0, 0], ['1', 0, 0, 0, 1, 0]],
                [['-1', 0, 1, 0, 0, 0], ['1', 0, 0, 0, 0, 1]],
            ],
            'formula': {'op': 'and', 'args': [{'op': '=', 'poly': 0}, {'op': '=', 'poly': 1}]},
            'quantifiers': [{'var': 'eps', 'kind': 'forall'}, {'var': 'y', 'kind': 'exists'},
                            {'var': 'w', 'kind': 'exists'}],
        })
        self.assertEqual(result['free_dimension'], 2)
        free = [c for c in result['cells'] if c['level'] == 2]
        self.assertTrue(free)
        self.assertTrue(all(c['truth'] for c in free))
        self.assertEqual(result['false_cells'], [])


if __name__ == '__main__':
    unittest.main()
