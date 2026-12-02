#!/usr/bin/env python3
"""Isolated end-to-end checks of synthesis, independent verification and freeze."""
import argparse
import ast
import copy
import hashlib
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
PROFILES = ("affine", "euclidean", "order", "wiring")
SIX = [[0,0,8],[0,1,4],[0,2,0],[1,0,4],[1,1,0],[2,0,0]]
THREE = [[0,0,4],[0,1,0],[1,0,0]]
EXPECTED = {
    "01_rectangular": (PROFILES, SIX),
    "02_matrix_nonmedial": ((), []),
    "03_parity_group": (("wiring",), [[0,0,8]]),
    "04_three_reflections": ((), []),
    "05_distributive": (("order",), [[2,0,0]]),
    "06_modular_nondistributive": ((), []),
    "07_nonmodular": ((), []),
    "08_order_dimension": (("affine","order"), [[3,0,0]]),
    "09_incidence_parity": (("wiring",), [[0,0,8]]),
    "10_split": (("affine","euclidean","wiring"), THREE),
    "11_none": ((), []),
    "12_hybrid_retraction": (PROFILES, SIX),
    "13_negative_relations": (PROFILES, SIX),
    "14_nullary_compatibility": (("affine","euclidean","wiring"), THREE),
    "15_ternary_majority": (("order",), [[1,0,0]])}


def canon(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def invoke(script,*args,cwd=None):
    return subprocess.run([sys.executable,"-I",str(script),*map(str,args)],cwd=cwd,
                          capture_output=True,text=True,timeout=60)


def accepted(result, context):
    require(result.returncode == 0,context+": "+result.stdout+result.stderr)
    return json.loads(result.stdout)


def write(path,value):
    path.write_text(canon(value)+"\n",encoding="utf-8")


def isomorphic_source(source):
    n=len(source["elements"])
    rename={op["symbol"]:"domain|NAND|affine|Euclidean|"+str(i)
            for i,op in enumerate(source["operations"])}
    def term(t):
        if "var" in t:
            return dict(t)
        if "element" in t:
            return {"element":n-1-t["element"]}
        return {"op":rename[t["op"]],"args":[term(a) for a in t["args"]]}
    output={"schema":"q97.spec/1","elements":["\u03bb/"+str(i) for i in range(n)],
            "operations":[],"relations":[],"equations":[]}
    for op in source["operations"]:
        table=[]
        for xs in itertools.product(range(n),repeat=op["arity"]):
            address=0
            for x in xs:
                address=n*address+n-1-x
            table.append(n-1-op["table"][address])
        output["operations"].append({"symbol":rename[op["symbol"]],"arity":op["arity"],"table":table})
    for i,r in enumerate(source["relations"]):
        output["relations"].append({"symbol":"order|wire|incidence|"+str(i),"arity":r["arity"],
                                   "tuples":sorted([n-1-a for a in row] for row in r["tuples"])})
    for i,e in enumerate(source["equations"]):
        output["equations"].append({"id":"unknown-law/"+str(i),"variables":e["variables"],
                                   "left":term(e["left"]),"right":term(e["right"])})
    return output


def audit_python(path):
    imports=set()
    for node in ast.walk(ast.parse(path.read_text())):
        require(not isinstance(node,ast.Assert),path.name+" uses assert")
        require(not(isinstance(node,ast.Constant) and type(node.value) is float),path.name+" has a float literal")
        if path.name in {"engine.py","checker.py"}:
            require(not isinstance(node,ast.Div),path.name+" has true division")
        if isinstance(node,ast.Import):
            imports.update(alias.name.split(".")[0] for alias in node.names)
        if isinstance(node,ast.ImportFrom):
            require(node.level == 0 and node.module,path.name+" has relative import")
            imports.add(node.module.split(".")[0])
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name):
            require(node.func.id not in {"float","eval","exec","__import__"},path.name+" has forbidden dynamic call")
    require(imports <= sys.stdlib_module_names,path.name+" imports nonstdlib")
    require(not imports.intersection({"engine","checker","theory_checks","build_probes"}),path.name+" imports sibling")
    if path.name == "checker.py":
        require(not imports.intersection({"subprocess","importlib","runpy"}),"checker executes other code")
    return {"file":path.name,"imports":sorted(imports)}


