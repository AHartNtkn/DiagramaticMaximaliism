#!/usr/bin/env python3
"""Q91 standalone trusted kernel. Only Python standard-library imports.

Verification does not invoke the producer, native engines, or any sibling file.
--materialize validates untrusted proof terms and emits the canonical receipt DAG.
The ordinary mode independently checks that same DAG against its input and proofs.
"""
import argparse
import copy
from fractions import Fraction
import hashlib
import itertools
import json
import pathlib
import re
import sys


def need(test, message):
    if not test:
        raise ValueError(message)


def keys(value, required, optional=()):
    need(type(value) is dict, 'record required')
    need(set(required) <= set(value) <= set(required) | set(optional),
         'missing or unknown fields: ' + str(sorted(set(value) ^ set(required))))


def seq(value, name='array'):
    need(type(value) is list, name + ' must be an array')
    return value


def ident(value):
    need(type(value) is str and bool(value), 'nonempty identifier required')
    return value


def integer(value, low=None):
    need(type(value) is int and (low is None or value >= low), 'integer outside domain')
    return value


def unique(values):
    seq(values)
    need(all(type(v) is str and v for v in values), 'identifier array required')
    need(len(set(values)) == len(values), 'duplicate identifier')
    return values


def q(value):
    if type(value) is int:
        return Fraction(value)
    need(type(value) is str and re.fullmatch(r'[+-]?[0-9]+(?:/[1-9][0-9]*)?', value) is not None,
         'exact integer or rational string required')
    return Fraction(value)


def qs(value):
    return str(q(value))


def vector(value, n=None):
    seq(value)
    need(n is None or len(value) == n, 'vector dimension mismatch')
    return [q(v) for v in value]


def jtree(value):
    if type(value) in (str, int, bool) or value is None:
        if type(value) is str:
            value.encode('utf-8')
        return
    if type(value) is list:
        for v in value:
            jtree(v)
        return
    need(type(value) is dict and all(type(k) is str for k in value), 'non-JSON value')
    for k, v in value.items():
        k.encode('utf-8')
        jtree(v)


