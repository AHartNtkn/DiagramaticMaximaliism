#!/usr/bin/env python3
"""Independently check the native plant transcription and generated conclusions.

The native interval calculation, native substitutions, compact-region proof
checks and rational vertex calculation below do not use the engine parser or
elimination procedure. Engine certificates are additionally replayed against
the separately checked input. Final reader/production evidence is audited in
the accompanying report; this script does not claim to assess comprehension.
"""
from __future__ import annotations
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import argparse
import hashlib
import json
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import inspect_affine as engine

def read(path):return json.loads(path.read_text())
def qstr(x):return str(F(x))
def require(condition,message):
    if not condition:raise AssertionError(message)

EXPECTED=[("heat_balance","H = B + 2*C"),("electric_balance","E = T + C"),
 ("boiler_min","B >= 0"),("boiler_max","B <= 6"),
 ("generator_min","T >= 0"),("generator_max","T <= 3"),
 ("cogenerator_min","C >= 0"),("cogenerator_max","C <= 3")]

def check_native_input(data,fuel):
    require(set(data)=={"domain","quantities","constraints","purpose"},"Unexpected input fields")
    require(data["domain"]=="real","Native real domain changed")
    require(data["quantities"]==["H","E","B","T","C"],"Native quantities changed")
    require(data["purpose"]=={"vary":["H","E"],"choose":["B","T","C"]},"Native timing/roles changed")
    want=EXPECTED+[("fuel_limit",f"B + 3*T + 4*C <= {fuel}")]
    require([(r["id"],r["formula"]) for r in data["constraints"]]==want,"Literal clauses differ from public native brief")
    require(all(set(r)=={"id","formula"} for r in data["constraints"]),"Hidden derived premise")

def native_checks(h,e,b,t,c,fuel):
    return {"heat_balance":h==b+2*c,"electric_balance":e==t+c,
      "boiler_min":b>=0,"boiler_max":b<=6,"generator_min":t>=0,"generator_max":t<=3,
      "cogenerator_min":c>=0,"cogenerator_max":c<=3,"fuel_limit":b+3*t+4*c<=fuel}

def native_interval(h,e,fuel):
    # H=B+2C and E=T+C are solved directly, then substituted into the
    # original rate and fuel bounds. This is independent of the engine.
    lower=max(F(0),(h-6)/2,e-3,h+3*e-fuel)
    upper=min(F(3),h/2,e)
    return lower,upper

def compact(fuel):
    # Each row is a*H+b*E <= bound. The proof in BASELINES.md supplies the
    # converse via C=min(H/2,E) and uses fuel<=12 for the C capacity.
    return [(F(-1),F(0),F(0)),(F(0),F(-1),F(0)),(F(1),F(-2),F(6)),
            (F(-1),F(2),F(6)),(F(1),F(2),F(fuel)),(F(1),F(6),F(2*fuel))]

def vertices(rows):
    result=set()
    for (a,b,r),(c,d,s) in combinations(rows,2):
        determinant=a*d-b*c
        if determinant:
            h=(r*d-b*s)/determinant;e=(a*s-r*c)/determinant
            if all(x*h+y*e<=z for x,y,z in rows):result.add((h,e))
    return sorted(result)

