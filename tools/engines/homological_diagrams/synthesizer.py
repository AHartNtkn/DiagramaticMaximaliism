#!/usr/bin/env python3
"""Exact, world-independent simplicial homology and persistence certificates.

Python standard library only. This module does not import the verifier.
Canonical edge orientations go from the smaller vertex ID to the larger ID.
"""
import argparse
from fractions import Fraction
from itertools import combinations
import json
import math
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def record(value, required, optional=()):
    require(type(value) is dict and set(required) <= set(value) <= set(required) | set(optional),
            'record has missing or unknown keys')


def simplex_key(value):
    require(type(value) is list and 1 <= len(value) <= 3 and
            all(type(v) is int and v >= 0 for v in value) and len(set(value)) == len(value),
            'invalid simplex vertex list')
    return tuple(sorted(value))


def rational(value):
    require(isinstance(value, str), 'exact rationals must be strings')
    try:
        q = Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError('invalid rational: ' + value) from exc
    require(str(q) == value, 'noncanonical rational: ' + value)
    return q


def eye(n):
    return [[int(i == j) for j in range(n)] for i in range(n)]


def mm(a, b, ncols=None):
    if ncols is None:
        ncols = len(b[0]) if b else 0
    return [[sum(a[i][k] * b[k][j] for k in range(len(b)))
             for j in range(ncols)] for i in range(len(a))]


def mv(a, x):
    return [sum(u * v for u, v in zip(row, x)) for row in a]


def inverse_integral(a):
    n = len(a)
    b = [[Fraction(x) for x in a[i]] + [Fraction(int(i == j)) for j in range(n)]
         for i in range(n)]
    for j in range(n):
        k = next((k for k in range(j, n) if b[k][j]), None)
        require(k is not None, 'singular change of basis')
        b[j], b[k] = b[k], b[j]
        p = b[j][j]
        b[j] = [x / p for x in b[j]]
        for i in range(n):
            if i != j and b[i][j]:
                p = b[i][j]
                b[i] = [x - p * y for x, y in zip(b[i], b[j])]
    out = [row[n:] for row in b]
    require(all(x.denominator == 1 for row in out for x in row), 'non-unimodular basis')
    return [[int(x) for x in row] for row in out]


def smith(matrix, ncols=None):
    """Euclidean Smith reduction with both integer basis transformations."""
    m = len(matrix)
    n = len(matrix[0]) if matrix else (0 if ncols is None else ncols)
    require(all(len(row) == n for row in matrix), 'ragged matrix')
    a = [list(row) for row in matrix]
    u, v = eye(m), eye(n)

    def rs(i, j):
        a[i], a[j] = a[j], a[i]
        u[i], u[j] = u[j], u[i]

    def cs(i, j):
        for mat in (a, v):
            for row in mat:
                row[i], row[j] = row[j], row[i]

    def ra(dst, src, q):
        a[dst] = [x + q * y for x, y in zip(a[dst], a[src])]
        u[dst] = [x + q * y for x, y in zip(u[dst], u[src])]

    def ca(dst, src, q):
        for mat in (a, v):
            for row in mat:
                row[dst] += q * row[src]

    r = 0
    for k in range(min(m, n)):
        candidates = [(abs(a[i][j]), i, j) for i in range(k, m)
                      for j in range(k, n) if a[i][j]]
        if not candidates:
            break
        _, i, j = min(candidates)
        rs(k, i)
        cs(k, j)
        while True:
            i = next((i for i in range(k + 1, m) if a[i][k]), None)
            if i is not None:
                q = a[i][k] // a[k][k]
                ra(i, k, -q)
                if a[i][k]:
                    rs(i, k)
                continue
            j = next((j for j in range(k + 1, n) if a[k][j]), None)
            if j is not None:
                q = a[k][j] // a[k][k]
                ca(j, k, -q)
                if a[k][j]:
                    cs(j, k)
                continue
            bad = next(((i, j) for i in range(k + 1, m) for j in range(k + 1, n)
                        if a[i][j] % a[k][k]), None)
            if bad is None:
                break
            # A lower entry not divisible by the pivot makes the next Euclidean
            # phase replace the pivot by a strictly smaller positive divisor.
            ra(k, bad[0], 1)
        if a[k][k] < 0:
            a[k] = [-x for x in a[k]]
            u[k] = [-x for x in u[k]]
        r += 1
    ui, vi = inverse_integral(u), inverse_integral(v)
    torsion = []
    for i in range(r):
        if a[i][i] > 1:
            torsion.append({'index': i, 'order': a[i][i],
                            'cycle': [row[i] for row in ui],
                            'chain': [row[i] for row in v], 'detector': u[i][:]})
    return {'U': u, 'V': v, 'Uinv': ui, 'Vinv': vi, 'D': a,
            'rank': r, 'torsion': torsion}


