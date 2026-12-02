#!/usr/bin/env python3
"""Q114 exact finite stochastic/relational and geometric auditor.

All probabilities and optimization calculations use fractions.Fraction.
Run: python engine.py specification.json -o report.json
See SCHEMA.md and PROOFS.md for the exact decision scope.
"""
from collections import deque
from fractions import Fraction
from itertools import combinations
import argparse
import json
import re
import sys

F = Fraction


def rational(x):
    if isinstance(x, bool) or not isinstance(x, (int, str, Fraction)):
        raise ValueError('a rational must be an integer or rational string')
    if isinstance(x,str) and re.fullmatch(r'[+-]?\d+(?:/[+-]?\d+)?',x) is None:
        raise ValueError('rational strings must be integers or integer fractions')
    try:
        if isinstance(x,str) and '/' in x:
            numerator,denominator=x.split('/')
            return F(int(numerator),int(denominator))
        return F(x)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError('invalid rational: ' + repr(x)) from exc


def no_floats(x):
    if isinstance(x, float):
        raise ValueError('JSON floating-point numbers are forbidden; use rational strings')
    if isinstance(x, list):
        for y in x:
            no_floats(y)
    if isinstance(x, dict):
        for y in x.values():
            no_floats(y)


def encode(x):
    if isinstance(x, Fraction):
        return str(x)
    if isinstance(x, (tuple, list)):
        return [encode(y) for y in x]
    if isinstance(x, dict):
        return {k: encode(v) for k, v in x.items()}
    return x


def fields(d, allowed, required=()):
    if not isinstance(d, dict):
        raise ValueError('expected a JSON object')
    unknown = set(d) - set(allowed)
    missing = set(required) - set(d)
    if unknown or missing:
        raise ValueError('unknown fields ' + repr(sorted(unknown)) + '; missing ' + repr(sorted(missing)))


def vector(v, n):
    if not isinstance(v, list) or len(v) != n:
        raise ValueError('wrong vector length')
    return [rational(x) for x in v]


def matrix(m, rows, cols):
    if not isinstance(m, list) or len(m) != rows:
        raise ValueError('wrong matrix row count')
    return [vector(v, cols) for v in m]


def stochastic(m, rows, cols):
    a = matrix(m, rows, cols)
    if any(any(x < 0 for x in row) or sum(row) != 1 for row in a):
        raise ValueError('kernel rows must be nonnegative and sum exactly to 1')
    return a


def dot(x, y):
    return sum((a*b for a,b in zip(x,y)), F(0))


