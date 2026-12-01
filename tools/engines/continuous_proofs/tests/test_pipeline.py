import unittest
from pathlib import Path
import json,subprocess,sys,tempfile


ROOT=Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def test_cli_makes_checked_artifacts(self):
        self.assertTrue((ROOT/'synthesize.py').exists(),'checked synthesis CLI is not implemented')
        with tempfile.TemporaryDirectory() as out:
            result=subprocess.run([sys.executable,str(ROOT/'synthesize.py'),str(ROOT/'specs/quadratic.json'),
                                   '--out',out,'--no-render'],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            self.assertTrue(json.loads((Path(out)/'verification.json').read_text())['accepted'])

    def test_disabled_shared_stage_cannot_get_success_label(self):
        self.assertTrue((ROOT/'synthesize.py').exists(),'checked synthesis CLI is not implemented')
        with tempfile.TemporaryDirectory() as out:
            result=subprocess.run([sys.executable,str(ROOT/'synthesize.py'),str(ROOT/'specs/quadratic.json'),
                                   '--out',out,'--disable','pullback','--no-render'],capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertFalse(json.loads((Path(out)/'verification.json').read_text())['accepted'])


if __name__=='__main__':unittest.main()
