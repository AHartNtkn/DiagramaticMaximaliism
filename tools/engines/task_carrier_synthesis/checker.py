"""Independent exhaustive mathematical verifier for the finite Q108 schema.

Invoke python checker.py INPUT.json RESULT.json or call verify(spec, result).
This module uses exhaustive partitions and functions and bottom-up value proofs.
"""
import argparse
import itertools
import json
import re
import sys
from fractions import Fraction
from functools import lru_cache
from operator import mul, sub, le, lt, neg
from functools import reduce


def require(condition, message):
    if not condition:
        raise ValueError(message)


def natural(x):
    require(type(x) is int and x >= 0, 'expected a nonnegative integer')
    return x


def boolean(x):
    require(type(x) is bool, 'expected a Boolean')
    return x


def string(x):
    require(type(x) is str, 'expected a string')
    return x


def sequence(x):
    require(type(x) is list, 'expected a JSON array')
    return x


def dictionary(x):
    require(type(x) is dict, 'expected a JSON record')
    return x


def rational(x):
    if type(x) is int:
        return Fraction(x)
    require(type(x) is str and re.fullmatch(r'[+-]?[0-9]+(?:/[0-9]+)?', x),
            'expected an integer or exact rational string')
    try:
        return Fraction(x)
    except ZeroDivisionError as exc:
        raise ValueError('zero rational denominator') from exc


def nonnegative(x):
    value = rational(x)
    require(value >= 0, 'negative tariff or budget')
    return value


def show(x):
    return None if x is None else f'{x.numerator}/{x.denominator}'


def scalar(x):
    require(type(x) is Fraction, 'expected a rational scalar')
    return x


def typed(x):
    """Distinguish Booleans, task integers, strings, and geometric rationals."""
    if type(x) is tuple:
        return (tuple, tuple(map(typed, x)))
    return (type(x), x)


def same(actual, expected, description):
    # Python equality identifies True with 1. Only exact JSON types validate.
    if type(actual) is not type(expected):
        raise ValueError(f'{description}: expected {expected!r}, got {actual!r}')
    if type(expected) is list:
        require(len(actual) == len(expected), f'{description}: wrong array length')
        for index, (a, e) in enumerate(zip(actual, expected)):
            same(a, e, f'{description}[{index}]')
    elif type(expected) is dict:
        require(actual.keys() == expected.keys(), f'{description}: different fields')
        for k, e in expected.items():
            same(actual[k], e, f'{description}.{k}')
    else:
        require(actual == expected, f'{description}: expected {expected!r}, got {actual!r}')


def identifiers(values):
    values = [string(x) for x in sequence(values)]
    require(len(set(values)) == len(values), 'duplicate name')
    return values


def named(records):
    records = sequence(records)
    keys = identifiers([dictionary(r)['name'] for r in records])
    require(all(keys), 'empty record name')
    return dict(zip(keys, records))


def no_floats(x):
    if type(x) is list:
        for child in x:
            no_floats(child)
    elif type(x) is dict:
        for k, child in x.items():
            string(k)
            no_floats(child)
    else:
        require(type(x) in (str, int, bool, type(None)), 'expected exact JSON data')


def subsets(record, key, options):
    chosen = identifiers(record.get(key, []))
    require(set(chosen) <= set(options), f'{key}: unknown name')
    return chosen


def expression(tree, arity):
    """Compile only the closed, typed coordinate expression language."""
    if type(tree) is not list:
        value = tree if type(tree) is bool else rational(tree)
        return lambda args: value
    require(tree and type(tree[0]) is str, 'bad expression')
    name, children = tree[0], tree[1:]
    if name == 'arg':
        require(len(children) == 1 and natural(children[0]) < arity, 'argument out of range')
        return lambda args: args[children[0]]
    if name == 'coord':
        require(len(children) == 2, 'coord needs a tuple and coordinate')
        at = natural(children[1])
        term = expression(children[0], arity)

        def coordinate(args):
            point = term(args)
            require(type(point) is tuple and at < len(point), 'coordinate out of range')
            return point[at]
        return coordinate
    operators = {
        'tuple': (None, tuple),
        'add': (None, lambda xs: sum(map(scalar, xs), Fraction(0))),
        'mul': (None, lambda xs: reduce(mul, map(scalar, xs), Fraction(1))),
        'sub': (2, lambda xs: sub(*map(scalar, xs))),
        'neg': (1, lambda xs: neg(scalar(xs[0]))),
        'le': (2, lambda xs: le(*map(scalar, xs))),
        'lt': (2, lambda xs: lt(*map(scalar, xs))),
        'eq': (2, lambda xs: typed(xs[0]) == typed(xs[1])),
        'not': (1, lambda xs: not boolean(xs[0])),
        'and': (None, lambda xs: all(list(map(boolean, xs)))),
        'or': (None, lambda xs: any(list(map(boolean, xs)))),
        'min': (None, lambda xs: min(map(scalar, xs))),
        'max': (None, lambda xs: max(map(scalar, xs))),
        'floor': (1, lambda xs: Fraction(scalar(xs[0]).__floor__())),
    }
    if name == 'if':
        require(len(children) == 3, 'if needs three terms')
        cond, yes, no = (expression(c, arity) for c in children)
        return lambda args: yes(args) if boolean(cond(args)) else no(args)
    if name == 'mod':
        require(len(children) == 2, 'mod needs two terms')
        left, right = (expression(c, arity) for c in children)

        def modulus(args):
            x, m = scalar(left(args)), scalar(right(args))
            require(x.denominator == m.denominator == 1 and m > 0, 'invalid integer modulus')
            return x % m
        return modulus
    require(name in operators, f'unknown expression operator {name}')
    count, apply = operators[name]
    require(count is None or len(children) == count, f'{name}: wrong number of arguments')
    require(name not in ('min', 'max') or children, f'{name}: empty argument list')
    fs = [expression(c, arity) for c in children]
    return lambda args: apply([f(args) for f in fs])