def elimination(a, ncols, field, rhs=None, track=False):
    """RREF with optional transformed RHS and explicit row operations."""
    require(field in ('Q', 'F2'), 'unknown field')
    convert = Fraction if field == 'Q' else lambda x: int(x) % 2
    rows = [[convert(x) for x in row] for row in a]
    m = len(rows)
    if rhs is not None:
        require(len(rhs) == m, 'right-hand-side dimension')
        rows = [row + [convert(rhs[i])] for i, row in enumerate(rows)]
    transform = [[convert(x) for x in row] for row in eye(m)] if track else None
    pivots = []
    r = 0
    for col in range(ncols):
        p = next((i for i in range(r, m) if rows[i][col]), None)
        if p is None:
            continue
        rows[p], rows[r] = rows[r], rows[p]
        if track:
            transform[p], transform[r] = transform[r], transform[p]
        if field == 'Q':
            factor = rows[r][col]
            rows[r] = [x / factor for x in rows[r]]
            if track:
                transform[r] = [x / factor for x in transform[r]]
        for i in range(m):
            if i == r or not rows[i][col]:
                continue
            factor = rows[i][col]
            if field == 'Q':
                rows[i] = [x - factor * y for x, y in zip(rows[i], rows[r])]
                if track:
                    transform[i] = [x - factor * y for x, y in zip(transform[i], transform[r])]
            else:
                rows[i] = [x ^ y for x, y in zip(rows[i], rows[r])]
                if track:
                    transform[i] = [x ^ y for x, y in zip(transform[i], transform[r])]
        pivots.append(col)
        r += 1
        if r == m:
            break
    return rows, pivots, transform


def rank(a, ncols=None, field='Q'):
    if ncols is None:
        ncols = len(a[0]) if a else 0
    return len(elimination(a, ncols, field)[1])


def kernel(a, ncols, field='Q'):
    rows, pivots, _ = elimination(a, ncols, field)
    out = []
    for j in range(ncols):
        if j in pivots:
            continue
        z = [Fraction(0) if field == 'Q' else 0 for _ in range(ncols)]
        z[j] = 1
        for i, col in enumerate(pivots):
            z[col] = -rows[i][j] if field == 'Q' else rows[i][j]
        out.append(z)
    return out


def field_alternative(a, z, field, ncols=None):
    if ncols is None:
        ncols = len(a[0]) if a else 0
    rows, pivots, transform = elimination(a, ncols, field, z, True)
    for i, row in enumerate(rows):
        if not any(row[:ncols]) and row[ncols]:
            alpha = transform[i]
            if field == 'Q':
                alpha = [x / row[ncols] for x in alpha]
                return {'kind': 'separate', 'alpha': [str(x) for x in alpha], 'pairing': '1'}
            return {'kind': 'separate', 'alpha': alpha, 'pairing': 1}
    x = [Fraction(0) if field == 'Q' else 0 for _ in range(ncols)]
    for i, col in enumerate(pivots):
        x[col] = rows[i][ncols]
    return {'kind': 'bound', 'chain': [str(v) for v in x] if field == 'Q' else x}


def integer_alternative(s, z, nfaces):
    y = mv(s['U'], z)
    r = s['rank']
    for i, x in enumerate(y):
        d = s['D'][i][i] if i < r else 0
        if (d and x % d) or (not d and x):
            return {'kind': 'obstruct', 'row': i, 'modulus': d,
                    'detector': s['U'][i][:], 'pairing': x}
    coords = [0] * nfaces
    for i in range(r):
        coords[i] = y[i] // s['D'][i][i]
    return {'kind': 'bound', 'chain': mv(s['V'], coords)}


