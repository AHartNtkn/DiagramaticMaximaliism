import copy
import importlib.util
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

DEFAULT = pathlib.Path(__file__).resolve().parents[1] / 'Q67-verifier.py'
if not DEFAULT.exists():
    DEFAULT = pathlib.Path(__file__).resolve().parents[1] / 'Q67' / 'Q67-verifier.py'
PATH = pathlib.Path(os.environ.get('Q67_VERIFIER_PATH', DEFAULT))
if PATH.exists():
    SPEC = importlib.util.spec_from_file_location('q67_complete', PATH)
    MODULE = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(MODULE)
else:
    MODULE = None


class BundleTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(MODULE, 'Standalone Q67 verifier has not been assembled')

    def test_default_cli_replays_all_controls(self):
        run = subprocess.run([sys.executable, '-I', str(PATH)], text=True, capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result['status'], 'ok')
        self.assertGreaterEqual(result['cases'], 50)
        self.assertEqual(result['benchmark_groups'], 8)
        self.assertGreaterEqual(result['rejected_mutations'], result['cases'])

    def test_analyzer_rejects_unknown_native_protocol(self):
        with self.assertRaises(ValueError):
            MODULE.q_analyze({'kind':'convex','model':'faces','incidence':[[1]],'native_magic':True})

    def test_partial_claim_binds_numeric_type(self):
        spec = {'kind':'convex','model':'affine_points','points':[[0],[1]],
                'claims':[{'path':['minimum_mean_dimension'],'equals':True}]}
        with self.assertRaises(ValueError):
            MODULE.q_analyze(spec)

    def test_good_and_forged_claims_on_same_specification(self):
        spec = {'kind':'convex','model':'affine_points','points':[[0],[1]],
                'claims':[{'path':['minimum_mean_dimension'],'equals':1}]}
        self.assertEqual(MODULE.q_analyze(spec)['minimum_mean_dimension'], 1)
        spec['claims'][0]['equals'] = 0
        with self.assertRaises(ValueError):
            MODULE.q_analyze(spec)

    def test_inverse_obstructions_reject_forged_positive_realizations(self):
        targets = [('nonaffine_idempotent_latin','latin_affine_realization_exists'),
                   ('submodular-support-insufficient','canonical_base_equals_input_hull'),
                   ('mobius_closed_leaf_obstruction','global_leaf_submersion_exists')]
        for case_id, field in targets:
            with self.subTest(case=case_id):
                spec = copy.deepcopy(next(case for case in MODULE.q_cases() if case['id'] == case_id))
                spec['claims'] = [{'path':[field], 'equals':True}]
                with self.assertRaises(ValueError):
                    MODULE.q_analyze(spec)

    def test_unknown_claim_path_rejected(self):
        spec = {'kind':'convex','model':'affine_points','points':[[0],[1]],
                'claims':[{'path':['unproved_all_media_absorption'],'equals':True}]}
        with self.assertRaises(ValueError):
            MODULE.q_analyze(spec)

    def test_claim_path_cannot_index_a_string(self):
        with self.assertRaises(ValueError):
            MODULE.q_path({'kind':'affine_chain'}, ['kind',0])

    def test_record_roundtrip_and_forgery(self):
        spec = {'id':'two-points','kind':'convex','model':'affine_points','points':[[0],[1]]}
        record = MODULE.q_record(spec)
        self.assertTrue(MODULE.q_verify_record(record))
        record['result']['minimum_mean_dimension'] = 0
        with self.assertRaises(ValueError):
            MODULE.q_verify_record(record)

    def test_original_specification_binding(self):
        original = {'id':'p','kind':'convex','model':'affine_points','points':[[0],[1]]}
        alternate = {'id':'p','kind':'convex','model':'affine_points','points':[[0],[1],[2]]}
        record = MODULE.q_record(alternate)
        with self.assertRaises(ValueError):
            MODULE.q_verify_record(record, original)

    def test_mismatched_input_hash_rejected(self):
        record = MODULE.q_record({'kind':'convex','model':'affine_points','points':[[0],[1]]})
        record['spec_sha256'] = '0' * 64
        with self.assertRaises(ValueError):
            MODULE.q_verify_record(record)

    def test_unknown_record_fields_rejected(self):
        record = MODULE.q_record({'kind':'convex','model':'affine_points','points':[[0],[1]]})
        record['unverified_override'] = True
        with self.assertRaises(ValueError):
            MODULE.q_verify_record(record)

    def test_json_duplicate_keys_and_nonfinite_values_rejected(self):
        for text in ['{"kind":"convex","kind":"other"}','{"x":NaN}','{"x":0.5}']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                MODULE.q_loads(text)

    def test_empty_specification_batch_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.q_specs({'schema':'Q67.specifications.v1','cases':[]})

    def test_all_builtin_claims_and_certificates_roundtrip(self):
        for spec in MODULE.q_cases():
            with self.subTest(case=spec.get('id')):
                record = MODULE.q_record(spec)
                self.assertTrue(MODULE.q_verify_record(json.loads(json.dumps(record)), spec))

    def test_no_sibling_module_required_in_isolation(self):
        with tempfile.TemporaryDirectory() as folder:
            single = pathlib.Path(folder) / 'Q67-verifier.py'
            single.write_bytes(PATH.read_bytes())
            run = subprocess.run([sys.executable, '-I', str(single)], cwd=folder, text=True, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(json.loads(run.stdout)['status'], 'ok')

    def test_cli_analysis_verification_and_forgery_exit_codes(self):
        spec = {'schema':'Q67.specifications.v1','cases':[
            {'id':'x','kind':'convex','model':'entropy_ray','scale':'1/2'}]}
        with tempfile.TemporaryDirectory() as folder:
            input_file = pathlib.Path(folder) / 'specs.json'
            output_file = pathlib.Path(folder) / 'report.json'
            input_file.write_text(json.dumps(spec))
            run = subprocess.run([sys.executable, '-I', str(PATH),'analyze',str(input_file)], text=True, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            output_file.write_text(run.stdout)
            verified = subprocess.run([sys.executable, '-I', str(PATH),'verify',str(output_file),
                                       '--specifications',str(input_file)], text=True, capture_output=True)
            self.assertEqual(verified.returncode, 0, verified.stderr)
            forged = json.loads(run.stdout)
            forged['records'][0]['result']['finite_valued_entropic'] = True
            output_file.write_text(json.dumps(forged))
            rejected = subprocess.run([sys.executable, '-I', str(PATH),'verify',str(output_file),
                                      '--specifications',str(input_file)], text=True, capture_output=True)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertEqual(json.loads(rejected.stderr)['status'], 'rejected')


if __name__ == '__main__':
    unittest.main()

