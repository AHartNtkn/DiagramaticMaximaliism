"""Source-derived common-mark synthesis on a finite tree of graph contexts.

No diagrams, latent subset names, or compatibility tables enter the solver.
Python 3.10+ standard library only. See README.md for the exact policy and tariff.
"""
from functools import lru_cache
from itertools import combinations, product
from fractions import Fraction
import argparse
import json
from pathlib import Path


METRICS = ('local_records', 'global_records', 'incidences', 'transport_entries')


def _names(values, what):
    if not isinstance(values, list) or any(not isinstance(x, str) or not x for x in values):
        raise ValueError(f'{what} must be a list of nonempty strings')
    if len(values) != len(set(values)):
        raise ValueError(f'{what} must have distinct identifiers')


def normalize(source):
    """Validate source tables; quotient only the supplied attachment identities."""
    threshold = source.get('threshold', 1)
    if type(threshold) is not int or threshold not in (1, 2):
        raise ValueError('threshold must be 1 or 2')
    contexts = source.get('contexts')
    links = source.get('links')
    if not isinstance(contexts, list) or not contexts or not isinstance(links, list):
        raise ValueError('contexts must be nonempty and links must be a list')
    ids = [c.get('id') for c in contexts]
    _names(ids, 'context IDs')
    by_id = {x: i for i, x in enumerate(ids)}
    vertices, edge_sets = [], []
    for c in contexts:
        vs = c.get('vertices')
        _names(vs, 'vertices')
        es = set()
        for edge in c.get('edges', []):
            if not isinstance(edge, list) or len(edge) != 2 or len(set(edge)) != 2:
                raise ValueError('edges must be pairs of distinct vertex identifiers')
            if not set(edge) <= set(vs):
                raise ValueError('edge endpoint absent from context')
            e = frozenset(edge)
            if e in es:
                raise ValueError('duplicate edge')
            es.add(e)
        vertices.append(vs)
        edge_sets.append(es)
    n = len(contexts)
    if len(links) != n - 1:
        raise ValueError('the source attachment graph must be a tree')
    neighbors = [[] for _ in contexts]
    pair_edges = set()
    parsed_links = []
    parent = {(i, v): (i, v) for i, vs in enumerate(vertices) for v in vs}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        x, y = find(x), find(y)
        if x != y:
            parent[y] = x

    for li, link in enumerate(links):
        if link.get('left') not in by_id or link.get('right') not in by_id:
            raise ValueError('unknown context in attachment')
        a, b = by_id[link['left']], by_id[link['right']]
        pair = frozenset((a, b))
        if a == b or pair in pair_edges:
            raise ValueError('the source attachment graph must be a simple tree')
        pair_edges.add(pair)
        overlap = link.get('overlap')
        _names(overlap, 'overlap')
        maps = (link.get('left_map'), link.get('right_map'))
        for i, mapping in zip((a, b), maps):
            if not isinstance(mapping, dict) or set(mapping) != set(overlap):
                raise ValueError('attachment map domain differs from overlap')
            if len(set(mapping.values())) != len(mapping) or not set(mapping.values()) <= set(vertices[i]):
                raise ValueError('attachment maps must be injective into their contexts')
        for x in overlap:
            union((a, maps[0][x]), (b, maps[1][x]))
        neighbors[a].append((b, li))
        neighbors[b].append((a, li))
        parsed_links.append((a, b, maps[0], maps[1], tuple(overlap)))
    order, tree_parent, parent_link = [], {0: None}, {}
    todo = [0]
    while todo:
        i = todo.pop()
        order.append(i)
        for j, li in neighbors[i]:
            if j == tree_parent[i]:
                continue
            if j in tree_parent:
                raise ValueError('the source attachment graph must be a tree')
            tree_parent[j] = i
            parent_link[j] = li
            todo.append(j)
    if len(order) != n:
        raise ValueError('the source attachment graph must be a connected tree')
    roots = {}
    global_ids, global_vertices = {}, []
    for i, vs in enumerate(vertices):
        for v in vs:
            root = find((i, v))
            if root not in roots:
                roots[root] = len(global_vertices)
                global_vertices.append([])
            gi = roots[root]
            global_ids[i, v] = gi
            global_vertices[gi].append([ids[i], v])
        if len({global_ids[i, v] for v in vs}) != len(vs):
            raise ValueError('source attachments identify distinct vertices of one context')
    bags = [{global_ids[i, v] for v in vs} for i, vs in enumerate(vertices)]
    for a, b, lm, rm, overlap in parsed_links:
        declared = {global_ids[a, lm[x]] for x in overlap}
        if bags[a] & bags[b] != declared:
            raise ValueError('source intersection differs from its declared attachment')
    # Running intersection is checked, not inferred from a name convention.
    for gi in range(len(global_vertices)):
        nodes = {i for i in range(n) if gi in bags[i]}
        reached = set()
        todo = [next(iter(nodes))]
        while todo:
            i = todo.pop()
            if i in reached:
                continue
            reached.add(i)
            todo.extend(j for j, _ in neighbors[i] if j in nodes)
        if reached != nodes:
            raise ValueError('source vertices violate running intersection')
    observations = {}
    conflict = None
    for i, vs in enumerate(vertices):
        for u, v in combinations(vs, 2):
            key = tuple(sorted((global_ids[i, u], global_ids[i, v])))
            value = frozenset((u, v)) in edge_sets[i]
            row = {'context': ids[i], 'vertices': [u, v], 'value': value}
            if key in observations and observations[key][0] != value and conflict is None:
                conflict = {'global_pair': list(key), 'observations': observations[key][1] + [row]}
            if key not in observations:
                observations[key] = (value, [])
            observations[key][1].append(row)
    unknown = [list(p) for p in combinations(range(len(global_vertices)), 2) if p not in observations]
    source_info = {'status': 'conflict' if conflict else 'consistent',
                   'global_vertices': global_vertices, 'unknown_pairs': unknown,
                   'unknown_pair_count': len(unknown),
                   'completion_count': 0 if conflict else 2 ** len(unknown),
                   'completion_semantics': 'all simple graphs agreeing on every observed pair'}
    return {'contexts': contexts, 'ids': ids, 'vertices': vertices, 'edges': edge_sets,
            'links': parsed_links, 'neighbors': neighbors, 'parent': tree_parent,
            'parent_link': parent_link, 'order': order, 'threshold': threshold,
            'global_ids': global_ids, 'source_info': source_info, 'conflict': conflict}


