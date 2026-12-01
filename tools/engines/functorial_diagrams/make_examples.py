#!/usr/bin/env python3
"""Deterministic advertised-world inputs. No holdout selection occurs here."""
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def group(moduli, ring=False):
    pts = list(itertools.product(*(range(m) for m in moduli)))
    lookup = {p:i for i,p in enumerate(pts)}
    add = [[lookup[tuple((x+y)%m for x,y,m in zip(a,b,moduli))]
            for b in pts] for a in pts]
    obj = {"kind":"abelian","labels":[",".join(map(str,p)) or "0" for p in pts],
           "zero":lookup[tuple(0 for _ in moduli)],"add":add,"moduli":moduli}
    if ring:
        obj["multiply"] = [[lookup[tuple((x*y)%m for x,y,m in zip(a,b,moduli))]
                            for b in pts] for a in pts]
        obj["one"] = lookup[tuple(1%m for m in moduli)]
    return obj

def chain(n):
    return {"kind":"poset","labels":[str(i) for i in range(n)],
            "leq":[[i<=j for j in range(n)] for i in range(n)]}

def base(name,title):
    return {"schema":"Q77/1","id":name,"title":title,"objects":{},"arrows":{},
            "equations":[],"exact_sequences":[],"adjunctions":[],
            "pullbacks":[],"dimension_claims":[]}

def arr(s,t,f):
    return {"source":s,"target":t,"map":f}

def eq(name,s,left,right,role=None):
    d={"id":name,"source":s,"left":left,"right":right}
    if role:
        d["role"]=role
    return d

def write(name,data):
    p=ROOT/"examples"/name
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")
    return str(p)

