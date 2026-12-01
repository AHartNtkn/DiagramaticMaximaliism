"""A geometric certificate must determine the verdict without an outcome label."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import checker


class UnlabelledReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        archive = json.loads((ROOT / 'results/bundle.json').read_bytes())['items']
        training = json.loads((ROOT / 'claims/training.json').read_bytes())['items']
        cls.records = {
            row['id']: {'claim': row['result']['claim'], 'certificate': row['result']['certificate']}
            for row in archive
        }
        cls.training = training

    def test_isolated_checker_infers_all_sixty_verdicts_without_labels(self):
        self.assertEqual(len(self.training), 60)
        self.assertEqual(set(self.records), {row['id'] for row in self.training})
        # Only source claims, their certificates and opaque row ordinals cross
        # into the isolated process. Expected outcomes stay in this test.
        bundle = {'items': [
            {'id': ordinal, 'claim': row['claim'], 'result': self.records[row['id']]}
            for ordinal, row in enumerate(self.training)
        ]}
        sources = {'items': [
            {'id': ordinal, 'claim': row['claim']} for ordinal, row in enumerate(self.training)
        ]}
        with TemporaryDirectory(prefix='q62-unlabelled-test-') as tmp:
            directory = Path(tmp)
            shutil.copyfile(ROOT / 'checker.py', directory / 'checker.py')
            (directory / 'records.json').write_text(json.dumps(bundle), encoding='utf-8')
            (directory / 'sources.json').write_text(json.dumps(sources), encoding='utf-8')
            process = subprocess.run(
                [sys.executable, '-I', 'checker.py', 'records.json', '--geometry-only',
                 '--training', 'sources.json'],
                cwd=directory, capture_output=True, text=True,
            )
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        result = json.loads(process.stdout)
        self.assertTrue(result['accepted'])
        self.assertEqual((result['certified'], result['uncertified']), (60, 0))
        self.assertEqual([r['status'] for r in result['items']], [r['expected'] for r in self.training])
        self.assertTrue(all(r['mathematical_certificate_checked'] for r in result['items']))
        self.assertFalse(any(r['provenance_checked'] for r in result['items']))

    def test_forged_unlabelled_geometry_fails_despite_valid_constructor(self):
        def bad_leg(c):
            c['geometry']['pythagorean']['leg_squared'] = -1

        def bad_cut(c):
            c['cut'] = ['add', c['cut'], 1]

        def bad_edges(c):
            c['edges'].pop()

        def bad_separator(c):
            c['normal'] = ['0'] * len(c['normal'])

        def bad_minor(c):
            c['rows'][1] = c['rows'][0]

        def bad_degree(c):
            c['degrees'][0] = 2

        for name, forge in [('A01', bad_leg), ('B01', bad_cut), ('B05', bad_edges),
                            ('C01', bad_separator), ('C09', bad_minor), ('X01', bad_degree)]:
            with self.subTest(name=name):
                record = deepcopy(self.records[name])
                forge(record['certificate'])
                with self.assertRaises(ValueError):
                    checker.verify_record(record, geometry_only=True)

    def test_explicit_conflicting_verdict_is_rejected(self):
        for row in self.training:
            with self.subTest(name=row['id']):
                wrong = 'counterexample' if row['expected'] == 'proved' else 'proved'
                with self.assertRaises(ValueError):
                    checker.verify_record(dict(self.records[row['id']], status=wrong),
                                          row['claim'], geometry_only=True)

    def test_cross_kind_and_ambiguous_constructors_cannot_determine_a_verdict(self):
        for source, witness in [('A01', 'X01'), ('X01', 'A01'), ('B01', 'B05'),
                                ('B05', 'B01'), ('C01', 'C09'), ('C08', 'C02')]:
            record = {'claim': self.records[source]['claim'],
                      'certificate': self.records[witness]['certificate']}
            with self.subTest(source=source, witness=witness):
                with self.assertRaises(ValueError):
                    checker.verify_record(record, geometry_only=True)
        for name, extra in [('A01', {'kind': 'linear'}), ('C02', {'type': 'real_counterexample'}),
                            ('C08', {'mode': 'primal'})]:
            record = deepcopy(self.records[name])
            record['certificate'].update(extra)
            with self.subTest(name=name, extra=extra):
                with self.assertRaises(ValueError):
                    checker.verify_record(record, geometry_only=True)

    def test_absent_certificate_cannot_establish_a_verdict(self):
        source = self.records['C02']['claim']
        empty = {'claim': source, 'certificate': None, 'status': 'unknown'}
        for label in ({}, {'status': 'unknown'}):
            receipt = checker.verify_record({'claim': source, 'certificate': None,
                                             'reason': 'No construction was produced.', **label},
                                            source, geometry_only=True)
            self.assertEqual(receipt['status'], 'unknown')
            self.assertFalse(receipt['mathematical_certificate_checked'])
        for invalid in [
            empty,
            dict(empty, reason=''),
            {'claim': source, 'certificate': None},
            dict(empty, status='proved', reason='No construction was produced.'),
            dict(self.records['C02'], status='unknown', reason='No construction was produced.'),
        ]:
            with self.subTest(record_keys=tuple(invalid), status=invalid.get('status')):
                with self.assertRaises(ValueError):
                    checker.verify_record(invalid, source, geometry_only=True)
