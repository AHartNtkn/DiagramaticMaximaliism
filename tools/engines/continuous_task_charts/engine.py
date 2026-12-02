#!/usr/bin/env python3
"""Exact continuous task/medium synthesis. Python standard library only.

The search is bounded; every positive claim is an algebraic certificate.
No failed search is promoted to a mathematical impossibility.
"""
import argparse
import itertools
import json
import sys
from fractions import Fraction


def no_floats(value):
    if isinstance(value, float):
        raise ValueError('Floating point input is forbidden')
    if isinstance(value, dict):
        for item in value.values():
            no_floats(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            no_floats(item)


def rational(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, Fraction)):
        raise ValueError('Expected an integer or rational string')
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError('Invalid rational') from exc


def clean(p):
    return {tuple(a): Fraction(c) for a, c in p.items() if c}


def constant(n, c):
    return {(0,) * n: Fraction(c)} if c else {}


def variable(n, i):
    return {tuple(int(j == i) for j in range(n)): Fraction(1)}


def parse_poly(data, n):
    if not isinstance(data, list):
        raise ValueError('Polynomial must be a sparse term list')
    out = {}
    for term in data:
        if not isinstance(term, list) or len(term) != 2:
            raise ValueError('Malformed polynomial term')
        c, a = term
        if not isinstance(a, list) or len(a) != n or any(type(e) is not int or e < 0 for e in a):
            raise ValueError('Invalid exponent vector')
        a = tuple(a)
        out[a] = out.get(a, Fraction(0)) + rational(c)
    return clean(out)


def dump_poly(p):
    return [[str(p[a]), list(a)] for a in sorted(p, key=lambda t: (sum(t), t)) if p[a]]


def padd(p, q):
    out = dict(p)
    for a, c in q.items():
        out[a] = out.get(a, Fraction(0)) + c
    return clean(out)


def pscale(p, c):
    return clean({a: b * c for a, b in p.items()})


def pmul(p, q):
    out = {}
    for a, c in p.items():
        for b, d in q.items():
            t = tuple(x + y for x, y in zip(a, b))
            out[t] = out.get(t, Fraction(0)) + c * d
    return clean(out)


def ppow(p, k, n):
    out = constant(n, 1)
    while k:
        if k % 2:
            out = pmul(out, p)
        p = pmul(p, p)
        k //= 2
    return out


def pdegree(p):
    return max((sum(a) for a in p), default=0)


def pcost(p):
    return sum(sum(a) for a in p)


def peval(p, point):
    out = Fraction(0)
    for a, c in p.items():
        term = c
        for x, power in zip(point, a):
            term *= x ** power
        out += term
    return out


def pderivative(p, i):
    out = {}
    for a, c in p.items():
        if a[i]:
            b = list(a)
            b[i] -= 1
            out[tuple(b)] = c * a[i]
    return clean(out)


def imul(a, b):
    vals = [x * y for x in a for y in b]
    return min(vals), max(vals)


def ipow(a, k):
    if k == 0:
        return Fraction(1), Fraction(1)
    lo, hi = a
    if k % 2:
        return lo ** k, hi ** k
    return (Fraction(0) if lo <= 0 <= hi else min(lo ** k, hi ** k), max(lo ** k, hi ** k))


def pinterval(p, rectangle):
    lo = hi = Fraction(0)
    for a, c in p.items():
        term = (c, c)
        for interval, k in zip(rectangle, a):
            term = imul(term, ipow(interval, k))
        lo += term[0]
        hi += term[1]
    return lo, hi


class Rat:
    def __init__(self, num, den, n):
        self.n = n
        self.num, self.den = clean(num), clean(den)
        if not self.den:
            raise ValueError('Identically zero denominator')
        if len(self.den) == 1 and (0,) * n in self.den:
            c = self.den[(0,) * n]
            self.num = pscale(self.num, 1 / c)
            self.den = constant(n, 1)

    def __add__(self, other):
        if self.den == other.den:
            return Rat(padd(self.num, other.num), self.den, self.n)
        return Rat(padd(pmul(self.num, other.den), pmul(other.num, self.den)), pmul(self.den, other.den), self.n)

    def __mul__(self, other):
        return Rat(pmul(self.num, other.num), pmul(self.den, other.den), self.n)

    def scale(self, c):
        return Rat(pscale(self.num, c), self.den, self.n)

    def power(self, k):
        return Rat(ppow(self.num, k, self.n), ppow(self.den, k, self.n), self.n)

    def evaluate(self, point):
        return peval(self.num, point) / peval(self.den, point)

    def interval(self, rectangle):
        a, b = pinterval(self.den, rectangle)
        if a <= 0 <= b:
            raise ArithmeticError('Denominator nonvanishing is not certified')
        return imul(pinterval(self.num, rectangle), (1 / b, 1 / a))

    def dump(self):
        return {'num': dump_poly(self.num), 'den': dump_poly(self.den)}


