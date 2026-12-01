#!/usr/bin/env python3
"""Generate exact Q58 diagram pairs and a same-input layout-artifact control.

    python examples.py --n 2 --output examples
    python examples.py --n3 --output examples_n3 --reports reports_n3

Each pair enumerates the same independent product family. The table stores every
input parameter and one local summary per row. Its geometric frame is fixed;
numeric labels are opaque to spatial predicates and remain readable as raw sites.
The geometric encoding stores two independently varying coordinates per row.
No case supplies precomputed geometric truth or an answer to the semantic query.

The finite geometry family uses a,b in {1/3,2/3}; continuous motion is specified
separately, without substituting sampled coordinate values for a real continuum.
"""

import argparse
import copy
from fractions import Fraction
from itertools import product
import json
from pathlib import Path


def _rational(value):
    value = Fraction(value)
    return value.numerator if value.denominator == 1 else str(value)


def _path(field, index):
    return {'path': [field, index]}


def _operation(name, *args):
    return {'op': name, 'args': list(args)}


def _comparison_query(n, relation, left='u', right='v'):
    return _operation('all', *(
        _operation(relation, _path(left, i), _path(right, i)) for i in range(n)
    ))


def _area_query(n):
    return _operation('all', *(
        _operation(
            'eq',
            _operation('mul', _path('a', i), _operation('sub', 1, _path('b', i))),
            _operation('mul', _operation('sub', 1, _path('a', i)), _path('b', i)),
        ) for i in range(n)
    ))


def _case_id(bits):
    return 'bits_' + ''.join(str(bit) for bit in bits)


def _edit_edges(bit_vectors):
    """Both directions of each edit changing exactly one independent scalar."""
    edges = []
    for bits in bit_vectors:
        for i in range(len(bits)):
            neighbor = bits[:i] + (1-bits[i],) + bits[i+1:]
            edges.append([_case_id(bits), _case_id(neighbor)])
    return edges


def _frame(n):
    scene = {
        'points': {'A': [0, 0], 'B': [4, 0], 'C': [4, n+1],
                   'D': [0, n+1], 'M': [2, 0]},
        'segments': {'bottom': ['A', 'B'], 'top': ['D', 'C']},
        'polygons': {'frame': ['A', 'B', 'C', 'D']},
        'groups': {},
    }
    primitives = [
        {'id': 'frame_convex', 'kind': 'convex', 'polygon': 'frame'},
        {'id': 'frame_halfturn', 'kind': 'rotation', 'points': ['A', 'B', 'C', 'D'],
         'matrix': [[-1, 0], [0, -1]], 'offset': [4, n+1]},
        {'id': 'header_alignment', 'kind': 'collinear', 'points': ['A', 'M', 'B']},
    ]
    return scene, primitives


def _relational_scene(u, v):
    points, segments, anchors, sites = {}, {}, [], []
    n = len(u)
    for i in range(n):
        left, right, first, second = (f'{prefix}{i}' for prefix in ('L', 'R', 'U', 'V'))
        points[left], points[right] = [3*i, 0], [3*i+2, 0]
        points[first], points[second] = [3*i+1, u[i]], [3*i+1, v[i]]
        segments[f'left{i}'], segments[f'right{i}'] = [left, first], [second, right]
        if i:
            segments[f'join{i-1}'] = [f'R{i-1}', left]
        anchors.extend([left, right])
        sites.extend([
            {'id': f'u{i}', 'kind': 'coordinate', 'point': first, 'axis': 1},
            {'id': f'v{i}', 'kind': 'coordinate', 'point': second, 'axis': 1},
        ])
    names = list(segments)
    scene = {'points': points, 'segments': segments, 'polygons': {}, 'groups': {'path': names}}
    primitives = [
        {'id': 'goal_connected', 'kind': 'connected', 'group': 'path'},
        {'id': 'crossing_free', 'kind': 'crossings', 'segments': names, 'relation': 'eq', 'count': 0},
        {'id': 'anchor_alignment', 'kind': 'collinear', 'points': anchors},
    ]
    return scene, primitives, sites


