#!/usr/bin/env python3
"""Create the pre-holdout SHA-256 manifest once, or verify it with the isolated checker."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


REQUIRED = frozenset({
    "checker.py", "SCHEMA.md", "PROOFS.md", "VOCABULARY.md", "docs/PLAN.md",
    "Q84-request-01.md", "explorer-template.html", "inputs/training.json",
    "certificates/training.json",
})
OPTIONAL = frozenset({"training-explorer.html", "README.md"})


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def file_digest(path):
    with path.open("rb") as stream:
        h = sha256()
        for chunk in iter(lambda: stream.read(131072), b""):
            h.update(chunk)
    return h.hexdigest()


def check_preconditions(root):
    for name in ("freeze-manifest.json", "freeze-event.json"):
        if os.path.lexists(root/name):
            raise ValueError(f"{name} already exists")
    for folder in ("inputs", "certificates"):
        if any((root/folder).glob("holdout*.json")):
            raise ValueError(f"pre-existing holdout in {folder}")


def snapshot(root):
    hashes = {}

    def raise_walk_error(error):
        raise error

    for dirname, dirs, files in os.walk(root, onerror=raise_walk_error, followlinks=False):
        directory = Path(dirname)
        dirs[:] = sorted(d for d in dirs if d != "__pycache__" and
                         not (directory == root and d == "reports"))
        for d in dirs:
            if (directory/d).is_symlink():
                raise ValueError(f"symlink directory in freeze tree: {directory/d}")
        for filename in sorted(files):
            path = directory/filename
            rel = path.relative_to(root)
            name = rel.as_posix()
            if path.is_symlink():
                raise ValueError(f"symlink file in freeze tree: {name}")
            wanted = (name in REQUIRED or name in OPTIONAL or path.suffix in {".py", ".js"} or
                      rel.parts[0] == "tests" or
                      (rel.parts[0] in {"docs", "context"} and path.suffix == ".md"))
            if wanted:
                if not path.is_file() or not path.resolve().is_relative_to(root):
                    raise ValueError(f"unsafe freeze path: {name}")
                hashes[name] = file_digest(path)
    missing = sorted(REQUIRED - hashes.keys())
    if missing:
        raise ValueError("missing required freeze files: " + ", ".join(missing))
    return dict(sorted(hashes.items()))


def create_freeze(root: Path) -> dict:
    """Publish immutable-by-protocol records using atomic, no-overwrite hard links."""
    root = Path(root).resolve(strict=True)
    check_preconditions(root)
    files = snapshot(root)
    manifest = {"algorithm":"sha256", "files":files}
    payload = json_bytes(manifest)
    event = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "manifest_sha256": sha256(payload).hexdigest(),
        "count": len(files),
        "holdout_input_absent": True,
        "external_timestamp": False,
        "label": "self-recorded sequence, not external timestamp",
    }
    manifest_path = root/"freeze-manifest.json"
    event_path = root/"freeze-event.json"
    with TemporaryDirectory(prefix=".freeze-staging-", dir=root) as staging:
        staged_manifest = Path(staging)/"manifest"
        staged_event = Path(staging)/"event"
        staged_manifest.write_bytes(payload)
        staged_event.write_bytes(json_bytes(event))
        check_preconditions(root)
        # link publishes an already complete file, and fails if a racing creator won.
        os.link(staged_manifest, manifest_path)
        try:
            os.link(staged_event, event_path)
        except OSError:
            if manifest_path.samefile(staged_manifest):
                manifest_path.unlink()
            raise
    return manifest


def verify(root):
    root = Path(root).resolve(strict=True)
    manifest = root/"freeze-manifest.json"
    event = json.loads((root/"freeze-event.json").read_bytes())
    if event["manifest_sha256"] != file_digest(manifest):
        raise ValueError("manifest hash differs from freeze-event record")
    info = json.loads(manifest.read_bytes())
    if (type(event["count"]) is not int or event["count"] != len(info["files"]) or
            event["holdout_input_absent"] is not True or event["external_timestamp"] is not False):
        raise ValueError("inconsistent freeze-event record")
    checker = root/"checker.py"
    if checker.is_symlink() or file_digest(checker) != info["files"]["checker.py"]:
        raise ValueError("manifest hash mismatch: checker.py")
    run = subprocess.run([sys.executable, "-I", str(checker), "--manifest", str(manifest)],
                         cwd=root, capture_output=True, text=True)
    if run.returncode:
        raise ValueError(run.stderr.strip() or "isolated verifier failed")
    return run.stdout.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--create", action="store_true")
    mode.add_argument("--verify", action="store_true")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    try:
        if args.create:
            manifest = create_freeze(args.root)
            print(f'created freeze with {len(manifest["files"])} files')
        else:
            print(verify(args.root))
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f"freeze failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
