#!/usr/bin/env python3
"""Explicit polynomial coordinate arithmetic for native target injection.

This adapter knows only a delivered 2-by-2 integer chart and the promised
translation/shear target shape. It performs no command search or recognition.
Every rejection supplies a nonzero coefficient violating that proved shape.
"""
from __future__ import annotations
import json
import argparse
from pathlib import Path
from geometry_reader import trim, shift, synthesize, clean


def norm(p):
    return {k: v for k, v in p.items() if v}


def parse(terms):
    out = {}
    for c, exponents in terms:
        if type(c) is not int or len(exponents) != 2 or any(
                type(e) is not int or e < 0 for e in exponents):
            raise ValueError('Expected integer coefficients and two natural exponents.')
        key = tuple(exponents)
        out[key] = out.get(key, 0) + c
    return norm(out)


def encode(p):
    return [[v, list(k)] for k, v in sorted(norm(p).items(), reverse=True)]


def plus(p, q):
    out = dict(p)
    for k, v in q.items():
        out[k] = out.get(k, 0) + v
    return norm(out)


def times(p, q):
    out = {}
    for (i, j), c in p.items():
        for (k, l), d in q.items():
            key = (i + k, j + l)
            out[key] = out.get(key, 0) + c * d
    return norm(out)


def scaled(p, c):
    return norm({k: c * v for k, v in p.items()})


def power(p, n):
    out = {(0, 0): 1}
    for _ in range(n):
        out = times(out, p)
    return out


def substitute(p, x, y):
    out = {}
    xp = {i: power(x, i) for i in {k[0] for k in p}}
    yp = {j: power(y, j) for j in {k[1] for k in p}}
    for (i, j), c in p.items():
        out = plus(out, scaled(times(xp[i], yp[j]), c))
    return out


X, Y = {(1, 0): 1}, {(0, 1): 1}


def lin(row):
    return plus(scaled(X, row[0]), scaled(Y, row[1]))


def inject_register_target(model, target):
    c = model['register_chart']['to_register']
    ci = model['register_chart']['from_register']
    raw = [parse(p) for p in target['map']]
    if len(raw) != 2:
        raise ValueError('A register target must specify two simultaneous polynomials.')
    in_chart = [substitute(p, lin(c[0]), lin(c[1])) for p in raw]
    transformed = [plus(scaled(in_chart[0], row[0]), scaled(in_chart[1], row[1]))
                   for row in ci]
    displacements = [plus(transformed[0], scaled(X, -1)),
                     plus(transformed[1], scaled(Y, -1))]
    evidence = {'native_target': target['map'],
                'substitute_native_input': [encode(p) for p in in_chart],
                'apply_inverse_chart': [encode(p) for p in transformed],
                'displacements': [encode(p) for p in displacements]}
    for key, coefficient in displacements[0].items():
        if key != (0, 0):
            return {'status': 'outside-generated-target-shape', 'evidence': evidence,
                    'obstruction': {'coordinate': 0, 'monomial_exponents': list(key),
                                    'coefficient': coefficient,
                                    'required': 'constant cursor displacement'}}
    for key, coefficient in displacements[1].items():
        if key[1]:
            return {'status': 'outside-generated-target-shape', 'evidence': evidence,
                    'obstruction': {'coordinate': 1, 'monomial_exponents': list(key),
                                    'coefficient': coefficient,
                                    'required': 'increment independent of second coordinate'}}
    a = -displacements[0].get((0, 0), 0)
    r = [0] * (1 + max((key[0] for key in displacements[1]), default=0))
    for (i, _), coefficient in displacements[1].items():
        r[i] = coefficient
    q = shift(trim(r), a)
    return {'status': 'injected', 'a': a, 'q_coefficients': q, 'evidence': evidence,
            'argument_translation': {'native_increment_coefficients': trim(r),
                                     'translate_by': a,
                                     'function_increment_coefficients': q}}


def native_target_from_readback(model, a, q):
    """Expand the native map decoded from an endpoint and calibrated scales."""
    c = model['register_chart']['to_register']
    ci = model['register_chart']['from_register']
    x, y = lin(ci[0]), lin(ci[1])
    xp = plus(x, {(0, 0): -a})
    yq = dict(y)
    for degree, coefficient in enumerate(q):
        yq = plus(yq, scaled(power(xp, degree), coefficient))
    raw = [plus(scaled(xp, row[0]), scaled(yq, row[1])) for row in c]
    return {'state_variables': ['u', 'v'], 'map': [encode(p) for p in raw]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model')
    parser.add_argument('target')
    parser.add_argument('--output')
    args = parser.parse_args()
    model = json.loads(Path(args.model).read_text())
    target = json.loads(Path(args.target).read_text())
    result = inject_register_target(model, target)
    if result['status'] == 'injected':
        result['geometric_construction'] = synthesize(
            model, result['a'], result['q_coefficients'])
    text = json.dumps(clean(result), indent=2) + '\n'
    if args.output:
        Path(args.output).write_text(text)
    else:
        print(text, end='')


if __name__ == '__main__':
    main()
