"""Quantifier-free objective set for all affine charts on finite features."""
from fractions import Fraction as Q
from itertools import combinations, product

from affine_search import candidate_intervals
from pl_engine import bounds, eliminate, extend, feasible, lift, simplify
from pl_input import complement, neg, read_affine_search, sub, unit


def project(rows,variables_to_remove):
    rows = simplify(rows)
    for _ in range(variables_to_remove):
        if rows is None:
            break
        rows = eliminate(rows)
    return rows


def implies(dim,poly,conditions):
    return all(feasible(dim,poly+(complement(a),)) is None for a in conditions)


def insert(regions,dim,poly):
    if poly is None or feasible(dim,poly) is None:
        return
    rows = list(poly)
    i = 0
    while i < len(rows):
        rest = tuple(rows[:i]+rows[i+1:])
        if implies(dim,rest,[rows[i]]):
            rows.pop(i)
        else:
            i += 1
    poly = tuple(rows)
    if not any(implies(dim,poly,q) for q in regions):
        regions[:] = [q for q in regions if not implies(dim,q,poly)]
        regions.append(poly)


def attainable(points,tasks,viewport,h,margin,radius):
    pairs = [(i,j) for i,j in combinations(range(len(points)),2) if tasks[i] != tasks[j]]
    m = 2 if pairs else 1
    d, stride = len(viewport),len(points[0])+1
    n = m+d*stride
    axes = [candidate_intervals(v,h,margin) for v in viewport]
    forms = [tuple((Q(0),)*(m+axis*stride)+p+(Q(1),)+
                   (Q(0),)*((d-axis-1)*stride+1) for axis in range(d)) for p in points]
    s = unit(n,0)
    twice_t = unit(n,1,scale=2) if pairs else None
    initial = ((unit(n,0,margin,-1),False),)
    if pairs:
        initial += ((unit(n,1,radius,-1),False),)
    result = []

    def select_distance(k,domain):
        if k == len(pairs):
            insert(result,m,project(domain,n-m))
            return
        i,j = pairs[k]
        for a,b in zip(forms[i],forms[j]):
            diff = sub(a,b)
            for sign in (diff,neg(diff)):
                branch = domain+((sub(twice_t,sign),False),)
                if feasible(n,branch) is not None:
                    select_distance(k+1,branch)

    def select_addresses(k,domain,used):
        if k == len(points):
            select_distance(0,domain)
            return
        for address in product(*axes):
            ids = tuple(q[0] for q in address)
            if ids in used and used[ids] != tasks[k]:
                continue
            rows = []
            for f,cell,(lo,hi) in zip(forms[k],address,viewport):
                mid = h*cell[0]
                left = unit(n,-1,mid-h/2)
                right = unit(n,-1,mid+h/2)
                rows.extend(((sub(unit(n,-1,lo),f),False),(sub(f,unit(n,-1,hi)),False),
                             (sub(f,right),True),(sub(s,sub(f,left)),False),
                             (sub(s,sub(right,f)),False)))
            branch = domain+tuple(rows)
            if feasible(n,branch) is not None:
                select_addresses(k+1,branch,{**used,ids:tasks[k]})
    select_addresses(0,initial,{})
    return result


def encode(regions):
    return [[{"lt" if strict else "le":list(map(str,row))} for row,strict in cell]
            for cell in regions]


def profile(spec,is_feasible):
    points,tasks,viewport,h,margin,radius = read_affine_search(spec)
    vars_ = ["grid_margin"]
    if len(set(tasks)) > 1:
        vars_.append("task_radius")
    m = len(vars_)
    F = attainable(points,tasks,viewport,h,margin,radius) if is_feasible else []
    D = []
    # Original point u in the first m slots, a dominating point v in the last m.
    floors = [margin,radius][:m]
    lower = tuple((unit(2*m,i,t,-1),False) for i,t in enumerate(floors))
    diffs = [sub(unit(2*m,j),unit(2*m,m+j)) for j in range(m)]
    for region in F:
        dom = lower+lift(region,m,0)
        for strict_idx in range(m):
            inequalities = tuple((e,j==strict_idx) for j,e in enumerate(diffs))
            insert(D,m,project(dom+inequalities,m))
    suprema = {}
    for j,name in enumerate(vars_):
        if not F:
            suprema[name] = None
            continue
        coordinate = unit(m,j)
        top = max(bounds(m,r,coordinate)[1] for r in F)
        attained = any(feasible(m,r+((unit(m,j,top,-1),False),)) is not None for r in F)
        suprema[name] = {"value":str(top),"attained":attained}
    if m == 1:
        suprema["task_radius"] = {"value":"inf","attained":True} if F else None
    return {"variables":vars_,"feasible":encode(F),"dominated":encode(D),
            "pareto":"feasible_minus_dominated","suprema":suprema}
