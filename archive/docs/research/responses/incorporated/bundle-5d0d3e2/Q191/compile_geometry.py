#!/usr/bin/env python3
"""Construct the delivered strip apparatus from a designer's proved chart.

Recognition lives in design_recognizer.py. This file is the separate generator
GIVEN the successful interpretation. It verifies that interpretation against
the original laws before emitting the apparatus.
"""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sympy as sp
from prepared_solver import parse_source


def exact_integer(value):
    if isinstance(value, bool):
        raise ValueError('Boolean values are not integer calibration data.')
    rational = sp.Rational(value)
    if rational.q != 1:
        raise ValueError('The calibrated polynomial and chart require exact integers.')
    return int(rational)


def generate(name, coefficients, chart, description=''):
    p = [exact_integer(c) for c in coefficients]
    if not p:
        raise ValueError('A nonzero polynomial must supply at least one coefficient.')
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    if p == [0]:
        raise ValueError('Zero shear needs a separate quotient removing B counts.')
    c = sp.Matrix([[exact_integer(x) for x in row] for row in chart])
    if c.shape != (2, 2) or abs(c.det()) != 1:
        raise ValueError('This constructor requires a unimodular integral chart.')
    inv = c.inv()
    return {
        'format': 'q191-delivered-geometry-v1', 'name': name,
        'description': description,
        'geometry': 'signed-column-binomial-moments',
        'degree': len(p) - 1,
        'calibration': {'p_coefficients': p,
                        'column_j_rule': 'p(X+a-j)-p(X+a-j-1)',
                        'endpoint_b_rule': 'p(X)',
                        'basis_weight_rule': 'binomial(j,k)'},
        'register_chart': {'to_register': [[int(x) for x in row] for row in c.tolist()],
                           'from_register': [[int(x) for x in row] for row in inv.tolist()]},
        'native_commands_in_chart': {'A': '(x,y) -> (x-1,y)',
                                    'a': '(x,y) -> (x+1,y)',
                                    'B': '(x,y) -> (x,y+p(x))',
                                    'b': '(x,y) -> (x,y-p(x))'},
        'native_function_readback': 'f(X) -> f(X+a)+q(X)',
        'native_register_readback': '(x,y) -> (x-a,y+q(x-a))',
        'retained_state': ['a', 'b'] + [f'nu_{i}' for i in range(len(p) - 1)],
        'construction_columns': list(range(len(p) - 1)),
        'target_contract': 'Any integer polynomial register target can be injected and tested; function targets have integer shift a and arbitrary integer polynomial q. All finite command histories, their transformations and native arguments are covered.',
        'excluded_claims': ['shortest histories', 'enumeration of every equivalent history',
                            'fixed precision or bounded physical size for arbitrary integers',
                            'general discovery completeness outside the declared hypotheses']}


def verify_source(model, source):
    from geometry_reader import validate_model
    validate_model(model)
    variables, commands = parse_source(source)
    if len(variables) != 2 or set(commands) != {'A', 'a', 'B', 'b'}:
        raise ValueError('The tested bridge expects exactly the four named commands.')
    x, y = sp.symbols('x y')
    c = sp.Matrix([[exact_integer(v) for v in row]
                   for row in model['register_chart']['to_register']])
    printed_inverse = sp.Matrix([[exact_integer(v) for v in row]
                                 for row in model['register_chart']['from_register']])
    if c.shape != (2, 2) or abs(c.det()) != 1 or printed_inverse * c != sp.eye(2):
        raise ValueError('The printed integral decoder is not the inverse chart.')
    ci = c.inv()
    z = c * sp.Matrix([x, y])
    p = sum(v * x ** i for i, v in enumerate(model['calibration']['p_coefficients']))
    expected = {'A': (x-1, y), 'a': (x+1, y), 'B': (x, y+p), 'b': (x, y-p)}
    identities = []
    for label, native in commands.items():
        expressions = sp.Matrix([sp.expand(v.subs(dict(zip(variables, z)), simultaneous=True))
                                 for v in native])
        adapted = [sp.expand(v) for v in ci * expressions]
        residual = [sp.expand(v - e) for v, e in zip(adapted, expected[label])]
        if any(v != 0 for v in residual):
            raise ValueError(f'The proposed chart fails the native {label} law.')
        identities.append({'command': label, 'adapted_map': [str(v) for v in adapted],
                           'coefficientwise_residual': [str(v) for v in residual]})
    return {'valid': True, 'universal_domain': 'all integer register pairs',
            'polynomial_coordinate_identities': 8, 'identities': identities,
            'chart_determinant': int(c.det()),
            'chart_inverse_check': [[int(v) for v in row] for row in (ci*c).tolist()]}


def from_designer(source_path, design_path, output_path):
    source_path, design_path, output_path = map(Path, (source_path, design_path, output_path))
    source = json.loads(source_path.read_text())
    design = json.loads(design_path.read_text())
    p_native = [exact_integer(x) for x in design['shear_coefficients']]
    native_chart = [[exact_integer(x) for x in row] for row in design['chart_to_native']]
    c = [[-row[0], row[1]] for row in native_chart]
    p = [coefficient * (-1) ** degree for degree, coefficient in enumerate(p_native)]
    model = generate(source['name'], p, c,
        'Recovered from the raw simultaneous integer register laws. The printed scales and integral chart were proved before later questions were selected.')
    model['designer_chart_relation'] = {
        'designer_to_native': native_chart,
        'reader_x_equals': '-designer_x',
        'reader_y_equals': 'designer_y',
        'vertical_binomial_moment_relation': 'M_k = b*binomial(a,k)-nu_(k-1), k>=1; M_0=b',
        'reason': 'Reverse the recovered native cursor axis to match the graph action of function translation; complement the vertical-edge area by a*b to obtain horizontal signed strips. These are exact invertible changes of coordinates and measures.'}
    model['provenance'] = {'native_source_sha256': sha256(source_path.read_bytes()).hexdigest(),
                           'designer_model_sha256': sha256(design_path.read_bytes()).hexdigest(),
                           'new_generator_written_during_trial': True}
    certificate = verify_source(model, source)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(model, indent=2) + '\n')
    certificate['model_sha256'] = sha256(output_path.read_bytes()).hexdigest()
    certificate['native_source_sha256'] = model['provenance']['native_source_sha256']
    cert_path = output_path.with_name(output_path.stem + '-bridge.json')
    cert_path.write_text(json.dumps(certificate, indent=2) + '\n')
    return {'model': str(output_path), 'bridge_certificate': str(cert_path),
            'degree': model['degree'], 'native_identities': 8}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('designer_model')
    parser.add_argument('output')
    args = parser.parse_args()
    print(json.dumps(from_designer(args.source, args.designer_model, args.output), indent=2))


if __name__ == '__main__':
    main()
