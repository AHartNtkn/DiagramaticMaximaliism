"""Independent exact verifier for the JSON certificate calculus in SCHEMA.md."""
import argparse
import json
import re
import sys
from fractions import Fraction as F
from decimal import Decimal
from typing import NamedTuple
from itertools import product
from math import isqrt, prod


class Rejected(ValueError):
    pass


def need(test, explanation):
    if not test:
        raise Rejected(explanation)


def integer(x):
    need(type(x) is int, "expected a JSON integer")
    return x


def boolean(x):
    need(type(x) is bool, "expected a JSON boolean")
    return x


def array(x, length=None):
    need(isinstance(x, list), "expected a JSON array")
    if length is not None:
        need(len(x) == length, f"expected {length} entries")
    return x


def rational(x):
    if type(x) is int:
        return F(x)
    need(isinstance(x, str) and re.fullmatch(r"[+-]?[0-9]+(?:/[0-9]+)?", x),
         "expected an integer or rational string")
    numerator, _, denominator = x.partition("/")
    return F(int(Decimal(numerator)), int(Decimal(denominator or "1")))


def vec(x, n=None):
    return tuple(map(rational, array(x, n)))


def plus(*polys):
    out = {}
    for p in polys:
        for e, a in p.items():
            out[e] = out.get(e, 0) + a
    return {e: a for e, a in out.items() if a}


def times(p, a):
    return {e: a*b for e, b in p.items() if a*b}


def mul(p, q):
    out = {}
    for e, a in p.items():
        for f, b in q.items():
            key = tuple(i+j for i,j in zip(e,f))
            out[key] = out.get(key, 0) + a*b
    return {e: a for e, a in out.items() if a}


def constant(a, n):
    return {(0,)*n: F(a)} if a else {}


def axis(i,n):
    return {tuple(int(i==j) for j in range(n)): F(1)}


def parsepoly(raw, n):
    terms = []
    for term in array(raw):
        a, exps = array(term, 2)
        e = tuple(map(integer, array(exps, n)))
        need(all(i >= 0 for i in e), "negative exponent")
        terms.append({e: rational(a)})
    return plus(*terms)


def at(p, x):
    return sum((a*prod(t**k for t,k in zip(x,e)) for e,a in p.items()), F(0))


def invert_pd(B):
    n = len(B)
    need(all(B[i][j] == B[j][i] for i in range(n) for j in range(i)), "asymmetric matrix")
    # SPD iff all successive symmetric-elimination pivots are positive.
    work = [list(row)+[F(i==j) for j in range(n)] for i,row in enumerate(B)]
    for j in range(n):
        pivot = work[j][j]
        need(pivot > 0, "nonpositive symmetric-elimination pivot")
        work[j] = [v/pivot for v in work[j]]
        for i in range(n):
            if i != j:
                t = work[i][j]
                work[i] = [x-t*y for x,y in zip(work[i],work[j])]
    inv = tuple(tuple(row[n:]) for row in work)
    need(all(sum(B[i][k]*inv[k][j] for k in range(n)) == (i==j)
             for i in range(n) for j in range(n)), "inverse identity")
    return inv


def ellipsoid(c,B):
    n=len(c)
    d=[plus(axis(i,n), constant(-c[i],n)) for i in range(n)]
    return plus(*(times(mul(d[i],d[j]),B[i][j]) for i in range(n) for j in range(n)))



def append_variable(p):
    return {e+(0,):a for e,a in p.items()}


def substitute_quadratic(p, values, denominator, n):
    """Clear denominator squared in p(values/denominator) for degree <= 2."""
    out=[]
    for e,a in p.items():
        need(sum(e)<=2,"substitution requires a quadratic")
        term=constant(a,n)
        for k,v in zip(e,values):
            for _ in range(k):
                term=mul(term,v)
        for _ in range(2-sum(e)):
            term=mul(term,denominator)
        out.append(term)
    return plus(*out)


def radial_identity(g):
    """With s>0 and s²=Q(x), check s²[Q(c+(x-c)/s)-1]=Q(x)-s²."""
    n=len(g["c"])
    m=n+1
    s=axis(n,m)
    one=constant(1,m)
    numerators=[plus(axis(i,m),times(plus(s,times(one,-1)),a)) for i,a in enumerate(g["c"])]
    level=plus(g["Q"],constant(-1,n))
    need(substitute_quadratic(level,numerators,s,m)==plus(append_variable(g["Q"]),times(mul(s,s),-1)),
         "radial graph fails the legal equation")
    # On Q=1, positivity fixes s=1. Each numerator then reduces to x_i.
    for i,y in enumerate(numerators):
        at_one=plus(*({e[:-1]:a} for e,a in y.items()))
        need(at_one==axis(i,n),"radial graph fails identity on the legal level")


def fibre_identity(g,i,k,slope):
    """Check Q(h+u(x-h))=t²/k+u²Q_offset(x-h) coefficient by coefficient."""
    n=len(g["c"])
    m=n+1
    u=axis(n,m)
    t=plus(axis(i,m),constant(-g["c"][i],m))
    h=[plus(constant(c,m),times(t,a)) for c,a in zip(g["c"],slope)]
    v=[plus(axis(j,m),times(h[j],-1)) for j in range(n)]
    y=[plus(a,mul(u,b)) for a,b in zip(h,v)]
    z=plus(*(times(mul(v[j],v[l]),g["B"][j][l]) for j in range(n) for l in range(n)))
    qmin=times(mul(t,t),1/k)
    need(substitute_quadratic(g["Q"],y,constant(1,m),m)==plus(qmin,mul(mul(u,u),z)),
         "conditional quadratic identity fails")
    need(y[i]==axis(i,m),"conditional repair changes the interior visible coordinate")
    for j,p in enumerate(y):
        at_one=plus(*({e[:-1]:a} for e,a in p.items()))
        need(at_one==axis(j,n),"conditional repair fails to fix legal fibre")
    # At either tip the displacement is ±sqrt(k)*slope. Its quadratic value is 1.
    need(k*sum(slope[j]*g["B"][j][l]*slope[l] for j in range(n) for l in range(n))==1,
         "clamp tip is not legal")


