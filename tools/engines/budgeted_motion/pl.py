#!/usr/bin/env python3
"""Exact compiler/query engine and independent certificate checker for affine 1-complexes.

Input graph_segments are rational line segments in coordinates (q_1,...,q_n,f,g).
They are a quantifier-free semialgebraic syntax macro; see formula_text().
No adjacency, route, milestone, or budget activation is input.
"""
from __future__ import annotations
import ast
from collections import deque
import sympy as S

X = S.Symbol('x')
_SIGN_COUNT = 0
_AFFINE_SCALARS = 0

class Unsupported(ValueError):
    pass


def _ast_exact(node):
    if isinstance(node, ast.Expression):
        return _ast_exact(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, int) and not isinstance(node.value, bool):
        return S.Integer(node.value)
    if isinstance(node, ast.Name) and node.id == 'x':
        return X
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        a = _ast_exact(node.operand)
        return a if isinstance(node.op, ast.UAdd) else -a
    if isinstance(node, ast.BinOp):
        a, b = _ast_exact(node.left), _ast_exact(node.right)
        if isinstance(node.op, ast.Add): return a + b
        if isinstance(node.op, ast.Sub): return a - b
        if isinstance(node.op, ast.Mult): return a * b
        if isinstance(node.op, ast.Div):
            if b == 0: raise ValueError('division by zero')
            return a / b
        if isinstance(node.op, ast.Pow) and b.is_Rational:
            return a ** b
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
        if node.func.id == 'sqrt' and len(node.args) == 1:
            return S.sqrt(_ast_exact(node.args[0]))
        if node.func.id == 'CRootOf' and len(node.args) == 2:
            p, k = _ast_exact(node.args[0]), _ast_exact(node.args[1])
            if p.free_symbols - {X} or not k.is_Integer:
                raise ValueError('invalid root expression')
            return S.CRootOf(S.Poly(p, X, domain=S.QQ), int(k))
    raise ValueError('use exact arithmetic, rational powers, sqrt or CRootOf')


def num(value):
    """Exact rational or real-algebraic input. No float or arbitrary evaluation."""
    if isinstance(value, S.Expr):
        a = value
    elif isinstance(value, int) and not isinstance(value, bool):
        a = S.Integer(value)
    elif isinstance(value, str):
        a = _ast_exact(ast.parse(value, mode='eval'))
    elif isinstance(value, dict) and set(value) == {'polynomial', 'isolating_interval'}:
        coeff = list(map(num, value['polynomial']))
        if not coeff or any(c.is_Rational is not True for c in coeff):
            raise ValueError('polynomial coefficients must be exact rationals')
        p = S.Poly(sum(c * X**i for i, c in enumerate(coeff)), X, domain=S.QQ)
        lo, hi = map(num, value['isolating_interval'])
        if not lo.is_Rational or not hi.is_Rational or not lt(lo, hi):
            raise ValueError('root isolation endpoints must be ordered rationals')
        if p.degree() < 1 or p.eval(lo) == 0 or p.eval(hi) == 0:
            raise ValueError('use a nonconstant polynomial with nonroot interval endpoints')
        # real_roots is exact, and strict interval isolation is checked independently.
        candidates = [r for r in S.real_roots(p) if lt(lo, r) and lt(r, hi)]
        unique = []
        for r in candidates:
            if not any(eq(r, z) for z in unique): unique.append(r)
        if len(unique) != 1: raise ValueError('interval does not isolate exactly one real root')
        a = unique[0]
    else:
        raise ValueError('number must be integer, exact expression or isolated algebraic root')
    a = S.simplify(a)
    if a.free_symbols or a.is_real is not True or a.is_algebraic is not True:
        raise ValueError('number must be a finite real algebraic number')
    return a


def sg(a):
    global _SIGN_COUNT
    _SIGN_COUNT += 1
    a = S.simplify(a)
    if a == 0: return 0
    if a.is_positive is True: return 1
    if a.is_negative is True: return -1
    b = S.polys.numberfields.to_number_field(a)
    e = b.as_expr()
    if e == 0 or e.is_zero is True: return 0
    if bool(e > 0): return 1
    if bool(e < 0): return -1
    raise ArithmeticError('could not determine exact algebraic sign')


def eq(a, b): return sg(a-b) == 0

def lt(a, b): return sg(a-b) < 0