def solve_lp(A, b, E, f, c):
    """Exact two-phase Bland simplex: min c*x, Ax<=b, Ex=f, x>=0.

    Returns a primal/dual optimum, a Farkas infeasibility certificate, or a
    feasible point and improving recession ray. Redundant equalities are legal.
    """
    c = [rational(x) for x in c]
    n = len(c)
    if n == 0:
        raise ValueError('LP must have at least one variable')
    A = [vector(list(row), n) for row in A]
    E = [vector(list(row), n) for row in E]
    b = vector(list(b), len(A)); f = vector(list(f), len(E))
    ma = len(A); m = ma + len(E)
    if m == 0:
        k = next((j for j in range(n) if c[j] < 0), None)
        if k is not None:
            ray = [F(0)]*n; ray[k] = F(1)
            return {'status':'unbounded','x':[F(0)]*n,'ray':ray}
        return {'status':'optimal','x':[F(0)]*n,'value':F(0),'lambda':[],'eta':[]}
    right = b + f
    signs = [F(1) if z >= 0 else F(-1) for z in right]
    art_rows = [i for i in range(m) if i >= ma or right[i] < 0]
    art_index = {i:n+ma+k for k,i in enumerate(art_rows)}
    nv = n + ma + len(art_rows)
    rows = []; basis = []
    for i, original in enumerate(A + E):
        row = [F(0)]*(nv+1)
        for j,z in enumerate(original):
            row[j] = signs[i]*z
        if i < ma:
            row[n+i] = signs[i]
        if i in art_index:
            row[art_index[i]] = F(1)
            basis.append(art_index[i])
        else:
            basis.append(n+i)
        row[-1] = abs(right[i])
        rows.append(row)
    transform = [[F(int(i==j)) for j in range(m)] for i in range(m)]

    def pivot(i,j):
        p = rows[i][j]
        rows[i] = [z/p for z in rows[i]]
        transform[i] = [z/p for z in transform[i]]
        for k in range(m):
            if k == i or rows[k][j] == 0:
                continue
            a = rows[k][j]
            rows[k] = [z-a*w for z,w in zip(rows[k],rows[i])]
            transform[k] = [z-a*w for z,w in zip(transform[k],transform[i])]
        basis[i] = j

    def optimize(cost, allowed):
        while True:
            active = [(i,cost[j]) for i,j in enumerate(basis) if cost[j]]
            basic = set(basis)
            entering = None
            for j in allowed:
                if j in basic:
                    continue
                reduced = cost[j] - sum((v*rows[i][j] for i,v in active), F(0))
                if reduced > 0:
                    entering = j; break
            if entering is None:
                return None
            eligible = [i for i in range(m) if rows[i][entering] > 0]
            if not eligible:
                return entering
            leaving = min(eligible, key=lambda i:(rows[i][-1]/rows[i][entering],basis[i]))
            pivot(leaving,entering)

    def primal():
        x = [F(0)]*nv
        for i,j in enumerate(basis):
            x[j] = rows[i][-1]
        return x

    def multipliers(cost):
        y = [sum((cost[basis[i]]*transform[i][j] for i in range(m)),F(0))*signs[j] for j in range(m)]
        return y[:ma], y[ma:]

    cost1 = [F(0)]*(n+ma)+[F(-1)]*len(art_rows)
    if optimize(cost1, range(nv)) is not None:
        raise ArithmeticError('phase I cannot be unbounded')
    x = primal()
    if sum(x[n+ma:]) > 0:
        lam,eta = multipliers(cost1)
        return {'status':'infeasible','lambda':lam,'eta':eta}
    # Zero artificial basics are pivoted out where possible. Those left have
    # zero coefficients in every nonartificial column and remain zero forever.
    for i in range(m):
        if basis[i] >= n+ma:
            basic = set(basis)
            j = next((j for j in range(n+ma) if j not in basic and rows[i][j]),None)
            if j is not None:
                pivot(i,j)
    cost2 = [-z for z in c]+[F(0)]*(nv-n)
    entering = optimize(cost2,range(n+ma))
    x = primal()
    if entering is not None:
        ray = [F(0)]*nv; ray[entering] = F(1)
        for i,j in enumerate(basis):
            ray[j] = -rows[i][entering]
        return {'status':'unbounded','x':x[:n],'ray':ray[:n]}
    lam,eta = multipliers(cost2)
    return {'status':'optimal','x':x[:n],'value':dot(c,x[:n]),'lambda':lam,'eta':eta}


def group(keys):
    seen = {}; result = []
    for i,key in enumerate(keys):
        if key not in seen:
            seen[key] = len(result); result.append([])
        result[seen[key]].append(i)
    return result


def named(partition, states):
    return [[states[i] for i in block] for block in partition]


def stable_refinement(partition, transitions, kind):
    current = [list(b) for b in partition]
    steps = [[list(b) for b in current]]
    while True:
        refined = []
        for block in current:
            buckets = {}
            for i in block:
                signature = tuple(
                    sum((T[i][j] for j in B),F(0)) if kind == 'markov'
                    else bool(set(B) & T[i])
                    for T in transitions for B in current)
                if signature not in buckets:
                    buckets[signature] = []; refined.append(buckets[signature])
                buckets[signature].append(i)
        if refined == current:
            return current,steps
        current = refined; steps.append([list(b) for b in current])


def quotient(T, P, kind):
    if kind == 'markov':
        return [[sum((T[B[0]][j] for j in D),F(0)) for D in P] for B in P]
    return [[k for k,D in enumerate(P) if set(D)&T[B[0]]] for B in P]