def norm_matrix(m):
    return max(sum(map(abs,row)) for row in m)


def sgn(a):
    return (a>0)-(a<0)


def sqrt_sign(a,b,D):
    """Exact sign of a+b*sqrt(D), D>=0."""
    if D==0 or b==0:
        return sgn(a)
    if a==0 or sgn(a)==sgn(b):
        return sgn(b)
    return sgn(a)*sgn(a*a-b*b*D)


def point(raw,n):
    D=rational(raw["radicand"])
    need(D>=0,"negative radicand")
    return vec(raw["base"],n),vec(raw["direction"],n),D


def alg_mul(x,y,D):
    a,b=x
    c,d=y
    return (a*c+b*d*D,a*d+b*c)


def alg_pow(x,k,D):
    acc=(F(1),F(0))
    while k:
        if k%2:
            acc=alg_mul(acc,x,D)
        x=alg_mul(x,x,D)
        k//=2
    return acc


def value_sign(p,pt):
    x,v,D=pt
    a=b=F(0)
    for e,coeff in p.items():
        term=(coeff,F(0))
        for xi,vi,k in zip(x,v,e):
            term=alg_mul(term,alg_pow((xi,vi),k,D),D)
        a+=term[0]
        b+=term[1]
    return sqrt_sign(a,b,D)


def belongs(locus,pt):
    eq,ge=locus
    return all(value_sign(p,pt)==0 for p in eq) and all(value_sign(p,pt)>=0 for p in ge)


def trim(a):
    p=list(a)
    while p and not p[-1]:
        p.pop()
    return tuple(p)


def remainder(a,b):
    a=trim(a)
    while len(a)>=len(b):
        t=a[-1]/b[-1]
        diff=len(a)-len(b)
        a=trim([v-(b[i-diff]*t if i>=diff else 0) for i,v in enumerate(a)])
    return a


def univalue(p,x):
    value=F(0)
    for coeff in reversed(p):
        value=value*x+coeff
    return value


def sturm_chain(p):
    sequence=[p]
    derivative=trim(i*p[i] for i in range(1,len(p)))
    if derivative:
        sequence.append(derivative)
        while True:
            r=remainder(sequence[-2],sequence[-1])
            if not r:
                break
            sequence.append(tuple(-x for x in r))
    return sequence


def variations(chain,x=None,side=1):
    signs=[]
    for q in chain:
        value=q[-1]*side**(len(q)-1) if x is None else univalue(q,x)
        if value:
            signs.append(sgn(value))
    return sum(i!=j for i,j in zip(signs,signs[1:]))


def sturm_intervals(p,raw):
    """Return signs of p' at the listed roots after verifying complete isolation."""
    p=trim(p)
    intervals=[vec(pair,2) for pair in array(raw)]
    if not p:
        need(not intervals,"zero discriminant cannot have isolated roots")
        return []
    chain=sturm_chain(p)
    gcd_chain=sturm_chain(chain[-1])
    ordered=sorted(intervals)
    need(all(l<h for l,h in ordered) and all(b<=c for (_,b),(c,_) in zip(ordered,ordered[1:])),
         "overlapping or empty intervals")
    need(variations(chain,None,-1)-variations(chain,None,1)==len(intervals),
         "missing or spurious roots")
    signs=[]
    for l,h in intervals:
        lo,hi=univalue(p,l),univalue(p,h)
        need(lo and hi,"root at interval endpoint")
        need(variations(chain,l)-variations(chain,h)==1,"interval must isolate one distinct real root")
        # All roots of gcd(p,p') are roots of p, hence at most one is in this interval.
        # Otherwise the isolated root is simple. The sign just to its right is sign p(h).
        multiple=variations(gcd_chain,l)-variations(gcd_chain,h)
        signs.append(0 if multiple else sgn(hi))
    return signs


def get_locus(raw,n):
    need(isinstance(raw,dict) and set(raw)<={"eq","ge"},"invalid semialgebraic set")
    return tuple(tuple(parsepoly(p,n) for p in array(raw.get(k,[]))) for k in ("eq","ge"))


REQUESTS={"retraction","view","fold","cue","chart","pl","wall"}
FLAGS=("allow_cut","allow_enrichment","allow_change_repair","allow_cue","allow_chart")


