"""Mathematical acceptance tests for the independent certificate checker."""
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from model import (Oracle, Problem, Term, claim_truth, fixed_supports,
                   minimal_sets, serialize_dag, truth_supports, verify_outputs)


def eq(lhs, rhs=0):
    return {'op': '=', 'lhs': lhs, 'rhs': rhs}


def fixture_spec():
    return {
        'version': 'Q104/1', 'parameters': [], 'domain': True,
        'premises': {'A': {'sort': 'Point', 'coordinates': [0, 0]}},
        'policy': {'constructors': [], 'max_depth': 0},
        'claim': {'binders': [{'name': 'W', 'sort': 'Point'}],
                  'predicate': {'op': 'and', 'args': [
                      eq(['coord', 'W', 0]), eq(['coord', 'W', 1])]}}}


def proof_fixture(spec, outputs):
    problem, oracle = Problem(spec), Oracle(record=True)
    verification = verify_outputs(problem, outputs, problem.active, oracle)
    proof = {'dag': serialize_dag(outputs), 'depth': verification['depth'],
             'vacuous': not oracle.valid(problem.base())['satisfiable'],
             'verification': verification,
             'supports': fixed_supports(problem, outputs, oracle)}
    claims = truth_supports(problem, oracle)
    claim_rows = {frozenset(row['axioms']): row for row in claims['table']}
    policy_rows = []
    for row in proof['supports']['table']:
        item = {key: row[key] for key in ('axioms', 'consistent', 'valid')}
        if row['valid']:
            item['basis'] = 'emitted-dag'
        else:
            semantic = claim_rows[frozenset(row['axioms'])]
            if semantic['valid']:
                raise AssertionError('this fixture needs an explicitly supplied alternative-policy proof')
            item['basis'] = 'false-claim'
            item['counterexample'] = semantic['decision']['counterexample']
        policy_rows.append(item)
    policy = {'scope': 'bounded-policy-construction-existence', 'complete': True,
              'table': policy_rows,
              'minimal': minimal_sets([row['axioms'] for row in policy_rows if row['valid']]),
              'minimal_consistent': minimal_sets([row['axioms'] for row in policy_rows
                                                  if row['valid'] and row['consistent']])}
    return {'version': 'Q104-certificate/1', 'input': spec, 'status': 'PROVED',
            'proof': proof, 'claim_supports': claims, 'policy_supports': policy,
            'queries': oracle.queries,
            'search': {'complete': False, 'generated': 1, 'retained': 1, 'checks': 1}}


