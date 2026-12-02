#!/usr/bin/env python3
"""Untrusted exact certificate producer and explicit receipt compiler.

The standalone checker owns semantic interpretation and receipt materialization.
This producer independently solves rational quadratic programs by active sets
and derives infeasibility certificates by Fourier--Motzkin elimination. No
producer code is imported or run by the checker in ordinary verification mode.
"""
import argparse
import copy
from fractions import Fraction
import itertools
import json
import pathlib
import re
import subprocess
import sys
import tempfile


def q(value):
    if type(value) is int:
        return Fraction(value)
    if type(value) is not str or re.fullmatch(r'[+-]?[0-9]+(?:/[1-9][0-9]*)?', value) is None:
        raise ValueError('exact rational required')
    return Fraction(value)


def pairs(items):
    out = {}
    for k, v in items:
        if k in out:
            raise ValueError('duplicate JSON key')
        out[k] = v
    return out


def bad(value):
    raise ValueError('floating or nonfinite JSON number')


def read(path):
    return json.loads(pathlib.Path(path).read_text(encoding='utf-8'), object_pairs_hook=pairs, parse_float=bad, parse_constant=bad)


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def solve_square(M, rhs):
    """Independent Gauss--Jordan solver, or None for a singular square matrix."""
    n = len(rhs)
    rows = [list(row) + [v] for row, v in zip(M, rhs)]
    for j in range(n):
        p = next((i for i in range(j, n) if rows[i][j]), None)
        if p is None:
            return None
        rows[j], rows[p] = rows[p], rows[j]
        div = rows[j][j]
        rows[j] = [x / div for x in rows[j]]
        for i in range(n):
            if i != j:
                mul = rows[i][j]
                rows[i] = [x - mul * y for x, y in zip(rows[i], rows[j])]
    return [row[-1] for row in rows]


def farkas(A, b, n):
    m = len(A)
    rows = [(list(A[i]), b[i], [Fraction(int(i == j)) for j in range(m)]) for i in range(m)]
    for column in range(n - 1, -1, -1):
        pos = [r for r in rows if r[0][column] > 0]
        neg = [r for r in rows if r[0][column] < 0]
        new = [(a[:column], c, y) for a, c, y in rows if a[column] == 0]
        for a, c, y in pos:
            for d, e, z in neg:
                pa, nd = a[column], -d[column]
                new.append(([a[j] / pa + d[j] / nd for j in range(column)], c / pa + e / nd,
                            [u / pa + v / nd for u, v in zip(y, z)]))
        dedup = {}
        for a, c, y in new:
            scale = next((abs(t) for t in a if t), abs(c) if c else Fraction(1))
            a, c, y = [v / scale for v in a], c / scale, [v / scale for v in y]
            dedup[(tuple(a), c)] = (a, c, y)
        rows = list(dedup.values())
        for a, c, y in rows:
            if not any(a) and c < 0:
                return [str(v) for v in y]
    return None


def solve_qp(data):
    x = [q(v) for v in data['point']]
    n = len(x)
    w = [q(v) for v in data['weights']]
    A = [[q(v) for v in row] for row in data['A']]
    b = [q(v) for v in data['b']]
    if not n or len(w) != n or any(v <= 0 for v in w) or len(b) != len(A) or any(len(row) != n for row in A):
        raise ValueError('invalid QP dimensions or metric')
    m = len(A)
    for count in range(min(m, n) + 1):
        for active in itertools.combinations(range(m), count):
            gram = [[sum((A[i][k] * A[j][k] / (2 * w[k]) for k in range(n)), Fraction(0)) for j in active] for i in active]
            rhs = [dot(A[i], x) - b[i] for i in active]
            lam = solve_square(gram, rhs)
            if lam is None or any(v < 0 for v in lam):
                continue
            z = [x[k] - sum((v * A[i][k] for i, v in zip(active, lam)), Fraction(0)) / (2 * w[k]) for k in range(n)]
            if all(dot(row, z) <= bound for row, bound in zip(A, b)):
                all_lam = [Fraction(0)] * m
                for i, v in zip(active, lam):
                    all_lam[i] = v
                return {'status': 'feasible', 'point': [str(v) for v in z], 'multipliers': [str(v) for v in all_lam]}
    y = farkas(A, b, n)
    if y is None:
        raise ValueError('solver failed to produce a primal or dual certificate')
    return {'status': 'infeasible', 'multipliers': y}


