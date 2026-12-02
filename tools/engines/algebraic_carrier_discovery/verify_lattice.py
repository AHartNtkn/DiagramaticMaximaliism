"""Independent mathematical checker for the chain-lattice discovery report.

The checker imports no discovery code.  It uses the join definition of
irreducibility and bit-parallel Boolean threshold semantics for target laws.
"""

from itertools import combinations, product


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _is_lattice(m, j, n):
    for a in range(n):
        if m[a * n + a] != a or j[a * n + a] != a:
            return False
        for b in range(n):
            if m[a * n + b] != m[b * n + a] or j[a * n + b] != j[b * n + a]:
                return False
            if m[a * n + j[a * n + b]] != a or j[a * n + m[a * n + b]] != a:
                return False
            for c in range(n):
                if m[m[a * n + b] * n + c] != m[a * n + m[b * n + c]]:
                    return False
                if j[j[a * n + b] * n + c] != j[a * n + j[b * n + c]]:
                    return False
    return True


def _distributive(m, j, n):
    return all(m[a * n + j[b * n + c]] == j[m[a * n + b] * n + m[a * n + c]]
               for a, b, c in product(range(n), repeat=3))


def _join_irreducibles(m, j, n):
    zero = next(a for a in range(n) if all(m[a * n + b] == a for b in range(n)))
    return [c for c in range(n) if c != zero and all(
        a == c or b == c or j[a * n + b] != c
        for a in range(n) for b in range(n))]


def _width(js, m, n):
    """Maximum matching by breadth-first augmenting paths."""
    left, right = {}, {}
    while True:
        queue = [(a, []) for a in js if a not in left]
        reached_left = {a for a, _ in queue}
        reached_right = set()
        path = None
        offset = 0
        while offset < len(queue) and path is None:
            a, prefix = queue[offset]
            offset += 1
            for b in js:
                if a == b or m[a * n + b] != a or left.get(a) == b or b in reached_right:
                    continue
                reached_right.add(b)
                step = prefix + [(a, b)]
                if b not in right:
                    path = step
                    break
                previous = right[b]
                if previous not in reached_left:
                    reached_left.add(previous)
                    queue.append((previous, step))
        if path is None:
            return len(js) - len(left)
        for a, b in path:
            left[a], right[b] = b, a


def _tables(spec, meet_symbol, join_symbol):
    ops = {o['symbol']: o for o in spec['operations']}
    _require(meet_symbol in ops and join_symbol in ops, 'Unknown lattice operation')
    _require(ops[meet_symbol]['arity'] == 2 and ops[join_symbol]['arity'] == 2,
             'Lattice operations must be binary')
    m, j = ops[meet_symbol]['table'], ops[join_symbol]['table']
    _require(_is_lattice(m, j, len(spec['elements'])), 'Claimed lattice operations violate lattice laws')
    return m, j


def _native_value(op, args):
    kind = op['kind']
    if kind == 'const':
        return op['value']
    if kind == 'arg':
        return args[op['index']]
    if kind == 'min':
        return [min(a, b) for a, b in zip(args[0], args[1])]
    if kind == 'max':
        return [max(a, b) for a, b in zip(args[0], args[1])]
    raise ValueError('Unknown native lattice operation')


def _operation_semantics(spec, candidate):
    n, d = len(spec['elements']), candidate['dimension']
    lengths, points = candidate['domain']['lengths'], candidate['coordinates']
    native = candidate['operations']
    _require(len(native) == len(spec['operations']), 'Missing native operation')
    for source, op in zip(spec['operations'], native):
        _require((op['symbol'], op['arity']) == (source['symbol'], source['arity']),
                 'Native operation signature mismatch')
        kind, arity = op['kind'], op['arity']
        if kind in ('min', 'max'):
            _require(arity == 2, 'Min/max must be binary')
        elif kind == 'arg':
            _require(type(op['index']) is int and 0 <= op['index'] < arity,
                     'Invalid projection operation')
        elif kind == 'const':
            value = op['value']
            _require(isinstance(value, list) and len(value) == d and all(
                type(a) is int and 0 <= a < length for a, length in zip(value, lengths)),
                'Constant is outside the declared chain product')
        else:
            raise ValueError('Unknown native operation kind')
        for args, output in zip(product(range(n), repeat=arity), source['table']):
            computed = _native_value(op, [points[a] for a in args])
            _require(computed == points[output], 'Native operation does not reproduce source table')


def _relation_semantics(spec, candidate):
    n, points = len(spec['elements']), candidate['coordinates']
    native = candidate['relations']
    _require(len(native) == len(spec['relations']), 'Missing native relation')
    for source, rel in zip(spec['relations'], native):
        _require((rel['symbol'], rel['arity']) == (source['symbol'], source['arity']),
                 'Native relation signature mismatch')
        kind = rel['kind']
        _require(kind in ('truth', 'false', 'eq', 'le', 'ge'), 'Unknown native relation kind')
        _require(kind in ('truth', 'false') or rel['arity'] == 2,
                 'Comparison relation must be binary')
        for args, value in zip(product(range(n), repeat=source['arity']), source['table']):
            if kind == 'truth':
                actual = True
            elif kind == 'false':
                actual = False
            elif kind == 'eq':
                actual = points[args[0]] == points[args[1]]
            elif kind == 'le':
                actual = all(a <= b for a, b in zip(points[args[0]], points[args[1]]))
            else:
                actual = all(a >= b for a, b in zip(points[args[0]], points[args[1]]))
            _require(actual == bool(value), 'Native relation does not reflect source table')


