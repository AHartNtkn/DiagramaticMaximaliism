#!/usr/bin/env python3
"""Create/verify the complete Q87 executable-source byte manifest."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys


def digest(path):
    data=path.read_bytes()
    return {"sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data)}


def code_paths(root):
    paths=set(root.glob("*.py")) | set(root.glob("*.js"))
    for name in ("workbench-shell.html","CONTRACT.md","SCHEMA.md"):
        path=root/name
        if path.exists():
            paths.add(path)
    return sorted(paths)


def create(root):
    path=root/"freeze-manifest.json"
    if path.exists():
        raise ValueError("refusing to overwrite an existing freeze manifest")
    files={str(p.relative_to(root)):digest(p) for p in code_paths(root)}
    if not files:
        raise ValueError("nothing to freeze")
    known={str(p.relative_to(root)):digest(p) for p in sorted((root/"worlds").glob("world[123].json"))}
    if (root/"worlds/world4.json").exists():
        raise ValueError("blind world4 already exists: freeze must precede selection")
    manifest={"schema":"q87.freeze/1","created_at_utc":datetime.now(timezone.utc).isoformat(),"files":files,"pre_freeze_worlds":known,"claim":"Byte-integrity record; chronology is documented separately, not externally timestamp-attested."}
    path.write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    return {"status":"frozen","files":len(files),"manifest_sha256":digest(path)["sha256"]}


def verify(root):
    path=root/"freeze-manifest.json"
    manifest=json.loads(path.read_text())
    if manifest.get("schema")!="q87.freeze/1":
        raise ValueError("unknown freeze schema")
    actual={str(p.relative_to(root)) for p in code_paths(root)}
    if actual!=set(manifest["files"]):
        raise ValueError("executable/specification file set changed")
    for section in ("files","pre_freeze_worlds"):
        for relative,expected in manifest[section].items():
            source=(root/relative).resolve()
            if not source.is_relative_to(root.resolve()):
                raise ValueError("manifest path escapes bundle")
            if not source.exists() or digest(source)!=expected:
                raise ValueError("frozen bytes differ: "+relative)
    return {"status":"verified","files":len(manifest["files"]),"manifest_sha256":digest(path)["sha256"]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("create","verify"))
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    args=parser.parse_args()
    try:
        result=create(args.root.resolve()) if args.action=="create" else verify(args.root.resolve())
    except (ValueError,OSError,KeyError) as error:
        print(json.dumps({"status":"failed","reason":str(error)}),file=sys.stderr)
        return 1
    print(json.dumps(result))
    return 0


if __name__=="__main__":
    sys.exit(main())