def partitions(n):
    """Enumerate restricted-growth strings, one for each equivalence on n points."""
    def extend(prefix, high):
        if len(prefix) == n:
            yield prefix
        else:
            for value in range(high + 2):
                yield from extend(prefix + (value,), max(high, value))
    yield from extend((), -1)


def kernel(values):
    index = {}
    return tuple(index.setdefault(x, len(index)) for x in values)


def groups(labels):
    return [[i for i, x in enumerate(labels) if x == b] for b in range(max(labels) + 1)]


@lru_cache(maxsize=256)
def words(n, arity):
    return tuple(itertools.product(range(n), repeat=arity))


def offset(word, base):
    result = 0
    for x in word:
        result = base * result + x
    return result


def lawterm(term, count, operations):
    require(type(term) is list and term, 'malformed law term')
    if term[0] == 'var':
        require(len(term) == 2 and natural(term[1]) < count, 'law variable out of range')
        return set(), lambda args, apply: args[term[1]]
    require(term[0] == 'call' and len(term) >= 2 and string(term[1]) in operations,
            'unknown law operation')
    op = term[1]
    require(len(term) == 2 + operations[op]['arity'], 'law operation arity mismatch')
    children = [lawterm(t, count, operations) for t in term[2:]]
    used = {op}.union(*(ops for ops, f in children))
    return used, lambda args, apply: apply(op, tuple(f(args, apply) for ops, f in children))


def native_formulas(record, category, symbols):
    entries = dictionary(record.get(category, {}))
    require(entries.keys() <= symbols.keys(), f'unknown {category} symbol')
    return {name: expression(tree, symbols[name]['arity']) for name, tree in entries.items()}


