"""Exact geometric predicates, normalized failure distances, and charts."""
from fractions import Fraction as F
from itertools import combinations
from exact import dot, vector, rational, inverse, determinant, maximize

LAWS={'incidence','collinearity','convexity','face_lattice','affine_combination',
      'segment_topology','order_x','orientation','euclidean_similarity','root_order','log_product'}


def maps(scene):
    return ({p['id']:tuple(vector(p['xy'])) for p in scene['points']},
            {l['id']:tuple(vector(l['abc'])) for l in scene['lines']})


def orient(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def segment_distance(a,b,c,d):
    # Variables s,t,r with a+s(b-a), c+t(d-c), and L∞ distance r.
    A=[];rhs=[]
    for k in range(2):
        u=b[k]-a[k];v=d[k]-c[k]
        A.append([u,-v,-F(1)]);rhs.append(c[k]-a[k])
        A.append([-u,v,-F(1)]);rhs.append(a[k]-c[k])
    A.extend([[F(1),F(0),F(0)],[-F(1),F(0),F(0)],[F(0),F(1),F(0)],[F(0),-F(1),F(0)],[F(0),F(0),-F(1)]])
    rhs.extend([F(1),F(0),F(1),F(0),F(0)])
    return -maximize(A,rhs,[F(0),F(0),-F(1)])[2]


def triangle_radius(points):
    normals=[(F(1),F(0)),(F(0),F(1))]
    for a,b in combinations(points,2):
        normals.append((a[1]-b[1],b[0]-a[0]))
    widths=[]
    for normal in normals:
        size=sum(map(abs,normal))
        if size:
            values=[dot(normal,p) for p in points]
            widths.append((max(values)-min(values))/(2*size))
    return min(widths)


def on_segment(p,a,b):
    return orient(a,b,p)==0 and all(min(a[k],b[k])<=p[k]<=max(a[k],b[k]) for k in range(2))


def intersects(a,b,c,d):
    u,v,w,z=orient(a,b,c),orient(a,b,d),orient(c,d,a),orient(c,d,b)
    if u*v<0 and w*z<0:
        return True
    return (u==0 and on_segment(c,a,b)) or (v==0 and on_segment(d,a,b)) or (w==0 and on_segment(a,c,d)) or (z==0 and on_segment(b,c,d))


def truth(points,lines,predicate):
    k=predicate['kind']
    if k=='line_side':
        a,b,c=lines[predicate['line']]; x,y=points[predicate['point']]
        return predicate['sign']*(a*x+b*y+c)>0
    if k=='order':
        return points[predicate['left']][predicate['axis']]<points[predicate['right']][predicate['axis']]
    if k=='orientation':
        return predicate['sign']*orient(*(points[i] for i in predicate['points']))>0
    if k=='vertex_edge':
        return not on_segment(points[predicate['point']],*(points[i] for i in predicate['edge']))
    if k=='edge_edge':
        return not intersects(*(points[i] for edge in predicate['edges'] for i in edge))
    if k=='d2':
        ps=[points[i] for i in predicate['sites']]
        return len(set(ps))==len(ps)
    raise ValueError('unknown predicate kind')


def margin(points,lines,predicate):
    if not truth(points,lines,predicate):
        return F(0)
    k=predicate['kind']
    if k=='line_side':
        a,b,c=lines[predicate['line']]; x,y=points[predicate['point']]
        value=predicate['sign']*(a*x+b*y+c)/(abs(a)+abs(b))
    elif k=='order':
        axis=predicate['axis']
        value=(points[predicate['right']][axis]-points[predicate['left']][axis])/2
    elif k=='orientation':
        value=triangle_radius([points[i] for i in predicate['points']])
    elif k=='vertex_edge':
        p=points[predicate['point']]
        value=segment_distance(p,p,*(points[i] for i in predicate['edge']))/2
    elif k=='edge_edge':
        value=segment_distance(*(points[i] for edge in predicate['edges'] for i in edge))/2
    elif k=='d2':
        values=[]
        for a,b in combinations([points[i] for i in predicate['sites']],2):
            diff=[a[j]-b[j] for j in range(2)]
            values.append(dot(diff,diff)/(2*sum(map(abs,diff))))
        value=min(values)
    else:
        raise ValueError('unknown predicate')
    return min(F(1),value)


def snap(value,N):
    if type(N) is not int or N<1:
        raise ValueError('positive integer grid required')
    q=value*N+F(1,2)
    return F(q.numerator//q.denominator,N)


def snapped_failures(scene,predicates,N):
    p,l=maps(scene)
    p={key:tuple(snap(x,N) for x in xy) for key,xy in p.items()}
    return [s['id'] for s in predicates if not truth(p,l,s)]


def apply_chart(instance,chart):
    kind=chart['kind'];points,lines=maps(instance)
    ledger={'incidence','collinearity','convexity','face_lattice','segment_topology'}
    if kind=='affine':
        M=[vector(row) for row in chart['matrix']];offset=vector(chart['offset'])
        det=determinant(M)
        if not det:
            return None,'singular'
        H=[M[0]+[offset[0]],M[1]+[offset[1]],[F(0),F(0),F(1)]]
        ledger.add('affine_combination')
        if M[0][1]==0 and M[0][0]>0:
            ledger.update(['order_x','root_order'])
        if det>0:
            ledger.add('orientation')
        col0=[M[0][0],M[1][0]]; col1=[M[0][1],M[1][1]]
        if dot(col0,col1)==0 and dot(col0,col0)==dot(col1,col1):
            ledger.add('euclidean_similarity')
    elif kind=='projective':
        H=[vector(row) for row in chart['matrix']]
        det=determinant(H)
        if not det:
            return None,'singular'
        if any(dot(H[2],list(xy)+[F(1)])<=0 for xy in points.values()):
            return None,'projective_horizon'
        if det>0:
            ledger.add('orientation')
    elif kind=='log_x':
        base=rational(chart['base']);lo=chart['exponent_min'];hi=chart['exponent_max']
        if type(lo) is not int or type(hi) is not int:
            raise ValueError('logarithm exponent bounds must be integers')
        if base<=1 or hi<=lo:
            return None,'log_parameters'
        if lines:
            return None,'log_lines'
        if any(p['kind'] not in {'order','d2'} for p in instance['predicates']):
            return None,'log_predicates'
        if len({p[1] for p in points.values()})>1:
            return None,'log_not_1d'
        powers={base**e:e for e in range(lo,hi+1)}
        if any(xy[0] not in powers for xy in points.values()):
            return None,'log_domain'
        new_points={key:(F(powers[xy[0]]-lo,hi-lo),xy[1]) for key,xy in points.items()}
        new_lines={}
        ledger={'order_x','root_order','log_product','segment_topology'}
    else:
        raise ValueError('unknown chart kind')
    if kind!='log_x':
        Hinv=inverse(H)
        new_points={}
        for key,xy in points.items():
            homogeneous=[dot(row,list(xy)+[F(1)]) for row in H]
            new_points[key]=(homogeneous[0]/homogeneous[2],homogeneous[1]/homogeneous[2])
        new_lines={key:tuple(dot(col,abc) for col in zip(*Hinv)) for key,abc in lines.items()}
    missing=sorted(set(instance['required_laws'])-ledger)
    if missing:
        return None,'missing_laws:'+','.join(missing)
    if any(not F(0)<=x<=F(1) for xy in new_points.values() for x in xy):
        return None,'viewport'
    if kind=='projective' and any(not any(abc[:2]) for abc in new_lines.values()):
        return None,'projective_line_at_infinity'
    for p in instance['predicates']:
        if not truth(new_points,new_lines,p):
            return None,'predicate_false:'+p['id']
    scene={'points':[{'id':key,'xy':list(map(str,xy))} for key,xy in new_points.items()],
           'lines':[{'id':key,'abc':list(map(str,abc))} for key,abc in new_lines.items()]}
    return (scene,sorted(ledger)),None


def verify_structures(instance):
    points,lines=maps(instance)
    for s in instance['structures']:
        kind=s['kind']
        if kind=='incidences':
            for p,l in s['pairs']:
                if dot(lines[l],list(points[p])+[F(1)])!=0:
                    raise ValueError('false source incidence')
        elif kind=='affine_chain':
            origin=points[s['origin']];ps=[points[i] for i in s['points']];r=rational(s['ratio'])
            if not 0<r<1 or ps[0]==origin:
                raise ValueError('invalid affine chain')
            for a,b in zip(ps,ps[1:]):
                if any(b[j]!=origin[j]+r*(a[j]-origin[j]) for j in range(2)):
                    raise ValueError('false midpoint constraint')
        elif kind=='polynomial_roots':
            xs=[points[i][0] for i in s['points']]
            if any(a>=b for a,b in zip(xs,xs[1:])):
                raise ValueError('roots not strictly increasing')
            poly=[F(1)]
            for x in xs:
                out=[F(0)]*(len(poly)+1)
                for i,a in enumerate(poly):
                    out[i]-=x*a;out[i+1]+=a
                poly=out
            if poly!=vector(s['coefficients']):
                raise ValueError('polynomial factorization mismatch')
        elif kind=='geometric_sequence':
            base=rational(s['base']);es=s['exponents'];ps=s['points']
            if any(type(e) is not int for e in es):
                raise ValueError('geometric exponents must be integers')
            if base<=1 or len(es)!=len(ps) or any(a>=b for a,b in zip(es,es[1:])):
                raise ValueError('invalid geometric sequence')
            if any(points[p][0]!=base**e for p,e in zip(ps,es)):
                raise ValueError('geometric sequence mismatch')
        elif kind=='boolean_hull':
            origin=vector(s['origin']);basis=[vector(v) for v in s['basis']]
            if not determinant(basis) or len(s['bits'])!=len(s['points']):
                raise ValueError('invalid Boolean hull')
            if len(set(tuple(bits) for bits in s['bits']))!=len(s['bits']):
                raise ValueError('duplicate Boolean valuation row')
            for pid,bits in zip(s['points'],s['bits']):
                if len(bits)!=2 or any(type(b) is not int or b not in [0,1] for b in bits):
                    raise ValueError('invalid Boolean row')
                if any(points[pid][j]!=origin[j]+sum(bits[i]*basis[i][j] for i in range(2)) for j in range(2)):
                    raise ValueError('Boolean affine binding mismatch')
            if len(s['primitive_faces'])!=2 or len(set(s['primitive_faces']))!=2:
                raise ValueError('Boolean primitive face IDs must be distinct')
            for j,lid in enumerate(s['primitive_faces']):
                abc=lines[lid];coefficient=dot(abc[:2],basis[j])
                if not coefficient or dot(abc[:2],basis[1-j])!=0 or dot(abc[:2],origin)+abc[2]+coefficient!=0:
                    raise ValueError('Boolean primitive face binding mismatch')
        else:
            raise ValueError('unknown structure kind')
