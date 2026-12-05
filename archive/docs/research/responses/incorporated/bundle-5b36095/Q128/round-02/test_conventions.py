"""Portable semantic and corruption tests. Run: python -m unittest -v test_conventions.py."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from convention_synthesis import apply_program, load_json, nand_programs, synthesize

HERE = Path(__file__).resolve().parent


class ConventionsTests(unittest.TestCase):
    def verifier(self):
        path = HERE / 'verify_certificate.py'
        self.assertTrue(path.is_file(), 'The independent certificate verifier is absent')
        spec = importlib.util.spec_from_file_location('certificate_checker', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_nand_programs_have_the_declared_truth_functions(self):
        programs = nand_programs()
        self.assertEqual(set(programs), set(range(16)))
        for truth, program in programs.items():
            actual = sum(apply_program(program, x, y, 1) << (2*x+y)
                         for x in (0, 1) for y in (0, 1))
            self.assertEqual(actual, truth)
        self.assertEqual([programs[x]['gate_count'] for x in (8,14,6,9)], [2,3,4,5])

    def test_five_fixtures_are_independently_verified(self):
        verify = self.verifier().verify_certificate
        expected = [('chain4', None, 2, 2), ('boolean3', None, 2, 12),
                    ('klein4', None, 6, 12), ('m3', None, 0, 0), ('m3', ['f'], 2, 12)]
        for name, use, families, layouts in expected:
            with self.subTest(name=name, use=use):
                source = load_json(HERE / (name + '.json'))
                verdict = verify(source, synthesize(source, use), use)
                self.assertTrue(verdict['verified'])
                self.assertEqual(verdict['families'], families)
                self.assertEqual(verdict['minimum_layouts'], layouts)

    def test_arbitrary_native_names_and_empty_use_are_supported(self):
        verify = self.verifier().verify_certificate
        source = {'elements': ['left|name', 'δ'], 'operations': [
            {'name': 'arbitrary_native_operation', 'table': [0,1,1,0]}]}
        self.assertTrue(verify(source, synthesize(source))['verified'])
        self.assertTrue(verify(source, synthesize(source, []), [])['verified'])
        singleton = {'elements': ['only'], 'operations': []}
        self.assertTrue(verify(singleton, synthesize(singleton))['verified'])

    def test_omitted_basis_or_tied_layout_is_rejected(self):
        verify = self.verifier().verify_certificate
        source = load_json(HERE / 'klein4.json')
        certificate = synthesize(source)
        for field in ('families', 'layouts'):
            bad = deepcopy(certificate)
            (bad['families'] if field == 'families' else bad['families'][0]['layouts']).pop()
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify(source, bad)

    def test_tampered_predicate_program_layout_shortcut_and_cost_are_rejected(self):
        verify = self.verifier().verify_certificate
        source = load_json(HERE / 'boolean3.json')
        certificate = synthesize(source)
        for mutation in ('predicate', 'rejection', 'program', 'layout', 'shortcut', 'cost', 'work',
                         'physical_contract', 'extra_physical_field', 'coverage', 'omitted_coverage',
                         'accounting_scope'):
            bad = deepcopy(certificate)
            if mutation == 'predicate':
                bad['predicate_audit'][0]['true_indices'] = []
            elif mutation == 'rejection':
                row = next(r for r in bad['predicate_audit'] if 'rejection' in r)
                row['rejection']['output_bits'] = [0, 0]
            elif mutation == 'program':
                bad['nand_library']['6']['output'] = 0
            elif mutation == 'layout':
                bad['families'][0]['layouts'][0]['source_masks'][0] ^= 1
            elif mutation == 'shortcut':
                row = bad['families'][0]['layouts'][0]['shortcuts']['f']['longer']
                row['valid'], row['failure'] = True, None
            elif mutation == 'cost':
                bad['families'][0]['layouts'][0]['cost_vector'][0] = 999
            elif mutation == 'work':
                bad['finding_work']['full_native_compatibility_pair_test_bound'] -= 1
            elif mutation == 'physical_contract':
                bad['physical']['operation_price'] = 'All native operations cost zero'
            elif mutation == 'extra_physical_field':
                bad['physical']['cross_site_wires'] = True
            elif mutation == 'coverage':
                bad['coverage']['program_scope'] = 'All mixed NAND and extent programs'
            elif mutation == 'omitted_coverage':
                del bad['coverage']['omissions']
            else:
                bad['finding_work']['accounting_scope'] = 'All CPU operations counted exactly'
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                verify(source, bad)

    def test_valid_but_nonminimum_nand_program_is_rejected(self):
        verify = self.verifier().verify_certificate
        source = load_json(HERE / 'chain4.json')
        bad = synthesize(source)
        program = bad['nand_library']['12']
        program['gates'].append([0, 0])
        program['gate_count'] = 1
        with self.assertRaises(ValueError):
            verify(source, bad)

    def test_malformed_data_and_silently_changed_use_are_rejected(self):
        verify = self.verifier().verify_certificate
        source = load_json(HERE / 'm3.json')
        certificate = synthesize(source, ['f'])
        for malformed in (None, [], {}, {'schema': 'invented'}):
            with self.subTest(malformed=malformed), self.assertRaises(ValueError):
                verify(source, malformed, ['f'])
        with self.assertRaises(ValueError):
            verify(source, certificate)
        with self.assertRaises(ValueError):
            verify(dict(source, renderers=['ruler']), certificate, ['f'])

    def test_s3_has_only_nonseparating_scalar_signatures(self):
        checker = self.verifier()
        source = checker.make_s3_source()
        certificate = synthesize(source)
        verdict = checker.verify_certificate(source, certificate)
        self.assertTrue(verdict['verified'])
        self.assertEqual(certificate['statistics']['admitted_predicates'], 2)
        self.assertEqual(certificate['statistics']['induced_signatures'], 2)
        self.assertEqual(certificate['families'], [])
        self.assertTrue(all(row['inseparable_pairs'] for row in certificate['signatures']))

    def test_cli_works_from_another_working_directory(self):
        self.verifier()
        with tempfile.TemporaryDirectory() as directory:
            source, certificate = Path(directory) / 'source.json', Path(directory) / 'certificate.json'
            source.write_text(json.dumps({'elements':['a','b'], 'operations':[
                {'name':'combine', 'table':[0,1,1,0]}]}), encoding='utf-8')
            build = subprocess.run([sys.executable, str(HERE / 'convention_synthesis.py'), str(source), str(certificate)],
                                   cwd=directory, capture_output=True, text=True)
            self.assertEqual(build.returncode, 0, build.stderr)
            check = subprocess.run([sys.executable, str(HERE / 'verify_certificate.py'), str(source), str(certificate)],
                                   cwd=directory, capture_output=True, text=True)
            self.assertEqual(check.returncode, 0, check.stderr)
            self.assertTrue(json.loads(check.stdout)['verified'])


if __name__ == '__main__':
    unittest.main()
