"""Safe input semantics shared by the producer and standalone checker.

This module parses data and evaluates declared mathematical queries. It contains
no search, decision-tree optimization, certificate generation or motion analysis.
"""
import hashlib
import json
import sympy as sp
from geometry import rational, evaluate_scene


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def serial(value):
    if isinstance(value, sp.Rational):
        return str(value)
    if isinstance(value, (tuple, list)):
        return [serial(x) for x in value]
    if isinstance(value, dict):
        return {str(k): serial(v) for k, v in value.items()}
    return value


def query(expression, instance):
    if isinstance(expression, bool):
        return expression
    if isinstance(expression, (int, str)):
        return rational(expression)
    if not isinstance(expression, dict):
        raise ValueError('query must be a Boolean, rational, path, or operation')
    if set(expression) == {'path'}:
        result = instance
        for index in expression['path']:
            result = result[index]
        if isinstance(result, bool):
            return result
        return rational(result)
    if set(expression) != {'op', 'args'} or not isinstance(expression['args'], list):
        raise ValueError('malformed query operation')
    args = [query(x, instance) for x in expression['args']]
    op = expression['op']
    if op in {'all', 'any'}:
        if any(type(a) is not bool for a in args):
            raise ValueError('Boolean arguments required')
        return all(args) if op == 'all' else any(args)
    if op == 'not' and len(args) == 1 and type(args[0]) is bool:
        return not args[0]
    if op in {'eq', 'lt', 'le'} and len(args) == 2:
        a, b = args
        return bool(a == b) if op == 'eq' else bool(a < b) if op == 'lt' else bool(a <= b)
    if op in {'add', 'mul'} and args and all(isinstance(a, sp.Rational) for a in args):
        return sum(args, sp.Rational(0)) if op == 'add' else sp.prod(args)
    if op == 'sub' and len(args) == 2 and all(isinstance(a, sp.Rational) for a in args):
        return args[0] - args[1]
    raise ValueError('unsupported query operation or arity: ' + str(op))


def finite_rows(spec):
    cases = spec.get('cases')
    if not isinstance(cases, list) or not cases:
        raise ValueError('finite specification requires nonempty cases')
    primitives = spec.get('primitives', [])
    selectors = spec.get('site_selectors', [])
    primitive_names = ['geom:' + p['id'] for p in primitives]
    site_names = ['site:' + s['id'] for s in selectors]
    if len(set(primitive_names)) != len(primitive_names) or len(set(site_names)) != len(site_names):
        raise ValueError('duplicate observation name')
    ids = [c['id'] for c in cases]
    if any(not isinstance(i, str) for i in ids) or len(set(ids)) != len(ids):
        raise ValueError('case identifiers must be distinct strings')
    site_rows, primitive_rows, answers, instances = [], [], [], []
    for case in cases:
        truth = evaluate_scene(case['scene'], primitives)
        primitive_rows.append([truth[p['id']] for p in primitives])
        sites = []
        for selector in selectors:
            kind = selector['kind']
            if kind == 'coordinate':
                axis = selector['axis']
                if type(axis) is not int or axis not in (0, 1):
                    raise ValueError('coordinate axis must be 0 or 1')
                value = str(rational(case['scene']['points'][selector['point']][axis]))
            elif kind == 'symbol':
                value = case.get('symbols', {})[selector['name']]
                if not isinstance(value, (str, bool, int)):
                    raise ValueError('raw symbols must be strings, booleans or integers')
            else:
                raise ValueError('unsupported site selector')
            sites.append(value)
        site_rows.append(sites)
        answer = query(spec['query'], case['instance'])
        if type(answer) is not bool:
            raise ValueError('this executable requires a Boolean query')
        answers.append(answer)
        instances.append(canonical(case['instance']))
    return {'ids': ids, 'instances': instances, 'answers': answers,
            'primitive_names': primitive_names, 'site_names': site_names,
            'primitive_rows': primitive_rows, 'site_rows': site_rows,
            'parallel_rows': [p + s for p, s in zip(primitive_rows, site_rows)],
            'parallel_names': primitive_names + site_names}


def sign_query(formula, signs):
    """A finite Boolean query on independently specified polynomial signs."""
    if type(formula) is bool:
        return formula
    if not isinstance(formula, dict):
        raise ValueError('invalid sign query')
    if set(formula) == {'extra', 'relation', 'value'}:
        i = formula['extra']
        if type(i) is not int or not 0 <= i < len(signs):
            raise ValueError('invalid extra-polynomial index')
        a, b = signs[i], formula['value']
        if type(b) is not int or b not in (-1, 0, 1):
            raise ValueError('sign comparison value must be -1, 0, or 1')
        predicates = {'eq': a == b, 'lt': a < b, 'le': a <= b, 'gt': a > b, 'ge': a >= b}
        if formula['relation'] not in predicates:
            raise ValueError('invalid sign comparison')
        return predicates[formula['relation']]
    if set(formula) == {'op', 'args'} and isinstance(formula['args'], list):
        values = [sign_query(f, signs) for f in formula['args']]
        if formula['op'] == 'all':
            return all(values)
        if formula['op'] == 'any':
            return any(values)
        if formula['op'] == 'not' and len(values) == 1:
            return not values[0]
    raise ValueError('unsupported sign query')


def motion_data(spec, certificate):
    primitives = spec['family'].get('primitives', [])
    sites = spec.get('site_observations', [])
    primitive_names = ['geom:' + p['id'] for p in primitives]
    site_names = ['site:' + s['id'] for s in sites]
    if len(set(site_names)) != len(site_names):
        raise ValueError('duplicate sign site')
    primitive_rows, site_rows, answers = [], [], []
    cells = certificate['cells']
    for cell in cells:
        primitive_rows.append([cell['truth'][p['id']] for p in primitives])
        raw = []
        for s in sites:
            i = s['extra']
            if type(i) is not int or not 0 <= i < len(cell['extras']):
                raise ValueError('invalid sign-site extra-polynomial index')
            raw.append(cell['extras'][i])
        site_rows.append(raw)
        answers.append(sign_query(spec.get('query_formula', True), cell['extras']))
    return {'ids': [c['id'] for c in cells], 'instances': [canonical(c['sample']) for c in cells],
            'answers': answers, 'primitive_names': primitive_names, 'site_names': site_names,
            'primitive_rows': primitive_rows, 'site_rows': site_rows,
            'parallel_rows': [p + s for p, s in zip(primitive_rows, site_rows)],
            'parallel_names': primitive_names + site_names}
