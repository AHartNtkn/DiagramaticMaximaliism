#!/usr/bin/env python3
"""Compile rational polynomial clauses into exact local transfers.

Supported native class: unit-arm patches and affine patches over a positive
quadratic constant.  Patch types, attachments, branches and budgets are inferred.
The equations, inequalities, reading expressions and marked points are inputs.
"""
from __future__ import annotations
import ast
from collections import deque
import sympy as S
import pl

NAMES = ('z','w','a','b','c','d','k')
V = S.symbols(' '.join(NAMES), real=True)
ENV = dict(zip(NAMES,V))
K = V[-1]
ROOT = S.sqrt(3)
T = S.Symbol('_parameter', real=True)

class Unsupported(ValueError): pass

def expr(text):
    def rec(n):
        if isinstance(n,ast.Expression): return rec(n.body)
        if isinstance(n,ast.Constant) and type(n.value) is int: return S.Integer(n.value)
        if isinstance(n,ast.Name) and n.id in ENV: return ENV[n.id]
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)):
            x=rec(n.operand);return x if isinstance(n.op,ast.UAdd) else -x
        if isinstance(n,ast.BinOp):
            x,y=rec(n.left),rec(n.right)
            if isinstance(n.op,ast.Add):return x+y
            if isinstance(n.op,ast.Sub):return x-y
            if isinstance(n.op,ast.Mult):return x*y
            if isinstance(n.op,ast.Div) and y.is_Rational and y!=0:return x/y
            if isinstance(n.op,ast.Pow) and y.is_Integer and 0<=y<=8:return x**y
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='abs' and len(n.args)==1 and not n.keywords:
            return S.Abs(rec(n.args[0]))
        raise Unsupported('native expressions require rational polynomial arithmetic and abs')
    return rec(ast.parse(str(text),mode='eval'))

def pkey(p):return tuple(pl.enc(x) for x in p)
def encoded(p):return pl.pencode(p)
def polynomial(e):return S.Poly(e,*V,domain=S.QQ)
def normpoly(e):
    p=polynomial(S.expand(e))
    return S.expand(p.monic().as_expr()) if p else S.Integer(0)

