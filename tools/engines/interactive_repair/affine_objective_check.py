"""Independently verify projected affine objective regions by semantic set equality."""
from fractions import Fraction as Q
from itertools import combinations
from math import ceil, floor

from affine_check import anchor_coordinates
from pl_input import atoms, complement, neg, read_affine_search, require, same_report, sub, unit


def canonical(conditions):
    # For each oriented normal, retain the strongest offset and its openness.
    best = {}
    for row,strict in conditions:
        scaling = next((abs(x) for x in row[:-1] if x),None)
        if scaling is None:
            if row[-1]>0 or (strict and row[-1]==0):
                return None
        else:
            normal = tuple(x/scaling for x in row[:-1])
            bound = row[-1]/scaling,strict
            if normal not in best or bound > best[normal]:
                best[normal] = bound
    return tuple((a+(b,),s) for a,(b,s) in sorted(best.items()))


def projection(conditions,remove):
    current = canonical(conditions)
    for _ in range(remove):
        if current is None:
            return None
        residual,above,below = [],[],[]
        for f,strict in current:
            tail = f[-2]
            rest = f[:-2]+f[-1:]
            if tail == 0:
                residual.append((rest,strict))
            elif tail > 0:
                above.append((tail,rest,strict))
            else:
                below.append((-tail,rest,strict))
        for a,p,s in above:
            for b,q,t in below:
                residual.append((tuple(b*x+a*y for x,y in zip(p,q)),s or t))
        current = canonical(residual)
    return current


def has_point(n,poly):
    return projection(poly,n) is not None


def covered(m,region,union):
    """Check emptiness of region AND NOT union, including lower-dimensional faces."""
    stack = [(region,0)]
    while stack:
        poly,i = stack.pop()
        if not has_point(m,poly):
            continue
        if i == len(union):
            return False
        stack.extend((poly+(complement(a),),i+1) for a in union[i])
    return True


def equality(m,A,B):
    return all(covered(m,r,B) for r in A) and all(covered(m,r,A) for r in B)


def feasible_regions(data,m):
    points,tasks,bounds,h,minimum_gap,minimum_radius = data
    coeffs = anchor_coordinates(points)
    rank = len(coeffs[0])
    n = m+rank*len(bounds)
    source = [(unit(n,0,minimum_gap,-1),False),(unit(n,0,-h/2),False)]
    if m == 2:
        source.append((unit(n,1,minimum_radius,-1),False))
    sep = []
    for c in coeffs:
        sep.append(tuple((Q(0),)*(m+axis*rank)+c+
                         (Q(0),)*(n-(m+(axis+1)*rank)+1) for axis in range(len(bounds))))
    choices = []
    # In the complement-of-open-bands formulation, positive clearance forbids
    # every wall neighborhood independently of the selected quantizer address.
    g = unit(n,0)
    for ys in sep:
        for y,(lo,hi) in zip(ys,bounds):
            source.extend(((sub(unit(n,-1,lo),y),False),(sub(y,unit(n,-1,hi)),False)))
            for k in range(ceil(lo/h-1),floor(hi/h)+1):
                wall = unit(n,-1,(k+Q(1,2))*h)
                choices.append((((sub(g,sub(wall,y)),False),),
                                ((sub(g,sub(y,wall)),False),)))
    pairs = [(i,j) for i,j in combinations(range(len(points)),2) if tasks[i]!=tasks[j]]
    # A scalar-feature chart scales every pair difference by the same output vector.
    # The closest unequal-task pair alone determines the minimum L-infinity distance.
    distance_pairs = set(pairs)
    if pairs and len(points[0]) == 1:
        distance_pairs = {min(pairs,key=lambda ij:abs(points[ij[0]][0]-points[ij[1]][0]))}
    for i,j in pairs:
        faces,distances = [],[]
        t = unit(n,1,scale=2)
        for y,z,(lo,hi) in zip(sep[i],sep[j],bounds):
            for left,right in ((y,z),(z,y)):
                for k in range(floor(lo/h+Q(1,2)),floor(hi/h+Q(1,2))):
                    wall = unit(n,-1,(k+Q(1,2))*h)
                    branch = ((sub(left,wall),True),(sub(wall,right),False))
                    if len(bounds)==1 and (i,j) in distance_pairs:
                        branch += ((sub(t,sub(right,left)),False),)
                    faces.append(branch)
                distances.append(((sub(t,sub(right,left)),False),))
        choices.append(faces)
        if len(bounds)>1 and (i,j) in distance_pairs:
            choices.append(distances)
    result = []
    choices.sort(key=len)
    def visit(k,conditions):
        if not has_point(n,conditions):
            return
        if k == len(choices):
            image = projection(conditions,n-m)
            if not covered(m,image,result):
                result[:] = [r for r in result if not covered(m,r,[image])]
                result.append(image)
        else:
            for factors in choices[k]:
                visit(k+1,conditions+factors)
    visit(0,tuple(source))
    return result


def check_profile(spec,report,exists):
    data = read_affine_search(spec)
    _,tasks,_,_,min_margin,min_radius = data
    names = ["grid_margin","task_radius"] if len(set(tasks))>1 else ["grid_margin"]
    m = len(names)
    require(isinstance(report,dict) and set(report) == {"variables","feasible","dominated",
            "pareto","suprema"} and report["variables"] == names
            and report["pareto"] == "feasible_minus_dominated","invalid objective formula")
    for name in ("feasible","dominated"):
        require(isinstance(report[name],list),"expected union of regions")
    F = [atoms(poly,m) for poly in report["feasible"]]
    D = [atoms(poly,m) for poly in report["dominated"]]
    # An independently verified infeasible threshold certificate already proves F empty.
    expected = feasible_regions(data,m) if exists else []
    require(equality(m,expected,F),"incorrect objective feasible set")
    larger = []
    floor_conditions = tuple((unit(2*m,j,lower,-1),False)
                             for j,lower in enumerate([min_margin,min_radius][:m]))
    for region in F:
        lifted = tuple(((Q(0),)*m+r,s) for r,s in region)
        for i in range(m):
            relations = tuple((sub(unit(2*m,j),unit(2*m,j+m)),i==j) for j in range(m))
            rows = projection(floor_conditions+lifted+relations,m)
            if rows is not None:
                larger.append(rows)
    require(equality(m,larger,D),"incorrect dominated set")
    suprema = {}
    for j,name in enumerate(names):
        partial = []
        for region in F:
            if not has_point(m,region):
                continue
            permuted = tuple(((r[j],)+r[:j]+r[j+1:],s) for r,s in region)
            interval = projection(permuted,m-1)
            uppers = [(-r[-1]/r[0],not s) for r,s in interval if r[0]>0]
            partial.append(min(uppers))
        if partial:
            v,attained = max(partial)
            suprema[name] = {"value":str(v),"attained":attained}
        else:
            suprema[name] = None
    if m == 1:
        suprema["task_radius"] = {"value":"inf","attained":True} if exists else None
    require(same_report(suprema,report["suprema"]),"incorrect objective supremum or attainment")
    return True
