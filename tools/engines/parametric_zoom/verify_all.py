#!/usr/bin/env python3
"""Replay every Q68 gate, including isolated Python and embedded viewer tests."""
from pathlib import Path
import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone


def run(command,root,log_path=None,env=None):
    proc=subprocess.run(command,cwd=root,text=True,capture_output=True,env=env)
    if log_path is not None:
        Path(log_path).write_text("$ "+" ".join(map(str,command))+"\n"+proc.stdout+proc.stderr)
    if proc.returncode:
        raise RuntimeError("verification command failed: "+" ".join(map(str,command))+"\n"+proc.stdout+proc.stderr)
    return proc


def check_imports(path):
    tree=ast.parse(Path(path).read_text())
    imports=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):
            imports.extend(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node,ast.ImportFrom):
            if node.level:
                raise ValueError("relative import in isolated checker")
            imports.append((node.module or "").split(".")[0])
        elif isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in ("__import__","eval","exec"):
            raise ValueError("dynamic evaluation/import is outside this checker's contract")
    if not set(imports)<=sys.stdlib_module_names:
        raise ValueError("non-stdlib import in isolated checker")
    return sorted(set(imports))


def isolated_replay(root,bundle):
    with tempfile.TemporaryDirectory(prefix="q68-isolated-") as temporary:
        dest=Path(temporary)
        shutil.copy2(root/"checker.py",dest/"checker.py")
        shutil.copy2(bundle,dest/"certificates.json")
        poison=dest/"poison";poison.mkdir()
        for name in ("sitecustomize.py","json.py","math.py","synth.py"):
            (poison/name).write_text("raise RuntimeError('forbidden producer or PYTHONPATH import')\n")
        elsewhere=dest/"unrelated";elsewhere.mkdir()
        environment=dict(os.environ,PYTHONPATH=str(poison),PYTHONDONTWRITEBYTECODE="1")
        result=run([sys.executable,"-I",str(dest/"checker.py")],elsewhere,env=environment)
        checked=json.loads(result.stdout)
        if checked["status"]!="valid":
            raise ValueError("isolated replay not valid")
        return {"bundle":str(bundle.relative_to(root)),"status":checked["status"],
                "schematics":len(checked["schematics"]),"hierarchies":len(checked["hierarchies"]),
                "deceptions":len(checked["deceptions"]),"warrants":len(checked["warrants"])}


def verify(root):
    root=Path(root).resolve();evidence=root/"evidence";evidence.mkdir(exist_ok=True)
    report={"schema":"q68-verification-v1","started_utc":datetime.now(timezone.utc).isoformat()}
    report["checker_stdlib_imports"]=check_imports(root/"checker.py")
    report["producer_modules_imported_by_checker"]=[]
    unit=run([sys.executable,"-m","unittest","discover","-v"],root,evidence/"unit-tests.txt")
    match=re.search(r"Ran (\d+) tests",unit.stdout+unit.stderr)
    if match is None:
        raise ValueError("unittest did not report a test count")
    report["unit_tests"]={"passed":int(match.group(1)),"failures":0}
    with tempfile.TemporaryDirectory(prefix="q68-reproduce-") as temporary:
        dest=Path(temporary)
        fresh=dest/"certificates.json"
        run([sys.executable,str(root/"synth.py"),"--output",str(fresh)],root)
        if json.loads(fresh.read_text())!=json.loads((root/"certificates.json").read_text()):
            raise ValueError("saved development certificates are not reproducible")
        oracle=dest/"viewer_oracle.json"
        run([sys.executable,str(root/"viewer_oracle.py"),"--output",str(oracle)],root)
        if json.loads(oracle.read_text())!=json.loads((root/"tests"/"viewer_oracle.json").read_text()):
            raise ValueError("saved viewer oracle is not reproducible")
    report["development_reproduced"]=True
    run([sys.executable,str(root/"build_viewer.py")],root,evidence/"viewer-build.txt")
    viewer=run(["node",str(root/"tests"/"viewer_agreement.js")],root,evidence/"viewer-tests.txt")
    report["viewer"]=json.loads(viewer.stdout)
    independent=run([sys.executable,str(evidence/"independent_experiments.py")],root)
    independent_data=json.loads(independent.stdout)
    (evidence/"independent-experiments.json").write_text(json.dumps(independent_data,indent=2,sort_keys=True)+"\n")
    geometry=run(["node",str(evidence/"independent_geometry.js")],root)
    geometry_data=json.loads(geometry.stdout)
    (evidence/"independent-geometry.json").write_text(json.dumps(geometry_data,indent=2,sort_keys=True)+"\n")
    report["independent_audit"]={"kernel_rejections":len(independent_data["kernel_rejections"]),
        "numeric_browser_boundaries":len(independent_data["numeric_browser_boundary"]),
        "browser_domain_rejections":len(independent_data["browser_domain_rejections"]),
        "geometry":geometry_data}
    bundles=[root/"certificates.json"]
    holdout=evidence/"holdout-certificates.json"
    if holdout.exists():
        if not (root/"freeze-manifest.json").exists():
            raise ValueError("holdout evidence exists before a freeze manifest")
        bundles.append(holdout)
    report["isolated_replays"]=[isolated_replay(root,bundle) for bundle in bundles]
    report["checked_bundles"]=[]
    for i,bundle in enumerate(bundles):
        checked=run([sys.executable,"-I",str(root/"checker.py"),str(bundle)],root,evidence/("checked-development.json" if i==0 else "checked-holdout.json"))
        result=json.loads(checked.stdout)
        # These files are pure JSON as well as replayable summaries.
        (evidence/("checked-development.json" if i==0 else "checked-holdout.json")).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        report["checked_bundles"].append({"path":str(bundle.relative_to(root)),"sha256":hashlib.sha256(bundle.read_bytes()).hexdigest(),"status":result["status"]})
    if holdout.exists():
        combined=json.loads((root/"certificates.json").read_text())
        unseen=json.loads(holdout.read_text())
        for key in ("schematics","hierarchies","deceptions","warrants"):
            combined[key]=combined.get(key,[])+unseen.get(key,[])
        combined_path=evidence/"holdout-viewer-bundle.json"
        combined_path.write_text(json.dumps(combined,indent=2,sort_keys=True)+"\n")
        oracle_path=evidence/"holdout-viewer-oracle.json"
        run([sys.executable,str(root/"viewer_oracle.py"),"--bundle",str(combined_path),"--output",str(oracle_path)],root)
        html_path=root/"Q68-holdout-viewer.html"
        run([sys.executable,str(root/"build_viewer.py"),str(combined_path),"--output",str(html_path)],root,evidence/"holdout-viewer-build.txt")
        checked=run(["node",str(root/"tests"/"viewer_agreement.js"),str(html_path),str(oracle_path)],root,evidence/"holdout-viewer-tests.txt")
        report["holdout_viewer"]=json.loads(checked.stdout)
    if (root/"freeze-manifest.json").exists():
        frozen=run([sys.executable,str(root/"freeze.py"),"verify"],root,evidence/"freeze-verification.txt")
        report["freeze"]=json.loads(frozen.stdout)
    else:
        report["freeze"]={"verified":False,"reason":"pre-freeze development verification"}
    report["status"]="passed"
    report["completed_utc"]=datetime.now(timezone.utc).isoformat()
    (evidence/"verification-report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",default=str(Path(__file__).resolve().parent))
    args=parser.parse_args()
    try:
        report=verify(args.root)
    except (ValueError,RuntimeError,OSError,json.JSONDecodeError) as exc:
        parser.exit(1,str(exc)+"\n")
    print(json.dumps(report,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
