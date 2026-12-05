#!/usr/bin/env python3
"""Derive a joint figure from two rational planar quadratic readings.

Input supplies source laws, a source-domain bound, named native probes, and
physical resources. It supplies no chart, transform, correspondence, threshold
query, or selected probe. Python 3.10+ and SymPy are required.

Usage: python3 compile.py source.json --output compiled.json
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from typing import Any

import sympy as sp


def rat(value: Any) -> sp.Rational:
    if isinstance(value, bool) or isinstance(value, float):
        raise ValueError('Use integer JSON values or exact rational strings.')
    result = sp.Rational(value)
    if result.is_Rational is not True:
        raise ValueError('Source coefficients must be rational.')
    return result


def exact(value: Any) -> Any:
    if isinstance(value, sp.MatrixBase):
        return [[exact(value[i, j]) for j in range(value.cols)] for i in range(value.rows)]
    if isinstance(value, (tuple, list)):
        return [exact(item) for item in value]
    if isinstance(value, dict):
        return {key: exact(item) for key, item in value.items()}
    return sp.sstr(sp.simplify(value))


def numeric(value: Any) -> Any:
    if isinstance(value, sp.MatrixBase):
        return [[numeric(value[i, j]) for j in range(value.cols)] for i in range(value.rows)]
    if isinstance(value, (tuple, list)):
        return [numeric(item) for item in value]
    result = float(sp.N(value, 40))
    if not math.isfinite(result):
        raise ValueError('The final screen implementation requires finite numeric coordinates.')
    return result


def vector_exact(vector: sp.Matrix) -> list[str]:
    return [exact(value) for value in vector]


def vector_numeric(vector: sp.Matrix) -> list[float]:
    return [numeric(value) for value in vector]


def zero(expression: Any) -> bool:
    return sp.simplify(expression) == 0


def matrix_zero(matrix: sp.Matrix) -> bool:
    return all(zero(value) for value in matrix)


def qvalue(A: sp.Matrix, b: sp.Matrix, c: sp.Rational, x: sp.Matrix) -> sp.Expr:
    return sp.simplify((x.T * A * x)[0] + 2 * (b.T * x)[0] + c)


def positive_definite(A: sp.Matrix) -> bool:
    return A.rows == A.cols == 2 and A == A.T and A[0, 0] > 0 and A.det() > 0


def cholesky_reading(A: sp.Matrix) -> sp.Matrix:
    a, b = A[0, 0], A[0, 1]
    d = sp.simplify(A[1, 1] - b*b/a)
    L = sp.Matrix([[sp.sqrt(a), b/sp.sqrt(a)], [0, sp.sqrt(d)]])
    if not matrix_zero(L.T*L-A):
        raise AssertionError('The exact common metric identity failed.')
    return L


def parse_source(raw: dict) -> tuple:
    readings = raw['readings']
    if len(readings) != 2:
        raise ValueError('Exactly two source readings are required.')
    forms = []
    for index, reading in enumerate(readings):
        A = sp.Matrix([[rat(x) for x in row] for row in reading['A']])
        b = sp.Matrix([rat(x) for x in reading.get('b', ['0', '0'])])
        c = rat(reading.get('c', '0'))
        if not positive_definite(A) or b.shape != (2, 1):
            raise ValueError('Each A must be rational symmetric positive definite and each b planar.')
        center = -A.inv()*b
        minimum = sp.simplify(c-(b.T*A.inv()*b)[0])
        forms.append(dict(name=str(reading.get('name', f'q{index+1}')),
                          A=A, b=b, c=c, center=center, minimum=minimum))
    q1_max = rat(raw['q1_max'])
    domain_budget = sp.simplify(q1_max-forms[0]['minimum'])
    if domain_budget <= 0:
        raise ValueError('q1_max must exceed the first quadratic minimum.')
    probes = []
    for probe in raw.get('probes', []):
        native = sp.Matrix([rat(value) for value in probe['x']])
        if native.shape != (2, 1):
            raise ValueError('Each native probe must have two coordinates.')
        if qvalue(forms[0]['A'], forms[0]['b'], forms[0]['c'], native) > q1_max:
            raise ValueError(f'Probe {probe["id"]} lies outside the declared q1 domain.')
        probes.append((str(probe['id']), native))
    if len({name for name, _ in probes}) != len(probes):
        raise ValueError('Native probe IDs must be distinct.')
    resources = dict(width=600, height=600, padding=55, endpoint_error='1')
    resources.update(raw.get('resources', {}))
    for field in ['width', 'height', 'padding']:
        resources[field] = int(resources[field])
    if (not 1 <= resources['width'] <= 1000000 or
            not 1 <= resources['height'] <= 1000000 or resources['padding'] < 0 or
            min(resources['width'], resources['height']) <= 2*resources['padding']):
        raise ValueError('Invalid bounded screen rectangle or padding.')
    eta = rat(resources['endpoint_error'])
    if eta < 0:
        raise ValueError('Endpoint error must be nonnegative.')
    return forms, probes, q1_max, domain_budget, resources, eta


def get_generalized_modes(A1: sp.Matrix, A2: sp.Matrix) -> tuple:
    T = sp.simplify(A1.inv()*A2)
    trace, determinant = sp.trace(T), T.det()
    discriminant = sp.simplify(trace*trace-4*determinant)
    if discriminant <= 0:
        raise ValueError('Distinct generalized eigenvalues are required in the signed-square branch.')
    eigenvalues = [sp.simplify((trace-sp.sqrt(discriminant))/2),
                   sp.simplify((trace+sp.sqrt(discriminant))/2)]
    columns = []
    for eigenvalue in eigenvalues:
        basis = (T-eigenvalue*sp.eye(2)).nullspace()
        if len(basis) != 1:
            raise AssertionError('A distinct planar generalized eigenspace must be one-dimensional.')
        vector = sp.simplify(basis[0])
        first = next(value for value in vector if not zero(value))
        # The first nonzero native coordinate becomes positive. Rational
        # columns use primitive integer coordinates; other algebraic columns
        # have their first nonzero coordinate normalized to +1. Positive
        # rescaling never changes the resulting signed-square coordinates.
        vector = sp.simplify(vector/first)
        if all(entry.is_Rational for entry in vector):
            denominator = sp.ilcm(*[entry.q for entry in vector])
            integer_entries = [int(entry*denominator) for entry in vector]
            divisor = math.gcd(*[abs(entry) for entry in integer_entries])
            vector = sp.Matrix([entry//divisor for entry in integer_entries])
        columns.append(vector)
    V = sp.Matrix.hstack(*columns)
    weights = [sp.simplify((vector.T*A1*vector)[0]) for vector in columns]
    diagonal1 = sp.diag(*weights)
    diagonal2 = sp.diag(*[sp.simplify(a*b) for a, b in zip(weights, eigenvalues)])
    if not matrix_zero(V.T*A1*V-diagonal1) or not matrix_zero(V.T*A2*V-diagonal2):
        raise AssertionError('Exact simultaneous congruence identities failed.')
    return eigenvalues, V, weights


def coordinate_bounds(mode: str, forms: list, domain_budget, anchors: list) -> list:
    if mode == 'signed_square':
        return [[-domain_budget, domain_budget], [-domain_budget, domain_budget]]
    if mode == 'common_metric_two_anchors':
        radius = sp.sqrt(domain_budget)
        return [[sp.Min(-radius, *[a[j] for a in anchors]),
                 sp.Max(radius, *[a[j] for a in anchors])] for j in range(2)]
    # Exact coordinate bounds of the native ellipse q1<=q1_max.
    center = forms[0]['center']
    inverse = forms[0]['A'].inv()
    return [[sp.Min(center[j]-sp.sqrt(domain_budget*inverse[j,j]), *[a[j] for a in anchors]),
             sp.Max(center[j]+sp.sqrt(domain_budget*inverse[j,j]), *[a[j] for a in anchors])]
            for j in range(2)]


def compile_source(raw: dict, source_hash: str | None = None) -> dict:
    forms, probes, q1_max, domain_budget, resources, eta = parse_source(raw)
    x, y = sp.symbols('x y', real=True)
    u, v = sp.symbols('u v', real=True)
    native_symbolic = sp.Matrix([x, y])
    plot_symbolic = sp.Matrix([u, v])
    A1, A2 = forms[0]['A'], forms[1]['A']
    centers = [form['center'] for form in forms]
    minima = [form['minimum'] for form in forms]
    for form in forms:
        completed = ((native_symbolic-form['center']).T*form['A']*
                     (native_symbolic-form['center']))[0]+form['minimum']
        if not zero(completed-qvalue(form['A'], form['b'], form['c'], native_symbolic)):
            raise AssertionError('Exact completion of the square failed.')
    alpha = sp.simplify(A2[0,0]/A1[0,0])
    compatible = matrix_zero(A2-alpha*A1)
    common_center = matrix_zero(centers[1]-centers[0])
    eigenvalues, weights, V = [], [], sp.eye(2)
    proportionality = alpha if compatible else None
    if compatible:
        mode = 'common_metric_two_anchors'
        forward = cholesky_reading(A1)
        backward = sp.simplify(forward.inv())
        translation = centers[0]
        coordinates = sp.simplify(forward*(native_symbolic-translation))
        inverse = sp.simplify(translation+backward*plot_symbolic)
        anchors = [sp.zeros(2,1), sp.simplify(forward*(centers[1]-centers[0]))]
        plot_readings = []
        for minimum, multiplier, anchor in zip(minima, [sp.Integer(1), alpha], anchors):
            plot_readings.append({'kind':'centered_quadratic', 'constant':exact(minimum),
                                  'constant_numeric':numeric(minimum), 'multiplier':exact(multiplier),
                                  'multiplier_numeric':numeric(multiplier),
                                  'anchor':vector_exact(anchor), 'anchor_numeric':vector_numeric(anchor)})
        formula1 = minima[0]+sum(value**2 for value in coordinates)
        formula2 = minima[1]+alpha*sum(value**2 for value in coordinates-anchors[1])
        if not zero(formula1-qvalue(A1,forms[0]['b'],forms[0]['c'],native_symbolic)):
            raise AssertionError('First common-metric reader identity failed.')
        if not zero(formula2-qvalue(A2,forms[1]['b'],forms[1]['c'],native_symbolic)):
            raise AssertionError('Second common-metric reader identity failed.')
        D2 = sp.simplify(sum(value**2 for value in anchors[1]-anchors[0]))
        fibre_type = 'circle_point_or_empty' if zero(D2) else 'zero_one_or_two_native_points'
    elif common_center:
        mode = 'signed_square'
        eigenvalues, V, weights = get_generalized_modes(A1, A2)
        forward = sp.simplify(V.inv())
        backward = V
        translation = centers[0]
        t = sp.simplify(forward*(native_symbolic-translation))
        coordinates = sp.Matrix([sp.simplify(weights[i]*t[i]*sp.Abs(t[i])) for i in range(2)])
        inverse = translation+V*sp.Matrix([
            sp.sign(plot_symbolic[i])*sp.sqrt(sp.Abs(plot_symbolic[i])/weights[i])
            for i in range(2)])
        anchors = [sp.zeros(2,1), sp.zeros(2,1)]
        plot_readings = [dict(kind='absolute_linear',constant=exact(minima[0]),
                             constant_numeric=numeric(minima[0]),weights=['1','1'],weights_numeric=[1.0,1.0]),
                         dict(kind='absolute_linear',constant=exact(minima[1]),
                             constant_numeric=numeric(minima[1]),weights=exact(eigenvalues),weights_numeric=numeric(eigenvalues))]
        for sigma1 in [-1,1]:
            for sigma2 in [-1,1]:
                signed = sp.Matrix([sigma1*weights[0]*t[0]**2,sigma2*weights[1]*t[1]**2])
                absolute = sp.Matrix([sigma1*signed[0],sigma2*signed[1]])
                first = minima[0]+absolute[0]+absolute[1]
                second = minima[1]+eigenvalues[0]*absolute[0]+eigenvalues[1]*absolute[1]
                if not zero(first-qvalue(A1,forms[0]['b'],forms[0]['c'],native_symbolic)):
                    raise AssertionError('First signed-region identity failed.')
                if not zero(second-qvalue(A2,forms[1]['b'],forms[1]['c'],native_symbolic)):
                    raise AssertionError('Second signed-region identity failed.')
        D2 = sp.Integer(0)
        fibre_type = 'four_two_or_one_native_points_without_signs; unique_with_signed_coordinates'
    else:
        # An exact native conic overlay remains available. It sacrifices no
        # native affine geometry; it does not promise straight threshold lines
        # or the simpler two-circle anonymous inverse.
        mode = 'native_conic_overlay'
        forward = backward = V = sp.eye(2)
        translation = sp.zeros(2,1)
        coordinates = native_symbolic
        inverse = plot_symbolic
        anchors = centers
        plot_readings = [dict(kind='quadratic', A=exact(form['A']), A_numeric=numeric(form['A']),
                              b=vector_exact(form['b']),b_numeric=vector_numeric(form['b']),
                              c=exact(form['c']),c_numeric=numeric(form['c'])) for form in forms]
        D2 = sp.simplify(sum(value**2 for value in anchors[1]-anchors[0]))
        fibre_type = 'intersection_of_two_source_conics; circle_intersection_shortcut_not_asserted'
    bounds = coordinate_bounds(mode, forms, domain_budget, anchors)
    bounds_numeric = numeric(bounds)
    center_plot = [(bounds_numeric[j][0]+bounds_numeric[j][1])/2 for j in range(2)]
    spans = [bounds_numeric[j][1]-bounds_numeric[j][0] for j in range(2)]
    available = [resources['width']-2*resources['padding'], resources['height']-2*resources['padding']]
    fitting_scale = min(available[j]/spans[j] for j in range(2) if spans[j] > 0)
    # Slight conservative shrink covers the numeric computation of algebraic
    # bounds. Exact algebraic semantic identities are independent of this fit.
    scale = fitting_scale*(1-1e-12)
    origin = [resources['width']/2-scale*center_plot[0], resources['height']/2+scale*center_plot[1]]
    def pixels(point):
        return [origin[0]+scale*point[0],origin[1]-scale*point[1]]
    probe_records = []
    for name, native in probes:
        substitutions = {x:native[0],y:native[1]}
        coordinate = sp.simplify(coordinates.subs(substitutions))
        inverse_at_coordinate = sp.simplify(inverse.subs({u:coordinate[0],v:coordinate[1]}, simultaneous=True))
        if not matrix_zero(inverse_at_coordinate-native):
            raise AssertionError('A native probe did not survive exact inverse readback.')
        values = [qvalue(form['A'],form['b'],form['c'],native) for form in forms]
        if mode == 'signed_square':
            reconstructed = [minima[0]+sp.Abs(coordinate[0])+sp.Abs(coordinate[1]),
                             minima[1]+eigenvalues[0]*sp.Abs(coordinate[0])+eigenvalues[1]*sp.Abs(coordinate[1])]
            if any(not zero(a-b) for a,b in zip(values,reconstructed)):
                raise AssertionError('A probe failed joint native reading verification.')
        coord_numeric = vector_numeric(coordinate)
        probe_records.append(dict(id=name,native_exact=vector_exact(native),native=vector_numeric(native),
                                  coord_exact=vector_exact(coordinate),coord=coord_numeric,pixel=pixels(coord_numeric),
                                  readings_exact=exact(values),readings=numeric(values)))
    anchor_records = [dict(id=f'center{index+1}',native_exact=vector_exact(centers[index]),
                           coord_exact=vector_exact(anchor),coord=vector_numeric(anchor),pixel=pixels(vector_numeric(anchor)))
                      for index,anchor in enumerate(anchors)]
    mathematics = dict(centers=[vector_exact(center) for center in centers], centers_numeric=[vector_numeric(center) for center in centers],
                       minima=exact(minima),minima_numeric=numeric(minima),
                       proportionality=exact(proportionality) if proportionality is not None else None,
                       proportionality_numeric=numeric(proportionality) if proportionality is not None else None,
                       common_center=common_center,eigenvalues=exact(eigenvalues),eigenvalues_numeric=numeric(eigenvalues),
                       V=exact(V),V_numeric=numeric(V),weights=exact(weights),weights_numeric=numeric(weights),
                       to_plot_matrix=exact(forward),to_plot_matrix_numeric=numeric(forward),
                       from_plot_matrix=exact(backward),from_plot_matrix_numeric=numeric(backward),
                       translation=vector_exact(translation),translation_numeric=vector_numeric(translation),
                       coordinate_expressions=[sp.sstr(value) for value in coordinates],
                       inverse_expressions=[sp.sstr(value) for value in inverse],
                       plot_readings=plot_readings,identities_verified=True,
                       anchor_separation_squared_exact=exact(D2),anchor_separation_squared_numeric=numeric(D2),
                       domain_budget_exact=exact(domain_budget),domain_budget_numeric=numeric(domain_budget),
                       domain_q1_max_exact=exact(q1_max),domain_q1_max_numeric=numeric(q1_max),
                       native_quadratic_matrices=[exact(form['A']) for form in forms],
                       anonymous_fibre_type=fibre_type,
                       scope='Native selected actions are points, not arbitrary differences of depicted state endpoints.')
    result = dict(id=str(raw.get('id','joint-quadratic-source')),source=raw,mode=mode,math=mathematics,
                  plot=dict(width=resources['width'],height=resources['height'],padding=resources['padding'],
                            endpoint_error_exact=exact(eta),endpoint_error=numeric(eta),scale=scale,
                            fitting_scale_numeric=fitting_scale,origin=origin,domain=bounds_numeric,domain_exact=exact(bounds),
                            probes=probe_records,anchors=anchor_records),
                  certificate=dict(completed_square_identities=True,common_metric_compatible=compatible,
                                   all_named_probe_inverses_verified=True,probe_count=len(probes),
                                   threshold_query_or_selected_probe_used_during_construction=False,
                                   source_sha256=source_hash,
                                   compiler_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                                   sympy_version=sp.__version__,
                                   physical_scope='Numeric fitting is reported separately; no unconditional reader-resolution claim is made here.'))
    return result


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    raw=json.loads(args.source.read_text())
    result=compile_source(raw,sha256(args.source.read_bytes()).hexdigest())
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'id':result['id'],'mode':result['mode'],'centers':result['math']['centers'],
                      'minima':result['math']['minima'],'eigenvalues':result['math']['eigenvalues'],
                      'proportionality':result['math']['proportionality'],
                      'native_probe_inverses_verified':result['certificate']['probe_count']},indent=2))


if __name__=='__main__':
    main()
