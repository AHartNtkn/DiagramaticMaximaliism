#!/usr/bin/env python3
"""Exact reader for signed-column apparatuses; no native source evaluator.

The delivered model supplies calibrated polynomial scales, command labels and
an optional integer coordinate chart. This module uses only rational arithmetic,
integer binomial weights, signed strip accumulation and contour reading.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
from math import comb, gcd, lcm
import json
from pathlib import Path


def binom(n: int, k: int) -> int:
    """Generalized integer binomial coefficient, including negative n."""
    if k < 0:
        return 0
    out = 1
    for j in range(1, k + 1):
        out = out * (n - j + 1) // j
    return out


def trim(p):
    out = list(p) or [0]
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def add(p, q):
    return trim([(p[i] if i < len(p) else 0) +
                 (q[i] if i < len(q) else 0)
                 for i in range(max(len(p), len(q)))])


def scale(p, c):
    return trim([c * x for x in p])


def shift(p, a):
    """Read a calibrated polynomial scale after translating its origin by a."""
    out = [0] * len(p)
    for j, c in enumerate(p):
        for k in range(j + 1):
            out[k] += c * comb(j, k) * a ** (j - k)
    return trim(out)


def evaluate(p, x):
    y = 0
    for c in reversed(p):
        y = y * x + c
    return y


def fraction_json(x):
    x = Fraction(x)
    return x.numerator if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def clean(value):
    if isinstance(value, Fraction):
        return fraction_json(value)
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    return value


def validate_model(model):
    p = model['calibration']['p_coefficients']
    if not p or any(type(c) is not int for c in p) or trim(p) != p:
        raise ValueError('Calibration must be a normalized integer polynomial.')
    if p == [0] or model['degree'] != len(p) - 1:
        raise ValueError('This apparatus requires a nonzero calibrated polynomial.')
    if model.get('geometry') != 'signed-column-binomial-moments':
        raise ValueError('Unrecognized apparatus protocol.')
    return model


def empty(model):
    return {'a': 0, 'b': 0, 'moments': [0] * model['degree']}


def normalize_runs(runs):
    """Runs are [A or B, signed integer]; a,b are inverse aliases."""
    out = []
    if isinstance(runs, str):
        runs = [[c, 1] for c in runs if not c.isspace()]
    for symbol, power in runs:
        if symbol not in 'AaBb' or len(symbol) != 1 or type(power) is not int:
            raise ValueError('A run needs A, a, B or b and an integer power.')
        sign = -1 if symbol.islower() else 1
        symbol, power = symbol.upper(), power * sign
        if power == 0:
            continue
        if out and out[-1][0] == symbol:
            out[-1][1] += power
            if out[-1][1] == 0:
                out.pop()
        else:
            out.append([symbol, power])
    return out


def append_run(state, symbol, power):
    a, b, old = state['a'], state['b'], state['moments']
    if symbol == 'A':
        weights = [binom(a + power, k + 1) - binom(a, k + 1)
                   for k in range(len(old))]
        delta = [b * w for w in weights]
        result = {'a': a + power, 'b': b,
                  'moments': [x + y for x, y in zip(old, delta)]}
        act = {'act': 'horizontal signed strip', 'from_column': a,
               'to_column': a + power, 'signed_height': b,
               'binomial_column_sums': weights, 'moment_changes': delta}
    elif symbol == 'B':
        result = {'a': a, 'b': b + power, 'moments': list(old)}
        act = {'act': 'vertical segment', 'at_column': a,
               'from_height': b, 'to_height': b + power,
               'moment_changes': [0] * len(old)}
    else:
        raise ValueError('Use normalized A/B run symbols.')
    return result, act


def read_history(model, runs):
    runs = normalize_runs(runs)
    state = empty(model)
    trace = []
    for symbol, power in runs:
        before = state
        state, act = append_run(state, symbol, power)
        trace.append({'run': [symbol, power], 'before': before,
                      **act, 'after': state})
    return {'state': state, 'runs': runs, 'trace': trace,
            'normalized_columns': columns(state),
            'native_readback': readback(model, state),
            'cost': {'run_count': len(runs),
                     'unit_command_count': sum(abs(k) for _, k in runs),
                     'moment_layers': model['degree'],
                     'displayed_strip_updates': sum(s == 'A' for s, _ in runs),
                     'binomial_weight_entries': model['degree'] *
                         sum(s == 'A' for s, _ in runs)}}


def columns(state):
    """Unique integer signed heights in columns 0,...,D-1 with these moments."""
    nu = state['moments']
    h = [0] * len(nu)
    for k in reversed(range(len(nu))):
        h[k] = nu[k] - sum(binom(j, k) * h[j]
                          for j in range(k + 1, len(nu)))
    return h


def state_from_columns(a, b, heights):
    return {'a': a, 'b': b,
            'moments': [sum(h * binom(j, k) for j, h in enumerate(heights))
                        for k in range(len(heights))]}


def calibration_columns(model, a):
    """Printed scales for endpoint B and each normalized signed column."""
    p = model['calibration']['p_coefficients']
    return [p] + [add(shift(p, a - j), scale(shift(p, a - j - 1), -1))
                  for j in range(model['degree'])]


def readback(model, state):
    h = columns(state)
    scales = calibration_columns(model, state['a'])
    weights = [state['b']] + h
    q = [0]
    terms = []
    for weight, ruler in zip(weights, scales):
        term = scale(ruler, weight)
        q = add(q, term)
        terms.append({'signed_height': weight, 'calibrated_scale': ruler,
                      'contribution': term})
    return {'function_shift': state['a'], 'q_coefficients': q,
            'calibration_terms': terms}


def compose(left, right):
    """Translate the second path to the first endpoint, then glue."""
    if len(left['moments']) != len(right['moments']):
        raise ValueError('Moment layer counts differ.')
    a, b = left['a'], left['b']
    c, d = right['a'], right['b']
    nu = []
    trace = []
    for k, x in enumerate(left['moments']):
        translated = sum(binom(a, k - j) * right['moments'][j]
                         for j in range(k + 1))
        base_strip = b * (binom(a + c, k + 1) - binom(a, k + 1))
        nu.append(x + translated + base_strip)
        trace.append({'layer': k, 'left': x, 'translated_right': translated,
                      'strip_below_translated_path': base_strip, 'sum': nu[-1]})
    return {'state': {'a': a + c, 'b': b + d, 'moments': nu},
            'trace': trace}


def invert(state):
    a, b, nu = state['a'], state['b'], state['moments']
    rhs = [-x + b * binom(a, k + 1) for k, x in enumerate(nu)]
    return {'a': -a, 'b': -b,
            'moments': [sum(binom(-a, k - j) * rhs[j] for j in range(k + 1))
                        for k in range(len(nu))]}


def inverse_matrix(matrix):
    n = len(matrix)
    rows = [[Fraction(x) for x in row] +
            [Fraction(i == j) for j in range(n)]
            for i, row in enumerate(matrix)]
    trace = []
    for col in range(n):
        pivot = next((i for i in range(col, n) if rows[i][col]), None)
        if pivot is None:
            raise ValueError('Calibrated scales are not independent.')
        if pivot != col:
            rows[col], rows[pivot] = rows[pivot], rows[col]
            trace.append({'act': 'swap balance rows', 'rows': [col, pivot]})
        divisor = rows[col][col]
        rows[col] = [x / divisor for x in rows[col]]
        trace.append({'act': 'divide balance row', 'row': col,
                      'divisor': divisor, 'result': list(rows[col])})
        for i in range(n):
            if i == col or not rows[i][col]:
                continue
            multiplier = rows[i][col]
            rows[i] = [x - multiplier * y for x, y in zip(rows[i], rows[col])]
            trace.append({'act': 'subtract scaled balance row', 'row': i,
                          'source_row': col, 'multiplier': multiplier,
                          'result': list(rows[i])})
    return [row[n:] for row in rows], trace


def contour_word(a, b, heights):
    """Read oriented rectangle boundaries, then the endpoint segments."""
    out = []
    for j, h in enumerate(heights):
        if h:
            out.extend([['A', j], ['B', h], ['A', 1],
                        ['B', -h], ['A', -j - 1]])
    out.extend([['A', a], ['B', b]])
    return normalize_runs(out)


def synthesize(model, a, q):
    if type(a) is not int or any(type(c) is not int for c in q):
        raise ValueError('Native target shift and coefficients must be integers.')
    q = trim(q)
    d = model['degree']
    if len(q) > d + 1:
        return {'status': 'impossible', 'target': {'a': a, 'q': q},
                'obstruction': {'kind': 'degree', 'allowed_degree': d,
                                'offending_degree': len(q) - 1,
                                'coefficient': q[-1]}}
    scales = calibration_columns(model, a)
    matrix = [[s[k] if k < len(s) else 0 for s in scales]
              for k in range(d + 1)]
    inverse, balance_trace = inverse_matrix(matrix)
    target = q + [0] * (d + 1 - len(q))
    weights = [sum(x * y for x, y in zip(row, target)) for row in inverse]
    reading_trace = [{'weight_index': i, 'rational_scale': row,
                      'target_coefficients': target, 'reading': weight}
                     for i, (row, weight) in enumerate(zip(inverse, weights))]
    result = {'target': {'a': a, 'q': q}, 'calibration_matrix': matrix,
              'balance_trace': balance_trace, 'reading_trace': reading_trace,
              'rational_heights': weights}
    for i, w in enumerate(weights):
        if w.denominator != 1:
            denominator = lcm(*(x.denominator for x in inverse[i]))
            numerator_row = [int(x * denominator) for x in inverse[i]]
            numerator = sum(x * y for x, y in zip(numerator_row, target))
            result.update(status='impossible', obstruction={
                'kind': 'integer-height', 'weight_index': i,
                'integer_coefficient_row': numerator_row,
                'modulus': denominator, 'target_dot_product': numerator,
                'residue': numerator % denominator,
                'required_residue': 0})
            return result
    ints = [int(w) for w in weights]
    b, heights = ints[0], ints[1:]
    state = state_from_columns(a, b, heights)
    word = contour_word(a, b, heights)
    result.update(status='constructed', state=state, signed_column_heights=heights,
                  witness_runs=word,
                  unit_command_count=sum(abs(k) for _, k in word),
                  contour_trace=[{'column': j, 'signed_height': h,
                                  'contour': [['A', j], ['B', h], ['A', 1],
                                              ['B', -h], ['A', -j - 1]]}
                                 for j, h in enumerate(heights) if h],
                  native_readback=readback(model, state))
    return result


def apply_to_function(model, state, polynomial):
    q = readback(model, state)['q_coefficients']
    return add(shift(polynomial, state['a']), q)


def apply_to_register(model, state, uv):
    chart = model.get('register_chart')
    if chart is None:
        raise ValueError('No native register chart was certified for this model.')
    c, ci = chart['to_register'], chart['from_register']
    x, y = [sum(k * v for k, v in zip(row, uv)) for row in ci]
    a = state['a']
    q = readback(model, state)['q_coefficients']
    result_xy = [x - a, y + evaluate(q, x - a)]
    return {'native_input': list(uv), 'chart_input': [x, y],
            'chart_output': result_xy,
            'native_output': [sum(k * v for k, v in zip(row, result_xy))
                              for row in c],
            'readback_argument': x - a, 'q_coefficients': q}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['read', 'construct', 'compose'])
    parser.add_argument('model')
    parser.add_argument('request')
    parser.add_argument('--output')
    args = parser.parse_args()
    model = validate_model(json.loads(Path(args.model).read_text()))
    request = json.loads(Path(args.request).read_text())
    if args.operation == 'read':
        result = read_history(model, request['runs'])
        if 'register_input' in request:
            result['register_application'] = apply_to_register(
                model, result['state'], request['register_input'])
        if 'function_input' in request:
            result['function_application'] = apply_to_function(
                model, result['state'], request['function_input'])
    elif args.operation == 'construct':
        result = synthesize(model, request['a'], request['q_coefficients'])
    else:
        left = read_history(model, request['left'])
        right = read_history(model, request['right'])
        result = compose(left['state'], right['state'])
        result['native_readback'] = readback(model, result['state'])
    output = json.dumps(clean(result), indent=2) + '\n'
    if args.output:
        Path(args.output).write_text(output)
    else:
        print(output, end='')


if __name__ == '__main__':
    main()
