#!/usr/bin/env python3
"""Reproduce the three pre-freeze mathematical declarations; no holdout logic."""
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def v(name):
    return ["var", name]


def bit(name):
    return ["eq", v(name), 1]


def attrs(x, y, hue="blue", number=None, shape=0):
    return dict(x=x, y=y, hue=hue, number=number, shape=shape)


def entity(name, value, kind="point", incidence=(), label=None):
    return dict(id=name, label=label or name, kind=kind, value=value,
                incidence=list(incidence))


def scalar_probes(names):
    return [dict(id=f"{n}_{a}", op="attr", entity=n, attr=a)
            for n in names for a in ("x", "y", "hue", "number", "shape")]


def chain_access(entity_names, ordered, padding=False):
    """The first entity is at root; all remaining entities get distinct sites."""
    root_entity = entity_names[0]
    path = ["root"]
    for n in ordered:
        if padding:
            path.append("pad_" + n)
        path.append(n)
    remaining = [n for n in entity_names[1:] if n not in ordered]
    nodes = [dict(id=n, children=([path[i+1]] if i+1 < len(path) else []))
             for i, n in enumerate(path)]
    nodes[0]["children"] += remaining
    nodes += [dict(id=n, children=[]) for n in remaining]
    sites = {n: ("root" if n == root_entity else n) for n in entity_names}
    return dict(root="root", nodes=nodes, entity_sites=sites)


def sequential(probes, access):
    return [dict(p, site=access["entity_sites"][p["entity"]])
            for p in probes if p["op"] == "attr"]


def base(name, title, description, variables, entities):
    return dict(schema="q88-subject-1", id=name, title=title,
                description=description, variables=variables, constraint=True,
                entities=entities, witnesses=[], actions=[], tasks=[], laws=[],
                layouts=[], summary=[])


def boolean_lattice():
    names = ["a", "b", "c"]
    es = [entity("ref", 1, label="Top reference height")]
    es += [entity(n, v(n), label=f"Generator {n}") for n in names]
    s = base("world1_boolean_lattice", "Boolean lattice B3",
             "An unknown subset of {a,b,c}; query every nonempty lower bound R <= S.",
             [dict(name=n, domain=[0, 1]) for n in names], es)
    subsets = [c for size in range(1, 4) for c in itertools.combinations(names, size)]
    for r in subsets:
        rid = "".join(r)
        expr = ["and", *[bit(n) for n in r]]
        s["tasks"].append(dict(id="contains_"+rid, label="{"+",".join(r)+"} ⊆ S", expr=expr))
        s["witnesses"].append(dict(id="lower_"+rid, label="Lower-bound witness "+rid,
            kind="inclusion", when=expr, value=["list", *[v(n) for n in r]], incidence=list(r)))
    for n in names:
        s["actions"].append(dict(id="flip_"+n, label="Toggle "+n, guard=True,
            updates={n:["sub",1,v(n)]}, witnesses=["lower_"+n]))
    s["laws"] = [dict(id="meet_commutes", expr=["eq",["min",v("a"),v("b")],["min",v("b"),v("a")]]),
        dict(id="distributive",expr=["eq",["min",v("a"),["max",v("b"),v("c")]],
            ["max",["min",v("a"),v("b")],["min",v("a"),v("c")]]])]
    s["summary"] = [["add", *[v(n) for n in names]]]
    probes = [dict(id="aligned_"+"".join(r),op="same_y",entities=["ref",*r]) for r in subsets]
    probes += scalar_probes([e["id"] for e in es])
    for lid, padded in [("height_grid",True),("numeric_outline",False)]:
        ac = chain_access([e["id"] for e in es], names, padded)
        at = {"ref":attrs(0,1)}
        for i,n in enumerate(names,1):
            at[n] = attrs(i,v(n) if padded else 0,number=None if padded else v(n))
        claims = [dict(id="alignment_warrants_"+"".join(r),probe="aligned_"+"".join(r),
                       task="contains_"+"".join(r),answer=True) for r in subsets] if padded else []
        s["layouts"].append(dict(id=lid,label="Height grid" if padded else "Numeric outline",
            attrs=at,visual=probes,sequential=sequential(probes,ac),access=ac,
            redundancy=[dict(id="shape_"+n,entity=n,expr=v(n)) for n in names],
            claims=claims,epsilon=2))
    return s


