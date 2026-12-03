#!/usr/bin/env python3
"""Independent exact checker for affine point and interval certificates; does not import the compiler.

The checker verifies projection steps, semantic equivalence of the retained
inequalities, strict interior and facet witnesses, the derived normal classes,
and every scalar mark. Its feasibility checker is an independent implementation
of strict Fourier elimination used only to validate implication claims.
"""
from __future__ import annotations

import argparse
import json
import math
from fractions import Fraction as F
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def dot(a, x):
    return sum((u * v for u, v in zip(a, x)), F(0))


def parse_rows(rows, dimension):
    parsed = []
    for row in rows:
        a = tuple(F(t) for t in row['a'])
        require(len(a) == dimension, 'inequality dimension mismatch')
        parsed.append((a, F(row['b']), bool(row.get('strict', False))))
    return parsed


def canonical_rows(rows):
    """Normalize oriented normals and retain their tightest bound."""
    by_normal = {}
    contradiction = None
    for a, b, strict in rows:
        if not any(a):
            if b < 0 or (b == 0 and strict):
                contradiction = (tuple(F(0) for _ in a), F(-1), False)
            continue
        scale_den = math.lcm(*(v.denominator for v in a))
        ints = [int(v * scale_den) for v in a]
        divisor = math.gcd(*(abs(v) for v in ints))
        key = tuple(v // divisor for v in ints)
        bound = b * F(scale_den, divisor)
        previous = by_normal.get(key)
        if previous is None or bound < previous[0]:
            by_normal[key] = (bound, strict)
        elif bound == previous[0]:
            by_normal[key] = (bound, strict or previous[1])
    if contradiction is not None:
        return [contradiction]
    return [(tuple(F(v) for v in key), b, s)
            for key, (b, s) in sorted(by_normal.items())]


def eliminate(rows, index):
    less, greater, unchanged = [], [], []
    for a, b, strict in rows:
        entry = a[index]
        rest = a[:index] + a[index + 1:]
        if entry < 0:
            less.append((rest, b, strict, -entry))
        elif entry > 0:
            greater.append((rest, b, strict, entry))
        else:
            unchanged.append((rest, b, strict))
    for a, b, s, scale in less:
        for c, e, t, other_scale in greater:
            unchanged.append((tuple(u / scale + v / other_scale
                                    for u, v in zip(a, c)),
                              b / scale + e / other_scale, s or t))
    return canonical_rows(unchanged)


def feasible(rows, dimension):
    current = canonical_rows(rows)
    for dimension_now in range(dimension, 0, -1):
        current = eliminate(current, dimension_now - 1)
    return all(b > 0 if strict else b >= 0 for a, b, strict in current)


def entails(rows, target, dimension):
    a, b, strict = target
    require(not strict, 'only closed target inequalities are admitted')
    return not feasible(rows + [(tuple(-v for v in a), -b, True)], dimension)


def direction_and_bound(a, b):
    den = math.lcm(*(v.denominator for v in a))
    ints = [int(v * den) for v in a]
    divisor = math.gcd(*(abs(v) for v in ints))
    key = tuple(v // divisor for v in ints)
    bound = b * F(den, divisor)
    orientation = next(v for v in key if v)
    return (key, None, bound) if orientation > 0 else (
        tuple(-v for v in key), -bound, None)


def expected_panels(facets):
    groups = {}
    for a, b, strict in facets:
        require(not strict and any(a), 'facet must be a nonconstant closed halfspace')
        normal, lower, upper = direction_and_bound(a, b)
        lo, hi = groups.get(normal, (None, None))
        if lower is not None:
            lo = lower if lo is None else max(lo, lower)
        if upper is not None:
            hi = upper if hi is None else min(hi, upper)
        groups[normal] = (lo, hi)
    answer = []
    for normal, (lo, hi) in sorted(groups.items()):
        if lo is None or hi is None:
            kind = 'order'
        elif lo == -hi and hi > 0:
            kind = 'overlap'
        else:
            require(lo < hi, 'full dimension excludes zero-width or empty bands')
            kind = 'point_interval'
        answer.append((normal, lo, hi, kind))
    return answer


def decode_panels(panels):
    decoded = []
    for p in panels:
        normal = tuple(F(t) for t in p['normal'])
        require(all(t.denominator == 1 for t in normal), 'noninteger canonical normal')
        decoded.append((tuple(int(t) for t in normal),
                        None if p['lower'] is None else F(p['lower']),
                        None if p['upper'] is None else F(p['upper']), p['kind']))
    return decoded


def geometric_bounds(panel, left_marks, right_marks):
    """Return actual endpoint comparisons, not a call to the source predicate."""
    normal, lo, hi, kind = panel
    left = {key: F(value) for key, value in left_marks.items()}
    right = {key: F(value) for key, value in right_marks.items()}
    if kind == 'overlap':
        return [('upper', right['lo'], left['hi']),
                ('lower', left['lo'], right['hi'])]
    if kind == 'point_interval':
        return [('lower', left['lo'], right['point']),
                ('upper', right['point'], left['hi'])]
    if hi is not None:
        return [('upper', right['point'], left['threshold'])]
    return [('lower', left['threshold'], right['point'])]


def check(source, certificate, exhaustive_pairs=False):
    require(certificate['source'] == source, 'certificate is not bound to the supplied source')
    d, m = source['dimension'], source['auxiliary_dimension']
    require(type(d) is int and d > 0 and type(m) is int and m >= 0,
            'invalid dimensions')
    if 'panel_budget' in source:
        require(type(source['panel_budget']) is int and source['panel_budget'] >= 0,
                'panel budget must be a nonnegative integer')
    original = parse_rows(source['inequalities'], d + m)
    require(not any(s for a, b, s in original), 'source must use closed inequalities')
    stages = certificate['projection_stages']
    require(len(stages) == m + 1, 'wrong number of projection stages')
    require(canonical_rows(parse_rows(stages[0], d + m)) == canonical_rows(original),
            'projection start differs from source')
    current = canonical_rows(original)
    for step in range(1, m + 1):
        current = eliminate(current, d + m - step)
        supplied = canonical_rows(parse_rows(stages[step], d + m - step))
        require(supplied == current, f'projection stage {step} omits or adds constraints')
    status = certificate['status']
    if status == 'empty':
        require(not feasible(current, d), 'incorrect empty status')
        return {'status': status, 'projection_steps': m}
    if status == 'lower_dimensional':
        require(feasible(current, d), 'lower-dimensional status used for an empty set')
        require(not feasible([(a, b, True) for a, b, s in current if any(a)], d),
                'claimed lower-dimensional set has a strict interior')
        return {'status': status, 'projection_steps': m}
    require(status in ('full_dimensional', 'all_space'), 'unrecognized status')
    facets = parse_rows(certificate['facets'], d)
    require(not any(s for a, b, s in facets), 'strict facet')
    require(len(canonical_rows(facets)) == len(facets), 'duplicate/redundant parallel facet')
    for row in facets:
        require(entails(current, row, d), 'new facet is not implied by projection')
    for row in current:
        require(entails(facets, row, d), 'facets discard a required source constraint')
    p = tuple(F(t) for t in certificate['interior'])
    require(len(p) == d and all(dot(a, p) < b for a, b, s in facets),
            'strict interior certificate fails')
    witnesses = certificate['outside_witnesses']
    require(len(witnesses) == len(facets), 'missing facet witness')
    seen = set()
    boundary_points = []
    for witness in witnesses:
        i = witness['facet']
        require(isinstance(i, int) and 0 <= i < len(facets) and i not in seen,
                'invalid facet witness index')
        seen.add(i)
        q = tuple(F(t) for t in witness['point'])
        require(len(q) == d, 'outside witness dimension')
        require(all(dot(a, q) <= b for j, (a, b, s) in enumerate(facets) if j != i),
                'outside witness violates another facet')
        a, b, strict = facets[i]
        require(dot(a, q) > b, 'outside witness does not violate its facet')
        t = (b - dot(a, p)) / (dot(a, q) - dot(a, p))
        boundary = tuple((1-t)*u + t*v for u, v in zip(p, q))
        require(dot(a, boundary) == b, 'interpolated facet equality fails')
        require(all(dot(c, boundary) < e for j, (c, e, s) in enumerate(facets) if j != i),
                'interpolated point is not strictly within the other halfspaces')
        boundary_points.append({'facet': i, 'point': list(map(str, boundary))})
    panels = expected_panels(facets)
    require(type(certificate['minimum_panels']) is int and certificate['minimum_panels'] == len(panels),
            'stated channel minimum differs from the number of distinct facet normal lines')
    require(decode_panels(certificate['panels']) == panels, 'incorrect panel grouping/selection')
    require((status == 'all_space') == (len(facets) == 0), 'all-space status mismatch')
    records = source.get('records', [])
    ids = [r['id'] for r in records]
    require(len(ids) == len(set(ids)), 'duplicate record identifiers')
    values = {r['id']: tuple(F(t) for t in r['values']) for r in records}
    require(all(len(v) == d for v in values.values()), 'record dimension mismatch')
    scene = certificate['scene']
    canonical_records = [{'id': r['id']} for r in records]
    require(scene['records'] == canonical_records, 'scene records differ from source')
    require(scene['record_index'] == {rid: i for i, rid in enumerate(ids)},
            'incorrect identifier-to-record index')
    per_panel = scene['per_panel']
    require(len(per_panel) == len(panels), 'scene omits a panel')
    scalar_marks = 0
    for pi, (panel, geometry) in enumerate(zip(panels, per_panel)):
        normal, lo, hi, kind = panel
        require(decode_panels([geometry]) == [panel], 'scene scale differs from derived panel')
        require(set(geometry['marks']) == set(ids), 'scene record keys mismatch')
        for rid, x in values.items():
            base = dot(tuple(F(v) for v in normal), x)
            if kind == 'overlap':
                expected = {'lo': base-hi/2, 'hi': base+hi/2}
            elif kind == 'point_interval':
                expected = {'point': base, 'lo': base+lo, 'hi': base+hi}
            else:
                expected = {'point': base, 'threshold': base+(hi if hi is not None else lo)}
            actual = {key: F(val) for key, val in geometry['marks'][rid].items()}
            require(actual == expected, f'incorrect affine mark on panel {pi}, record {rid}')
            scalar_marks += len(actual)
    comparisons, negative_queries, positive_queries = 0, 0, 0
    for left in ids if exhaustive_pairs else []:
        for right in ids:
            z = tuple(v-u for u, v in zip(values[left], values[right]))
            fixed_source = []
            for a, b, strict in original:
                fixed_source.append((a[d:], b-dot(a[:d], z), strict))
            source_truth = feasible(fixed_source, m)
            observed = []
            for pinfo, geometry in zip(panels, per_panel):
                observed.extend(geometric_bounds(pinfo, geometry['marks'][left], geometry['marks'][right]))
            scene_truth = all(lhs <= rhs for bound, lhs, rhs in observed)
            require(scene_truth == source_truth, 'scene answer differs from direct source feasibility')
            comparisons += len(observed)
            positive_queries += scene_truth
            negative_queries += not scene_truth
    result = {'status': status, 'projection_steps': m, 'facets': len(facets),
              'minimum_panels': len(panels), 'scalar_mark_slots': scalar_marks,
              'records_verified': len(ids),
              'record_pairs_checked': len(ids)**2 if exhaustive_pairs else 0,
              'positive_pairs': positive_queries,
              'negative_pairs': negative_queries, 'endpoint_comparisons_checked': comparisons,
              'facet_boundary_points': boundary_points}
    if 'panel_budget' in source:
        result['panel_budget'] = source['panel_budget']
        result['budget_feasible'] = len(panels) <= source['panel_budget']
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('certificate', type=Path)
    parser.add_argument('--pairs', action='store_true', help='also run quadratic loaded-pair regression checks')
    parser.add_argument('--svg', type=Path, help='also check the rendered rank coordinates')
    args = parser.parse_args()
    certificate = json.loads(args.certificate.read_text())
    result = check(json.loads(args.source.read_text()), certificate, args.pairs)
    if args.svg:
        from svg_check import check_svg
        result['rank_svg'] = check_svg(certificate, args.svg)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