def canonical(value):
    jtree(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def sha(value):
    return hashlib.sha256(canonical(value).encode('utf-8')).hexdigest()


def pairs(items):
    result = {}
    for k, v in items:
        need(k not in result, 'duplicate JSON key: ' + k)
        result[k] = v
    return result


def bad_number(value):
    raise ValueError('floating or nonfinite JSON number: ' + value)


def loads(text):
    value = json.loads(text, object_pairs_hook=pairs, parse_float=bad_number, parse_constant=bad_number)
    jtree(value)
    return value


def read(path):
    return loads(pathlib.Path(path).read_text(encoding='utf-8'))


def equal(a, b):
    return canonical(a) == canonical(b)


def dot(a, b):
    need(len(a) == len(b), 'dot dimension')
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def region(data):
    keys(data, ['A', 'b', 'point', 'weights'], ['law_ids'])
    x = vector(data['point'])
    need(bool(x), 'positive coordinate dimension required')
    n = len(x)
    A = [vector(row, n) for row in seq(data['A'])]
    b = vector(data['b'], len(A))
    w = vector(data['weights'], n)
    need(all(z > 0 for z in w), 'strictly positive diagonal metric required')
    if 'law_ids' in data:
        unique(data['law_ids'])
        need(len(data['law_ids']) == len(A), 'law row count mismatch')
    return A, b, x, w


def verify_farkas(A, b, y):
    y = vector(y, len(A))
    need(all(z >= 0 for z in y), 'negative Farkas multiplier')
    n = len(A[0]) if A else 0
    need(all(sum((y[i] * A[i][j] for i in range(len(A))), Fraction(0)) == 0 for j in range(n)),
         'Farkas annihilator fails')
    need(dot(y, b) < 0, 'Farkas separation fails')
    return [str(v) for v in y]


def verify_qp(data, cert):
    A, b, x, w = region(data)
    need(type(cert) is dict, 'QP certificate required')
    if cert.get('status') == 'infeasible':
        keys(cert, ['status', 'multipliers'])
        y = verify_farkas(A, b, cert['multipliers'])
        return {'status': 'infeasible', 'multipliers': y}
    keys(cert, ['status', 'point', 'multipliers'])
    need(cert['status'] == 'feasible', 'unknown QP certificate')
    z = vector(cert['point'], len(x))
    lam = vector(cert['multipliers'], len(A))
    slack = [b[i] - dot(A[i], z) for i in range(len(A))]
    need(all(t >= 0 for t in slack), 'primal infeasible')
    need(all(t >= 0 for t in lam), 'negative KKT multiplier')
    need(all(lam[i] * slack[i] == 0 for i in range(len(A))), 'KKT complementarity fails')
    need(all(2 * w[j] * (z[j] - x[j]) + sum((lam[i] * A[i][j] for i in range(len(A))), Fraction(0)) == 0
             for j in range(len(x))), 'KKT stationarity fails')
    cost = sum((w[j] * (z[j] - x[j]) ** 2 for j in range(len(x))), Fraction(0))
    return {'status': 'feasible', 'point': [str(v) for v in z], 'cost': str(cost), 'multipliers': [str(v) for v in lam]}


def rank(matrix, n):
    rows = [list(row) for row in matrix]
    r = 0
    for j in range(n):
        pivot = next((k for k in range(r, len(rows)) if rows[k][j]), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        v = rows[r][j]
        rows[r] = [z / v for z in rows[r]]
        for k in range(len(rows)):
            if k != r and rows[k][j]:
                factor = rows[k][j]
                rows[k] = [a - factor * b for a, b in zip(rows[k], rows[r])]
        r += 1
    return r


def finite_algebra(data):
    keys(data, ['sorts', 'operations', 'laws'])
    need(type(data['sorts']) is dict and bool(data['sorts']), 'finite nonempty sorts required')
    sorts = {ident(s): integer(n, 1) for s, n in data['sorts'].items()}
    need(type(data['operations']) is dict, 'operations record required')
    ops = data['operations']
    for name, op in ops.items():
        ident(name)
        keys(op, ['inputs', 'output', 'table'])
        seq(op['inputs'])
        need(all(s in sorts for s in op['inputs']) and op['output'] in sorts, 'unknown operation sort')
        count = 1
        for s in op['inputs']:
            count *= sorts[s]
        seq(op['table'])
        need(len(op['table']) == count, 'operation table length')
        need(all(type(t) is int and 0 <= t < sorts[op['output']] for t in op['table']), 'operation result outside sort')
    def term_sort(t, variables):
        seq(t)
        need(bool(t), 'empty term')
        if t[0] == 'var':
            need(len(t) == 2 and type(t[1]) is int and 0 <= t[1] < len(variables), 'invalid variable')
            return variables[t[1]] if variables[t[1]] in sorts else None
        need(t[0] == 'op' and len(t) >= 2 and type(t[1]) is str, 'malformed term constructor')
        child_sorts = [term_sort(c, variables) for c in t[2:]]
        op = ops.get(t[1])
        if op is None:
            return None
        need(len(child_sorts) == len(op['inputs']), 'term arity')
        if any(s is None for s in child_sorts):
            return None
        need(child_sorts == op['inputs'], 'term input sort mismatch')
        return op['output']
    def evaluate(t, env):
        if t[0] == 'var':
            return env[t[1]]
        op = ops[t[1]]
        index = 0
        for s, c in zip(op['inputs'], t[2:]):
            index = index * sorts[s] + evaluate(c, env)
        return op['table'][index]
    law_ids, results = [], []
    profile = {k: [] for k in 'ALEU'}
    for law in seq(data['laws']):
        keys(law, ['id', 'variables', 'left', 'right'])
        law_ids.append(ident(law['id']))
        variables = seq(law['variables'])
        need(all(type(s) is str for s in variables), 'variable sorts')
        s1, s2 = term_sort(law['left'], variables), term_sort(law['right'], variables)
        supported = s1 is not None and s2 is not None and all(s in sorts for s in variables)
        if supported:
            need(s1 == s2, 'equation sort mismatch')
        counter = None
        if supported:
            for env in itertools.product(*(range(sorts[s]) for s in variables)):
                if evaluate(law['left'], env) != evaluate(law['right'], env):
                    counter = list(env)
                    break
        tier = 'A' if supported and counter is None else 'U'
        profile[tier].append(law['id'])
        results.append({'id': law['id'], 'tier': tier, 'supported': supported, 'counterexample': counter})
    unique(law_ids)
    return {'laws': results, 'sorts': sorts, 'size': sum(sorts.values())}, profile, True, []


def geometry(data):
    keys(data, ['points', 'edges', 'symmetry', 'vertex'], ['point'])
    points = [vector(p) for p in seq(data['points'])]
    need(bool(points) and bool(points[0]), 'nonempty geometry')
    d = len(points[0])
    need(all(len(p) == d for p in points), 'point dimensions')
    vertex = integer(data['vertex'], 0)
    need(vertex < len(points), 'selected vertex')
    rows, checked = [], []
    for edge in seq(data['edges']):
        keys(edge, ['ends', 'squared_length'])
        need(type(edge['ends']) is list and len(edge['ends']) == 2, 'edge endpoints')
        i, j = edge['ends']
        need(type(i) is int and type(j) is int and 0 <= i < len(points) and 0 <= j < len(points) and i != j,
             'invalid edge')
        delta = [a - b for a, b in zip(points[i], points[j])]
        length = dot(delta, delta)
        need(length == q(edge['squared_length']), 'false squared edge length')
        row = [Fraction(0)] * (d * len(points))
        for k in range(d):
            row[d * i + k], row[d * j + k] = delta[k], -delta[k]
        rows.append(row)
        checked.append(str(length))
    symmetry = data['symmetry']
    sym = None
    if symmetry is not None:
        keys(symmetry, ['matrix', 'permutation'])
        M = [vector(row, d) for row in seq(symmetry['matrix'])]
        need(len(M) == d, 'symmetry matrix dimension')
        perm = seq(symmetry['permutation'])
        need(all(type(i) is int for i in perm) and sorted(perm) == list(range(len(points))), 'vertex permutation')
        need(all(sum((M[k][i] * M[k][j] for k in range(d)), Fraction(0)) == (1 if i == j else 0)
                 for i in range(d) for j in range(d)), 'matrix is not orthogonal')
        need(all([dot(row, points[i]) for row in M] == points[perm[i]] for i in range(len(points))), 'symmetry incidence fails')
        edge_set = {tuple(sorted(e['ends'])) for e in data['edges']}
        need({tuple(sorted((perm[i], perm[j]))) for i, j in edge_set} == edge_set,
             'linkage edge relation is not symmetry invariant')
        sym = {'orthogonal': True, 'permutation': perm}
    target = vector(data['point'], d) if 'point' in data else points[vertex]
    translation = [a - b for a, b in zip(target, points[vertex])]
    placed = [[str(a + t) for a, t in zip(p, translation)] for p in points]
    if sym is not None:
        sym['matrix'] = [[str(x) for x in row] for row in M]
        sym['offset'] = [str(t - dot(row, translation)) for t, row in zip(translation, M)]
    return {'point': [str(x) for x in target], 'points': placed, 'placement_translation': [str(x) for x in translation],
            'squared_lengths': checked, 'rigidity_rank': rank(rows, d * len(points)), 'symmetry': sym}


def metric_margin(metric):
    if metric is None:
        return None, 'none', '1', {'dimension': 0, 'space': 'none', 'quantity': 'none'}
    keys(metric, ['points', 'labels', 'norm_tag', 'scale_denominator'], ['space'])
    points = [vector(p) for p in seq(metric['points'])]
    need(bool(points) and bool(points[0]), 'metric points required')
    n = len(points[0])
    need(all(len(p) == n for p in points), 'metric dimension')
    labels = seq(metric['labels'])
    need(len(labels) == len(points), 'metric labels')
    tag = metric['norm_tag']
    need(tag in ('L_inf', 'L1', 'L2_squared'), 'unknown norm')
    scale = q(metric['scale_denominator'])
    need(scale > 0, 'positive normalization scale required')
    distances = []
    for i in range(len(points)):
        for j in range(i):
            if not equal(labels[i], labels[j]):
                diff = [abs(a - b) for a, b in zip(points[i], points[j])]
                distances.append(max(diff) if tag == 'L_inf' else sum(diff, Fraction(0)) if tag == 'L1' else sum((x*x for x in diff), Fraction(0)))
    if not distances:
        margin = None
    else:
        margin = str(min(distances) / (4 * scale * scale if tag == 'L2_squared' else 2 * scale))
    space = ident(metric.get('space', 'coordinates'))
    return margin, tag, str(scale), {'dimension': n, 'space': space, 'quantity': 'squared_radius' if tag == 'L2_squared' else 'radius'}


def reader(data):
    keys(data, ['states', 'observations', 'tasks', 'cues', 'metric', 'point', 'matrix', 'offset'])
    states = seq(data['states'])
    need(bool(states), 'reader needs a finite state domain')
    n = len(states)
    need(len({canonical(s) for s in states}) == n, 'duplicate reader state')
    need(type(data['observations']) is dict and bool(data['observations']), 'reader observations required')
    for name, observations in data['observations'].items():
        ident(name)
        need(type(observations) is list and len(observations) == n, 'observation length')
    task_ids, tasks, adequacy = [], [], {}
    for task in seq(data['tasks']):
        keys(task, ['id', 'values'])
        task_ids.append(ident(task['id']))
        need(type(task['values']) is list and len(task['values']) == n, 'task value length')
        tasks.append(task)
    unique(task_ids)
    for name, obs in data['observations'].items():
        failures = []
        for task in tasks:
            witness = next(([j, i] for i in range(n) for j in range(i)
                            if equal(obs[i], obs[j]) and not equal(task['values'][i], task['values'][j])), None)
            failures.append({'task': task['id'], 'adequate': witness is None, 'witness': witness})
        adequacy[name] = failures
    cue_ids, claims, degraded = [], [], []
    for cue in seq(data['cues']):
        keys(cue, ['id', 'fires', 'truth'])
        cue_ids.append(ident(cue['id']))
        need(type(cue['fires']) is list and type(cue['truth']) is list and len(cue['fires']) == n and len(cue['truth']) == n,
             'cue array length')
        need(all(type(t) is bool for t in cue['fires'] + cue['truth']), 'cue truth must be boolean')
        bad = [i for i in range(n) if cue['fires'][i] and not cue['truth'][i]]
        claims.append({'id': cue['id'], 'sound': not bad, 'counterexamples': bad})
        if bad:
            degraded.append(cue['id'])
    unique(cue_ids)
    point = vector(data['point'])
    M = [vector(row, len(point)) for row in seq(data['matrix'])]
    offset = vector(data['offset'], len(M))
    view = [str(dot(row, point) + c) for row, c in zip(M, offset)]
    sound = not degraded and all(row['adequate'] for rows in adequacy.values() for row in rows)
    return {'point': view, 'adequacy': adequacy, 'cues': claims}, sound, degraded, metric_margin(data['metric'])


def finite_repair(data):
    keys(data, ['states', 'legal', 'metric', 'edges', 'queries', 'laws', 'rules'])
    states = seq(data['states'])
    n = len(states)
    need(n > 0 and len({canonical(s) for s in states}) == n, 'distinct finite states required')
    legal = seq(data['legal'])
    need(bool(legal) and len(set(legal)) == len(legal) and all(type(i) is int and 0 <= i < n for i in legal), 'legal indices')
    queries = seq(data['queries'])
    need(all(type(i) is int and 0 <= i < n for i in queries), 'query index')
    mode = data['metric']
    need(mode in ('hamming', 'L1', 'bfs'), 'finite metric')
    adjacency = [set() for _ in states]
    for e in seq(data['edges']):
        need(type(e) is list and len(e) == 2 and all(type(i) is int and 0 <= i < n for i in e), 'finite graph edge')
        adjacency[e[0]].add(e[1]); adjacency[e[1]].add(e[0])
    if mode in ('hamming', 'L1'):
        need(all(type(s) is list and len(s) == len(states[0]) for s in states), 'equal length finite vectors')
    distances = []
    for i in range(n):
        if mode == 'bfs':
            ds = [None] * n
            ds[i] = Fraction(0)
            todo = [i]
            for v in todo:
                for t in sorted(adjacency[v]):
                    if ds[t] is None:
                        ds[t] = ds[v] + 1
                        todo.append(t)
        elif mode == 'hamming':
            ds = [Fraction(sum(1 for a, b in zip(states[i], s) if not equal(a, b))) for s in states]
        else:
            v = vector(states[i])
            ds = [sum((abs(a - b) for a, b in zip(v, vector(s))), Fraction(0)) for s in states]
        distances.append(ds)
    rule_map = {}
    for e in seq(data['rules']):
        need(type(e) is list and len(e) == 2 and all(type(i) is int and 0 <= i < n for i in e), 'rewrite edge')
        need(e[0] not in rule_map, 'finite local rule selector must be deterministic')
        rule_map[e[0]] = e[1]
    local = []
    for start in range(n):
        seen, s = set(), start
        while s in rule_map:
            need(s not in seen, 'local rewrite cycle')
            seen.add(s)
            s = rule_map[s]
        local.append(s)
    repairs, costs = [], []
    for i in range(n):
        candidates = [(distances[i][j], j) for j in legal if distances[i][j] is not None]
        need(bool(candidates), 'no reachable legal state')
        value, target = min(candidates)
        repairs.append(target); costs.append(value)
    profile = {k: [] for k in 'ALEU'}
    law_ids = []
    for law in seq(data['laws']):
        keys(law, ['id', 'truth'])
        law_ids.append(ident(law['id']))
        truth = seq(law['truth'])
        need(len(truth) == n and all(type(t) is bool for t in truth), 'finite law truth table')
        need(not all(truth[local[i]] for i in range(n)) or all(truth[repairs[local[i]]] for i in range(n)),
             'external repair destroys a locally enforced law')
        tier = 'A' if all(truth) else 'L' if all(truth[local[i]] for i in range(n)) else 'E' if all(truth[repairs[local[i]]] for i in range(n)) else 'U'
        profile[tier].append(law['id'])
    unique(law_ids)
    active = [repairs[local[i]] for i in range(n)]
    return {'external_map': repairs, 'local_map': local, 'active_map': active,
            'external_costs': [str(v) for v in costs],
            'queries': [{'source': i, 'after_local': local[i], 'target': active[i], 'cost': str(costs[local[i]])} for i in queries]}, profile, sum((costs[local[i]] for i in queries), Fraction(0))


def normalize_halfspace(row, bound):
    first = next((abs(t) for t in row if t), abs(bound) if bound else Fraction(1))
    return tuple(t / first for t in row) + (bound / first,)


def eliminate(A, b, keep):
    """Exact Fourier--Motzkin existential projection on the first coordinates."""
    rows = [(list(a), c) for a, c in zip(A, b)]
    n = len(A[0]) if A else keep
    while n > keep:
        pos = [(a, c) for a, c in rows if a[-1] > 0]
        neg = [(a, c) for a, c in rows if a[-1] < 0]
        new = [(a[:-1], c) for a, c in rows if not a[-1]]
        for a, c in pos:
            for d, e in neg:
                new.append(([a[j] / a[-1] - d[j] / d[-1] for j in range(n - 1)], c / a[-1] - e / d[-1]))
        unique_rows = {}
        for a, c in new:
            key = normalize_halfspace(a, c)
            unique_rows[key] = (list(key[:-1]), key[-1])
        rows = [unique_rows[k] for k in sorted(unique_rows)]
        n -= 1
    return [a for a, _ in rows], [c for _, c in rows]


def finite_join(task):
    keys(task, ['id', 'kind', 'domains', 'seams', 'bridges'])
    need(task['kind'] == 'finite', 'finite coupling required')
    domains, names = [], []
    for d in seq(task['domains']):
        keys(d, ['id', 'values'])
        names.append(ident(d['id']))
        vals = seq(d['values'])
        need(bool(vals) and len({canonical(v) for v in vals}) == len(vals), 'distinct nonempty finite domain')
        domains.append(vals)
    unique(names)
    need(bool(names), 'nonempty coupling diagram')
    indices = {s: i for i, s in enumerate(names)}
    predicates, ids = [], []
    for seam in seq(task['seams']):
        keys(seam, ['id', 'left', 'right', 'left_map', 'right_map'])
        ids.append(ident(seam['id']))
        need(seam['left'] in indices and seam['right'] in indices, 'unknown seam endpoint')
        a, b = indices[seam['left']], indices[seam['right']]
        need(type(seam['left_map']) is list and len(seam['left_map']) == len(domains[a]), 'left seam map')
        need(type(seam['right_map']) is list and len(seam['right_map']) == len(domains[b]), 'right seam map')
        predicates.append(lambda t, a=a, b=b, seam=seam: equal(seam['left_map'][t[a]], seam['right_map'][t[b]]))
    for bridge in seq(task['bridges']):
        keys(bridge, ['id', 'variables', 'allowed'])
        ids.append(ident(bridge['id']))
        variables = unique(bridge['variables'])
        need(all(v in indices for v in variables), 'bridge variable')
        ii = [indices[v] for v in variables]
        allowed = set()
        for row in seq(bridge['allowed']):
            need(type(row) is list and len(row) == len(ii), 'bridge tuple')
            need(all(type(x) is int and 0 <= x < len(domains[i]) for x, i in zip(row, ii)), 'bridge index')
            allowed.add(tuple(row))
        predicates.append(lambda t, ii=ii, allowed=allowed: tuple(t[i] for i in ii) in allowed)
    unique(ids)
    candidates = list(itertools.product(*(range(len(d)) for d in domains)))
    solutions = [list(t) for t in candidates if all(p(t) for p in predicates)]
    local = []
    for i, p in enumerate(predicates):
        witness = next((list(t) for t in candidates if p(t)), None)
        local.append({'constraint': ids[i], 'witness': witness})
    pairwise = []
    for i in range(len(predicates)):
        for j in range(i):
            witness = next((list(t) for t in candidates if predicates[i](t) and predicates[j](t)), None)
            pairwise.append({'constraints': [ids[j], ids[i]], 'witness': witness})
    core = None
    if not solutions:
        for size in range(len(predicates) + 1):
            found = next((c for c in itertools.combinations(range(len(predicates)), size)
                          if not any(all(predicates[i](t) for i in c) for t in candidates)), None)
            if found is not None:
                core = [ids[i] for i in found]
                break
    return {'status': 'feasible' if solutions else 'infeasible', 'solutions': solutions,
            'local': local, 'pairwise': pairwise, 'minimum_cardinality_core': core,
            'scope': 'explicit finite Cartesian product'}


def dominates(a, b):
    need(len(a['costs']) == len(b['costs']), 'Pareto cost dimension mismatch')
    sa, sb = set(a['laws']), set(b['laws'])
    ca, cb = vector(a['costs']), vector(b['costs'])
    ma, mb = q(a['margin']), q(b['margin'])
    return sa >= sb and all(x <= y for x, y in zip(ca, cb)) and ma >= mb and (sa != sb or ca != cb or ma != mb)


def frontier(rows):
    return [r for r in rows if not any(dominates(s, r) for s in rows)]


def catalogue(task):
    keys(task, ['id', 'stage1', 'stage2', 'norm_tag', 'scale_denominator'])
    need(task['norm_tag'] in ('L_inf', 'L1', 'L2_squared'), 'catalog norm')
    need(q(task['scale_denominator']) > 0, 'catalog scale')
    stages = []
    arity = None
    for name in ('stage1', 'stage2'):
        rows = []
        for row in seq(task[name]):
            keys(row, ['id', 'laws', 'costs', 'margin', 'interface'])
            ident(row['id']); ident(row['interface']); unique(row['laws'])
            costs = vector(row['costs'])
            need(bool(costs) and all(c >= 0 for c in costs) and q(row['margin']) >= 0, 'nonnegative Pareto objectives')
            if arity is None:
                arity = len(costs)
            need(len(costs) == arity, 'inconsistent cost axes')
            rows.append({'id': row['id'], 'laws': sorted(row['laws']), 'costs': [str(c) for c in costs],
                         'margin': qs(row['margin']), 'interface': row['interface']})
        unique([r['id'] for r in rows]); stages.append(rows)
    def join(left, right):
        result = []
        for a in left:
            for b in right:
                if a['interface'] == b['interface']:
                    result.append({'id': canonical([a['id'], b['id']]), 'laws': sorted(set(a['laws']) | set(b['laws'])),
                                   'costs': [str(q(x) + q(y)) for x, y in zip(a['costs'], b['costs'])],
                                   'margin': str(min(q(a['margin']), q(b['margin']))), 'interface': a['interface']})
        return result
    a, b = stages
    exact = join(a, b)
    greedy_a = frontier(a)
    safe_a = [r for r in a if not any(s['interface'] == r['interface'] and dominates(s, r) for s in a)]
    ef, gf, sf = frontier(exact), frontier(join(greedy_a, b)), frontier(join(safe_a, b))
    def objective(row):
        return canonical([row['laws'], row['costs'], row['margin']])
    ep, sp = sorted({objective(r) for r in ef}), sorted({objective(r) for r in sf})
    need(ep == sp, 'internal safe-pruning theorem violation')
    return {'joint': exact, 'frontier': ef, 'greedy_stage1': [r['id'] for r in greedy_a], 'greedy_frontier': gf,
            'safe_stage1': [r['id'] for r in safe_a], 'safe_frontier': sf, 'safe_objectives_equal': True,
            'greedy_lost_objectives': sorted(set(ep) - {objective(r) for r in gf}),
            'scope': 'supplied catalogue; interface determines all continuation data'}


def square(task, certificates):
    kind = task.get('kind')
    if kind == 'finite':
        keys(task, ['id', 'kind', 'rho', 'pi', 'bar'])
        rho, pi, bar = (seq(task[k]) for k in ('rho', 'pi', 'bar'))
        n, m = len(rho), len(bar)
        need(n > 0 and m > 0 and len(pi) == n, 'finite square dimensions')
        need(all(type(x) is int and 0 <= x < n for x in rho), 'finite repair map')
        need(all(type(x) is int and 0 <= x < m for x in pi + bar), 'finite projection map')
        need(equal(certificates, []), 'finite square needs no proof terms')
        defects = [{'index': i, 'left': pi[rho[i]], 'right': bar[pi[i]]} for i in range(n) if pi[rho[i]] != bar[pi[i]]]
        return {'status': 'defect' if defects else 'commutes', 'scope': 'entire declared finite domain',
                'first_defect': defects[0] if defects else None, 'defects': defects}
    need(kind in ('projection', 'symmetry'), 'unsupported square')
    keys(task, ['id', 'kind', 'region', 'points'], ['keep', 'matrix'])
    template = task['region']
    A, b, _, w = region(template)
    n = len(w)
    points = [vector(p, n) for p in seq(task['points'])]
    need(bool(points), 'nonempty explicitly ordered probe set')
    need(type(certificates) is list and len(certificates) == len(points), 'square proof count')
    if kind == 'projection':
        need('keep' in task and 'matrix' not in task, 'projection square parameters')
        k = integer(task['keep'], 1)
        need(k < n, 'proper coordinate projection required')
        if A:
            AP, bp = eliminate(A, b, k)
        else:
            AP, bp = [], []
        universal = all(not any(row[:k]) or not any(row[k:]) for row in A)
        hypotheses = {'orthogonal_diagonal_metric_split': True, 'block_separated_constraint_rows': universal}
    else:
        need('matrix' in task and 'keep' not in task, 'symmetry square parameters')
        M = [vector(row, n) for row in seq(task['matrix'])]
        need(len(M) == n, 'action dimension')
        isometric = all(sum((w[t] * M[t][i] * M[t][j] for t in range(n)), Fraction(0)) == (w[i] if i == j else 0)
                        for i in range(n) for j in range(n))
        original = {normalize_halfspace(row, rhs) for row, rhs in zip(A, b)}
        transported = {normalize_halfspace([sum((row[t] * M[t][j] for t in range(n)), Fraction(0)) for j in range(n)], rhs)
                       for row, rhs in zip(A, b)}
        invariant = rank(M, n) == n and original == transported
        universal = isometric and invariant
        hypotheses = {'isometric': isometric, 'constraint_set_invariant': invariant}
    probes, defects = [], []
    for index, (point, cert) in enumerate(zip(points, certificates)):
        keys(cert, ['ambient', 'other'])
        data = copy.deepcopy(template); data['point'] = [str(x) for x in point]
        ambient = verify_qp(data, cert['ambient'])
        need(ambient['status'] == 'feasible', 'square requires nonempty legal set')
        repaired = vector(ambient['point'])
        if kind == 'projection':
            other_data = {'A': [[str(x) for x in row] for row in AP], 'b': [str(x) for x in bp],
                          'point': [str(x) for x in point[:k]], 'weights': [str(x) for x in w[:k]]}
            left = repaired[:k]
        else:
            other_data = copy.deepcopy(template)
            other_data['point'] = [str(dot(row, point)) for row in M]
            left = [dot(row, repaired) for row in M]
        other = verify_qp(other_data, cert['other'])
        need(other['status'] == 'feasible', 'other legal set empty')
        right = vector(other['point'])
        defect = [a - b for a, b in zip(left, right)]
        row = {'index': index, 'input': [str(x) for x in point], 'left': [str(x) for x in left],
               'right': [str(x) for x in right], 'defect': [str(x) for x in defect]}
        probes.append(row)
        if any(defect):
            defects.append(row)
    need(not universal or not defects, 'theorem hypotheses contradict witness')
    return {'status': 'commutes' if universal else 'defect' if defects else 'probe_agreement',
            'scope': 'all rational inputs (real completion)' if universal else 'declared ordered rational probes',
            'hypotheses': hypotheses, 'first_defect': defects[0] if defects else None, 'probes': probes}


def law_profile(value):
    keys(value, list('ALEU'))
    all_ids = []
    for tier in 'ALEU':
        unique(value[tier]); all_ids.extend(value[tier])
    need(len(all_ids) == len(set(all_ids)), 'law assigned to multiple tiers')
    return {tier: sorted(value[tier]) for tier in 'ALEU'}


def attestation_claims(data):
    """Check extraction consistency, without endorsing external mathematics."""
    out = data['source_output']
    need(type(out) is dict and out.get('schema') == data['source_schema'], 'native schema mismatch')
    profile = {tier: [] for tier in 'ALEU'}
    schema = data['source_schema']
    if schema == 'q83.substrate/1':
        need(out.get('input_sha256') == sha(data['source_input']), 'Q83 native input hash mismatch')
        for medium, laws in out['tiers'].items():
            for law, tier in laws.items():
                need(tier in ('A', 'U'), 'unsupported native Q83 tier')
                profile[tier].append('medium/' + medium + '/law/' + law)
    elif schema == 'q87.certificate/1':
        native = json.dumps(data['source_input'], sort_keys=True, separators=(',', ':'), ensure_ascii=True)
        need(out.get('source_sha256') == hashlib.sha256(native.encode('utf-8')).hexdigest(), 'Q87 native input hash mismatch')
        for ledger in out['ledgers']:
            for law in ledger['laws']:
                need(law['tier'] in profile, 'native law tier')
                profile[law['tier']].append('ledger/' + ledger['id'] + '/law/' + law['id'])
    elif schema == 'q86-v1':
        need(type(out.get('cases')) is list and type(data['source_input'].get('cases')) is list,
             'Q86 case arrays required')
        stripped = [{k: v for k, v in case.items() if k != 'certificate'} for case in out['cases']]
        need(equal(stripped, data['source_input']['cases']), 'Q86 input cases were changed by adapter')
    elif schema == 'q88-certificate-1':
        need(out.get('subject_hash') == sha(data['source_input']), 'Q88 native subject hash mismatch')
    elif 'law_profile' in out:
        profile = law_profile(out['law_profile'])
    profile = {tier: sorted(names) for tier, names in profile.items()}
    need(equal(profile, law_profile(data['law_profile'])), 'native law-tier extraction mismatch')
    failures = []
    def visit(value, path):
        if type(value) is dict:
            for key, child in value.items():
                if key == 'sound':
                    need(type(child) is bool or child is None, 'native sound field must be boolean or null')
                    if child is not True:
                        failures.append(canonical(path + [key]))
                visit(child, path + [key])
        elif type(value) is list:
            for index, child in enumerate(value):
                visit(child, path + [index])
    visit(out, [])
    failures.sort()
    need(sorted(unique(data['degraded_cues'])) == failures and data['sound'] == (not failures),
         'native degraded-cue flag erased or invented')
    return profile, not failures, failures


def atomic(atom, data, proof, universe):
    kind = atom['kernel']
    profile = {tier: [] for tier in 'ALEU'}
    sound, degraded, provenance = True, [], 'checked_by_kernel'
    cost = Fraction(0)
    metric = (None, 'none', '1', {'dimension': 0, 'space': 'none', 'quantity': 'none'})
    if kind == 'finite_algebra':
        need(proof is None, 'unexpected finite algebra proof')
        output, profile, sound, degraded = finite_algebra(data)
    elif kind == 'polyhedral_repair':
        output = verify_qp(data, proof)
        A, b, _, _ = region(data)
        ids = data.get('law_ids', ['row:' + str(i) for i in range(len(A))])
        for name, row, rhs in zip(ids, A, b):
            profile['U' if output['status'] == 'infeasible' else 'A' if not any(row) and rhs >= 0 else 'E'].append(name)
        sound = output['status'] == 'feasible'
        cost = q(output.get('cost', '0'))
    elif kind == 'geometry':
        need(proof is None, 'unexpected geometry proof')
        output = geometry(data)
    elif kind == 'reader':
        need(proof is None, 'unexpected reader proof')
        output, sound, degraded, metric = reader(data)
    elif kind == 'finite_repair':
        need(proof is None, 'unexpected finite repair proof')
        output, profile, cost = finite_repair(data)
    elif kind == 'external_attested':
        need(proof is None, 'external attestation is not a kernel proof')
        keys(data, ['source_schema', 'source_input', 'source_output', 'source_input_sha256', 'source_output_sha256',
                    'law_profile', 'sound', 'degraded_cues', 'cost_vector', 'exact_margin', 'norm_tag',
                    'scale_denominator', 'native_checker', 'source_pin', 'scope_note'])
        need(sha(data['source_input']) == data['source_input_sha256'] and sha(data['source_output']) == data['source_output_sha256'],
             'native data hash mismatch')
        ident(data['source_schema']); ident(data['scope_note']); ident(data['source_pin'])
        need(type(data['sound']) is bool, 'attested sound flag')
        profile, sound, degraded = attestation_claims(data)
        provenance = 'external_attested'
        need(not degraded or not sound, 'degraded attestation cannot claim sound')
        need(data['exact_margin'] is None and data['norm_tag'] == 'none' and q(data['scale_denominator']) == 1,
             'external numeric margins must be independently rechecked by a metric kernel')
        output = {'source_schema': data['source_schema'], 'source_pin': data['source_pin'],
                  'source_input_sha256': data['source_input_sha256'], 'source_output_sha256': data['source_output_sha256'],
                  'scope_note': data['scope_note'], 'native_checker': data['native_checker']}
    else:
        raise ValueError('unknown kernel tag')
    base = vector(atom['base_cost_vector'], 3)
    need(all(x >= 0 for x in base), 'negative cost')
    if kind == 'external_attested':
        extra = vector(data['cost_vector'], 3)
        need(all(x >= 0 for x in extra), 'negative attested cost')
        base = [a + b for a, b in zip(base, extra)]
    base[0] += cost
    prefix = atom['id'] + '::'
    profile = {k: sorted(prefix + s for s in profile[k]) for k in 'ALEU'}
    margin, norm, scale, metadata = metric
    receipt = {'receipt_id': atom['id'], 'doctrine_tag': atom['doctrine_tag'], 'schema_version': 'q91.receipt/1',
               'operator': 'ATOMIC', 'input_sha256': sha({'kernel': kind, 'data': data, 'bind': atom['bind'], 'base_cost_vector': atom['base_cost_vector']}),
               'output_sha256': sha(output), 'scope': {'universe_sha256': universe, 'members': sorted(atom['scope'])},
               'absorbed_laws': profile['A'], 'enforced_laws': {'L': profile['L'], 'E': profile['E']}, 'unsupported_laws': profile['U'],
               'cost_vector': [str(x) for x in base], 'cost_axes': ['repair', 'visual', 'sequential'],
               'exact_margin': margin, 'margin_kind': 'exact' if margin is not None else 'undefined', 'norm_tag': norm,
               'scale_denominator': scale, 'norm_metadata': metadata,
               'warrant_status': {'provenance': provenance, 'sound': sound, 'degraded_cues': sorted(prefix + s for s in degraded)},
               'warrant_kernel': {'tag': kind, 'certificate': proof}, 'output': output, 'children': [], 'input_binding': atom['bind']}
    return receipt


def margin_conversion(receipt, conversion):
    keys(conversion, ['child', 'target_norm', 'target_scale', 'value'])
    need(receipt['exact_margin'] is not None, 'cannot convert undefined margin')
    need(conversion['target_norm'] == 'L_inf', 'supported target norm is L_inf')
    v, t = q(conversion['value']), q(conversion['target_scale'])
    need(v >= 0 and t > 0, 'conversion bound sign')
    old, s = q(receipt['exact_margin']), q(receipt['scale_denominator'])
    d = integer(receipt['norm_metadata']['dimension'], 1)
    tag = receipt['norm_tag']
    if tag == 'L_inf':
        valid = v * t <= old * s
    elif tag == 'L1':
        valid = d * v * t <= old * s
    elif tag == 'L2_squared':
        valid = d * (v * t) ** 2 <= old * s * s
    else:
        valid = False
    need(valid, 'false exact norm conversion bound')
    result = copy.deepcopy(receipt)
    result.update(exact_margin=str(v), norm_tag='L_inf', scale_denominator=str(t), margin_kind='certified_lower_bound')
    result['norm_metadata']['quantity'] = 'radius'
    return result


def compose(node, previous, resolved_inputs, coupling_inputs, coupling_outputs, universe, square_inputs, square_outputs):
    keys(node, ['id', 'operator', 'children', 'scope', 'parameters'])
    ident(node['id']); unique(node['children']); unique(node['scope'])
    need(bool(node['children']) and all(i in previous for i in node['children']), 'composition dependency must precede its user')
    children = [previous[i] for i in node['children']]
    need(all(r['scope']['universe_sha256'] == universe for r in children), 'incomparable scope universes')
    common = set.intersection(*(set(r['scope']['members']) for r in children))
    need(set(node['scope']) <= common, 'scope widening')
    op, params = node['operator'], node['parameters']
    need(op in ('SERIES', 'PULLBACK', 'PARALLEL_PRODUCT', 'PARETO_SELECT'), 'unknown composition operator')
    required = ['connections'] if op == 'SERIES' else ['coupling', 'assignment', 'bindings'] if op == 'PULLBACK' else ['selected'] if op == 'PARETO_SELECT' else []
    keys(params, required, ['margin_conversions', 'synchronization'])
    child_map = {r['receipt_id']: r for r in children}
    selected = children
    synchronization = []
    for requirement in seq(params.get('synchronization', [])):
        keys(requirement, ['square', 'repair'], ['projection', 'action'])
        sid, rid = requirement['square'], requirement['repair']
        need(sid in square_inputs and rid in child_map and rid in resolved_inputs, 'synchronization endpoint')
        need(previous[rid]['warrant_kernel']['tag'] == 'polyhedral_repair', 'synchronization needs a checked repair primitive')
        task, result = square_inputs[sid], square_outputs[sid]
        need(result['status'] == 'commutes', 'required square is not universally certified to commute')
        need(task['kind'] in ('projection', 'symmetry'), 'finite arbitrary maps cannot certify a continuous repair stage')
        A, b, _, w = region(task['region'])
        actual_A, actual_b, _, actual_w = region(resolved_inputs[rid])
        need((A, b, w) == (actual_A, actual_b, actual_w), 'square is about a different legal region or repair metric')
        if task['kind'] == 'projection':
            need('projection' in requirement and 'action' not in requirement, 'projection synchronization binding')
            pid = requirement['projection']
            need(pid in child_map and pid in resolved_inputs and previous[pid]['warrant_kernel']['tag'] == 'reader', 'projection stage binding')
            need(previous[pid]['input_binding'] == {'source': rid, 'source_key': 'point', 'target_key': 'point'},
                 'synchronized reader must directly consume the certified repair output')
            view = resolved_inputs[pid]
            matrix = [vector(row, len(w)) for row in view['matrix']]
            expected = [[Fraction(int(i == j)) for j in range(len(w))] for i in range(task['keep'])]
            need(matrix == expected and vector(view['offset'], task['keep']) == [0] * task['keep'], 'reader is not the certified coordinate projection')
        else:
            need('action' in requirement and 'projection' not in requirement, 'symmetry synchronization binding')
            aid = requirement['action']
            need(aid in child_map and aid in resolved_inputs and previous[aid]['warrant_kernel']['tag'] == 'geometry', 'symmetry stage binding')
            symmetry = resolved_inputs[aid]['symmetry']
            need(symmetry is not None and [vector(row) for row in symmetry['matrix']] == [vector(row) for row in task['matrix']],
                 'square is about a different symmetry action')
            need(all(q(x) == 0 for x in previous[aid]['output']['symmetry']['offset']),
                 'linear square does not certify an affine action with nonzero translation')
        synchronization.append({'requirement': requirement, 'square_sha256': sha({'input': task, 'conclusion': result})})
    if op == 'SERIES':
        need(len(children) >= 2, 'series arity')
        checked = set()
        for c in seq(params['connections']):
            keys(c, ['source', 'source_key', 'target', 'target_key'])
            need(c['source'] in child_map and c['target'] in child_map and c['target'] in resolved_inputs, 'series endpoint')
            out = child_map[c['source']]['output']
            inp = resolved_inputs[c['target']]
            need(c['source_key'] in out and c['target_key'] in inp, 'series port missing')
            need(c['source_key'] == 'point' and c['target_key'] == 'point', 'supported series port type is rational coordinate vector')
            need(vector(out['point']) == vector(inp['point']), 'series value mismatch')
            bind = child_map[c['target']]['input_binding']
            need(bind is not None and bind == {'source': c['source'], 'source_key': c['source_key'], 'target_key': c['target_key']}, 'series edge lacks hash-bound input binding')
            checked.add((c['source'], c['target']))
        need(all((a, b) in checked for a, b in zip(node['children'], node['children'][1:])), 'series chain has unchecked adjacency')
    elif op == 'PULLBACK':
        cid = params['coupling']
        need(cid in coupling_inputs and coupling_inputs[cid]['kind'] == 'finite', 'pullback requires explicit finite coupling')
        task, result = coupling_inputs[cid], coupling_outputs[cid]
        assignment = params['assignment']
        need(any(equal(assignment, a) for a in result['solutions']), 'pullback assignment is not jointly compatible')
        domains = {d['id']: (i, d['values']) for i, d in enumerate(task['domains'])}
        covered, covered_domains = set(), set()
        for binding in seq(params['bindings']):
            keys(binding, ['child', 'key', 'domain'])
            name, key, dom = binding['child'], binding['key'], binding['domain']
            need(name in child_map and dom in domains and key in child_map[name]['output'], 'pullback binding endpoint')
            i, vals = domains[dom]
            need(equal(child_map[name]['output'][key], vals[assignment[i]]), 'pullback realization does not match domain value')
            covered.add(name); covered_domains.add(dom)
        need(covered == set(node['children']) and covered_domains == set(domains), 'every child and domain needs explicit pullback binding')
    converted = {r['receipt_id']: r for r in children}
    used = set()
    for conversion in seq(params.get('margin_conversions', [])):
        name = conversion.get('child')
        need(name in converted and name not in used, 'margin conversion child')
        converted[name] = margin_conversion(converted[name], conversion); used.add(name)
    calibrated = [converted[r['receipt_id']] for r in children]
    defined = [r for r in calibrated if r['exact_margin'] is not None]
    metric_keys = {canonical([r['norm_tag'], r['scale_denominator'], r['norm_metadata']]) for r in defined}
    need(len(metric_keys) <= 1, 'incompatible norm, dimension, space or scale; explicit bound required')
    if op == 'PARETO_SELECT':
        need(len(defined) == len(children), 'Pareto comparison requires defined comparable margins')
        rows = [{'id': r['receipt_id'], 'laws': (['A|' + law for law in r['absorbed_laws']] +
                 [tier + '|' + law for tier in ('L', 'E') for law in r['enforced_laws'][tier]]), 'costs': r['cost_vector'],
                 'margin': r['exact_margin'], 'interface': 'same-declared-context'} for r in calibrated]
        expected = sorted(r['id'] for r in frontier(rows))
        unique(params['selected'])
        need(sorted(params['selected']) == expected, 'forged Pareto selection')
        selected = [r for r in children if r['receipt_id'] in expected]
    p = {t: [] for t in 'ALEU'}
    def tiers(r):
        return {'A': r['absorbed_laws'], 'L': r['enforced_laws']['L'], 'E': r['enforced_laws']['E'], 'U': r['unsupported_laws']}
    for tier in 'ALEU':
        sets = [set(tiers(r)[tier]) for r in selected]
        p[tier] = sorted(set.intersection(*sets) if op == 'PARETO_SELECT' else set.union(*sets))
    flattened = [s for values in p.values() for s in values]
    need(len(flattened) == len(set(flattened)), 'same stage law assigned conflicting tiers')
    costs = [str((max if op == 'PARETO_SELECT' else sum)([q(r['cost_vector'][j]) for r in selected])) for j in range(3)]
    selected_calibrated = [converted[r['receipt_id']] for r in selected]
    margin = str(min(q(r['exact_margin']) for r in selected_calibrated)) if all(r['exact_margin'] is not None for r in selected_calibrated) else None
    chosen = defined[0] if defined else None
    output = {'operator': op, 'trace': {r['receipt_id']: r['output'] for r in selected},
              'law_semantics': 'stage-qualified predicates on trace projections',
              'cost_aggregation': 'worst_case' if op == 'PARETO_SELECT' else 'sum_over_declared_children',
              'synchronization': synchronization}
    if op == 'PULLBACK':
        output['assignment'] = params['assignment']; output['coupling'] = params['coupling']
    if op == 'PARETO_SELECT':
        output['selected'] = sorted(params['selected'])
    return {'receipt_id': node['id'], 'doctrine_tag': 'typed_composition', 'schema_version': 'q91.receipt/1',
            'operator': op, 'input_sha256': sha({'operator': op, 'children': [r['receipt_sha256'] for r in children], 'parameters': params}),
            'output_sha256': sha(output), 'scope': {'universe_sha256': universe, 'members': sorted(node['scope'])},
            'absorbed_laws': p['A'], 'enforced_laws': {'L': p['L'], 'E': p['E']}, 'unsupported_laws': p['U'],
            'cost_vector': costs, 'cost_axes': ['repair', 'visual', 'sequential'], 'exact_margin': margin,
            'margin_kind': 'certified_lower_bound' if margin is not None else 'undefined',
            'norm_tag': chosen['norm_tag'] if chosen else 'none', 'scale_denominator': chosen['scale_denominator'] if chosen else '1',
            'norm_metadata': chosen['norm_metadata'] if chosen else {'dimension': 0, 'space': 'none', 'quantity': 'none'},
            'warrant_status': {'provenance': 'checked_by_kernel' if all(r['warrant_status']['provenance'] == 'checked_by_kernel' for r in children) else 'external_attested',
                               'sound': all(r['warrant_status']['sound'] for r in children),
                               'degraded_cues': sorted(set.union(*(set(r['warrant_status']['degraded_cues']) for r in children)))},
            'warrant_kernel': {'tag': 'receipt_algebra', 'certificate': params}, 'output': output,
            'children': [r['receipt_sha256'] for r in children], 'input_binding': None}


def materialize(spec, proofs):
    keys(spec, ['schema', 'name', 'contexts', 'atoms', 'compositions', 'couplings', 'squares', 'catalogs'])
    need(spec['schema'] == 'q91.pipeline/1', 'unknown pipeline schema')
    ident(spec['name']); unique(spec['contexts']); need(bool(spec['contexts']), 'nonempty context universe')
    keys(proofs, ['atoms', 'couplings', 'squares'])
    need(all(type(proofs[k]) is dict for k in proofs), 'proof dictionaries required')
    universe = sha({'root_input': sha(spec), 'contexts': sorted(spec['contexts'])})
    receipts, previous, resolved = [], {}, {}
    atom_ids = []
    for atom in seq(spec['atoms']):
        keys(atom, ['id', 'doctrine_tag', 'kernel', 'scope', 'base_cost_vector', 'data', 'bind'])
        name = ident(atom['id']); ident(atom['doctrine_tag']); ident(atom['kernel'])
        need(name not in previous and '::' not in name, 'duplicate or ambiguous receipt id')
        atom_ids.append(name)
        unique(atom['scope']); need(set(atom['scope']) <= set(spec['contexts']), 'unknown atomic scope context')
        data = copy.deepcopy(atom['data'])
        if atom['bind'] is not None:
            bind = atom['bind']; keys(bind, ['source', 'source_key', 'target_key'])
            need(bind['source'] in previous, 'binding source must precede target')
            need(bind['source_key'] == 'point' and bind['target_key'] == 'point', 'binding requires rational-vector point ports')
            source = previous[bind['source']]
            need('point' in source['output'] and type(data) is dict and 'point' in data and data['point'] is None,
                 'bound point target must be explicit null slot')
            need(set(atom['scope']) <= set(source['scope']['members']), 'binding widens source scope')
            data['point'] = copy.deepcopy(source['output']['point']); vector(data['point'])
        proof = proofs['atoms'].get(name)
        receipt = atomic(atom, data, proof, universe)
        if atom['bind'] is not None:
            receipt['children'] = [previous[atom['bind']['source']]['receipt_sha256']]
            receipt['input_sha256'] = sha({'resolved_input_sha256': receipt['input_sha256'], 'upstream': receipt['children']})
            upstream = previous[atom['bind']['source']]['warrant_status']
            receipt['warrant_status']['sound'] = receipt['warrant_status']['sound'] and upstream['sound']
            receipt['warrant_status']['degraded_cues'] = sorted(set(receipt['warrant_status']['degraded_cues']) | set(upstream['degraded_cues']))
            if upstream['provenance'] == 'external_attested':
                receipt['warrant_status']['provenance'] = 'external_attested'
        receipt['receipt_sha256'] = sha(receipt)
        previous[name] = receipt; receipts.append(receipt); resolved[name] = data
    unique(atom_ids)
    need(set(proofs['atoms']) == {a['id'] for a in spec['atoms'] if a['kernel'] == 'polyhedral_repair'}, 'extra or missing atomic proof')
    coupling_outputs, coupling_inputs = {}, {}
    for task in seq(spec['couplings']):
        name = ident(task['id']); need(name not in coupling_inputs, 'duplicate coupling')
        coupling_inputs[name] = task
        if task.get('kind') == 'finite':
            result = finite_join(task)
        else:
            keys(task, ['id', 'kind', 'A', 'b', 'n'])
            need(task['kind'] == 'polyhedron', 'unknown coupling kind')
            n = integer(task['n'], 1)
            A = [vector(row, n) for row in seq(task['A'])]; b = vector(task['b'], len(A))
            cert = proofs['couplings'].get(name)
            need(type(cert) is dict, 'coupling certificate')
            if cert.get('status') == 'feasible':
                keys(cert, ['status', 'point'])
                x = vector(cert['point'], n)
                need(all(dot(row, x) <= rhs for row, rhs in zip(A, b)), 'coupled primal fails')
                result = {'status': 'feasible', 'point': [str(v) for v in x]}
            else:
                keys(cert, ['status', 'multipliers']); need(cert['status'] == 'infeasible', 'coupled status')
                result = {'status': 'infeasible', 'multipliers': verify_farkas(A, b, cert['multipliers'])}
        coupling_outputs[name] = result
    need(set(proofs['couplings']) == {t['id'] for t in spec['couplings'] if t['kind'] == 'polyhedron'}, 'extra or missing coupling proof')
    squares = {}
    for task in seq(spec['squares']):
        name = ident(task['id']); need(name not in squares, 'duplicate square')
        squares[name] = square(task, proofs['squares'].get(name, []))
    need(set(proofs['squares']) == {t['id'] for t in spec['squares'] if t['kind'] != 'finite'}, 'extra or missing square proof')
    catalogues = {}
    for task in seq(spec['catalogs']):
        name = ident(task['id']); need(name not in catalogues, 'duplicate catalogue')
        catalogues[name] = catalogue(task)
    for node in seq(spec['compositions']):
        need(node['id'] not in previous, 'duplicate receipt id')
        receipt = compose(node, previous, resolved, coupling_inputs, coupling_outputs, universe,
                          {t['id']: t for t in spec['squares']}, squares)
        receipt['receipt_sha256'] = sha(receipt)
        receipts.append(receipt); previous[node['id']] = receipt
    bundle = {'schema': 'q91.bundle/1', 'input_sha256': sha(spec), 'proofs': proofs, 'receipts': receipts,
              'analysis': {'couplings': coupling_outputs, 'squares': squares, 'catalogs': catalogues},
              'trust_boundary': 'Finite exact kernel claims; external_attested provenance remains external. Root authenticity requires an externally trusted digest.'}
    bundle['root_sha256'] = sha(bundle)
    return bundle


def check_bundle(spec, report, expected_root=None):
    keys(report, ['schema', 'input_sha256', 'proofs', 'receipts', 'analysis', 'trust_boundary', 'root_sha256'])
    expected = materialize(spec, report['proofs'])
    need(equal(expected, report), 'receipt, chain, scope, tier, warrant, objective or analysis mismatch')
    if expected_root is not None:
        need(report['root_sha256'] == expected_root, 'trusted root digest mismatch')
    return {'accepted': True, 'schema': 'q91.verification/1', 'root_sha256': report['root_sha256'],
            'input_sha256': report['input_sha256'], 'receipts': len(report['receipts']),
            'checked_by_kernel': sum(r['warrant_status']['provenance'] == 'checked_by_kernel' for r in report['receipts']),
            'external_attested': sum(r['warrant_status']['provenance'] == 'external_attested' for r in report['receipts'])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    parser.add_argument('report_or_proofs')
    parser.add_argument('--materialize', action='store_true')
    parser.add_argument('--expect-root')
    args = parser.parse_args()
    try:
        source = read(args.input); second = read(args.report_or_proofs)
        result = materialize(source, second) if args.materialize else check_bundle(source, second, args.expect_root)
        print(canonical(result))
        return 0
    except (ValueError, KeyError, TypeError, IndexError, ZeroDivisionError, OSError, UnicodeError) as error:
        print(canonical({'accepted': False, 'error': str(error)}))
        return 1


if __name__ == '__main__':
    sys.exit(main())