def le(a, b): return sg(a-b) <= 0

def simp(a): return S.simplify(a)

def enc(a): return str(simp(a))

def point(v): return tuple(num(x) for x in v)

def pencode(v): return [enc(x) for x in v]

def same(a, b): return len(a) == len(b) and all(eq(x, y) for x, y in zip(a,b))

def at(a, b, u):
    global _AFFINE_SCALARS
    _AFFINE_SCALARS += len(a)
    return tuple(simp(x + u*(y-x)) for x,y in zip(a,b))

def rational_point(v):
    v = point(v)
    if any(x.is_Rational is not True for x in v):
        raise Unsupported('this source grammar requires rational segment coefficients')
    return v


def parameter(q, a, b):
    """Parameter of q on the closed projected segment a--b, or None."""
    for i in range(len(q)):
        if not eq(a[i], b[i]):
            u = simp((q[i]-a[i])/(b[i]-a[i]))
            if le(0,u) and le(u,1) and same(q,at(a,b,u)):
                return u
            return None
    return S.Integer(0) if same(q,a) else None


def intersection_parameters(a, b, c, d):
    """Finite endpoint list describing an empty, point, or overlap intersection.

    Returns pairs (u,v). An overlap returns its two parameter endpoints.
    This uses exact two-variable Gaussian elimination; no numerical solver.
    """
    da = tuple(y-x for x,y in zip(a,b)); db = tuple(y-x for x,y in zip(c,d))
    ia = next((i for i,z in enumerate(da) if not eq(z,0)), None)
    ib = next((i for i,z in enumerate(db) if not eq(z,0)), None)
    if ia is None:
        v = parameter(a,c,d)
        return [(S.Integer(0),v)] if v is not None else []
    if ib is None:
        u = parameter(c,a,b)
        return [(u,S.Integer(0))] if u is not None else []
    for i in range(len(a)):
        for j in range(i+1,len(a)):
            det = da[j]*db[i]-da[i]*db[j]
            if not eq(det,0):
                wi,wj=c[i]-a[i],c[j]-a[j]
                u = simp((-wi*db[j]+wj*db[i])/det)
                v = simp((da[i]*wj-da[j]*wi)/det)
                if le(0,u) and le(u,1) and le(0,v) and le(v,1) and same(at(a,b,u),at(c,d,v)):
                    return [(u,v)]
                return []
    # Directions parallel. Check collinearity and then intersect parameter intervals.
    uc=simp((c[ia]-a[ia])/da[ia]); ud=simp((d[ia]-a[ia])/da[ia])
    if not same(at(a,b,uc),c) or not same(at(a,b,ud),d): return []
    low, high = (uc,ud) if le(uc,ud) else (ud,uc)
    l = low if le(0,low) else S.Integer(0)
    h = high if le(high,1) else S.Integer(1)
    if lt(h,l): return []
    vs = []
    for u in [l] if eq(l,h) else [l,h]:
        q=at(a,b,u); v=simp((q[ib]-c[ib])/db[ib])
        vs.append((u,v))
    return vs


def clip(a,b,s,t):
    lo,hi=S.Integer(0),S.Integer(1)
    for j,bound in ((-2,s),(-1,t)):
        delta=b[j]-a[j]
        if eq(delta,0):
            if lt(bound,a[j]): return None
        elif sg(delta)>0:
            hi0=simp((bound-a[j])/delta)
            if lt(hi0,hi): hi=hi0
        else:
            lo0=simp((bound-a[j])/delta)
            if lt(lo,lo0): lo=lo0
    return None if lt(hi,lo) else (lo,hi)


def source_data(source):
    if source.get('format') not in ('rational-affine-reading-graph-v1','algebraic-affine-reading-graph-v1'):
        raise Unsupported('unsupported source format; expected rational/algebraic-affine-reading-graph-v1')
    fields = {'format', 'dimension', 'graph_segments', 'selected_settings', 'description'}
    if set(source) - fields:
        raise Unsupported('Unrecognized affine source fields: ' + str(sorted(set(source) - fields)))
    n=source['dimension']
    if type(n) is not int or n<1: raise ValueError('invalid dimension')
    seg=[]
    for entry in source['graph_segments']:
        if len(entry)!=2: raise ValueError('segment requires two endpoints')
        a,b=map(rational_point if source['format']=='rational-affine-reading-graph-v1' else point,entry)
        if len(a)!=n+2 or len(b)!=n+2: raise ValueError('dimension mismatch')
        if same(a[:n],b[:n]) and not same(a,b):
            raise ValueError('reading graph is not a function at a point segment')
        seg.append((a,b))
    marks={name:point(q) for name,q in source['selected_settings'].items()}
    if any(len(q)!=n for q in marks.values()): raise ValueError('mark dimension mismatch')
    return n,seg,marks


