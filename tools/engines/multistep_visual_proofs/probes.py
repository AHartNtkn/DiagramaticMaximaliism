"""Generate contrasting claim-only requests. None supplies an auxiliary DAG."""
from copy import deepcopy
from pathlib import Path
import argparse
import json


def relation(op, lhs, rhs=0):
    return {'op': op, 'lhs': lhs, 'rhs': rhs}


def conjunction(*args):
    return {'op': 'and', 'args': list(args)}


def point(x, y):
    return {'sort': 'Point', 'coordinates': [x, y]}


def projection(depth=2, project=True):
    t = {'param': 't'}
    return {'version': 'Q104/1', 'parameters': ['t'], 'domain': True,
            'premises': {'A': point(0, 0), 'B': point(1, t), 'P': point(0, 1)},
            'policy': {'constructors': ['join', 'project'] if project else ['meet', 'perpendicular', 'join'], 'max_depth': depth},
            'claim': {'binders': [{'name': 'H', 'sort': 'Point'}], 'predicate': conjunction(
                relation('=', ['orient', 'A', 'B', 'H']),
                relation('=', ['dot', 'H', 'P', 'A', 'B']),
                relation('>=', ['quadrance', 'P', 'H']),
                relation('=', ['quadrance', 'P', 'A'], ['+', ['quadrance', 'P', 'H'], ['quadrance', 'H', 'A']]))}}


def pappus(depth=2):
    t = {'param': 't'}
    predicates = []
    for name, a, b, c, d in [('X', 'A', 'E', 'B', 'D'), ('Y', 'A', 'F', 'C', 'D'), ('Z', 'B', 'F', 'C', 'E')]:
        predicates.extend([relation('=', ['orient', a, b, name]), relation('=', ['orient', c, d, name])])
    predicates.append(relation('=', ['orient', 'X', 'Y', 'Z']))
    return {'version': 'Q104/1', 'parameters': ['t'],
            'domain': conjunction(relation('>', t), relation('<', t, 1)),
            'premises': {'A': point(0, 0), 'B': point(1, 0), 'C': point(2, 0),
                         'D': point(0, 1), 'E': point(t, 1), 'F': point(3, 1)},
            'policy': {'constructors': ['join', 'meet'], 'max_depth': depth},
            'claim': {'binders': [{'name': n, 'sort': 'Point'} for n in ('X', 'Y', 'Z')],
                      'predicate': conjunction(*predicates)}}


def equilateral(linear=False, depth=2):
    return {'version': 'Q104/1', 'parameters': [], 'domain': True,
            'premises': {'A': point(0, 0), 'B': point(1, 0)},
            'policy': {'constructors': ['join', 'meet', 'midpoint', 'perpendicular', 'project', 'reflect'] if linear else ['circle', 'circle_circle'],
                       'max_depth': depth},
            'claim': {'binders': [{'name': 'W', 'sort': 'Point'}], 'predicate': conjunction(
                relation('=', ['quadrance', 'A', 'W'], ['quadrance', 'A', 'B']),
                relation('=', ['quadrance', 'B', 'W'], ['quadrance', 'A', 'B']),
                relation('>', ['orient', 'A', 'B', 'W']))}}


def intersection(gated=False):
    t = {'param': 't'}
    return {'version': 'Q104/1', 'parameters': ['t'], 'domain': relation('!=', t) if gated else True,
            'premises': {'L': {'sort': 'Line', 'coefficients': [0, 1, 0]},
                         'M': {'sort': 'Line', 'coefficients': [t, 1, -1]}},
            'policy': {'constructors': ['meet'], 'max_depth': 1},
            'claim': {'binders': [{'name': 'X', 'sort': 'Point'}], 'predicate': conjunction(
                relation('=', ['line_value', 'L', 'X']), relation('=', ['line_value', 'M', 'X']))}}


def ambient(positive=True):
    spec = projection()
    s = {'param': 's'}
    spec['parameters'] = ['s']
    spec['premises']['B'] = point(1, 1)
    spec['metric'] = [1, 0, s]
    spec['axioms'] = {'positive_metric': relation('>', s),
                      'nonisotropic_axis': relation('!=', ['+', 1, s])}
    spec['active_axioms'] = list(spec['axioms']) if positive else ['nonisotropic_axis']
    return spec


def cubic():
    return {'version': 'Q104/1', 'parameters': [], 'domain': True,
            'premises': {'A': point(0, 0), 'B': point(1, 0)},
            'policy': {'constructors': ['midpoint', 'circle', 'circle_circle'], 'max_depth': 2},
            'claim': {'binders': [{'name': 'R', 'sort': 'Point'}], 'predicate': conjunction(
                relation('=', ['pow', ['coord', 'R', 0], 3], 2),
                relation('=', ['coord', 'R', 1]), relation('>', ['coord', 'R', 0]))}}


def false_square():
    return {'version': 'Q104/1', 'parameters': ['t'], 'domain': True, 'premises': {},
            'policy': {'constructors': [], 'max_depth': 0},
            'claim': {'binders': [], 'predicate': relation('>', ['square', {'param': 't'}])}}


def tangent():
    return {'version': 'Q104/1', 'parameters': ['t'], 'domain': relation('>=', {'param': 't'}),
            'premises': {'C': {'sort': 'Circle', 'center': [0, 0], 'radius_squared': ['+', 1, {'param': 't'}]},
                         'L': {'sort': 'Line', 'coefficients': [0, 1, -1]}},
            'policy': {'constructors': ['line_circle'], 'max_depth': 1},
            'claim': {'binders': [{'name': 'X', 'sort': 'Point'}], 'predicate': conjunction(
                relation('=', ['circle_value', 'C', 'X']), relation('=', ['line_value', 'L', 'X']))}}


