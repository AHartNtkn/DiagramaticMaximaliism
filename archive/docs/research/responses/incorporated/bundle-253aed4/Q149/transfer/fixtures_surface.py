#!/usr/bin/env python3
"""Native surface fixtures only; no global selection decisions are made here."""
from __future__ import annotations

import argparse
import copy
import json
import math
from pathlib import Path

import sympy as S

from plane_engine import (T,add,at,cross,dec_path,edge,ekey,enc_path,enc_v,
                          incidence,rat,scale,sub,vec)


def source(normals,triangles,positions,name):
    return {"name":name,"normals":[enc_v(vec(n)) for n in normals],
            "triangles":[list(f) for f in triangles],"positions":positions,
            "fixed_edges":{},"fixed_vertices":{}}


def linear_path(a,b):
    return enc_path([(S.Rational(0),S.Rational(1),
                      add(scale(1-T,vec(a)),scale(T,vec(b))))])


def prescribe_polygon(src,cycle,vectors):
    for a,b in zip(cycle,cycle[1:]+cycle[:1]):
        va,vb = vectors[a],vectors[b]
        if a > b:
            va,vb = vb,va
        src["fixed_edges"][ekey(a,b)] = linear_path(va,vb)


def square_loop_path(turns):
    if turns == 0:
        return linear_path([1,0,0],[1,0,0])
    square = [(1,0,0),(0,1,0),(-1,0,0),(0,-1,0)]
    if turns < 0:
        square = [square[0],square[3],square[2],square[1]]
    nodes = square*abs(turns)+[square[0]]
    count = len(nodes)-1
    parts = []
    for i,(v,w) in enumerate(zip(nodes,nodes[1:])):
        a,b = S.Rational(i,count),S.Rational(i+1,count)
        t = (T-a)/(b-a)
        parts.append((a,b,add(scale(1-t,vec(v)),scale(t,vec(w)))))
    return enc_path(parts)


def prescribe_cycle_turns(src,cycle,k):
    for a,b in zip(cycle,cycle[1:]+cycle[:1]):
        src["fixed_edges"][ekey(a,b)] = square_loop_path(0)
    a,b = cycle[0],cycle[1]
    src["fixed_edges"][ekey(a,b)] = square_loop_path(k if a < b else -k)


def sphere(shift=0):
    pts = [(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)]
    fs = []
    for i in range(4):
        j = (i+1)%4
        fs += [(4,i,j),(5,j,i)]
    ns = [(x,y,z+shift) for x,y,z in pts]
    return source(ns,fs,pts,f"octahedron_shift_{shift}")


def disk(winding=0):
    pts = [(0,0),(1,0),(0,1),(-1,0),(0,-1)]
    fs = [(0,1,2),(0,2,3),(0,3,4),(0,4,1)]
    src = source([(0,0,1)]*5,fs,pts,f"disk_boundary_{winding}")
    if winding == 1:
        vs = {1:(1,0,0),2:(0,1,0),3:(-1,0,0),4:(0,-1,0)}
        prescribe_polygon(src,[1,2,3,4],vs)
    elif winding == 0:
        prescribe_polygon(src,[1,2,3,4],{i:(1,0,0) for i in range(1,5)})
    else:
        prescribe_cycle_turns(src,[1,2,3,4],winding)
    return src


def annulus(outer=1,inner=1):
    pts = [(2,0),(0,2),(-2,0),(0,-2),(1,0),(0,1),(-1,0),(0,-1)]
    fs = []
    for i in range(4):
        j=(i+1)%4
        fs += [(i,j,j+4),(i,j+4,i+4)]
    src = source([(0,0,1)]*8,fs,pts,f"annulus_outer_{outer}_inner_{inner}")
    directions = [(1,0,0),(0,1,0),(-1,0,0),(0,-1,0)]
    for ring,k in ((list(range(4)),outer),(list(range(4,8)),inner)):
        if k == 1:
            prescribe_polygon(src,ring,{i:directions[i%4] for i in ring})
        elif k == 0:
            prescribe_polygon(src,ring,{i:(1,0,0) for i in ring})
        else:
            prescribe_cycle_turns(src,ring,k)
    return src


def internal_ring(keep=True):
    """A disk cut into two sealed regions by a prescribed interior ring.

    With the ring kept, total charge is zero but regional charges are -1,+1.
    Releasing it permits the charges to cancel along formerly fixed edges.
    """
    src=annulus(0,1)
    src["positions"].append((0,0))
    src["normals"].append(["0","0","1"])
    src["triangles"].extend([[8,4+i,4+(i+1)%4] for i in range(4)])
    src["name"]="internal_ring_kept" if keep else "internal_ring_released"
    if not keep:
        for i in range(4):
            del src["fixed_edges"][ekey(4+i,4+(i+1)%4)]
    return src


def torus(m=1):
    c,s = [1,0,-1,0],[0,1,0,-1]
    ns = [(s[i],s[j],m+c[i]+c[j]) for i in range(4) for j in range(4)]
    pts = [(i,j) for i in range(4) for j in range(4)]
    idx = lambda i,j: (i%4)*4+j%4
    fs = []
    for i in range(4):
        for j in range(4):
            a,b,c0,d = idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)
            fs += [(a,b,c0),(a,c0,d)]
    return source(ns,fs,pts,f"native_torus_m_{m}")


