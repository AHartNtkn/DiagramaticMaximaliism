#!/usr/bin/env python3
"""Q81: one exact finite/rational heterogeneous gluing compiler.

No family names or fixture ids select algorithms. See SCHEMA.md and API.md.
"""
from __future__ import annotations

import argparse
from collections import deque
from fractions import Fraction
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def Q(value):
    if isinstance(value, Fraction):
        return value
    if type(value) is int:
        return Fraction(value)
    if type(value) is str and re.fullmatch(r'[+-]?[0-9]+(?:/[0-9]+)?', value):
        try:
            return Fraction(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise ValueError('invalid rational: ' + repr(value)) from exc
    raise ValueError('exact rational required: ' + repr(value))


def encoded(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {k: encoded(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [encoded(v) for v in value]
    return value


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def names(values, label, nonempty=True):
    require(type(values) is list and (not nonempty or bool(values)), label + ': list required')
    require(all(type(x) is str and x for x in values), label + ': nonempty names required')
    require(len(values) == len(set(values)), label + ': duplicate name')
    return values


def index(value, n, label):
    require(type(value) is int and 0 <= value < n, label + ': index out of range')
    return value


def vec(values, n):
    require(type(values) is list and len(values) == n, 'vector dimension mismatch')
    return list(map(Q, values))


def mat(values, n):
    require(type(values) is list and len(values) == n, 'matrix dimension mismatch')
    return [vec(row, n) for row in values]


def identity(n):
    return [[Fraction(int(i == j)) for j in range(n)] for i in range(n)]


def mm(a, b):
    return [[sum(x * y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def mv(a, v):
    return [sum(x*y for x, y in zip(row, v)) for row in a]


def transpose(a):
    return [list(row) for row in zip(*a)]


def rank(rows):
    if not rows:
        return 0
    a = [[Q(x) for x in row] for row in rows]
    require(len({len(row) for row in a}) == 1, 'ragged matrix')
    r = 0
    for j in range(len(a[0])):
        pivot = next((i for i in range(r, len(a)) if a[i][j]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        t = a[r][j]; a[r] = [x/t for x in a[r]]
        for i in range(len(a)):
            if i != r and a[i][j]:
                t = a[i][j]; a[i] = [x-t*y for x,y in zip(a[i],a[r])]
        r += 1
        if r == len(a):
            break
    return r


def inverse(a):
    n = len(a)
    r = [list(row) + unit for row, unit in zip(a, identity(n))]
    for j in range(n):
        p = next((i for i in range(j,n) if r[i][j]), None)
        if p is None:
            return None
        r[j],r[p] = r[p],r[j]
        t = r[j][j]; r[j] = [x/t for x in r[j]]
        for i in range(n):
            if i != j:
                t=r[i][j]; r[i]=[x-t*y for x,y in zip(r[i],r[j])]
    return [row[n:] for row in r]


def affine_identity(n):
    return (identity(n), [Fraction(0)]*n)


def compose(f, g):
    a,b=f; c,d=g
    return mm(a,c), [x+y for x,y in zip(mv(a,d),b)]


def inv_affine(f):
    a,b=f; ai=inverse(a)
    require(ai is not None, 'singular affine transition')
    return ai, [-x for x in mv(ai,b)]


def apply(f, point):
    return [x+y for x,y in zip(mv(f[0],point),f[1])]


def affine_record(f):
    return encoded({'matrix': f[0], 'offset': f[1]})


def det2(a):
    return a[0][0]*a[1][1]-a[0][1]*a[1][0]


class UnionFind:
    def __init__(self,n):
        self.parent=list(range(n))

    def find(self,i):
        while self.parent[i]!=i:
            self.parent[i]=self.parent[self.parent[i]]; i=self.parent[i]
        return i

    def join(self,i,j):
        a,b=self.find(i),self.find(j)
        if a!=b:
            self.parent[max(a,b)]=min(a,b)

    def groups(self):
        g={}
        for i in range(len(self.parent)):
            g.setdefault(self.find(i),[]).append(i)
        return list(g.values())


def partitions_from_pairs(labels,pairs):
    require(type(pairs) is list,'equivalence generators must be a list')
    d={s:i for i,s in enumerate(labels)}; uf=UnionFind(len(labels))
    for pair in pairs:
        require(type(pair) is list and len(pair)==2 and all(x in d for x in pair), 'invalid equivalence pair')
        uf.join(d[pair[0]],d[pair[1]])
    groups=uf.groups(); cmap={labels[i]:j for j,g in enumerate(groups) for i in g}
    return [[labels[i] for i in g] for g in groups],cmap


def closure(n,edges):
    r=[[i==j for j in range(n)] for i in range(n)]
    for i,j in edges:r[i][j]=True
    for k in range(n):
        for i in range(n):
            if r[i][k]:
                for j in range(n):
                    r[i][j]=r[i][j] or r[k][j]
    return r


def poset(relation):
    return all(not(relation[i][j] and relation[j][i]) for i in range(len(relation)) for j in range(i))


def metrics(points):
    require(bool(points), 'empty target set')
    scale=max(max(p[i] for p in points)-min(p[i] for p in points) for i in range(2)) or Fraction(1)
    if len(points)<2:
        return encoded({'delta2':None,'radius2':None,'rho':None,'scale':scale,'mu':Fraction(1),'sensitivity':Fraction(1)})
    distances=[]; radii=[]
    for a,b in itertools.combinations(points,2):
        d=[x-y for x,y in zip(a,b)]; ds=sum(x*x for x in d); l1=sum(abs(x) for x in d)
        distances.append(ds);radii.append(ds/(2*l1) if l1 else Fraction(0))
    delta=min(distances);rho=min(radii);mu=min(Fraction(1),rho/scale)
    return encoded({'delta2':delta,'radius2':delta/4,'rho':rho,'scale':scale,'mu':mu,'sensitivity':1/mu if mu else None})


def ledger(queries,points,n,edges):
    relation=closure(n,edges); valid=poset(relation)
    edge_set=set(edges)
    rows=[]
    for q in queries:
        truth=relation if q['semantic']=='order' else [[i==j for j in range(n)] for i in range(n)]
        program=None;tier='U'
        if q['semantic']!='order' or valid:
            for p in q['native']:
                if p in ('coordinate_order','coincident') and points is None:continue
                def answer(i,j):
                    if p=='coordinate_order':return all(x<=y for x,y in zip(points[i],points[j]))
                    if p=='coincident':return points[i]==points[j]
                    if p=='class_equal':return i==j
                    return i==j or (i,j) in edge_set
                if all(answer(i,j)==truth[i][j] for i in range(n) for j in range(n)):
                    program=p;tier='A';break
            if program is None and q['local']:program='path_search';tier='L'
            if program is None and q['external']:program='table';tier='E'
        rows.append({'id':q['id'],'tier':tier,'protocol':program})
    return rows


def validate(spec):
    require(type(spec) is dict and spec.get('schema')=='q81-1', 'unsupported schema')
    allowed={'schema','id','title','components','interface','interface_equivalence','bridges','queries',
             'atlas','lenses','couplings','sequential','reader','notes','metadata'}
    require(not (set(spec)-allowed),'unknown top-level section')
    require(type(spec.get('id')) is str and bool(spec['id']), 'missing spec id')
    require(type(spec.get('title')) is str, 'missing title')
    cs=spec.get('components');require(type(cs) is list and len(cs)==2,'exactly two components required')
    names([c.get('id') for c in cs],'component ids')
    for c in cs:
        states=names(c.get('states'),'states');require(type(c.get('family')) is str,'family description required')
        require(type(c.get('anchors')) is dict and set(c['anchors'])==set(states),'anchors must be total')
        for p in c['anchors'].values():vec(p,2)
        for field in ('equalities','order_edges','draw_edges'):
            require(type(c.get(field,[])) is list, field+': list required')
            for e in c.get(field,[]):
                require(type(e) is list and len(e)==2 and all(x in states for x in e),field+': invalid pair')
        groups,_=partitions_from_pairs(states,c.get('equalities',[]))
        for g in groups:
            require(all(vec(c['anchors'][s],2)==vec(c['anchors'][g[0]],2) for s in g),'anchors violate component equality')
        if 'simplex' in c:
            names(c['simplex'],'simplex');require(all(s in states for s in c['simplex']),'unknown simplex vertex')
    interface=spec.get('interface');require(type(interface) is list,'interface list required')
    names([r.get('id') for r in interface],'interface ids',False)
    for r in interface:require(r.get('left') in cs[0]['states'] and r.get('right') in cs[1]['states'],'unknown interface endpoint')
    partitions_from_pairs([r['id'] for r in interface],spec.get('interface_equivalence',[]))
    bridges=spec.get('bridges');require(type(bridges) is list and bool(bridges),'bridges required')
    names([b.get('id') for b in bridges],'bridge ids')
    for b in bridges:
        require(b.get('kind') in ('explicit','frame'),'unsupported bridge kind')
        require(b.get('contract') in ('affine','orientation','similarity','isometry','coordinate_order'),'unsupported bridge contract')
        require(type(b.get('maps')) is list and len(b['maps'])==2,'two affine maps required')
        for k,m in enumerate(b['maps']):
            mat(m.get('matrix'),2);vec(m.get('offset'),2)
            if b['kind']=='frame':
                require(type(m.get('frame')) is list and len(m['frame'])==3 and all(s in cs[k]['states'] for s in m['frame']),'invalid affine frame')
        names(b.get('reader_probes'),'reader probe selection',False)
    queries=spec.get('queries');require(type(queries) is list,'query list required')
    names([q.get('id') for q in queries],'query ids',False)
    for q in queries:
        require(q.get('semantic') in ('equality','order'),'unsupported semantic query')
        names(q.get('native'),'native programs',False)
        require(all(p in ('coordinate_order','coincident','class_equal','edge') for p in q['native']),'unsupported native protocol')
        require(type(q.get('local')) is bool and type(q.get('external')) is bool,'protocol permissions must be Boolean')
    if 'reader' in spec:
        r=spec['reader'];require(type(r) is dict,'reader must be a record');cases=r.get('cases');probes=r.get('probes')
        require(type(cases) is list and bool(cases) and type(probes) is list,'reader cases and probes required')
        names([c.get('id') for c in cases],'reader case ids');names([p.get('id') for p in probes],'probe ids',False)
        for c in cases:
            require(type(c.get('answer')) in (str,int),'reader answer must be string or integer')
            require(type(c.get('points')) is dict,'reader points required')
            for key,p in c['points'].items():
                require(type(key) is str and len(key)>2 and key[:2] in ('0:','1:'),'invalid reader point name');vec(p,2)
        arities={'coordinate':1,'coincident':2,'collinear':3,'parallel':4,'proper_crossing':4}
        for p in probes:
            require(p.get('kind') in arities,'unsupported reader primitive')
            require(type(p.get('points')) is list and len(p['points'])==arities[p['kind']],'probe arity mismatch')
            require(all(k in c['points'] for c in cases for k in p['points']),'missing reader point')
            if p['kind']=='coordinate':index(p.get('axis'),2,'coordinate axis')
        for b in bridges:require(all(p in [p['id'] for p in probes] for p in b['reader_probes']),'unknown selected probe')
    else:
        require(all(not b['reader_probes'] for b in bridges),'reader probes without reader')
    require(type(spec.get('lenses',[])) is list,'lenses must be a list')
    for l in spec.get('lenses',[]):validate_lens(l)
    names([l['id'] for l in spec.get('lenses',[])],'lens ids',False)
    # Chart/coupling/sequence dimensions and references are validated where analyzed.


def component_data(c,queries):
    groups,lookup=partitions_from_pairs(c['states'],c.get('equalities',[]))
    points=[vec(c['anchors'][g[0]],2) for g in groups]
    edges=[(lookup[a],lookup[b]) for a,b in c.get('order_edges',[])]
    simplex=None
    if 'simplex' in c:
        ps=[vec(c['anchors'][s],2) for s in c['simplex']]
        r=rank([[x-y for x,y in zip(p,ps[0])] for p in ps[1:]])
        simplex={'dimension':len(ps)-1,'rank':r,'independent':r==len(ps)-1}
    report={'id':c['id'],'classes':groups,'valid_poset':poset(closure(len(groups),edges)),
            'simplex':simplex,'metrics':metrics(points),'ledger':ledger(queries,points,len(groups),edges)}
    return report,lookup


def pushout_data(spec,local_maps):
    cs=spec['components']; tagged=[str(k)+':'+s for k,c in enumerate(cs) for s in c['states']]
    equalities=[]
    for k,c in enumerate(cs):equalities.extend([[str(k)+':'+a,str(k)+':'+b] for a,b in c.get('equalities',[])])
    equalities.extend([['0:'+r['left'],'1:'+r['right']] for r in spec['interface']])
    groups,lookup=partitions_from_pairs(tagged,equalities)
    maps=[[lookup[str(k)+':'+s] for s in c['states']] for k,c in enumerate(cs)]
    bleed=[]
    for k,c in enumerate(cs):
        bleed.append([[a,b] for i,a in enumerate(c['states']) for b in c['states'][i+1:]
                      if lookup[str(k)+':'+a]==lookup[str(k)+':'+b] and local_maps[k][a]!=local_maps[k][b]])
    labels=[r['id'] for r in spec['interface']]; kernel_pairs=[]; kernels=[]
    for k,field in enumerate(('left','right')):
        pairs=[[a['id'],b['id']] for i,a in enumerate(spec['interface']) for b in spec['interface'][i+1:]
               if local_maps[k][a[field]]==local_maps[k][b[field]]]
        kernel_pairs+=pairs;kernels.append(partitions_from_pairs(labels,pairs)[0])
    joined=partitions_from_pairs(labels,kernel_pairs)[0]
    declared=partitions_from_pairs(labels,spec.get('interface_equivalence',[]))[0]
    edges=[(lookup[str(k)+':'+a],lookup[str(k)+':'+b]) for k,c in enumerate(cs) for a,b in c.get('order_edges',[])]
    global_relation=closure(len(groups),edges);reflection=[];witnesses=[]
    for k,c in enumerate(cs):
        local_edges=[(local_maps[k][a],local_maps[k][b]) for a,b in c.get('order_edges',[])]
        local_relation=closure(len(set(local_maps[k].values())),local_edges)
        witness=next(([a,b] for a in c['states'] for b in c['states']
                      if local_relation[local_maps[k][a]][local_maps[k][b]] !=
                      global_relation[lookup[str(k)+':'+a]][lookup[str(k)+':'+b]]),None)
        reflection.append(witness is None);witnesses.append(witness)
    report={'classes':groups,'maps':maps,'bleed':bleed,'faithful':not any(bleed),
            'kernel_left':kernels[0],'kernel_right':kernels[1],'interface_join':joined,'interface_declared':declared,
            'interface_exact':joined==declared,'valid_poset':poset(global_relation),
            'order_reflection':reflection,'order_reflection_witnesses':witnesses}
    return report,lookup,edges


def affine_pushout(spec):
    cs=spec['components'];rows=[]
    for r in spec['interface']:
        p=vec(cs[0]['anchors'][r['left']],2);q=vec(cs[1]['anchors'][r['right']],2)
        rows.append(p+[Fraction(1)]+[-x for x in q]+[Fraction(-1)])
    n=rank(rows);left=n-rank([r[3:] for r in rows]);right=n-rank([r[:3] for r in rows])
    return {'relation_rank':n,'dimension':5-n,'left_kernel_dim':left,'right_kernel_dim':right,'faithful':left==right==0}


def atlas_report(a):
    if a is None:return None
    d=a.get('dimension');require(type(d) is int and d>0,'positive chart dimension required')
    charts=names(a.get('charts'),'charts');es=a.get('edges');require(type(es) is list,'atlas edges required')
    names([e.get('id') for e in es],'atlas edge ids',False)
    require(a.get('metric') in ('affine','euclidean'),'invalid chart metric')
    edata=[]
    for e in es:
        require(e.get('source') in charts and e.get('target') in charts,'unknown chart endpoint')
        f=(mat(e.get('matrix'),d),vec(e.get('offset'),d));require(inverse(f[0]) is not None,'singular atlas edge')
        edata.append((e, f))
    def solve(subset):
        subset=set(subset);gs={};components=0
        for root in charts:
            if root not in subset or root in gs:continue
            components+=1;gs[root]=affine_identity(d);queue=deque([root])
            while queue:
                u=queue.popleft()
                for e,f in edata:
                    s,t=e['source'],e['target']
                    if s not in subset or t not in subset:continue
                    if s==u and t not in gs:gs[t]=compose(gs[u],inv_affine(f));queue.append(t)
                    elif t==u and s not in gs:gs[s]=compose(gs[u],f);queue.append(s)
        defects=[]
        for e,f in edata:
            s,t=e['source'],e['target']
            if s in subset and t in subset:
                h=compose(compose(gs[t],f),inv_affine(gs[s]))
                if h!=affine_identity(d):defects.append({'edge':e['id'],**affine_record(h)})
        return gs,defects,components
    gs,defects,_=solve(charts);byid={e['id']:(e,f) for e,f in edata};faces=[]
    require(type(a.get('faces',[])) is list,'faces must be a list')
    for i,walk in enumerate(a.get('faces',[])):
        require(type(walk) is list,'face must be a walk')
        f=affine_identity(d);start=None;last=None
        for step in walk:
            require(type(step) is dict and step.get('edge') in byid and type(step.get('reverse')) is bool,'invalid face step')
            e,g=byid[step['edge']];s,t=e['source'],e['target']
            if step['reverse']:s,t=t,s;g=inv_affine(g)
            if start is None:start=s
            require(last is None or last==s,'noncontiguous face walk');last=t;f=compose(g,f)
        require(last==start,'face walk is not closed')
        faces.append({'index':i,'identity':f==affine_identity(d),**affine_record(f)})
    # Restricted-growth enumeration gives a canonical exhaustive minimum.
    def partitions(n):
        def visit(labels):
            if len(labels)==n:yield labels;return
            for k in range(max(labels)+2):yield from visit(labels+[k])
        yield from visit([0])
    best=None
    @lru_cache(None)
    def good(indices):
        _,bad,c=solve([charts[i] for i in indices]);return not bad and c==1
    for labels in partitions(len(charts)):
        count=max(labels)+1
        if best is not None and count>=len(best):continue
        blocks=[[i for i,l in enumerate(labels) if l==k] for k in range(count)]
        if all(good(tuple(b)) for b in blocks):best=blocks
    membership={i:k for k,b in enumerate(best or []) for i in b};cindex={c:i for i,c in enumerate(charts)}
    euclidean=all(mm(transpose(f[0]),f[0])==identity(d) for _,f in edata)
    face_valid=all(f['identity'] for f in faces);admitted=face_valid and (a['metric']!='euclidean' or euclidean)
    block_gauges=[];block_bridges=[]
    if best is not None:
        bg={}
        for block in best:
            local,_,_=solve([charts[i] for i in block]);bg.update(local)
        block_gauges=[{'chart':c,'block':membership[cindex[c]],**affine_record(bg[c])} for c in charts]
        for e,f in edata:
            s,t=e['source'],e['target'];si,ti=membership[cindex[s]],membership[cindex[t]]
            if si!=ti:
                transition=compose(compose(bg[t],f),inv_affine(bg[s]))
                block_bridges.append({'edge':e['id'],'source_block':si,'target_block':ti,**affine_record(transition)})
    return {'flat':not defects,'face_valid':face_valid,'euclidean':euclidean,'admissible':admitted,
            'global_affine':admitted and not defects,'global_euclidean':admitted and not defects and euclidean,
            'gauges':[{'chart':c,**affine_record(gs[c])} for c in charts],'defects':defects,'faces':faces,
            'minimum_blocks':[[charts[i] for i in b] for b in best] if best is not None else [],
            'minimum_block_count':len(best) if best is not None else None,
            'cut_edges':[e['id'] for e in es if membership[cindex[e['source']]]!=membership[cindex[e['target']]]] if best is not None else [],
            'block_gauges':block_gauges,'block_bridges':block_bridges}


def validate_lens(l):
    require(type(l) is dict and type(l.get('id')) is str and bool(l['id']),'invalid lens id')
    states=names(l.get('states'),'lens states');views=names(l.get('views'),'lens views')
    g=l.get('get');p=l.get('put')
    require(type(g) is list and len(g)==len(states),'getter dimension mismatch')
    require(type(p) is list and len(p)==len(states),'put dimension mismatch')
    for v in g:index(v,len(views),'getter')
    for row in p:
        require(type(row) is list and len(row)==len(views),'put row dimension mismatch')
        for t in row:
            if t is not None:index(t,len(states),'put target')


def lens_report(l):
    g,p=l['get'],l['put'];ns=len(l['states']);nv=len(l['views'])
    witness={'GetPut':None,'PutGet':None,'PutPut':None}
    for s in range(ns):
        if p[s][g[s]]!=s and witness['GetPut'] is None:witness['GetPut']=[s]
        for u in range(nv):
            t=p[s][u]
            if (t is None or g[t]!=u) and witness['PutGet'] is None:witness['PutGet']=[s,u]
            for v in range(nv):
                left=p[t][v] if t is not None else None;right=p[s][v]
                if (left is None or right is None or left!=right) and witness['PutPut'] is None:witness['PutPut']=[s,u,v]
    sizes=[g.count(v) for v in range(nv)]
    return {'id':l['id'],'total':all(t is not None for row in p for t in row),
            **{law:witness[law] is None for law in witness},'witnesses':witness,
            'fiber_sizes':sizes,'constant_complement':min(sizes)>0 and len(set(sizes))==1}


def coupling_reports(spec):
    lenses=spec.get('lenses',[]);out=[];couplings=spec.get('couplings',[])
    require(type(couplings) is list,'couplings must be a list');names([c.get('id') for c in couplings],'coupling ids',False)
    for c in couplings:
        l=lenses[index(c.get('left'),len(lenses),'left lens')];r=lenses[index(c.get('right'),len(lenses),'right lens')]
        vp=[[i,j] for i,v in enumerate(l['views']) for j,w in enumerate(r['views']) if v==w]
        supplied=c.get('view_pairs');require(type(supplied) is list,'common view pairs must be a list')
        for pair in supplied:
            require(type(pair) is list and len(pair)==2,'common view pair arity')
            index(pair[0],len(l['views']),'common left view');index(pair[1],len(r['views']),'common right view')
        require(supplied==vp and bool(vp),'coupling common views mismatch')
        pairs=c.get('pairs');require(type(pairs) is list and bool(pairs),'coupling states required')
        for pair in pairs:
            require(type(pair) is list and len(pair)==2,'invalid state pair')
            i=index(pair[0],len(l['states']),'left state');j=index(pair[1],len(r['states']),'right state')
            require([l['get'][i],r['get'][j]] in vp,'incompatible coupling getter')
        require(len({tuple(p) for p in pairs})==len(pairs),'duplicate pair state')
        p=c.get('put');g=[vp.index([l['get'][i],r['get'][j]]) for i,j in pairs]
        raw={'id':c['id'],'states':[l['states'][i]+'|'+r['states'][j] for i,j in pairs],
             'views':[l['views'][i] for i,j in vp],'get':g,'put':p}
        # Derived display labels may repeat; pair indices remain the semantic identity.
        require(type(p) is list and len(p)==len(pairs),'coupling put dimension')
        cw=sw=None
        for s,(i,j) in enumerate(pairs):
            require(type(p[s]) is list and len(p[s])==len(vp),'coupling put row dimension')
            for v,(u,w) in enumerate(vp):
                actual=p[s][v]
                if actual is not None:index(actual,len(pairs),'coupling target')
                ti,tj=l['put'][i][u],r['put'][j][w]
                target=[ti,tj];expected=pairs.index(target) if ti is not None and tj is not None and target in pairs else None
                if expected is None and cw is None:cw=[s,v]
                if actual!=expected and sw is None:sw=[s,v]
        out.append({'id':c['id'],'closed':cw is None,'synchronized':sw is None,
                    'closure_witness':cw,'sync_witness':sw,'lens':raw,'laws':lens_report(raw)})
    return out


def sequential_reports(spec):
    ls=spec.get('lenses',[]);seq=spec.get('sequential',[]);out=[]
    require(type(seq) is list,'sequential must be a list');names([c.get('id') for c in seq],'sequence ids',False)
    for c in seq:
        f=ls[index(c.get('first'),len(ls),'first lens')];g=ls[index(c.get('second'),len(ls),'second lens')]
        require(f['views']==g['states'],'sequential lens type mismatch')
        getter=[g['get'][v] for v in f['get']];put=[]
        for s in range(len(f['states'])):
            row=[]
            for v in range(len(g['views'])):
                u=g['put'][f['get'][s]][v];row.append(f['put'][s][u] if u is not None else None)
            put.append(row)
        raw={'id':c['id'],'states':f['states'],'views':g['views'],'get':getter,'put':put}
        out.append({'id':c['id'],'lens':raw,'laws':lens_report(raw)})
    return out


def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def orientation(a,b,c):return cross(sub(b,a),sub(c,a))


def proper_crossing(a,b,c,d):
    return orientation(a,b,c)*orientation(a,b,d)<0 and orientation(c,d,a)*orientation(c,d,b)<0


def barycentric(vertices,p):
    """Exact closed-simplex membership, including point and segment faces."""
    if len(vertices)==1:
        return [Fraction(1)] if p==vertices[0] else None
    o=vertices[0]
    if len(vertices)==2:
        d=sub(vertices[1],o);axis=next((i for i,x in enumerate(d) if x),None)
        if axis is None:return None
        t=(p[axis]-o[axis])/d[axis]
        return [1-t,t] if 0<=t<=1 and p==[x+t*y for x,y in zip(o,d)] else None
    if len(vertices)==3:
        u,v=sub(vertices[1],o),sub(vertices[2],o);den=cross(u,v)
        if not den:return None
        w=sub(p,o);a,b=cross(w,v)/den,cross(u,w)/den
        return [1-a-b,a,b] if a>=0 and b>=0 and a+b<=1 else None
    return None


def hull(points):
    points=sorted(set(map(tuple,points)))
    if len(points)<=1:return [list(p) for p in points]
    def half(order):
        out=[]
        for p in order:
            while len(out)>=2 and orientation(out[-2],out[-1],p)<=0:out.pop()
            out.append(p)
        return out
    result=half(points)[:-1]+half(list(reversed(points)))[:-1]
    return [list(p) for p in sorted(set(result))]


def simplex_edges(vertices):
    if len(vertices)<2:return []
    if len(vertices)==2:return [(vertices[0],vertices[1])]
    return [(vertices[i],vertices[(i+1)%len(vertices)]) for i in range(len(vertices))]


def simplex_intersection(first,second):
    points=[p for p in first if barycentric(second,p) is not None]
    points += [p for p in second if barycentric(first,p) is not None]
    for a,b in simplex_edges(first):
        for c,d in simplex_edges(second):
            u,v=sub(b,a),sub(d,c);den=cross(u,v)
            if den:
                w=sub(c,a);t,s=cross(w,v)/den,cross(w,u)/den
                if 0<=t<=1 and 0<=s<=1:points.append([x+t*y for x,y in zip(a,u)])
    return hull(points)


def continuous_report(spec,maps,lookup,anchors):
    images={str(k)+':'+s:apply(maps[k],vec(c['anchors'][s],2))
            for k,c in enumerate(spec['components']) for s in c['states']}
    simplexes=[([images[str(k)+':'+s] for s in c['simplex']] if 'simplex' in c else None)
               for k,c in enumerate(spec['components'])]
    collisions=[]
    for k,c in enumerate(spec['components']):
        other=simplexes[1-k]
        if other is None:continue
        other_indices={lookup[str(1-k)+':'+s] for s in spec['components'][1-k]['states']}
        for s in c['states']:
            point=images[str(k)+':'+s];weights=barycentric(other,point)
            if weights is not None and lookup[str(k)+':'+s] not in other_indices:
                collisions.append({'side':k,'state':s,'simplex_side':1-k,'point':point,'barycentric':weights})
    intersection=None
    if all(simplexes):
        vertices=simplex_intersection(*simplexes)
        dimension=rank([sub(p,vertices[0]) for p in vertices[1:]]) if vertices else -1
        allowed=not vertices or (len(vertices)==1 and any(vertices[0]==images['0:'+r['left']] for r in spec['interface']))
        intersection={'vertices':vertices,'dimension':dimension,'allowed':allowed}
    distinct=len(set(map(tuple,anchors)))==len(anchors)
    faithful=distinct and not collisions and (intersection is None or intersection['allowed'])
    return encoded({'faithful':faithful,'mark_collisions':collisions,'hull_intersection':intersection})


def reader_report(reader,selected,maps):
    if reader is None:return None
    ps={p['id']:p for p in reader['probes']};columns=[]
    for pid in selected:
        p=ps[pid];col=[]
        for case in reader['cases']:
            pts=[apply(maps[int(key[0])],vec(case['points'][key],2)) for key in p['points']]
            k=p['kind']
            if k=='coordinate':v=str(pts[0][p['axis']])
            elif k=='coincident':v=pts[0]==pts[1]
            elif k=='collinear':v=orientation(*pts)==0
            elif k=='parallel':
                u,w=sub(pts[1],pts[0]),sub(pts[3],pts[2]);v=any(u) and any(w) and cross(u,w)==0
            else:v=proper_crossing(*pts)
            col.append(v)
        columns.append(col)
    answers=[canonical(c['answer']) for c in reader['cases']]
    def depth(cols):
        @lru_cache(None)
        def solve(rows):
            if len({answers[i] for i in rows})<=1:return 0
            best=None
            for col in cols:
                branches={}
                for i in rows:branches.setdefault(canonical(col[i]),[]).append(i)
                if len(branches)<=1:continue
                costs=[solve(tuple(v)) for v in branches.values()]
                if all(c is not None for c in costs):
                    value=1+max(costs);best=value if best is None else min(best,value)
            return best
        return solve(tuple(range(len(answers))))
    return {'depth':depth(columns),'sequential_depth':depth([col for pid,col in zip(selected,columns) if ps[pid]['kind']=='coordinate']),
            'probe_ids':list(selected),'outputs':columns}


def construct_maps(spec,b):
    result=[]
    for k,m in enumerate(b['maps']):
        a=mat(m['matrix'],2);offset=vec(m['offset'],2)
        if b['kind']=='frame':
            o,u,v=[vec(spec['components'][k]['anchors'][s],2) for s in m['frame']]
            source=transpose([sub(u,o),sub(v,o)]);si=inverse(source)
            if si is None:return None
            a=mm(a,si);offset=sub(offset,mv(a,o))
        result.append((a,offset))
    return result


def candidate_report(spec,b,components,pushout,global_lookup,edges,atlas):
    maps=construct_maps(spec,b)
    if maps is None:
        return {'id':b['id'],'maps':None,'admitted':False,'reasons':['singular_frame'],
                'checks':{'invertible':[False,False],'contract':[False,False],'seam':False},
                'condition_inf':[None,None],'anchors':None,'metrics':None,'ledger':[],'retained':None,
                'reader':None,'spatial_crossings':None,'a_count':0,'eligible':False,'gain':None,'continuous':None}
    invs=[inverse(a) for a,_ in maps];invertible=[ai is not None for ai in invs]
    orth=[mm(transpose(a),a)==identity(2) for a,_ in maps]
    def contract(k):
        if not invertible[k]:return False
        a=maps[k][0];kind=b['contract'];gram=mm(transpose(a),a)
        if kind=='affine':return True
        if kind=='orientation':return det2(a)>0
        if kind=='isometry':return orth[k]
        if kind=='similarity':return gram[0][1]==gram[1][0]==0 and gram[0][0]==gram[1][1]>0
        return a[0][1]==a[1][0]==0 and a[0][0]>0 and a[1][1]>0
    contracts=[contract(k) for k in range(2)];transformed={}
    for k,c in enumerate(spec['components']):
        for s in c['states']:transformed[str(k)+':'+s]=apply(maps[k],vec(c['anchors'][s],2))
    seam=all(transformed['0:'+r['left']]==transformed['1:'+r['right']] for r in spec['interface'])
    anchors=[]
    for group in pushout['classes']:
        p=transformed[group[0]]
        if any(transformed[s]!=p for s in group):anchors=None;break
        anchors.append(p)
    reasons=[]
    if not all(invertible):reasons.append('singular_map')
    if not all(contracts):reasons.append('bridge_contract')
    if not seam:reasons.append('seam_mismatch')
    if any(not c['valid_poset'] or (c['simplex'] is not None and not c['simplex']['independent']) for c in components):reasons.append('component_contract')
    if not pushout['faithful']:reasons.append('gluing_bleed')
    if not pushout['interface_exact']:reasons.append('interface_unsaturated')
    if not pushout['valid_poset'] or not all(pushout['order_reflection']):reasons.append('order_extension')
    continuous=None
    if anchors is not None and all(invertible) and all(c['simplex'] is None or c['simplex']['independent'] for c in components):
        continuous=continuous_report(spec,maps,global_lookup,anchors)
        if not continuous['faithful']:reasons.append('continuous_collision')
    if atlas is not None and not atlas['admissible']:reasons.append('atlas_invalid')
    m=metrics(anchors) if anchors is not None else None
    laws=ledger(spec['queries'],anchors,len(pushout['classes']),edges)
    reader=reader_report(spec.get('reader'),b['reader_probes'],maps)
    segments=[]
    for k,c in enumerate(spec['components']):
        for s,t in c.get('draw_edges',[]):segments.append((str(k)+':'+s,str(k)+':'+t))
    crossings=0
    for (a,c),(d,e) in itertools.combinations(segments,2):
        if {global_lookup[a],global_lookup[c]} & {global_lookup[d],global_lookup[e]}:continue
        crossings+=int(proper_crossing(transformed[a],transformed[c],transformed[d],transformed[e]))
    cond=[]
    for (a,_),ai in zip(maps,invs):
        cond.append(max(sum(abs(x) for x in row) for row in a)*max(sum(abs(x) for x in row) for row in ai) if ai is not None else None)
    admitted=not reasons
    return encoded({'id':b['id'],'maps':[affine_record(f) for f in maps],'admitted':admitted,'reasons':reasons,
            'checks':{'invertible':invertible,'contract':contracts,'seam':seam},'condition_inf':cond,'anchors':anchors,
            'metrics':m,'ledger':laws,'retained':{'barycentric':invertible,'orientation':[det2(a)>0 for a,_ in maps],'metric':orth},
            'reader':reader,'spatial_crossings':crossings,'a_count':sum(l['tier']=='A' for l in laws),'continuous':continuous,
            'eligible':admitted and m is not None and Q(m['mu'])>0 and (reader is None or reader['depth'] is not None),'gain':None})


def _analyze(spec):
    validate(spec)
    cr=[];local_maps=[]
    for c in spec['components']:
        report,lookup=component_data(c,spec['queries']);cr.append(report);local_maps.append(lookup)
    pushout,glookup,edges=pushout_data(spec,local_maps)
    atlas=atlas_report(spec.get('atlas'))
    candidates=[candidate_report(spec,b,cr,pushout,glookup,edges,atlas) for b in spec['bridges']]
    baseline=candidates[0]
    for c in candidates:
        if c['metrics'] is not None and baseline['metrics'] is not None:
            old=Q(baseline['metrics']['mu']);new=Q(c['metrics']['mu'])
            c['gain']=encoded({'baseline':baseline['id'],'ratio':new/old if old else None,'from_zero':old==0 and new>0})
    eligible=[c for c in candidates if c['eligible']]
    def objectives(c):return (c['a_count'],-(c['reader']['depth'] if c['reader'] else 0),-c['spatial_crossings'],Q(c['metrics']['mu']))
    frontier=[]
    for c in eligible:
        v=objectives(c)
        if not any(all(x>=y for x,y in zip(objectives(d),v)) and any(x>y for x,y in zip(objectives(d),v)) for d in eligible):frontier.append(c['id'])
    mus=[Q(c['metrics']['mu']) for c in candidates if c['admitted'] and c['metrics'] is not None]
    best=max(mus,default=Fraction(0))
    return {'components':cr,'pushout':pushout,'affine':affine_pushout(spec),'atlas':atlas,
            'lenses':[lens_report(l) for l in spec.get('lenses',[])],'couplings':coupling_reports(spec),
            'sequential':sequential_reports(spec),'candidates':candidates,'pareto':frontier,
            'intrinsic_condition':str(1/best) if best else None}


def analyze(spec):
    try:
        return _analyze(spec)
    except (AttributeError,TypeError,KeyError,IndexError,ZeroDivisionError) as exc:
        raise ValueError('invalid declaration: '+str(exc)) from exc


def certificate(spec):
    return {'schema':'q81-certificate-1','input_sha256':digest(spec),'analysis':analyze(spec)}


def query(spec,cert,requests):
    require(canonical(cert)==canonical(certificate(spec)),'certificate differs from exact analysis')
    require(type(requests) is list,'query list required')
    candidates={c['id']:c for c in cert['analysis']['candidates']};out=[]
    for r in requests:
        require(type(r) is dict and r.get('candidate') in candidates,'unknown query candidate')
        require('coupling' in r or ('state' not in r and 'view' not in r),'state/view requires coupling')
        point=vec(r.get('point'),2);anchors=candidates[r['candidate']]['anchors']
        if anchors is None:answer={'ties':[],'distance2':None,'selected':None}
        else:
            ds=[sum((x-y)**2 for x,y in zip(vec(p,2),point)) for p in anchors];best=min(ds)
            ties=[i for i,d in enumerate(ds) if d==best]
            answer={'ties':ties,'distance2':str(best),'selected':ties[0] if len(ties)==1 else None}
        if 'coupling' in r:
            c=cert['analysis']['couplings'][index(r['coupling'],len(cert['analysis']['couplings']),'coupling query')]['lens']
            s=index(r.get('state'),len(c['states']),'query state');v=index(r.get('view'),len(c['views']),'query view')
            answer['put']=c['put'][s][v]
        out.append(answer)
    return out


def unique_keys(pairs):
    result={}
    for k,v in pairs:
        require(k not in result,'duplicate JSON key: '+k);result[k]=v
    return result


def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'),object_pairs_hook=unique_keys,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError('invalid JSON number')))


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input');parser.add_argument('certificate',nargs='?');parser.add_argument('--out');parser.add_argument('--query',action='store_true')
    args=parser.parse_args(argv)
    try:
        spec=load_json(args.input)
        if args.query:
            require(args.certificate is not None,'query requires certificate')
            result=query(spec,load_json(args.certificate),json.load(sys.stdin,object_pairs_hook=unique_keys))
        else:result=certificate(spec)
        text=json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n'
        if args.out:Path(args.out).write_text(text,encoding='utf-8')
        else:sys.stdout.write(text)
        return 0
    except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError) as exc:
        print(json.dumps({'ok':False,'error':str(exc)}),file=sys.stderr);return 2


if __name__=='__main__':raise SystemExit(main())
