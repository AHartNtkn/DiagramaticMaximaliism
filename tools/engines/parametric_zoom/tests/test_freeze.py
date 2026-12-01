import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class FreezeTests(unittest.TestCase):
    def module(self):
        self.assertTrue((ROOT/"freeze.py").is_file(),"freeze implementation required")
        spec=importlib.util.spec_from_file_location("q68_freeze",ROOT/"freeze.py")
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        return mod

    def test_frozen_bytes_change_is_rejected(self):
        mod=self.module()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"checker.py").write_text("print('one')\n")
            mod.create_manifest(root)
            self.assertTrue(mod.verify_manifest(root)["verified"])
            (root/"checker.py").write_text("print('two')\n")
            with self.assertRaises(ValueError):
                mod.verify_manifest(root)

    def test_added_algorithm_is_rejected(self):
        mod=self.module()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"synth.py").write_text("pass\n")
            mod.create_manifest(root)
            (root/"extra_rule.py").write_text("pass\n")
            with self.assertRaises(ValueError):
                mod.verify_manifest(root)

    def test_postfreeze_evidence_does_not_change_algorithm_inventory(self):
        mod=self.module()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"synth.py").write_text("pass\n")
            mod.create_manifest(root)
            (root/"evidence").mkdir();(root/"evidence"/"selection.py").write_text("print(31)\n")
            self.assertTrue(mod.verify_manifest(root)["verified"])

    def test_prefreeze_independent_audit_scripts_are_frozen(self):
        mod=self.module()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"checker.py").write_text("pass\n")
            (root/"evidence").mkdir()
            audit=root/"evidence"/"independent_experiments.py"
            audit.write_text("assert True\n")
            manifest=mod.create_manifest(root)
            self.assertEqual(manifest["files"],2)
            audit.write_text("assert False\n")
            with self.assertRaises(ValueError):
                mod.verify_manifest(root)

    def test_manifest_cannot_escape_package(self):
        mod=self.module()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"synth.py").write_text("pass\n")
            mod.create_manifest(root)
            file=root/"freeze-manifest.json";data=json.loads(file.read_text())
            data["files"][0]["path"]="../outside.py";file.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                mod.verify_manifest(root)


if __name__=="__main__":
    unittest.main()
