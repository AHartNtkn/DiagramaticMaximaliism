import json
from pathlib import Path
import tempfile
import unittest
import freeze


class FreezeTests(unittest.TestCase):
    def test_detects_changed_removed_and_added_engine_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/'engine.py').write_text('value=1\n')
            manifest=freeze.create(root)
            self.assertEqual(freeze.verify(root,manifest),[])
            (root/'engine.py').write_text('value=2\n')
            self.assertIn('changed:engine.py',freeze.verify(root,manifest))
            (root/'engine.py').unlink()
            self.assertIn('missing:engine.py',freeze.verify(root,manifest))
            (root/'new.py').write_text('value=3\n')
            self.assertIn('added:new.py',freeze.verify(root,manifest))
    def test_derived_and_holdout_data_do_not_change_frozen_engine(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/'engine.py').write_text('value=1\n')
            manifest=freeze.create(root)
            (root/'holdout').mkdir();(root/'holdout/spec.json').write_text('{}')
            self.assertEqual(freeze.verify(root,manifest),[])
            forged=json.loads(json.dumps(manifest));forged['aggregate_sha256']='0'*64
            self.assertIn('manifest aggregate mismatch',freeze.verify(root,forged))
    def test_previous_holdout_regressions_are_frozen_development_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'regressions').mkdir()
            source=root/'regressions/prior.json';source.write_text('{"initial":"0"}')
            manifest=freeze.create(root)
            self.assertIn('regressions/prior.json',manifest['files'])
            source.write_text('{"initial":"1"}')
            self.assertIn('changed:regressions/prior.json',freeze.verify(root,manifest))


if __name__=='__main__': unittest.main()
