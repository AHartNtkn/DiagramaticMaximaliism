#!/usr/bin/env python3
"""Prospective SHA-256 source freeze; results and new input data stay separate."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCUMENTS = ("PROOFS.md", "VOCABULARY.md", "SCHEMA.md", "CONTRACT.md", "README.md", "Q59-request-01.md")
POLICIES = ("vocabulary.json", "observations.json", "counter_bank.json")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_paths(root=ROOT):
    paths = set(root.glob("*.py"))
    paths.update(root / name for name in DOCUMENTS + POLICIES)
    for folder, pattern in (("tests", "*.py"), ("inputs", "*.json"), ("docs", "*.md")):
        paths.update((root / folder).rglob(pattern))
    # Executable independent proof fixtures are part of the freeze.
    paths.update((root / "research").glob("*.py"))
    paths.update((root / "research").glob("*.md"))
    upstream = root / "baseline" / "UPSTREAM_MANIFEST.json"
    paths.add(upstream)
    for entry in json.loads(upstream.read_text())["files"]:
        paths.add(root / "baseline" / entry["path"])
    # Golden bundles are inputs to regression verification, not mutable results.
    paths.update((root / "baseline" / "replay").glob("*/bundle.json"))
    for path in paths:
        if not path.is_file() or path.is_symlink():
            raise ValueError("missing or nonregular freeze input: " + str(path))
    return sorted(paths, key=lambda p: p.relative_to(root).as_posix())


def source_digest(entries):
    payload = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def create(path, root=ROOT):
    path = Path(path)
    if path.exists():
        raise ValueError("refusing to overwrite an existing prospective freeze")
    if (root / "blind" / "input.json").exists():
        raise ValueError("blind input already exists; this would not be a prospective freeze")
    entries = [{"path": p.relative_to(root).as_posix(), "sha256": sha256(p), "bytes": p.stat().st_size}
               for p in source_paths(root)]
    record = {"format": "Q59-SHA256-1", "created_utc": datetime.now(timezone.utc).isoformat(),
              "source_digest": source_digest(entries), "files": entries,
              "mutable_after_freeze": ["blind/*.json", "blind/*.md", "results/**", "Q59-gallery.html",
                                        "Q59-resolution.md", "verification-results/**", "reproduced/**", "delivery/**"]}
    path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    return verify(path, root)


def verify(path, root=ROOT):
    path = Path(path)
    data = json.loads(path.read_text())
    if data.get("format") != "Q59-SHA256-1":
        raise ValueError("unknown freeze format")
    expected = [p.relative_to(root).as_posix() for p in source_paths(root)]
    recorded = [e["path"] for e in data["files"]]
    if recorded != expected:
        raise ValueError("frozen source inventory changed")
    if source_digest(data["files"]) != data["source_digest"]:
        raise ValueError("manifest aggregate digest mismatch")
    for entry in data["files"]:
        p = root / entry["path"]
        if p.stat().st_size != entry["bytes"] or sha256(p) != entry["sha256"]:
            raise ValueError("frozen source changed: " + entry["path"])
    return {"verified": True, "files": len(recorded), "source_digest": data["source_digest"],
            "manifest_sha256": sha256(path)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("create", "verify"))
    parser.add_argument("manifest", nargs="?", default=str(ROOT / "freeze.json"))
    args = parser.parse_args()
    try:
        result = create(args.manifest) if args.action == "create" else verify(args.manifest)
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(json.dumps({"verified": False, "error": str(error)}))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