def _order_scene(u, v):
    n = len(u)
    points = {'base_left': [0, 0], 'base_right': [n+1, 0],
              'roof_right': [n+1, 1], 'roof_left': [0, 1]}
    sites, samples = [], []
    for i in range(n):
        sample, roof = f'sample{i}', f'roof{i}'
        points[sample], points[roof] = [i+1, 1+u[i]], [i+1, 1+v[i]]
        samples.append(sample)
        sites.extend([
            {'id': f'u{i}', 'kind': 'coordinate', 'point': sample, 'axis': 1},
            {'id': f'v{i}', 'kind': 'coordinate', 'point': roof, 'axis': 1},
        ])
    polygon = ['base_left', 'base_right', 'roof_right']
    polygon += [f'roof{i}' for i in reversed(range(n))]
    polygon.append('roof_left')
    scene = {
        'points': points,
        'segments': {'base': ['base_left', 'base_right'], 'guide': ['roof_left', 'roof_right']},
        'polygons': {'region': polygon},
        'groups': {},
    }
    primitives = [
        {'id': 'goal_enclosure', 'kind': 'contains', 'polygon': 'region', 'points': samples, 'boundary': 'closed'},
        {'id': 'roof_convex', 'kind': 'convex', 'polygon': 'region'},
        {'id': 'base_alignment', 'kind': 'parallel', 'segments': ['base', 'guide']},
    ]
    return scene, primitives, sites


def _geometry_scene(a, b):
    points, segments, polygons, sites, cut_names = {}, {}, {}, [], []
    for i, (aa, bb) in enumerate(zip(a, b)):
        aa, bb, z = Fraction(aa), Fraction(bb), 3*i
        corner_names = [f'c{i}_{suffix}' for suffix in ('00', '10', '11', '01')]
        for name, xy in zip(corner_names, ([z,z], [z+1,z], [z+1,z+1], [z,z+1])):
            points[name] = xy
        for j in range(4):
            segments[f'boundary{i}_{j}'] = [corner_names[j], corner_names[(j+1) % 4]]
        polygons[f'square{i}'] = corner_names
        vertical, horizontal = [f'av{i}_0', f'av{i}_1'], [f'bh{i}_0', f'bh{i}_1']
        points[vertical[0]], points[vertical[1]] = [_rational(z+aa), z], [_rational(z+aa), z+1]
        points[horizontal[0]], points[horizontal[1]] = [z, _rational(z+bb)], [z+1, _rational(z+bb)]
        segments[f'vertical{i}'], segments[f'horizontal{i}'] = vertical, horizontal
        cut_names.extend([f'vertical{i}', f'horizontal{i}'])
        sites.extend([
            {'id': f'a{i}', 'kind': 'coordinate', 'point': vertical[0], 'axis': 0},
            {'id': f'b{i}', 'kind': 'coordinate', 'point': horizontal[0], 'axis': 1},
        ])
    scene = {'points': points, 'segments': segments, 'polygons': polygons,
             'groups': {'dissections': list(segments)}}
    primitives = [
        {'id': 'goal_reflection', 'kind': 'reflection', 'points': list(points),
         'matrix': [[0, 1], [1, 0]], 'offset': [0, 0]},
        {'id': 'square_convex', 'kind': 'convex', 'polygon': 'square0'},
        {'id': 'one_crossing_per_square', 'kind': 'crossings', 'segments': cut_names,
         'relation': 'eq', 'count': len(a)},
    ]
    return scene, primitives, sites


def _symbol_sites(n, fields):
    return [{'id': f'{field}{i}', 'kind': 'symbol', 'name': f'{field}{i}'}
            for i in range(n) for field in fields]


def _specification(name, query, cases, primitives, sites, edges, description):
    return {
        'mode': 'finite', 'name': name, 'description': description,
        'query': query, 'cases': cases, 'primitives': primitives,
        'site_selectors': sites,
        'salient': ['geom:' + primitive['id'] for primitive in primitives],
        'edges': edges,
    }


