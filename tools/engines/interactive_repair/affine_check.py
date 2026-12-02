"""Verify finite affine witnesses directly and obstructions via bounded image coordinates."""
from fractions import Fraction as Q
from itertools import combinations
from math import ceil, floor, prod

from pl_checker import at, quant, vertices
from pl_input import boxrows, matrix, neg, read_affine_search, require, same_report, sub, unit


def anchor_coordinates(points):
    """RREF columns express every augmented feature as a sum of basis columns."""
    augmented = [p+(Q(1),) for p in points]
    work = [list(row) for row in zip(*augmented)]
    pivots = []
    for col in range(len(points)):
        k = len(pivots)
        pivot = next((r for r in range(k,len(work)) if work[r][col]),None)
        if pivot is None:
            continue
        work[k],work[pivot] = work[pivot],work[k]
        a = work[k][col]
        work[k] = [x/a for x in work[k]]
        for r in range(len(work)):
            if r != k:
                factor = work[r][col]
                work[r] = [u-factor*v for u,v in zip(work[r],work[k])]
        pivots.append(col)
    rank = len(pivots)
    return [tuple(work[j][i] for j in range(rank)) for i in range(len(points))]


def unrestricted_exists(points,pairs,bounds,h,margin,radius):
    basis = anchor_coordinates(points)
    rank,d = len(basis[0]),len(bounds)
    n = rank*d
    # Each anchor output lies in the viewport. Every assignment to the anchors
    # extends linearly to the full augmented feature space, also over Q.
    domain = list(boxrows(tuple(b for b in bounds for _ in range(rank))))
    y = []
    for coeff in basis:
        y.append(tuple((Q(0),)*(axis*rank)+coeff+
                       (Q(0),)*(n-(axis+1)*rank+1) for axis in range(d)))
    disjunctions = []
    for ys in y:
        for f,(l,u) in zip(ys,bounds):
            domain.extend(((sub(unit(n,-1,l),f),False),(sub(f,unit(n,-1,u)),False)))
            if margin > 0:
                # Each forbidden open band (w-margin,w+margin) must be avoided.
                first = ceil((l-margin)/h-Q(1,2))
                last = floor((u+margin)/h-Q(1,2))
                for k in range(first,last+1):
                    w = h*(k+Q(1,2))
                    disjunctions.append((
                        ((sub(f,unit(n,-1,w-margin)),False),),
                        ((sub(unit(n,-1,w+margin),f),False),)))
    for i,j in pairs:
        separating_faces = []
        separating_distances = []
        for a,b,(lo,hi) in zip(y[i],y[j],bounds):
            for left,right in ((a,b),(b,a)):
                # Different rounded indices iff left < some grid wall <= right.
                for k in range(floor(lo/h+Q(1,2)),floor(hi/h+Q(1,2))):
                    face = unit(n,-1,h*(k+Q(1,2)))
                    separating_faces.append(((sub(left,face),True),(sub(face,right),False)))
                separating_distances.append(((sub(unit(n,-1,2*radius),sub(right,left)),False),))
        disjunctions.append(tuple(separating_faces))
        if radius > 0:
            disjunctions.append(tuple(separating_distances))
    disjunctions.sort(key=len)

    def visit(k,poly):
        if not vertices(n,poly):
            return False
        if k == len(disjunctions):
            return True
        return any(visit(k+1,poly+branch) for branch in disjunctions[k])

    return visit(0,tuple(domain))


def check_threshold(spec,report):
    points,tasks,viewport,h,margin,radius = read_affine_search(spec)
    require(isinstance(report,dict) and report.get("schema") == "q103.affine-report/1",
            "invalid affine report")
    pairs = [(i,j) for i,j in combinations(range(len(points)),2) if tasks[i] != tasks[j]]
    if report.get("status") == "feasible":
        require(set(report) == {"schema","status","chart","displayed","indices","quality",
                                "obstruction"} and report["obstruction"] is None,
                "invalid witness fields")
        chart = matrix(report["chart"],len(points[0]),len(viewport))
        display = [at(chart,p) for p in points]
        require(all(lo<=v<=hi for point in display for v,(lo,hi) in zip(point,viewport)),
                "chart escapes viewport")
        addresses = [quant(h,p) for p in display]
        require(all(addresses[i]!=addresses[j] for i,j in pairs),"task collision")
        clearance = min(min(v-(k-Q(1,2))*h,(k+Q(1,2))*h-v)
                        for p,ks in zip(display,addresses) for v,k in zip(p,ks))
        separations = [max(abs(x-y) for x,y in zip(display[i],display[j]))/2
                       for i,j in pairs]
        require(clearance>=margin and all(v>=radius for v in separations),
                "chart misses threshold")
        quality = {"grid_margin":str(clearance),
                   "task_radius":str(min(separations)) if pairs else "inf"}
        require(report["quality"] == quality and report["displayed"] ==
                [list(map(str,p)) for p in display] and same_report(report["indices"],
                [list(c) for c in addresses]),"incorrect chart measurements")
        return True
    require(report.get("status")=="infeasible" and set(report) ==
            {"schema","status","obstruction"},"invalid infeasibility verdict")
    reason = report["obstruction"]
    require(isinstance(reason,dict),"missing reason")
    if reason.get("kind")=="feature_fiber":
        require(set(reason)=={"kind","pair"} and isinstance(reason["pair"],list)
                and all(type(i) is int for i in reason["pair"]) and tuple(reason["pair"]) in pairs and
                points[reason["pair"][0]] == points[reason["pair"][1]],
                "invalid feature collision")
        return True
    sizes = []
    for lo,hi in viewport:
        if margin > h/2:
            size = 0
        elif margin == 0:
            size = floor(hi/h+Q(1,2))-floor(lo/h+Q(1,2))+1
        else:
            lower = ceil((lo+margin)/h-Q(1,2))
            upper = floor((hi-margin)/h+Q(1,2))
            size = max(0,upper-lower+1)
        sizes.append(size)
    if reason.get("kind") == "packing":
        require(same_report(reason,{"kind":"packing","cells_per_axis":sizes,
                "task_count":len(set(tasks))}) and len(set(tasks))>prod(sizes),
                "invalid packing bound")
        return True
    require(same_report(reason,{"kind":"affine_exhaustion","cells_per_axis":sizes,
            "point_count":len(points),"task_pair_count":len(pairs)}),"bad exhaustion")
    require(not unrestricted_exists(points,pairs,viewport,h,margin,radius),
            "a threshold-feasible affine chart exists")
    return True


def check(spec,report):
    require(isinstance(report,dict),"invalid affine report")
    if "objectives" in spec:
        require("objectives" in report,"missing objective formula")
        from affine_objective_check import check_profile
        threshold = {k:v for k,v in report.items() if k != "objectives"}
        check_threshold(spec,threshold)
        return check_profile(spec,report["objectives"],threshold["status"]=="feasible")
    return check_threshold(spec,report)
