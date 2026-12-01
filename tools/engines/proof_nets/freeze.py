#!/usr/bin/env python3
"""Write-once SHA-256 inventory for Q65 algorithms, tests and formal contracts."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
NAMES = {"PROOFS.md", "SCHEMA.md", "VOCABULARY.md", "HOLDOUT-PROTOCOL.md",
         "README.md", "inspector_template.html", "examples/inputs.json",
         "engine.py", "mll_engine.py", "sharing_engine.py", "rewrite_engine.py",
         "checker.py", "build_checker.py", "checker_parts/main.py", "checker_parts/mll.py",
         "checker_parts/sharing.py", "checker_parts/rewrite.py", "render.py", "viewer.js",
         "inspector.js", "state_agreement.js", "dom_agreement.js", "port_boundary.py",
         "freeze.py", "run_all.py", "verify_holdout.py"}
POLICY = {"all_recursive_suffixes": [".js", ".py"],
          "exact_paths": sorted(NAMES), "context_suffix": ".md"}


def digest(contents):
    return hashlib.sha256(contents).hexdigest()


def selected_paths(root):
    root = Path(root).resolve()
    missing = sorted(relative for relative in NAMES if not (root / relative).is_file())
    if missing:
        raise ValueError("required freeze files missing: " + ", ".join(missing))
    selected = []
    for path in root.rglob("*"):
        relative = path.relative_to(root).as_posix()
        parts = PurePosixPath(relative).parts
        if "__pycache__" in parts or ".git" in parts:
            continue
        # Even directory symlinks are rejected: rglob must not silently omit code.
        if path.is_symlink():
            raise ValueError("symlink in freeze tree: " + relative)
        if not path.is_file():
            continue
        if (path.suffix in (".py", ".js") or relative in NAMES or
                (parts[0] == "context" and path.suffix == ".md")):
            selected.append(relative)
    if not selected:
        raise ValueError("no freeze inputs")
    return sorted(selected)


def seal(root=ROOT):
    root = Path(root).resolve()
    manifest, sidecar = root / "freeze-manifest.json", root / "freeze-manifest.sha256"
    if manifest.exists() or sidecar.exists():
        raise FileExistsError("freeze already exists; never replace it after a holdout")
    entries = []
    for relative in selected_paths(root):
        contents = (root / relative).read_bytes()
        entries.append({"path": relative, "bytes": len(contents), "sha256": digest(contents)})
    value = {"schema": "q65-freeze-v1", "hash_algorithm": "sha256",
             "created_utc": datetime.now(timezone.utc).isoformat(),
             "selection_policy": POLICY, "files": entries}
    contents = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode("utf-8")
    manifest_hash = digest(contents)
    with manifest.open("xb") as stream:
        stream.write(contents)
    with sidecar.open("x", encoding="ascii") as stream:
        stream.write(manifest_hash + "  freeze-manifest.json\n")
    return verify(root)


def verify(root=ROOT):
    root = Path(root).resolve()
    manifest, sidecar = root / "freeze-manifest.json", root / "freeze-manifest.sha256"
    if manifest.is_symlink() or sidecar.is_symlink():
        raise ValueError("freeze files cannot be symlinks")
    contents = manifest.read_bytes()
    actual_hash = digest(contents)
    if sidecar.read_text(encoding="ascii") != actual_hash + "  freeze-manifest.json\n":
        raise ValueError("manifest digest differs")
    value = json.loads(contents)
    if (set(value) != {"schema", "hash_algorithm", "created_utc", "selection_policy", "files"}
            or value["schema"] != "q65-freeze-v1" or value["hash_algorithm"] != "sha256"
            or value["selection_policy"] != POLICY):
        raise ValueError("unsupported freeze manifest")
    stamp = datetime.fromisoformat(value["created_utc"])
    if stamp.tzinfo is None:
        raise ValueError("freeze timestamp needs a timezone")
    entries = value["files"]
    if not isinstance(entries, list) or not entries:
        raise ValueError("manifest has no files")
    names = []
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"path", "bytes", "sha256"}:
            raise ValueError("malformed freeze entry")
        relative = entry["path"]
        if not isinstance(relative, str):
            raise ValueError("non-string freeze path")
        path = PurePosixPath(relative)
        if path.is_absolute() or ".." in path.parts or path.as_posix() != relative:
            raise ValueError("unsafe freeze path")
        names.append(relative)
        target = root / relative
        if target.is_symlink() or not target.is_file() or not target.resolve().is_relative_to(root):
            raise ValueError("missing or unsafe frozen file: " + relative)
        data = target.read_bytes()
        if type(entry["bytes"]) is not int or len(data) != entry["bytes"] or digest(data) != entry["sha256"]:
            raise ValueError("frozen bytes differ: " + relative)
    if names != selected_paths(root):
        raise ValueError("frozen source inventory differs; added, omitted or duplicate source")
    return {"ok": True, "files": len(entries), "manifest_sha256": actual_hash,
            "created_utc": value["created_utc"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("create", "verify"))
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    print(json.dumps((seal if args.operation == "create" else verify)(args.root), sort_keys=True))


if __name__ == "__main__":
    main()
