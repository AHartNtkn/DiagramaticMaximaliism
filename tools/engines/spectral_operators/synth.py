#!/usr/bin/env python3
"""Q80 exact operator certificate synthesizer. Python standard library only."""
import argparse
import itertools
import json
import math
import re
from fractions import Fraction as F
from pathlib import Path

class C:
    __slots__ = ('r', 'i')
    def __init__(self, r=0, i=0):
        if isinstance(r, C): self.r, self.i = r.r, r.i
        else: self.r, self.i = F(r), F(i)
    def __add__(self, b):
        b=C(b); return C(self.r+b.r,self.i+b.i)
    __radd__=__add__
    def __neg__(self): return C(-self.r,-self.i)
    def __sub__(self,b): return self+-C(b)
    def __rsub__(self,b): return C(b)+-self
    def __mul__(self,b):
        b=C(b); return C(self.r*b.r-self.i*b.i,self.r*b.i+self.i*b.r)
    __rmul__=__mul__
    def __truediv__(self,b):
        b=C(b); d=b.r*b.r+b.i*b.i
        return C((self.r*b.r+self.i*b.i)/d,(self.i*b.r-self.r*b.i)/d)
    def __rtruediv__(self,b): return C(b)/self
    def __eq__(self,b):
        try: b=C(b); return self.r==b.r and self.i==b.i
        except (TypeError,ValueError): return False
    def __bool__(self): return bool(self.r or self.i)
    def conj(self): return C(self.r,-self.i)
    def abs2(self): return self.r*self.r+self.i*self.i
    def __repr__(self): return 'C(%s,%s)'%(self.r,self.i)

