#!/usr/bin/env python3
"""Isolated, deterministic verifier for the version 1 finite structural schema."""
import hashlib
import itertools
import json
import math
import re
import sys
from fractions import Fraction as Q
from functools import lru_cache


def require(condition, message):
    if not condition:
        raise ValueError(message)


def keys(record, fields):
    require(type(record) is dict and set(record) == set(fields.split()),
            "invalid record fields; expected " + fields)


def seq(xs, n=None):
    require(type(xs) is list and (n is None or len(xs) == n), "invalid list length or type")
    return xs


def ids(xs):
    seq(xs)
    require(all(type(x) is str for x in xs) and len(set(xs)) == len(xs), "invalid identifiers")
    return len(xs)


def records(xs):
    seq(xs)
    ids([x.get("id") if type(x) is dict else None for x in xs])
    return xs


def index(x,n):
    require(type(x) is int and 0 <= x < n, "invalid index")
    return x


def ref(mapping, k):
    require(type(k) is str and k in mapping, "unresolved reference")
    return mapping[k]


def q(x):
    require(type(x) is str and re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?",x),
            "expected canonical rational")
    v = Q(x)
    require(str(v) == x, "noncanonical rational")
    return v


def array(xs, shape, parse):
    if not shape:
        return parse(xs)
    return [array(x,shape[1:],parse) for x in seq(xs,shape[0])]


def mask(indices):
    return sum(1 << x for x in set(indices))


def members(m):
    return [i for i in range(m.bit_length()) if m >> i & 1]


def sub(a,b):
    return a & b == a


def image(perm,s):
    return mask(perm[x] for x in members(s))


def orbits(perms,n):
    return sorted({mask(p[i] for p in perms) for i in range(n)})


def relation(r):
    keys(r,"id left right matrix")
    n,k = ids(r["left"]), ids(r["right"])
    mat = array(r["matrix"], [n,k], lambda x:index(x,2))
    cols = [mask(i for i in range(n) if mat[i][j]) for j in range(k)]
    full = (1<<n)-1
    # All extents are intersections of column supports, including the empty meet.
    extents = {full}
    for c in cols:
        extents.update({s & c for s in extents})
    concepts = [[s,mask(j for j,c in enumerate(cols) if sub(s,c))] for s in sorted(extents)]
    covers = [[i,j] for i,(x,_) in enumerate(concepts) for j,(y,_) in enumerate(concepts)
              if x != y and sub(x,y) and not any(z != x and z != y and sub(x,z) and sub(z,y)
                                                   for z in extents)]
    opens = set(cols)
    valid = len(opens)==k and 0 in opens and full in opens and all(
        a|b in opens and a&b in opens for a in opens for b in opens)
    topo = dict(id=r["id"], valid=valid)
    if valid:
        order = [mask(y for y in range(n) if all(not(s>>x&1) or s>>y&1 for s in opens))
                 for x in range(n)]
        quotient = sorted({mask(y for y in range(n) if order[y]==order[x]) for x in range(n)})
        topo.update(opens=sorted(opens), closed=sorted(full^s for s in opens),order=order,quotient=quotient)
    return dict(id=r["id"],concepts=concepts,covers=covers),topo