def compile_source(source):
    n,seg,marks=source_data(source)
    split=[{S.Integer(0),S.Integer(1)} for _ in seg]
    intersections=0
    for i,(a,b) in enumerate(seg):
        for j in range(i):
            c,d=seg[j]
            for u,v in intersection_parameters(a[:n],b[:n],c[:n],d[:n]):
                if not same(at(a,b,u)[n:],at(c,d,v)[n:]):
                    raise ValueError(f'non-single-valued readings at source segments {i},{j}')
                split[i].add(u);split[j].add(v);intersections+=1
    mark_lift={}
    for name,q in marks.items():
        for i,(a,b) in enumerate(seg):
            u=parameter(q,a[:n],b[:n])
            if u is not None:
                split[i].add(u);z=at(a,b,u)
                if name in mark_lift and not same(mark_lift[name],z):
                    raise ValueError('inconsistent readings at mark')
                mark_lift[name]=z
        if name not in mark_lift: raise ValueError(f'selected setting {name} is not feasible')
    vertices=[]; index={}; edges=[]; edge_index={}
    def vid(p):
        # All preprocessing values are rational except optional algebraic marked points.
        key=tuple(enc(x) for x in p)
        if key not in index:
            if any(z.is_Rational is not True for z in p):
                for j,old in enumerate(vertices):
                    if same(p,point(old)):
                        index[key]=j
                        return j
            index[key]=len(vertices);vertices.append(pencode(p))
        return index[key]
    from functools import cmp_to_key
    for i,(a,b) in enumerate(seg):
        ts=sorted(split[i],key=cmp_to_key(lambda u,v:sg(u-v)))
        for u in ts:vid(at(a,b,u))
        for u,v in zip(ts,ts[1:]):
            aa,bb=vid(at(a,b,u)),vid(at(a,b,v))
            if aa==bb:continue
            key=tuple(sorted((aa,bb)))
            if key not in edge_index:
                edge_index[key]=len(edges)
                edges.append({'ends':[aa,bb],'raw_segments':[i]})
            else:
                edges[edge_index[key]]['raw_segments'].append(i)
    return {'format':'exact-affine-complex-design-v1','dimension':n,
            'vertices':vertices,'edges':edges,
            'marks':{k:vid(z) for k,z in mark_lift.items()},
            'raw_segments':[[pencode(a),pencode(b)] for a,b in seg],
            'costs':{'raw_segments':len(seg),'selected_settings':len(marks),
                     'pair_intersection_tests':len(seg)*(len(seg)-1)//2,
                     'nonempty_intersection_endpoint_records':intersections,
                     'vertices':len(vertices),'edges':len(edges)}}


