"""Regression tests for byte freezing and mutation detection."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parent

class ReleaseTests(unittest.TestCase):
    def test_reproduction_driver_accepts_unbounded_integer_tokens(self):
        program="import runpy,json,sys; runpy.run_path(sys.argv[1],run_name='q87_driver_test'); value=json.loads('[1'+'0'*5000+']'); assert value[0]>0"
        result=subprocess.run([sys.executable,"-I","-c",program,str(ROOT/"reproduce.py")],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_freeze_detects_changed_added_and_missing_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/"sample.py").write_text("answer = 42\n")
            def run(action):
                return subprocess.run([sys.executable,"-I",str(ROOT/"freeze.py"),action,"--root",str(root)],capture_output=True,text=True)
            self.assertEqual(run("create").returncode,0)
            self.assertEqual(run("verify").returncode,0)
            (root/"sample.py").write_text("answer = 43\n")
            self.assertNotEqual(run("verify").returncode,0)
            (root/"sample.py").write_text("answer = 42\n")
            (root/"added.js").write_text("const value = 42;\n")
            self.assertNotEqual(run("verify").returncode,0)
            (root/"added.js").unlink()
            self.assertEqual(run("verify").returncode,0)
            (root/"sample.py").unlink()
            self.assertNotEqual(run("verify").returncode,0)

if __name__=="__main__":
    unittest.main()
