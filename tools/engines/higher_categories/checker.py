#!/usr/bin/env python3
"""Q79 independently authored exact certificate checker. Standard library only.

Run from any directory with python3 -I /absolute/path/checker.py CERT --request REQ.
No producer, renderer or sibling module is imported. JSON input is data only.
"""
import argparse
from collections import Counter, deque
from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import sys


class Invalid(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Invalid(message)


def rational(x):
    require(type(x) in (int, str, Fraction), 'rational must be integer or fraction string')
    if isinstance(x,str):
        require(re.fullmatch(r'[+-]?\d+(?:/\d+|\.\d+)?',x) is not None,'unsupported rational literal')
    if type(x) is int:require(abs(x)<=9007199254740991,'use a rational string for a large integer')
    q = Fraction(x)
    require(q.numerator.bit_length() <= 4096 and q.denominator.bit_length() <= 4096, 'rational exceeds cap')
    return q


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def digest(x):
    return hashlib.sha256(canonical(x).encode('utf-8')).hexdigest()


def reduced(word):
    stack = []
    for x in word:
        if stack and stack[-1] == -x:
            stack.pop()
        else:
            stack.append(x)
    return stack


def inverse(word):
    return [-x for x in reversed(word)]


def artin(word, n):
    require(type(n) is int and 1 <= n <= 8, 'strand count')
    images = [[i] for i in range(1, n+1)]
    for g in word:
        require(type(g) is int and 0 < abs(g) < n, 'invalid braid generator')
        i = abs(g)
        substitution = [[j] for j in range(1, n+1)]
        if g > 0:
            substitution[i-1], substitution[i] = [i, i+1, -i], [i]
        else:
            substitution[i-1], substitution[i] = [i+1], [-i-1, i, i+1]
        images = [reduced(y for x in w for y in
                          (substitution[x-1] if x > 0 else inverse(substitution[-x-1])))
                  for w in images]
        require(sum(map(len, images)) <= 1000000, 'Artin image cap')
    return images


def permutation(word, n):
    p = list(range(n))
    for g in word:
        require(type(g) is int and 0 < abs(g) < n, 'invalid braid generator')
        k = abs(g)-1
        p[k], p[k+1] = p[k+1], p[k]
    return p


def leaves(tree):
    if isinstance(tree, str):
        return [tree]
    require(isinstance(tree, list) and len(tree) == 2, 'tree must be a leaf or binary pair')
    return leaves(tree[0]) + leaves(tree[1])


def loday(tree):
    if isinstance(tree, str):
        return []
    a, b = tree
    return loday(a) + [len(leaves(a))*len(leaves(b))] + loday(b)


def enumerate_trees(labels):
    if len(labels) == 1:
        return [labels[0]]
    return [[a,b] for k in range(1, len(labels))
            for a in enumerate_trees(labels[:k]) for b in enumerate_trees(labels[k:])]


def rotations(tree, path=()):
    if isinstance(tree, str):
        return
    a, b = tree
    if isinstance(a, list):
        yield [a[0], [a[1], b]], list(path), 1
    if isinstance(b, list):
        yield [[a, b[0]], b[1]], list(path), -1
    for k in (0,1):
        for t,p,d in rotations(tree[k], path+(k,)):
            yield ([t,b] if k == 0 else [a,t]), p, d


def subtree(tree, path):
    for k in path:
        require(k in (0,1) and isinstance(tree,list), 'bad tree path')
        tree=tree[k]
    return tree


def group_check(table):
    n=len(table)
    require(1 <= n <= 8 and all(isinstance(r,list) and len(r)==n for r in table), 'group table shape')
    require(all(type(x) is int and 0<=x<n for r in table for x in r), 'group table index')
    for a in range(n):
        require(table[0][a] == a == table[a][0], 'group identity is index zero')
        require(any(table[a][b]==table[b][a]==0 for b in range(n)), 'group inverse missing')
    require(all(table[table[a][b]][c]==table[a][table[b][c]]
                for a,b,c in itertools.product(range(n),repeat=3)), 'group multiplication not associative')
    return n


def defect(table, omega, probe):
    n=len(table)
    def w(a,b,c):
        return rational(omega[(a*n+b)*n+c])
    a,b,c,d=probe
    return w(b,c,d)*w(a,table[b][c],d)*w(a,b,c)/(w(table[a][b],c,d)*w(a,b,table[c][d]))


def motion_distance2(p, q):
    """Minimum squared norm of (1-t)p+tq on the closed unit interval."""
    p=list(map(rational,p)); q=list(map(rational,q))
    v=[b-a for a,b in zip(p,q)]
    vv=sum(x*x for x in v)
    t=max(Fraction(0),min(Fraction(1),-sum(a*b for a,b in zip(p,v))/vv)) if vv else Fraction(0)
    return sum((a+t*b)**2 for a,b in zip(p,v))


def nearest(targets, point):
    require(isinstance(point,list) and len(point)==2, 'pointer needs two coordinates')
    p=list(map(rational,point))
    scored=[]
    for t in targets:
        a=t['anchor']
        require(isinstance(a,list) and len(a)==2,'target anchor dimension')
        d=sum((x-rational(y))**2 for x,y in zip(p,a))
        scored.append((d,t))
    if not scored:
        return None
    best=min(x[0] for x in scored)
    winners=[t for d,t in scored if d==best]
    if len(winners)!=1:
        return None
    t=winners[0]
    return {'move':t['move'],'target':t['target'],'distance2':str(best)}


def affine_rank(rows):
    if not rows:
        return -1
    a=[[Fraction(x)-Fraction(y) for x,y in zip(r,rows[0])] for r in rows[1:]]
    return matrix_rank(a)


def matrix_rank(a):
    a=[list(map(Fraction,r)) for r in a]
    if not a:
        return 0
    r=0
    for c in range(len(a[0])):
        k=next((i for i in range(r,len(a)) if a[i][c]), None)
        if k is None:
            continue
        a[r],a[k]=a[k],a[r]
        d=a[r][c]; a[r]=[x/d for x in a[r]]
        for i in range(len(a)):
            if i!=r:
                d=a[i][c]; a[i]=[x-d*y for x,y in zip(a[i],a[r])]
        r+=1
        if r==len(a):
            break
    return r


def path_ends(path, moves):
    require(bool(path), 'empty coherence path requires explicit boundary')
    require(all(x in moves for x in path), 'unknown move in coherence path')
    selected=[moves[x] for x in path]
    require(all(a['target']==b['source'] for a,b in zip(selected,selected[1:])), 'noncomposable coherence path')
    return selected[0]['source'], selected[-1]['target']


def no_booleans(value):
    require(type(value) is not bool,'boolean in numeric or structural data')
    if isinstance(value,dict):
        for x in value.values():no_booleans(x)
    elif isinstance(value,list):
        for x in value:no_booleans(x)


def exact_json_types(value):
    require(type(value) in (dict,list,str,int,bool,type(None)),'floating-point JSON is not exact certificate data')
    if type(value) is int:require(abs(value)<=9007199254740991,'unsafe JSON integer; use a rational string')
    elif isinstance(value,dict):
        require(all(isinstance(k,str) for k in value),'JSON keys must be strings')
        for x in value.values():exact_json_types(x)
    elif isinstance(value,list):
        for x in value:exact_json_types(x)


def claim_types(value):
    flags={'equivalent','coherent','normalized','commutes','terminating','complete_reachable_graph',
           'confluent_from_start','framing_preserved','uncompensated_obstructed','state_cap_reached'}
    if isinstance(value,dict):
        for k,v in value.items():
            if k in flags:require(type(v) is bool or (k=='equivalent' and v is None),'claim flag must be boolean')
            else:claim_types(v)
    elif isinstance(value,list):
        for x in value:claim_types(x)
    else:require(type(value) is not bool,'undeclared boolean claim')


def index_graph(out):
    kind=out['kind']
    geometric=kind in ('associahedron','cochain','permutohedron')
    required={'id','kind','states','moves','faces','claims','d2'}|({'geometry'} if geometric else set())
    require(set(out)==required,'unknown or missing result field')
    data_fields={'planar':{'order','boxes','wires','height','boundary_in','boundary_out'},'scalars':{'disks'},
                 'associahedron':{'tree','coords'},'cochain':{'tree','coords','product'},
                 'permutohedron':{'permutation','coords','inversions'},
                 'braid':{'word','permutation','output_types','artin','exponent','strands','ambient_dimension'},
                 'ribbon':{'points','crossings','writhe','twist','self_linking'},'rewrite':{'word','boxes','wires','height'}}
    base_face={'id','paths','boundary','kind','coherent'}
    face_fields={'associahedron':base_face|{'products','defect'},'cochain':base_face|{'products','defect'},
                 'permutohedron':base_face|{'words'},'rewrite':base_face|{'basis'}}
    for s in out['states']:
        require(set(s)=={'id','label','data'} and set(s['data'])==data_fields[kind],'state data schema')
        no_booleans(s['data'])
    if geometric:no_booleans(out['geometry'])
    no_booleans(out['d2']);claim_types(out['claims'])
    states={s['id']:s for s in out['states']}
    moves={m['id']:m for m in out['moves']}
    require(len(states)==len(out['states']) and len(states)>0, 'duplicate/empty states')
    require(len(moves)==len(out['moves']), 'duplicate move IDs')
    require(len({f['id'] for f in out['faces']})==len(out['faces']), 'duplicate face IDs')
    require(all(isinstance(s['id'],str) and isinstance(s['label'],str) and isinstance(s['data'],dict)
                for s in out['states']), 'state schema')
    for m in out['moves']:
        require(set(m)=={'id','source','target','rule','witness'}, 'move fields')
        require(all(isinstance(m[k],str) for k in ('id','source','target','rule')),'move identifiers must be strings')
        require(m['source'] in states and m['target'] in states,'move endpoint')
        require(isinstance(m['witness'],dict),'move witness')
        no_booleans(m['witness'])
    for f in out['faces']:
        require(kind in face_fields and set(f)==face_fields[kind],'unknown or missing face field')
        require(type(f['coherent']) is bool,'face coherence must be boolean')
        no_booleans({k:v for k,v in f.items() if k!='coherent'})
        require(isinstance(f['id'],str) and isinstance(f['kind'],str),'face identifiers must be strings')
        require(len(f['paths'])==2,'coherence needs two paths')
        require(path_ends(f['paths'][0],moves)==path_ends(f['paths'][1],moves), 'coherence paths not parallel')
        boundary=f['boundary']
        if boundary:
            require(len(boundary)==len(set(boundary)) and all(x in states for x in boundary), 'face boundary vertices')
            actual=Counter(tuple(sorted((moves[m]['source'],moves[m]['target']))) for p in f['paths'] for m in p)
            expected=Counter(tuple(sorted((a,b))) for a,b in zip(boundary,boundary[1:]+boundary[:1]))
            require(actual==expected, 'coherence boundary does not match paths')
    expected=[]
    for s in out['states']:
        ms=[m for m in out['moves'] if m['source']==s['id']]
        if ms:
            expected.append({'source':s['id'],'targets':[
                {'move':m['id'],'target':m['target'],'anchor':[80+60*k,360]} for k,m in enumerate(ms)],
                'delta2':3600 if len(ms)>1 else None,'radius2':900 if len(ms)>1 else None})
    require(out['d2']==expected, 'D2 targets/spacing certificate incorrect')
    return states,moves


def unique_data(states,key):
    result={canonical(s['data'][key]):sid for sid,s in states.items()}
    require(len(result)==len(states), 'duplicate semantic state')
    return result


def same_edges(out, expected):
    actual=[tuple(sorted(e)) for e in out['geometry']['edges']]
    require(len(actual)==len(set(actual)) and set(actual)==expected,'polytope edges incomplete or forged')


def face_vertex_sets(out,moves):
    sets=[]
    for f in out['faces']:
        verts={moves[m][k] for p in f['paths'] for m in p for k in ('source','target')}
        require(verts==set(f['boundary']), 'polygon boundary mismatch')
        sets.append(frozenset(verts))
    require(len(set(sets))==len(sets),'duplicate polygon faces')
    return set(sets)


def verify_planar(req,out,states,moves):
    types=req['types']; generators=req['generators']; lanes=req['lanes']; events=req['events']
    require(len(set(types))==len(types) and all(isinstance(x,str) for x in types),'wire type names')
    require(1<=len(lanes)<=8 and 1<=len(events)<=8,'planar limits')
    require(all(x in types for x in lanes),'boundary wire type')
    for name,g in generators.items():
        require(isinstance(name,str) and set(g)=={'in','out'}, 'generator declaration')
        require(len(g['in'])==len(g['out'])==1 and g['in'][0] in types and g['out'][0] in types,'generator ports')
    ev={e['id']:e for e in events}
    require(len(ev)==len(events),'duplicate event')
    lane_order=[[] for _ in lanes]
    end=list(lanes)
    for e in events:
        k=e['lane']; require(type(k) is int and 0<=k<len(lanes) and e['gen'] in generators, 'event lane/generator')
        g=generators[e['gen']]
        require(end[k]==g['in'][0],'typed event sequence')
        end[k]=g['out'][0]; lane_order[k].append(e['id'])
    seen=unique_data(states,'order')
    orders=[]
    for p in itertools.permutations(ev):
        if all([x for x in p if ev[x]['lane']==k]==v for k,v in enumerate(lane_order)):
            orders.append(p)
    require(set(seen)=={canonical(list(p)) for p in orders},'all typed interleavings required')
    for sid,s in states.items():
        d=s['data']; order=d['order']; h=60*(len(order)+1)
        require(d['height']==h and d['boundary_in']==lanes and d['boundary_out']==end,'planar boundaries')
        boxes=[]
        for r,eid in enumerate(order):
            e=ev[eid]; g=generators[e['gen']]; x=80*(e['lane']+1); y=60*(r+1)
            boxes.append({'event':eid,'gen':e['gen'],'lane':e['lane'],'rect':[x-15,y-10,x+15,y+10],
                          'in':g['in'][0],'out':g['out'][0]})
        require(d['boxes']==boxes,'box coordinates/ports changed')
        wires=[]
        for k in range(len(lanes)):
            x=80*(k+1); prev=f'input:{k}'; y=0; typ=lanes[k]
            for b in boxes:
                if b['lane']!=k: continue
                wires.append({'lane':k,'type':typ,'source':prev,'target':b['event']+':in',
                              'points':[[x,y],[x,b['rect'][1]]]})
                y=b['rect'][3]; prev=b['event']+':out'; typ=b['out']
            wires.append({'lane':k,'type':typ,'source':prev,'target':f'output:{k}','points':[[x,y],[x,h]]})
        require(d['wires']==wires,'wire incidence/typing/coordinates changed')
    actual=[]
    for m in moves.values():
        require(m['rule']=='interchange','unknown planar move')
        a=states[m['source']]['data']['order']; b=states[m['target']]['data']['order']; w=m['witness']; k=w['position']
        require(type(k) is int and 0<=k<len(a)-1,'interchange position')
        require(set(w)=={'position','events'} and w['events']==a[k:k+2], 'interchange event witness')
        require(ev[a[k]]['lane']!=ev[a[k+1]]['lane'],'slide along same wire is forbidden')
        expected=a[:]; expected[k:k+2]=reversed(expected[k:k+2]); require(b==expected,'not an adjacent independent slide')
        actual.append((canonical(a),k))
    required={(canonical(list(p)),k) for p in orders for k in range(len(p)-1) if ev[p[k]]['lane']!=ev[p[k+1]]['lane']}
    require(len(actual)==len(set(actual)) and set(actual)==required,'interchange graph not complete')
    require(out['claims']=={'tier':'A2','interleavings':len(orders),'end_types':end},'planar claims')
    require(not out['faces'],'undeclared planar coherence')


def verify_scalars(req,out,states,moves):
    labs=req['labels']; require(len(labs)==2 and len(set(labs))==2 and all(isinstance(s,str) for s in labs),'scalar labels')
    positions=[[[120,80],[120,200]],[[180,140],[60,140]],[[120,200],[120,80]]]
    require(len(states)==3,'scalar frames')
    ids=[]
    for s,p in zip(out['states'],positions):
        disks=[{'label':l,'center':c,'radius':10,'in':[],'out':[]} for l,c in zip(labs,p)]
        require(s['data']=={'disks':disks},'scalar geometry or arity'); ids.append(s['id'])
    require(len(moves)==2,'scalar movie length')
    for k,m in enumerate(out['moves']):
        require(m['rule']=='scalar_isotopy' and m['source']==ids[k] and m['target']==ids[k+1],'scalar step boundary')
        p=[a-b for a,b in zip(positions[k][0],positions[k][1])]
        q=[a-b for a,b in zip(positions[k+1][0],positions[k+1][1])]
        minimum=motion_distance2(p,q)
        require(minimum>400,'scalar disks collide')
        require(m['witness']=={'minimum_distance2':str(minimum),'minimizer':'1/2'},'scalar continuous separation witness')
    require(out['claims']=={'tier':'A2','commutes':True,'scope':'End(I)'},'EH scope')
    require(not out['faces'],'undeclared scalar face')


def verify_assoc(req,out,states,moves):
    labels=req['leaves']; n=len(labels); m=n-1
    require(3<=n<=6 and len(set(labels))==n and all(isinstance(x,str) for x in labels),'associahedron leaves')
    tree_ids=unique_data(states,'tree')
    expected_trees=enumerate_trees(labels)
    require(set(tree_ids)=={canonical(t) for t in expected_trees},'associahedron trees incomplete')
    for s in states.values():
        d=s['data']; require(leaves(d['tree'])==labels and d['coords']==loday(d['tree']),'Loday coordinates')
    expected_moves=set(); expected_edges=set()
    for sid,s in states.items():
        for t,p,d in rotations(s['data']['tree']):
            target=tree_ids[canonical(t)]
            expected_moves.add((sid,target,tuple(p),d)); expected_edges.add(tuple(sorted((sid,target))))
    actual=[]
    for mv in moves.values():
        w=mv['witness']; require(mv['rule']=='associator' and set(w)=={'path','direction','weight'} and w['weight']=='1','associator witness')
        actual.append((mv['source'],mv['target'],tuple(w['path']),w['direction']))
    require(len(actual)==len(set(actual)) and set(actual)==expected_moves,'rotation graph missing or forged')
    geometry=out['geometry']; require(geometry['dimension']==n-2 and geometry['sum']==m*(m+1)//2,'associahedron affine hull')
    require(set(geometry)=={'dimension','sum','facets','edges'},'associahedron geometry schema')
    facets=[]
    for i in range(m):
        for j in range(i,m):
            if i==0 and j==m-1: continue
            bound=(j-i+1)*(j-i+2)//2
            require(all(sum(s['data']['coords'][i:j+1])>=bound for s in states.values()),'facet inequality violated')
            ids=[sid for sid,s in states.items() if sum(s['data']['coords'][i:j+1])==bound]
            facets.append({'interval':[i,j],'bound':bound,'vertices':ids})
    def fsig(f):
        require(set(f)=={'interval','bound','vertices'} and len(f['vertices'])==len(set(f['vertices'])),'interval facet schema')
        return (tuple(f['interval']),f['bound'],frozenset(f['vertices']))
    require(len(geometry['facets'])==len(facets) and {fsig(f) for f in geometry['facets']}=={fsig(f) for f in facets},'associahedron facets')
    same_edges(out,expected_edges)
    fsets=set()
    for chosen in itertools.combinations(facets,max(0,n-4)):
        vs=set(states)
        for f in chosen: vs.intersection_update(f['vertices'])
        if affine_rank([states[s]['data']['coords'] for s in vs])==2:
            fsets.add(frozenset(vs))
    require(face_vertex_sets(out,moves)==fsets,'missing or extraneous associahedron 2-face')
    sizes=Counter()
    for f in out['faces']:
        k=len(f['boundary']); require(k in (4,5),'associahedron face size'); sizes[str(k)]+=1
        require(f['kind']==('square' if k==4 else 'pentagon') and f.get('coherent') is True
                and f.get('products')==['1','1'] and f.get('defect')=='1','associahedron filler')
    require(out['claims']=={'tier':'L','vertices':len(states),'edges':len(expected_edges),'faces':len(fsets),'face_sizes':dict(sizes)},'associahedron claims')


def inversions(p):
    return sum(a>b for i,a in enumerate(p) for b in p[i+1:])


def verify_permuto(req,out,states,moves):
    n=req['n']; require(type(n) is int and n in (3,4),'permutohedron dimension')
    policy=req.get('higher_coherence','none')
    require(policy in ('none','adjoin_rank3_cell') and (policy=='none' or n==4),'rank-three declaration policy')
    ids=unique_data(states,'permutation')
    require(set(ids)=={canonical(list(p)) for p in itertools.permutations(range(n))},'permutation vertices')
    expected=set(); edge_set=set()
    for sid,s in states.items():
        d=s['data']; p=d['permutation']; coords=[p.index(k)+1 for k in range(n)]
        require(d['coords']==coords and d['inversions']==inversions(p),'permutohedron coordinates/inversions')
        for k in range(n-1):
            q=p[:];q[k],q[k+1]=q[k+1],q[k]; target=ids[canonical(q)]
            expected.add((sid,target,k+1,1 if p[k]<p[k+1] else -1)); edge_set.add(tuple(sorted((sid,target))))
    actual=[]
    for m in moves.values():
        w=m['witness']; require(m['rule']=='crossing' and set(w)=={'index','sign'},'permutohedron move schema')
        actual.append((m['source'],m['target'],w['index'],w['sign']))
    require(len(actual)==len(set(actual)) and set(actual)==expected,'permutohedron crossing graph')
    g=out['geometry'];require(g['dimension']==n-1 and g['sum']==n*(n+1)//2,'permutohedron affine hull')
    require(set(g)==({'dimension','sum','facets','edges'}|({'rank3_cell'} if policy=='adjoin_rank3_cell' else set())),'permutohedron geometry schema')
    facets=[]
    for k in range(1,n):
        for subset in itertools.combinations(range(n),k):
            b=k*(k+1)//2
            require(all(sum(s['data']['coords'][i] for i in subset)>=b for s in states.values()),'permutohedron inequality')
            vs=[sid for sid,s in states.items() if sum(s['data']['coords'][i] for i in subset)==b]
            facets.append({'subset':list(subset),'bound':b,'vertices':vs})
    def sig(f):
        require(set(f)=={'subset','bound','vertices'} and len(f['vertices'])==len(set(f['vertices'])),'permutohedron facet schema')
        return (tuple(f['subset']),f['bound'],frozenset(f['vertices']))
    require(len(g['facets'])==len(facets) and {sig(f) for f in g['facets']}=={sig(f) for f in facets},'permutohedron facets')
    same_edges(out,edge_set)
    fsets={frozenset(states)} if n==3 else {frozenset(f['vertices']) for f in facets}
    require(face_vertex_sets(out,moves)==fsets,'permutohedron faces')
    counts=Counter()
    for f in out['faces']:
        k=len(f['boundary']); counts[str(k)]+=1
        require(k in (4,6) and f['kind']==('yang_baxter' if k==6 else 'far_commutation'),'braid face kind')
        words=[[moves[x]['witness']['sign']*moves[x]['witness']['index'] for x in path] for path in f['paths']]
        require(all(x>0 for w in words for x in w),'face paths must increase inversions')
        require(f['words']==words and artin(words[0],n)==artin(words[1],n) and f['coherent'] is True,'forged Yang-Baxter/far face')
    require(out['claims']=={'tier':'A3','vertices':len(states),'edges':len(edge_set),'faces':len(fsets),'face_sizes':dict(counts)},'permutohedron claims')
    if policy=='adjoin_rank3_cell':
        verify_rank3(out,states,facets,moves)
    else:
        require('rank3_cell' not in g,'undeclared higher coherence cell')


def verify_rank3(out,states,facets,moves):
    cell=out['geometry'].get('rank3_cell')
    require(isinstance(cell,dict) and set(cell)=={'basis','vertex_dimension','direction','oriented_faces','disks','boundary','movies'},'rank-three cell schema')
    require(cell['basis']=='E3_generator' and type(cell['vertex_dimension']) is int and cell['vertex_dimension']==0,'rank-three degree/basis')
    direction=cell['direction'];require(direction==[6,-11,4,1],'rank-three hemisphere direction')
    faces={f['id']:f for f in out['faces']}
    orientation={f['face']:f['orientation'] for f in cell['oriented_faces']}
    require(len(orientation)==len(cell['oriented_faces']) and set(orientation)==set(faces),'oriented spherical facets incomplete')
    membership={frozenset(f['vertices']):f['subset'] for f in facets}
    oriented_edges={};want_disks=[set(),set()]
    for fid,f in faces.items():
        cycle=f['boundary'];subset=membership[frozenset(cycle)]
        normal=[-int(i in subset)+int(3 in subset) for i in range(3)]
        p,q,r=[states[x]['data']['coords'][:3] for x in cycle[:3]]
        a=[y-x for x,y in zip(p,q)];b=[z-y for y,z in zip(q,r)]
        cross=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
        dot=sum(x*y for x,y in zip(cross,normal));require(dot!=0,'degenerate oriented facet')
        sign=1 if dot>0 else -1
        require(type(orientation[fid]) is int and orientation[fid]==sign,'wrong outward face orientation')
        cyc=cycle if sign==1 else list(reversed(cycle))
        oriented_edges[fid]=list(zip(cyc,cyc[1:]+cyc[:1]))
        d=sum(direction[x] for x in subset);require(d!=0,'hemisphere direction parallel to facet')
        want_disks[0 if d<0 else 1].add(fid)
    require(len(cell['disks'])==2 and all(len(d)==len(set(d)) for d in cell['disks']),'disk face multiplicity')
    require([set(d) for d in cell['disks']]==want_disks,'disk hemisphere partition')
    all_oriented=Counter(e for es in oriented_edges.values() for e in es)
    all_edges=Counter(tuple(sorted(e)) for es in oriented_edges.values() for e in es)
    require(all(k==2 for k in all_edges.values()) and all(all_oriented[e]==all_oriented[e[::-1]]==1 for e in all_oriented),'spherical boundary edges must cancel in pairs')
    require(len(states)-len(all_edges)+len(faces)==2,'spherical Euler characteristic')
    rims=[]
    for disk in cell['disks']:
        directed=Counter(e for fid in disk for e in oriented_edges[fid])
        undirected=Counter(tuple(sorted(e)) for fid in disk for e in oriented_edges[fid])
        vertices={v for e in directed for v in e}
        require(all(n in (1,2) for n in undirected.values()),'disk nonmanifold edge incidence')
        require(len(vertices)-len(undirected)+len(disk)==1,'disk Euler characteristic')
        rim=set()
        for e,count in undirected.items():
            a,b=e
            if count==2:require(directed[(a,b)]==directed[(b,a)]==1,'disk interior orientation mismatch')
            else:rim.add((a,b) if directed[(a,b)] else (b,a))
        # Connected facet union and a single directed simple rim.
        reach={disk[0]};todo=[disk[0]]
        while todo:
            f=todo.pop();edges={tuple(sorted(e)) for e in oriented_edges[f]}
            for g in disk:
                if g not in reach and edges & {tuple(sorted(e)) for e in oriented_edges[g]}:reach.add(g);todo.append(g)
        require(len(reach)==len(disk),'disconnected facet disk')
        succ={a:b for a,b in rim};require(len(succ)==len(rim) and len({b for a,b in rim})==len(rim),'rim is not a simple cycle')
        origin=next(iter(succ));current=origin;seen=set()
        while current not in seen:seen.add(current);require(current in succ,'open rim');current=succ[current]
        require(len(seen)==len(rim) and current==origin,'multiple rim cycles')
        require(Counter(len(faces[f]['boundary']) for f in disk)==Counter({6:4,4:3}),'rank-three hemisphere face types')
        rims.append(rim)
    require(rims[0]=={(b,a) for a,b in rims[1]},'hemisphere rims do not match')
    rim=cell['boundary'];require(len(rim)==len(set(rim)) and len(rim)==12,'rank-three rim length')
    require(set(zip(rim,rim[1:]+rim[:1]))==rims[0],'declared common rim is wrong')
    require(len(cell['movies'])==2,'rank-three cell needs two face-pasting movies')
    initial=next(sid for sid,s in states.items() if s['data']['inversions']==0)
    final=next(sid for sid,s in states.items() if s['data']['inversions']==6)
    for movie,disk in zip(cell['movies'],cell['disks']):
        require(set(movie)=={'paths','faces'} and len(movie['paths'])==8 and len(movie['faces'])==7,'rank-three movie shape')
        require(len(set(movie['faces']))==7 and set(movie['faces'])==set(disk),'rank-three movie must use its disk faces once')
        for path in movie['paths']:
            require(len(path)==6 and path_ends(path,moves)==(initial,final),'higher-movie boundary 1-cell')
            require(all(moves[mid]['witness']['sign']==1 for mid in path),'higher-movie paths must be positive')
        for a,b,fid in zip(movie['paths'],movie['paths'][1:],movie['faces']):
            pair=faces[fid]['paths'];valid=False
            for before,after in (pair,pair[::-1]):
                for k in range(len(a)-len(before)+1):
                    if a[k:k+len(before)]==before and b==a[:k]+after+a[k+len(before):]:valid=True
            require(valid,'forged higher-coherence face substitution')
    left,right=cell['movies']
    require(left['paths'][0]==right['paths'][0] and left['paths'][-1]==right['paths'][-1],'higher-movie pair is not parallel')
    boundary_edges={tuple(sorted((moves[mid]['source'],moves[mid]['target'])))
                    for path in (left['paths'][0],left['paths'][-1]) for mid in path}
    require(boundary_edges=={tuple(sorted(e)) for e in rims[0]},'higher movies do not bound the certified disks')


def point_at(points,y):
    y=Fraction(y)
    for a,b in zip(points,points[1:]):
        if a[1]<=y<=b[1]:
            t=(y-a[1])/(b[1]-a[1])
            return [x+t*(z-x) for x,z in zip(a,b)]
    raise Invalid('point outside strand height')


def braid_geometry(data,req):
    n=len(req['strands']);word=data['word'];mode=req['mode']
    if mode==2 and word:
        require(data['strands']==[],'planar crossing is not an embedding')
        return
    strands=data['strands']; require(len(strands)==n,'strand count in geometry')
    height=40*max(1,len(word));dim=4 if mode==4 else 3
    expected=[[[40*(i+1),0,0]+([0] if dim==4 else [])] for i in range(n)]
    order=list(range(n))
    for k in range(max(1,len(word))):
        g=word[k] if word else None
        j=abs(g)-1 if g else -2
        for pos,label in enumerate(order):
            xm=40*(pos+1);xe=xm;z=0
            if pos==j:
                xm+=20;xe+=40;z=10 if g>0 else -10
            elif pos==j+1:
                xm-=20;xe-=40;z=-10 if g>0 else 10
            expected[label].extend([[xm,40*k+20,z]+([0] if dim==4 else []),
                                    [xe,40*k+40,0]+([0] if dim==4 else [])])
        if g:order[j],order[j+1]=order[j+1],order[j]
    rational_curves=[]
    for label,s in enumerate(strands):
        require(s['label']==label and s['type']==req['strands'][label],'strand label/type')
        pts=[[rational(x) for x in p] for p in s['points']]
        require(len(pts)>=2 and all(len(p)==dim for p in pts),'strand point dimension')
        require(pts[0][1]==0 and pts[-1][1]==height and all(a[1]<b[1] for a,b in zip(pts,pts[1:])),'progressive strand height')
        want=[[Fraction(x) for x in p] for p in expected[label]]
        require(all(point_at(want,p[1])==p for p in pts),'strand lies off its certified crossing arcs')
        require(all(point_at(pts,p[1])==p for p in want),'missing geometric crossing vertex')
        rational_curves.append(pts)
    # Independently verify injectivity at every pair of strand segments by a
    # simultaneous linear equation in their common height parameter.
    for a,b in itertools.combinations(rational_curves,2):
        cuts=sorted({p[1] for p in a+b})
        for lo,hi in zip(cuts,cuts[1:]):
            p=[x-y for k,(x,y) in enumerate(zip(point_at(a,lo),point_at(b,lo))) if k!=1]
            q=[x-y for k,(x,y) in enumerate(zip(point_at(a,hi),point_at(b,hi))) if k!=1]
            require(motion_distance2(p,q)>0,'strand collision between frames')


def valid_local_braid(rule,before,after,mode):
    if rule=='R2': return len(before)==2 and before[0]==-before[1] and after==[]
    if rule=='R2_inverse': return before==[] and len(after)==2 and after[0]==-after[1]
    if rule=='symmetric': return mode==4 and len(before)==2 and before[0]==before[1] and after==[]
    if rule=='far': return len(before)==2 and abs(abs(before[0])-abs(before[1]))>1 and after==before[::-1]
    if rule=='R3':
        return (len(before)==3 and before[0]==before[2] and abs(abs(before[0])-abs(before[1]))==1
                and before[0]*before[1]>0 and after==[before[1],before[0],before[1]])
    return False


def verify_braid(req,out,states,moves):
    n=len(req['strands']);mode=req['mode'];start=req['start'];goal=req['goal']
    require(type(mode) is int and mode in (2,3,4) and 1<=n<=8,'braid mode/count')
    require(all(isinstance(x,str) for x in req['strands']),'braid wire types')
    require(len(start)<=24 and len(goal)<=24 and type(req['max_steps']) is int and 0<=req['max_steps']<=8,'braid bounds')
    a0=artin(start,n);a1=artin(goal,n);p0=permutation(start,n);p1=permutation(goal,n)
    for s in states.values():
        d=s['data'];w=d['word'];p=permutation(w,n)
        require(d['permutation']==p and d['artin']==artin(w,n),'braid invariant mismatch')
        require(d['exponent']==sum(1 if x>0 else -1 for x in w),'crossing exponent mismatch')
        require(d['output_types']==[req['strands'][i] for i in p],'braid boundary type mismatch')
        require(d['ambient_dimension']==mode,'wrong ambient dimension')
        braid_geometry(d,req)
    for mv in moves.values():
        w=mv['witness'];k=w['position'];before=w['before'];after=w['after'];rule=mv['rule']
        require(set(w)==({'position','before','after','fan'} if rule=='symmetric' else {'position','before','after'}),'braid witness fields')
        x=states[mv['source']]['data']['word'];y=states[mv['target']]['data']['word']
        require(type(k) is int and 0<=k<=len(x) and x[k:k+len(before)]==before,'braid redex not at declared position')
        require(y==x[:k]+after+x[k+len(before):] and valid_local_braid(rule,before,after,mode),'illegal local braid step')
        if rule=='symmetric':
            fan={'loop':[[1,0,0],[0,1,0],[-1,0,0],[0,-1,0],[1,0,0]],'apex':[0,0,1],
                 'triangles':[[0,1],[1,2],[2,3],[3,4]],'topology':'relative-vector'}
            require(w['fan']==fan,'forged fourth-dimensional contraction fan')
            require(all(motion_distance2(fan['loop'][i],fan['loop'][j])>0 for i,j in fan['triangles']), 'fan boundary crosses zero')
        if mode==3:require(artin(x,n)==artin(y,n),'braid step changes isotopy class')
        else:require(permutation(x,n)==permutation(y,n),'symmetric step changes boundary permutation')
    c=out['claims'];status=c['status']
    require(status in ('movie','separated','unknown','no_planar_embedding'),'braid status')
    state_list=out['states']
    require(state_list[0]['data']['word']==start and state_list[-1]['data']['word']==goal,'braid movie requested endpoints')
    if mode==2 and (start or goal):
        require(status=='no_planar_embedding' and c['equivalent'] is None and c['tier']=='U2' and not moves,'planar obstruction verdict')
    elif status=='movie':
        require(c['equivalent'] is True and c['tier']=='A'+str(mode),'braid movie verdict')
        if mode==2:
            require(not moves and all(not s['data']['word'] for s in states.values()),'planar movie cannot pass through nonembedded crossings')
        require(len(moves)==len(states)-1<=req['max_steps'],'movie step count')
        for i,mv in enumerate(out['moves']):
            require(mv['source']==state_list[i]['id'] and mv['target']==state_list[i+1]['id'],'braid movie order')
    elif status=='separated':
        require(mode in (3,4) and c['equivalent'] is False and c['tier']=='U'+str(mode) and not moves,'braid separation verdict')
        inv='artin' if mode==3 else 'permutation';left=a0 if mode==3 else p0;right=a1 if mode==3 else p1
        require(left!=right and c['obstruction']=={'invariant':inv,'left':left,'right':right},'false braid obstruction')
    elif status=='unknown':
        require(mode in (3,4) and c['equivalent'] is True and c['tier']=='A'+str(mode) and not moves,'unknown search verdict')
        require((a0==a1 if mode==3 else p0==p1),'unknown despite certified distinction')
    else:
        require(False,'invalid planar obstruction')
    search=c.get('search')
    if search is not None:
        require(search['max_steps']==req['max_steps'] and type(search['visited']) is int and search['visited']>=0
                and type(search['max_word_length']) is int and search['max_word_length']>=max(len(start),len(goal)), 'invalid search diagnostics')
    allowed={'status','equivalent','tier','search'}|({'obstruction'} if status=='separated' else set())
    require(set(c).issubset(allowed),'unknown braid claim')
    require(not out['faces'],'undeclared braid face')


def tree_group_value(tree,table,labels,probe):
    if isinstance(tree,str):
        require(tree in labels,'unknown group-valued leaf')
        return probe[labels.index(tree)]
    return table[tree_group_value(tree[0],table,labels,probe)][tree_group_value(tree[1],table,labels,probe)]


def verify_cochain(req,out,states,moves):
    table=req['table'];n=group_check(table);omega=req['omega'];probe=req['probe']
    require(len(omega)==n**3 and all(rational(x)!=0 for x in omega),'cochain values must be nonzero')
    require(all(rational(omega[(a*n+b)*n+c])==1 for a,b,c in itertools.product(range(n),repeat=3) if 0 in (a,b,c)), 'cochain not normalized')
    require(len(probe)==4 and all(type(x) is int and 0<=x<n for x in probe),'cochain probe')
    labs=[f'g{x}@{i}' for i,x in enumerate(probe)]
    ids=unique_data(states,'tree')
    require(set(ids)=={canonical(t) for t in enumerate_trees(labs)},'cochain pentagon trees')
    expected_moves=set()
    for sid,s in states.items():
        t=s['data']['tree'];value=tree_group_value(t,table,labs,probe)
        require(s['data']['coords']==loday(t) and s['data']['product']==value,'cochain diagram typing/product')
        for target,path,direction in rotations(t):
            x=subtree(t,path)
            a,b,c=(x[0][0],x[0][1],x[1]) if direction==1 else (x[0],x[1][0],x[1][1])
            av,bv,cv=[tree_group_value(y,table,labs,probe) for y in (a,b,c)]
            val=rational(omega[(av*n+bv)*n+cv])
            if direction==-1:val=1/val
            expected_moves.add((sid,ids[canonical(target)],tuple(path),direction,str(val)))
    actual=[]
    for mv in moves.values():
        w=mv['witness'];require(mv['rule']=='associator' and set(w)=={'path','direction','weight'},'weighted associator witness')
        actual.append((mv['source'],mv['target'],tuple(w['path']),w['direction'],str(rational(w['weight']))))
    require(len(actual)==len(set(actual)) and set(actual)==expected_moves,'cochain associator steps')
    require(len(out['faces'])==1 and face_vertex_sets(out,moves)=={frozenset(states)},'cochain pentagon face')
    face=out['faces'][0];products=[]
    for path in face['paths']:
        val=Fraction(1)
        for mid in path:val*=rational(moves[mid]['witness']['weight'])
        products.append(val)
    require(face['kind']=='pentagon' and face['products']==list(map(str,products))
            and rational(face['defect'])==products[0]/products[1] and face['coherent']==(products[0]==products[1]),'fake pentagon filler')
    defects=[{'tuple':list(t),'value':str(defect(table,omega,t))} for t in itertools.product(range(n),repeat=4)]
    first=next((d for d in defects if d['value']!='1'),None);coherent=first is None
    require(out['claims']=={'tier':'L' if coherent else 'U','coherent':coherent,'normalized':True,
            'defects':defects,'probe_defect':str(defect(table,omega,probe)),'first_defect':first},'cochain pentagon ledger')
    # The same tree geometry is checked after forgetting scalar edge weights;
    # this does not forget weights in the checks immediately above.
    shape=json.loads(canonical(out))
    for s in shape['states']:s['data'].pop('product')
    for mv in shape['moves']:mv['witness']['weight']='1'
    for f in shape['faces']:f.update({'products':['1','1'],'defect':'1','coherent':True})
    shape['claims']={'tier':'L','vertices':5,'edges':5,'faces':1,'face_sizes':{'5':1}}
    verify_assoc({'leaves':labs},shape,{s['id']:s for s in shape['states']},{m['id']:m for m in shape['moves']})


def crossings(points):
    """Exact transverse crossing records for a closed polygon's xy projection."""
    result=[];n=len(points)
    for i,j in itertools.combinations(range(n),2):
        if j==i+1 or (i==0 and j==n-1):continue
        a,b,c,d=[list(map(rational,p)) for p in (points[i],points[(i+1)%n],points[j],points[(j+1)%n])]
        u=[b[k]-a[k] for k in (0,1)];v=[d[k]-c[k] for k in (0,1)];off=[c[k]-a[k] for k in (0,1)]
        cross=lambda x,y:x[0]*y[1]-x[1]*y[0]
        det=cross(u,v)
        if not det:continue
        s=cross(off,v)/det;t=cross(off,u)/det
        if not(0<s<1 and 0<t<1):continue
        zi=a[2]+s*(b[2]-a[2]);zj=c[2]+t*(d[2]-c[2]);require(zi!=zj,'ribbon centerline self-intersection')
        over=i if zi>zj else j;sign=(1 if det>0 else -1)*(1 if over==i else -1)
        result.append({'edges':[i,j],'parameters':[str(s),str(t)],'over':over,'sign':sign,
                       'point':[str(a[k]+s*u[k]) for k in (0,1)]})
    return result


def verify_ribbon(req,out,states,moves):
    delta=req['delta'];twist=req['twist']
    require(type(delta) is int and delta in (-1,1) and type(twist) is int and abs(twist)<=1000,'ribbon input')
    base=[[40,40,0],[160,40,0],[200,0,0],[0,0,0]]
    curl=[[40,40,0],[160,160,-10*delta],[40,160,0],[160,40,0],[200,0,0],[0,0,0]]
    require(len(states)==3 and len(moves)==1 and not out['faces'],'ribbon state/movie counts')
    ids=[]
    for s,pts,t in zip(out['states'],[base,curl,curl],[twist,twist,twist-delta]):
        ids.append(s['id']);cr=crossings(pts);w=sum(c['sign'] for c in cr)
        require(s['data']=={'points':pts,'crossings':cr,'writhe':w,'twist':t,'self_linking':w+t},'ribbon geometry/framing witness')
    m=out['moves'][0]
    require(m['source']==ids[0] and m['target']==ids[2] and m['rule']=='framed_R1'
            and m['witness']=={'kernel':'standard_R1','delta':delta,'twist_change':-delta},'unsupported ribbon isotopy')
    require(out['claims']=={'tier':'L','uncompensated_obstructed':True,'framing_preserved':True,'delta':delta},'ribbon claims')


def rewrite_edges(word,rules):
    for r in rules:
        a=tuple(r['lhs']);b=tuple(r['rhs'])
        for k in range(len(word)-len(a)+1):
            if word[k:k+len(a)]==a:
                yield word[:k]+b+word[k+len(a):],r['id'],k


def verify_rewrite(req,out,states,moves):
    alphabet=req['alphabet'];rules=req['rules'];start=tuple(req['start'])
    coherence=req.get('coherence','none')
    require(coherence in ('none','adjoin_joining_faces'),'unknown rewrite coherence policy')
    require(1<=len(alphabet)<=16 and len(set(alphabet))==len(alphabet) and all(isinstance(x,str) for x in alphabet),'rewrite alphabet')
    require(len(start)<=16 and all(x in alphabet for x in start),'initial rewrite word')
    require(1<=len(rules)<=64 and len({r['id'] for r in rules})==len(rules),'rewrite rule IDs')
    byrule={r['id']:r for r in rules}
    for r in rules:
        require(0<=len(r['rhs'])<len(r['lhs'])<=16 and all(x in alphabet for x in r['lhs']+r['rhs']),'rules must strictly decrease length')
    reached={start};q=deque([start]);required=set()
    while q:
        w=q.popleft()
        for v,r,k in rewrite_edges(w,rules):
            required.add((w,v,r,k))
            if v not in reached:
                reached.add(v);q.append(v)
                require(len(reached)<=20000,'rewrite reachability cap')
    ids=unique_data(states,'word');require(set(ids)=={canonical(list(w)) for w in reached},'rewrite reachable graph not complete')
    for s in states.values():
        d=s['data'];word=d['word'];boxes=[];wires=[];y=0
        for k,symbol in enumerate(word):
            cy=60*(k+1)
            boxes.append({'symbol':symbol,'rect':[85,cy-10,115,cy+10],'in':'A','out':'A'})
            wires.append({'type':'A','points':[[100,y],[100,cy-10]]});y=cy+10
        h=60*(len(word)+1);wires.append({'type':'A','points':[[100,y],[100,h]]})
        require(d=={'word':word,'boxes':boxes,'wires':wires,'height':h},'unary rewrite diagram typing/geometry')
    actual=[];outgoing={sid:[] for sid in states}
    for mv in moves.values():
        w=mv['witness'];require(mv['rule']=='rewrite' and w['rule'] in byrule,'unknown directed 2-cell')
        rule=byrule[w['rule']]
        require(set(w)=={'rule','position','redex','contractum'} and w['redex']==rule['lhs'] and w['contractum']==rule['rhs'],'rewrite rule forged')
        a=tuple(states[mv['source']]['data']['word']);b=tuple(states[mv['target']]['data']['word']);k=w['position']
        actual.append((a,b,w['rule'],k));outgoing[mv['source']].append(mv['id'])
    require(len(actual)==len(set(actual)) and set(actual)==required,'missing or invalid contextual rewrite')
    normal=[s['id'] for s in out['states'] if not outgoing[s['id']]]
    require(out['claims']=={'tier':'L','terminating':True,'complete_reachable_graph':True,'normal_forms':normal,'coherence_basis':coherence,
            'confluent_from_start':len(normal)==1,'nonjoinable_normal_forms':normal if len(normal)>1 else []},'false normal-form/confluence obstruction')
    def reachable(sid):
        found={sid};queue=deque([sid])
        while queue:
            u=queue.popleft()
            for m in outgoing[u]:
                v=moves[m]['target']
                if v not in found:found.add(v);queue.append(v)
        return found
    reach={sid:reachable(sid) for sid in states};peaks=set()
    if coherence=='adjoin_joining_faces':
        for sid,ms in outgoing.items():
            for a,b in itertools.combinations(ms,2):
                if reach[moves[a]['target']] & reach[moves[b]['target']]:peaks.add(frozenset((a,b)))
    certified=[]
    for f in out['faces']:
        require(f['kind']=='confluence' and f['boundary']==[] and f['coherent'] is True and f.get('basis')=='E3_generator','rewrite coherence face lacks declared E3 basis')
        firsts=frozenset(path[0] for path in f['paths']);require(len(firsts)==2,'confluence needs two distinct initial steps')
        certified.append(firsts)
    require(len(certified)==len(set(certified)) and set(certified)==peaks,'joinable critical peaks lack exact fillers')


def verify(cert,expected_request=None):
    exact_json_types(cert)
    require(set(cert)=={'schema','request','request_sha256','jobs'} and cert['schema']=='q79.certificate.v1','certificate schema')
    req=cert['request']
    no_booleans(req)
    require(isinstance(req,dict) and set(req)=={'schema','id','title','jobs'} and req.get('schema')=='q79.request.v1','request schema')
    require(cert['request_sha256']==digest(req),'input digest mismatch')
    if expected_request is not None:require(req==expected_request,'certificate is bound to a different requested calculus')
    require(isinstance(req['id'],str) and isinstance(req['title'],str),'request metadata')
    jobs=req['jobs']; require(1<=len(jobs)<=64 and len({j['id'] for j in jobs})==len(jobs),'request job IDs/count')
    require(all(isinstance(j['id'],str) and isinstance(j['kind'],str) for j in jobs),'job identifiers must be strings')
    require(len(cert['jobs'])==len(jobs),'job count changed')
    handlers={'planar':verify_planar,'scalars':verify_scalars,'associahedron':verify_assoc,'permutohedron':verify_permuto,
              'braid':verify_braid,'ribbon':verify_ribbon,'rewrite':verify_rewrite,'cochain':verify_cochain}
    input_fields={'planar':{'types','generators','lanes','events'},'scalars':{'labels'},'associahedron':{'leaves'},
                  'permutohedron':{'n'},'braid':{'strands','mode','start','goal','max_steps'},'ribbon':{'delta','twist'},
                  'rewrite':{'alphabet','rules','start'},'cochain':{'table','omega','probe'}}
    totals=Counter();checked=[]
    for j,out in zip(jobs,cert['jobs']):
        require(out['id']==j['id'] and out['kind']==j['kind'] and j['kind'] in handlers,'job dispatch mismatch')
        fields={'id','kind'}|input_fields[j['kind']]
        optional={'higher_coherence'} if j['kind']=='permutohedron' else {'coherence'} if j['kind']=='rewrite' else set()
        require(fields<=set(j)<=fields|optional,'unknown or missing calculus input field')
        if j['kind']=='planar':
            require(all(set(e)=={'id','gen','lane'} for e in j['events']),'event input schema')
        if j['kind']=='rewrite':
            require(all(set(r)=={'id','lhs','rhs'} for r in j['rules']),'rewrite rule input schema')
            require(all(isinstance(r['id'],str) for r in j['rules']),'rewrite rule IDs must be strings')
        states,moves=index_graph(out)
        try:handlers[j['kind']](j,out,states,moves)
        except Invalid as e:raise Invalid(j['id']+': '+str(e)) from e
        for k in ('states','moves','faces'):totals[k]+=len(out[k])
        checked.append({'id':j['id'],'kind':j['kind'],'status':'verified'})
    return {'status':'ok','request_id':req['id'],'request_sha256':cert['request_sha256'],'jobs':checked,'counts':dict(totals)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate',nargs='?')
    parser.add_argument('--request')
    parser.add_argument('--pointer',action='store_true')
    args=parser.parse_args()
    try:
        if args.pointer:
            data=json.load(sys.stdin)
            out={'answers':[nearest(q['targets'],q['point']) for q in data['queries']]}
        else:
            require(args.certificate is not None, 'certificate path required')
            cert=json.loads(Path(args.certificate).read_text(encoding='utf-8'))
            req=json.loads(Path(args.request).read_text(encoding='utf-8')) if args.request else None
            out=verify(cert,req)
        print(json.dumps(out,sort_keys=True))
        return 0
    except (Invalid,KeyError,TypeError,ValueError,IndexError,ZeroDivisionError,RecursionError) as e:
        print(json.dumps({'status':'rejected','reason':str(e)},sort_keys=True),file=sys.stderr)
        return 1


if __name__=='__main__':
    sys.exit(main())
