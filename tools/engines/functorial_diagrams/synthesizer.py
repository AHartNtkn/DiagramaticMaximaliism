#!/usr/bin/env python3
"""Q77: exact, typed simultaneous native-coordinate synthesis.

Input names never select algorithms. Dispatch uses only declared operation
signatures. Mathematical claims are independently checked by checker.py.
"""
import argparse
from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import sys

def require(condition, message):
    if not condition:
        raise ValueError(message)

def rat(x):
    require(type(x) is int or isinstance(x,str), "rational token must be integer or fraction string")
    if isinstance(x,str):
        require(re.fullmatch(r"-?[0-9]+(?:/[1-9][0-9]*)?",x) is not None,"invalid rational token")
        if "/" in x:
            numerator,denominator=map(int,x.split("/"))
            require(math.gcd(numerator,denominator)==1,"rational string is not reduced")
    return Fraction(x)

def pack(x):
    if isinstance(x,Fraction):
        return x.numerator if x.denominator==1 else str(x)
    if isinstance(x,(list,tuple)):
        return [pack(y) for y in x]
    if isinstance(x,dict):
        return {k:pack(v) for k,v in x.items()}
    return x

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()

def keys(d, required, optional=()):
    require(isinstance(d,dict), "record expected")
    require(set(required)<=set(d)<=set(required)|set(optional), "missing or unknown record key")

def int_index(x,n):
    return type(x) is int and 0<=x<n

def vectors(data):
    require(isinstance(data,list) and bool(data),"nonempty point list required")
    require(all(isinstance(row,list) for row in data),"point rows required")
    dim=len(data[0])
    require(all(len(row)==dim for row in data),"ragged point list")
    return [[rat(v) for v in row] for row in data]

def rref(rows,ncols=None):
    a=[[Fraction(x) for x in row] for row in rows]
    cols=ncols if ncols is not None else (len(a[0]) if a else 0)
    k=0
    pivots=[]
    for j in range(cols):
        pivot=next((i for i in range(k,len(a)) if a[i][j]),None)
        if pivot is None:
            continue
        a[k],a[pivot]=a[pivot],a[k]
        q=a[k][j]
        a[k]=[v/q for v in a[k]]
        for i in range(len(a)):
            if i!=k and a[i][j]:
                q=a[i][j]
                a[i]=[v-q*w for v,w in zip(a[i],a[k])]
        pivots.append(j)
        k+=1
        if k==len(a):
            break
    return a,pivots

def rank(rows,ncols=None):
    return len(rref(rows,ncols)[1])

def solve(rows,b,n):
    """Unique solution of a possibly overdetermined system, or None."""
    require(len(rows)==len(b),"linear system row mismatch")
    aug=[list(row)+[y] for row,y in zip(rows,b)]
    a,piv=rref(aug,n)
    if any(all(not x for x in row[:n]) and row[n] for row in a):
        return None
    if len(piv)!=n:
        return None
    out=[Fraction(0)]*n
    for row,j in zip(a,piv):
        out[j]=row[n]
    return out

def adjunction(e,spec,reals):
    keys(e,["id","left","right"])
    l=spec["arrows"][e["left"]]; r=spec["arrows"][e["right"]]
    require((l["source"],l["target"])==(r["target"],r["source"]),"adjunction endpoints not reversed")
    p=spec["objects"][l["source"]]; q=spec["objects"][l["target"]]
    require(p["kind"]==q["kind"]=="poset","adjunction needs posets")
    lm=l["map"]; rm=r["map"]
    witness=None
    for x in range(len(lm)):
        for y in range(len(rm)):
            a=q["leq"][lm[x]][y]; b=p["leq"][x][rm[y]]
            if a!=b and witness is None:
                witness={"x":x,"y":y,"left_leq":a,"right_leq":b}
    c=[rm[lm[x]] for x in range(len(lm))]
    i=[lm[rm[y]] for y in range(len(rm))]
    valid=witness is None
    if valid:
        for u in reals[l["source"]]["upsets"]:
            require(set(u)<={x for x in range(len(c)) if c[x] in u},"ambient unit subset inequality fails")
        for v in reals[l["target"]]["upsets"]:
            require({y for y in range(len(i)) if i[y] in v}<=set(v),"ambient counit subset inequality fails")
        require(all(c[c[x]]==c[x] for x in range(len(c))),"closure not idempotent")
        require(all(i[i[y]]==i[y] for y in range(len(i))),"interior not idempotent")
    return {"id":e["id"],"valid":valid,"witness":witness,"closure":c,"interior":i,
            "fixed_source":[x for x in range(len(c)) if c[x]==x],
            "fixed_target":[y for y in range(len(i)) if i[y]==y],
            "image_right":sorted(set(rm)),"image_left":sorted(set(lm))}