def clique_supports(vertices, edges, minimum=1):
    """All sound supports, including nonmaximal supports and needed singletons."""
    return tuple(frozenset(c) for k in range(minimum, len(vertices) + 1)
                 for c in combinations(vertices, k)
                 if all(frozenset(e) in edges for e in combinations(c, 2)))


def _trace(model, i, li, support):
    a, b, lm, rm, overlap = model['links'][li]
    mapping = lm if i == a else rm
    return frozenset(x for x in overlap if mapping[x] in support)


def derive_threads(model):
    """Generate one connected, fully specified possible mark at a time."""
    r, n = model['threshold'], len(model['contexts'])
    cliques = [clique_supports(v, e, r) for v, e in zip(model['vertices'], model['edges'])]
    children = [[(j, li) for j, li in model['neighbors'][i] if model['parent'].get(j) == i]
                for i in range(n)]
    by_trace = {}
    for i in range(n):
        for _, li in model['neighbors'][i]:
            table = {}
            for c in cliques[i]:
                table.setdefault(_trace(model, i, li, c), []).append(c)
            by_trace[i, li] = table

    @lru_cache(None)
    def extend(i, support):
        partials = [tuple(support if j == i else None for j in range(n))]
        for child, li in children[i]:
            trace = _trace(model, i, li, support)
            if len(trace) < r:
                continue
            options = []
            for c in by_trace[child, li].get(trace, []):
                options.extend(extend(child, c))
            if not options:
                return ()
            partials = [tuple(x if x is not None else y for x, y in zip(p, q))
                        for p, q in product(partials, options)]
        return tuple(partials)

    obligations = [(i, frozenset(e)) for i, es in enumerate(model['edges'])
                   for e in sorted(es, key=lambda e: sorted(e))]
    threads = []
    seen = set()
    for i in range(n):
        for c in cliques[i]:
            if i in model['parent_link'] and len(_trace(model, i, model['parent_link'][i], c)) >= r:
                continue
            for supports in extend(i, c):
                if supports in seen:
                    continue
                seen.add(supports)
                mask = sum(1 << k for k, (j, edge) in enumerate(obligations)
                           if supports[j] is not None and edge <= supports[j])
                if not mask:
                    continue  # Positive-price, edge-only tasks need no edgeless mark.
                active = tuple(int(c is not None) for c in supports)
                matches = sum(active[a] and active[b] for a, b, *_ in model['links'])
                metrics = {'local_records': sum(active), 'global_records': 1,
                           'incidences': sum(len(c) for c in supports if c is not None),
                           'transport_entries': 2 * matches}
                threads.append({'supports': supports, 'mask': mask, 'active': active,
                                'metrics': metrics})
    return threads, obligations, [len(c) for c in cliques]