def complex_from_facets(facets):
    require(isinstance(facets, list), 'facets must be a list')
    simplices, seen = set(), set()
    for face in facets:
        require(isinstance(face, list) and 1 <= len(face) <= 3, 'facet dimension must be 0, 1 or 2')
        require(all(type(v) is int and v >= 0 for v in face), 'vertex IDs must be nonnegative integers')
        require(len(set(face)) == len(face), 'repeated vertex')
        f = tuple(sorted(face))
        require(f not in seen, 'duplicate facet')
        seen.add(f)
        for n in range(1, len(f) + 1):
            simplices.update(combinations(f, n))
    ordered = sorted(simplices, key=lambda s: (len(s), s))
    return {'vertices': [s[0] for s in ordered if len(s) == 1],
            'edges': [list(s) for s in ordered if len(s) == 2],
            'faces': [list(s) for s in ordered if len(s) == 3],
            'simplices': [list(s) for s in ordered]}


def boundaries(c):
    vs, es, fs = c['vertices'], c['edges'], c['faces']
    vi = {v: i for i, v in enumerate(vs)}
    ei = {tuple(e): i for i, e in enumerate(es)}
    d1 = [[0] * len(es) for _ in vs]
    d2 = [[0] * len(fs) for _ in es]
    for j, (a, b) in enumerate(es):
        d1[vi[a]][j], d1[vi[b]][j] = -1, 1
    for j, face in enumerate(fs):
        for k in range(3):
            edge = tuple(face[:k] + face[k + 1:])
            d2[ei[edge]][j] = (-1) ** k
    return d1, d2


def homology_summary(c, d1, d2):
    v, e, f = (len(c[k]) for k in ('vertices', 'edges', 'faces'))
    r1 = rank(d1, e)
    r2q, r2f = rank(d2, f, 'Q'), rank(d2, f, 'F2')
    return {'rank_d1': r1, 'rank_d2_Q': r2q, 'rank_d2_F2': r2f,
            'betti_Q': [v - r1, e - r1 - r2q, f - r2q],
            'betti_F2': [v - r1, e - r1 - r2f, f - r2f],
            'free_rank': e - r1 - r2q}


def sparse_cycle(terms, c):
    require(type(terms) is list, 'chain terms must be a list')
    z = [0] * len(c['edges'])
    lookup = {tuple(e): i for i, e in enumerate(c['edges'])}
    for term in terms:
        require(isinstance(term, list) and len(term) == 2, 'invalid chain term')
        edge, coeff = term
        require(isinstance(edge, list) and len(edge) == 2 and edge[0] != edge[1], 'invalid edge')
        require(all(type(v) is int and v >= 0 for v in edge) and type(coeff) is int, 'noninteger chain term')
        key = tuple(sorted(edge))
        require(key in lookup, 'chain edge absent from complex')
        z[lookup[key]] += coeff if edge[0] < edge[1] else -coeff
    return z


def make_queries(inp, c, d1, d2, s):
    requests = []
    names = set()
    require(type(inp.get('queries', [])) is list, 'queries must be a list')
    for q in inp.get('queries', []):
        record(q, ('name', 'chain'))
        name = q['name']
        require(isinstance(name, str) and name and not name.startswith('__'), 'invalid/reserved query name')
        require(name not in names, 'duplicate query name')
        names.add(name)
        requests.append((name, sparse_cycle(q['chain'], c)))
    if c['faces']:
        requests.append(('__boundary', [row[0] for row in d2]))
    for z0 in kernel(d1, len(c['edges'])):
        common = math.lcm(*(x.denominator if isinstance(x, Fraction) else 1 for x in z0))
        z = [int(x * common) for x in z0]
        if field_alternative(d2, z, 'Q', len(c['faces']))['kind'] == 'separate':
            requests.append(('__free', z))
            break
    for witness in s['torsion']:
        requests.append(('__torsion_' + str(witness['index']), witness['cycle']))
    out = []
    for name, z in requests:
        require(not any(mv(d1, z)), 'claimed integral cycle has nonzero boundary: ' + name)
        out.append({'name': name, 'z': z,
                    'F2': field_alternative(d2, z, 'F2', len(c['faces'])),
                    'Q': field_alternative(d2, z, 'Q', len(c['faces'])),
                    'Z': integer_alternative(s, z, len(c['faces']))})
    return out