def parse_source(source):
    """Normalize source clauses, rejecting every unproved recognition step."""
    if source.get('format')!='rational-polynomial-patches-v1' or tuple(source.get('variables',[]))!=NAMES:
        raise Unsupported('expected rational polynomial patches in z,w,a,b,c,d,k')
    if set(source) - {'format', 'variables', 'clauses', 'marks', 'description'}:
        raise Unsupported('Unrecognized hybrid source fields')
    patches=[]
    for ci,cl in enumerate(source['clauses']):
        if set(cl) != {'equations', 'nonnegative', 'readings'}:
            raise Unsupported('A patch must give exactly its equations, nonnegative bounds and readings')
        eqs=[expr(e) for e in cl['equations']]
        ges=[expr(e) for e in cl['nonnegative']]
        readings=[expr(e) for e in cl['readings']]
        if len(readings)!=2:raise Unsupported('two readings required')
        for e in eqs+ges:polynomial(e)
        for r in readings:
            polynomial(r.replace(S.Abs,lambda u:u))
        if normpoly(K*K-3) not in [normpoly(e) for e in eqs] or K not in ges:
            raise Unsupported('each patch must state k*k=3 and k>=0')
        eqs=[S.expand(e.subs(K,ROOT)) for e in eqs if normpoly(e)!=normpoly(K*K-3)]
        ges=[S.expand(e.subs(K,ROOT)) for e in ges if e!=K]
        reads=[S.simplify(e.subs(K,ROOT)) for e in readings]
        circles=[V[2]**2+V[3]**2-1,V[4]**2+V[5]**2-1]
        arm_indices=[]
        for c in circles:
            hit=[i for i,e in enumerate(eqs) if S.expand(e-c)==0 or S.expand(e+c)==0]
            if hit:arm_indices.append(hit[0])
        if len(arm_indices)==2:
            other=[e for i,e in enumerate(eqs) if i not in arm_indices]
            if any(e.free_symbols-{V[0],V[1]} for e in other) or ges:
                raise Unsupported('arm patch requires only two fixed layout coordinates')
            sol=S.linsolve(other,(V[0],V[1]))
            if len(sol)!=1:raise Unsupported('arm layout is not a point')
            layout=tuple(next(iter(sol)))
            if any(e.free_symbols for e in layout):raise Unsupported('arm layout not fixed')
            import arm
            local={'variables':['a','b','c','d'],
                   'equations':['a*a+b*b-1','c*c+d*d-1'],
                   'readings':[str(r).replace('Abs','abs') for r in reads],
                   'marks':{}}
            # Local recognizer derives lengths/scales from the reading polynomials.
            ad=arm.compile_source(local)
            if list(map(pl.num,ad['lengths'])) != [S.Integer(1),S.Integer(1)]:
                raise Unsupported('hybrid grammar currently requires two unit links')
            alpha,beta=map(pl.num,ad['scales'])
            wanted=(alpha*S.Abs(V[2]+V[4]-1),beta*S.Abs(V[3]+V[5]))
            if any(S.simplify(r-e)!=0 for r,e in zip(reads,wanted)):
                raise Unsupported('hybrid arm readings must use the direct a+c,b+d tool coordinates')
            patches.append({'kind':'arm','clause':ci,'layout':layout,'source':local,
                            'local_design':ad,'reads':reads})
            continue
        if arm_indices:raise Unsupported('incomplete unit-arm law')
        try:
            if any(S.Poly(e,*V[:-1]).total_degree()>1 for e in eqs):raise Unsupported('nonlinear patch outside arm grammar')
            sol=S.linsolve(eqs,V[:-1])
        except S.PolynomialError as e:raise Unsupported(str(e)) from e
        if len(sol)!=1:raise Unsupported('affine patch equations inconsistent')
        values=tuple(next(iter(sol)))
        free=set().union(*(e.free_symbols for e in values))
        if len(free)!=1:raise Unsupported('affine patch must have dimension one')
        u=next(iter(free));values=tuple(S.simplify(e.subs(u,T)) for e in values)+(ROOT,)
        low=high=None
        subs=dict(zip(V,values))
        for g in ges:
            h=S.Poly(S.expand(g.subs(subs,simultaneous=True)),T)
            if h.degree()>1:raise Unsupported('affine patch bounds must be linear')
            slope=h.coeff_monomial(T);constant=h.coeff_monomial(1)
            if pl.eq(slope,0):
                if pl.lt(constant,0):raise Unsupported('empty patch')
            elif pl.sg(slope)>0:
                b=S.simplify(-constant/slope)
                if low is None or pl.lt(low,b):low=b
            else:
                b=S.simplify(-constant/slope)
                if high is None or pl.lt(b,high):high=b
        if low is None or high is None or not pl.lt(low,high):raise Unsupported('patch must be a nondegenerate closed bounded segment')
        rr=[S.simplify(r.subs(subs,simultaneous=True)) for r in reads]
        if any(S.Poly(r,T).degree()>1 for r in rr):raise Unsupported('readings must be affine on a segment clause')
        ends=[tuple(S.simplify(e.subs(T,v)) for e in values+tuple(rr)) for v in (low,high)]
        if any(pl.lt(v,0) for end in ends for v in end[-2:]):
            raise Unsupported('hybrid grammar requires nonnegative affine readings')
        patches.append({'kind':'segment','clause':ci,'ends':ends})
    marks={name:pl.point(q) for name,q in source['marks'].items()}
    if any(len(q)!=7 or not pl.eq(q[-1],ROOT) for q in marks.values()):raise ValueError('mark coordinate mismatch')
    # Different torus patches must be disjoint; this is checked from fixed values.
    arms=[p for p in patches if p['kind']=='arm']
    for i,p in enumerate(arms):
        if any(pl.same(p['layout'],q['layout']) for q in arms[:i]):raise Unsupported('overlapping arm patches')
    return patches,marks

def arm_member(p,q):
    return len(q) == 7 and pl.same(p['layout'],q[:2]) and pl.eq(q[-1],ROOT) and pl.eq(q[2]**2+q[3]**2,1) and pl.eq(q[4]**2+q[5]**2,1)

def read_arm(p,q):
    return tuple(S.simplify(r.subs(dict(zip(V,q)),simultaneous=True)) for r in p['reads'])

def arm_intersections(p,a,b):
    """Exact transverse intersection; unsupported means no connectivity claim."""
    if pl.same(a[:7],b[:7]):
        return [(S.Integer(0),a)] if arm_member(p,a[:7]) else []
    param=None
    for j in range(2):
        if not pl.eq(a[j],b[j]):
            x=S.simplify((p['layout'][j]-a[j])/(b[j]-a[j]))
            param=x;break
        if not pl.eq(a[j],p['layout'][j]):return []
    if param is None:
        # A line at another fixed layout is disjoint. Lines in the arm's own
        # layout plane require a separate quadratic intersection recognizer.
        if not pl.same(a[:2],p['layout']):return []
        raise Unsupported('segment in an arm layout plane: unsupported intersection law')
    if not pl.le(0,param) or not pl.le(param,1):return []
    q=pl.at(a,b,param)
    return [(param,q)] if arm_member(p,q[:7]) else []

