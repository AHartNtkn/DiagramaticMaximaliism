#!/usr/bin/env python3
"""Tag-free finite structural discovery and law-absorbing scene synthesis.

Only the documented finite tables and formal tasks are inputs.  All choices
below depend on normalized finite data, never on identifiers or theory names.
"""
from __future__ import annotations

import argparse
import itertools as it
import json
from functools import lru_cache
from pathlib import Path

from core import normalize
from structural import discover
from carriers import decode, generate_codes, ledger, bind_input_obligations
from geometry import render_svg
from evaluate import measure, compare_quality, OBSERVATIONS


def node(key, x, y):
    return {"key": list(key), "x": int(x), "y": int(y)}


def cell(key, x, y, value):
    return dict(node(key, x, y), value=value)


def edge(a, b, directed=False):
    return {"a": list(a), "b": list(b), "directed": directed}


def empty_geometry():
    return {"nodes": [], "cells": [], "edges": [], "regions": [], "panes": []}


def pane(g, key, nodes=(), cells=()):
    g["panes"].append({"key": list(key), "nodes": [list(n["key"]) for n in nodes],
                       "cells": [list(c["key"]) for c in cells]})
    g["nodes"].extend(nodes)
    g["cells"].extend(cells)


def matrix(g, prefix, dimensions, values, y, x=80, dx=40, dy=40):
    """One semantic pane: first argument is row; remaining tuple is column."""
    sites = []
    for args in it.product(*(range(n) for n in dimensions)):
        row = args[0] if args else 0
        column = 0
        for a, base in zip(args[1:], dimensions[1:]):
            column = column * base + a
        sites.append(cell([*prefix, *args], x + dx * column, y + dy * row, values[args]))
    pane(g, prefix, cells=sites)
    return y + dy * (dimensions[0] if dimensions else 1) + 100


def add_region(g, key, tiles):
    g["regions"].append({"key": list(key), "tiles": tiles, "members": []})


def complete_regions(g):
    for region in g["regions"]:
        region["members"] = [p["key"] for p in g["nodes"] + g["cells"]
                             if any(a <= p["x"] <= c and b <= p["y"] <= d
                                    for a, b, c, d in region["tiles"])]
    return g


@lru_cache(None)
def convex_layout(n, edges):
    """Exhaustive optimum over vertex orders on the prescribed parabola."""
    disjoint = [(a,b,c,d) for i,(a,b) in enumerate(edges) for c,d in edges[i+1:]
                if len({a,b,c,d}) == 4]
    best = None
    for order in it.permutations(range(n)):
        rank = {v:i for i,v in enumerate(order)}
        count = 0
        for a,b,c,d in disjoint:
            low,high = sorted((rank[a],rank[b]))
            count += (low < rank[c] < high) != (low < rank[d] < high)
        candidate = (count, order)
        if best is None or candidate < best:
            best = candidate
    return best