def parse_rat(data, n):
    if isinstance(data, dict):
        if set(data) != {'num', 'den'}:
            raise ValueError('Rational map needs num and den')
        return Rat(parse_poly(data['num'], n), parse_poly(data['den'], n), n)
    return Rat(parse_poly(data, n), constant(n, 1), n)


def rat_equal(a, b):
    return pmul(a.num, b.den) == pmul(b.num, a.den)


def compose(p, maps):
    n = maps[0].n
    out = Rat({}, constant(n, 1), n)
    for a, c in p.items():
        term = Rat(constant(n, c), constant(n, 1), n)
        for r, power in zip(maps, a):
            term = term * r.power(power)
        out = out + term
    return out


def compose_rat(r, maps):
    top, bottom = compose(r.num, maps), compose(r.den, maps)
    return Rat(pmul(top.num, bottom.den), pmul(top.den, bottom.num), top.n)


def monomials(n, degree):
    return sorted((a for a in itertools.product(range(degree + 1), repeat=n) if sum(a) <= degree), key=lambda a: (sum(a), a))


def linear_solve(matrix, rhs):
    rows = [list(a) + [b] for a, b in zip(matrix, rhs)]
    columns = len(matrix[0]) if matrix else 0
    pivots, k = [], 0
    for j in range(columns):
        pivot = next((i for i in range(k, len(rows)) if rows[i][j]), None)
        if pivot is None:
            continue
        rows[k], rows[pivot] = rows[pivot], rows[k]
        z = rows[k][j]
        rows[k] = [v / z for v in rows[k]]
        for i in range(len(rows)):
            if i != k and rows[i][j]:
                z = rows[i][j]
                rows[i] = [v - z * w for v, w in zip(rows[i], rows[k])]
        pivots.append(j)
        k += 1
        if k == len(rows):
            break
    if any(not any(r[:columns]) and r[-1] for r in rows):
        return None
    answer = [Fraction(0)] * columns
    for i, j in enumerate(pivots):
        answer[j] = rows[i][-1]
    return answer


def matrix_rank(matrix):
    if not matrix:
        return 0
    a = [list(row) for row in matrix]
    rank = 0
    for j in range(len(a[0])):
        p = next((i for i in range(rank, len(a)) if a[i][j]), None)
        if p is None:
            continue
        a[p], a[rank] = a[rank], a[p]
        z = a[rank][j]
        a[rank] = [v / z for v in a[rank]]
        for i in range(rank + 1, len(a)):
            z = a[i][j]
            a[i] = [v - z * w for v, w in zip(a[i], a[rank])]
        rank += 1
        if rank == len(a):
            break
    return rank


def factor(target, maps, degree_limit):
    """Find the canonical least-degree polynomial decoder, or return None."""
    n, k = maps[0].n, len(maps)
    for d in range(degree_limit + 1):
        powers = monomials(k, d)
        common = constant(n, 1)
        for r in maps:
            common = pmul(common, ppow(r.den, d, n))
        columns = []
        for a in powers:
            p = constant(n, 1)
            for r, exponent in zip(maps, a):
                p = pmul(p, pmul(ppow(r.num, exponent, n), ppow(r.den, d - exponent, n)))
            columns.append(p)
        rhs = pmul(target, common)
        terms = sorted(set(rhs).union(*(set(p) for p in columns)))
        if not terms:
            return {}
        matrix = [[p.get(a, Fraction(0)) for p in columns] for a in terms]
        solution = linear_solve(matrix, [rhs.get(a, Fraction(0)) for a in terms])
        if solution is not None:
            return clean(dict(zip(powers, solution)))
    return None