def make_field_queries(inp, c, d1, d2):
    """Handle arbitrary cycles in a specified field, without an integral-lift restriction."""
    out, names = [], set()
    require(type(inp.get('field_queries', [])) is list, 'field queries must be a list')
    lookup = {tuple(e): i for i, e in enumerate(c['edges'])}
    for query in inp.get('field_queries', []):
        require(isinstance(query, dict) and set(query) == {'name', 'ring', 'chain'}, 'field query keys')
        name, field = query['name'], query['ring']
        require(isinstance(name, str) and name and not name.startswith('__') and name not in names,
                'invalid or duplicate field query name')
        require(field in ('F2', 'Q'), 'field query ring must be F2 or Q')
        names.add(name)
        require(type(query['chain']) is list, 'field chain terms must be a list')
        z = [Fraction(0) if field == 'Q' else 0 for _ in c['edges']]
        for term in query['chain']:
            require(isinstance(term, list) and len(term) == 2, 'field query term')
            edge, coeff = term
            require(isinstance(edge, list) and len(edge) == 2 and
                    all(type(v) is int and v >= 0 for v in edge) and edge[0] != edge[1], 'field query edge')
            key = tuple(sorted(edge))
            require(key in lookup, 'field query edge is not in K')
            if field == 'F2':
                require(type(coeff) is int, 'F2 input coefficient must be an integer')
                value = coeff % 2
            else:
                value = rational(coeff)
            z[lookup[key]] += value if edge[0] < edge[1] else -value
        if field == 'F2':
            z = [x % 2 for x in z]
            require(all(x % 2 == 0 for x in mv(d1, z)), 'claimed F2 cycle has nonzero boundary')
        else:
            require(not any(mv(d1, z)), 'claimed Q cycle has nonzero boundary')
        out.append({'name': name, 'ring': field,
                    'z': [str(x) for x in z] if field == 'Q' else z,
                    'witness': field_alternative(d2, z, field, len(c['faces']))})
    return out


def components(vertices, edges):
    adj = {v: set() for v in vertices}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    out, unseen = [], set(vertices)
    while unseen:
        start = min(unseen)
        seen, todo = {start}, [start]
        while todo:
            for v in adj[todo.pop()]:
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
        out.append(sorted(seen))
        unseen.difference_update(seen)
    return out


def mayer_vietoris(inp, c, d1, queries):
    cover = inp.get('cover')
    if cover is None:
        return None
    record(cover, ('A', 'B', 'query'))
    a, b = complex_from_facets(cover['A']), complex_from_facets(cover['B'])
    universe = {tuple(s) for s in c['simplices']}
    aset, bset = {tuple(s) for s in a['simplices']}, {tuple(s) for s in b['simplices']}
    require(aset | bset == universe, 'cover must have union exactly K')
    overlap = complex_from_facets([list(s) for s in sorted(aset & bset)])
    name = cover['query']
    z = next((q['z'] for q in queries if q['name'] == name), None)
    require(z is not None and name in {q['name'] for q in inp.get('queries', [])}, 'cover query absent')
    av = [z[i] if tuple(e) in aset else 0 for i, e in enumerate(c['edges'])]
    bv = [av[i] - z[i] for i in range(len(z))]
    p = mv(d1, av)
    comps = components(overlap['vertices'], overlap['edges'])
    lookup = {v: i for i, v in enumerate(c['vertices'])}

    def indices(sub):
        return {key: [i for i, s in enumerate(c[key]) if s in sub[key]]
                for key in ('vertices', 'edges', 'faces')}

    def betti(sub):
        u, v = boundaries(sub)
        return homology_summary(sub, u, v)['betti_Q']

    return {'query': name, 'A': indices(a), 'B': indices(b), 'overlap': indices(overlap),
            'a': av, 'b': bv, 'p': p, 'components': comps,
            'component_sums': [sum(p[lookup[v]] for v in comp) for comp in comps],
            'betti_A_Q': betti(a), 'betti_B_Q': betti(b)}


