"""Check archived holdout endpoints without importing the compiler or the checker."""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def read_run(name):
    def decode(record):
        return int(record['$z']) if set(record) == {'$z'} else record
    return json.loads((ROOT / 'runs' / (name + '.json')).read_bytes(), object_hook=decode)


def endpoint(run):
    with tempfile.TemporaryDirectory() as folder:
        path = pathlib.Path(folder)
        shutil.copyfile(ROOT / 'checker.py', path / 'checker.py')
        shutil.copyfile(ROOT / 'specs/deferred_acceptance.json', path / 'spec.json')
        (path / 'claim.json').write_text(json.dumps(run))
        check = subprocess.run([sys.executable, '-I', 'checker.py', '--spec', 'spec.json',
                                '--run', 'claim.json', '--certificate-only'], cwd=path,
                               capture_output=True, text=True, check=False)
        if check.returncode not in (0, 1):
            raise AssertionError((check.returncode, check.stdout, check.stderr))
        return json.loads(check.stdout)


class FinalAuditTests(unittest.TestCase):
    def test_false_chronology_for_genuine_proposer_optimal_endpoint(self):
        run = read_run('matching-first')
        view = run['snapshots'][-1]
        run['snapshots'], run['actions'], run['attempts'] = [view], [], []
        self.assertTrue(endpoint(run)['ok'])
        self.assertEqual(view['state']['proposals'], [[0, 0], [1, 0], [0, 1]])
        self.assertEqual(view['state']['held'], [1, 0])
        # All offers, row restrictions, partners, ranks and drawn geometry agree.
        # Moving (0,1) before (1,0) makes proposer 0 propose while still held.
        false_log = [[0, 0], [0, 1], [1, 0]]
        view['state']['proposals'] = run['certificate']['proposal_log'] = false_log
        self.assertEqual(endpoint(run)['witness'],
                         {'code': 'invariant', 'id': 'lawful_proposal_history'})

    def test_empty_and_singleton_endpoint_geometry(self):
        for name, n in [('matching-empty', 0), ('matching-singleton', 1)]:
            run = read_run(name)
            self.assertEqual(len(run['actions']), n)
            self.assertEqual(run['certificate']['receiver_partners'], list(range(n)))
            self.assertEqual(run['certificate']['proposal_log'], [[0, 0]] if n else [])
            self.assertEqual(run['summary']['work'], 2*n)
            for k, view in enumerate(run['snapshots']):
                cells = [node['attrs'] for node in view['scene']['nodes'] if node['tag'] == 'rect']
                gold_area = sum(c['width']*c['height'] for c in cells if c['fill'] == '#edb465')
                self.assertEqual(len(cells), n*n)
                self.assertEqual(gold_area, 1596*(n*n-k))
                self.assertEqual(view['potential'], n*n-k)
            self.assertTrue(endpoint(run)['ok'])