def triangle_graph():
    names=["a","b","c"]
    es=[entity("ref",0,label="Reference marker"),entity("p","p"),entity("q","q"),entity("r","r"),
        entity("a",v("a"),"edge",["p","q"],"Edge p–q"),
        entity("b",v("b"),"edge",["q","r"],"Edge q–r"),
        entity("c",v("c"),"edge",["p","r"],"Edge p–r")]
    s=base("world2_colored_triangle","Colored subgraphs of a triangle",
           "Three independent edge-membership bits; hue and fine-position losses have exact counterexamples.",
           [dict(name=n,domain=[0,1]) for n in names],es)
    s["tasks"]=[dict(id="on_"+n,label="Edge "+n+" present",expr=bit(n)) for n in names]
    s["tasks"] += [dict(id="connected_pr",label="p reaches r",expr=["or",bit("c"),["and",bit("a"),bit("b")]]),
        dict(id="cycle",label="Full three-edge cycle",expr=["and",*[bit(n) for n in names]]),
        dict(id="equal_ab",label="a and b have equal membership",expr=["eq",v("a"),v("b")]),
        dict(id="odd",label="Odd number of edges",expr=["eq",["mod",["add",*[v(n) for n in names]],2],1])]
    for n,ends in [("a",["p","q"]),("b",["q","r"]),("c",["p","r"])]:
        s["witnesses"].append(dict(id="edge_"+n,label="Edge witness "+n,kind="edge",when=bit(n),
            value=["list",*ends],incidence=[n,*ends]))
        s["actions"].append(dict(id="toggle_"+n,label="Toggle edge "+n,guard=True,
            updates={n:["sub",1,v(n)]},witnesses=["edge_"+n]))
    s["witnesses"].append(dict(id="path_pqr",label="Two-step path p–q–r",kind="path",
        when=["and",bit("a"),bit("b")],value=["list","p","q","r"],incidence=["p","a","q","b","r"]))
    s["laws"]=[dict(id="degree_sum",expr=["eq",
        ["add",["add",v("a"),v("c")],["add",v("a"),v("b")],["add",v("b"),v("c")]],
        ["mul",2,["add",v("a"),v("b"),v("c")]]])]
    s["summary"]=[["add",*[v(n) for n in names]]]
    ac=chain_access([e["id"] for e in es],names)
    probes=scalar_probes([e["id"] for e in es])+[
        dict(id="equal_hue_ab",op="same_hue",entities=["a","b"]),
        dict(id="a_on_baseline",op="same_y",entities=["a","ref"])]
    for lid in ["hue_graph","fine_position"]:
        at={"ref":attrs(5,0),"p":attrs(0,0),"q":attrs(4,0),"r":attrs(2,4)}
        for n,x,y in [("a",2,0),("b",3,2),("c",1,2)]:
            at[n]=attrs(x,y if lid=="hue_graph" else ["add",y,["div",v(n),4]],
                ["if",bit(n),"red","green"] if lid=="hue_graph" else "blue")
        claims=([dict(id="hue_implies_equal_membership",probe="equal_hue_ab",task="equal_ab",answer=True)]
            if lid=="hue_graph" else [dict(id="baseline_implies_absent",probe="a_on_baseline",task="on_a",answer=False)])
        s["layouts"].append(dict(id=lid,label="Hue graph" if lid=="hue_graph" else "Fine-position graph",
            attrs=at,visual=probes,sequential=sequential(probes,ac),access=ac,
            redundancy=[dict(id="shape_"+n,entity=n,expr=v(n)) for n in names],claims=claims,epsilon=1))
    return s


