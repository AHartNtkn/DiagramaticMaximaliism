#!/usr/bin/env python3
"""Create once, or verify, a complete SHA-256 source inventory."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

FROZEN_DOCUMENTS={"PROOFS.md","VOCABULARY.md","SCHEMA.md","CONTRACT.md","README.md","Q78-request-01.md"}
SUFFIXES={".py",".js",".css"}


def inventory(root):
    root=Path(root).resolve()
    files=[]
    for p in root.rglob("*"):
        rel=p.relative_to(root)
        if any(part in {"evidence","__pycache__",".git"} for part in rel.parts):
            continue
        selected=p.suffix in SUFFIXES or rel.as_posix() in FROZEN_DOCUMENTS or (
            rel.parts[0]=="context" and p.suffix==".md") or rel.as_posix()=="demo-input.json"
        if selected:
            if p.is_symlink() or not p.is_file():
                raise ValueError("Frozen paths must be regular files: "+str(rel))
            files.append(rel.as_posix())
    return sorted(files)


def checksum(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def create(root):
    root=Path(root).resolve()
    target=root/"freeze-manifest.json"
    if target.exists():
        raise ValueError("A freeze already exists; do not overwrite a committed freeze")
    names=inventory(root)
    if not names:
        raise ValueError("No sources to freeze")
    manifest=dict(schema="q78-freeze-v1",created_utc=datetime.now(timezone.utc).isoformat(),
        scope="All Python/JavaScript/CSS execution sources, tests, selected mathematical/schema documents, pinned context and baseline input; outputs and final evidence excluded.",
        files={name:dict(sha256=checksum(root/name),bytes=(root/name).stat().st_size) for name in names})
    with target.open("x",encoding="utf-8") as f:
        json.dump(manifest,f,ensure_ascii=False,indent=2)
        f.write("\n")
    return verify(root)


def verify(root):
    root=Path(root).resolve()
    target=root/"freeze-manifest.json"
    manifest=json.loads(target.read_text(encoding="utf-8"))
    if manifest.get("schema")!="q78-freeze-v1" or type(manifest.get("files")) is not dict:
        raise ValueError("Invalid freeze manifest")
    expected=sorted(manifest["files"])
    if inventory(root)!=expected:
        raise ValueError("Executable/document inventory differs from the frozen inventory")
    for name,metadata in manifest["files"].items():
        rel=Path(name)
        if rel.is_absolute() or ".." in rel.parts or rel.as_posix()!=name:
            raise ValueError("Invalid frozen relative path")
        if checksum(root/rel)!=metadata["sha256"] or (root/rel).stat().st_size!=metadata["bytes"]:
            raise ValueError("Frozen file changed: "+name)
    return dict(ok=True,file_count=len(expected),manifest_sha256=checksum(target),created_utc=manifest["created_utc"])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["create","verify"])
    parser.add_argument("root",nargs="?",default=str(Path(__file__).resolve().parent))
    args=parser.parse_args()
    try:
        print(json.dumps((create if args.action=="create" else verify)(args.root)))
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print(json.dumps(dict(ok=False,error=str(exc))))
        return 1
    return 0


if __name__=="__main__":
    sys.exit(main())
