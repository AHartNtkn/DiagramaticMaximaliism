#!/usr/bin/env python3
"""Independent Python semantics for the JavaScript viewer's interaction state."""
from itertools import combinations, product
from math import comb
from pathlib import Path
import argparse
import json


def oracle_state(bundle,actions):
    schemes={s["id"]:s for s in bundle["schematics"]}
    hierarchies={h["id"]:h for h in bundle["hierarchies"]}
    mode="schematic" if schemes else "hierarchy"
    identifier=next(iter(schemes if schemes else hierarchies))
    n=schemes[identifier]["n0"] if schemes else 1
    level=0;scope=[];path=[];history=[]
    if mode=="hierarchy":
        level=len(hierarchies[identifier]["levels"])-1
        scope=list(range(hierarchies[identifier]["levels"][level]["size"]))
    for action in actions:
        kind=action["type"]
        if kind=="schematic":
            mode="schematic";identifier=action["id"]
            n=schemes[identifier]["n0"]
        elif kind=="n":
            if mode!="schematic" or type(action["n"]) is not int or not schemes[identifier]["n0"]<=action["n"]<=12:
                raise ValueError("invalid parameter slider action")
            n=action["n"]
        elif kind=="hierarchy":
            mode="hierarchy";identifier=action["id"]
            h=hierarchies[identifier]
            level=len(h["levels"])-1
            scope=list(range(h["levels"][level]["size"]));path=[];history=[]
        elif kind=="zoom":
            if mode!="hierarchy" or level==0 or action["node"] not in scope:
                raise ValueError("invalid zoom selection")
            history.append((level,list(scope),list(path)))
            node=action["node"]
            path=path+[{"level":level,"node":node}]
            level-=1
            scope=[i for i,x in enumerate(hierarchies[identifier]["steps"][level]["map"]) if x==node]
        elif kind=="out":
            if mode!="hierarchy":
                raise ValueError("zoom-out requires a hierarchy")
            if history:
                level,scope,path=history.pop()
        else:
            raise ValueError("unknown viewer action")
    if mode=="schematic":
        s=schemes[identifier]
        p={key:value[0]*n+value[1] for key,value in s["parameters"].items()}
        if s["kind"]=="rect_shell":
            w,h=p["width"],p["height"]
            counts={"width":w,"height":h,"cells":w*h,
                    "next_shell":(w+s["parameters"]["width"][0])*(h+s["parameters"]["height"][0])-w*h}
        elif s["kind"]=="cyclic":
            counts={"modulus":p["modulus"],"vertices":p["modulus"],"arcs":p["modulus"]}
        elif s["kind"]=="cyclic_product":
            counts={"p":p["p"],"q":p["q"],"vertices":p["p"]*p["q"],"arcs":2*p["p"]*p["q"]}
        elif s["kind"]=="cube":
            d=p["dimension"];counts={"dimension":d,"vertices":2**d,"edges":d*2**(d-1)}
        elif s["kind"]=="path_swaps":
            e,t=p["east"],p["north"]
            counts={"east":e,"north":t,"vertices":comb(e+t,e),"edges":(e+t-1)*comb(e+t-2,e-1),"dimension":e*t}
        else:
            raise ValueError("unknown schematic")
        return {"mode":mode,"id":identifier,"kind":s["kind"],"n":n,"counts":counts}
    h=hierarchies[identifier];m=h["levels"][level]
    edges=[]
    if h["kind"]=="lts":
        edges=m["edges"]
    elif h["kind"]=="poset":
        r=m["leq"]
        for a in range(m["size"]):
            for b in range(m["size"]):
                if a!=b and r[a][b] and not any(k!=a and k!=b and r[a][k] and r[k][b] for k in range(m["size"])):
                    edges.append([a,"≤",b])
    operations={}
    for name,op in m.get("ops",{}).items():
        rows=[]
        for args in product(scope,repeat=op["arity"]):
            i=0
            for x in args:
                i=i*m["size"]+x
            rows.append(list(args)+[op["table"][i]])
        operations[name]=rows
    return {"mode":mode,"id":identifier,"kind":h["kind"],"level":level,"scope":scope,"path":path,
            "source_members":sorted({i for j in scope for i in m["members"][j]}),
            "edges":[e for e in edges if e[0] in scope and e[2] in scope],
            "boundary_edges":[e for e in edges if (e[0] in scope)!=(e[2] in scope)],
            "operations":operations}