class Model:
    def __init__(self, spec):
        no_floats(spec)
        same(spec['schema_version'], 1, 'schema version')
        subject = dictionary(spec['subject'])
        self.n = len(identifiers(subject['elements']))
        require(self.n > 0, 'empty subject')
        self.ops = dictionary(subject.get('operations', {}))
        self.rels = dictionary(subject.get('relations', {}))
        self.tasks = named(spec['tasks'])
        self.families = named(spec['families'])
        self.profiles = named(spec['profiles'])
        require(self.tasks and self.profiles, 'at least one task and profile are required')
        self.linked = boolean(spec.get('linked', False))
        self.laws = named(spec.get('laws', []))

        for tables, role in [(self.ops, 'operation'), (self.rels, 'relation'), (self.tasks, 'task')]:
            for name, table in tables.items():
                require(name, 'empty signature name')
                arity = natural(table['arity'])
                values = sequence(table['table'])
                require(len(values) == self.n ** arity, f'{name}: invalid table size')
                for v in values:
                    if role == 'operation':
                        require(natural(v) < self.n, 'operation result out of range')
                    elif role == 'relation':
                        boolean(v)
                    else:
                        require(type(v) in (str, int, bool), 'invalid task value')
        for t in self.tasks.values():
            subsets(t, 'required_operations', self.ops)
            subsets(t, 'required_relations', self.rels)

        self.lawdata = {}
        for name, law in self.laws.items():
            count = natural(law['variables'])
            tier = natural(law['tier'])
            lhs_ops, left = lawterm(law['lhs'], count, self.ops)
            rhs_ops, right = lawterm(law['rhs'], count, self.ops)
            subject_apply = lambda op, args: self.ops[op]['table'][offset(args, self.n)]
            valid = all(left(w, subject_apply) == right(w, subject_apply)
                        for w in words(self.n, count))
            self.lawdata[name] = (count, tier, lhs_ops | rhs_ops, left, right, valid)

        self.family = {}
        all_primitives = set()
        for name, rec in self.families.items():
            axes = [tuple(rational(x) for x in sequence(axis))
                    for axis in sequence(rec['axes'])]
            require(all(a and len(set(a)) == len(a) for a in axes), 'empty or duplicate axis')
            cond = expression(rec.get('filter', True), 1)
            domain = tuple(p for p in itertools.product(*axes) if boolean(cond((p,))))
            ops = native_formulas(rec, 'operations', self.ops)
            rels = native_formulas(rec, 'relations', self.rels)
            cues = subsets(rec, 'cues', rels)
            # Finite type-check on the full ambient grid, even unused signatures.
            for opname, native in ops.items():
                outputs = {}
                for args in itertools.product(domain, repeat=self.ops[opname]['arity']):
                    point = native(args)
                    require(type(point) is tuple and len(point) == len(axes) and
                            all(type(v) is Fraction for v in point), 'operation must return a point')
                    outputs[args] = point
                ops[opname] = outputs.__getitem__
            for rel, native in rels.items():
                outputs = {w: boolean(native(w))
                           for w in itertools.product(domain, repeat=self.rels[rel]['arity'])}
                rels[rel] = outputs.__getitem__
            primitives = []
            for pname, primitive in named(rec.get('primitives', [])).items():
                arity = natural(primitive['arity'])
                resources = {k: nonnegative(v) for k, v in dictionary(primitive.get('resources', {})).items()}
                raw = expression(primitive['expr'], arity)
                values = {w: raw(w) for w in itertools.product(domain, repeat=arity)}
                primitives.append((pname, arity, values.__getitem__, resources))
                all_primitives.add(pname)
            self.family[name] = (len(axes), domain, ops, rels, cues, primitives)

        self.profile = {}
        for name, rec in self.profiles.items():
            weights = [{k: nonnegative(v) for k, v in dictionary(rec.get(key, {})).items()}
                       for key in ('weights', 'sequential_weights')]
            enabled = set(identifiers(rec['enabled_primitives'])) if 'enabled_primitives' in rec else all_primitives
            require(enabled <= all_primitives, 'unknown enabled primitive')
            obs = expression(rec.get('observation', ['arg', 0]), 1)
            overrides = dictionary(rec.get('observations', {}))
            require(overrides.keys() <= self.families.keys(), 'unknown observation family')
            obsmap = {key: expression(overrides[key], 1) if key in overrides else obs
                      for key in self.families}
            for family, fn in obsmap.items():
                values = {(p,): fn((p,)) for p in self.family[family][1]}
                obsmap[family] = values.__getitem__
            self.profile[name] = (weights, enabled, obsmap, nonnegative(rec.get('switch_cost', 0)),
                                  nonnegative(rec.get('coupling_cost', 0)),
                                  nonnegative(rec['budget']) if 'budget' in rec else None)

    def signatures(self, tasks):
        selected = [self.tasks[name] for name in tasks]
        return tuple({name for t in selected for name in t.get(key, [])}
                     for key in ('required_operations', 'required_relations'))

    def report_laws(self, fam, preserved):
        dim, points, ops, rels, cues, primitives = self.family[fam]
        domain = set(map(typed, points))
        apply = lambda op, args: ops[op](args)
        result = []
        for law, (count, tier, used, left, right, subject_valid) in self.lawdata.items():
            if (subject_valid and used <= preserved and
                    all(typed(apply(op, w)) in domain for op in used
                        for w in itertools.product(points, repeat=self.ops[op]['arity'])) and
                    all(typed(left(w, apply)) == typed(right(w, apply))
                        for w in itertools.product(points, repeat=count))):
                result.append(law)
        return result

    def tier(self, laws):
        return max((self.lawdata[x][1] for x in laws), default=0)


def table_on_blocks(table, labels, operation=False):
    """Return the induced table or None if a quotient fiber has unequal values."""
    n, arity = len(labels), table['arity']
    quotient = {}
    for w, value in zip(words(n, arity), table['table']):
        q = tuple(labels[i] for i in w)
        y = labels[value] if operation else value
        if q in quotient and typed(quotient[q]) != typed(y):
            return None
        quotient[q] = y
    return {'arity': arity, 'table': [quotient[w] for w in words(max(labels)+1, arity)]}


def context_signatures(observables, n):
    rows = [[] for _ in range(n)]
    for tab in observables:
        r = tab['arity']
        for hole in range(r):
            for others in words(n, r-1):
                for a, row in enumerate(rows):
                    w = others[:hole] + (a,) + others[hole:]
                    row.append(typed(tab['table'][offset(w, n)]))
    return [tuple(row) for row in rows]


