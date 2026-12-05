#!/usr/bin/env python3
"""Independent exact verification of the Q195-02 compiler and delivered figures.

This program imports neither compile.py nor render.py. It derives source
identities, witnesses, exclusions, and physical inequalities independently.
Boundary checks exercise the two programs only through their CLI interfaces.

Usage: python3 verify.py --output verification.json
"""
from __future__ import annotations

import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

import sympy as sp

ROOT = Path(__file__).resolve().parent
X, Y, T, U, VISIBLE_V = sp.symbols('x y t u v', real=True)


def e(value):
    return sp.sympify(str(value), locals={'x': X, 'y': Y, 't': T, 'u': U, 'v': VISIBLE_V})


def exact(value):
    return sp.sstr(sp.simplify(value))


def mat(values):
    return sp.Matrix([[e(x) for x in row] for row in values])


def vec(values):
    return sp.Matrix([e(x) for x in values])


def require(condition, message):
    if condition is not True and condition != sp.true:
        raise AssertionError(message)


def eq(a, b):
    def zero(value):
        simplified=sp.simplify(value)
        if simplified==0:return True
        # Nested real radicals in a generalized eigenbasis may need exact
        # denesting; numerical closeness is never accepted as an identity.
        return sp.simplify(sp.sqrtdenest(simplified))==0
    if isinstance(a, sp.MatrixBase) or isinstance(b, sp.MatrixBase):
        return all(zero(z) for z in a-b)
    return zero(a-b)


def hash_file(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text())


def source_forms(source):
    result = []
    for reading in source['readings']:
        A, b, c = mat(reading['A']), vec(reading.get('b', [0, 0])), e(reading.get('c', 0))
        require(A == A.T and A[0,0] > 0 and A.det() > 0, 'Source quadratic is not positive definite')
        h = -A.inv()*b
        m = sp.simplify(c + (b.T*h)[0])
        result.append(dict(A=A,b=b,c=c,h=h,m=m))
    return result


def q(form, point):
    return sp.expand((point.T*form['A']*point)[0]+2*(form['b'].T*point)[0]+form['c'])


def root_bounds(value, tolerance=sp.Rational(1, 10**35)):
    """Independent rational bisection; no decimal-isqrt code is reused."""
    value=sp.Rational(value)
    require(value >= 0, 'A root interval requires a nonnegative rational')
    lo,hi=sp.Rational(0),max(sp.Rational(1),value)
    while hi-lo>tolerance:
        middle=(lo+hi)/2
        if middle*middle == value:
            return middle,middle
        if middle*middle < value:
            lo=middle
        else:
            hi=middle
    return lo,hi


def independently_plot(data, point):
    forms=source_forms(data['source'])
    if data['mode']=='signed_square':
        V=mat(data['math']['V'])
        lambdas=[e(x) for x in data['math']['eigenvalues']]
        modes=V.inv()*(point-forms[0]['h'])
        r=sp.simplify(q(forms[0],point)-forms[0]['m'])
        c=sp.simplify(q(forms[1],point)-forms[1]['m'])
        # Derive contributions from the two native values, independently of
        # the compiler's direct mode-squaring implementation.
        contributions=[sp.simplify((lambdas[1]*r-c)/(lambdas[1]-lambdas[0])),
                       sp.simplify((c-lambdas[0]*r)/(lambdas[1]-lambdas[0]))]
        return sp.Matrix([sp.sign(modes[i])*contributions[i] for i in range(2)])
    if data['mode']=='common_metric_two_anchors':
        return sp.simplify(mat(data['math']['to_plot_matrix'])*(point-forms[0]['h']))
    return point


def independently_inverse(data, plotted):
    forms=source_forms(data['source'])
    if data['mode']=='signed_square':
        V=mat(data['math']['V'])
        weights=[(V[:,i].T*forms[0]['A']*V[:,i])[0] for i in range(2)]
        modes=sp.Matrix([sp.sign(plotted[i])*sp.sqrt(sp.Abs(plotted[i])/weights[i]) for i in range(2)])
        return sp.simplify(forms[0]['h']+V*modes)
    if data['mode']=='common_metric_two_anchors':
        return sp.simplify(forms[0]['h']+mat(data['math']['to_plot_matrix']).inv()*plotted)
    return plotted


