"""Independent verification of source, incidence, identity, and cost certificates.

This module does not import the synthesis engine. It checks a displayed witness,
not its optimality or the completeness of a reported list of optimal witnesses.
Its holonomy checker also accepts arbitrary finite correspondence networks.
"""
import argparse
from collections import deque
from itertools import combinations, product
import json
from pathlib import Path


TARIFF_COORDINATES = ('local_records', 'global_records', 'incidences', 'transport_entries')


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _names(value, description):
    _require(isinstance(value, list), f'{description} must be a list')
    _require(all(isinstance(x, str) and x for x in value),
             f'{description} must use nonempty string identifiers')
    _require(len(value) == len(set(value)), f'{description} has duplicate identifiers')
    return value


def _source(source):
    """Reconstruct quotient classes by graph traversal, including all pair values."""
    _require(isinstance(source, dict), 'source must be a mapping')
    threshold = source.get('threshold', 1)
    _require(type(threshold) is int and threshold in (1, 2), 'threshold must be 1 or 2')
    contexts = source.get('contexts')
    _require(isinstance(contexts, list) and contexts, 'source contexts must be a nonempty list')
    _require(all(isinstance(c, dict) for c in contexts), 'source contexts must be mappings')
    ids = _names([c.get('id') for c in contexts], 'context IDs')
    vertices, edges, tokens = {}, {}, []
    for context in contexts:
        cid = context['id']
        vs = _names(context.get('vertices'), f'vertices of {cid}')
        vertices[cid] = list(vs)
        tokens.extend((cid, v) for v in vs)
        listed_edges = context.get('edges', [])
        _require(isinstance(listed_edges, list), f'edges of {cid} must be a list')
        es = set()
        for edge in listed_edges:
            _names(edge, f'edge in {cid}')
            _require(len(edge) == 2 and set(edge) <= set(vs), f'invalid edge in {cid}')
            key = frozenset(edge)
            _require(key not in es, f'duplicate edge in {cid}')
            es.add(key)
        edges[cid] = es
    links = source.get('links')
    _require(isinstance(links, list), 'source links must be a list')
    equality = {token: set() for token in tokens}
    parsed_links, link_by_pair = [], {}
    for link in links:
        _require(isinstance(link, dict), 'source links must be mappings')
        a, b = link.get('left'), link.get('right')
        _require(a in vertices and b in vertices and a != b, 'source link has invalid contexts')
        pair = frozenset((a, b))
        _require(pair not in link_by_pair, 'duplicate source attachment')
        overlap = _names(link.get('overlap'), f'overlap {a},{b}')
        left_map, right_map = link.get('left_map'), link.get('right_map')
        for cid, mapping in ((a, left_map), (b, right_map)):
            _require(isinstance(mapping, dict) and set(mapping) == set(overlap),
                     f'attachment map to {cid} has the wrong domain')
            _require(all(isinstance(v, str) for v in mapping.values()),
                     f'attachment map to {cid} has invalid values')
            _require(len(set(mapping.values())) == len(mapping)
                     and set(mapping.values()) <= set(vertices[cid]),
                     f'attachment map to {cid} is not an injection into its vertices')
        parsed = {'left': a, 'right': b, 'overlap': list(overlap),
                  'maps': {a: left_map, b: right_map}}
        parsed_links.append(parsed)
        link_by_pair[pair] = parsed
        for name in overlap:
            u, v = (a, left_map[name]), (b, right_map[name])
            equality[u].add(v)
            equality[v].add(u)
    token_order = {token: i for i, token in enumerate(tokens)}
    quotient, global_vertices = {}, []
    for token in tokens:
        if token in quotient:
            continue
        seen, todo = set(), [token]
        while todo:
            current = todo.pop()
            if current in seen:
                continue
            seen.add(current)
            todo.extend(equality[current] - seen)
        group = sorted(seen, key=token_order.__getitem__)
        gi = len(global_vertices)
        global_vertices.append([list(t) for t in group])
        for t in group:
            quotient[t] = gi
    bags = {}
    for cid in ids:
        bags[cid] = {quotient[cid, v] for v in vertices[cid]}
        _require(len(bags[cid]) == len(vertices[cid]),
                 f'attachments identify distinct source vertices in {cid}')
    for link in parsed_links:
        a, b = link['left'], link['right']
        declared = {quotient[a, link['maps'][a][v]] for v in link['overlap']}
        _require(bags[a] & bags[b] == declared,
                 f'actual intersection of {a},{b} differs from the supplied overlap')
    observations = {}
    for cid in ids:
        for u, v in combinations(vertices[cid], 2):
            pair = tuple(sorted((quotient[cid, u], quotient[cid, v])))
            observations.setdefault(pair, []).append(
                {'context': cid, 'vertices': [u, v], 'value': frozenset((u, v)) in edges[cid]})
    conflicts = [{'global_pair': list(pair), 'observations': rows}
                 for pair, rows in sorted(observations.items())
                 if len({r['value'] for r in rows}) > 1]
    unknown = [list(pair) for pair in combinations(range(len(global_vertices)), 2)
               if pair not in observations]
    info = {'status': 'conflict' if conflicts else 'consistent',
            'global_vertices': global_vertices, 'unknown_pairs': unknown,
            'unknown_pair_count': len(unknown),
            'completion_count': 0 if conflicts else 2 ** len(unknown),
            'completion_semantics': 'all simple graphs agreeing on every observed pair'}
    return {'ids': ids, 'vertices': vertices, 'edges': edges, 'links': parsed_links,
            'link_by_pair': link_by_pair, 'threshold': threshold, 'quotient': quotient,
            'bags': bags, 'observations': observations, 'conflicts': conflicts, 'info': info}


