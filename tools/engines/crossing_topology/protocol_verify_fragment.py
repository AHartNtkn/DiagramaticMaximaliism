"""Verifier for finite protocol certificates; independent of producer algorithms."""
import itertools as pv_itertools
import json as pv_json
from fractions import Fraction as PVFraction


def pv_need(condition, message):
    if not condition:
        raise ValueError(message)


def pv_reader(answers, probes):
    size = len(answers)
    pv_need(size > 0 and all(len(p) == size for p in probes), 'reader domain/probe mismatch')
    memo = {}
    def solve(mask):
        if mask in memo:
            return memo[mask]
        indices = [i for i in range(size) if mask >> i & 1]
        if len({pv_token(answers[i]) for i in indices}) <= 1:
            memo[mask] = 0
            return 0
        best = None
        for p in probes:
            partitions = {}
            for i in indices:
                k = pv_token(p[i])
                partitions[k] = partitions.get(k, 0) | (1 << i)
            if len(partitions) <= 1:
                continue
            ds = [solve(m) for m in partitions.values()]
            if None not in ds:
                proposed = 1 + max(ds)
                best = proposed if best is None else min(best, proposed)
        memo[mask] = best
        return best
    return solve((1 << size) - 1)


def verify_protocol(cert):
    model, claimed = cert['model'], cert['result']
    states = model['states']
    pv_need(isinstance(states, list) and states, 'empty finite family')
    names = [s['id'] for s in states]
    pv_need(all(isinstance(x, str) for x in names) and len(set(names)) == len(names), 'invalid ids')
    n = len(names); idx = {x:i for i,x in enumerate(names)}
    cues = len(states[0]['cues'])
    for s in states:
        pv_need(isinstance(s['semantic'],str), 'invalid semantic id')
        pv_need(type(s['burden']) is int and s['burden'] >= 0, 'invalid feature count')
        pv_need(len(s['cues']) == cues and all(type(v) is bool for v in s['cues']), 'invalid cue vector')
    r = [[i == j for j in range(n)] for i in range(n)]
    edge_set = set()
    for e in model['moves']:
        pv_need(len(e) == 2 and all(x in idx for x in e), 'bad move')
        a,b = (idx[x] for x in e)
        pv_need(states[a]['semantic'] == states[b]['semantic'], 'unsound legal move')
        r[a][b] = True; edge_set.add(tuple(e))
    for k in range(n):
        for i in range(n):
            if r[i][k]:
                for j in range(n):
                    r[i][j] = r[i][j] or r[k][j]
    pv_need(set(claimed['states']) == set(names), 'state reports incomplete')
    for i,s in enumerate(states):
        a = claimed['states'][names[i]]
        mu = min(t['burden'] for t in states if t['semantic'] == s['semantic'])
        nu = min(states[j]['burden'] for j in range(n) if r[i][j])
        expected = {'fiber_minimum':mu,'sector_minimum':nu,'sector_gap':nu-mu,'removable_excess':s['burden']-nu}
        pv_need(all(type(a[k]) is int for k in expected),'count claims must be integers')
        pv_need({k:a[k] for k in expected} == expected, 'false count decomposition')
        path = a['path_to_minimum']
        pv_need(path and path[0] == names[i] and all(x in idx for x in path), 'bad witness path')
        pv_need(all((x,y) in edge_set for x,y in zip(path,path[1:])), 'illegal witness step')
        pv_need(states[idx[path[-1]]]['burden'] == nu, 'path misses sector minimum')
    sensitive=[]
    for e in model['edits']:
        pv_need(len(e)==2 and all(x in idx for x in e), 'bad edit')
        sensitive.append(states[idx[e[0]]]['semantic'] != states[idx[e[1]]]['semantic'])
    pv_need(all(type(x) is bool for x in claimed['edits']) and claimed['edits'] == sensitive, 'false semantic edit classification')
    pv_need(model['target'] in idx, 'bad target')
    target = states[idx[model['target']]]
    positive = [j for j,v in enumerate(target['cues']) if v]
    wrong = [s for s in states if pv_token(s['answer']) != pv_token(target['answer'])]
    sufficient = set()
    for bits in range(1 << len(positive)):
        choice = frozenset(positive[j] for j in range(len(positive)) if bits >> j & 1)
        if all(any(not s['cues'][j] for j in choice) for s in wrong):
            sufficient.add(choice)
    minimal = {c for c in sufficient if not any(d < c for d in sufficient)}
    pv_need(all(all(type(j) is int for j in v) for v in claimed['minimal_certificates']), 'certificate indices must be integers')
    actual = {frozenset(v) for v in claimed['minimal_certificates']}
    pv_need(len(actual)==len(claimed['minimal_certificates']) and actual==minimal, 'false minimal certificates')
    union = set().union(*minimal) if minimal else set()
    expected=[]
    for j in range(cues):
        expected.append('NotTrue' if not target['cues'][j] else
                        'Universal' if all(s['cues'][j] for s in states) else
                        'Discriminative' if j in union else 'Incidental')
    pv_need(expected == claimed['warrant'], 'false Q58 warrants')
    answers = [s['answer'] for s in states]
    scalar = model['scalar_probes']; spatial = model['spatial_probes']
    expected = {'scalar':pv_reader(answers,scalar), 'scalar_plus_spatial':pv_reader(answers,scalar+spatial)}
    pv_need(all(v is None or type(v) is int for v in claimed['reader'].values()) and claimed['reader']==expected, 'false optimal reader cost')
    return {'id':cert['id'],'states':n,'reader':expected,'warrant':claimed['warrant']}