def fiber_generators(left,right,f,g):
    """Generate the full affine fiber polytope using exact barycentric BFS."""
    n=len(left); m=len(right)
    lf=[evaluate(f["matrix"],f["offset"],x) for x in left]
    rg=[evaluate(g["matrix"],g["offset"],y) for y in right]
    bd=len(lf[0])
    e=[[Fraction(1)]*n+[Fraction(0)]*m,
       [Fraction(0)]*n+[Fraction(1)]*m]
    e += [[lf[j][k] for j in range(n)]+[-rg[j][k] for j in range(m)] for k in range(bd)]
    rhs=[Fraction(1),Fraction(1)]+[Fraction(0)]*bd
    r=rank(e,n+m); result=set()
    for cols in itertools.combinations(range(n+m),r):
        sol=solve([[row[j] for j in cols] for row in e],rhs,r)
        if sol is None or any(x<0 for x in sol):
            continue
        weights=[Fraction(0)]*(n+m)
        for j,x in zip(cols,sol):
            weights[j]=x
        a=tuple(sum((weights[j]*left[j][k] for j in range(n)),Fraction(0)) for k in range(len(left[0])))
        b=tuple(sum((weights[n+j]*right[j][k] for j in range(m)),Fraction(0)) for k in range(len(right[0])))
        result.add(a+b)
    return [list(x) for x in sorted(result)]

def pullback(e,arrows,objects):
    keys(e,["id","apex","left","right","base","to_left","to_right","left_to_base","right_to_base"])
    for name in ("apex","left","right","base"):
        require(objects[e[name]]["kind"]=="polytope","pullback profile requires polytopes")
    p=arrows[e["to_left"]]; q=arrows[e["to_right"]]
    f=arrows[e["left_to_base"]]; g=arrows[e["right_to_base"]]
    require((p["source"],p["target"],q["source"],q["target"],f["source"],f["target"],g["source"],g["target"])==
            (e["apex"],e["left"],e["apex"],e["right"],e["left"],e["base"],e["right"],e["base"]),"pullback endpoint mismatch")
    apex=objects[e["apex"]]["points"]
    paired=[evaluate(p["matrix"],p["offset"],x)+evaluate(q["matrix"],q["offset"],x) for x in apex]
    lt,la,lb=path_map(e["apex"],[e["to_left"],e["left_to_base"]],arrows,objects)
    rt,ra,rb=path_map(e["apex"],[e["to_right"],e["right_to_base"]],arrows,objects)
    commutes=la==ra and lb==rb
    gen=fiber_generators(objects[e["left"]]["points"],objects[e["right"]]["points"],f,g)
    cr=affine_rank(paired); inj=cr==objects[e["apex"]]["dimension"]
    onto=bool(gen) and all(convex_member(v,paired) for v in gen) and all(convex_member(v,gen) for v in paired)
    return {"id":e["id"],"valid":commutes and inj and onto,"commutes":commutes,
            "injective":inj,"onto":onto,"fiber_generators":gen,"comparison_rank":cr}

def chain_order(o):
    require(o["kind"]=="poset","chain dimension witness needs posets")
    le=o["leq"]; n=len(le)
    require(all(le[x][y] or le[y][x] for x in range(n) for y in range(n)),"dimension proof requires chains")
    return sorted(range(n),key=lambda x:sum(le[y][x] for y in range(n)))

