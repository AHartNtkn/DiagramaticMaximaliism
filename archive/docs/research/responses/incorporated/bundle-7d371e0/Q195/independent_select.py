#!/usr/bin/env python3
"""Independent post-construction anonymous-reading selection for Q195-02.

This script reads source coefficients and a frozen compiled certificate. It
does not import the compiler. Exact arithmetic uses Python's standard library.
"""
from fractions import Fraction as F
from hashlib import sha256
from math import isqrt
import json
from pathlib import Path


def fmt(x):
    return str(x.numerator) if x.denominator == 1 else str(x)


def roots(x, denominator=10**15):
    assert x >= 0
    k = isqrt(x.numerator*denominator*denominator//x.denominator)
    exact = k*k*x.denominator == x.numerator*denominator*denominator
    return F(k,denominator), F(k if exact else k+1,denominator)


def dot(u,v):
    return sum((x*y for x,y in zip(u,v)),F(0))


def mv(A,v):
    return tuple(dot(row,v) for row in A)


def sub(u,v):
    return tuple(x-y for x,y in zip(u,v))


def add(u,v):
    return tuple(x+y for x,y in zip(u,v))


def scale(c,v):
    return tuple(c*x for x in v)


def inverse(A):
    a,b=A[0]; c,d=A[1]
    determinant=a*d-b*c
    assert determinant != 0
    return ((d/determinant,-b/determinant),(-c/determinant,a/determinant))


def cross(u,v):
    return u[0]*v[1]-u[1]*v[0]


def q(form,p):
    return dot(p,mv(form['A'],p))+2*dot(form['b'],p)+form['c']


def as_vector(v):
    return [fmt(x) for x in v]


def main():
    root=Path(__file__).resolve().parent
    source_bytes=(root/'fresh-source.json').read_bytes()
    compiled_bytes=(root/'fresh-compiled.json').read_bytes()
    compiled_hash=sha256(compiled_bytes).hexdigest()
    assert compiled_hash=='a9191c2b384863d3304a500b9f9f55eb2da03ed9eaf3593d1dd351be8c409134'
    source=json.loads(source_bytes)
    compiled=json.loads(compiled_bytes)
    assert compiled['certificate']['source_sha256']==sha256(source_bytes).hexdigest()
    assert compiled['certificate']['compiler_sha256']=='6770e1f5b6c2f0e4438800573fc311852f27dde1b85dcc9ad5982a9d164409f8'
    forms=[]
    for raw in source['readings']:
        forms.append(dict(A=tuple(tuple(F(x) for x in row) for row in raw['A']),
                          b=tuple(F(x) for x in raw['b']),c=F(raw['c'])))
    G=forms[0]['A']
    assert forms[1]['A']==G
    centers=[scale(F(-1),mv(inverse(G),form['b'])) for form in forms]
    assert all(q(form,center)==0 for form,center in zip(forms,centers))
    d=sub(centers[1],centers[0]); D2=dot(d,mv(G,d))
    Dlo,Dhi=roots(D2)
    native_probes={tuple(F(x) for x in p['x']) for p in source['probes']}
    candidates=[]
    # This pool and final choice are evaluated after the certificate is fixed.
    for i in range(-4,5):
        for j in range(-4,5):
            p=(F(i,2),F(j,2))
            a,b=[q(form,p) for form in forms]
            if not (2<=a<=12 and 2<=b<=12 and a!=b):
                continue
            v=sub(p,centers[0]); side=cross(d,v)
            if side<=0:
                continue
            h2=a-dot(v,mv(G,d))**2/D2
            if h2<F(1,2):
                continue
            reflected=add(centers[0],sub(scale(2*dot(v,mv(G,d))/D2,d),v))
            if p in native_probes or reflected in native_probes:
                continue
            alo,ahi=roots(a); blo,bhi=roots(b)
            external_margin=alo+blo-Dhi
            internal_margin=Dlo-max(ahi-blo,bhi-alo)
            if min(external_margin,internal_margin)<=F(1,2):
                continue
            assert a<=F(source['q1_max'])
            assert [q(form,reflected) for form in forms]==[a,b]
            assert cross(d,sub(reflected,centers[0]))==-side
            candidates.append((p,reflected,a,b,side,h2,external_margin,internal_margin))
    assert candidates
    index=int(compiled_hash,16)%len(candidates)
    p,r,a,b,side,h2,external_margin,internal_margin=candidates[index]
    plot_scale=F(str(compiled['plot']['scale']))
    eta=F(compiled['plot']['endpoint_error_exact'])
    hlo,hhi=roots(h2)
    discriminant=4*D2*a-(a-b+D2)**2
    exclusion_a=exclusion_b=F(1)
    exclusion_gap=Dlo-F(2)
    assert exclusion_gap>0
    assert plot_scale*min(external_margin,internal_margin,exclusion_gap)>6*eta
    result={
        'kind':'independent_agent_mathematical_selection_not_human_study',
        'source_sha256':sha256(source_bytes).hexdigest(),
        'compiler_freeze_sha256':'6770e1f5b6c2f0e4438800573fc311852f27dde1b85dcc9ad5982a9d164409f8',
        'compiled_figure_sha256':compiled_hash,
        'selection_rule':'After figure construction, enumerate native half-grid points with i,j in -4..4; retain the exact filtered pool in independent_select.py; choose certificate hash modulo pool size.',
        'candidate_count':len(candidates),'selected_zero_based_index':index,
        'source_centers':[as_vector(x) for x in centers],
        'anchor_distance_squared':fmt(D2),
        'source_domain':'q1 <= '+source['q1_max'],
        'anonymous_query':{
            'readings':[fmt(a),fmt(b)],
            'provenance':'For this constructed test, both channels measure the same latent native state. Its coordinates are not supplied to the reader.',
            'complete_native_witness_set':[as_vector(p),as_vector(r)],
            'discriminant':fmt(discriminant),
            'transverse_coordinate_squared':fmt(h2),
            'native_construction':'center1 + (15/28)*(3,-2) ± (11/28)*(1,4)',
            'both_witnesses_checked_against_both_source_polynomials':True,
            'without_common_provenance':'This set proves only that common native states are possible; it does not establish that two independently sourced reports actually describe one state.'
        },
        'additional_source_observation':{
            'native_ground_truth_for_this_constructed_test':as_vector(p),
            'measurement':'sign(det(center2-center1, native_state-center1))',
            'reported_bit':'+',
            'determinant_at_selected_witness':fmt(side),
            'determinant_at_other_witness':fmt(-side),
            'unique_remaining_witness':as_vector(p),
            'information_status':'An additional actual observation of the same latent state, not information obtained merely by drawing or labeling the half-plane.'
        },
        'exclusion_query':{
            'readings':['1','1'],
            'common_native_witness_set':[],
            'reason':'The two radii are 1, but the common-metric anchor distance is sqrt('+fmt(D2)+') > 2.',
            'first_reading_alone_witness':'center1 + (1/sqrt(2),0)',
            'second_reading_alone_witness':'center2 - (center2-center1)/sqrt('+fmt(D2)+')',
            'second_alone_first_reading':'(sqrt('+fmt(D2)+')-1)^2 < 16',
            'each_individual_reading_is_attainable_in_source_domain':True
        },
        'physical':{
            'screen_scale':str(compiled['plot']['scale']),
            'endpoint_error_bound':fmt(eta),
            'two_witness_separation_lower_pixels':fmt(2*plot_scale*hlo),
            'two_witness_separation_approx_pixels':float(2*plot_scale*hlo),
            'external_circle_intersection_margin_lower_pixels':fmt(plot_scale*external_margin),
            'internal_circle_intersection_margin_lower_pixels':fmt(plot_scale*internal_margin),
            'exclusion_circle_separation_lower_pixels':fmt(plot_scale*exclusion_gap),
            'exclusion_circle_separation_approx_pixels':float(plot_scale*exclusion_gap),
            'distance_measurement_error_at_most':fmt(2*eta),
            'each_radius_measurement_error_at_most':fmt(2*eta),
            'triangle_condition_error_at_most':fmt(6*eta),
            'triangle_condition_proof':'Each center or radius endpoint has localization error at most eta. Center distance and each radius therefore err by at most 2eta. The errors in r1+r2-d, d-|r1-r2|, and d-r1-r2 are at most 6eta.',
            'two_intersections_and_exclusion_robust_under_this_measurement_model':True,
            'claim':'Exact coordinates and the witness count follow from the polynomials. These rational lower bounds separately show large screen separation and non-tangency margins; they do not establish human performance.'
        }
    }
    (root/'independent-selection.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
