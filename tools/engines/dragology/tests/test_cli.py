import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]


class CompilerValidationCLI(unittest.TestCase):
    def run_validation(self,text):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/'input.json';p.write_text(text)
            return subprocess.run([sys.executable,'-I',str(ROOT/'checker.py'),'--validate',str(p)],
                                  text=True,capture_output=True,cwd=t)

    def test_validates_full_input_without_producing_a_report(self):
        d={'version':1,'kind':'continuous','id':'validation','world':'test',
           'candidates':[{'id':'g','geometry':{'type':'parabola'}}]}
        r=self.run_validation(json.dumps(d))
        self.assertEqual(r.returncode,0,r.stderr)
        result=json.loads(r.stdout)
        self.assertTrue(result['validated']);self.assertEqual(result['candidates'],1)
        self.assertEqual(len(result['input_sha256']),64)

    def test_compiler_validation_rejects_noncanonical_fraction(self):
        d={'version':1,'kind':'continuous','id':'validation','world':'test',
           'candidates':[{'id':'g','geometry':{'type':'circle','center':['0','0'],'radius':'0.5'}}]}
        self.assertNotEqual(self.run_validation(json.dumps(d)).returncode,0)

    def test_compiler_validation_rejects_duplicate_json_keys(self):
        self.assertNotEqual(self.run_validation('{"version":1,"version":1}').returncode,0)


if __name__=='__main__':unittest.main()