def false_fixture(spec):
    problem, oracle = Problem(spec), Oracle(record=True)
    truth = claim_truth(problem, problem.axiom_names, oracle)
    return {'version': 'Q104-certificate/1', 'input': spec, 'status': 'FALSE_CLAIM',
            'active_consistent': oracle.valid(problem.base())['satisfiable'],
            'reference_consistent': oracle.valid(problem.base(problem.axiom_names))['satisfiable'],
            'truth': truth, 'queries': oracle.queries,
            'search': {'complete': False, 'generated': 0, 'retained': 0, 'checks': 0}}


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('checker'),
                             'independent mathematical checker must exist')
        import checker
        self.checker = checker

    def test_accepts_a_native_premise_witness(self):
        certificate = proof_fixture(fixture_spec(), {'W': Term('premise', (), 'A')})
        result = self.checker.verify(certificate)
        self.assertEqual(result['status'], 'VERIFIED')
        self.assertEqual(result['certified_status'], 'PROVED')

    def test_empty_domain_is_explicit_vacuous_validity(self):
        spec = fixture_spec()
        spec['domain'] = False
        spec['claim']['predicate'] = eq(['coord', 'W', 0], 1)
        certificate = proof_fixture(spec, {'W': Term('premise', (), 'A')})
        self.assertTrue(certificate['proof']['vacuous'])
        result = self.checker.verify(certificate)
        self.assertEqual(result['certified_status'], 'PROVED')
        self.assertTrue(result['vacuous'])
        certificate['proof']['vacuous'] = False
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_rejects_a_claimed_depth_different_from_the_dag(self):
        certificate = proof_fixture(fixture_spec(), {'W': Term('premise', (), 'A')})
        certificate['proof']['depth'] = 1
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_checks_the_supplied_counterexample_value(self):
        spec = fixture_spec()
        spec['parameters'] = ['t']
        spec['claim'] = {'binders': [], 'predicate': {
            'op': '>', 'lhs': ['square', {'param': 't'}], 'rhs': 0}}
        certificate = false_fixture(spec)
        self.assertEqual(self.checker.verify(certificate)['certified_status'], 'FALSE_CLAIM')
        certificate['truth']['counterexample']['values'] = ['1']
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_checks_algebraic_counterexamples_against_the_domain(self):
        spec = fixture_spec()
        spec['parameters'] = ['t']
        spec['domain'] = {'op': 'and', 'args': [
            eq(['square', {'param': 't'}], 2),
            {'op': '>', 'lhs': {'param': 't'}, 'rhs': 0}]}
        spec['claim'] = {'binders': [], 'predicate': {
            'op': '<=', 'lhs': {'param': 't'}, 'rhs': 0}}
        certificate = false_fixture(spec)
        self.assertEqual(self.checker.verify(certificate)['certified_status'], 'FALSE_CLAIM')
        certificate['truth']['counterexample']['values'] = ['0']
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_regular_locus_counterexample_keeps_its_pivot_condition(self):
        spec = fixture_spec()
        spec['parameters'] = ['g']
        spec['claim']['predicate'] = {'op': 'and', 'args': [
            eq(['*', {'param': 'g'}, ['coord', 'W', 0]], 1),
            eq(['coord', 'W', 1]),
            {'op': '<', 'lhs': ['coord', 'W', 0], 'rhs': 0}]}
        certificate = false_fixture(spec)
        self.assertEqual(certificate['truth']['method'], 'linear-unique-counterexample')
        self.assertEqual(self.checker.verify(certificate)['certified_status'], 'FALSE_CLAIM')
        certificate['truth']['counterexample']['values'] = ['0']
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_semantic_witness_cannot_hide_an_extra_cancelled_pole(self):
        spec = fixture_spec()
        spec['parameters'] = ['t']
        spec['claim']['predicate']['args'].append({
            'op': '>', 'lhs': ['square', {'param': 't'}], 'rhs': 0})
        certificate = false_fixture(spec)
        witness = certificate['truth']['semantic_witness']['@output0_0']
        witness['denominator'] = [['1', [['t', 1]]]]
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_checks_minimal_nonvacuous_supports(self):
        spec = fixture_spec()
        spec['parameters'] = ['g']
        spec['axioms'] = {'nonnegative': {'op': '>=', 'lhs': {'param': 'g'}, 'rhs': 0}}
        spec['active_axioms'] = ['nonnegative']
        spec['claim'] = {'binders': [], 'predicate': {
            'op': '>=', 'lhs': {'param': 'g'}, 'rhs': 0}}
        certificate = proof_fixture(spec, {})
        self.assertEqual(self.checker.verify(certificate)['certified_status'], 'PROVED')
        certificate['proof']['supports']['minimal_consistent'] = [[]]
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_checks_bounded_policy_supports_independently(self):
        certificate = proof_fixture(fixture_spec(), {'W': Term('premise', (), 'A')})
        self.assertEqual(self.checker.verify(certificate)['certified_status'], 'PROVED')
        certificate['policy_supports']['minimal_consistent'] = []
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_fixed_claim_and_policy_supports_have_different_antichains(self):
        import engine
        spec = fixture_spec()
        spec['parameters'] = ['t']
        spec['premises']['B'] = {'sort': 'Point', 'coordinates': [1, 0]}
        left = {'op': '<=', 'lhs': {'param': 't'}, 'rhs': 1}
        right = {'op': '>=', 'lhs': {'param': 't'}, 'rhs': 0}
        spec['axioms'] = {'left': left, 'right': right}
        spec['claim']['predicate'] = {'op': 'and', 'args': [
            eq(['coord', 'W', 1]), {'op': 'or', 'args': [
                {'op': 'and', 'args': [eq(['coord', 'W', 0]), left]},
                {'op': 'and', 'args': [eq(['coord', 'W', 0], 1), right]}]}]}
        certificate = engine.solve(spec)
        self.assertEqual(certificate['status'], 'PROVED')
        self.assertEqual(certificate['proof']['supports']['minimal_consistent'], [['left']])
        self.assertEqual(certificate['claim_supports']['minimal_consistent'], [[]])
        self.assertEqual(certificate['policy_supports']['minimal_consistent'], [['left'], ['right']])
        bases = {frozenset(row['axioms']): row['basis'] for row in certificate['policy_supports']['table']}
        self.assertEqual(bases[frozenset()], 'exhaustive-search')
        self.assertEqual(bases[frozenset(['left'])], 'emitted-dag')
        self.assertEqual(bases[frozenset(['right'])], 'alternative-dag')
        self.assertEqual(self.checker.verify(certificate)['certified_status'], 'PROVED')
        changed = copy.deepcopy(certificate)
        alternative = next(row for row in changed['policy_supports']['table'] if row['basis'] == 'alternative-dag')
        alternative['dag'] = changed['proof']['dag']
        with self.assertRaises(ValueError):
            self.checker.verify(changed)

    def test_reconstructs_undefined_intermediate_steps(self):
        spec = fixture_spec()
        spec['parameters'] = ['t']
        spec['premises'] = {
            'L': {'sort': 'Line', 'coefficients': [0, 1, 0]},
            'M': {'sort': 'Line', 'coefficients': [{'param': 't'}, 1, -1]}}
        spec['policy'] = {'constructors': ['meet'], 'max_depth': 1}
        spec['claim']['predicate'] = eq(['coord', 'W', 1])
        output = Term('meet', (Term('premise', (), 'L'), Term('premise', (), 'M')))
        problem, oracle = Problem(spec), Oracle(record=True)
        audit = verify_outputs(problem, {'W': output}, problem.active, oracle)
        certificate = {'version': 'Q104-certificate/1', 'input': spec,
                       'status': 'REJECTED_NON_TOTAL_CONSTRUCTION',
                       'candidate': serialize_dag({'W': output}), 'audit': audit,
                       'queries': oracle.queries}
        self.assertEqual(self.checker.verify(certificate)['certified_status'],
                         'REJECTED_NON_TOTAL_CONSTRUCTION')
        certificate['audit']['total'] = True
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_rejects_false_taint_classification_of_a_legal_dag(self):
        spec = fixture_spec()
        certificate = {'version': 'Q104-certificate/1', 'input': spec,
                       'status': 'REJECTED_POST_HOC_TAINT',
                       'candidate': {'nodes': [{'id': 'n0', 'op': 'answer', 'args': []}],
                                     'outputs': {'W': 'n0'}},
                       'reason': 'undeclared operation', 'queries': []}
        self.assertEqual(self.checker.verify(certificate)['certified_status'],
                         'REJECTED_POST_HOC_TAINT')
        certificate['candidate'] = serialize_dag({'W': Term('premise', (), 'A')})
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_pure_excess_depth_is_invalid_construction_not_taint(self):
        import engine
        import probes
        spec = probes.projection(depth=1)
        a, b, p = (Term('premise', (), name) for name in ('A', 'B', 'P'))
        foot = Term('project', (p, Term('join', (a, b))))
        certificate = engine.audit(spec, serialize_dag({'H': foot}))
        self.assertEqual(certificate['status'], 'REJECTED_INVALID_CONSTRUCTION')
        self.assertEqual(self.checker.verify(certificate)['certified_status'],
                         'REJECTED_INVALID_CONSTRUCTION')
        certificate['status'] = 'REJECTED_POST_HOC_TAINT'
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_invalid_premise_signature_does_not_refute_true(self):
        import engine
        spec = fixture_spec()
        spec['parameters'] = ['t']
        spec['premises'] = {'L': {'sort': 'Line', 'coefficients': [{'param': 't'}, 0, 0]}}
        spec['claim'] = {'binders': [], 'predicate': True}
        for operation in (engine.solve, lambda value: engine.audit(value, {'nodes': [], 'outputs': {}})):
            certificate = operation(spec)
            self.assertEqual(certificate['status'], 'REJECTED_NON_TOTAL_PREMISES')
            self.assertEqual(self.checker.verify(certificate)['certified_status'],
                             'REJECTED_NON_TOTAL_PREMISES')
            certificate['premise_check']['counterexample']['values'] = ['1']
            with self.assertRaises(ValueError):
                self.checker.verify(certificate)
        false_target = copy.deepcopy(spec)
        false_target['claim']['predicate'] = False
        with self.assertRaises(ValueError):
            self.checker.verify(false_fixture(false_target))
        spec['domain'] = {'op': '!=', 'lhs': {'param': 't'}, 'rhs': 0}
        certificate = engine.solve(spec)
        self.assertEqual(certificate['status'], 'PROVED')
        self.assertEqual(self.checker.verify(certificate)['certified_status'], 'PROVED')

    def test_semantic_consistency_requires_wellformed_premise_instances(self):
        import engine
        spec = fixture_spec()
        spec['parameters'] = ['t']
        spec['premises'] = {'L': {'sort': 'Line', 'coefficients': [{'param': 't'}, 0, 0]}}
        spec['claim'] = {'binders': [], 'predicate': True}
        spec['axioms'] = {'nonzero': {'op': '!=', 'lhs': {'param': 't'}, 'rhs': 0},
                          'zero': eq({'param': 't'})}
        spec['active_axioms'] = ['nonzero']
        certificate = engine.solve(spec)
        self.assertEqual(certificate['status'], 'PROVED')
        semantic = {frozenset(row['axioms']): row for row in certificate['claim_supports']['table']}
        fixed = {frozenset(row['axioms']): row for row in certificate['proof']['supports']['table']}
        policy = {frozenset(row['axioms']): row for row in certificate['policy_supports']['table']}
        self.assertFalse(semantic[frozenset(['zero'])]['consistent'])
        self.assertTrue(fixed[frozenset(['zero'])]['consistent'])
        self.assertTrue(policy[frozenset(['zero'])]['consistent'])
        self.assertEqual(self.checker.verify(certificate)['certified_status'], 'PROVED')

    def test_an_oracle_channel_cannot_be_classified_as_pure_invalidity(self):
        import engine
        spec = fixture_spec()
        dag = {'nodes': [{'id': 'n0', 'op': 'oracle', 'args': []}],
               'outputs': {'W': 'n0'}}
        certificate = engine.audit(spec, dag)
        self.assertEqual(certificate['status'], 'REJECTED_POST_HOC_TAINT')
        self.assertEqual(self.checker.verify(certificate)['certified_status'],
                         'REJECTED_POST_HOC_TAINT')
        certificate['status'] = 'REJECTED_INVALID_CONSTRUCTION'
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_native_observation_rejection_is_distinct_from_undefinedness(self):
        spec = fixture_spec()
        spec['claim']['predicate'] = eq(['coord', 'W', 0], 1)
        problem, oracle = Problem(spec), Oracle(record=True)
        outputs = {'W': Term('premise', (), 'A')}
        audit = verify_outputs(problem, outputs, problem.active, oracle)
        certificate = {'version': 'Q104-certificate/1', 'input': spec,
                       'status': 'REJECTED_NATIVE_OBSERVATION',
                       'candidate': serialize_dag(outputs), 'audit': audit,
                       'queries': oracle.queries}
        self.assertEqual(self.checker.verify(certificate)['certified_status'],
                         'REJECTED_NATIVE_OBSERVATION')
        certificate['status'] = 'REJECTED_NON_TOTAL_CONSTRUCTION'
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_independently_exhausts_a_negative_finite_policy(self):
        spec = fixture_spec()
        spec['claim']['predicate'] = {'op': 'and', 'args': [
            eq(['coord', 'W', 0], 1), eq(['coord', 'W', 1])]}
        problem, oracle = Problem(spec), Oracle(record=True)
        truth = claim_truth(problem, problem.active, oracle)
        certificate = {'version': 'Q104-certificate/1', 'input': spec,
                       'status': 'NO_CONSTRUCTION_IN_POLICY', 'truth': truth,
                       'active_consistent': True, 'reference_consistent': True,
                       'reference_truth': copy.deepcopy(truth),
                       'queries': oracle.queries,
                       'search': {'complete': True, 'generated': 1, 'retained': 1, 'checks': 1}}
        result = self.checker.verify(certificate)
        self.assertEqual(result['certified_status'], 'NO_CONSTRUCTION_IN_POLICY')
        certificate['input']['premises']['A']['coordinates'][0] = 1
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_exhaustion_label_requires_actual_exhaustion(self):
        spec = fixture_spec()
        spec['claim']['predicate'] = eq(['coord', 'W', 0], 1)
        problem, oracle = Problem(spec), Oracle(record=True)
        truth = claim_truth(problem, problem.active, oracle)
        certificate = {'version': 'Q104-certificate/1', 'input': spec,
                       'status': 'NO_CONSTRUCTION_IN_POLICY', 'truth': truth,
                       'active_consistent': True, 'reference_consistent': True,
                       'reference_truth': copy.deepcopy(truth), 'queries': oracle.queries,
                       'search': {'complete': False, 'generated': 1, 'retained': 1, 'checks': 1}}
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_budget_result_does_not_certify_a_mathematical_outcome(self):
        import engine
        certificate = engine.solve(fixture_spec(), budget=0)
        result = self.checker.verify(certificate)
        self.assertEqual(result['certified_status'], 'INCONCLUSIVE')
        self.assertIsNone(result['mathematical_conclusion'])

    def test_checks_the_signs_in_supplied_exact_queries(self):
        spec = fixture_spec()
        spec['parameters'] = ['t']
        spec['claim'] = {'binders': [], 'predicate': {
            'op': '>', 'lhs': ['square', {'param': 't'}], 'rhs': 0}}
        certificate = false_fixture(spec)
        self.assertEqual(self.checker.verify(certificate)['certified_status'], 'FALSE_CLAIM')
        query = next(q for q in certificate['queries'] if q['polynomials'])
        terminal = next(c for c in query['cad']['cells'] if c['level'] == len(query['variables']))
        terminal['signs'][0] = 1 if terminal['signs'][0] != 1 else -1
        with self.assertRaises(ValueError):
            self.checker.verify(certificate)

    def test_irrational_circle_branch_is_verified_exactly(self):
        spec = fixture_spec()
        spec['premises']['B'] = {'sort': 'Point', 'coordinates': [1, 0]}
        spec['policy'] = {'constructors': ['circle', 'circle_circle'], 'max_depth': 2,
                          'branches': ['+', '-']}
        spec['claim']['predicate'] = {'op': 'and', 'args': [
            eq(['quadrance', 'A', 'W'], 1), eq(['quadrance', 'B', 'W'], 1),
            {'op': '>', 'lhs': ['coord', 'W', 1], 'rhs': 0}]}
        a, b = Term('premise', (), 'A'), Term('premise', (), 'B')
        left, right = Term('circle', (a, b)), Term('circle', (b, a))
        certificate = proof_fixture(spec, {'W': Term('circle_circle', (left, right), '+')})
        result = self.checker.verify(certificate)
        self.assertEqual(result['certified_status'], 'PROVED')

    def test_standalone_checker_has_no_producer_dependency(self):
        certificate = proof_fixture(fixture_spec(), {'W': Term('premise', (), 'A')})
        source = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as folder:
            for name in ('checker.py', 'model.py', 'geometry.py', 'exact.py'):
                shutil.copyfile(source / name, Path(folder) / name)
            result = subprocess.run([sys.executable, '-I', str(Path(folder) / 'checker.py')],
                                    input=json.dumps(certificate), text=True,
                                    capture_output=True, timeout=30, check=False)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(json.loads(result.stdout)['certified_status'], 'PROVED')

    def test_every_contrasting_producer_result_passes_independent_checking(self):
        import engine
        import probes
        for name, spec in probes.catalogue().items():
            with self.subTest(probe=name):
                certificate = engine.solve(spec, budget=50000)
                expected, unused = probes.EXPECTED[name]
                self.assertEqual(certificate['status'], expected)
                result = self.checker.verify(certificate)
                self.assertEqual(result['certified_status'], expected)


if __name__ == '__main__':
    unittest.main()