def dimension_claim(e,spec,reals):
    kind=e["kind"]
    if kind=="threshold_family":
        keys(e,["id","kind","source","arrows"])
        order=chain_order(spec["objects"][e["source"]]); n=len(order)
        require(isinstance(e["arrows"],list),"threshold arrows must be an array")
        require(n>=2 and len(e["arrows"])==n-1,"need all proper thresholds")
        for k,name in enumerate(e["arrows"],1):
            a=spec["arrows"][name]
            require(a["source"]==e["source"],"threshold source mismatch")
            target=chain_order(spec["objects"][a["target"]])
            require(len(target)==2,"threshold target not a two-element chain")
            require([a["map"][x] for x in order]==[target[int(j>=k)] for j in range(n)],"wrong threshold")
        for o in spec["objects"].values():
            chain_order(o)
        upper=max(x["dimension"] for x in reals.values())
        return {"id":e["id"],"kind":kind,"lower":n-1,"upper":upper,"optimal":upper==n-1,
                "individual_max":1,"source":e["source"],"thresholds":n-1}
    if kind=="affine_collision":
        keys(e,["id","kind","arrow"])
        a=spec["arrows"][e["arrow"]]
        chain_order(spec["objects"][a["source"]]); chain_order(spec["objects"][a["target"]])
        vals=a["map"]
        require(1<len(set(vals))<len(vals),"need nonconstant noninjective chain map")
        upper=reals[a["source"]]["dimension"]
        return {"id":e["id"],"kind":kind,"lower":2,"upper":upper,"optimal":upper==2,
                "individual_max":1,"arrow":e["arrow"]}
    raise ValueError("unsupported dimension proof pattern")

def synthesize(spec):
    keys(spec,["schema","id","title","objects","arrows"],
         ["equations","exact_sequences","adjunctions","pullbacks","dimension_claims"])
    require(spec["schema"]=="Q77/1","unknown schema")
    require(isinstance(spec["id"],str) and isinstance(spec["title"],str),"diagram id/title must be text")
    require(isinstance(spec["objects"],dict) and isinstance(spec["arrows"],dict),"objects/arrows must be dictionaries")
    require(all(isinstance(x,str) for x in spec["objects"]) and all(isinstance(x,str) for x in spec["arrows"]),"identifiers must be strings")
    for key in ("equations","exact_sequences","adjunctions","pullbacks","dimension_claims"):
        vals=spec.get(key,[])
        require(isinstance(vals,list),"obligation list expected")
        require(all(isinstance(v,dict) and isinstance(v.get("id"),str) for v in vals),"obligation id required")
        require(len({v["id"] for v in vals})==len(vals),"duplicate obligation id")
    objs={name:synth_object(o) for name,o in spec["objects"].items()}
    arrows={name:synth_arrow(a,spec["objects"],objs) for name,a in spec["arrows"].items()}
    eqs=[equation(e,arrows,objs) for e in spec.get("equations",[])]
    seqs=[exact_sequence(e,spec,objs) for e in spec.get("exact_sequences",[])]
    adjs=[adjunction(e,spec,objs) for e in spec.get("adjunctions",[])]
    pbs=[pullback(e,arrows,objs) for e in spec.get("pullbacks",[])]
    dims=[dimension_claim(e,spec,objs) for e in spec.get("dimension_claims",[])]
    status="realized" if all(x["valid"] for x in eqs+seqs+adjs+pbs) else "obstructed"
    return pack({"schema":"Q77/certificate/1","input_sha256":digest(spec),"id":spec["id"],
            "status":status,"objects":objs,"arrows":arrows,"equations":eqs,"exact_sequences":seqs,
            "adjunctions":adjs,"pullbacks":pbs,"dimensions":dims})

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("--output","-o",type=Path)
    args=parser.parse_args()
    try:
        spec=json.loads(args.input.read_text())
        cert=synthesize(spec)
        data=json.dumps(cert,indent=2,ensure_ascii=False)+"\n"
        if args.output:
            args.output.parent.mkdir(parents=True,exist_ok=True)
            args.output.write_text(data)
        else:
            print(data,end="")
        return 0
    except (ValueError,KeyError,TypeError,IndexError) as exc:
        print(json.dumps({"status":"input_error","error":str(exc)}),file=sys.stderr)
        return 2

