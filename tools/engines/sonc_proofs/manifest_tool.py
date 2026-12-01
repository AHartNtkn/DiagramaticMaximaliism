#!/usr/bin/env python3
"""Freeze and verify all root executable source and discovery configuration."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


MANIFEST = "freeze-manifest.json"
SUFFIXES = {".py", ".js", ".html"}
CONFIGURATION = {"benchmark_cases.json", "explorer_state_cases.json", "obstruction_certificates.json",
                 "PROOFS.md", "SCHEMA.md", "VOCABULARY.md", "README.md", "PLAN.md"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_files(root):
    return sorted(p.name for p in root.iterdir() if p.is_file() and (p.suffix in SUFFIXES or p.name in CONFIGURATION))


def freeze(root):
    root = Path(root)
    if (root/MANIFEST).exists():
        raise ValueError("manifest already exists; preserve an invalidated trial instead of overwriting it")
    manifest = {"schema":"q70.freeze.v1", "created_at_utc":datetime.now(timezone.utc).isoformat(),
                "scope":"Every root Python, JavaScript and HTML file plus the named discovery configuration and proof documents; results and post-freeze holdout data are excluded.",
                "holdout_state":"not selected or encoded", "files":{name:digest(root/name) for name in source_files(root)}}
    (root/MANIFEST).write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    return {"status":"frozen","manifest_sha256":digest(root/MANIFEST),"files":len(manifest["files"]),"created_at_utc":manifest["created_at_utc"]}


def verify(root):
    root = Path(root)
    manifest = json.loads((root/MANIFEST).read_text())
    if manifest.get("schema") != "q70.freeze.v1" or not isinstance(manifest.get("files"),dict):
        raise ValueError("invalid freeze manifest")
    if sorted(manifest["files"]) != source_files(root):
        raise ValueError("the executable source/configuration inventory differs from the freeze")
    for name, sha in manifest["files"].items():
        if Path(name).name != name or digest(root/name) != sha:
            raise ValueError("frozen file changed: "+name)
    return {"status":"ok","files":len(manifest["files"]),"manifest_sha256":digest(root/MANIFEST)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["freeze","verify"])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    print(json.dumps(freeze(args.root) if args.action == "freeze" else verify(args.root),sort_keys=True))


if __name__ == "__main__":
    main()
