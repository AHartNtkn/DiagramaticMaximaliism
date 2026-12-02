"""Ordinary mathematical soundness regressions for the independent checker."""

from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import json
import unittest

import checker
import engine


ROOT = Path(__file__).resolve().parent


class CheckerSoundnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures = {}
        for path in sorted((ROOT / 'probes').glob('*.json')):
            data = json.loads(path.read_text())
            cls.fixtures[path.name] = data, engine.solve(data)

    def fixture(self, name):
        data, certificate = self.fixtures[name]
        return deepcopy(data), deepcopy(certificate)

    def assert_invalid(self, data, certificate):
        with self.assertRaises(ValueError):
            checker.check(data, certificate)

    def certified_row(self, certificate):
        return next(row for row in certificate['rows'] if row['status'] == 'CERTIFIED')

    def atlas_row(self, certificate):
        return next(row for row in certificate['rows'] if row['kind'] == 'atlas')

    def test_all_reference_certificates_verify(self):
        for name, (data, certificate) in self.fixtures.items():
            with self.subTest(probe=name):
                self.assertTrue(checker.check(data, certificate))

    def test_lowering_source_degree_excludes_previously_certified_rows(self):
        data, old = self.fixture('01_compression_refinement.json')
        data.setdefault('search', {})['source_degree'] = 0
        restricted = engine.solve(data)
        self.assertTrue(all(row['status'] == 'INCONCLUSIVE' for row in restricted['rows']))
        self.assertTrue(checker.check(data, restricted))
        self.assert_invalid(data, old)
        restricted['rows'] = old['rows']
        self.assert_invalid(data, restricted)

    def test_incorrect_decoder_identity_is_rejected(self):
        data, certificate = self.fixture('01_compression_refinement.json')
        row = self.certified_row(certificate)
        dimension = len(row['bounds'])
        row['decoders'][0].append(['1', [0] * dimension])
        self.assert_invalid(data, certificate)

    def test_incorrect_raw_chart_factorization_is_rejected(self):
        data, certificate = self.fixture('01_compression_refinement.json')
        record = next(item for item in certificate['chart_analysis'] if item['status'] == 'CERTIFIED')
        record['decoders'][0] = []
        self.assert_invalid(data, certificate)

    def test_fibre_witness_must_belong_to_source(self):
        data, certificate = self.fixture('01_compression_refinement.json')
        row = next(row for row in certificate['rows'] if row['status'] == 'FIBRE_COLLISION')
        row['collision']['left'][0] = '999'
        self.assert_invalid(data, certificate)

    def test_fibre_witness_requires_distinct_task_values(self):
        data, certificate = self.fixture('01_compression_refinement.json')
        row = next(row for row in certificate['rows'] if row['status'] == 'FIBRE_COLLISION')
        row['collision']['right'] = list(row['collision']['left'])
        self.assert_invalid(data, certificate)

    def test_resolution_obstruction_requires_task_separation(self):
        data, certificate = self.fixture('06_resolution_impossibility.json')
        row = next(row for row in certificate['rows'] if row.get('resolution') == 'IMPOSSIBLE')
        row['quantization_collision']['right'] = list(row['quantization_collision']['left'])
        self.assert_invalid(data, certificate)

    def test_derivative_bound_is_recomputed(self):
        data, certificate = self.fixture('03_modality_flip.json')
        self.certified_row(certificate)['lipschitz'][0] = '0'
        self.assert_invalid(data, certificate)

    def test_noise_enlarged_image_bounds_are_recomputed(self):
        data, certificate = self.fixture('08_rational_chart.json')
        row = self.certified_row(certificate)
        row['bounds'][0][0] = str(Fraction(row['bounds'][0][0]) + 1)
        self.assert_invalid(data, certificate)

    def test_margin_and_quality_are_recomputed(self):
        data, certificate = self.fixture('03_modality_flip.json')
        self.certified_row(certificate)['margin'] = '100'
        self.assert_invalid(data, certificate)
        data, certificate = self.fixture('03_modality_flip.json')
        self.certified_row(certificate)['quality'][-1] = '-100'
        self.assert_invalid(data, certificate)

    def test_atlas_inverse_must_be_two_sided(self):
        data, certificate = self.fixture('04_linked_atlas.json')
        row = self.atlas_row(certificate)
        row['inverses'][0][0]['num'].append(['1', [0, 0]])
        self.assert_invalid(data, certificate)

    def test_atlas_transition_identity_is_checked(self):
        data, certificate = self.fixture('04_linked_atlas.json')
        row = self.atlas_row(certificate)
        row['transitions']['forward'][0]['num'].append(['1', [0, 0]])
        self.assert_invalid(data, certificate)

    def test_algebraic_identity_cannot_hide_transition_pole(self):
        for direction in ('forward', 'backward'):
            with self.subTest(direction=direction):
                data, certificate = self.fixture('04_linked_atlas.json')
                transition = self.atlas_row(certificate)['transitions'][direction][0]
                for field in ('num', 'den'):
                    for _, exponent in transition[field]:
                        exponent[0] += 1
                self.assert_invalid(data, certificate)

    def test_transition_denominator_safety_can_follow_an_exact_identity(self):
        x, y, one = [['1', [1, 0]]], [['1', [0, 1]]], [['1', [0, 0]]]
        data = {
            'version': 1, 'variables': ['x', 'y'],
            'domain': {'boxes': [[['-99/100', '-49/50'], [0, 1]]]},
            'tasks': [{'id': 'coordinates', 'observables': [x, y], 'tolerance': '1'}],
            'charts': [{'id': 'A', 'map': [{'num': x, 'den': one + y}, y]},
                       {'id': 'B', 'map': [x, {'num': y, 'den': one + x}]}],
            'profiles': [{'id': 'exact', 'h': '0'}], 'atlas': True,
        }
        certificate = engine.solve(data)
        self.assertEqual(sum(row['kind'] == 'atlas' for row in certificate['rows']), 2)
        self.assertTrue(checker.check(data, certificate))

    def test_atlas_member_bounds_are_checked(self):
        data, certificate = self.fixture('04_linked_atlas.json')
        self.atlas_row(certificate)['bounds'][0][0][1] = '999'
        self.assert_invalid(data, certificate)

    def test_atlas_switch_charge_is_checked(self):
        data, certificate = self.fixture('04_linked_atlas.json')
        row = self.atlas_row(certificate)
        row['work'] = str(Fraction(row['work']) - Fraction(1, 2))
        self.assert_invalid(data, certificate)

    def test_frontier_membership_and_completeness_are_checked(self):
        data, certificate = self.fixture('02_three_task_divergence.json')
        certificate['frontiers'][0]['candidates'] = []
        self.assert_invalid(data, certificate)
        data, certificate = self.fixture('07_high_degree_inconclusive.json')
        certificate['frontiers'][0]['complete'] = True
        self.assert_invalid(data, certificate)

    def test_false_dominance_and_flip_are_rejected(self):
        data, certificate = self.fixture('03_modality_flip.json')
        edge = certificate['dominance'][0]
        edge['better'], edge['worse'] = edge['worse'], edge['better']
        self.assert_invalid(data, certificate)
        data, certificate = self.fixture('03_modality_flip.json')
        flip = certificate['flips'][0]
        flip['first_winner'], flip['second_winner'] = flip['second_winner'], flip['first_winner']
        self.assert_invalid(data, certificate)

    def test_rank_lower_bounds_are_recomputed(self):
        for kind in ('affine_decoder_rank', 'task_jacobian_rank'):
            with self.subTest(kind=kind):
                data, certificate = self.fixture('04_linked_atlas.json')
                universal = next(item for item in certificate['universal'] if item['type'] == kind)
                universal['rank'] += 1
                self.assert_invalid(data, certificate)

    def test_jacobian_witness_must_be_strictly_interior(self):
        data, certificate = self.fixture('04_linked_atlas.json')
        universal = next(item for item in certificate['universal'] if item['type'] == 'task_jacobian_rank')
        universal['point'][0] = data['domain']['boxes'][0][0][0]
        self.assert_invalid(data, certificate)

    def test_continuous_family_bound_is_recomputed(self):
        data, certificate = self.fixture('04_linked_atlas.json')
        universal = next(item for item in certificate['universal'] if item['type'] == 'shear_atlas_bound')
        universal['single_lipschitz_lower'] = str(Fraction(universal['single_lipschitz_lower']) + 1)
        self.assert_invalid(data, certificate)

    def test_input_rational_pole_cannot_be_erased(self):
        data = {
            'version': 1, 'variables': ['x'], 'domain': {'boxes': [[[-1, 1]]]},
            'tasks': [{'id': 'constant', 'observables': [[['1', [0]]]], 'tolerance': '0'}],
            'charts': [{'id': 'ratio', 'map': [{'num': [['1', [1]]], 'den': [['1', [1]]]}]}],
            'profiles': [{'id': 'exact', 'h': '0'}],
        }
        certificate = engine.solve(data)
        self.assertTrue(checker.check(data, certificate))
        certificate['charts'][0]['map'][0] = {'num': [['1', [0]]], 'den': [['1', [0]]]}
        self.assert_invalid(data, certificate)

    def test_minimum_degree_claim_uses_independent_linear_algebra(self):
        data = {
            'version': 1, 'variables': ['x'], 'domain': {'boxes': [[[0, 1]]]},
            'tasks': [{'id': 'square', 'observables': [[['1', [2]]]], 'tolerance': '1'}],
            'charts': [{'id': 'redundant', 'map': [[['1', [1]]], [['1', [2]]]]}],
            'profiles': [{'id': 'exact', 'h': '0'}],
        }
        certificate = engine.solve(data)
        self.assertTrue(checker.check(data, certificate))
        row = certificate['rows'][0]
        row.update(decoders=[[['1', [2, 0]]]], degree=2, work='2', lipschitz=['2'],
                   quality=[0, 0, 2, '2', 2, '2', '-1'])
        self.assert_invalid(data, certificate)

    def test_lower_dimensional_source_cannot_claim_ambient_minimum(self):
        data, _ = self.fixture('01_compression_refinement.json')
        n = len(data['variables'])
        data['domain']['constraints'] = [{'poly': [['1', [1] + [0] * (n - 1)]], 'relation': 'eq'}]
        certificate = engine.solve(data)
        self.assertTrue(checker.check(data, certificate))
        self.certified_row(certificate)['minimal_degree'] = True
        self.assert_invalid(data, certificate)

    def test_inconclusive_reason_is_verified(self):
        data, certificate = self.fixture('07_high_degree_inconclusive.json')
        row = next(row for row in certificate['rows'] if row['status'] == 'INCONCLUSIVE')
        row['reason'] = 'sensor_dimension_mismatch'
        self.assert_invalid(data, certificate)

    def test_unranked_row_cannot_assert_unverified_metrics(self):
        data, certificate = self.fixture('07_high_degree_inconclusive.json')
        row = next(row for row in certificate['rows'] if row['status'] == 'INCONCLUSIVE')
        row['degree'] = 0
        self.assert_invalid(data, certificate)

    def test_complete_frontier_requires_declared_canonical_decoder_policy(self):
        for constrained in (False, True):
            with self.subTest(constrained=constrained):
                data = {
                    'version': 1, 'variables': ['x'], 'domain': {'boxes': [[[0, 1]]]},
                    'tasks': [{'id': 'read', 'observables': [[['1', [1]]]], 'tolerance': '1'}],
                    'charts': [{'id': 'R', 'map': [[['1', [1]]], [['2', [1]]]]},
                               {'id': 'S', 'map': [[['1', [1]]]]}],
                    'profiles': [{'id': 'grid', 'h': '1/4'}],
                }
                if constrained:
                    data['domain']['constraints'] = [{'poly': [['1', [1]]], 'relation': 'ge'}]
                certificate = engine.solve(data)
                self.assertTrue(checker.check(data, certificate))
                row = next(row for row in certificate['rows'] if row['chart'] == 'R')
                row.update(decoders=[[['1', [1, 0]]]], lipschitz=['1'], errors=['1/8'], margin='7/8',
                           quality=[0, 0, 1, '1', 2, '1', '-7/8'])
                certificate['frontiers'][0]['candidates'] = ['S']
                certificate['dominance'] = [{'task': 'read', 'profile': 'grid', 'better': 'S', 'worse': 'R'}]
                self.assert_invalid(data, certificate)
                certificate = engine.solve(data)
                raw = next(item for item in certificate['chart_analysis'] if item['chart'] == 'R')
                raw['decoders'] = [[['1', [1, 0]]]]
                self.assert_invalid(data, certificate)

    def test_floats_in_certificate_are_rejected(self):
        data, certificate = self.fixture('03_modality_flip.json')
        self.certified_row(certificate)['work'] = float(1)
        self.assert_invalid(data, certificate)


if __name__ == '__main__':
    unittest.main()