def make_pairs(n=2):
    """Return world -> (table specification, geometric specification)."""
    if type(n) is not int or n < 1:
        raise ValueError('n must be a positive integer')
    bit_vectors = list(product((0, 1), repeat=2*n))
    edges = _edit_edges(bit_vectors)
    frame, frame_primitives = _frame(n)
    pairs = {}
    world_descriptions = {
        'relational': 'Connectedness of a subgraph of the labeled path on n+1 vertices.',
        'order': 'Inclusion U subseteq V in the Boolean lattice on n labeled elements.',
        'geometry': 'Equality of the upper-left and lower-right rectangle areas in every unit-square dissection.',
    }
    for world in ('relational', 'order', 'geometry'):
        table_cases, geometry_cases = [], []
        if world == 'geometry':
            query, fields = _area_query(n), ('a', 'b', 'd')
        else:
            query = _comparison_query(n, 'eq' if world == 'relational' else 'le')
            fields = ('u', 'v', 'c')
        for bits in bit_vectors:
            first, second = bits[:n], bits[n:]
            if world == 'relational':
                u, v = [2*x-1 for x in first], [2*x-1 for x in second]
                instance = {'u': u, 'v': v}
                symbols = {f'{field}{i}': value for i in range(n)
                           for field, value in (('u', u[i]), ('v', v[i]), ('c', u[i] == v[i]))}
                scene, primitives, sites = _relational_scene(u, v)
            elif world == 'order':
                u, v = list(first), list(second)
                instance = {'u': u, 'v': v}
                symbols = {f'{field}{i}': value for i in range(n)
                           for field, value in (('u', u[i]), ('v', v[i]), ('c', u[i] <= v[i]))}
                scene, primitives, sites = _order_scene(u, v)
            else:
                a = [_rational(Fraction(1+x, 3)) for x in first]
                b = [_rational(Fraction(1+x, 3)) for x in second]
                instance = {'a': a, 'b': b}
                symbols = {f'{field}{i}': value for i in range(n)
                           for field, value in (('a', a[i]), ('b', b[i]),
                                                ('d', _rational(Fraction(a[i])-Fraction(b[i]))))}
                scene, primitives, sites = _geometry_scene(a, b)
            case_id = _case_id(bits)
            table_cases.append({'id': case_id, 'instance': copy.deepcopy(instance),
                                'scene': copy.deepcopy(frame), 'symbols': symbols})
            geometry_cases.append({'id': case_id, 'instance': copy.deepcopy(instance), 'scene': scene})
        table = _specification(
            f'{world}_table_n{n}', copy.deepcopy(query), table_cases,
            copy.deepcopy(frame_primitives), _symbol_sites(n, fields), copy.deepcopy(edges),
            world_descriptions[world] + ' Opaque labels retain every input and one explicitly computed local summary; frame geometry is constant.',
        )
        geometry = _specification(
            f'{world}_geometry_n{n}', copy.deepcopy(query), geometry_cases,
            primitives, sites, copy.deepcopy(edges),
            world_descriptions[world] + ' Geometry has two independent varying scalar sites per row and a single global goal predicate.',
        )
        pairs[world] = (table, geometry)
    return pairs


def layout_artifact_control():
    """Two drawings of the same numeric input; no reading is needed for Q."""
    cases = []
    layouts = {
        'crossed': {'a': [0, 0], 'b': [2, 2], 'c': [0, 2], 'd': [2, 0]},
        'uncrossed': {'a': [0, 0], 'b': [2, 0], 'c': [0, 2], 'd': [2, 2]},
    }
    for case_id, points in layouts.items():
        cases.append({
            'id': case_id, 'instance': {'value': 7}, 'symbols': {'value': 7},
            'scene': {'points': points, 'segments': {'s': ['a', 'b'], 't': ['c', 'd']},
                      'polygons': {}, 'groups': {'strokes': ['s', 't']}},
        })
    primitives = [
        {'id': 'crossing', 'kind': 'crossings', 'segments': ['s', 't'], 'relation': 'ge', 'count': 1},
        {'id': 'stroke_contact', 'kind': 'connected', 'group': 'strokes'},
        {'id': 'parallel', 'kind': 'parallel', 'segments': ['s', 't']},
    ]
    return _specification(
        'layout_artifact_control', _operation('eq', {'path': ['value']}, 7), cases,
        primitives, [{'id': 'value', 'kind': 'symbol', 'name': 'value'}],
        [['crossed', 'uncrossed'], ['uncrossed', 'crossed']],
        'Identical input and required numeric symbol in two legal layouts. Optional strokes cross in one layout. The promised task is constant, so its certificate is empty.',
    )


def write_examples(directory, n=2):
    """Write six paired specifications and the independent layout control."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    specifications = [spec for pair in make_pairs(n).values() for spec in pair]
    specifications.append(layout_artifact_control())
    paths = []
    for spec in specifications:
        path = directory / (spec['name'] + '.json')
        with path.open('w', encoding='utf-8') as stream:
            json.dump(spec, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write('\n')
        paths.append(path)
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--n', type=int, default=2, help='number of independent parameter pairs; default 2')
    parser.add_argument('--n3', action='store_const', const=3, dest='n', help='generate the n=3 product families')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent / 'examples')
    parser.add_argument('--reports', type=Path, help='optionally also analyze every specification into this directory')
    args = parser.parse_args()
    paths = write_examples(args.output, args.n)
    result = {'specifications': [str(path) for path in paths]}
    if args.reports is not None:
        from analyze import analyze_finite
        args.reports.mkdir(parents=True, exist_ok=True)
        summaries = []
        for path in paths:
            with path.open(encoding='utf-8') as stream:
                report = analyze_finite(json.load(stream))
            target = args.reports / (path.stem + '.report.json')
            with target.open('w', encoding='utf-8') as stream:
                json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
                stream.write('\n')
            summaries.append({'report': str(target), 'metrics': report['metrics']})
        result['reports'] = summaries
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
