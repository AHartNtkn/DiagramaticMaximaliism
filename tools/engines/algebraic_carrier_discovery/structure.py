"""Polynomial table algorithms for a separating family of SI quotients.

Only principal congruences and a separating family are computed.  The complete
congruence lattice and all meet-irreducibles are deliberately not enumerated.
"""

from itertools import combinations, product


def _canonical(labels):
    names = {}
    return tuple(names.setdefault(a, len(names)) for a in labels)


def _translations(spec):
    n = len(spec['elements'])
    result = []
    for op in spec['operations']:
        t = op['table']
        if op['arity'] == 1:
            result.append(t)
        elif op['arity'] == 2:
            for a in range(n):
                result.append(t[a * n:(a + 1) * n])
                result.append([t[b * n + a] for b in range(n)])
    # Identical elementary translations need only be processed once.
    return list(dict.fromkeys(tuple(t) for t in result))


def _principal(n, translations, x, y):
    parent, size = list(range(n)), [1] * n
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    todo = [(x, y)]
    while todo:
        a, b = todo.pop()
        ra, rb = find(a), find(b)
        if ra == rb:
            continue
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
        for t in translations:
            ta, tb = t[a], t[b]
            if find(ta) != find(tb):
                todo.append((ta, tb))
    return _canonical(find(a) for a in range(n))


def _join(left, right):
    n = len(left)
    parent = list(range(n))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for partition in (left, right):
        first = {}
        for a, label in enumerate(partition):
            if label in first:
                ra, rb = find(a), find(first[label])
                if ra != rb:
                    parent[rb] = ra
            else:
                first[label] = a
    return _canonical(find(a) for a in range(n))


def _meet(partitions, n):
    return _canonical(tuple(p[a] for p in partitions) for a in range(n))


def _quotient_operations(spec, partition):
    n = len(partition)
    m = max(partition) + 1
    reps = [partition.index(a) for a in range(m)]
    result = []
    for op in spec['operations']:
        values = []
        for args in product(reps, repeat=op['arity']):
            offset = 0
            for a in args:
                offset = offset * n + a
            values.append(partition[op['table'][offset]])
        result.append({'symbol': op['symbol'], 'arity': op['arity'], 'table': values})
    return result


def _relational_lifting(spec, partitions):
    n = len(spec['elements'])
    result = []
    sizes = [max(p) + 1 for p in partitions]
    for relation in spec['relations']:
        arity, table = relation['arity'], relation['table']
        positives = [set() for p in partitions]
        negatives = [set() for p in partitions]
        for args, value in zip(product(range(n), repeat=arity), table):
            for i, (partition, size) in enumerate(zip(partitions, sizes)):
                offset = 0
                for a in args:
                    offset = offset * size + partition[a]
                (positives if value else negatives)[i].add(offset)
        witness = None
        for args, value in zip(product(range(n), repeat=arity), table):
            if value:
                continue
            admitted = True
            for partition, size, positive in zip(partitions, sizes, positives):
                offset = 0
                for a in args:
                    offset = offset * size + partition[a]
                if offset not in positive:
                    admitted = False
                    break
            if admitted:
                witness = list(args)
                break
        result.append({
            'symbol': relation['symbol'], 'arity': arity, 'factorable': witness is None,
            'strong_quotients': [not (p & q) for p, q in zip(positives, negatives)],
            'projection_cardinalities': [len(p) for p in positives], 'witness': witness,
        })
    return result


def analyze(spec):
    """Construct at most n−1 operation-congruences with SI quotients and meet Δ."""
    n = len(spec['elements'])
    identity = tuple(range(n))
    translations = _translations(spec)
    principal = {}
    distinct = set()
    for a, b in combinations(range(n), 2):
        p = _principal(n, translations, a, b)
        principal[a, b] = p
        distinct.add(p)
    partitions, factors = [], []
    current_meet = (0,) * n
    while current_meet != identity:
        a, b = next((a, b) for a, b in combinations(range(n), 2)
                    if current_meet[a] == current_meet[b])
        theta = identity
        for x, y in combinations(range(n), 2):
            if theta[x] == theta[y]:
                continue
            proposal = _join(theta, principal[x, y])
            if proposal[a] != proposal[b]:
                theta = proposal
        partitions.append(theta)
        factors.append({
            'congruence': list(theta), 'avoid_pair': [a, b],
            'monolith_pair': [theta[a], theta[b]], 'quotient_size': max(theta) + 1,
            'operations': _quotient_operations(spec, theta),
        })
        current_meet = _meet(partitions, n)
    return {
        'kind': 'selected_si_separating_family', 'n': n,
        'complete_congruence_lattice': False, 'all_meet_irreducibles': False,
        'principal_congruence_count': len(distinct), 'factors': factors,
        'meet': list(current_meet),
        'relational_lifting': _relational_lifting(spec, partitions),
    }
