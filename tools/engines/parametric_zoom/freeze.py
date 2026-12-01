#!/usr/bin/env python3
"""Freeze algorithm bytes before holdout selection; verify the same inventory."""
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import json
import secrets

RULE_DOCUMENTS={"DESIGN.md","SCHEMA.md","PROOFS.md","VOCABULARY.md"}
AUDIT_SCRIPTS={"evidence/independent_experiments.py","evidence/independent_geometry.js"}


def inventory(root):
    root=Path(root).resolve()
    files=[]
    for path in root.rglob("*"):
        relative=path.relative_to(root)
        if not path.is_file() or any(p in ("__pycache__","context") for p in relative.parts):
            continue
        if "evidence" in relative.parts and relative.as_posix() not in AUDIT_SCRIPTS:
            continue
        selected=(path.suffix in (".py",".js") or path.name in RULE_DOCUMENTS
                  or path.name in ("viewer_shell.html","certificates.json","viewer_oracle.json"))
        if selected:
            if path.is_symlink() or not path.resolve().is_relative_to(root):
                raise ValueError("frozen file must be a regular local file")
            files.append(relative.as_posix())
    return sorted(files)


def create_manifest(root,manifest_name="freeze-manifest.json"):
    root=Path(root).resolve()
    dest=root/manifest_name
    if dest.exists():
        raise ValueError("a freeze manifest already exists; refusing to reset the holdout boundary")
    files=[]
    for name in inventory(root):
        raw=(root/name).read_bytes()
        files.append({"path":name,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()})
    if not files:
        raise ValueError("empty algorithm inventory")
    data={"schema":"q68-freeze-v1","created_utc":datetime.now(timezone.utc).isoformat(),
          "nonce":secrets.token_hex(32),
          "protocol":"Independent holdout inputs are selected after this manifest; frozen algorithms cannot change.",
          "inventory_policy":"Python and JavaScript outside evidence/context, plus the two pre-freeze independent audit scripts; fixed rule documents, viewer shell, development certificates and viewer oracle.",
          "files":files}
    dest.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
    return verify_manifest(root,manifest_name)


def verify_manifest(root,manifest_name="freeze-manifest.json"):
    root=Path(root).resolve()
    data=json.loads((root/manifest_name).read_text())
    if data.get("schema")!="q68-freeze-v1" or not isinstance(data.get("files"),list):
        raise ValueError("invalid freeze manifest")
    recorded=[]
    for record in data["files"]:
        name=record.get("path")
        if not isinstance(name,str):
            raise ValueError("invalid frozen path")
        pure=PurePosixPath(name)
        if pure.is_absolute() or ".." in pure.parts or str(pure)!=name:
            raise ValueError("unsafe frozen path")
        path=root/name
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root):
            raise ValueError("missing or unsafe frozen file: "+name)
        raw=path.read_bytes()
        if len(raw)!=record.get("bytes") or hashlib.sha256(raw).hexdigest()!=record.get("sha256"):
            raise ValueError("frozen bytes changed: "+name)
        recorded.append(name)
    if recorded!=sorted(set(recorded)) or recorded!=inventory(root):
        raise ValueError("frozen algorithm inventory changed")
    digest=hashlib.sha256((root/manifest_name).read_bytes()).hexdigest()
    return {"verified":True,"files":len(recorded),"manifest_sha256":digest,
            "created_utc":data["created_utc"]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=("create","verify"))
    parser.add_argument("--root",default=str(Path(__file__).resolve().parent))
    parser.add_argument("--manifest",default="freeze-manifest.json")
    args=parser.parse_args()
    try:
        result=(create_manifest if args.command=="create" else verify_manifest)(args.root,args.manifest)
    except (ValueError,OSError,json.JSONDecodeError) as exc:
        parser.exit(1,str(exc)+"\n")
    print(json.dumps(result,sort_keys=True))


if __name__=="__main__":
    main()
