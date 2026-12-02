"""Bounded rational PL synthesis by exact Fourier–Motzkin elimination."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import floor

from pl_input import (apply, boxrows, complement, identity, neg, parse, pull,
                      require, sub, unit)


def simplify(atoms):
    merged = {}
    for row, strict in atoms:
        factor = next((abs(a) for a in row[:-1] if a), None)
        if factor is None:
            if row[-1] > 0 or (row[-1] == 0 and strict):
                return None
            continue
        norm = tuple(a / factor for a in row)
        merged[norm] = strict or merged.get(norm, False)
    return tuple(sorted(merged.items()))


def eliminate(atoms):
    """Project away the last coordinate of a conjunction."""
    plus, minus, zeros = [], [], []
    for row, strict in atoms:
        a = row[-2]
        rem = row[:-2] + row[-1:]
        if a == 0:
            zeros.append((rem, strict))
        else:
            (plus if a > 0 else minus).append((tuple(x/abs(a) for x in rem),strict))
    for p, s in plus:
        for m, t in minus:
            zeros.append((tuple(x+y for x,y in zip(p,m)),s or t))
    return simplify(zeros)


def val(row, x):
    return sum((a*b for a,b in zip(row[:-1],x)), row[-1])


@lru_cache(maxsize=8192)
def lifted(n, atoms):
    if atoms is None:
        return None
    if n == 0:
        return ()
    rest = lifted(n-1,eliminate(atoms))
    if rest is None:
        return None
    lower, upper = [], []
    for row, strict in atoms:
        a = row[-2]
        if a:
            bound = -val(row[:-2]+row[-1:],rest)/a
            (lower if a < 0 else upper).append(bound)
    lo = max(lower,default=None)
    hi = min(upper,default=None)
    if lo is not None and hi is not None:
        z = (lo+hi)/2
    elif lo is not None:
        z = lo+1
    elif hi is not None:
        z = hi-1
    else:
        z = Q(0)
    return rest+(z,)


def feasible(n, atoms):
    return lifted(n,simplify(atoms))


def extend(row, before, after):
    return (Q(0),)*before + row[:-1] + (Q(0),)*after + row[-1:]


def lift(atoms, before, after):
    return tuple((extend(row,before,after),s) for row,s in atoms)


def bounds(n, region, form):
    """Project (t,x) with t=form(x); endpoints are exact infimum and supremum."""
    relation = (Q(-1),)+form
    rows = simplify(lift(region,1,0)+((relation,False),(neg(relation),False)))
    for _ in range(n):
        if rows is None:
            return None
        rows = eliminate(rows)
    if rows is None:
        return None
    lower = [-r[-1]/r[0] for r,_ in rows if r[0]<0]
    upper = [-r[-1]/r[0] for r,_ in rows if r[0]>0]
    return max(lower,default=None),min(upper,default=None)


def image_poly(n, region, mat):
    """H-description of the projection image, by eliminating the source."""
    d = len(mat)
    rows = list(lift(region,d,0))
    for j,form in enumerate(mat):
        equation = sub(extend(form,d,0),unit(d+n,j))
        rows.extend(((equation,False),(neg(equation),False)))
    rows = simplify(rows)
    for _ in range(n):
        rows = eliminate(rows)
    return rows


def outside_cover(n, region, guards):
    if feasible(n,region) is None:
        return None
    if not guards:
        return feasible(n,region)
    for a in guards[0]:
        witness = outside_cover(n,region+(complement(a),),guards[1:])
        if witness is not None:
            return witness
    return None


def distinct(left, right):
    for a,b in zip(left,right):
        diff = sub(a,b)
        yield (diff,True)
        yield (neg(diff),True)


def validate_function(n, domain, pieces):
    guards = [guard for guard,_ in pieces]
    require(outside_cover(n,domain,guards) is None,"map has an uncovered point")
    for (g,a),(h,b) in combinations(pieces,2):
        for inequality in distinct(a,b):
            require(feasible(n,domain+g+h+(inequality,)) is None,
                    "inconsistent maps on a common cell")


def validate(m):
    n = m.n
    require(feasible(n,m.ambient) is not None and feasible(n,m.legal) is not None,
            "empty ambient or legal set")
    for a in m.ambient:
        require(feasible(n,m.legal+(complement(a),)) is None,"C escapes M")
    for t in m.tasks:
        require(feasible(n,m.legal+t) is not None,"empty task class")
    require(outside_cover(n,m.legal,m.tasks) is None,"tasks miss legal points")
    for t,u in combinations(m.tasks,2):
        require(feasible(n,m.legal+t+u) is None,"overlapping task classes")
    for r in m.repairs:
        validate_function(n,m.ambient,r)
    for pi,opts in m.views:
        for r in opts:
            validate_function(n,m.ambient,[(pull(g,pi),apply(a,pi)) for g,a in r])
    for bundle in m.gestures:
        for z in bundle or ():
            validate_function(n,m.legal,z)


def snap(x, h):
    return floor(x/h+Q(1,2))


def grid_audit(m, chart):
    n,h = m.n,m.grid
    spans = [bounds(n,m.legal,row) for row in chart]
    margin = h
    indices = []
    for lo,hi in spans:
        k,j = snap(lo,h),snap(hi,h)
        indices.append(range(k,j+1))
        next_wall = (k+Q(1,2))*h
        prev_wall = next_wall-h
        margin = min(margin, max(Q(0), next_wall-hi), lo-prev_wall)
    collision = None
    for cell in product(*indices):
        restriction = []
        for row,k in zip(chart,cell):
            mid = k*h
            restriction.extend(((sub(unit(n,-1,mid-h/2),row),False),
                                (sub(row,unit(n,-1,mid+h/2)),True)))
        hit = None
        for task in m.tasks:
            x = feasible(n,m.legal+task+tuple(restriction))
            if x is not None:
                if hit is not None:
                    collision = hit+x
                    break
                hit = x
        if collision is not None:
            break
    radius = None
    for t,u in combinations(m.tasks,2):
        reg = lift(m.legal+t,0,n+1)+lift(m.legal+u,n,1)
        slack = unit(2*n+1,2*n)
        for row in chart:
            diff = sub(extend(row,0,n+1),extend(row,n,1))
            reg += ((sub(diff,slack),False),(sub(neg(diff),slack),False))
        lo,_ = bounds(2*n+1,reg,slack)
        radius = lo/2 if radius is None else min(radius,lo/2)
    return collision, str(margin), "inf" if radius is None else str(radius)


def gesture_capabilities(m):
    """Each family denotes a union of endpoint graphs on C x C."""
    n = m.n
    domain = lift(m.legal,0,n)+lift(m.legal,n,0)
    catalog = []
    for family in m.gestures:
        if family is None:
            catalog.append(((),))
            continue
        graphs = []
        for command in family:
            for guard,affine in command:
                graph = list(lift(guard,0,n))
                for j,row in enumerate(affine):
                    equality = sub(extend(row,0,n),unit(2*n,n+j))
                    graph.extend(((equality,False),(neg(equality),False)))
                graphs.append(tuple(graph))
        catalog.append(tuple(graphs))
    scores = []
    for target in catalog:
        scores.append(tuple(int(all(outside_cover(2*n,domain+p,target) is None
                                    for p in source)) for source in catalog))
    return scores


def audit(m, index, projected, chart_metrics, capabilities):
    n = m.n
    global_map = m.repairs[index[0]]
    nv = len(m.views)
    chart_choice = index[1+nv]
    chart, viewport = m.charts[chart_choice]
    cue_choices = index[2+nv:-1]
    failures, quality = {}, {}

    def point(key, domain, alternatives):
        if key in failures:
            return
        for atom in alternatives:
            x = feasible(n,domain+(atom,))
            if x is not None:
                failures[key] = list(map(str,x))
                return

    for guard, repair in global_map:
        point("repair.range",m.ambient+guard,map(complement,pull(m.legal,repair)))
        point("repair.fix",m.legal+guard,distinct(repair,identity(n)))
        for k,(condition,law) in enumerate(m.laws):
            point(f"law.{k}",m.ambient+guard+condition,
                  map(complement,pull(law,identity(n)+repair)))
    keys = ["repair.range","repair.fix",*[f"law.{k}" for k in range(len(m.laws))]]
    for j,(pi,opts) in enumerate(m.views):
        pre = f"view.{j}."
        keys += [pre+"range",pre+"fix",pre+"commute"]
        for region, r in opts[index[1+j]]:
            g,y = pull(region,pi),apply(r,pi)
            point(pre+"range",m.ambient+g,map(complement,pull(projected[j],y)))
            point(pre+"fix",m.legal+g,distinct(y,pi))
            for rg,R in global_map:
                point(pre+"commute",m.ambient+g+rg,distinct(y,apply(pi,R)))
    predicates = []
    for j,((meaning,opts),opt) in enumerate(zip(m.cues,cue_choices)):
        pred = opts[opt]
        predicates.append(pred)
        key = f"cue.{j}.warrant"
        keys.append(key)
        point(key,m.legal+pred,map(complement,meaning))
    for target in m.gestures[index[-1]] or ():
        for guard,mat in target:
            point("gesture.legal",m.legal+guard,map(complement,pull(m.legal,mat)))
    point("viewport",m.legal,map(complement,pull(boxrows(viewport),chart)))
    collision,margin,radius = chart_metrics[chart_choice]
    if collision is not None:
        failures["grid_adequate"] = list(map(str,collision))
    keys.extend(("gesture.legal","viewport","grid_adequate"))
    for k in keys:
        quality[k] = int(k not in failures)
    # Task pairs deterministically distinguished by the joint cue truth vector.
    if predicates:
        patterns = [set() for _ in m.tasks]
        for bits in product((False,True),repeat=len(predicates)):
            alternatives = [(p,) if on else tuple((complement(a),) for a in p)
                            for p,on in zip(predicates,bits)]
            for guards in product(*alternatives):
                cond = sum(guards,())
                for k,t in enumerate(m.tasks):
                    if feasible(n,m.legal+t+cond) is not None:
                        patterns[k].add(bits)
        for i,j in combinations(range(len(m.tasks)),2):
            quality[f"cue.separates.{i}.{j}"] = int(patterns[i].isdisjoint(patterns[j]))
    for i,covered in enumerate(capabilities[index[-1]]):
        quality[f"gesture.covers.{i}"] = covered
    quality.update(grid_margin=margin,task_radius=radius,dimension=len(chart))
    return {"choice":list(index),"quality":quality,"failures":failures,
            "lawful":not failures}


def compare(a,b,key):
    if "inf" in (a,b):
        d = int(a=="inf")-int(b=="inf")
    else:
        d = (Q(a)>Q(b))-(Q(a)<Q(b))
    return -d if key == "dimension" else d


def relation(a,b):
    v = {k:compare(x,b[k],k) for k,x in a.items()}
    s = set(v.values())
    label = ("incomparable" if 1 in s and -1 in s else "dominates" if 1 in s
             else "dominated" if -1 in s else "equal")
    return label,v


def solve(spec):
    m = parse(spec)
    validate(m)
    projected = [image_poly(m.n,m.legal,p) for p,_ in m.views]
    metrics = [grid_audit(m,ch) for ch,_ in m.charts]
    capabilities = gesture_capabilities(m)
    rows = [audit(m,idx,projected,metrics,capabilities) for idx in product(*map(range,m.menus))]
    base = next((r for r in rows if tuple(r["choice"]) == m.baseline),None)
    for r in rows:
        r["relation"],r["direction"] = (relation(r["quality"],base["quality"])
                                           if base else ("synthesized",None))
        r["delta"] = None
        if base:
            delta = {}
            for k,a in r["quality"].items():
                b = base["quality"][k]
                if a == b:
                    delta[k] = "0"
                elif a == "inf" or b == "inf":
                    delta[k] = "inf" if r["direction"][k] == 1 else "-inf"
                else:
                    d = Q(a)-Q(b)
                    delta[k] = str(-d if k == "dimension" else d)
            r["delta"] = delta
    def maxima(eligible):
        return [r["choice"] for r in eligible if not any(
            relation(a["quality"],r["quality"])[0] == "dominates" for a in eligible)]
    sound = [r for r in rows if r["lawful"]]
    frontier = maxima(sound)
    obstruction = None
    if not sound:
        obstruction = {"kind":"no_lawful_template","checked":len(rows)}
    elif base and not any(r["relation"] == "dominates" for r in sound):
        obstruction = {"kind":"no_strictly_dominating_lawful_template","checked":len(rows)}
    return {"schema":"q103.pl-report/1","trials":rows,"frontier":frontier,
            "diagnostic_frontier":maxima(rows),"obstruction":obstruction}
