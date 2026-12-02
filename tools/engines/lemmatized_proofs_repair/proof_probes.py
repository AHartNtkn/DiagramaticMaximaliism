"""Claim-only symbolic proof probes; labels are presentation metadata."""
from copy import deepcopy


def one_parameter_incidence_family():
    return {
        'kind': 'proof', 'variables': ['t'],
        'points': {'o': [0, 0], 'a': [1, 0], 'b': [0, 1], 'c': [1, 1],
                   'u': [2, 0], 'v': [0, 3], 'w': ['t', 't']},
        'premises': [{'relation': 'collinear', 'points': p}
                     for p in [['o', 'a', 'u'], ['o', 'b', 'v'], ['o', 'c', 'w']]],
        'claim': {'relation': 'collinear', 'intersections': [
            [['a', 'b'], ['u', 'v']], [['a', 'c'], ['u', 'w']],
            [['b', 'c'], ['v', 'w']]]},
    }


def incidence_family():
    """Three independent radial scales; all guards are input premises."""
    spec = one_parameter_incidence_family()
    spec['variables'] = ['u0', 'v0', 'w0']
    spec['points']['u'] = ['u0', 0]
    spec['points']['v'] = [0, 'v0']
    spec['points']['w'] = ['w0', 'w0']
    spec['assumptions'] = [
        {'relation': 'nonzero', 'expression': expression}
        for expression in ['u0', 'v0', 'w0', {'sub': ['u0', 1]}, {'sub': ['v0', 1]},
                           {'sub': ['w0', 'u0']}, {'sub': ['w0', 'v0']}]
    ]
    return spec


def metric_section_family():
    return {
        'kind': 'proof', 'variables': ['h'],
        'assumptions': [{'relation': 'nonzero', 'expression': 'h'}],
        'points': {'v': [0, 0, 0]},
        'planes': {'section': [0, '3/5', '4/5', {'neg': 'h'}]},
        'quadrics': {'surface': [[1, 0, 0, 0], [0, 1, 0, 0],
                                  [0, 0, '-9/16', 0], [0, 0, 0, 0]]},
        'claim': {'relation': 'squared_distance_ratio', 'quadric': 'surface',
                  'plane': 'section', 'vertex': 'v'},
    }


def primitive_requests():
    sphere = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -4]]
    other = [[1, 0, 0, -2], [0, 1, 0, 0], [0, 0, 1, 0], [-2, 0, 0, 0]]
    base = {'kind': 'proof', 'variables': [],
            'points': {'o': [0, 0, 0], 'p': [2, 0, 0]},
            'planes': {'h': [0, 0, 1, -1]}, 'quadrics': {'s': sphere, 't': other}}
    claims = [
        {'relation': 'construct', 'operation': 'sphere', 'center': 'o', 'radius_squared': 4},
        {'relation': 'construct', 'operation': 'cone', 'vertex': 'o', 'axis': [0, 0, 1], 'opening_squared': '9/16'},
        {'relation': 'construct', 'operation': 'plane_sphere_circle', 'sphere': 's', 'plane': 'h'},
        {'relation': 'construct', 'operation': 'tangent_plane', 'quadric': 's', 'point': 'p'},
        {'relation': 'construct', 'operation': 'sphere_sphere_circle', 'first': 's', 'second': 't'},
        {'relation': 'construct', 'operation': 'line_quadric', 'quadric': 's', 'point': 'o', 'direction': [1, 1, 0]},
    ]
    return [dict(deepcopy(base), claim=claim) for claim in claims]


def probes():
    return [incidence_family(), metric_section_family()]+primitive_requests()