def group(r):
    keys(r,"id elements table")
    n = ids(r["elements"])
    t = array(r["table"],[n,n],lambda x:index(x,n))
    g = range(n)
    unit = next((i for i in g if all(t[i][j]==j==t[j][i] for j in g)),None)
    bad = dict(id=r["id"],valid=False)
    if unit is None or not all(t[t[i][j]][k]==t[i][t[j][k]] for i,j,k in itertools.product(g,repeat=3)):
        return bad
    inv = [next((j for j in g if t[i][j]==unit==t[j][i]),None) for i in g]
    if None in inv:
        return bad
    conj = [[t[t[x][y]][inv[x]] for y in g] for x in g]
    subgroups = [h for h in range(1<<n) if h>>unit&1 and
                 all(h >> t[x][y] & 1 for x in members(h) for y in members(h))]
    # Orders sharply restrict the candidate bijections without assuming generators.
    def order(x):
        p=x
        for k in range(1,n+1):
            if p==unit:
                return k
            p=t[p][x]
        raise ValueError("element order exceeds group order")
    classes = {}
    for x in g:
        classes.setdefault(order(x),[]).append(x)
    blocks = list(classes.values())
    autos=[]
    for parts in itertools.product(*(itertools.permutations(b) for b in blocks)):
        p = [0]*n
        for domain,values in zip(blocks,parts):
            for i,j in zip(domain,values):
                p[i]=j
        if all(p[t[x][y]]==t[p[x]][p[y]] for x in g for y in g):
            autos.append(p)
    normal=[h for h in subgroups if all(image(c,h)==h for c in conj)]
    char=[h for h in normal if all(image(p,h)==h for p in autos)]
    subgroup_orbits=sorted({tuple(sorted({image(c,h) for c in conj})) for h in subgroups})
    quotients=[]
    for h in normal:
        cosets=sorted({mask(t[x][y] for y in members(h)) for x in g})
        coset_id={x:i for i,c in enumerate(cosets) for x in members(c)}
        reps=[members(c)[0] for c in cosets]
        quotient_table=[[coset_id[t[a][b]] for b in reps] for a in reps]
        quotients.append(dict(kernel=h,cosets=cosets,table=quotient_table))
    return dict(id=r["id"],valid=True,identity=unit,inverses=inv,subgroups=subgroups,
                conjugations=conj,automorphisms=sorted(autos),normal=normal,characteristic=char,
                orbits=list(map(list,subgroup_orbits)),quotients=quotients)


def action(r,op,grp):
    keys(r,"id operation points table")
    n,s = len(op["elements"]),ids(r["points"])
    a = array(r["table"],[n,s],lambda x:index(x,s))
    valid = grp["valid"] and all(sorted(row)==list(range(s)) for row in a) and all(
        a[op["table"][g][h]][x]==a[g][a[h][x]]
        for g,h in itertools.product(range(n),repeat=2) for x in range(s))
    result=dict(id=r["id"],valid=valid)
    if valid:
        result.update(orbits=orbits(a,s),fixed=[mask(i for i,y in enumerate(row) if i==y) for row in a])
    return result


def setmap(r,rs,rt,s,t):
    keys(r,"id source target table")
    n,k=len(rs["left"]),len(rt["left"])
    f=array(r["table"],[n],lambda x:index(x,k))
    if not (s["valid"] and t["valid"]):
        return dict(id=r["id"],valid=False),None
    pre=lambda v: mask(x for x,y in enumerate(f) if v>>y&1)
    preimages=[pre(v) for v in t["opens"]]
    bad=next((v for v,p in zip(t["opens"],preimages) if p not in s["opens"]),None)
    quot=[v for v in range(1<<k) if pre(v) in s["opens"]]
    pairs=list(itertools.product(range(n),repeat=2))
    left=[(s["order"][x]>>y)&1 for x,y in pairs]
    right=[(t["order"][f[x]]>>f[y])&1 for x,y in pairs]
    witness=next((list(p) for p,a,b in zip(pairs,left,right) if a>b),None)
    result=dict(id=r["id"],preimages=preimages,continuous=bad is None,monotone=witness is None,
                bad_open=bad,bad_order=witness,quotient_opens=quot,
                quotient_map=len(set(f))==k and quot==t["opens"])
    return result,dict(id=r["id"]+"/order",kind="subset",a=list(map(str,left)),b=list(map(str,right)))


def rref(rows,width):
    a=[list(map(Q,row)) for row in rows]
    pivots=[]
    rank=0
    for col in range(width):
        i=next((i for i in range(rank,len(a)) if a[i][col]),None)
        if i is None:
            continue
        a[rank],a[i]=a[i],a[rank]
        v=a[rank][col]
        a[rank]=[x/v for x in a[rank]]
        for j in range(len(a)):
            if j != rank and a[j][col]:
                v=a[j][col]
                a[j]=[x-v*y for x,y in zip(a[j],a[rank])]
        pivots.append(col)
        rank+=1
    return a[:rank],pivots


