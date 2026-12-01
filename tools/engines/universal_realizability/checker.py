#!/usr/bin/env python3
"""Standalone exact checker for q83.substrate/1. Standard library only.

This verifies a deliberately stated finite/rational fragment, not all possible
diagrammatic doctrines. It never imports the analyzer or arithmetic solver.
"""
import argparse
from collections import deque
from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import sys

SCHEMA = 'q83.substrate/1'

def need(condition, message):
    if not condition:
        raise ValueError(message)

def integer(x):
    need(type(x) is int, 'expected integer')
    return x

def rational(x):
    need(type(x) is int or (isinstance(x, str) and re.fullmatch(r'[+-]?[0-9]+(?:/[+-]?[0-9]+)?', x)), 'expected integer or rational string')
    try:
        return Fraction(x)
    except (ValueError, ZeroDivisionError) as e:
        raise ValueError('invalid rational') from e

def no_floats(x):
    if isinstance(x, dict):
        for v in x.values(): no_floats(v)
    elif isinstance(x, list):
        for v in x: no_floats(v)
    else:
        need(not isinstance(x, float), 'floating point is forbidden')

def keys(d, allowed, required=()):
    need(isinstance(d, dict), 'expected record')
    need(set(d) <= set(allowed), 'unknown fields: ' + str(sorted(set(d)-set(allowed))))
    need(set(required) <= set(d), 'missing fields: ' + str(sorted(set(required)-set(d))))

def ids(rows):
    need(isinstance(rows, list), 'expected list of records')
    need(all(isinstance(r,dict) for r in rows), 'expected records with IDs')
    names=[r.get('id') for r in rows]
    need(all(isinstance(i,str) and i for i in names), 'nonempty string IDs required')
    need(len(set(names)) == len(names), 'duplicate ID')
    return names

