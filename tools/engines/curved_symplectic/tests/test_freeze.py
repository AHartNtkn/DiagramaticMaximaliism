import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("q84_freeze", ROOT/"freeze.py")
freeze = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(freeze)


class FreezeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)/"root"
        self.root.mkdir()
        self.required = ["Q84-request-01.md","SCHEMA.md","PROOFS.md","VOCABULARY.md","docs/PLAN.md",
                         "explorer-template.html","inputs/training.json","certificates/training.json"]
        for name in self.required:
            self.put(name)
        shutil.copy(ROOT/"checker.py", self.root/"checker.py")

    def put(self,name):
        file = self.root/name
        file.parent.mkdir(exist_ok=True,parents=True)
        file.write_text("baseline for "+name,encoding="utf-8")
        return file

    def test_all_code_training_docs_fixtures_and_exclusions(self):
        expected = self.required + ["checker.py","arbitrary/new.py","deep/nested/handler.js",
            "tests/fixtures/nested/data.json","tests/test_model.py","README.md","docs/PROGRESS.md",
            "context/framework.md","training-explorer.html"]
        for name in expected[len(self.required)+1:]:
            self.put(name)
        for name in ["explorer.html","HOLDOUT.md","Q84-resolution.md","reports/postfreeze.py",
                     "__pycache__/x.py","arbitrary/__pycache__/x.js"]:
            self.put(name)
        manifest = freeze.create_freeze(self.root)
        self.assertEqual(set(manifest),{"algorithm","files"})
        self.assertEqual(set(expected),set(manifest["files"]))
        mpath = self.root/"freeze-manifest.json"
        self.assertEqual(manifest,json.loads(mpath.read_bytes()))
        event = json.loads((self.root/"freeze-event.json").read_bytes())
        from datetime import datetime
        from hashlib import sha256
        self.assertEqual(event["manifest_sha256"],sha256(mpath.read_bytes()).hexdigest())
        self.assertTrue(event["created_at_utc"].endswith("+00:00"))
        self.assertEqual(datetime.fromisoformat(event["created_at_utc"]).utcoffset().total_seconds(),0)
        self.assertEqual(event["count"],len(expected))
        self.assertIs(event["external_timestamp"],False)
        self.assertIs(event["holdout_input_absent"],True)

    def test_manifest_and_event_are_individually_nonrewritable(self):
        for name in ("freeze-manifest.json","freeze-event.json"):
            with self.subTest(name=name):
                path = self.put(name)
                original = path.read_bytes()
                with self.assertRaisesRegex(ValueError,"already exists"):
                    freeze.create_freeze(self.root)
                self.assertEqual(original,path.read_bytes())
                self.assertEqual([p.name for p in self.root.glob("freeze-*.json")],[name])
                path.unlink()

    def test_reject_existing_holdout_input_and_certificate(self):
        for name in ("inputs/holdout-test.json","certificates/holdout.json"):
            with self.subTest(name=name):
                path = self.put(name)
                with self.assertRaisesRegex(ValueError,"holdout"):
                    freeze.create_freeze(self.root)
                self.assertFalse((self.root/"freeze-manifest.json").exists())
                path.unlink()

    def test_verify_subprocess_detects_byte_change(self):
        target = self.put("test-code.js")
        freeze.create_freeze(self.root)
        cmd = [sys.executable,"-I",str(ROOT/"freeze.py"),"--verify","--root",str(self.root)]
        good = subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(good.returncode,0,good.stderr)
        self.assertIn("verified",good.stdout)
        target.write_bytes(target.read_bytes()+b" ")
        bad = subprocess.run(cmd,capture_output=True,text=True)
        self.assertNotEqual(bad.returncode,0)
        self.assertIn("manifest hash mismatch",bad.stderr)
        self.assertNotIn("Traceback",bad.stderr)

    def test_refuse_external_file_and_directory_symlinks(self):
        outer = Path(self.tmp.name)/"outer"
        outer.mkdir()
        external = outer/"outside.py"
        external.write_text("outside")
        for name,target in (("s.py",external),("subdir",outer)):
            with self.subTest(name=name):
                path = self.root/name
                path.symlink_to(target)
                with self.assertRaisesRegex(ValueError,"symlink"):
                    freeze.create_freeze(self.root)
                self.assertFalse((self.root/"freeze-manifest.json").exists())
                path.unlink()
