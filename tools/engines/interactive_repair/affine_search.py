"""Synthesize unrestricted rational affine chart coefficients for finite features."""
from fractions import Fraction as Q
from itertools import combinations, product
from math import prod

from pl_engine import feasible, snap, val
from pl_input import neg, read_affine_search, sub, unit


def candidate_intervals(bounds, h, margin):
    lo,hi = bounds
    ranges = []
    for k in range(snap(lo,h),snap(hi,h)+1):
        lower_wall = (k-Q(1,2))*h
        upper_wall = lower_wall+h
        start = max(lo,lower_wall+margin)
        stop = min(hi,upper_wall-margin)
        open_stop = margin == 0 and stop == upper_wall
        if start < stop or (start == stop and not open_stop):
            ranges.append((k,start,stop,open_stop))
    return tuple(ranges)


def infeasible(reason):
    return {"schema":"q103.affine-report/1","status":"infeasible","obstruction":reason}


def threshold(spec):
    points,tasks,viewport,h,margin,radius = read_affine_search(spec)
    pairs = [(i,j) for i,j in combinations(range(len(points)),2) if tasks[i] != tasks[j]]
    for i,j in pairs:
        if points[i] == points[j]:
            return infeasible({"kind":"feature_fiber","pair":[i,j]})
    intervals = [candidate_intervals(b,h,margin) for b in viewport]
    capacity = prod(map(len,intervals))
    if capacity < len(set(tasks)):
        return infeasible({"kind":"packing","cells_per_axis":list(map(len,intervals)),
                           "task_count":len(set(tasks))})
    d = len(viewport)
    stride = len(points[0])+1
    N = stride*d
    # Each output coordinate is linear in one block of unknowns (A_j,b_j).
    forms = []
    for p in points:
        forms.append(tuple((Q(0),)*(j*stride)+p+(Q(1),)+
                           (Q(0),)*((d-1-j)*stride+1) for j in range(d)))

    def distance_constraints(k, system):
        sample = feasible(N,system)
        if sample is None or radius == 0 or k == len(pairs):
            return sample
        i,j = pairs[k]
        for a,b in zip(forms[i],forms[j]):
            diff = sub(a,b)
            for signed in (diff,neg(diff)):
                need = sub(unit(N,-1,2*radius),signed)
                witness = distance_constraints(k+1,system+((need,False),))
                if witness is not None:
                    return witness
        return None

    def assign(k, system, used):
        if k == len(points):
            return distance_constraints(0,system)
        for bins in product(*intervals):
            addr = tuple(cell[0] for cell in bins)
            if addr in used and used[addr] != tasks[k]:
                continue
            current = list(system)
            for form,(_,low,high,strict) in zip(forms[k],bins):
                current.append((sub(unit(N,-1,low),form),False))
                current.append((sub(form,unit(N,-1,high)),strict))
            current = tuple(current)
            if feasible(N,current) is None:
                continue
            witness = assign(k+1,current,{**used,addr:tasks[k]})
            if witness is not None:
                return witness
        return None

    witness = assign(0,(),{})
    if witness is None:
        return infeasible({"kind":"affine_exhaustion","cells_per_axis":list(map(len,intervals)),
                           "point_count":len(points),"task_pair_count":len(pairs)})
    chart = [witness[k:k+stride] for k in range(0,N,stride)]
    shown = [tuple(val(row,p) for row in chart) for p in points]
    cells = [tuple(snap(a,h) for a in p) for p in shown]
    clearance = min(h/2-abs(a-k*h) for y,idx in zip(shown,cells) for a,k in zip(y,idx))
    separation = min((max(abs(a-b) for a,b in zip(shown[i],shown[j]))
                      for i,j in pairs),default=None)
    return {"schema":"q103.affine-report/1","status":"feasible",
            "chart":[list(map(str,row)) for row in chart],
            "displayed":[list(map(str,p)) for p in shown],"indices":[list(k) for k in cells],
            "quality":{"grid_margin":str(clearance),"task_radius":
                       "inf" if separation is None else str(separation/2)},"obstruction":None}


def solve(spec):
    report = threshold(spec)
    if "objectives" in spec:
        from affine_objectives import profile
        report["objectives"] = profile(spec,report["status"]=="feasible")
    return report
