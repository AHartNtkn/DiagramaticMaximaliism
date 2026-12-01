#!/usr/bin/env python3
"""Q76 data-only execution compiler. Standard library; no algorithm-ID dispatch."""
import argparse
import copy
import hashlib
import json
import pathlib
import re
import sys

if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)

SAFE = 9007199254740991
DECIMAL = re.compile(r'(?:0|-?[1-9][0-9]*)\Z')


class Rejected(Exception):
    def __init__(self, code, identifier):
        self.witness = {'code': code, 'id': identifier}
        super().__init__(code + '/' + identifier)


def reject(code='expression', identifier='evaluation'):
    raise Rejected(code, identifier)


def integer(x):
    if type(x) is not int:
        reject()
    return x


def boolean(x):
    if type(x) is not bool:
        reject()
    return x


def sequence(x):
    if type(x) is not list:
        reject()
    return x


def name(x):
    return type(x) is str and len(x) > 0


def value_ok(x):
    if type(x) is list:
        return all(value_ok(y) for y in x)
    if type(x) is dict:
        return '$z' not in x and all(type(k) is str and value_ok(y) for k, y in x.items())
    return x is None or type(x) in (str, bool, int)


def equal(x, y):
    if type(x) is not type(y):
        return False
    if isinstance(x, list):
        return len(x) == len(y) and all(equal(a, b) for a, b in zip(x, y))
    if isinstance(x, dict):
        return x.keys() == y.keys() and all(equal(x[k], y[k]) for k in x)
    return x == y


def encode(value):
    if type(value) is int:
        return {'$z': str(value)}
    if isinstance(value, list):
        return [encode(x) for x in value]
    if isinstance(value, dict):
        return {k: encode(v) for k, v in value.items()}
    if value is None or type(value) in (str, bool):
        return value
    reject('schema', 'format')


def decode(value):
    if type(value) is int:
        if abs(value) > SAFE:
            reject('schema', 'format')
        return value
    if isinstance(value, list):
        return [decode(x) for x in value]
    if isinstance(value, dict):
        if '$z' in value:
            if list(value) != ['$z'] or not isinstance(value['$z'], str) or not DECIMAL.fullmatch(value['$z']):
                reject('schema', 'format')
            return int(value['$z'])
        return {k: decode(v) for k, v in value.items()}
    if value is None or type(value) in (str, bool):
        return value
    reject('schema', 'format')


