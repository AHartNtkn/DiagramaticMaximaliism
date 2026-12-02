# Exact affine transport and y^2=h(x) topology certificates.
from fractions import Fraction
import re


def ex_q(value):
    if not isinstance(value, str) or not re.fullmatch(r'-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?', value):
        raise ValueError('canonical rational string required')
    result = Fraction(value)
    if str(result) != value:
        raise ValueError('noncanonical rational')
    return result


def ex_sparse(terms):
    if not isinstance(terms, list) or not terms:
        raise ValueError('nonempty polynomial term list required')
    result = {}
    for term in terms:
        if not isinstance(term, list) or len(term) != 3:
            raise ValueError('bivariate term requires coefficient and two exponents')
        c, i, j = term
        if type(i) is not int or type(j) is not int or min(i,j) < 0:
            raise ValueError('nonnegative integer exponents required')
        if (i,j) in result:
            raise ValueError('duplicate exponent')
        result[i,j] = ex_q(c)
        if result[i,j] == 0:
            raise ValueError('zero sparse term forbidden')
    return result


def ex_add(p,q):
    result = p.copy()
    for e,c in q.items():
        result[e] = result.get(e,Fraction(0)) + c
        if result[e] == 0:
            del result[e]
    return result


def ex_mul(p,q):
    result = {}
    for e,c in p.items():
        for f,d in q.items():
            k = e[0]+f[0],e[1]+f[1]
            result[k] = result.get(k,Fraction(0)) + c*d
    return {e:c for e,c in result.items() if c}


def ex_power(p,n):
    result = {(0,0):Fraction(1)}
    for unused in range(n):
        result = ex_mul(result,p)
    return result


def ex_affine(job):
    if set(job) != {'kind','source','map','target'}:
        raise ValueError('invalid affine-pullback fields')
    source, target = ex_sparse(job['source']), ex_sparse(job['target'])
    transform = job['map']
    if not isinstance(transform,list) or len(transform)!=2 or any(not isinstance(r,list) or len(r)!=3 for r in transform):
        raise ValueError('affine map must have two rows of three rational strings')
    rows = [[ex_q(x) for x in r] for r in transform]
    determinant = rows[0][1]*rows[1][2]-rows[0][2]*rows[1][1]
    if not determinant:
        raise ValueError('affine transport must be invertible')
    xs = {(0,0):rows[0][0],(1,0):rows[0][1],(0,1):rows[0][2]}
    ys = {(0,0):rows[1][0],(1,0):rows[1][1],(0,1):rows[1][2]}
    result = {}
    for (i,j),c in source.items():
        term = {e:c*v for e,v in ex_mul(ex_power(xs,i),ex_power(ys,j)).items()}
        result = ex_add(result,term)
    if result != target:
        raise ValueError('claimed affine pullback polynomial is false')
    return {'kind':'affine_pullback','determinant':str(determinant),'expanded':[[str(c),*e] for e,c in sorted(result.items())],'affine_bijection':True,'projective_homeomorphism':True}


def ex_trim(p):
    p = list(p)
    while len(p)>1 and p[-1]==0:
        p.pop()
    return p or [Fraction(0)]


def ex_der(p):
    return ex_trim([i*p[i] for i in range(1,len(p))])


def ex_div(p,q):
    p,q=ex_trim(p),ex_trim(q)
    if q==[0]:
        raise ValueError('zero polynomial divisor')
    quot=[Fraction(0)]*max(1,len(p)-len(q)+1)
    while p!=[0] and len(p)>=len(q):
        k=len(p)-len(q)
        c=p[-1]/q[-1]
        quot[k]=c
        for i,a in enumerate(q):
            p[k+i]-=c*a
        p=ex_trim(p)
    return ex_trim(quot),p


def ex_monic(p):
    p=ex_trim(p)
    return [v/p[-1] for v in p] if p!=[0] else p


def ex_gcd(p,q):
    while q!=[0]:
        p,q=q,ex_div(p,q)[1]
    return ex_monic(p)


def ex_eval(p,x):
    value=Fraction(0)
    for c in reversed(p):
        value=value*x+c
    return value


def ex_sign(q):
    return (q>0)-(q<0)


def ex_sturm(p):
    p=ex_div(p,ex_gcd(p,ex_der(p)))[0]
    p=ex_monic(p)
    if len(p)==1:
        return [p]
    chain=[p,ex_der(p)]
    while True:
        rem=ex_div(chain[-2],chain[-1])[1]
        if rem==[0]:
            break
        chain.append([-c for c in rem])
    return chain


def ex_variation(chain,x):
    signs=[ex_sign(ex_eval(p,x)) for p in chain]
    signs=[s for s in signs if s]
    return sum(signs[i]!=signs[i-1] for i in range(1,len(signs)))


def ex_roots(p):
    sf=ex_monic(ex_div(p,ex_gcd(p,ex_der(p)))[0])
    chain=ex_sturm(sf)
    if len(sf)==1:
        return [],chain
    maximum=max(abs(c) for c in sf[:-1])
    bound=2+(maximum.numerator+maximum.denominator-1)//maximum.denominator
    todo=[(Fraction(-bound),Fraction(bound))]
    intervals=[]
    while todo:
        a,b=todo.pop()
        count=ex_variation(chain,a)-ex_variation(chain,b)
        if not count:
            continue
        if count==1:
            intervals.append((a,b))
            continue
        c=(a+b)/2
        while ex_eval(sf,c)==0:
            c=(a+c)/2
        todo.extend([(c,b),(a,c)])
    intervals.sort()
    layers=[]
    g=ex_gcd(p,ex_der(p))
    while len(g)>1:
        layers.append(ex_sturm(g))
        g=ex_gcd(g,ex_der(g))
    roots=[]
    for a,b in intervals:
        multiplicity=1+sum(ex_variation(s,a)-ex_variation(s,b) for s in layers)
        roots.append({'interval':[str(a),str(b)],'multiplicity':multiplicity,'sturm_variations':[ex_variation(chain,a),ex_variation(chain,b)]})
    return roots,chain


