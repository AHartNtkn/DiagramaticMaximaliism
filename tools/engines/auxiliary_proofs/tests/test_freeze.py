import sys
import tempfile
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import freeze

class FreezeTests(unittest.TestCase):
    def fixture(self,path):
        (path/'engine.py').write_text('value = 1\n')
        (path/'claims').mkdir(exist_ok=True); (path/'results').mkdir(exist_ok=True)
        for rel in freeze.DOCS+['results/'+x for x in freeze.EVIDENCE]+['claims/training.json']:
            (path/rel).write_text('{}\n')
        return {'schema':'q62.freeze.v1','code_paths':['engine.py'],
          'files':{rel:{'sha256':freeze.digest(path/rel),'bytes':(path/rel).stat().st_size} for rel in freeze.required_paths(path)}}

    def test_incomplete_manifest_cannot_ignore_modified_executable(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); manifest=self.fixture(p)
            manifest['files']={'README.md':manifest['files']['README.md']}
            (p/'engine.py').write_text('value = 2\n')
            with self.assertRaises(ValueError): freeze.verify_manifest(p,manifest)

    def test_byte_modification_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); manifest=self.fixture(p)
            self.assertTrue(freeze.verify_manifest(p,manifest)['verified'])
            (p/'engine.py').write_text('value = 2\n')
            with self.assertRaises(ValueError): freeze.verify_manifest(p,manifest)

    def test_new_code_file_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); manifest=self.fixture(p); (p/'extra.py').write_text('value = 1\n')
            with self.assertRaises(ValueError): freeze.verify_manifest(p,manifest)

    def test_preselection_or_prior_attempt_prevents_freeze(self):
        for name in ['claim.json','selection.json','attempt.json','result.json','run.json']:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                p=Path(d); self.fixture(p); (p/'blind').mkdir()
                (p/'blind'/name).write_text('{}\n')
                with self.assertRaisesRegex(ValueError,'already selected or attempted'): freeze.create(p)
                self.assertFalse((p/'freeze-manifest.json').exists())

    def test_removed_code_and_unsafe_path_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); manifest=self.fixture(p)
            manifest['files']['../elsewhere']={'sha256':'0'*64,'bytes':0}
            with self.assertRaises(ValueError): freeze.verify_manifest(p,manifest)
            manifest=self.fixture(p); (p/'engine.py').unlink()
            with self.assertRaises(ValueError): freeze.verify_manifest(p,manifest)

if __name__=='__main__': unittest.main()