def build_geometry(kind, code):
    """Realize exactly the native carrier, with no independent verdict marks."""
    g = empty_geometry()
    decoded = decode(kind, code)
    operations = {o["symbol"]:o for o in decoded["operations"]}
    y = 80
    if kind in ("raw_table", "symmetric_table"):
        for o in code["ops"]:
            table = {tuple(t["args"]):t["value"] for t in operations[o["symbol"]]["table"]}
            y = matrix(g, ["op",o["symbol"]], [code["n"]]*o["arity"], table, y)
    elif kind == "latin_table":
        oi,n = code["operation"],code["n"]
        table = {tuple(t["args"]):t["value"] for t in operations[oi]["table"]}
        matrix(g,["op",oi],[n,n],table,y)
    elif kind == "product_grid":
        s,n = code["sort"],code["n"]
        nodes = [node(["element",s,e],100+60*a,100+60*b)
                 for e,(a,b) in enumerate(code["coordinates"])]
        pane(g,["coordinates"],nodes=nodes)
        for dim,size in enumerate(code["dimensions"]):
            for a in range(size):
                selected = [p for e,p in enumerate(nodes) if code["coordinates"][e][dim] == a]
                add_region(g,["fibre",dim,a],[[min(p["x"] for p in selected)-12,
                    min(p["y"] for p in selected)-12,max(p["x"] for p in selected)+12,
                    max(p["y"] for p in selected)+12]])
        y = 180+60*code["dimensions"][1]
        for fi,size in enumerate(code["dimensions"]):
            for o in code["ops"]:
                values = {tuple(t["args"]):t["value"] for t in o["factors"][fi]}
                y = matrix(g,["factor",fi,o["symbol"]],[size]*o["arity"],values,y)
    elif kind == "fiber_bundle":
        s,n,k = code["sort"],code["n"],len(code["blocks"])
        nodes = []
        for c,block in enumerate(code["blocks"]):
            nodes.append(node(["class",c],100+140*c,50))
            for i,e in enumerate(block):
                nodes.append(node(["element",s,e],100+140*c,100+35*i))
                g["edges"].append(edge(["class",c],["element",s,e]))
            add_region(g,["fibre",c],[[84+140*c,86,116+140*c,114+35*(len(block)-1)]])
        for j,o in enumerate(code["ops"]):
            for i,t in enumerate(operations[o["symbol"]]["table"]):
                key = ["application",o["symbol"],*t["args"]]
                nodes.append(node(key,100+140*k+180*j,100+32*i))
                g["edges"].append(edge(key,["element",s,t["value"]]))
        pane(g,["fibres"],nodes=nodes)
        y = max(p["y"] for p in nodes)+120
        for o in code["ops"]:
            y = matrix(g,["q",o["symbol"]],[k]*o["arity"],
                       {tuple(t["args"]):t["value"] for t in o["quotient"]},y)
            y = matrix(g,["res",o["symbol"]],[n]*o["arity"],
                       {tuple(t["args"]):t["index"] for t in o["residuals"]},y)
    elif kind == "translation_matching":
        oi,n = code["operation"],code["n"]
        table = {tuple(t["args"]):t["value"] for t in operations[oi]["table"]}
        for a in range(n):
            nodes = [node(["L",a,stage,x],80+220*a+60*stage,80+28*x)
                     for stage in range(2) for x in range(n)]
            pane(g,["translation",a],nodes=nodes)
            for x in range(n):
                g["edges"].append(edge(["L",a,0,x],["L",a,1,table[a,x]],True))
        for a in range(n):
            for b in range(n):
                nodes = [node(["C",a,b,stage,x],80+220*b+60*stage,
                              300+a*(28*n+100)+28*x)
                         for stage in range(3) for x in range(n)]
                pane(g,["compose",a,b],nodes=nodes)
                for x in range(n):
                    g["edges"].extend((
                        edge(["C",a,b,0,x],["C",a,b,1,table[b,x]],True),
                        edge(["C",a,b,1,x],["C",a,b,2,table[a,x]],True),
                        edge(["C",a,b,0,x],["C",a,b,2,table[table[a,b],x]],True)))
    elif kind in ("order_hasse","order_regions"):
        k = len(code["classes"])
        if kind == "order_hasse":
            heights = code["heights"]
            top = max(heights)
            levels = {h:[i for i,z in enumerate(heights) if z==h] for h in set(heights)}
            nodes = [node(["class",c],80+100*levels[h].index(c),80+80*(top-h))
                     for c,h in enumerate(heights)]
            pane(g,["order"],nodes=nodes)
            g["edges"] = [edge(["class",a],["class",b],True) for a,b in code["edges"]]
            y = max(p["y"] for p in nodes)+110
        else:
            nodes = [node(["site",i],60+40*i,80) for i in range(code["site_count"])]
            pane(g,["sites"],nodes=nodes)
            for c,mask in enumerate(code["masks"]):
                w=5+len(mask)
                add_region(g,["downset",c],[[60+40*i-w,80-w,60+40*i+w,80+w] for i in mask])
            y = 200
        class_of = {p:c for c,block in enumerate(code["classes"]) for p in block}
        anchors = [cell(["class_of",p],80+45*p,y,class_of[p]) for p in sorted(class_of)]
        pane(g,["anchors"],cells=anchors)
        values = {(u,c):c in generators for u,generators in enumerate(code["generators"])
                  for c in range(k)}
        matrix(g,["generator"],[len(code["generators"]),k],values,y+110)
        g["panes"][-1]["key"]=["generators"]
    elif kind == "simple_graph":
        _,order = convex_layout(code["n"],tuple(tuple(e) for e in code["edges"]))
        nodes = [node(["vertex",v],60+45*r,60+6*r*r) for r,v in enumerate(order)]
        pane(g,["graph"],nodes=nodes)
        g["edges"]=[edge(["vertex",a],["vertex",b]) for a,b in code["edges"]]
    elif kind == "cut_panel":
        n,d = code["n"],len(code["bits"][0])
        cells = [cell(["bit",v,j],80+50*j,80+40*v,b)
                 for v,row in enumerate(code["bits"]) for j,b in enumerate(row)]
        pane(g,["bits"],cells=cells)
        nodes = [node(["vertex",v],140+50*d,80+40*v) for v in range(n)]
        pane(g,["states"],nodes=nodes)
        for j in range(d):
            selected=[p for v,p in enumerate(nodes) if code["bits"][v][j]==0]
            w=5+len(selected)
            add_region(g,["cut",j],[[p["x"]-w,p["y"]-w,p["x"]+w,p["y"]+w]
                                   for p in selected])
    elif kind == "symmetric_distance":
        ds=decoded["distances"]
        matrix(g,["distance"],[code["n"]]*2,
               {(a,b):ds[a][b] for a in range(code["n"]) for b in range(code["n"])},80)
    elif kind == "raw_matrix":
        matrix(g,["relation",code["relation"]],[code["rows"],code["columns"]],
               {(a,b):code["values"][a][b] for a in range(code["rows"])
                for b in range(code["columns"])},80)
    elif kind == "sign_rail":
        pane(g,["rail"],cells=[cell(["flag",i],80+55*i,80 if value else 140,value)
                              for i,value in enumerate(code["values"])])
    else:
        raise ValueError("unknown carrier " + kind)
    return complete_regions(g)


