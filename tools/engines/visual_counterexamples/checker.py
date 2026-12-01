#!/usr/bin/env python3
"""Q74 exact certificate checker, independently implemented with Python stdlib.

This file intentionally has no imports from the synthesizer or sibling files.
All comparisons determining acceptance use integers or Fraction arithmetic.
"""
import argparse
import hashlib
import itertools
import json
import math
import re
import sys
from fractions import Fraction as F
from functools import lru_cache


class CheckError(ValueError):
    """A malformed input, unsupported claim, or invalid certificate."""


def require(condition, message):
    if not condition:
        raise CheckError(message)


def keys(value, expected, label='record'):
    require(type(value) is dict and set(value) == set(expected), label + ': incorrect fields')


def integer(value, lo=0, hi=None):
    require(type(value) is int and value >= lo and (hi is None or value <= hi), 'invalid integer')
    return value


def rat(value):
    require(type(value) is str and re.fullmatch(r'-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?', value), 'invalid rational string')
    try:
        result = F(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise CheckError('invalid rational') from exc
    require(str(result) == value, 'rational is not reduced/canonical')
    return result


def point(value):
    require(type(value) is list and len(value) == 2, 'invalid point')
    return tuple(rat(v) for v in value)


def loads(text):
    def pairs(entries):
        answer = {}
        for key, value in entries:
            require(key not in answer, 'duplicate JSON key: ' + key)
            answer[key] = value
        return answer
    def forbidden(value):
        raise CheckError('JSON floats and nonfinite values are forbidden: ' + value)
    try:
        return json.loads(text, object_pairs_hook=pairs, parse_float=forbidden, parse_constant=forbidden)
    except (json.JSONDecodeError, RecursionError) as exc:
        raise CheckError('invalid JSON') from exc


def digest(value):
    text = json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def grid(height, lower, upper):
    return sorted({F(a,b) for b in range(1,height+1) for a in range(-height,height+1) if lower < F(a,b) < upper})


def height_of(numbers):
    return max(max(abs(x.numerator), x.denominator) for x in numbers)


def trim(poly):
    poly = list(poly)
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly or [F(0)]


def peval(poly, value):
    acc = F(0)
    for coefficient in reversed(poly):
        acc = acc * value + coefficient
    return acc


def pderivative(poly):
    return trim([i*poly[i] for i in range(1,len(poly))])


def padd(left, right):
    result = [F(0)] * max(len(left),len(right))
    for i, value in enumerate(left):
        result[i] += value
    for i, value in enumerate(right):
        result[i] += value
    return trim(result)


def pmul(left, right):
    result = [F(0)] * (len(left)+len(right)-1)
    for i,a in enumerate(left):
        for j,b in enumerate(right):
            result[i+j] += a*b
    return trim(result)


def pdivmod(numerator, denominator):
    denominator = trim(denominator)
    require(denominator != [0], 'polynomial division by zero')
    remainder = trim(numerator)
    quotient = [F(0)] * max(1, len(remainder)-len(denominator)+1)
    while remainder != [0] and len(remainder) >= len(denominator):
        shift = len(remainder)-len(denominator)
        factor = remainder[-1]/denominator[-1]
        quotient[shift] += factor
        for i,c in enumerate(denominator):
            remainder[i+shift] -= factor*c
        remainder = trim(remainder)
    return trim(quotient), remainder


def squarefree(poly):
    p = trim(poly)
    require(p != [0], 'zero polynomial has no finite distinct-root list')
    a,b = p, pderivative(p)
    while b != [0]:
        a,b = b,pdivmod(a,b)[1]
    return pdivmod(p,a)[0]


def sturm(poly):
    p = squarefree(poly)
    if len(p) == 1:
        return (tuple(p),)
    seq = [p,pderivative(p)]
    while True:
        rem = pdivmod(seq[-2],seq[-1])[1]
        if rem == [0]:
            break
        seq.append([-x for x in rem])
    return tuple(tuple(p) for p in seq)


def variations(seq, x):
    signs = [1 if v>0 else -1 for p in seq if (v:=peval(p,x)) != 0]
    return sum(a != b for a,b in zip(signs,signs[1:]))


def root_count(poly, a, b):
    require(a < b, 'root interval must have positive length')
    seq = sturm(poly)
    return variations(seq,a)-variations(seq,b)-int(peval(poly,b)==0)


def closed_root_count(poly, a, b):
    return root_count(poly,a,b)+int(peval(poly,a)==0)+int(peval(poly,b)==0)


def root_bounds(root):
    require(type(root) is dict, 'root must be a record')
    if root.get('kind') == 'rational':
        keys(root, ('kind','value'), 'rational root')
        r = rat(root['value'])
        return r,r
    require(root.get('kind') == 'algebraic', 'unknown root kind')
    keys(root, ('kind','lo','hi'), 'algebraic root')
    lo,hi = rat(root['lo']),rat(root['hi'])
    require(lo < hi, 'empty root isolator')
    return lo,hi


def check_roots(poly, roots):
    require(type(roots) is list, 'root list required')
    require(trim(poly) != [0], 'identically zero path has no negative endpoint')
    previous = F(-1)
    for root in roots:
        lo,hi = root_bounds(root)
        require(0 <= lo <= hi <= 1, 'root isolator outside [0,1]')
        require(previous <= lo, 'root isolators must be ordered and disjoint')
        require(not (previous == lo and peval(poly,lo)==0), 'duplicate root or root at isolator endpoint')
        if lo == hi:
            require(peval(poly,lo) == 0, 'forged rational root')
        else:
            require(peval(poly,lo) != 0 and peval(poly,hi) != 0, 'isolator endpoints must not be roots')
            require(root_count(poly,lo,hi) == 1, 'isolator does not specify one root')
        previous = hi
    require(len(roots) == closed_root_count(poly,F(0),F(1)), 'incomplete distinct-root list')
    return [root_bounds(r) for r in roots]


def first_failure(poly, roots):
    """Return listed root index preceding the first strict-negative interval."""
    bounds = check_roots(poly,roots)
    require(peval(poly,F(0)) >= 0 and peval(poly,F(1)) < 0, 'invalid path endpoint signs')
    for i,(_,hi) in enumerate(bounds):
        nxt = bounds[i+1][0] if i+1<len(bounds) else F(1)
        require(hi <= nxt, 'negative interval sample unavailable')
        if peval(poly,(hi+nxt)/2) < 0:
            return i
    raise CheckError('negative endpoint has no preceding root')


def polynomial_one_crossing(poly, roots):
    """True iff the claim holds up to t* and is false at every t>t*."""
    return first_failure(poly, roots) == len(roots)-1


def decision_depth(target, queries):
    """Exact optimal worst-case number of adaptive unit-cost query calls."""
    require(all(len(q)==len(target) for q in queries), 'reader query dimensions')
    @lru_cache(None)
    def solve(states):
        if len({target[i] for i in states}) <= 1:
            return 0
        best = len(queries)+1
        for query in queries:
            cells = {}
            for i in states:
                cells.setdefault(query[i], []).append(i)
            if len(cells) > 1:
                cost = 1+max(solve(tuple(v)) for v in cells.values())
                best = min(best,cost)
        return best
    depth = solve(tuple(range(len(target))))
    require(depth <= len(queries), 'query catalogue cannot distinguish target')
    return depth


def polynomial_value(terms, p):
    return sum((c*p[0]**i*p[1]**j for (i,j),c in terms.items()), F(0))


def restrict_polynomial(terms, start, end):
    result = [F(0)]
    for (i,j),c in terms.items():
        term = [c]
        for _ in range(i):
            term = pmul(term,[start[0],end[0]-start[0]])
        for _ in range(j):
            term = pmul(term,[start[1],end[1]-start[1]])
        result = padd(result,term)
    return result


def gradient_bound(terms, domain):
    maxima = [max(abs(a),abs(b)) for a,b in domain]
    total = F(0)
    for exponent,c in terms.items():
        for axis in (0,1):
            if exponent[axis]:
                value = abs(c)*exponent[axis]
                for j in (0,1):
                    value *= maxima[j] ** (exponent[j]-int(j==axis))
                total += value
    return total


def square_strip(terms):
    t = {e:c for e,c in terms.items() if c}
    if any(sum(e)>2 for e in t):
        return None
    if t.get((2,0),F(0)) < 0:
        lam = -t[(2,0)]
        affine = (F(1),-t.get((1,1),F(0))/(2*lam),-t.get((1,0),F(0))/(2*lam))
    elif t.get((0,2),F(0)) < 0:
        lam = -t[(0,2)]
        affine = (F(0),F(1),-t.get((0,1),F(0))/(2*lam))
    else:
        return None
    a,b,h = affine
    constant = t.get((0,0),F(0))+lam*h*h
    expected = {(0,0):constant-lam*h*h,(1,0):-2*lam*a*h,(0,1):-2*lam*b*h,(2,0):-lam*a*a,(1,1):-2*lam*a*b,(0,2):-lam*b*b}
    if constant > 0 and {e:c for e,c in expected.items() if c} == t:
        return constant,lam,affine
    return None


def is_psd(matrix):
    m = [list(row) for row in matrix]
    n = len(m)
    require(all(len(r)==n for r in m), 'matrix dimensions')
    if any(m[i][j] != m[j][i] for i in range(n) for j in range(n)):
        return False
    for k in range(n):
        if m[k][k] < 0:
            return False
        if m[k][k] == 0:
            if any(m[k][j] for j in range(k+1,n)):
                return False
            continue
        pivot = m[k][k]
        for i in range(k+1,n):
            for j in range(i,n):
                m[j][i] = m[i][j] = m[i][j]-m[k][i]*m[k][j]/pivot
    return True


def bipartite(n, edges):
    adjacency = [[] for _ in range(n)]
    for a,b in edges:
        adjacency[a].append(b)
        adjacency[b].append(a)
    colors = [-1]*n
    for start in range(n):
        if colors[start] != -1:
            continue
        colors[start] = 0
        stack = [start]
        while stack:
            a = stack.pop()
            for b in adjacency[a]:
                if colors[b] == -1:
                    colors[b] = 1-colors[a]
                    stack.append(b)
                elif colors[b] == colors[a]:
                    return False
    return True


def critical_graph(n, edges):
    if bipartite(n,edges):
        return False
    # For ordinary-subgraph criticality, each one-edge and one-vertex deletion suffices.
    if any(not bipartite(n,edges[:i]+edges[i+1:]) for i in range(len(edges))):
        return False
    return all(bipartite(n,[e for e in edges if v not in e]) for v in range(n))


def frustration(n, edges):
    return min(sum(((mask>>a)&1)==((mask>>b)&1) for a,b in edges) for mask in range(1<<n))


def solve_linear(rows, rhs, variables):
    """Solve a possibly overdetermined system, accepting only a unique solution."""
    a = [list(r)+[v] for r,v in zip(rows,rhs)]
    rank = 0
    pivot_columns = []
    for col in range(variables):
        pivot = next((i for i in range(rank,len(a)) if a[i][col]), None)
        if pivot is None:
            continue
        a[rank],a[pivot] = a[pivot],a[rank]
        d = a[rank][col]
        a[rank] = [v/d for v in a[rank]]
        for i in range(len(a)):
            if i != rank and a[i][col]:
                d = a[i][col]
                a[i] = [u-d*v for u,v in zip(a[i],a[rank])]
        pivot_columns.append(col)
        rank += 1
    if any(all(v==0 for v in r[:variables]) and r[-1] != 0 for r in a) or rank != variables:
        return None
    solution = [F(0)]*variables
    for i,col in enumerate(pivot_columns):
        solution[col] = a[i][-1]
    return tuple(solution)


def max_slack(rows):
    best = None
    for indices in itertools.combinations(range(len(rows)),3):
        selected = [rows[i] for i in indices]
        p = solve_linear([(a,b,F(1)) for a,b,c in selected], [c for a,b,c in selected],3)
        if p is None:
            continue
        x,y,e = p
        if all(a*x+b*y+e<=c for a,b,c in rows):
            candidate = (e,(x,y))
            if best is None or e>best[0] or (e==best[0] and (x,y)<best[1]):
                best = candidate
    require(best is not None, 'bounded halfplane system has no slack vertex')
    return best


def feasible_point(rows):
    points = set()
    for first,second in itertools.combinations(rows,2):
        p = solve_linear([first[:2],second[:2]],[first[2],second[2]],2)
        if p is not None and all(a*p[0]+b*p[1]<=c for a,b,c in rows):
            points.add(p)
    return min(points) if points else None


def farkas_vertices(rows):
    vertices = set()
    for size in range(1,4):
        for support in itertools.combinations(range(len(rows)),size):
            selected = [rows[i] for i in support]
            solution = solve_linear([[r[0] for r in selected],[r[1] for r in selected],[F(1)]*size],[F(0),F(0),F(1)],size)
            if solution is None or any(w<0 for w in solution):
                continue
            full = [F(0)]*len(rows)
            for i,w in zip(support,solution):
                full[i] = w
            vertices.add(tuple(full))
    return sorted(vertices)


def pareto(records):
    unique = {}
    for candidate,quality in records:
        unique.setdefault(quality,(candidate,quality))
    nondominated = []
    for quality,record in unique.items():
        s,m,d = quality
        if not any(s2<=s and m2>=m and d2<=d and (s2<s or m2>m or d2<d) for s2,m2,d2 in unique):
            nondominated.append(record)
    return sorted(nondominated,key=lambda item:(item[1][0],-item[1][1],item[1][2],item[0]))


def parse_terms(items, limited=True):
    require(type(items) is list and (1<=len(items)<=50 if limited else len(items)<=500), 'invalid term list')
    result = {}
    for item in items:
        keys(item,('c','e'),'term')
        coefficient = rat(item['c'])
        if limited:
            require(max(abs(coefficient.numerator).bit_length(),coefficient.denominator.bit_length()) <= 128, 'input rational exceeds bit bound')
        e = item['e']
        require(type(e) is list and len(e)==2, 'term must have two exponents')
        exponent = tuple(integer(v,0,12 if limited else 100) for v in e)
        require(sum(exponent) <= (12 if limited else 100), 'polynomial total degree exceeds bound')
        require(exponent not in result, 'duplicate monomial exponent')
        result[exponent] = coefficient
    return result


def bounded_rat(value):
    v = rat(value)
    require(max(abs(v.numerator).bit_length(),v.denominator.bit_length())<=128, 'input rational exceeds bit bound')
    return v


def parse_claim(claim):
    require(type(claim) is dict, 'claim must be a record')
    common = {'schema','id','title','kind'}
    require(claim.get('schema') == 'q74-claim-v1', 'unknown claim schema')
    require(type(claim.get('id')) is str and type(claim.get('title')) is str, 'claim id/title must be strings')
    kind = claim.get('kind')
    if kind == 'polynomial':
        keys(claim,common|{'terms','domain','search_height','deceptive'},'polynomial claim')
        terms = parse_terms(claim['terms'])
        height = integer(claim['search_height'],1,8)
        d = claim['domain']
        require(type(d) is list and len(d)==2, 'invalid rectangle')
        domain = []
        for interval in d:
            require(type(interval) is list and len(interval)==2, 'invalid interval')
            lo,hi = [bounded_rat(v) for v in interval]
            require(lo<hi, 'degenerate/reversed domain')
            domain.append((lo,hi))
        deceptive = point(claim['deceptive'])
        for v in claim['deceptive']:
            bounded_rat(v)
        require(all(lo<=v<=hi for v,(lo,hi) in zip(deceptive,domain)), 'deceptive point outside domain')
        require(polynomial_value(terms,deceptive)>=0, 'deceptive point does not satisfy claim')
        return {'kind':kind,'terms':terms,'height':height,'domain':domain,'deceptive':deceptive}
    if kind == 'graph':
        keys(claim,common|{'max_vertices','max_degree'},'graph claim')
        return {'kind':kind,'max_vertices':integer(claim['max_vertices'],0,5),'max_degree':integer(claim['max_degree'],0,4)}
    require(kind == 'polygons', 'unknown claim kind')
    keys(claim,common|{'bound','parameter','deceptive','search_height','polygons'},'polygon claim')
    bound = bounded_rat(claim['bound'])
    require(bound>0, 'bounding square must have positive radius')
    require(type(claim['parameter']) is list and len(claim['parameter'])==2, 'invalid parameter domain')
    lo,hi = [bounded_rat(v) for v in claim['parameter']]
    require(lo<hi, 'degenerate parameter interval')
    deceptive = bounded_rat(claim['deceptive'])
    require(lo<=deceptive<=hi, 'deceptive parameter outside domain')
    height = integer(claim['search_height'],1,8)
    polygons = claim['polygons']
    require(type(polygons) is list and len(polygons)==3, 'exactly three polygons required')
    padded = []
    square = [(F(1),F(0),bound,F(0)),(F(-1),F(0),bound,F(0)),(F(0),F(1),bound,F(0)),(F(0),F(-1),bound,F(0))]
    for polygon in polygons:
        require(type(polygon) is list and len(polygon)<=8, 'polygon custom row limit')
        rows = []
        for row in polygon:
            require(type(row) is list and len(row)==4, 'halfplane needs four coefficients')
            parsed = tuple(bounded_rat(v) for v in row)
            require(parsed[0] != 0 or parsed[1] != 0, 'zero halfplane normal forbidden')
            rows.append(parsed)
        padded.append(rows+square)
    rows_at_start = [(a,b,c+d*deceptive) for polygon in padded for a,b,c,d in polygon]
    require(feasible_point(rows_at_start) is not None, 'deceptive parameter has no common point')
    for i,j in itertools.combinations(range(3),2):
        pair_rows = [(a,b,c+d*deceptive) for a,b,c,d in padded[i]+padded[j]]
        optimum = max_slack(pair_rows)
        require(optimum is not None and optimum[0]>0, 'deceptive parameter lacks strict pair intersections')
    return {'kind':kind,'bound':bound,'domain':(lo,hi),'deceptive':deceptive,'height':height,'polygons':padded}


def reader_record(family, spatial, scalar, primitive):
    return {'model':'q74-unit-call-v1','family':family,'spatial_depth':spatial,'scalar_depth':scalar,'primitive':primitive}


def polynomial_search(data):
    domain,terms = data['domain'],data['terms']
    axes = [grid(data['height'],*interval) for interval in domain]
    candidates = list(itertools.product(*axes))
    task = sorted(set(candidates)|{data['deceptive']})
    truth = [polynomial_value(terms,p)>=0 for p in task]
    scalar = decision_depth(truth,[[p[0] for p in task],[p[1] for p in task]])
    strip = square_strip(terms)
    spatial = int(len(set(truth))>1) if strip else scalar
    reader = reader_record('rational_grid',spatial,scalar,'strip_enclosure' if strip else 'coordinate_reads')
    negative = [(p,(height_of(p),-polynomial_value(terms,p),spatial)) for p in candidates if polynomial_value(terms,p)<0]
    return {'search':{'candidates':len(candidates),'negative':len(negative)},'front':pareto(negative),'reader':reader,'strip':strip}


def graph_search(data):
    counts = {'graphs':0,'eligible':0,'false_graphs':0,'critical':0}
    records,details = [],{}
    for n in range(data['max_vertices']+1):
        possible = list(itertools.combinations(range(n),2))
        for mask in range(1<<len(possible)):
            counts['graphs'] += 1
            edges = [e for j,e in enumerate(possible) if mask>>j&1]
            degrees = [sum(v in e for e in edges) for v in range(n)]
            if any(d>data['max_degree'] for d in degrees):
                continue
            counts['eligible'] += 1
            if bipartite(n,edges):
                continue
            counts['false_graphs'] += 1
            if critical_graph(n,edges):
                counts['critical'] += 1
                key = (n,mask)
                records.append((key,(n,F(frustration(n,edges)),1)))
                details[key] = tuple(edges)
    return {'search':counts,'front':pareto(records),'details':details}


def polygon_rows(data, parameter):
    return [[(a,b,c+d*parameter) for a,b,c,d in rows] for rows in data['polygons']]


def polygon_search(data):
    parameters = grid(data['height'],*data['domain'])
    flat = [r for rows in data['polygons'] for r in rows]
    circuits = farkas_vertices(flat)
    require(circuits, 'bounding square must supply a normalized dependence')
    details = {}
    truth = []
    strict = 0
    negative = []
    task_parameters = sorted(set(parameters)|{data['deceptive']})
    for u in task_parameters:
        rows = polygon_rows(data,u)
        pairs = [max_slack(rows[i]+rows[j]) for i,j in ((0,1),(0,2),(1,2))]
        pairwise = all(value[0]>0 for value in pairs)
        rhs = [c+d*u for a,b,c,d in flat]
        multiplier = min(circuits,key=lambda v:(sum(w*b for w,b in zip(v,rhs)),v))
        gap = -sum(w*b for w,b in zip(multiplier,rhs))
        if pairwise:
            truth.append(gap<=0)
        if u in parameters:
            strict += int(pairwise)
            if pairwise and gap>0:
                negative.append((u,(height_of([u]),gap,0)))
                details[u] = {'pairs':pairs,'multipliers':multiplier}
    scalar = int(len(set(truth))>1)
    records = [(u,(s,m,scalar)) for u,(s,m,d) in negative]
    return {'search':{'candidates':len(parameters),'pairwise_strict':strict,'negative':len(records)},'front':pareto(records),'reader':reader_record('parameter_grid',scalar,scalar,'halfplane_separation'),'details':details,'circuits':circuits}


def check_quality(actual, expected):
    keys(actual,('simplicity','margin','depth'),'quality')
    quality = (integer(actual['simplicity']),rat(actual['margin']),integer(actual['depth']))
    require(quality == expected, 'incorrect quality vector')


def check_reader(actual, expected):
    keys(actual,expected.keys(),'reader')
    integer(actual['spatial_depth'])
    integer(actual['scalar_depth'])
    require(actual==expected, 'reader catalogue or optimal depth mismatch')


def check_polynomial_certificate(cert, candidate, quality, data, audited):
    witness = point(cert['witness'])
    require(witness==candidate, 'wrong canonical Pareto representative')
    terms,domain = data['terms'],data['domain']
    require(all(lo<x<hi for x,(lo,hi) in zip(witness,domain)), 'witness is not strictly inside domain')
    delta = -polynomial_value(terms,witness)
    require(delta>0, 'polynomial witness is not negative')
    check_quality(cert['quality'],quality)
    check_reader(cert['reader'],audited['reader'])
    L = gradient_bound(terms,domain)
    slack = min(min(x-lo,hi-x) for x,(lo,hi) in zip(witness,domain))
    radius = min(F(1),slack/2,delta/(2*(L+1)))
    expected_basin = {'radius':str(radius),'lipschitz':str(L),'guaranteed_margin':str(delta-L*radius)}
    keys(cert['basin'],expected_basin.keys(),'polynomial basin')
    for v in cert['basin'].values():
        rat(v)
    require(cert['basin']==expected_basin, 'invalid polynomial basin bound')
    require(radius>0 and delta-L*radius>0, 'nonpositive guaranteed basin')
    strip = audited['strip']
    structure = cert['structure']
    if strip is not None:
        constant,lam,affine = strip
        expected_structure = {'kind':'affine_square','lambda':str(lam),'constant':str(constant),'affine':[str(v) for v in affine]}
    else:
        expected_structure = {'kind':'negative_basin'}
    keys(structure,expected_structure.keys(),'polynomial structure')
    require(structure==expected_structure, 'incorrect polynomial structural identity')
    path = cert['path']
    keys(path,('start','end','q','roots','threshold'),'polynomial path')
    require(point(path['start'])==data['deceptive'] and point(path['end'])==witness, 'path endpoint mismatch')
    require(type(path['q']) is list and len(path['q'])>0, 'invalid restricted polynomial')
    q = [rat(v) for v in path['q']]
    require(q==restrict_polynomial(terms,data['deceptive'],witness), 'incorrect polynomial restriction')
    root_index = first_failure(q,path['roots'])
    require(path['threshold']==path['roots'][root_index], 'threshold is not first failure infimum')


def parse_edges(value, n):
    require(type(value) is list, 'edge list required')
    edges = []
    for edge in value:
        require(type(edge) is list and len(edge)==2, 'invalid edge')
        a,b = [integer(v,0,n-1) for v in edge]
        require(a<b, 'edge must satisfy u<v')
        edges.append((a,b))
    require(edges==sorted(set(edges)), 'edges must be sorted and distinct')
    return edges


def valid_coloring(colors,n,edges,deleted=None):
    require(type(colors) is list and len(colors)==n, 'incorrect coloring length')
    for i,color in enumerate(colors):
        if i==deleted:
            require(color is None, 'deleted vertex must have null color')
        else:
            integer(color,0,1)
    require(all(colors[a]!=colors[b] for a,b in edges), 'deletion coloring has a monochromatic edge')


def check_graph_certificate(cert,candidate,quality,data,audited):
    witness = cert['witness']
    keys(witness,('n','edges','cycle'),'graph witness')
    n = integer(witness['n'],0,data['max_vertices'])
    edges = parse_edges(witness['edges'],n)
    require(n==candidate[0] and tuple(edges)==audited['details'][candidate], 'wrong canonical critical graph')
    require(n>=3 and n%2==1 and len(edges)==n, 'critical witness must be odd cycle')
    require(all(sum(v in e for e in edges)==2 for v in range(n)), 'critical cycle is not spanning degree two')
    require(all(sum(v in e for e in edges)<=data['max_degree'] for v in range(n)), 'degree bound violated')
    cycle = witness['cycle']
    require(type(cycle) is list and len(cycle)==n, 'invalid cycle order')
    for v in cycle:
        integer(v,0,n-1)
    require(set(cycle)==set(range(n)), 'cycle must list every vertex once')
    cycle_edges = {tuple(sorted((cycle[i],cycle[(i+1)%n]))) for i in range(n)}
    require(cycle_edges==set(edges), 'cycle does not certify witnessed graph')
    check_quality(cert['quality'],quality)
    target = [mask != (1<<n)-1 for mask in range(1<<n)]
    scalar = decision_depth(target,[[bool(mask>>e&1) for mask in range(1<<n)] for e in range(n)])
    check_reader(cert['reader'],reader_record('cycle_edge_subsets',1,scalar,'double_cover_connectivity'))
    keys(cert['basin'],('metric','radius'),'graph basin')
    require(cert['basin']=={'metric':'edge_edit','radius':'1'}, 'invalid discrete open-ball basin')
    path = cert['path']
    keys(path,('kind','start_edges','end_edges','added_edge','threshold'),'graph path')
    require(path['kind']=='edge_add', 'invalid graph path kind')
    start = parse_edges(path['start_edges'],n)
    end = parse_edges(path['end_edges'],n)
    require(end==edges, 'graph path endpoint mismatch')
    added = parse_edges([path['added_edge']],n)[0]
    require(added in edges and added not in start and set(start)|{added}==set(end), 'graph path must add exactly one edge')
    require(bipartite(n,start), 'graph deceptive path endpoint is not bipartite')
    keys(path['threshold'],('kind','index'),'discrete threshold')
    require(path['threshold']['kind']=='step' and integer(path['threshold']['index'])==1, 'invalid graph threshold')
    structure = cert['structure']
    keys(structure,('kind','edge_deletions','vertex_deletions'),'critical structure')
    require(structure['kind']=='critical_odd_cycle', 'unknown graph structural claim')
    edge_deletions = structure['edge_deletions']
    require(type(edge_deletions) is list and len(edge_deletions)==len(edges), 'missing edge-deletion certificate')
    seen = set()
    for deletion in edge_deletions:
        keys(deletion,('edge','colors'),'edge deletion')
        edge = parse_edges([deletion['edge']],n)[0]
        require(edge in edges and edge not in seen, 'invalid/duplicate edge deletion')
        seen.add(edge)
        valid_coloring(deletion['colors'],n,[e for e in edges if e!=edge])
    vertex_deletions = structure['vertex_deletions']
    require(type(vertex_deletions) is list and len(vertex_deletions)==n, 'missing vertex-deletion certificate')
    seen = set()
    for deletion in vertex_deletions:
        keys(deletion,('vertex','colors'),'vertex deletion')
        v = integer(deletion['vertex'],0,n-1)
        require(v not in seen, 'duplicate vertex deletion')
        seen.add(v)
        valid_coloring(deletion['colors'],n,[e for e in edges if v not in e],v)


def check_pairs(entries, data, u, strict=True, canonical=False):
    require(type(entries) is list and len(entries)==3, 'three pairwise points required')
    rows = polygon_rows(data,u)
    slacks = []
    for entry,(i,j) in zip(entries,((0,1),(0,2),(1,2))):
        keys(entry,('indices','point','slack'),'pairwise interior')
        require(entry['indices']==[i,j] and all(type(k) is int for k in entry['indices']), 'incorrect pair indices')
        p = point(entry['point'])
        slack = rat(entry['slack'])
        actual = min(c-a*p[0]-b*p[1] for a,b,c in rows[i]+rows[j])
        require(slack==actual and (slack>0 if strict else slack>=0), 'false pairwise interior/slack claim')
        if canonical:
            require((slack,p)==max_slack(rows[i]+rows[j]), 'pairwise point is not canonical max-slack vertex')
        slacks.append(slack)
    return min(slacks)


def check_common(p, data, u):
    p = point(p)
    rows = [r for polygon in polygon_rows(data,u) for r in polygon]
    require(all(a*p[0]+b*p[1]<=c for a,b,c in rows), 'forged common point')
    return p


def check_multipliers(encoded,flat):
    require(type(encoded) is list and len(encoded)==len(flat), 'Farkas multiplier dimension mismatch')
    weights = tuple(rat(v) for v in encoded)
    require(all(w>=0 for w in weights) and sum(weights)==1, 'Farkas weights must be nonnegative and sum to one')
    normal = tuple(sum(w*r[i] for w,r in zip(weights,flat)) for i in (0,1))
    require(normal==(F(0),F(0)), 'Farkas weighted normal is nonzero')
    return weights


def check_polygon_certificate(cert,candidate,quality,data,audited):
    witness = cert['witness']
    keys(witness,('parameter','pairs'),'polygon witness')
    u = rat(witness['parameter'])
    require(u==candidate, 'wrong canonical parameter representative')
    pair_slack = check_pairs(witness['pairs'],data,u,canonical=True)
    check_quality(cert['quality'],quality)
    check_reader(cert['reader'],audited['reader'])
    flat = [r for rows in data['polygons'] for r in rows]
    structure = cert['structure']
    keys(structure,('multipliers','normal_sum','rhs_start','rhs_end'),'Farkas structure')
    weights = check_multipliers(structure['multipliers'],flat)
    require(weights==audited['details'][u]['multipliers'], 'noncanonical/nonoptimal separation margin')
    require(structure['normal_sum']==['0','0'], 'normal-sum record mismatch')
    start = data['deceptive']
    rhs0 = sum(w*(c+d*start) for w,(a,b,c,d) in zip(weights,flat))
    rhs1 = sum(w*(c+d*u) for w,(a,b,c,d) in zip(weights,flat))
    require(rat(structure['rhs_start'])==rhs0 and rat(structure['rhs_end'])==rhs1, 'incorrect Farkas right-hand side')
    require(rhs0>=0 and rhs1<0 and -rhs1==quality[1], 'Farkas signs or margin mismatch')
    slope = sum(w*d for w,(a,b,c,d) in zip(weights,flat))
    max_slope = max(abs(d) for a,b,c,d in flat)
    slack = min(u-data['domain'][0],data['domain'][1]-u)
    radius = min(F(1),slack/2,pair_slack/(2*(max_slope+1)),(-rhs1)/(2*(abs(slope)+1)))
    expected = {'radius':str(radius),'parameter_slack':str(slack),'pair_slack':str(pair_slack),'rhs_slope':str(slope),'max_rhs_slope':str(max_slope),'guaranteed_pairwise':str(pair_slack-max_slope*radius),'guaranteed_gap':str(-rhs1-abs(slope)*radius)}
    keys(cert['basin'],expected.keys(),'polygon basin')
    for v in cert['basin'].values():
        rat(v)
    require(cert['basin']==expected and radius>0, 'incorrect polygon basin')
    path = cert['path']
    keys(path,('kind','start','end','threshold','boundary_point','start_common','start_pairs','end_pairs','multipliers','rhs_start','rhs_end'),'polygon path')
    require(path['kind']=='affine_parameter', 'invalid polygon path kind')
    require(rat(path['start'])==start and rat(path['end'])==u, 'polygon path endpoint mismatch')
    require(path['end_pairs']==witness['pairs'], 'pairwise path endpoint mismatch')
    check_pairs(path['start_pairs'],data,start,strict=True)
    check_common(path['start_common'],data,start)
    path_weights = check_multipliers(path['multipliers'],flat)
    p0 = sum(w*(c+d*start) for w,(a,b,c,d) in zip(path_weights,flat))
    p1 = sum(w*(c+d*u) for w,(a,b,c,d) in zip(path_weights,flat))
    require(p0>=0 and p1<0, 'invalid path Farkas signs')
    require(rat(path['rhs_start'])==p0 and rat(path['rhs_end'])==p1, 'incorrect path Farkas rhs')
    threshold = path['threshold']
    keys(threshold,('kind','value'),'polygon threshold')
    require(threshold['kind']=='rational', 'polygon threshold must be rational')
    t = rat(threshold['value'])
    require(0<=t<1 and t==p0/(p0-p1), 'incorrect first polygon threshold')
    # Independent completeness: every normalized dual vertex gives one affine obstruction.
    options = []
    for v in audited['circuits']:
        a0 = sum(w*(c+d*start) for w,(a,b,c,d) in zip(v,flat))
        a1 = sum(w*(c+d*u) for w,(a,b,c,d) in zip(v,flat))
        if a1<0:
            options.append((a0/(a0-a1),a1,v))
    require((t,p1,path_weights)==min(options), 'path does not use canonical first obstruction')
    boundary_u = start+t*(u-start)
    check_common(path['boundary_point'],data,boundary_u)


def check_sos(proof,terms):
    keys(proof,('kind','squares'),'SOS proof')
    require(proof['kind']=='sos' and type(proof['squares']) is list, 'invalid SOS proof')
    expanded = {}
    for square in proof['squares']:
        keys(square,('weight','terms'),'SOS square')
        weight = rat(square['weight'])
        require(weight>=0, 'negative SOS coefficient')
        summand = parse_terms(square['terms'],limited=False)
        for (i,j),a in summand.items():
            for (k,l),b in summand.items():
                e = (i+k,j+l)
                expanded[e] = expanded.get(e,F(0))+weight*a*b
    require({e:c for e,c in expanded.items() if c}=={e:c for e,c in terms.items() if c}, 'SOS expansion does not equal claim polynomial')


def check_proof(proof,data):
    require(type(proof) is dict, 'proved status requires a proof record')
    if data['kind']=='polynomial':
        check_sos(proof,data['terms'])
    elif data['kind']=='graph':
        keys(proof,('kind',),'graph proof')
        require(proof['kind']=='max_degree_one' and data['max_degree']<=1, 'unsupported graph truth proof')
    else:
        keys(proof,('kind','points'),'polygon truth proof')
        require(proof['kind']=='parameter_endpoints_common', 'unsupported polygon truth proof')
        require(type(proof['points']) is list and len(proof['points'])==2, 'two endpoint common points required')
        for p,u in zip(proof['points'],data['domain']):
            check_common(p,data,u)


def state(cert,data,index,t):
    kind = data['kind']
    if kind=='polynomial':
        start,end = point(cert['path']['start']),point(cert['path']['end'])
        p = tuple(a+t*(b-a) for a,b in zip(start,end))
        value = polynomial_value(data['terms'],p)
        truth,boundary = value>=0,value==0
        values = {'point':[str(v) for v in p],'f':str(value)}
    elif kind=='graph':
        edges = cert['path']['end_edges'] if t==1 else cert['path']['start_edges']
        n = cert['witness']['n']
        minimum = frustration(n,edges)
        truth,boundary = minimum==0,t==1
        values = {'edges':edges,'monochromatic_min':minimum}
    else:
        start,end = rat(cert['path']['start']),rat(cert['path']['end'])
        u = start+t*(end-start)
        flat = [r for rows in data['polygons'] for r in rows]
        weights = [rat(v) for v in cert['path']['multipliers']]
        gap = -sum(w*(c+d*u) for w,(a,b,c,d) in zip(weights,flat))
        truth,boundary = gap<=0,gap==0
        values = {'parameter':str(u),'separation_gap':str(gap)}
    return {'front':index,'t':str(t),'truth':truth,'boundary':boundary,'values':values}


def verify(result,claim,samples=None):
    keys(result,('schema','claim','claim_sha256','status','search','front','selected','proof'),'result')
    require(result['schema']=='q74-result-v1', 'unknown result schema')
    require(digest(result['claim'])==digest(claim) and result['claim_sha256']==digest(claim), 'claim binding/digest mismatch')
    data = parse_claim(claim)
    if data['kind']=='polynomial':
        audited = polynomial_search(data)
    elif data['kind']=='graph':
        audited = graph_search(data)
    else:
        audited = polygon_search(data)
    keys(result['search'],audited['search'].keys(),'search audit')
    for v in result['search'].values():
        integer(v)
    require(result['search']==audited['search'], 'finite-search counts mismatch')
    require(type(result['front']) is list, 'front must be a list')
    require(len(result['front'])==len(audited['front']), 'incomplete or oversized Pareto front')
    status = result['status']
    require(status in ('refuted','proved','bounded_unknown'), 'invalid result status')
    if audited['front']:
        require(status=='refuted' and type(result['selected']) is int and result['selected']==0 and result['proof'] is None, 'invalid refutation status/selection')
        for cert,(candidate,quality) in zip(result['front'],audited['front']):
            keys(cert,('witness','quality','basin','path','structure','reader'),'refutation certificate')
            if data['kind']=='polynomial':
                check_polynomial_certificate(cert,candidate,quality,data,audited)
            elif data['kind']=='graph':
                check_graph_certificate(cert,candidate,quality,data,audited)
            else:
                check_polygon_certificate(cert,candidate,quality,data,audited)
    else:
        require(status!='refuted' and result['selected'] is None, 'empty front cannot refute')
        if status=='proved':
            check_proof(result['proof'],data)
        else:
            require(result['proof'] is None, 'bounded_unknown cannot assert a truth proof')
    answer = {'ok':True,'kind':data['kind'],'front_size':len(result['front'])}
    if samples is not None:
        require(type(samples) is list, 'state samples must be a list')
        states = []
        for sample in samples:
            keys(sample,('front','t'),'state sample')
            i = integer(sample['front'],0,len(result['front'])-1)
            t = rat(sample['t'])
            require(0<=t<=1, 'state parameter outside [0,1]')
            states.append(state(result['front'][i],data,i,t))
        answer['states'] = states
    return answer


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result', help='Q74 result JSON')
    parser.add_argument('--claim', required=True, help='independently supplied original claim JSON')
    parser.add_argument('--states', help='optional exact rational path-state samples JSON')
    args = parser.parse_args(argv)
    try:
        with open(args.result,encoding='utf-8') as stream:
            result = loads(stream.read())
        with open(args.claim,encoding='utf-8') as stream:
            claim = loads(stream.read())
        samples = None
        if args.states:
            with open(args.states,encoding='utf-8') as stream:
                samples = loads(stream.read())
        answer = verify(result,claim,samples)
    except (CheckError,OSError,TypeError,KeyError,IndexError,ValueError,ZeroDivisionError,OverflowError,RecursionError) as exc:
        print(json.dumps({'ok':False,'error':str(exc)},sort_keys=True),file=sys.stderr)
        return 1
    print(json.dumps(answer,sort_keys=True,separators=(',',':')))
    return 0


if __name__=='__main__':
    sys.exit(main())
