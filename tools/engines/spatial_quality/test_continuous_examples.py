"""Full-continuum diagram costs, dissection invariants, and singular controls."""

import importlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

import sympy as sp


class ContinuousExampleContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if importlib.util.find_spec('continuous_examples') is None:
            raise AssertionError('continuous example generator is absent')
        cls.examples = importlib.import_module('continuous_examples')

    def test_full_open_box_ranking_inversion(self):
        from linear_scene import analyze_linear_scene
        table, geometry = self.examples.linear_pair(2)
        for field in ('variables', 'center', 'radius', 'query_rows'):
            self.assertEqual(table[field], geometry[field])
        self.assertEqual(table['variables'], ['a0', 'b0', 'a1', 'b1'])
        left, right = analyze_linear_scene(table), analyze_linear_scene(geometry)
        self.assertEqual(left['metrics']['sequential_cost'], 2)
        self.assertEqual(right['metrics']['sequential_cost'], 4)
        self.assertEqual(left['metrics']['parallel_cost'], 2)
        self.assertEqual(right['metrics']['parallel_cost'], 1)
        self.assertEqual(right['gesture_report']['degrees_of_freedom'], 4)
        self.assertEqual(right['gesture_report']['singularity_strata'][0]['codimension'], 2)

    def test_diagonal_dissection_full_and_locked_exposure(self):
        from continuous import analyze_continuous, decode_parameter
        spec = self.examples.diagonal_dissection()
        report = analyze_continuous(spec['family'])
        self.assertTrue(report['universal']['diagonal_symmetry'])
        self.assertTrue(report['universal']['outer_convex'])
        self.assertTrue(report['universal']['vertical_alignment'])
        self.assertFalse(report['universal']['central_halfturn'])
        positive = [cell for cell in report['cells'] if cell['truth']['central_halfturn']]
        self.assertEqual(len(positive), 1)
        self.assertEqual(decode_parameter(positive[0]['sample']), sp.Rational(1, 2))
        full, locked = report['gestures']
        self.assertTrue(full['nonuniversal_cue_exposure_complete'])
        self.assertFalse(locked['nonuniversal_cue_exposure_complete'])
        self.assertEqual(locked['unfalsified_nonuniversal_cues'], ['central_halfturn'])
        self.assertEqual((full['degrees_of_freedom'], locked['degrees_of_freedom']), (1, 0))

    def test_area_identities_derived_from_polygon_vertices(self):
        from quantities import quantity_report
        spec = self.examples.diagonal_dissection()
        result = quantity_report(spec['family'], spec['quantities'])
        records = {record['id']: record for record in result['quantities']}
        self.assertEqual(records['total_area']['coefficients'], ['1'])
        self.assertEqual(records['total_area']['constant_value'], '1')
        self.assertEqual(records['offdiagonal_difference']['coefficients'], ['0'])
        variable = records['first_minus_second']
        self.assertEqual(variable['coefficients'], ['0', '-1', '2'])
        self.assertFalse(variable['globally_constant'])
        self.assertFalse(variable['gestures'][0]['invariant'])
        self.assertTrue(variable['gestures'][1]['invariant'])
        self.assertEqual(variable['gestures'][1]['constant_value'], '0')
        self.assertNotEqual(*variable['counterexample']['values'])

    def test_crossing_the_symmetry_wall_preserves_only_actual_invariants(self):
        from continuous import analyze_continuous, decode_parameter
        from quantities import quantity_report
        spec = self.examples.asymmetric_dissection()
        report = analyze_continuous(spec['family'])
        self.assertFalse(report['universal']['diagonal_symmetry'])
        true_cells = [cell for cell in report['cells'] if cell['truth']['diagonal_symmetry']]
        self.assertEqual([decode_parameter(cell['sample']) for cell in true_cells], [sp.Rational(1, 2)])
        values = {record['id']: record for record in quantity_report(spec['family'], spec['quantities'])['quantities']}
        self.assertEqual(values['total_area']['constant_value'], '1')
        self.assertEqual(values['offdiagonal_difference']['coefficients'], ['-1/2', '1'])
        self.assertFalse(values['offdiagonal_difference']['globally_constant'])

    def test_nonzero_translation_retains_quarter_areas(self):
        from continuous import analyze_continuous
        from quantities import quantity_report
        spec = self.examples.translated_half_split()
        report = analyze_continuous(spec['family'])
        self.assertEqual(report['gestures'][0]['degrees_of_freedom'], 1)
        self.assertTrue(all(report['globally_constant'].values()))
        quantities = quantity_report(spec['family'], spec['quantities'])['quantities']
        areas = [record for record in quantities if record['id'].startswith('area_')]
        self.assertEqual(len(areas), 4)
        self.assertTrue(all(record['constant_value'] == '1/4' for record in areas))

    def test_irrational_degeneracy_is_an_actual_isolated_false_stratum(self):
        from continuous import analyze_continuous, decode_parameter
        spec = self.examples.algebraic_degeneracy()
        report = analyze_continuous(spec['family'])
        false_cells = [cell for cell in report['cells'] if not cell['truth']['parallel']]
        self.assertEqual(len(false_cells), 1)
        parameter = false_cells[0]['sample']
        self.assertEqual(parameter['kind'], 'algebraic')
        self.assertEqual(sp.simplify(decode_parameter(parameter)**2 - 2), 0)
        self.assertEqual(len(report['boundaries']), 1)

    def test_quantity_counterexample_does_not_assume_different_endpoint_values(self):
        from quantities import quantity_report
        family = {
            'scene': {'points': {'a': [0, 0], 'b': [2, 0], 'c': [0, [0, 1, -1]]},
                      'polygons': {'triangle': ['a', 'b', 'c']}},
            'primitives': [], 'interval': [0, 1],
            'gestures': [{'id': 'whole', 'interval': [0, 1]}, {'id': 'point', 'interval': ['1/2', '1/2']}],
        }
        record = quantity_report(family, [{'id': 'area', 'terms': [[1, 'triangle']]}])['quantities'][0]
        self.assertEqual(record['coefficients'], ['0', '1', '-1'])
        self.assertEqual(record['counterexample']['parameters'], ['0', '1/2'])
        self.assertEqual(record['counterexample']['values'], ['0', '1/4'])
        self.assertFalse(record['gestures'][0]['invariant'])
        self.assertEqual(record['gestures'][1]['constant_value'], '1/4')

    def test_quantity_schema_rejects_unknown_polygons_and_bad_gestures(self):
        from quantities import quantity_report
        spec = self.examples.diagonal_dissection()
        with self.assertRaises(ValueError):
            quantity_report(spec['family'], [{'id': 'bad', 'terms': [[1, 'absent']]}])
        with self.assertRaises(ValueError):
            quantity_report(spec['family'], [{'id': 'dup', 'terms': []}, {'id': 'dup', 'terms': []}])
        family = {**spec['family'], 'gestures': [{'id': 'outside', 'interval': [0, 1]}]}
        with self.assertRaises(ValueError):
            quantity_report(family, spec['quantities'])

    def test_emits_complete_json_specs(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = self.examples.write_examples(directory, 2)
            self.assertEqual(len(paths), 6)
            specs = [json.loads(Path(path).read_text()) for path in paths]
            self.assertEqual(sum(spec['mode'] == 'linear' for spec in specs), 2)
            self.assertEqual(sum(spec['mode'] == 'continuous' for spec in specs), 4)
            self.assertTrue(all(spec.get('query_formula') is True for spec in specs if spec['mode'] == 'continuous'))


if __name__ == '__main__':
    unittest.main()
