"""Exact recognition and minimum chain-product synthesis for finite lattices.

The algorithm examines operation tables, never identifiers.  Its only search is
over table entries and a bipartite matching on join-irreducibles.
"""

from itertools import combinations, product


def _semilattice(t, n):
    for a in range(n):
        if t[a * n + a] != a:
            return False
        for b in range(a):
            if t[a * n + b] != t[b * n + a]:
                return False
    for a in range(n):
        an = a * n
        for b in range(n):
            bn = b * n
            abn = t[an + b] * n
            for c in range(n):
                if t[abn + c] != t[an + t[bn + c]]:
                    return False
    return True


def _lattice_pairs(spec):
    n = len(spec['elements'])
    eligible = [o for o in spec['operations']
                if o['arity'] == 2 and _semilattice(o['table'], n)]
    for meet, join in combinations(eligible, 2):
        m, j = meet['table'], join['table']
        if all(m[a * n + j[a * n + b]] == a and
               j[a * n + m[a * n + b]] == a
               for a in range(n) for b in range(n)):
            yield meet, join


def _distributive(m, j, n):
    for a, b, c in product(range(n), repeat=3):
        if m[a * n + j[b * n + c]] != j[m[a * n + b] * n + m[a * n + c]]:
            return False
    return True


def _forbidden(m, j, n, meet_symbol, join_symbol):
    common = {'family': 'chain_lattice', 'meet_symbol': meet_symbol,
              'join_symbol': join_symbol}
    for a, b, c in combinations(range(n), 3):
        lo, hi = m[a * n + b], j[a * n + b]
        if (m[a * n + c] == lo == m[b * n + c] and
                j[a * n + c] == hi == j[b * n + c] and
                len({lo, a, b, c, hi}) == 5):
            return dict(common, kind='M3', elements=[lo, a, b, c, hi])
    for a, b, c in product(range(n), repeat=3):
        if a == b or m[a * n + b] != a:
            continue
        lo, hi = m[a * n + c], j[a * n + c]
        if (m[b * n + c] == lo and j[b * n + c] == hi and
                len({lo, a, b, c, hi}) == 5):
            return dict(common, kind='N5', elements=[lo, a, b, c, hi])
    raise ArithmeticError('Nondistributive lattice lacks its M3/N5 witness')


def _irreducibles(m, n):
    le = [[m[a * n + b] == a for b in range(n)] for a in range(n)]
    zero = next(a for a in range(n) if all(le[a]))
    js = []
    for a in range(n):
        if a == zero:
            continue
        lowers = [b for b in range(n) if b != a and le[b][a]]
        covers = [b for b in lowers if not any(b != c and le[b][c] for c in lowers)]
        if len(covers) == 1:
            js.append(a)
    return le, js


def _chain_partition(js, le):
    adjacency = {a: [b for b in js if a != b and le[a][b]] for a in js}
    match_right = {}
    def augment(a, seen):
        for b in adjacency[a]:
            if b in seen:
                continue
            seen.add(b)
            if b not in match_right or augment(match_right[b], seen):
                match_right[b] = a
                return True
        return False
    for a in js:
        augment(a, set())
    successor = {a: b for b, a in match_right.items()}
    chains = []
    for a in js:
        if a in match_right:
            continue
        chain = [a]
        while chain[-1] in successor:
            chain.append(successor[chain[-1]])
        chains.append(chain)
    reached_left = {a for a in js if a not in successor}
    reached_right = set()
    stack = list(reached_left)
    while stack:
        a = stack.pop()
        for b in adjacency[a]:
            if successor.get(a) == b or b in reached_right:
                continue
            reached_right.add(b)
            if b in match_right and match_right[b] not in reached_left:
                reached_left.add(match_right[b])
                stack.append(match_right[b])
    antichain = [a for a in js if a in reached_left and a not in reached_right]
    if len(antichain) != len(chains):
        raise ArithmeticError('Matching did not produce a Dilworth certificate')
    return chains, sorted([[a, b] for a, b in successor.items()]), antichain


def _native_operations(spec, meet, join, coordinates):
    n = len(coordinates)
    result = []
    for op in spec['operations']:
        arity, table = op['arity'], op['table']
        native = {'symbol': op['symbol'], 'arity': arity}
        if arity == 2 and table == meet['table']:
            native['kind'] = 'min'
        elif arity == 2 and table == join['table']:
            native['kind'] = 'max'
        elif all(a == table[0] for a in table):
            native.update(kind='const', value=coordinates[table[0]][:])
        else:
            for index in range(arity):
                if all(value == args[index] for args, value in
                       zip(product(range(n), repeat=arity), table)):
                    native.update(kind='arg', index=index)
                    break
            else:
                return None, op['symbol']
        result.append(native)
    return result, None


