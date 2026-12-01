#!/usr/bin/env python3
"""Reproduce Q88 from local sources, independently verify, and test the offline UI."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def run(command,gate,report,timeout=600):
    print(json.dumps(dict(gate=gate,status="running")),flush=True)
    start=time.monotonic()
    p=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=timeout)
    (ROOT/"reports"/(gate+".log")).write_text(p.stdout+p.stderr,encoding="utf-8")
    item=dict(gate=gate,returncode=p.returncode,seconds=round(time.monotonic()-start,3))
    lines=[x for x in p.stdout.splitlines() if x.startswith("{")]
    if lines:
        try: item["result"]=json.loads(lines[-1])
        except json.JSONDecodeError: pass
    match=re.search(r"Ran (\d+) tests?",p.stdout+p.stderr)
    if match: item["tests"]=int(match.group(1))
    report["gates"].append(item)
    if p.returncode:
        print((p.stdout+p.stderr)[-12000:],file=sys.stderr)
        raise RuntimeError("failed gate: "+gate)
    print(json.dumps(dict(gate=gate,status="passed",seconds=item["seconds"])),flush=True)
    return p


def synchronize(fresh,destination,refresh):
    data=Path(fresh).read_bytes()
    if destination.exists() and destination.read_bytes()!=data and not refresh:
        raise RuntimeError("stored artifact differs from deterministic rebuild: "+str(destination.relative_to(ROOT)))
    if not destination.exists() or refresh: destination.write_bytes(data)


def check_holdout_contract(cert):
    if not cert["pareto"]["inversions"]: raise RuntimeError("holdout has no strict cost inversion")
    if set(cert["pareto"]["minimizers"]["vis"]) & set(cert["pareto"]["minimizers"]["seq"]):
        raise RuntimeError("holdout has a simultaneous visual/sequential optimum")
    layouts=cert["layouts"]
    lost=[(l,key) for l in layouts for key in ("hue/raw","grid/raw","both/raw") if not l["audits"][key]["adequate"]]
    if not lost: raise RuntimeError("holdout has no channel-collapse ambiguity")
    degradation=False
    for l,key in lost:
        native=l["audits"]["full/raw"]
        original={c["id"]:c for c in native["claims"]}
        recovered=l["audits"][key.replace("/raw","/repaired")]["adequate"]
        if native["adequate"] and l["repair"] and recovered and any(
                not c["sound"] and c["id"] in original and original[c["id"]]["sound"]
                for c in l["audits"][key]["claims"]):
            degradation=True
    if not degradation:
        raise RuntimeError("holdout lacks a natively sound cue degraded by projection and an adequate nonempty repair")
    if not any(c["witnesses"] for c in cert["summary"]["collisions"]):
        raise RuntimeError("holdout lacks witness-sensitive summary loss")
    for l in layouts:
        if not all(l["audits"][case]["adequate"] for case in ("full/repaired","seq/repaired","both/repaired")):
            raise RuntimeError("holdout repair failed")
        if not all(l["lens"][law] for law in ("getput","putget","putput","inverse","actions_commute")):
            raise RuntimeError("holdout bridge failed")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--require-holdout",action="store_true")
    p.add_argument("--require-browser",action="store_true")
    p.add_argument("--refresh-artifacts",action="store_true",help="explicitly replace stale generated certificates/HTML")
    args=p.parse_args(); (ROOT/"reports").mkdir(exist_ok=True); (ROOT/"certificates").mkdir(exist_ok=True)
    report=dict(status="running",python=sys.version.split()[0],gates=[])
    frozen=(ROOT/"freeze-manifest.json").exists()
    freeze_cmd=[sys.executable,"freeze.py","verify"]+(["--require-holdout"] if args.require_holdout else [])
    if args.require_holdout and not frozen: raise RuntimeError("holdout requested without a source freeze")
    if frozen: run(freeze_cmd,"freeze_before",report)
    subjects=sorted((ROOT/"worlds").glob("*.json"))
    if len(subjects)<3: raise RuntimeError("baseline subjects missing")
    with tempfile.TemporaryDirectory(prefix="q88-rebuild-") as td:
        temp=Path(td)
        for i,subject in enumerate(subjects):
            fresh=temp/subject.name
            run([sys.executable,"compiler.py",str(subject),"--out",str(fresh)],"compile_"+str(i+1),report)
            cert=ROOT/"certificates"/subject.name; synchronize(fresh,cert,args.refresh_artifacts)
            run([sys.executable,"-I","-O","checker.py",str(subject),str(cert)],"isolated_"+str(i+1),report)
        if args.require_holdout:
            receipt=json.loads((ROOT/"holdout"/"receipt.json").read_text())
            check_holdout_contract(json.loads((ROOT/"certificates"/Path(receipt["subject_path"]).name).read_text()))
        fresh_html=temp/"explorer.html"
        run([sys.executable,"build_explorer.py","--out",str(fresh_html)],"build_explorer",report)
        synchronize(fresh_html,ROOT/"explorer.html",args.refresh_artifacts)
        run([sys.executable,"-m","unittest","test_core","checker_tests","forgery_tests","test_pipeline","-v"],"python_tests",report)
        node=shutil.which("node")
        if not node: raise RuntimeError("Node.js is required for the requested interaction tests")
        pairs=[str(p) for s in subjects for p in (s,ROOT/"certificates"/s.name)]
        run([node,"node_tests.js",*pairs],"node_exact_and_dom",report)
        browser=os.environ.get("CHROMIUM")
        candidates=[browser] if browser else [shutil.which(n) for n in ("chromium","chromium-browser","google-chrome")]
        usable=None
        for candidate in candidates:
            if not candidate: continue
            try:
                if subprocess.run([candidate,"--version"],capture_output=True,timeout=10).returncode==0:
                    usable=candidate; break
            except (OSError,subprocess.TimeoutExpired): continue
        if usable:
            os.environ["CHROMIUM"]=usable
            run([node,"node_browser_tests.js",str(ROOT/"explorer.html")],"node_real_browser",report)
        elif args.require_browser: raise RuntimeError("a working Chromium executable is required; set CHROMIUM")
        else: report["gates"].append(dict(gate="node_real_browser",status="not_run",reason="No working Chromium executable; Node event/oracle tests ran."))
    if frozen: run(freeze_cmd,"freeze_after",report)
    data=(ROOT/"explorer.html").read_bytes()
    report.update(status="passed",subjects=len(subjects),explorer_bytes=len(data),
                  explorer_sha256=hashlib.sha256(data).hexdigest(),external_resources=0)
    (ROOT/"reports"/"verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,sort_keys=True))


if __name__=="__main__":
    main()
