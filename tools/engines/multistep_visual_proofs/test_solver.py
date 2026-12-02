import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


def eq(a, b=0):
    return {'op': '=', 'lhs': a, 'rhs': b}


def projection(depth=2):
    return {
        'version': 'Q104/1', 'parameters': ['t'], 'domain': True,
        'premises': {
            'A': {'sort': 'Point', 'coordinates': [0, 0]},
            'B': {'sort': 'Point', 'coordinates': [1, {'param': 't'}]},
            'P': {'sort': 'Point', 'coordinates': [0, 1]}},
        'policy': {'constructors': ['join', 'project'], 'max_depth': depth},
        'claim': {'binders': [{'name': 'H', 'sort': 'Point'}], 'predicate': {'op': 'and', 'args': [
            eq(['orient', 'A', 'B', 'H']), eq(['dot', 'H', 'P', 'A', 'B']),
            {'op': '>=', 'lhs': ['quadrance', 'P', 'H'], 'rhs': 0}]}}}


class SolverTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('engine'), 'claim-only synthesizer must exist')
        import engine
        self.engine = engine

    def test_projection_depth_two(self):
        result = self.engine.solve(projection())
        self.assertEqual(result['status'], 'PROVED')
        self.assertEqual(result['proof']['depth'], 2)

    def test_projection_depth_one_exhaustion(self):
        result = self.engine.solve(projection(1))
        self.assertEqual(result['status'], 'NO_CONSTRUCTION_IN_POLICY')
        self.assertTrue(result['search']['complete'])

    def test_false_claim_counterexample(self):
        spec = projection()
        spec['claim'] = {'binders': [], 'predicate': {'op': '>', 'lhs': ['pow', {'param': 't'}, 2], 'rhs': 0}}
        result = self.engine.solve(spec)
        self.assertEqual(result['status'], 'FALSE_CLAIM')
        self.assertIsNotNone(result['truth']['counterexample'])

    def test_budget_is_inconclusive(self):
        result = self.engine.solve(projection(), budget=0)
        self.assertEqual(result['status'], 'INCONCLUSIVE')

    def test_runtime_resource_exhaustion_is_inconclusive(self):
        for exception in (MemoryError, RecursionError):
            with self.subTest(exception=exception.__name__):
                with patch.object(self.engine, 'search', side_effect=exception()):
                    result = self.engine.solve(projection())
                self.assertEqual(result['status'], 'INCONCLUSIVE')
                self.assertFalse(result['search']['complete'])
                self.assertIn(exception.__name__, result['reason'])
                candidate = {'nodes': [{'id': 'p', 'premise': 'P'}],
                             'outputs': {'H': 'p'}}
                with patch.object(self.engine, 'verify_outputs', side_effect=exception()):
                    result = self.engine.audit(projection(), candidate)
                self.assertEqual(result['status'], 'INCONCLUSIVE')

    def test_invalid_json_reports_invalid_input(self):
        with tempfile.TemporaryDirectory() as directory:
            request = Path(directory) / 'invalid.json'
            request.write_text('{', encoding='utf-8')
            with patch('sys.stderr') as output:
                self.assertEqual(self.engine.main([str(request)]), 2)
            self.assertIn('INVALID_INPUT', ''.join(call.args[0] for call in output.write.call_args_list))

    def test_axiom_failure_is_distinct(self):
        spec = projection()
        spec['parameters'] = ['s']
        spec['premises']['B']['coordinates'] = [1, 0]
        spec['metric'] = [1, 0, {'param': 's'}]
        spec['axioms'] = {'positive': {'op': '>', 'lhs': {'param': 's'}, 'rhs': 0}}
        spec['active_axioms'] = []
        result = self.engine.solve(spec)
        self.assertEqual(result['status'], 'INSUFFICIENT_AMBIENT_AXIOMS')

    def test_empty_domain_success_is_explicitly_vacuous(self):
        spec = projection()
        spec['domain'] = False
        result = self.engine.solve(spec)
        self.assertEqual(result['status'], 'PROVED')
        self.assertIs(result['proof'].get('vacuous'), True)

    def test_depth_violation_is_not_mislabeled_as_an_answer_channel(self):
        candidate = self.engine.solve(projection())['proof']['dag']
        result = self.engine.audit(projection(1), candidate)
        self.assertEqual(result['status'], 'REJECTED_INVALID_CONSTRUCTION')

    def test_non_total_premise_is_not_a_false_claim(self):
        spec = {'version': 'Q104/1', 'parameters': ['t'], 'domain': True,
                'premises': {'L': {'sort': 'Line', 'coefficients': [{'param': 't'}, 0, 0]}},
                'policy': {'constructors': [], 'max_depth': 0},
                'claim': {'binders': [], 'predicate': True}}
        result = self.engine.solve(spec)
        self.assertEqual(result['status'], 'REJECTED_NON_TOTAL_PREMISES')
        self.assertEqual(result['premise_check']['counterexample'], {'variables': ['t'], 'values': ['0']})
        spec['domain'] = {'op': '!=', 'lhs': {'param': 't'}, 'rhs': 0}
        self.assertEqual(self.engine.solve(spec)['status'], 'PROVED')


if __name__ == '__main__':
    unittest.main()