def endpoint_readings(patches,q):
    vals=[]
    for p in patches:
        if p['kind']=='arm':
            if arm_member(p,q):vals.append(read_arm(p,q))
        else:
            a,b=p['ends'];u=pl.parameter(q,a[:7],b[:7])
            if u is not None:vals.append(pl.at(a,b,u)[7:])
    if not vals:raise ValueError('mark does not satisfy any source clause')
    if any(not pl.same(vals[0],v) for v in vals[1:]):raise ValueError('inconsistent reading values')
    return vals[0]

def compile_source(source):
    patches, marks = parse_source(source)
    return _compile_patches(patches, marks)

def _compile_patches(patches, marks):
    import arm
    segments=[p for p in patches if p['kind']=='segment']
    arms=[p for p in patches if p['kind']=='arm']
    pm={};portcoords={}
    def addport(p,q):
        # The supported attachment class uses both inverse assemblies at p=(1,0).
        if not pl.eq(q[2]+q[4],1) or not pl.eq(q[3]+q[5],0):
            raise Unsupported('hybrid arm ports must have tool position (1,0)')
        key=pkey(q)
        if key not in portcoords:
            n=len(portcoords);name='__derived_port_'+str(n)
            while name in marks or name in pm:
                n+=1;name='__derived_port_'+str(n)
            portcoords[key]=name;pm[name]=encoded(q)
        return portcoords[key]
    armports={p['clause']:set() for p in arms}
    for a in arms:
        for seg in segments:
            u,v=seg['ends']
            for _,q in arm_intersections(a,u,v):
                if not pl.same(q[7:],read_arm(a,q[:7])):raise ValueError('reading discontinuity at attachment')
                armports[a['clause']].add(addport(a,q[:7]))
        for q in marks.values():
            if arm_member(a,q):armports[a['clause']].add(addport(a,q))
    # Every selected point is checked against the actual union.
    readings={name:endpoint_readings(patches,q) for name,q in marks.items()}
    graphsegments=[[encoded(a),encoded(b)] for p in segments for a,b in [p['ends']]]
    # Point clauses already lie on an arm; adding them to the local cover adds no settings.
    for name,qstr in pm.items():
        q=pl.point(qstr);f=endpoint_readings(patches,q);z=encoded(q+f)
        graphsegments.append([z,z])
    psource={'format':'algebraic-affine-reading-graph-v1','dimension':7,
             'graph_segments':graphsegments,'selected_settings':{**{k:encoded(q) for k,q in marks.items()},**pm}}
    pd=pl.compile_source(psource)
    armdesigns=[]
    for p in arms:
        names=sorted(armports[p['clause']]);local={**p['source'],'marks':{n:pm[n][2:6] for n in names}}
        ld=arm.compile_source(local)
        armdesigns.append({'clause':p['clause'],'source':local,'design':ld,
                          'layout':encoded(p['layout']),'ports':{n:pd['marks'][n] for n in names}})
    return {'format':'local-transfer-design-v1','pl':pd,'arms':armdesigns,
            'marks':{n:pd['marks'][n] for n in marks},
            'segment_clauses':[p['clause'] for p in segments],
            'source_clauses':len(patches),'source_coordinate_dimension':7,
            'proof_rule':'finite closed cover, exact point intersections, local path equivalence',
            'model_reads_after_compile':0,'solver_calls_after_compile':0}

def gate(a,s,t):
    alpha,beta=map(pl.num,a['design']['scales'])
    return pl.le(4,(1+s/alpha)**2+(t/beta)**2)

