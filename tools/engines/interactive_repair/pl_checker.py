"""Independent bounded-polytope verifier. No elimination or producer imports."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product

from pl_input import (apply, boxrows, complement, identity, neg, parse, pull,
                      rational, require, same_report, sub, unit)


def evaluate(row, point):
    return row[-1] + sum(a*b for a,b in zip(row[:-1],point))


def holds(conditions, point):
    for f,strict in conditions:
        v = evaluate(f,point)
        if v > 0 or (strict and v == 0):
            return False
    return True


def at(mat, p):
    return tuple(evaluate(row,p) for row in mat)


def execute(pieces,p):
    return next(at(f,p) for g,f in pieces if holds(g,p))


def intersection(equations):
    """Solve d independent affine boundary equations by Gauss–Jordan."""
    a = [list(row) for row in equations]
    for col in range(len(a)):
        pivot = next((i for i in range(col,len(a)) if a[i][col]),None)
        if pivot is None:
            return None
        a[pivot],a[col] = a[col],a[pivot]
        a[col] = [x/a[col][col] for x in a[col]]
        for k in range(len(a)):
            if k != col:
                factor = a[k][col]
                if factor:
                    a[k] = [x-factor*y for x,y in zip(a[k],a[col])]
    return tuple(-row[-1] for row in a)


@lru_cache(maxsize=8192)
def vertices(n, conditions):
    strict_rows = [row for row,s in conditions if s]
    minimum = {}
    for row,_ in conditions:
        i = next((abs(x) for x in row[:-1] if x),None)
        if i is None:
            if row[-1] > 0:
                return ()
            continue
        coeff = tuple(x/i for x in row[:-1])
        minimum[coeff] = max(row[-1]/i,minimum.get(coeff,row[-1]/i))
    boundary = tuple(a+(c,) for a,c in minimum.items())
    points = set()
    for faces in combinations(boundary,n):
        v = intersection(faces)
        if v is not None and all(evaluate(a,v) <= 0 for a in boundary):
            points.add(v)
    if any(all(evaluate(row,v) >= 0 for v in points) for row in strict_rows):
        return ()
    # When nonempty, these are all vertices of the closure. Strict rows can
    # exclude individual vertices while leaving their barycenter feasible.
    return tuple(sorted(points))


def uncovered(n, initial, cover):
    stack = [(initial,0)]
    while stack:
        region,k = stack.pop()
        if not vertices(n,region):
            continue
        if k == len(cover):
            return True
        stack.extend((region+(complement(atom),),k+1) for atom in cover[k])
    return False


def function_ok(n, region, pieces):
    require(not uncovered(n,region,[g for g,_ in pieces]),"undefined map")
    for (g,f),(h,t) in combinations(pieces,2):
        require(all(at(f,p) == at(t,p) for p in vertices(n,region+g+h)),
                "maps disagree")


def check_domains(m):
    n = m.n
    legal_vertices = vertices(n,m.legal)
    require(legal_vertices and all(holds(m.ambient,p) for p in legal_vertices),
            "empty or illegal domain")
    require(all(vertices(n,m.legal+t) for t in m.tasks),"empty task")
    require(not uncovered(n,m.legal,m.tasks),"task gap")
    for a,b in combinations(m.tasks,2):
        require(not vertices(n,m.legal+a+b),"ambiguous task")
    for R in m.repairs:
        function_ok(n,m.ambient,R)
    for projection,menu in m.views:
        for r in menu:
            function_ok(n,m.ambient,tuple((pull(g,projection),apply(f,projection))
                                          for g,f in r))
    for family in m.gestures:
        for g in family or ():
            function_ok(n,m.legal,g)


def in_image(m,projection,y):
    equalities = []
    for row,coordinate in zip(projection,y):
        eq = sub(row,unit(m.n,-1,coordinate))
        equalities.extend(((eq,False),(neg(eq),False)))
    return bool(vertices(m.n,m.legal+tuple(equalities)))


def quant(h,y):
    return tuple((2*a+h)//(2*h) for a in y)


def grid_data(m, mat):
    n,h = m.n,m.grid
    legal = vertices(n,m.legal)
    images = [at(mat,p) for p in legal]
    axes,margin = [],h
    for values in zip(*images):
        l,u = min(values),max(values)
        first = (l+h/2)//h
        last = (u+h/2)//h
        axes.append(range(first,last+1))
        # A boundary either lies in [l,u] or the closest one to an
        # endpoint lies in the four adjacent endpoint half-cells.
        walls = [(a+Q(1,2))*h for a in (first-1,first,last-1,last)]
        margin = min(margin,min(max(w-u,l-w,Q(0)) for w in walls))
    for addresses in product(*axes):
        subset = []
        for k,row in zip(addresses,mat):
            lower = unit(n,-1,h*k-h/2)
            upper = unit(n,-1,h*k+h/2)
            subset.extend(((sub(lower,row),False),(sub(row,upper),True)))
        count = sum(bool(vertices(n,m.legal+t+tuple(subset))) for t in m.tasks)
        if count > 1:
            return False,str(margin)
    return True,str(margin)


def occupied_patterns(m,cues,task):
    domains = [((),m.legal+task)]
    for p in cues:
        active = []
        for bits,dom in domains:
            if vertices(m.n,dom+p):
                active.append((bits+(True,),dom+p))
            prefix = dom
            # Ordered disjoint partition of the predicate's complement.
            for a in p:
                branch = prefix + (complement(a),)
                if vertices(m.n,branch):
                    active.append((bits+(False,),branch))
                prefix += (a,)
        domains = active
    return {bits for bits,_ in domains}


def gesture_scores(m):
    n = m.n
    first = tuple(unit(2*n,j) for j in range(n))
    second = tuple(unit(2*n,n+j) for j in range(n))
    domain = pull(m.legal,first)+pull(m.legal,second)
    relations = []
    for bundle in m.gestures:
        if bundle is None:
            relations.append([()])
            continue
        patches = []
        for action in bundle:
            for guard,f in action:
                region = pull(guard,first)
                for expected,actual in zip(apply(f,first),second):
                    region += ((sub(actual,expected),False),(sub(expected,actual),False))
                patches.append(region)
        relations.append(patches)
    return [[int(not any(uncovered(2*n,domain+part,selected) for part in original))
             for original in relations] for selected in relations]


def row_quality(m, choice, grid, capabilities):
    n = m.n
    R = m.repairs[choice[0]]
    pos = 1+len(m.views)
    chart_id = choice[pos]
    ch,viewport = m.charts[chart_id]
    gestalt = m.gestures[choice[-1]] or ()
    qual, validators = {}, {}

    def certify(key, success, valid_counterexample):
        qual[key] = int(success)
        if not success:
            validators[key] = valid_counterexample

    certify("repair.range", all(holds(m.legal,at(f,p))
            for g,f in R for p in vertices(n,m.ambient+g)),
            lambda p: holds(m.ambient,p) and not holds(m.legal,execute(R,p)))
    certify("repair.fix", all(at(f,p) == p
            for g,f in R for p in vertices(n,m.legal+g)),
            lambda p: holds(m.legal,p) and execute(R,p) != p)
    for j,(premise,claims) in enumerate(m.laws):
        sound = True
        for g,f in R:
            mapped = pull(claims,identity(n)+f)
            for a in mapped:
                if vertices(n,m.ambient+g+premise+(complement(a),)):
                    sound = False
        certify(f"law.{j}",sound,lambda p,t=premise,c=claims:
                holds(m.ambient+t,p) and not holds(c,p+execute(R,p)))
    for j,(pi,menu) in enumerate(m.views):
        r = menu[choice[1+j]]
        in_range,fixed,commute = True,True,True
        for cell,fn in r:
            g = pull(cell,pi)
            composite = apply(fn,pi)
            for p in vertices(n,m.ambient+g):
                if not in_image(m,pi,at(composite,p)):
                    in_range = False
            for p in vertices(n,m.legal+g):
                if at(composite,p) != at(pi,p):
                    fixed = False
            for rg,rf in R:
                for p in vertices(n,m.ambient+g+rg):
                    if at(composite,p) != at(pi,at(rf,p)):
                        commute = False
        def output(p, pi=pi, r=r):
            return execute(r,at(pi,p))
        certify(f"view.{j}.range",in_range,lambda p,pi=pi,o=output:
                holds(m.ambient,p) and not in_image(m,pi,o(p)))
        certify(f"view.{j}.fix",fixed,lambda p,pi=pi,o=output:
                holds(m.legal,p) and at(pi,p) != o(p))
        certify(f"view.{j}.commute",commute,lambda p,pi=pi,o=output:
                holds(m.ambient,p) and at(pi,execute(R,p)) != o(p))
    cues = []
    for j,(meaning,menu) in enumerate(m.cues):
        cue = menu[choice[pos+1+j]]
        cues.append(cue)
        certify(f"cue.{j}.warrant",
                not any(vertices(n,m.legal+cue+(complement(a),)) for a in meaning),
                lambda p,cond=cue,claim=meaning:
                    holds(m.legal+cond,p) and not holds(claim,p))
    if cues:
        patterns = [occupied_patterns(m,cues,t) for t in m.tasks]
        for i,j in combinations(range(len(patterns)),2):
            qual[f"cue.separates.{i}.{j}"] = int(not patterns[i]&patterns[j])
    certify("gesture.legal",all(holds(m.legal,at(f,p)) for goal in gestalt
            for g,f in goal for p in vertices(n,m.legal+g)),
            lambda p: holds(m.legal,p) and any(not holds(m.legal,execute(a,p))
                                               for a in gestalt))
    viewbox = boxrows(viewport)
    certify("viewport",all(holds(viewbox,at(ch,p)) for p in vertices(n,m.legal)),
            lambda p: holds(m.legal,p) and not holds(viewbox,at(ch,p)))
    adequate,margin = grid[chart_id]
    def is_collision(pair):
        u,v = pair[:n],pair[n:]
        return (holds(m.legal,u) and holds(m.legal,v) and
                any(holds(t,u) != holds(t,v) for t in m.tasks) and
                quant(m.grid,at(ch,u)) == quant(m.grid,at(ch,v)))
    certify("grid_adequate",adequate,is_collision)
    qual["grid_margin"] = margin
    # Connected legal domain and continuous chart force zero infimum whenever
    # the task takes more than one value (see PL_SCHEMA.md).
    qual["task_radius"] = "inf" if len(m.tasks) == 1 else "0"
    qual["dimension"] = len(ch)
    for i,covered in enumerate(capabilities[choice[-1]]):
        qual[f"gesture.covers.{i}"] = covered
    return qual,validators


def signed(a,b,key):
    a,b = a[key],b[key]
    if a == b:
        return 0
    if a == "inf" or b == "inf":
        return 1 if a == "inf" else -1
    sign = 1 if Q(a)>Q(b) else -1
    return -sign if key=="dimension" else sign


def order(a,b):
    directions = {k:signed(a,b,k) for k in b}
    better = max(directions.values()) > 0
    worse = min(directions.values()) < 0
    label = {(False,False):"equal",(False,True):"dominated",
             (True,False):"dominates",(True,True):"incomparable"}[better,worse]
    return label,directions


def check(spec,report):
    m = parse(spec)
    check_domains(m)
    require(isinstance(report,dict) and set(report) == {"schema","trials","frontier","diagnostic_frontier","obstruction"}
            and report["schema"] == "q103.pl-report/1","wrong PL report schema")
    grid = [grid_data(m,g) for g,_ in m.charts]
    choices = list(product(*(range(z) for z in m.menus)))
    trials = report["trials"]
    require(isinstance(trials,list) and len(trials)==len(choices),"incomplete trials")
    by_choice = {}
    capabilities = gesture_scores(m)
    for idx,r in zip(choices,trials):
        require(isinstance(r,dict) and set(r) == {"choice","quality","failures","lawful",
                "relation","direction","delta"} and same_report(r["choice"],list(idx)),"wrong trial")
        q,fail = row_quality(m,idx,grid,capabilities)
        require(same_report(q,r["quality"]) and r["lawful"] is (not fail),"incorrect quality")
        require(isinstance(r["failures"],dict) and r["failures"].keys() == fail.keys(),
                "incorrect failures")
        for k,validator in fail.items():
            values = r["failures"][k]
            dim = m.n*(2 if k=="grid_adequate" else 1)
            require(isinstance(values,list) and len(values) == dim,"witness dimension")
            require(validator(tuple(rational(v) for v in values)),"invalid counterexample")
        by_choice[idx] = q
    front, diagnostic = [], []
    strict_lawful = False
    has_lawful = False
    for idx,r in zip(choices,trials):
        q = by_choice[idx]
        if m.baseline is not None:
            label,dirs = order(q,by_choice[m.baseline])
        else:
            label,dirs = "synthesized",None
        require(label == r["relation"] and same_report(dirs,r["direction"]),"incorrect change")
        delta = None
        if m.baseline is not None:
            delta = {}
            for k,old in by_choice[m.baseline].items():
                new = q[k]
                if dirs[k] == 0:
                    delta[k] = "0"
                elif "inf" in (new,old):
                    delta[k] = "inf" if dirs[k] > 0 else "-inf"
                else:
                    delta[k] = str(dirs[k]*abs(Q(new)-Q(old)))
        require(delta == r["delta"],"incorrect change magnitude")
        if all(order(q,other)[0] != "dominated" for other in by_choice.values()):
            diagnostic.append(list(idx))
        if r["lawful"] and all(order(q,other["quality"])[0] != "dominated"
                for other in trials if other["lawful"]):
            front.append(list(idx))
        strict_lawful |= r["lawful"] and label=="dominates"
        has_lawful |= r["lawful"]
    require(same_report(front,report["frontier"]) and same_report(diagnostic,report["diagnostic_frontier"]),
            "incorrect frontier")
    kind = None
    if not has_lawful:
        kind = "no_lawful_template"
    elif m.baseline is not None and not strict_lawful:
        kind = "no_strictly_dominating_lawful_template"
    obstruction = None if kind is None else {"kind":kind,"checked":len(choices)}
    require(same_report(obstruction,report["obstruction"]),"incorrect obstruction")
    return True