def encode(x):
    if isinstance(x,F): return str(x)
    if isinstance(x,C): return [str(x.r),str(x.i)]
    if isinstance(x,dict): return {k:encode(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [encode(v) for v in x]
    return x

def matrix(a): return [[F(v) for v in row] for row in a]
def eye(n): return [[F(i==j) for j in range(n)] for i in range(n)]
def adj(a): return [[C(a[j][i]).conj() if isinstance(a[j][i],C) else a[j][i] for j in range(len(a))] for i in range(len(a[0]))]
def mul(a,b): return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]
def add(a,b): return [[x+y for x,y in zip(r,s)] for r,s in zip(a,b)]
def scale(a,t): return [[x*t for x in r] for r in a]
def sub(a,b): return add(a,scale(b,-1))
def trace(a): return sum(a[i][i] for i in range(len(a)))
def det(a):
    a=[r[:] for r in a]; d=F(1); n=len(a)
    for j in range(n):
        k=next((k for k in range(j,n) if a[k][j]!=0),None)
        if k is None: return F(0)
        if k!=j: a[k],a[j]=a[j],a[k]; d=-d
        p=a[j][j]; d=d*p
        for k in range(j+1,n):
            q=a[k][j]/p
            for l in range(j+1,n): a[k][l]=a[k][l]-q*a[j][l]
    return d

def rref(a):
    a=[r[:] for r in a]; piv=[]; i=0
    if not a: return a,piv
    for j in range(len(a[0])):
        k=next((k for k in range(i,len(a)) if a[k][j]!=0),None)
        if k is None: continue
        a[i],a[k]=a[k],a[i]; p=a[i][j]; a[i]=[x/p for x in a[i]]
        for k in range(len(a)):
            if k!=i:
                p=a[k][j]; a[k]=[x-p*y for x,y in zip(a[k],a[i])]
        piv.append(j); i+=1
        if i==len(a): break
    return a,piv

def nullspace(a):
    rr,piv=rref(a); n=len(a[0]); out=[]
    for j in range(n):
        if j not in piv:
            v=[F(0)]*n; v[j]=F(1)
            for i,p in enumerate(piv): v[p]=-rr[i][j]
            out.append(v)
    return out

def trim(p):
    p=list(p)
    while len(p)>1 and p[-1]==0: p.pop()
    return p or [F(0)]
def padd(p,q):
    r=[F(0)]*max(len(p),len(q))
    for i,x in enumerate(p): r[i]+=x
    for i,x in enumerate(q): r[i]+=x
    return trim(r)
def pscale(p,a): return trim([x*a for x in p])
def psub(p,q): return padd(p,pscale(q,-1))
def pmul(p,q):
    r=[F(0)]*(len(p)+len(q)-1)
    for i,x in enumerate(p):
        for j,y in enumerate(q): r[i+j]+=x*y
    return trim(r)
def pdiv(p,q):
    p=trim(p); q=trim(q)
    if q==[0]: raise ZeroDivisionError('zero polynomial')
    out=[F(0)]*max(1,len(p)-len(q)+1)
    while p!=[0] and len(p)>=len(q):
        k=len(p)-len(q); z=p[-1]/q[-1]; out[k]=z
        p=psub(p,[F(0)]*k+pscale(q,z))
    return trim(out),p
def pmonic(p): return pscale(p,1/p[-1]) if p!=[0] else p
def pgcd(p,q):
    while q!=[0]: p,q=q,pdiv(p,q)[1]
    return pmonic(p)
def pder(p): return trim([i*p[i] for i in range(1,len(p))])
def peval(p,x):
    a=F(0)
    for z in reversed(p): a=a*x+z
    return a

def squarefree(p): return pmonic(pdiv(p,pgcd(p,pder(p)))[0])
def charpoly(a):
    n=len(a); b=eye(n); coeff=[F(1)]
    for k in range(1,n+1):
        ab=mul(a,b); c=-trace(ab)/k
        if isinstance(c,C):
            if c.i: raise ValueError('characteristic polynomial is not real')
            c=c.r
        coeff.append(c); b=add(ab,scale(eye(n),c))
    return list(reversed(coeff))
def minpoly(a):
    n=len(a); powers=[eye(n)]
    for k in range(1,n+1):
        powers.append(mul(powers[-1],a))
        ns=nullspace([[p[i][j] for p in powers] for i in range(n) for j in range(n)])
        if ns:
            v=next(v for v in ns if v[-1]); return [x/v[-1] for x in v]
    raise AssertionError('Cayley-Hamilton failed')
def pdet(a):
    if not a: return [F(1)]
    out=[F(0)]
    for j in range(len(a)):
        m=[r[:j]+r[j+1:] for r in a[1:]]
        out=padd(out,pscale(pmul(a[0][j],pdet(m)),(-1)**j))
    return out

def invariants(a):
    n=len(a); b=[[[ -a[i][j],F(i==j)] if i==j else [-a[i][j]] for j in range(n)] for i in range(n)]
    ds=[[F(1)]]
    for k in range(1,n+1):
        g=[F(0)]
        for rows in itertools.combinations(range(n),k):
            for cols in itertools.combinations(range(n),k):
                g=pgcd(g,pdet([[b[i][j] for j in cols] for i in rows]))
        ds.append(g)
    return [pdiv(ds[k],ds[k-1])[0] for k in range(1,n+1)]

def schur_stable(p):
    p=trim(p)
    while len(p)>1:
        a,b=p[0],p[-1]
        if abs(a)>=abs(b): return False
        n=len(p)-1; p=trim([b*p[k]-a*p[n-k] for k in range(1,n+1)])
    return p!=[0]

def pd(a):
    for k in range(1,len(a)+1):
        z=C(det([r[:k] for r in a[:k]]))
        if z.i or z.r<=0: return False
    return True

def psd(a):
    for k in range(1,len(a)+1):
        for inds in itertools.combinations(range(len(a)),k):
            z=C(det([[a[i][j] for j in inds] for i in inds]))
            if z.i or z.r<0: return False
    return True

def sturm(p):
    p=squarefree(p)
    if len(p)<2: return [p]
    seq=[p,pder(p)]
    while True:
        r=pdiv(seq[-2],seq[-1])[1]
        if r==[0]: return seq
        seq.append(pscale(r,-1))
def variations(seq,x):
    signs=[1 if v>0 else -1 for p in seq if (v:=peval(p,x))]
    return sum(x!=y for x,y in zip(signs,signs[1:]))
def isolate(p,lo=None,hi=None,width=F(1,65536)):
    p=trim(p)
    if len(p)<2: return []
    p=squarefree(p)
    if lo is None:
        bound=1+max(abs(x/p[-1]) for x in p[:-1]); b=math.ceil(bound)+1; lo,hi=F(-b),F(b)
    seq=sturm(p)
    if not peval(p,lo) or not peval(p,hi): raise ValueError('isolator endpoints must not be roots')
    stack=[(lo,hi,variations(seq,lo)-variations(seq,hi))]; out=[]
    while stack:
        l,h,n=stack.pop()
        if not n: continue
        if n==1 and h-l<=width: out.append([l,h]); continue
        mid=(l+h)/2; denom=3
        while not peval(p,mid): mid=(l*(denom-1)+h)/denom; denom+=1
        left=variations(seq,l)-variations(seq,mid)
        stack.extend([(mid,h,n-left),(l,mid,left)])
    return sorted(out)
def interior_roots(p):
    p=trim(p)
    if p==[0]: return 'all'
    for r in (F(0),F(1)):
        while len(p)>1 and peval(p,r)==0: p=pdiv(p,[-r,F(1)])[0]
    return isolate(p,F(0),F(1))
def interval_eval(p,lo,hi):
    a,b=F(0),F(0)
    for c in reversed(p):
        vals=(a*lo,a*hi,b*lo,b*hi); a,b=min(vals)+c,max(vals)+c
    return a,b

def axis_data(g):
    p=squarefree(charpoly(g)); n=len(g); d=len(p)-1
    powers=[eye(n)]
    for k in range(1,d): powers.append(mul(powers[-1],g))
    num=[[[F(0)]*d for j in range(n)] for i in range(n)]
    for k in range(1,d+1):
        for j in range(k):
            for r in range(n):
                for s in range(n): num[r][s][j]+=p[k]*powers[k-1-j][r][s]
    return {'polynomial':p,'intervals':isolate(p),'numerator':[[trim(e) for e in r] for r in num],'denominator':pder(p)}

def rational_roots(p):
    p=trim(p)
    if len(p)==1: return []
    den=math.lcm(*(x.denominator for x in p)); ints=[int(x*den) for x in p]
    g=math.gcd(*ints); bound=abs(ints[-1]//g); roots=[]
    # Rational-root denominators divide the primitive leading coefficient.
    # Distinct rationals with denominators <= bound differ by at least 1/bound².
    for lo,hi in isolate(p,width=F(1,2*bound*bound)):
        x=((lo+hi)/2).limit_denominator(bound)
        if lo<x<hi and peval(p,x)==0: roots.append(x)
    return roots
def flags(a,p):
    out=[]; n=len(a)
    for lam in rational_roots(p):
        q=p; m=0
        while len(q)>1 and peval(q,lam)==0: q=pdiv(q,[-lam,F(1)])[0]; m+=1
        d=sub(a,scale(eye(n),lam)); power=eye(n); bases=[]
        for k in range(n): power=mul(power,d); bases.append(nullspace(power))
        out.append({'lambda':lam,'algebraic':m,'geometric':len(bases[0]),'bases':bases})
    return out

NORMALS=[(F(1),F(0)),(F(3,5),F(4,5)),(F(0),F(1)),(F(-3,5),F(4,5)),(F(-1),F(0)),(F(-3,5),F(-4,5)),(F(0),F(-1)),(F(3,5),F(-4,5))]
def numerical_range(a):
    n=len(a); supports=[]
    for c,s in NORMALS:
        h=scale(add(scale(a,C(c,-s)),scale(adj(a),C(c,s))),F(1,2)); p=charpoly(h)
        supports.append({'normal':[c,s],'charpoly':p,'interval':isolate(p)[-1]})
    ell=None
    if n==2:
        t=trace(a); delta=t*t-4*det(a); f=sum(x*x for row in a for x in row)
        minor=f-(t*t+abs(delta))/2
        ell={'center':t/2,'discriminant':delta,'minor2':minor,'major2':minor+abs(delta),'axis':'real' if delta>=0 else 'imag'}
    return {'ellipse':ell,'supports':supports}

def shifted(a,z): return sub(scale(eye(len(a)),z),a)
def member(a,z,epsilon):
    d=shifted(a,z); return not pd(sub(mul(adj(d),d),scale(eye(len(a)),epsilon*epsilon)))
def nonpositive(a):
    if not a: return None
    q=C(a[0][0]); n=len(a)
    if q.i: raise AssertionError('not Hermitian')
    if q.r<=0: return [C(1)]+[C(0)]*(n-1)
    s=[[a[i][j]-a[i][0]*a[0][j]/q for j in range(1,n)] for i in range(1,n)]
    y=nonpositive(s)
    if y is None: return None
    return [-sum((a[0][j+1]*y[j] for j in range(n-1)),C(0))/q]+y

def perturbation(a,z,epsilon):
    d=shifted(a,z); h=sub(mul(adj(d),d),scale(eye(len(a)),epsilon*epsilon)); x=nonpositive(h)
    if x is None: return None
    y=[r[0] for r in mul(d,[[t] for t in x])]; xx=sum(t.abs2() for t in x)
    e=[[v*w.conj()/xx for w in x] for v in y]; norm=sum(t.abs2() for t in y)/xx
    return {'z':z,'epsilon':epsilon,'x':x,'E':e,'norm2':norm}

def grid_data(a,epsilon,g):
    x0,x1,y0,y1=(F(g[k]) for k in ('xmin','xmax','ymin','ymax')); nx,ny=g['nx'],g['ny']
    if not (x0<x1 and y0<y1 and isinstance(nx,int) and isinstance(ny,int) and nx>0 and ny>0): raise ValueError('invalid grid')
    dx,dy=(x1-x0)/nx,(y1-y0)/ny; radius=(dx+dy)/2; cells=[]
    for j in range(ny):
        for i in range(nx):
            z=C(x0+(i+F(1,2))*dx,y0+(j+F(1,2))*dy)
            if epsilon>=radius and member(a,z,epsilon-radius):
                cells.append({'status':'inside','witness':perturbation(a,z,epsilon-radius)})
            elif not member(a,z,epsilon+radius): cells.append({'status':'outside'})
            else: cells.append({'status':'boundary'})
    return {'xmin':x0,'xmax':x1,'ymin':y0,'ymax':y1,'nx':nx,'ny':ny,'radius':radius,'cells':cells}

def analyze_matrix(inp):
    a=matrix(inp['A']); n=len(a)
    if n not in (2,3) or any(len(r)!=n for r in a): raise ValueError('real rational matrix must have size 2 or3')
    epsilon=F(inp['epsilon']); v=[F(x) for x in inp['v0']]; steps=inp['steps']
    if epsilon<0 or len(v)!=n or not any(v) or type(steps)!=int or steps<0: raise ValueError('invalid epsilon, orbit, or steps')
    p=charpoly(a); m=minpoly(a); gr=mul(adj(a),a); gl=mul(a,adj(a)); d=sub(gr,gl)
    vectors=[v]; norms=[sum(x*x for x in v)]
    for k in range(steps): v=[sum(x*y for x,y in zip(row,v)) for row in a]; vectors.append(v); norms.append(sum(x*x for x in v))
    perturb=[]
    for z in inp.get('probes',[]):
        e=perturbation(a,C(*z),epsilon)
        if e is not None: perturb.append(e)
    determinant=det(a)
    record={'input':inp,'charpoly':p,'minpoly':m,'invariant_factors':invariants(a),'rank':n-len(nullspace(a)),'kernel':nullspace(a),'normal_defect2':sum(x*x for row in d for x in row),'diagonalizable':len(pgcd(m,pder(m)))==1,'stable':schur_stable(p),'contractive':psd(sub(eye(n),gr)),'orientation':(determinant>0)-(determinant<0),'gram':{'right':gr,'left':gl,'trace':trace(gr),'det':det(gr),'charpoly':charpoly(gr),'axes':axis_data(gr)},'flags':flags(a,p),'numerical_range':numerical_range(a),'orbit':{'vectors':vectors,'norm2':norms,'peak_index':norms.index(max(norms)),'amplifies':max(norms)>norms[0]},'perturbations':perturb,'grid':grid_data(a,epsilon,inp['grid']) if 'grid' in inp else None}
    return encode(record)

# Bivariate polynomial coefficients in Q(i); no family-ID branches.
def bp(terms):
    r={}
    for i,j,x,y in terms:
        if type(i)!=int or type(j)!=int or min(i,j)<0: raise ValueError('nonnegative integer exponents required')
        r[i,j]=r.get((i,j),C(0))+C(x,y)
    return {k:v for k,v in r.items() if v}
def badd(p,q):
    r=dict(p)
    for k,v in q.items(): r[k]=r.get(k,C(0))+v
    return {k:v for k,v in r.items() if v}
def bscale(p,c): return {k:v*c for k,v in p.items() if v*c}
def bmul(p,q):
    r={}
    for (i,j),a in p.items():
        for (k,l),b in q.items(): r[i+k,j+l]=r.get((i+k,j+l),C(0))+a*b
    return {k:v for k,v in r.items() if v}
def bterms(p): return [[i,j,v.r,v.i] for (i,j),v in sorted(p.items())]
def bvalue(p,u,v): return sum((a*u**i*v**j for (i,j),a in p.items()),C(0))
def ppow(p,k):
    r=[F(1)]
    for _ in range(k): r=pmul(r,p)
    return r

def bsegment(p,start,end):
    u,v=start; du,dv=end[0]-u,end[1]-v; out=[C(0)]
    for (i,j),a in p.items(): out=padd(out,pscale(pmul(ppow([u,du],i),ppow([v,dv],j)),a))
    return trim([C(x).r for x in out]),trim([C(x).i for x in out])

def certify_crossings(re,im,k):
    real=psub(re,pscale(im,k)); imag=padd(im,pscale(re,k)); roots=interior_roots(imag)
    if roots=='all': raise AssertionError('rotation did not avoid vertex rays')
    seq=sturm(imag); out=[]
    for lo,hi in roots:
        while True:
            a,b=interval_eval(real,lo,hi)
            if a>0 or b<0: break
            mid=(lo+hi)/2; denom=3
            while not peval(imag,mid): mid=(lo*(denom-1)+hi)/denom; denom+=1
            if variations(seq,lo)-variations(seq,mid): hi=mid
            else: lo=mid
        left,right=peval(imag,lo),peval(imag,hi)
        direction=1 if left<0<right else -1 if left>0>right else 0
        out.append({'interval':[lo,hi],'real_sign':1 if a>0 else -1,'direction':direction})
    return out

def analyze_family(inp):
    a=[[bp(e) for e in row] for row in inp['matrix']]
    if len(a)!=2 or any(len(row)!=2 for row in a): raise ValueError('families have size 2')
    tr=badd(a[0][0],a[1][1]); de=badd(bmul(a[0][0],a[1][1]),bscale(bmul(a[0][1],a[1][0]),-1)); disc=badd(bmul(tr,tr),bscale(de,-4))
    vertices=[[F(x),F(y)] for x,y in inp['vertices']]
    if len(vertices)<2 or vertices[0]!=vertices[-1]: raise ValueError('closed polygon needs at least one edge')
    vz=[i for i,(u,v) in enumerate(vertices[:-1]) if not bvalue(disc,u,v)]; segments=[]
    for start,end in zip(vertices,vertices[1:]):
        re,im=bsegment(disc,start,end); zeros=interior_roots(pgcd(re,im)) if re!=[0] or im!=[0] else 'all'
        segments.append({'real':re,'imag':im,'zero_intervals':zeros,'crossings':[]})
    valid=not vz and not any(s['zero_intervals'] for s in segments); k=None; wind=None
    if valid:
        k=0
        while any((bvalue(disc,u,v)*C(1,k)).i==0 for u,v in vertices[:-1]): k+=1
        wind=0
        for s in segments:
            s['crossings']=certify_crossings(s['real'],s['imag'],k)
            wind+=sum(x['direction'] for x in s['crossings'] if x['real_sign']==1)
    samples=[]
    for uv in inp.get('samples',[]):
        u,v=map(F,uv); samples.append({'uv':[u,v],'trace':bvalue(tr,u,v),'discriminant':bvalue(disc,u,v),'det':bvalue(de,u,v)})
    return encode({'input':inp,'discriminant':bterms(disc),'segments':segments,'vertex_zeros':vz,'valid':valid,'rotation':k,'winding':wind,'swap':bool(wind%2) if valid else None,'samples':samples})

def synthesize(data):
    if data.get('schema')!='q80.input.v1': raise ValueError('unsupported input schema')
    ids=[x['id'] for x in data['matrices']+data['families']]
    if len(ids)!=len(set(ids)): raise ValueError('duplicate IDs')
    return {'schema':'q80.certificate.v1','records':[analyze_matrix(x) for x in data['matrices']],'families':[analyze_family(x) for x in data['families']]}

def compile_html(cert,path):
    root=Path(__file__).resolve().parent
    data=json.dumps(cert,sort_keys=True,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    template=(root/'workbench.html.in').read_text()
    substitutions={'__Q80_DATA__':data,'__Q80_JS__':(root/'workbench.js').read_text()}
    result=re.sub(r'__Q80_DATA__|__Q80_JS__',lambda m:substitutions[m.group()],template)
    Path(path).write_text(result)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('input'); p.add_argument('output'); p.add_argument('--html')
    args=p.parse_args(); data=json.loads(Path(args.input).read_text()); cert=synthesize(data)
    Path(args.output).write_text(json.dumps(cert,sort_keys=True,indent=2)+'\n')
    if args.html: compile_html(cert,args.html)
    print(json.dumps({'matrices':len(cert['records']),'families':len(cert['families']),'output':args.output}))
if __name__=='__main__': main()