def check_holdout():
    manifest=json.loads((ROOT/"FREEZE.json").read_text())
    folder=ROOT/"holdout"
    receipt=json.loads((folder/"attempt-1.receipt.json").read_text())
    require(receipt["schema"] == "q97.holdout-receipt/1" and receipt["attempt"] == 1,"incorrect holdout protocol")
    for name in ("engine.py","checker.py"):
        digest=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
        require(digest == manifest["files"][name] == receipt["frozen_sha256"][name],"holdout executable identity mismatch")
    require(receipt["freeze_sha256"] == hashlib.sha256((ROOT/"FREEZE.json").read_bytes()).hexdigest(),"holdout freeze mismatch")
    seen=set()
    positive_hybrids=0
    negative_hybrids=0
    for c in receipt["cases"]:
        require(c["name"] not in seen,"duplicate holdout case")
        seen.add(c["name"])
        sp=folder/(c["name"]+".spec.json")
        cp=folder/(c["name"]+".certificate.json")
        require(hashlib.sha256(sp.read_bytes()).hexdigest() == c["spec_file_sha256"],"holdout source hash mismatch")
        require(c["engine"]["returncode"] == c["checker"]["returncode"] == 0,"holdout attempt one failed")
        require(cp.read_text() == c["engine"]["stdout"],"holdout output was changed")
        require(hashlib.sha256(cp.read_bytes()).hexdigest() == c["certificate_file_sha256"],"holdout certificate hash mismatch")
        accepted(invoke(ROOT/"checker.py",cp,"--spec",sp),"holdout replay")
        source=json.loads(sp.read_text())
        certificate=json.loads(cp.read_text())
        require(len(source["operations"])>=2 and len(source["equations"])>=2,"holdout lacks hybrid laws")
        feasible=sum(certificate["profiles"][p]["status"] == "realizable" for p in PROFILES)
        positive_hybrids += int(feasible>=2 and certificate["combined"]["status"] == "realizable")
        negative_hybrids += int(certificate["combined"]["status"] == "impossible")
    require(len(seen)>=2 and positive_hybrids>=1 and negative_hybrids>=1,"need positive multi-profile and combined-negative hybrids")
    return {"cases":len(seen),"attempt":1}