def verify_compiled(source_path, compiled_path, check_hash=True):
    source,data=load(source_path),load(compiled_path)
    require(data['source']==source,'Compiled source differs from source file')
    if check_hash:
        require(data['certificate']['source_sha256']==hash_file(source_path),'Source hash mismatch')
        require(data['certificate']['compiler_sha256']==hash_file(ROOT/'compile.py'),'Compiler hash mismatch')
    forms=source_forms(source)
    z=sp.Matrix([X,Y])
    require(eq(e(data['math']['domain_q1_max_exact']),e(source['q1_max'])), 'Compiled domain bound differs from the source')
    require(eq(e(data['math']['domain_budget_exact']),e(source['q1_max'])-forms[0]['m']), 'Compiled domain budget is wrong')
    for i,form in enumerate(forms):
        require(eq(form['h'],vec(data['math']['centers'][i])),'Incorrect derived center')
        require(eq(form['m'],e(data['math']['minima'][i])),'Incorrect derived minimum')
        reconstructed=form['m']+((z-form['h']).T*form['A']*(z-form['h']))[0]
        require(eq(q(form,z),reconstructed),'Completion-of-square polynomial identity failed')
    alpha=sp.simplify(forms[1]['A'][0,0]/forms[0]['A'][0,0])
    compatible=eq(forms[1]['A'],alpha*forms[0]['A'])
    require(compatible==data['certificate']['common_metric_compatible'],'Metric compatibility classification failed')
    if data['mode']=='signed_square':
        require(not compatible and eq(forms[0]['h'],forms[1]['h']),'Incorrect signed-square applicability')
        V=mat(data['math']['V'])
        W=sp.diag(*[e(x) for x in data['math']['weights']])
        lambdas=[e(x) for x in data['math']['eigenvalues']]
        require(eq(V.T*forms[0]['A']*V,W),'First weighted congruence identity failed')
        require(eq(V.T*forms[1]['A']*V,W*sp.diag(*lambdas)),'Second weighted congruence identity failed')
        require(lambdas[0]<lambdas[1],'Generalized eigenvalue order is wrong')
        require(eq(mat(data['math']['to_plot_matrix'])*V,sp.eye(2)),'Incorrect mode-coordinate inverse')
        require(eq(mat(data['math']['from_plot_matrix']),V),'Incorrect native inverse matrix')
    elif data['mode']=='common_metric_two_anchors':
        require(compatible,'Common metric falsely asserted')
        L=mat(data['math']['to_plot_matrix'])
        require(eq(L.T*L,forms[0]['A']),'Common metric identity failed')
        require(eq(e(data['math']['proportionality']),alpha),'Common metric scale is wrong')
        require(eq(mat(data['math']['from_plot_matrix'])*L,sp.eye(2)),'Common metric inverse failed')
        for i,anchor in enumerate(data['plot']['anchors']):
            expected=L*(forms[i]['h']-forms[0]['h'])
            require(eq(expected,vec(anchor['coord_exact'])),'Anchor was not derived from native center')
        d=forms[1]['h']-forms[0]['h']
        require(eq((d.T*forms[0]['A']*d)[0],e(data['math']['anchor_separation_squared_exact'])),
                'Common anchor separation is wrong')
    elif data['mode']=='native_conic_overlay':
        require(not compatible and not eq(forms[0]['h'],forms[1]['h']),'Incorrect conic-overlay applicability')
        require(eq(mat(data['math']['to_plot_matrix']),sp.eye(2)),'Native overlay changed native coordinates')
    else:
        raise AssertionError('Unknown compiled mode')
    native={p['id']:vec(p['x']) for p in source['probes']}
    require(len(data['plot']['probes'])==len(native),'Missing compiled probes')
    for item in data['plot']['probes']:
        point=native[item['id']]
        plotted=independently_plot(data,point)
        require(eq(plotted,vec(item['coord_exact'])),'Compiled probe position is wrong')
        require(eq(independently_inverse(data,plotted),point),'Native inverse failed')
        require(eq(vec(data['math']['coordinate_expressions']).subs({X:point[0],Y:point[1]}),plotted),
                'Printed coordinate expression disagrees with independently derived point')
        require(eq(vec(data['math']['inverse_expressions']).subs({U:plotted[0],VISIBLE_V:plotted[1]}),point),
                'Printed native inverse expression is wrong')
        require(all(eq(q(form,point),e(value)) for form,value in zip(forms,item['readings_exact'])),
                'Compiled probe readings disagree with native polynomials')
    return dict(source=Path(source_path).name,mode=data['mode'],probes_checked=len(native),
                coefficient_identities=True,native_inverses=True,
                source_sha256=hash_file(source_path),compiled_sha256=hash_file(compiled_path))