def normalize(data):
    no_floats(data)
    if data.get('version') != 1:
        raise ValueError('Expected version 1')
    variables = data['variables']
    if not variables or any(not isinstance(x, str) for x in variables) or len(set(variables)) != len(variables):
        raise ValueError('Variables must be distinct strings')
    n = len(variables)
    rectangles = []
    for rectangle in data['domain']['boxes']:
        if len(rectangle) != n:
            raise ValueError('Rectangle dimension mismatch')
        row = []
        for pair in rectangle:
            if len(pair) != 2:
                raise ValueError('Interval needs two endpoints')
            lo, hi = map(rational, pair)
            if lo > hi:
                raise ValueError('Reversed interval')
            row.append((lo, hi))
        rectangles.append(row)
    if not rectangles:
        raise ValueError('At least one bounded rectangle is required')
    constraints = []
    for c in data['domain'].get('constraints', []):
        if c['relation'] not in ('eq', 'ge', 'gt', 'le', 'lt'):
            raise ValueError('Unknown sign relation')
        constraints.append((parse_poly(c['poly'], n), c['relation']))
    tasks = []
    for t in data['tasks']:
        observables = [parse_poly(p, n) for p in t['observables']]
        tolerance = rational(t['tolerance'])
        if not observables or tolerance < 0:
            raise ValueError('Tasks need observables and nonnegative tolerance')
        tasks.append({'id': t['id'], 'observables': observables, 'tolerance': tolerance})
    profiles = []
    for p in data['profiles']:
        h = rational(p['h'])
        switch = rational(p.get('switch_cost', '0'))
        sensor = p.get('sensor', 'identity')
        if h < 0 or switch < 0:
            raise ValueError('Resolution and switching cost must be nonnegative')
        if sensor != 'identity':
            if not isinstance(sensor, list) or not sensor or not sensor[0] or any(len(r) != len(sensor[0]) for r in sensor):
                raise ValueError('Sensor must be a nonempty rectangular matrix')
            sensor = [[rational(c) for c in r] for r in sensor]
        profiles.append({'id': p['id'], 'sensor': sensor, 'h': h, 'switch_cost': switch})
    for group in (tasks, profiles):
        ids = [x['id'] for x in group]
        if not ids or any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
            raise ValueError('Task/profile identifiers must be nonempty and distinct')
    search = {'decoder_degree': 2, 'source_degree': 4, 'grid_steps': 8}
    search.update(data.get('search', {}))
    if any(type(search[k]) is not int or search[k] < 0 for k in search) or search['grid_steps'] == 0:
        raise ValueError('Invalid search budget')
    return n, rectangles, constraints, tasks, profiles, search


def generate_charts(data, n):
    charts = []
    family_names = [family.get('id', 'family' + str(i)) for i, family in enumerate(data.get('families', []))]
    if any(not isinstance(name, str) or not name for name in family_names) or len(set(family_names)) != len(family_names):
        raise ValueError('Family identifiers must be nonempty and unique')
    for entry in data.get('charts', []):
        maps = [parse_rat(p, n) for p in entry['map']]
        charts.append({'id': entry['id'], 'maps': maps})
    for index, family in enumerate(data.get('families', [])):
        name = family.get('id', 'family' + str(index))
        kind = family['kind']
        if kind in ('coordinate_subsets', 'feature_subsets'):
            features = ([Rat(variable(n, i), constant(n, 1), n) for i in range(n)] if kind == 'coordinate_subsets'
                        else [parse_rat(p, n) for p in family['features']])
            for dim in family['dimensions']:
                if type(dim) is not int or dim < 1 or dim > len(features):
                    raise ValueError('Invalid feature-subset dimension')
                for indices in itertools.combinations(range(len(features)), dim):
                    charts.append({'id': name + ':' + ','.join(map(str, indices)), 'maps': [features[i] for i in indices]})
        elif kind == 'quadratic_shear':
            i, j = family['i'], family['j']
            if type(i) is not int or type(j) is not int or not (0 <= i < n and 0 <= j < n) or i == j:
                raise ValueError('Invalid shear axes')
            interval = list(map(rational, family['interval'])) if 'interval' in family else None
            if interval is not None and (len(interval) != 2 or interval[0] >= interval[1]):
                raise ValueError('Shear interval must have distinct ordered endpoints')
            for a0 in family['parameters']:
                a = rational(a0)
                if interval is not None and not interval[0] <= a <= interval[1]:
                    raise ValueError('Concrete parameter outside declared interval')
                maps = [Rat(variable(n, k), constant(n, 1), n) for k in range(n)]
                maps[j] = Rat(padd(variable(n, j), pscale(ppow(variable(n, i), 2, n), -a)), constant(n, 1), n)
                charts.append({'id': name + ':' + str(a), 'maps': maps})
        else:
            raise ValueError('Unknown chart family')
    ids = [c['id'] for c in charts]
    if not charts or any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
        raise ValueError('Chart identifiers must be nonempty and unique')
    if any(not c['maps'] for c in charts):
        raise ValueError('Charts need positive output dimension')
    return charts


