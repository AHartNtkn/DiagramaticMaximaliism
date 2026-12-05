#!/usr/bin/env python3
"""Donor native semantics, generated feature accounts and permitted probes."""
from __future__ import annotations
from fractions import Fraction
from itertools import product
from pathlib import Path
import json
from visual import read_bool, render_svg


def interval_scene(intervals):
    marks=[]
    for i,(a,b) in enumerate(intervals):
        if a>b:pieces=[]
        elif a==b:pieces=[{"kind":"point","at":[a,0]}]
        else:pieces=[{"kind":"segment","from":[a,0],"to":[b,0]}]
        marks.append({"id":f"stroke{i}","owner":f"D{i}","pieces":pieces})
    # The placeholder Boolean is never a taught donor reading. Feature learning
    # supplies a candidate reader explicitly; source artifacts omit its label.
    return {"marks":marks,"reader":True}


def native_interval_answer(intervals, strict=False):
    if not intervals:return True
    intervals=[(Fraction(a),Fraction(b)) for a,b in intervals]
    low=max(a for a,_ in intervals); high=min(b for _,b in intervals)
    return low<high if strict else low<=high


def feature_accounts():
    """Compositional feature grammar, with no target semantics or shape adapter."""
    expressions=[]
    for fold in ("common","union"):
        for measurement in ("dimension","span_x","span_y","area"):
            for comparison,threshold in (("ge",0),("gt",0),("ge",1),("ge",2)):
                atom=[comparison,[measurement,[fold,"selected"]],threshold]
                expressions.append(atom)
                body=[comparison,[measurement,[fold,"pair"]],threshold]
                singleton=[comparison,[measurement,[fold,"one"]],threshold]
                expressions.append(["and",["all_marks",singleton],["all_pairs",body]])
                expressions.append(["and",["all_marks",singleton],["any_pairs",body]])
    # Additional topological alternatives are ordinary observations.
    expressions.append(["connected","selected"])
    expressions.append(["all_pairs",["touches",["first","pair"],["last","pair"]]])
    unique={json.dumps(e,separators=(",",":")):e for e in expressions}
    return [unique[key] for key in sorted(unique,key=lambda key:(len(key),key))]


def probe_pool():
    intervals=[(a,b) for a in range(4) for b in range(a,4)]+[(1,0)]
    return [tuple(xs) for n in (1,2,3) for xs in product(intervals,repeat=n)]+[((0,Fraction(1,2)),)]


def observe(reader,intervals):
    scene=interval_scene(intervals)
    return read_bool(scene,[m["owner"] for m in scene["marks"]],reader)


def learn(strict=False):
    accounts=feature_accounts()
    worked=((0,3),(1,4),(2,5))
    valid=[e for e in accounts if observe(e,worked)==native_interval_answer(worked,strict)]
    initial_count=len(valid)
    pool=probe_pool()
    # Exact outcomes are cached once; adaptive choices only filter columns.
    predictions={json.dumps(e):tuple(observe(e,p) for p in pool) for e in valid}
    log=[]
    while True:
        choices=[]
        for i,p in enumerate(pool):
            yes=sum(predictions[json.dumps(e)][i] for e in valid)
            if yes in (0,len(valid)):continue
            choices.append((-min(yes,len(valid)-yes),len(p),p,i,yes))
        if not choices:break
        _,_,p,i,yes=min(choices)
        actual=native_interval_answer(p,strict)
        before=len(valid)
        valid=[e for e in valid if predictions[json.dumps(e)][i]==actual]
        log.append({"intervals":p,"native_answer":actual,"before":before,"predicted_yes":yes,"after":len(valid)})
    return {"source_native_law":"strict" if strict else "closed","generated":len(accounts),
            "initial_fitting":initial_count,"worked_intervals":worked,"worked_answer":True,
            "queries":log,"retained_count":len(valid),"retained":valid}


def source_check(reader,strict=False):
    tested=0
    for intervals in [((0,3),(1,4),(2,5))]+probe_pool():
        actual=native_interval_answer(intervals,strict)
        try: predicted=observe(reader,intervals)
        except Exception as error:
            return {"fits":False,"tested":tested,"intervals":intervals,"error":str(error)}
        tested+=1
        if actual!=predicted:
            return {"fits":False,"tested":tested,"intervals":intervals,"native_answer":actual,"visual_answer":predicted}
    return {"fits":True,"tested":tested,"scope":"The committed finite donor observation pool"}


def write_packets(directory):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    for strict,name in ((False,"closed"),(True,"strict")):
        learned=learn(strict)
        packet={"subject":"Feasibility of finitely many bounds on one real number",
                "native_law":("All a_i < t < b_i must hold for the SAME real t." if strict else
                              "All a_i <= t <= b_i must hold for the SAME real t."),
                "mark_semantics":"Each coloured centre-line segment displays the two bounds a_i,b_i; it is not a target adapter.",
                "intervals":[[0,3],[1,4],[2,5]],"worked_query":["D0","D1","D2"],"worked_answer":True,
                "strict":strict,"observation_pool":"All ordered lists of one to three integer endpoint pairs 0<=a<=b<=3, also allowing the empty pair (1,0); plus the single half-unit interval (0,1/2).",
                "learned_feature_record":learned}
        (directory/f"{name}.json").write_text(json.dumps(packet,indent=2,default=str)+"\n")
    # Exactly the same original scene is used under the two native laws.
    scene=interval_scene(((0,3),(1,4),(2,5)))
    (directory/"original_scene.json").write_text(json.dumps({"marks":scene["marks"]},indent=2)+"\n")
    render_svg(scene,directory/"original.svg",title="Donor endpoints: D0 0,3; D1 1,4; D2 2,5. Worked query: feasible.",show_reader=False)
    boundary=interval_scene(((0,1),(1,2)))
    (directory/"boundary_probe.json").write_text(json.dumps({"marks":boundary["marks"]},indent=2)+"\n")
    render_svg(boundary,directory/"boundary_probe.svg",title="Permitted probe: D0=[0,1], D1=[1,2]. Closed bounds: feasible; strict bounds: infeasible.",show_reader=False)
    return {name:json.loads((directory/f"{name}.json").read_text())["learned_feature_record"] for name in ("closed","strict")}


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=Path(__file__).parent/"donor")
    args=parser.parse_args()
    result=write_packets(args.out)
    print(json.dumps({name:{"generated":x["generated"],"initial_fitting":x["initial_fitting"],"queries":x["queries"],"retained":x["retained_count"]} for name,x in result.items()},indent=2,default=str))
