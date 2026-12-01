"""Prospective selection must bind the frozen implementation and exact input."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from freeze import canonical,sha,verify_holdout


class HoldoutRecordContracts(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory(prefix='q60-selection-contract-')
        self.root=Path(self.temporary.name)
        (self.root/'holdout').mkdir()
        self.manifest_path=self.root/'freeze-manifest.json'
        self.manifest_path.write_text(json.dumps({'schema':'q60-freeze-v1','created_utc':'2000-01-01T00:00:00+00:00'}))
        # A deliberately nonmathematical sentinel tests the record protocol only;
        # it does not select or encode a fourth mathematical system.
        self.spec={'record_test':True}
        self.spec_path=self.root/'holdout'/'spec.json'
        self.spec_path.write_text(json.dumps(self.spec))
        self.record={'schema':'q60-holdout-selection-v1','manifest_sha256':sha(self.manifest_path),
                     'input_sha256':hashlib.sha256(canonical(self.spec).encode()).hexdigest(),
                     'selected_utc':'2000-01-01T00:00:01+00:00','excluded_family':'protocol sentinel',
                     'selection_method':'unit-test fixture, not a mathematical selection',
                     'rationale':'test byte and chronology binding without choosing a holdout'}
        self.record_path=self.root/'holdout'/'selection.json'
        self.record_path.write_text(json.dumps(self.record))

    def tearDown(self):self.temporary.cleanup()

    def test_unchanged_record_passes(self):
        self.assertEqual(verify_holdout(self.manifest_path,self.root)['status'],'verified')

    def test_changed_input_rejects(self):
        self.spec_path.write_text(json.dumps({'record_test':False}))
        with self.assertRaisesRegex(ValueError,'input differs'):verify_holdout(self.manifest_path,self.root)

    def test_changed_manifest_rejects(self):
        self.manifest_path.write_text(self.manifest_path.read_text()+'\n')
        with self.assertRaisesRegex(ValueError,'different freeze'):verify_holdout(self.manifest_path,self.root)

    def test_missing_record_rejects(self):
        self.record_path.unlink()
        with self.assertRaisesRegex(ValueError,'both exist'):verify_holdout(self.manifest_path,self.root)

    def test_nonprospective_or_timezone_free_time_rejects(self):
        for stamp in ['1999-12-31T23:59:59+00:00','2000-01-01T00:00:00+00:00','2000-01-01T00:00:01']:
            changed=copy.deepcopy(self.record);changed['selected_utc']=stamp
            self.record_path.write_text(json.dumps(changed))
            with self.assertRaisesRegex(ValueError,'strictly after'):verify_holdout(self.manifest_path,self.root)


if __name__=='__main__':unittest.main()
