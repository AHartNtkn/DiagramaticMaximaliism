#!/usr/bin/env python3
"""Exact Q74 bounded counterexample synthesis. Python standard library only.

No checker code is imported. Presentation text never participates in search.
"""
import argparse
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
import hashlib
from itertools import combinations, permutations, product
import json
from math import comb
from pathlib import Path
import sys


def require(test, message):
    if not test:
        raise ValueError(message)


def rational(x):
    require(isinstance(x, str), 'rational must be a string')
    y = Q(x)
    require(str(y) == x, 'rational is not canonical')
    require(max(abs(y.numerator).bit_length(), y.denominator.bit_length()) <= 128, 'input rational too large')
    return y


def integer(x, lo, hi):
    require(type(x) is int and lo <= x <= hi, 'integer outside protocol limits')
    return x


def no_duplicates(pairs):
    out = {}
    for k, v in pairs:
        require(k not in out, 'duplicate JSON key')
        out[k] = v
    return out


def reject_number(x):
    raise ValueError('floating-point/nonfinite JSON number forbidden')


def read_json(path):
    return json.loads(Path(path).read_text(), object_pairs_hook=no_duplicates,
                      parse_float=reject_number, parse_constant=reject_number)


def digest(claim):
    return hashlib.sha256(json.dumps(claim, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()).hexdigest()


def height(point):
    return max(max(abs(x.numerator), x.denominator) for x in point)


def rationals(H, lo, hi):
    return sorted({Q(n, d) for n in range(-H, H+1) for d in range(1, H+1) if lo < Q(n, d) < hi})


def validate(claim):
    common = {'schema', 'id', 'title', 'kind'}
    require(type(claim) is dict and claim.get('schema') == 'q74-claim-v1', 'bad claim schema')
    require(isinstance(claim.get('id'), str) and isinstance(claim.get('title'), str), 'id/title must be text')
    kind = claim['kind']
    if kind == 'polynomial':
        require(set(claim) == common | {'terms', 'domain', 'search_height', 'deceptive'}, 'unexpected polynomial fields')
        integer(claim['search_height'], 1, 8)
        require(type(claim['terms']) is list and 1 <= len(claim['terms']) <= 50, 'term limit')
        seen = set()
        for term in claim['terms']:
            require(set(term) == {'c', 'e'}, 'bad term')
            rational(term['c'])
            require(type(term['e']) is list and len(term['e']) == 2, 'two exponents required')
            for e in term['e']:
                integer(e, 0, 12)
            require(sum(term['e']) <= 12 and tuple(term['e']) not in seen, 'degree or duplicate exponent')
            seen.add(tuple(term['e']))
        require(type(claim['domain']) is list and len(claim['domain']) == 2, 'rectangle required')
        bounds = []
        for interval in claim['domain']:
            require(type(interval) is list and len(interval) == 2, 'bad interval')
            lo, hi = map(rational, interval)
            require(lo < hi, 'empty rectangle')
            bounds.append((lo, hi))
        require(type(claim['deceptive']) is list and len(claim['deceptive']) == 2, 'bad deceptive point')
        start = list(map(rational, claim['deceptive']))
        require(all(lo <= x <= hi for x, (lo, hi) in zip(start, bounds)), 'deceptive point outside domain')
        require(evaluate(poly(claim), start) >= 0, 'deceptive point does not satisfy claim')
    elif kind == 'graph':
        require(set(claim) == common | {'max_vertices', 'max_degree'}, 'unexpected graph fields')
        integer(claim['max_vertices'], 0, 5)
        integer(claim['max_degree'], 0, 4)
    elif kind == 'polygons':
        require(set(claim) == common | {'bound', 'parameter', 'deceptive', 'search_height', 'polygons'}, 'unexpected polygon fields')
        integer(claim['search_height'], 1, 8)
        require(rational(claim['bound']) > 0, 'bound must be positive')
        require(type(claim['parameter']) is list and len(claim['parameter']) == 2, 'bad parameter interval')
        lo, hi = map(rational, claim['parameter'])
        start = rational(claim['deceptive'])
        require(lo < hi and lo <= start <= hi, 'invalid parameter or deceptive point')
        require(type(claim['polygons']) is list and len(claim['polygons']) == 3, 'exactly three polygons')
        for rows in claim['polygons']:
            require(type(rows) is list and len(rows) <= 8, 'polygon row limit')
            for row in rows:
                require(type(row) is list and len(row) == 4, 'bad halfplane row')
                a, b, c, d = map(rational, row)
                require(a or b, 'zero normal is outside this grammar')
        groups = polygon_rows(claim)
        require(feasible_point(sum(groups, []), start) is not None, 'deceptive polygons lack a common point')
        require(pair_certificates(groups, start) is not None, 'deceptive polygons lack strict pair intersections')
    else:
        raise ValueError('unsupported claim kind')


def poly(claim):
    return {tuple(t['e']): Q(t['c']) for t in claim['terms'] if Q(t['c'])}


def evaluate(p, point):
    x, y = point
    return sum((c*x**i*y**j for (i, j), c in p.items()), Q(0))


def trim(p):
    p = list(p)
    while len(p) > 1 and not p[-1]:
        p.pop()
    return p or [Q(0)]


def uadd(p, q):
    r = [Q(0)] * max(len(p), len(q))
    for i, c in enumerate(p):
        r[i] += c
    for i, c in enumerate(q):
        r[i] += c
    return trim(r)


def umul(p, q):
    r = [Q(0)] * (len(p)+len(q)-1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            r[i+j] += a*b
    return trim(r)


def upow(p, n):
    r = [Q(1)]
    for _ in range(n):
        r = umul(r, p)
    return r


def ueval(p, t):
    r = Q(0)
    for a in reversed(p):
        r = r*t+a
    return r


def uderiv(p):
    return trim([i*p[i] for i in range(1, len(p))])


def udiv(p, q):
    p, q = trim(p), trim(q)
    require(q != [0], 'polynomial division by zero')
    out = [Q(0)] * max(1, len(p)-len(q)+1)
    while p != [0] and len(p) >= len(q):
        k, a = len(p)-len(q), p[-1]/q[-1]
        out[k] += a
        for j, b in enumerate(q):
            p[j+k] -= a*b
        p = trim(p)
    return trim(out), p


def ugcd(p, q):
    while q != [0]:
        p, q = q, udiv(p, q)[1]
    return [c/p[-1] for c in p] if p != [0] else p


def sturm(p):
    p = trim(p)
    if len(p) <= 1:
        return [p]
    out = [p, uderiv(p)]
    while out[-1] != [0]:
        rem = udiv(out[-2], out[-1])[1]
        if rem == [0]:
            break
        out.append([-x for x in rem])
    return out


def variations(chain, t):
    signs = [1 if x > 0 else -1 for p in chain if (x := ueval(p, t))]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def roots_on_unit(p):
    """All distinct roots, exact rational values or disjoint dyadic isolators."""
    p = trim(p)
    require(p != [0], 'identically zero path cannot end negative')
    sf = udiv(p, ugcd(p, uderiv(p)))[0]
    seq = sturm(sf)
    def count(a, b):
        return variations(seq, a)-variations(seq, b)-int(ueval(sf, b) == 0)
    # Legal rational inputs can have roots separated by more than 1000
    # binary subdivisions. An explicit stack avoids interpreter recursion limits.
    pending = [(Q(0), Q(1), count(Q(0), Q(1)))]
    roots = []
    while pending:
        a, b, n = pending.pop()
        if n == 0:
            continue
        mid = (a+b)/2
        if ueval(sf, mid) == 0:
            roots.append({'kind':'rational','value':str(mid)})
            pending.append((mid, b, count(mid, b)))
            pending.append((a, mid, count(a, mid)))
        elif n == 1 and b-a <= Q(1, 65536) and ueval(sf, a) and ueval(sf, b):
            roots.append({'kind':'algebraic','lo':str(a),'hi':str(b)})
        else:
            pending.append((mid, b, count(mid, b)))
            pending.append((a, mid, count(a, mid)))
    roots.sort(key=lambda r: Q(r['value']) if r['kind']=='rational' else Q(r['lo']))
    if ueval(sf, 0) == 0:
        roots.insert(0, {'kind':'rational','value':'0'})
    if ueval(sf, 1) == 0:
        roots.append({'kind':'rational','value':'1'})
    return roots


def root_bounds(r):
    if r['kind'] == 'rational':
        a = Q(r['value'])
        return a, a
    return Q(r['lo']), Q(r['hi'])


def first_negative_threshold(p, roots):
    for i, r in enumerate(roots):
        a, b = root_bounds(r)
        next_lo = root_bounds(roots[i+1])[0] if i+1 < len(roots) else Q(1)
        if b <= next_lo and b < 1 and ueval(p, (b+next_lo)/2) < 0:
            return r
    raise ValueError('no negative sign cell after a root')


def restrict(p, start, end):
    out = [Q(0)]
    for (i, j), c in p.items():
        term = umul(upow([start[0], end[0]-start[0]], i), upow([start[1], end[1]-start[1]], j))
        out = uadd(out, [c*x for x in term])
    return out


def strip_structure(p):
    if any(sum(e) > 2 for e in p):
        return {'kind':'negative_basin'}
    c = lambda i, j: p.get((i, j), Q(0))
    if c(2, 0) < 0:
        lam = -c(2, 0)
        a, b, h = Q(1), -c(1, 1)/(2*lam), -c(1, 0)/(2*lam)
    elif c(2, 0) == c(1, 1) == c(1, 0) == 0 and c(0, 2) < 0:
        lam = -c(0, 2)
        a, b, h = Q(0), Q(1), -c(0, 1)/(2*lam)
    else:
        return {'kind':'negative_basin'}
    const = c(0, 0)+lam*h*h
    expected = {(0,0):const-lam*h*h,(1,0):-2*lam*a*h,(0,1):-2*lam*b*h,
                (2,0):-lam*a*a,(1,1):-2*lam*a*b,(0,2):-lam*b*b}
    if const <= 0 or any(c(i,j) != v for (i,j),v in expected.items()):
        return {'kind':'negative_basin'}
    return {'kind':'affine_square','lambda':str(lam),'constant':str(const),'affine':list(map(str,[a,b,h]))}


def coordinate_depth(points, labels):
    if len(set(labels)) <= 1:
        return 0
    for axis in (0, 1):
        fibers = defaultdict(set)
        for pt, truth in zip(points, labels):
            fibers[pt[axis]].add(truth)
        if all(len(v) == 1 for v in fibers.values()):
            return 1
    return 2


def reader(family, depth, scalar, primitive):
    return dict(model='q74-unit-call-v1', family=family, spatial_depth=depth, scalar_depth=scalar, primitive=primitive)


def pareto(items):
    """Items (witness-key, simplicity, margin, depth, payload), already numeric sorted."""
    vectors = {}
    for key, size, margin, depth, payload in items:
        vectors.setdefault((size, margin, depth), (key, payload))
    good = []
    for v, (key, payload) in vectors.items():
        if not any(w != v and w[0] <= v[0] and w[1] >= v[1] and w[2] <= v[2] for w in vectors):
            good.append((v, key, payload))
    return sorted(good, key=lambda z:(z[0][0],-z[0][1],z[0][2],z[1]))


def sos_proof(p):
    if all(c >= 0 and i % 2 == j % 2 == 0 for (i,j),c in p.items()):
        return {'kind':'sos','squares':[{'weight':str(c),'terms':[{'c':'1','e':[i//2,j//2]}]} for (i,j),c in sorted(p.items())]}
    if any(sum(e) > 2 for e in p):
        return None
    c = lambda i,j:p.get((i,j),Q(0))
    A = [[c(0,0),c(1,0)/2,c(0,1)/2],[c(1,0)/2,c(2,0),c(1,1)/2],[c(0,1)/2,c(1,1)/2,c(0,2)]]
    squares = []
    for k in range(3):
        if A[k][k] < 0:
            return None
        if A[k][k] == 0:
            if any(A[k][j] for j in range(k+1,3)):
                return None
            continue
        weight = A[k][k]
        vec = [Q(0)]*3
        vec[k] = Q(1)
        for j in range(k+1,3):
            vec[j] = A[k][j]/weight
        for i in range(k,3):
            for j in range(k,3):
                A[i][j] -= weight*vec[i]*vec[j]
        squares.append({'weight':str(weight),'terms':[{'c':str(v),'e':list(e)} for v,e in zip(vec,[(0,0),(1,0),(0,1)]) if v]})
    return {'kind':'sos','squares':squares}


def polynomial_search(claim):
    p = poly(claim)
    bounds = [tuple(map(Q,b)) for b in claim['domain']]
    start = tuple(map(Q,claim['deceptive']))
    axes = [rationals(claim['search_height'],*b) for b in bounds]
    points = list(product(*axes))
    task_points = sorted(set(points)|{start})
    labels = [evaluate(p,pt) >= 0 for pt in task_points]
    structure = strip_structure(p)
    scalar = coordinate_depth(task_points, labels)
    depth = int(len(set(labels)) > 1) if structure['kind'] == 'affine_square' else scalar
    rd = reader('rational_grid',depth,scalar,'strip_enclosure' if structure['kind']=='affine_square' else 'coordinate_reads')
    neg = [(pt,height(pt),-evaluate(p,pt),depth,pt) for pt in points if evaluate(p,pt) < 0]
    M = [max(abs(lo),abs(hi)) for lo,hi in bounds]
    L = Q(0)
    for (i,j),c in p.items():
        if i:
            L += abs(c)*i*M[0]**(i-1)*M[1]**j
        if j:
            L += abs(c)*j*M[0]**i*M[1]**(j-1)
    front = []
    for (size,delta,d), key, pt in pareto(neg):
        slack = min(min(x-lo,hi-x) for x,(lo,hi) in zip(pt,bounds))
        r = min(Q(1),slack/2,delta/(2*(L+1)))
        q = restrict(p,start,pt)
        roots = roots_on_unit(q)
        front.append(dict(witness=list(map(str,pt)),quality=dict(simplicity=size,margin=str(delta),depth=d),
            basin=dict(radius=str(r),lipschitz=str(L),guaranteed_margin=str(delta-L*r)),
            path=dict(start=list(map(str,start)),end=list(map(str,pt)),q=list(map(str,q)),roots=roots,threshold=first_negative_threshold(q,roots)),
            structure=structure,reader=rd))
    proof = sos_proof(p) if not front else None
    return dict(candidates=len(points),negative=len(neg)), front, proof


def coloring(n, edges, deleted=None):
    adj = [[] for _ in range(n)]
    for u,v in edges:
        if u != deleted and v != deleted:
            adj[u].append(v)
            adj[v].append(u)
    colors = [None]*n
    for start in range(n):
        if start == deleted or colors[start] is not None:
            continue
        colors[start] = 0
        queue = [start]
        for v in queue:
            for w in adj[v]:
                if colors[w] is None:
                    colors[w] = 1-colors[v]
                    queue.append(w)
                elif colors[w] == colors[v]:
                    return None
    return colors


def mono_min(n, edges):
    return min(sum(((mask>>u)&1)==((mask>>v)&1) for u,v in edges) for mask in range(1<<n))


def odd_cycle(n, edges):
    es = set(edges)
    for length in range(3,n+1,2):
        for vertices in combinations(range(n),length):
            a = vertices[0]
            for rest in permutations(vertices[1:]):
                if rest[0] > rest[-1]:
                    continue
                seq = (a,)+rest
                if all(tuple(sorted((u,v))) in es for u,v in zip(seq,seq[1:]+seq[:1])):
                    return list(seq)
    return None


def graph_search(claim):
    N,K = claim['max_vertices'],claim['max_degree']
    stats = dict(graphs=0,eligible=0,false_graphs=0,critical=0)
    candidates = []
    for n in range(N+1):
        universe = list(combinations(range(n),2))
        for mask in range(1<<len(universe)):
            stats['graphs'] += 1
            edges = [e for i,e in enumerate(universe) if mask>>i&1]
            degree = [0]*n
            for u,v in edges:
                degree[u]+=1; degree[v]+=1
            if any(d>K for d in degree):
                continue
            stats['eligible'] += 1
            if coloring(n,edges) is not None:
                continue
            stats['false_graphs'] += 1
            if any(coloring(n,[e for e in edges if e!=removed]) is None for removed in edges):
                continue
            if any(coloring(n,edges,v) is None for v in range(n)):
                continue
            stats['critical'] += 1
            candidates.append(((n,mask),n,Q(mono_min(n,edges)),1,(n,edges)))
    front = []
    for (size,margin,depth), key, (n,edges) in pareto(candidates):
        add = edges[-1]
        before = [e for e in edges if e != add]
        front.append(dict(witness=dict(n=n,edges=[list(e) for e in edges],cycle=odd_cycle(n,edges)),
            quality=dict(simplicity=size,margin=str(margin),depth=depth),
            basin=dict(metric='edge_edit',radius='1'),
            path=dict(kind='edge_add',start_edges=[list(e) for e in before],end_edges=[list(e) for e in edges],added_edge=list(add),threshold=dict(kind='step',index=1)),
            structure=dict(kind='critical_odd_cycle',
                edge_deletions=[dict(edge=list(e),colors=coloring(n,[a for a in edges if a!=e])) for e in edges],
                vertex_deletions=[dict(vertex=v,colors=coloring(n,edges,v)) for v in range(n)]),
            reader=reader('cycle_edge_subsets',1,len(edges),'double_cover_connectivity')))
    proof = {'kind':'max_degree_one'} if K<=1 else None
    return stats,front,proof


def solve_linear(A,b):
    """Unique solution of a possibly overdetermined system, else None."""
    if not A:
        return None
    m,n = len(A),len(A[0])
    R = [[Q(v) for v in row]+[Q(rhs)] for row,rhs in zip(A,b)]
    row = 0
    pivots = []
    for col in range(n):
        pivot = next((i for i in range(row,m) if R[i][col]),None)
        if pivot is None:
            continue
        R[row],R[pivot] = R[pivot],R[row]
        f = R[row][col]
        R[row] = [v/f for v in R[row]]
        for i in range(m):
            if i!=row and R[i][col]:
                f = R[i][col]
                R[i] = [v-f*w for v,w in zip(R[i],R[row])]
        pivots.append(col)
        row+=1
    if any(all(not v for v in r[:n]) and r[n] for r in R) or len(pivots)<n:
        return None
    out = [Q(0)]*n
    for i,col in enumerate(pivots):
        out[col]=R[i][n]
    return out


def polygon_rows(claim):
    M=Q(claim['bound'])
    box=[(Q(1),Q(0),M,Q(0)),(Q(-1),Q(0),M,Q(0)),(Q(0),Q(1),M,Q(0)),(Q(0),Q(-1),M,Q(0))]
    return [[tuple(map(Q,row)) for row in group]+box for group in claim['polygons']]


def feasible_point(rows,u):
    feasible=[]
    for r,s in combinations(rows,2):
        p=solve_linear([[r[0],r[1]],[s[0],s[1]]],[r[2]+r[3]*u,s[2]+s[3]*u])
        if p is not None and all(a*p[0]+b*p[1]<=c+d*u for a,b,c,d in rows):
            feasible.append(tuple(p))
    return min(feasible) if feasible else None


def strict_point(rows,u):
    constraints=[((a,b,Q(1)),c+d*u) for a,b,c,d in rows]+[((Q(0),Q(0),Q(-1)),Q(0))]
    feasible=[]
    for triple in combinations(constraints,3):
        p=solve_linear([r for r,b in triple],[b for r,b in triple])
        if p is not None and all(sum(a*x for a,x in zip(row,p))<=b for row,b in constraints):
            feasible.append(p)
    if not feasible:
        return None
    x,y,e=min(feasible,key=lambda p:(-p[2],p[0],p[1]))
    return ((x,y),e) if e>0 else None


def pair_certificates(groups,u):
    out=[]
    for i,j in combinations(range(3),2):
        got=strict_point(groups[i]+groups[j],u)
        if got is None:
            return None
        pt,slack=got
        out.append(dict(indices=[i,j],point=list(map(str,pt)),slack=str(slack)))
    return out


def farkas_circuits(rows):
    found=set()
    for size in (1,2,3):
        for support in combinations(range(len(rows)),size):
            A=[[rows[i][0] for i in support],[rows[i][1] for i in support],[Q(1)]*size]
            v=solve_linear(A,[Q(0),Q(0),Q(1)])
            if v is not None and all(x>=0 for x in v):
                full=[Q(0)]*len(rows)
                for i,x in zip(support,v):
                    full[i]=x
                found.add(tuple(full))
    return sorted(found)


def weighted_rhs(rows,lam,u):
    return sum((w*(c+d*u) for w,(a,b,c,d) in zip(lam,rows)),Q(0))


def polygon_search(claim):
    groups=polygon_rows(claim)
    rows=sum(groups,[])
    lo,hi=map(Q,claim['parameter'])
    start=Q(claim['deceptive'])
    values=rationals(claim['search_height'],lo,hi)
    circuits=farkas_circuits(rows)
    start_pairs=pair_certificates(groups,start)
    start_common=feasible_point(rows,start)
    cache={}
    stats=dict(candidates=len(values),pairwise_strict=0,negative=0)
    for u in sorted(set(values)|{start}):
        pairs=pair_certificates(groups,u)
        if pairs is None:
            cache[u]=(None,None,None)
            continue
        lam=min(circuits,key=lambda w:(weighted_rhs(rows,w,u),w))
        gap=-weighted_rhs(rows,lam,u)
        cache[u]=(pairs,lam,gap)
        if u in values:
            stats['pairwise_strict']+=1
            if gap>0:
                stats['negative']+=1
    labels=[gap<=0 for pairs,lam,gap in cache.values() if pairs is not None]
    depth=int(len(set(labels))>1)
    items=[(u,height([u]),gap,depth,(u,pairs,lam,gap)) for u,(pairs,lam,gap) in cache.items() if u in values and pairs is not None and gap>0]
    front=[]
    for (size,gap,d),key,(u,pairs,lam,gap) in pareto(items):
        rhs0=weighted_rhs(rows,lam,start)
        rhs1=-gap
        path_choices=[]
        for candidate in circuits:
            left=weighted_rhs(rows,candidate,start)
            right=weighted_rhs(rows,candidate,u)
            if right<0:
                path_choices.append((left/(left-right),right,candidate,left))
        threshold,path_rhs1,path_lam,path_rhs0=min(path_choices)
        at_boundary=start+(u-start)*threshold
        boundary=feasible_point(rows,at_boundary)
        require(boundary is not None,'earliest circuit must admit a feasible boundary point')
        ps=min(u-lo,hi-u)
        ms=min(Q(p['slack']) for p in pairs)
        slope=sum((w*row[3] for w,row in zip(lam,rows)),Q(0))
        D=max(abs(row[3]) for row in rows)
        r=min(Q(1),ps/2,ms/(2*(D+1)),gap/(2*(abs(slope)+1)))
        front.append(dict(witness=dict(parameter=str(u),pairs=pairs),
            quality=dict(simplicity=size,margin=str(gap),depth=d),
            basin=dict(radius=str(r),parameter_slack=str(ps),pair_slack=str(ms),rhs_slope=str(slope),max_rhs_slope=str(D),guaranteed_pairwise=str(ms-D*r),guaranteed_gap=str(gap-abs(slope)*r)),
            path=dict(kind='affine_parameter',start=str(start),end=str(u),threshold=dict(kind='rational',value=str(threshold)),boundary_point=list(map(str,boundary)),start_common=list(map(str,start_common)),start_pairs=start_pairs,end_pairs=pairs,multipliers=list(map(str,path_lam)),rhs_start=str(path_rhs0),rhs_end=str(path_rhs1)),
            structure=dict(multipliers=list(map(str,lam)),normal_sum=['0','0'],rhs_start=str(rhs0),rhs_end=str(rhs1)),
            reader=reader('parameter_grid',d,d,'halfplane_separation')))
    proof=None
    if not front:
        a,b=feasible_point(rows,lo),feasible_point(rows,hi)
        if a is not None and b is not None:
            proof=dict(kind='parameter_endpoints_common',points=[list(map(str,a)),list(map(str,b))])
    return stats,front,proof


def synthesize(claim):
    validate(claim)
    search,front,proof={'polynomial':polynomial_search,'graph':graph_search,'polygons':polygon_search}[claim['kind']](claim)
    status='refuted' if front else ('proved' if proof is not None else 'bounded_unknown')
    return dict(schema='q74-result-v1',claim=claim,claim_sha256=digest(claim),status=status,search=search,front=front,selected=0 if front else None,proof=proof)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('claim')
    parser.add_argument('result')
    args=parser.parse_args()
    result=synthesize(read_json(args.claim))
    Path(args.result).parent.mkdir(parents=True,exist_ok=True)
    Path(args.result).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(dict(status=result['status'],front_size=len(result['front']),search=result['search'])))


if __name__=='__main__':
    try:
        main()
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError) as e:
        print(json.dumps({'error':str(e)}),file=sys.stderr)
        sys.exit(1)