def check_hash_record(record,base):
    checked=0
    for name,want in record["files"].items():
        path=base/name
        require(path.is_file(),f"Missing sealed file {path}")
        require(hashlib.sha256(path.read_bytes()).hexdigest()==want,f"Sealed input changed: {name}")
        checked+=1
    return checked

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"evidence"/"native-trial-verification.json")
    args=parser.parse_args()
    out={"status":"pass","source_clause_audit":"Literal native nine-clause transcription and timing checked independently.","cases":{},"source_hashes_checked":0}
    for name in ["guide-freeze.json","source-freeze.json","designer-handoff-freeze.json"]:
        out["source_hashes_checked"]+=check_hash_record(read(ROOT/"evidence"/name),ROOT)
    # Checking private hashes reads bytes, not their explanation. Contents are
    # not printed or used by this verifier's native derivation.
    root=ROOT/"trial"/"designer"
    for fuel,stem in [(12,""),(11,"changed-")]:
        data=read(root/(stem+"native.json"));cert=read(root/(stem+"certificate.json"))
        check_native_input(data,fuel);replay=engine.verify(data,cert)
        rows=compact(fuel);vs=vertices(rows)
        require(len(vs)==6,"Unexpected exact region vertices")
        # A bounded planar polyhedron is the convex hull of its vertices.
        # Here H,E>=0 and H+2E<=F explicitly bound both axes. The native
        # witness formula proves sufficiency independently of this vertex fact.
        implication_checks=0
        for inspection in cert["inspections"]:
            a=F(inspection["coefficients"]["H"]);b=F(inspection["coefficients"]["E"]);bound=F(inspection["bound"])
            require(all(a*h+b*e<=bound for h,e in vs),"A suppressed generated inspection cuts the compact region")
            implication_checks+=len(vs)
        grid=list(product([F(i,2) for i in range(21)],[F(i,2) for i in range(11)]))
        selected=[(F(5),F(10,3)),(F(6),F(3)),(F(6),F(5,2)),(F(0),F(0)),(F(5),F(0)),(F(2,3),F(10,3))]
        accepted=rejected=0
        for h,e in grid+selected:
            lo,hi=native_interval(h,e,fuel);expected=lo<=hi
            require(expected==all(a*h+b*e<=bnd for a,b,bnd in rows),"Compact criterion disagrees with native interval")
            answer=engine.query(cert,{"H":str(h),"E":str(e)},False)
            require(answer["feasible"]==expected,"Generated inspections disagree with native interval")
            if expected:
                accepted+=1
                w=answer["witness"]
                require(all(native_checks(h,e,F(w["B"]),F(w["T"]),F(w["C"]),fuel).values()),"Engine witness fails independently evaluated native law")
                c=min(h/2,e);b=h-2*c;t=e-c
                require(all(native_checks(h,e,b,t,c,fuel).values()),"Native baseline dispatch fails a law")
            else:
                rejected+=1
                o=answer["obstruction"];weights=list(map(F,o["native_multipliers"]))
                require(all(w>=0 for w in weights),"Negative certificate weight")
                coeff=[sum((w*F(r["coefficients"][i]) for w,r in zip(weights,cert["base_rows"])),F(0)) for i in range(5)]
                bound=sum((w*F(r["bound"]) for w,r in zip(weights,cert["base_rows"])),F(0))
                require(coeff[2:]==[0,0,0],"Uncancelled native choice")
                require(bound-coeff[0]*h-coeff[1]*e<0,"No native contradiction")
        # Whole-rectangle proof: each affine row attains its maximum at one
        # of these four corners; native convexity and the witness formula
        # cover every intervening real request, not just sampled ones.
        original_corners=list(product([F(2),F(6)],[F(1),F(3)]))
        repaired_corners=list(product([F(2),F(6)],[F(1),F(5,2)]))
        promise=all(a*h+b*e<=bd for a,b,bd in rows for h,e in original_corners)
        repaired=all(a*h+b*e<=bd for a,b,bd in rows for h,e in repaired_corners)
        require(promise==(fuel==12),"Original promise conclusion wrong")
        require(repaired,"Repaired promise fails a native-derived inequality")
        out["cases"][str(fuel)]={"certificate_replay":replay,"counts":cert["counts"],
          "compact_vertices":[[str(h),str(e)] for h,e in vs],"compact_implied_row_vertex_checks":implication_checks,
          "native_query_decisions":len(grid)+len(selected),"accepted":accepted,"rejected":rejected,
          "original_promise":promise,"repaired_promise":repaired}
    out["analytical_results"]={"Q1":"True for every H in [2,6] and E in [1,3].",
      "Q2_joint":"False: H+6E=25>24; generated native combination cancels equipment rates.",
      "Q2_heat_only_witness":{"H":"5","E":"0","B":"5","T":"0","C":"0"},
      "Q2_electric_only_witness":{"H":"2/3","E":"10/3","B":"0","T":"3","C":"1/3"},
      "Q3_original":"False at (6,3): H+2E=12>11.",
      "Q3_optimal_upper_E":"5/2; full repaired rectangle passes, and every larger endpoint violates H+2E<=11 at H=6."}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps({"status":out["status"],"source_hashes_checked":out["source_hashes_checked"],
        "native_query_decisions":sum(c["native_query_decisions"] for c in out["cases"].values()),
        "compact_implied_row_vertex_checks":sum(c["compact_implied_row_vertex_checks"] for c in out["cases"].values()),
        "analytical_results":out["analytical_results"]},indent=2))

if __name__=="__main__":main()