def solve_common(source,values):
    forms=source_forms(source)
    A=forms[0]['A'];alpha=sp.simplify(forms[1]['A'][0,0]/A[0,0])
    require(eq(forms[1]['A'],alpha*A),'Two-circle solver applied to incompatible forms')
    a=sp.simplify(values[0]-forms[0]['m'])
    b=sp.simplify((values[1]-forms[1]['m'])/alpha)
    if a<0 or b<0 or values[0]>e(source['q1_max']):
        return dict(kind='empty',solutions=[])
    d=forms[1]['h']-forms[0]['h'];D2=sp.simplify((d.T*A*d)[0])
    if D2==0:
        if a!=b:return dict(kind='empty',solutions=[])
        if a==0:return dict(kind='one',solutions=[forms[0]['h']])
        return dict(kind='circle',solutions=[])
    tau=sp.simplify((a-b+D2)/(2*D2))
    n=sp.Matrix([[0,-1],[1,0]])*A*d
    N2=sp.simplify((n.T*A*n)[0])
    require(eq(N2,A.det()*D2),'Metric-normal identity failed')
    require(eq((d.T*A*n)[0],0),'Metric-normal is not perpendicular')
    base=sp.simplify(forms[0]['h']+tau*d)
    H=sp.simplify(a-tau*tau*D2)
    candidate_line=base+T*n
    # Completeness: subtracting the two equations restricts all solutions to
    # this line; the remaining equation is exactly N2*t²-H=0.
    require(eq(q(forms[0],candidate_line)-values[0],N2*T*T-H),'Restricted first polynomial is wrong')
    require(eq((q(forms[1],candidate_line)-values[1])/alpha,
               q(forms[0],candidate_line)-values[0]),'Eliminating the two native equations failed')
    if H<0:return dict(kind='empty',solutions=[],D2=D2,H=H)
    if H==0:return dict(kind='one',solutions=[base],D2=D2,H=H)
    amplitude=sp.sqrt(H/N2)
    solutions=[sp.simplify(base+amplitude*n),sp.simplify(base-amplitude*n)]
    for point in solutions:
        require(all(eq(q(form,point),value) for form,value in zip(forms,values)),
                'A common witness fails a native reading')
    return dict(kind='two',solutions=solutions,D2=D2,H=H,normal=n,base=base,tau=tau)


def same_points(left,right):
    return len(left)==len(right) and all(any(eq(p,q) for q in right) for p in left)


def verify_main(data):
    forms=source_forms(data['source'])
    points={p['id']:vec(p['x']) for p in data['source']['probes']}
    require(eq(q(forms[0],points['P']),10) and eq(q(forms[1],points['P']),26),'Main joint witness wrong')
    aliases=[p for p in points.values() if q(forms[0],p)==10 and q(forms[1],p)==26]
    require(len(aliases)==4 and len({tuple(p) for p in aliases})==4,'Four distinct joint-value aliases not present')
    require(q(forms[0],points['J'])<9 and q(forms[1],points['J'])<=30,'Target-only exclusion missing')
    require(q(forms[0],points['Z'])>=9 and q(forms[1],points['Z'])>30,'Budget-only exclusion missing')
    s=sp.Rational(str(data['plot']['scale']))
    eta=e(data['plot']['endpoint_error_exact'])
    lambdas=[e(x) for x in data['math']['eigenvalues']]
    norm_squares=[sp.Rational(2),sum(x*x for x in lambdas)]
    thresholds=[sp.Rational(9),sp.Rational(30)]
    margins=[]
    for name,point in points.items():
        values=[sp.simplify(q(form,point)) for form in forms]
        margin_squares=[sp.simplify(s*s*(value-threshold)**2/norm2)
                        for value,threshold,norm2 in zip(values,thresholds,norm_squares)]
        require(all(margin>4*eta*eta for margin in margin_squares),
                'A main named-probe side test lacks the claimed 2eta margin')
        margins.append(dict(id=name,readings=[exact(x) for x in values],
                            joint=bool(values[0]>=9 and values[1]<=30),
                            side_distance_lower_squared=[exact(x) for x in margin_squares],
                            side_distance_lower_pixels=[float(sp.sqrt(x)) for x in margin_squares]))
    positions=[independently_plot(data,p) for p in points.values()]
    separation_squared=min(sp.simplify(s*s*((p-r).T*(p-r))[0]) for p,r in combinations(positions,2))
    require(separation_squared>4*eta*eta,'Two named probe centers are unresolved')
    return dict(four_native_aliases_verified=True,both_thresholds_independently_essential=True,
                per_probe_predicates=margins,
                center_separation_lower_pixels=float(sp.sqrt(separation_squared)),
                side_test_error_budget_pixels=exact(2*eta),
                physical_assumption='Each selected point and threshold boundary is localized within eta; relative side error is at most 2 eta, including allocated rendering error.')


