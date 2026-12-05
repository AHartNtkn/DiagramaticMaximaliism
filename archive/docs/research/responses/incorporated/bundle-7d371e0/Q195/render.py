#!/usr/bin/env python3
"""Draw compiled Q195 joint models and their faithful/linked baselines.

The compiler chooses the mathematical coordinates. This renderer only draws
those coordinates, source-derived level boundaries, and a later selection.
Python 3.10+ and SymPy are required; generated HTML works entirely offline.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
from fractions import Fraction
from html import escape
import json
import math
from pathlib import Path
import re
import sympy as sp


COLORS = dict(ink="#132637", muted="#586c7c", grid="#dce3e9", blue="#126398",
              orange="#a84a10", green="#b7dec6", purple="#733c93", paper="#ffffff")


def ex(value):
    if isinstance(value, (int, float)):
        return sp.Rational(str(value))
    text = str(value).strip()
    checked = text.replace("sqrt", "").replace("Abs", "")
    if not re.fullmatch(r"[0-9+*/().\-\s]+", checked):
        raise ValueError("Expected an exact numeric expression from the compiler: " + text)
    return sp.sympify(text, locals={"sqrt": sp.sqrt, "Abs": sp.Abs}, rational=True)


def num(value):
    return float(sp.N(ex(value), 30))


def exact(value):
    return str(sp.simplify(value))


def matrix(rows):
    return sp.Matrix([[ex(x) for x in row] for row in rows])


def native_value(reading, p):
    A = matrix(reading["A"])
    b = sp.Matrix([ex(x) for x in reading["b"]])
    p = sp.Matrix(p)
    return sp.simplify((p.T*A*p)[0]+2*(b.T*p)[0]+ex(reading["c"]))


def native_point(data, name):
    return next(sp.Matrix([ex(x) for x in p["x"]]) for p in data["source"]["probes"] if p["id"] == name)


def field(data, key):
    return data["math"][key]


def constants(data):
    m = data["math"]
    centers = [sp.Matrix([ex(x) for x in row]) for row in m["centers"]]
    minima = [ex(x) for x in m["minima"]]
    budget = ex(m.get("domain_budget_exact", ex(data["source"]["q1_max"])-minima[0]))
    return centers, minima, budget


def mathematical_point(data, native):
    centers, _, _ = constants(data)
    if data["mode"] == "signed_square":
        t = matrix(field(data, "to_plot_matrix"))*(sp.Matrix(native)-centers[0])
        weights = [ex(w) for w in field(data, "weights")]
        return sp.Matrix([sp.simplify(w*z*sp.Abs(z)) for w,z in zip(weights,t)])
    return matrix(field(data, "to_plot_matrix"))*(sp.Matrix(native)-sp.Matrix([ex(x) for x in field(data,"translation")]))


def mathematical_inverse(data, chart):
    centers, _, _ = constants(data)
    chart = sp.Matrix(chart)
    if data["mode"] == "signed_square":
        weights = [ex(w) for w in field(data,"weights")]
        t = sp.Matrix([sp.sign(z)*sp.sqrt(sp.Abs(z)/w) for z,w in zip(chart,weights)])
        return sp.simplify(centers[0]+matrix(field(data,"V"))*t)
    return sp.simplify(sp.Matrix([ex(x) for x in field(data,"translation")])+matrix(field(data,"from_plot_matrix"))*chart)


def viewport(data):
    p = data["plot"]
    return dict(width=int(p.get("width",600)), height=int(p.get("height",600)),
                scale=float(p["scale"]), origin=[float(x) for x in p["origin"]],
                domain=p["domain"], padding=int(p.get("padding",55)))


def xy(view,p):
    return view["origin"][0]+view["scale"]*float(p[0]), view["origin"][1]-view["scale"]*float(p[1])


def points_attribute(view,points):
    return " ".join(f"{x:.7f},{y:.7f}" for x,y in (xy(view,p) for p in points))


def clip_polygon(points,A,B,C,greater=False):
    """Exact half-plane clipping; zero is included on either boundary."""
    if not points:
        return []
    def val(p):
        value=sp.simplify(A*p[0]+B*p[1]-C)
        return value if greater else -value
    result=[]
    for p,q in zip(points,points[1:]+points[:1]):
        vp,vq=val(p),val(q)
        inp,inq=bool(vp>=0),bool(vq>=0)
        if inp:
            result.append(p)
        if inp!=inq:
            t=sp.simplify(vp/(vp-vq))
            result.append(tuple(sp.simplify(p[j]+t*(q[j]-p[j])) for j in range(2)))
    return result


def svg_header(view,title):
    w,h=view["width"],view["height"]
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">',
            f'<title>{escape(title)}</title>',
            '<rect width="100%" height="100%" fill="white"/>',
            '<style>text{font-family:Arial,sans-serif;font-size:14px;fill:#132637}.small{font-size:12px}.axis{stroke:#b9c7d1;stroke-width:1}.first{stroke:#126398;fill:none;stroke-width:2.5}.second{stroke:#a84a10;fill:none;stroke-width:2.5;stroke-dasharray:8 5}</style>',
            f'<text x="18" y="25" font-size="16">{escape(title)}</text>']


def axes(view):
    x,y=view["origin"]
    w,h=view["width"],view["height"]
    return [f'<path d="M 25 {y:.7f} H {w-25} M {x:.7f} 40 V {h-35}" class="axis"/>']


def plot_clip():
    return ['<defs><clipPath id="plot-viewport"><rect x="0" y="50" width="600" height="505"/></clipPath></defs><g clip-path="url(#plot-viewport)">']


def label_points(view,points,selected=None):
    out=[]; occupied=[]
    for name,p in points:
        x,y=xy(view,p)
        if x < 0 or x > view['width'] or y < 35 or y > view['height']-35:
            continue
        radius=6 if name==selected else 3.5
        out.append(f'<circle cx="{x:.7f}" cy="{y:.7f}" r="{radius}" fill="#132637" stroke="white" stroke-width="1"/>')
        if name==selected:
            out.append(f'<circle cx="{x:.7f}" cy="{y:.7f}" r="10" fill="none" stroke="#132637" stroke-width="1.5"/>')
        chosen=None
        for dx,dy in [(9,-8),(9,20),(-27,-8),(-27,20),(22,-24),(-44,-24),(22,34),(-44,34)]:
            box=(x+dx-2,y+dy-14,x+dx+8*len(name)+2,y+dy+4)
            if box[0]<10 or box[1]<34 or box[2]>view["width"]-10 or box[3]>view["height"]-28:
                continue
            if all(box[2]<b[0] or b[2]<box[0] or box[3]<b[1] or b[3]<box[1] for b in occupied):
                chosen=(x+dx,y+dy,box);break
        if chosen is None:
            chosen=(x+9,y-8,(x+7,y-22,x+11+8*len(name),y-4))
        tx,ty,box=chosen;occupied.append(box)
        if abs(tx-x)>12 or ty-y>12:
            out.append(f'<path d="M{x:.7f} {y:.7f} L{tx:.7f} {ty-5:.7f}" stroke="#8395a4" fill="none"/>')
        out.append(f'<text x="{tx:.7f}" y="{ty:.7f}">{escape(name)}</text>')
    return out


def quadrant_labels(view):
    out=[]
    xmin=(35-view['origin'][0])/view['scale'];xmax=(565-view['origin'][0])/view['scale']
    ymin=(view['origin'][1]-555)/view['scale'];ymax=(view['origin'][1]-45)/view['scale']
    for sx in [-1,1]:
        for sy in [-1,1]:
            a,b=(xmin,min(xmax,0)) if sx<0 else (max(xmin,0),xmax)
            c,d=(ymin,min(ymax,0)) if sy<0 else (max(ymin,0),ymax)
            if a<b and c<d:
                x,y=xy(view,(a+(b-a)*(.2 if sx<0 else .65),c+(d-c)*(.1 if sy<0 else .9)))
                out.append(f'<text x="{x:.7f}" y="{y:.7f}" class="small">t₁ {"−" if sx<0 else "+"}, t₂ {"−" if sy<0 else "+"}</text>')
    return out


def line_within(view,normal,constant):
    bounds=view.get('domain', [[-view['origin'][0]/view['scale'],(view.get('width',600)-view['origin'][0])/view['scale']],[(view['origin'][1]-view.get('height',600))/view['scale'],view['origin'][1]/view['scale']]])
    normal=[ex(x) for x in normal];constant=ex(constant)
    points=[]
    for i in [0,1]:
        j=1-i
        if normal[j]!=0:
            for bound in bounds[i]:
                p=[None,None];p[i]=ex(bound);p[j]=sp.simplify((constant-normal[i]*p[i])/normal[j])
                if float(bounds[j][0])-1e-9<=float(p[j])<=float(bounds[j][1])+1e-9 and p not in points:
                    points.append(p)
    return points[:2]


def observation_filter(data,solutions,halfplane):
    if not halfplane:return solutions
    if solutions['kind']=='circle':
        raise ValueError('The additional native observation is a finite-candidate filter; use the unrefined full-circle answer for this degenerate case.')
    f=[ex(x) for x in halfplane]
    result=copy.deepcopy(solutions)
    result['additional_observation']={'normal':[exact(f[0]),exact(f[1])], 'upper_bound':exact(f[2]), 'strict':True}
    result['allowed']=[bool(sp.simplify(f[0]*ex(p[0])+f[1]*ex(p[1])-f[2])<0) for p in result['native_exact']]
    result['remaining_native_exact']=[p for p,keep in zip(result['native_exact'],result['allowed']) if keep]
    return result


def zoomed_data(data,blend,factor):
    factor=ex(factor)
    if factor<1:raise ValueError('A detail-view zoom factor must be at least 1.')
    result=copy.deepcopy(data)
    curvepoints=[sp.Matrix([ex(x) for x in p]) for seg in blend['beziers'] for p in seg]
    center=[sp.simplify((min(p[i] for p in curvepoints)+max(p[i] for p in curvepoints))/2) for i in [0,1]]
    p=result['plot'];scale=float(p['scale'])*float(factor);w,h=p['width'],p['height'];padding=p.get('padding',55)
    p['scale']=scale;p['origin']=[w/2-scale*float(center[0]),h/2+scale*float(center[1])]
    p['domain']=[[float(center[0])-(w/2-padding)/scale,float(center[0])+(w/2-padding)/scale],[float(center[1])-(h/2-padding)/scale,float(center[1])+(h/2-padding)/scale]]
    for point in p['probes']+p.get('anchors',[]):point['pixel']=list(xy(viewport(result),point['coord']))
    return result,{'kind':'detail_view','zoom_exact':exact(factor),'center_exact':[exact(x) for x in center],'additional_view_actions':1,'geometry_recompiled':False}


def blend_data(data,names,parameter):
    p,q=[native_point(data,name) for name in names]
    s=ex(parameter)
    if not 0<=s<=1:
        raise ValueError("The native blend parameter must lie in [0,1].")
    actual=sp.simplify((1-s)*p+s*q)
    cp,cq=mathematical_point(data,p),mathematical_point(data,q)
    direct=sp.simplify((1-s)*cp+s*cq)
    direct_native=mathematical_inverse(data,direct)
    result={"ids":names,"parameter_exact":exact(s),"parameter":float(s),
            "native_exact":[exact(x) for x in actual],
            "chart_exact":[exact(x) for x in mathematical_point(data,actual)],
            "chord_chart_exact":[exact(x) for x in direct],
            "chord_native_exact":[exact(x) for x in direct_native],
            "readings_exact":[exact(native_value(f,actual)) for f in data["source"]["readings"]],
            "chord_readings_exact":[exact(native_value(f,direct_native)) for f in data["source"]["readings"]]}
    if data["mode"]=="signed_square":
        centers,_,_=constants(data)
        T=matrix(field(data,"to_plot_matrix")); weights=[ex(w) for w in field(data,"weights")]
        a=T*(p-centers[0]);b=T*(q-p)
        breaks={sp.Rational(0),sp.Rational(1)}
        for ai,bi in zip(a,b):
            if bi!=0:
                r=sp.simplify(-ai/bi)
                if 0<r<1:breaks.add(r)
        breaks=sorted(breaks,key=float);segments=[]
        for lo,hi in zip(breaks,breaks[1:]):
            signs=[sp.sign(ai+bi*(lo+hi)/2) for ai,bi in zip(a,b)]
            def value(t):return sp.Matrix([sp.simplify(w*sg*(ai+bi*t)**2) for w,sg,ai,bi in zip(weights,signs,a,b)])
            derivative=sp.Matrix([sp.simplify(2*w*sg*bi*(ai+bi*lo)) for w,sg,ai,bi in zip(weights,signs,a,b)])
            p0,p2=value(lo),value(hi);p1=sp.simplify(p0+(hi-lo)*derivative/2)
            segments.append([[exact(x) for x in point] for point in [p0,p1,p2]])
        result["beziers"]=segments
    else:
        result["beziers"]=[[[exact(x) for x in cp],[exact(x) for x in (cp+cq)/2],[exact(x) for x in cq]]]
    return result


def signed_svg(data,R,C,selected,blend=None,view_settings=None):
    view=viewport(data);centers,minima,K=constants(data)
    R,C=ex(R),ex(C);r,c=R-minima[0],C-minima[1]
    lambdas=[ex(x) for x in field(data,"eigenvalues")]
    out=svg_header(view,"One native selection · two reading boundaries")
    if view_settings:out.append(f'<text x="18" y="44" class="small">Explicit {escape(view_settings["zoom_exact"])}× detail view · one additional view action</text>')
    out+=plot_clip()
    diamond=[(0,K),(K,0),(0,-K),(-K,0)]
    out += [f'<defs><clipPath id="legal"><polygon points="{points_attribute(view,diamond)}"/></clipPath></defs>',
            f'<polygon points="{points_attribute(view,diamond)}" fill="#f7f9fb" stroke="#b9c7d1" stroke-width="1.2"/>']
    for sx in [-1,1]:
        for sy in [-1,1]:
            poly=[(sp.Rational(0),sp.Rational(0)),(sx*K,0),(0,sy*K)]
            poly=clip_polygon(poly,sx,sy,r,True)
            poly=clip_polygon(poly,sx*lambdas[0],sy*lambdas[1],c,False)
            if poly:
                out.append(f'<polygon points="{points_attribute(view,poly)}" fill="{COLORS["green"]}"/>')
    out+=axes(view)
    out.append('<g clip-path="url(#legal)">')
    if r>=0:
        boundary=[(0,r),(r,0),(0,-r),(-r,0)]
        out.append(f'<polygon points="{points_attribute(view,boundary)}" class="first"/>')
    if c>=0 and all(x>0 for x in lambdas):
        boundary=[(0,c/lambdas[1]),(c/lambdas[0],0),(0,-c/lambdas[1]),(-c/lambdas[0],0)]
        out.append(f'<polygon points="{points_attribute(view,boundary)}" class="second"/>')
    if blend:
        endpoints=[mathematical_point(data,native_point(data,x)) for x in blend["ids"]]
        out.append(f'<polyline points="{points_attribute(view,endpoints)}" fill="none" stroke="#733c93" stroke-width="1.6" stroke-dasharray="3 4"/>')
        commands=[]
        for i,seg in enumerate(blend["beziers"]):
            p0,p1,p2=[xy(view,[num(x) for x in p]) for p in seg]
            if i==0:commands.append(f'M{p0[0]:.7f} {p0[1]:.7f}')
            commands.append(f'Q{p1[0]:.7f} {p1[1]:.7f} {p2[0]:.7f} {p2[1]:.7f}')
        out.append(f'<path d="{" ".join(commands)}" fill="none" stroke="#733c93" stroke-width="3"/>')
    out.append('</g>')
    probes=[(p['id'],[num(x) for x in p['coord_exact']]) for p in data['plot']['probes']]
    out+=label_points(view,probes,selected)
    if blend:
        actual=xy(view,[num(x) for x in blend['chart_exact']]);wrong=xy(view,[num(x) for x in blend['chord_chart_exact']])
        out.append(f'<circle cx="{actual[0]:.7f}" cy="{actual[1]:.7f}" r="7" fill="#733c93" stroke="white" stroke-width="1.5"/>')
        out.append(f'<rect x="{wrong[0]-6:.7f}" y="{wrong[1]-6:.7f}" width="12" height="12" fill="white" stroke="#733c93" stroke-width="2"/>')
        caption='Purple curve: native blend. Dotted chord / square: straight chart blend.'
    else:
        caption='One source ID selects the same native vector for both boundaries.'
    out+=quadrant_labels(view)
    out.append('</g>')
    out.append(f'<text x="20" y="574" class="small">{caption}</text>')
    out.append(f'<text x="20" y="596" class="small">Solid: q₁ ≥ {escape(exact(R))}. Dashed: q₂ ≤ {escape(exact(C))}. Green: both.</text></svg>')
    return '\n'.join(out)


def common_solutions(data,values):
    centers,minima,K=constants(data);A=matrix(data['source']['readings'][0]['A'])
    alpha=ex(field(data,'proportionality'));v1,v2=[ex(x) for x in values]
    a,b=sp.simplify(v1-minima[0]),sp.simplify((v2-minima[1])/alpha)
    d=centers[1]-centers[0];D=sp.simplify((d.T*A*d)[0])
    result={'values_exact':[exact(v1),exact(v2)],'radius_squared_exact':[exact(a),exact(b)],
            'D2_exact':exact(D),'kind':'empty','native_exact':[],'chart':[],'reason':''}
    if a<0 or b<0:
        result['reason']='A reading lies below its source-derived minimum.';return result
    if a>K:
        result['reason']='The first reading exceeds the declared source domain.';return result
    if D==0:
        if sp.simplify(a-b)!=0:
            result['reason']='The source anchors coincide, but the calibrated radii differ.';return result
        if a==0:
            solutions=[centers[0]];result['kind']='one'
        else:
            result['kind']='circle';result['reason']='Every native point on one calibrated ellipse is compatible.';return result
    else:
        tau=sp.simplify((a-b+D)/(2*D));h2=sp.simplify(a-tau*tau*D)
        J=sp.Matrix([[0,-1],[1,0]]);n=J*A*d;norm=sp.simplify((n.T*A*n)[0]);base=sp.simplify(centers[0]+tau*d)
        result.update(tau_exact=exact(tau),height_squared_exact=exact(h2),normal_exact=[exact(x) for x in n],base_exact=[exact(x) for x in base],normal_norm_squared_exact=exact(norm))
        if h2<0:
            result['reason']='The two calibrated circles have no common point.';return result
        if h2==0:
            solutions=[base];result['kind']='one'
        else:
            amplitude=sp.sqrt(h2/norm)
            solutions=[sp.simplify(base+amplitude*n),sp.simplify(base-amplitude*n)];result['kind']='two'
            result['amplitude_exact']=exact(amplitude)
    result['native_exact']=[[exact(x) for x in p] for p in solutions]
    result['chart']=[[float(sp.N(x)) for x in mathematical_point(data,p)] for p in solutions]
    result['verified_readings']=[[exact(native_value(f,p)) for f in data['source']['readings']] for p in solutions]
    if any(row!=result['values_exact'] for row in result['verified_readings']):
        raise AssertionError('A common native witness failed the original quadratic laws.')
    result['reason']='All common native states are shown; neither reading designates a unique state alone.'
    return result


def compatible_svg(data,values,solutions,halfplane=None):
    view=viewport(data);centers,minima,K=constants(data);alpha=ex(field(data,'proportionality'))
    anchors=[mathematical_point(data,c) for c in centers]
    out=svg_header(view,'Two readings · all possible common native selections')
    out+=plot_clip()
    h0=xy(view,anchors[0]);radius=view['scale']*math.sqrt(float(K))
    out += [f'<circle cx="{h0[0]:.7f}" cy="{h0[1]:.7f}" r="{radius:.7f}" fill="#f7f9fb" stroke="#b9c7d1"/>']+axes(view)
    for i,(a,r2) in enumerate(zip(anchors,[ex(x) for x in solutions['radius_squared_exact']])):
        if r2>=0:
            p=xy(view,a);r=view['scale']*math.sqrt(float(r2))
            out.append(f'<circle cx="{p[0]:.7f}" cy="{p[1]:.7f}" r="{r:.7f}" class="{"first" if i==0 else "second"}"/>')
    out += label_points(view,[('anchor 1',anchors[0]),('anchor 2',anchors[1])])
    if halfplane:
        f=sp.Matrix([ex(x) for x in halfplane[:2]])
        normal=matrix(field(data,'from_plot_matrix')).T*f
        translation=sp.Matrix([ex(x) for x in field(data,'translation')])
        constant=ex(halfplane[2])-(f.T*translation)[0]
        line=line_within(view,normal,constant)
        if len(line)==2:
            out.append(f'<polyline points="{points_attribute(view,line)}" fill="none" stroke="#733c93" stroke-width="1.7" stroke-dasharray="2 4"/>')
    for i,p in enumerate(solutions.get('chart',[])):
        px,py=xy(view,p)
        keep=solutions.get('allowed',[True]*len(solutions['chart']))[i]
        out.append(f'<circle cx="{px:.7f}" cy="{py:.7f}" r="6" fill="{"#16663b" if keep else "#9cabb6"}" stroke="white" stroke-width="1.5"/>')
        if not keep:out.append(f'<path d="M{px-8:.7f} {py-8:.7f} L{px+8:.7f} {py+8:.7f} M{px-8:.7f} {py+8:.7f} L{px+8:.7f} {py-8:.7f}" stroke="#733c93" stroke-width="2"/>')
        out.append(f'<text x="{px+10:.7f}" y="{py-8:.7f}">w{i+1}</text>')
    out.append('</g>')
    observation=f' Purple: ({halfplane[0]})x+({halfplane[1]})y&lt;{halfplane[2]}.' if halfplane else ''
    out.append(f'<text x="20" y="574" class="small">Solid: q₁ = {escape(str(values[0]))}. Dashed: q₂ = {escape(str(values[1]))}.{observation}</text>')
    extra=f" Added native observation retains {sum(solutions['allowed'])}." if halfplane else ' Both marked intersections satisfy both laws.' if solutions['kind']=='two' else ''
    out.append(f'<text x="20" y="596" class="small">Two-reading native answer: {escape(solutions["kind"])}.{escape(extra)}</text></svg>')
    return '\n'.join(out)


def cholesky_upper(A):
    a,b,c=A[0,0],A[0,1],A[1,1]
    return sp.Matrix([[sp.sqrt(a),b/sp.sqrt(a)],[0,sp.sqrt(c-b*b/a)]])


def native_viewport(data):
    centers,minima,K=constants(data);A=matrix(data['source']['readings'][0]['A']);inv=A.inv()
    ext=[math.sqrt(float(K*inv[i,i])) for i in range(2)]
    w,h,pad=data['plot']['width'],data['plot']['height'],data['plot'].get('padding',55)
    scale=min((w-2*pad)/(2*ext[0]),(h-2*pad)/(2*ext[1]))
    return dict(width=w,height=h,padding=pad,scale=scale,origin=[w/2-scale*float(centers[0][0]),h/2+scale*float(centers[0][1])],domain=[[float(centers[0][i])-ext[i],float(centers[0][i])+ext[i]] for i in range(2)])


def ellipse_element(view,center,B,r2,attributes):
    if r2<0:return ''
    px,py=xy(view,center);s=view['scale'];B=[[float(x) for x in row] for row in B.tolist()]
    transform=f'matrix({s*B[0][0]:.9f},{-s*B[1][0]:.9f},{s*B[0][1]:.9f},{-s*B[1][1]:.9f},{px:.9f},{py:.9f})'
    return f'<circle cx="0" cy="0" r="{math.sqrt(float(r2)):.9f}" transform="{transform}" vector-effect="non-scaling-stroke" {attributes}/>'


def native_svg(data,query,selected=None,blend=None,halfplane=None,first_metric=False):
    view=native_viewport(data);centers,minima,K=constants(data)
    basis=cholesky_upper(matrix(data['source']['readings'][0]['A'])) if first_metric else sp.eye(2)
    shift=centers[0] if first_metric else sp.zeros(2,1)
    def coordinates(p):return basis*(sp.Matrix(p)-shift)
    shown_centers=[coordinates(c) for c in centers]
    if first_metric:
        w,h,pad=data['plot']['width'],data['plot']['height'],data['plot'].get('padding',55)
        radius=math.sqrt(float(K));scale=min(w-2*pad,h-2*pad)/(2*radius)
        view=dict(width=w,height=h,padding=pad,scale=scale,origin=[w/2,h/2],domain=[[-radius,radius],[-radius,radius]])
    inverses=[cholesky_upper(matrix(f['A'])).inv() for f in data['source']['readings']]
    inverses=[basis*B for B in inverses]
    title='First reading faithful · both source conics' if first_metric else 'Faithful native coordinates · both source conics'
    out=svg_header(view,title)
    out+=plot_clip()
    out+=['<defs><clipPath id="native-legal">',ellipse_element(view,shown_centers[0],inverses[0],K,'fill="white"'),'</clipPath>']
    if query['kind']=='thresholds':
        r1,r2=[ex(x)-m for x,m in zip(query['values'],minima)]
        out+=['<mask id="joint-native"><rect width="100%" height="100%" fill="black"/>',ellipse_element(view,shown_centers[1],inverses[1],r2,'fill="white"')]
        if r1>0:out.append(ellipse_element(view,shown_centers[0],inverses[0],r1,'fill="black"'))
        out+=['</mask></defs>',f'<rect width="100%" height="100%" fill="{COLORS["green"]}" mask="url(#joint-native)" clip-path="url(#native-legal)"/>']
    else:
        r1,r2=[ex(x)-m for x,m in zip(query['values'],minima)];out+=['</defs>']
    out.append(ellipse_element(view,shown_centers[0],inverses[0],K,'fill="none" stroke="#b9c7d1" stroke-width="1.2"'))
    for i,(r,c,B) in enumerate(zip([r1,r2],shown_centers,inverses)):
        out.append(ellipse_element(view,c,B,r,f'class="{"first" if i==0 else "second"}"'))
    if blend:
        p,q=[coordinates(native_point(data,name)) for name in blend['ids']]
        out.append(f'<polyline points="{points_attribute(view,[p,q])}" fill="none" stroke="#733c93" stroke-width="2.5"/>')
    if query['kind']=='values':
        solutions=observation_filter(data,common_solutions(data,query['values']),halfplane)
        out+=label_points(view,[(f'w{i+1}',coordinates([ex(x) for x in row])) for i,row in enumerate(solutions['native_exact'])])
        if halfplane:
            f=sp.Matrix([ex(x) for x in halfplane[:2]])
            line=line_within(view,basis.inv().T*f,ex(halfplane[2])-(f.T*shift)[0])
            if len(line)==2:out.append(f'<polyline points="{points_attribute(view,line)}" fill="none" stroke="#733c93" stroke-width="1.7" stroke-dasharray="2 4"/>')
            for row,keep in zip(solutions['native_exact'],solutions['allowed']):
                if not keep:
                    x,y=xy(view,coordinates([ex(z) for z in row]));out.append(f'<path d="M{x-8:.7f} {y-8:.7f} L{x+8:.7f} {y+8:.7f} M{x-8:.7f} {y+8:.7f} L{x+8:.7f} {y-8:.7f}" stroke="#733c93" stroke-width="2"/>')
    else:
        out+=label_points(view,[(p['id'],coordinates([ex(x) for x in p['x']])) for p in data['source']['probes']],None if blend else selected)
    if blend:
        a=xy(view,coordinates([ex(x) for x in blend['native_exact']]));b=xy(view,coordinates([ex(x) for x in blend['chord_native_exact']]))
        out.append(f'<circle cx="{a[0]:.7f}" cy="{a[1]:.7f}" r="7" fill="#733c93" stroke="white" stroke-width="1.5"/><rect x="{b[0]-6:.7f}" y="{b[1]-6:.7f}" width="12" height="12" fill="white" stroke="#733c93" stroke-width="2"/>')
    if blend:
        same=all(sp.simplify(ex(a)-ex(b))==0 for a,b in zip(blend['native_exact'],blend['chord_native_exact']))
        caption='Native-blend disk and chord-inverse square coincide at this parameter.' if same else 'Disk: native blend. Square: inverse of the derived-view chord.'
    else:
        caption='One native vector is used for both conics.' if query['kind']=='thresholds' else 'Each candidate denotes the same native vector in every depiction.'
    out.append('</g>')
    op1,op2=('≥','≤') if query['kind']=='thresholds' else ('=','=')
    guide=f'Solid: q₁ {op1} {query["values"][0]}. Dashed: q₂ {op2} {query["values"][1]}.'
    if query['kind']=='thresholds':guide+=' Green: both.'
    out.append(f'<text x="20" y="574" class="small">{escape(guide)}</text>')
    out.append(f'<text x="20" y="596" class="small">{caption}</text></svg>')
    return '\n'.join(out)


def linked_svg(data,query,selected=None,halfplane=None,blend=None):
    centers,minima,K=constants(data);w,h=600,600;out=svg_header(dict(width=w,height=h),'Ordinary linked metric views · one persistent native ID')
    A1=matrix(data['source']['readings'][0]['A']);A1inv=A1.inv()
    for i,reading in enumerate(data['source']['readings']):
        L=cholesky_upper(matrix(reading['A']))
        cplot=L*(centers[0]-centers[i])
        extent_matrix=L*A1inv*L.T
        ext=[math.sqrt(float(K*extent_matrix[j,j])) for j in range(2)]
        pw,ph,pad=288,495,30
        scale=min((pw-2*pad)/(2*ext[0]),(ph-2*pad)/(2*ext[1]))
        offset=6+i*300
        view=dict(width=600,height=600,scale=scale,origin=[offset+pw/2-scale*float(cplot[0]),55+ph/2+scale*float(cplot[1])])
        out.append(f'<rect x="{offset}" y="45" width="{pw}" height="{ph}" fill="#fbfcfd" stroke="#cad5de"/>')
        operator=('≥' if i==0 else '≤') if query['kind']=='thresholds' else '='
        out.append(f'<text x="{offset+10}" y="66">{escape(reading.get("name",f"Reading {i+1}"))}: {"q₁" if i==0 else "q₂"} {operator} {escape(str(query["values"][i]))}</text>')
        out.append(f'<defs><clipPath id="pane{i}"><rect x="{offset}" y="70" width="{pw}" height="{ph-25}"/></clipPath></defs><g clip-path="url(#pane{i})">')
        r2=ex(query['values'][i])-minima[i]
        px,py=xy(view,(0,0))
        if r2>=0:
            out.append(f'<circle cx="{px:.7f}" cy="{py:.7f}" r="{scale*math.sqrt(float(r2)):.7f}" class="{"first" if i==0 else "second"}"/>')
        if query['kind']=='values':
            sol=observation_filter(data,common_solutions(data,query['values']),halfplane)
            ps=[(f'w{k+1}',L*(sp.Matrix([ex(x) for x in p])-centers[i])) for k,p in enumerate(sol['native_exact'])]
        else:
            ps=[(p['id'],L*(sp.Matrix([ex(x) for x in p['x']])-centers[i])) for p in data['source']['probes']]
        out+=label_points(view,ps,None if blend else selected)
        if blend:
            endpoints=[L*(native_point(data,name)-centers[i]) for name in blend['ids']]
            actual=L*(sp.Matrix([ex(x) for x in blend['native_exact']])-centers[i])
            counterfactual=L*(sp.Matrix([ex(x) for x in blend['chord_native_exact']])-centers[i])
            a,b=xy(view,actual),xy(view,counterfactual)
            out.append(f'<polyline points="{points_attribute(view,endpoints)}" fill="none" stroke="#733c93" stroke-width="2.5"/><circle cx="{a[0]:.7f}" cy="{a[1]:.7f}" r="7" fill="#733c93" stroke="white" stroke-width="1.5"/><rect x="{b[0]-6:.7f}" y="{b[1]-6:.7f}" width="12" height="12" fill="white" stroke="#733c93" stroke-width="2"/>')
        if halfplane:
            f=sp.Matrix([ex(x) for x in halfplane[:2]]);normal=L.inv().T*f;constant=ex(halfplane[2])-(f.T*centers[i])[0]
            line=line_within(view,normal,constant)
            if len(line)==2:out.append(f'<polyline points="{points_attribute(view,line)}" fill="none" stroke="#733c93" stroke-width="1.7" stroke-dasharray="2 4"/>')
            for (name,p),keep in zip(ps,sol['allowed']):
                if not keep:
                    x,y=xy(view,p);out.append(f'<path d="M{x-8:.7f} {y-8:.7f} L{x+8:.7f} {y+8:.7f} M{x-8:.7f} {y+8:.7f} L{x+8:.7f} {y-8:.7f}" stroke="#733c93" stroke-width="2"/>')
        out.append('</g>')
    out.append('<text x="20" y="574" class="small">Both panels fit one 600 × 600 allowance; source identity is prelinked.</text>')
    caption='Purple disk: same native blend. Square: derived-chord inverse.' if blend else 'The integrated figure is not assigned a free identity advantage.'
    out.append(f'<text x="20" y="596" class="small">{caption}</text></svg>')
    return '\n'.join(out)


def normalize_for_html(data,query,selected,blend,solution,halfplane=None,view_settings=None):
    centers,minima,K=constants(data)
    result=dict(data=data,query=query,selected=selected,blend=blend,solution=solution)
    result['halfplane']=halfplane
    result['view_settings']=view_settings
    result['numeric']={'centers':[[float(x) for x in c] for c in centers],
                       'minima':[float(x) for x in minima], 'budget':float(K),
                       'to_plot':[[num(x) for x in row] for row in field(data,'to_plot_matrix')],
                       'from_plot':[[num(x) for x in row] for row in field(data,'from_plot_matrix')],
                       'translation':[num(x) for x in field(data,'translation')]}
    if data['mode']=='signed_square':
        result['numeric'].update(weights=[num(x) for x in field(data,'weights')],eigenvalues=[num(x) for x in field(data,'eigenvalues')],V=[[num(x) for x in row] for row in field(data,'V')])
    if data['mode']=='common_metric_two_anchors':
        result['numeric']['alpha']=num(field(data,'proportionality'))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('compiled',type=Path)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--name',default='figure')
    parser.add_argument('--thresholds',nargs=2)
    parser.add_argument('--values',nargs=2)
    parser.add_argument('--select')
    parser.add_argument('--blend',nargs=2)
    parser.add_argument('--blend-parameter',default='1/2')
    parser.add_argument('--halfplane',nargs=3,metavar=('A','B','C'),help='Additional native observation A*x+B*y<C; never inferred from the two readings.')
    parser.add_argument('--zoom',help='Explicit detail-view magnification for a native blend; charged as one additional view action.')
    args=parser.parse_args()
    if bool(args.thresholds)==bool(args.values):
        parser.error('Supply exactly one of --thresholds R C or --values A B.')
    user_numbers=(args.thresholds or args.values)+(args.halfplane or [])+([args.blend_parameter] if args.blend else [])
    if any(not ex(value).is_Rational for value in user_numbers):
        parser.error('Query values, blend parameters, and native half-plane coefficients must be rational numbers for the exact offline controls.')
    if args.thresholds:args.thresholds=[exact(ex(value)) for value in args.thresholds]
    if args.values:args.values=[exact(ex(value)) for value in args.values]
    if args.halfplane:args.halfplane=[exact(ex(value)) for value in args.halfplane]
    if args.blend:args.blend_parameter=exact(ex(args.blend_parameter))
    data=json.loads(args.compiled.read_text());output=args.output or args.compiled.parent;output.mkdir(parents=True,exist_ok=True)
    # Match the compiler's admitted source defaults without changing its file.
    for i,reading in enumerate(data['source']['readings']):
        reading.setdefault('b',['0','0']);reading.setdefault('c','0');reading.setdefault('name',f'q{i+1}')
    data['source'].setdefault('probes',[])
    if args.halfplane and (data['mode']!='common_metric_two_anchors' or not args.values):
        parser.error('--halfplane requires a common-metric anonymous-values query.')
    if args.values and data['mode']!='common_metric_two_anchors':
        parser.error('Anonymous-value intersections require the common-metric two-anchor mode; generic conic intersections are not implemented.')
    if args.zoom and not args.blend:parser.error('--zoom requires a native blend.')
    if args.zoom and data['mode']!='signed_square':parser.error('--zoom is an explicit detail view of the signed-square chart; affine baselines retain their declared scale.')
    if args.blend and not args.thresholds:parser.error('--blend requires threshold qualification of one native selection; it is not an anonymous-value query.')
    if args.thresholds and not data['source']['probes']:
        parser.error('A named threshold selection requires at least one native source probe; anonymous-value queries do not.')
    if args.thresholds and not args.blend and not args.select:args.select=str(data['source']['probes'][0]['id'])
    if args.select and args.select not in {p['id'] for p in data['source']['probes']}:
        parser.error('The selected ID is not a native source probe.')
    query={'kind':'thresholds' if args.thresholds else 'values','values':args.thresholds or args.values}
    blend=blend_data(data,args.blend,args.blend_parameter) if args.blend else None
    view_settings=None
    if args.zoom:data,view_settings=zoomed_data(data,blend,args.zoom)
    solution=None
    if data['mode']=='signed_square' and args.thresholds:
        svg=signed_svg(data,*args.thresholds,args.select,blend,view_settings)
    elif data['mode']=='common_metric_two_anchors' and args.values:
        solution=observation_filter(data,common_solutions(data,args.values),args.halfplane);svg=compatible_svg(data,args.values,solution,args.halfplane)
    else:
        svg=native_svg(data,query,args.select,blend)
    query_record={'source_id':data['id'],'mode':data['mode'],'query':query,'selected_id':args.select,'blend':blend,'common_solutions':solution}
    query_record['source_compiled_sha256']=hashlib.sha256(args.compiled.read_bytes()).hexdigest()
    query_record['actual_viewport']=viewport(data) if (data['mode']=='signed_square' and args.thresholds) or (data['mode']=='common_metric_two_anchors' and args.values) else native_viewport(data)
    query_record['additional_native_observation']=args.halfplane
    query_record['view_settings']=view_settings
    if args.select:
        p=native_point(data,args.select)
        query_record['native_witness']=[exact(x) for x in p]
        query_record['readings']=[exact(native_value(f,p)) for f in data['source']['readings']]
    (output/(args.name+'.svg')).write_text(svg)
    (output/(args.name+'-native.svg')).write_text(native_svg(data,query,args.select,blend,args.halfplane))
    (output/(args.name+'-first-metric.svg')).write_text(native_svg(data,query,args.select,blend,args.halfplane,first_metric=True))
    (output/(args.name+'-linked.svg')).write_text(linked_svg(data,query,args.select,args.halfplane,blend))
    (output/(args.name+'-query.json')).write_text(json.dumps(query_record,indent=2)+'\n')
    template=Path(__file__).with_name('joint-viewer-template.html').read_text()
    payload=json.dumps(normalize_for_html(data,query,args.select,blend,solution,args.halfplane,view_settings)).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    if template.count('__JOINT_DATA__')!=1:
        raise ValueError('The complete viewer template requires one data insertion token.')
    (output/(args.name+'.html')).write_text(template.replace('__JOINT_DATA__',payload))
    print(json.dumps(query_record,indent=2))


if __name__=='__main__':
    main()