def query(design, source_name, target_name, s, t):
    global _SIGN_COUNT, _AFFINE_SCALARS
    _SIGN_COUNT = 0
    _AFFINE_SCALARS = 0
    if design.get('format')!='exact-affine-complex-design-v1':raise ValueError('invalid design')
    s,t=num(s),num(t);n=design['dimension'];vs=list(map(point,design['vertices']))
    base={'format':'affine-move-certificate-v1','source':source_name,'target':target_name,
          'limits':[enc(s),enc(t)]}
    for name in (source_name,target_name):
        p=vs[design['marks'][name]]
        if lt(s,p[-2]) or lt(t,p[-1]):
            return {**base,'status':'endpoint-violation','endpoint':name,
                    'readings':pencode(p[-2:]),
                    'violated':[j for j,b in enumerate((s,t)) if lt(b,p[n+j])],
                    'query_cost':{'exact_sign_tests':_SIGN_COUNT,'affine_coordinate_evaluations':_AFFINE_SCALARS,'model_reads':0,'fresh_planning_solver_calls':0}}
    # Retain exact clipped intervals, including legal interiors with illegal endpoints.
    qv=[]; qi={}; adj=[];parts=[]
    def node(p):
        key=tuple(enc(x) for x in p)
        if key not in qi:
            if any(z.is_Rational is not True for z in p):
                for j,old in enumerate(qv):
                    if same(p,old):
                        qi[key]=j
                        return j
            qi[key]=len(qv);qv.append(p);adj.append([])
        return qi[key]
    for ei,e in enumerate(design['edges']):
        a,b=(vs[k] for k in e['ends']);iv=clip(a,b,s,t)
        if iv is None:continue
        lo,hi=iv;u,v=node(at(a,b,lo)),node(at(a,b,hi));k=len(parts)
        parts.append({'u':u,'v':v,'edge':ei,'raw':e['raw_segments'][0]})
        adj[u].append((v,k));adj[v].append((u,k))
    # Isolated source points are retained even when no positive-dimensional edge meets them.
    for p in vs:
        if le(p[-2],s) and le(p[-1],t):node(p)
    start=node(vs[design['marks'][source_name]]);goal=node(vs[design['marks'][target_name]])
    prev={start:None};todo=deque([start])
    while todo:
        u=todo.popleft()
        for v,k in adj[u]:
            if v not in prev:prev[v]=(u,k);todo.append(v)
    cost={'model_reads':0,'fresh_planning_solver_calls':0,'clipped_design_edges':len(design['edges']),
          'retained_legal_intervals':len(parts),'visited_nodes':len(prev),
          'arithmetic':'exact real-algebraic signs and affine arithmetic; root isolation charged within algebraic work',
          'exact_sign_tests':_SIGN_COUNT,'affine_coordinate_evaluations':_AFFINE_SCALARS}
    if goal in prev:
        ns=[goal];raw=[];u=goal
        while prev[u] is not None:
            v,k=prev[u];raw.append(parts[k]['raw']);ns.append(v);u=v
        ns.reverse();raw.reverse()
        return {**base,'status':'path','points':[pencode(qv[i][:n]) for i in ns],
                'raw_segments':raw,'query_cost':cost}
    # Every raw clipped affine segment is connected and has one constant side label.
    sides=[]
    for i,entry in enumerate(design['raw_segments']):
        a,b=map(point,entry);iv=clip(a,b,s,t)
        if iv is None:sides.append({'segment':i,'interval':None});continue
        lo,hi=iv;w=at(a,b,lo);wkey=tuple(enc(x) for x in w)
        # A clipped raw endpoint may be an original subdivision point or query clipping point.
        if wkey not in qi:
            matches=[j for j,z in enumerate(qv) if same(w,z)]
            if not matches:raise AssertionError('raw clipped endpoint missing from compiled complex')
            qi[wkey]=matches[0]
        sides.append({'segment':i,'interval':[enc(lo),enc(hi)],
                      'side':'A' if qi[wkey] in prev else 'B'})
    cost['exact_sign_tests']=_SIGN_COUNT;cost['affine_coordinate_evaluations']=_AFFINE_SCALARS
    return {**base,'status':'separation','segments':sides,'query_cost':cost}


def _check_clip(a,b,s,t):
    """Independent interval clipping implementation for certificate coverage."""
    candidates=[S.Integer(0),S.Integer(1)]
    for j,limit in ((-2,s),(-1,t)):
        if not eq(a[j],b[j]):
            u=simp((limit-a[j])/(b[j]-a[j]))
            if le(0,u) and le(u,1):candidates.append(u)
    from functools import cmp_to_key
    candidates.sort(key=cmp_to_key(lambda u,v:sg(u-v)))
    legal=lambda u:le(at(a,b,u)[-2],s) and le(at(a,b,u)[-1],t)
    eligible=[u for u in candidates if legal(u)]
    if not eligible:return None
    return eligible[0],eligible[-1]