def _path(adjacency, start, finish):
    previous, todo = {start: None}, deque([start])
    while todo:
        node = todo.popleft()
        if node == finish:
            path = []
            while node is not None:
                path.append(list(node))
                node = previous[node]
            return list(reversed(path))
        for other in sorted(adjacency[node]):
            if other not in previous:
                previous[other] = node
                todo.append(other)
    return []


def check_holonomy(design):
    """Check whether correspondence-generated identity collapses local records.

    Supports and source observations are deliberately not used here. This is a
    reusable identity check for a finite network, including networks with cycles.
    A collision includes an explicit route between distinct records of one view.
    """
    errors, collisions, adjacency = [], [], {}
    try:
        _require(isinstance(design, dict), 'design must be a mapping')
        contexts = design.get('contexts')
        _require(isinstance(contexts, list), 'design contexts must be a list')
        ids = _names([c.get('id') for c in contexts], 'design context IDs')
        for context in contexts:
            marks = context.get('marks')
            _require(isinstance(marks, list), 'local marks must be a list')
            names = _names([m.get('id') for m in marks], f'mark IDs at {context["id"]}')
            for name in names:
                adjacency[context['id'], name] = set()
        correspondences = design.get('correspondences')
        _require(isinstance(correspondences, list), 'correspondences must be a list')
        for correspondence in correspondences:
            a, b = correspondence.get('left'), correspondence.get('right')
            _require(a in ids and b in ids and a != b, 'correspondence has invalid contexts')
            pairs = correspondence.get('pairs')
            _require(isinstance(pairs, list), 'correspondence pairs must be a list')
            left_seen, right_seen = set(), set()
            for pair in pairs:
                left, right = pair.get('left'), pair.get('right')
                _require(isinstance(left, str) and isinstance(right, str),
                         'correspondence endpoints must be mark IDs')
                u, v = (a, left), (b, right)
                if u not in adjacency or v not in adjacency:
                    errors.append(f'correspondence references an absent mark: {u}, {v}')
                    continue
                if left in left_seen or right in right_seen:
                    errors.append(f'correspondence {a},{b} is not a bijection of its listed records')
                left_seen.add(left)
                right_seen.add(right)
                adjacency[u].add(v)
                adjacency[v].add(u)
        visited, classes = set(), []
        for record in adjacency:
            if record in visited:
                continue
            group, todo = set(), [record]
            while todo:
                node = todo.pop()
                if node in group:
                    continue
                group.add(node)
                todo.extend(adjacency[node] - group)
            visited.update(group)
            classes.append([list(x) for x in sorted(group)])
            by_context = {}
            for cid, local_id in sorted(group):
                by_context.setdefault(cid, []).append(local_id)
            for cid, names in by_context.items():
                if len(names) > 1:
                    collisions.append({'context': cid, 'marks': names,
                                       'path': _path(adjacency, (cid, names[0]), (cid, names[1]))})
                    errors.append(f'holonomy identifies distinct marks in {cid}: {names}')
        return {'status': 'invalid' if errors else 'valid', 'errors': errors,
                'classes': classes, 'collisions': collisions}
    except (ValueError, TypeError, KeyError, AttributeError) as error:
        return {'status': 'invalid', 'errors': errors + [str(error)],
                'classes': [], 'collisions': collisions}