class Input:
    def __init__(self,s):
        pending=[s]
        while pending:
            element=pending.pop()
            need(type(element) is not float,"floating-point value in input")
            if isinstance(element,list):
                pending.extend(element)
            elif isinstance(element,dict):
                pending.extend(element.values())
        need(isinstance(s,dict) and integer(s["version"])==1,"unsupported input version")
        names=array(s["variables"])
        need(len(names)>=2 and all(isinstance(v,str) and v for v in names) and len(set(names))==len(names),
             "invalid variable list")
        self.n=n=len(names)
        self.legal=get_locus(s["legal"],n)
        self.ambient=get_locus(s.get("ambient",{}),n)
        self.requests=set(array(s["requests"]))
        need(self.requests and self.requests<=REQUESTS and len(self.requests)==len(s["requests"]),"invalid requests")
        if self.requests & {"retraction","view","pl","wall"}:
            need("ambient" in s,"ambient set required")
        if self.requests & {"view","fold"}:
            need("view" in s,"view polynomial required")
        self.view=parsepoly(s["view"],n) if "view" in s else None
        self.branch=parsepoly(s["sign_coordinate"],n) if "sign_coordinate" in s else None
        self.candidate=None
        if "candidate_retraction" in s:
            self.candidate=[parsepoly(p,n) for p in array(s["candidate_retraction"],n)]
        policy=s.get("policy",{})
        need(isinstance(policy,dict) and set(policy)<=set(FLAGS)|{"budget"},"invalid policy")
        self.flags={key:boolean(policy.get(key,True)) for key in FLAGS}
        need(integer(policy.get("budget",4096))>0,"nonpositive search budget")
        self.cue=None
        if "cue" in self.requests:
            cue=s["cue"]
            need(isinstance(cue,dict) and isinstance(cue["vocabulary"],str),"invalid cue data")
            degree=integer(cue["degree_limit"])
            need(degree>=0,"negative degree limit")
            self.cue=(parsepoly(cue["candidate"],n),parsepoly(cue["target"],n),degree,cue["vocabulary"])
        self.chart=None
        if self.requests & {"chart","wall"}:
            chart=s["chart"]
            need(isinstance(chart,dict),"invalid chart data")
            H,W,S=(vec(chart[k],n) for k in ("half_widths","weights","steps"))
            need(all(q>0 for v in (H,W,S) for q in v),"nonpositive chart parameter")
            ratios=tuple(2*h/t for h,t in zip(H,S))
            need(all(q.denominator==1 for q in ratios),"nonintegral grid sizes")
            epsilon=rational(chart.get("epsilon","1/100"))
            need(epsilon>0,"nonpositive chart epsilon")
            points=tuple(vec(p,n) for p in array(chart.get("points",[])))
            labels=tuple(array(chart.get("labels",[]),len(points)))
            need(all(type(l) in (str,int) for l in labels),"bad task label")
            self.chart=(H,W,S,tuple(map(int,ratios)),epsilon,points,labels)