def verify_blend(data,query):
    forms=source_forms(data['source']);points={p['id']:vec(p['x']) for p in data['source']['probes']}
    p,r=points['J'],points['K'];native=sp.simplify((1-T)*p+T*r)
    require(eq(native,sp.Matrix([3-2*T,-1])),'Native blend formula is wrong')
    values=[sp.expand(q(form,native)) for form in forms]
    require(eq(values[0],4*T*T-4*T+2) and eq(values[1],20*T*T-4*T+2),'Native blend readings are wrong')
    low=(2-sp.sqrt(2))/4;high=(2+sp.sqrt(2))/4;budget_top=(1+sp.sqrt(46))/10
    require(eq(values[0].subs(T,low),sp.Rational(3,2)) and eq(values[0].subs(T,high),sp.Rational(3,2)),
            'Target roots are wrong')
    require(eq(values[1].subs(T,budget_top),11),'Budget root is wrong')
    r2lo,r2hi=root_bounds(2);r46lo,r46hi=root_bounds(46)
    require((2-r2hi)/4>0 and (2-r2lo)/4 < (1+r46lo)/10,
            'Lower target root is not below the budget root')
    require((1+r46hi)/10 < (2+r2lo)/4 and (2+r2hi)/4 < 1,
            'Budget root is not below the upper target root')
    result=query['blend'];require(result is not None,'Missing rendered native blend')
    parameter=e(result['parameter_exact'])
    require(eq(vec(result['native_exact']),native.subs(T,parameter)),'Rendered native blend witness wrong')
    actual=independently_plot(data,native.subs(T,parameter))
    require(eq(actual,vec(result['chart_exact'])),'Native blend was plotted incorrectly')
    endpoints=[independently_plot(data,point) for point in [p,r]]
    chord=(1-parameter)*endpoints[0]+parameter*endpoints[1]
    require(eq(chord,vec(result['chord_chart_exact'])),'Counterfactual chord point wrong')
    require(eq(independently_inverse(data,chord),vec(result['chord_native_exact'])),'Chord native readback wrong')
    require(eq(vec(result['native_exact']),sp.Matrix([2,-1])) and eq(actual,sp.Matrix([sp.Rational(1,2)]*2)),
            'The midpoint counterexample changed')
    require(eq(chord,sp.ones(2,1)),'The chord midpoint is wrong')
    require([q(f,independently_inverse(data,chord)) for f in forms]==[2,10],
            'The chord was not a different qualifying native command')
    chord_t=(1-T)*endpoints[0]+T*endpoints[1]
    chord_values=[chord_t[0]+chord_t[1],chord_t[0]+9*chord_t[1]]
    require(eq(chord_values[0],2) and eq(chord_values[1],2+16*T),'Chord values are wrong')
    require(eq(chord_values[1].subs(T,sp.Rational(9,16)),11),'Chord cutoff wrong')
    # Independent source-domain count for every pair of named commands.
    V=mat(data['math']['V']);W=[e(x) for x in data['math']['weights']]
    maximum_pieces=0;pair_count=0
    for start,end in combinations(points.values(),2):
        a=V.inv()*(start-forms[0]['h']);b=V.inv()*(end-start)
        crossings={sp.Rational(0),sp.Rational(1)}
        for ai,bi in zip(a,b):
            if bi != 0:
                crossing=sp.simplify(-ai/bi)
                if 0<crossing<1:crossings.add(crossing)
        cuts=sorted(crossings,key=lambda x:float(x));maximum_pieces=max(maximum_pieces,len(cuts)-1);pair_count+=1
        require(len(cuts)-1<=3,'A planar blend has more than three sign intervals')
        for lo,hi in zip(cuts,cuts[1:]):
            signs=[sp.sign(ai+bi*(lo+hi)/2) for ai,bi in zip(a,b)]
            chart=sp.Matrix([sp.expand(w*sign*(ai+bi*T)**2) for w,sign,ai,bi in zip(W,signs,a,b)])
            absolute=[sign*value for sign,value in zip(signs,chart)]
            native_curve=(1-T)*start+T*end
            require(eq(sum(absolute)+forms[0]['m'],q(forms[0],native_curve)), 'A blend piece lost the first reading')
            require(eq(absolute[0]+9*absolute[1]+forms[1]['m'],q(forms[1],native_curve)), 'A blend piece lost the second reading')
    return dict(native_reading_polynomials=[exact(x) for x in values],
                native_feasible_interval=['0',exact(low)],budget_upper_root=exact(budget_top),
                counterfactual_chord_feasible_interval=['0','9/16'],
                midpoint_native=[exact(x) for x in native.subs(T,sp.Rational(1,2))],
                midpoint_chart=[exact(x) for x in actual],native_blend_pair_count=pair_count,
                maximum_pieces_verified=maximum_pieces,
                physical_note='Global and detail view margins are evaluated with each figure actual viewport; exact equality is not inferred from raster contact.')