def reciprocal(affine=False):
    t = {'param': 't'}
    return {'version': 'Q104/1', 'parameters': ['t'], 'domain': relation('>', t),
            'premises': {'O': point(0, 0), 'I': point(1, 0), 'J': point(1, 1), 'P': point(t, 1)},
            'policy': ({'constructors': ['affine', 'midpoint'], 'affine_weights': ['-1', '0', '1/2', '1', '2'], 'max_depth': 1}
                       if affine else {'constructors': ['join', 'meet'], 'max_depth': 2}),
            'claim': {'binders': [{'name': 'X', 'sort': 'Point'}], 'predicate': conjunction(
                relation('=', ['orient', 'O', 'P', 'X']), relation('=', ['orient', 'I', 'J', 'X']))}}


def incidence_foot():
    spec = projection()
    spec['policy']['constructors'] = ['join', 'meet']
    return spec


def premise_signature(gated=False):
    t = {'param': 't'}
    return {'version': 'Q104/1', 'parameters': ['t'],
            'domain': relation('!=', t) if gated else True,
            'premises': {'L': {'sort': 'Line', 'coefficients': [t, 0, 0]}},
            'policy': {'constructors': [], 'max_depth': 0},
            'claim': {'binders': [], 'predicate': True}}


def support_antichains():
    t = {'param': 't'}
    left, right = relation('<=', t, 1), relation('>=', t)
    return {'version': 'Q104/1', 'parameters': ['t'], 'domain': True,
            'premises': {'A': point(0, 0), 'B': point(1, 0)},
            'axioms': {'left': left, 'right': right},
            'policy': {'constructors': [], 'max_depth': 0},
            'claim': {'binders': [{'name': 'W', 'sort': 'Point'}], 'predicate': conjunction(
                relation('=', ['coord', 'W', 1]),
                {'op': 'or', 'args': [conjunction(relation('=', ['coord', 'W', 0]), left),
                                     conjunction(relation('=', ['coord', 'W', 0], 1), right)]})}}


def catalogue():
    return {
        '01-projection-depth2': projection(),
        '02-projection-depth1-obstruction': projection(1),
        '03-projection-depth3': projection(3, False),
        '04-pappus-depth2': pappus(),
        '05-pappus-depth1-obstruction': pappus(1),
        '06-equilateral-quadratic': equilateral(),
        '07-equilateral-linear-obstruction': equilateral(True),
        '08-degenerate-intersection-false': intersection(False),
        '09-intersection-gated': intersection(True),
        '10-ambient-positive': ambient(True),
        '11-ambient-indefinite': ambient(False),
        '12-cubic-obstruction': cubic(),
        '13-false-square': false_square(),
        '14-tangent-stratum': tangent(),
        '15-reciprocal-incidence': reciprocal(),
        '16-reciprocal-affine-obstruction': reciprocal(True),
        '17-projection-incidence-obstruction': incidence_foot(),
    }


EXPECTED = {
    '01-projection-depth2': ('PROVED', 2),
    '02-projection-depth1-obstruction': ('NO_CONSTRUCTION_IN_POLICY', None),
    '03-projection-depth3': ('PROVED', 3),
    '04-pappus-depth2': ('PROVED', 2),
    '05-pappus-depth1-obstruction': ('NO_CONSTRUCTION_IN_POLICY', None),
    '06-equilateral-quadratic': ('PROVED', 2),
    '07-equilateral-linear-obstruction': ('NO_CONSTRUCTION_IN_POLICY', None),
    '08-degenerate-intersection-false': ('FALSE_CLAIM', None),
    '09-intersection-gated': ('PROVED', 1),
    '10-ambient-positive': ('PROVED', 2),
    '11-ambient-indefinite': ('INSUFFICIENT_AMBIENT_AXIOMS', None),
    '12-cubic-obstruction': ('NO_CONSTRUCTION_IN_POLICY', None),
    '13-false-square': ('FALSE_CLAIM', None),
    '14-tangent-stratum': ('PROVED', 1),
    '15-reciprocal-incidence': ('PROVED', 2),
    '16-reciprocal-affine-obstruction': ('NO_CONSTRUCTION_IN_POLICY', None),
    '17-projection-incidence-obstruction': ('NO_CONSTRUCTION_IN_POLICY', None),
}


def rename(spec, replacements):
    def walk(value):
        if isinstance(value, str):
            return replacements.get(value, value)
        if isinstance(value, list):
            return [walk(x) for x in value]
        if isinstance(value, dict):
            return {replacements.get(k, k): walk(v) for k, v in value.items()}
        return value
    return walk(spec)


def shear_chart(spec):
    """Change coordinates by (x,y)->(2x+y+3,x+y-2), transporting G=I."""
    out = deepcopy(spec)
    for raw in out['premises'].values():
        if raw['sort'] != 'Point':
            raise ValueError('this probe helper transforms point-premise inputs')
        x, y = raw['coordinates']
        raw['coordinates'] = [['+', ['*', 2, x], y, 3], ['+', x, y, -2]]
    out['metric'] = [2, -3, 5]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', nargs='?', default='probes')
    args = parser.parse_args()
    directory = Path(args.directory)
    directory.mkdir(parents=True, exist_ok=True)
    for name, spec in catalogue().items():
        (directory / (name + '.json')).write_text(json.dumps(spec, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
