#!/usr/bin/env python3
"""Verify every delivered file's exact bytes against MANIFEST.json."""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    manifest = json.loads((ROOT / "MANIFEST.json").read_text())
    for item in manifest["files"]:
        path = ROOT / item["path"]
        assert path.is_file(), "Missing delivered file: " + item["path"]
        data = path.read_bytes()
        assert len(data) == item["bytes"], "Wrong file size: " + item["path"]
        assert sha256(data).hexdigest() == item["sha256"], "Changed delivered file: " + item["path"]
    print(json.dumps({"status": "passed", "verified_files": len(manifest["files"]),
                      "scope": "Listed delivered files only; regenerated outputs may deliberately differ in timing or environment metadata."}, indent=2))


if __name__ == "__main__":
    main()
