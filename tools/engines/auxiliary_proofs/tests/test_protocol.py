"""Exercise prospective recording and replay using only pre-existing training fixtures."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import engine
import freeze
import gallery
import replay
import run_holdout


def read_json(path):
    return json.loads(path.read_bytes())


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


class ProtocolTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix='q62-protocol-test-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.directory = self.root / 'blind'
        self.claim_file = self.directory / 'claim.json'
        self.selection_file = self.directory / 'selection.json'
        self.run_file = self.directory / 'run.json'
        self.result_file = self.directory / 'result.json'
        (self.root / 'claims').mkdir()
        (self.root / 'results').mkdir()
        for name in ['engine.py', 'real.py', 'linear.py', 'combinatorial.py', 'checker.py', *freeze.DOCS]:
            shutil.copyfile(ROOT / name, self.root / name)

        # The real corpus already has both records. The short fixture corpus
        # exercises training exclusion without selecting an actual new claim.
        rows = {r['id']: r for r in read_json(ROOT / 'claims/training.json')['items']}
        self.training = rows['C01']
        self.candidate = rows['C02']
        write_json(self.root / 'claims/training.json', {'items': [self.training]})
        # Freeze requires baseline evidence bytes. Only the mathematical bundle
        # is consumed here; the other files mark this disposable test fixture.
        for name in freeze.EVIDENCE:
            (self.root / 'results' / name).write_text('protocol test fixture\n', encoding='utf-8')
        record = engine.solve(self.training['claim'])
        write_json(self.root / 'results/bundle.json', {
            'schema': 'q62.bundle.v1', 'items': [dict(self.training, result=record)],
        })

    def seal_selection(self, selected=None):
        frozen = freeze.create(self.root)
        self.directory.mkdir()
        write_json(self.claim_file, (selected or self.candidate)['claim'])
        selection = {
            'manifest_sha256': frozen['manifest_sha256'],
            'claim_sha256': freeze.digest(self.claim_file),
            'selected_at': datetime.now(timezone.utc).isoformat(),
            'title': 'Existing training fixture; temporary protocol test',
            'excluded_class': 'disposable fixture only',
            'exclusion_reason': 'This control is absent only from the one-entry fixture corpus.',
        }
        write_json(self.selection_file, selection)
        return selection

    def test_first_success_replays_and_rejects_second_initial_run(self):
        self.seal_selection()
        report = run_holdout.run(root=self.root)
        self.assertEqual(report['status'], 'proved')
        self.assertEqual(report['checker_returncode'], 0)
        self.assertTrue(report['checker_receipt']['mathematical_certificate_checked'])
        self.assertEqual(report['result_sha256'], freeze.digest(self.result_file))
        original = self.run_file.read_bytes()
        self.assertTrue(run_holdout.run(replay=True, root=self.root)['replay_verified'])
        with self.assertRaises(ValueError):
            run_holdout.run(root=self.root)
        self.assertEqual(self.run_file.read_bytes(), original)

    def test_first_unknown_retains_exit_two_and_replays(self):
        # Run the shipped proposer on the same known claim with its required
        # dual rule disabled; the copied standalone checker still runs normally.
        (self.root / 'engine.py').rename(self.root / 'fixture_engine.py')
        (self.root / 'engine.py').write_text(
            "import json, sys\nfrom pathlib import Path\nfrom fixture_engine import solve\n"
            "print(json.dumps(solve(json.loads(Path(sys.argv[1]).read_bytes()), {'R_DUAL'})))\n",
            encoding='utf-8',
        )
        self.seal_selection()
        report = run_holdout.run(root=self.root)
        self.assertEqual(report['status'], 'unknown')
        self.assertEqual(report['checker_returncode'], 2)
        self.assertFalse(report['checker_receipt']['mathematical_certificate_checked'])
        self.assertTrue(run_holdout.run(replay=True, root=self.root)['replay_verified'])

    def test_rejects_substituted_claim_and_future_selection(self):
        selection = self.seal_selection()
        write_json(self.claim_file, self.training['claim'])
        with self.assertRaisesRegex(ValueError, 'sealed at selection'):
            run_holdout.run(root=self.root)
        write_json(self.claim_file, self.candidate['claim'])
        selection['selected_at'] = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        write_json(self.selection_file, selection)
        with self.assertRaisesRegex(ValueError, 'timestamp'):
            run_holdout.run(root=self.root)
        self.assertFalse((self.directory / 'attempt.json').exists())

    def test_sealed_digest_must_match_the_bytes_passed_to_engine(self):
        self.seal_selection(self.training)
        sealed_bytes = self.claim_file.read_bytes()
        write_json(self.claim_file, self.candidate['claim'])
        ordinary_read = Path.read_bytes
        changed = False

        def restore_sealed_file_after_snapshot(path):
            nonlocal changed
            data = ordinary_read(path)
            if path == self.claim_file and not changed:
                changed = True
                path.write_bytes(sealed_bytes)
            return data

        with patch.object(Path, 'read_bytes', restore_sealed_file_after_snapshot):
            with self.assertRaisesRegex(ValueError, 'sealed at selection'):
                run_holdout.run(root=self.root)
        self.assertTrue(changed)
        self.assertFalse((self.directory / 'attempt.json').exists())

    def test_replay_rejects_altered_receipt_result_and_chronology(self):
        self.seal_selection()
        run_holdout.run(root=self.root)
        original = read_json(self.run_file)
        for key, forged in (
            ('result_sha256', '0' * 64), ('checker_receipt', {'accepted': False}),
            ('checker_returncode', 1), ('started_at', '1990-01-01T00:00:00+00:00'),
            ('finished_at', '1990-01-01T00:00:00+00:00'), ('claim_sha256', '0' * 64),
        ):
            with self.subTest(field=key):
                write_json(self.run_file, dict(original, **{key: forged}))
                with self.assertRaises(ValueError):
                    run_holdout.run(replay=True, root=self.root)
        write_json(self.run_file, original)
        self.result_file.write_bytes(self.result_file.read_bytes() + b'\n')
        with self.assertRaisesRegex(ValueError, 'result bytes changed'):
            run_holdout.run(replay=True, root=self.root)

    def test_selection_replaced_after_snapshot_preserves_original_attempt_digest(self):
        selection = self.seal_selection()
        original_digest = freeze.digest(self.selection_file)
        replacement = dict(selection, title='Changed fixture selection')
        ordinary_read = Path.read_bytes
        replaced = False

        def replace_selection_after_snapshot(path):
            nonlocal replaced
            data = ordinary_read(path)
            if path == self.selection_file and not replaced:
                replaced = True
                write_json(path, replacement)
            return data

        with patch.object(Path, 'read_bytes', replace_selection_after_snapshot):
            with self.assertRaisesRegex(ValueError, 'inputs changed during holdout'):
                run_holdout.run(root=self.root)
        self.assertTrue(replaced)
        self.assertNotEqual(freeze.digest(self.selection_file), original_digest)
        attempt = read_json(self.directory / 'attempt.json')
        self.assertEqual(attempt['selection_sha256'], original_digest)
        failure = read_json(self.run_file)
        self.assertEqual(failure['selection_sha256'], original_digest)
        self.assertEqual(failure['status'], 'execution_error')
        self.assertFalse(self.result_file.exists())

    def test_crashed_first_engine_is_retained_and_cannot_retry(self):
        (self.root / 'engine.py').write_text("raise SystemExit('deliberate fixture failure')\n", encoding='utf-8')
        self.seal_selection()
        with self.assertRaisesRegex(RuntimeError, 'deliberate fixture failure'):
            run_holdout.run(root=self.root)
        attempt = read_json(self.directory / 'attempt.json')
        failure = read_json(self.run_file)
        self.assertEqual(failure['status'], 'execution_error')
        self.assertEqual(failure['started_at'], attempt['started_at'])
        self.assertEqual(failure['claim_sha256'], attempt['claim_sha256'])
        with self.assertRaises(ValueError):
            run_holdout.run(root=self.root)
        with self.assertRaisesRegex(ValueError, 'first attempt failed'):
            run_holdout.run(replay=True, root=self.root)
        # An interrupted writer may have no completed run; the exclusive
        # reservation must still prevent starting the engine a second time.
        self.run_file.unlink()
        with self.assertRaises(FileExistsError):
            run_holdout.run(root=self.root)
        self.assertEqual(attempt, read_json(self.directory / 'attempt.json'))

    def test_gallery_binds_every_trial_result_and_distributed_html(self):
        self.seal_selection()
        run_holdout.run(root=self.root)
        expected = run_holdout.expected_gallery_bundle(self.root)
        bundle = self.root / 'results/gallery-bundle.json'
        page = self.root / 'gallery.html'
        write_json(bundle, expected)
        html = gallery.build(expected).encode('utf-8')
        page.write_bytes(html)
        self.assertEqual(replay.verify_gallery(self.root), freeze.digest(page))
        stale = deepcopy(expected)
        stale['items'][-1]['result'] = deepcopy(stale['items'][0]['result'])
        for changed in (dict(expected, items=expected['items'][:-1]), stale):
            write_json(bundle, changed)
            with self.assertRaises(ValueError):
                replay.verify_gallery(self.root)
        write_json(bundle, expected)
        for different_bytes in (b'broken', html.replace(b'\n', b'\r\n')):
            page.write_bytes(different_bytes)
            with self.assertRaises(ValueError):
                replay.verify_gallery(self.root)
