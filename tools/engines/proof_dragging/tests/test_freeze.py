"""Check the commitment against a changed file in a disposable copy."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]

class FreezeTests(unittest.TestCase):
    @unittest.skipUnless((ROOT/"freeze-manifest.json").exists(),"freeze has not been created yet")
    def test_committed_files_pass_and_changed_engine_fails(self):
        manifest=json.loads((ROOT/"freeze-manifest.json").read_text())
        with tempfile.TemporaryDirectory(prefix="q71-freeze-") as folder:
            target=Path(folder)
            for entry in manifest["files"]:
                relative=Path(entry["path"])
                (target/relative).parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/relative,target/relative)
            shutil.copyfile(ROOT/"freeze-manifest.json",target/"freeze-manifest.json")
            command=[sys.executable,"-I",str(target/"verify_freeze.py")]
            valid=subprocess.run(command,capture_output=True,text=True)
            self.assertEqual(valid.returncode,0,valid.stdout+valid.stderr)
            self.assertEqual(json.loads(valid.stdout)["status"],"ok")
            with (target/"engine.js").open("a") as output:output.write("\n// deliberate mutation\n")
            forged=subprocess.run(command,capture_output=True,text=True)
            self.assertNotEqual(forged.returncode,0)
            self.assertIn("frozen file changed: engine.js",json.loads(forged.stdout)["error"])

if __name__=="__main__":unittest.main()
