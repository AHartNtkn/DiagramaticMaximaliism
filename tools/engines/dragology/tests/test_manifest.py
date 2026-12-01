import importlib.util
import json
import pathlib
import tempfile
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('freeze',ROOT/'freeze.py')
freeze=importlib.util.module_from_spec(spec);spec.loader.exec_module(freeze)


class ManifestTests(unittest.TestCase):
    def test_frozen_bytes_replay(self):
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t);(root/'a.py').write_text('print(1)\n')
            m=freeze.create_manifest(root,['a.py'])
            self.assertEqual(freeze.verify_manifest(root,m),['a.py'])

    def test_altered_source_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t);(root/'a.py').write_text('print(1)\n')
            m=freeze.create_manifest(root,['a.py']);(root/'a.py').write_text('print(2)\n')
            with self.assertRaises(ValueError):freeze.verify_manifest(root,m)

    def test_path_escape_and_omission_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t);(root/'a.py').write_text('print(1)\n')
            m=freeze.create_manifest(root,['a.py']);m['files'][0]['path']='../a.py'
            with self.assertRaises(ValueError):freeze.verify_manifest(root,m)
            with self.assertRaises(ValueError):freeze.create_manifest(root,[])

    def test_missing_file_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t);(root/'a.py').write_text('print(1)\n')
            m=freeze.create_manifest(root,['a.py']);(root/'a.py').unlink()
            with self.assertRaises(ValueError):freeze.verify_manifest(root,m)

    def test_omitted_source_entry_and_unlisted_core_code_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t);(root/'a.py').write_text('print(1)\n');(root/'b.js').write_text('x=1;\n')
            m=freeze.create_manifest(root,['a.py','b.js'])
            m['files']=m['files'][:1]
            with self.assertRaises(ValueError):freeze.verify_manifest(root,m)
            m=freeze.create_manifest(root,['a.py','b.js']);(root/'new.py').write_text('print(3)\n')
            with self.assertRaises(ValueError):freeze.verify_manifest(root,m)


if __name__=='__main__':unittest.main()