def exact_cover(threads, target, caps, weights, all_optima=False):
    """Exact integer recurrence, with safe column dominance for one optimum."""
    for t in threads:
        t['price'] = sum(weights[k] * t['metrics'][k] for k in METRICS)
        if t['price'] <= 0:
            raise ValueError('every possible mark must have strictly positive price')
    kept = list(range(len(threads)))
    if not all_optima:
        kept = []
        for i, a in enumerate(threads):
            dominated = False
            for j, b in enumerate(threads):
                if i == j or a['mask'] | b['mask'] != b['mask'] or b['price'] > a['price']:
                    continue
                if any(x > y for x, y in zip(b['active'], a['active'])):
                    continue
                if (b['mask'] != a['mask'] or b['price'] < a['price']
                        or b['active'] != a['active'] or j < i):
                    dominated = True
                    break
            if not dominated:
                kept.append(i)
    candidates = [threads[i] for i in kept]
    infinity = None

    @lru_cache(None)
    def solve(covered, residual):
        if covered == target:
            return 0, ((),)
        remaining = target & ~covered
        available = [j for j, t in enumerate(candidates)
                     if t['mask'] & remaining
                     and all(a <= b for a, b in zip(t['active'], residual))]
        options = None
        for bit in range(target.bit_length()):
            if remaining >> bit & 1:
                choices = [j for j in available if candidates[j]['mask'] >> bit & 1]
                if not choices:
                    return infinity, ()
                if options is None or len(choices) < len(options):
                    options = choices
        options.sort(key=lambda j: (Fraction(candidates[j]['price'],
                                            (candidates[j]['mask'] & remaining).bit_count()), j))
        best, answers = infinity, set()
        for j in options:
            t = candidates[j]
            if best is not None and t['price'] > best:
                continue
            new_covered = covered | t['mask']
            new_residual = tuple(b - a for a, b in zip(t['active'], residual))
            # A rational covering lower bound is independent of the chosen branch.
            new_remaining = target & ~new_covered
            if new_remaining and best is not None:
                rates = [Fraction(s['price'], (s['mask'] & new_remaining).bit_count())
                         for s in candidates if s['mask'] & new_remaining
                         and all(a <= b for a, b in zip(s['active'], new_residual))]
                if not rates:
                    continue
                bound = min(rates) * new_remaining.bit_count()
                lower = (bound.numerator + bound.denominator - 1) // bound.denominator
                if t['price'] + lower > best or (not all_optima and t['price'] + lower == best):
                    continue
            rest, tails = solve(new_covered, new_residual)
            if rest is None:
                continue
            value = t['price'] + rest
            if best is None or value < best:
                best, answers = value, set()
            if value == best:
                for tail in tails:
                    answers.add(tuple(sorted((kept[j],) + tail)))
                    if not all_optima:
                        break
        if not all_optima and answers:
            answers = {min(answers)}
        return best, tuple(sorted(answers))

    value, choices = solve(0, tuple(caps))
    info = solve.cache_info()
    return value, choices, {'generated_threads': len(threads), 'searched_threads': len(kept),
                            'recurrence_states': info.currsize, 'cache_hits': info.hits,
                            'all_optima_enumerated': all_optima}


