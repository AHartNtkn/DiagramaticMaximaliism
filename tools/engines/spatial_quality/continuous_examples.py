#!/usr/bin/env python3
"""Generate full-continuum cost certificates and polynomial motion examples.

    python continuous_examples.py --n 2 --output examples

``linear_pair(n)`` uses the entire open box (0,1)^(2n), with variables ordered
a0,b0,a1,b1,..., and query equations ai=bi. A scalar affine coordinate is encoded
as [constant, coefficient_of_a0, coefficient_of_b0, ...]. The table retains all
parameters plus ai-bi. The geometric scene uses square-cut endpoints and a fixed
diagonal reflection with an explicit involutive endpoint permutation. The linear
analyzer proves that no other reflection partner is possible anywhere in the box.

The motion wrappers use ``mode=continuous`` and a one-parameter ``family``. Every
coordinate is a rational or a list of ascending polynomial coefficients. Their
semantic query is the constant true proposition, so reading cost is correctly
zero; they demonstrate invariant exposure and singularities rather than a second
reading lower bound. The full split family and its locked-at-1/2 protocol share
one legal baseline, making failed exposure explicit and comparable.

Top-level ``quantities`` list signed polygon-area combinations. The separate
quantities.py module derives their polynomials from the actual scene vertices.
No area formula or primitive truth table is supplied as an input answer.

The translated half-split control is a separate legal family with nonzero motion
and constant quarter areas. It demonstrates that motion can preserve a special
shape. It does not classify that shape as an artifact relative to another family;
the locked protocol in the full split family supplies that formal negative test.
"""

import argparse
import copy
from fractions import Fraction
import json
from pathlib import Path


def _rational(value):
    value = Fraction(value)
    return value.numerator if value.denominator == 1 else str(value)


def _linear_form(dimension, constant=0, coefficients=None):
    row = [_rational(constant)] + [0] * dimension
    for index, value in (coefficients or {}).items():
        row[index+1] = _rational(value)
    return row


def linear_pair(n=2):
    """Same open-box inputs and task, with exact costs n/2n and n/1."""
    if type(n) is not int or n < 1:
        raise ValueError('n must be a positive integer')
    d = 2*n
    variables = [f'{field}{i}' for i in range(n) for field in ('a', 'b')]
    query_rows = []
    for i in range(n):
        row = [0] * d
        row[2*i], row[2*i+1] = 1, -1
        query_rows.append(row)
    base = {'mode': 'linear', 'variables': variables, 'center': ['1/2']*d,
            'radius': ['1/2']*d, 'query_rows': query_rows}
    symbols, table_sites = {}, []
    for i in range(n):
        symbols[f'a{i}'] = _linear_form(d, coefficients={2*i: 1})
        symbols[f'b{i}'] = _linear_form(d, coefficients={2*i+1: 1})
        symbols[f'd{i}'] = _linear_form(d, coefficients={2*i: 1, 2*i+1: -1})
        for field in ('a', 'b', 'd'):
            table_sites.append({'id': f'{field}{i}', 'kind': 'symbol', 'name': f'{field}{i}'})
    fixed_frame = {
        name: [_linear_form(d, x), _linear_form(d, y)]
        for name, (x, y) in {'A': (0, 0), 'B': (4, 0), 'C': (4, n+1), 'D': (0, n+1)}.items()
    }
    table = {
        **copy.deepcopy(base), 'name': f'linear_table_n{n}', 'points': fixed_frame,
        'symbols': symbols, 'site_selectors': table_sites,
        'description': 'Full independent open-box family; fixed geometric frame and opaque parameter/difference labels.',
    }
    points, permutation, geometry_sites = {}, {}, []
    for i in range(n):
        z = 3*i
        names = {label: f'{label}_{i}' for label in ('c00', 'c10', 'c11', 'c01', 'v0', 'v1', 'h0', 'h1')}
        for label, (x, y) in {'c00': (z,z), 'c10': (z+1,z), 'c11': (z+1,z+1), 'c01': (z,z+1)}.items():
            points[names[label]] = [_linear_form(d, x), _linear_form(d, y)]
        points[names['v0']] = [_linear_form(d, z, {2*i: 1}), _linear_form(d, z)]
        points[names['v1']] = [_linear_form(d, z, {2*i: 1}), _linear_form(d, z+1)]
        points[names['h0']] = [_linear_form(d, z), _linear_form(d, z, {2*i+1: 1})]
        points[names['h1']] = [_linear_form(d, z+1), _linear_form(d, z, {2*i+1: 1})]
        for left, right in (('c00','c00'), ('c11','c11'), ('c10','c01'), ('c01','c10'),
                            ('v0','h0'), ('h0','v0'), ('v1','h1'), ('h1','v1')):
            permutation[names[left]] = names[right]
        geometry_sites.extend([
            {'id': f'a{i}', 'kind': 'coordinate', 'point': names['v0'], 'axis': 0},
            {'id': f'b{i}', 'kind': 'coordinate', 'point': names['h0'], 'axis': 1},
        ])
    geometry = {
        **copy.deepcopy(base), 'name': f'linear_geometry_n{n}', 'points': points,
        'symbols': {}, 'site_selectors': geometry_sites,
        'reflection': {'id': 'diagonal_reflection', 'matrix': [[0, 1], [1, 0]],
                       'offset': [0, 0], 'points': list(points), 'permutation': permutation},
        'description': 'All independent real split parameters; reflection of stored cut endpoints is equivalent to equality of opposite rectangle areas.',
    }
    return table, geometry