def make_scenes(S,D):
    result=[]
    for record in generate_codes(S,D):
        kind,code=record["substrate"],record["code"]
        scene={"id":len(result),**record,"geometry":build_geometry(kind,code),
               "ledger":ledger(kind,code)}
        result.append(bind_input_obligations(S,D,scene))
    return result


def synthesize(raw):
    S,maps,tasks=normalize(raw)
    D=discover(S)
    scenes=make_scenes(S,D)
    quality=measure(S,tasks,scenes)
    return {"normalized":S,"maps":maps,"tasks":tasks,"structural":D,
            "scenes":scenes,"observations":OBSERVATIONS,"quality":quality,
            "comparisons":compare_quality(quality,len(tasks))}


def write_outputs(bundle,destination):
    path=Path(destination)
    path.mkdir(parents=True,exist_ok=True)
    (path/"bundle.json").write_text(json.dumps(bundle,indent=2,ensure_ascii=False)+"\n")
    for scene in bundle["scenes"]:
        stem=f'{scene["id"]:02d}-{scene["substrate"]}'
        (path/(stem+".json")).write_text(json.dumps(scene,indent=2,ensure_ascii=False)+"\n")
        (path/(stem+".svg")).write_text(render_svg(scene,bundle["maps"],bundle["normalized"]))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    bundle=synthesize(json.loads(args.input.read_text()))
    write_outputs(bundle,args.output)
    print(json.dumps({"output":str(args.output),"scenes":len(bundle["scenes"]),
                      "qualifying":sum(s["ledger"]["qualifies"] for s in bundle["scenes"])}))


if __name__=="__main__":
    main()