def query(design,source_name,target_name,s,t):
    import arm
    s,t=pl.num(s),pl.num(t);pd=design['pl'];vs=list(map(pl.point,pd['vertices']))
    base={'format':'hybrid-move-certificate-v1','source':source_name,'target':target_name,'limits':[pl.enc(s),pl.enc(t)]}
    for name in (source_name,target_name):
        z=vs[design['marks'][name]]
        if pl.lt(s,z[-2]) or pl.lt(t,z[-1]):
            return {**base,'status':'endpoint-violation','endpoint':name,'readings':encoded(z[-2:])}
    qv=[];index={};adj=[]
    def node(z):
        key=pkey(z)
        if key not in index:
            for j,old in enumerate(qv):
                if pl.same(old,z):index[key]=j;return j
            index[key]=len(qv);qv.append(z);adj.append([])
        return index[key]
    def link(u,v,data):
        adj[u].append((v,data));adj[v].append((u,data))
    for e in pd['edges']:
        a,b=(vs[j] for j in e['ends']);iv=pl.clip(a,b,s,t)
        if iv is not None:
            lo,hi=iv;u,v=node(pl.at(a,b,lo)),node(pl.at(a,b,hi))
            raw=e['raw_segments'][0]
            link(u,v,{'kind':'segment','clause':design['segment_clauses'][raw]})
    for z in vs:
        if pl.le(z[-2],s) and pl.le(z[-1],t):node(z)
    armstates=[]
    for a in design['arms']:
        opened=gate(a,s,t);ports=list(a['ports'].items())
        armstates.append((a,opened))
        for i,(pn,vi) in enumerate(ports):
            for qn,vj in ports[:i]:
                z,w=vs[vi],vs[vj]
                if opened or pl.sg(z[3])==pl.sg(w[3]):
                    link(node(z),node(w),{'kind':'arm','clause':a['clause'],'arm_index':len(armstates)-1,
                                         'names':{pkey(z):pn,pkey(w):qn}})
    start=node(vs[design['marks'][source_name]]);goal=node(vs[design['marks'][target_name]])
    prev={start:None};todo=deque([start])
    while todo:
        u=todo.popleft()
        for v,e in adj[u]:
            if v not in prev:prev[v]=(u,e);todo.append(v)
    cost={'model_reads':0,'fresh_connectivity_solver_calls':0,'clipped_segments':len(pd['edges']),
          'arm_guards':len(armstates),'visited_vertices':len(prev),
          'exact_algebraic_arithmetic':True}
    if goal in prev:
        steps=[];v=goal
        while prev[v] is not None:
            u,e=prev[v];z,w=qv[u],qv[v]
            step={'kind':e['kind'],'clause':e['clause'],'from':encoded(z[:7]),'to':encoded(w[:7])}
            if e['kind']=='arm':
                a=armstates[e['arm_index']][0]
                step['local_certificate']=arm.query(a['design'],e['names'][pkey(z)],e['names'][pkey(w)],pl.enc(s),pl.enc(t))
            steps.append(step);v=u
        return {**base,'status':'path','steps':list(reversed(steps)),'cost':cost}
    # Cover every legal source segment, rather than merely displaying a graph cut.
    rows=[]
    for i,ci in enumerate(design['segment_clauses']):
        a,b=map(pl.point,pd['raw_segments'][i]);iv=pl.clip(a,b,s,t)
        if iv is None:rows.append({'clause':ci,'interval':None});continue
        lo,hi=iv;z=pl.at(a,b,lo)
        rows.append({'clause':ci,'interval':encoded(iv),'side':'A' if node(z) in prev else 'B'})
    arows=[]
    for a,opened in armstates:
        labels={1:set(),-1:set()}
        for name,i in a['ports'].items():
            z=vs[i];labels[pl.sg(z[3])].add('A' if node(z) in prev else 'B')
        if opened:
            choices=labels[1]|labels[-1]
            if len(choices)>1:raise AssertionError('connected arm split')
            arows.append({'clause':a['clause'],'whole':next(iter(choices),'B')})
        else:
            if any(len(x)>1 for x in labels.values()):raise AssertionError('branch split')
            arows.append({'clause':a['clause'],'upper':next(iter(labels[1]),'B'),'lower':next(iter(labels[-1]),'B')})
    return {**base,'status':'separation','segments':rows,'arms':arows,'cost':cost}