def pv_group(perms):
    pv_need(isinstance(perms,list) and perms, 'empty symmetry list')
    group = {tuple(x) for x in perms}
    n = len(perms[0])
    pv_need(len(group)==len(perms) and tuple(range(n)) in group, 'group identity/duplicates')
    for a in group:
        pv_need(len(a)==n and all(type(v) is int for v in a) and set(a)==set(range(n)), 'invalid permutation')
        for b in group:
            pv_need(tuple(a[b[i]] for i in range(n)) in group, 'symmetries not closed')
    return group


def verify_pareto(cert):
    rows = cert['candidates']
    pv_need(rows and len({r['id'] for r in rows})==len(rows), 'invalid Pareto ids')
    data=[]
    for r in rows:
        pv_need(all(type(x) in (str,int) for x in r['costs']), 'Pareto costs must be exact rationals')
        costs=tuple(PVFraction(x) for x in r['costs'])
        pv_need(all(v>=0 for v in costs), 'negative cost')
        data.append((costs,set(r['laws']),pv_group(r['symmetries'])))
    pv_need(len({len(d[0]) for d in data})==1, 'cost dimension mismatch')
    pv_need(len({len(next(iter(d[2]))) for d in data})==1, 'symmetry action mismatch')
    frontier=[]
    for j,(costs,laws,group) in enumerate(data):
        dominated=False
        for k,(other,olaws,ogroup) in enumerate(data):
            if k != j and all(a<=b for a,b in zip(other,costs)) and laws<=olaws and group<=ogroup:
                if costs!=other or laws!=olaws or group!=ogroup:
                    dominated=True
        if not dominated:
            frontier.append(rows[j]['id'])
    pv_need(cert['frontier']==frontier, 'false Pareto frontier')
    return {'id':cert['id'],'frontier':frontier}


def verify_spatial_graph(cert):
    n=cert['n']; edges=cert['edges']; points=cert['points']
    pv_need(type(n) is int and n>=1 and len(points)==n,'bad spatial graph order')
    pv_need(all(len(p)==3 and all(type(x) is int for x in p) for p in points),'spatial coordinates must be exact integers')
    pv_need(points==[[i,i*i,i*i*i] for i in range(n)], 'spatial graph is not declared moment curve')
    normalized=set()
    for e in edges:
        pv_need(len(e)==2 and all(type(x) is int and 0<=x<n for x in e) and e[0]!=e[1], 'invalid spatial edge')
        normalized.add(tuple(sorted(e)))
    pv_need(len(normalized)==len(edges), 'duplicate spatial edge')
    # Vandermonde determinant is nonzero for every four distinct parameters.
    # For three points the (1,t,t²) minor is likewise nonzero.
    for selected in pv_itertools.combinations(range(n),4):
        det=1
        for a,b in pv_itertools.combinations(selected,2):det*=b-a
        pv_need(det!=0,'coplanar disjoint spatial segments')
    pv_need(type(cert['crossings']) is int and type(cert['ambient_dimension']) is int and cert['crossings']==0 and cert['ambient_dimension']==3,'false spatial burden')
    return {'id':cert['id'],'crossings':0,'ambient_dimension':3}