def kernel(rows,n):
    reduced,p=rref(rows,n)
    free=[]
    for j in range(n):
        if j in p:
            continue
        x=[Q(0)]*n
        x[j]=Q(1)
        for row,i in zip(reduced,p):
            x[i]=-row[j]
        free.append(x)
    return rref(free,n)[0]


def trim(p):
    p=list(p)
    while p and p[-1]==0:
        p.pop()
    return p


def polydiv(p,f):
    remainder=trim(p)
    quotient=[Q(0)]*max(0,len(remainder)-len(f)+1)
    while len(remainder)>=len(f):
        k=len(remainder)-len(f)
        c=Q(remainder[-1])/f[-1]
        quotient[k]=c
        for j,a in enumerate(f):
            remainder[k+j]-=c*a
        remainder=trim(remainder)
    return trim(quotient),remainder


def divisors(n):
    small=[d for d in range(1,math.isqrt(n)+1) if n%d==0]
    positive=sorted(set(small)|{n//d for d in small})
    return positive+[-d for d in positive]


def evalpoly(p,x):
    v=0
    for c in reversed(p):
        v=v*x+c
    return v


def irreducible(p):
    n=len(p)-1
    if n<=1:
        return n==1
    scale=math.lcm(*(x.denominator for x in p))
    integral=[int(x*scale) for x in p]
    content=math.gcd(*integral)
    integral=[x//content for x in integral]
    # Gauss gives an integral factor up to half degree. At distinct evaluation
    # sites its values must divide the respective input values.
    need=n//2+1
    sites=list(range(-5,6))
    while len(sites)<need:
        sites.append(sites[-1]+1)
    samples=[]
    for x in sites:
        v=evalpoly(integral,x)
        if not v:
            return False
        ds=divisors(abs(v))
        samples.append((len(ds),x,ds))
    nodes=sorted(samples)[:need]
    # Invert the Vandermonde once. Interpolation with integer arithmetic and a
    # common denominator avoids a Fraction construction per candidate.
    xs=[x for _,x,_ in nodes]
    lagrange=[]
    for i,xi in enumerate(xs):
        a=[Q(1)]
        for j,xj in enumerate(xs):
            if j==i:
                continue
            b=[Q(0)]*(len(a)+1)
            for k,c in enumerate(a):
                b[k]-=xj*c/(xi-xj)
                b[k+1]+=c/(xi-xj)
            a=b
        lagrange.append(a)
    den=math.lcm(*(c.denominator for a in lagrange for c in a))
    cols=[[int(c*den) for c in a] for a in lagrange]
    # It suffices to consider one sign at the first site.
    ranges=[ds if i else [d for d in ds if d>0] for i,(_,_,ds) in enumerate(nodes)]
    for ys in itertools.product(*ranges):
        vals=[sum(y*c for y,c in zip(ys,col)) for col in zip(*cols)]
        if any(v%den for v in vals):
            continue
        candidate=trim([v//den for v in vals])
        if len(candidate)>1 and integral[-1]%candidate[-1]==0 and not polydiv(integral,candidate)[1]:
            return False
    return True


def vecstr(v):
    return list(map(str,v))


def algebra(r,op,grp):
    keys(r,"id operation basis unit product matrices primitive roots root_polynomial")
    n=ids(r["basis"])
    size=len(op["elements"])
    require(grp["valid"] and n==size and n>0,"field/action degree mismatch")
    I=[[Q(i==j) for j in range(n)] for i in range(n)]
    u=array(r["unit"],[n],q)
    mult=array(r["product"],[n,n,n],q)
    act=array(r["matrices"],[size,n,n],q)
    z=array(r["primitive"],[n],q)
    roots=array(r["roots"],[None,n],q)
    rootpoly=array(r["root_polynomial"],[len(roots)+1,n],q)
    require(len(set(map(tuple,roots)))==len(roots),"repeated root")
    def times(a,b):
        v=[Q(0)]*n
        for i,x in enumerate(a):
            if x:
                for j,y in enumerate(b):
                    if y:
                        for k,c in enumerate(mult[i][j]):
                            if c:
                                v[k]+=x*y*c
        return v
    def apply(g,x):
        return [sum(c*v for c,v in zip(row,x) if c and v) for row in act[g]]
    for i in range(n):
        require(times(u,I[i])==I[i],"wrong unit")
        for j in range(n):
            require(mult[i][j]==mult[j][i],"noncommutative product")
            for k in range(n):
                require(times(mult[i][j],I[k])==times(I[i],mult[j][k]),"nonassociative product")
    powers=[u]
    for _ in range(n):
        powers.append(times(z,powers[-1]))
    aug,pivots=rref(zip(*powers),n)
    require(pivots==list(range(n)),"primitive does not generate")
    p=[-row[-1] for row in aug]+[Q(1)]
    require(irreducible(p),"reducible primitive polynomial")
    require(act[grp["identity"]]==I and len({tuple(map(tuple,a)) for a in act})==size,
            "missing identity or duplicate action")
    for g in range(size):
        for i in range(n):
            for j in range(n):
                require(times(apply(g,I[i]),apply(g,I[j]))==apply(g,mult[i][j]),"nonmultiplicative action")
            for h in range(size):
                require(apply(g,apply(h,I[i]))==apply(op["table"][g][h],I[i]),"action homomorphism failed")
    perms=[]
    for g in range(size):
        images=[apply(g,r0) for r0 in roots]
        require(all(x in roots for x in images),"root set not stable")
        perms.append([roots.index(x) for x in images])
    def expansion(indices):
        coeff=[u]
        for i in indices:
            b=[[Q(0)]*n for _ in range(len(coeff)+1)]
            for j,a in enumerate(coeff):
                b[j]=[x-y for x,y in zip(b[j],times(a,roots[i]))]
                b[j+1]=[x+y for x,y in zip(b[j+1],a)]
            coeff=b
        return coeff
    require(rootpoly==expansion(range(len(roots))),"root product failed")
    spaces=[]
    for h in grp["subgroups"]:
        hs=members(h)
        constraints=[[x-y for x,y in zip(row,idrow)] for g in hs for row,idrow in zip(act[g],I)]
        basis=kernel(constraints,n)
        point=mask(g for g in range(size) if all(apply(g,b)==b for b in basis))
        setwise=mask(g for g in range(size) if rref([apply(g,b) for b in basis],n)[0]==basis)
        normal=h in grp["normal"]
        require(point==h and n==len(basis)*len(hs) and (setwise==(1<<size)-1)==normal,
                "fixed-field correspondence inconsistent")
        orbit=orbits([perms[g] for g in hs],len(roots))
        factors=[[vecstr(v) for v in expansion(members(o))] for o in orbit]
        spaces.append(dict(subgroup=h,basis=[vecstr(b) for b in basis],degree=len(basis),
                     pointwise_stabilizer=point,setwise_stabilizer=setwise,normal=normal,
                     root_orbits=orbit,factors=factors))
    return dict(id=r["id"],primitive_polynomial=vecstr(p),fixed_spaces=spaces,root_permutations=perms)


@lru_cache(maxsize=128)
def cyclotomic(m):
    p=[-1]+[0]*(m-1)+[1]
    for d in range(1,m):
        if m%d==0:
            p,r=polydiv(p,cyclotomic(d))
            require(not r,"cyclotomic division failed")
    return tuple(map(int,p))


class Scalars:
    """Polynomial remainders modulo Phi_m. The selected root is exp(2 pi i/m)."""
    def __init__(self,m):
        require(type(m) is int and m>=1,"invalid conductor")
        self.mod=cyclotomic(m)
        self.d=len(self.mod)-1
        self.zero=(Q(0),)*self.d
        self.one=self.rational(1)
        # Conjugation sends z to z^-1 = z^(m-1).
        z=self.reduce([0,1])
        inv=self.one
        for _ in range(m-1):
            inv=self.mul(inv,z)
        self.conjugates=[self.one]
        for _ in range(1,self.d):
            self.conjugates.append(self.mul(self.conjugates[-1],inv))

    def rational(self,x):
        return (Q(x),)+self.zero[1:]

    def parse(self,x):
        return tuple(array(x,[self.d],q))

    def reduce(self,v):
        v=list(v)
        for i in range(len(v)-1,self.d-1,-1):
            a=v[i]
            if a:
                for j,c in enumerate(self.mod[:-1]):
                    v[i-self.d+j]-=a*c
        return tuple((v+[0]*self.d)[:self.d])

    @lru_cache(maxsize=65536)
    def mul(self,a,b):
        if a==self.zero or b==self.zero:
            return self.zero
        if a==self.one:
            return b
        if b==self.one:
            return a
        v=[0]*(2*self.d-1)
        for i,x in enumerate(a):
            if x:
                for j,y in enumerate(b):
                    if y:
                        v[i+j]+=x*y
        return self.reduce(v)

    @lru_cache(maxsize=32768)
    def conj(self,a):
        return self.total(self.scale(x,b) for x,b in zip(a,self.conjugates) if x)

    def scale(self,c,a):
        return tuple(c*x for x in a)

    def total(self,xs):
        v=list(self.zero)
        for a in xs:
            for j,c in enumerate(a):
                v[j]+=c
        return tuple(v)

    def inner(self,x,y,w):
        return self.total(self.scale(c,self.mul(a,self.conj(b))) for a,b,c in zip(x,y,w))

    def matvec(self,m,x):
        return [self.total(self.mul(a,b) for a,b in zip(row,x)) for row in m]


def encmatrix(rows):
    return [[vecstr(a) for a in row] for row in rows]


def pairing(r,op,g,acts,act_raw):
    keys(r,"id operation rows cols cyclotomic values weights class_map representations samples")
    f=Scalars(r["cyclotomic"])
    n,k=ids(r["rows"]),ids(r["cols"])
    m=len(op["elements"])
    values=array(r["values"],[n,k],f.parse)
    w=array(r["weights"],[k],q)
    require(all(a>0 for a in w),"nonpositive weight")
    cmap=array(r["class_map"],[m],lambda x:index(x,k))
    rg=[[f.inner(x,y,w) for y in values] for x in values]
    cg=[[f.total(f.mul(f.conj(row[i]),row[j]) for row in values) for j in range(k)] for i in range(k)]
    orth=all(z==(f.one if i==j else f.zero) for i,row in enumerate(rg) for j,z in enumerate(row))
    complete=orth and n==k
    require(not complete or all(cg[i][j]==f.rational(1/w[i] if i==j else 0)
                                for i,j in itertools.product(range(k),repeat=2)),"Gram reciprocity failed")
    classes=False
    if g["valid"]:
        fibres=[mask(x for x in range(m) if cmap[x]==j) for j in range(k)]
        conjclasses=orbits(g["conjugations"],m)
        classes=(sorted(fibres)==conjclasses and all(w[j]==Q(c.bit_count(),m) for j,c in enumerate(fibres)))
    reps=seq(r["representations"])
    require(len(reps) in (0,n),"invalid representation count")
    witnessed=bool(reps) and g["valid"]
    for i,rep in enumerate(reps):
        seq(rep,m)
        d=len(seq(rep[0])) if m else 0
        mats=array(rep,[m,d,d],f.parse)
        identity=[[f.one if a==b else f.zero for b in range(d)] for a in range(d)]
        if not g["valid"] or d==0:
            witnessed=False
            continue
        identity_ok=mats[g["identity"]]==identity
        traces=all(f.total(mat[a][a] for a in range(d))==values[i][cmap[g0]]
                   for g0,mat in enumerate(mats))
        law=all(f.total(f.mul(mats[a][x][u],mats[b][u][y]) for u in range(d))==
                mats[op["table"][a][b]][x][y] for a,b in itertools.product(range(m),repeat=2)
                for x,y in itertools.product(range(d),repeat=2))
        witnessed=witnessed and identity_ok and traces and law
    chars=bool(complete and witnessed and classes)
    central=[]
    if chars:
        projectors=[]
        for row in values:
            degree=row[cmap[g["identity"]]]
            projectors.append([f.scale(Q(1,m),f.mul(degree,f.conj(row[j]))) for j in cmap])
        # Replay multiplication in K[G]. The coefficient at x in a*b is
        # the sum over y of a(y)b(y^-1 x). Class functions give centrality.
        for x in range(m):
            require(f.total(a[x] for a in projectors)==(f.one if x==g["identity"] else f.zero),
                    "central projectors do not resolve the unit")
            for i,a in enumerate(projectors):
                for j,b in enumerate(projectors):
                    coeff=f.total(f.mul(a[y],b[op["table"][g["inverses"][y]][x]]) for y in range(m))
                    require(coeff==(a[x] if i==j else f.zero),"central projector multiplication failed")
        central=encmatrix(projectors)
    samples=[]
    for s in records(r["samples"]):
        keys(s,"id values action")
        v=array(s["values"],[k],f.parse)
        coefficients=[f.inner(v,row,w) for row in values]
        rebuilt=[f.total(f.mul(c,row[j]) for c,row in zip(coefficients,values)) for j in range(k)]
        diff=[tuple(a-b for a,b in zip(x,y)) for x,y in zip(v,rebuilt)]
        perm=False
        if s["action"] is not None:
            act=ref(acts,s["action"])
            perm=(act["valid"] and act_raw[s["action"]]["operation"]==op["id"] and
                  all(v[j]==f.rational(act["fixed"][i].bit_count()) for i,j in enumerate(cmap)))
        samples.append(dict(id=s["id"],coefficients=[vecstr(c) for c in coefficients],
                            reconstruction=[vecstr(c) for c in rebuilt],
                            residual_norm=vecstr(f.inner(diff,diff,w)),permutation_character=perm))
    out=dict(id=r["id"],row_gram=encmatrix(rg),column_gram=encmatrix(cg),orthonormal=orth,
             complete=complete,characters=chars,central_idempotents=central,samples=samples)
    target=[f.one if i==j else f.zero for i in range(n) for j in range(n)]
    task=dict(id=r["id"]+"/gram",kind="equal",a=[str(c) for row in rg for a in row for c in a],
              b=[str(c) for a in target for c in a])
    return out,task,(f,values,w,cmap,classes)


def linear(r,source,target,spec_s,spec_t,ops):
    keys(r,"id source target matrix embedding")
    f,xs,ws,cs,sc=spec_s
    _,xt,wt,ct,tc=spec_t
    require(source["cyclotomic"]==target["cyclotomic"],"incompatible conductors")
    source_size=len(ws)
    target_size=len(wt)
    mat=array(r["matrix"],[target_size,source_size],f.parse)
    adj=[[f.scale(wt[j]/ws[i],f.conj(mat[j][i])) for j in range(target_size)] for i in range(source_size)]
    coeff=[[f.inner(f.matvec(mat,v),u,wt) for v in xs] for u in xt]
    reverse=[[f.conj(f.inner(f.matvec(adj,u),v,ws)) for v in xs] for u in xt]
    st=ops[source["operation"]]["table"]
    tt=ops[target["operation"]]["table"]
    en=seq(r["embedding"])
    ok=False
    if en:
        e=array(en,[len(tt)],lambda x:index(x,len(st)))
        ok=(sc and tc and len(set(e))==len(e) and
            all(e[tt[i][j]]==st[e[i]][e[j]] for i,j in itertools.product(range(len(tt)),repeat=2)) and
            all(mat[ct[i]]==[f.rational(a==cs[e[i]]) for a in range(source_size)] for i in range(len(tt))))
    return dict(id=r["id"],adjoint=encmatrix(adj),restriction_valid=ok,
                coefficients=encmatrix(coeff),reciprocity=coeff==reverse)


def digest(raw):
    return hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()


def derive(raw):
    keys(raw,"version relations operations actions algebras pairings linear_maps maps")
    require(type(raw["version"]) is int and raw["version"]==1,"unsupported input version")
    for name,blocks in raw.items():
        if name!="version":
            records(blocks)
    results={k:[] for k in "relations groups actions algebras pairings linear_maps topologies maps tasks spatial".split()}
    dump=results["tasks"]
    ops={x["id"]:x for x in raw["operations"]}
    relations={x["id"]:x for x in raw["relations"]}
    actions={x["id"]:x for x in raw["actions"]}
    pairings={x["id"]:x for x in raw["pairings"]}
    gr,ac,ps,top={},{},{},{}
    for r in relations.values():
        concept,t=relation(r)
        results["relations"].append(concept)
        results["topologies"].append(t)
        top[r["id"]]=t
    for op in ops.values():
        g=group(op)
        results["groups"].append(g)
        gr[op["id"]]=g
        if g["valid"]:
            for h in g["subgroups"]:
                a=[]
                b=[]
                for row in g["conjugations"]:
                    for x,y in enumerate(row):
                        a.append(str(h>>x&1))
                        b.append(str(h>>y&1))
                dump.append(dict(id=op["id"]+"/"+str(h),kind="equal",a=a,b=b))
    for r in actions.values():
        op=ref(ops,r.get("operation"))
        a=action(r,op,gr[op["id"]])
        ac[r["id"]]=a
        results["actions"].append(a)
    for r in raw["algebras"]:
        op=ref(ops,r.get("operation"))
        results["algebras"].append(algebra(r,op,gr[op["id"]]))
    for r in pairings.values():
        op=ref(ops,r.get("operation"))
        p,task,spec=pairing(r,op,gr[op["id"]],ac,actions)
        results["pairings"].append(p)
        ps[r["id"]]=spec
        dump.append(task)
    for r in raw["linear_maps"]:
        s=ref(pairings,r.get("source"))
        t=ref(pairings,r.get("target"))
        results["linear_maps"].append(linear(r,s,t,ps[s["id"]],ps[t["id"]],ops))
    for r in raw["maps"]:
        s=ref(relations,r.get("source"))
        t=ref(relations,r.get("target"))
        m,task=setmap(r,s,t,top[s["id"]],top[t["id"]])
        results["maps"].append(m)
        if task is not None:
            dump.append(task)
    results["spatial"]=[spatial(task) for task in dump]
    results["ledger"]=ledger()
    return results


def check(raw,cert):
    keys(cert,"version input_sha256 results")
    require(type(cert["version"]) is int and cert["version"]==1,"unsupported certificate version")
    require(cert["input_sha256"]==digest(raw),"input hash mismatch")
    expected=derive(raw)
    expected_keys=set(expected)
    require(type(cert["results"]) is dict and set(cert["results"])==expected_keys,"wrong result sections")
    for k,value in expected.items():
        # Python numeric equality conflates 1, 1.0 and True. Compare typed JSON.
        require(json.dumps(cert["results"][k],sort_keys=True,allow_nan=False)==
                json.dumps(value,sort_keys=True,allow_nan=False),"certificate mismatch in "+k)
    return dict(valid=True,input_sha256=cert["input_sha256"],counts={k:len(v) for k,v in expected.items()})


def unique_pairs(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,"duplicate JSON key "+k)
        d[k]=v
    return d


def read(path):
    with open(path,encoding="utf-8") as f:
        return json.load(f,object_pairs_hook=unique_pairs,
                         parse_constant=lambda x: (_ for _ in ()).throw(ValueError("invalid JSON number")))


def main():
    if len(sys.argv)!=3:
        print("usage: python3 -I checker.py RAW.json CERT.json",file=sys.stderr)
        return 2
    try:
        print(json.dumps(check(read(sys.argv[1]),read(sys.argv[2])),sort_keys=True))
        return 0
    except (ValueError,TypeError,KeyError,IndexError,OSError,ArithmeticError) as exc:
        print(json.dumps({"valid":False,"reason":str(exc)}),file=sys.stderr)
        return 1


def spatial(task):
    a=list(map(q,task["a"]))
    b=list(map(q,task["b"]))
    coords=list(zip(a,b))
    equality=task["kind"]=="equal"
    n=len(coords)
    truth=all(x==y if equality else x<=y for x,y in coords)
    def layout(name,native,points,rects,values,parallel,derived):
        all_x=[x for x,_ in points]+[x for l,_,r,_ in rects for x in (l,r)]
        all_y=[y for _,y in points]+[y for _,d,_,u in rects for y in (d,u)]
        area=(max(all_x)-min(all_x)+1)*(max(all_y)-min(all_y)+1) if all_x else 0
        return dict(name=name,native=native,sequential=n if name=="summary" else 2*n,
                    parallel=parallel,marks=len(points)+len(rects),area=str(area),crossings=0,
                    derived_answer_cells=derived,points=[vecstr(p) for p in points],
                    rectangles=[vecstr(r) for r in rects],values=vecstr(values))
    summary=layout("summary","scalar",[(0,2*i) for i in range(n)],[],
                   [x-y if equality else int(x>y) for x,y in coords],n,n)
    paired=layout("paired","scalar",[(x,2*i) for i in range(n) for x in (0,2)],[],
                  [v for pair in coords for v in pair],2*n,0)
    if equality:
        offset=1+max((abs(x) for pair in coords for x in pair),default=0)
        pts=[(x,2*i) for i,(a0,b0) in enumerate(coords) for x in (-offset-a0,offset+b0)]
        native="reflection"
        rs=[]
        drawn=set(pts)
        require(all((-x,y) in drawn for x,y in pts)==truth,"reflection witness failed")
    else:
        pts=[(2*i,x) for i,x in enumerate(a)]
        rs=[(2*i-Q(1,2),-1,2*i+Q(1,2),y) for i,y in enumerate(b)]
        native="enclosure"
        require(all(any(l<=x<=r and d<=y<=u for l,d,r,u in rs) for x,y in pts)==truth,
                "enclosure witness failed")
    picture=layout("spatial",native,pts,rs,[],int(bool(n)),0)
    layouts=[summary,paired,picture]
    cost=lambda l:tuple(Q(l[k]) for k in ("sequential","parallel","marks","area","crossings","derived_answer_cells"))
    def dominates(l,r):
        a,b=cost(l),cost(r)
        return a!=b and all(x<=y for x,y in zip(a,b))
    frontier=sorted(l["name"] for l in layouts if not any(dominates(other,l) for other in layouts))
    return dict(id=task["id"],truth=truth,layouts=layouts,frontier=frontier)


def ledger():
    rows=[
        ("relation_polarity","closure_and_antitone_duality","A","P1",None),
        ("permutation_simplex","invariant_subset_equals_fixed_vector","A","P2",None),
        ("orthogonal_coordinates","projection_and_pythagoras","A","P3",None),
        ("weighted_adjoint","inner_product_adjointness","A","P4",None),
        ("upper_sets","continuity_equals_monotonicity","A","P5",None),
        ("reflection_stencil","equality_equals_reflection","A","P6",None),
        ("enclosure_columns","inclusion_equals_enclosure","A","P6",None),
        ("raw_pairing","source_orthogonality","E","P3",dict(matrix=[[1,1],[0,1]],weights=[1,1])),
        ("fixed_planar_projection","full_metric_fidelity_above_dimension_two","U","P7",
         dict(vectors=[[0,0,0],[0,0,1]],projection=[[1,0,0],[0,1,0]])),
        ("rendered_gallery","human_immediacy","U","P8",None)]
    return [dict(grammar=g,law=l,tier=t,source_binding="E",proof=p,counterexample=c) for g,l,t,p,c in rows]


if __name__=="__main__":
    sys.exit(main())