def _native_relations(spec, le):
    n = len(le)
    result = []
    for rel in spec['relations']:
        table, arity = rel['table'], rel['arity']
        native = {'symbol': rel['symbol'], 'arity': arity}
        if not any(table):
            native['kind'] = 'false'
        elif all(table):
            native['kind'] = 'truth'
        elif arity == 2 and table == [int(a == b) for a in range(n) for b in range(n)]:
            native['kind'] = 'eq'
        elif arity == 2 and table == [int(le[a][b]) for a in range(n) for b in range(n)]:
            native['kind'] = 'le'
        elif arity == 2 and table == [int(le[b][a]) for a in range(n) for b in range(n)]:
            native['kind'] = 'ge'
        else:
            return None, rel['symbol']
        result.append(native)
    return result, None


def _laws_hold(spec, operations, lengths):
    ops = {o['symbol']: o for o in operations}
    def evaluate(term, values, coordinate, threshold):
        if term[0] == 'v':
            return values[term[1]]
        op = ops[term[1]]
        if op['kind'] == 'const':
            return int(op['value'][coordinate] >= threshold)
        args = [evaluate(t, values, coordinate, threshold) for t in term[2:]]
        if op['kind'] == 'arg':
            return args[op['index']]
        if op['kind'] == 'min':
            return min(args)
        return max(args)
    for index, equation in enumerate(spec['equations']):
        for coordinate, length in enumerate(lengths):
            for threshold in range(1, length):
                for values in product((0, 1), repeat=equation['variables']):
                    if evaluate(equation['left'], values, coordinate, threshold) != evaluate(
                            equation['right'], values, coordinate, threshold):
                        return False, index
    return True, None


def discover(spec):
    """Return certified candidates, lattice obstructions, and scoped diagnostics."""
    n = len(spec['elements'])
    report = {'summary': {'recognized': False, 'lattices': []},
              'candidates': [], 'obstructions': [], 'notes': []}
    for meet, join in _lattice_pairs(spec):
        report['summary']['recognized'] = True
        m, j = meet['table'], join['table']
        le, js = _irreducibles(m, n)
        distributive = _distributive(m, j, n)
        summary = {'meet_symbol': meet['symbol'], 'join_symbol': join['symbol'],
                   'distributive': distributive, 'join_irreducibles': js}
        report['summary']['lattices'].append(summary)
        if not distributive:
            report['obstructions'].append(_forbidden(m, j, n, meet['symbol'], join['symbol']))
            continue
        chains, matching, antichain = _chain_partition(js, le)
        d = len(chains)
        lengths = [len(c) + 1 for c in chains]
        coordinates = [[sum(le[a][x] for a in c) for c in chains] for x in range(n)]
        summary['minimum_dimension'] = d
        operations, failure = _native_operations(spec, meet, join, coordinates)
        if failure is not None:
            report['notes'].append({'status': 'unsupported_operation', 'symbol': failure,
                                    'meet_symbol': meet['symbol'], 'join_symbol': join['symbol']})
            continue
        relations, failure = _native_relations(spec, le)
        if failure is not None:
            report['notes'].append({'status': 'unsupported_relation', 'symbol': failure,
                                    'meet_symbol': meet['symbol'], 'join_symbol': join['symbol']})
            continue
        valid, failure = _laws_hold(spec, operations, lengths)
        if not valid:
            report['notes'].append({'status': 'ambient_equation_failure', 'equation': failure})
            continue
        if not 0 < d < n:
            report['notes'].append({'status': 'no_strict_compression', 'dimension': d})
            continue
        report['candidates'].append({
            'family': 'chain_lattice', 'domain': {'kind': 'chain_product', 'lengths': lengths},
            'dimension': d, 'coordinates': coordinates, 'operations': operations,
            'relations': relations, 'absorbed': list(range(len(spec['equations']))),
            'proof': {'meet_symbol': meet['symbol'], 'join_symbol': join['symbol'],
                      'join_irreducibles': js, 'chains': chains, 'matching': matching,
                      'antichain': antichain, 'minimal_dimension': d},
        })
    return report