def affine_rank(points):
    return rank([[v-w for v,w in zip(p,points[0])] for p in points[1:]],len(points[0]))

def frame(points):
    origin=points[0]
    basis=[]
    for p in points[1:]:
        v=[a-b for a,b in zip(p,origin)]
        if rank(basis+[v],len(origin))>len(basis):
            basis.append(v)
    return origin,basis

def coordinates(point,frm):
    origin,basis=frm
    cols=[[v[j] for v in basis] for j in range(len(origin))]
    answer=solve(cols,[x-y for x,y in zip(point,origin)],len(basis))
    require(answer is not None,"point is outside declared affine span")
    return answer

def affine_fit(points,images):
    require(len(points)==len(images),"affine interpolation length mismatch")
    require(all(len(y)==len(images[0]) for y in images),"ragged arrow images")
    d=len(points[0])
    rows=[p+[Fraction(1)] for p in points]
    coeff=[]
    for j in range(len(images[0])):
        c=solve(rows,[y[j] for y in images],d+1)
        require(c is not None,"prescribed images violate affine dependence")
        coeff.append(c)
    return [row[:-1] for row in coeff],[row[-1] for row in coeff]

def evaluate(matrix,offset,x,moduli=None):
    y=[sum((a*b for a,b in zip(row,x)),Fraction(0))+c
       for row,c in zip(matrix,offset)]
    if moduli is not None:
        y=[v%m for v,m in zip(y,moduli)]
    return y

def convex_member(point,vertices):
    n=len(vertices)
    rows=[[v[j] for v in vertices] for j in range(len(point))]+[[Fraction(1)]*n]
    rhs=list(point)+[Fraction(1)]
    r=rank(rows,n)
    for cols in itertools.combinations(range(n),r):
        answer=solve([[row[j] for j in cols] for row in rows],rhs,r)
        if answer is not None and all(x>=0 for x in answer):
            return True
    return False

def validate_group(o):
    keys(o,["kind","labels","zero","add","moduli"],["multiply","one"])
    labels=o["labels"]
    require(isinstance(labels,list) and labels and all(isinstance(x,str) for x in labels),"group labels required")
    require(len(set(labels))==len(labels),"labels must be distinct")
    n=len(labels); z=o["zero"]; add=o["add"]
    require(int_index(z,n),"bad group zero")
    require(isinstance(add,list) and len(add)==n and all(isinstance(r,list) and len(r)==n and all(int_index(x,n) for x in r) for r in add),"bad addition table")
    mods=o["moduli"]
    require(isinstance(mods,list) and all(type(m) is int and m>=2 for m in mods),"invalid cyclic factors")
    require(math.prod(mods)==n,"cyclic factor cardinality mismatch")
    for a in range(n):
        require(add[z][a]==a and add[a][z]==a,"not an additive identity")
        require(any(add[a][b]==z for b in range(n)),"additive inverse missing")
        for b in range(n):
            require(add[a][b]==add[b][a],"addition not commutative")
            for c in range(n):
                require(add[add[a][b]][c]==add[a][add[b][c]],"addition not associative")
    require(("multiply" in o)==("one" in o),"incomplete ring declaration")
    if "multiply" in o:
        mul=o["multiply"]; one=o["one"]
        require(int_index(one,n),"bad multiplicative unit")
        require(isinstance(mul,list) and len(mul)==n and all(isinstance(r,list) and len(r)==n and all(int_index(x,n) for x in r) for r in mul),"bad multiplication table")
        for a in range(n):
            require(mul[a][one]==a and mul[one][a]==a,"ring unit fails")
            for b in range(n):
                require(mul[a][b]==mul[b][a],"multiplication not commutative")
                for c in range(n):
                    require(mul[mul[a][b]][c]==mul[a][mul[b][c]],"multiplication not associative")
                    require(mul[a][add[b][c]]==add[mul[a][b]][mul[a][c]],"distributivity fails")

