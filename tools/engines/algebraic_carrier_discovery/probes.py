"""Deterministic opaque finite specifications; no constructors are imported by discovery."""
from itertools import permutations, product
from pathlib import Path
import argparse
import json
import random


def var(i):
    return ['v', i]


def term(symbol, *arguments):
    return ['op', symbol, *arguments]


def equation(variables, left, right):
    return {'variables': variables, 'left': left, 'right': right}


def specification(n, operations=(), relations=(), equations=()):
    return {'schema': 'q105.spec/1', 'elements': [f'e{i}' for i in range(n)],
            'operations': list(operations), 'relations': list(relations),
            'equations': list(equations)}


def group_spec(elements, multiply):
    index = {a: i for i, a in enumerate(elements)}
    n = len(elements)
    table = [index[multiply(a, b)] for a in elements for b in elements]
    identity = next(e for e in range(n)
                    if all(table[e*n+a] == a == table[a*n+e] for a in range(n)))
    inverses = [next(b for b in range(n)
                     if table[a*n+b] == identity == table[b*n+a]) for a in range(n)]
    x, y, z = var(0), var(1), var(2)
    unit = term('u')
    return specification(n,
        [{'symbol': 'm', 'arity': 2, 'table': table},
         {'symbol': 'i', 'arity': 1, 'table': inverses},
         {'symbol': 'u', 'arity': 0, 'table': [identity]}], equations=[
            equation(3, term('m', term('m', x, y), z), term('m', x, term('m', y, z))),
            equation(1, term('m', unit, x), x),
            equation(1, term('m', x, unit), x),
            equation(1, term('m', x, term('i', x)), unit),
            equation(1, term('m', term('i', x), x), unit)])


def symmetric(degree):
    return group_spec(list(permutations(range(degree))),
                      lambda a, b: tuple(a[b[i]] for i in range(degree)))


def dihedral_times_c2(rotation_order=6):
    elements = list(product(range(rotation_order), range(2), range(2)))
    def multiply(a, b):
        return ((a[0] + (-1 if a[1] else 1)*b[0]) % rotation_order,
                (a[1]+b[1]) % 2, (a[2]+b[2]) % 2)
    return group_spec(elements, multiply)


def elementary_abelian(prime, rank):
    elements = list(product(range(prime), repeat=rank))
    return group_spec(elements, lambda a, b: tuple((x+y) % prime for x, y in zip(a, b)))


def lattice_from_order(elements, leq):
    n = len(elements)
    relation = [[bool(leq(x, y)) for y in elements] for x in elements]
    meet, join = [], []
    for a in range(n):
        for b in range(n):
            lower = [c for c in range(n) if relation[c][a] and relation[c][b]]
            upper = [c for c in range(n) if relation[a][c] and relation[b][c]]
            meet.append(next(c for c in lower if all(relation[t][c] for t in lower)))
            join.append(next(c for c in upper if all(relation[c][t] for t in upper)))
    x, y, z = var(0), var(1), var(2)
    laws = []
    for symbol in ('a', 'b'):
        laws.extend([
            equation(1, term(symbol, x, x), x),
            equation(2, term(symbol, x, y), term(symbol, y, x)),
            equation(3, term(symbol, term(symbol, x, y), z), term(symbol, x, term(symbol, y, z)))])
    laws.extend([
        equation(2, term('a', x, term('b', x, y)), x),
        equation(2, term('b', x, term('a', x, y)), x)])
    return specification(n,
        [{'symbol': 'a', 'arity': 2, 'table': meet},
         {'symbol': 'b', 'arity': 2, 'table': join}],
        [{'symbol': 'c', 'arity': 2, 'table': [int(v) for row in relation for v in row]}], laws)


def chain_product(lengths):
    elements = list(product(*(range(k) for k in lengths)))
    return lattice_from_order(elements, lambda a, b: all(x <= y for x, y in zip(a, b)))


def m3_times_chain(length=2):
    elements = list(product(range(5), range(length)))
    def m3_le(a, b):
        return a == b or a == 0 or b == 4
    return lattice_from_order(elements, lambda a, b: m3_le(a[0], b[0]) and a[1] <= b[1])


def n5():
    def le(a, b):
        return a == b or a == 0 or b == 4 or (a == 1 and b == 2)
    return lattice_from_order(list(range(5)), le)