def verify_quotient(model, tasks, row):
    ops, rels = model.signatures(tasks)
    labels = tuple(row['partition'])
    require(len(labels) == model.n and all(type(i) is int for i in labels)
            and labels == kernel(labels), 'invalid quotient labels')
    obs = [model.tasks[t] for t in tasks] + [model.rels[r] for r in sorted(rels)]
    op_tables = {op: model.ops[op] for op in ops}

    def admissible(p):
        return (all(table_on_blocks(t, p) is not None for t in obs) and
                all(table_on_blocks(t, p, True) is not None for t in op_tables.values()))

    require(admissible(labels), 'claimed quotient is not a sufficient congruence')
    for p in partitions(model.n):
        if admissible(p):
            # labels must descend to a function on every admissible quotient.
            require(len(set(zip(p, labels))) == len(set(p)), 'quotient is not greatest')
    obs_kernel = kernel(context_signatures(obs, model.n))
    trace = [list(obs_kernel)]
    current = obs_kernel
    while True:
        tests = [{'arity': t['arity'], 'table': [current[v] for v in t['table']]}
                 for t in op_tables.values()]
        finer = kernel(zip(current, context_signatures(tests, model.n)))
        if finer == current:
            break
        trace.append(list(finer))
        current = finer
    require(current == labels, 'context refinement disagrees with exhaustive maximality')
    expected = {'tasks': list(tasks), 'partition': list(labels), 'blocks': groups(labels),
        'operations': {op: table_on_blocks(t, labels, True) for op, t in op_tables.items()},
        'relations': {r: table_on_blocks(model.rels[r], labels) for r in rels},
        'tasks_on_quotient': {t: table_on_blocks(model.tasks[t], labels) for t in tasks},
        'refinement_trace': trace}
    same(row, expected, 'quotient')


def index_rows(rows, key):
    result = {}
    for row in sequence(rows):
        k = key(dictionary(row))
        require(k not in result, f'duplicate record for {k!r}')
        result[k] = row
    return result


def members(actual, expected, desc):
    require(set(identifiers(actual)) == set(expected), f'{desc}: incorrect members')


def metadata(row, expected, unordered):
    """Compare record fields, validating set-valued name arrays as sets."""
    require(row.keys() == expected.keys(), 'unexpected record fields')
    for k, v in expected.items():
        if k in unordered:
            members(row[k], v, k)
        else:
            same(row[k], v, k)


def preserved_symbols(model, name, mapping):
    _, points, ops, rels, _, _ = model.family[name]
    preserved_ops, preserved_rels = set(), set()
    for op, native in ops.items():
        table = model.ops[op]
        for w, v in zip(words(model.n, table['arity']), table['table']):
            inputs = tuple(points[mapping[i]] for i in w)
            if typed(native(inputs)) != typed(points[mapping[v]]):
                break
        else:
            preserved_ops.add(op)
    for rel, native in rels.items():
        table = model.rels[rel]
        for w, v in zip(words(model.n, table['arity']), table['table']):
            inputs = tuple(points[mapping[i]] for i in w)
            if boolean(native(inputs)) != v:
                break
        else:
            preserved_rels.add(rel)
    return preserved_ops, preserved_rels


def verify_candidates(model, result):
    rows = index_rows(result['candidates'], lambda row:string(row['id']))
    found = {}
    domains, counts = {}, {}
    for name, (dimension, points, ops, rels, cues, primitives) in model.family.items():
        domains[name] = [[show(v) for v in p] for p in points]
        counts[name] = 0
        for mapping in itertools.product(range(len(points)), repeat=model.n):
            labels = kernel(mapping)
            tasks = [t for t in model.tasks.values() if table_on_blocks(t, labels) is not None]
            if not tasks:
                continue
            pop, prel = preserved_symbols(model, name, mapping)
            if not set(cues) <= prel or not any(
                    set(t.get('required_operations', [])) <= pop and
                    set(t.get('required_relations', [])) <= prel for t in tasks):
                continue
            key = 'c' + str(len(found))
            require(key in rows, f'missing candidate {name} {mapping}')
            laws = model.report_laws(name, pop)
            record = {'id': key, 'family': name, 'map': list(mapping), 'kernel': list(labels),
                      'dimension': dimension, 'preserved_operations': sorted(pop),
                      'preserved_relations': sorted(prel), 'absorbed_laws': laws,
                      'absorbed_law_tier': model.tier(laws), 'cue_warrant': True}
            metadata(rows[key], record, {'preserved_operations', 'preserved_relations', 'absorbed_laws'})
            found[key] = record
            counts[name] += 1
    require(set(rows) == set(found), 'extra candidate')
    same(result['enumeration'], {'family_domains': domains, 'candidate_counts': counts,
                                'universe': 'finite_grid_all_task_sufficient_maps'}, 'enumeration')
    return found


def check_commutation(model, left, right, forward, reqops, reqrels):
    _, domain_a, ops_a, rels_a, _, _ = model.family[left['family']]
    _, domain_b, ops_b, rels_b, _, _ = model.family[right['family']]
    h = {domain_a[x]: domain_b[y] for x, y in forward.items()}
    for name in reqops:
        for xs in itertools.product(h, repeat=model.ops[name]['arity']):
            ys = tuple(h[x] for x in xs)
            require(typed(h[ops_a[name](xs)]) == typed(ops_b[name](ys)),
                    'correspondence does not commute with operation')
    for name in reqrels:
        for xs in itertools.product(h, repeat=model.rels[name]['arity']):
            ys = tuple(h[x] for x in xs)
            require(rels_a[name](xs) == rels_b[name](ys),
                    'correspondence does not preserve and reflect relation')