def scalar(o,k,g):
    x=o["zero"]
    for _ in range(k):
        x=o["add"][x][g]
    return x

def group_realization(o):
    validate_group(o)
    n=len(o["labels"]); mods=o["moduli"]
    grid=list(itertools.product(*(range(m) for m in mods)))
    choices=[]
    for m in mods:
        good=[]
        for g in range(n):
            x=o["zero"]
            for j in range(1,m+1):
                x=o["add"][x][g]
                if x==o["zero"]:
                    if j==m:
                        good.append(g)
                    break
        choices.append(good)
    for generators in itertools.product(*choices):
        forward={}
        for p in grid:
            x=o["zero"]
            for k,g in zip(p,generators):
                x=o["add"][x][scalar(o,k,g)]
            forward[p]=x
        if len(set(forward.values()))!=n:
            continue
        points=[None]*n
        for p,i in forward.items():
            points[i]=list(p)
        if "multiply" in o:
            if points[o["one"]]!=[1%m for m in mods]:
                continue
            if any(points[o["multiply"][a][b]]!=[(x*y)%m for x,y,m in zip(points[a],points[b],mods)] for a in range(n) for b in range(n)):
                continue
        return {"kind":"abelian","dimension":len(mods),"points":points,"moduli":mods}
    raise ValueError("no exact isomorphism in the declared modular medium")

def poset_realization(o):
    keys(o,["kind","labels","leq"])
    require(isinstance(o["labels"],list),"poset labels must be an array")
    n=len(o["labels"]); le=o["leq"]
    require(n>0 and all(isinstance(x,str) for x in o["labels"]) and len(set(o["labels"]))==n,"invalid poset labels")
    require(isinstance(le,list) and len(le)==n and all(isinstance(r,list) and len(r)==n and all(type(v) is bool for v in r) for r in le),"invalid order relation")
    for i in range(n):
        require(le[i][i],"order not reflexive")
        for j in range(n):
            require(i==j or not(le[i][j] and le[j][i]),"order not antisymmetric")
            for k in range(n):
                require(not(le[i][j] and le[j][k]) or le[i][k],"order not transitive")
    ups=[]
    for mask in range(1,(1<<n)-1):
        if all(not(mask>>i&1 and le[i][j]) or mask>>j&1 for i in range(n) for j in range(n)):
            ups.append([i for i in range(n) if mask>>i&1])
    pts=[[int(i in u) for u in ups] for i in range(n)]
    return {"kind":"poset","dimension":len(ups),"points":pts,"upsets":ups}

def polytope_realization(o):
    keys(o,["kind","vertices"])
    v=vectors(o["vertices"]); f=frame(v)
    return {"kind":"polytope","dimension":len(f[1]),"points":[coordinates(p,f) for p in v]}

def synth_object(o):
    require(isinstance(o,dict) and "kind" in o,"typed structure required")
    if o["kind"]=="abelian":
        return group_realization(o)
    if o["kind"]=="poset":
        return poset_realization(o)
    if o["kind"]=="polytope":
        return polytope_realization(o)
    raise ValueError("unsupported native signature")

def finite_map(a,s,t):
    f=a["map"]; n=len(s["labels"]); m=len(t["labels"])
    require(isinstance(f,list) and len(f)==n and all(int_index(x,m) for x in f),"invalid finite map")
    if s["kind"]=="abelian":
        require(f[s["zero"]]==t["zero"],"map does not preserve zero")
        require(("multiply" in s)==("multiply" in t),"ring map endpoint signature mismatch")
        for i in range(n):
            for j in range(n):
                require(f[s["add"][i][j]]==t["add"][f[i]][f[j]],"map does not preserve addition")
                if "multiply" in s:
                    require(f[s["multiply"][i][j]]==t["multiply"][f[i]][f[j]],"map does not preserve multiplication")
        if "multiply" in s:
            require(f[s["one"]]==t["one"],"map does not preserve unit")
    else:
        require(all(not s["leq"][i][j] or t["leq"][f[i]][f[j]] for i in range(n) for j in range(n)),"map not monotone")
    return f