def materialize(model, threads, chosen):
    contexts = [{'id': cid, 'marks': []} for cid in model['ids']]
    global_marks, metrics = [], {k: 0 for k in METRICS}
    for number, ci in enumerate(chosen):
        thread, gid = threads[ci], f'w{number:03d}'
        global_support = set()
        for i, support in enumerate(thread['supports']):
            if support is not None:
                lid = f'm{len(contexts[i]["marks"]):03d}'
                contexts[i]['marks'].append({'id': lid, 'global_id': gid, 'support': sorted(support)})
                global_support.update(model['global_ids'][i, v] for v in support)
        global_marks.append({'id': gid, 'support': sorted(global_support)})
        for key in METRICS:
            metrics[key] += thread['metrics'][key]
    correspondences = []
    for li, (a, b, lm, rm, overlap) in enumerate(model['links']):
        pairs = []
        right = {m['global_id']: m for m in contexts[b]['marks']}
        for mark in contexts[a]['marks']:
            trace = _trace(model, a, li, mark['support'])
            if len(trace) >= model['threshold']:
                partner = right[mark['global_id']]
                pairs.append({'left': mark['id'], 'right': partner['id'], 'trace': sorted(trace)})
        correspondences.append({'left': model['ids'][a], 'right': model['ids'][b], 'pairs': pairs})
    return {'contexts': contexts, 'correspondences': correspondences, 'global_marks': global_marks}, metrics


def read_adjacency(context, u, v):
    """Read only the synthesized sparse incidence rows; report exact probe counts."""
    probes, comparisons = 0, 1  # The initial endpoint equality test.
    if u == v:
        return {'answer': False, 'witness': None, 'probes': 0, 'comparisons': 1}
    probes += 1  # The local mark-array length.
    for mark in context['marks']:
        probes += 1  # The stored support length.
        found_u = found_v = False
        for x in mark['support']:
            probes += 1
            comparisons += 2
            found_u |= x == u
            found_v |= x == v
        if found_u and found_v:
            probes += 1  # The local mark identifier returned as certificate.
            return {'answer': True, 'witness': mark['id'], 'probes': probes, 'comparisons': comparisons}
    return {'answer': False, 'witness': None, 'probes': probes, 'comparisons': comparisons}


def navigate(design, left, right, mark_id):
    """Sparse correspondence scan. An invisible mark yields no displayed target."""
    probes, comparisons = 1, 0  # The correspondence-array length.
    for link in design['correspondences']:
        probes += 2  # Read the two context IDs once.
        comparisons += 4  # Evaluate both orientations, without short-circuiting.
        forward_left, forward_right = link['left'] == left, link['right'] == right
        reverse_left, reverse_right = link['left'] == right, link['right'] == left
        if forward_left and forward_right:
            source, target = 'left', 'right'
        elif reverse_left and reverse_right:
            source, target = 'right', 'left'
        else:
            continue
        probes += 1  # The selected mark-pair-array length.
        for pair in link['pairs']:
            probes += 1
            comparisons += 1
            if pair[source] == mark_id:
                return {'mark': pair[target], 'probes': probes + 1, 'comparisons': comparisons}
        return {'mark': None, 'probes': probes, 'comparisons': comparisons}
    raise ValueError('navigation requires a declared attachment')


def runtime_payload(source, design):
    """Discard proof metadata; this is the layout priced by stored_cells.

    Each mark row stores a local ID, its length, and one reference per member.
    Each correspondence stores two local IDs. Per-array lengths, source labels,
    and source attachment maps contribute a fixed input-dependent cost.
    """
    source_contexts = {c['id']: c for c in source['contexts']}
    attachments = {frozenset((e['left'], e['right'])): e for e in source['links']}
    links = []
    for e in design['correspondences']:
        attachment = attachments[frozenset((e['left'], e['right']))]
        lm, rm = attachment['left_map'], attachment['right_map']
        if attachment['left'] != e['left']:
            lm, rm = rm, lm
        links.append({'left': e['left'], 'right': e['right'],
                      'source_map': [{'overlap': x, 'left': lm[x], 'right': rm[x]}
                                     for x in attachment['overlap']],
                      'pairs': [{'left': p['left'], 'right': p['right']} for p in e['pairs']]})
    return {
        'contexts': [{'id': c['id'], 'vertices': list(source_contexts[c['id']]['vertices']),
                      'marks': [{'id': m['id'], 'support': list(m['support'])}
                                for m in c['marks']]}
                     for c in design['contexts']],
        'correspondences': links,
    }


