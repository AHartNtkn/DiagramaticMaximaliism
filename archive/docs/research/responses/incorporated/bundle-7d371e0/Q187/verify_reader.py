#!/usr/bin/env python3
"""Check the sealed fresh reading against native laws, not an answer-key triple.

This verifier accepts any valid native witness for each existential claim. It
checks the reader's exact residuals, whole-rectangle extrema and symbolic strict
endpoint obstruction. It never rewrites a sealed reader output.
"""
from __future__ import annotations
from datetime import datetime, timezone
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import argparse
import json

ROOT=Path(__file__).resolve().parent

def require(test,message):
    if not test:raise AssertionError(message)

def resolve_historical(path):
    suffix=path.split("/Q187-03/",1)[1]
    return ROOT/suffix

def native(h,e,b,t,c,f):
    return [h==b+2*c,e==t+c,b>=0,b<=6,t>=0,t<=3,c>=0,c<=3,b+3*t+4*c<=f]

def interval(h,e,f):
    return max(F(0),(h-6)/2,e-3,h+3*e-f),min(F(3),h/2,e)

def residuals(h,e,f):
    return dict(zip([f"R{i}" for i in range(1,7)],[h,e,6-h+2*e,6+h-2*e,f-h-2*e,2*f-h-6*e]))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"evidence"/"fresh-reader-verification.json")
    args=parser.parse_args();r=ROOT/"trial"/"fresh-reader"
    seal=json.loads((r/"reader-seal.json").read_text())
    hashes=0
    for item in seal["inputs"]+seal["outputs"]:
        p=resolve_historical(item["path"])
        require(p.stat().st_size==item["bytes"],f"Sealed size changed: {p.name}")
        require(sha256(p.read_bytes()).hexdigest()==item["sha256"],f"Sealed bytes changed: {p.name}")
        hashes+=1
    data=json.loads((r/"readings.json").read_text());points={p["id"]:p for p in data["points"]}
    require(len(points)==len(data["points"])==12,"Incomplete or duplicate point records")
    accepted=rejected=0
    for p in points.values():
        h,e,f=map(F,[p["H"],p["E"],p["F"]]);require(f in [11,12],"Unasked fuel regime")
        expected=residuals(h,e,f)
        require({k:F(v) for k,v in p["residuals"].items()}==expected,"Incorrect row reading")
        lo,hi=interval(h,e,f);ok=lo<=hi
        require(p["feasible"] is ok,"Reading differs from direct native interval")
        require(p["negative_rows"]==[k for k,v in expected.items() if v<0],"Incorrect failed-side list")
        if ok:
            accepted+=1
            require(p["native_witness_order"]==["B","T","C"],"Ambiguous witness order")
            b,t,c=map(F,p["native_witness"])
            require(all(native(h,e,b,t,c,f)),"Reader witness violates a literal native law")
            require(F(p["actual_fuel"])==b+3*t+4*c,"Incorrect native fuel report")
        else:
            rejected+=1
            require(p["native_witness"] is None,"Rejected point supplied as feasible")
    rects={p["id"]:p for p in data["rectangles"]}
    require(len(rects)==3,"Incomplete rectangle claims")
    for p in rects.values():
        f=F(p["F"]);hs=list(map(F,p["H_interval"]));es=list(map(F,p["E_interval"]))
        require(hs==[2,6] and es[0]==1,"Native promise range changed")
        corners=list(product(hs,es));rs=[residuals(h,e,f) for h,e in corners]
        mins={k:min(x[k] for x in rs) for k in rs[0]}
        require({k:F(v["value"]) for k,v in p["row_minima"].items()}==mins,"Incorrect continuum extremum")
        for k,v in p["row_minima"].items():
            h,e=map(F,v["attained_at"])
            require(hs[0]<=h<=hs[1] and es[0]<=e<=es[1],"Extremum witness outside rectangle")
            require(residuals(h,e,f)[k]==mins[k],"Extremum not attained at claimed request")
        require(p["whole_rectangle_feasible"] is all(v>=0 for v in mins.values()),"Incorrect rectangle conclusion")
    q1,q2,q3=data["question_1"],data["question_2"],data["question_3"]
    require(q1["whole_promise_feasible"] is True,"Q1 wrong")
    require(q2["simultaneous_feasible"] is False,"Q2 simultaneous wrong")
    require(q2["heat_marginal_feasible"] is True and q2["electric_marginal_feasible"] is True,"Q2 marginal conclusions wrong")
    simultaneous=points[q2["simultaneous_record"]]
    require(tuple(map(F,[simultaneous["H"],simultaneous["E"],simultaneous["F"]]))==(F(5),F(10,3),F(12)),"Simultaneous record answers a different request")
    for key,requested_axis,requested_value in [("heat_marginal_record","H",F(5)),("electric_marginal_record","E",F(10,3))]:
        p=points[q2[key]]
        require(F(p[requested_axis])==requested_value and F(p["H"])>=0 and F(p["E"])>=0 and p["feasible"],"Marginal witness answers a different question")
    require(q3["original_promise_survives"] is False and q3["endpoint_attained"] is True,"Q3 feasibility wrong")
    failed=points[q3["failed_request_record"]]
    require(F(failed["F"])==11 and F(2)<=F(failed["H"])<=6 and F(1)<=F(failed["E"])<=3 and not failed["feasible"],"Failed request is not in the changed original promise")
    upper=F(q3["largest_upper_electricity_endpoint"])
    require(upper==F(5,2),"Incorrect endpoint")
    require(F(q3["maximality"]["residual_constant"])==11-6-2*upper==0,"Incorrect endpoint identity")
    require(F(q3["maximality"]["residual_epsilon_coefficient"])==-2,"Incorrect strict-extension coefficient")
    # Native identities, written independently in (B,T,C) coordinates.
    require((1,6,8)==tuple(2*v-w for v,w in zip((1,3,4),(1,0,0))),"R6 native identity")
    require((1,2,4)==tuple(v-w for v,w in zip((1,3,4),(0,1,0))),"R5 native identity")
    for q,top,f in [(q1,F(3),F(12)),(q3,F(5,2),F(11))]:
        require(q["native_policy"]=={"C":"min(H/2,E)","B":"H-2*C","T":"E-C"},"Unproved universal policy")
        maxima={"B":F(4),"T":top-1,"C":min(F(3),top)}
        for k,bounds in q["native_policy_bounds"].items():
            if k=="fuel_upper_bound":continue
            require(F(bounds[0])<=0 and F(bounds[1])>=maxima[k],"Universal rate bound too tight")
        fuel_max=max(6+2*top,3+3*top)
        require(fuel_max<=F(q["native_policy_bounds"]["fuel_upper_bound"])<=f,"Universal fuel bound wrong")
    require(data["first_readings_changed"] is False and not data["unresolved_ambiguities"],"Reader reported an unresolved issue")
    c=data["counting"]
    require(c["point_records"]==12 and c["point_side_tests"]==72 and c["native_lifts"]==accepted,"Reader record accounting differs")
    require(c["rectangle_endpoint_minimum_calculations"]==18 and c["finite_native_checks"]==6*accepted,"Reader grouped-check accounting differs")
    require(c["historical_script_execution_passes_before_seal"]==2,"Execution history differs")
    out={"status":"pass","verification_utc":datetime.now(timezone.utc).isoformat(),"reader_seal_utc":seal["sealed_at_utc"],
      "sealed_input_and_output_hashes_checked":hashes,"point_records":12,"exact_point_residuals_checked":72,
      "accepted_native_witnesses":accepted,"rejected_native_requests":rejected,"atomic_native_clause_checks":9*accepted,
      "rectangle_minima_checked":18,"corner_row_evaluations_for_minima":72,"universal_endpoint_identity":"R5(6,5/2+epsilon)=-2*epsilon<0 for every epsilon>0",
      "all_question_conclusions_agree":True,"distinct_valid_marginal_witnesses_accepted":True,
      "reader_reported_unresolved_issues":[],"finite_checks_do_not_replace_continuum_proofs":True}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,indent=2))

if __name__=="__main__":main()