def _polynomial_add(left, right):
    a = list(map(Fraction, left)) if isinstance(left, list) else [Fraction(left)]
    b = list(map(Fraction, right)) if isinstance(right, list) else [Fraction(right)]
    result = [Fraction(0)] * max(len(a), len(b))
    for values in (a, b):
        for i, value in enumerate(values):
            result[i] += value
    while len(result) > 1 and result[-1] == 0:
        result.pop()
    encoded = list(map(_rational, result))
    return encoded[0] if len(encoded) == 1 else encoded


def _dissection_scene(a, b, translation=0):
    original = {
        'O00': [0, 0], 'O10': [1, 0], 'O11': [1, 1], 'O01': [0, 1],
        'V0': [a, 0], 'V1': [a, 1], 'H0': [0, b], 'H1': [1, b], 'X': [a, b],
    }
    points = {name: [_polynomial_add(x, translation), _polynomial_add(y, translation)]
              for name, (x, y) in original.items()}
    segments = {
        'bottom': ['O00', 'O10'], 'right': ['O10', 'O11'],
        'top': ['O11', 'O01'], 'left': ['O01', 'O00'],
        'vertical': ['V0', 'V1'], 'horizontal': ['H0', 'H1'],
    }
    polygons = {
        'outer': ['O00', 'O10', 'O11', 'O01'],
        'lower_left': ['O00', 'V0', 'X', 'H0'],
        'lower_right': ['V0', 'O10', 'H1', 'X'],
        'upper_right': ['X', 'H1', 'O11', 'V1'],
        'upper_left': ['H0', 'X', 'V1', 'O01'],
    }
    return {'points': points, 'segments': segments, 'polygons': polygons,
            'groups': {'dissection': list(segments)}}


def _dissection_primitives(scene, include_halfturn=True):
    primitives = [
        {'id': 'diagonal_symmetry', 'kind': 'reflection', 'points': list(scene['points']),
         'matrix': [[0, 1], [1, 0]], 'offset': [0, 0]},
    ]
    if include_halfturn:
        primitives.append(
            {'id': 'central_halfturn', 'kind': 'rotation', 'points': list(scene['points']),
             'matrix': [[-1, 0], [0, -1]], 'offset': [1, 1]},
        )
    primitives.extend([
        {'id': 'outer_convex', 'kind': 'convex', 'polygon': 'outer'},
        {'id': 'vertical_alignment', 'kind': 'parallel', 'segments': ['vertical', 'left']},
    ])
    return primitives


def _area_quantities():
    return [
        {'id': 'total_area', 'terms': [[1, p] for p in ('lower_left', 'lower_right', 'upper_right', 'upper_left')]},
        {'id': 'offdiagonal_difference', 'terms': [[1, 'upper_left'], [-1, 'lower_right']]},
        {'id': 'first_minus_second', 'terms': [[1, 'lower_left'], [-1, 'upper_left']]},
    ]


def _motion_wrapper(name, description, family, quantities):
    return {
        'mode': 'continuous', 'name': name, 'description': description,
        'family': family, 'query_formula': True, 'site_observations': [],
        'quantities': quantities,
        'salient': ['geom:' + p['id'] for p in family['primitives']],
    }