def pants(outer=2,first=1,second=1):
    width,height = 6,4
    pts = [(i,j) for j in range(height+1) for i in range(width+1)]
    idx = lambda i,j:j*(width+1)+i
    fs = []
    holes = {(1,1),(4,1)}
    for j in range(height):
        for i in range(width):
            if (i,j) in holes:
                continue
            a,b,c,d = idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)
            fs += [(a,b,c),(a,c,d)]
    src = source([(0,0,1)]*len(pts),fs,pts,f"pants_{outer}_{first}_{second}")
    outer_cycle = ([idx(i,0) for i in range(width)]
                   +[idx(width,j) for j in range(height)]
                   +[idx(i,height) for i in range(width,0,-1)]
                   +[idx(0,j) for j in range(height,0,-1)])
    cycles = [outer_cycle]
    for i,j in sorted(holes):
        cycles.append([idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)])
    for cycle,k in zip(cycles,[outer,first,second]):
        prescribe_cycle_turns(src,cycle,k)
    src["boundary_cycles_ccw"] = cycles
    src["boundary_degrees_ccw"] = [outer,first,second]
    return src


def rotate(src):
    """Native orthogonal re-description (x,y,z) -> (y,-x,z)."""
    out = copy.deepcopy(src)
    out["name"] += "_rotated"
    turn = lambda v:(v[1],-v[0],v[2])
    out["normals"] = [enc_v(turn(vec(v))) for v in src["normals"]]
    out["fixed_vertices"] = {k:enc_v(turn(vec(v)))
                             for k,v in src.get("fixed_vertices",{}).items()}
    out["fixed_edges"] = {e:enc_path([(a,b,turn(v)) for a,b,v in dec_path(p)])
                          for e,p in src.get("fixed_edges",{}).items()}
    out["coordinate_rotation"] = [[0,1,0],[-1,0,0],[0,0,1]]
    return out


def refine(src):
    """One exact midpoint subdivision, including prescribed edge polynomials."""
    out = copy.deepcopy(src)
    ns = [vec(v) for v in src["normals"]]
    positions = [list(p) for p in src.get("positions",range(len(ns)))]
    middle = {}
    for f in src["triangles"]:
        for a,b in zip(f,f[1:]+f[:1]):
            key=ekey(a,b)
            if key not in middle:
                middle[key]=len(ns)
                ns.append(scale(S.Rational(1,2),add(ns[a],ns[b])))
                positions.append([(float(x)+float(y))/2 for x,y in zip(positions[a],positions[b])])
    fs=[]
    for a,b,c in src["triangles"]:
        ab,bc,ca=middle[ekey(a,b)],middle[ekey(b,c)],middle[ekey(c,a)]
        fs.extend([(a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)])
    fixed={}
    for key,path in src.get("fixed_edges",{}).items():
        i,j=edge(key)
        m=middle[key]
        pieces=dec_path(path)
        # New canonical i->m follows t in [0,1/2].  New j->m follows
        # original t in [1,1/2], since every old index is smaller than m.
        for u,lo,hi in ((i,S.Rational(0),S.Rational(1,2)),
                        (j,S.Rational(1),S.Rational(1,2))):
            parts=[]
            for a,b,v in pieces:
                left,right=max(a,min(lo,hi)),min(b,max(lo,hi))
                if left>=right:
                    continue
                aa,bb=(left-lo)/(hi-lo),(right-lo)/(hi-lo)
                aa,bb=min(aa,bb),max(aa,bb)
                parts.append((aa,bb,tuple(S.expand(x.subs(T,lo+(hi-lo)*T)) for x in v)))
            fixed[ekey(u,m)]=enc_path(sorted(parts,key=lambda p:p[0]))
    out.update(name=src["name"]+"_refined",normals=[enc_v(v) for v in ns],
               triangles=[list(f) for f in fs],positions=positions,fixed_edges=fixed)
    return out


def make_all():
    cases = [sphere(0),sphere(2),disk(0),disk(1),annulus(1,1),annulus(1,0),
             pants(2,1,1),pants(1,1,1),torus(1),torus(3),rotate(torus(1)),
             refine(annulus(1,1)),internal_ring(True),internal_ring(False)]
    return {x["name"]:x for x in cases}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",nargs="?",default="generated_surfaces")
    choice=parser.add_mutually_exclusive_group()
    choice.add_argument("--disk",type=int,metavar="WINDING")
    choice.add_argument("--annulus",type=int,nargs=2,metavar=("OUTER","INNER"))
    choice.add_argument("--torus",type=int,metavar="M")
    parser.add_argument("--subdivisions",type=int,default=0)
    args=parser.parse_args()
    if args.subdivisions<0:
        raise ValueError("The number of subdivisions must be nonnegative")
    if args.disk is not None:
        cases=[disk(args.disk)]
    elif args.annulus is not None:
        cases=[annulus(*args.annulus)]
    elif args.torus is not None:
        cases=[torus(args.torus)]
    else:
        cases=list(make_all().values())
    dest=Path(args.destination)
    dest.mkdir(parents=True,exist_ok=True)
    for src in cases:
        for _ in range(args.subdivisions):
            src=refine(src)
        path=dest/f"{src['name']}.source.json"
        path.write_text(json.dumps(src,indent=2)+"\n")
        print(json.dumps({"source":str(path),"vertices":len(src["normals"]),
                          "triangles":len(src["triangles"])}))


if __name__=="__main__":
    main()

