#!/usr/bin/env python3
"""Finite-table structural routing, exact scene generation, and probe comparison."""
from __future__ import annotations
import argparse
import copy
import html
import itertools as it
import json
import math
from pathlib import Path
from functools import lru_cache

from core import normalize, evaluate_tasks
from structural import discover

ROOT = Path(__file__).resolve().parent

def cart(sizes):
    return it.product(*(range(n) for n in sizes))

def node(key, x, y):
    return {"key": list(key), "x": int(x), "y": int(y)}

def cell(key, x, y, value):
    return dict(node(key, x, y), value=value)

def edge(a, b):
    return {"a": list(a), "b": list(b)}

def geometry():
    return {"nodes": [], "edges": [], "cells": []}

def orient(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def geometry_cost(g):
    points = {tuple(x['key']):(x['x'],x['y']) for x in g['nodes']}
    lines = [(tuple(e['a']),tuple(e['b'])) for e in g['edges']]
    crossings = 0
    for i,(a,b) in enumerate(lines):
        for c,d in lines[i+1:]:
            if len({a,b,c,d}) < 4:
                continue
            p,q,r,s = points[a],points[b],points[c],points[d]
            if orient(p,q,r)*orient(p,q,s)<0 and orient(r,s,p)*orient(r,s,q)<0:
                crossings += 1
    incidents = 0
    for a,b in lines:
        p,q=points[a],points[b]
        for k,r in points.items():
            if k in (a,b):
                continue
            if orient(p,q,r)==0 and min(p[0],q[0])<=r[0]<=max(p[0],q[0]) and min(p[1],q[1])<=r[1]<=max(p[1],q[1]):
                incidents += 1
    places=[(x['x'],x['y']) for x in g['nodes']+g['cells']]
    coincidences=sum(places[i]==places[j] for i in range(len(places)) for j in range(i))
    return dict(marks=len(g['nodes'])+len(g['edges'])+len(g['cells']),cells=len(g['cells']),crossings=crossings,node_edge_incidents=incidents,coincidences=coincidences)

@lru_cache(None)
def bipartite_layout(n, m, tuples):
    neighbors=[set() for _ in range(n)]
    for p,q in tuples:
        neighbors[p].add(q)
    best=None
    rows=list(it.permutations(range(n)))
    for right in it.permutations(range(m)):
        rp={v:i for i,v in enumerate(right)}
        w=[[sum(rp[a]>rp[b] for a in neighbors[i] for b in neighbors[j]) for j in range(n)] for i in range(n)]
        for left in rows:
            count=sum(w[left[i]][left[j]] for i in range(n) for j in range(i+1,n))
            candidate=(count,left,right)
            if best is None or candidate<best:
                best=candidate
    return best

@lru_cache(None)
def convex_layout(n, edges):
    best=None
    disjoint=[(a,b,c,d) for i,(a,b) in enumerate(edges) for c,d in edges[i+1:] if len({a,b,c,d})==4]
    for order in it.permutations(range(n)):
        rank={v:i for i,v in enumerate(order)}
        count=0
        for a,b,c,d in disjoint:
            lo,hi=sorted((rank[a],rank[b]))
            count+=(lo<rank[c]<hi)!=(lo<rank[d]<hi)
        candidate=(count,order)
        if best is None or candidate<best:
            best=candidate
    return best

def operation_cells(op_index, op, sizes, prefix, xoff=0, yoff=0):
    table={tuple(t['args']):t['value'] for t in op['table']}
    dims=[sizes[s] for s in op['inputs']]
    result=[]
    for args in cart(dims):
        row=args[0] if args else 0
        col=0
        for val,base in zip(args[1:],dims[1:]):
            col=col*base+val
        result.append(cell([*prefix,op_index,*args],60+xoff+24*col,60+yoff+24*row,table.get(args)))
    return result,24*(dims[0] if dims else 1)+80

def quotient_cells(q, factor=None, xoff=0, yoff=0):
    cells=[]
    offset=yoff
    k=len(q['blocks'])
    for qo in q['quotients']:
        arity=qo['inputs']
        fake={'inputs':[0]*arity,'table':qo['table']}
        prefix=['quotient'] if factor is None else ['factor',factor]
        new,height=operation_cells(qo['operation'],fake,[k],prefix,xoff,offset)
        cells.extend(new)
        offset+=height
    return cells

def make_scenes(S,D):
    scenes=[]
    def add(substrate,focus,data,g):
        scenes.append(dict(id=len(scenes),substrate=substrate,focus=focus,data=data,geometry=g))
    for ai,a in enumerate(D['algebras']):
        s=a['sort']; n=S['sizes'][s]
        focus={'sorts':[s],'relations':[],'operations':a['operations']}
        g=geometry(); off=0
        for oi in a['operations']:
            cs,height=operation_cells(oi,S['operations'][oi],S['sizes'],['op'],yoff=off)
            g['cells']+=cs;off+=height
        add('operation_table',focus,{'sort':s,'operations':a['operations'],'tables':[S['operations'][i]['table'] for i in a['operations']]},g)
        for pi,p in enumerate(a['products']):
            factors=[a['congruences'][p['left']],a['congruences'][p['right']]]
            g=geometry()
            for x,(u,v) in enumerate(p['coordinates']):
                g['nodes'].append(node(['element',s,x],120+70*u,100+70*v))
            base=80+70*len(factors[1]['blocks'])
            factor_x=0
            for fi,q in enumerate(factors):
                g['cells']+=quotient_cells(q,fi,xoff=factor_x,yoff=base)
                columns=max((len(q['blocks'])**max(0,qo['inputs']-1) for qo in q['quotients']),default=1)
                factor_x+=120+24*columns
            add('product_grid',focus,{'algebra':ai,'product':pi,'coordinates':p['coordinates'],'factors':factors},g)
        for ci,q in enumerate(a['congruences']):
            if not 1<len(q['blocks'])<n:
                continue
            g=geometry(); rank={x:i for i,x in enumerate(it.chain.from_iterable(q['blocks']))}
            for x in range(n):
                g['nodes'].append(node(['element',s,x],260,100+70*rank[x]))
            for c,block in enumerate(q['blocks']):
                cy=100+70*sum(rank[x] for x in block)//len(block)
                g['nodes'].append(node(['class',c],80,cy))
                for x in block:
                    g['edges'].append(edge(['class',c],['element',s,x]))
            for j,oi in enumerate(a['operations']):
                for k,t in enumerate(S['operations'][oi]['table']):
                    key=['application',oi,*t['args']]
                    g['nodes'].append(node(key,500+220*j,70+28*k))
                    g['edges'].append(edge(key,['element',s,t['value']]))
            g['cells']+=quotient_cells(q,xoff=900+220*len(a['operations']),yoff=40)
            add('quotient_fibres',focus,{'algebra':ai,'congruence':ci,'map':q['map'],'quotients':q['quotients'],'lifts':[S['operations'][i]['table'] for i in a['operations']]},g)
    graph_ids={g['relation'] for g in D['graphs']}
    for inc in D['incidences']:
        ri=inc['relation']
        if ri in graph_ids:
            continue
        r=S['relations'][ri];a,b=r['sorts'];n,m=S['sizes'][a],S['sizes'][b]
        focus={'sorts':sorted({a,b}),'relations':[ri],'operations':[]}
        data={'relation':ri,'rows':n,'columns':m,'tuples':r['tuples']}
        truth={tuple(t) for t in r['tuples']}
        g=geometry()
        g['cells']=[cell(['relation',ri,p,q],60+40*q,60+40*p,(p,q) in truth) for p in range(n) for q in range(m)]
        add('incidence_matrix',focus,data,g)
        minimum,left,right=bipartite_layout(n,m,tuple(sorted(truth)))
        g=geometry()
        g['nodes']=[node(['row',p],80,60+35*i) for i,p in enumerate(left)]+[node(['column',q],360,60+35*i) for i,q in enumerate(right)]
        g['edges']=[edge(['row',p],['column',q]) for p,q in sorted(truth)]
        add('bipartite',focus,data,g)
        concepts=inc['concepts'];c=len(concepts)
        anchors=[]
        for p in range(n):
            options=[i for i,t in enumerate(concepts) if p in t['extent']]
            anchors.append(min(options,key=lambda i:len(concepts[i]['extent'])))
        columns=[next(i for i,t in enumerate(concepts) if t['extent']==e) for e in inc['attribute_extents']]
        data2={'relation':ri,'concepts':concepts,'covers':inc['covers'],'point_anchor':anchors,'column_anchor':columns}
        levels={k:[i for i,t in enumerate(concepts) if len(t['extent'])==k] for k in range(n+1)}
        g=geometry()
        center=120+60*(max(map(len,levels.values()))-1)
        for level,indices in levels.items():
            for j,i in enumerate(indices):
                g['nodes'].append(node(['concept',i],center+120*j-60*(len(indices)-1),70+80*(n-level)))
        g['edges']=[edge(['concept',i],['concept',j]) for i,j in inc['covers']]
        anchor_x=max(t['x'] for t in g['nodes'])+140
        g['cells']=[cell(['point_anchor',p],anchor_x+45*p,70,a) for p,a in enumerate(anchors)]+[cell(['column_anchor',q],anchor_x+45*q,140,a) for q,a in enumerate(columns)]
        add('concept_hasse',focus,data2,g)
    for graph in D['graphs']:
        ri=graph['relation'];s=S['relations'][ri]['sorts'][0];n=S['sizes'][s]
        focus={'sorts':[s],'relations':[ri],'operations':[]}
        minimum,order=convex_layout(n,tuple(tuple(e) for e in graph['edges']))
        g=geometry();g['nodes']=[node(['vertex',x],60+45*i,60+6*i*i) for i,x in enumerate(order)]
        g['edges']=[edge(['vertex',u],['vertex',v]) for u,v in graph['edges']]
        add('node_link',focus,{'relation':ri,'vertices':n,'edges':graph['edges'],'distances':graph['distances']},g)
        g=geometry()
        if graph['obstruction'] is None:
            coords=graph['coordinates']
            g['cells']=[cell(['bit',x,j],80+50*j,60+45*x,bit) for x,bits in enumerate(coords) for j,bit in enumerate(bits)]
            add('cut_panel',focus,{'relation':ri,'coordinates':coords,'cuts':graph['cuts']},g)
        else:
            ds=graph['distances']
            g['cells']=[cell(['distance',u,v],60+40*v,60+40*u,ds[u][v]) for u in range(n) for v in range(n)]
            add('distance_panel',focus,{'relation':ri,'distances':ds},g)
    return scenes

def measure(S,tasks,scenes):
    quality=[]
    for scene in scenes:
        f=scene['focus'];g=scene['geometry'];kind=scene['substrate'];d=scene['data']
        omitted=sum(math.prod(S['sizes'][s] for s in r['sorts']) for i,r in enumerate(S['relations']) if i not in f['relations'])
        omitted+=sum(math.prod(S['sizes'][s] for s in o['inputs']) for i,o in enumerate(S['operations']) if i not in f['operations'])
        q={'scene':scene['id'],'loss':{'collapsed_pairs':0,'omitted_entries':omitted},**geometry_cost(g),'layout_minimum':None,'tasks':evaluate_tasks(S,tasks,scene)}
        if kind=='bipartite':
            q['layout_minimum']=bipartite_layout(d['rows'],d['columns'],tuple(tuple(t) for t in d['tuples']))[0]
        elif kind=='node_link':
            q['layout_minimum']=convex_layout(d['vertices'],tuple(tuple(e) for e in d['edges']))[0]
        quality.append(q)
    return quality

def compare(quality,ntasks):
    result=[]
    for ti in range(ntasks):
        vectors=[]
        for q in quality:
            task=q['tasks'][ti]
            v=[q['loss']['collapsed_pairs'],q['loss']['omitted_entries'],task['cases'] if task['unsupported'] else 0,sum(task['costs'] or []),q['marks'],q['crossings'],q['node_edge_incidents'],q['coincidences']]
            vectors.append({'scene':q['scene'],'costs':v})
        dom=[];strong=[]
        for a in vectors:
            for b in vectors:
                if a['scene']==b['scene']:
                    continue
                if all(x<=y for x,y in zip(a['costs'],b['costs'])) and any(x<y for x,y in zip(a['costs'],b['costs'])):
                    dom.append([a['scene'],b['scene']])
                if all(x<y for x,y in zip(a['costs'],b['costs'])):
                    strong.append([a['scene'],b['scene']])
        dominated={b for a,b in dom}
        result.append({'task':ti,'frontier':[v['scene'] for v in vectors if v['scene'] not in dominated],'dominance':dom,'all_strict':strong,'vectors':vectors})
    return result

def synthesize(raw):
    S,maps,tasks=normalize(raw)
    D=discover(S)
    scenes=make_scenes(S,D)
    quality=measure(S,tasks,scenes)
    return {'normalized':S,'maps':maps,'tasks':tasks,'structural':D,'scenes':scenes,'observations':json.loads((ROOT/'observations.json').read_text()),'quality':quality,'comparisons':compare(quality,len(tasks))}

def label_key(key,bundle,scene):
    maps=bundle['maps'];S=bundle['normalized'];tag=key[0];d=scene['data']
    def elem(s,x):
        return maps['elements'][s][x]
    if tag in ('element','class','concept','vertex','row','column'):
        if tag=='element':return elem(key[1],key[2])
        if tag=='vertex':return elem(S['relations'][d['relation']]['sorts'][0],key[1])
        if tag=='row':return elem(S['relations'][d['relation']]['sorts'][0],key[1])
        if tag=='column':return elem(S['relations'][d['relation']]['sorts'][1],key[1])
        return ('Q' if tag=='class' else 'C')+str(key[1])
    if tag=='application':
        op=S['operations'][key[1]]
        return maps['operations'][key[1]]+'('+','.join(elem(s,x) for s,x in zip(op['inputs'],key[2:]))+')'
    return ':'.join(map(str,key))

def render_svg(scene,bundle):
    g=scene['geometry'];allpoints=g['nodes']+g['cells']
    width=max([p['x'] for p in allpoints]+[300])+180
    height=max([p['y'] for p in allpoints]+[150])+100
    esc=html.escape
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',f'<title>{esc(scene["substrate"])}</title>','<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6" fill="#64748b"/></marker></defs>',f'<rect width="{width}" height="{height}" fill="#fff"/>',f'<text x="20" y="25" font-family="sans-serif" font-size="16" fill="#0f172a">{esc(scene["substrate"])}</text>']
    points={tuple(n['key']):n for n in g['nodes']}
    arrows=scene['substrate'] in ('concept_hasse','quotient_fibres')
    for e in g['edges']:
        a,b=points[tuple(e['a'])],points[tuple(e['b'])]
        if arrows:
            mx=(a['x']+b['x'])/2;my=(a['y']+b['y'])/2
            parts.append(f'<path d="M {a["x"]},{a["y"]} L {mx},{my} L {b["x"]},{b["y"]}" fill="none" stroke="#94a3b8" stroke-width="1.5" marker-mid="url(#arrow)"><title>{esc(str(e))}</title></path>')
        else:
            parts.append(f'<line x1="{a["x"]}" y1="{a["y"]}" x2="{b["x"]}" y2="{b["y"]}" stroke="#94a3b8" stroke-width="1.5"><title>{esc(str(e))}</title></line>')
    for n in g['nodes']:
        label=label_key(n['key'],bundle,scene)
        radius=6 if n['key'][0]=='application' else 11
        parts.append(f'<circle cx="{n["x"]}" cy="{n["y"]}" r="{radius}" fill="#0f766e" stroke="#fff"><title>{esc(str(n["key"]))}</title></circle>')
        parts.append(f'<text x="{n["x"]+14}" y="{n["y"]+4}" font-family="monospace" font-size="10" fill="#0f172a">{esc(label)}</text>')
    def textmark(x,y,value,size=9,anchor='start'):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="monospace" font-size="{size}" fill="#334155">{esc(str(value))}</text>')
    # Labels are the displayed keys of existing semantic marks, not extra
    # unassigned marks or independently counted mathematical assertions.
    groups={}
    for c in g['cells']:
        k=c['key'];tag=k[0]
        if tag=='op': group=tuple(k[:2]);argstart=2
        elif tag=='factor': group=tuple(k[:3]);argstart=3
        elif tag=='quotient': group=tuple(k[:2]);argstart=2
        elif tag in ('relation','distance','bit'): group=(tag,);argstart=2 if tag=='relation' else 1
        else: continue
        groups.setdefault((group,argstart),[]).append(c)
    for (group,argstart),cs in groups.items():
        tag=group[0];xmin=min(c['x'] for c in cs);ymin=min(c['y'] for c in cs)
        if tag in ('op','factor','quotient'):
            oi=group[-1];op=bundle['normalized']['operations'][oi]
            heading=bundle['maps']['operations'][oi]
            if tag=='factor':heading=f'coordinate {group[1]} / '+heading
            if tag=='quotient':heading='quotient / '+heading
            textmark(xmin-10,ymin-31,heading,10)
            rows={c['y']:c['key'][argstart] if len(c['key'])>argstart else '()' for c in cs}
            cols={c['x']:c['key'][argstart+1:] for c in cs}
            for yy,a in sorted(rows.items()):
                label=bundle['maps']['elements'][op['inputs'][0]][a] if tag=='op' and op['inputs'] else a
                textmark(xmin-16,yy+3,label,8,'end')
            for xx,args in sorted(cols.items()):
                if tag=='op':args=[bundle['maps']['elements'][s][a] for s,a in zip(op['inputs'][1:],args)]
                textmark(xx,ymin-15,','.join(map(str,args)) if args else '()',8,'middle')
        elif tag in ('relation','distance','bit'):
            ri=scene['data']['relation'];sorts=bundle['normalized']['relations'][ri]['sorts']
            rows={c['y']:c['key'][argstart] for c in cs}
            cols={c['x']:c['key'][argstart+1] for c in cs}
            for yy,a in sorted(rows.items()):textmark(xmin-17,yy+3,bundle['maps']['elements'][sorts[0]][a],8,'end')
            for xx,b in sorted(cols.items()):
                label=f'b{b}' if tag=='bit' else bundle['maps']['elements'][sorts[1]][b]
                textmark(xx,ymin-16,label,8,'middle')
    if scene['substrate']=='product_grid':
        for x in sorted({n['x'] for n in g['nodes']}):textmark(x,73,(x-120)//70,9,'middle')
        for y in sorted({n['y'] for n in g['nodes']}):textmark(99,y+3,(y-100)//70,9,'end')
    for c in g['cells']:
        v=c['value'];tag=c['key'][0]
        text='1' if v is True else '0' if v is False else '⊥' if v is None else str(v)
        size=11
        if tag=='op' and v is not None:
            oi=c['key'][1];s=bundle['normalized']['operations'][oi]['output']
            text=bundle['maps']['elements'][s][v];size=7
        fill='#ccfbf1' if (v is True or tag=='bit' and v==1) else '#f1f5f9'
        parts.append(f'<rect x="{c["x"]-10}" y="{c["y"]-10}" width="20" height="20" rx="2" fill="{fill}" stroke="#cbd5e1"><title>{esc(str(c["key"]))}: {esc(text)}</title></rect>')
        parts.append(f'<text x="{c["x"]}" y="{c["y"]+4}" text-anchor="middle" font-family="monospace" font-size="{size}" fill="#0f172a">{esc(text)}</text>')
        if tag in ('point_anchor','column_anchor'):
            ri=scene['data']['relation'];sorts=bundle['normalized']['relations'][ri]['sorts']
            s=sorts[0 if tag=='point_anchor' else 1]
            textmark(c['x'],c['y']-16,bundle['maps']['elements'][s][c['key'][1]],8,'middle')
    if scene['substrate']=='concept_hasse':
        for n in g['nodes']:
            i=n['key'][1];extent=scene['data']['concepts'][i]['extent'];s=bundle['normalized']['relations'][scene['data']['relation']]['sorts'][0]
            names=[bundle['maps']['elements'][s][x] for x in extent]
            textmark(n['x'],n['y']+23,'{'+','.join(names)+'}',8,'middle')
    parts.append('</svg>')
    return ''.join(parts)

def write_outputs(bundle,destination):
    out=Path(destination);out.mkdir(parents=True,exist_ok=True)
    (out/'certificate.json').write_text(json.dumps(bundle,sort_keys=True,indent=2)+'\n')
    cards=[]
    for scene,q in zip(bundle['scenes'],bundle['quality']):
        name=f'scene-{scene["id"]:02d}-{scene["substrate"]}.svg'
        svg=render_svg(scene,bundle);(out/name).write_text(svg)
        costs=', '.join('unavailable' if t['unsupported'] else str(sum(t['costs'])) for t in q['tasks'])
        cards.append(f'<article><h2>{scene["id"]}: {html.escape(scene["substrate"])}</h2><p>{q["marks"]} semantic marks; {q["crossings"]} proper crossings; task probe totals: {costs}.</p><a href="{name}">Open SVG</a><div class="drawing">{svg}</div><details><summary>Exact semantic addresses and coordinates</summary><pre>{html.escape(json.dumps(scene,indent=2))}</pre></details></article>')
    page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Q55 generated views</title><style>body{font:16px system-ui;background:#f8fafc;color:#0f172a;margin:30px}article{background:white;padding:20px;border:1px solid #cbd5e1;border-radius:8px;margin:24px 0}.drawing{overflow:auto;max-height:800px;margin-top:12px}pre{overflow:auto;font-size:12px}a{color:#0f766e}h1{font-size:28px}</style><h1>Q55: generated finite-table views</h1><p>Every glyph has a typed semantic address in the expandable scene. Numeric cell values are canonical element, quotient or concept indices; certificate.json supplies all original identifier bindings. Hover cells for their exact addresses. Crossing minima are relative to the declared layout class.</p>'+''.join(cards)+'</html>'
    (out/'index.html').write_text(page)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input');p.add_argument('output')
    args=p.parse_args()
    raw=json.loads(Path(args.input).read_text())
    bundle=synthesize(raw);write_outputs(bundle,args.output)
    print(json.dumps({'scenes':len(bundle['scenes']),'certificate':str(Path(args.output)/'certificate.json'),'frontiers':[x['frontier'] for x in bundle['comparisons']]}))

if __name__=='__main__':
    main()