def exact_cell(chart,center,scales,pt):
    H,_,S,N,_,_,_=chart
    base,direction,D=pt
    out=[]
    for h,s,k,c,a,x,v in zip(H,S,N,center,scales,base,direction):
        u=a*(x-c)+h
        b=a*v
        need(sqrt_sign(u,b,D)>=0 and sqrt_sign(u-k*s,b,D)<=0,"point outside viewport")
        if not b or not D:
            out.append(min(u//s,k-1))
            continue
        lo,hi=0,k
        # Greatest lower cell boundary no larger than the coordinate.
        while lo<hi:
            m=(lo+hi+1)//2
            if sqrt_sign(u-m*s,b,D)>=0:
                lo=m
            else:
                hi=m-1
        out.append(min(lo,k-1))
    return tuple(out)


def rational_pt(vec_value):
    return vec_value,(F(0),)*len(vec_value),F(0)


class ScaleSection(NamedTuple):
    upper_squared: F
    right_closed: bool
    cells: tuple


def exact_root(q):
    n=isqrt(q.numerator)
    d=isqrt(q.denominator)
    return F(n,d) if n*n==q.numerator and d*d==q.denominator else None


def scale_sections(offsets,support,width,step,count):
    distances={abs(x) for x in offsets if x}
    cap2=width*width/support
    if distances:
        cap2=min(cap2,(width/max(distances))**2)
    # The grid is centered. The positive and negative half-axes have the same
    # distances from the center to grid boundaries, including the outer edge.
    first_positive=(count//2+1)*step-width
    crossings=set()
    for distance in distances:
        displacement=first_positive
        while displacement<=width and displacement**2<=cap2*distance**2:
            crossings.add(displacement/distance)
            displacement+=step
    cap=exact_root(cap2)
    if cap is not None:
        crossings.add(cap)

    def section(sample,upper2,right_closed):
        cells=tuple(min((x*sample+width)//step,count-1) for x in offsets)
        return ScaleSection(upper2,right_closed,cells)

    sections=[]
    lower=F(0)
    for upper in sorted(crossings):
        sections.append(section((lower+upper)/2,upper*upper,False))
        sections.append(section(upper,upper*upper,True))
        lower=upper
    if cap is None:
        # sqrt(cap2)-lower=(cap2-lower²)/(sqrt(cap2)+lower).
        # 1+cap2+lower exceeds the denominator, so the sample is interior.
        sample=lower+(cap2-lower*lower)/(1+cap2+lower)
        sections.append(section(sample,cap2,False))
    return sections


def grid_optimum(chart,center,support):
    """Exhaust the rational scale intervals and singleton breakpoints."""
    H,W,S,N,_,points,labels=chart
    axes=[]
    for i,c in enumerate(center):
        offsets=[p[i]-c for p in points]
        axes.append(scale_sections(offsets,support[i],H[i],S[i],N[i]))
    counts=tuple(map(len,axes))
    best=None
    attained=False
    for box in product(*axes):
        by_cell={}
        for cell,label in zip(zip(*(a.cells for a in box)),labels):
            by_cell.setdefault(cell,label)
            if by_cell[cell]!=label:
                break
        else:
            ceilings=[w*w*a.upper_squared for w,a in zip(W,box)]
            limit=min(ceilings)
            if best is None or limit>best:
                best=limit
                attained=False
            if limit==best and exact_root(limit) is not None:
                # At every limiting coordinate the right endpoint is necessary.
                # Other coordinates admit a rational choice above the threshold.
                attained|=all(a.right_closed or t>limit for a,t in zip(box,ceilings))
    return counts,prod(counts),best,attained


def genuine_id(x):
    need(isinstance(x,str) and x,"expected nonempty string ID")
    return x


class Checker:
    def __init__(self,s):
        self.s=s
        self.n=s.n
        self.certs={}
        self.data={}
        self.plans={}

    def ref(self,c,key,*rules):
        name=genuine_id(c[key])
        need(name in self.certs and self.certs[name]["rule"] in rules,f"invalid or forward {key} reference")
        return self.certs[name],self.data[name]

    def geom(self,c,*rules):
        return self.ref(c,"geometry",*(rules or ("quadratic_band","quadratic_body","quadratic_level")))[1]

    def signed_view(self,c):
        g=self.geom(c,"quadratic_band")
        v,description=self.ref(c,"view","coordinate_view")
        need(v["geometry"]==c["geometry"],"view geometry mismatch")
        return g,description

    def target(self,c):
        g=self.geom(c,"quadratic_body")
        t,tau=self.ref(c,"target","nested_target")
        need(t["geometry"]==c["geometry"],"target geometry mismatch")
        return g,tau

    def geometry(self,c,rule):
        n=self.n
        need(n>=2,"quadratic class dimension must be at least two")
        center=vec(c["center"],n)
        B=tuple(vec(row,n) for row in array(c["matrix"],n))
        inv=invert_pd(B)
        Q=ellipsoid(center,B)
        m=rational(c["multiplier"])
        eq,ge=self.s.legal
        one=constant(1,n)
        g={"c":center,"B":B,"inv":inv,"Q":Q}
        if rule=="quadratic_body":
            need(m>0 and not eq and len(ge)==1 and ge[0]==times(plus(one,times(Q,-1)),m),
                 "legal set is not the specified quadratic body")
        else:
            need(m and not ge and len(eq)==1 and eq[0]==times(plus(Q,times(one,-1)),m),
                 "legal set is not the specified quadratic level")
            if rule=="quadratic_level":
                return g
            need(self.s.ambient is not None and not self.s.ambient[0],"band requires ambient inequalities only")
            lower=F(0)
            upper=None
            seed=next(e for e in Q if sum(e)==2)
            for p in self.s.ambient[1]:
                slope=p.get(seed,0)/Q[seed]
                b=p.get((0,)*n,0)-slope*Q.get((0,)*n,0)
                need(p==plus(times(Q,slope),constant(b,n)),"ambient inequality is not affine in Q")
                if slope>0:
                    lower=max(lower,-b/slope)
                elif slope<0:
                    upper=-b/slope if upper is None else min(upper,-b/slope)
                else:
                    need(b>=0,"empty ambient band")
            need(upper is not None and 0<=lower<=1<=upper and
                 (lower,upper)==(rational(c["lower"]),rational(c["upper"])),"band bounds disagree")
            g.update(lower=lower,upper=upper)
        return g

    def verify(self,c):
        r=c["rule"]
        s=self.s
        n=self.n
        if r in ("quadratic_body","quadratic_band","quadratic_level"):
            return self.geometry(c,r)
        if r=="candidate_retraction_failure":
            x=vec(c["point"],n)
            need(s.candidate is not None,"missing candidate")
            y=tuple(at(p,x) for p in s.candidate)
            if c["failure"]=="image_not_legal":
                need(s.ambient is not None and belongs(s.ambient,rational_pt(x)) and
                     not belongs(s.legal,rational_pt(y)),"candidate image failure not witnessed")
            elif c["failure"]=="legal_not_fixed":
                need(belongs(s.legal,rational_pt(x)) and x!=y,"candidate failed-fix witness invalid")
            else:
                raise Rejected("unknown candidate failure")
            return
        if r=="quadratic_discriminant":
            return self.discriminant(c)
        if r=="fixed_chart_viewport_obstruction":
            g=self.geom(c)
            need(s.chart is not None and not s.flags["allow_chart"],"chart must be fixed to identity")
            axis_index=integer(c["axis"])
            need(0<=axis_index<n,"invalid viewport axis")
            if c["source"]=="legal_support":
                need("index" not in c,"legal support has no task-point index")
                squared=g["inv"][axis_index][axis_index]
            else:
                need(c["source"]=="task_point","unknown viewport obstruction source")
                index=integer(c["index"])
                points=s.chart[5]
                need(0<=index<len(points),"invalid task-point index")
                squared=(points[index][axis_index]-g["c"][axis_index])**2
            need(rational(c["value_squared"])==squared>s.chart[0][axis_index]**2,
                 "the fixed chart does not exceed the specified viewport boundary")
            return
        if r=="grid_packing_obstruction":
            need(s.chart is not None,"missing chart")
            counts=s.chart[3]
            nlabels=len(set(s.chart[6]))
            need(tuple(map(integer,array(c["cell_counts"],n)))==counts and
                 integer(c["distinct_labels"])==nlabels>prod(counts),"invalid packing inequality")
            return
        if r=="grid_collision":
            geometries=[self.data[k] for k,c0 in self.certs.items() if c0["rule"] in ("quadratic_body","quadratic_band","quadratic_level")]
            need(geometries,"collision requires previously verified center")
            need(all(g["c"]==geometries[0]["c"] for g in geometries),"ambiguous collision center")
            scales=self.scales(c)
            i,j=integer(c["first_index"]),integer(c["second_index"])
            points,labels=s.chart[5:]
            need(0<=i<len(points) and 0<=j<len(points) and labels[i]!=labels[j],"invalid task pair")
            cell=tuple(map(integer,array(c["cell"],n)))
            need(all(exact_cell(s.chart,geometries[0]["c"],scales,rational_pt(points[k]))==cell for k in (i,j)),
                 "claimed cell collision fails")
            return
        if r in ("topological_no_retraction","pl_no_retraction","radial_repair",
                 "coordinate_view","curved_wall_grid_obstruction","wall_collision"):
            g=self.geom(c,"quadratic_band")
            if r=="topological_no_retraction":
                need(g["lower"]==0 and integer(c["homology_degree"])==n-1,"homology theorem hypotheses fail")
            elif r=="pl_no_retraction":
                need(g["lower"]<g["upper"],"PL theorem needs a nontrivial band")
            elif r=="radial_repair":
                radial_identity(g)
                nonempty=g["lower"]==0
                need(integer(c["cut_dimension"])==(0 if nonempty else -1) and
                     integer(c["cut_cardinality"])==int(nonempty),"wrong radial cut")
                mu=1/norm_matrix(g["inv"])
                L=norm_matrix(g["B"])
                bound=mu/L**2
                rho=rational(c["safe_margin"])
                need((mu,L,bound)==tuple(rational(c[k]) for k in ("mu","Lambda","reach_lower_squared"))
                     and rho>0 and 4*rho**2<bound,"invalid reach/collar certificate")
            elif r=="coordinate_view":
                i=integer(c["coordinate"])
                a,b,k=(rational(c[key]) for key in ("scale","offset","k"))
                need(0<=i<n and a and s.view==plus(times(axis(i,n),a),constant(b,n)),"incorrect input view")
                need(k==g["inv"][i][i]>0,"wrong view-fibre constant")
                # B sends the slope in the conditional center to e_i/k.
                slope=tuple(g["inv"][j][i]/k for j in range(n))
                need(slope[i]==1 and all(sum(row[j]*slope[j] for j in range(n))==F(h==i)/k
                                         for h,row in enumerate(g["B"])),"fibre decomposition")
                return i,k,slope
            elif r=="curved_wall_grid_obstruction":
                need(s.chart is not None and g["lower"]<1<g["upper"],"wall requires a grid and two-sided band")
            else:
                scales=self.scales(c)
                cell=tuple(map(integer,array(c["cell"],n)))
                wall=plus(g["Q"],constant(-1,n))
                for key,sign in (("inside",-1),("outside",1)):
                    pt=point(c[key],n)
                    need(belongs(s.ambient,pt) and value_sign(wall,pt)==sign and
                         exact_cell(s.chart,g["c"],scales,pt)==cell,"invalid wall witness")
            return
        if r in ("fibre_no_commuting_retraction","radial_fibre_failure","coarsest_enrichment",
                 "fibre_repair","sign_enrichment_no_retraction"):
            g,(i,k,slope)=self.signed_view(c)
            if r=="fibre_no_commuting_retraction":
                t=rational(c["t"])
                q=rational(c["qmin"])
                need(g["lower"]<q==t*t/k<1,"fibre ball obstruction hypotheses fail")
            elif r=="radial_fibre_failure":
                x,y=(vec(c[key],n) for key in ("first","second"))
                q1,q2=(at(g["Q"],v) for v in (x,y))
                need(all(belongs(s.ambient,rational_pt(v)) for v in (x,y)) and
                     x[i]==y[i]!=g["c"][i] and q1>0 and q2>0 and q1!=q2,
                     "radial repaired views are not proved different")
            elif r=="coarsest_enrichment":
                radial,_=self.ref(c,"radial","radial_repair")
                need(radial["geometry"]==c["geometry"],"enriched repair geometry mismatch")
            elif r=="fibre_repair":
                fibre_identity(g,i,k,slope)
                cut=g["lower"]<1
                margin=rational(c["safe_margin"])
                need(integer(c["cut_dimension"])==(1 if cut else -1),"incorrect fibre cut")
                if cut:
                    need(margin==0,"nonempty fibre cut approaches the legal level")
                else:
                    need(margin>0 and 4*margin**2*norm_matrix(g["B"])**2<1/norm_matrix(g["inv"]),
                         "unproved collar for cut-free fibre repair")
            else:
                j=1-i
                a=rational(c["branch_multiplier"])
                need(n==2 and g["upper"]>1 and a,"sign theorem hypotheses fail")
                residual=plus(axis(j,n),constant(-g["c"][j],n),
                              times(plus(axis(i,n),constant(-g["c"][i],n)),-slope[j]))
                need(parsepoly(c["branch_polynomial"],n)==s.branch==times(residual,a),
                     "proposed sign is not the conditional branch sign")
            return
        if r in ("nested_target","cue_empty","affine_cue_impossible","cue_repair","cue_leak"):
            need(s.cue is not None and s.cue[3]=="single_threshold","unsupported cue vocabulary")
            cand,tgt,degree,_=s.cue
            if r in ("nested_target","cue_empty"):
                g=self.geom(c,"quadratic_body")
            else:
                g,tau=self.target(c)
            if r=="nested_target":
                tau,m=rational(c["tau"]),rational(c["multiplier"])
                need(0<=tau<1 and m>0 and tgt==times(plus(constant(tau,n),times(g["Q"],-1)),m),
                     "incorrect target identity")
                return tau
            if r=="cue_empty":
                linear=vec(c["linear"],n)
                b=rational(c["constant"])
                support=rational(c["support_squared"])
                need(all(sum(e)<=1 for e in cand) and at(cand,g["c"])==b and
                     all(cand.get(next(iter(axis(i,n))),0)==linear[i] for i in range(n)),"wrong affine cue")
                need(support==sum(linear[i]*g["inv"][i][j]*linear[j] for i in range(n) for j in range(n))
                     and sqrt_sign(b,1,support)<0,"cue may fire")
            elif r=="cue_repair":
                formula=parsepoly(c["polynomial"],n)
                normal=plus(constant(tau,n),times(g["Q"],-1))
                changed=boolean(c["changed"])
                need(degree>=2 and integer(c["degree"])==2 and changed==(formula!=cand),
                     "incorrect cue degree or change indicator")
                if changed:
                    need(s.flags["allow_cue"] and formula==normal,"disallowed or incorrect replacement cue")
                else:
                    pivot=next(iter(normal))
                    factor=formula.get(pivot,0)/normal[pivot]
                    need(factor>0 and formula==times(normal,factor),"unchanged cue fails target identity")
            elif r=="cue_leak":
                pt=point(c["point"],n)
                need(belongs(s.legal,pt) and value_sign(cand,pt)>=0 and value_sign(tgt,pt)<0,
                     "cue leak not witnessed")
            return
        if r in ("chart_bound","grid_chart_optimum","diagonal_chart"):
            g=self.geom(c)
            need(s.chart is not None,"missing chart")
            H,W,_,_,eps,points,labels=s.chart
            support=tuple(g["inv"][i][i] for i in range(n))
            sq=min(w*w*h*h/q for w,h,q in zip(W,H,support))
            if r=="chart_bound":
                attained=all(isqrt(i)**2==i for i in (sq.numerator,sq.denominator))
                need(vec(c["support_squared"],n)==support and rational(c["supremum_squared"])==sq and
                     boolean(c["attained"])==attained,"invalid diagonal co-norm bound")
                return sq
            bound,_=self.ref(c,"bound","chart_bound")
            need(bound["geometry"]==c["geometry"],"chart bound geometry mismatch")
            if r=="grid_chart_optimum":
                counts,boxes,limit,attained=grid_optimum(s.chart,g["c"],support)
                reported=c["supremum_squared"]
                need(array(c["axis_atom_counts"],n) and tuple(map(integer,c["axis_atom_counts"]))==counts
                     and integer(c["boxes_checked"])==boxes,"incorrect enumeration size")
                need(boolean(c["feasible"])==(limit is not None) and boolean(c["attained"])==attained
                     and (None if reported is None else rational(reported))==limit,
                     "grid feasibility, optimum, or attainment disagrees with the full enumeration")
                return limit
            grid,sq=self.ref(c,"grid_bound","grid_chart_optimum")
            need(grid["geometry"]==c["geometry"] and grid["bound"]==c["bound"] and sq is not None,
                 "diagonal chart needs its feasible grid optimum")
            scales=self.scales(c)
            m=min(w*a for w,a in zip(W,scales))
            need(all(a*a*q<=h*h for a,q,h in zip(scales,support,H)),"viewport does not enclose legal set")
            need(rational(c["margin"])==m and boolean(c["optimal"])==(m*m==sq) and rational(c["epsilon"])==eps,
                 "chart margin or optimality claim fails")
            purpose=c["purpose"]
            if purpose=="optimized":
                need((m+eps)**2>sq,"chart fails the approximation tolerance")
            else:
                need(purpose=="identity" and all(a==1 for a in scales),"incorrect identity chart")
            cells=[exact_cell(s.chart,g["c"],scales,rational_pt(x)) for x in points]
            reported=[tuple(map(integer,array(cell,n))) for cell in array(c["cells"],len(cells))]
            need(cells==reported,"incorrect grid assignment")
            by_cell={}
            for cell,label in zip(cells,labels):
                need(cell not in by_cell or by_cell[cell]==label,"different labels in the same cell")
                by_cell[cell]=label
            return
        raise Rejected(f"unknown certificate rule {r!r}")

    def scales(self,c):
        need(self.s.chart is not None,"missing chart input")
        scales=vec(c["scales"],self.n)
        need(all(a>0 for a in scales),"nonpositive diagonal scale")
        return scales

    def discriminant(self,c):
        n=self.n
        i,j=integer(c["view_coordinate"]),integer(c["eliminated_coordinate"])
        need(n==2 and {i,j}=={0,1},"discriminant requires two variables")
        view=self.s.view
        need(view and {e for e in view if sum(e)}==set(axis(i,n)),"wrong discriminant view axis")
        eq,ge=self.s.legal
        need(len(eq)==1 and not ge,"discriminant requires one legal equation")
        a=rational(c["a"])
        b,con,disc=(trim(vec(c[key])) for key in ("b","c","discriminant"))
        need(a!=0,"zero leading quadratic coefficient")
        def uni(coeffs):
            return plus(*({tuple(h if k==i else 0 for k in range(n)):v}
                          for h,v in enumerate(coeffs)))
        y=axis(j,n)
        need(eq[0]==plus(times(mul(y,y),a),mul(uni(b),y),uni(con)),"curve decomposition fails")
        need(uni(disc)==plus(mul(uni(b),uni(b)),times(uni(con),-4*a)),"discriminant identity fails")
        need(uni(trim(vec(c["resultant"])))==times(uni(disc),-a),"resultant identity fails")
        need(boolean(c["degenerate"])==(not disc),"wrong degeneracy flag")
        signs=sturm_intervals(disc,c["intervals"])
        need(list(map(integer,array(c["derivative_signs"],len(signs))))==signs,"incorrect derivative signs")
        return disc

    def permitted_repair(self,r):
        if integer(r["cut_dimension"])>=0 and not self.s.flags["allow_cut"]:
            return False
        return r["rule"]!="fibre_repair" or self.s.flags["allow_change_repair"]

    def chart_allowed(self,c):
        return self.s.flags["allow_chart"] or all(a==1 for a in self.scales(c))

    def decision(self,request,d):
        status=d["status"]
        need(status in ("CERTIFIED","OBSTRUCTED","INCONCLUSIVE"),"unknown decision status")
        need(isinstance(d["reason"],str) and d["reason"].strip(),"empty decision explanation")
        ids=array(d["certificates"])
        need(all(genuine_id(i) in self.certs for i in ids) and len(ids)==len(set(ids)),"unknown or repeated evidence")
        if status=="INCONCLUSIVE":
            return
        certs=[self.certs[i] for i in ids]
        def of(rule):
            return [c for c in certs if c["rule"]==rule]
        permitted=self.s.flags
        positive=status=="CERTIFIED"
        if request=="retraction":
            if positive:
                valid=any(self.permitted_repair(c) for c in of("radial_repair")+of("fibre_repair"))
            else:
                valid=of("topological_no_retraction") and not permitted["allow_cut"]
        elif request=="view":
            if positive:
                valid=any(self.permitted_repair(c) for c in of("fibre_repair"))
                for c in of("coarsest_enrichment"):
                    valid=valid or (permitted["allow_enrichment"] and self.permitted_repair(self.certs[c["radial"]]))
                if not valid:
                    for c in of("radial_repair"):
                        g=self.geom(c)
                        valid=valid or (g["lower"]==g["upper"]==1 and
                                        any(v["geometry"]==c["geometry"] for v in self.certs.values()
                                            if v["rule"]=="coordinate_view"))
            else:
                # Each accepted explanation rules out every allowed strategy.
                valid=bool(of("topological_no_retraction") and not permitted["allow_cut"])
                for c in of("fibre_no_commuting_retraction")+of("radial_fibre_failure"):
                    g=self.geom(c)
                    radial_path=permitted["allow_enrichment"] and (g["lower"]>0 or permitted["allow_cut"])
                    fibre_path=permitted["allow_change_repair"] and (g["lower"]==1 or permitted["allow_cut"])
                    radial_fails=(c["rule"]=="radial_fibre_failure" or c["rule"]=="fibre_no_commuting_retraction")
                    valid=valid or (radial_fails and not radial_path and not fibre_path)
        elif request=="fold":
            valid=positive and of("quadratic_discriminant")
        elif request=="cue":
            if positive:
                valid=of("cue_repair")
            else:
                valid=(self.s.cue is not None and self.s.cue[2]<=1 and of("affine_cue_impossible")) or (
                    not permitted["allow_cue"] and (of("cue_empty") or of("cue_leak")))
        elif request=="chart":
            if positive:
                valid=any(self.chart_allowed(c) for c in of("diagonal_chart"))
            else:
                valid=of("fixed_chart_viewport_obstruction") or of("grid_packing_obstruction") or any(not c["feasible"] for c in of("grid_chart_optimum")) or (not permitted["allow_chart"] and
                    any(all(a==1 for a in self.scales(c)) for c in of("grid_collision")))
        elif request=="pl":
            if positive:
                valid=any(self.geom(c)["lower"]==self.geom(c)["upper"]==1 for c in of("radial_repair"))
            else:
                valid=of("pl_no_retraction")
        else:
            valid=not positive and of("curved_wall_grid_obstruction")
        need(valid,f"{request} {status} lacks a matching proof")

    def plan(self,p):
        s=self.s
        requests=s.requests
        strategy=p["strategy"]
        pid=genuine_id(p["id"])
        need(pid not in self.plans,"duplicate plan ID")
        geometric=bool(requests & {"view","retraction"})
        if p["geometry"] is None:
            need(not geometric and p["cue"] is None and p["chart"] is None,"plan geometry missing")
        else:
            self.geom(p)
        cost=[-1,0,0,0,0,F(0)]
        if strategy=="observables_only":
            need(not geometric and p["retraction"] is None and p["enrichment"] is None,
                 "observable plan cannot supply a geometric task")
        else:
            need(geometric and strategy in ("radial_plain","radial_enriched","fibre"),"unknown or unrequested strategy")
            role="fibre_repair" if strategy=="fibre" else "radial_repair"
            r,_=self.ref(p,"retraction",role)
            need(r["geometry"]==p["geometry"] and self.permitted_repair(r),"disallowed or mismatched retraction")
            cost[0]=integer(r["cut_dimension"])
            if strategy=="radial_enriched":
                e,_=self.ref(p,"enrichment","coarsest_enrichment")
                need("view" in requests and s.flags["allow_enrichment"] and
                     e["geometry"]==p["geometry"] and e["radial"]==p["retraction"],"invalid view enrichment")
                cost[1]=1
            else:
                need(p["enrichment"] is None,"unexpected enrichment")
                if strategy=="fibre":
                    need("view" in requests,"fibre option requires a view")
                    cost[2]=1
                elif "view" in requests:
                    g=self.geom(p)
                    need(g["lower"]==g["upper"]==1 and any(c["rule"]=="coordinate_view" and
                         c["geometry"]==p["geometry"] for c in self.certs.values()),
                         "radial map does not certify plain-view commutation")
        if "cue" in requests:
            cue,_=self.ref(p,"cue","cue_repair")
            need(cue["geometry"]==p["geometry"],"cue geometry mismatch")
            cost[3]=integer(cue["degree"])
        else:
            need(p["cue"] is None,"unrequested cue")
        if "chart" in requests:
            chart,_=self.ref(p,"chart","diagonal_chart")
            need(chart["geometry"]==p["geometry"] and self.chart_allowed(chart),"disallowed or mismatched chart")
            cost[4]=int(any(a!=1 for a in self.scales(chart)))
            cost[5]=-rational(chart["margin"])
        else:
            need(p["chart"] is None,"unrequested chart")
        need(vec(p["cost"],6)==tuple(cost),"incorrect plan cost")
        self.plans[pid]=tuple(cost)


    def catalogue(self,plans):
        """Verify the product of all allowed constructors actually proved in this output."""
        roles={}
        for c in self.certs.values():
            roles.setdefault(c["rule"],[]).append(c)
        req=self.s.requests
        signature=lambda p: (p["strategy"],p["retraction"],p["enrichment"],p["cue"],p["chart"])
        charts=roles.get("diagonal_chart",[]) if "chart" in req else [None]
        cues=roles.get("cue_repair",[]) if "cue" in req else [None]
        strategies=[]
        if not (req & {"retraction","view"}):
            strategies.append(("observables_only",None,None))
        else:
            for r in roles.get("radial_repair",[]):
                if not self.permitted_repair(r):
                    continue
                g=self.geom(r)
                same=g["lower"]==g["upper"]==1
                if "view" not in req or same:
                    strategies.append(("radial_plain",r["id"],None))
                elif self.s.flags["allow_enrichment"]:
                    for e in roles.get("coarsest_enrichment",[]):
                        if e["radial"]==r["id"]:
                            strategies.append(("radial_enriched",r["id"],e["id"]))
            if "view" in req:
                for r in roles.get("fibre_repair",[]):
                    g=self.geom(r)
                    if self.permitted_repair(r) and g["lower"]!=g["upper"]:
                        strategies.append(("fibre",r["id"],None))
        expected=set()
        for strategy,cue,chart in product(strategies,cues,charts):
            if chart is not None and not self.chart_allowed(chart):
                continue
            ids=[c["geometry"] for c in (cue,chart) if c is not None]
            if strategy[1] is not None:
                ids.append(self.certs[strategy[1]]["geometry"])
            if len(set(ids))<=1:
                expected.add(strategy+(cue and cue["id"],chart and chart["id"]))
        actual=[signature(p) for p in plans]
        need(len(actual)==len(set(actual)) and set(actual)==expected,
             "plans do not enumerate every allowed combination of certified candidates")
        need(expected,"complete decisions lack a feasible catalogue entry")

    def result(self,r):
        need(integer(r["version"])==1 and r["pareto_scope"]=="policy_catalogue","invalid output header")
        need(r["status"] in ("CERTIFIED","INCONCLUSIVE"),"valid input mislabeled invalid or unknown status")
        for c in array(r["certificates"]):
            name=genuine_id(c["id"])
            need(name not in self.certs,"duplicate certificate ID")
            try:
                data=self.verify(c)
            except (ValueError, KeyError, TypeError, IndexError, ArithmeticError) as e:
                raise Rejected(f"certificate {name} ({c.get('rule')}): {e}") from e
            self.certs[name]=c
            self.data[name]=data
        decisions=r["decisions"]
        need(isinstance(decisions,dict) and set(decisions)==self.s.requests,"missing or extra request decision")
        for op,d in decisions.items():
            self.decision(op,d)
        incomplete=any(d["status"]=="INCONCLUSIVE" for d in decisions.values())
        need((r["status"]=="INCONCLUSIVE")==incomplete,"top-level status disagrees with decisions")
        blocks=incomplete or any(d["status"]=="OBSTRUCTED" for k,d in decisions.items() if k not in ("pl","fold"))
        plans=array(r["plans"])
        need(not (blocks and plans),"feasible plan claimed despite an obstruction or unresolved task")
        for p in plans:
            try:
                self.plan(p)
            except (ValueError, KeyError, TypeError, IndexError, ArithmeticError) as e:
                raise Rejected(f"plan {p.get('id')}: {e}") from e
        if not blocks:
            self.catalogue(plans)
        frontier=array(r["frontier"])
        need(len(frontier)==len(set(frontier)),"duplicate frontier ID")
        def dominates(a,b):
            return a!=b and all(x<=y for x,y in zip(a,b))
        exact={k for k,c in self.plans.items() if not any(dominates(d,c) for d in self.plans.values())}
        need(set(frontier)==exact,"incorrect finite Pareto frontier")


def check(spec,result):
    """Check an output against its original input and previously accepted evidence."""
    report={"ok":False,"errors":[],"verified_certificates":0,"verified_plans":0}
    verifier=None
    try:
        try:
            inp=Input(spec)
        except (ValueError, KeyError, IndexError, ArithmeticError, TypeError) as e:
            need(isinstance(result,dict) and result.get("status")=="INVALID_INPUT",f"invalid input: {e}")
            need(integer(result["version"])==1 and result["pareto_scope"]=="policy_catalogue"
                 and result["decisions"]=={} and all(result[k]==[] for k in ("certificates","plans","frontier"))
                 and array(result["errors"]) and all(isinstance(x,str) and x for x in result["errors"]),
                 "malformed INVALID_INPUT output")
        else:
            verifier=Checker(inp)
            verifier.result(result)
        report["ok"]=True
    except (ValueError, KeyError, TypeError, IndexError, ArithmeticError, AttributeError, RecursionError) as e:
        report["errors"].append(str(e) or type(e).__name__)
    if verifier is not None:
        report["verified_certificates"]=len(verifier.certs)
        report["verified_plans"]=len(verifier.plans)
    return report


def main():
    if hasattr(sys,"set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("result")
    args=parser.parse_args()
    try:
        with open(args.input,encoding="utf-8") as f:
            spec=json.load(f,parse_int=lambda value:rational(value).numerator)
        with open(args.result,encoding="utf-8") as f:
            result=json.load(f,parse_int=lambda value:rational(value).numerator)
        report=check(spec,result)
    except (OSError,ValueError,RecursionError) as e:
        report={"ok":False,"errors":[str(e)],"verified_certificates":0,"verified_plans":0}
    print(json.dumps(report,ensure_ascii=False))
    return 0 if report["ok"] else 1


if __name__=="__main__":
    sys.exit(main())
