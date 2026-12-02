#!/usr/bin/env python3
"""Verify every pre-holdout frozen byte digest."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    manifest = json.loads((ROOT/"FREEZE.json").read_text())
    failed = [f for f, value in manifest["files"].items() if hashlib.sha256((ROOT/f).read_bytes()).hexdigest() != value]
    if failed:
        raise SystemExit("changed frozen files: " + ", ".join(failed))
    print(json.dumps({"status": "passed", "frozen_files": len(manifest["files"]),
                      "manifest_sha256": hashlib.sha256((ROOT/"FREEZE.json").read_bytes()).hexdigest()}, sort_keys=True))


if __name__ == "__main__":
    main()
