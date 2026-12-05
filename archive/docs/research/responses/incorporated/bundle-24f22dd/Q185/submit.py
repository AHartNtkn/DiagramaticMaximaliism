#!/usr/bin/env python3
"""Archive a bounded learned proposal and return only fixed verifier feedback."""
from __future__ import annotations
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
from verify import verify, digest, frozen_check


SOURCE_MODES={"donor":"closed","direct":"none","changed_donor":"strict","changed_target":"closed"}


def submit(invocation_path,candidate_path,candidate_id,revision):
    invocation_path=Path(invocation_path).resolve()
    invocation_bytes=invocation_path.read_bytes()
    invocation_hash=hashlib.sha256(invocation_bytes).hexdigest()
    invocation=json.loads(invocation_bytes)
    if invocation["mode"] not in SOURCE_MODES:raise ValueError("Unknown invocation mode")
    if not 1<=candidate_id<=3 or not 0<=revision<=3:raise ValueError("Fixed candidate/revision budget exceeded")
    state=frozen_check(Path(__file__).parent)
    if not state.get("frozen") or not state.get("unchanged"):
        raise ValueError("A committed unchanged method is required")
    if state["manifest_sha256"]!=invocation["method_manifest_sha256"]:
        raise ValueError("Invocation uses another method commitment")
    native=Path(invocation["native_path"])
    if digest(native)!=invocation["native_sha256"]:raise ValueError("Committed native input changed")
    out=Path(invocation["output_directory"])/"submissions"
    out.mkdir(parents=True,exist_ok=True)
    stem=f"candidate{candidate_id}_v{revision}"
    dest=out/(stem+".json");receipt=out/(stem+"-receipt.json")
    if dest.exists() or receipt.exists():raise ValueError("Submitted versions are immutable; use the next revision")
    if revision and not (out/f"candidate{candidate_id}_v{revision-1}-receipt.json").exists():
        raise ValueError("A revision requires the preceding submitted version")
    data=Path(candidate_path).read_bytes()
    # Exclusive creation preserves each submission even when verification fails.
    with dest.open("xb") as handle:handle.write(data)
    began=datetime.now(timezone.utc).isoformat()
    try:result=verify(native,dest,SOURCE_MODES[invocation["mode"]])
    except Exception as error:result={"accepted":False,"failure":type(error).__name__,"details":str(error)}
    expected_candidate=hashlib.sha256(data).hexdigest()
    if digest(invocation_path)!=invocation_hash or digest(native)!=invocation["native_sha256"] or digest(dest)!=expected_candidate:
        result.update({"accepted":False,"failure":"Committed input changed during verification"})
    if result.get("native_sha256",invocation["native_sha256"])!=invocation["native_sha256"]:
        result.update({"accepted":False,"failure":"Verifier evaluated a different native input"})
    result.update({"invocation_sha256":invocation_hash,"mode":invocation["mode"],
                   "method_manifest_sha256":invocation["method_manifest_sha256"],
                   "native_sha256":invocation["native_sha256"],"candidate_sha256":expected_candidate,
                   "source_mode":SOURCE_MODES[invocation["mode"]],
                   "candidate_id":candidate_id,"revision":revision,"submitted_utc":began,
                   "completed_utc":datetime.now(timezone.utc).isoformat(),"archived_candidate":str(dest),
                   "archived_sha256":expected_candidate})
    with receipt.open("x") as handle:handle.write(json.dumps(result,indent=2,default=str)+"\n")
    return result


def select(invocation_path):
    invocation_path=Path(invocation_path).resolve()
    invocation_bytes=invocation_path.read_bytes()
    invocation_hash=hashlib.sha256(invocation_bytes).hexdigest()
    invocation=json.loads(invocation_bytes)
    state=frozen_check(Path(__file__).parent)
    if not state.get("frozen") or not state.get("unchanged") or state["manifest_sha256"]!=invocation["method_manifest_sha256"]:
        raise ValueError("Current method differs from the invocation commitment")
    if digest(invocation["native_path"])!=invocation["native_sha256"]:
        raise ValueError("Current native packet differs from the invocation commitment")
    out=Path(invocation["output_directory"])
    receipts=[]
    for path in sorted((out/"submissions").glob("candidate*_v*-receipt.json")):
        result=json.loads(path.read_text())
        if result["invocation_sha256"]!=invocation_hash:raise ValueError("Invocation changed after submission")
        candidate=Path(result["archived_candidate"])
        if digest(candidate)!=result["archived_sha256"]:raise ValueError("Submitted candidate changed")
        if result["candidate_sha256"]!=result["archived_sha256"]:raise ValueError("Verifier candidate hash differs from archive")
        for field in ("mode","native_sha256","method_manifest_sha256"):
            if result[field]!=invocation[field]:raise ValueError("Receipt commitment mismatch: "+field)
        if result["source_mode"]!=SOURCE_MODES[invocation["mode"]]:raise ValueError("Receipt donor mode mismatch")
        if result.get("accepted"):
            state=result["frozen_resources"]
            if not state.get("frozen") or not state.get("unchanged") or state["manifest_sha256"]!=invocation["method_manifest_sha256"]:
                raise ValueError("Accepted result lacks the proper method commitment")
            if digest(candidate.with_suffix(".svg"))!=result["svg_sha256"]:raise ValueError("Checked SVG changed")
        receipts.append((path,result))
    accepted=[(r["budget"]["primitive_pieces"],r["budget"]["vertices"],r["budget"]["reader_nodes"],p.name,p,r)
              for p,r in receipts if r.get("accepted")]
    chosen=min(accepted) if accepted else None
    if digest(invocation_path)!=invocation_hash:raise ValueError("Invocation changed during selection")
    result={"mode":invocation["mode"],"invocation_sha256":invocation_hash,
            "submitted_scenes":len(receipts),"accepted_scenes":len(accepted),
            "rejected_scenes":sum(not r.get("accepted",False) for _,r in receipts),
            "selected_receipt":str(chosen[-2]) if chosen else None,
            "selected_candidate":chosen[-1]["archived_candidate"] if chosen else None,
            "selection_score":list(chosen[:4]) if chosen else None,
            "method_state":frozen_check(Path(__file__).parent)}
    (out/"selection.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("invocation",type=Path)
    parser.add_argument("scene",type=Path,nargs="?")
    parser.add_argument("--candidate",type=int,default=1)
    parser.add_argument("--revision",type=int,default=0)
    parser.add_argument("--select",action="store_true")
    args=parser.parse_args()
    if args.select:result=select(args.invocation)
    elif args.scene is None:parser.error("A scene is required unless --select is used")
    else:result=submit(args.invocation,args.scene,args.candidate,args.revision)
    print(json.dumps(result,indent=2,default=str))