def digest(doc):
    return hashlib.sha256(json.dumps(doc,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def prime(p):
    return type(p) is int and p >= 2 and all(p % k for k in range(2,math.isqrt(p)+1))

def matrix(A, n=None):
    need(isinstance(A,list) and all(isinstance(r,list) for r in A), 'matrix must be list of rows')
    if n is None: n=len(A[0]) if A else 0
    integer(n)
    need(n>=0 and all(len(r)==n for r in A), 'ragged or invalid matrix')
    return [[rational(v) for v in row] for row in A],n

def system_data(system):
    keys(system,('id','kind','A','b','n','modulus'),('kind','A','b'))
    kind=system['kind']
    need(kind in ('rational','integer','modular','polyhedron'), 'unknown system kind')
    if not system['A']: need('n' in system, 'empty matrix requires n')
    A,n=matrix(system['A'],system.get('n'))
    need(isinstance(system['b'],list) and len(system['b'])==len(A), 'right-hand side length')
    b=list(map(rational,system['b']))
    if kind in ('integer','modular'):
        need(all(v.denominator==1 for row in A for v in row) and all(v.denominator==1 for v in b),'integral coefficients required')
    if kind=='modular': need(prime(system.get('modulus')), 'prime field required')
    else: need('modulus' not in system, 'modulus only belongs to modular systems')
    return kind,A,b,n

def dot(a,b):
    return sum((u*v for u,v in zip(a,b)), Fraction(0))

def check_certificate(system, cert):
    kind,A,b,n=system_data(system)
    need(isinstance(cert,dict), 'certificate record required')
    status=cert.get('status')
    if status=='feasible':
        keys(cert,('status','x'),('status','x'))
        need(isinstance(cert['x'],list) and len(cert['x'])==n,'primal dimension')
        x=list(map(rational,cert['x']))
        if kind in ('integer','modular'): need(all(v.denominator==1 for v in x),'integral primal required')
        values=[dot(row,x) for row in A]
        if kind=='polyhedron': need(all(v<=t for v,t in zip(values,b)), 'primal inequality false')
        elif kind=='modular': need(all((v-t)%system['modulus']==0 for v,t in zip(values,b)), 'modular primal false')
        else: need(values==b,'primal equation false')
    elif status=='infeasible':
        keys(cert,('status','y','modulus'),('status','y'))
        need(isinstance(cert['y'],list) and len(cert['y'])==len(A),'dual dimension')
        y=list(map(rational,cert['y']))
        ya=[sum((y[i]*A[i][j] for i in range(len(A))),Fraction(0)) for j in range(n)]
        yb=dot(y,b)
        if 'modulus' in cert:
            q=integer(cert['modulus'])
            need(q>=2 and kind in ('integer','modular'),'invalid dual modulus')
            if kind=='modular': need(q==system['modulus'],'wrong field modulus')
            need(all(v.denominator==1 for v in y),'integral modular dual required')
            need(all(v%q==0 for v in ya) and yb%q!=0,'modular dual false')
        else:
            need(kind!='modular','field dual needs modulus')
            need(all(v==0 for v in ya),'dual does not annihilate matrix')
            if kind=='polyhedron': need(all(v>=0 for v in y) and yb<0,'Farkas signs false')
            else: need(yb!=0,'dual does not separate right-hand side')
    else:
        raise ValueError('unknown certificate status')

def validate_medium(m):
    keys(m,('id','sorts','operations','metric','lens','extra_cost','description'),('id','sorts','operations'))
    need(isinstance(m['sorts'],dict) and m['sorts'],'nonempty sort dictionary')
    for s,n in m['sorts'].items():
        need(isinstance(s,str) and s,'sort name')
        need(integer(n)>0,'sort size must be positive')
    need(isinstance(m['operations'],dict),'operation dictionary')
    for name,op in m['operations'].items():
        need(isinstance(name,str) and name,'operation name')
        keys(op,('inputs','output','table'),('inputs','output','table'))
        need(isinstance(op['inputs'],list) and all(s in m['sorts'] for s in op['inputs']),'operation input sorts')
        need(op['output'] in m['sorts'],'operation output sort')
        need(isinstance(op['table'],list) and len(op['table'])==math.prod(m['sorts'][s] for s in op['inputs']),'operation table size')
        need(all(type(v) is int and 0<=v<m['sorts'][op['output']] for v in op['table']),'operation table value')

def op_value(m,name,args):
    op=m['operations'][name]
    need(len(args)==len(op['inputs']),'operation arity')
    index=0
    for arg,s in zip(args,op['inputs']): index=index*m['sorts'][s]+arg
    return op['table'][index]

def term_sort(term,variables,m):
    need(isinstance(term,list) and term,'term list required')
    if term[0]=='var':
        need(len(term)==2 and type(term[1]) is int and 0<=term[1]<len(variables),'variable index')
        return variables[term[1]]
    need(term[0]=='op' and len(term)>=2 and isinstance(term[1],str),'unknown term constructor')
    if term[1] not in m['operations']: raise LookupError(term[1])
    op=m['operations'][term[1]]
    need(len(term)-2==len(op['inputs']),'term operation arity')
    need([term_sort(t,variables,m) for t in term[2:]]==op['inputs'],'term sort mismatch')
    return op['output']

def term_syntax(term,nvars):
    need(isinstance(term,list) and term,'term list required')
    if term[0]=='var':
        need(len(term)==2 and type(term[1]) is int and 0<=term[1]<nvars,'variable index')
        return
    need(term[0]=='op' and len(term)>=2 and isinstance(term[1],str) and bool(term[1]),'unknown term constructor')
    for child in term[2:]:term_syntax(child,nvars)

def term_value(term,env,m):
    if term[0]=='var': return env[term[1]]
    return op_value(m,term[1],[term_value(t,env,m) for t in term[2:]])

def law_summary(law,m):
    keys(law,('id','variables','left','right','description'),('id','variables','left','right'))
    need(isinstance(law['variables'],list) and all(isinstance(s,str) for s in law['variables']),'law variable sorts')
    term_syntax(law['left'],len(law['variables']))
    term_syntax(law['right'],len(law['variables']))
    if not all(s in m['sorts'] for s in law['variables']):
        return {'supported':False,'holds':False,'counterexample':None}
    try:
        need(term_sort(law['left'],law['variables'],m)==term_sort(law['right'],law['variables'],m),'equation sort mismatch')
    except LookupError:
        return {'supported':False,'holds':False,'counterexample':None}
    for env in itertools.product(*(range(m['sorts'][s]) for s in law['variables'])):
        if term_value(law['left'],env,m)!=term_value(law['right'],env,m):
            return {'supported':True,'holds':False,'counterexample':list(env)}
    return {'supported':True,'holds':True,'counterexample':None}

def morphism_summary(f,media,laws,truth):
    keys(f,('id','source','target','maps','operations','description'),('id','source','target','maps'))
    need(f['source'] in media and f['target'] in media,'morphism endpoint')
    a,b=media[f['source']],media[f['target']]
    need(isinstance(f['maps'],dict) and set(f['maps'])==set(a['sorts']),'morphism sort maps')
    for s,mp in f['maps'].items():
        need(s in b['sorts'] and isinstance(mp,list) and len(mp)==a['sorts'][s],'map size')
        need(all(type(x) is int and 0<=x<b['sorts'][s] for x in mp),'map value')
    names=f.get('operations',list(a['operations']))
    need(isinstance(names,list) and len(set(names))==len(names),'morphism operation names')
    for name in names:
        need(name in a['operations'] and name in b['operations'],'mapped operation missing')
        ao,bo=a['operations'][name],b['operations'][name]
        need(ao['inputs']==bo['inputs'] and ao['output']==bo['output'],'mapped signature mismatch')
        for env in itertools.product(*(range(a['sorts'][s]) for s in ao['inputs'])):
            lhs=f['maps'][ao['output']][op_value(a,name,env)]
            rhs=op_value(b,name,[f['maps'][s][x] for s,x in zip(ao['inputs'],env)])
            need(lhs==rhs,'map is not an operation homomorphism')
    surj=all(set(mp)==set(range(b['sorts'][s])) for s,mp in f['maps'].items())
    inj=all(len(set(mp))==len(mp) for mp in f['maps'].values())
    def operations(t):
        return set() if t[0]=='var' else {t[1]}.union(*(operations(u) for u in t[2:]))
    eligible=[l['id'] for l in laws if set(l['variables'])<=set(f['maps']) and (operations(l['left'])|operations(l['right']))<=set(names)]
    for lid in eligible:
        x,y=truth[a['id']][lid]['holds'],truth[b['id']][lid]['holds']
        need(not(surj and x and not y),'surjective law transfer failed')
        need(not(inj and y and not x),'injective law reflection failed')
    return {'injective':inj,'surjective':surj,'eligible_laws':eligible,'operation_names':names}

def compose(a,b):
    return [a[x] for x in b]

def inverse(a):
    b=[0]*len(a)
    for i,x in enumerate(a): b[x]=i
    return b

def atlas_summary(a):
    keys(a,('id','vertices','degree','edges','faces','description'),('id','vertices','degree','edges','faces'))
    n,k=integer(a['vertices']),integer(a['degree'])
    need(n>0 and k>0,'positive atlas sizes')
    ident=list(range(k)); edges={}; adjacency=[[] for _ in range(n)]
    need(isinstance(a['edges'],list) and isinstance(a['faces'],list),'edge/face lists')
    for e in a['edges']:
        need(isinstance(e,list) and len(e)==3,'edge record')
        u,v,p=e
        need(type(u) is int and type(v) is int and 0<=u<n and 0<=v<n and u!=v,'edge vertices')
        need(isinstance(p,list) and all(type(x) is int for x in p) and sorted(p)==ident,'edge must be permutation')
        need((u,v) not in edges,'duplicate undirected edge')
        edges[u,v]=p;edges[v,u]=inverse(p)
        adjacency[u].append(v);adjacency[v].append(u)
    defects=[]
    for face in a['faces']:
        need(isinstance(face,list) and len(face)>=3 and len(set(face))==len(face),'simple polygon face')
        need(all(type(v) is int and 0<=v<n for v in face),'face vertex')
        p=ident[:]
        for u,v in zip(face,face[1:]+face[:1]):
            need((u,v) in edges,'face edge missing')
            p=compose(edges[u,v],p)
        defects.append(p)
    potentials=[None]*n;roots=[None]*n;blocks=[]
    for root in range(n):
        if potentials[root] is not None: continue
        potentials[root]=ident[:];roots[root]=root;queue=deque([root]);vs=[]
        while queue:
            u=queue.popleft();vs.append(u)
            for v in sorted(adjacency[u]):
                if potentials[v] is None:
                    potentials[v]=compose(edges[u,v],potentials[u]);roots[v]=root;queue.append(v)
        blocks.append({'root':root,'vertices':sorted(vs)})
    holonomy=[]
    for u,v,p in a['edges']:
        h=compose(inverse(potentials[v]),compose(p,potentials[u]))
        holonomy.append({'edge':[u,v],'root':roots[u],'permutation':h})
    flat=all(p==ident for p in defects)
    trivial=flat and all(e['permutation']==ident for e in holonomy)
    for block in blocks:
        generators=[e['permutation'] for e in holonomy if e['root']==block['root']]
        unseen=set(range(k));orbits=[]
        while unseen:
            start=min(unseen);orbit={start};queue=[start]
            while queue:
                x=queue.pop()
                for p in generators:
                    y=p[x]
                    if y not in orbit:orbit.add(y);queue.append(y)
            unseen-=orbit;orbits.append(sorted(orbit))
        block['fiber_orbits']=orbits
    return {'status':'invalid_cocycle' if not flat else 'trivial' if trivial else 'nontrivial_holonomy','effective':flat,'trivial':trivial,'face_defects':defects,'potentials':potentials,'holonomy':holonomy,'blocks':blocks}

def lens_summary(l):
    keys(l,('views','get','put'),('views','get','put'))
    v=integer(l['views']);get=l['get'];put=l['put']
    need(v>0 and isinstance(get,list) and get,'lens sizes')
    n=len(get)
    need(all(type(x) is int and 0<=x<v for x in get),'Get value')
    need(isinstance(put,list) and len(put)==n and all(isinstance(r,list) and len(r)==v for r in put),'Put shape')
    need(all(type(x) is int and 0<=x<n for row in put for x in row),'Put value')
    gp=all(put[s][get[s]]==s for s in range(n))
    pg=all(get[put[s][t]]==t for s in range(n) for t in range(v))
    pp=all(put[put[s][t]][u]==put[s][u] for s in range(n) for t in range(v) for u in range(v))
    return {'get_put':gp,'put_get':pg,'put_put':pp,'lawful':gp and pg and pp,'get_injective':len(set(get))==n}

def metric_summary(m):
    keys(m,('points','labels','charts'),('points','labels','charts'))
    points=m['points'];labels=m['labels'];charts=m['charts']
    need(isinstance(points,list) and points,'nonempty metric points')
    P,d=matrix(points)
    need(d>0,'positive coordinate dimension')
    n=len(P)
    need(isinstance(labels,list) and isinstance(charts,list) and len(labels)==len(charts)==n,'metric metadata sizes')
    need(all(type(x) in (int,str) for x in labels+charts),'labels and chart IDs must be integers or strings')
    D={(i,j):max(abs(x-y) for x,y in zip(P[i],P[j])) for i in range(n) for j in range(i+1,n)}
    target={p:v for p,v in D.items() if labels[p[0]]!=labels[p[1]]}
    local=[v for (i,j),v in target.items() if charts[i]==charts[j]]
    cross=[v for (i,j),v in target.items() if charts[i]!=charts[j]]
    delta=min(target.values()) if target else None
    R=max(D.values(),default=Fraction(0))
    margin=None if delta is None else delta/2
    mu=None if delta is None else margin/R if R else Fraction(0)
    nclasses=len(set(labels))
    capacity=None if delta is None or delta==0 else (int(R//delta)+1)**d
    ceilroot=1
    while ceilroot**d<nclasses:ceilroot+=1
    sharp=None if nclasses<2 else Fraction(1,2*(ceilroot-1))
    packing=(capacity is None or nclasses<=capacity) and (mu is None or sharp is None or mu<=sharp)
    need(packing,'normed-space packing inequality failed')
    fmt=lambda v:None if v is None else str(v)
    conflicts=[[i,j] for (i,j),v in target.items() if v==0]
    return {'dimension':d,'point_count':n,'target_count':nclasses,'diameter':str(R),'delta':fmt(delta),'radius_supremum':fmt(margin),'mu':fmt(mu),'local_delta':fmt(min(local) if local else None),'cross_delta':fmt(min(cross) if cross else None),'quotient_conflicts':conflicts,'d2_discriminates':not conflicts,'packing_bound_verified':packing,'packing_capacity':capacity,'sharp_mu_bound':fmt(sharp)}

def cochain_summary(c):
    keys(c,('id','kind','modulus','degree','direction','previous','next','value','n_previous','description'),('id','kind','degree','direction','previous','next','value','n_previous'))
    need(integer(c['degree'])>=0,'cochain degree')
    need(c['direction'] in ('chain','cochain'),'grading direction required')
    kind=c['kind'];need(kind in ('rational','integer','modular'),'coefficient kind')
    need(isinstance(c['value'],list),'cochain value must be a vector')
    val=list(map(rational,c['value']));m=len(val)
    prev,n=matrix(c['previous'],integer(c['n_previous']))
    nxt,k=matrix(c['next'],m)
    need(len(prev)==m,'previous differential rows')
    if kind in ('integer','modular'):
        need(all(x.denominator==1 for row in prev+nxt for x in row) and all(x.denominator==1 for x in val),'integral cochain data')
    if kind=='modular':need(prime(c.get('modulus')),'prime coefficient field')
    else:need('modulus' not in c,'unexpected cochain modulus')
    q=c.get('modulus')
    zero=lambda x: x%q==0 if q else x==0
    need(all(zero(sum(nxt[i][j]*prev[j][h] for j in range(m))) for i in range(len(nxt)) for h in range(n)),'successive differentials do not compose to zero')
    defect=[dot(row,val) for row in nxt]
    if q:defect=[x%q for x in defect]
    closed=all(zero(x) for x in defect)
    return {'degree':c['degree'],'direction':c['direction'],'closed':closed,'defect':[str(x) for x in defect],'class_defined':closed,'boundary_system':'cochain:'+c['id'] if closed else None}

def required_systems(doc):
    systems=list(doc.get('systems',[]))
    for s in systems:system_data(s)
    for c in doc.get('cochains',[]):
        summary=cochain_summary(c)
        if summary['closed']:
            s={'id':'cochain:'+c['id'],'kind':c['kind'],'A':c['previous'],'b':c['value'],'n':c['n_previous']}
            if 'modulus' in c:s['modulus']=c['modulus']
            systems.append(s)
    ids(systems)
    return systems

def frontier(rows,selected=()):
    choices=[r for r in rows if set(selected)<=set(r['absorption'])]
    def dominates(a,b):
        if len(a['cost'])!=len(b['cost']):raise ValueError('cost vectors must have equal arity')
        if (a['mu'] is None)!=(b['mu'] is None):return False
        ge=[set(a['absorption'])>=set(b['absorption'])]
        strict=[set(a['absorption'])>set(b['absorption'])]
        ge.extend(x<=y for x,y in zip(a['cost'],b['cost']))
        strict.extend(x<y for x,y in zip(a['cost'],b['cost']))
        if a['mu'] is not None:
            ge.append(rational(a['mu'])>=rational(b['mu']));strict.append(rational(a['mu'])>rational(b['mu']))
        ge.append(a['lens_fidelity']>=b['lens_fidelity']);strict.append(a['lens_fidelity']>b['lens_fidelity'])
        return all(ge) and any(strict)
    return [a['id'] for a in choices if not any(dominates(b,a) for b in choices if b['id']!=a['id'])]

def structural_summary(doc):
    no_floats(doc)
    keys(doc,('schema','name','description','laws','media','queries','morphisms','atlases','systems','cochains','provenance'),('schema','name','laws','media','queries'))
    need(doc['schema']==SCHEMA,'unsupported schema')
    need(isinstance(doc['name'],str),'name must be string')
    lids=ids(doc['laws']);mids=ids(doc['media']);need(bool(mids),'at least one medium')
    for section in ('morphisms','atlases','systems','cochains'):ids(doc.get(section,[]))
    media={m['id']:m for m in doc['media']}
    for m in media.values():validate_medium(m)
    truth={mid:{l['id']:law_summary(l,m) for l in doc['laws']} for mid,m in media.items()}
    absorption={mid:[lid for lid in lids if truth[mid][lid]['holds']] for mid in mids}
    tiers={mid:{lid:'A' if lid in absorption[mid] else 'U' for lid in lids} for mid in mids}
    need(isinstance(doc['queries'],list),'query list required')
    galois=[]
    for query in doc['queries']:
        need(isinstance(query,list) and len(set(query))==len(query) and set(query)<=set(lids),'law query')
        models=[mid for mid in mids if set(query)<=set(absorption[mid])]
        closure=[lid for lid in lids if all(lid in absorption[mid] for mid in models)]
        galois.append({'input':query,'models':models,'closure':closure,'empty_model_class':not models})
    morphisms={f['id']:morphism_summary(f,media,doc['laws'],truth) for f in doc.get('morphisms',[])}
    atlases={a['id']:atlas_summary(a) for a in doc.get('atlases',[])}
    cochains={c['id']:cochain_summary(c) for c in doc.get('cochains',[])}
    metrics={mid:metric_summary(m['metric']) if 'metric' in m else None for mid,m in media.items()}
    lenses={mid:lens_summary(m['lens']) if 'lens' in m else None for mid,m in media.items()}
    rows=[]
    for mid,m in media.items():
        extra=m.get('extra_cost',[])
        need(isinstance(extra,list),'extra cost list')
        extra=list(map(rational,extra));need(all(x>=0 for x in extra),'costs nonnegative')
        g=metrics[mid]
        cost=[g['dimension'],g['point_count']] if g else [0,0]
        rows.append({'id':mid,'absorption':absorption[mid],'cost':[str(x) for x in cost+extra],'mu':g['mu'] if g else None,'lens_fidelity':int(lenses[mid]['lawful']) if lenses[mid] else 0})
    # Convert cost strings to rationals only while comparing; JSON uses strings.
    numeric=[dict(r,cost=list(map(rational,r['cost']))) for r in rows]
    pareto={'all':frontier(numeric),'queries':[frontier(numeric,q) for q in doc['queries']],'scope':'supplied finite media only','rows':rows}
    required_systems(doc)
    return {'schema':SCHEMA,'input_sha256':digest(doc),'law_truth':truth,'absorption':absorption,'tiers':tiers,'galois':galois,'morphisms':morphisms,'atlases':atlases,'cochains':cochains,'metrics':metrics,'lenses':lenses,'pareto':pareto}

def verify(doc,report):
    no_floats(report)
    expected=structural_summary(doc)
    need(isinstance(report,dict) and set(report)==set(expected)|{'certificates'},'report fields differ')
    for key,value in expected.items():
        need(json.dumps(report[key],sort_keys=True,separators=(',',':'))==json.dumps(value,sort_keys=True,separators=(',',':')),'incorrect derived claim: '+key)
    systems=required_systems(doc)
    need(isinstance(report['certificates'],dict) and set(report['certificates'])=={s['id'] for s in systems},'certificate inventory differs')
    for system in systems:check_certificate(system,report['certificates'][system['id']])

def unique_pairs(pairs):
    d={}
    for k,v in pairs:
        need(k not in d,'duplicate JSON key')
        d[k]=v
    return d

def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'),object_pairs_hook=unique_pairs)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input');parser.add_argument('report')
    args=parser.parse_args()
    try:
        doc,report=read_json(args.input),read_json(args.report)
        verify(doc,report)
        print(json.dumps({'verified':True,'input_sha256':digest(doc),'systems':len(required_systems(doc))},sort_keys=True))
        return 0
    except (ValueError,KeyError,TypeError,IndexError,OverflowError,OSError) as e:
        print(json.dumps({'verified':False,'error':str(e)},sort_keys=True))
        return 1

if __name__=='__main__':
    sys.exit(main())
