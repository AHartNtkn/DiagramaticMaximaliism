#!/usr/bin/env python3
"""Reproduce all Q87 outputs and replay exact verification from source."""
import argparse
import ast
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

if hasattr(sys,"set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


def command(args,root):
    completed=subprocess.run(args,cwd=root,capture_output=True,text=True)
    if completed.returncode:
        raise RuntimeError("command failed: "+" ".join(map(str,args))+"\n"+completed.stdout+completed.stderr)
    return {"command":[str(x) for x in args],"returncode":0,"stdout":completed.stdout.strip(),"stderr":completed.stderr.strip()}


def combined(documents):
    result={"schema":"q87.enforcement/1","id":"Q87 all enforcement worlds","rewrites":[],"regions":[],"discrete":[],"ledgers":[],"pareto":[]}
    for i,document in enumerate(documents,1):
        source=copy.deepcopy(document)
        prefix=f"w{i}:"
        for field in ("rewrites","regions","discrete","ledgers","pareto"):
            for record in source[field]:
                record["id"]=prefix+record["id"]
                if field=="ledgers" and "local_rewrite" in record:
                    record["local_rewrite"]["rewrite_id"]=prefix+record["local_rewrite"]["rewrite_id"]
                if field=="pareto":
                    for design in record["designs"]:
                        for binding in ("ledger_id","rewrite_id"):
                            if binding in design:
                                design[binding]=prefix+design[binding]
                result[field].append(record)
    return result


def import_audit(root):
    imports={}
    for filename in ("compiler.py","checker.py"):
        tree=ast.parse((root/filename).read_text())
        modules=set()
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                modules.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node,ast.ImportFrom):
                if node.level:
                    raise RuntimeError(filename+" uses a sibling/relative import")
                modules.add(node.module.split(".")[0])
        if not modules <= sys.stdlib_module_names:
            raise RuntimeError(filename+" imports nonstdlib modules: "+repr(modules-sys.stdlib_module_names))
        imports[filename]=sorted(modules)
    return imports


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-blind",action="store_true")
    parser.add_argument("--browser",action="store_true",help="also run optional Playwright/Chromium DOM tests")
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    root=Path(__file__).resolve().parent
    if args.require_blind and not (root/"worlds/world4.json").exists():
        raise RuntimeError("blind world4 is required")
    if args.require_blind and not (root/"freeze-manifest.json").exists():
        raise RuntimeError("freeze manifest is required")
    node=shutil.which("node")
    if node is None:
        raise RuntimeError("Node.js is required for independent browser-engine agreement tests")
    evidence=root/"evidence"
    evidence.mkdir(exist_ok=True)
    (root/"certificates").mkdir(exist_ok=True)
    records=[]
    if (root/"freeze-manifest.json").exists():
        records.append(command([sys.executable,"-I","freeze.py","verify"],root))
    imports=import_audit(root)
    records.append(command([sys.executable,"-m","unittest","discover","-p","test_*.py","-v"],root))
    paths=sorted((root/"worlds").glob("world[0-9]*.json"))
    if not paths:
        raise RuntimeError("no world source files")
    documents=[json.loads(path.read_text()) for path in paths]
    combined_source=root/"worlds/all-worlds.json"
    combined_source.write_text(json.dumps(combined(documents),indent=2)+"\n")
    html_audit=[]
    isolated=[]
    for path in paths+[combined_source]:
        stem=path.stem
        cert=root/"certificates"/(stem+".json")
        html=root/("workbench.html" if stem=="all-worlds" else f"workbench-{stem}.html")
        records.append(command([sys.executable,"-I","compiler.py",str(path.relative_to(root)),"--out",str(cert.relative_to(root)),"--html",str(html.relative_to(root))],root))
        records.append(command([sys.executable,"-I","checker.py",str(path.relative_to(root)),str(cert.relative_to(root))],root))
        records.append(command([node,"test_workbench.js",str(path.relative_to(root)),str(cert.relative_to(root)),str(html.relative_to(root))],root))
        if args.browser:
            browser_command=[node,"browser_smoke.js",str(path.relative_to(root)),str(cert.relative_to(root)),str(html.relative_to(root))]
            if stem=="all-worlds":
                browser_command.append("evidence/workbench.png")
            records.append(command(browser_command,root))
        text=html.read_text()
        urls=re.findall(r"https?://[^\s\"'<>]+",text)
        external=[url for url in urls if url!="http://www.w3.org/2000/svg"]
        if external or re.search(r'<(?:script|link|iframe|img)\b[^>]*(?:src|href)\s*=',text,re.I):
            raise RuntimeError("external HTML resource: "+html.name)
        html_audit.append({"file":html.name,"bytes":html.stat().st_size,"external_non_svg_urls":external})
        with tempfile.TemporaryDirectory(prefix="q87-isolated-") as directory:
            tmp=Path(directory)
            for original,name in ((root/"checker.py","checker.py"),(path,"source.json"),(cert,"certificate.json")):
                shutil.copyfile(original,tmp/name)
            run=command([sys.executable,"-I","checker.py","source.json","certificate.json"],tmp)
            isolated.append({"world":stem,"file_count":len(list(tmp.iterdir())),"receipt":json.loads(run["stdout"])})
    records.append(command([sys.executable,"-I","forgery_suite.py","--out","evidence/forgery-results.json"],root))
    records.append(command([sys.executable,"-I","audit_mutations.py","evidence/audit-source.json","evidence/audit-certificate.json","--out","evidence/audit-mutations.json"],root))
    if (root/"freeze-manifest.json").exists():
        records.append(command([sys.executable,"-I","freeze.py","verify"],root))
    tests=next(r for r in records if "unittest" in r["command"])
    match=re.search(r"Ran (\d+) tests",tests["stderr"])
    node_counts=[int(m.group(1)) for r in records for m in [re.search(r"PASS workbench: (\d+) exact",r["stdout"])] if m]
    browser_counts=[int(m.group(1)) for r in records for m in [re.search(r"PASS browser: (\d+) actual",r["stdout"])] if m]
    receipt={"status":"passed","completed_at_utc":datetime.now(timezone.utc).isoformat(),"python":sys.version.split()[0],"node":subprocess.run([node,"--version"],capture_output=True,text=True,check=True).stdout.strip(),"worlds":[p.stem for p in paths],"python_tests":int(match.group(1)) if match else None,"node_assertions_by_input":node_counts,"browser_assertions_by_input":browser_counts,"isolated_checks":isolated,"stdlib_import_audit":imports,"offline_html_audit":html_audit,"forgery_rejections":json.loads((evidence/"forgery-results.json").read_text())["rejected_mutations"],"mutation_audit":json.loads((evidence/"audit-mutations.json").read_text())["counts"],"commands":records}
    target=args.out or evidence/"reproduction.json"
    target.write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps({k:v for k,v in receipt.items() if k in ("status","worlds","python_tests","node_assertions_by_input","browser_assertions_by_input","forgery_rejections","mutation_audit")}))
    return 0


if __name__=="__main__":
    sys.exit(main())
