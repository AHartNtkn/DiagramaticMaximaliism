#!/usr/bin/env python3
"""Q64: exact structural synthesis. Python standard library only."""
import argparse
import hashlib
import itertools
import json
import math
import re
import sys
from fractions import Fraction as Q
from functools import lru_cache


def need(test, message):
    if not test:
        raise ValueError(message)


def integer(x):
    return type(x) is int


def rat(x):
    need(isinstance(x, str) and re.fullmatch(r'-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?', x), 'invalid rational')
    q = Q(x)
    need(str(q) == x, 'noncanonical rational')
    return q


def ids(xs):
    need(isinstance(xs, list) and all(isinstance(x,str) for x in xs) and len(set(xs)) == len(xs), 'invalid identifiers')


def keys(x, expected):
    need(isinstance(x,dict) and set(x) == set(expected.split()), 'unexpected record keys')


def shape(a, n, m, valid):
    need(isinstance(a,list) and len(a)==n and all(isinstance(r,list) and len(r)==m for r in a), 'matrix shape')
    need(all(valid(x) for r in a for x in r), 'matrix entry')


def members(mask, n):
    return [i for i in range(n) if mask >> i & 1]


def mask_of(xs):
    return sum(1 << i for i in set(xs))


def move(mask, perm):
    return mask_of(perm[i] for i in members(mask,len(perm)))


def trim(p):
    p = list(p)
    while len(p)>1 and p[-1]==0:
        p.pop()
    return p or [Q(0)]


def padd(p,q):
    return trim([(p[i] if i<len(p) else Q(0))+(q[i] if i<len(q) else Q(0)) for i in range(max(len(p),len(q)))])


def pmul(p,q):
    a=[Q(0)]*(len(p)+len(q)-1)
    for i,x in enumerate(p):
        for j,y in enumerate(q):
            a[i+j]+=x*y
    return trim(a)


def pdiv(p,q):
    p,q=trim(p),trim(q)
    need(q != [0], 'zero polynomial divisor')
    out=[Q(0)]*max(1,len(p)-len(q)+1)
    while p != [0] and len(p)>=len(q):
        k=len(p)-len(q); v=p[-1]/q[-1]; out[k]+=v
        for i,x in enumerate(q):
            p[k+i]-=v*x
        p=trim(p)
    return trim(out),p


def peval(p,x):
    y=Q(0)
    for a in reversed(p):
        y=y*x+a
    return y


def rref(rows, n):
    a=[list(map(Q,r)) for r in rows]
    k=0; piv=[]
    for j in range(n):
        s=next((s for s in range(k,len(a)) if a[s][j]),None)
        if s is None:
            continue
        a[k],a[s]=a[s],a[k]
        v=a[k][j]; a[k]=[x/v for x in a[k]]
        for s in range(len(a)):
            if s != k and a[s][j]:
                v=a[s][j]; a[s]=[x-v*y for x,y in zip(a[s],a[k])]
        piv.append(j); k+=1
        if k==len(a):
            break
    return [r for r in a if any(r)],piv


def nullspace(rows,n):
    a,piv=rref(rows,n)
    basis=[]
    for j in range(n):
        if j not in piv:
            v=[Q(0)]*n; v[j]=Q(1)
            for k,p in enumerate(piv):
                v[p]=-a[k][j]
            basis.append(v)
    return rref(basis,n)[0]


def solve_square(a,b):
    n=len(a)
    rows,piv=rref([r+[v] for r,v in zip(a,b)],n)
    need(piv==list(range(n)), 'primitive powers do not span')
    return [r[n] for r in rows]


def in_span(v,basis):
    return len(rref(basis+[v],len(v))[0])==len(basis)


def qmv(a,v):
    return [sum((x*y for x,y in zip(r,v)),Q(0)) for r in a]


def qmm(a,b):
    return [[sum((a[i][k]*b[k][j] for k in range(len(b))),Q(0)) for j in range(len(b[0]))] for i in range(len(a))]


def qenc(v):
    return [str(x) for x in v]


def qmat(a):
    return [qenc(r) for r in a]


