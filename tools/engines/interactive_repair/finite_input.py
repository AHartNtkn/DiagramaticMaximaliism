"""Strict data grammar for Q103. No auditing, search, or Pareto decisions."""
import copy
import json
import re
from fractions import Fraction


def rational(x):
    if not isinstance(x, str) or re.fullmatch(r'-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?', x) is None:
        raise ValueError('Expected a rational string, got %r' % (x,))
    return Fraction(x)


def scalar(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else str(x.numerator) + '/' + str(x.denominator)


def _pairs(items):
    out = {}
    for key, value in items:
        if key in out:
            raise ValueError('Duplicate JSON key: ' + key)
        out[key] = value
    return out


def _bad_number(x):
    raise ValueError('JSON floats and nonfinite constants are forbidden: ' + x)


def loads(text):
    return json.loads(text, object_pairs_hook=_pairs,
                      parse_float=_bad_number, parse_constant=_bad_number)


def no_floats(value):
    if isinstance(value, float):
        raise ValueError('Floating-point value forbidden')
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError('Object keys must be strings')
            no_floats(item)
    elif isinstance(value, list):
        for item in value:
            no_floats(item)


def _fields(obj, allowed, required=()):
    if not isinstance(obj, dict):
        raise ValueError('Expected a JSON object')
    unknown = set(obj) - set(allowed)
    missing = set(required) - set(obj)
    if unknown or missing:
        raise ValueError('Unknown fields %r; missing fields %r' % (sorted(unknown), sorted(missing)))


def _ident(x):
    if not isinstance(x, str) or not x:
        raise ValueError('Expected a nonempty string ID')
    return x


def _ids(xs, within=None, nonempty=False):
    if not isinstance(xs, list) or (nonempty and not xs):
        raise ValueError('Expected a%s list' % (' nonempty' if nonempty else ''))
    for x in xs:
        _ident(x)
    if len(set(xs)) != len(xs):
        raise ValueError('Repeated ID')
    if within is not None and not set(xs) <= set(within):
        raise ValueError('Unknown state ID')
    return xs


def _bool(x):
    if type(x) is not bool:
        raise ValueError('Expected a Boolean')
    return x


def _map(mapping, domain, values=None, partial=False, nullable=False):
    if not isinstance(mapping, dict) or not set(mapping) <= set(domain):
        raise ValueError('Invalid map domain')
    if not partial and set(mapping) != set(domain):
        raise ValueError('Map must be total on its declared domain')
    for value in mapping.values():
        if value is None and nullable:
            continue
        _ident(value)
        if values is not None and value not in values:
            raise ValueError('Map target outside declared codomain')
    return mapping


def _vectors(mapping, domain):
    if not isinstance(mapping, dict) or set(mapping) != set(domain):
        raise ValueError('Vector map must have its exact declared domain')
    dim = None
    for v in mapping.values():
        if not isinstance(v, list) or not v:
            raise ValueError('Expected a nonempty vector')
        if dim is None:
            dim = len(v)
        if dim != len(v):
            raise ValueError('Inconsistent vector lengths')
        for x in v:
            rational(x)
        v[:] = [scalar(rational(x)) for x in v]
    return dim


def normalize(spec):
    """Validate and expand syntactic defaults; preserve mathematical declarations."""
    no_floats(spec)
    s = copy.deepcopy(spec)
    _fields(s, ['schema', 'id', 'states', 'legal', 'task', 'observation', 'grid',
                'viewport', 'points', 'geometry', 'laws', 'local_repair',
                'repair_constraints', 'views', 'cues', 'gestures', 'coupled',
                'preserve_repair', 'baseline', 'design'],
            ['schema', 'id', 'states', 'legal', 'task', 'grid', 'viewport'])
    if s['schema'] != 'q103.finite/1':
        raise ValueError('Unsupported finite schema')
    _ident(s['id'])
    M = _ids(s['states'], nonempty=True)
    C = _ids(s['legal'], M, nonempty=True)
    _map(s['task'], C)
    if 'observation' not in s:
        if s.get('baseline') is not None:
            raise ValueError('A baseline requires its actual observation')
        s['observation'] = dict(s['task'])
    _map(s['observation'], C)
    if rational(s['grid']) <= 0:
        raise ValueError('Grid step must be positive')
    s['grid'] = scalar(rational(s['grid']))
    if not isinstance(s['viewport'], list) or len(s['viewport']) != 2:
        raise ValueError('Viewport must be [lower, upper]')
    lo, hi = map(rational, s['viewport'])
    s['viewport'] = [scalar(lo), scalar(hi)]
    if lo >= hi:
        raise ValueError('Viewport must have lower < upper')
    s.setdefault('points', None)
    if s['points'] is not None:
        _vectors(s['points'], M)
        pts = [tuple(map(rational, s['points'][c])) for c in C]
        if len(set(pts)) != len(pts):
            raise ValueError('Legal point vectors must be distinct when Voronoi margin is requested')
    s.setdefault('geometry', None)
    source_dim = _vectors(s['geometry'], C) if s['geometry'] is not None else None
    s.setdefault('local_repair', None)
    if s['local_repair'] is not None:
        _map(s['local_repair'], M, M, partial=True, nullable=True)
    for key in ['laws', 'repair_constraints', 'views', 'cues', 'gestures', 'coupled', 'preserve_repair']:
        s.setdefault(key, [])
        if not isinstance(s[key], list):
            raise ValueError(key + ' must be a list')
    for key in ['laws', 'repair_constraints', 'views', 'cues', 'gestures', 'coupled']:
        names = [_ident(x.get('id')) if isinstance(x, dict) else _ident(None) for x in s[key]]
        if len(set(names)) != len(names):
            raise ValueError('Duplicate ' + key + ' ID')
    for law in s['laws']:
        _fields(law, ['id', 'truth', 'required'], ['id', 'truth'])
        _ids(law['truth'], M)
        _bool(law.setdefault('required', False))
    for constraint in s['repair_constraints']:
        _fields(constraint, ['id', 'sources', 'allowed', 'required'], ['id', 'sources', 'allowed'])
        # Repeated variables are legal relational constraints.
        if not isinstance(constraint['sources'], list) or any(x not in M for x in constraint['sources']):
            raise ValueError('Invalid constraint variables')
        if not isinstance(constraint['allowed'], list):
            raise ValueError('Invalid relation table')
        for row in constraint['allowed']:
            if not isinstance(row, list) or len(row) != len(constraint['sources']) or any(x not in C for x in row):
                raise ValueError('Invalid constraint tuple')
        _bool(constraint.setdefault('required', True))
    for view in s['views']:
        _fields(view, ['id', 'projection', 'required', 'enrich'], ['id', 'projection'])
        _map(view['projection'], M)
        _bool(view.setdefault('required', True))
        _bool(view.setdefault('enrich', False))
    for cue in s['cues']:
        _fields(cue, ['id', 'meaning', 'test', 'mode', 'required_true', 'task_pure'], ['id', 'meaning'])
        _ids(cue['meaning'], C)
        _ids(cue.setdefault('test', []), C)
        if cue.setdefault('mode', 'replace') not in ('strengthen', 'replace', 'exact'):
            raise ValueError('Invalid cue mode')
        _ids(cue.setdefault('required_true', []), C)
        _bool(cue.setdefault('task_pure', False))
    for kind in ['gestures', 'coupled']:
        for command in s[kind]:
            _fields(command, ['id', 'transition'], ['id', 'transition'])
            _map(command['transition'], C, M, nullable=True)
    _ids(s['preserve_repair'], M)
    s.setdefault('baseline', None)
    if s['baseline'] is not None:
        base = s['baseline']
        _fields(base, ['repair', 'view_repairs'], ['repair'])
        _map(base['repair'], M, M, partial=True, nullable=True)
        base.setdefault('view_repairs', {})
        if not isinstance(base['view_repairs'], dict) or not set(base['view_repairs']) <= {x['id'] for x in s['views']}:
            raise ValueError('Unknown baseline view')
        for view in s['views']:
            if view['id'] in base['view_repairs']:
                _map(base['view_repairs'][view['id']], set(view['projection'].values()), partial=True, nullable=True)
        if s['geometry'] is None:
            raise ValueError('A baseline requires displayed geometry')
    elif s['preserve_repair']:
        raise ValueError('Repair fidelity requires a baseline')
    s.setdefault('design', {})
    design = s['design']
    _fields(design, ['repairs', 'observations', 'gestures', 'geometry', 'charts',
                     'max_dimension', 'require_grid', 'require_observation_task', 'require_cue_task'])
    design.setdefault('repairs', 'all')
    rs = design['repairs']
    if isinstance(rs, str):
        if rs not in ('all', 'fixed') or (rs == 'fixed' and s['baseline'] is None):
            raise ValueError('Invalid retraction design mode')
    elif isinstance(rs, list):
        for r in rs:
            _map(r, M, C)
            if any(r[c] != c for c in C):
                raise ValueError('Listed repair must fix every legal state')
    else:
        raise ValueError('Invalid repair design')
    if design.setdefault('observations', 'fixed') not in ('fixed', 'refine'):
        raise ValueError('Invalid observation design')
    if design.setdefault('gestures', 'complete') not in ('fixed', 'repair', 'complete'):
        raise ValueError('Invalid gesture design')
    if design['gestures'] == 'complete':
        reserved = {'@target:' + c for c in C}
        if reserved & {x['id'] for x in s['gestures']}:
            raise ValueError('Generated command ID conflicts with a supplied ID')
    if design.setdefault('geometry', 'affine' if source_dim else 'task_grid') not in ('affine', 'task_grid'):
        raise ValueError('Invalid geometry design')
    if design['geometry'] == 'affine' and source_dim is None:
        raise ValueError('Affine charts need source geometry')
    dim = design.setdefault('max_dimension', 1)
    if type(dim) is not int or dim < 1:
        raise ValueError('max_dimension must be a positive integer')
    if design['geometry'] == 'affine':
        design.setdefault('charts', [{'matrix': [[str(int(i == j)) for j in range(source_dim)]
                                                 for i in range(source_dim)],
                                       'offset': ['0'] * source_dim}])
        if not isinstance(design['charts'], list) and design['charts'] != 'grid_extrema':
            raise ValueError('Charts must be a finite list or grid_extrema')
        for chart in (design['charts'] if isinstance(design['charts'], list) else []):
            _fields(chart, ['matrix', 'offset'], ['matrix', 'offset'])
            a, b = chart['matrix'], chart['offset']
            if not isinstance(a, list) or not a or not isinstance(b, list) or len(b) != len(a):
                raise ValueError('Invalid affine matrix dimensions')
            for row in a:
                if not isinstance(row, list) or len(row) != source_dim:
                    raise ValueError('Invalid affine matrix row')
                for value in row:
                    rational(value)
                row[:] = [scalar(rational(value)) for value in row]
            for value in b:
                rational(value)
            b[:] = [scalar(rational(value)) for value in b]
    else:
        if 'charts' in design:
            raise ValueError('task_grid mode has generated sites, not affine charts')
    for key, default in [('require_grid', True), ('require_observation_task', False), ('require_cue_task', False)]:
        _bool(design.setdefault(key, default))
    return s
