#!/usr/bin/env python3
"""Construct only the three disclosed pre-freeze Q87 worlds."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def document(name):
    return dict(schema="q87.enforcement/1",id=name,rewrites=[],regions=[],discrete=[],ledgers=[],pareto=[])

def monoid(table, generators):
    return dict(table=table,identity=0,generators=generators)

def rule(lhs,rhs):
    return dict(lhs=lhs,rhs=rhs)

def piece(bounds, inequalities=()):
    return dict(bounds=bounds,inequalities=list(inequalities))

def query(name,x,metric="l2sq"):
    return dict(id=name,x=x,metric=metric)

def world1():
    w=document("world1-discrete-algebra-and-repair")
    w["rewrites"]=[
      dict(id="klein-four",alphabet=["a","b"],mode="synthesize",basis=[rule("aa",""),rule("bb",""),rule("ba","ab")],monoid=monoid([[i^j for j in range(4)] for i in range(4)],{"a":1,"b":2})),
      dict(id="critical-divergence",alphabet=["a","b"],mode="verify",basis=[rule("aa","b"),rule("ab","a")]),
      dict(id="cycle-control",alphabet=["a","b"],mode="verify",basis=[rule("a","b"),rule("b","a")]),
      dict(id="insufficient-basis",alphabet=["a","b"],mode="synthesize",basis=[rule("aa",""),rule("bb","")],monoid=monoid([[i^j for j in range(4)] for i in range(4)],{"a":1,"b":2})),
      dict(id="cyclic-three",alphabet=["a"],mode="synthesize",basis=[rule("aaa","")],monoid=monoid([[(i+j)%3 for j in range(3)] for i in range(3)],{"a":1})),
    ]
    states=[dict(id=f"{a}{b}",coordinates=[a,b]) for a in range(3) for b in range(3)]
    edges=[[u["id"],v["id"]] for i,u in enumerate(states) for v in states[i+1:] if sum(a!=b for a,b in zip(u["coordinates"],v["coordinates"]))==1]
    w["discrete"]=[dict(id="list-coloring-edge",states=states,edges=edges,legal=["01","02","10","12"],queries=[s["id"] for s in states],metric="hamming"),dict(id="graph-dead-end",states=[dict(id=s,coordinates=[i]) for i,s in enumerate(["left","middle","right","isolated"])],edges=[["left","middle"],["middle","right"]],legal=["left","right"],queries=["left","middle","isolated"],metric="graph")]
    words=["","a","b","ab","ba","aa","bb","aab"]
    canonical={"":"","a":"a","b":"b","ab":"ab","ba":"ab","aa":"","bb":"","aab":"b"}
    ids={word:"empty" if word=="" else word for word in words}
    forms={"","a","b","ab"}
    w["ledgers"]=[dict(id="four-tier",states=[dict(id=ids[s],values=[len(s),int(s not in forms),s.count("b")]) for s in words],laws=[dict(id="nonnegative-length",a=[-1,0,0],b=0),dict(id="canonical-word",a=[0,1,0],b=0),dict(id="no-b",a=[0,0,1],b=0),dict(id="negative-length",a=[1,0,0],b=-1)],native=[ids[s] for s in words],local=[{"from":ids[s],"to":ids[canonical[s]]} for s in words],external=[{"from":ids[s],"to":"a" if canonical[s] in ("a","ab") else "empty"} for s in words],local_rewrite=dict(rewrite_id="klein-four",words={ids[s]:s for s in words}))]
    return w

def world2():
    w=document("world2-convex-and-nonconvex-geometry")
    triangle=piece([[0,2],[0,2]],[dict(a=[1,1],b=2,law="diagonal-cap")])
    w["regions"]=[
      dict(id="same-convex-triangle",pieces=[triangle],queries=[query("interior",["1/2","1/2"]),query("hypotenuse",[2,2]),query("vertex",[3,-1]),query("fixed-vertex",[2,0]),query("l1-flat-face",[2,2],"l1"),query("linf-flat-face",[1,-2],"linf"),query("l1-legal",[1,1],"l1"),query("linf-legal",[0,0],"linf")]),
      dict(id="two-box-medial-axis",pieces=[piece([[-3,-1],[-1,1]]),piece([[1,3],[-1,1]])],queries=[query("tie",[0,0]),query("left",["-1/100",0]),query("right",["1/100",0]),query("upper-tie",[0,2]),query("left-legal",[-2,0]),query("linf-tie",[0,0],"linf"),query("l1-tie",[0,0],"l1")]),
      dict(id="overlap-is-not-a-tie",pieces=[piece([[0,2],[0,2]]),piece([[1,3],[0,2]])],queries=[query("same-projection",["3/2",3]),query("same-l1-projection",["3/2",3],"l1")]),
      dict(id="lower-dimensional-segment",pieces=[piece([[0,2],[0,0]])],queries=[query("perpendicular",[1,3]),query("linf-segment",[1,3],"linf")]),
    ]
    return w

def world3():
    w=document("world3-native-rewrite-repair-pareto")
    w["rewrites"]=[dict(id="capped-addition",alphabet=["a"],mode="synthesize",basis=[rule("aaa","aa")],monoid=monoid([[min(2,i+j) for j in range(3)] for i in range(3)],{"a":1}))]
    w["regions"]=[dict(id="capped-counter-repair",pieces=[piece([[i,i]]) for i in range(3)],queries=[query(f"counter-{i}",[i]) for i in range(5)]+[query("half-tie",["3/2"])])]
    w["discrete"]=[dict(id="counter-edit-repair",states=[dict(id=str(i),coordinates=[i]) for i in range(5)],edges=[[str(i),str(i+1)] for i in range(4)],legal=["0","1","2"],queries=[str(i) for i in range(5)],metric="graph")]
    for label in ("A","L","E"):
        native=[str(i) for i in range(3 if label=="A" else 5)]
        local=[{"from":i,"to":str(min(2,int(i))) if label=="L" else i} for i in native]
        external=[{"from":i,"to":str(min(2,int(i)))} for i in native]
        ledger=dict(id=f"interface-{label}",states=[dict(id=str(i),values=[i]) for i in range(5)],laws=[dict(id="saturation",a=[1],b=2)],native=native,local=local,external=external)
        if label=="L":
            ledger["local_rewrite"]=dict(rewrite_id="capped-addition",words={str(i):"a"*i for i in range(5)})
        w["ledgers"].append(ledger)
    w["pareto"]=[dict(id="three-enforcement-interfaces",designs=[dict(id="A",coverage=["saturation"],cost=[2,0,0,"1/2"],ledger_id="interface-A",anchors=[[0,0],[1,0],[1,1]]),dict(id="L",coverage=["saturation"],cost=[1,1,0,"1/4"],ledger_id="interface-L",anchors=[[0],[1],[2]],rewrite_id="capped-addition"),dict(id="E",coverage=["saturation"],cost=[1,0,1,"1/4"],ledger_id="interface-E",anchors=[[0],[1],[2]])])]
    return w

def main():
    directory=ROOT/"worlds"
    directory.mkdir(exist_ok=True)
    for i, fn in enumerate((world1,world2,world3),1):
        path=directory/f"world{i}.json"
        path.write_text(json.dumps(fn(),indent=2)+"\n")
        print(path)

if __name__=="__main__":
    main()