def _reader_costs(vertices, marks):
    """Evaluate the stated sparse-row scan tariff, independently of the solver."""
    worst_probes = worst_comparisons = 0
    for u, v in product(vertices, repeat=2):
        probes, comparisons = (0, 1) if u == v else (1, 1)
        if u != v:
            for mark in marks:
                support = mark['support']
                probes += 1 + len(support)
                comparisons += 2 * len(support)
                if u in support and v in support:
                    probes += 1
                    break
        worst_probes = max(worst_probes, probes)
        worst_comparisons = max(worst_comparisons, comparisons)
    return {'queries_checked': len(vertices) ** 2, 'worst_probes': worst_probes,
            'worst_comparisons': worst_comparisons}


def _check_one(model, result, require_metrics=True):
    errors = []
    design = result.get('design')
    _require(isinstance(design, dict), 'result has no design mapping')
    contexts = design.get('contexts')
    _require(isinstance(contexts, list), 'design contexts must be a list')
    names = _names([c.get('id') for c in contexts], 'design context IDs')
    _require(set(names) == set(model['ids']), 'design contexts differ from source contexts')
    display = {c['id']: c for c in contexts}
    records, records_by_context = {}, {}
    for cid in model['ids']:
        marks = display[cid].get('marks')
        _require(isinstance(marks, list), f'marks at {cid} must be a list')
        _names([m.get('id') for m in marks], f'mark IDs at {cid}')
        records_by_context[cid] = {}
        for mark in marks:
            mid, gid = mark['id'], mark.get('global_id')
            _require(isinstance(gid, str) and gid, f'mark {cid},{mid} has no global ID')
            support = _names(mark.get('support'), f'support of {cid},{mid}')
            if not set(support) <= set(model['vertices'][cid]):
                errors.append(f'mark {cid},{mid} supports an absent source vertex')
            if len(support) < model['threshold']:
                errors.append(f'mark {cid},{mid} is below the declared visibility threshold')
            for pair in combinations(support, 2):
                if frozenset(pair) not in model['edges'][cid]:
                    errors.append(f'mark {cid},{mid} creates a nonedge {list(pair)}')
            records[cid, mid] = mark
            records_by_context[cid][mid] = mark
        for pair in combinations(model['vertices'][cid], 2):
            observed = frozenset(pair) in model['edges'][cid]
            witnessed = any(set(pair) <= set(mark['support']) for mark in marks)
            if observed and not witnessed:
                errors.append(f'uncovered source edge in {cid}: {list(pair)}')
            if witnessed and not observed:
                errors.append(f'display reads a source nonedge as adjacent in {cid}: {list(pair)}')
    correspondences = design.get('correspondences')
    _require(isinstance(correspondences, list), 'correspondences must be a list')
    seen_links, pair_count, trace_memberships = set(), 0, 0
    for correspondence in correspondences:
        a, b = correspondence.get('left'), correspondence.get('right')
        _require(isinstance(a, str) and isinstance(b, str), 'correspondence contexts must be strings')
        key = frozenset((a, b))
        if key in seen_links:
            errors.append(f'duplicate correspondence table for {a},{b}')
        seen_links.add(key)
        if key not in model['link_by_pair']:
            errors.append(f'correspondence uses an undeclared source attachment {a},{b}')
            continue
        link = model['link_by_pair'][key]
        traces = {}
        for cid in (a, b):
            mapping = link['maps'][cid]
            traces[cid] = {mid: {x for x in link['overlap'] if mapping[x] in mark['support']}
                           for mid, mark in records_by_context[cid].items()}
        exposed = {cid: {mid for mid, trace in traces[cid].items()
                         if len(trace) >= model['threshold']} for cid in (a, b)}
        pairs = correspondence.get('pairs')
        _require(isinstance(pairs, list), 'correspondence pairs must be a list')
        used_left, used_right = set(), set()
        pair_count += len(pairs)
        for pair in pairs:
            left, right = pair.get('left'), pair.get('right')
            _require(isinstance(left, str) and isinstance(right, str), 'correspondence needs local mark IDs')
            trace = _names(pair.get('trace'), 'reported support trace')
            trace_memberships += len(trace)
            if left in used_left or right in used_right:
                errors.append(f'correspondence {a},{b} is not a bijection: a local record is reused')
            used_left.add(left)
            used_right.add(right)
            if (a, left) not in records or (b, right) not in records:
                errors.append(f'correspondence {a},{b} references an absent local mark')
                continue
            lt, rt = traces[a][left], traces[b][right]
            if set(trace) != lt or set(trace) != rt or len(trace) < model['threshold']:
                errors.append(f'correspondence {a},{b} has a wrong or unexposed trace for {left},{right}')
            if records[a, left]['global_id'] != records[b, right]['global_id']:
                errors.append(f'correspondence {a},{b} disagrees with retained global mark identity')
        if used_left != exposed[a] or used_right != exposed[b]:
            errors.append(f'correspondence {a},{b} is not a bijection of all and only exposed records')
    if seen_links != set(model['link_by_pair']):
        errors.append('correspondence tables do not cover exactly the supplied attachments')
    holonomy = check_holonomy(design)
    errors.extend(holonomy['errors'])
    declared_marks = design.get('global_marks')
    _require(isinstance(declared_marks, list), 'global_marks must be a list')
    _names([m.get('id') for m in declared_marks], 'global mark IDs')
    global_supports = {}
    for mark in declared_marks:
        support = mark.get('support')
        _require(isinstance(support, list) and all(type(x) is int for x in support),
                 f'global support {mark["id"]} must list integer quotient-vertex indices')
        _require(len(support) == len(set(support)), f'duplicate member in global support {mark["id"]}')
        _require(all(0 <= x < len(model['info']['global_vertices']) for x in support),
                 f'global support {mark["id"]} refers to an absent quotient vertex')
        global_supports[mark['id']] = set(support)
    class_global_ids = []
    for group in holonomy['classes']:
        gids = {records[tuple(record)]['global_id'] for record in group}
        if len(gids) != 1:
            errors.append(f'one transported identity has several global IDs: {sorted(gids)}')
            continue
        gid = next(iter(gids))
        class_global_ids.append(gid)
        union = {model['quotient'][cid, vertex]
                 for cid, mid in group for vertex in records[cid, mid]['support']
                 if (cid, vertex) in model['quotient']}
        if gid not in global_supports:
            errors.append(f'transported global mark {gid} has no declared support')
        elif union != global_supports[gid]:
            errors.append(f'global support {gid} differs from the union of its transported local supports')
    if len(class_global_ids) != len(set(class_global_ids)):
        errors.append('one global ID is assigned to disconnected transported identities')
    if set(class_global_ids) != set(global_supports):
        errors.append('declared global marks are not exactly the transported mark identities')
    for gid, support in global_supports.items():
        for cid in model['ids']:
            expected = {v for v in model['vertices'][cid] if model['quotient'][cid, v] in support}
            actual = [mark for mark in display[cid]['marks'] if mark['global_id'] == gid]
            if len(expected) >= model['threshold']:
                if len(actual) != 1 or set(actual[0]['support']) != expected:
                    errors.append(f'global mark {gid} has the wrong visible restriction in {cid}')
            elif actual:
                errors.append(f'global mark {gid} has a displayed restriction below threshold in {cid}')
    chosen_edges = {tuple(pair) for support in global_supports.values()
                    for pair in combinations(sorted(support), 2)}
    for pair, observations in model['observations'].items():
        if (pair in chosen_edges) != observations[0]['value']:
            errors.append(f'global mark completion disagrees with observed pair {list(pair)}')
    metrics = {'local_records': len(records), 'global_records': len(global_supports),
               'incidences': sum(len(m['support']) for m in records.values()),
               'transport_entries': 2 * pair_count,
               'global_memberships': sum(len(s) for s in global_supports.values())}
    metrics['stored_cells'] = (2 * metrics['local_records'] + metrics['incidences']
                               + metrics['transport_entries'])
    metrics['global_support_table_cells'] = 2 * metrics['global_records'] + metrics['global_memberships']
    metrics['local_to_global_reference_cells'] = metrics['local_records']
    metrics['retained_global_witness_cells'] = (metrics['global_support_table_cells']
                                               + metrics['local_to_global_reference_cells'])
    # The direct count above also works for cyclic inputs. The subtraction law
    # is checked only when each transported identity is a tree.
    if not holonomy['errors'] and pair_count == len(records) - len(holonomy['classes']):
        if metrics['global_memberships'] != metrics['incidences'] - trace_memberships:
            errors.append('global membership count disagrees with the tree incidence subtraction law')
    claimed = result.get('metrics')
    if require_metrics:
        _require(isinstance(claimed, dict), 'result has no metric certificate')
    if claimed is not None:
        _require(isinstance(claimed, dict), 'metrics must be a mapping')
        for key, value in claimed.items():
            if key not in metrics:
                errors.append(f'unknown metric {key} cannot be certified')
            elif type(value) is not int or value != metrics[key]:
                errors.append(f'metric {key} is {value!r}; independent count is {metrics[key]}')
    weights = result.get('weights')
    _require(isinstance(weights, dict) and not set(weights) - set(TARIFF_COORDINATES),
             'weights must use the declared tariff coordinates')
    _require(all(type(x) is int and x >= 0 for x in weights.values()) and any(weights.values()),
             'weights must be nonnegative integers with at least one positive coordinate')
    cost = sum(weights.get(key, 0) * metrics[key] for key in TARIFF_COORDINATES)
    if type(result.get('cost')) is not int or result.get('cost') != cost:
        errors.append(f'claimed cost is {result.get("cost")!r}; independent cost is {cost}')
    caps = result.get('caps', {})
    _require(isinstance(caps, dict), 'caps must be a mapping')
    for cid, cap in caps.items():
        if cid not in display or type(cap) is not int or cap < 0:
            errors.append(f'invalid local count cap for {cid}')
        elif len(display[cid]['marks']) > cap:
            errors.append(f'local record count at {cid} exceeds cap {cap}')
    reader_costs = {cid: _reader_costs(model['vertices'][cid], display[cid]['marks'])
                    for cid in model['ids']}
    if 'readers' in result and result['readers'] != reader_costs:
        errors.append('claimed adjacency reader costs differ from independent scan counts')
    fixed = (2 + 3 * len(model['ids'])
             + sum(len(vs) for vs in model['vertices'].values())
             + 4 * len(model['links'])
             + 3 * sum(len(link['overlap']) for link in model['links']))
    if ('fixed_source_identifier_and_attachment_cells' in result
            and result['fixed_source_identifier_and_attachment_cells'] != fixed):
        errors.append('fixed source identifier and attachment storage is miscounted')
    unknown = [tuple(pair) for pair in model['info']['unknown_pairs']]
    completion = {
        'observed_positive_pairs': [list(pair) for pair, rows in sorted(model['observations'].items())
                                    if rows[0]['value']],
        'observed_negative_pairs': [list(pair) for pair, rows in sorted(model['observations'].items())
                                    if not rows[0]['value']],
        'unknown_pairs': model['info']['unknown_pairs'],
        'chosen_edges': [list(pair) for pair in sorted(chosen_edges)],
        'chosen_unknown_edges': [list(pair) for pair in unknown if pair in chosen_edges],
        'chosen_unknown_nonedges': [list(pair) for pair in unknown if pair not in chosen_edges],
        'semantics': 'A chosen graph completion; unknown pair values are not entailed by the source.',
    }
    return {'status': 'invalid' if errors else 'valid', 'errors': errors,
            'certificate_kind': 'feasible_design', 'optimality': 'not_checked',
            'metrics': metrics, 'cost': cost, 'source': model['info'], 'completion': completion,
            'holonomy': holonomy, 'readers': reader_costs,
            'fixed_source_identifier_and_attachment_cells': fixed}


