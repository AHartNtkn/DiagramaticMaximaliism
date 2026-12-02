import unittest
import engine
import probes


class ProbeTests(unittest.TestCase):
    def test_all_contrasting_requests(self):
        for name, spec in probes.catalogue().items():
            with self.subTest(probe=name):
                result = engine.solve(spec, budget=50000)
                status, depth = probes.EXPECTED[name]
                self.assertEqual(result['status'], status)
                if depth is not None:
                    self.assertEqual(result['proof']['depth'], depth)

    def test_projection_renaming(self):
        request = probes.rename(probes.projection(), {'t': 'renamed_parameter', 'A': 'origin', 'B': 'endpoint', 'P': 'source', 'H': 'foot'})
        result = engine.solve(request)
        self.assertEqual(result['status'], 'PROVED')
        self.assertEqual(result['proof']['depth'], 2)

    def test_projection_affine_coordinate_change(self):
        result = engine.solve(probes.shear_chart(probes.projection()))
        self.assertEqual(result['status'], 'PROVED')
        self.assertEqual(result['proof']['depth'], 2)

    def test_quadratic_affine_coordinate_change(self):
        result = engine.solve(probes.shear_chart(probes.equilateral()))
        self.assertEqual(result['status'], 'PROVED')
        self.assertEqual(result['proof']['depth'], 2)

    def test_all_minimal_named_axiom_supports(self):
        result = engine.solve(probes.ambient())
        self.assertEqual(result['proof']['supports']['minimal_consistent'], [['positive_metric']])
        self.assertEqual(result['claim_supports']['minimal_consistent'], [['positive_metric']])
        self.assertEqual(result['policy_supports']['minimal_consistent'], [['positive_metric']])
        self.assertEqual(len(result['proof']['supports']['table']), 4)

    def test_generic_meet_rejected_at_missing_stratum(self):
        success = engine.solve(probes.intersection(True))
        result = engine.audit(probes.intersection(False), success['proof']['dag'])
        self.assertEqual(result['status'], 'REJECTED_NON_TOTAL_CONSTRUCTION')
        self.assertIsNotNone(result['audit']['counterexample'])

    def test_answer_channel_not_a_constructor(self):
        dag = {'nodes': [{'id': 'answer', 'op': 'oracle', 'args': []}], 'outputs': {'H': 'answer'}}
        result = engine.audit(probes.projection(), dag)
        self.assertEqual(result['status'], 'REJECTED_POST_HOC_TAINT')

    def test_policy_support_can_use_an_alternative_to_the_audited_dag(self):
        spec = probes.intersection(True)
        spec['domain'] = True
        spec['premises']['O'] = probes.point(0, 0)
        spec['premises']['M']['coefficients'][2] = 0
        spec['axioms'] = {'nonparallel': probes.relation('!=', {'param': 't'})}
        candidate = {'nodes': [{'id': 'l', 'premise': 'L'}, {'id': 'm', 'premise': 'M'},
                               {'id': 'x', 'op': 'meet', 'args': ['l', 'm']}], 'outputs': {'X': 'x'}}
        result = engine.audit(spec, candidate)
        self.assertEqual(result['status'], 'PROVED')
        self.assertEqual(result['proof']['supports']['minimal_consistent'], [['nonparallel']])
        self.assertEqual(result['claim_supports']['minimal_consistent'], [[]])
        self.assertEqual(result['policy_supports']['minimal_consistent'], [[]])


if __name__ == '__main__':
    unittest.main()