def _full_domain_equations(spec, candidate):
    operations = {o['symbol']: o for o in candidate['operations']}
    _require(candidate['absorbed'] == list(range(len(spec['equations']))),
             'The absorbed equation list is not complete')
    for equation in spec['equations']:
        variables = equation['variables']
        _require(type(variables) is int and 1 <= variables <= 4, 'Unsupported law variable count')
        assignments = 1 << variables
        all_bits = (1 << assignments) - 1
        masks = [sum(1 << row for row in range(assignments) if row & (1 << variable))
                 for variable in range(variables)]
        def evaluate(term, coordinate, threshold):
            if term[0] == 'v':
                return masks[term[1]]
            op = operations[term[1]]
            if op['kind'] == 'const':
                return all_bits if op['value'][coordinate] >= threshold else 0
            args = [evaluate(t, coordinate, threshold) for t in term[2:]]
            if op['kind'] == 'arg':
                return args[op['index']]
            if op['kind'] == 'min':
                return args[0] & args[1]
            return args[0] | args[1]
        for coordinate, length in enumerate(candidate['domain']['lengths']):
            for threshold in range(1, length):
                _require(evaluate(equation['left'], coordinate, threshold) == evaluate(
                    equation['right'], coordinate, threshold),
                    'Equation fails on the full declared chain product')


def verify_candidate(spec, candidate):
    """Check a single candidate; also used by the top-level independent checker."""
    n = len(spec['elements'])
    _require(candidate['family'] == 'chain_lattice', 'Incorrect candidate family')
    _require(candidate['domain']['kind'] == 'chain_product', 'Incorrect lattice ambient domain')
    d, points, proof = candidate['dimension'], candidate['coordinates'], candidate['proof']
    _require(type(d) is int and 0 < d < n, 'No strict scalar-port compression')
    lengths = candidate['domain']['lengths']
    _require(len(lengths) == d and all(type(a) is int and a >= 2 for a in lengths),
             'Invalid chain lengths')
    _require(len(points) == n and all(isinstance(p, list) and len(p) == d and all(
        type(a) is int and 0 <= a < length for a, length in zip(p, lengths)) for p in points),
        'Coordinates are outside the declared product')
    _require(len({tuple(p) for p in points}) == n, 'Coordinates are not faithful')
    m, j = _tables(spec, proof['meet_symbol'], proof['join_symbol'])
    _require(_distributive(m, j, n), 'A nondistributive lattice cannot embed into a chain product')
    js = _join_irreducibles(m, j, n)
    _require(proof['join_irreducibles'] == js, 'Incorrect join-irreducible set')
    chains = proof['chains']
    _require(len(chains) == d and sorted(a for c in chains for a in c) == sorted(js),
             'Chains do not partition the join-irreducibles')
    _require(all(c and all(a != b and m[a * n + b] == a for a, b in zip(c, c[1:]))
                 for c in chains), 'A claimed chain is not strictly increasing')
    _require(lengths == [len(c) + 1 for c in chains], 'Chain lengths mismatch certificate')
    edges = sorted([[a, b] for c in chains for a, b in zip(c, c[1:])])
    _require(sorted(proof['matching']) == edges, 'Matching does not induce the supplied chains')
    antichain = proof['antichain']
    _require(len(antichain) == d and len(set(antichain)) == d and
             all(a in js for a in antichain), 'Invalid dimension lower-bound antichain')
    _require(all(m[a * n + b] not in (a, b) for a, b in combinations(antichain, 2)),
             'Dimension lower-bound set is not an antichain')
    _require(proof['minimal_dimension'] == d, 'Incorrect minimum dimension claim')
    expected = [[sum(m[a * n + x] == a for a in c) for c in chains] for x in range(n)]
    _require(points == expected, 'Coordinates do not satisfy the Birkhoff chain formula')
    _operation_semantics(spec, candidate)
    _relation_semantics(spec, candidate)
    _full_domain_equations(spec, candidate)
    return True


def verify_obstruction(spec, obstruction):
    n = len(spec['elements'])
    _require(obstruction['family'] == 'chain_lattice' and obstruction['kind'] in ('M3', 'N5'),
             'Unknown lattice obstruction')
    m, j = _tables(spec, obstruction['meet_symbol'], obstruction['join_symbol'])
    points = obstruction['elements']
    _require(len(points) == 5 and len(set(points)) == 5 and
             all(type(a) is int and 0 <= a < n for a in points), 'Invalid five-element witness')
    def le(a, b):
        return a == b or a == 0 or b == 4 or (
            obstruction['kind'] == 'N5' and a == 1 and b == 2)
    for a, b in product(range(5), repeat=2):
        lowers = [c for c in range(5) if le(c, a) and le(c, b)]
        uppers = [c for c in range(5) if le(a, c) and le(b, c)]
        lower = next(c for c in lowers if all(le(k, c) for k in lowers))
        upper = next(c for c in uppers if all(le(c, k) for k in uppers))
        _require(m[points[a] * n + points[b]] == points[lower] and
                 j[points[a] * n + points[b]] == points[upper],
                 'Five-element witness is not the stated closed sublattice')
    return True


def verify(spec, report):
    n = len(spec['elements'])
    summary = report['summary']
    _require(summary['recognized'] == bool(summary['lattices']), 'Lattice summary disagrees with records')
    for record in summary['lattices']:
        m, j = _tables(spec, record['meet_symbol'], record['join_symbol'])
        js = _join_irreducibles(m, j, n)
        _require(record['join_irreducibles'] == js, 'Incorrect structural join-irreducible summary')
        distributive = _distributive(m, j, n)
        _require(record['distributive'] == distributive, 'Incorrect distributivity claim')
        if distributive:
            _require(record['minimum_dimension'] == _width(js, m, n),
                     'Incorrect minimum chain dimension summary')
    for candidate in report['candidates']:
        verify_candidate(spec, candidate)
    for obstruction in report['obstructions']:
        verify_obstruction(spec, obstruction)
    return True