def filtration_values(spec, c):
    record(spec, ('name', 'default_by_dimension', 'values'))
    defaults = spec['default_by_dimension']
    require(type(defaults) is list and len(defaults) == 3, 'three filtration dimension defaults required')
    parsed = list(map(rational, defaults))
    values = [parsed[len(s) - 1] for s in c['simplices']]
    index = {tuple(s): i for i, s in enumerate(c['simplices'])}
    seen = set()
    require(type(spec['values']) is list, 'filtration overrides must be a list')
    for term in spec['values']:
        require(type(term) is list and len(term) == 2, 'filtration override must be a pair')
        simplex, value = term
        key = simplex_key(simplex)
        require(key in index, 'invalid filtration simplex')
        require(key not in seen, 'duplicate filtration override')
        seen.add(key)
        values[index[key]] = rational(value)
    validate_filtration(c, values)
    return values


def validate_filtration(c, values):
    require(len(values) == len(c['simplices']), 'filtration dimension')
    index = {tuple(s): i for i, s in enumerate(c['simplices'])}
    for j, s in enumerate(c['simplices']):
        if len(s) > 1:
            for i in range(len(s)):
                key = tuple(s[:i] + s[i + 1:])
                require(values[index[key]] <= values[j], 'non-monotone filtration')


def persistence(c, values, name):
    validate_filtration(c, values)
    simplices = c['simplices']
    order = sorted(range(len(simplices)), key=lambda i: (values[i], len(simplices[i]), simplices[i]))
    position = {tuple(simplices[j]): i for i, j in enumerate(order)}
    reduced, basis, owners = [], [], {}
    for j, original in enumerate(order):
        s = simplices[original]
        col = {position[tuple(s[:k] + s[k + 1:])] for k in range(len(s))} if len(s) > 1 else set()
        v = {j}
        while col and max(col) in owners:
            k = owners[max(col)]
            col.symmetric_difference_update(reduced[k])
            v.symmetric_difference_update(basis[k])
        reduced.append(col)
        basis.append(v)
        if col:
            owners[max(col)] = j
    intervals = []
    for i, col in enumerate(reduced):
        if col:
            continue
        j = owners.get(i)
        birth = values[order[i]]
        death = None if j is None else values[order[j]]
        cycle = basis[i] if j is None else reduced[j]
        intervals.append({'dim': len(simplices[order[i]]) - 1,
                          'birth': str(birth), 'death': None if death is None else str(death),
                          'birth_index': i, 'death_index': j,
                          'cycle': sorted(order[k] for k in cycle),
                          'killer': None if j is None else sorted(order[k] for k in basis[j]),
                          'zero': death is not None and death == birth})
    return {'name': name, 'values': [str(x) for x in values], 'order': order,
            'R': [sorted(x) for x in reduced], 'V': [sorted(x) for x in basis], 'intervals': intervals}


def family_certificates(spec, c):
    if spec is None:
        return None, []
    record(spec, ('range', 'default_by_dimension', 'affine'))
    require(type(spec['range']) is list and len(spec['range']) == 2, 'parameter range must have two endpoints')
    lo, hi = map(rational, spec['range'])
    require(lo < hi, 'parameter range must be increasing')
    defaults = spec['default_by_dimension']
    require(type(defaults) is list and len(defaults) == 3 and
            all(type(x) is list and len(x) == 2 for x in defaults), 'affine defaults dimension')
    parsed = [tuple(map(rational, pair)) for pair in defaults]
    affine = [parsed[len(s) - 1] for s in c['simplices']]
    index = {tuple(s): i for i, s in enumerate(c['simplices'])}
    seen = set()
    require(type(spec['affine']) is list, 'affine overrides must be a list')
    for term in spec['affine']:
        require(type(term) is list and len(term) == 3, 'affine override must be a triple')
        simplex, intercept, slope = term
        key = simplex_key(simplex)
        require(key in index, 'invalid affine simplex')
        require(key not in seen, 'duplicate affine override')
        seen.add(key)
        affine[index[key]] = (rational(intercept), rational(slope))
    for t in (lo, hi):
        validate_filtration(c, [a + b * t for a, b in affine])
    walls = set()
    for (a, b), (u, v) in combinations(affine, 2):
        if b != v:
            t = (u - a) / (b - v)
            if lo <= t <= hi:
                walls.add(t)
    breaks = sorted(walls | {lo, hi})
    samples = sorted(set(breaks) | {(a + b) / 2 for a, b in zip(breaks, breaks[1:])})
    ps = [persistence(c, [a + b * t for a, b in affine], 'family:' + str(t)) for t in samples]
    family = {'range': [str(lo), str(hi)], 'affine': [[str(a), str(b)] for a, b in affine],
              'walls': [str(t) for t in sorted(walls)],
              'samples': [{'t': str(t), 'name': p['name']} for t, p in zip(samples, ps)]}
    return family, ps


