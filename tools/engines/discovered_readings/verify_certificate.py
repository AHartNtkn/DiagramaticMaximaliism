#!/usr/bin/env python3
"""Independent exhaustive checker: partition enumeration, tuple checks, Floyd closure.

No imports from discovery.py. Intended for small finite certificates.
Run: python3 verify_certificate.py source.json certificate.json
"""
import argparse
from collections import Counter
import itertools
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalized(xs):
    seen = {}
    return tuple(seen.setdefault(x, len(seen)) for x in xs)


def partitions(n):
    def extend(p):
        if len(p) == n:
            yield tuple(p)
        else:
            for v in range(max(p, default=-1) + 2):
                yield from extend(p + [v])
    yield from extend([])


def eval_op(op, n, xs):
    index = 0
    for x in xs:
        index = n * index + x
    return op['table'][index]


def stable(source, p):
    n = source['n']
    for op in source['operations']:
        outputs = {}
        for xs in itertools.product(range(n), repeat=op['arity']):
            key = tuple(p[x] for x in xs)
            v = p[eval_op(op, n, xs)]
            if key in outputs and outputs[key] != v:
                return False
            outputs[key] = v
    return True


def subset(p, q):
    return all(p[x] != p[y] or q[x] == q[y] for x in range(len(p)) for y in range(len(p)))


def intersection(ps, n):
    return normalized(tuple(p[x] for p in ps) for x in range(n))


def check_properties(op, n, report):
    r = op['arity']
    xs = list(itertools.product(range(n), repeat=r))
    projection = [i for i in range(r) if all(eval_op(op, n, a) == a[i] for a in xs)]
    essential = []
    for i in range(r):
        if any(eval_op(op, n, a) != eval_op(op, n, b)
               for a in xs for b in xs if all(a[j] == b[j] for j in range(r) if j != i)):
            essential.append(i)
    require(report['projection_arguments'] == projection, 'projection claim')
    require(report['essential_arguments'] == essential, 'argument-dependence claim')
    require(report['image_size'] == len(set(op['table'])), 'image size')
    if r == 1:
        f = op['table']
        require(report['injective'] == (len(set(f)) == n), 'injectivity claim')
        require(report['fixed_points'] == [x for x in range(n) if x == f[x]], 'fixed points')
        require(report['idempotent'] == all(f[f[x]] == f[x] for x in range(n)), 'unary idempotence')
    if r == 2:
        def f(x, y):
            return eval_op(op, n, (x, y))
        require(report['idempotent'] == all(f(x, x) == x for x in range(n)), 'idempotence')
        require(report['commutative'] == all(f(x, y) == f(y, x) for x in range(n) for y in range(n)), 'commutativity')
        require(report['associative'] == all(f(x, f(y, z)) == f(f(x, y), z)
                                           for x in range(n) for y in range(n) for z in range(n)), 'associativity')
        require([atom['formula'] for atom in report['binary_atoms']] == ['f(x,y)=x', 'f(x,y)=y'],
                'missing or mislabelled source equations')
        for index, atom in enumerate(report['binary_atoms']):
            m = [[int(f(x, y) == (x if index == 0 else y)) for y in range(n)] for x in range(n)]
            require(atom['matrix'] == m, 'binary atom')
            ref = all(m[x][x] for x in range(n))
            sym = all(m[x][y] == m[y][x] for x in range(n) for y in range(n))
            anti = all(x == y or not (m[x][y] and m[y][x]) for x in range(n) for y in range(n))
            trans = all(not (m[x][y] and m[y][z]) or m[x][z]
                        for x in range(n) for y in range(n) for z in range(n))
            for name, result in [('reflexive', ref), ('symmetric', sym), ('antisymmetric', anti),
                                 ('transitive', trans), ('equivalence', ref and sym and trans),
                                 ('partial_order', ref and anti and trans)]:
                require(atom[name] == result, 'relation-property claim: ' + name)


def expected_translations(source):
    n = source['n']
    result = {}
    for op in source['operations']:
        for i in range(op['arity']):
            for fixed in itertools.product(range(n), repeat=op['arity']-1):
                table = tuple(eval_op(op, n, fixed[:i] + (x,) + fixed[i:]) for x in range(n))
                context = (op['name'], fixed[:i] + (None,) + fixed[i:])
                result.setdefault(table, set()).add(context)
    return result


