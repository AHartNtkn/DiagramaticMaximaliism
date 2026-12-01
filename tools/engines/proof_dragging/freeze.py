#!/usr/bin/env python3
"""Create the one-time pre-holdout implementation commitment."""
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def main():
    target = ROOT / "freeze-manifest.json"
    if target.exists():
        raise SystemExit("Refusing to overwrite the existing freeze manifest.")
    if (ROOT / "worlds" / "w4.json").exists() or (ROOT / "HOLDOUT.md").exists():
        raise SystemExit("A holdout already exists; a preselection freeze cannot be claimed.")
    files = ["engine.js", "checker.py", "analyzer.js", "workbench.js", "generate.py", "make_worlds.py", "ENGINE-CONTRACT.md", "ANALYSIS-CONTRACT.md", "SCHEMA.md", "freeze.py", "verify_freeze.py", "run_all.py", "package.json", "package-lock.json", "reports/prefreeze-verification.json"]
    files += [str(p.relative_to(ROOT)) for p in sorted((ROOT / "tests").glob("*.py"))]
    files += [str(p.relative_to(ROOT)) for p in sorted((ROOT / "tests").glob("*.js"))]
    files += [f"worlds/w{i}.json" for i in (1, 2, 3)]
    entries=[]
    for name in sorted(set(files)):
        data=(ROOT/name).read_bytes()
        entries.append(dict(path=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    manifest=dict(format="q71-freeze-v1",created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),holdout_selected=False,holdout_file_absent=True,scope="Core compiler, target geometry, completion analyzer, isolated checker, generator, UI, prefreeze tests, and three disclosed calculi",chronology_limit="This manifest is a byte-integrity commitment and session chronology record, not an external timestamp authority.",files=entries)
    target.write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps(dict(status="ok",frozen_files=len(entries),manifest_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),created_utc=manifest["created_utc"])))

if __name__ == "__main__":main()
