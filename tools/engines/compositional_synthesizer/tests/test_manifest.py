import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def module(name):
    spec = importlib.util.spec_from_file_location("manifest_test_" + name, ROOT / (name + ".py"))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


class ManifestTests(unittest.TestCase):
    def test_machine_vocabulary_covers_every_constructor(self):
        generated = module("make_vocabulary").inventory()
        recorded = json.loads((ROOT / "vocabulary.json").read_text())
        self.assertEqual(generated, recorded)
        self.assertEqual(len(recorded["constructors"]), 32)
        self.assertEqual(len(recorded["geometry_predicates"]), 11)

    def test_standalone_checker_is_exact_assembly(self):
        self.assertEqual(module("build_checker").assembled(ROOT), (ROOT / "checker.py").read_text())

    def test_manifest_rejects_changed_bytes_and_new_source(self):
        freeze = module("freeze")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for path in freeze.source_paths(ROOT):
                target = root / path.relative_to(ROOT)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
            manifest = root / "freeze.json"
            freeze.create(manifest, root)
            self.assertTrue(freeze.verify(manifest, root)["verified"])
            kernel = root / "kernel.py"
            original = kernel.read_bytes()
            kernel.write_bytes(original + b"\n# altered\n")
            with self.assertRaisesRegex(ValueError, "frozen source changed"):
                freeze.verify(manifest, root)
            kernel.write_bytes(original)
            (root / "undeclared.py").write_text("value = 1\n")
            with self.assertRaisesRegex(ValueError, "inventory changed"):
                freeze.verify(manifest, root)


if __name__ == "__main__":
    unittest.main()
