"""Behavioral tests for exact premise-driven proof synthesis."""
import copy
import importlib.util
import json
import pathlib
import unittest
from fractions import Fraction

HERE = pathlib.Path(__file__).parent


def solver():
    path = HERE / 'proof_engine.py'
    if not path.exists():
        return lambda spec: {'status': 'MISSING_IMPLEMENTATION'}
    import proof_engine
    return proof_engine.solve


def basic_request():
    return {
        'kind': 'proof', 'variables': ['t'],
        'points': {'o': [0, 0], 'a': [1, 0], 'b': [0, 1], 'c': [1, 1],
                   'u': [2, 0], 'v': [0, 3], 'w': ['t', 't']},
        'premises': [{'relation': 'collinear', 'points': p}
                     for p in [['o', 'a', 'u'], ['o', 'b', 'v'], ['o', 'c', 'w']]],
        'claim': {'relation': 'collinear', 'intersections': [
            [['a', 'b'], ['u', 'v']], [['a', 'c'], ['u', 'w']],
            [['b', 'c'], ['v', 'w']]]},
    }


class ProofSynthesisTests(unittest.TestCase):
    def test_arithmetic_operator_names_are_valid_geometric_identifiers(self):
        from checker_proof import check_proof
        sphere = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -4]]
        for name in ('add', 'mul', 'sub', 'div', 'neg', 'pow'):
            requests = [
                {'kind': 'proof', 'points': {name: [0, 0, 0]},
                 'claim': {'relation': 'construct', 'operation': 'sphere', 'center': name, 'radius_squared': 1}},
                {'kind': 'proof', 'planes': {name: [0, 0, 1, -1]}, 'quadrics': {'surface': sphere},
                 'claim': {'relation': 'construct', 'operation': 'plane_sphere_circle', 'sphere': 'surface', 'plane': name}},
                {'kind': 'proof', 'points': {'point': [2, 0, 0]}, 'quadrics': {name: sphere},
                 'claim': {'relation': 'construct', 'operation': 'tangent_plane', 'quadric': name, 'point': 'point'}},
            ]
            for request in requests:
                with self.subTest(name=name, operation=request['claim']['operation']):
                    result = solver()(request)
                    self.assertEqual(result['status'], 'PROVED')
                    check_proof(request, result)

    def test_independent_checker_preserves_nested_expression_domains(self):
        from checker_proof import check_proof
        base = {'kind': 'proof', 'variables': ['t'], 'points': {'C': ['t', 0, 0]},
                'claim': {'relation': 'construct', 'operation': 'sphere', 'center': 'C', 'radius_squared': 1}}
        certificate = solver()(base)
        for expression in [{'div': [1, {'div': [1, 't']}]},
                           {'mul': ['t', {'pow': [{'div': [1, 't']}, 0]}]}]:
            with self.subTest(expression=expression):
                request = copy.deepcopy(base)
                request['points']['C'][0] = expression
                self.assertEqual(solver()(request)['status'], 'INCONCLUSIVE')
                # Equal rational functions need not have equal AST domains.
                with self.assertRaises(ValueError):
                    check_proof(request, certificate)
                request['assumptions'] = [{'relation': 'nonzero', 'expression': 't'}]
                guarded = solver()(request)
                self.assertEqual(guarded['status'], 'PROVED')
                check_proof(request, guarded)

    def test_constructor_scalar_domain_survives_zero_exponent(self):
        from checker_proof import check_proof
        base = {'kind': 'proof', 'variables': ['t'], 'points': {'C': [0, 0, 0]},
                'claim': {'relation': 'construct', 'operation': 'sphere', 'center': 'C', 'radius_squared': 1}}
        certificate = solver()(base)
        request = copy.deepcopy(base)
        request['claim']['radius_squared'] = {'pow': [{'div': [1, 't']}, 0]}
        self.assertEqual(solver()(request)['status'], 'INCONCLUSIVE')
        with self.assertRaises(ValueError):
            check_proof(request, certificate)
        request['assumptions'] = [{'relation': 'nonzero', 'expression': 't'}]
        check_proof(request, solver()(request))

    def test_assumptions_have_total_polynomial_syntax(self):
        from checker_proof import check_proof
        base = {'kind': 'proof', 'variables': ['t'], 'points': {'C': [0, 0, 0]},
                'claim': {'relation': 'construct', 'operation': 'sphere', 'center': 'C', 'radius_squared': 1}}
        certificate = solver()(base)
        for expression in [{'div': [1, {'div': [1, 't']}]}, {'pow': [{'div': [1, 't']}, 0]},
                           {'div': ['t', 't']}]:
            with self.subTest(expression=expression):
                request = copy.deepcopy(base)
                request['assumptions'] = [{'relation': 'nonzero', 'expression': 't'},
                                          {'relation': 'nonzero', 'expression': expression}]
                with self.assertRaises(ValueError):
                    solver()(request)
                with self.assertRaises(ValueError):
                    check_proof(request, certificate)
        base['assumptions'] = [{'relation': 'positive', 'expression': {'add': ['1/2', {'pow': ['t', 2]}]}}]
        check_proof(base, solver()(base))

    def test_quadric_premise_symmetry_is_independently_required(self):
        from checker_proof import Check
        matrix = [[1, -1, 0, 0], [1, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -1]]
        request = {'kind': 'proof', 'variables': [], 'quadrics': {'Q': matrix}, 'points': {'P': [1, 0, 0]},
                   'claim': {'relation': 'construct', 'operation': 'tangent_plane', 'quadric': 'Q', 'point': 'P'}}
        with self.assertRaises(ValueError):
            solver()(request)
        checker = Check(request, {'certificate': {'obligations': []}})
        with self.assertRaises(ValueError):
            checker.verify_node({'id': 'q', 'op': 'premise_quadric', 'args': [], 'reference': 'Q', 'value': matrix, 'depth': 0})

    def test_geometric_premise_dimensions_are_independently_required(self):
        from checker_proof import Check
        for operation, section, coordinates in [('premise_point', 'points', [1, 2, 3, 4]),
                                                ('premise_point', 'points', [1]),
                                                ('premise_plane', 'planes', [1, 2, 3]),
                                                ('premise_plane', 'planes', [1, 2, 3, 4, 5])]:
            with self.subTest(operation=operation, length=len(coordinates)):
                request = {'kind': 'proof', 'variables': [], section: {'P': coordinates},
                           'claim': {'relation': 'construct', 'operation': 'sphere', 'center': 'P', 'radius_squared': 1}}
                checker = Check(request, {'certificate': {'obligations': []}})
                with self.assertRaises(ValueError):
                    checker.verify_node({'id': 'p', 'op': operation, 'args': [], 'reference': 'P', 'value': coordinates, 'depth': 0})

    def test_three_independent_ray_parameters_are_proved_symbolically(self):
        from proof_probes import incidence_family
        from checker_proof import check_proof
        spec = incidence_family()
        result = solver()(spec)
        self.assertEqual(result['status'], 'PROVED')
        self.assertEqual(result['depth'], 5)
        check_proof(spec, result)

    def test_sphere_is_discovered_from_a_symbolic_surface_and_section(self):
        from proof_probes import metric_section_family
        result = solver()(metric_section_family())
        self.assertEqual(result['status'], 'PROVED')
        self.assertEqual(result['certificate']['claim']['ratio_squared'], '9/16')
        self.assertIn('sphere', [n['op'] for n in result['certificate']['nodes']])
        self.assertNotIn('sphere', metric_section_family()['claim'])

    def test_all_six_quadric_primitives_have_exact_checked_results(self):
        from proof_probes import primitive_requests
        for spec in primitive_requests():
            with self.subTest(operation=spec['claim']['operation']):
                result = solver()(spec)
                self.assertEqual(result['status'], 'PROVED')
                json.dumps(result, allow_nan=False)

    def test_universal_incidence_claim_produces_deep_spatial_witness(self):
        result = solver()(basic_request())
        self.assertEqual(result['status'], 'PROVED')
        self.assertGreaterEqual(result['depth'], 5)
        self.assertEqual(result['ambient_logical_minimum'], [])
        self.assertTrue(result['certificate']['nodes'])
        self.assertEqual(result['certificate']['claim']['relation'], 'collinear')
        json.dumps(result, allow_nan=False)

    def test_name_changes_and_premise_order_do_not_change_success(self):
        spec = basic_request()
        names = {x: 'r' + str(i) for i, x in enumerate(spec['points'])}
        spec['points'] = {names[k]: v for k, v in spec['points'].items()}
        spec['premises'] = [{'relation': 'collinear', 'points': [names[x] for x in p['points']]}
                            for p in reversed(spec['premises'])]
        spec['claim']['intersections'] = [
            [[names[x] for x in line] for line in pair]
            for pair in reversed(spec['claim']['intersections'])]
        self.assertEqual(solver()(spec)['status'], 'PROVED')

    def test_false_premise_is_not_silently_accepted(self):
        spec = basic_request()
        spec['points']['w'] = ['t', 7]
        self.assertEqual(solver()(spec)['status'], 'INCONCLUSIVE')

    def test_auxiliary_dag_is_not_an_allowed_input(self):
        spec = basic_request()
        spec['dag'] = []
        with self.assertRaises(ValueError):
            solver()(spec)

    def test_float_coordinates_are_rejected(self):
        spec = basic_request()
        spec['points']['a'][0] = 1.0
        with self.assertRaises(ValueError):
            solver()(spec)

    def test_ambiguous_premise_reference_is_rejected(self):
        spec = basic_request()
        spec['planes'] = {'a': [0, 0, 1, 0]}
        with self.assertRaises(ValueError):
            solver()(spec)

    def test_cancelled_input_denominator_keeps_its_domain(self):
        spec = basic_request()
        spec['points']['a'][0] = {'div': ['t', 't']}
        self.assertEqual(solver()(spec)['status'], 'INCONCLUSIVE')

    def test_independent_checker_accepts_all_synthesis_and_primitive_probes(self):
        from proof_probes import probes
        if not (HERE / 'checker_proof.py').exists():
            self.fail('independent proof checker is missing')
        from checker_proof import check_proof
        for spec in probes():
            with self.subTest(claim=spec['claim']['relation']):
                check_proof(spec, solver()(spec))

    def test_rotated_translated_symbolic_surface_family(self):
        from proof_probes import metric_section_family
        from checker_proof import check_proof
        spec = metric_section_family()
        q = Fraction
        rotation = [[q(1), q(0), q(0)], [q(0), q(3, 5), q(-4, 5)], [q(0), q(4, 5), q(3, 5)]]
        vertex = [q(2), q(-1), q(3)]
        diagonal = [q(1), q(1), q(-9, 16)]
        block = [[sum(rotation[i][k]*diagonal[k]*rotation[j][k] for k in range(3)) for j in range(3)] for i in range(3)]
        linear = [-sum(row[j]*vertex[j] for j in range(3)) for row in block]
        matrix = [row+[linear[i]] for i, row in enumerate(block)]+[linear+[-sum(x*y for x, y in zip(vertex, linear))]]
        normal = [sum(rotation[i][j]*[q(0), q(3,5), q(4,5)][j] for j in range(3)) for i in range(3)]
        spec['points']['v'] = [str(x) for x in vertex]
        spec['quadrics']['surface'] = [[str(x) for x in row] for row in matrix]
        spec['planes']['section'] = [str(x) for x in normal]+[{'sub': [{'neg': 'h'}, str(sum(x*y for x, y in zip(normal, vertex)))]}]
        result = solver()(spec)
        self.assertEqual(result['status'], 'PROVED')
        self.assertEqual(result['certificate']['claim']['ratio_squared'], '9/16')
        check_proof(spec, result)

    def test_projective_incidence_family_survives_affine_coordinate_changes(self):
        from checker_proof import check_proof
        for a, b, c, d in [(1, 2, 3, 5), (0, -1, 1, 0), (2, 0, 0, 3)]:
            spec = basic_request()
            spec['points'] = {name: [{'add': [2, {'mul': [a, xy[0]]}, {'mul': [b, xy[1]]}]},
                                     {'add': [-3, {'mul': [c, xy[0]]}, {'mul': [d, xy[1]]}]}]
                              for name, xy in spec['points'].items()}
            result = solver()(spec)
            self.assertEqual(result['status'], 'PROVED')
            check_proof(spec, result)

    def test_line_quadric_does_not_drop_a_vanishing_leading_coefficient(self):
        spec = {'kind': 'proof', 'variables': ['t'], 'points': {'o': [0, 0, 0]},
                'quadrics': {'q': [['t', 0, 0, 0], [0, 0, 0, '1/2'], [0, 0, 0, 0], [0, '1/2', 0, 0]]},
                'claim': {'relation': 'construct', 'operation': 'line_quadric', 'quadric': 'q', 'point': 'o', 'direction': [1, 0, 0]}}
        self.assertEqual(solver()(spec)['status'], 'INCONCLUSIVE')
        spec['assumptions'] = [{'relation': 'nonzero', 'expression': 't'}]
        result = solver()(spec)
        self.assertEqual(result['status'], 'PROVED')
        from checker_proof import check_proof
        check_proof(spec, result)

    def test_second_sphere_normalization_keeps_its_nonzero_coefficient(self):
        from proof_probes import primitive_requests
        from checker_proof import check_proof
        spec = primitive_requests()[4]
        spec['variables'] = ['t']
        spec['quadrics']['t'] = [[{'mul': ['t', entry]} for entry in row] for row in spec['quadrics']['t']]
        # Geometric and scalar identifiers must differ.
        spec['quadrics']['scaled'] = spec['quadrics'].pop('t')
        spec['claim']['second'] = 'scaled'
        self.assertEqual(solver()(spec)['status'], 'INCONCLUSIVE')
        spec['assumptions'] = [{'relation': 'nonzero', 'expression': 't'}]
        result = solver()(spec)
        self.assertEqual(result['status'], 'PROVED')
        check_proof(spec, result)


if __name__ == '__main__':
    unittest.main()
