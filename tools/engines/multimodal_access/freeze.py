#!/usr/bin/env python3
"""Content-bound source freeze and independently selected data-only holdout receipt."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

ROOT=Path(__file__).resolve().parent
REQUIRED={"compiler.py","checker.py","make_worlds.py","build_explorer.py","run_all.py","freeze.py",
          "test_core.py","checker_tests.py","forgery_tests.py","test_pipeline.py",
          "explorer.js","explorer.html.in","node_tests.js","node_browser_tests.js",
          "SCHEMA.md","PROOFS.md","VOCABULARY.md","Q88-request-01.md",
          "worlds/world1_boolean_lattice.json","worlds/world2_colored_triangle.json","worlds/world3_diamond_proofs.json"}


def fail(condition,message):
    if not condition: raise ValueError(message)


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def date(text):
    fail(type(text) is str,"timestamp must be a string")
    d=datetime.fromisoformat(text.replace("Z","+00:00")); fail(d.tzinfo is not None,"timestamp needs a timezone")
    return d


def load(path):
    def pairs(items):
        d={}
        for k,v in items:
            fail(k not in d,"duplicate JSON key"); d[k]=v
        return d
    return json.loads(Path(path).read_text(encoding="utf-8"),object_pairs_hook=pairs)


def safe_path(root,text):
    fail(type(text) is str and text and not PurePosixPath(text).is_absolute() and ".." not in PurePosixPath(text).parts,"unsafe relative path")
    p=root/text
    fail(not p.is_symlink() and p.resolve().is_relative_to(root.resolve()),"symlink or escaping path")
    return p


def source_paths(root=ROOT):
    root=Path(root)
    paths=set(REQUIRED)
    for p in root.rglob("*"):
        if not p.is_file(): continue
        rel=p.relative_to(root).as_posix()
        if rel.startswith(("holdout/","__pycache__/","reports/","certificates/")): continue
        if p.suffix in (".py",".js") or p.name.endswith(".html.in"): paths.add(rel)
    for rel in paths: fail(safe_path(root,rel).is_file(),"missing frozen source: "+rel)
    return sorted(paths)


def create(root=ROOT):
    root=Path(root); target=root/"freeze-manifest.json"
    fail(not target.exists(),"refusing to replace an existing freeze")
    fail(not (root/"holdout"/"receipt.json").exists(),"holdout receipt precedes freeze")
    fail(not (root/"holdout").exists() or not any((root/"holdout").iterdir()),"holdout material already exists before freeze")
    existing={p.relative_to(root).as_posix() for p in (root/"worlds").glob("*.json")}
    expected={p for p in REQUIRED if p.startswith("worlds/")}
    fail(existing==expected,"a non-baseline subject already exists before freeze")
    sources=[dict(path=rel,sha256=sha(root/rel),bytes=(root/rel).stat().st_size) for rel in source_paths(root)]
    payload=dict(schema="q88-freeze-1",created_utc=utc_now(),source_files=sources,
                 protocol="Freeze common sources before a fresh independent worker selects a data-only fourth subject.")
    manifest=dict(payload,manifest_id=hashlib.sha256(canonical(payload).encode()).hexdigest())
    target.write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return manifest


def verify(root=ROOT,require_holdout=False):
    root=Path(root); manifest=load(root/"freeze-manifest.json")
    fail(set(manifest)=={"schema","created_utc","source_files","protocol","manifest_id"},"manifest fields")
    fail(manifest["schema"]=="q88-freeze-1","manifest schema")
    date(manifest["created_utc"])
    payload={k:v for k,v in manifest.items() if k!="manifest_id"}
    fail(manifest["manifest_id"]==hashlib.sha256(canonical(payload).encode()).hexdigest(),"manifest digest mismatch")
    entries=manifest["source_files"]
    fail(type(entries) is list and [e["path"] for e in entries]==source_paths(root),"frozen source roster changed")
    for e in entries:
        fail(set(e)=={"path","sha256","bytes"} and type(e["bytes"]) is int,"source record fields/types")
        p=safe_path(root,e["path"])
        fail(p.stat().st_size==e["bytes"] and sha(p)==e["sha256"],"frozen source changed: "+e["path"])
    allowed={e["path"] for e in entries if e["path"].startswith("worlds/")}
    receipt_file=root/"holdout"/"receipt.json"; receipt=None
    if receipt_file.exists():
        receipt=load(receipt_file)
        fields={"schema","manifest_id","manifest_file_sha256","selected_utc","subject_id","subject_path",
                "subject_sha256","generator_path","generator_sha256","selection_statement"}
        fail(set(receipt)==fields and receipt["schema"]=="q88-holdout-1","holdout receipt schema")
        fail(receipt["manifest_id"]==manifest["manifest_id"] and receipt["manifest_file_sha256"]==sha(root/"freeze-manifest.json"),"holdout freeze binding mismatch")
        fail(date(receipt["selected_utc"])>=date(manifest["created_utc"]),"selection predates freeze")
        fail(type(receipt["selection_statement"]) is str and bool(receipt["selection_statement"]),"missing selection attestation")
        fail(receipt["subject_path"].startswith("worlds/world4_") and receipt["subject_path"].endswith(".json"),"holdout subject path")
        fail(receipt["generator_path"].startswith("holdout/") and receipt["generator_path"].endswith(".py"),"holdout generator path")
        for path_key,hash_key in (("subject_path","subject_sha256"),("generator_path","generator_sha256")):
            p=safe_path(root,receipt[path_key]); fail(p.is_file() and sha(p)==receipt[hash_key],"holdout content mismatch: "+path_key)
        declared=load(root/receipt["subject_path"])
        fail(declared["id"]==receipt["subject_id"],"holdout subject identity mismatch")
        fail(type(declared["id"]) is str and declared["id"].startswith("world4_"),"holdout ID must use the distinct world4 namespace")
        baselines=[load(root/path) for path in sorted(allowed)]
        fail(declared["id"] not in {s["id"] for s in baselines},"holdout reuses a baseline ID")
        structural=lambda s:canonical({k:v for k,v in s.items() if k not in ("id","title","description")})
        fail(all(structural(declared)!=structural(s) for s in baselines),"holdout is a renamed baseline declaration")
        fail(all(receipt["subject_sha256"]!=sha(root/path) for path in allowed),"holdout duplicates baseline bytes")
        allowed.add(receipt["subject_path"])
    fail(not require_holdout or receipt is not None,"required post-freeze holdout is absent")
    actual={p.relative_to(root).as_posix() for p in (root/"worlds").glob("*.json")}
    fail(actual==allowed,"subject roster differs from frozen baseline and receipt")
    subject_ids=[load(root/path)["id"] for path in sorted(actual)]
    fail(len(subject_ids)==len(set(subject_ids)),"duplicate subject IDs")
    return dict(status="verified",manifest_id=manifest["manifest_id"],sources=len(entries),
                holdout=receipt["subject_id"] if receipt else None)


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("command",choices=["create","verify"])
    p.add_argument("--require-holdout",action="store_true"); args=p.parse_args()
    result=create() if args.command=="create" else verify(require_holdout=args.require_holdout)
    print(json.dumps(result,sort_keys=True))


if __name__=="__main__":
    main()