def failure(T, P, kind, states):
    for B in P:
        for i,j in combinations(B,2):
            for D in P:
                if kind == 'markov':
                    a = sum((T[i][k] for k in D),F(0)); b = sum((T[j][k] for k in D),F(0))
                else:
                    a = bool(set(D)&T[i]); b = bool(set(D)&T[j])
                if a != b:
                    return {'states':[states[i],states[j]],'target_block':[states[k] for k in D],'left':a,'right':b}
    return None


def support_separator(i,j,obs,acts,rel):
    if obs[i] != obs[j]:
        return {'actions':[],'observations':[obs[i]],'left':True,'right':False}
    labels = list(dict.fromkeys(obs))
    initial = (frozenset([i]),frozenset([j]))
    seen = {initial}; queue = deque([(initial,[],[obs[i]])])
    while queue:
        (L,R),aw,ow = queue.popleft()
        for a in acts:
            lt = set().union(*(rel[a][k] for k in L)) if L else set()
            rt = set().union(*(rel[a][k] for k in R)) if R else set()
            for o in labels:
                l = frozenset(k for k in lt if obs[k] == o)
                r = frozenset(k for k in rt if obs[k] == o)
                if bool(l) != bool(r):
                    return {'actions':aw+[a],'observations':ow+[o],'left':bool(l),'right':bool(r)}
                if l and (l,r) not in seen:
                    seen.add((l,r)); queue.append(((l,r),aw+[a],ow+[o]))
    return None


def support_level(states,obs,acts,rel):
    n = len(states); eq = [[True]*n for _ in range(n)]; separators = []
    for i,j in combinations(range(n),2):
        w = support_separator(i,j,obs,acts,rel)
        if w is not None:
            eq[i][j] = eq[j][i] = False
            separators.append(dict(states=[states[i],states[j]],**w))
    P = []
    for i in range(n):
        block = next((B for B in P if eq[i][B[0]]),None)
        if block is None:
            P.append([i])
        else:
            block.append(i)
    return {'partition':named(P,states),'separators':separators}


def distribution_basis(obs,acts,T):
    n = len(obs); rows = {}; basis = []; queue = deque()

    def insert(v,aw,ow):
        reduced = list(v)
        for p in sorted(rows):
            z = reduced[p]
            if z:
                reduced = [x-z*y for x,y in zip(reduced,rows[p])]
        p = next((i for i,x in enumerate(reduced) if x),None)
        if p is None:
            return
        z = reduced[p]; rows[p] = [x/z for x in reduced]
        entry = {'actions':aw,'observations':ow,'values':v}
        basis.append(entry); queue.append(entry)

    labels = list(dict.fromkeys(obs))
    for o in labels:
        insert([F(int(t==o)) for t in obs],[],[o])
    while queue:
        w = queue.popleft()
        for a in acts:
            v = [dot(T[a][i],w['values']) for i in range(n)]
            for o in labels:
                insert([v[i] if obs[i]==o else F(0) for i in range(n)],
                       [a]+w['actions'],[o]+w['observations'])
    return basis


def distribution_level(states,obs,acts,T):
    B = distribution_basis(obs,acts,T)
    P = group([tuple(b['values'][i] for b in B) for i in range(len(states))])
    separators = []
    for i,j in combinations(range(len(states)),2):
        w = next((w for w in B if w['values'][i] != w['values'][j]),None)
        if w is not None:
            separators.append({'states':[states[i],states[j]],'actions':w['actions'],
                               'observations':w['observations'],'left':w['values'][i],'right':w['values'][j]})
    return {'partition':named(P,states),'separators':separators,'basis':B}


