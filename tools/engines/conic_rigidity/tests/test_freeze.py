import importlib.util
import json
import pathlib
import tempfile
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('freeze',ROOT/'freeze.py')
freeze=importlib.util.module_from_spec(spec)
spec.loader.exec_module(freeze)


class FreezeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=pathlib.Path(self.tmp.name)
        for name in ('PROOFS.md','SCHEMA.md','VOCABULARY.md','REQUEST.md','engine.py'):
            (self.root/name).write_text('original')
        manifest={'files':{name:freeze.digest(self.root/name) for name in freeze.source_paths(self.root)}}
        (self.root/'freeze-manifest.json').write_text(json.dumps(manifest))

    def test_accepts_unchanged_sources(self):
        self.assertTrue(freeze.verify(self.root)['ok'])

    def test_rejects_tampered_engine(self):
        (self.root/'engine.py').write_text('changed')
        with self.assertRaises(ValueError):
            freeze.verify(self.root)

    def test_rejects_added_source(self):
        (self.root/'extra.py').write_text('new engine')
        with self.assertRaises(ValueError):
            freeze.verify(self.root)

    def test_rejects_added_shadowing_package(self):
        (self.root/'fractions').mkdir()
        (self.root/'fractions/__init__.py').write_text('shadow module')
        with self.assertRaises(ValueError):
            freeze.verify(self.root)


if __name__=='__main__':
    unittest.main()