def project_constraints(data, keep):
    A = [[q(v) for v in row] for row in data['A']]
    b = [q(v) for v in data['b']]
    n = len(data['point'])
    rows = list(zip(A, b))
    for column in range(n - 1, keep - 1, -1):
        positives = [(a, c) for a, c in rows if a[column] > 0]
        negatives = [(a, c) for a, c in rows if a[column] < 0]
        out = [(a[:column], c) for a, c in rows if a[column] == 0]
        for a, c in positives:
            for d, e in negatives:
                out.append(([a[j] / a[column] - d[j] / d[column] for j in range(column)], c / a[column] - e / d[column]))
        distinct = {}
        for a, c in out:
            scale = next((abs(v) for v in a if v), abs(c) if c else Fraction(1))
            key = tuple(v / scale for v in a) + (c / scale,)
            distinct[key] = (list(key[:-1]), key[-1])
        rows = [distinct[k] for k in sorted(distinct)]
    return [[str(v) for v in a] for a, _ in rows], [str(c) for _, c in rows]


def certificates(spec):
    result = {'atoms': {}, 'couplings': {}, 'squares': {}}
    points = {}
    for atom in spec['atoms']:
        data = copy.deepcopy(atom['data'])
        if atom['bind'] is not None:
            bind = atom['bind']
            if bind['source_key'] != 'point' or bind['target_key'] != 'point' or data.get('point', 'missing') is not None:
                raise ValueError('invalid point binding')
            data['point'] = points[bind['source']]
        kind = atom['kernel']
        if kind == 'polyhedral_repair':
            proof = solve_qp(data)
            result['atoms'][atom['id']] = proof
            if proof['status'] == 'feasible':
                points[atom['id']] = proof['point']
        elif kind == 'geometry':
            source = data['point'] if 'point' in data else data['points'][data['vertex']]
            points[atom['id']] = [str(q(v)) for v in source]
        elif kind == 'reader':
            p = [q(v) for v in data['point']]
            points[atom['id']] = [str(dot([q(v) for v in row], p) + q(c)) for row, c in zip(data['matrix'], data['offset'])]
    for task in spec['couplings']:
        if task['kind'] == 'polyhedron':
            data = {'A': task['A'], 'b': task['b'], 'point': [0] * task['n'], 'weights': [1] * task['n']}
            proof = solve_qp(data)
            result['couplings'][task['id']] = {k: v for k, v in proof.items() if k != ('multipliers' if proof['status'] == 'feasible' else 'point')}
    for task in spec['squares']:
        if task['kind'] == 'finite':
            continue
        proofs = []
        for point in task['points']:
            ambient = copy.deepcopy(task['region']); ambient['point'] = point
            left = solve_qp(ambient)
            if task['kind'] == 'projection':
                keep = task['keep']
                A, b = project_constraints(ambient, keep)
                other = {'A': A, 'b': b, 'point': point[:keep], 'weights': ambient['weights'][:keep]}
            elif task['kind'] == 'symmetry':
                other = copy.deepcopy(ambient)
                other['point'] = [str(dot([q(v) for v in row], [q(v) for v in point])) for row in task['matrix']]
            else:
                raise ValueError('unknown square kind')
            proofs.append({'ambient': left, 'other': solve_qp(other)})
        result['squares'][task['id']] = proofs
    return result


def compile_file(input_path, output_path):
    input_path = pathlib.Path(input_path).resolve()
    spec = read(input_path)
    proof_terms = certificates(spec)
    checker = pathlib.Path(__file__).resolve().with_name('checker.py')
    with tempfile.TemporaryDirectory(prefix='q91-compile-') as temp:
        proof_path = pathlib.Path(temp) / 'proofs.json'
        proof_path.write_text(dump(proof_terms), encoding='utf-8')
        process = subprocess.run([sys.executable, '-I', str(checker), str(input_path), str(proof_path), '--materialize'],
                                 capture_output=True, text=True, check=False)
        if process.returncode:
            raise ValueError('kernel rejected compiler proof terms: ' + process.stdout.strip() + process.stderr.strip())
        report = json.loads(process.stdout, object_pairs_hook=pairs, parse_float=bad, parse_constant=bad)
    pathlib.Path(output_path).write_text(dump(report) + '\n', encoding='utf-8')
    return {'compiled': True, 'root_sha256': report['root_sha256'], 'receipts': len(report['receipts'])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input'); parser.add_argument('output')
    args = parser.parse_args()
    try:
        print(dump(compile_file(args.input, args.output)))
        return 0
    except (ValueError, KeyError, TypeError, IndexError, ZeroDivisionError, OSError) as error:
        print(dump({'compiled': False, 'error': str(error)}))
        return 1


if __name__ == '__main__':
    sys.exit(main())