def epistemic(states,obs,cobs,base,coupled,T,kind):
    n = len(states)
    rel = {a:[{j for j in range(n) if row[j]>0} for row in K] for a,K in T.items()} if kind == 'markov' else T
    features = []; keys = []
    for i in range(n):
        seen = {i}; queue = deque([i])
        while queue:
            j = queue.popleft()
            for a in base:
                for k in rel[a][j]:
                    if k not in seen:
                        seen.add(k); queue.append(k)
        reachable = sorted({obs[k] for k in seen})
        features.append({'state':states[i],'initial':obs[i],'reachable':reachable})
        keys.append((obs[i],tuple(reachable)))
    E0 = {'partition':named(group(obs),states)}
    E1 = {'partition':named(group(keys),states),'features':features}
    ext = list(dict.fromkeys(base+coupled))
    extobs = obs if cobs is None else [json.dumps([a,b],separators=(',',':'),ensure_ascii=False) for a,b in zip(obs,cobs)]
    possible = {'E0':E0,'E1':E1,'E2':support_level(states,obs,base,rel),'E3':support_level(states,extobs,ext,rel)}
    dist = None if kind == 'relation' else {'E0':E0,'E1':E1,'E2':distribution_level(states,obs,base,T),'E3':distribution_level(states,extobs,ext,T)}
    return {'possibilistic':possible,'distributional':dist}


def relation_value(v, sense, rhs):
    if sense == 'eq': return v == rhs
    if sense == 'le': return v <= rhs
    if sense == 'ge': return v >= rhs
    raise ValueError('law sense must be eq, le, or ge')


def parse_laws(raw,n):
    if not isinstance(raw,list): raise ValueError('laws must be a list')
    result = []
    for law in raw:
        fields(law,{'coefficients','sense','rhs','name'},{'coefficients','sense','rhs'})
        if law['sense'] not in {'eq','le','ge'}: raise ValueError('invalid law sense')
        result.append((vector(law['coefficients'],n),law['sense'],rational(law['rhs'])))
    return result


def make_kernel_lp(original,P,request,states):
    n = len(states); n2 = n*n; nv = 2*n2
    A=[]; b=[]; E=[]; f=[]
    def eq(row,rhs): E.append(row);f.append(F(rhs))
    def le(row,rhs): A.append(row);b.append(F(rhs))
    for i in range(nv):
        row=[F(0)]*nv;row[i]=F(1);le(row,1)
    flat=[x for row in original for x in row]
    for i,x in enumerate(flat):
        row=[F(0)]*nv;row[i]=F(1);row[n2+i]=F(-1);le(row,x)
        row=[F(0)]*nv;row[i]=F(-1);row[n2+i]=F(-1);le(row,-x)
    for i in range(n):
        row=[F(0)]*nv
        for j in range(n): row[n*i+j]=F(1)
        eq(row,1)
    for B in P:
        for i in B[1:]:
            for D in P:
                row=[F(0)]*nv
                for j in D: row[n*i+j]=F(1);row[n*B[0]+j]=F(-1)
                eq(row,0)
    laws = parse_laws(request.get('laws',[]),n2)
    for coeff,sense,rhs in laws:
        if sense == 'le': le(coeff+[F(0)]*n2,rhs)
        if sense == 'ge': le([-x for x in coeff]+[F(0)]*n2,-rhs)
    for coeff,sense,rhs in laws:
        if sense == 'eq': eq(coeff+[F(0)]*n2,rhs)
    if 'stationary' in request:
        mu=vector(request['stationary'],n)
        if any(x<0 for x in mu) or sum(mu)!=1: raise ValueError('stationary vector must be a probability')
        for j in range(n):
            row=[F(0)]*nv
            for i in range(n): row[n*i+j]=mu[i]
            eq(row,mu[j])
    if not isinstance(request.get('preserve_support',False),bool): raise ValueError('preserve_support must be boolean')
    if request.get('preserve_support',False):
        for k,x in enumerate(flat):
            if x == 0:
                row=[F(0)]*nv;row[k]=F(1);eq(row,0)
    if 'retract_to' in request:
        legal=request['retract_to']
        if not isinstance(legal,list) or len(set(legal))!=len(legal) or any(x not in states for x in legal):
            raise ValueError('invalid retraction state list')
        L={states.index(x) for x in legal}
        for i in range(n):
            for j in range(n):
                if j not in L:
                    row=[F(0)]*nv;row[n*i+j]=F(1);eq(row,0)
        for x in legal:
            i=states.index(x)
            for j in range(n):
                row=[F(0)]*nv;row[n*i+j]=F(1);eq(row,int(i==j))
    return {'A':A,'b':b,'E':E,'f':f,'c':[F(0)]*n2+[F(1)]*n2}