def in_domain(point, rectangles, constraints):
    if not any(all(lo <= x <= hi for x, (lo, hi) in zip(point, r)) for r in rectangles):
        return False
    for p, rel in constraints:
        value = peval(p, point)
        if not {'eq': value == 0, 'ge': value >= 0, 'gt': value > 0, 'le': value <= 0, 'lt': value < 0}[rel]:
            return False
    return True


def sample_points(rectangles, constraints, steps):
    seen = set()
    for rectangle in rectangles:
        coordinates = [[lo + (hi - lo) * Fraction(i, steps) for i in range(steps + 1)] for lo, hi in rectangle]
        for point in itertools.product(*coordinates):
            if point not in seen and in_domain(point, rectangles, constraints):
                seen.add(point)
                yield point


def collision(maps, observables, points, h=None, tolerance=None):
    groups = {}
    for point in points:
        try:
            values = tuple(r.evaluate(point) for r in maps)
        except ZeroDivisionError:
            continue
        if h is not None:
            if h == 0:
                continue
            values = tuple((x / h + Fraction(1, 2)).numerator // (x / h + Fraction(1, 2)).denominator for x in values)
        task = [peval(p, point) for p in observables]
        if values in groups:
            lows, highs = groups[values]
            for j, value in enumerate(task):
                for previous, oldpoint in (lows[j], highs[j]):
                    different = value != previous if h is None else abs(value - previous) > 2 * tolerance
                    if different:
                        return {'left': list(map(str, oldpoint)), 'right': list(map(str, point)), 'observable': j}
                if value < lows[j][0]:
                    lows[j] = (value, point)
                if value > highs[j][0]:
                    highs[j] = (value, point)
        else:
            groups[values] = ([(v, point) for v in task], [(v, point) for v in task])
    return None


def sensor_map(maps, profile):
    if profile['sensor'] == 'identity':
        return maps
    matrix = profile['sensor']
    if len(matrix[0]) != len(maps):
        return None
    out = []
    for row in matrix:
        r = Rat({}, constant(maps[0].n, 1), maps[0].n)
        for c, p in zip(row, maps):
            if c:
                r = r + p.scale(c)
        out.append(r)
    return out


def map_bounds(maps, rectangles, h):
    all_bounds = [[r.interval(rectangle) for r in maps] for rectangle in rectangles]
    return [(min(b[i][0] for b in all_bounds) - h / 2,
             max(b[i][1] for b in all_bounds) + h / 2) for i in range(len(maps))]


def source_admitted(observables, maps, search):
    return max([pdegree(p) for p in observables] + [max(pdegree(r.num), pdegree(r.den)) for r in maps]) <= search['source_degree']


def analyze(observables, maps, rectangles, points, search):
    if not source_admitted(observables, maps, search):
        return {'status': 'INCONCLUSIVE', 'reason': 'source_degree_budget'}
    try:
        map_bounds(maps, rectangles, Fraction(0))
    except ArithmeticError:
        return {'status': 'INCONCLUSIVE', 'reason': 'denominator_nonvanishing_unproved'}
    decoders = [factor(p, maps, search['decoder_degree']) for p in observables]
    if all(p is not None for p in decoders):
        return {'status': 'CERTIFIED', 'decoders': [dump_poly(p) for p in decoders]}
    witness = collision(maps, observables, points)
    if witness:
        return {'status': 'FIBRE_COLLISION', 'collision': witness}
    return {'status': 'INCONCLUSIVE', 'reason': 'no_decoder_or_collision_within_budget'}


def metrics(decoders, bounds, profile, tolerance):
    lipschitz = []
    for p in decoders:
        value = Fraction(0)
        for i in range(len(bounds)):
            lo, hi = pinterval(pderivative(p, i), bounds)
            value += max(abs(lo), abs(hi))
        lipschitz.append(value)
    errors = [profile['h'] * value / 2 for value in lipschitz]
    margin = tolerance - max(errors)
    return lipschitz, errors, margin


def quality(degree, work, dimension, lipschitz, margin):
    return [0, 0, degree, str(work), dimension, str(max(lipschitz)), str(-margin)]


def single_row(chart, task, profile, rectangles, constraints, points, search):
    row = {'task': task['id'], 'profile': profile['id'], 'candidate': chart['id'], 'kind': 'single', 'chart': chart['id']}
    if not source_admitted(task['observables'], chart['maps'], search):
        return dict(row, status='INCONCLUSIVE', reason='source_degree_budget')
    try:
        map_bounds(chart['maps'], rectangles, Fraction(0))
    except ArithmeticError:
        return dict(row, status='INCONCLUSIVE', reason='denominator_nonvanishing_unproved')
    maps = sensor_map(chart['maps'], profile)
    if maps is None:
        return dict(row, status='INCONCLUSIVE', reason='sensor_dimension_mismatch')
    row.update(analyze(task['observables'], maps, rectangles, points, search))
    if row['status'] != 'CERTIFIED':
        return row
    bounds = map_bounds(maps, rectangles, profile['h'])
    decoders = [parse_poly(p, len(maps)) for p in row['decoders']]
    lipschitz, errors, margin = metrics(decoders, bounds, profile, task['tolerance'])
    degree, work = max(map(pdegree, decoders)), Fraction(sum(map(pcost, decoders)))
    resolution = 'CERTIFIED' if margin >= 0 else 'INCONCLUSIVE'
    if resolution != 'CERTIFIED':
        witness = collision(maps, task['observables'], points, profile['h'], task['tolerance'])
        if witness:
            resolution = 'IMPOSSIBLE'
            row['quantization_collision'] = witness
    row.update(bounds=[[str(lo), str(hi)] for lo, hi in bounds], lipschitz=list(map(str, lipschitz)),
               errors=list(map(str, errors)), margin=str(margin), degree=degree, work=str(work),
               dimension=len(chart['maps']), resolution=resolution,
               quality=quality(degree, work, len(chart['maps']), lipschitz, margin),
               minimal_degree=not constraints and any(all(lo < hi for lo, hi in r) for r in rectangles))
    return row


def inverse_map(chart, n, rectangles, search):
    maps = chart['maps']
    if len(maps) != n or not source_admitted([variable(n, i) for i in range(n)], maps, search):
        return None
    try:
        map_bounds(maps, rectangles, Fraction(0))
    except ArithmeticError:
        return None
    inv = [factor(variable(n, i), maps, search['decoder_degree']) for i in range(n)]
    if any(p is None for p in inv):
        return None
    inverses = [Rat(p, constant(n, 1), n) for p in inv]
    for i, r in enumerate(maps):
        if not rat_equal(compose_rat(r, inverses), Rat(variable(n, i), constant(n, 1), n)):
            return None
    return inverses


def atlas_rows(charts, rows, tasks, profiles, n, rectangles, search):
    lookup = {(r['task'], r['profile'], r['chart']): r for r in rows}
    inverses = {c['id']: inverse_map(c, n, rectangles, search) for c in charts}
    result = []
    allocated = {c['id'] for c in charts}
    identifiers = {}
    for left, right in itertools.combinations(charts, 2):
        li, ri = inverses[left['id']], inverses[right['id']]
        if li is None or ri is None:
            continue
        forward = [compose_rat(r, li) for r in right['maps']]
        backward = [compose_rat(r, ri) for r in left['maps']]
        transitions = {'forward': [r.dump() for r in forward], 'backward': [r.dump() for r in backward]}
        inverse_dump = [[r.dump() for r in li], [r.dump() for r in ri]]
        for task, profile in itertools.product(tasks, profiles):
            pair = [lookup[(task['id'], profile['id'], c['id'])] for c in (left, right)]
            if any(r['status'] != 'CERTIFIED' for r in pair):
                continue
            m = len(task['observables'])
            for routes in itertools.product((0, 1), repeat=m):
                if len(set(routes)) < 2:
                    continue
                chosen = [pair[route] for route in routes]
                decoders = [parse_poly(row['decoders'][i], len(row['bounds'])) for i, row in enumerate(chosen)]
                lipschitz = [rational(row['lipschitz'][i]) for i, row in enumerate(chosen)]
                errors = [rational(row['errors'][i]) for i, row in enumerate(chosen)]
                degree = max(map(pdegree, decoders))
                work = Fraction(sum(map(pcost, decoders))) + profile['switch_cost']
                margin = task['tolerance'] - max(errors)
                key = left['id'], right['id'], routes
                if key not in identifiers:
                    name = 'atlas:' + json.dumps([left['id'], right['id'], routes], separators=(',', ':'))
                    while name in allocated:
                        name += '~'
                    allocated.add(name)
                    identifiers[key] = name
                candidate = identifiers[key]
                result.append({'task': task['id'], 'profile': profile['id'], 'candidate': candidate,
                               'kind': 'atlas', 'status': 'CERTIFIED', 'charts': [left['id'], right['id']],
                               'routes': list(routes), 'members': [r['candidate'] for r in pair],
                               'inverses': inverse_dump, 'transitions': transitions,
                               'decoders': [chosen[i]['decoders'][i] for i in range(m)],
                               'bounds': [r['bounds'] for r in pair], 'lipschitz': list(map(str, lipschitz)),
                               'errors': list(map(str, errors)), 'margin': str(margin), 'degree': degree,
                               'work': str(work), 'dimension': n,
                               'quality': quality(degree, work, n, lipschitz, margin),
                               'resolution': 'CERTIFIED' if margin >= 0 else 'INCONCLUSIVE',
                               'minimal_degree': all(r['minimal_degree'] for r in pair)})
    return result


def dominates(a, b):
    aa, bb = list(map(rational, a['quality'])), list(map(rational, b['quality']))
    return all(x <= y for x, y in zip(aa, bb)) and any(x < y for x, y in zip(aa, bb))


def pareto_records(rows, tasks, profiles):
    frontiers, dominance = [], []
    for task, profile in itertools.product(tasks, profiles):
        group = [r for r in rows if (r['task'], r['profile']) == (task['id'], profile['id'])]
        eligible = [r for r in group if r['status'] == 'CERTIFIED' and r['resolution'] == 'CERTIFIED']
        edges = [(a['candidate'], b['candidate']) for a in eligible for b in eligible if a is not b and dominates(a, b)]
        dominated = {b for a, b in edges}
        complete = all(r['status'] == 'FIBRE_COLLISION' or (r['status'] == 'CERTIFIED' and r['resolution'] in ('CERTIFIED', 'IMPOSSIBLE')) for r in group)
        frontiers.append({'task': task['id'], 'profile': profile['id'],
                          'candidates': sorted(r['candidate'] for r in eligible if r['candidate'] not in dominated), 'complete': complete})
        dominance.extend({'task': task['id'], 'profile': profile['id'], 'better': a, 'worse': b} for a, b in sorted(edges))
    flips = []
    for task in tasks:
        for p, q in itertools.combinations(profiles, 2):
            first = {(e['better'], e['worse']) for e in dominance if e['task'] == task['id'] and e['profile'] == p['id']}
            second = {(e['better'], e['worse']) for e in dominance if e['task'] == task['id'] and e['profile'] == q['id']}
            for a, b in sorted(first):
                if (b, a) in second:
                    flips.append({'task': task['id'], 'first_profile': p['id'], 'second_profile': q['id'],
                                  'first_winner': a, 'second_winner': b})
    divergences = []
    for profile in profiles:
        group = [f for f in frontiers if f['profile'] == profile['id'] and f['candidates']]
        if len(group) >= 2 and all(f['complete'] for f in group) and not set.intersection(*(set(f['candidates']) for f in group)):
            divergences.append({'profile': profile['id'], 'tasks': [f['task'] for f in group],
                                'frontiers': [f['candidates'] for f in group], 'common': []})
    return frontiers, dominance, flips, divergences


def universal_certificates(data, n, rectangles, constraints, tasks, profiles, charts, rows):
    out = []
    dense = not constraints and any(all(lo < hi for lo, hi in r) for r in rectangles)
    if not dense:
        return out
    observables = [p for t in tasks for p in t['observables']]
    polys = [constant(n, 1)] + observables
    terms = sorted(set().union(*(set(p) for p in polys)))
    rank = matrix_rank([[p.get(a, Fraction(0)) for a in terms] for p in polys])
    ids = [t['id'] for t in tasks]
    out.append({'type': 'affine_decoder_rank', 'tasks': ids, 'rank': rank, 'minimum_coordinates': rank - 1})
    rectangle = next(r for r in rectangles if all(lo < hi for lo, hi in r))
    point = [(lo + hi) / 2 for lo, hi in rectangle]
    derivatives = [[pderivative(p, i) for i in range(n)] for p in observables]
    rank = matrix_rank([[peval(p, point) for p in row] for row in derivatives])
    interior = [[lo + (hi - lo) * Fraction(k, 8) for k in range(1, 8)] for lo, hi in rectangle]
    for trial in itertools.product(*interior):
        trial_rank = matrix_rank([[peval(p, trial) for p in row] for row in derivatives])
        if trial_rank > rank:
            rank, point = trial_rank, list(trial)
        if rank == min(n, len(observables)):
            break
    out.append({'type': 'task_jacobian_rank', 'tasks': ids, 'point': list(map(str, point)),
                'rank': rank, 'minimum_continuous_coordinates': rank})
    if n != 2 or len(rectangles) != 1:
        return out
    for index, family in enumerate(data.get('families', [])):
        if family['kind'] != 'quadratic_shear' or 'interval' not in family:
            continue
        i, j = family['i'], family['j']
        b0, b1 = map(rational, family['interval'])
        parameters = list(map(rational, family['parameters']))
        lo, radius = rectangles[0][i]
        if b0 >= b1 or lo != -radius or radius <= 0 or b0 not in parameters or b1 not in parameters:
            continue
        expected = [padd(variable(n, j), pscale(ppow(variable(n, i), 2, n), -b)) for b in (b0, b1)]
        for task, profile in itertools.product(tasks, profiles):
            if task['observables'] != expected or profile['sensor'] != 'identity' or profile['switch_cost'] > 2:
                continue
            candidates = [r for r in rows if r['kind'] == 'atlas' and r['task'] == task['id'] and r['profile'] == profile['id']
                          and r['degree'] == 1 and rational(r['work']) == 2 + profile['switch_cost']
                          and all(rational(v) == 1 for v in r['lipschitz']) and r['resolution'] == 'CERTIFIED']
            if not candidates:
                continue
            lower = 1 + (b1 - b0) * (radius + profile['h'] / 2)
            out.append({'type': 'shear_atlas_bound', 'family': family.get('id', 'family' + str(index)),
                        'task': task['id'], 'profile': profile['id'], 'parameters': [str(b0), str(b1)], 'radius': str(radius),
                        'single_degree_lower': 2, 'single_work_lower': '4', 'single_lipschitz_lower': str(lower),
                        'single_margin_upper': str(task['tolerance'] - profile['h'] * lower / 2),
                        'atlas_candidate': candidates[0]['candidate'], 'switch_cost': str(profile['switch_cost'])})
    return out


def solve(data):
    n, rectangles, constraints, tasks, profiles, search = normalize(data)
    charts = generate_charts(data, n)
    points = list(sample_points(rectangles, constraints, search['grid_steps']))
    chart_analysis = []
    for chart, task in itertools.product(charts, tasks):
        result = analyze(task['observables'], chart['maps'], rectangles, points, search)
        chart_analysis.append(dict(result, chart=chart['id'], task=task['id']))
    rows = [single_row(c, t, p, rectangles, constraints, points, search) for t, p, c in itertools.product(tasks, profiles, charts)]
    if data.get('atlas', False):
        rows += atlas_rows(charts, rows, tasks, profiles, n, rectangles, search)
    frontiers, dominance, flips, divergences = pareto_records(rows, tasks, profiles)
    return {'version': 1, 'id': data.get('id', ''),
            'scope': 'exact certificates; bounded polynomial decoders; generated candidate frontier',
            'charts': [{'id': c['id'], 'map': [r.dump() for r in c['maps']]} for c in charts],
            'chart_analysis': chart_analysis, 'rows': rows, 'frontiers': frontiers, 'dominance': dominance,
            'flips': flips, 'task_divergences': divergences,
            'universal': universal_certificates(data, n, rectangles, constraints, tasks, profiles, charts, rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='Input JSON file')
    parser.add_argument('-o', '--output', help='Output certificate JSON; stdout if omitted')
    args = parser.parse_args()
    with open(args.input, encoding='utf-8') as handle:
        data = json.load(handle)
    result = solve(data)
    text = json.dumps(result, indent=2, sort_keys=True) + '\n'
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)


if __name__ == '__main__':
    main()