def verify_fresh(data,selection,query):
    source=data['source'];forms=source_forms(source)
    require(selection['source_sha256']==data['certificate']['source_sha256'],'Fresh source freeze mismatch')
    require(selection['compiler_freeze_sha256']==data['certificate']['compiler_sha256'],'Compiler freeze mismatch')
    require(selection['compiled_figure_sha256']==hash_file(ROOT/'fresh-compiled.json'),'Fresh figure freeze mismatch')
    values=[e(x) for x in selection['anonymous_query']['readings']]
    answer=solve_common(source,values)
    require(answer['kind']=='two','Fresh case did not produce two common witnesses')
    expected=[sp.Matrix([1,1]),sp.Matrix([sp.Rational(3,14),-sp.Rational(15,7)])]
    require(same_points(answer['solutions'],expected),'Fresh common witness set is incomplete or wrong')
    require(same_points(answer['solutions'],[vec(p) for p in query['common_solutions']['native_exact']]),
            'Rendered anonymous native candidates disagree with the source')
    require(eq(answer['D2'],14) and eq(answer['H'],sp.Rational(363,56)), 'Fresh intersection invariants wrong')
    exclusion=solve_common(source,[sp.Rational(1),sp.Rational(1)])
    require(exclusion['kind']=='empty','The exclusion pair has a common native witness')
    h1,h2=forms[0]['h'],forms[1]['h'];d=h2-h1
    alone1=h1+sp.Matrix([1/sp.sqrt(2),0]);alone2=h2-d/sp.sqrt(14)
    require(eq(q(forms[0],alone1),1) and q(forms[0],alone1)<=16,'First report is not individually attainable')
    require(eq(q(forms[1],alone2),1),'Second report is not individually attainable')
    require(eq(q(forms[0],alone2),(sp.sqrt(14)-1)**2),'Second-only witness has incorrect first response')
    require(sp.simplify(16-q(forms[0],alone2)).is_positive,'Second-only witness is outside legal domain')
    flags=[bool(-2*p[0]-3*p[1] < sp.Rational(1,2)) for p in answer['solutions']]
    remaining=[p for p,keep in zip(answer['solutions'],flags) if keep]
    require(same_points(remaining,[sp.Matrix([1,1])]),'The extra actual observation does not isolate the stated state')
    Dlo,Dhi=root_bounds(14);alo,ahi=root_bounds(values[0]);blo,bhi=root_bounds(values[1]);hlo,hhi=root_bounds(answer['H'])
    s=sp.Rational(str(data['plot']['scale']));eta=e(data['plot']['endpoint_error_exact'])
    lower={'two_witness_separation_lower_pixels':2*hlo*s,
           'external_circle_intersection_margin_lower_pixels':(alo+blo-Dhi)*s,
           'internal_circle_intersection_margin_lower_pixels':(Dlo-ahi+blo)*s,
           'exclusion_circle_separation_lower_pixels':(Dlo-2)*s}
    for key,bound in lower.items():
        require(bound>=e(selection['physical'][key]),f'Independent physical bound does not certify {key}')
    require(lower['two_witness_separation_lower_pixels']>2*eta,'Two fresh witnesses are unresolved')
    require(all(bound>6*eta for key,bound in lower.items() if key!='two_witness_separation_lower_pixels'),
            'A fresh circle-triangle condition is not robust to six endpoint-error units')
    return dict(anonymous_readings=[exact(x) for x in values],
                complete_native_witnesses=[[exact(x) for x in p] for p in answer['solutions']],
                exclusion_individually_attainable_but_jointly_empty=True,
                actual_extra_observation='-2*x-3*y < 1/2',remaining_native_witnesses=[[exact(x) for x in p] for p in remaining],
                physical_lower_bounds={key:float(value) for key,value in lower.items()},
                circle_triangle_error_bound_pixels=exact(6*eta),
                binding_qualification='These are possible common states; actual common provenance is an explicit source/observation assumption.')


def svg_root(path):
    return ET.parse(path).getroot()


def svg_nodes(path,tag):
    return [node for node in svg_root(path).iter() if node.tag.split('}')[-1]==tag]


def actual_view(data,query):
    return query.get('actual_viewport',data['plot'])


def screen_point(view,point):
    s=sp.Rational(str(view['scale']));origin=[sp.Rational(str(x)) for x in view['origin']]
    return sp.Matrix([origin[0]+s*point[0],origin[1]-s*point[1]])