def bottleneck_costs(left, right):
    a = [x for x in left['intervals'] if not x['zero']]
    b = [x for x in right['intervals'] if not x['zero']]
    n, m = len(a), len(b)

    def diag(x):
        return None if x['death'] is None else (rational(x['death']) - rational(x['birth'])) / 2

    def pair(x, y):
        if x['dim'] != y['dim'] or (x['death'] is None) != (y['death'] is None):
            return None
        d = abs(rational(x['birth']) - rational(y['birth']))
        return d if x['death'] is None else max(d, abs(rational(x['death']) - rational(y['death'])))

    return [[pair(a[i], b[j]) if i < n and j < m else
             diag(a[i]) if i < n else diag(b[j]) if j < m else Fraction(0)
             for j in range(n + m)] for i in range(n + m)]


def bipartite_match(adjacency):
    n = len(adjacency)
    left = [-1] * n
    right = [-1] * n
    for start in range(n):
        # Iterative alternating breadth-first search: augmenting paths may be
        # arbitrarily long, so Python's recursion limit must not bound inputs.
        queue, seen_left, parent_right = [start], {start}, {}
        head, endpoint = 0, None
        while head < len(queue) and endpoint is None:
            i = queue[head]
            head += 1
            for j in adjacency[i]:
                if j in parent_right:
                    continue
                parent_right[j] = i
                if right[j] < 0:
                    endpoint = j
                    break
                if right[j] not in seen_left:
                    seen_left.add(right[j])
                    queue.append(right[j])
        if endpoint is not None:
            j = endpoint
            while j >= 0:
                i = parent_right[j]
                previous = left[i]
                left[i], right[j] = j, i
                j = previous
    return left, right


def matching_certificate(left, right):
    costs = bottleneck_costs(left, right)
    n = len(costs)
    candidates = sorted({Fraction(0)} | {c for row in costs for c in row if c is not None})

    def graph(t, strict=False):
        return [[j for j, c in enumerate(row) if c is not None and (c < t if strict else c <= t)]
                for row in costs]

    lo, hi = 0, len(candidates) - 1
    require(-1 not in bipartite_match(graph(candidates[hi]))[0], 'incompatible essential diagrams')
    while lo < hi:
        mid = (lo + hi) // 2
        if -1 in bipartite_match(graph(candidates[mid]))[0]:
            lo = mid + 1
        else:
            hi = mid
    distance = candidates[lo]
    permutation, _ = bipartite_match(graph(distance))
    hall = None
    if distance > 0:
        adjacency = graph(distance, True)
        ml, mr = bipartite_match(adjacency)
        reachable = {i for i in range(n) if ml[i] < 0}
        todo, neighbors = list(sorted(reachable)), set()
        while todo:
            i = todo.pop()
            for j in adjacency[i]:
                neighbors.add(j)
                if mr[j] >= 0 and mr[j] not in reachable:
                    reachable.add(mr[j])
                    todo.append(mr[j])
        require(len(neighbors) < len(reachable), 'Hall obstruction construction failed')
        hall = {'left': sorted(reachable), 'neighbors': sorted(neighbors)}
    epsilon = max((abs(rational(a) - rational(b)) for a, b in zip(left['values'], right['values'])),
                  default=Fraction(0))
    require(distance <= epsilon, 'stability inequality failed')
    return {'left': left['name'], 'right': right['name'], 'epsilon': str(epsilon),
            'distance': str(distance), 'permutation': permutation, 'strict_hall': hall}


