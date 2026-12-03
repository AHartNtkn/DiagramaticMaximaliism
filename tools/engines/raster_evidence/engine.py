"""Task-independent discovery and exact finite observation analysis.

The scan and inference use only raster colors and the supplied source possibilities.
Geometric predicates and acquired-support transcripts are evaluated separately.
"""

from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from math import inf


from model import json_value


def distinct_answers(cases, indices):
    values = {cases[i].answer for i in indices}
    return sorted(values, key=repr)


@dataclass(frozen=True)
class Feature:
    kind: str
    support: tuple
    value: int = -1
    geometry: tuple = ()

    def holds(self, raster):
        v = [raster.cells[p] for p in self.support]
        if self.kind == 'sample':
            return v[0] == self.value
        if self.kind == 'intersection':
            return v[0] == 3
        if self.kind == 'adjacency':
            return v[0] != 0 and v[1] != 0 and v[0] != v[1]
        if self.kind == 'alignment':
            return (v[0] != 0 and v[1] != 0 and v[0] != v[1]
                    and v[2] != 0 and v[3] != 0 and v[2] != v[3])
        if self.kind == 'separation':
            return (v[0] != 0 and v[-1] != 0 and v[0] != v[-1]
                    and all(x == 0 for x in v[1:-1]))
        raise ValueError('Unknown geometric predicate: ' + self.kind)

    def to_dict(self, raster):
        return {
            'kind': self.kind,
            'support': list(self.support),
            'pixel_coordinates': [[p % raster.width, p // raster.width] for p in self.support],
            'physical_centers': [
                [str((2 * (p % raster.width) + 1) * raster.pitch / 2),
                 str((2 * (p // raster.width) + 1) * raster.pitch / 2)]
                for p in self.support],
            'observed_values': [raster.cells[p] for p in self.support],
            'value': self.value,
            'geometry': json_value(self.geometry),
        }


def discover(raster, support_bound=6):
    """Enumerate the fixed geometric grammar at every pixel anchor.

    Alignment refers to two nonzero unequal-color adjacency segments on one
    grid line; it does not require the same pigment order. Separation refers
    to a maximal straight zero run bracketed by unequal nonzero samples.
    No source facts, renderer identifiers, or proposed defects are arguments.
    """
    if support_bound < 1:
        raise ValueError('support_bound must be positive')
    w, h, a = raster.width, raster.height, raster.cells
    if w <= 0 or h <= 0 or len(a) != w * h or any(v not in range(4) for v in a):
        raise ValueError('Expected a rectangular four-pigment raster')
    fs = []
    boundary_groups = {}
    for p, v in enumerate(a):
        fs.append(Feature('sample', (p,), v))
        if v == 3:
            fs.append(Feature('intersection', (p,)))
    if support_bound >= 2:
        for y in range(h):
            for x in range(w):
                p = y * w + x
                for dx, dy, direction in ((1, 0, 'vertical'), (0, 1, 'horizontal')):
                    if x + dx >= w or y + dy >= h:
                        continue
                    q = (y + dy) * w + x + dx
                    if a[p] and a[q] and a[p] != a[q]:
                        line = x + 1 if dx else y + 1
                        span = y if dx else x
                        f = Feature('adjacency', (p, q), geometry=(direction, line, span))
                        fs.append(f)
                        boundary_groups.setdefault((direction, line), []).append(f)
    if support_bound >= 4:
        for key, boundaries in sorted(boundary_groups.items()):
            for f, g in combinations(boundaries, 2):
                fs.append(Feature('alignment', f.support + g.support,
                                  geometry=key + (f.geometry[-1], g.geometry[-1])))
    if support_bound >= 3:
        for direction, line_count, line_size in (('horizontal', h, w), ('vertical', w, h)):
            for line in range(line_count):
                ps = ([line * w + x for x in range(w)] if direction == 'horizontal'
                      else [y * w + line for y in range(h)])
                k = 0
                while k < line_size:
                    if a[ps[k]] != 0:
                        k += 1
                        continue
                    start = k
                    while k < line_size and a[ps[k]] == 0:
                        k += 1
                    if (start > 0 and k < line_size and a[ps[start - 1]] != a[ps[k]]
                            and k - start + 2 <= support_bound):
                        fs.append(Feature('separation', tuple(ps[start - 1:k + 1]),
                                          geometry=(direction, line, start, k)))
    return fs


def compatible(cases, raster, support):
    return [i for i, c in enumerate(cases)
            if all(c.raster.cells[p] == raster.cells[p] for p in support)]


def minimum_certificate(cases, raster, support):
    """Minimum certificate within the supplied acquired support, not a search cost."""
    support = tuple(dict.fromkeys(support))
    for k in range(len(support) + 1):
        for ps in combinations(support, k):
            ix = compatible(cases, raster, ps)
            if ix and len(distinct_answers(cases, ix)) == 1:
                return list(ps)
    return None


def analyse(feature, raster, cases, actual_source=None):
    if not feature.holds(raster):
        raise ValueError('The asserted relation is absent')
    relation_indices = [i for i, c in enumerate(cases) if feature.holds(c.raster)]
    support_indices = compatible(cases, raster, feature.support)
    ra = distinct_answers(cases, relation_indices)
    sa = distinct_answers(cases, support_indices)
    all_answers = distinct_answers(cases, range(len(cases)))
    fixed = []
    if ra and all(isinstance(x, tuple) and len(x) == len(ra[0]) for x in all_answers):
        for j in range(len(ra[0])):
            constrained = {x[j] for x in ra}
            possible = {x[j] for x in all_answers}
            if len(constrained) == 1 and len(possible) > 1:
                fixed.append({'coordinate': j, 'value': json_value(next(iter(constrained)))})
    full = dict(feature.to_dict(raster))
    full.update({
        'relation_answers': json_value(ra),
        'support_answers': json_value(sa),
        'relation_warrant': len(ra) == 1,
        'support_warrant': len(sa) == 1,
        'entailed_coordinates': fixed,
        'supplies_required_fact': set(ra) != set(all_answers),
        'relation_case_indices': relation_indices,
        'support_case_indices': support_indices,
        'minimum_answer_certificate_in_support': minimum_certificate(cases, raster, feature.support),
    })
    if actual_source is not None:
        full['same_source_optional_alternative'] = optional_alternative(feature, actual_source, cases)
    return full


def optional_alternative(feature, source, cases):
    return next((i for i, c in enumerate(cases)
                 if c.source == source and not feature.holds(c.raster)), None)


def indistinguishable_pair(cases):
    seen = {}
    for i, c in enumerate(cases):
        key = (c.raster.width, c.raster.height, c.raster.pitch, c.raster.cells)
        if key in seen and cases[seen[key]].answer != c.answer:
            return seen[key], i
        seen.setdefault(key, i)
    return None


def minimax(cases):
    """Exact minimum worst-case number of unit-cost point inspections."""
    if not cases:
        raise ValueError('At least one legal case is required')
    r = cases[0].raster
    if any((c.raster.width, c.raster.height, c.raster.pitch)
           != (r.width, r.height, r.pitch) for c in cases):
        raise ValueError('Cases must have one observation grid')
    collision = indistinguishable_pair(cases)
    if collision is not None:
        return {'cost': 'infinity', 'ambiguity_pair': list(collision), 'policy': None,
                'worlds': len(cases), 'pixels': len(r.cells), 'states_evaluated': 0}
    count = len(cases)
    all_states = (1 << count) - 1
    queries = []
    seen_partitions = set()
    for p in range(len(r.cells)):
        groups = {}
        for i, c in enumerate(cases):
            v = c.raster.cells[p]
            groups[v] = groups.get(v, 0) | (1 << i)
        key = tuple(sorted(groups.values()))
        if len(groups) > 1 and key not in seen_partitions:
            seen_partitions.add(key)
            queries.append((p, groups))
    chosen = {}

    @lru_cache(None)
    def solve(state):
        answers = {cases[i].answer for i in range(count) if state & (1 << i)}
        if len(answers) == 1:
            return 0
        best, best_query = inf, None
        local_partitions = set()
        for p, groups in queries:
            pieces = {v: m & state for v, m in groups.items() if m & state}
            key = tuple(sorted(pieces.values()))
            if len(pieces) < 2 or key in local_partitions:
                continue
            local_partitions.add(key)
            worst = 0
            for sub in pieces.values():
                worst = max(worst, solve(sub))
                if 1 + worst >= best:
                    break
            if 1 + worst < best:
                best, best_query = 1 + worst, (p, pieces)
                if best == 1:
                    break
        chosen[state] = best_query
        return best

    optimum = solve(all_states)

    def policy(state):
        if solve(state) == 0:
            i = (state & -state).bit_length() - 1
            return {'answer': json_value(cases[i].answer)}
        item = chosen[state]
        if item is None:
            raise AssertionError('A separable case set must have a finite reader')
        p, pieces = item
        return {'pixel': p, 'xy': [p % r.width, p // r.width],
                'branches': {str(v): policy(sub) for v, sub in pieces.items()}}

    return {'cost': int(optimum), 'ambiguity_pair': None, 'policy': policy(all_states),
            'worlds': count, 'pixels': len(r.cells),
            'distinct_query_partitions': len(queries),
            'states_evaluated': solve.cache_info().currsize}


def apply_policy(policy, raster):
    if policy is None:
        raise ValueError('No finite policy exists')
    cost = 0
    while 'answer' not in policy:
        value = str(raster.cells[policy['pixel']])
        if value not in policy['branches']:
            raise ValueError('Raster is inconsistent with this policy convention')
        policy = policy['branches'][value]
        cost += 1
    return policy['answer'], cost