def verify_links(model, candidates, rows):
    indexed = index_rows(rows, lambda row:(string(row['left']), string(row['right'])))
    reqops, reqrels = model.signatures(model.tasks)
    accepted = {}
    if model.linked:
        eligible = [c for c in candidates.values() if reqops <= set(c['preserved_operations'])
                    and reqrels <= set(c['preserved_relations'])]
        for a, b in itertools.permutations(eligible, 2):
            if a['kernel'] != b['kernel']:
                continue
            pair = a['id'], b['id']
            require(pair in indexed, 'missing linked correspondence')
            row = indexed[pair]
            lid = string(row['id'])
            require(lid not in accepted and lid not in candidates, 'duplicate view id')
            ab = dict(zip(a['map'], b['map']))
            ba = dict(zip(b['map'], a['map']))
            require(all(ba[y] == x for x, y in ab.items()) and all(ab[x] == y for y, x in ba.items()),
                    'link fails inverse correspondence')
            check_commutation(model, a, b, ab, reqops, reqrels)
            laws = set(a['absorbed_laws']) & set(b['absorbed_laws'])
            data = {'id': lid, 'left': pair[0], 'right': pair[1], 'kernel': a['kernel'],
                    'forward': [list(p) for p in sorted(ab.items())],
                    'backward': [list(p) for p in sorted(ba.items())],
                    'dimension': a['dimension']+b['dimension'], 'absorbed_laws': sorted(laws),
                    'absorbed_law_tier': model.tier(laws), 'cue_warrant': True}
            metadata(row, data, {'absorbed_laws'})
            accepted[lid] = data
    require(len(indexed) == len(accepted), 'extraneous linked correspondence')
    require(set(accepted) == {f'l{i}' for i in range(len(accepted))}, 'invalid linked-view ids')
    return accepted


def factors(keys, values):
    observed = {}
    for key, value in zip(keys, values):
        if observed.setdefault(key, value) != value:
            return False
    return True


def masks(values):
    cells = {}
    for i, y in enumerate(values):
        cells[y] = cells.get(y, 0) | (1 << i)
    return list(cells.values())


def check_pair(witness, keys, values, name):
    if factors(keys, values):
        same(witness, None, name)
        return True
    require(type(witness) is list and len(witness) == 2, f'{name}: missing witness')
    a, b = map(natural, witness)
    require(a < len(values) and b < len(values) and keys[a] == keys[b] and values[a] != values[b],
            f'{name}: invalid collision witness')
    return False


def instruments(model, views, task, profile):
    """Build the two priced action lists from the native functions on each image."""
    weights, enabled, obsmap, switch, setup, budget = model.profile[profile]
    worlds = words(model.n, task['arity'])
    actions = [[], []]
    observations = [[] for _ in worlds]
    primitive_outputs = [[] for _ in worlds]
    for view, c in enumerate(views):
        fname = c['family']
        dim, domain, ops, rels, cues, primitives = model.family[fname]
        embedded = [domain[i] for i in c['map']]
        visible = [typed(obsmap[fname]((p,))) for p in embedded]
        for row, w in zip(observations, worlds):
            row.append(tuple(visible[i] for i in w))
        observation_keys = [tuple(visible[i] for i in w) for w in worlds]
        for pi, (pname, k, read, resources) in enumerate(primitives):
            if pname not in enabled:
                continue
            costs = [sum((u*w.get(k, Fraction(0)) for k, u in resources.items()), Fraction(0))
                     for w in weights]
            for args in itertools.product(range(task['arity']), repeat=k):
                output = [typed(read(tuple(embedded[w[i]] for i in args))) for w in worlds]
                if not factors(observation_keys, output):
                    continue
                for row, value in zip(primitive_outputs, output):
                    row.append(value)
                action_id = f'v{view}:p{pi}:' + ','.join(map(str, args))
                blocks = masks(output)
                for dest, cost in zip(actions, costs):
                    dest.append({'id': action_id, 'view': view, 'cost': show(cost), 'blocks': blocks})
    return actions, list(map(tuple, observations)), list(map(tuple, primitive_outputs))