def projective_plane(prime):
    points = []
    for point in product(range(prime), repeat=3):
        if not any(point):
            continue
        first = next(x for x in point if x)
        inverse = pow(first, -1, prime)
        normalized = tuple(x*inverse % prime for x in point)
        if normalized not in points:
            points.append(normalized)
    def collinear(a, b, c):
        determinant = (a[0]*(b[1]*c[2]-b[2]*c[1])
                       - a[1]*(b[0]*c[2]-b[2]*c[0])
                       + a[2]*(b[0]*c[1]-b[1]*c[0]))
        return int(determinant % prime == 0)
    return specification(len(points), relations=[
        {'symbol': 'r', 'arity': 3,
         'table': [collinear(a, b, c) for a in points for b in points for c in points]}])


def coupled_relation():
    spec = elementary_abelian(2, 2)
    # Every proper quotient projection of this 3-element set is surjective.
    # Its inverse image from any family of nontrivial proper quotients is all A.
    spec['relations'].append({'symbol': 'r', 'arity': 1, 'table': [1, 1, 1, 0]})
    return spec


def dihedral_quandle(n=8):
    x, y, z = var(0), var(1), var(2)
    return specification(n, [{'symbol': 'r', 'arity': 2,
                             'table': [(2*b-a) % n for a in range(n) for b in range(n)]}],
        equations=[equation(1, term('r', x, x), x),
                   equation(2, term('r', term('r', x, y), y), x),
                   equation(3, term('r', term('r', x, y), z),
                            term('r', term('r', x, z), term('r', y, z)))])


def rename(spec, seed):
    """Transport every table and term along independent random bijections."""
    rng = random.Random(seed)
    n = len(spec['elements'])
    old_to_new = list(range(n))
    rng.shuffle(old_to_new)
    symbols = [o['symbol'] for o in spec['operations']] + [r['symbol'] for r in spec['relations']]
    tokens = rng.sample(range(1 << 30), len(symbols)+n)
    renaming = {s: f'q{tokens[i]:x}' for i, s in enumerate(symbols)}
    def translated_term(t):
        if t[0] == 'v':
            return list(t)
        return ['op', renaming[t[1]], *(translated_term(x) for x in t[2:])]
    def tables(records, is_relation):
        result = []
        for rec in records:
            table = [0]*len(rec['table'])
            for address, args in enumerate(product(range(n), repeat=rec['arity'])):
                new_address = 0
                for a in args:
                    new_address = new_address*n + old_to_new[a]
                value = rec['table'][address]
                table[new_address] = value if is_relation else old_to_new[value]
            result.append({'symbol': renaming[rec['symbol']], 'arity': rec['arity'], 'table': table})
        rng.shuffle(result)
        return result
    labels = [None]*n
    for old, new in enumerate(old_to_new):
        labels[new] = f'z{tokens[len(symbols)+old]:x}'
    return {'schema': 'q105.spec/1', 'elements': labels,
            'operations': tables(spec['operations'], False),
            'relations': tables(spec['relations'], True),
            'equations': [{'variables': e['variables'], 'left': translated_term(e['left']),
                           'right': translated_term(e['right'])} for e in spec['equations']]}


def all_probes(include_stress=False):
    constructors = [
        ('s4', lambda: symmetric(4)),
        ('chain3x4', lambda: chain_product([3, 4])),
        ('boolean4', lambda: chain_product([2]*4)),
        ('m3xc2', m3_times_chain),
        ('n5', n5),
        ('fano', lambda: projective_plane(2)),
        ('pg23', lambda: projective_plane(3)),
        ('d6xc2', dihedral_times_c2),
        ('coupled', coupled_relation),
        ('affine3x3', lambda: elementary_abelian(3, 2)),
        ('r8_affine_obstruction', dihedral_quandle)]
    if include_stress:
        constructors.extend([('boolean6', lambda: chain_product([2]*6)),
                             ('pg25', lambda: projective_plane(5)),
                             ('affine2power6', lambda: elementary_abelian(2, 6))])
    return {name: rename(constructor(), 105000+i) for i, (name, constructor) in enumerate(constructors)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--stress', action='store_true')
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    for name, spec in all_probes(args.stress).items():
        (args.directory/(name+'.json')).write_text(json.dumps(spec, indent=2)+'\n')


if __name__ == '__main__':
    main()
