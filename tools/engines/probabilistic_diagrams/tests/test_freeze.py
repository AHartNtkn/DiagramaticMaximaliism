"""Test manifest integrity and enforce selection-after-freeze ordering."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import importlib.util
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]


class FreezeTests(unittest.TestCase):
    def load(self,name):
        spec=importlib.util.spec_from_file_location("test_q78_"+name,ROOT/(name+".py"))
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def run_tool(self,name,*args):
        run=subprocess.run([sys.executable,str(ROOT/name),*map(str,args)],capture_output=True,text=True)
        return run, json.loads(run.stdout) if run.stdout.strip() else None

    def test_manifest_accepts_original_rejects_modified_source(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            (root/"a.py").write_text("print('original')\n")
            created,_=self.run_tool("freeze.py","create",root)
            self.assertEqual(created.returncode,0,created.stdout+created.stderr)
            verified,report=self.run_tool("freeze.py","verify",root)
            self.assertEqual(verified.returncode,0,verified.stdout+verified.stderr)
            self.assertEqual(report["file_count"],1)
            (root/"a.py").write_text("print('changed')\n")
            rejected,report=self.run_tool("freeze.py","verify",root)
            self.assertNotEqual(rejected.returncode,0)
            self.assertFalse(report["ok"])

    def test_manifest_rejects_unlisted_new_executable_and_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            (root/"a.js").write_text("'use strict';\n")
            created,_=self.run_tool("freeze.py","create",root)
            self.assertEqual(created.returncode,0,created.stdout+created.stderr)
            overwritten,report=self.run_tool("freeze.py","create",root)
            self.assertNotEqual(overwritten.returncode,0)
            self.assertFalse(report["ok"])
            (root/"b.py").write_text("print(2)\n")
            rejected,report=self.run_tool("freeze.py","verify",root)
            self.assertNotEqual(rejected.returncode,0)
            self.assertFalse(report["ok"])

    def test_blind_selection_fails_before_reading_entropy_without_freeze(self):
        # This test never selects a probabilistic instance.
        with tempfile.TemporaryDirectory() as td:
            rejected,report=self.run_tool("blind_select.py","--root",td)
            self.assertNotEqual(rejected.returncode,0)
            self.assertIsInstance(report,dict)
            self.assertFalse(report["ok"])
            self.assertFalse((Path(td)/"blind-input.json").exists())
            self.assertFalse((Path(td)/"blind-provenance.json").exists())

    def test_blind_selection_cannot_bind_to_an_unrelated_frozen_directory(self):
        selector=self.load("blind_select")
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            (root/"unrelated.py").write_text("print(1)\n")
            selector.freeze.create(root)
            # An assertion replaces entropy acquisition; no challenge is ever generated.
            with patch.object(selector.secrets,"token_hex",side_effect=AssertionError("entropy was requested")):
                with self.assertRaises(ValueError):
                    selector.select(root)
            self.assertFalse((root/"blind-input.json").exists())

    def test_replay_report_cannot_overwrite_pipeline_or_artifacts(self):
        verifier=self.load("verify")
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            verifier.__file__=str(root/"verify.py")
            for name in ("synth.py","freeze-manifest.json","certificate.json","workbench.html"):
                with self.subTest(target=name):
                    # Reject before any subprocess or write to the protected path.
                    with patch.object(verifier.subprocess,"run",side_effect=AssertionError("pipeline started")):
                        with self.assertRaisesRegex(ValueError,"evidence"):
                            verifier.replay(root/name)
                    self.assertFalse((root/name).exists())

    def test_replay_detects_corrupted_shipped_artifact_before_writing(self):
        verifier=self.load("verify")
        self.assertTrue(hasattr(verifier,"publish_artifact"),"artifact comparison must precede publication")
        with tempfile.TemporaryDirectory() as td:
            saved,generated=Path(td)/"workbench.html",Path(td)/"new.html"
            saved.write_text("corrupted")
            generated.write_text("correct")
            with self.assertRaises(ValueError):
                verifier.publish_artifact(saved,generated,False)
            self.assertEqual(saved.read_text(),"corrupted")
            verifier.publish_artifact(saved,generated,True)
            self.assertEqual(saved.read_text(),"correct")
            verifier.publish_artifact(saved,generated,False)


if __name__=="__main__":
    unittest.main()