def verify_incidence_readers(incidence, readers, view_index=0):
    pv_need([c['id'] for c in readers]==['point_on_support','levi_marked_star_connectivity'], 'reader catalogue changed')
    labels=incidence['points'];blocks=incidence['blocks'];view=incidence['realizations'][view_index]
    xy={p:tuple(pv_q(x) for x in view['points'][p]) for p in labels}
    direct=[];stars=[];expected=[];case_ids=[]
    max_degree=max(len(b['points']) for b in blocks)
    for b in blocks:
        primitive=view['primitives'][b['id']]
        if primitive['kind']=='circle':
            coeff=[pv_q('1')]+list(map(pv_q,primitive['equation']))
        else:
            u,v=(xy[p] for p in primitive['endpoints'])
            coeff=[pv_q('0'),pv_qplus(u[1],pv_qminus(v[1])),pv_qplus(v[0],pv_qminus(u[0])),pv_qplus(pv_qtimes(u[0],v[1]),pv_qminus(pv_qtimes(v[0],u[1]))) ]
        endpoints=sorted(labels.index(p) for p in b['points'])
        for p in labels:
            x,y=xy[p]
            val=pv_qsum([pv_qtimes(coeff[0],pv_qsum([pv_qtimes(x,x),pv_qtimes(y,y)])),pv_qtimes(coeff[1],x),pv_qtimes(coeff[2],y),coeff[3]])
            answer=(val==pv_q('0'))
            pv_need(answer==(p in b['points']), 'reader incidence bridge false')
            direct.append([pv_qcode(x),pv_qcode(y)]+list(map(pv_qcode,coeff)))
            # Geometric star: apex=(0,2), endpoints=(i,0), highlighted p=(j,0).
            # The apex cannot be a selected point; incidence iff one endpoint equals j.
            j=labels.index(p)
            connected=any(j==i for i in endpoints)
            pv_need(connected==answer,'star connectivity bridge false')
            stars.append([j]+endpoints+[None]*(max_degree-len(endpoints)))
            expected.append(answer);case_ids.append(b['id']+':'+p)
    reports=[]
    for cert,rows in zip(readers,[direct,stars]):
        model=cert['model']
        wanted=[{'id':key,'semantic':key,'burden':0,'answer':value,'cues':[value]} for key,value in zip(case_ids,expected)]
        pv_need(pv_token(model['states'])==pv_token(wanted) and model['moves']==[] and model['edits']==[], 'reader states altered')
        pv_need(pv_token(model['scalar_probes'])==pv_token([list(c) for c in zip(*rows)]), 'reader scalar probes altered')
        pv_need(pv_token(model['spatial_probes'])==pv_token([expected]), 'reader spatial probes altered')
        pv_need(model['target']==case_ids[expected.index(True)], 'reader target changed')
        pv_need(cert['primitive']==cert['id'],'unknown spatial primitive')
        pv_need(cert['selector_contract']=='the chosen mark and chosen primitive/star are visibly highlighted; labels are opaque, not numeric probes','reader selector changed')
        reports.append(verify_protocol(cert))
    return reports


def pv_q(value):
    if isinstance(value,list):
        pv_need(len(value)==2, 'bad quadratic scalar')
        return (PVFraction(value[0]),PVFraction(value[1]))
    return (PVFraction(value),PVFraction(0))


def pv_qplus(x,y):return (x[0]+y[0],x[1]+y[1])


def pv_qminus(x):return (-x[0],-x[1])


def pv_qtimes(x,y):return (x[0]*y[0]+3*x[1]*y[1],x[0]*y[1]+x[1]*y[0])


def pv_qsum(values):
    a=b=PVFraction(0)
    for x,y in values:a+=x;b+=y
    return (a,b)


def pv_qcode(x):return str(x[0]) if x[1]==0 else [str(x[0]),str(x[1])]


def pv_token(value):
    return pv_json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)