def synth_arrow(a,objects,realizations):
    require(a["source"] in objects and a["target"] in objects,"unknown arrow endpoint")
    s=objects[a["source"]]; t=objects[a["target"]]
    sr=realizations[a["source"]]; tr=realizations[a["target"]]
    require(s["kind"]==t["kind"],"arrow signature mismatch")
    kind=s["kind"]; d=sr["dimension"]; e=tr["dimension"]
    if kind in ("abelian","poset"):
        keys(a,["source","target","map"]); f=finite_map(a,s,t)
    else:
        keys(a,["source","target","images"])
    if kind=="abelian":
        srcidx={tuple(p):i for i,p in enumerate(sr["points"])}
        cols=[]
        for j in range(d):
            gen=tuple(int(j==k) for k in range(d))
            cols.append(tr["points"][f[srcidx[gen]]])
        matrix=[[cols[j][i] for j in range(d)] for i in range(e)]
        offset=[0]*e
        require(all((matrix[i][j]*sr["moduli"][j])%tr["moduli"][i]==0 for i in range(e) for j in range(d)),"modular map not well-defined")
        native="modular"
    elif kind=="poset":
        fam={tuple(u):j for j,u in enumerate(sr["upsets"])}
        matrix=[]; offset=[]
        for u in tr["upsets"]:
            pre=tuple(i for i,v in enumerate(f) if v in u)
            row=[0]*d
            if not pre:
                b=0
            elif len(pre)==len(f):
                b=1
            else:
                require(pre in fam,"upset family not closed under inverse image")
                row[fam[pre]]=1; b=0
            matrix.append(row); offset.append(b)
        native="order"
    else:
        original=vectors(t["vertices"]); f=frame(original)
        images=vectors(a["images"])
        require(len(images)==len(sr["points"]),"wrong number of vertex images")
        require(all(len(y)==len(original[0]) for y in images),"vertex image dimension mismatch")
        require(all(convex_member(y,original) for y in images),"arrow image outside target hull")
        native_images=[coordinates(y,f) for y in images]
        matrix,offset=affine_fit(sr["points"],native_images)
        native="affine"
    return {"source":a["source"],"target":a["target"],"kind":native,"matrix":matrix,"offset":offset}

def path_map(source,path,arrows,objects):
    require(source in objects,"unknown path source")
    require(isinstance(path,list),"path must be an array")
    d=objects[source]["dimension"]; at=source
    a=[[Fraction(int(i==j)) for j in range(d)] for i in range(d)]
    b=[Fraction(0)]*d
    for name in path:
        require(name in arrows,"unknown path arrow")
        f=arrows[name]
        require(f["source"]==at,"noncomposable path")
        a=[[sum((f["matrix"][i][k]*a[k][j] for k in range(len(a))),Fraction(0)) for j in range(d)] for i in range(len(f["matrix"]))]
        b=evaluate(f["matrix"],f["offset"],b)
        at=f["target"]
        if f["kind"]=="modular":
            mods=objects[at]["moduli"]
            a=[[v%mods[i] for v in row] for i,row in enumerate(a)]
            b=[v%mods[i] for i,v in enumerate(b)]
    return at,a,b

def equation(e,arrows,objects):
    keys(e,["id","source","left","right"],["role"])
    require("role" not in e or e["role"]=="naturality","unknown equation role")
    lt,la,lb=path_map(e["source"],e["left"],arrows,objects)
    rt,ra,rb=path_map(e["source"],e["right"],arrows,objects)
    require(lt==rt,"equation endpoints differ")
    valid=la==ra and lb==rb
    witness=None
    if not valid:
        mods=objects[lt].get("moduli")
        for i,x in enumerate(objects[e["source"]]["points"]):
            l=evaluate(la,lb,x,mods); r=evaluate(ra,rb,x,mods)
            if l!=r:
                witness={"index":i,"left":l,"right":r}; break
        require(witness is not None,"ambient inequality has no bound state witness")
    scope="order_envelope" if objects[e["source"]]["kind"]=="poset" else "full_native_domain"
    return {"id":e["id"],"valid":valid,"scope":scope,"left_matrix":la,"left_offset":lb,
            "right_matrix":ra,"right_offset":rb,"witness":witness}

