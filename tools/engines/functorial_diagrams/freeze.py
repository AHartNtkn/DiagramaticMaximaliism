#!/usr/bin/env python3
"""Create and verify a one-time Q77 source freeze and advertised-input manifest."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

DOCS=("SCHEMA.md","PROOFS.md","VOCABULARY.md")
def require(condition,message):
    if not condition:
        raise ValueError(message)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def source_paths(root):
    files=[]
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel=path.relative_to(root)
        if "__pycache__" in rel.parts or any(p.startswith(".") for p in rel.parts):
            continue
        if path.suffix in (".py",".js") or rel.as_posix() in DOCS:
            require(not path.is_symlink(),"source symlinks are not accepted")
            files.append(path)
    return sorted(files,key=lambda p:p.relative_to(root).as_posix())

def entry(root,path):
    return {"path":path.relative_to(root).as_posix(),"size":path.stat().st_size,"sha256":sha(path)}

def advertised(root):
    return sorted((p for p in (root/"examples").glob("*.json") if not p.name.startswith("blind")),key=lambda p:p.name)

def create(root):
    root=Path(root).resolve()
    target=root/"freeze-manifest.json"
    require(not target.exists(),"freeze already exists; it must not be rewritten")
    require(not list((root/"examples").glob("blind*.json")),"blind input already exists before freeze")
    require(all((root/d).is_file() for d in DOCS),"proofs, vocabulary and schema must exist before freeze")
    manifest={"schema":"Q77/freeze/1","created_utc":datetime.now(timezone.utc).isoformat(),
              "hash_algorithm":"SHA-256","sources":[entry(root,p) for p in source_paths(root)],
              "advertised_inputs":[entry(root,p) for p in advertised(root)],
              "protocol":"Freeze sources and advertised inputs before selecting or encoding any blind input."}
    target.write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    return manifest

def verify(root,expected_sha256=None):
    root=Path(root).resolve(); target=root/"freeze-manifest.json"
    require(target.is_file(),"freeze manifest is missing")
    if expected_sha256 is not None:
        require(sha(target)==expected_sha256,"freeze manifest hash differs from pinned value")
    m=json.loads(target.read_text())
    require(m.get("schema")=="Q77/freeze/1","unknown freeze schema")
    require(set(m)=={"schema","created_utc","hash_algorithm","sources","advertised_inputs","protocol"},"unknown manifest keys")
    require(m["hash_algorithm"]=="SHA-256","unsupported hash algorithm")
    for key,current in (("sources",source_paths(root)),("advertised_inputs",advertised(root))):
        expected=m[key]
        require(isinstance(expected,list),"manifest entries must be a list")
        require([x["path"] for x in expected]==[p.relative_to(root).as_posix() for p in current],key+" file set changed")
        for record,path in zip(expected,current):
            require(set(record)=={"path","size","sha256"},"unknown manifest entry key")
            require(record==entry(root,path),"frozen file changed: "+record["path"])
    return {"valid":True,"manifest_sha256":sha(target),"source_count":len(m["sources"]),
            "advertised_input_count":len(m["advertised_inputs"]),"created_utc":m["created_utc"]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("create","verify"))
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    p.add_argument("--expected-sha256")
    a=p.parse_args()
    try:
        if a.action=="create":
            create(a.root)
        print(json.dumps(verify(a.root,a.expected_sha256),sort_keys=True))
        return 0
    except (ValueError,KeyError,OSError,json.JSONDecodeError) as e:
        print(json.dumps({"valid":False,"error":str(e)}),file=sys.stderr)
        return 1

if __name__=="__main__":
    sys.exit(main())

