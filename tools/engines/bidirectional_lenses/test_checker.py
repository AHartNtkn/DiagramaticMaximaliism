"""Independent-checker acceptance and forged-certificate rejection tests."""

import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import checker


HERE = Path(__file__).resolve().parent


def canonical_digest(value):
    payload = json.dumps(value, sort_keys=True, separators=(',', ':'),
                         ensure_ascii=True, allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


class CheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.all_source = json.loads((HERE / 'fixtures' / 'controls.json').read_text())
        cls.all_certificate = json.loads((HERE / 'certificates' / 'controls.cert.json').read_text())

    def pair(self, name='constant_complement'):
        world = next(w for w in self.all_source['worlds'] if w['id'] == name)
        report = next(w for w in self.all_certificate['worlds'] if w['id'] == name)
        source = {'schema': 'q73-source-v1', 'worlds': [copy.deepcopy(world)], 'lp_models': []}
        certificate = {'schema': 'q73-certificate-v1', 'source_sha256': canonical_digest(source),
                       'worlds': [copy.deepcopy(report)], 'lp_models': []}
        return source, certificate

    def rehash(self, source, certificate):
        certificate['source_sha256'] = canonical_digest(source)
        for world, claim in zip(source['worlds'], certificate['worlds']):
            claim['source_sha256'] = canonical_digest(world)

    def reject(self, source, certificate, reason=None):
        if reason is None:
            with self.assertRaises((ValueError, KeyError, TypeError, IndexError)):
                checker.verify(source, certificate)
        else:
            with self.assertRaisesRegex(ValueError, reason):
                checker.verify(source, certificate)

    def test_finite_replays_have_exact_counts_and_math_scope(self):
        source = copy.deepcopy(self.all_source)
        certificate = copy.deepcopy(self.all_certificate)
        source['lp_models'] = []
        certificate['lp_models'] = []
        certificate['source_sha256'] = canonical_digest(source)
        result = checker.verify(source, certificate)
        self.assertEqual((result['finite_worlds'], result['states'], result['updates'], result['dependency_queries']),
                         (9, 128, 8598, 3768))
        scopes = {item['id']: item for item in result['mathematical_domains']}
        self.assertTrue(scopes['history_s4']['verified'])
        self.assertEqual(scopes['constant_complement']['scope'], 'declared-relation-only')

    def test_correct_product_quotient_accepted(self):
        source, certificate = self.pair()
        self.assertEqual(checker.verify(source, certificate)['status'], 'verified')
        lens = certificate['worlds'][0]['lenses'][0]
        self.assertTrue(lens['total_set_lens_exists'])
        self.assertGreater(lens['fiber_sizes'][0], 1)

    def lp_pair(self, name):
        item = next(item for item in self.all_source['lp_models'] if item['id'] == name)
        report = next(item for item in self.all_certificate['lp_models'] if item['id'] == name)
        source = {'schema': 'q73-source-v1', 'worlds': [], 'lp_models': [copy.deepcopy(item)]}
        certificate = {'schema': 'q73-certificate-v1', 'source_sha256': canonical_digest(source),
                       'worlds': [], 'lp_models': [copy.deepcopy(report)]}
        return source, certificate

    def test_full_continuous_certificate_replay(self):
        result = checker.verify(self.all_source, self.all_certificate)
        self.assertEqual(result['lp_models'], 9)
        self.assertTrue(all(item['result'] for item in result['lp_checks']))

    def test_forged_lp_gap_and_incomplete_face_rejected(self):
        source, certificate = self.lp_pair('rectangle_unique')
        certificate['lp_models'][0]['analysis']['primal']['value'] = '999'
        self.reject(source, certificate, 'optimal value')
        source, certificate = self.lp_pair('duplicate_constraints')
        face = certificate['lp_models'][0]['analysis']['dual']['optimal_face']
        self.assertGreater(len(face['vertices']), 1)
        face['vertices'].pop()
        self.reject(source, certificate, 'dual optimal face')

    def test_forged_lp_infeasibility_rejected(self):
        source, certificate = self.lp_pair('primal_infeasible')
        claim = certificate['lp_models'][0]['analysis']['primal']
        claim['farkas'] = ['0'] * len(claim['farkas'])
        self.reject(source, certificate, 'Farkas scalar')

    def test_forged_global_lp_provenance_partition_rejected(self):
        source, certificate = self.lp_pair('rectangle_unique')
        dependency = certificate['lp_models'][0]['dependencies'][0]
        self.assertTrue(dependency['critical_values'])
        dependency['critical_values'].pop()
        self.reject(source, certificate, 'critical parameter')

    def test_forged_euclidean_minimum_certificate_rejected(self):
        source, certificate = self.lp_pair('duplicate_constraints')
        nearest = certificate['lp_models'][0]['nearest'][0]
        self.assertEqual(nearest['status'], 'feasible')
        nearest['distance_squared'] = '999'
        self.reject(source, certificate, 'squared distance')

    def test_forged_individual_law_ledger_rejected(self):
        source, certificate = self.pair()
        rows = certificate['worlds'][0]['law_ledger']
        joint = next(row for row in rows if row['kind'] == 'projection_membership')
        joint['panes'][0]['violations'] += 1
        self.reject(source, certificate, 'law_ledger')

    def test_known_planarity_law_cannot_be_rebound_to_a_weaker_predicate(self):
        source, certificate = self.pair('planarity_k5_boundary')
        law = next(law for law in source['worlds'][0]['laws'] if law['id'] == 'planarity_for_geometric_dual')
        law['kind'] = 'pane_grammar'
        law['pane'] = 0
        del law['panes']
        self.rehash(source, certificate)
        self.reject(source, certificate, 'reserved law predicate binding')

    def test_portable_rational_input_grammar(self):
        valid = {'1/-2': '-1/2', '+.5e1': '5', '  -3 / -6\t': '1/2', '1e-400': '1/' + '1' + '0' * 400}
        for source, expected in valid.items():
            self.assertEqual(str(checker._ck_fraction(source)), expected)
        invalid = ['1/2/3', '1_000', '\u00851\u0085', '1\u0085/2', '\ufeff1\ufeff', '\x1c1\x1c', '1\x1c/2', True, 0.5, 9007199254740992]
        for source in invalid:
            with self.subTest(source=repr(source)), self.assertRaises(ValueError):
                checker._ck_fraction(source)

    def test_nonportable_semantic_numbers_rejected(self):
        for value in (0.0, 9007199254740992):
            source, certificate = self.pair()
            source['worlds'][0]['panes'][0]['targets'].append(value)
            self.rehash(source, certificate)
            self.reject(source, certificate)

    def test_forged_rendered_graph_route_rejected(self):
        source, certificate = self.pair('plane_graph_minors')
        scene = source['worlds'][0]['panes'][0]['scenes'][0]
        route = next(node for node in scene['nodes'] if node['tag'] == 'polyline')
        route['attrs']['points'] = '0,0 0,0'
        self.rehash(source, certificate)
        self.reject(source, certificate)

    def test_forged_sync_state_rejected(self):
        source, certificate = self.pair()
        report = certificate['worlds'][0]
        update = next(item for item in report['updates'] if item['selected'] != item['source'])
        update['selected'] = update['source']
        self.reject(source, certificate, 'selected')

    def test_forged_fiber_cardinality_rejected(self):
        source, certificate = self.pair()
        certificate['worlds'][0]['updates'][0]['fiber_size'] += 1
        self.reject(source, certificate, 'fiber_size')

    def test_broken_putput_cannot_be_claimed_lawful(self):
        source, certificate = self.pair('unique_fixed_minimizer')
        lens = certificate['worlds'][0]['lenses'][0]
        self.assertFalse(lens['PutPut'])
        self.assertIsNotNone(lens['putput_counterexample'])
        lens['PutPut'] = True
        lens['putput_counterexample'] = None
        self.reject(source, certificate, 'PutPut')

    def test_symmetry_obstruction_cannot_be_erased(self):
        source, certificate = self.pair('history_s3')
        update = next(item for item in certificate['worlds'][0]['updates']
                      if item['equivariant_any_lift_obstructed'])
        update['equivariant_any_lift_obstructed'] = False
        self.reject(source, certificate, 'equivariant_any_lift_obstructed')

    def test_missing_dependency_rejected(self):
        source, certificate = self.pair()
        item = next(item for item in certificate['worlds'][0]['dependencies']
                    if any(item['targets'].values()))
        pane = next(pane for pane, marks in item['targets'].items() if marks)
        item['targets'][pane].pop()
        self.reject(source, certificate, 'targets')

    def test_spurious_dependency_rejected_even_for_vacuous_edit(self):
        source, certificate = self.pair('permutation_s3')
        item = next(item for item in certificate['worlds'][0]['dependencies'] if item['vacuous'])
        pane = next(iter(item['targets']))
        item['targets'][pane].append('invented-mark')
        self.reject(source, certificate, 'targets')

    def test_forged_absorption_count_rejected(self):
        source, certificate = self.pair()
        certificate['worlds'][0]['absorption']['panes'][0]['raw_coupling_violations'] = 0
        self.reject(source, certificate, 'raw_coupling_violations')

    def test_extra_missing_and_boolean_number_claims_rejected(self):
        source, certificate = self.pair()
        extra = copy.deepcopy(certificate)
        extra['claimed_universal_theorem'] = True
        self.reject(source, extra, 'unexpected')
        missing = copy.deepcopy(certificate)
        del missing['worlds'][0]['lenses']
        self.reject(source, missing, 'keys')
        wrong_type = copy.deepcopy(certificate)
        wrong_type['worlds'][0]['updates'][0]['pane'] = False
        self.reject(source, wrong_type, 'pane')

    def test_source_digest_rejected(self):
        source, certificate = self.pair()
        source['worlds'][0]['title'] = 'changed'
        self.reject(source, certificate, 'digest')

    def test_duplicate_states_and_unknown_targets_rejected(self):
        source, certificate = self.pair()
        source['worlds'][0]['states'].append(copy.deepcopy(source['worlds'][0]['states'][0]))
        self.rehash(source, certificate)
        self.reject(source, certificate, 'Duplicate state')
        source, certificate = self.pair()
        source['worlds'][0]['states'][0]['views'][0] = 'undeclared'
        self.rehash(source, certificate)
        self.reject(source, certificate, 'outside target')

    def test_nonfunctional_observation_rejected_before_claim_check(self):
        source, certificate = self.pair()
        world = source['worlds'][0]
        first = world['states'][0]
        other = next(state for state in world['states'][1:] if state['views'][0] == first['views'][0])
        mark = next(iter(other['features'][0]))
        other['features'][0][mark] = 'inconsistent'
        self.rehash(source, certificate)
        self.reject(source, certificate, 'function of pane value')

    def test_inexact_metric_rejected(self):
        source, certificate = self.pair()
        source['worlds'][0]['states'][0]['metric'][0] = 0.25
        self.rehash(source, certificate)
        self.reject(source, certificate, 'rational')

    def test_invalid_action_rejected(self):
        source, certificate = self.pair('history_s3')
        world = source['worlds'][0]
        action = world['group'][0]['stateAction']
        names = list(action)
        action[names[0]] = action[names[1]]
        self.rehash(source, certificate)
        self.reject(source, certificate, 'not a permutation')

    def test_false_domain_mathematics_rejected(self):
        source, certificate = self.pair('permutation_s3')
        source['worlds'][0]['mathematics']['n'] = 4
        self.rehash(source, certificate)
        self.reject(source, certificate, 'Mathematical input invalid')

    def test_strict_json_loader_rejects_duplicate_keys_and_nan(self):
        with tempfile.TemporaryDirectory() as temporary:
            file = Path(temporary) / 'bad.json'
            file.write_text('{"schema": 1, "schema": 2}')
            with self.assertRaisesRegex(ValueError, 'Duplicate JSON'):
                checker._ck_load(file)
            file.write_text('{"number": NaN}')
            with self.assertRaisesRegex(ValueError, 'Non-finite'):
                checker._ck_load(file)

    def test_isolated_cli_and_manifest_then_tamper_rejection(self):
        source, certificate = self.pair()
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            executable = directory / 'checker.py'
            executable.write_bytes((HERE / 'checker.py').read_bytes())
            for name in ('engine.py', 'compiler.py', 'worlds.py', 'lp_backend.py', 'domain_check.py'):
                (directory / name).write_text('raise RuntimeError("sibling import forbidden")\n')
            source_path, certificate_path = directory / 'source.json', directory / 'certificate.json'
            source_path.write_text(json.dumps(source))
            certificate_path.write_text(json.dumps(certificate))
            manifest = {'schema': 'q73-freeze-v1',
                        'files': {'checker.py': hashlib.sha256(executable.read_bytes()).hexdigest()}}
            manifest_path = directory / 'freeze-manifest.json'
            manifest_path.write_text(json.dumps(manifest))
            arguments = [sys.executable, '-I', str(executable), str(source_path), str(certificate_path),
                         '--manifest', str(manifest_path)]
            environment = dict(os.environ, PYTHONPATH=str(directory))
            result = subprocess.run(arguments, cwd=directory, env=environment, text=True,
                                    capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            answer = json.loads(result.stdout)
            self.assertEqual(answer['status'], 'verified')
            self.assertEqual(answer['freeze_manifest']['files'], 1)
            executable.write_text(executable.read_text() + '\n')
            result = subprocess.run(arguments, cwd=directory, env=environment, text=True,
                                    capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 1)
            self.assertIn('Frozen source digest differs', result.stderr)


if __name__ == '__main__':
    unittest.main()
