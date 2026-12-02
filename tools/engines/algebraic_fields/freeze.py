"""Create once, or verify, the complete pre-holdout source manifest."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
EXCLUDED = {"FREEZE-SHA256.json", "PACKAGE-SHA256.json", "BLIND-RECEIPT.json",
            "BLIND-SELECTION.json", "data/blind-input.json", "data/blind.json"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    def pairs(entries):
        result = dict(entries)
        if len(result) != len(entries):
            raise ValueError("duplicate manifest key")
        return result
    return json.loads(path.read_text(), object_pairs_hook=pairs)


def inventory(root):
    result = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if (rel.as_posix() in EXCLUDED or rel.parts[0] == "evidence" or
                "__pycache__" in rel.parts or path.suffix in (".pyc", ".zip")):
            continue
        result.append(rel.as_posix())
    return sorted(result)


def verify(root=ROOT):
    manifest_path = root / "FREEZE-SHA256.json"
    manifest = read(manifest_path)
    if set(manifest) != {"schema", "created_utc", "files"} or manifest["schema"] != "q93-freeze-v1":
        raise ValueError("invalid freeze manifest")
    files = manifest["files"]
    if type(files) is not dict or set(files) != set(inventory(root)):
        raise ValueError("freeze manifest does not match complete source inventory")
    for name, expected in files.items():
        if type(expected) is not str or digest(root / name) != expected:
            raise ValueError("frozen file changed: " + name)
    return {"frozen_files": len(files), "freeze_sha256": digest(manifest_path)}


def create(root=ROOT):
    destination = root / "FREEZE-SHA256.json"
    if destination.exists():
        raise ValueError("refusing to replace the existing freeze")
    if any((root / name).exists() for name in ("BLIND-SELECTION.json", "BLIND-RECEIPT.json",
                                             "data/blind-input.json", "data/blind.json")):
        raise ValueError("holdout data already exists before freeze")
    manifest = {"schema": "q93-freeze-v1", "created_utc": datetime.now(timezone.utc).isoformat(),
                "files": {name: digest(root / name) for name in inventory(root)}}
    with destination.open("x") as stream:
        stream.write(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    return verify(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(verify() if args.verify else create(), sort_keys=True))
    except (OSError, ValueError, TypeError) as error:
        print("freeze rejected: " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