def verify_cost(cert, actions, outcomes, switch, overhead):
    """Reconstruct all reachable states, then prove each Bellman entry bottom-up."""
    full = (1 << len(outcomes))-1
    same(cert['root_mask'], full, 'root mask')
    same(cert['root_view'], 0, 'root view')
    same(cert['overhead'], show(overhead), 'overhead')
    require(cert.keys() == {'actions', 'root_mask', 'root_view', 'overhead', 'states'},
            'unexpected certificate fields')
    reported = index_rows(cert['actions'], lambda a:string(a['id']))
    require(set(reported) == {a['id'] for a in actions}, 'incorrect action set')
    available = []
    for a in actions:
        same(reported[a['id']], a, 'primitive action')
        available.append((a['id'], a['view'], rational(a['cost']), a['blocks']))
    terminal_cells = masks(outcomes)
    graph = {}
    pending = [(full, 0)]
    while pending:
        region, v = pending.pop()
        if (region, v) in graph:
            continue
        if any(region & cell == region for cell in terminal_cells):
            graph[region, v] = None
            continue
        options = []
        for aid, target, cost, blocks in available:
            children = [(region & block, target) for block in blocks if region & block]
            if len(children) < 2:
                continue
            options.append((aid, cost + (switch if target != v else 0), children))
            pending.extend(children)
        graph[region, v] = options
    states = index_rows(cert['states'], lambda row:(natural(row['mask']), natural(row['view'])))
    require(states.keys() == graph.keys(), 'incomplete or spurious certificate states')
    values = {}
    for key in sorted(graph, key=lambda k:k[0].bit_count()):
        options = graph[key]
        scores = {}
        if options is None:
            value = Fraction(0)
        else:
            for aid, fee, children in options:
                future = [values[child] for child in children]
                if None not in future:
                    scores[aid] = fee + max(future)
            value = min(scores.values(), default=None)
        row = states[key]
        require(set(row) == {'mask', 'view', 'cost', 'choice'}, 'unexpected state fields')
        same(row['cost'], show(value), 'Bellman value')
        if not scores:
            same(row['choice'], None, 'terminal or unsolvable policy')
        else:
            choice = string(row['choice'])
            require(choice in scores and scores[choice] == value, 'nonoptimal Bellman choice')
        values[key] = value
    value = values[full, 0]
    return None if value is None else value + overhead


def verify_evaluation(model, record, views, task_name, profile, row):
    task = model.tasks[task_name]
    weights, enabled, obsmap, switch, setup, budget = model.profile[profile]
    worlds = words(model.n, task['arity'])
    outcomes = list(map(typed, task['table']))
    kind = 'single' if len(views) == 1 else 'linked'
    geometric = [tuple(tuple(v['map'][i] for i in w) for v in views) for w in worlds]
    task_sound = factors(geometric, outcomes)
    operations, relations = model.signatures([task_name])
    op_sound = all(operations <= set(v['preserved_operations']) and
                   relations <= set(v['preserved_relations']) for v in views)
    actions, observed, paid = instruments(model, views, task, profile)
    obs_ok = check_pair(row['observation_witness'], observed, outcomes, 'observation witness')
    prim_ok = check_pair(row['primitive_witness'], paid, outcomes, 'primitive witness')
    overhead = setup if kind == 'linked' else Fraction(0)
    costs = [verify_cost(row[cert], aa, outcomes, switch, overhead)
             for cert, aa in zip(['certificate_P', 'certificate_seq'], actions)]
    require((costs[0] is not None) == prim_ok, 'primitive sufficiency disagrees with read cost')
    ok = task_sound and op_sound and obs_ok and prim_ok
    under_budget = ok and costs[0] is not None and (budget is None or costs[0] <= budget)
    fields = {'id': record['id'], 'kind': kind, 'task': task_name, 'profile': profile,
              'task_soundness': task_sound, 'operational_soundness': op_sound, 'cue_warrant': True,
              'kernel_adequacy': obs_ok, 'primitive_adequacy': prim_ok, 'C_P': show(costs[0]),
              'C_seq': show(costs[1]), 'dimension': record['dimension'],
              'absorbed_laws': record['absorbed_laws'], 'absorbed_law_tier': record['absorbed_law_tier'],
              'within_budget': under_budget}
    payload = {k: v for k, v in row.items() if k not in {
        'observation_witness', 'primitive_witness', 'certificate_P', 'certificate_seq'}}
    metadata(payload, fields, {'absorbed_laws'})
    return {'row': fields, 'cost': costs[0], 'sound': ok, 'within': under_budget,
            'observed': observed, 'paid': paid, 'outcomes': outcomes}


def dominates(a, b):
    x, y = a['row'], b['row']
    va = a['cost'], x['dimension'], -x['absorbed_law_tier']
    vb = b['cost'], y['dimension'], -y['absorbed_law_tier']
    return all(i <= j for i, j in zip(va, vb)) and va != vb


def frontier(keys, evaluations):
    viable = [k for k in keys if evaluations[k]['sound'] and evaluations[k]['cost'] is not None]
    return {a for a in viable if not any(dominates(evaluations[b], evaluations[a]) for b in viable)}


def verify_frontiers(model, singles, evaluations, rows):
    indexed = index_rows(rows, lambda r:(string(r['task']), string(r['profile'])))
    require(indexed.keys() == evaluations.keys(), 'missing or extraneous task frontiers')
    single_fronts = {}
    for pair, ev in evaluations.items():
        within = [key for key, v in ev.items() if v['within']]
        single_fronts[pair] = frontier(singles, ev)
        expected = {'task': pair[0], 'profile': pair[1], 'members': frontier(ev, ev),
                    'single_members': single_fronts[pair], 'budget_members': frontier(within, ev),
                    'single_budget_members': frontier(set(singles).intersection(within), ev)}
        metadata(indexed[pair], expected, {'members', 'single_members', 'budget_members', 'single_budget_members'})
    return single_fronts