def near(actual,expected,tolerance=sp.Rational(1,100000)):
    distance2=sp.simplify(((actual-expected).T*(actual-expected))[0])
    verdict=sp.simplify(tolerance*tolerance-distance2)
    require(verdict.is_nonnegative is True or verdict >= 0,'Actual SVG coordinates exceed the verified rounding bound')


def verify_svg(data,query,path):
    view=actual_view(data,query);mode=data['mode'];circles=svg_nodes(path,'circle')
    compiled_path=ROOT/('main-compiled.json' if data['id']==load(ROOT/'main-compiled.json')['id'] else 'fresh-compiled.json')
    require(query['source_compiled_sha256']==hash_file(compiled_path),'Figure query uses a stale compiled source')
    report=dict(file=Path(path).name,sha256=hash_file(path),pixel_rounding_tolerance='1/100000')
    if mode=='signed_square':
        named=[node for node in circles if node.attrib.get('fill')=='#132637' and node.attrib.get('r') in ['3.5','6']]
        expected=[]
        for probe in data['source']['probes']:
            point=screen_point(view,independently_plot(data,vec(probe['x'])))
            if 0<=point[0]<=view['width'] and 35<=point[1]<=view['height']-35:
                expected.append(point)
        require(len(named)==len(expected),'Visible named marker count differs from expected viewport')
        for node,point in zip(named,expected):near(vec([node.attrib['cx'],node.attrib['cy']]),point)
        report['visible_named_markers_checked']=len(named)
        if query.get('blend'):
            pieces=query['blend']['beziers']
            curves=[node for node in svg_nodes(path,'path') if node.attrib.get('stroke')=='#733c93' and node.attrib.get('stroke-width')=='3']
            require(len(curves)==1,'Missing native blend curve')
            numbers=[sp.Rational(x) for x in re.findall(r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?',curves[0].attrib['d'])]
            expected_control=[]
            for i,piece in enumerate(pieces):
                controls=[vec(p) for p in piece]
                if i==0:expected_control.extend([screen_point(view,controls[0])])
                expected_control.extend([screen_point(view,controls[1]),screen_point(view,controls[2])])
            require(len(numbers)==2*len(expected_control),'SVG native curve has unexpected control count')
            for i,point in enumerate(expected_control):near(sp.Matrix(numbers[2*i:2*i+2]),point)
            report['native_curve_control_points_checked']=len(expected_control)
            # At the midpoint, compare both native and counterfactual commands.
            s=sp.Rational(str(view['scale']));eta=e(data['plot']['endpoint_error_exact'])
            R,C=[e(x) for x in query['query']['values']]
            actual=vec(query['blend']['chart_exact']);chord=vec(query['blend']['chord_chart_exact'])
            margins=[]
            for p in [actual,chord]:
                vals=[sp.Abs(p[0])+sp.Abs(p[1]),sp.Abs(p[0])+9*sp.Abs(p[1])]
                margins.append([sp.simplify(s*s*(vals[0]-R)**2/2),sp.simplify(s*s*(vals[1]-C)**2/82)])
            report['blend_relative_side_margins_squared']=[[exact(z) for z in row] for row in margins]
            report['all_blend_side_tests_resolved_at_2eta']=all(z>4*eta*eta for row in margins for z in row)
            settings=query.get('view_settings')
            if settings:
                require(settings['geometry_recompiled'] is False,'Zoom changed the compiled native geometry')
                require(settings['additional_view_actions']==1,'Detail view was not charged')
                report['additional_detail_view_actions']=1
    elif mode=='common_metric_two_anchors' and query['query']['kind']=='values':
        forms=source_forms(data['source']);L=mat(data['math']['to_plot_matrix'])
        anchors=[sp.simplify(L*(form['h']-forms[0]['h'])) for form in forms]
        named=[node for node in circles if node.attrib.get('fill')=='#132637' and node.attrib.get('r')=='3.5']
        require(len(named)==2,'Missing source-derived anchors')
        for node,point in zip(named,anchors):near(vec([node.attrib['cx'],node.attrib['cy']]),screen_point(view,point))
        values=[e(x) for x in query['query']['values']];answer=solve_common(data['source'],values)
        witnesses=[node for node in circles if node.attrib.get('fill') in ['#16663b','#9cabb6'] and node.attrib.get('r')=='6']
        require(len(witnesses)==len(answer['solutions']),'SVG dropped or invented a common witness')
        for node,point in zip(witnesses,answer['solutions']):
            near(vec([node.attrib['cx'],node.attrib['cy']]),screen_point(view,L*(point-forms[0]['h'])))
        if query.get('additional_native_observation'):
            aa,bb,cc=[e(x) for x in query['additional_native_observation']]
            flags=[bool(aa*p[0]+bb*p[1]<cc) for p in answer['solutions']]
            require(flags==query['common_solutions']['allowed'],'Rendered additional-observation flags are wrong')
            require(same_points([p for p,keep in zip(answer['solutions'],flags) if keep],
                                [vec(p) for p in query['common_solutions']['remaining_native_exact']]),
                    'Rendered refined witness list is wrong')
            for node,flag in zip(witnesses,flags):
                require(node.attrib['fill']==('#16663b' if flag else '#9cabb6'),'Refined witness visual status is wrong')
        alpha=e(data['math']['proportionality']);s=sp.Rational(str(view['scale']))
        for i,klass in enumerate(['first','second']):
            outline=[node for node in circles if node.attrib.get('class')==klass]
            r2=values[i]-forms[i]['m']
            if i==1:r2/=alpha
            require(len(outline)==(1 if r2>=0 else 0),'Missing or spurious reading circle')
            if outline:
                near(vec([outline[0].attrib['cx'],outline[0].attrib['cy']]),screen_point(view,anchors[i]))
                near(sp.Matrix([e(outline[0].attrib['r']),0]),sp.Matrix([s*sp.sqrt(r2),0]))
        report.update(anchors_checked=2,common_witness_markers_checked=len(witnesses),reading_circles_checked=2)
    return report


def run_cli(arguments):
    result=subprocess.run([sys.executable,*[str(x) for x in arguments]],text=True,capture_output=True)
    if result.returncode:
        raise AssertionError('CLI failure: '+result.stderr[-3000:])
    return result


def boundary_checks():
    base_resources={'width':600,'height':600,'padding':55,'endpoint_error':'1'}
    cases=[
        ('irrational_modes',{'readings':[{'name':'I','A':[['2','1'],['1','3']]},{'name':'II','A':[['4','1'],['1','2']]}],
                              'q1_max':'20','probes':[{'id':'a','x':['1','0']},{'id':'b','x':['0','1']},{'id':'c','x':['2','-1']}]}),
        ('shifted_conic',{'readings':[{'name':'I','A':[['2','1'],['1','2']],'b':['0','3'],'c':'6'},
                                    {'name':'II','A':[['4','1'],['1','1']],'b':['1','2'],'c':'5'}],
                         'q1_max':'30','probes':[{'id':'a','x':['0','0']}]}),
        ('coincident',{'readings':[{'name':'I','A':[['1','0'],['0','1']]},
                                  {'name':'II','A':[['2','0'],['0','2']],'c':'3'}],
                       'q1_max':'4','probes':[{'id':'o','x':['0','0']},{'id':'a','x':['1','0']}]}),
        ('tangent',{'readings':[{'name':'I','A':[['1','0'],['0','1']]},
                               {'name':'II','A':[['1','0'],['0','1']],'b':['-2','0'],'c':'4'}],
                    'q1_max':'9','probes':[{'id':'o','x':['0','0']},{'id':'a','x':['1','0']}]})]
    results=[]
    with TemporaryDirectory(prefix='q195-joint-verify-') as directory:
        folder=Path(directory)
        for name,source in cases:
            source['id']=name;source['resources']=base_resources
            source_path=folder/(name+'.json');compiled_path=folder/(name+'-compiled.json')
            source_path.write_text(json.dumps(source))
            run_cli([ROOT/'compile.py',source_path,'--output',compiled_path])
            result=verify_compiled(source_path,compiled_path)
            data=load(compiled_path)
            if name=='irrational_modes':
                require(data['mode']=='signed_square','Irrational case selected wrong geometry')
                require(eq(e(data['math']['eigenvalues'][0]),(7-sp.sqrt(14))/5),'Irrational eigenvalue wrong')
            if name=='shifted_conic':
                require(data['mode']=='native_conic_overlay','Shifted incompatible case selected wrong geometry')
                run_cli([ROOT/'render.py',compiled_path,'--output',folder,'--name',name,'--thresholds','2','10','--select','a'])
                rejected=subprocess.run([sys.executable,str(ROOT/'render.py'),str(compiled_path),'--values','1','1'],text=True,capture_output=True)
                require(rejected.returncode!=0 and 'common-metric' in rejected.stderr,'Unsupported anonymous conic CLI query was not rejected')
            if name in ['coincident','tangent']:
                observed=[(['1','5'],'circle'),(['0','3'],'one'),(['1','7'],'empty')] if name=='coincident' else [(['1','1'],'one')]
                branches=[]
                for index,(values,kind) in enumerate(observed):
                    label=f'{name}-{index}'
                    run_cli([ROOT/'render.py',compiled_path,'--output',folder,'--name',label,'--values',*values])
                    answer=solve_common(source,[e(x) for x in values]);record=load(folder/(label+'-query.json'))
                    require(answer['kind']==kind and record['common_solutions']['kind']==kind,'Coincident/tangent branch is wrong')
                    require(same_points(answer['solutions'],[vec(p) for p in record['common_solutions']['native_exact']]),'Boundary native witness differs')
                    branches.append(kind)
                result['anonymous_branches_checked']=branches
            results.append(result)
        # One three-piece rendered path checks the sign-changing code path that
        # the main J-to-K example does not exercise.
        source=load(ROOT/'main-source.json')
        negative_id=next(p['id'] for p in source['probes'] if eq(vec(p['x']),sp.Matrix([-7,3])))
        run_cli([ROOT/'render.py',ROOT/'main-compiled.json','--output',folder,'--name','three-piece',
                 '--thresholds','3/2','11','--blend','M',negative_id,'--blend-parameter','1/4'])
        record=load(folder/'three-piece-query.json')
        require(len(record['blend']['beziers'])==3,'Sign-changing native blend did not yield three pieces')
        data=load(ROOT/'main-compiled.json');forms=source_forms(source)
        points={p['id']:vec(p['x']) for p in source['probes']};p,r=points['M'],points[negative_id]
        V=mat(data['math']['V']);a=V.inv()*p;b=V.inv()*(r-p)
        cuts=sorted({sp.Rational(0),sp.Rational(1),*[sp.simplify(-ai/bi) for ai,bi in zip(a,b) if bi!=0 and 0<-ai/bi<1]},key=float)
        for lo,hi,piece in zip(cuts,cuts[1:],record['blend']['beziers']):
            controls=[vec(z) for z in piece];local=(T-lo)/(hi-lo)
            polynomial=(1-local)**2*controls[0]+2*local*(1-local)*controls[1]+local**2*controls[2]
            signs=[sp.sign(ai+bi*(lo+hi)/2) for ai,bi in zip(a,b)]
            expected=sp.Matrix([2*sign*(ai+bi*T)**2 for sign,ai,bi in zip(signs,a,b)])
            require(eq(polynomial,expected),'Rendered three-piece Bezier is not the native blend image')
        results.append(dict(case='three_piece_native_blend',pieces=3,exact_control_polynomials=True))
    return results


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'verification.json')
    parser.add_argument('--skip-boundaries',action='store_true')
    args=parser.parse_args()
    main_data,fresh_data=load(ROOT/'main-compiled.json'),load(ROOT/'fresh-compiled.json')
    records={name:load(ROOT/'figures'/f'{name}-query.json') for name in ['joint-main','joint-blend','joint-fresh']}
    require(records['joint-main']['selected_id']=='P' and [e(x) for x in records['joint-main']['query']['values']]==[9,30],
            'The published main query changed')
    require([e(x) for x in records['joint-blend']['query']['values']]==[sp.Rational(3,2),11],
            'The published blend query changed')
    result=dict(status='passed',independent_verifier_sha256=hash_file(__file__),
                compiler_sha256=hash_file(ROOT/'compile.py'),renderer_sha256=hash_file(ROOT/'render.py'),
                compiled_cases=[verify_compiled(ROOT/'main-source.json',ROOT/'main-compiled.json'),
                                verify_compiled(ROOT/'fresh-source.json',ROOT/'fresh-compiled.json')],
                main=verify_main(main_data),blend=verify_blend(main_data,records['joint-blend']),
                fresh=verify_fresh(fresh_data,load(ROOT/'independent-selection.json'),records['joint-fresh']))
    result['figures']=[verify_svg(main_data,records['joint-main'],ROOT/'figures/joint-main.svg'),
                       verify_svg(main_data,records['joint-blend'],ROOT/'figures/joint-blend.svg'),
                       verify_svg(fresh_data,records['joint-fresh'],ROOT/'figures/joint-fresh.svg')]
    for name in ['joint-blend-detail','joint-fresh-refined','joint-fresh-empty']:
        query_path=ROOT/'figures'/f'{name}-query.json'
        if query_path.exists():
            data=main_data if name.startswith('joint-blend') else fresh_data
            result['figures'].append(verify_svg(data,load(query_path),query_path.with_name(name+'.svg')))
    if not args.skip_boundaries:result['boundaries']=boundary_checks()
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'compiled_cases':len(result['compiled_cases']),
                      'native_probes_checked':sum(x['probes_checked'] for x in result['compiled_cases']),
                      'blend_pairs_checked':result['blend']['native_blend_pair_count'],
                      'maximum_blend_pieces':result['blend']['maximum_pieces_verified'],
                      'figures_checked':len(result['figures']),'boundary_cases':len(result.get('boundaries',[]))},indent=2))


if __name__=='__main__':
    main()
