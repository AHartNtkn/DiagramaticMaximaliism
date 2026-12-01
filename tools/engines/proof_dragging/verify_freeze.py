#!/usr/bin/env python3
"""Independently verify every file committed before the blind calculus."""
import hashlib
import json
from pathlib import Path
import sys

def verify(root):
    path=root/"freeze-manifest.json"
    data=path.read_bytes()
    manifest=json.loads(data)
    if manifest.get("format")!="q71-freeze-v1" or manifest.get("holdout_selected") is not False or manifest.get("holdout_file_absent") is not True:
        raise ValueError("not a valid preselection manifest")
    seen=set()
    for item in manifest["files"]:
        name=item["path"]
        if name in seen or Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError("unsafe or duplicate manifest path")
        seen.add(name)
        actual=(root/name).read_bytes()
        if len(actual)!=item["bytes"] or hashlib.sha256(actual).hexdigest()!=item["sha256"]:
            raise ValueError("frozen file changed: "+name)
    required={"engine.js","checker.py","analyzer.js","workbench.js","generate.py","SCHEMA.md"}
    if not required<=seen:raise ValueError("manifest omits a required core file")
    return dict(status="ok",frozen_files=len(seen),manifest_sha256=hashlib.sha256(data).hexdigest())

if __name__=="__main__":
    try:print(json.dumps(verify(Path(__file__).resolve().parent)))
    except (OSError,ValueError,KeyError,TypeError) as error:
        print(json.dumps(dict(status="error",error=str(error))))
        sys.exit(1)