def verify_briefs(model, singles, links, evaluations, rows):
    indexed = index_rows(rows, lambda r:string(r['profile']))
    require(indexed.keys() == model.profiles.keys(), 'wrong brief profile set')
    for prof, row in indexed.items():
        require(set(row) == {'profile', 'tasks', 'scores', 'frontier', 'linked_strictly_better_than_all_singles'},
                'unexpected brief fields')
        same(row['tasks'], list(model.tasks), 'brief tasks')
        scores = index_rows(row['scores'], lambda r:string(r['id']))
        records = singles | links
        require(scores.keys() == records.keys(), 'wrong brief score set')
        feasible = {}
        for carrier in records:
            values = [evaluations[t, prof][carrier] for t in model.tasks]
            costs = [e['cost'] for e in values]
            sound = all(e['sound'] for e in values)
            worst = max(costs) if sound and None not in costs else None
            same(scores[carrier], {'id': carrier, 'kind': 'single' if carrier in singles else 'linked',
                                  'sound': sound, 'cue_warrant': True, 'worst_cost': show(worst)},
                 'brief score')
            if sound and worst is not None:
                feasible[carrier] = worst
        best = min(feasible.values(), default=None)
        members(row['frontier'], [k for k, c in feasible.items() if c == best], 'brief frontier')
        baseline = min((v for k, v in feasible.items() if k in singles), default=None)
        improving = {k: v for k, v in feasible.items() if k in links and
                     (baseline is None or v < baseline)}
        claimed = index_rows(row['linked_strictly_better_than_all_singles'], lambda r:string(r['id']))
        require(claimed.keys() == improving.keys(), 'incorrect all-single dominance')
        for k, price in improving.items():
            same(claimed[k], {'id': k, 'single_lower_bound': show(baseline), 'linked_cost': show(price)},
                 'all-single dominance bound')
            # Verify the literal reported soundness/warrant/cost product order,
            # including invalid singles whose effective brief cost is infinity.
            for single in singles:
                score = scores[single]
                require(score['worst_cost'] is None or price < rational(score['worst_cost']),
                        'linked result does not strictly improve every single-view brief')


def verify_comparisons(model, singles, evaluations, fronts, data):
    require(set(data) == {'task_shifts', 'modality_flips', 'no_single_winner'}, 'unexpected comparison fields')
    shifts = index_rows(data['task_shifts'], lambda r:(r['profile'], r['from_task'], r['to_task']))
    expected_shifts = {(p, t, u) for p in model.profiles for t, u in itertools.combinations(model.tasks, 2)}
    require(shifts.keys() == expected_shifts, 'incomplete or spurious task shifts')
    for (p, t, u), row in shifts.items():
        left, right = fronts[t, p], fronts[u, p]
        metadata(row, {'profile': p, 'from_task': t, 'to_task': u, 'from_frontier': left,
                      'to_frontier': right, 'common': left & right}, {'from_frontier', 'to_frontier', 'common'})

    no_winner = index_rows(data['no_single_winner'], lambda r:string(r['profile']))
    require(no_winner.keys() == model.profiles.keys(), 'wrong lower bound profiles')
    for p, row in no_winner.items():
        require(set(row) == {'profile', 'tasks', 'minimum_costs', 'minimizers', 'common'},
                'unexpected no-single-winner fields')
        same(row['tasks'], list(model.tasks), 'no-single-winner tasks')
        minima, sets = [], []
        for t in model.tasks:
            ev = evaluations[t, p]
            prices = {k: ev[k]['cost'] for k in singles if ev[k]['sound'] and ev[k]['cost'] is not None}
            best = min(prices.values(), default=None)
            minima.append(show(best))
            sets.append({k for k, v in prices.items() if v == best})
        same(row['minimum_costs'], minima, 'single cost lower bounds')
        require(len(sequence(row['minimizers'])) == len(sets), 'wrong number of minimizer sets')
        for observed, expected in zip(row['minimizers'], sets):
            members(observed, expected, 'minimizers')
        members(row['common'], set.intersection(*sets), 'simultaneous minimizers')

    flips = index_rows(data['modality_flips'], lambda r:(r['task'], r['profile_a'], r['profile_b'], r['a'], r['b']))
    count = 0
    for t in model.tasks:
        for p, q in itertools.combinations(model.profiles, 2):
            ep, eq = evaluations[t, p], evaluations[t, q]
            possible = [k for k in singles if ep[k]['sound'] and eq[k]['sound']]
            for a, b in itertools.permutations(possible, 2):
                if dominates(ep[a], ep[b]) and dominates(eq[b], eq[a]):
                    key = t, p, q, a, b
                    require(key in flips, 'missing strict modality reversal')
                    expected = {'task': t, 'profile_a': p, 'profile_b': q, 'a': a, 'b': b,
                                'costs': [show(e[k]['cost']) for e, k in [(ep, a), (ep, b), (eq, a), (eq, b)]]}
                    same(flips[key], expected, 'modality flip')
                    count += 1
    require(len(flips) == count, 'extraneous modality reversal')


