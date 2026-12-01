#!/usr/bin/env python3
"""Attack issued certificates through the isolated checker process."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def run_suite(root):
    worlds={i:(json.loads((root/f"worlds/world{i}.json").read_text()),json.loads((root/f"certificates/world{i}.json").read_text())) for i in (1,2,3)}
    cases=[]
    def add(name, world, change):
        source,cert=copy.deepcopy(worlds[world])
        change(source,cert)
        cases.append((name,source,cert))
    def at_region(c,name,query):
        region=next(r for r in c["regions"] if r["id"]==name)
        return next(q for q in region["queries"] if q["id"]==query)
    def rewrite(c,name):
        return next(r for r in c["rewrites"] if r["id"]==name)
    def set_field(mapping,key,value):
        mapping[key]=value
    def bound_hash(source,cert):
        cert["source_sha256"]=hashlib.sha256(json.dumps(source,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()
    add("source-hash-mismatch",1,lambda s,c:set_field(c,"source_sha256","0"*64))
    add("certificate-id-mismatch",1,lambda s,c:set_field(c,"id","another subject"))
    add("unknown-mathematical-claim",1,lambda s,c:set_field(c,"claimed_universal",True))
    add("missing-critical-pair",1,lambda s,c:rewrite(c,"klein-four")["candidates"][-1]["critical_pairs"].pop())
    add("missing-minimality-candidate",1,lambda s,c:rewrite(c,"klein-four")["candidates"].pop(0))
    add("false-semantic-normal-form",1,lambda s,c:rewrite(c,"klein-four")["candidates"][-1]["normal_forms"].__setitem__(1,""))
    add("fake-empty-synthesis-success",1,lambda s,c:set_field(rewrite(c,"insufficient-basis"),"selected",[]))
    add("nonconfluent-system-called-confluent",1,lambda s,c:set_field(rewrite(c,"critical-divergence")["candidates"][0],"confluent",True))
    def fake_cycle(s,c):
        r=rewrite(c,"cycle-control")
        r["selected"]=[0,1]
        r["candidates"][0].update(terminating=True,measure_failure=None,confluent=True,accepted=True)
    add("nonterminating-cycle-called-terminating",1,fake_cycle)
    def bad_path(s,c):
        peaks=rewrite(c,"klein-four")["candidates"][-1]["critical_pairs"]
        p=next(p for p in peaks if p["left_path"])
        p["left_path"][0]["position"]=1000
    add("forged-reduction-path",1,bad_path)
    add("external-law-promoted-to-native",1,lambda s,c:set_field(c["ledgers"][0]["laws"][2],"tier","A"))
    add("hidden-native-counterexample",1,lambda s,c:set_field(c["ledgers"][0]["laws"][1],"native_failures",[]))
    add("illegal-euclidean-projection",2,lambda s,c:set_field(at_region(c,"same-convex-triangle","hypotenuse")["branches"][0],"point",["999","999"]))
    add("feasible-suboptimal-euclidean-projection",2,lambda s,c:set_field(at_region(c,"same-convex-triangle","hypotenuse")["branches"][0],"point",["0","0"]))
    add("negative-kkt-multiplier",2,lambda s,c:at_region(c,"same-convex-triangle","hypotenuse")["branches"][0]["multipliers"].__setitem__(0,"-1"))
    add("fake-unique-medial-axis-repair",2,lambda s,c:set_field(at_region(c,"two-box-medial-axis","tie"),"unique",True))
    add("omit-medial-axis-optimizer",2,lambda s,c:at_region(c,"two-box-medial-axis","tie")["points"].pop())
    add("omit-union-branch",2,lambda s,c:at_region(c,"two-box-medial-axis","tie")["branches"].pop())
    add("duplicate-projection-called-tie",2,lambda s,c:set_field(at_region(c,"overlap-is-not-a-tie","same-projection"),"unique",False))
    add("omit-l1-optimal-face-vertex",2,lambda s,c:at_region(c,"same-convex-triangle","l1-flat-face")["branches"][0]["points"].pop())
    add("omit-linf-optimal-face-vertex",2,lambda s,c:at_region(c,"same-convex-triangle","linf-flat-face")["branches"][0]["points"].pop())
    add("false-lp-objective",2,lambda s,c:set_field(at_region(c,"same-convex-triangle","l1-flat-face")["branches"][0],"value","1"))
    add("integer-instead-of-boolean",2,lambda s,c:set_field(at_region(c,"same-convex-triangle","interior"),"unique",1))
    add("false-guard-legality",2,lambda s,c:set_field(at_region(c,"same-convex-triangle","hypotenuse"),"legal",True))
    add("omitted-violated-law",2,lambda s,c:set_field(at_region(c,"same-convex-triangle","hypotenuse"),"violations",[[]]))
    add("fake-unique-discrete-repair",1,lambda s,c:set_field(c["discrete"][0]["queries"][0],"unique",True))
    add("false-graph-shortest-distance",1,lambda s,c:set_field(c["discrete"][1]["queries"][1],"distance",2))
    add("unreachable-graph-repair-invented",1,lambda s,c:c["discrete"][1]["queries"][2].update(distance=1,nearest=["left"],unique=True,path=["isolated","left"]))
    add("fake-pareto-dominance",3,lambda s,c:c["pareto"][0]["dominance"].append({"better":"A","worse":"E"}))
    add("omitted-nondominated-interface",3,lambda s,c:c["pareto"][0]["frontier"].remove("L"))
    def false_margin(s,c):
        s["pareto"][0]["designs"][0]["cost"][3]="3/4"
        bound_hash(s,c)
    add("source-bound-false-margin",3,false_margin)
    def false_coverage(s,c):
        s["pareto"][0]["designs"][0]["coverage"]=["invented-law"]
        bound_hash(s,c)
    add("source-bound-false-coverage",3,false_coverage)
    results=[]
    with tempfile.TemporaryDirectory(prefix="q87-forgeries-") as directory:
        tmp=Path(directory)
        checker=tmp/"checker.py"
        checker.write_bytes((root/"checker.py").read_bytes())
        inp,certfile=tmp/"source.json",tmp/"certificate.json"
        def invoke(source,cert):
            inp.write_text(json.dumps(source))
            certfile.write_text(json.dumps(cert))
            return subprocess.run([sys.executable,"-I",str(checker),str(inp),str(certfile)],cwd=tmp,capture_output=True,text=True)
        for i,(source,cert) in worlds.items():
            run=invoke(source,cert)
            if run.returncode:
                raise AssertionError(f"world{i} baseline rejected: {run.stderr} {run.stdout}")
        for name,source,cert in cases:
            run=invoke(source,cert)
            if run.returncode==0:
                raise AssertionError("forgery was accepted: "+name)
            results.append({"name":name,"rejected":True,"receipt":run.stderr.strip() or run.stdout.strip()})
    return {"status":"passed","valid_baselines":3,"rejected_mutations":len(results),"isolated_copy":True,"cases":results}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    result=run_suite(args.root)
    if args.out:
        args.out.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="cases"}))


if __name__=="__main__":
    main()
