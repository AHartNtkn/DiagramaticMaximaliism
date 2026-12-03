#!/usr/bin/env python3
"""Discover quotient and action views from a finite operation table.

Run: python3 discovery.py subject.json --symmetry > certificate.json
The full congruence search is exact and can have exponentially many outputs.
"""
import argparse
from collections import deque
import itertools
import json
from pathlib import Path


def canonical(labels):
    names = {}
    return tuple(names.setdefault(x, len(names)) for x in labels)


def validate(spec):
    if not isinstance(spec, dict) or type(spec.get('n')) is not int or spec['n'] < 1:
        raise ValueError('n must be a positive integer')
    if not isinstance(spec.get('operations'), list):
        raise ValueError('operations must be a list')
    names = set()
    for op in spec['operations']:
        if not isinstance(op, dict) or not isinstance(op.get('name'), str) or not op['name']:
            raise ValueError('Every operation needs a nonempty string name')
        if op['name'] in names:
            raise ValueError('Operation names must be distinct')
        names.add(op['name'])
        if type(op.get('arity')) is not int or op['arity'] < 0:
            raise ValueError('Operation arities must be nonnegative integers')
        if not isinstance(op.get('table'), list) or len(op['table']) != spec['n'] ** op['arity']:
            raise ValueError('Operation table has the wrong length')
        if any(type(x) is not int or not 0 <= x < spec['n'] for x in op['table']):
            raise ValueError('Operation values must be source indices')


def value(op, n, args):
    i = 0
    for a in args:
        i = i * n + a
    return op['table'][i]


def elementary_translations(spec):
    n = spec['n']
    by_map = {}
    for op in spec['operations']:
        r = op['arity']
        for slot in range(r):
            for fixed in itertools.product(range(n), repeat=r - 1):
                context = list(fixed)
                context.insert(slot, None)
                table = []
                for x in range(n):
                    args = list(context)
                    args[slot] = x
                    table.append(value(op, n, args))
                key = tuple(table)
                by_map.setdefault(key, []).append({'operation': op['name'], 'arguments': context})
    return [{'map': list(f), 'contexts': cs} for f, cs in by_map.items()]


def closure(n, maps, seeds):
    parent = list(range(n))
    size = [1] * n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    queue = deque(tuple(p) for p in seeds)
    while queue:
        a, b = queue.popleft()
        ra, rb = find(a), find(b)
        if ra == rb:
            continue
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
        queue.extend((f[a], f[b]) for f in maps)
    return canonical(find(x) for x in range(n))


def all_congruences(n, maps):
    initial = tuple(range(n))
    seeds = {initial: []}
    queue = deque([initial])
    while queue:
        p = queue.popleft()
        for a in range(n):
            for b in range(a + 1, n):
                if p[a] == p[b]:
                    continue
                rs = seeds[p] + [[a, b]]
                q = closure(n, maps, rs)
                if q not in seeds:
                    seeds[q] = rs
                    queue.append(q)
    return sorted(seeds.items(), key=lambda z: (len(set(z[0])), z[0]))


def refines(p, q):
    return all(p[a] != p[b] or q[a] == q[b]
               for a in range(len(p)) for b in range(a))


def meet(partitions, n):
    return canonical(tuple(p[x] for p in partitions) for x in range(n))


def relation_properties(matrix):
    n = len(matrix)
    reflexive = all(matrix[x][x] for x in range(n))
    symmetric = all(matrix[x][y] == matrix[y][x] for x in range(n) for y in range(n))
    antisymmetric = all(x == y or not (matrix[x][y] and matrix[y][x])
                        for x in range(n) for y in range(n))
    transitive = all(not (matrix[x][y] and matrix[y][z]) or matrix[x][z]
                     for x in range(n) for y in range(n) for z in range(n))
    return {'reflexive': reflexive, 'symmetric': symmetric,
            'antisymmetric': antisymmetric, 'transitive': transitive,
            'equivalence': reflexive and symmetric and transitive,
            'partial_order': reflexive and antisymmetric and transitive}


def operation_properties(op, n):
    r = op['arity']
    tuples = list(itertools.product(range(n), repeat=r))
    projections = [i for i in range(r) if all(value(op, n, a) == a[i] for a in tuples)]
    essential = []
    for i in range(r):
        groups = {}
        for a in tuples:
            key = a[:i] + a[i+1:]
            groups.setdefault(key, set()).add(value(op, n, a))
        if any(len(vs) > 1 for vs in groups.values()):
            essential.append(i)
    out = {'projection_arguments': projections, 'essential_arguments': essential,
           'image_size': len(set(op['table']))}
    if r == 1:
        f = op['table']
        out.update({'injective': len(set(f)) == n,
                    'idempotent': all(f[f[x]] == f[x] for x in range(n)),
                    'fixed_points': [x for x in range(n) if f[x] == x]})
    if r == 2:
        def f(a, b):
            return value(op, n, (a, b))
        out.update({'idempotent': all(f(x, x) == x for x in range(n)),
                    'commutative': all(f(x, y) == f(y, x) for x in range(n) for y in range(n)),
                    'associative': all(f(f(x, y), z) == f(x, f(y, z))
                                       for x in range(n) for y in range(n) for z in range(n))})
        atoms = []
        for name, test in [('f(x,y)=x', lambda x, y: f(x, y) == x),
                           ('f(x,y)=y', lambda x, y: f(x, y) == y)]:
            matrix = [[int(test(x, y)) for y in range(n)] for x in range(n)]
            atoms.append({'formula': name, 'matrix': matrix, **relation_properties(matrix)})
        out['binary_atoms'] = atoms
    return out


