"""The freeze must reject code changes and bind the later input bytes."""
import json
from pathlib import Path
import tempfile
import unittest

import freeze


class FreezeTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        for relative in freeze.NAMES:
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("fixture\n", encoding="utf-8")
        (self.root / "engine.py").write_text("answer = 42\n", encoding="utf-8")
        (self.root / "SCHEMA.md").write_text("Exact schema.\n", encoding="utf-8")

    def test_replay_and_unfrozen_result_file(self):
        result = freeze.seal(self.root)
        (self.root / "result.json").write_text("{}\n", encoding="utf-8")
        self.assertEqual(freeze.verify(self.root)["manifest_sha256"], result["manifest_sha256"])

    def test_changed_deleted_and_added_sources_are_rejected(self):
        freeze.seal(self.root)
        source = self.root / "engine.py"
        source.write_text("answer = 41\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            freeze.verify(self.root)
        source.write_text("answer = 42\n", encoding="utf-8")
        source.unlink()
        with self.assertRaises(ValueError):
            freeze.verify(self.root)
        source.write_text("answer = 42\n", encoding="utf-8")
        (self.root / "late_algorithm.js").write_text("void 0;\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            freeze.verify(self.root)

    def test_manifest_is_write_once_and_digest_bound(self):
        freeze.seal(self.root)
        with self.assertRaises(FileExistsError):
            freeze.seal(self.root)
        path = self.root / "freeze-manifest.json"
        value = json.loads(path.read_text(encoding="utf-8"))
        value["created_utc"] = "2000-01-01T00:00:00+00:00"
        path.write_text(json.dumps(value), encoding="utf-8")
        with self.assertRaises(ValueError):
            freeze.verify(self.root)

    def test_source_symlink_is_rejected(self):
        (self.root / "alias.py").symlink_to(self.root / "engine.py")
        with self.assertRaises(ValueError):
            freeze.seal(self.root)

    def test_missing_required_contract_cannot_be_frozen(self):
        (self.root / "SCHEMA.md").unlink()
        with self.assertRaises(ValueError):
            freeze.seal(self.root)

    def test_changed_manifest_entry_cannot_escape_root(self):
        freeze.seal(self.root)
        path = self.root / "freeze-manifest.json"
        value = json.loads(path.read_text(encoding="utf-8"))
        value["files"][0]["path"] = "../escape.py"
        contents = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
        path.write_bytes(contents)
        (self.root / "freeze-manifest.sha256").write_text(
            freeze.digest(contents) + "  freeze-manifest.json\n", encoding="ascii")
        with self.assertRaises(ValueError):
            freeze.verify(self.root)


if __name__ == "__main__":
    unittest.main()