def synthesize(source, weights=None, caps=None, all_optima=False):
    model = normalize(source)
    if model['conflict']:
        return {'status': 'source_conflict', 'source': model['source_info'],
                'counterexample': model['conflict']}
    tariff = {key: 0 for key in METRICS}
    if weights is None:
        tariff['local_records'] = 1
    else:
        if set(weights) - set(METRICS):
            raise ValueError('unknown tariff coordinate')
        tariff.update(weights)
    if any(type(x) is not int or x < 0 for x in tariff.values()) or not any(tariff.values()):
        raise ValueError('tariff coordinates must be nonnegative integers, not all zero')
    threads, obligations, counts = derive_threads(model)
    # Every positive-price optimum is irredundant, hence has at most |obligations| marks.
    cap_map = {} if caps is None else caps
    if set(cap_map) - set(model['ids']):
        raise ValueError('cap names an unknown context')
    if any(type(x) is not int or x < 0 for x in cap_map.values()):
        raise ValueError('local record caps must be nonnegative integers')
    limits = [min(cap_map.get(cid, len(obligations)), len(obligations)) for cid in model['ids']]
    target = (1 << len(obligations)) - 1
    value, choices, stats = exact_cover(threads, target, limits, tariff, all_optima)
    result = {'status': 'infeasible' if value is None else 'optimal', 'cost': value,
              'weights': tariff, 'caps': cap_map, 'threshold': model['threshold'],
              'source': model['source_info'], 'search': dict(stats, clique_counts=counts,
                                                          edge_obligations=len(obligations)),
              'policy': 'connected mark identities; all and only exposed traces matched'}
    if value is None:
        result['failure_scope'] = 'declared mark policy, tariff, and local upper bounds; source graphs are consistent'
        return result
    design, metrics = materialize(model, threads, choices[0])
    reader_costs = {}
    runtime = runtime_payload(source, design)
    for source_context, display in zip(model['contexts'], runtime['contexts']):
        readings = [read_adjacency(display, u, v)
                    for u, v in product(source_context['vertices'], repeat=2)]
        reader_costs[display['id']] = {
            'queries_checked': len(readings),
            'worst_probes': max((x['probes'] for x in readings), default=0),
            'worst_comparisons': max((x['comparisons'] for x in readings), default=0)}
    metrics['stored_cells'] = 2 * metrics['local_records'] + metrics['incidences'] + metrics['transport_entries']
    fixed = (sum(len(v) for v in model['vertices']) + 3 * sum(len(x[4]) for x in model['links'])
             + 3 * len(model['contexts']) + 4 * len(model['links']) + 2)
    result.update({'design': design, 'metrics': metrics, 'readers': reader_costs,
                   'fixed_source_identifier_and_attachment_cells': fixed,
                   'selection_policy': 'first minimum in an explicit finite enumeration; not a symmetry-invariant choice'})
    if all_optima:
        result['optimal_designs'] = [materialize(model, threads, c)[0] for c in choices]
        result['optimal_design_count'] = len(choices)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--caps', default='{}', help='JSON map from context ID to maximum local mark count')
    parser.add_argument('--weights', default=None, help='JSON tariff; default minimizes local records')
    parser.add_argument('--all-optima', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = synthesize(json.loads(args.source.read_text()),
                        caps=json.loads(args.caps),
                        weights=None if args.weights is None else json.loads(args.weights),
                        all_optima=args.all_optima)
    text = json.dumps(result, indent=2, sort_keys=True) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    else:
        print(text, end='')


if __name__ == '__main__':
    main()
