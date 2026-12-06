#!/usr/bin/env python3
"""Two comparison baselines: native polynomial composition and a prepared solver.

Neither is used by geometry_reader. The prepared solver is explicitly given
the winning operator interpretation. It is a strong algebraic comparator, not
an independent discovery algorithm.
"""
from __future__ import annotations
import argparse
from fractions import Fraction
import json
from math import comb
from pathlib import Path
import sympy as sp


def parse_source(source):
    names = source.get('state_variables', source.get('variables'))
    variables = sp.symbols(' '.join(names), seq=True)
    commands = {}
    for name, vector in source['commands'].items():
        commands[name] = tuple(sp.expand(sum(
            int(c) * sp.prod(x ** int(e) for x, e in zip(variables, powers))
            for c, powers in polynomial)) for polynomial in vector)
    return variables, commands


def substitute_map(after, before, variables):
    assignment = dict(zip(variables, before))
    return tuple(sp.expand(p.subs(assignment, simultaneous=True)) for p in after)


def native_history(source, runs):
    variables, commands = parse_source(source)
    inverses = {}
    for a, b in source.get('inverse_pairs', []):
        inverses[a], inverses[b] = b, a
    result = tuple(variables)
    compositions = 0
    for name, exponent in runs:
        if exponent < 0:
            name, exponent = inverses[name], -exponent
        power = commands[name]
        while exponent:
            if exponent & 1:
                result = substitute_map(power, result, variables)
                compositions += 1
            exponent //= 2
            if exponent:
                power = substitute_map(power, power, variables)
                compositions += 1
    return {'variables': variables, 'map': result,
            'polynomial_map_compositions': compositions}


def coefficients(expr, x):
    p = sp.Poly(sp.expand(expr), x)
    degree = max(0, p.degree())
    return [int(p.nth(i)) for i in range(degree + 1)]


def operator_history(p_coefficients, runs):
    x = sp.Symbol('X')
    p = sum(int(c) * x ** i for i, c in enumerate(p_coefficients))
    a, q, shifts, additions = 0, sp.Integer(0), 0, 0
    for name, exponent in runs:
        if name.islower():
            name, exponent = name.upper(), -exponent
        if name == 'A':
            a += exponent
            q = sp.expand(q.subs(x, x + exponent))
            shifts += 1
        elif name == 'B':
            q = sp.expand(q + exponent * p)
            additions += 1
        else:
            raise ValueError(name)
    return {'a': a, 'q_coefficients': coefficients(q, x),
            'polynomial_shifts': shifts, 'polynomial_additions': additions}


def prepared_membership(p_coefficients, a, q_coefficients):
    x = sp.Symbol('X')
    p = sp.Poly(sum(int(c) * x ** i for i, c in enumerate(p_coefficients)), x, domain=sp.QQ)
    q = sp.Poly(sum(int(c) * x ** i for i, c in enumerate(q_coefficients)), x, domain=sp.QQ)
    if p.is_zero:
        raise ValueError('The prepared comparison assumes p is nonzero.')
    degree = int(p.degree())
    if not q.is_zero and q.degree() > degree:
        return {'status': 'impossible', 'reason': 'degree'}
    basis = [p]
    for _ in range(degree):
        last = basis[-1].as_expr()
        basis.append(sp.Poly(sp.expand(last.subs(x, x + 1) - last), x, domain=sp.QQ))
    residual = q
    weights = []
    for g in basis:
        z = residual.nth(g.degree()) / g.LC()
        weights.append(z)
        residual -= g.mul_ground(z)
    assert residual.is_zero
    if any(z.q != 1 for z in weights):
        return {'status': 'impossible', 'reason': 'difference-lattice',
                'rational_coefficients': [str(z) for z in weights]}
    z = [int(t) for t in weights]
    pulses = [sum((-1) ** (j - k) * comb(j, k) * z[j]
                  for j in range(k, degree + 1)) for k in range(degree + 1)]
    runs = [['A', a]]
    for k, amount in enumerate(pulses):
        if k:
            runs.append(['A', -1])
        runs.append(['B', amount])
    runs.append(['A', degree])
    compact = []
    for name, amount in runs:
        if not amount:
            continue
        if compact and compact[-1][0] == name:
            compact[-1][1] += amount
            if compact[-1][1] == 0:
                compact.pop()
        else:
            compact.append([name, amount])
    return {'status': 'constructed', 'difference_basis': [coefficients(g.as_expr(), x) for g in basis],
            'integer_coefficients': z, 'pulse_coefficients': pulses,
            'witness_runs': compact,
            'unit_command_count': sum(abs(t) for _, t in compact)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=['native', 'prepared', 'construct'])
    parser.add_argument('source_or_model')
    parser.add_argument('request')
    args = parser.parse_args()
    source = json.loads(Path(args.source_or_model).read_text())
    request = json.loads(Path(args.request).read_text())
    if args.kind == 'native':
        result = native_history(source, request['runs'])
        result = {**result, 'variables': [str(v) for v in result['variables']],
                  'map': [str(p) for p in result['map']]}
    elif args.kind == 'prepared':
        result = operator_history(source['calibration']['p_coefficients'], request['runs'])
    else:
        result = prepared_membership(source['calibration']['p_coefficients'],
                                     request['a'], request['q_coefficients'])
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
