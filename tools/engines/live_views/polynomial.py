"""Exact univariate rational polynomial arithmetic and certified real roots.

Coefficients are in ascending degree. No numeric root finder is used.
"""
from fractions import Fraction as F


def trim(p):
    p = [F(x) for x in p] or [F(0)]
    while len(p)>1 and p[-1]==0:
        p.pop()
    return p


def encode(p): return [str(x) for x in trim(p)]
def zero(p): return trim(p)==[F(0)]
def add(p,q):
    p,q=trim(p),trim(q)
    return trim([(p[i] if i<len(p) else 0)+(q[i] if i<len(q) else 0)
                 for i in range(max(len(p),len(q)))])
def neg(p): return trim([-F(x) for x in p])
def sub(p,q): return add(p,neg(q))
def mul(p,q):
    ans=[F(0)]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(q): ans[i+j]+=F(a)*F(b)
    return trim(ans)
def scale(p,a): return trim([F(a)*F(x) for x in p])
def derivative(p): return trim([i*F(p[i]) for i in range(1,len(p))])
def evaluate(p,x):
    out=F(0)
    for a in reversed(p): out=out*F(x)+F(a)
    return out
def sign(x): return int(x>0)-int(x<0)
def divrem(p,q):
    p,q=trim(p),trim(q)
    if zero(q): raise ValueError('polynomial division by zero')
    result=[F(0)]*max(1,len(p)-len(q)+1)
    while not zero(p) and len(p)>=len(q):
        k=len(p)-len(q); a=p[-1]/q[-1]; result[k]=a
        p=sub(p,[F(0)]*k+scale(q,a))
    return trim(result),trim(p)
def monic(p):
    p=trim(p)
    return p if zero(p) else scale(p,1/p[-1])
def gcd(p,q):
    p,q=trim(p),trim(q)
    while not zero(q): p,q=q,divrem(p,q)[1]
    return monic(p)
def squarefree(p):
    p=trim(p)
    if len(p)<2: return monic(p)
    return monic(divrem(p,gcd(p,derivative(p)))[0])
def sturm(p):
    p=squarefree(p)
    if len(p)<2: return [p]
    seq=[p,derivative(p)]
    while True:
        r=neg(divrem(seq[-2],seq[-1])[1])
        if zero(r): return seq
        seq.append(r)
def variation(seq,x):
    signs=[sign(evaluate(p,x)) for p in seq]
    signs=[s for s in signs if s]
    return sum(a!=b for a,b in zip(signs,signs[1:]))
def count(seq,a,b): return variation(seq,a)-variation(seq,b)


class _FoundRational(Exception):
    def __init__(self,x): self.x=x


def isolate(p,lo,hi,width=F(1,1024)):
    """All distinct roots in [lo,hi]; exact rationals or isolating intervals.

Each nonpoint interval has endpoints that are not roots of the original
squarefree polynomial and has Sturm count exactly one for that polynomial.
"""
    lo,hi=F(lo),F(hi); original=squarefree(p)
    if lo>hi: raise ValueError('reversed root interval')
    if zero(original): raise ValueError('zero polynomial has no finite root list')
    if len(original)==1: return []
    if lo==hi:
        return [{'rational':str(lo),'interval':[str(lo),str(lo)]}] if evaluate(original,lo)==0 else []
    known=set(); reduced=original
    for x in (lo,hi):
        if evaluate(reduced,x)==0:
            known.add(x); reduced=divrem(reduced,[-x,F(1)])[0]
    while True:
        seq=sturm(reduced)
        def visit(a,b,depth=0):
            if depth>4096: raise ValueError('root isolation resource bound')
            n=count(seq,a,b)
            if n==0: return []
            midpoint=(a+b)/2
            if evaluate(reduced,midpoint)==0: raise _FoundRational(midpoint)
            if n==1 and b-a<=width and evaluate(original,a)!=0 and evaluate(original,b)!=0:
                return [{'rational':None,'interval':[str(a),str(b)]}]
            return visit(a,midpoint,depth+1)+visit(midpoint,b,depth+1)
        try:
            cuts=sorted({lo,hi}|known)
            intervals=[]
            for a,b in zip(cuts,cuts[1:]): intervals.extend(visit(a,b))
            break
        except _FoundRational as found:
            known.add(found.x)
            reduced=divrem(reduced,[-found.x,F(1)])[0]
    roots=intervals+[{'rational':str(x),'interval':[str(x),str(x)]} for x in known]
    return sorted(roots,key=lambda r:(F(r['interval'][0])+F(r['interval'][1]))/2)


