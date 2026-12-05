#!/usr/bin/env python3
"""Post-trial exact SVG check independent of the method's geometry/reader code.

This checker was written after the native commitment. It is verification,
not a proposer resource. It reads visible owner labels, calibration, primitive
coordinates, and the printed reader. It supports the common-intersection
dimension readers actually submitted in this trial and refuses others.

Every nonempty bounded intersection of closed polygon/segment/point unions
has a vertex drawn from input vertices or segment crossings. A positive
dimensional intersection has an elementary input-edge interval, obtained by
splitting at every crossing. A two-dimensional intersection has an adjacent
open side of one such interval. Exact rational membership tests check these
finite witnesses; no native answer enters the geometric computation.
"""
from __future__ import annotations
import argparse
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET


def add(a,b):return a[0]+b[0],a[1]+b[1]
def sub(a,b):return a[0]-b[0],a[1]-b[1]
def scale(t,a):return t*a[0],t*a[1]
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def midpoint(a,b):return scale(F(1,2),add(a,b))


def on_segment(p,a,b):
    return cross(sub(p,a),sub(b,a))==0 and all(min(a[k],b[k])<=p[k]<=max(a[k],b[k]) for k in (0,1))


def edges(piece):
    if len(piece)==1:return []
    if len(piece)==2:return [(piece[0],piece[1])] if piece[0]!=piece[1] else []
    return list(zip(piece,piece[1:]+piece[:1]))


def membership(p,piece,strict=False):
    if len(piece)==1:return False if strict else p==piece[0]
    if len(piece)==2:return False if strict else on_segment(p,*piece)
    boundary=any(on_segment(p,a,b) for a,b in edges(piece))
    if boundary:return not strict
    winding=0
    for a,b in edges(piece):
        side=cross(sub(b,a),sub(p,a))
        if a[1]<=p[1]<b[1] and side>0:winding+=1
        elif b[1]<=p[1]<a[1] and side<0:winding-=1
    return winding!=0


def region_membership(p,region,strict=False):return any(membership(p,piece,strict) for piece in region)


def crossing(a,b,c,d):
    u,v=sub(b,a),sub(d,c);den=cross(u,v)
    if den:
        t=cross(sub(c,a),v)/den;s=cross(sub(c,a),u)/den
        return {add(a,scale(t,u))} if 0<=t<=1 and 0<=s<=1 else set()
    if cross(sub(c,a),u):return set()
    return {p for p in (a,b,c,d) if on_segment(p,a,b) and on_segment(p,c,d)}


def decode_svg(path):
    root=ET.fromstring(Path(path).read_text())
    maps=[e for e in root.iter() if e.get('class')=='coordinate-map']
    assert len(maps)==1
    match=re.fullmatch(r'X = ([1-9][0-9]*)\*x \+ (-?[0-9]+); Y = -([1-9][0-9]*)\*y \+ (-?[0-9]+)', ''.join(maps[0].itertext()))
    assert match is not None
    sx,tx,sy,ty=map(int,match.groups());assert sx==sy
    def xy(x,y):return (F(x)-tx)/sx,(ty-F(y))/sy
    regions={}
    for group in root:
        if group.get('class')!='mark':continue
        assert not group.get('transform')
        labels=[e for e in group if e.get('class')=='owner-label'];assert len(labels)==1
        owner=''.join(labels[0].itertext());pieces=regions.setdefault(owner,[])
        for e in group:
            kind=e.get('class');assert not e.get('transform')
            if kind=='glyph-point':pieces.append((xy(e.get('cx'),e.get('cy')),))
            elif kind=='glyph-segment':pieces.append((xy(e.get('x1'),e.get('y1')),xy(e.get('x2'),e.get('y2'))))
            elif kind=='glyph-rect':
                x,y,w,h=(F(e.get(k)) for k in ('x','y','width','height'))
                assert w>=0 and h>=0
                pieces.append((xy(x,y),xy(x+w,y),xy(x+w,y+h),xy(x,y+h)))
            elif kind=='glyph-polygon':pieces.append(tuple(xy(*token.split(',')) for token in e.get('points').split()))
    programs=[e for e in root.iter() if e.get('class')=='reader-program'];assert len(programs)==1
    reader=json.loads(''.join(programs[0].itertext()))
    return regions,reader


def common_dimension(regions):
    if not regions:raise ValueError('This checker is for nonempty native selections')
    if any(not r for r in regions):return {'dimension':-1,'witness':None}
    pieces=[p for r in regions for p in r]
    all_edges=[e for p in pieces for e in edges(p)]
    vertices={v for p in pieces for v in p}
    for (a,b),(c,d) in combinations(all_edges,2):vertices.update(crossing(a,b,c,d))
    valid=[p for p in sorted(vertices) if all(region_membership(p,r) for r in regions)]
    if not valid:return {'dimension':-1,'witness':None}
    one_dimensional=None
    for a,b in all_edges:
        cuts=sorted(p for p in vertices if on_segment(p,a,b))
        for left,right in zip(cuts,cuts[1:]):
            if left==right:continue
            middle=midpoint(left,right)
            if not all(region_membership(middle,r) for r in regions):continue
            one_dimensional=(left,right)
            direction=sub(right,left);normal=(-direction[1],direction[0])
            distances=[F(1)]
            for c,d in all_edges:
                den=cross(normal,sub(d,c))
                if den:
                    t=cross(sub(c,middle),sub(d,c))/den
                    if t:distances.append(abs(t)/2)
            epsilon=min(distances)
            for sign in (-1,1):
                probe=add(middle,scale(sign*epsilon,normal))
                if all(region_membership(probe,r,strict=True) for r in regions):
                    return {'dimension':2,'witness':probe,'edge_witness':(left,right)}
    if one_dimensional:return {'dimension':1,'witness':midpoint(*one_dimensional),'edge_witness':one_dimensional}
    return {'dimension':0,'witness':valid[0]}


def reader_value(reader,dimension):
    if not isinstance(reader,list) or len(reader)!=3 or reader[1]!=['dimension',['common','selected']]:
        raise ValueError('Unsupported independently checked reader; no success is claimed')
    op,_,threshold=reader
    if type(threshold) is not int:raise ValueError('Noninteger dimension threshold')
    if op=='ge':return dimension>=threshold
    if op=='gt':return dimension>threshold
    if op=='eq':return dimension==threshold
    if op=='le':return dimension<=threshold
    if op=='lt':return dimension<threshold
    raise ValueError('Unsupported dimension comparison')


def check(svg_path,native_facts):
    regions,reader=decode_svg(svg_path)
    answers=[]
    for fact in native_facts:
        result=common_dimension([regions[name] for name in fact['query']])
        answer=reader_value(reader,result['dimension'])
        answers.append({'query':fact['query'],'independent_geometry':result,'visual_answer':answer,'native_answer':fact['answer'],'agrees':answer==fact['answer']})
    return {'svg':str(svg_path),'method_geometry_imported':False,'method_native_imported':False,
            'reader':reader,'all_queries_agree':all(a['agrees'] for a in answers),'query_count':len(answers),'answers':answers}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('svg',type=Path)
    parser.add_argument('native_checks',type=Path);parser.add_argument('--changed',action='store_true');parser.add_argument('--out',type=Path)
    args=parser.parse_args();facts=json.loads(args.native_checks.read_text())['public_packets'][int(args.changed)]['facts']
    result=check(args.svg,facts);encoded=json.dumps(result,indent=2,default=str)+'\n'
    if args.out:args.out.write_text(encoded)
    print(encoded,end='')
