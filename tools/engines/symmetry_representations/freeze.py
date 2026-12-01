#!/usr/bin/env python3
"""Create once, or verify, the pre-holdout SHA-256 source manifest."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys


def source_files(root):
    paths = set(root.glob("*.py")) | set(root.glob("*.js"))
    tests = root / "tests"
    if tests.exists():
        paths.update(tests.rglob("*.py"))
        paths.update(tests.rglob("*.js"))
    for name in ("explorer_template.html", "SCHEMA.md", "PROOFS.md", "VOCABULARY.md", "fixtures/baseline.json"):
        p = root / name
        if p.exists():
            paths.add(p)
    return sorted(paths)


def hashes(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in source_files(root)}


def create(root):
    target = root / "freeze-manifest.json"
    if target.exists():
        raise ValueError("A freeze already exists; it cannot be replaced")
    if any((root / name).exists() for name in ("fixtures/blind.json", "HOLDOUT.md", "holdout-selection.json")):
        raise ValueError("Held-out data already exists; cannot claim a pre-selection freeze")
    files = hashes(root)
    if not files:
        raise ValueError("No source files to freeze")
    manifest = {"schema": "q85-freeze-v1", "algorithm": "sha256",
                "created_utc": datetime.now(timezone.utc).isoformat(),
                "stage": "before-heldout-selection", "files": files}
    with target.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(manifest, indent=2, sort_keys=True)+"\n")
    return verify(root)


def verify(root):
    target = root / "freeze-manifest.json"
    manifest = json.loads(target.read_text())
    if manifest.get("schema") != "q85-freeze-v1" or manifest.get("algorithm") != "sha256":
        raise ValueError("Unknown freeze format")
    actual = hashes(root)
    expected = manifest["files"]
    if actual != expected:
        different = sorted(k for k in set(actual) | set(expected) if actual.get(k) != expected.get(k))
        raise ValueError("Frozen source mismatch: " + ", ".join(different))
    return {"valid": True, "files": len(actual), "manifest_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            "created_utc": manifest["created_utc"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("create", "verify"))
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    try:
        result = (create if args.action == "create" else verify)(args.root.resolve())
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(json.dumps({"valid": False, "error": str(error)}))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