def synthesize(inp):
    record(inp, ('schema', 'id', 'title', 'facets', 'filtrations'),
           ('positions', 'queries', 'field_queries', 'cover', 'family'))
    require(inp['schema'] == 'q82-input-v1', 'unknown input schema')
    require(isinstance(inp.get('id'), str) and inp['id'] and
            isinstance(inp.get('title'), str) and inp['title'], 'input metadata')
    c = complex_from_facets(inp['facets'])
    supplied = inp.get('positions', {})
    if 'positions' in inp:
        require(isinstance(supplied, dict) and set(supplied) == {str(v) for v in c['vertices']},
                'positions must specify every vertex, or be omitted')
    positions = {}
    for i, vertex in enumerate(c['vertices']):
        point = supplied.get(str(vertex))
        if 'positions' not in inp:
            angle = 2 * math.pi * i / max(1, len(c['vertices']))
            point = [round(math.cos(angle) * 180, 6), round(math.sin(angle) * 180, 6)]
        require(isinstance(point, list) and len(point) == 2 and
                all(type(x) is int or (type(x) is float and math.isfinite(x)) for x in point),
                'invalid drawing coordinate')
        positions[str(vertex)] = point
    c['positions'] = positions
    d1, d2 = boundaries(c)
    s = smith(d2, len(c['faces']))
    h = homology_summary(c, d1, d2)
    h['torsion'] = [t['order'] for t in s['torsion']]
    queries = make_queries(inp, c, d1, d2, s)
    cover = mayer_vietoris(inp, c, d1, queries)
    specs = inp.get('filtrations')
    require(isinstance(specs, list) and specs, 'at least one filtration required')
    for spec in specs:
        record(spec, ('name', 'default_by_dimension', 'values'))
    names = [spec['name'] for spec in specs]
    require(all(isinstance(n, str) and n and not n.startswith('family:') for n in names), 'filtration name')
    require(len(set(names)) == len(names), 'duplicate filtration name')
    ps = [persistence(c, filtration_values(spec, c), spec['name']) for spec in specs]
    family, fp = family_certificates(inp.get('family'), c)
    matchings = [matching_certificate(ps[0], ps[1])] if len(ps) >= 2 else []
    result = {'schema': 'q82-certificate-v1', 'input': inp, 'complex': c,
              'boundaries': {'d1': d1, 'd2': d2}, 'snf': s, 'homology': h,
              'queries': queries, 'mv': cover, 'persistence': ps + fp,
              'family': family, 'matchings': matchings}
    field_queries = make_field_queries(inp, c, d1, d2)
    if field_queries:
        result['field_queries'] = field_queries
    return result


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + '\n', encoding='utf-8')


def compile_html(certificates, output, template=None):
    template = Path(template) if template else Path(__file__).with_name('explorer_template.html')
    source = template.read_text(encoding='utf-8')
    require(source.count('__Q82_CERTIFICATES_JSON__') == 1, 'HTML template data slot')
    payload = json.dumps(certificates, separators=(',', ':'), ensure_ascii=True).replace('</', '<\\/')
    source = source.replace('__Q82_CERTIFICATES_JSON__', payload)
    Path(output).write_text(source, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    build = commands.add_parser('build', help='synthesize one complete certificate')
    build.add_argument('input')
    build.add_argument('output')
    html = commands.add_parser('html', help='compile an offline explorer from certificates')
    html.add_argument('output')
    html.add_argument('certificates', nargs='+')
    args = parser.parse_args()
    if args.command == 'build':
        inp = json.loads(Path(args.input).read_text(encoding='utf-8'))
        cert = synthesize(inp)
        write_json(args.output, cert)
        print(json.dumps({'status': 'SYNTHESIZED', 'id': inp['id'], 'output': str(args.output),
                          'homology': cert['homology']}))
    else:
        certs = [json.loads(Path(p).read_text(encoding='utf-8')) for p in args.certificates]
        compile_html(certs, args.output)
        print(json.dumps({'status': 'COMPILED', 'output': str(args.output), 'complexes': len(certs)}))


if __name__ == '__main__':
    main()
