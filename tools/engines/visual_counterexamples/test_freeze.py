import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parent

class FreezeIntegrity(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        (self.root/'freeze.py').write_bytes((ROOT/'freeze.py').read_bytes())
        for name in ['DESIGN.md','SCHEMA.md','VOCABULARY.md','PROOFS.md','Q74-request-01.md']:
            (self.root/name).write_text('Frozen test input\n')
        (self.root/'claims').mkdir()
        (self.root/'claims'/'case.json').write_text('{}\n')
        (self.root/'synth.py').write_text('print(1)\n')
        self.run_freeze('create',True)

    def tearDown(self): self.tmp.cleanup()

    def run_freeze(self,action,ok):
        p=subprocess.run([sys.executable,'freeze.py',action],cwd=self.root,capture_output=True,text=True)
        self.assertEqual(p.returncode==0,ok,p.stdout+p.stderr)
        return p

    def test_original_sources_verify(self):
        result=json.loads(self.run_freeze('verify',True).stdout)
        self.assertEqual(result['files'],8)

    def test_changed_source_rejected(self):
        (self.root/'synth.py').write_text('print(2)\n')
        self.run_freeze('verify',False)

    def test_added_source_rejected(self):
        (self.root/'after_freeze.js').write_text('module.exports=1;\n')
        self.run_freeze('verify',False)

    def test_refreeze_rejected(self):
        before=(self.root/'freeze-manifest.json').read_bytes()
        self.run_freeze('create',False)
        self.assertEqual((self.root/'freeze-manifest.json').read_bytes(),before)

if __name__=='__main__': unittest.main()
