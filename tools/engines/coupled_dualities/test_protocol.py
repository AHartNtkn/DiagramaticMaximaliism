import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

import freeze


HERE=pathlib.Path(__file__).resolve().parent


class ProtocolTests(unittest.TestCase):
    def test_frozen_files_detect_any_byte_change(self):
        with tempfile.TemporaryDirectory() as folder:
            root=pathlib.Path(folder)
            (root/'fixtures').mkdir()
            for name in ['a.py','SCHEMA.md','PROOFS.md','VOCABULARY.md','BLIND-PROTOCOL.md',
                         'fixtures/controls.json','controls.cert.json']:
                (root/name).write_text('original\n')
            original=freeze.create(root)
            self.assertEqual(original,freeze.verify(root))
            with self.assertRaises(ValueError):
                freeze.create(root)
            (root/'a.py').write_text('altered\n')
            with self.assertRaises(ValueError):
                freeze.verify(root)

    def test_new_engine_code_invalidates_source_list(self):
        with tempfile.TemporaryDirectory() as folder:
            root=pathlib.Path(folder)
            (root/'fixtures').mkdir()
            for name in ['SCHEMA.md','PROOFS.md','VOCABULARY.md','BLIND-PROTOCOL.md',
                         'fixtures/controls.json','controls.cert.json']:
                (root/name).write_text('original\n')
            freeze.create(root)
            (root/'new_detector.py').write_text('print(1)\n')
            with self.assertRaises(ValueError):
                freeze.verify(root)

    def test_engine_cli_rejects_duplicate_json_keys(self):
        raw={'version':1,'relations':[],'operations':[],'actions':[],
             'algebras':[],'pairings':[],'linear_maps':[],'maps':[]}
        encoded=json.dumps(raw).replace('"version": 1','"version": 1, "version": 1')
        with tempfile.TemporaryDirectory() as folder:
            source=pathlib.Path(folder)/'raw.json'
            cert=pathlib.Path(folder)/'cert.json'
            source.write_text(encoded)
            p=subprocess.run([sys.executable,'-I',str(HERE/'engine.py'),str(source),str(cert)],capture_output=True,text=True)
            self.assertNotEqual(p.returncode,0)
            self.assertIn('duplicate JSON key',p.stderr)

    def test_distributed_inputs_replay_independently(self):
        # Added before blind selection; discovers data, never its subject name.
        for raw in sorted((HERE/'fixtures').glob('*.json')):
            with self.subTest(input=raw.name), tempfile.TemporaryDirectory() as folder:
                cert=pathlib.Path(folder)/'certificate.json'
                a=subprocess.run([sys.executable,'-I',str(HERE/'engine.py'),str(raw),str(cert)],capture_output=True,text=True)
                self.assertEqual(a.returncode,0,a.stderr)
                b=subprocess.run([sys.executable,'-I','-O',str(HERE/'checker.py'),str(raw),str(cert)],capture_output=True,text=True)
                self.assertEqual(b.returncode,0,b.stderr)
                self.assertTrue(json.loads(b.stdout)['valid'])


if __name__=='__main__':
    unittest.main()