def divisors(k):
    k=abs(k); ds=[]
    for i in range(1,math.isqrt(k)+1):
        if k%i==0:
            ds.append(i)
            if i*i!=k: ds.append(k//i)
    return sorted(ds)


def irreducible(p):
    """Complete Kronecker decision over Q, including nonintegral monic p."""
    p=trim(p); n=len(p)-1
    if n<1: return False
    if n==1: return True
    den=math.lcm(*(x.denominator for x in p))
    ints=[int(x*den) for x in p]
    gcd=math.gcd(*ints); ints=[x//gcd for x in ints]
    samples=[]
    radius=max(5,n+1)
    for a in range(-radius,radius+1):
        v=int(peval(ints,a))
        if v:
            ds=divisors(v)
            samples.append((len(ds),abs(v),a,tuple(ds+[-x for x in ds])))
    samples.sort()
    need(len(samples)>=n//2+1, 'insufficient interpolation points')
    for d in range(1,n//2+1):
        chosen=samples[:d+1]; xs=[s[2] for s in chosen]
        lag=[]
        for j,x in enumerate(xs):
            q=[Q(1)]
            for k,y in enumerate(xs):
                if k!=j: q=[v/Q(x-y) for v in pmul(q,[-Q(y),Q(1)])]
            lag.append(q)
        for ys in itertools.product(*(s[3] for s in chosen)):
            q=[sum((Q(ys[j])*lag[j][k] for j in range(d+1)),Q(0)) for k in range(d+1)]
            if q[-1]>0 and all(x.denominator==1 for x in q) and pdiv(list(map(Q,ints)),q)[1]==[0]:
                return False
    return True


@lru_cache(None)
def cyclotomic(m):
    need(integer(m) and m>0, 'positive cyclotomic index required')
    p=[Q(-1)]+[Q(0)]*(m-1)+[Q(1)]
    for d in range(1,m):
        if m%d==0:
            p,rem=pdiv(p,cyclotomic(d)); need(rem==[0], 'cyclotomic division')
    return tuple(p)


class Field:
    def __init__(self,m):
        self.m=m; self.p=cyclotomic(m); self.d=len(self.p)-1
        self.zero=(Q(0),)*self.d; self.one=(Q(1),)+(Q(0),)*(self.d-1)
        z=self.reduce([Q(0),Q(1)])
        self.star_powers=[self.pow(z,(-i)%m) for i in range(self.d)]

    def reduce(self,p):
        p=pdiv(p,self.p)[1]
        return tuple(p+[Q(0)]*(self.d-len(p)))

    def parse(self,x):
        need(isinstance(x,list) and len(x)==self.d, 'cyclotomic coefficient length')
        return tuple(rat(v) for v in x)

    def scalar(self,x):
        return (Q(x),)+(Q(0),)*(self.d-1)

    def add(self,a,b): return tuple(x+y for x,y in zip(a,b))
    def neg(self,a): return tuple(-x for x in a)
    def mul(self,a,b): return self.reduce(pmul(a,b))
    def scale(self,a,q): return tuple(x*q for x in a)

    def sum(self,xs):
        v=self.zero
        for x in xs: v=self.add(v,x)
        return v

    def pow(self,a,n):
        v=self.one
        while n:
            if n&1: v=self.mul(v,a)
            a=self.mul(a,a); n//=2
        return v

    def star(self,a):
        return self.sum(self.scale(p,q) for p,q in zip(self.star_powers,a))

    def dot(self,a,b,w):
        return self.sum(self.scale(self.mul(x,self.star(y)),v) for x,y,v in zip(a,b,w))

    def mv(self,a,v):
        return [self.sum(self.mul(x,y) for x,y in zip(r,v)) for r in a]

    def mm(self,a,b):
        return [[self.sum(self.mul(a[i][k],b[k][j]) for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]

    def ident(self,n): return [[self.one if i==j else self.zero for j in range(n)] for i in range(n)]
    def enc(self,x): return qenc(x)
    def vector(self,v): return [self.enc(x) for x in v]
    def matrix(self,a): return [self.vector(r) for r in a]


def relation_report(r):
    n,m=len(r['left']),len(r['right']); rows=[mask_of(j for j in range(m) if r['matrix'][i][j]) for i in range(n)]
    cs=[]
    for a in range(1<<n):
        b=(1<<m)-1
        for i in members(a,n): b &= rows[i]
        closed=mask_of(i for i in range(n) if rows[i]&b==b)
        if closed==a: cs.append([a,b])
    covers=[[i,j] for i,(a,_) in enumerate(cs) for j,(b,_) in enumerate(cs)
            if a!=b and a&b==a and not any(a!=c!=b and a&c==a and c&b==c for c,_ in cs)]
    return dict(id=r['id'],concepts=cs,covers=covers)


def topology_report(r):
    n,m=len(r['left']),len(r['right']); full=(1<<n)-1
    columns=[mask_of(i for i in range(n) if r['matrix'][i][j]) for j in range(m)]
    ops=sorted(set(columns)); s=set(ops)
    valid=len(ops)==m and 0 in s and full in s and all(a|b in s and a&b in s for a in ops for b in ops)
    if not valid: return dict(id=r['id'],valid=False)
    order=[mask_of(j for j in range(n) if all(not(u>>i&1) or u>>j&1 for u in ops)) for i in range(n)]
    quotient=sorted(set(mask_of(j for j in range(n) if order[i]>>j&1 and order[j]>>i&1) for i in range(n)))
    return dict(id=r['id'],valid=True,opens=ops,closed=sorted(full^u for u in ops),order=order,quotient=quotient)


def group_report(o):
    t=o['table']; n=len(t)
    e=next((e for e in range(n) if all(t[e][i]==i==t[i][e] for i in range(n))),None)
    if e is None or any(t[t[i][j]][k]!=t[i][t[j][k]] for i,j,k in itertools.product(range(n),repeat=3)):
        return dict(id=o['id'],valid=False)
    inv=[next((j for j in range(n) if t[i][j]==e==t[j][i]),None) for i in range(n)]
    if None in inv: return dict(id=o['id'],valid=False)
    sub=[a for a in range(1<<n) if a>>e&1 and all(a>>t[i][j]&1 for i in members(a,n) for j in members(a,n))]
    conjugations=[[t[t[g][x]][inv[g]] for x in range(n)] for g in range(n)]
    auto=[list(p) for p in itertools.permutations(range(n)) if p[e]==e and all(p[t[i][j]]==t[p[i]][p[j]] for i in range(n) for j in range(n))]
    normal=[a for a in sub if all(move(a,p)==a for p in conjugations)]
    characteristic=[a for a in sub if all(move(a,p)==a for p in auto)]
    orbits=sorted(set(tuple(sorted(set(move(a,p) for p in conjugations))) for a in sub))
    quotients=[]
    for a in normal:
        cosets=sorted(set(mask_of(t[g][h] for h in members(a,n)) for g in range(n)))
        reps=[members(c,n)[0] for c in cosets]
        loc={x:i for i,c in enumerate(cosets) for x in members(c,n)}
        qt=[[loc[t[g][h]] for h in reps] for g in reps]
        quotients.append(dict(kernel=a,cosets=cosets,table=qt))
    return dict(id=o['id'],valid=True,identity=e,inverses=inv,subgroups=sub,conjugations=conjugations,
                automorphisms=auto,normal=normal,characteristic=characteristic,orbits=[list(x) for x in orbits],quotients=quotients)


def action_report(a,o,g):
    t=a['table']; n=len(a['points']); gn=len(o['elements'])
    valid=g['valid'] and all(sorted(p)==list(range(n)) for p in t)
    valid=valid and t[g['identity']]==list(range(n)) and all(t[o['table'][i][j]][x]==t[i][t[j][x]] for i in range(gn) for j in range(gn) for x in range(n))
    if not valid: return dict(id=a['id'],valid=False)
    orbits=sorted(set(mask_of(t[h][x] for h in range(gn)) for x in range(n)))
    return dict(id=a['id'],valid=True,orbits=orbits,fixed=[mask_of(x for x in range(n) if p[x]==x) for p in t])


def algebra_report(a,o,g):
    need(g['valid'], 'algebra action requires a group')
    n=len(a['basis']); gn=len(o['elements']); need(n==gn and n>0,'degree and automorphism count differ')
    unit=list(map(rat,a['unit'])); product=[[list(map(rat,v)) for v in row] for row in a['product']]
    matrices=[[[rat(x) for x in r] for r in m] for m in a['matrices']]
    eye=[[Q(i==j) for j in range(n)] for i in range(n)]; basis=eye
    def mul(u,v):
        return [sum((u[i]*v[j]*product[i][j][k] for i in range(n) for j in range(n)),Q(0)) for k in range(n)]
    need(all(mul(unit,e)==e for e in basis),'algebra unit')
    need(all(product[i][j]==product[j][i] for i in range(n) for j in range(n)),'algebra commutativity')
    need(all(mul(product[i][j],basis[k])==mul(basis[i],product[j][k]) for i,j,k in itertools.product(range(n),repeat=3)),'algebra associativity')
    need(matrices[g['identity']]==eye and len({tuple(tuple(r) for r in m) for m in matrices})==gn,'distinct algebra automorphisms')
    need(all(qmm(matrices[i],matrices[j])==matrices[o['table'][i][j]] for i in range(gn) for j in range(gn)),'linear action law')
    need(all(qmv(m,unit)==unit and all(qmv(m,product[i][j])==mul(qmv(m,basis[i]),qmv(m,basis[j])) for i in range(n) for j in range(n)) for m in matrices),'algebra automorphism law')
    u=list(map(rat,a['primitive'])); powers=[unit]
    for _ in range(n): powers.append(mul(powers[-1],u))
    coeff=solve_square([list(col) for col in zip(*powers[:-1])],powers[-1])
    poly=[-x for x in coeff]+[Q(1)]
    need(irreducible(poly),'primitive polynomial is reducible')
    roots=[list(map(rat,v)) for v in a['roots']]
    need(len({tuple(v) for v in roots})==len(roots),'duplicate roots')
    root_perms=[]
    for m in matrices:
        images=[qmv(m,v) for v in roots]
        need(all(v in roots for v in images),'root set is not stable')
        root_perms.append([roots.index(v) for v in images])
    def factor(inds):
        c=[unit]
        for i in inds:
            nxt=[[Q(0)]*n for _ in range(len(c)+1)]
            for j,v in enumerate(c):
                minus=[-x for x in mul(v,roots[i])]
                nxt[j]=[x+y for x,y in zip(nxt[j],minus)]
                nxt[j+1]=[x+y for x,y in zip(nxt[j+1],v)]
            c=nxt
        return c
    rp=[list(map(rat,v)) for v in a['root_polynomial']]
    need(factor(range(len(roots)))==rp, 'root polynomial is not exact complete product')
    need(all(qmv(m,c)==c for m in matrices for c in rp),'root polynomial coefficients not fixed')
    spaces=[]
    for h in g['subgroups']:
        rows=[[matrices[k][i][j]-eye[i][j] for j in range(n)] for k in members(h,gn) for i in range(n)]
        b=nullspace(rows,n)
        fix=mask_of(k for k,m in enumerate(matrices) if all(qmv(m,v)==v for v in b))
        stable=mask_of(k for k,m in enumerate(matrices) if all(in_span(qmv(m,v),b) for v in b))
        need(fix==h and len(b)*h.bit_count()==n,'fixed field degree/stabilizer')
        need(all(in_span(mul(v,w),b) for v in b for w in b),'fixed space not multiplicatively closed')
        orbits=sorted(set(mask_of(root_perms[k][x] for k in members(h,gn)) for x in range(len(roots))))
        factors=[factor(members(orb,len(roots))) for orb in orbits]
        need(all(in_span(c,b) for f in factors for c in f),'factor coefficient not fixed')
        spaces.append(dict(subgroup=h,basis=qmat(b),degree=len(b),pointwise_stabilizer=fix,setwise_stabilizer=stable,
                           normal=h in g['normal'],root_orbits=orbits,factors=[qmat(f) for f in factors]))
    return dict(id=a['id'],primitive_polynomial=qenc(poly),fixed_spaces=spaces,root_permutations=root_perms)


def class_binding(p,o,g):
    if not g['valid']: return False
    n=len(o['elements']); k=len(p['cols']); cm=p['class_map']
    parts=[mask_of(i for i in range(n) if cm[i]==j) for j in range(k)]
    classes=sorted(set(mask_of(c[i] for c in g['conjugations']) for i in range(n)))
    return sorted(parts)==classes and all(rat(p['weights'][j])==Q(parts[j].bit_count(),n) for j in range(k))


def pairing_report(p,o,g,actions,action_results):
    f=Field(p['cyclotomic']); v=[[f.parse(x) for x in row] for row in p['values']]
    w=list(map(rat,p['weights'])); nr,nc=len(v),len(w)
    rg=[[f.dot(x,y,w) for y in v] for x in v]
    cg=[[f.sum(f.mul(f.star(row[i]),row[j]) for row in v) for j in range(nc)] for i in range(nc)]
    orth=rg==f.ident(nr); complete=orth and nr==nc
    reps=p['representations']; traces_valid=len(reps)==nr and nr>0 and g['valid']
    parsed=[]
    for rep in reps:
        mats=[[[f.parse(x) for x in row] for row in a] for a in rep]; parsed.append(mats)
    if traces_valid:
        for i,mats in enumerate(parsed):
            d=len(mats[0]); good=mats[g['identity']]==f.ident(d)
            good=good and all(f.mm(mats[x],mats[y])==mats[o['table'][x][y]] for x in range(len(mats)) for y in range(len(mats)))
            good=good and all(f.sum(mats[h][j][j] for j in range(d))==v[i][p['class_map'][h]] for h in range(len(mats)))
            traces_valid=traces_valid and good
    chars=complete and traces_valid and class_binding(p,o,g)
    cent=[]
    if chars:
        size=len(o['elements'])
        for row in v:
            dim=row[p['class_map'][g['identity']]]
            cent.append([f.scale(f.mul(dim,f.star(row[p['class_map'][h]])),Q(1,size)) for h in range(size)])
    samples=[]
    for sample in p['samples']:
        x=[f.parse(z) for z in sample['values']]
        coeff=[f.dot(x,row,w) for row in v]
        recon=[f.sum(f.mul(c,row[j]) for c,row in zip(coeff,v)) for j in range(nc)]
        residual=[f.add(a,f.neg(b)) for a,b in zip(x,recon)]
        actual=False
        if sample['action'] is not None:
            a=actions[sample['action']]; ar=action_results[a['id']]
            actual=ar['valid'] and a['operation']==p['operation'] and all(x[p['class_map'][h]]==f.scalar(ar['fixed'][h].bit_count()) for h in range(len(o['elements'])))
        samples.append(dict(id=sample['id'],coefficients=f.vector(coeff),reconstruction=f.vector(recon),residual_norm=f.enc(f.dot(residual,residual,w)),permutation_character=actual))
    return dict(id=p['id'],row_gram=f.matrix(rg),column_gram=f.matrix(cg),orthonormal=orth,complete=complete,characters=chars,central_idempotents=f.matrix(cent),samples=samples)


def linear_report(m,ps,pt,os,ot,gs,gt):
    f=Field(ps['cyclotomic']); a=[[f.parse(z) for z in r] for r in m['matrix']]
    ws=list(map(rat,ps['weights'])); wt=list(map(rat,pt['weights']))
    adj=[[f.scale(f.star(a[j][i]),wt[j]/ws[i]) for j in range(len(wt))] for i in range(len(ws))]
    source=[[f.parse(z) for z in row] for row in ps['values']]
    target=[[f.parse(z) for z in row] for row in pt['values']]
    coefficients=[[f.dot(f.mv(a,s),t,wt) for s in source] for t in target]
    reverse=[[f.star(f.dot(f.mv(adj,t),s,ws)) for s in source] for t in target]
    em=m['embedding']; valid=bool(em) and len(set(em))==len(em) and class_binding(ps,os,gs) and class_binding(pt,ot,gt)
    if valid:
        valid=all(em[ot['table'][i][j]]==os['table'][em[i]][em[j]] for i in range(len(em)) for j in range(len(em)))
        valid=valid and all(a[pt['class_map'][h]][j]==f.scalar(int(ps['class_map'][em[h]]==j)) for h in range(len(em)) for j in range(len(ws)))
    return dict(id=m['id'],adjoint=f.matrix(adj),restriction_valid=valid,coefficients=f.matrix(coefficients),reciprocity=coefficients==reverse)


def map_report(m,source,target):
    if not source['valid'] or not target['valid']: return dict(id=m['id'],valid=False)
    table=m['table']; n=len(table); yn=len(target['order'])
    def pre(v): return mask_of(i for i in range(n) if v>>table[i]&1)
    pres=[pre(v) for v in target['opens']]
    bad_open=next((v for v,p in zip(target['opens'],pres) if p not in source['opens']),None)
    bad_order=next(([i,j] for i in range(n) for j in range(n) if source['order'][i]>>j&1 and not(target['order'][table[i]]>>table[j]&1)),None)
    qops=[v for v in range(1<<yn) if pre(v) in source['opens']]
    return dict(id=m['id'],preimages=pres,continuous=bad_open is None,monotone=bad_order is None,bad_open=bad_open,bad_order=bad_order,
                quotient_opens=qops,quotient_map=len(set(table))==yn and qops==target['opens'])


def ledger():
    rows=[('relation_polarity','closure_and_antitone_duality','A','P1',None),
          ('permutation_simplex','invariant_subset_equals_fixed_vector','A','P2',None),
          ('orthogonal_coordinates','projection_and_pythagoras','A','P3',None),
          ('weighted_adjoint','inner_product_adjointness','A','P4',None),
          ('upper_sets','continuity_equals_monotonicity','A','P5',None),
          ('reflection_stencil','equality_equals_reflection','A','P6',None),
          ('enclosure_columns','inclusion_equals_enclosure','A','P6',None),
          ('raw_pairing','source_orthogonality','E','P3',dict(matrix=[[1,1],[0,1]],weights=[1,1])),
          ('fixed_planar_projection','full_metric_fidelity_above_dimension_two','U','P7',dict(vectors=[[0,0,0],[0,0,1]],projection=[[1,0,0],[0,1,0]])),
          ('rendered_gallery','human_immediacy','U','P8',None)]
    return [dict(grammar=g,law=l,tier=t,source_binding='E',proof=p,counterexample=c) for g,l,t,p,c in rows]


def spatial_report(task):
    a,b=list(map(rat,task['a'])),list(map(rat,task['b'])); n=len(a)
    layouts=[]
    def add(name,native,seq,par,derived,points,rects,values):
        allpts=points+[(r[0],r[1]) for r in rects]+[(r[2],r[3]) for r in rects]
        area=(max(p[0] for p in allpts)-min(p[0] for p in allpts)+1)*(max(p[1] for p in allpts)-min(p[1] for p in allpts)+1) if allpts else Q(0)
        layouts.append(dict(name=name,native=native,sequential=seq,parallel=par,marks=len(points)+len(rects),area=str(area),crossings=0,
                            derived_answer_cells=derived,points=[qenc(p) for p in points],rectangles=[qenc(r) for r in rects],values=qenc(values)))
    equal=task['kind']=='equal'; truth=all(x==y if equal else x<=y for x,y in zip(a,b))
    add('summary','scalar',n,n,n,[(Q(0),Q(2*i)) for i in range(n)],[],[x-y if equal else Q(x>y) for x,y in zip(a,b)])
    add('paired','scalar',2*n,2*n,0,[(Q(x),Q(2*i)) for i in range(n) for x in [0,2]],[],[v for pair in zip(a,b) for v in pair])
    if equal:
        c=1+max([abs(x) for x in a+b],default=Q(0))
        points=[p for i,(x,y) in enumerate(zip(a,b)) for p in [(-c-x,Q(2*i)),(c+y,Q(2*i))]]; rects=[]; native='reflection'
    else:
        points=[(Q(2*i),x) for i,x in enumerate(a)]; rects=[(Q(2*i)-Q(1,2),Q(-1),Q(2*i)+Q(1,2),y) for i,y in enumerate(b)]; native='enclosure'
    add('spatial',native,2*n,int(n>0),0,points,rects,[])
    def metric(x): return [x['sequential'],x['parallel'],x['marks'],Q(x['area']),x['crossings'],x['derived_answer_cells']]
    def dominates(x,y): return all(a<=b for a,b in zip(metric(x),metric(y))) and any(a<b for a,b in zip(metric(x),metric(y)))
    frontier=sorted(x['name'] for x in layouts if not any(dominates(y,x) for y in layouts))
    return dict(id=task['id'],truth=truth,layouts=layouts,frontier=frontier)


def validate(raw):
    keys(raw,'version relations operations actions algebras pairings linear_maps maps'); need(type(raw['version']) is int and raw['version']==1,'schema version')
    indexes={}
    for name in ['relations','operations','actions','algebras','pairings','linear_maps','maps']:
        xs=raw[name]; need(isinstance(xs,list),'record list')
        need(all(isinstance(x,dict) and isinstance(x.get('id'),str) for x in xs),'record id')
        need(len({x['id'] for x in xs})==len(xs),'duplicate record id')
        indexes[name]={x['id']:x for x in xs}
    for r in raw['relations']:
        keys(r,'id left right matrix'); ids(r['left']); ids(r['right'])
        shape(r['matrix'],len(r['left']),len(r['right']),lambda v: integer(v) and v in (0,1))
    for o in raw['operations']:
        keys(o,'id elements table'); ids(o['elements']); n=len(o['elements'])
        shape(o['table'],n,n,lambda v:integer(v) and 0<=v<n)
    for a in raw['actions']:
        keys(a,'id operation points table'); ids(a['points']); need(a['operation'] in indexes['operations'],'action link')
        n=len(a['points']); gn=len(indexes['operations'][a['operation']]['elements'])
        shape(a['table'],gn,n,lambda v:integer(v) and 0<=v<n)
    for a in raw['algebras']:
        keys(a,'id operation basis unit product matrices primitive roots root_polynomial'); ids(a['basis']); n=len(a['basis'])
        need(a['operation'] in indexes['operations'] and n>0,'algebra link/basis')
        gn=len(indexes['operations'][a['operation']]['elements'])
        def vec(v):
            need(isinstance(v,list) and len(v)==n,'algebra vector length')
            for x in v: rat(x)
            return True
        vec(a['unit']); vec(a['primitive']); shape(a['product'],n,n,vec)
        need(isinstance(a['matrices'],list) and len(a['matrices'])==gn,'algebra action length')
        for m in a['matrices']: shape(m,n,n,lambda x: (rat(x),True)[1])
        need(isinstance(a['roots'],list) and isinstance(a['root_polynomial'],list) and len(a['root_polynomial'])>0,'root data')
        for v in a['roots']+a['root_polynomial']: vec(v)
    for p in raw['pairings']:
        keys(p,'id operation rows cols cyclotomic values weights class_map representations samples'); ids(p['rows']); ids(p['cols'])
        need(p['operation'] in indexes['operations'],'pairing link'); gn=len(indexes['operations'][p['operation']]['elements'])
        f=Field(p['cyclotomic']); nr,nc=len(p['rows']),len(p['cols'])
        shape(p['values'],nr,nc,lambda x:(f.parse(x),True)[1])
        need(isinstance(p['weights'],list) and len(p['weights'])==nc and all(rat(x)>0 for x in p['weights']),'positive weights')
        cm=p['class_map']; need(isinstance(cm,list) and len(cm)==gn and all(integer(i) and 0<=i<nc for i in cm),'class map')
        need(isinstance(p['representations'],list) and len(p['representations']) in (0,nr),'representation count')
        for rep in p['representations']:
            need(isinstance(rep,list) and len(rep)==gn and (not rep or isinstance(rep[0],list)),'representation shape')
            d=len(rep[0]) if rep else 0
            for m in rep: shape(m,d,d,lambda x:(f.parse(x),True)[1])
        need(isinstance(p['samples'],list),'sample list'); ids([s['id'] for s in p['samples']])
        for s in p['samples']:
            keys(s,'id values action'); need(isinstance(s['values'],list) and len(s['values'])==nc,'sample length')
            for x in s['values']: f.parse(x)
            need(s['action'] is None or s['action'] in indexes['actions'],'sample action')
    for m in raw['linear_maps']:
        keys(m,'id source target matrix embedding'); need(m['source'] in indexes['pairings'] and m['target'] in indexes['pairings'],'linear link')
        ps,pt=indexes['pairings'][m['source']],indexes['pairings'][m['target']]
        need(ps['cyclotomic']==pt['cyclotomic'],'scalar fields disagree'); f=Field(ps['cyclotomic'])
        shape(m['matrix'],len(pt['cols']),len(ps['cols']),lambda x:(f.parse(x),True)[1])
        sn=len(indexes['operations'][ps['operation']]['elements']); tn=len(indexes['operations'][pt['operation']]['elements'])
        need(isinstance(m['embedding'],list) and len(m['embedding']) in (0,tn) and all(integer(x) and 0<=x<sn for x in m['embedding']),'embedding indices')
    for m in raw['maps']:
        keys(m,'id source target table'); need(m['source'] in indexes['relations'] and m['target'] in indexes['relations'],'set map link')
        n=len(indexes['relations'][m['source']]['left']); yn=len(indexes['relations'][m['target']]['left'])
        need(isinstance(m['table'],list) and len(m['table'])==n and all(integer(x) and 0<=x<yn for x in m['table']),'set map entries')
    return indexes


def synthesize(raw):
    ix=validate(raw); results={}
    results['relations']=[relation_report(r) for r in raw['relations']]
    results['topologies']=[topology_report(r) for r in raw['relations']]
    results['groups']=[group_report(o) for o in raw['operations']]
    gr={g['id']:g for g in results['groups']}; tr={t['id']:t for t in results['topologies']}
    results['actions']=[action_report(a,ix['operations'][a['operation']],gr[a['operation']]) for a in raw['actions']]
    ar={a['id']:a for a in results['actions']}
    results['algebras']=[algebra_report(a,ix['operations'][a['operation']],gr[a['operation']]) for a in raw['algebras']]
    results['pairings']=[pairing_report(p,ix['operations'][p['operation']],gr[p['operation']],ix['actions'],ar) for p in raw['pairings']]
    results['linear_maps']=[]
    for m in raw['linear_maps']:
        ps,pt=ix['pairings'][m['source']],ix['pairings'][m['target']]
        results['linear_maps'].append(linear_report(m,ps,pt,ix['operations'][ps['operation']],ix['operations'][pt['operation']],gr[ps['operation']],gr[pt['operation']]))
    results['maps']=[map_report(m,tr[m['source']],tr[m['target']]) for m in raw['maps']]
    tasks=[]
    for g in results['groups']:
        if g['valid']:
            n=len(g['inverses'])
            for h in g['subgroups']:
                tasks.append(dict(id=g['id']+'/'+str(h),kind='equal',a=[str(h>>x&1) for p in g['conjugations'] for x in range(n)],
                                  b=[str(h>>p[x]&1) for p in g['conjugations'] for x in range(n)]))
    for p in results['pairings']:
        f=Field(ix['pairings'][p['id']]['cyclotomic']); n=len(p['row_gram'])
        tasks.append(dict(id=p['id']+'/gram',kind='equal',a=[v for row in p['row_gram'] for cell in row for v in cell],
                          b=[str(v) for row in f.ident(n) for cell in row for v in cell]))
    for m in raw['maps']:
        s,t=tr[m['source']],tr[m['target']]
        if s['valid'] and t['valid']:
            table=m['table']; n=len(table)
            tasks.append(dict(id=m['id']+'/order',kind='subset',a=[str(s['order'][i]>>j&1) for i in range(n) for j in range(n)],
                              b=[str(t['order'][table[i]]>>table[j]&1) for i in range(n) for j in range(n)]))
    results['tasks']=tasks; results['spatial']=[spatial_report(t) for t in tasks]; results['ledger']=ledger()
    digest=hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()
    return dict(version=1,input_sha256=digest,results=results)


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('raw'); ap.add_argument('certificate'); args=ap.parse_args()
    def unique(pairs):
        out={}
        for k,v in pairs:
            need(k not in out,'duplicate JSON key')
            out[k]=v
        return out
    with open(args.raw,encoding='utf-8') as stream: raw=json.load(stream,object_pairs_hook=unique)
    cert=synthesize(raw)
    with open(args.certificate,'w',encoding='utf-8') as stream: json.dump(cert,stream,sort_keys=True,indent=2); stream.write('\n')
    print(json.dumps(dict(status='synthesized',input_sha256=cert['input_sha256'],sections={k:len(v) for k,v in cert['results'].items()}),sort_keys=True))


if __name__=='__main__':
    try: main()
    except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError) as exc:
        print(json.dumps(dict(status='rejected',reason=str(exc))),file=sys.stderr); sys.exit(1)
