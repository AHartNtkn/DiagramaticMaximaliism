"""Independent-product reading and same-instance exposure certificates."""

import copy
import importlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


class ProductContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for module in ('product', 'check_product', 'product_examples'):
            if importlib.util.find_spec(module) is None:
                raise AssertionError(module + ' is absent')
        cls.producer = staticmethod(importlib.import_module('product').analyze_product)
        cls.checker = staticmethod(importlib.import_module('check_product').check_product)
        cls.examples = importlib.import_module('product_examples')
        cls.specs = cls.examples.product_pair(2)
        cls.reports = tuple(cls.producer(spec) for spec in cls.specs)

    def test_same_nonconstant_input_task_and_full_layout_warrant_universe(self):
        table, geometry = self.specs
        for field in ('variables', 'center', 'radius', 'query_rows'):
            self.assertEqual(table['base'][field], geometry['base'][field])
        self.assertEqual(table['layout'], geometry['layout'])
        self.assertEqual(table['layout']['family']['interval'], ['1/4', '3/4'])
        self.assertEqual(table['initial_parameter'], geometry['initial_parameter'])
        for report in self.reports:
            self.assertGreater(report['base']['geometry']['query_rank'], 0)
            self.assertFalse(report['product_certificate']['auxiliary_literals_in_minimal_task_certificates'])

    def test_cost_burden_and_exposure_rankings_on_the_same_nonconstant_pair(self):
        table, geometry = [report['metrics'] for report in self.reports]
        self.assertEqual((table['sequential_cost'], geometry['sequential_cost']), (2, 4))
        self.assertEqual((table['parallel_cost'], geometry['parallel_cost']), (2, 1))
        self.assertEqual((table['initial_burden'], geometry['initial_burden']), (1, 1))
        self.assertEqual((table['final_burden'], geometry['final_burden']), (1, 0))
        self.assertEqual((table['unrefuted_initial_burden'], geometry['unrefuted_initial_burden']), (1, 0))
        self.assertEqual((table['exposed_initial_cues'], geometry['exposed_initial_cues']), (0, 1))
        self.assertEqual((table['gesture_dof'], geometry['gesture_dof']), (0, 1))

    def test_same_instance_layout_witnesses_and_preserved_area_identity(self):
        for report in self.reports:
            initial = {cue['primitive']: cue for cue in report['initial_cues']}
            artifact = initial['layout:geom:central_halfturn']
            self.assertEqual(artifact['class'], 'incidental')
            self.assertEqual(artifact['artifact_axis'], 'layout')
            self.assertEqual(artifact['artifact_axis'], 'layout')
            self.assertEqual(artifact['same_instance_alternative']['base_input'], 'unchanged')
            self.assertIsNotNone(artifact['same_instance_alternative']['layout_parameter'])
            quantities = {q['id']: q for q in report['layout']['quantities']['quantities']}
            self.assertEqual(quantities['total_area']['constant_value'], '1')
            self.assertEqual(quantities['offdiagonal_difference']['constant_value'], '0')
        self.assertIsNone(self.reports[0]['exposure_witnesses'][0]['reachable_false_parameter'])
        self.assertEqual(self.reports[1]['exposure_witnesses'][0]['reachable_false_parameter'],
                         {'kind': 'rational', 'value': '1/4'})

    def test_independent_checker_accepts_both_complete_reports(self):
        for spec, report in zip(self.specs, self.reports):
            result = self.checker(spec, report)
            self.assertEqual(result['auxiliary_cues'], 4)

    def test_checker_rejects_false_witness_outside_locked_protocol(self):
        altered = copy.deepcopy(self.reports[0])
        witness = altered['exposure_witnesses'][0]
        witness['reachable_false_parameter'] = {'kind': 'rational', 'value': '1/4'}
        witness['exposed'] = True
        altered['metrics']['exposed_initial_cues'] = 1
        altered['metrics']['unrefuted_initial_burden'] = 0
        with self.assertRaises(ValueError):
            self.checker(self.specs[0], altered)

    def test_checker_rejects_true_counterexample_and_forged_same_instance_marker(self):
        for change in ('false_parameter', 'same_instance', 'cost', 'protocol'):
            altered = copy.deepcopy(self.reports[1])
            if change == 'false_parameter':
                altered['initial_cues'][1]['same_instance_alternative']['layout_parameter'] = {
                    'kind': 'rational', 'value': '1/2'}
            elif change == 'same_instance':
                altered['trajectory']['base_input_fixed'] = False
            elif change == 'cost':
                altered['metrics']['sequential_cost'] = 1
            else:
                altered['trajectory']['protocol'] = 'locked_at_half'
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.checker(self.specs[1], altered)

    def test_rejects_nonconstant_auxiliary_query_and_constant_main_query(self):
        nonconstant = copy.deepcopy(self.specs[0])
        nonconstant['layout']['family']['extra_polynomials'] = [[-1, 2]]
        nonconstant['layout']['query_formula'] = {'extra': 0, 'relation': 'eq', 'value': 0}
        with self.assertRaises(ValueError):
            self.producer(nonconstant)
        constant = copy.deepcopy(self.specs[0])
        constant['base']['query_rows'] = []
        with self.assertRaises(ValueError):
            self.producer(constant)

    def test_rejects_endpoints_outside_selected_protocol(self):
        outside = copy.deepcopy(self.specs[0])
        outside['final_parameter'] = '1/4'
        with self.assertRaises(ValueError):
            self.producer(outside)

    def test_algebraic_reachable_counterexample_is_verified_without_sampling(self):
        from continuous_examples import algebraic_degeneracy
        spec = copy.deepcopy(self.specs[1])
        spec['name'] = 'product_algebraic_witness_test'
        spec['layout'] = algebraic_degeneracy()
        spec['initial_parameter'], spec['final_parameter'] = 1, 2
        report = self.producer(spec)
        self.assertEqual(report['metrics']['unrefuted_initial_burden'], 0)
        parameter = report['exposure_witnesses'][0]['reachable_false_parameter']
        self.assertEqual(parameter['kind'], 'algebraic')
        self.checker(spec, report)

    def test_emits_two_product_specs(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = self.examples.write_examples(directory, 2)
            self.assertEqual(len(paths), 2)
            for path in paths:
                spec = json.loads(Path(path).read_text())
                self.assertEqual(spec['mode'], 'product')


if __name__ == '__main__':
    unittest.main()