def homomorphic_section(g,q,gr,qr,projection):
    gd=gr["dimension"]; qd=qr["dimension"]
    gi={tuple(p):i for i,p in enumerate(gr["points"])}
    qi={tuple(p):i for i,p in enumerate(qr["points"])}
    grid=list(itertools.product(*(range(m) for m in gr["moduli"])))
    choices=[]
    for j,n in enumerate(qr["moduli"]):
        wanted=qi[tuple(int(j==k) for k in range(qd))]
        choices.append([p for p in grid if projection[gi[p]]==wanted and all((n*x)%m==0 for x,m in zip(p,gr["moduli"]))])
    for generators in itertools.product(*choices):
        matrix=[[generators[j][i] for j in range(qd)] for i in range(gd)]
        semmap=[]
        for x in qr["points"]:
            y=evaluate(matrix,[0]*gd,x,gr["moduli"])
            semmap.append(gi[tuple(y)])
        if all(projection[semmap[i]]==i for i in range(len(q["labels"]))):
            return {"map":semmap,"matrix":matrix}
    return None

def exact_sequence(e,spec,reals):
    keys(e,["id","kernel","middle","quotient","inclusion","projection"])
    k=spec["objects"][e["kernel"]]; g=spec["objects"][e["middle"]]; q=spec["objects"][e["quotient"]]
    require(all(x["kind"]=="abelian" and "multiply" not in x for x in (k,g,q)),"exact sequences use additive group signatures")
    ia=spec["arrows"][e["inclusion"]]; pa=spec["arrows"][e["projection"]]
    require((ia["source"],ia["target"],pa["source"],pa["target"])==(e["kernel"],e["middle"],e["middle"],e["quotient"]),"wrong exact sequence endpoints")
    i=ia["map"]; p=pa["map"]
    image=sorted(set(i)); ker=[x for x,y in enumerate(p) if y==q["zero"]]
    fibers=[[x for x,y in enumerate(p) if y==j] for j in range(len(q["labels"]))]
    inj=len(image)==len(i); sur=all(fibers); valid=inj and sur and image==ker
    out={"id":e["id"],"valid":valid,"injective":inj,"surjective":sur,
         "image":image,"kernel":ker,"fibers":fibers,"split":None,"section":None,
         "transversal":None,"cocycle":None,"twist_verified":False}
    if not valid:
        return out
    section=homomorphic_section(g,q,reals[e["middle"]],reals[e["quotient"]],p)
    trans=[min(f) for f in fibers]; trans[q["zero"]]=g["zero"]
    inv=[next(y for y in range(len(g["labels"])) if g["add"][x][y]==g["zero"]) for x in range(len(g["labels"]))]
    ik={v:j for j,v in enumerate(i)}
    coc=[[ik[g["add"][g["add"][trans[a]][trans[b]]][inv[trans[q["add"][a][b]]]]] for b in range(len(trans))] for a in range(len(trans))]
    reconstruction={}
    for a in range(len(k["labels"])):
        for b in range(len(q["labels"])):
            reconstruction[(a,b)]=g["add"][i[a]][trans[b]]
    require(len(set(reconstruction.values()))==len(g["labels"]),"twisted coordinates not bijective")
    for a,b,c in itertools.product(range(len(trans)),repeat=3):
        require(k["add"][coc[a][b]][coc[q["add"][a][b]][c]]==k["add"][coc[b][c]][coc[a][q["add"][b][c]]],"cocycle identity failed")
    for (a,b),(c,d) in itertools.product(reconstruction,repeat=2):
        lhs=g["add"][reconstruction[(a,b)]][reconstruction[(c,d)]]
        rhs=reconstruction[(k["add"][k["add"][a][c]][coc[b][d]],q["add"][b][d])]
        require(lhs==rhs,"twisted addition fails")
    out.update(split=section is not None,section=section,transversal=trans,cocycle=coc,twist_verified=True)
    return out

if __name__=="__main__":
    sys.exit(main())

