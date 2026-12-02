"""Independent verifier of operation-congruences, SI quotients and relations.

No discovery module is imported.  Congruence generation uses explicit class
membership and source operation tables; discovery uses union-find and cached
elementary translations.
"""

from itertools import combinations, product


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _partition(labels, n):
    _require(isinstance(labels, list) and len(labels) == n,
             'Congruence must assign one class index to each element')
    _require(all(type(a) is int and a >= 0 for a in labels), 'Invalid congruence class')
    seen = {}
    normalized = [seen.setdefault(a, len(seen)) for a in labels]
    _require(labels == normalized, 'Congruence classes are not canonical')
    return len(seen)


def _congruence_and_quotient(operations, labels, n):
    size = max(labels) + 1
    quotients = []
    for op in operations:
        arity = op['arity']
        values = [None] * (size ** arity)
        for args, output in zip(product(range(n), repeat=arity), op['table']):
            offset = 0
            for a in args:
                offset = offset * size + labels[a]
            value = labels[output]
            _require(values[offset] is None or values[offset] == value,
                     'Equivalence is not compatible with operation ' + op['symbol'])
            values[offset] = value
        _require(all(a is not None for a in values), 'Quotient operation is not total')
        quotients.append({'symbol': op['symbol'], 'arity': arity, 'table': values})
    return quotients


def _generated(n, operations, a, b):
    """Least compatible equivalence identifying a,b, using explicit classes."""
    labels = list(range(n))
    members = [{i} for i in range(n)]
    pending = [(a, b)]
    while pending:
        x, y = pending.pop()
        left, right = labels[x], labels[y]
        if left == right:
            continue
        if len(members[left]) < len(members[right]):
            left, right = right, left
        for element in members[right]:
            labels[element] = left
        members[left].update(members[right])
        members[right].clear()
        if len(members[left]) == n:
            break
        for op in operations:
            table = op['table']
            if op['arity'] == 1:
                u, v = table[x], table[y]
                if labels[u] != labels[v]:
                    pending.append((u, v))
            elif op['arity'] == 2:
                xn, yn = x * n, y * n
                for z in range(n):
                    u, v = table[xn + z], table[yn + z]
                    if labels[u] != labels[v]:
                        pending.append((u, v))
                    u, v = table[z * n + x], table[z * n + y]
                    if labels[u] != labels[v]:
                        pending.append((u, v))
    return labels


def _verify_relations(spec, factors, diagnostics):
    n = len(spec['elements'])
    _require(len(diagnostics) == len(spec['relations']), 'Missing relation lifting diagnostic')
    for rel, diagnostic in zip(spec['relations'], diagnostics):
        _require(diagnostic['symbol'] == rel['symbol'] and diagnostic['arity'] == rel['arity'],
                 'Relation lifting diagnostic signature mismatch')
        positive, negative = [], []
        for factor in factors:
            labels = factor['congruence']
            pos, neg = set(), set()
            for args, value in zip(product(range(n), repeat=rel['arity']), rel['table']):
                projected = tuple(labels[a] for a in args)
                (pos if value else neg).add(projected)
            positive.append(pos)
            negative.append(neg)
        strong = [not (p & q) for p, q in zip(positive, negative)]
        _require(diagnostic['strong_quotients'] == strong, 'Incorrect strong quotient claim')
        _require(diagnostic['projection_cardinalities'] == [len(p) for p in positive],
                 'Incorrect projected relation cardinality')
        witness = diagnostic['witness']
        if diagnostic['factorable']:
            _require(witness is None, 'Factorable relation has a failure witness')
            for args, value in zip(product(range(n), repeat=rel['arity']), rel['table']):
                lifted = all(tuple(f['congruence'][a] for a in args) in p
                             for f, p in zip(factors, positive))
                _require(lifted == bool(value), 'Projected relations do not reflect source relation')
        else:
            _require(isinstance(witness, list) and len(witness) == rel['arity'] and
                     all(type(a) is int and 0 <= a < n for a in witness),
                     'Malformed nonfactorability witness')
            offset = 0
            for a in witness:
                offset = offset * n + a
            _require(rel['table'][offset] == 0, 'Nonfactorability witness is in source relation')
            _require(all(tuple(f['congruence'][a] for a in witness) in p
                         for f, p in zip(factors, positive)),
                     'Nonfactorability witness fails a projected relation')


def verify(spec, report):
    """Return True or raise ValueError for a mathematically false certificate."""
    n = len(spec['elements'])
    _require(report['kind'] == 'selected_si_separating_family' and report['n'] == n,
             'Incorrect structural report scope')
    _require(report['complete_congruence_lattice'] is False and
             report['all_meet_irreducibles'] is False, 'Unsupported completeness claim')
    factors = report['factors']
    _require(1 <= len(factors) <= n - 1, 'Invalid number of separating SI factors')
    for factor in factors:
        labels = factor['congruence']
        size = _partition(labels, n)
        _require(size == factor['quotient_size'] and size >= 2, 'Invalid SI quotient size')
        quotient = _congruence_and_quotient(spec['operations'], labels, n)
        _require(quotient == factor['operations'], 'Incorrect quotient operation table')
        pair = factor['avoid_pair']
        _require(isinstance(pair, list) and len(pair) == 2 and
                 all(type(a) is int and 0 <= a < n for a in pair), 'Invalid avoided pair')
        a, b = pair
        _require(labels[a] != labels[b], 'Quotient identifies its avoided pair')
        monolith_pair = [labels[a], labels[b]]
        _require(factor['monolith_pair'] == monolith_pair, 'Incorrect monolith pair')
        for x, y in combinations(range(size), 2):
            generated = _generated(size, quotient, x, y)
            _require(generated[monolith_pair[0]] == generated[monolith_pair[1]],
                     'Quotient is not certified subdirectly irreducible')
    seen = set()
    for a in range(n):
        key = tuple(f['congruence'][a] for f in factors)
        _require(key not in seen, 'SI quotient maps do not separate source elements')
        seen.add(key)
    _require(report['meet'] == list(range(n)), 'Incorrect meet certificate')
    # Count principal congruences independently; the count is part of the summary.
    principal = set()
    for a, b in combinations(range(n), 2):
        labels = _generated(n, spec['operations'], a, b)
        names = {}
        principal.add(tuple(names.setdefault(x, len(names)) for x in labels))
    _require(report['principal_congruence_count'] == len(principal),
             'Incorrect principal congruence count')
    _verify_relations(spec, factors, report['relational_lifting'])
    return True
