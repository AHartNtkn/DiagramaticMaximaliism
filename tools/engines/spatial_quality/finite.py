"""Exact finite observation decision trees and inclusion-minimal certificates.

No geometric truth is accepted by the command-line analyzer: it computes the
rows using geometry.py before invoking this purely combinatorial module.
None denotes infinite reading cost, never an unknown or timeout result.
"""
import itertools
import json
from functools import lru_cache


def key(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


def validate(rows, answers, names, weights):
    if not rows or len(rows) != len(answers):
        raise ValueError('a nonempty family with one answer per case is required')
    if len(set(names)) != len(names) or any(len(row) != len(names) for row in rows):
        raise ValueError('observation names must be unique and rows rectangular')
    if len(weights) != len(names) or any(type(w) is not int or w <= 0 for w in weights):
        raise ValueError('weights must be positive integers')


def solve(rows, answers, names, weights=None):
    weights = list(weights) if weights is not None else [1] * len(names)
    validate(rows, answers, names, weights)
    observations = [[key(x) for x in row] for row in rows]
    labels = [key(x) for x in answers]
    states = {}

    @lru_cache(None)
    def visit(indices):
        state_id = ','.join(map(str, indices))
        node = {'cases': list(indices), 'cost': None, 'choice': None, 'splits': []}
        states[state_id] = node
        if len({labels[i] for i in indices}) == 1:
            node.update(cost=0, answer=answers[indices[0]])
            return 0
        best = None
        for j, name in enumerate(names):
            parts = {}
            for i in indices:
                parts.setdefault(observations[i][j], []).append(i)
            if len(parts) <= 1:
                continue
            branches = []
            costs = []
            for value, part in sorted(parts.items()):
                child = tuple(part)
                child_cost = visit(child)
                costs.append(child_cost)
                branches.append({'value': json.loads(value), 'state': ','.join(map(str, child))})
            candidate = None if any(c is None for c in costs) else weights[j] + max(costs)
            node['splits'].append({'test': name, 'branches': branches, 'cost': candidate})
            if candidate is not None and (best is None or candidate < best):
                best = candidate
                node['choice'] = name
        node['cost'] = best
        return best

    initial = tuple(range(len(rows)))
    cost = visit(initial)
    root = ','.join(map(str, initial))

    def tree(state_id):
        node = states[state_id]
        if node['cost'] == 0:
            return {'answer': node['answer']}
        if node['cost'] is None:
            return {'impossible_cases': node['cases']}
        split = next(x for x in node['splits'] if x['test'] == node['choice'])
        return {'test': split['test'], 'branches': [
            {'value': b['value'], 'tree': tree(b['state'])} for b in split['branches']]}

    return {'cost': cost, 'names': names, 'weights': weights, 'root': root,
            'tree': tree(root), 'states': states}


def minimal_certificates(rows, answers, row_index):
    if not rows or not 0 <= row_index < len(rows):
        raise ValueError('invalid target row')
    width = len(rows[0])
    if any(len(row) != width for row in rows) or len(answers) != len(rows):
        raise ValueError('malformed observation table')
    target = rows[row_index]
    edges = [{j for j in range(width) if key(row[j]) != key(target[j])}
             for i, row in enumerate(rows) if key(answers[i]) != key(answers[row_index])]
    if any(not edge for edge in edges):
        return []
    certificates = []
    for size in range(width + 1):
        for combination in itertools.combinations(range(width), size):
            chosen = set(combination)
            if any(set(c) <= chosen for c in certificates):
                continue
            if all(chosen & edge for edge in edges):
                certificates.append(list(combination))
    return certificates


def classify(rows, answers, case_ids, instance_ids, names, salient=None, cue_names=None):
    """Classify true cues, retaining specialization and layout axes separately."""
    if cue_names is None:
        cue_names = names
    if not set(cue_names) <= set(names):
        raise ValueError('cue is not in the observation catalogue')
    if salient is None:
        salient = cue_names
    if not set(salient) <= set(names):
        raise ValueError('salient cue is not in the primitive catalogue')
    results = []
    for i, row in enumerate(rows):
        certs = minimal_certificates(rows, answers, i)
        useful = set().union(*(set(c) for c in certs)) if certs else set()
        cues = []
        burden = 0
        for j, name in enumerate(names):
            if name not in cue_names or not row[j]:
                continue
            false = [k for k, r in enumerate(rows) if not r[j]]
            layout = next((k for k in false if instance_ids[k] == instance_ids[i]), None)
            other = next((k for k in false if instance_ids[k] != instance_ids[i]), None)
            kind = 'universal' if not false else 'discriminative' if j in useful else 'incidental'
            if kind == 'incidental' and name in salient:
                burden += 1
            cues.append({'primitive': name, 'class': kind,
                         'specialization_counterexample': None if other is None else case_ids[other],
                         'layout_counterexample': None if layout is None else case_ids[layout],
                         'certificate_indices': [k for k, c in enumerate(certs) if j in c]})
        results.append({'case': case_ids[i], 'certificates': [[names[j] for j in c] for c in certs],
                        'cues': cues, 'unwarranted_burden': burden})
    return results


def edit_report(rows, case_ids, names, edges, classifications):
    """Directed finite edits, reflexive reachability, and exact exposure witnesses."""
    positions = {name: i for i, name in enumerate(case_ids)}
    if len(positions) != len(case_ids):
        raise ValueError('duplicate case id')
    adjacency = [set() for _ in rows]
    for a, b in edges:
        if a not in positions or b not in positions:
            raise ValueError('edit refers to an absent case')
        adjacency[positions[a]].add(positions[b])
    invariant = [all(rows[a][j] == rows[b][j] for a, links in enumerate(adjacency) for b in links)
                 for j in range(len(names))]
    reachable = []
    for start in range(len(rows)):
        seen = {start}
        todo = [start]
        while todo:
            for nxt in adjacency[todo.pop()]:
                if nxt not in seen:
                    seen.add(nxt)
                    todo.append(nxt)
        reachable.append(seen)
    exposure = []
    for i, record in enumerate(classifications):
        artifacts = [c for c in record['cues'] if c['class'] == 'incidental'
                     and c['specialization_counterexample'] is not None]
        witnesses = []
        for cue in artifacts:
            j = names.index(cue['primitive'])
            target = next((k for k in sorted(reachable[i]) if not rows[k][j]), None)
            witnesses.append({'primitive': cue['primitive'],
                              'counterexample': None if target is None else case_ids[target]})
        exposure.append({'case': case_ids[i], 'artifacts': len(artifacts),
                         'exposed': sum(w['counterexample'] is not None for w in witnesses),
                         'witnesses': witnesses})
    return {'invariant': dict(zip(names, invariant)),
            'reachable': {case_ids[i]: [case_ids[k] for k in sorted(s)] for i, s in enumerate(reachable)},
            'exposure': exposure,
            'change_edges': [{'from': case_ids[a], 'to': case_ids[b],
                              'changed': [names[j] for j in range(len(names)) if rows[a][j] != rows[b][j]]}
                             for a, links in enumerate(adjacency) for b in sorted(links)
                             if rows[a] != rows[b]]}