def verify_obstructions(model, singles, evaluations, rows):
    indexed = index_rows(rows, lambda r:(string(r['task']), string(r['profile'])))
    empty = set(model.family) - {c['family'] for c in singles.values()}
    count = 0
    for key, ev in evaluations.items():
        if any(ev[c]['within'] for c in singles):
            continue
        count += 1
        require(key in indexed, 'missing single-view obstruction')
        row = indexed[key]
        require(set(row) == {'task', 'profile', 'budget', 'empty_families', 'coverage'},
                'unexpected obstruction fields')
        same(row['budget'], show(model.profile[key[1]][-1]), 'obstruction budget')
        members(row['empty_families'], empty, 'obstruction empty families')
        coverage = index_rows(row['coverage'], lambda r:string(r['id']))
        require(coverage.keys() == singles.keys(), 'incomplete obstruction coverage')
        for c, reason_row in coverage.items():
            require(set(reason_row) == {'id', 'reason', 'witness', 'lower_bound'}, 'unexpected coverage fields')
            e = ev[c]
            flags = e['row']
            reason = 'budget'
            for field, label in [('operational_soundness', 'operation'), ('task_soundness', 'task'),
                                ('kernel_adequacy', 'observation_kernel'), ('primitive_adequacy', 'primitive_kernel')]:
                if not flags[field]:
                    reason = label
                    break
            same(reason_row['reason'], reason, 'obstruction reason')
            same(reason_row['lower_bound'], show(e['cost']), 'obstruction bound')
            if reason in ('observation_kernel', 'primitive_kernel'):
                keys = e['observed'] if reason == 'observation_kernel' else e['paid']
                check_pair(reason_row['witness'], keys, e['outcomes'], 'obstruction pair')
            else:
                same(reason_row['witness'], None, 'non-kernel obstruction witness')
    require(count == len(indexed), 'extraneous single-view obstruction')


def _verify(spec, result):
    model = Model(spec)
    no_floats(result)
    sections = {'schema_version', 'subject_size', 'quotients', 'candidates', 'links', 'evaluations',
                'frontiers', 'briefs', 'comparisons', 'obstructions', 'enumeration'}
    require(set(result) == sections, 'missing or unexpected result sections')
    same(result['schema_version'], 1, 'result version')
    same(result['subject_size'], model.n, 'subject size')
    briefs = {(t,) for t in model.tasks} | {tuple(model.tasks)}
    quotients = index_rows(result['quotients'], lambda r:tuple(identifiers(r['tasks'])))
    require(briefs == quotients.keys(), 'wrong quotient briefs')
    for b, q in quotients.items():
        verify_quotient(model, b, q)
    singles = verify_candidates(model, result)
    links = verify_links(model, singles, result['links'])
    rows = index_rows(result['evaluations'], lambda r:(string(r['task']), string(r['profile']), string(r['id'])))
    records = singles | links
    required = set(itertools.product(model.tasks, model.profiles, records))
    require(required == rows.keys(), 'missing or extraneous evaluation')
    evaluations = {}
    for t, p in itertools.product(model.tasks, model.profiles):
        by_id = {}
        for carrier, record in records.items():
            views = [record] if carrier in singles else [singles[record['left']], singles[record['right']]]
            by_id[carrier] = verify_evaluation(model, record, views, t, p, rows[t, p, carrier])
        evaluations[t, p] = by_id
    fronts = verify_frontiers(model, singles, evaluations, result['frontiers'])
    verify_briefs(model, singles, links, evaluations, result['briefs'])
    verify_comparisons(model, singles, evaluations, fronts, result['comparisons'])
    verify_obstructions(model, singles, evaluations, result['obstructions'])
    return {'verified': True, 'quotients': len(quotients), 'candidates': len(singles), 'links': len(links),
            'evaluations': len(rows), 'obstructions': len(result['obstructions'])}


def verify(spec, result):
    """Validate two decoded JSON documents. Raise ValueError on an invalid claim."""
    try:
        return _verify(dictionary(spec), dictionary(result))
    except (KeyError, IndexError, TypeError, ZeroDivisionError, AttributeError) as exc:
        raise ValueError(f'malformed input or result: {exc}') from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    parser.add_argument('result')
    args = parser.parse_args()
    try:
        with open(args.input, encoding='utf-8') as f:
            spec = json.load(f)
        with open(args.result, encoding='utf-8') as f:
            result = json.load(f)
        verdict = verify(spec, result)
    except (ValueError, OSError) as exc:
        print(f'INVALID: {exc}', file=sys.stderr)
        return 1
    print('VERIFIED', json.dumps(verdict, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
