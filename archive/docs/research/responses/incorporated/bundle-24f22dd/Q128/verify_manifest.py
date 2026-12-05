#!/usr/bin/env python3
"""Verify the delivered evidence bytes before regenerating any reports."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath


def main() -> int:
    root = Path(__file__).resolve().parent
    manifest_path = root / "MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema") != "q128-03.delivery-manifest/1":
        raise SystemExit("Unsupported delivery manifest schema")
    records = manifest.get("files")
    if not isinstance(records, list):
        raise SystemExit("The delivery manifest has no file list")
    seen = set()
    failures = []
    for record in records:
        relative = PurePosixPath(record["path"])
        if relative.is_absolute() or ".." in relative.parts or str(relative) in seen:
            failures.append({"path": str(relative), "error": "Unsafe or repeated path"})
            continue
        seen.add(str(relative))
        path = root.joinpath(*relative.parts)
        if not path.is_file():
            failures.append({"path": str(relative), "error": "Missing file"})
            continue
        data = path.read_bytes()
        actual = hashlib.sha256(data).hexdigest()
        if len(data) != record["bytes"] or actual != record["sha256"]:
            failures.append({"path": str(relative), "error": "Bytes differ from delivery manifest"})
    result = {
        "status": "passed" if not failures else "failed",
        "files_checked": len(records),
        "failures": failures,
        "scope": "Delivered byte identity, not an external authorship or timestamp attestation.",
    }
    print(json.dumps(result, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