def diagonal_dissection():
    scene = _dissection_scene([0, 1], [0, 1])
    family = {
        'scene': scene, 'primitives': _dissection_primitives(scene),
        'interval': ['1/4', '3/4'],
        'gestures': [{'id': 'full', 'interval': ['1/4', '3/4']},
                     {'id': 'locked_at_half', 'interval': ['1/2', '1/2']}],
    }
    return _motion_wrapper(
        'diagonal_dissection_motion',
        'Both split coordinates equal t. Opposite off-diagonal areas agree for every legal split; the four rectangles are congruent only at t=1/2. The locked protocol fails to falsify that specialization.',
        family, _area_quantities(),
    )


def asymmetric_dissection():
    scene = _dissection_scene([0, 1], '1/2')
    family = {
        'scene': scene, 'primitives': _dissection_primitives(scene),
        'interval': ['1/4', '3/4'],
        'gestures': [{'id': 'full', 'interval': ['1/4', '3/4']},
                     {'id': 'locked_at_half', 'interval': ['1/2', '1/2']}],
    }
    return _motion_wrapper(
        'asymmetric_dissection_motion',
        'The vertical split is t and the horizontal split is 1/2. Diagonal symmetry and off-diagonal area equality hold only at t=1/2; the total partition area remains one.',
        family, _area_quantities(),
    )


def translated_half_split():
    scene = _dissection_scene('1/2', '1/2', translation=[0, 1])
    family = {
        'scene': scene, 'primitives': _dissection_primitives(scene, include_halfturn=False),
        'interval': ['1/4', '3/4'],
        'gestures': [{'id': 'translate', 'interval': ['1/4', '3/4']}],
    }
    quantities = _area_quantities()
    quantities += [{'id': 'area_' + name, 'terms': [[1, name]]}
                   for name in ('lower_left', 'lower_right', 'upper_right', 'upper_left')]
    return _motion_wrapper(
        'translated_half_split_motion',
        'A square cut at 1/2 in both directions translates by (t,t), giving actual nonzero motion while all four tile areas stay 1/4. This separate restricted family certifies preservation only; failed exposure relative to the larger legal split family is tested by its locked_at_half protocol.',
        family, quantities,
    )


def algebraic_degeneracy():
    scene = {
        'points': {'a': [0, 0], 'b': [[-2, 0, 1], 0], 'c': [0, 1], 'd': [1, 1]},
        'segments': {'first': ['a', 'b'], 'second': ['c', 'd']},
        'polygons': {}, 'groups': {},
    }
    family = {
        'scene': scene,
        'primitives': [{'id': 'parallel', 'kind': 'parallel', 'segments': ['first', 'second']}],
        'interval': [1, 2], 'gestures': [{'id': 'full', 'interval': [1, 2]}],
    }
    return _motion_wrapper(
        'algebraic_parallel_degeneracy',
        'The first segment has horizontal displacement t^2-2. Parallelism requires nonzero segments, so it fails exactly at the algebraic parameter sqrt(2), an isolated zero-length degeneracy.',
        family, [],
    )


def write_examples(directory, n=2):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    specs = list(linear_pair(n))
    specs += [diagonal_dissection(), asymmetric_dissection(), translated_half_split(), algebraic_degeneracy()]
    paths = []
    for spec in specs:
        path = directory / (spec['name'] + '.json')
        with path.open('w', encoding='utf-8') as stream:
            json.dump(spec, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write('\n')
        paths.append(path)
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--n', type=int, default=2)
    parser.add_argument('--n3', action='store_const', const=3, dest='n')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent / 'examples')
    parser.add_argument('--reports', type=Path, help='optionally analyze the generated specifications')
    args = parser.parse_args()
    paths = write_examples(args.output, args.n)
    result = {'specifications': [str(path) for path in paths]}
    if args.reports is not None:
        from analyze import analyze
        args.reports.mkdir(parents=True, exist_ok=True)
        reports = []
        for path in paths:
            with path.open(encoding='utf-8') as stream:
                report = analyze(json.load(stream))
            target = args.reports / (path.stem + '.report.json')
            with target.open('w', encoding='utf-8') as stream:
                json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
                stream.write('\n')
            reports.append({'report': str(target), 'metrics': report['metrics']})
        result['reports'] = reports
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