def check_certificate(source,cert):
    """Checks witnesses against raw clauses; does not run the hybrid producer/BFS."""
    import arm
    patches,marks=parse_source(source)
    # Validate the domain of the specialized checker, including all intersections
    # and all selectable points, before accepting a certificate about one route.
    _compile_patches(patches, marks)
    byid={p['clause']:p for p in patches}
    s,t=map(pl.num,cert['limits']);src,dst=(marks[cert[k]] for k in ('source','target'))
    legal=lambda r:pl.le(r[0],s) and pl.le(r[1],t)
    if cert['status']=='endpoint-violation':
        n=cert['endpoint']
        if n not in (cert['source'],cert['target']):raise ValueError('wrong endpoint')
        rr=endpoint_readings(patches,marks[n])
        if legal(rr) or not pl.same(rr,pl.point(cert['readings'])):raise ValueError('false endpoint violation')
        return True
    if not legal(endpoint_readings(patches,src)) or not legal(endpoint_readings(patches,dst)):
        raise ValueError('illegal endpoints')
    if cert['status']=='path':
        last=src
        for step in cert['steps']:
            u,v=pl.point(step['from']),pl.point(step['to']);p=byid[step['clause']]
            if not pl.same(last,u):raise ValueError('discontinuous handoff')
            if step['kind']!=p['kind']:raise ValueError('wrong local law')
            if p['kind']=='segment':
                a,b=p['ends'];x,y=pl.parameter(u,a[:7],b[:7]),pl.parameter(v,a[:7],b[:7])
                if x is None or y is None:raise ValueError('leg leaves source segment')
                if not legal(pl.at(a,b,x)[7:]) or not legal(pl.at(a,b,y)[7:]):raise ValueError('segment exceeds budget')
            else:
                if not arm_member(p,u) or not arm_member(p,v):raise ValueError('arm endpoints outside source')
                lc=step['local_certificate']
                if lc['query']['a']==lc['query']['b'] and not pl.same(u,v):raise ValueError('distinct handoff states use one local mark')
                if not pl.same(pl.point([lc['query']['s'],lc['query']['t']]), (s,t)):raise ValueError('local limits differ')
                ls={**p['source'],'marks':{lc['query']['a']:encoded(u[2:6]),lc['query']['b']:encoded(v[2:6])}}
                if lc['type']!='path':raise ValueError('arm step lacks motion')
                if not arm.check_certificate(ls,lc):raise ValueError('invalid local arm certificate')
            last=v
        if not pl.same(last,dst):raise ValueError('wrong final setting')
        return True
    if cert['status']!='separation':raise ValueError('unknown certificate status')
    segs=[p for p in patches if p['kind']=='segment'];arms=[p for p in patches if p['kind']=='arm']
    if len(cert['segments'])!=len(segs) or len(cert['arms'])!=len(arms):raise ValueError('incomplete coverage')
    clipped=[];arows={}
    for p,row in zip(segs,cert['segments']):
        if p['clause']!=row['clause']:raise ValueError('wrong segment indexing')
        a,b=p['ends'];iv=pl._check_clip(a,b,s,t)
        if iv is None:
            if row['interval'] is not None:raise ValueError('false nonempty clip')
            continue
        if row['interval'] is None or not pl.same(iv,pl.point(row['interval'])):raise ValueError('bad clipping')
        if row.get('side') not in ('A','B'):raise ValueError('bad side label')
        clipped.append((pl.at(a,b,iv[0]),pl.at(a,b,iv[1]),row['side']))
    for p,row in zip(arms,cert['arms']):
        if p['clause']!=row['clause']:raise ValueError('wrong arm indexing')
        # Validate the claimed branch partition using a local separation proof.
        if 'whole' in row:
            if row['whole'] not in ('A','B'):raise ValueError('bad side')
        else:
            if row.get('upper') not in ('A','B') or row.get('lower') not in ('A','B'):raise ValueError('bad branch sides')
            if gate({'design':p['local_design']},s,t):raise ValueError('an open arm guard requires a whole-set label')
        arows[p['clause']]=row
    def aside(p,q):
        row=arows[p['clause']]
        if 'whole' in row:return row['whole']
        delta=q[2]*q[5]-q[3]*q[4]
        return row['upper'] if pl.sg(delta)<0 else row['lower']
    for i,(a,b,side) in enumerate(clipped):
        for c,d,other in clipped[:i]:
            if side!=other and pl.intersection_parameters(a[:7],b[:7],c[:7],d[:7]):raise ValueError('partition sides intersect')
        for p in arms:
            for _,q in arm_intersections(p,a,b):
                if side!=aside(p,q):raise ValueError('attachment labeled on both sides')
    def side(q):
        labels={lab for a,b,lab in clipped if pl.parameter(q,a[:7],b[:7]) is not None}
        labels|={aside(p,q) for p in arms if arm_member(p,q)}
        if len(labels)!=1:raise ValueError('ambiguous or absent endpoint side')
        return next(iter(labels))
    if side(src)!='A' or side(dst)!='B':raise ValueError('endpoints not separated')
    return True