def check_certificate(source,cert):
    """Independent source-level proof checker. Does not compile or query a design.

    Positive proofs use affine convexity. Negative proofs partition every raw legal
    segment, then check all cross-side intersections are empty. Thus their unions
    are disjoint compact sets whose union is the complete legal sublevel set.
    """
    n,seg,marks=source_data(source)
    for i,(a,b) in enumerate(seg):
        for c,d in seg[:i]:
            for u,v in intersection_parameters(a[:n],b[:n],c[:n],d[:n]):
                if not same(at(a,b,u)[n:],at(c,d,v)[n:]):
                    raise ValueError('source readings are not single-valued')
    s,t=map(num,cert['limits']);p,q=(marks[cert[z]] for z in ('source','target'))
    def read(z):
        vals=[]
        for a,b in seg:
            u=parameter(z,a[:n],b[:n])
            if u is not None:vals.append(at(a,b,u)[n:])
        if not vals:raise ValueError('mark is not feasible')
        if any(not same(vals[0],v) for v in vals[1:]):raise ValueError('not a reading function')
        return vals[0]
    readings = {name: read(z) for name, z in marks.items()}
    fp, fq = (readings[cert[key]] for key in ('source', 'target'))
    legal=lambda v:le(v[0],s) and le(v[1],t)
    status=cert['status']
    if status=='endpoint-violation':
        z=marks[cert['endpoint']]
        if cert['endpoint'] not in (cert['source'],cert['target']):raise ValueError('wrong endpoint')
        value=read(z)
        if legal(value) or not same(value,point(cert['readings'])):raise ValueError('false violation')
        actual=[j for j,bound in enumerate((s,t)) if lt(bound,value[j])]
        if actual!=cert['violated']:raise ValueError('incorrect violated coordinates')
        return True
    if not legal(fp) or not legal(fq):raise ValueError('route endpoints violate limits')
    if status=='path':
        ps=list(map(point,cert['points']));rs=cert['raw_segments']
        if not ps or len(rs)+1!=len(ps) or not same(ps[0],p) or not same(ps[-1],q):
            raise ValueError('path endpoints or lengths incorrect')
        for u,v,i in zip(ps,ps[1:],rs):
            if type(i) is not int or not 0<=i<len(seg):raise ValueError('invalid segment index')
            a,b=seg[i]
            alpha,beta=parameter(u,a[:n],b[:n]),parameter(v,a[:n],b[:n])
            if alpha is None or beta is None:raise ValueError('path leg leaves source segment')
            if not legal(at(a,b,alpha)[n:]) or not legal(at(a,b,beta)[n:]):
                raise ValueError('path exceeds limits')
        # A zero-leg path is legal because the selected point's readings were checked.
        return True
    if status!='separation':raise ValueError('unknown certificate type')
    entries=cert['segments']
    if len(entries)!=len(seg):raise ValueError('incomplete source coverage')
    clipped=[]
    for i,((a,b),entry) in enumerate(zip(seg,entries)):
        if entry.get('segment')!=i:raise ValueError('invalid source partition indexing')
        actual=_check_clip(a,b,s,t);claimed=entry.get('interval')
        if actual is None:
            if claimed is not None:raise ValueError('nonempty certificate for empty interval')
            continue
        if claimed is None or not same(actual,point(claimed)):raise ValueError('incorrect clipping')
        if entry.get('side') not in ('A','B'):raise ValueError('invalid side')
        lo,hi=actual;clipped.append((at(a,b,lo)[:n],at(a,b,hi)[:n],entry['side']))
    for i,(a,b,side) in enumerate(clipped):
        for c,d,other in clipped[:i]:
            if side!=other and intersection_parameters(a,b,c,d):
                raise ValueError('opposite separation sides intersect')
    def side_of(z):
        labels={side for a,b,side in clipped if parameter(z,a,b) is not None}
        if len(labels)!=1:raise ValueError('endpoint absent or multiply labeled')
        return next(iter(labels))
    if side_of(p)!='A' or side_of(q)!='B':raise ValueError('separation does not separate endpoints')
    return True


def formula_text(source):
    """Literal quantifier-free formulas from the segment syntax, for inspection."""
    n,seg,marks=source_data(source);q=S.symbols('q0:'+str(n));f,g=S.symbols('f g')
    symbols=tuple(q)+(f,g)
    disj=[]
    for a,b in seg:
        k=next((i for i in range(n) if not eq(a[i],b[i])),None)
        if k is None:
            atoms=[f'{symbols[j]} = {enc(a[j])}' for j in range(n+2)]
        else:
            delta=b[k]-a[k]
            u=(q[k]-a[k])/delta
            atoms=[f'{S.expand(symbols[j]-a[j]-u*(b[j]-a[j]))} = 0'
                   for j in range(n+2) if j!=k]
            atoms += [f'{S.expand(u)} >= 0',f'{S.expand(1-u)} >= 0']
        disj.append('('+' AND '.join(atoms)+')')
    return ' OR\n'.join(disj)+'\n'