def ex_graph_components(nodes,edges):
    adjacency={n:set() for n in nodes}
    for edge in edges:
        a,b=edge['endpoints']
        adjacency[a].add(b)
        adjacency[b].add(a)
    groups=[]
    remaining=set(nodes)
    while remaining:
        root=min(remaining)
        reached=set()
        todo=[root]
        while todo:
            current=todo.pop()
            if current in reached:
                continue
            reached.add(current)
            todo.extend(adjacency[current]-reached)
        remaining-=reached
        groups.append(sorted(reached))
    return groups


def ex_double_cover(job):
    if set(job)!={'kind','h'} or not isinstance(job['h'],list):
        raise ValueError('plane_double_cover requires h')
    p=[ex_q(x) for x in job['h']]
    if len(p)<2 or p[-1]==0:
        raise ValueError('nonconstant polynomial with nonzero leading coefficient required')
    roots,chain=ex_roots(p)
    n=len(roots)
    signs=[0]*(n+1)
    signs[n]=ex_sign(p[-1])
    for i in range(n-1,-1,-1):
        signs[i]=signs[i+1]*(-1 if roots[i]['multiplicity']%2 else 1)
    nodes=['r'+str(i) for i in range(n)]
    edges=[]
    ends=[]
    for i,s in enumerate(signs):
        if s<=0:
            continue
        for sheet in ['+','-']:
            left='r'+str(i-1) if i else 'left'+sheet
            right='r'+str(i) if i<n else 'right'+sheet
            for endpoint in [left,right]:
                if endpoint not in nodes:
                    nodes.append(endpoint)
                    ends.append(endpoint)
            edges.append({'interval':i,'sheet':sheet,'endpoints':[left,right]})
    groups=ex_graph_components(nodes,edges)
    isolated=['r'+str(i) for i in range(n) if signs[i]<0 and signs[i+1]<0]
    real_smooth=all(r['multiplicity']==1 for r in roots)
    smooth=len(ex_gcd(p,ex_der(p)))==1
    bounded=[g for g in groups if not set(g)&set(ends)]
    output={'kind':'plane_double_cover','h':[str(c) for c in p],'roots':roots,'squarefree_sturm_chain':[[str(c) for c in q] for q in chain],'interval_signs':signs,'nodes':nodes,'edges':edges,'affine_components':groups,'affine_component_count':len(groups),'isolated_real_points':isolated,'bounded_components':bounded,'nonsingular_real_affine':real_smooth,'nonsingular_complex_affine':smooth,'scope':'Exact topological graph of y^2=h(x); infinity endpoints are not affine points.'}
    if len(p)==4:
        projective_nodes=[v for v in nodes if v not in ends]+['infinity']
        projective_edges=[dict(e,endpoints=['infinity' if v in ends else v for v in e['endpoints']]) for e in edges]
        projective_groups=ex_graph_components(projective_nodes,projective_edges)
        ovals=[g for g in projective_groups if 'infinity' not in g and g[0] not in isolated]
        output['projective_cubic']={'components':projective_groups,'component_count':len(projective_groups),'isolated_point_count':len(isolated),'smooth_oval_count':len(ovals) if smooth else None,'pseudoline_count':1 if smooth else None,'nonsingular':smooth,'genus':1 if smooth else None}
    return output


def ex_dispatch(job):
    if job['kind']=='affine_pullback':
        return ex_affine(job)
    if job['kind']=='plane_double_cover':
        return ex_double_cover(job)
    raise ValueError('unknown exact transport job')


def ex_identity(job):
    if set(job)!={'kind','variables','left','right'}:
        raise ValueError('polynomial identity requires variables, left and right')
    variables=job['variables']
    if not isinstance(variables,list) or not variables or any(not isinstance(v,str) or not v for v in variables) or len(set(variables))!=len(variables):
        raise ValueError('distinct variable names required')
    n=len(variables)
    def expand(expression):
        if not isinstance(expression,dict):
            raise ValueError('polynomial expression must be a record')
        op=expression.get('op')
        if op=='poly' and set(expression)=={'op','terms'}:
            return ra_mp_read(expression['terms'],n)
        if op in ('add','mul') and set(expression)=={'op','args'}:
            if not isinstance(expression['args'],list):
                raise ValueError('expression arguments must be a list')
            result={} if op=='add' else {(0,)*n:Fraction(1)}
            for arg in expression['args']:
                result=(ra_mp_add if op=='add' else ra_mp_mul)(result,expand(arg))
            return result
        if op=='sub' and set(expression)=={'op','args'} and isinstance(expression['args'],list) and len(expression['args'])==2:
            return ra_mp_add(expand(expression['args'][0]),ra_mp_scale(expand(expression['args'][1]),Fraction(-1)))
        if op=='pow' and set(expression)=={'op','base','exponent'} and type(expression['exponent']) is int and expression['exponent']>=0:
            result={(0,)*n:Fraction(1)}
            base=expand(expression['base'])
            for unused in range(expression['exponent']):
                result=ra_mp_mul(result,base)
            return result
        raise ValueError('invalid polynomial expression')
    left,right=expand(job['left']),expand(job['right'])
    if left!=right:
        raise ValueError('polynomial identity is false')
    return {'kind':'polynomial_identity','variables':variables,'expanded':ra_mp_json(left),'difference':[],'identity':True}