def quotient(spec, labels, seeds):
    n = spec['n']
    k = len(set(labels))
    representatives = [labels.index(i) for i in range(k)]
    ops = []
    for op in spec['operations']:
        table = [labels[value(op, n, [representatives[i] for i in args])]
                 for args in itertools.product(range(k), repeat=op['arity'])]
        qop = {'name': op['name'], 'arity': op['arity'], 'table': table}
        qop['properties'] = operation_properties(qop, k)
        ops.append(qop)
    bits = (k - 1).bit_length()
    return {'labels': list(labels), 'classes': k, 'seeds': seeds,
            'blocks': [[x for x in range(n) if labels[x] == j] for j in range(k)],
            'operations': ops,
            'cost': {'state_bits': bits, 'packed_label_map_bits': n * bits,
                     'packed_operation_table_bits': sum(k ** op['arity'] for op in ops) * bits,
                     'seed_handle_words': 2 * len(seeds)},
            'lost_pairs': [[a, b] for a in range(n) for b in range(a + 1, n) if labels[a] == labels[b]]}


def action_record(maps, contexts, n):
    reach = []
    for x in range(n):
        visited = {x}
        todo = [x]
        while todo:
            z = todo.pop()
            for f in maps:
                y = f[z]
                if y not in visited:
                    visited.add(y)
                    todo.append(y)
        reach.append([int(y in visited) for y in range(n)])
    mutual = canonical(tuple(y for y in range(n) if reach[x][y] and reach[y][x])
                       for x in range(n))
    out = {'maps': maps, 'contexts': contexts, 'reach': reach,
           'mutual_labels': list(mutual),
           'reach_is_equivalence': all(reach[x][y] == reach[y][x] for x in range(n) for y in range(n))}
    if len(maps) == 1 and len(set(maps[0])) == n:
        f = maps[0]
        cycles, cid, pos = [], [-1] * n, [-1] * n
        for x in range(n):
            if cid[x] >= 0:
                continue
            cycle, y = [], x
            while cid[y] < 0:
                cid[y], pos[y] = len(cycles), len(cycle)
                cycle.append(y)
                y = f[y]
            cycles.append(cycle)
        out['phase'] = {'cycles': cycles, 'cycle_id': cid, 'position': pos}
    return out


def automorphisms(spec):
    n = spec['n']
    data = [(op, list(itertools.product(range(n), repeat=op['arity']))) for op in spec['operations']]
    ans = []
    for p in itertools.permutations(range(n)):
        if all(p[value(op, n, args)] == value(op, n, [p[a] for a in args])
               for op, tuples in data for args in tuples):
            ans.append(p)
    return ans


def transport(labels, permutation):
    result = [0] * len(labels)
    for x, y in enumerate(permutation):
        result[y] = labels[x]
    return canonical(result)


def budget_profile(quotients, n, cap):
    ids = [i for i, q in enumerate(quotients) if q['classes'] <= cap]
    labels = [tuple(q['labels']) for q in quotients]
    frontier = [i for i in ids if not any(j != i and refines(labels[j], labels[i]) for j in ids)]
    target = meet([labels[i] for i in ids], n)
    current = (0,) * n
    picked = []
    while current != target:
        for i in ids:
            refined = meet([current, labels[i]], n)
            if refined != current:
                picked.append(i)
                current = refined
                break
        else:
            raise AssertionError('Meet construction failed')
    return {'state_cap': cap, 'feasible': ids, 'maximal_information': frontier,
            'joint_meet': list(target), 'joint_witness': picked,
            'joint_witness_uses_source_order': True,
            'joint_classes': len(set(target)),
            'joint_decoding': 'read every selected label; scan at most joint_classes stored tuples'}


def discover(spec, include_symmetry=False):
    validate(spec)
    n = spec['n']
    translations = elementary_translations(spec)
    maps = [t['map'] for t in translations]
    congruences = all_congruences(n, maps)
    qs = [quotient(spec, p, rs) for p, rs in congruences]
    actions = [action_record([t['map']], t['contexts'], n) for t in translations]
    if len(maps) > 1:
        actions.append(action_record(maps, 'all elementary translations', n))
    out = {'schema': 'finite-algebra-readings/1', 'source': spec,
           'grammar': 'source terms; equation-consequence atoms Cg(R); word-action reachability',
           'source_table_entries': sum(len(o['table']) for o in spec['operations']),
           'elementary_translations': translations,
           'source_properties': [{'name': op['name'], **operation_properties(op, n)} for op in spec['operations']],
           'quotients': qs, 'actions': actions,
           'budget_profiles': [budget_profile(qs, n, b) for b in range(1, n + 1)]}
    if include_symmetry:
        aut = automorphisms(spec)
        keys = {tuple(q['labels']): i for i, q in enumerate(qs)}
        unseen = set(keys.values())
        orbits = []
        while unseen:
            i = min(unseen)
            orbit = sorted({keys[transport(qs[i]['labels'], p)] for p in aut})
            orbits.append(orbit)
            unseen.difference_update(orbit)
        out['automorphisms'] = [list(p) for p in aut]
        out['quotient_symmetry_orbits'] = orbits
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--symmetry', action='store_true', help='Enumerate all source automorphisms')
    args = parser.parse_args()
    spec = json.loads(args.source.read_text())
    result = discover(spec, args.symmetry)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