def sign_at_root(p,root,root_polynomial):
    p=trim(p)
    if root['rational'] is not None: return sign(evaluate(p,F(root['rational'])))
    if zero(p): return 0
    a,b=map(F,root['interval'])
    common=gcd(p,root_polynomial)
    if len(common)>1 and count(sturm(common),a,b)==1: return 0
    # Every root of p is in root_polynomial; this isolator contains no other root.
    return sign(evaluate(p,(a+b)/2))


def product_squarefree(polynomials):
    product=[F(1)]
    for p in polynomials:
        if len(trim(p))>1:
            product=mul(product,squarefree(p))
            product=squarefree(product)
    return monic(product)


def compile_predicates(spec):
    """Compile geometric calls to conjunctions of exact polynomial signs."""
    points={p['id']:(trim(p['x']),trim(p['y'])) for p in spec['points']}
    atoms=[]; atom_index={}; formulas=[]
    def atom(p,relation):
        p=trim(p); key=tuple(p)
        if key not in atom_index:
            atom_index[key]=len(atoms); atoms.append(p)
        return [atom_index[key],relation]
    def vector(a,b): return tuple(sub(y,x) for x,y in zip(points[a],points[b]))
    def det(u,v): return sub(mul(u[0],v[1]),mul(u[1],v[0]))
    def norm(u): return add(mul(u[0],u[0]),mul(u[1],u[1]))
    for predicate in spec['predicates']:
        kind=predicate['type']; tests=[]
        if kind in ('collinear','orientation'):
            a,b,c=predicate['points']; p=det(vector(a,b),vector(a,c))
            relation='zero' if kind=='collinear' else predicate['relation']
            tests=[atom(p,relation)]
        elif kind=='parallel':
            u,v=[vector(*pair) for pair in predicate['segments']]
            tests=[atom(det(u,v),'zero'),atom(norm(u),'positive'),atom(norm(v),'positive')]
        elif kind=='coincident':
            v=vector(*predicate['points']); tests=[atom(x,'zero') for x in v]
        elif kind=='reflection':
            for a,b in predicate['pairs']:
                tests.extend([atom(add(points[a][0],points[b][0]),'zero'),
                              atom(sub(points[a][1],points[b][1]),'zero')])
        else: raise ValueError('unsupported geometric primitive: '+str(kind))
        formulas.append(tests)
    return atoms,formulas


def truth(formula,signs):
    return all(signs[i]=={'zero':0,'positive':1,'negative':-1}[relation] for i,relation in formula)


def decompose(spec):
    atoms,formulas=compile_predicates(spec)
    lo,hi=map(F,spec['domain']); polynomial=product_squarefree(atoms)
    roots=isolate(polynomial,lo,hi)
    points=roots[:]
    for x in (lo,hi):
        if not any(r['rational']==str(x) for r in points):
            points.append({'rational':str(x),'interval':[str(x),str(x)]})
    points.sort(key=lambda r:sum(map(F,r['interval']))/2)
    task_index=next(i for i,p in enumerate(spec['predicates']) if p['id']==spec['task']['predicate'])
    cells=[]
    def row(kind,location,sample,signs):
        values=[truth(f,signs) for f in formulas]
        return dict(kind=kind,location=location,sample=sample,signs=signs,truth=values,task=values[task_index])
    for i,root in enumerate(points):
        signs=[sign_at_root(a,root,polynomial) for a in atoms]
        cells.append(row('point',root,root['rational'],signs))
        if i+1<len(points):
            a=F(root['interval'][1]); b=F(points[i+1]['interval'][0])
            if a>b: raise ValueError('overlapping root isolators')
            sample=(a+b)/2
            cells.append(row('interval',[i,i+1],str(sample),[sign(evaluate(a,sample)) for a in atoms]))
    jumps=[]
    for i,cell in enumerate(cells):
        if cell['kind']!='point': continue
        changed=[]
        for k,predicate in enumerate(spec['predicates']):
            neighbors=[cells[j]['truth'][k] for j in (i-1,i+1) if 0<=j<len(cells)]
            if any(value!=cell['truth'][k] for value in neighbors): changed.append(predicate['id'])
        if changed: jumps.append({'parameter':cell['location'],'predicates':changed})
    return dict(atoms=[encode(a) for a in atoms],formulas=formulas,
                polynomial=encode(polynomial),sturm=[encode(p) for p in sturm(polynomial)],
                roots=roots,cells=cells,jumps=jumps)