def run(require_holdout=False):
    records=[]
    with tempfile.TemporaryDirectory(prefix="q97-tests-") as directory:
        tmp=Path(directory)
        for name,(feasible,costs) in EXPECTED.items():
            sp=ROOT/"probes"/(name+".spec.json")
            cp=ROOT/"probes"/(name+".certificate.json")
            process=invoke(ROOT/"engine.py",sp)
            c=accepted(process,name+" synthesis")
            require(process.stdout == cp.read_text(),name+" byte replay failed")
            require(tuple(p for p in PROFILES if c["profiles"][p]["status"] == "realizable") == tuple(feasible),name+" wrong feasible profiles")
            require([r["cost"] for r in c["pareto"]] == costs,name+" wrong frontier")
            accepted(invoke(ROOT/"checker.py",cp,"--spec",sp),name+" verification")
            records.append({"check":"probe","name":name,"observations":len(c["observations"]),
                            "frontier":costs,"feasible_profiles":list(feasible)})
            rsp=tmp/"renamed.spec.json"; rcp=tmp/"renamed.certificate.json"
            write(rsp,isomorphic_source(json.loads(sp.read_text())))
            process=invoke(ROOT/"engine.py",rsp)
            renamed=accepted(process,name+" renamed synthesis")
            rcp.write_text(process.stdout)
            accepted(invoke(ROOT/"checker.py",rcp,"--spec",rsp),name+" renamed verification")
            require(len(renamed["observations"]) == len(c["observations"]),"renaming changed observation count")
            require([r["cost"] for r in renamed["pareto"]] == costs,"renaming changed frontier")
            require({p:renamed["profiles"][p]["status"] for p in PROFILES} ==
                    {p:c["profiles"][p]["status"] for p in PROFILES},"renaming changed feasibility")
            records.append({"check":"opaque_renaming","name":name})
        for table in itertools.product(range(2),repeat=4):
            source={"schema":"q97.spec/1","elements":["a","b"],"operations":[{"symbol":"f","arity":2,"table":list(table)}],"relations":[],"equations":[]}
            sp=tmp/"boolean.spec.json"; cp=tmp/"boolean.certificate.json"
            write(sp,source)
            process=invoke(ROOT/"engine.py",sp); c=accepted(process,"Boolean operation")
            cp.write_text(process.stdout)
            accepted(invoke(ROOT/"checker.py",cp,"--spec",sp),"Boolean certificate")
            candidates=[table,tuple(1-table[2*(1-x)+(1-y)] for x,y in itertools.product(range(2),repeat=2))]
            literals={(0,0,0,0),(1,1,1,1),(0,0,1,1),(1,1,0,0),(0,1,0,1),(1,0,1,0)}
            expected={"affine":any(t in literals for t in candidates),"euclidean":any(t in literals for t in candidates),
                      "order":any(t[0]<=t[1]<=t[3] and t[0]<=t[2]<=t[3] for t in candidates),
                      "wiring":any((t[0]^t[1]^t[2]^t[3]) == 0 for t in candidates)}
            require({p:c["profiles"][p]["status"] == "realizable" for p in PROFILES} == expected,"wrong Boolean clone membership")
        records.append({"check":"all_binary_Boolean_operations","tables":16})
        isolated=tmp/"empty"; isolated.mkdir()
        shutil.copy2(ROOT/"checker.py",isolated/"checker.py")
        for name in ("10_split","11_none","08_order_dimension"):
            shutil.copy2(ROOT/"probes"/(name+".spec.json"),isolated/"source.json")
            shutil.copy2(ROOT/"probes"/(name+".certificate.json"),isolated/"certificate.json")
            accepted(invoke(isolated/"checker.py","certificate.json","--spec","source.json",cwd=isolated),"empty-directory check")
        records.append({"check":"standalone_empty_directory","certificates":3})
        valid=json.loads((ROOT/"probes"/"10_split.spec.json").read_text())
        bad=[]
        s=copy.deepcopy(valid); s["medium"]="affine"; bad.append(s)
        s=copy.deepcopy(valid); s["operations"][0]["arity"]=10**100; bad.append(s)
        s=copy.deepcopy(valid); s["equations"][0]["right"]={"element":0}; bad.append(s)
        s=copy.deepcopy(valid); s["elements"]=["only"]; bad.append(s)
        for s in bad:
            sp=tmp/"bad.json"; write(sp,s); process=invoke(ROOT/"engine.py",sp)
            require(process.returncode == 2 and not process.stdout and "Traceback" not in process.stderr,"invalid source emitted a certificate")
        records.append({"check":"input_rejections","cases":len(bad)})
    for name in ("engine.py","checker.py","theory_checks.py","build_probes.py","forgery_suite.py","test_suite.py"):
        records.append({"check":"source_audit",**audit_python(ROOT/name)})
    theory=accepted(invoke(ROOT/"theory_checks.py"),"theorem checks")
    require(theory["ok"] is True and theory["check_groups"]>=21,"missing theorem checks")
    records.append({"check":"mathematical_companion","groups":theory["check_groups"]})
    forgery=accepted(invoke(ROOT/"forgery_suite.py"),"forgery suite")
    require(forgery["ok"] is True and forgery["counts"]["failed"] == 0,"forgery test failed")
    records.append({"check":"adversarial",**forgery["counts"]})
    records.append({"check":"bundle_replay",**accepted(invoke(ROOT/"checker.py"),"bundle replay")})
    if require_holdout:
        records.append({"check":"holdout_receipt",**check_holdout()})
    return {"schema":"q97.test-receipt/1","ok":True,"checks":len(records),"records":records,"holdout_required":require_holdout}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-holdout",action="store_true")
    parser.add_argument("--receipt",type=Path)
    args=parser.parse_args()
    try:
        result=run(args.require_holdout); text=canon(result)+"\n"
        if args.receipt:
            args.receipt.write_text(text)
        sys.stdout.write(text)
        return 0
    except (ValueError,OSError,subprocess.TimeoutExpired) as error:
        print(canon({"ok":False,"error":str(error)}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