def loads(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                reject('schema', 'format')
            result[key] = value
        return result
    try:
        return decode(json.loads(text, object_pairs_hook=pairs,
                                 parse_constant=lambda _: reject('schema', 'format')))
    except (ValueError, TypeError):
        reject('schema', 'format')


def dumps(value):
    return json.dumps(encode(value), sort_keys=True, indent=2, ensure_ascii=False) + '\n'


ARITIES = {
    'var': (1, 1), 'lit': (1, 1), 'get': (2, 2), 'let': (2, 2),
    'list': (0, None), 'add': (0, None), 'mul': (0, None), 'sub': (2, 2),
    'neg': (1, 1), 'abs': (1, 1), 'div': (2, 2), 'mod': (2, 2),
    'eq': (2, 2), 'ne': (2, 2), 'lt': (2, 2), 'le': (2, 2), 'gt': (2, 2), 'ge': (2, 2),
    'and': (0, None), 'or': (0, None), 'not': (1, 1), 'if': (3, 3),
    'len': (1, 1), 'range': (1, 2), 'concat': (0, None), 'append': (2, 2),
    'map': (3, 3), 'filter': (3, 3), 'all': (3, 3), 'any': (3, 3),
    'fold': (5, 5), 'sum': (1, 1), 'min': (1, 1), 'max': (1, 1),
    'sort': (1, 1), 'unique': (1, 1), 'in': (2, 2), 'setat': (3, 3),
    'merge': (2, 2), 'str': (1, 1), 'join': (2, 2)
}


def validate_expression(expr, scope):
    if expr is None or type(expr) in (bool, int, str):
        return
    if type(expr) is dict:
        if '$z' in expr or any(type(k) is not str for k in expr): reject('schema', 'format')
        for value in expr.values():
            validate_expression(value, scope)
        return
    if type(expr) is not list or not expr or type(expr[0]) is not str or expr[0] not in ARITIES:
        reject('schema', 'format')
    op, args = expr[0], expr[1:]
    lo, hi = ARITIES[op]
    if len(args) < lo or (hi is not None and len(args) > hi):
        reject('schema', 'format')
    if op == 'lit':
        if not value_ok(args[0]): reject('schema', 'format')
        return
    if op == 'var':
        if not name(args[0]) or args[0] not in scope:
            reject('schema', 'format')
        return
    if op == 'let':
        bound = set(scope)
        if type(args[0]) is not list:
            reject('schema', 'format')
        for pair in args[0]:
            if type(pair) is not list or len(pair) != 2 or not name(pair[0]):
                reject('schema', 'format')
            validate_expression(pair[1], bound)
            bound.add(pair[0])
        validate_expression(args[1], bound)
        return
    if op in ('map', 'filter', 'all', 'any'):
        if not name(args[0]):
            reject('schema', 'format')
        validate_expression(args[1], scope)
        validate_expression(args[2], set(scope) | {args[0]})
        return
    if op == 'fold':
        if not name(args[0]) or not name(args[1]) or args[0] == args[1]:
            reject('schema', 'format')
        validate_expression(args[2], scope)
        validate_expression(args[3], scope)
        validate_expression(args[4], set(scope) | {args[0], args[1]})
        return
    for arg in args:
        validate_expression(arg, scope)


def evaluate(expr, env):
    if type(env) is not dict or not value_ok(env): reject()
    try:
        validate_expression(expr, set(env))
    except Rejected:
        reject()
    return _eval(expr, env)


def _eval(expr, env):
    try:
        return _evaluate(expr, env)
    except Rejected:
        raise
    except (ValueError, TypeError, IndexError, KeyError, ZeroDivisionError):
        reject()


def _evaluate(expr, env):
    if expr is None or type(expr) in (bool, int, str):
        return expr
    if isinstance(expr, dict):
        return {k: _eval(v, env) for k, v in expr.items()}
    if not isinstance(expr, list) or not expr or expr[0] not in ARITIES:
        reject()
    op, args = expr[0], expr[1:]
    low, high = ARITIES[op]
    if len(args) < low or (high is not None and len(args) > high):
        reject()
    ev = lambda x: _eval(x, env)
    if op == 'lit':
        return copy.deepcopy(args[0])
    if op == 'var':
        return env[args[0]]
    if op == 'let':
        local = dict(env)
        for name, value in args[0]:
            local[name] = _eval(value, local)
        return _eval(args[1], local)
    if op == 'if':
        return ev(args[1] if boolean(ev(args[0])) else args[2])
    if op == 'and':
        return all(boolean(ev(x)) for x in args)
    if op == 'or':
        return any(boolean(ev(x)) for x in args)
    if op == 'not':
        return not boolean(ev(args[0]))
    if op in ('map', 'filter', 'all', 'any'):
        name, xs, body = args
        values = sequence(ev(xs))
        run = lambda x: _eval(body, dict(env, **{name: x}))
        if op == 'map':
            return [run(x) for x in values]
        if op == 'filter':
            return [x for x in values if boolean(run(x))]
        if op == 'all':
            return all(boolean(run(x)) for x in values)
        return any(boolean(run(x)) for x in values)
    if op == 'fold':
        acc, item, xs, seed, body = args
        result = ev(seed)
        for x in sequence(ev(xs)):
            result = _eval(body, dict(env, **{acc: result, item: x}))
        return result
    values = [ev(x) for x in args]
    if op == 'list':
        return values
    if op == 'get':
        target, index = values
        if isinstance(target, dict) and type(index) is str:
            return target[index]
        if isinstance(target, list) and type(index) is int and 0 <= index < len(target):
            return target[index]
        reject()
    if op in ('add', 'mul'):
        result = 0 if op == 'add' else 1
        for x in values:
            result = result + integer(x) if op == 'add' else result * integer(x)
        return result
    if op in ('sub', 'div', 'mod', 'lt', 'le', 'gt', 'ge'):
        x, y = map(integer, values)
        if op == 'sub': return x - y
        if op == 'div': return x // y
        if op == 'mod': return x % y
        if op == 'lt': return x < y
        if op == 'le': return x <= y
        if op == 'gt': return x > y
        return x >= y
    if op == 'neg': return -integer(values[0])
    if op == 'abs': return abs(integer(values[0]))
    if op == 'eq': return equal(*values)
    if op == 'ne': return not equal(*values)
    if op == 'len':
        if type(values[0]) not in (list, str, dict): reject()
        return len(values[0])
    if op == 'range': return list(range(*map(integer, values)))
    if op == 'concat': return [x for xs in values for x in sequence(xs)]
    if op == 'append': return sequence(values[0]) + [values[1]]
    if op in ('sum', 'min', 'max', 'sort'):
        xs = [integer(x) for x in sequence(values[0])]
        if op == 'sum': return sum(xs)
        if op == 'min': return min(xs)
        if op == 'max': return max(xs)
        return sorted(xs)
    if op == 'unique':
        result = []
        for x in sequence(values[0]):
            if not any(equal(x, y) for y in result): result.append(x)
        return result
    if op == 'in': return any(equal(values[0], x) for x in sequence(values[1]))
    if op == 'setat':
        xs, index, value = values
        xs = sequence(xs)[:]
        if type(index) is not int or not 0 <= index < len(xs): reject()
        xs[index] = value
        return xs
    if op == 'merge':
        if any(type(x) is not dict for x in values): reject()
        return dict(values[0], **values[1])
    if op == 'str':
        x = values[0]
        if x is None: return 'null'
        if type(x) is bool: return 'true' if x else 'false'
        if type(x) in (str, int): return str(x)
        reject()
    if op == 'join':
        sep, xs = values
        if type(sep) is not str or any(type(x) is not str for x in sequence(xs)): reject()
        return sep.join(xs)
    reject()


REQUIRED = {'format', 'id', 'title', 'pre', 'initial', 'derived', 'choices', 'guards', 'ops',
            'invariants', 'potential', 'terminal', 'certificate', 'post', 'work', 'scene', 'illegal', 'examples'}
INV_KEYS = {'permutation': {'id', 'kind', 'field', 'reference'},
            'lattice': {'id', 'kind', 'field', 'basis', 'reference'},
            'boundary': {'id', 'kind', 'field', 'edges', 'n', 'source', 'sink'},
            'predicate': {'id', 'kind', 'expr'}}


def assertions_schema(assertions, scope):
    ids = set()
    if type(assertions) is not list: reject('schema', 'format')
    for assertion in assertions:
        if type(assertion) is not dict or set(assertion) != {'id', 'expr'} or not name(assertion['id']) or assertion['id'] in ids:
            reject('schema', 'format')
        ids.add(assertion['id'])
        validate_expression(assertion['expr'], scope)


def validate_spec(spec):
    try:
        if type(spec) is not dict or set(spec) != REQUIRED or spec['format'] != 'q76-spec-v1': reject('schema', 'format')
        if not name(spec['id']) or not name(spec['title']): reject('schema', 'format')
        assertions_schema(spec['pre'], {'i'})
        validate_expression(spec['initial'], {'i'})
        scope = {'i', 's'}
        for pair in sequence(spec['derived']):
            if type(pair) is not list or len(pair) != 2 or not name(pair[0]) or pair[0] in scope or pair[0] in {'a', 'c'}:
                reject('schema', 'format')
            validate_expression(pair[1], scope)
            scope.add(pair[0])
        for key in ('choices', 'potential', 'terminal', 'certificate', 'scene', 'illegal'):
            validate_expression(spec[key], scope)
        for key in ('ops', 'work'): validate_expression(spec[key], scope | {'a'})
        assertions_schema(spec['guards'], scope | {'a'})
        assertions_schema(spec['post'], scope | {'c'})
        ids, protected = set(), set()
        for inv in sequence(spec['invariants']):
            kind = inv.get('kind')
            if kind not in INV_KEYS or set(inv) != INV_KEYS[kind] or not name(inv['id']) or inv['id'] in ids:
                reject('schema', 'format')
            ids.add(inv['id'])
            if kind == 'predicate': validate_expression(inv['expr'], scope)
            else:
                fields = [inv['field']] + ([inv['basis']] if kind == 'lattice' else [])
                for field in fields:
                    if not name(field) or field in protected: reject('schema', 'format')
                    protected.add(field)
                for key in (['reference'] if kind != 'boundary' else ['edges', 'n', 'source', 'sink']):
                    validate_expression(inv[key], {'i'})
        for example in sequence(spec['examples']):
            if type(example) is not dict or set(example) != {'name', 'input', 'policy'} or not name(example['name']) or not value_ok(example['input']) or example['policy'] not in ('first', 'last', 'min_work', 'max_work'):
                reject('schema', 'format')
    except Rejected as e:
        if e.witness['code'] != 'schema': reject('schema', 'format')
        raise
    except (KeyError, TypeError, ValueError, AttributeError):
        reject('schema', 'format')


def environment(spec, inp, state):
    env = {'i': inp, 's': state}
    for name, expr in spec['derived']:
        env[name] = evaluate(expr, env)
    return env


def assert_list(items, env, code):
    for assertion in items:
        if not boolean(evaluate(assertion['expr'], env)):
            reject(code, assertion['id'])


def matrix2(matrix):
    if type(matrix) is not list or len(matrix) != 2 or any(type(row) is not list or len(row) != 2 for row in matrix): reject()
    return [[integer(x) for x in row] for row in matrix]


def det(matrix):
    m = matrix2(matrix)
    return m[0][0] * m[1][1] - m[0][1] * m[1][0]


def boundary(values, edges, n):
    integer(n)
    if n < 0 or len(sequence(values)) != len(sequence(edges)): reject()
    result = [0] * n
    for edge, amount in zip(edges, values):
        if type(edge) is not list or len(edge) != 3: reject()
        u, v, cap = map(integer, edge)
        if not (0 <= u < n and 0 <= v < n): reject()
        amount = integer(amount)
        result[u] -= amount
        result[v] += amount
    return result


def invariant_ledger(spec, inp, state, env):
    ledger = []
    for inv in spec['invariants']:
        kind = inv['kind']
        good = False
        try:
            if kind == 'predicate':
                good = boolean(evaluate(inv['expr'], env))
            elif kind == 'permutation':
                values = sequence(state[inv['field']])
                ref = sequence(evaluate(inv['reference'], {'i': inp}))
                rest = list(ref)
                good = len(rest) == len(values)
                for x in values:
                    index = next((j for j, y in enumerate(rest) if equal(x, y)), None)
                    if index is None: good = False; break
                    rest.pop(index)
            elif kind == 'lattice':
                values = sequence(state[inv['field']])
                ref = sequence(evaluate(inv['reference'], {'i': inp}))
                mat = matrix2(state[inv['basis']])
                if len(values) != 2 or len(ref) != 2: reject()
                values = list(map(integer, values)); ref = list(map(integer, ref))
                good = abs(det(mat)) == 1 and values == [sum(mat[k][j] * ref[j] for j in range(2)) for k in range(2)]
            elif kind == 'boundary':
                ctx = {'i': inp}
                n, source, sink = [integer(evaluate(inv[k], ctx)) for k in ('n', 'source', 'sink')]
                if not (0 <= source < n and 0 <= sink < n and source != sink): reject()
                balances = boundary(state[inv['field']], evaluate(inv['edges'], ctx), n)
                good = all(balances[v] == 0 for v in range(n) if v not in (source, sink))
        except (Rejected, KeyError, TypeError, ValueError):
            good = False
        if not good: reject('invariant', inv['id'])
        ledger.append({'id': inv['id'], 'tier': 'E' if kind == 'predicate' else 'A', 'holds': True})
    return ledger


SVG_TAGS = {'rect', 'line', 'circle', 'text', 'polyline', 'polygon', 'path', 'g'}
SVG_ATTRS = {'x', 'y', 'width', 'height', 'x1', 'y1', 'x2', 'y2', 'cx', 'cy', 'r', 'rx', 'ry',
             'fill', 'stroke', 'stroke-width', 'opacity', 'font-size', 'font-family', 'font-weight',
             'text-anchor', 'dominant-baseline', 'points', 'd', 'transform', 'stroke-dasharray', 'class', 'id', 'viewBox'}
SVG_COORDS = {'x', 'y', 'width', 'height', 'x1', 'y1', 'x2', 'y2', 'cx', 'cy', 'r', 'rx', 'ry', 'stroke-width', 'font-size'}


def validate_scene(scene):
    if type(scene) is not dict or set(scene) != {'width', 'height', 'nodes'}: reject('schema', 'format')
    if type(scene['width']) is not int or type(scene['height']) is not int or min(scene['width'], scene['height']) <= 0: reject('schema', 'format')
    def node_check(node):
        if type(node) is not dict or not {'tag', 'attrs'} <= set(node) or not set(node) <= {'tag', 'attrs', 'text', 'children'} or type(node['tag']) is not str or node['tag'] not in SVG_TAGS or type(node['attrs']) is not dict:
            reject('schema', 'format')
        for key, value in node['attrs'].items():
            if key not in SVG_ATTRS or type(value) not in (str, int): reject('schema', 'format')
            if key in SVG_COORDS and type(value) is not int: reject('schema', 'format')
            if isinstance(value, str) and re.search(r'[<>&\\]|url\s*\(|(?:javascript|https?|data)\s*:|on[a-z]+\s*=', value, re.I): reject('schema', 'format')
        if 'text' in node and type(node['text']) is not str: reject('schema', 'format')
        if 'children' in node:
            if node['tag'] != 'g': reject('schema', 'format')
            for child in sequence(node['children']): node_check(child)
    for node in sequence(scene['nodes']): node_check(node)


def initial(spec, inp):
    validate_spec(spec)
    if not value_ok(inp): reject('schema', 'format')
    assert_list(spec['pre'], {'i': inp}, 'precondition')
    state = evaluate(spec['initial'], {'i': inp})
    if type(state) is not dict: reject('schema', 'format')
    snapshot(spec, inp, state)
    return state


def snapshot(spec, inp, state):
    env = environment(spec, inp, state)
    ledger = invariant_ledger(spec, inp, state, env)
    potential = evaluate(spec['potential'], env)
    if type(potential) is not int or potential < 0: reject('potential', 'rank')
    choices = sequence(evaluate(spec['choices'], env))
    if any(equal(choices[k], choices[j]) for k in range(len(choices)) for j in range(k)): reject('schema', 'format')
    terminal = boolean(evaluate(spec['terminal'], env))
    if terminal != (not choices): reject('stuck', 'terminal_choices')
    scene = evaluate(spec['scene'], env)
    validate_scene(scene)
    return {'state': copy.deepcopy(state), 'potential': potential, 'ledger': ledger,
            'choices': choices, 'terminal': terminal, 'scene': scene}


def protected_map(spec):
    result = {}
    for inv in spec['invariants']:
        if inv['kind'] != 'predicate':
            result[inv['field']] = inv
            if inv['kind'] == 'lattice': result[inv['basis']] = inv
    return result


def apply_operations(spec, inp, state, operations):
    result = copy.deepcopy(state)
    protected = protected_map(spec)
    try:
        for operation in sequence(operations):
            op = operation['op']
            keys = {'assign': {'op', 'values'}, 'swap': {'op', 'field', 'i', 'j'},
                    'unimodular': {'op', 'field', 'basis', 'matrix'},
                    'chain_add': {'op', 'field', 'edges', 'source', 'sink', 'path', 'amount'}}
            if op not in keys or set(operation) != keys[op]: reject()
            if op == 'assign':
                if type(operation['values']) is not dict: reject()
                for key, value in operation['values'].items():
                    if key in protected or key not in result: reject()
                    result[key] = copy.deepcopy(value)
                continue
            field = operation['field']
            if not name(field) or field not in result: reject()
            inv = protected.get(field)
            expected = {'swap': 'permutation', 'unimodular': 'lattice', 'chain_add': 'boundary'}[op]
            if inv is not None and (inv['kind'] != expected or inv['field'] != field): reject()
            if op == 'swap':
                xs = list(sequence(result[field])); i, j = integer(operation['i']), integer(operation['j'])
                if not (0 <= i < len(xs) and 0 <= j < len(xs)): reject()
                xs[i], xs[j] = xs[j], xs[i]
                result[field] = xs
            elif op == 'unimodular':
                basis = operation['basis']
                if not name(basis) or field == basis or basis not in result: reject()
                if basis in protected and (protected[basis] is not inv or inv is None): reject()
                if inv is not None and inv['basis'] != basis: reject()
                mat, old_basis = matrix2(operation['matrix']), matrix2(result[basis])
                if abs(det(mat)) != 1: reject()
                values = list(map(integer, sequence(result[field])))
                if len(values) != 2: reject()
                result[field] = [sum(mat[k][j] * values[j] for j in range(2)) for k in range(2)]
                result[basis] = [[sum(mat[k][j] * old_basis[j][l] for j in range(2)) for l in range(2)] for k in range(2)]
            else:
                edges = sequence(operation['edges']); source, sink = integer(operation['source']), integer(operation['sink'])
                if source == sink or source < 0 or sink < 0: reject()
                if inv is not None:
                    for key in ('edges', 'source', 'sink'):
                        if not equal(operation[key], evaluate(inv[key], {'i': inp})): reject()
                values = [integer(x) for x in sequence(result[field])]; amount = integer(operation['amount'])
                if len(values) != len(edges): reject()
                for edge in edges:
                    if type(edge) is not list or len(edge) != 3 or any(type(x) is not int for x in edge) or min(edge[:2]) < 0: reject()
                seen, current = {source}, source
                path = sequence(operation['path'])
                if not path: reject()
                for signed in path:
                    signed = integer(signed); index = abs(signed) - 1
                    if not (0 <= index < len(edges)) or signed == 0: reject()
                    u, v = edges[index][:2]
                    if signed < 0: u, v = v, u
                    if u != current or v in seen: reject()
                    seen.add(v); current = v
                    values[index] = integer(values[index]) + (amount if signed > 0 else -amount)
                if current != sink: reject()
                result[field] = values
    except (Rejected, KeyError, ValueError, TypeError, IndexError):
        reject('native', 'operation')
    return result


def step(spec, inp, state, action):
    before = snapshot(spec, inp, state)
    env = environment(spec, inp, state); env['a'] = action
    assert_list(spec['guards'], env, 'guard')
    if not any(equal(action, choice) for choice in before['choices']): reject('not_offered', 'membership')
    next_state = apply_operations(spec, inp, state, evaluate(spec['ops'], env))
    after = snapshot(spec, inp, next_state)
    if after['potential'] >= before['potential']: reject('potential', 'rank')
    return next_state


def attempt(spec, inp, state, action):
    try:
        return {'accepted': True, 'state': step(spec, inp, state, action)}
    except Rejected as error:
        return {'accepted': False, 'witness': error.witness}


def execute(spec, inp, policy='first', actions=None):
    if policy not in ('first', 'last', 'min_work', 'max_work'): reject('schema', 'format')
    state = initial(spec, inp)
    snapshots, selected, attempts = [], [], []
    total_work = 0
    supplied = None if actions is None else sequence(actions)
    while True:
        snap = snapshot(spec, inp, state)
        snapshots.append(snap)
        env = environment(spec, inp, state)
        for illegal in sequence(evaluate(spec['illegal'], env)):
            result = attempt(spec, inp, state, illegal)
            if result['accepted']: reject('schema', 'format')
            attempts.append({'at': len(selected), 'action': illegal, 'result': result})
        if snap['terminal']:
            if supplied is not None and len(selected) != len(supplied): reject('stuck', 'terminal_choices')
            break
        if supplied is not None:
            if len(selected) >= len(supplied): reject('stuck', 'terminal_choices')
            action = supplied[len(selected)]
        elif policy == 'first': action = snap['choices'][0]
        elif policy == 'last': action = snap['choices'][-1]
        else:
            chooser = min if policy == 'min_work' else max
            def score(a):
                value = evaluate(spec['work'], dict(env, a=a))
                if type(value) is not int or value < 0: reject('schema', 'format')
                return value
            action = chooser(snap['choices'], key=score)
        next_state = step(spec, inp, state, action)
        work = evaluate(spec['work'], dict(env, a=action))
        if type(work) is not int or work < 0: reject('schema', 'format')
        state = next_state
        selected.append(action); total_work += work
    cert = evaluate(spec['certificate'], env)
    assert_list(spec['post'], dict(env, c=cert), 'postcondition')
    return {'format': 'q76-run-v1', 'input': copy.deepcopy(inp), 'actions': selected, 'snapshots': snapshots,
            'certificate': cert, 'attempts': attempts,
            'summary': {'steps': len(selected), 'work': total_work,
                        'initial_potential': snapshots[0]['potential'], 'final_potential': snapshots[-1]['potential']}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--spec', required=True)
    parser.add_argument('--input', help='JSON file; otherwise use --example')
    parser.add_argument('--example', type=int, default=0)
    parser.add_argument('--policy', choices=['first', 'last', 'min_work', 'max_work'])
    parser.add_argument('--actions', help='JSON action list to replay')
    parser.add_argument('--out')
    args = parser.parse_args()
    try:
        raw = pathlib.Path(args.spec).read_bytes()
        spec = loads(raw.decode('utf-8'))
        validate_spec(spec)
        ex = spec['examples'][args.example] if args.input is None else None
        inp = loads(pathlib.Path(args.input).read_text()) if args.input else ex['input']
        actions = loads(pathlib.Path(args.actions).read_text()) if args.actions else None
        run = execute(spec, inp, args.policy or (ex['policy'] if ex else 'first'), actions)
        run['spec_sha256'] = hashlib.sha256(raw).hexdigest()
        text = dumps(run)
        if args.out: pathlib.Path(args.out).write_text(text, encoding='utf-8')
        else: print(text, end='')
    except (Rejected, OSError, IndexError) as error:
        result = {'status': 'rejected', 'witness': error.witness if isinstance(error, Rejected) else {'code': 'schema', 'id': 'format'}}
        print(json.dumps(result), file=sys.stderr)
        return 1
    except (RecursionError, OverflowError, MemoryError) as error:
        print(json.dumps({'status': 'operational_failure', 'error': type(error).__name__}), file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