def diamond_proofs():
    phase=v("phase"); route=v("route")
    started=["lt",0,phase]; complete=["eq",phase,2]
    left=["and",started,["eq",route,0]]; right=["and",started,["eq",route,1]]
    end=["if",["eq",phase,0],"s",["if",complete,"t",["if",["eq",route,0],"x","y"]]]
    es=[entity("s","s"),entity("x","x"),entity("y","y"),entity("t","t"),
        entity("sx",left,"edge",["s","x"],"s to x"),entity("sy",right,"edge",["s","y"],"s to y"),
        entity("xt",["and",complete,["eq",route,0]],"edge",["x","t"],"x to t"),
        entity("yt",["and",complete,["eq",route,1]],"edge",["y","t"],"y to t"),
        entity("token",end,"token",label="Proof endpoint"),
        entity("route",["if",started,route,-1],"token",label="Proof branch"),
        entity("phase",phase,"token",label="Proof length")]
    s=base("world3_diamond_proofs","Diamond proofs and their prefixes",
           "Five path-prefix states retain two distinct complete proofs with the same endpoints.",
           [dict(name="phase",domain=[0,1,2]),dict(name="route",domain=[0,1])],es)
    s["constraint"]=["or",started,["eq",route,0]]
    s["tasks"]=[dict(id="endpoint",label="Endpoint",expr=end),dict(id="complete",label="Complete proof",expr=complete),
        dict(id="branch",label="Intermediate branch (-1 for empty)",expr=["if",started,route,-1]),
        dict(id="left_proof",label="Complete left proof",expr=["and",complete,["eq",route,0]]),
        dict(id="right_proof",label="Complete right proof",expr=["and",complete,["eq",route,1]]),
        dict(id="length",label="Path length",expr=phase)]
    s["witnesses"]=[dict(id="prefix_left",label="Prefix s→x",kind="path",when=left,value=["list","s","x"],incidence=["s","sx","x"]),
        dict(id="prefix_right",label="Prefix s→y",kind="path",when=right,value=["list","s","y"],incidence=["s","sy","y"]),
        dict(id="proof_left",label="Proof s→x→t",kind="proof",when=["and",complete,["eq",route,0]],
             value=["list","s","x","t"],incidence=["s","sx","x","xt","t"]),
        dict(id="proof_right",label="Proof s→y→t",kind="proof",when=["and",complete,["eq",route,1]],
             value=["list","s","y","t"],incidence=["s","sy","y","yt","t"])]
    s["actions"]=[dict(id="begin_left",label="Begin via x",guard=["eq",phase,0],updates={"phase":1,"route":0},witnesses=["prefix_left"]),
        dict(id="begin_right",label="Begin via y",guard=["eq",phase,0],updates={"phase":1,"route":1},witnesses=["prefix_right"]),
        dict(id="extend",label="Extend to t",guard=["eq",phase,1],updates={"phase":2},witnesses=["proof_left","proof_right"]),
        dict(id="undo",label="Undo final step",guard=started,updates={"phase":["sub",phase,1],"route":["if",["eq",phase,1],0,route]},witnesses=[]),
        dict(id="switch",label="Switch proof branch",guard=started,updates={"route":["sub",1,route]},witnesses=["prefix_left","prefix_right"]),
        dict(id="reset",label="Return to empty proof",guard=started,updates={"phase":0,"route":0},witnesses=[])]
    s["laws"]=[dict(id="length_bounds",expr=["and",["le",0,phase],["le",phase,2]]),
        dict(id="empty_has_no_branch",expr=["or",started,["eq",route,0]])]
    s["summary"]=[phase,end]
    names=[e["id"] for e in es]
    ac=chain_access(names,["route","phase","token"])
    probes=scalar_probes(names)+[dict(id="endpoint_at_t_x",op="same_x",entities=["token","t"]),
        dict(id="same_branch_hue",op="same_hue",entities=["sx","sy"])]
    for lid in ["proof_diagram","proof_outline"]:
        at={"s":attrs(0,2),"x":attrs(2,0),"y":attrs(2,4),"t":attrs(4,2),
            "sx":attrs(1,1),"sy":attrs(1,3),"xt":attrs(3,1),"yt":attrs(3,3)}
        conditions={"sx":left,"sy":right,"xt":["and",complete,["eq",route,0]],"yt":["and",complete,["eq",route,1]]}
        if lid=="proof_diagram":
            for n,cond in conditions.items():
                at[n]["hue"]=["if",cond,"red","green"]
            at["token"]=attrs(["mul",2,phase],["if",["eq",phase,1],["mul",4,route],2],"amber")
            at["route"]=attrs(5,0,["if",["eq",route,0],"red","green"])
        else:
            at["token"]=attrs(5,2,"amber")
            at["route"]=attrs(5,0,number=["if",started,route,-1])
        at["phase"]=attrs(5,4,number=phase)
        s["layouts"].append(dict(id=lid,label="Witness diagram" if lid=="proof_diagram" else "Proof outline",
            attrs=at,visual=probes,sequential=sequential(probes,ac),access=ac,
            redundancy=[dict(id="branch_shape",entity="route",expr=["if",started,["add",route,1],0])],
            claims=[],epsilon=2))
    return s


def main():
    out=ROOT/"worlds"; out.mkdir(exist_ok=True)
    for spec in [boolean_lattice(),triangle_graph(),diamond_proofs()]:
        (out/(spec["id"]+".json")).write_text(json.dumps(spec,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"generated":3}))


if __name__=="__main__":
    main()
