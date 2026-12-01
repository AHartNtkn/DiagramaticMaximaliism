#!/usr/bin/env python3
"""Reproduce Q77 synthesis, isolated verification, tests, and offline exploration."""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run(cmd,log,cwd=ROOT):
    p=subprocess.run([str(x) for x in cmd],cwd=cwd,text=True,capture_output=True,timeout=180)
    log.write_text("$ "+" ".join(map(str,cmd))+"\n"+p.stdout+p.stderr)
    if p.returncode:
        raise RuntimeError("command failed; see "+str(log)+"\n"+p.stdout+p.stderr)
    return p

def audit_checker():
    tree=ast.parse((ROOT/"checker.py").read_text())
    imports=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import):
            imports += [x.name.split(".")[0] for x in n.names]
        if isinstance(n,ast.ImportFrom):
            if n.level:
                raise RuntimeError("checker has a relative import")
            imports.append(n.module.split(".")[0])
        if isinstance(n,ast.Assert):
            raise RuntimeError("checker relies on an assertion")
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ("eval","exec","__import__"):
            raise RuntimeError("checker has an unreviewed dynamic execution call")
    if any(x not in sys.stdlib_module_names for x in imports):
        raise RuntimeError("checker imports a nonstandard module")
    return {"stdlib_only":True,"zero_sibling_imports":True,"assertions":0,
            "dynamic_execution_calls":0,"imports":sorted(set(imports))}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pre-freeze",action="store_true",help="Run advertised worlds before making the source freeze")
    parser.add_argument("--require-blind",action="store_true",help="Require post-freeze blind inputs and selection receipt")
    parser.add_argument("--output-dir",type=Path,default=ROOT/"verification")
    args=parser.parse_args()
    out=args.output_dir.resolve(); out.mkdir(parents=True,exist_ok=True)
    inputs=sorted((ROOT/"examples").glob("*.json"))
    if not inputs:
        raise RuntimeError("no input diagrams found")
    blind=[p for p in inputs if p.name.startswith("blind")]
    if args.pre_freeze and blind:
        raise RuntimeError("pre-freeze replay cannot already have blind inputs")
    freeze=None
    pinned=None
    receipt_path=ROOT/"blind-selection.json"
    if args.require_blind:
        if not blind or not receipt_path.is_file():
            raise RuntimeError("blind input and selection receipt are required")
        receipt=json.loads(receipt_path.read_text())
        pinned=receipt["manifest_sha256"]
        for p in blind:
            if receipt["inputs"].get(p.relative_to(ROOT).as_posix())!=sha(p):
                raise RuntimeError("blind input differs from selection receipt")
    if not args.pre_freeze:
        cmd=[sys.executable,"-I",ROOT/"freeze.py","verify"]
        if pinned:
            cmd += ["--expected-sha256",pinned]
        freeze=json.loads(run(cmd,out/"freeze-before.log").stdout)
        if args.require_blind:
            frozen_at=datetime.fromisoformat(freeze["created_utc"])
            selected_at=datetime.fromisoformat(receipt["selected_utc"])
            if not frozen_at<selected_at:
                raise RuntimeError("blind selection was not after source freeze")
    audit=audit_checker()
    cert_dir=ROOT/"certificates"; cert_dir.mkdir(exist_ok=True)
    obs_dir=ROOT/"observations"; obs_dir.mkdir(exist_ok=True)
    pairs=[]; observations=[]; summaries=[]
    for spec in inputs:
        stem=spec.stem; cert=cert_dir/(stem+".cert.json"); obs=obs_dir/(stem+".observations.json")
        old=cert.read_bytes() if cert.exists() else None
        run([sys.executable,"-I",ROOT/"synthesizer.py",spec,"--output",cert],out/(stem+"-synthesis.log"))
        if old is not None and old!=cert.read_bytes():
            raise RuntimeError("synthesis is not byte-reproducible for "+stem)
        result=json.loads(run([sys.executable,"-I",ROOT/"checker.py",spec,cert,"--observations",obs],out/(stem+"-checker.log")).stdout)
        # Checker-only replay: no sibling sources, modules, or original filenames.
        with tempfile.TemporaryDirectory(prefix="q77-checker-only-") as t:
            temp=Path(t)
            shutil.copyfile(ROOT/"checker.py",temp/"checker.py")
            shutil.copyfile(spec,temp/"input.json")
            shutil.copyfile(cert,temp/"certificate.json")
            replay=json.loads(run([sys.executable,"-I","-O",temp/"checker.py",temp/"input.json",temp/"certificate.json"],out/(stem+"-clean-checker.log"),temp).stdout)
            if replay!=result:
                raise RuntimeError("standalone optimized checker disagrees")
        c=json.loads(cert.read_text())
        summaries.append({"id":c["id"],"status":c["status"],"input_sha256":sha(spec),
                          "certificate_sha256":sha(cert),"objects":len(c["objects"]),
                          "arrows":len(c["arrows"]),"equations":len(c["equations"]),
                          "exact_sequences":len(c["exact_sequences"]),"adjunctions":len(c["adjunctions"]),
                          "pullbacks":len(c["pullbacks"]),"dimension_certificates":len(c["dimensions"])})
        pairs.extend([spec,cert]); observations.append(obs)
        print(stem+": "+c["status"]+"; isolated checker accepted",flush=True)
    units=run([sys.executable,"-I","-O","-m","unittest","discover","-s",ROOT/"tests","-v"],out/"unit-tests.log")
    match=re.search(r"Ran ([0-9]+) tests",units.stderr+units.stdout)
    if not match:
        raise RuntimeError("unit test count not found")
    tests=int(match.group(1))
    run([sys.executable,"-I",ROOT/"compile_explorer.py","--output",ROOT/"explorer.html"]+pairs,out/"compile-explorer.log")
    node=run(["node",ROOT/"tests"/"node_chases.js",ROOT/"explorer.html"]+observations,out/"node-chases.log")
    node_result=json.loads(node.stdout.strip().splitlines()[-1])
    if not node_result["ok"]:
        raise RuntimeError("Node checks did not pass")
    if not args.pre_freeze:
        cmd=[sys.executable,"-I",ROOT/"freeze.py","verify"]
        if pinned:
            cmd += ["--expected-sha256",pinned]
        after=json.loads(run(cmd,out/"freeze-after.log").stdout)
        if after!=freeze:
            raise RuntimeError("freeze identity changed during replay")
    report={"status":"passed","completed_utc":datetime.now(timezone.utc).isoformat(),
            "python":sys.version.split()[0],
            "node":subprocess.check_output(["node","--version"],text=True).strip(),
            "source_freeze":freeze,"blind_input_count":len(blind),"diagram_count":len(inputs),
            "unit_tests":tests,"isolated_checker_runs":2*len(inputs),
            "checker_audit":audit,"node_tests":node_result,"diagrams":summaries,
            "html_sha256":sha(ROOT/"explorer.html"),
            "all_mathematical_arithmetic":"Python Fraction/integer and JavaScript BigInt rational",
            "full_browser_layout_test":"not run; Node DOM and native SVG inspection are separate"}
    (out/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"status":"passed","diagrams":len(inputs),"unit_tests":tests,
                      "node":node_result,"freeze_verified":freeze is not None},sort_keys=True))
    return 0

if __name__=="__main__":
    try:
        sys.exit(main())
    except (RuntimeError,ValueError,OSError,KeyError,subprocess.SubprocessError) as exc:
        print(str(exc),file=sys.stderr)
        sys.exit(1)