def verify(source, certificate):
    n = source['n']
    require(type(n) is int and n > 0, 'positive finite source size')
    operations = source['operations']
    require(isinstance(operations, list), 'source operation list')
    names = set()
    for operation in operations:
        name, arity, table = operation['name'], operation['arity'], operation['table']
        require(isinstance(name, str) and name and name not in names, 'source operation name')
        names.add(name)
        require(type(arity) is int and arity >= 0, 'source operation arity')
        require(isinstance(table, list) and len(table) == n ** arity, 'source operation table length')
        require(all(type(x) is int and 0 <= x < n for x in table), 'source operation value')
    require(certificate['source'] == source, 'result describes a different algebra')
    all_parts = list(partitions(n))
    expected = [p for p in all_parts if stable(source, p)]
    qs = certificate['quotients']
    ps = [tuple(q['labels']) for q in qs]
    require(len(ps) == len(set(ps)), 'duplicate quotient')
    require(set(ps) == set(expected), 'missing or invalid congruence')
    for q, p in zip(qs, ps):
        k = len(set(p))
        require(q['classes'] == k, 'incorrect class count')
        require(q['blocks'] == [[x for x in range(n) if p[x] == i] for i in range(k)], 'incorrect blocks')
        seeds = q['seeds']
        require(all(len(pair) == 2 and all(type(x) is int and 0 <= x < n for x in pair) for pair in seeds), 'invalid seeds')
        supers = [s for s in expected if all(s[a] == s[b] for a, b in seeds)]
        require(intersection(supers, n) == p, 'seed list does not generate the claimed least congruence')
        require(len(q['operations']) == len(source['operations']), 'operation count')
        for op, qo in zip(source['operations'], q['operations']):
            require(op['name'] == qo['name'] and op['arity'] == qo['arity'], 'operation signature')
            require(len(qo['table']) == k ** op['arity'], 'quotient table length')
            for args in itertools.product(range(n), repeat=op['arity']):
                require(p[eval_op(op, n, args)] == eval_op(qo, k, [p[x] for x in args]), 'quotient operation not well-defined')
            check_properties(qo, k, qo['properties'])
        w = (k-1).bit_length()
        require(q['cost'] == {'state_bits': w, 'packed_label_map_bits': n*w,
                             'packed_operation_table_bits': sum(k**o['arity'] for o in source['operations'])*w,
                             'seed_handle_words': 2*len(seeds)}, 'packed payload accounting')
        require(q['lost_pairs'] == [[a,b] for a in range(n) for b in range(a+1,n) if p[a] == p[b]], 'loss witnesses')
    require([p['name'] for p in certificate['source_properties']] == [op['name'] for op in source['operations']],
            'source properties must cover every operation')
    require(certificate['source_table_entries'] == sum(len(op['table']) for op in source['operations']),
            'source loading cost')
    for op, properties in zip(source['operations'], certificate['source_properties']):
        check_properties(op, n, properties)
    require(len(certificate['budget_profiles']) == n, 'missing state-cap profile')
    for b, profile in enumerate(certificate['budget_profiles'], 1):
        ids = [i for i, p in enumerate(ps) if len(set(p)) <= b]
        maximal = [i for i in ids if not any(j != i and subset(ps[j], ps[i]) for j in ids)]
        rho = intersection([ps[i] for i in ids], n)
        chosen = profile['joint_witness']
        require(profile['state_cap'] == b and profile['feasible'] == ids, 'state cap')
        require(profile['maximal_information'] == maximal, 'information frontier')
        require(profile['joint_meet'] == list(rho), 'bounded joint information')
        require(profile['joint_classes'] == len(set(rho)), 'joint class count')
        require(all(i in ids for i in chosen), 'joint witness exceeds state cap')
        require(intersection([ps[i] for i in chosen], n) == rho, 'joint witness loses permitted information')
        require(len(chosen) <= len(set(rho))-1, 'joint menu exceeds proved bound')
    contexts = expected_translations(source)
    translations = set(contexts)
    entries = certificate['elementary_translations']
    require(len(entries) == len(translations), 'elementary translation count')
    for entry in entries:
        key = tuple(entry['map'])
        supplied = {(c['operation'], tuple(c['arguments'])) for c in entry['contexts']}
        require(key in contexts and contexts[key] == supplied, 'translation context coverage')
    require({tuple(t['map']) for t in entries} == translations, 'translation completeness')
    families = {frozenset([f]) for f in translations}
    if len(translations) > 1:
        families.add(frozenset(translations))
    observed = [frozenset(tuple(f) for f in a['maps']) for a in certificate['actions']]
    require(set(observed) == families and len(observed) == len(families), 'action families')
    for action in certificate['actions']:
        maps = action['maps']
        if len(maps) == 1:
            supplied = {(c['operation'], tuple(c['arguments'])) for c in action['contexts']}
            require(supplied == contexts[tuple(maps[0])], 'action context interpretation')
        else:
            require(action['contexts'] == 'all elementary translations', 'combined action interpretation')
        reach = [[int(i==j or any(f[i]==j for f in maps)) for j in range(n)] for i in range(n)]
        for z in range(n):
            for x in range(n):
                for y in range(n):
                    reach[x][y] |= reach[x][z] & reach[z][y]
        require(action['reach'] == reach, 'reachability matrix')
        p = action['mutual_labels']
        require(len(p) == n, 'number of mutual reachability labels')
        require(all((p[x] == p[y]) == bool(reach[x][y] and reach[y][x]) for x in range(n) for y in range(n)), 'mutual reachability classes')
        require(action['reach_is_equivalence'] == all(reach[x][y] == reach[y][x] for x in range(n) for y in range(n)), 'reachability equivalence flag')
        if len(maps) == 1 and len(set(maps[0])) == n:
            phase = action['phase']
            require(all(phase['cycles']) and len(phase['position']) == len(phase['cycle_id']) == n, 'phase shape')
            require(sorted(x for cyc in phase['cycles'] for x in cyc) == list(range(n)), 'phase coverage')
            for i, cycle in enumerate(phase['cycles']):
                for j, x in enumerate(cycle):
                    require(phase['cycle_id'][x] == i and phase['position'][x] == j, 'phase addressing')
                    require(maps[0][x] == cycle[(j+1)%len(cycle)], 'phase successor')
    require(('automorphisms' in certificate) == ('quotient_symmetry_orbits' in certificate), 'partial symmetry data')
    if 'automorphisms' in certificate:
        actual_aut = []
        for permutation in itertools.permutations(range(n)):
            if all(permutation[eval_op(op,n,args)] == eval_op(op,n,[permutation[x] for x in args])
                   for op in source['operations'] for args in itertools.product(range(n),repeat=op['arity'])):
                actual_aut.append(list(permutation))
        require(certificate['automorphisms'] == actual_aut, 'automorphism completeness')
        key_to_id = {p:i for i,p in enumerate(ps)}
        expected_orbits = set()
        for p in ps:
            orbit = set()
            for permutation in actual_aut:
                transported = [0]*n
                for x in range(n):
                    transported[permutation[x]] = p[x]
                orbit.add(key_to_id[normalized(transported)])
            expected_orbits.add(tuple(sorted(orbit)))
        require({tuple(xs) for xs in certificate['quotient_symmetry_orbits']} == expected_orbits, 'symmetry orbits')
    all_action = next((a for a in certificate['actions'] if {tuple(f) for f in a['maps']} == translations), None)
    return {'verified': True, 'source_states': n, 'partitions_checked': len(all_parts),
            'congruences': len(expected), 'quotient_size_counts': dict(sorted(Counter(len(set(p)) for p in ps).items())),
            'elementary_maps': len(translations),
            'full_action_mutual_classes': len(set(all_action['mutual_labels'])) if all_action else None,
            'full_action_mutual_partition_is_congruence': stable(source, all_action['mutual_labels']) if all_action else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('certificate', type=Path)
    args = parser.parse_args()
    report = verify(json.loads(args.source.read_text()), json.loads(args.certificate.read_text()))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