def law_feasible(K,request,states):
    n=len(states); flat=[x for row in K for x in row]
    if any(not relation_value(dot(a,flat),s,b) for a,s,b in parse_laws(request.get('laws',[]),n*n)):
        return False
    if 'stationary' in request:
        mu=vector(request['stationary'],n)
        if any(sum((mu[i]*K[i][j] for i in range(n)),F(0))!=mu[j] for j in range(n)):
            return False
    if 'retract_to' in request:
        L={states.index(x) for x in request['retract_to']}
        if any(K[i][j] for i in range(n) for j in range(n) if j not in L): return False
        if any(K[i][j]!=int(i==j) for i in L for j in range(n)): return False
    return True


def repair_kernel(request,T,view_values,states,view_report):
    fields(request,{'transition','view','laws','stationary','preserve_support','retract_to'},{'transition','view'})
    action=request['transition'];view=request['view']
    if action not in T or view not in view_values: raise ValueError('unknown repair action or view')
    K=T[action];P=group(view_values[view]);lp=make_kernel_lp(K,P,request,states)
    cert=solve_lp(**lp)
    candidates=[{'id':'enrich','extra_blocks':len(view_report[view]['transitions'][action]['refinement'])-len(P),
                 'l1':F(0),'law_feasible':law_feasible(K,request,states)}]
    kernel=None; cost=None
    if cert['status']=='optimal':
        n=len(states); kernel=[cert['x'][i*n:(i+1)*n] for i in range(n)]
        cost=sum((abs(kernel[i][j]-K[i][j]) for i in range(n) for j in range(n)),F(0))
        if cost!=cert['value']: raise ArithmeticError('non-tight L1 optimum')
        candidates.append({'id':'kernel','extra_blocks':0,'l1':cost,'law_feasible':True})
    elif cert['status']!='infeasible':
        raise ArithmeticError('bounded kernel program cannot be unbounded')
    feasible=[x for x in candidates if x['law_feasible']]
    frontier=[x['id'] for x in feasible if not any(
        y['extra_blocks']<=x['extra_blocks'] and y['l1']<=x['l1'] and
        (y['extra_blocks']<x['extra_blocks'] or y['l1']<x['l1']) for y in feasible)]
    return {'transition':action,'view':view,'status':cert['status'],'lp':lp,'certificate':cert,
            'kernel':kernel,'l1':cost,'candidates':candidates,'pareto_ids':frontier}


def solve_channel(request,T,states):
    fields(request,{'transition','channel'},{'transition','channel'})
    action=request['transition']
    if action not in T: raise ValueError('unknown channel transition')
    raw=request['channel']; n=len(states)
    if not isinstance(raw,list) or not raw or not isinstance(raw[0],list) or not raw[0]: raise ValueError('channel needs columns')
    k=len(raw[0]);V=stochastic(raw,n,k);K=T[action];nv=k*k
    A=[];b=[];E=[];f=[]
    for j in range(nv):
        row=[F(0)]*nv;row[j]=F(1);A.append(row);b.append(F(1))
    for i in range(k):
        row=[F(0)]*nv
        for j in range(k): row[k*i+j]=F(1)
        E.append(row);f.append(F(1))
    for i in range(n):
        for j in range(k):
            row=[F(0)]*nv
            for l in range(k): row[k*l+j]=V[i][l]
            E.append(row);f.append(sum((K[i][l]*V[l][j] for l in range(n)),F(0)))
    lp={'A':A,'b':b,'E':E,'f':f,'c':[F(0)]*nv}; cert=solve_lp(**lp)
    q=None if cert['status']!='optimal' else [cert['x'][i*k:(i+1)*k] for i in range(k)]
    return {'transition':action,'channel':V,'status':cert['status'],'lp':lp,'certificate':cert,'quotient':q}