def advertised():
    w=base("world1","Exact sequences, twisting, and the CRT")
    w["objects"]={"K":group([2]),"S":group([2,2]),"N":group([4]),
                  "Q":group([2]),"Z":group([]),
                  "R6":group([6],True),"R2":group([2],True),
                  "R3":group([3],True),"R23":group([2,3],True),"R1":group([],True)}
    w["arrows"]={
      "i_split":arr("K","S",[0,2]),"p_split":arr("S","Q",[0,1,0,1]),
      "s_split":arr("Q","S",[0,1]),
      "i_twist":arr("K","N",[0,2]),"p_twist":arr("N","Q",[0,1,0,1]),
      "zero":arr("K","Q",[0,0]),"in_zero":arr("Z","K",[0]),
      "out_zero":arr("Q","Z",[0,0]),
      "mod2":arr("R6","R2",[i%2 for i in range(6)]),
      "mod3":arr("R6","R3",[i%3 for i in range(6)]),
      "crt":arr("R6","R23",[(i%2)*3+i%3 for i in range(6)]),
      "uncrt":arr("R23","R6",[(3*a+4*b)%6 for a in range(2) for b in range(3)]),
      "pr2":arr("R23","R2",[a for a in range(2) for b in range(3)]),
      "pr3":arr("R23","R3",[b for a in range(2) for b in range(3)]),
      "to1_2":arr("R2","R1",[0,0]),"to1_3":arr("R3","R1",[0,0,0])}
    w["equations"]=[
       eq("split_zero","K",["i_split","p_split"],["zero"]),
       eq("twist_zero","K",["i_twist","p_twist"],["zero"]),
       eq("split_section","Q",["s_split","p_split"],[]),
       eq("crt_to_2","R6",["crt","pr2"],["mod2"]),
       eq("crt_to_3","R6",["crt","pr3"],["mod3"]),
       eq("crt_inverse_6","R6",["crt","uncrt"],[]),
       eq("crt_inverse_23","R23",["uncrt","crt"],[]),
       eq("crt_square","R6",["mod2","to1_2"],["mod3","to1_3"])]
    w["exact_sequences"]=[
      {"id":"split","kernel":"K","middle":"S","quotient":"Q",
       "inclusion":"i_split","projection":"p_split"},
      {"id":"twisted","kernel":"K","middle":"N","quotient":"Q",
       "inclusion":"i_twist","projection":"p_twist"}]
    yield "world1.json",w

    w=base("world2_inflation","Thresholds force joint affine dimension")
    w["objects"]={"C4":chain(4),"T1":chain(2),"T2":chain(2),"T3":chain(2)}
    w["arrows"]={f"cut{k}":arr("C4",f"T{k}",[int(i>=k) for i in range(4)])
                  for k in range(1,4)}
    w["dimension_claims"]=[
      {"id":"thresholds","kind":"threshold_family","source":"C4",
       "arrows":["cut1","cut2","cut3"]},
      {"id":"collision","kind":"affine_collision","arrow":"cut3"}]
    yield "world2_inflation.json",w

    w=base("world2_adjunction","A chain adjunction with nontrivial closure and interior")
    w["objects"]={"P":chain(4),"Q":chain(4)}
    w["arrows"]={"L":arr("P","Q",[0,1,1,3]),
                 "R":arr("Q","P",[0,2,2,3])}
    w["adjunctions"]=[{"id":"galois","left":"L","right":"R"}]
    w["equations"]=[
      eq("LRL","P",["L","R","L"],["L"]),
      eq("RLR","Q",["R","L","R"],["R"]),
      eq("closure_idempotent","P",["L","R","L","R"],["L","R"]),
      eq("interior_idempotent","Q",["R","L","R","L"],["R","L"])]
    yield "world2_adjunction.json",w

    w=base("world2_bad_adjunction","Monotone arrows that fail adjunction")
    w["objects"]={"P":chain(4),"Q":chain(3)}
    w["arrows"]={"L":arr("P","Q",[0,1,1,2]),
                 "R":arr("Q","P",[0,1,3])}
    w["adjunctions"]=[{"id":"bad_galois","left":"L","right":"R"}]
    yield "world2_bad_adjunction.json",w

    triangle=[[0,0],[1,0],[0,1]]
    w=base("world3","A rational square-pyramid pullback and naturality square")
    w["objects"]={
      "P":{"kind":"polytope","vertices":[[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1]]},
      "A":{"kind":"polytope","vertices":triangle},
      "B":{"kind":"polytope","vertices":triangle},
      "C":{"kind":"polytope","vertices":[[0],[1]]}}
    w["arrows"]={
      "p":{"source":"P","target":"A","images":[[0,0],[1,0],[0,0],[1,0],[0,1]]},
      "q":{"source":"P","target":"B","images":[[0,0],[0,0],[1,0],[1,0],[0,1]]},
      "f":{"source":"A","target":"C","images":[[0],[0],[1]]},
      "g":{"source":"B","target":"C","images":[[0],[0],[1]]},
      "h":{"source":"P","target":"C","images":[[0],[0],[0],[0],[1]]}}
    w["equations"]=[
      eq("square","P",["p","f"],["q","g"],"naturality"),
      eq("direct","P",["p","f"],["h"])]
    w["pullbacks"]=[{"id":"fiber_product","apex":"P","left":"A","right":"B","base":"C",
                     "to_left":"p","to_right":"q","left_to_base":"f","right_to_base":"g"}]
    yield "world3.json",w

    w=json.loads(json.dumps(w))
    w["id"]="world3_noncommuting"
    w["title"]="A valid affine square that does not commute"
    w["arrows"]["g"]["images"]=[[0],[1],[0]]
    w["pullbacks"]=[]
    w["equations"]=[eq("broken_square","P",["p","f"],["q","g"])]
    yield "world3_noncommuting.json",w

    w=base("world3_false_pullback","A commuting cone with a hidden coupling parameter")
    w["objects"]={
      "P":{"kind":"polytope","vertices":[[0,0,0,0],[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]},
      "A":{"kind":"polytope","vertices":triangle},
      "B":{"kind":"polytope","vertices":triangle},
      "C":{"kind":"polytope","vertices":[[0],[1]]}}
    w["arrows"]={
      "p":{"source":"P","target":"A","images":[[0,0],[1,0],[0,0],[1,0],[0,1]]},
      "q":{"source":"P","target":"B","images":[[0,0],[0,0],[1,0],[1,0],[0,1]]},
      "f":{"source":"A","target":"C","images":[[0],[0],[1]]},
      "g":{"source":"B","target":"C","images":[[0],[0],[1]]}}
    w["equations"]=[eq("commuting","P",["p","f"],["q","g"])]
    w["pullbacks"]=[{"id":"false_fiber_product","apex":"P","left":"A","right":"B","base":"C",
                     "to_left":"p","to_right":"q","left_to_base":"f","right_to_base":"g"}]
    yield "world3_false_pullback.json",w

if __name__=="__main__":
    for name,data in advertised():
        print(write(name,data))