def check_design(source, result):
    """Return an independent feasibility check, never an optimality assertion."""
    try:
        model = _source(source)
        _require(isinstance(result, dict), 'result must be a mapping')
        errors = []
        metadata = result.get('source')
        if metadata is not None:
            _require(isinstance(metadata, dict), 'result source metadata must be a mapping')
            for key, value in model['info'].items():
                if key in metadata and metadata[key] != value:
                    errors.append(f'source metadata {key} differs from the independently reconstructed source')
        if 'threshold' in result and result['threshold'] != model['threshold']:
            errors.append('result threshold differs from the source threshold')
        if result.get('status') == 'infeasible':
            return {'status': 'invalid' if errors else 'not_a_feasibility_certificate',
                    'errors': errors, 'optimality': 'not_checked', 'source': model['info'],
                    'reason': 'An infeasible flag does not prove absence of a display; rerun a complete search or supply an obstruction proof.'}
        if result.get('status') == 'source_conflict':
            if not model['conflicts']:
                errors.append('a source conflict was claimed, but all observed pair values agree')
            return {'status': 'invalid' if errors else 'valid', 'errors': errors,
                    'certificate_kind': 'source_conflict', 'optimality': 'not_checked',
                    'source': model['info'], 'conflicts': model['conflicts']}
        if model['conflicts']:
            errors.append('source observations disagree, so no displayed graph completion exists')
            return {'status': 'invalid', 'errors': errors, 'source': model['info'],
                    'conflicts': model['conflicts'], 'optimality': 'not_checked'}
        _require(result.get('status') in ('optimal', 'feasible'), 'result does not claim a feasible design')
        checked = _check_one(model, result)
        checked['errors'] = errors + checked['errors']
        alternatives = result.get('optimal_designs')
        if alternatives is not None:
            _require(isinstance(alternatives, list), 'optimal_designs must be a list')
            if result.get('optimal_design_count') != len(alternatives):
                checked['errors'].append('reported optimal_design_count differs from the listed designs')
            identities = set()
            for number, design in enumerate(alternatives):
                candidate = {key: result[key] for key in ('status', 'weights', 'cost', 'caps') if key in result}
                candidate['design'] = design
                alternative = _check_one(model, candidate, require_metrics=False)
                checked['errors'].extend(f'listed alternative {number}: {error}'
                                         for error in alternative['errors'])
                identity = tuple(sorted(tuple(sorted(m['support'])) for m in design['global_marks']))
                if identity in identities:
                    checked['errors'].append(f'listed alternative {number} duplicates an earlier global witness up to mark renaming')
                identities.add(identity)
            checked['listed_alternatives_checked'] = len(alternatives)
            checked['all_optima_completeness'] = 'not_checked'
        checked['status'] = 'invalid' if checked['errors'] else 'valid'
        return checked
    except (ValueError, TypeError, KeyError, AttributeError) as error:
        return {'status': 'invalid', 'errors': [str(error)], 'optimality': 'not_checked'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('result', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    checked = check_design(json.loads(args.source.read_text()), json.loads(args.result.read_text()))
    rendered = json.dumps(checked, indent=2, sort_keys=True) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered)
    else:
        print(rendered, end='')
    return 0 if checked['status'] == 'valid' else 1


if __name__ == '__main__':
    raise SystemExit(main())