def parse_labels(values,n):
    if not isinstance(values,list) or len(values)!=n or any(not isinstance(x,str) for x in values):
        raise ValueError('labels must be a string vector indexed by states')
    return list(values)


def audit_system(raw):
    fields(raw,{'kind','states','observations','transitions','base_actions','coupled_actions',
                'coupled_observations','views','repair_requests','channel_requests','tasks'},
                {'kind','states','observations','transitions','base_actions'})
    kind=raw['kind'];states=raw['states']
    if kind not in {'markov','relation'}: raise ValueError('system kind must be markov or relation')
    if not isinstance(states,list) or not states or any(not isinstance(x,str) for x in states) or len(set(states))!=len(states):
        raise ValueError('states must be distinct strings and nonempty')
    n=len(states); index={s:i for i,s in enumerate(states)};obs=parse_labels(raw['observations'],n)
    cobs=parse_labels(raw['coupled_observations'],n) if 'coupled_observations' in raw else None
    transitions=raw['transitions']
    if not isinstance(transitions,dict): raise ValueError('transitions must be an object')
    T={}
    for a,rows in transitions.items():
        if kind=='markov': T[a]=stochastic(rows,n,n)
        else:
            if not isinstance(rows,list) or len(rows)!=n: raise ValueError('wrong relation row count')
            T[a]=[]
            for row in rows:
                if not isinstance(row,list) or any(x not in index for x in row) or len(set(row))!=len(row):
                    raise ValueError('relation rows must list distinct known states')
                T[a].append({index[x] for x in row})
    base=raw['base_actions'];coupled=raw.get('coupled_actions',[])
    for acts in [base,coupled]:
        if not isinstance(acts,list) or len(set(acts))!=len(acts) or any(a not in T for a in acts): raise ValueError('invalid action list')
    views=raw.get('views',{})
    if not isinstance(views,dict): raise ValueError('views must be an object')
    view_report={}
    for name,labels in views.items():
        labels=parse_labels(labels,n);P=group(labels);audits={}
        for a,K in T.items():
            refined,steps=stable_refinement(P,[K],kind)
            bad=failure(K,P,kind,states)
            audits[a]={'commutes':bad is None,'counterexample':bad,'refinement':named(refined,states),
                       'refinement_steps':[named(p,states) for p in steps],'quotient':quotient(K,refined,kind)}
        refined,steps=stable_refinement(P,list(T.values()),kind)
        view_report[name]={'base_partition':named(P,states),'transitions':audits,
                           'simultaneous_refinement':named(refined,states),'simultaneous_steps':[named(p,states) for p in steps]}
    epistemology=epistemic(states,obs,cobs,base,coupled,T,kind)
    requests=raw.get('repair_requests',[]);channels=raw.get('channel_requests',[])
    if not isinstance(requests,list) or not isinstance(channels,list): raise ValueError('requests must be arrays')
    if kind=='relation' and (requests or channels): raise ValueError('LP kernel/channel repair requires markov mode; relations use least refinement')
    result={'kind':kind,'states':states,'views':view_report,'epistemic':epistemology,
            'repairs':[repair_kernel(q,T,views,states,view_report) for q in requests],
            'channels':[solve_channel(q,T,states) for q in channels]}
    if 'tasks' in raw:
        tasks=raw['tasks']
        if not isinstance(tasks,dict): raise ValueError('tasks must map names to state label arrays')
        tasks={a:parse_labels(v,n) for a,v in tasks.items()}
        result['task_decidability']={}
        for protocol,hierarchy in epistemology.items():
            if hierarchy is None: continue
            result['task_decidability'][protocol]={lev:{name:all(len({vals[index[x]] for x in B})==1 for B in data['partition'])
                for name,vals in tasks.items()} for lev,data in hierarchy.items()}
    return result