def oracle_factor(h,factor,value):
    factorization=h["factorization"]
    scope=[i for i,row in enumerate(factorization["map"]) if row[factor]==value]
    m=h["levels"][0];operations={}
    for name,op in m["ops"].items():
        rows=[]
        for args in product(scope,repeat=op["arity"]):
            index=0
            for a in args:
                index=index*m["size"]+a
            rows.append(list(args)+[op["table"][index]])
        operations[name]=rows
    return {"factor":factor,"value":value,"scope":scope,
            "coordinates":[{"source":i,"coordinates":factorization["map"][i]} for i in scope],
            "operations":operations}


def make_cases(bundle):
    cases=[];seen=set()
    def add(actions):
        key=json.dumps(actions,sort_keys=True)
        if key not in seen:
            seen.add(key)
            cases.append({"actions":actions,"expected":oracle_state(bundle,actions)})
    add([])
    for s in bundle["schematics"]:
        for n in range(s["n0"],13):
            add([{"type":"schematic","id":s["id"]},{"type":"n","n":n}])
    for h in bundle["hierarchies"]:
        start=[{"type":"hierarchy","id":h["id"]}]
        add(start)
        pending=[start]
        while pending:
            actions=pending.pop()
            current=oracle_state(bundle,actions)
            if current["level"]:
                for node in current["scope"]:
                    child=actions+[{"type":"zoom","node":node}]
                    add(child);add(child+[{"type":"out"}]);pending.append(child)
    instances=[]
    for s in bundle["schematics"]:
        for n in range(s["n0"],13):
            state=oracle_state(bundle,[{"type":"schematic","id":s["id"]},{"type":"n","n":n}])
            counts=state["counts"]
            if counts.get("vertices",counts.get("cells",0))>8192 or counts.get("edges",counts.get("arcs",0))>60000:
                continue
            nodes=[];edges=[];cells=[]
            def edge(source,target,label,directed):
                edges.append({"source":source,"target":target,"label":label,"directed":directed})
            if s["kind"]=="rect_shell":
                cells=[{"id":y*counts["width"]+x,"x":x,"y":y}
                       for y in range(counts["height"]) for x in range(counts["width"])]
            elif s["kind"]=="cyclic":
                for i in range(counts["modulus"]):
                    nodes.append({"id":i,"label":str(i)})
                    edge(i,(i+1)%counts["modulus"],"+1",True)
            elif s["kind"]=="cyclic_product":
                p,q=counts["p"],counts["q"]
                for x in range(p):
                    for y in range(q):
                        i=x*q+y;nodes.append({"id":i,"label":f"({x},{y})"})
                        edge(i,((x+1)%p)*q+y,"p",True)
                        edge(i,x*q+(y+1)%q,"q",True)
            elif s["kind"]=="cube":
                d=counts["dimension"]
                for i in range(2**d):
                    nodes.append({"id":i,"label":format(i,"0"+str(d)+"b")})
                    for bit in range(d):
                        if not (i>>bit)&1:
                            edge(i,i|(1<<bit),str(bit+1),False)
            else:
                e,t=counts["east"],counts["north"]
                words=[]
                for ps in combinations(range(e+t),e):
                    east_positions=set(ps)
                    words.append("".join("E" if i in east_positions else "N" for i in range(e+t)))
                words.sort();ix={w:i for i,w in enumerate(words)}
                for i,w in enumerate(words):
                    nodes.append({"id":i,"label":w})
                    for k in range(len(w)-1):
                        if w[k:k+2]=="EN":
                            edge(i,ix[w[:k]+"NE"+w[k+2:]],str(k+1),False)
            instances.append({"id":s["id"],"n":n,"expected":{"nodes":nodes,"edges":edges,"cells":cells}})
    factors=[]
    for h in bundle["hierarchies"]:
        if "factorization" in h:
            for i,factor in enumerate(h["factorization"]["factors"]):
                for value in range(factor["size"]):
                    factors.append({"id":h["id"],"factor":i,"value":value,"expected":oracle_factor(h,i,value)})
    return {"cases":cases,"instances":instances,"factors":factors}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle",default=str(Path(__file__).with_name("certificates.json")))
    parser.add_argument("--output",default=str(Path(__file__).parent/"tests"/"viewer_oracle.json"))
    args=parser.parse_args()
    bundle=json.loads(Path(args.bundle).read_text())
    data=make_cases(bundle)
    Path(args.output).write_text(json.dumps(data,separators=(",",":"),ensure_ascii=False)+"\n")
    print(json.dumps({"cases":len(data["cases"]),"output":args.output}))


if __name__=="__main__":
    main()
