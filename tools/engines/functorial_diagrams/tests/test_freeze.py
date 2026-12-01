import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]

class FreezeTests(unittest.TestCase):
    def module(self):
        self.assertTrue((ROOT/"freeze.py").exists(),"freeze verifier has not been implemented")
        s=importlib.util.spec_from_file_location("freeze_test_module",ROOT/"freeze.py")
        m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
        return m

    def prepare(self,p):
        (p/"tests").mkdir()
        (p/"examples").mkdir()
        (p/"engine.py").write_text("print(77)\n")
        (p/"tests"/"test_engine.py").write_text("import unittest\n")
        for name in ("SCHEMA.md","PROOFS.md","VOCABULARY.md"):
            (p/name).write_text("# Valid test data\n")
        (p/"examples"/"advertised.json").write_text("{}\n")

    def test_frozen_sources_and_inputs_replay(self):
        m=self.module()
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); self.prepare(p)
            manifest=m.create(p)
            result=m.verify(p)
            self.assertTrue(result["valid"])
            self.assertEqual(result["source_count"],5)
            self.assertEqual(result["advertised_input_count"],1)
            self.assertEqual(manifest["schema"],"Q77/freeze/1")

    def test_changed_or_added_source_is_rejected(self):
        m=self.module()
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); self.prepare(p); m.create(p)
            (p/"engine.py").write_text("print(78)\n")
            with self.assertRaises(ValueError):
                m.verify(p)
            (p/"engine.py").write_text("print(77)\n")
            (p/"extra.py").write_text("print(79)\n")
            with self.assertRaises(ValueError):
                m.verify(p)

    def test_blind_selection_must_follow_freeze(self):
        m=self.module()
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); self.prepare(p)
            (p/"examples"/"blind.json").write_text("{}\n")
            with self.assertRaises(ValueError):
                m.create(p)
            (p/"examples"/"blind.json").unlink()
            m.create(p)
            (p/"examples"/"blind.json").write_text("{}\n")
            self.assertTrue(m.verify(p)["valid"])

    def test_manifest_hash_and_one_time_create(self):
        m=self.module()
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); self.prepare(p); m.create(p)
            with self.assertRaises(ValueError):
                m.create(p)
            with self.assertRaises(ValueError):
                m.verify(p,expected_sha256="0"*64)

    def test_advertised_input_mutation_is_rejected(self):
        m=self.module()
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); self.prepare(p); m.create(p)
            (p/"examples"/"advertised.json").write_text('{"changed":true}\n')
            with self.assertRaises(ValueError):
                m.verify(p)

if __name__=="__main__":
    unittest.main()