def audit_catalog(raw):
    fields(raw,{'name','distributions','summary','laws','local_repairs','external_repairs'},
                {'name','distributions','summary','laws'})
    if not isinstance(raw['name'],str): raise ValueError('catalog name must be a string')
    d=raw['distributions']
    if not isinstance(d,list) or not d or not isinstance(d[0],list) or not d[0]: raise ValueError('nonempty distribution catalog required')
    n=len(d);dim=len(d[0]);D=stochastic(d,n,dim)
    if not isinstance(raw['summary'],list): raise ValueError('summary functionals must be an array')
    S=[vector(row,dim) for row in raw['summary']]
    summaries=[[dot(row,p) for row in S] for p in D]
    P=group([tuple(x) for x in summaries]);laws=raw['laws'];parsed=parse_laws(laws,dim)
    names=[law.get('name') for law in laws]
    if any(not isinstance(name,str) for name in names) or len(set(names))!=len(names): raise ValueError('law names must be distinct strings')
    locals_=raw.get('local_repairs',{});externals=raw.get('external_repairs',{})
    for family in [locals_,externals]:
        if not isinstance(family,dict) or not set(family)<=set(names): raise ValueError('unknown repair law')
    reports=[]
    for name,(a,s,rhs) in zip(names,parsed):
        vals=[dot(a,p) for p in D];truth=[relation_value(v,s,rhs) for v in vals]
        bad=None
        for B in P:
            for i,j in combinations(B,2):
                if truth[i]!=truth[j]:
                    bad={'indices':[i,j],'summary':summaries[i],'truth':[truth[i],truth[j]]};break
            if bad is not None: break
        for family in [locals_,externals]:
            if name in family:
                K=stochastic(family[name],n,n)
                if any(K[i][j] for i in range(n) for j in range(n) if not truth[j]): raise ValueError('law repair reaches a false state')
                if any(K[i][j]!=int(i==j) for i in range(n) if truth[i] for j in range(n)): raise ValueError('law repair must fix legal states')
        tier='A' if all(truth) else 'L' if name in locals_ else 'E' if name in externals else 'U'
        reports.append({'name':name,'values':vals,'truth':truth,'ambient':all(truth),
                        'descends':bad is None,'witness':bad,'tier':tier})
    return {'name':raw['name'],'summaries':summaries,'summary_partition':P,'laws':reports,
            'tier_scope':'finite_catalog_declared_protocols','locality_verified':False}


def audit(spec):
    no_floats(spec)
    fields(spec,{'version','system','geometry','law_catalogs','name','description'},{'version'})
    if type(spec['version']) is not int or spec['version']!=1: raise ValueError('version must equal 1')
    if any(not isinstance(spec[k],str) for k in ('name','description') if k in spec):
        raise ValueError('metadata name and description must be strings')
    if not any(k in spec for k in ('system','geometry','law_catalogs')): raise ValueError('no audit section')
    result={'version':1}
    if 'system' in spec: result['system']=audit_system(spec['system'])
    if 'geometry' in spec:
        from geometry import audit_geometry
        result['geometry']=audit_geometry(spec['geometry'])
    if 'law_catalogs' in spec:
        if not isinstance(spec['law_catalogs'],list): raise ValueError('law_catalogs must be an array')
        result['law_catalogs']=[audit_catalog(x) for x in spec['law_catalogs']]
    return encode(result)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('specification');parser.add_argument('-o','--output')
    args=parser.parse_args(argv)
    try:
        with open(args.specification,encoding='utf-8') as h: spec=json.load(h,object_pairs_hook=unique_json_keys,parse_float=lambda s: (_ for _ in ()).throw(ValueError('float literal '+s)))
        report=audit(spec)
        text=json.dumps(report,indent=2,ensure_ascii=False)+'\n'
        if args.output:
            with open(args.output,'w',encoding='utf-8') as h: h.write(text)
        else: sys.stdout.write(text)
    except (ValueError,TypeError,KeyError,ArithmeticError) as exc:
        print('Q114 input or arithmetic error: '+str(exc),file=sys.stderr);return 2
    return 0


def unique_json_keys(pairs):
    result={}
    for key,value in pairs:
        if key in result: raise ValueError('duplicate JSON key: '+key)
        result[key]=value
    return result

if __name__=='__main__':
    sys.exit(main())
