#!/usr/bin/env python3
"""Independent Q58 witness checker; does not import analyze.py or finite.py.

Usage: python check.py specification.json report.json
Trusted base: Python, SymPy exact arithmetic, specification parsing, geometry.py.
The checker independently verifies every optimization alternative and witness.
"""
import argparse
import itertools
import json
from specification import canonical, finite_rows, digest


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_tree(proof, rows, answers, names, weights):
    require(canonical(proof['names']) == canonical(names) and canonical(proof['weights']) == canonical(weights), 'altered reading model')
    require(all(type(w) is int and w > 0 for w in weights), 'invalid reading weight')
    require(proof['cost'] is None or (type(proof['cost']) is int and proof['cost'] >= 0), 'invalid root cost type')
    root = ','.join(map(str, range(len(rows))))
    require(proof['root'] == root, 'incorrect root state')
    states = proof['states']
    visited = set()

    def verify(state_id):
        if state_id in visited:
            return
        require(state_id in states, 'missing Bellman state')
        node = states[state_id]
        require(node['cost'] is None or (type(node['cost']) is int and node['cost'] >= 0), 'invalid state cost type')
        indices = node['cases']
        require(indices == sorted(set(indices)) and indices, 'empty or repeated state cases')
        require(state_id == ','.join(map(str, indices)), 'state identifier mismatch')
        require(all(0 <= i < len(rows) for i in indices), 'invalid case index')
        visited.add(state_id)
        pure = len({canonical(answers[i]) for i in indices}) == 1
        if pure:
            require(node['cost'] == 0 and node['choice'] is None and node['splits'] == [], 'invalid pure leaf')
            require(canonical(node['answer']) == canonical(answers[indices[0]]), 'wrong leaf answer')
            return
        expected_tests = []
        candidate_costs = {}
        for j, name in enumerate(names):
            parts = {}
            for i in indices:
                parts.setdefault(canonical(rows[i][j]), []).append(i)
            if len(parts) < 2:
                continue
            expected_tests.append(name)
            declared = [s for s in node['splits'] if s['test'] == name]
            require(len(declared) == 1, 'missing or duplicated alternative test')
            split = declared[0]
            require(split['cost'] is None or (type(split['cost']) is int and split['cost'] >= 0), 'invalid alternative cost type')
            expected_branches = [{'value': json.loads(value), 'state': ','.join(map(str, ids))}
                                 for value, ids in sorted(parts.items())]
            require(split['branches'] == expected_branches, 'incorrect observation partition')
            costs = []
            for branch in expected_branches:
                require(len(states[branch['state']]['cases']) < len(indices), 'nondecreasing Bellman edge')
                verify(branch['state'])
                costs.append(states[branch['state']]['cost'])
            wanted = None if None in costs else weights[j] + max(costs)
            require(split['cost'] == wanted, 'incorrect alternative cost')
            candidate_costs[name] = wanted
        require([s['test'] for s in node['splits']] == expected_tests, 'extra or reordered test alternatives')
        finite = [c for c in candidate_costs.values() if c is not None]
        optimum = min(finite) if finite else None
        require(node['cost'] == optimum, 'false optimal cost or lower bound')
        if optimum is None:
            require(node['choice'] is None, 'impossible state has a strategy')
        else:
            require(node['choice'] in candidate_costs and candidate_costs[node['choice']] == optimum,
                    'chosen strategy is not optimal')

    def verify_displayed_tree(tree, state_id):
        node = states[state_id]
        if node['cost'] == 0:
            require(tree == {'answer': node['answer']}, 'displayed leaf differs from proof')
        elif node['cost'] is None:
            require(tree == {'impossible_cases': node['cases']}, 'displayed impossibility differs')
        else:
            require(tree.get('test') == node['choice'], 'displayed tree uses another test')
            split = next(s for s in node['splits'] if s['test'] == node['choice'])
            require(len(tree['branches']) == len(split['branches']), 'missing tree branch')
            for branch, expected in zip(tree['branches'], split['branches']):
                require(canonical(branch['value']) == canonical(expected['value']), 'tree value mismatch')
                verify_displayed_tree(branch['tree'], expected['state'])

    verify(root)
    require(visited == set(states), 'unreachable unverified proof records')
    require(proof['cost'] == states[root]['cost'], 'root cost mismatch')
    verify_displayed_tree(proof['tree'], root)
    return len(visited)


def certificate_sets(rows, answers, i):
    result = []
    width = len(rows[0])
    for size in range(width + 1):
        for chosen in itertools.combinations(range(width), size):
            if any(set(old) <= set(chosen) for old in result):
                continue
            bad = any(canonical(answers[k]) != canonical(answers[i])
                      and all(canonical(row[j]) == canonical(rows[i][j]) for j in chosen)
                      for k, row in enumerate(rows))
            if not bad:
                result.append(list(chosen))
    return result


def check_classification(data, classifications, salient=None):
    rows, answers = data['parallel_rows'], data['answers']
    names, ids, instances = data['parallel_names'], data['ids'], data['instances']
    geometric = data['primitive_names']
    salient = geometric if salient is None else salient
    require(len(classifications) == len(rows), 'missing case classifications')
    for i, record in enumerate(classifications):
        require(record['case'] == ids[i], 'wrong classified case')
        certs = certificate_sets(rows, answers, i)
        require(record['certificates'] == [[names[j] for j in c] for c in certs],
                'missing or nonminimal certificate')
        useful = set().union(*(set(c) for c in certs)) if certs else set()
        expected = []
        burden = 0
        for j, name in enumerate(names):
            if name not in geometric or not rows[i][j]:
                continue
            false = [k for k in range(len(rows)) if not rows[k][j]]
            layout = next((k for k in false if instances[k] == instances[i]), None)
            specialization = next((k for k in false if instances[k] != instances[i]), None)
            kind = 'universal' if not false else 'discriminative' if j in useful else 'incidental'
            burden += int(kind == 'incidental' and name in salient)
            expected.append({'primitive': name, 'class': kind,
                             'specialization_counterexample': None if specialization is None else ids[specialization],
                             'layout_counterexample': None if layout is None else ids[layout],
                             'certificate_indices': [k for k, c in enumerate(certs) if j in c]})
        require(canonical(record['cues']) == canonical(expected), 'false cue classification or counterexample')
        require(type(record['unwarranted_burden']) is int and record['unwarranted_burden'] == burden, 'wrong incidental burden')


def check_edits(data, classifications, edges, report):
    ids, names, rows = data['ids'], data['primitive_names'], data['primitive_rows']
    index = {name: i for i, name in enumerate(ids)}
    adjacency = [set() for _ in ids]
    for a, b in edges:
        adjacency[index[a]].add(index[b])
    wanted_invariant = {p: all(rows[a][j] == rows[b][j] for a in range(len(ids)) for b in adjacency[a])
                        for j, p in enumerate(names)}
    require(report['invariant'] == wanted_invariant, 'false edit invariant')
    reach = []
    for i in range(len(ids)):
        reachable = {i}
        while True:
            expanded = reachable | {b for a in reachable for b in adjacency[a]}
            if expanded == reachable:
                break
            reachable = expanded
        reach.append(reachable)
    require(report['reachable'] == {ids[i]: [ids[k] for k in sorted(r)] for i, r in enumerate(reach)},
            'false reachability')
    exposure = []
    for i, record in enumerate(classifications):
        accidental = [c for c in record['cues'] if c['class'] == 'incidental'
                      and c['specialization_counterexample'] is not None]
        witnesses = []
        for cue in accidental:
            j = names.index(cue['primitive'])
            counter = next((k for k in sorted(reach[i]) if not rows[k][j]), None)
            witnesses.append({'primitive': cue['primitive'], 'counterexample': None if counter is None else ids[counter]})
        exposure.append({'case': ids[i], 'artifacts': len(accidental),
                         'exposed': sum(w['counterexample'] is not None for w in witnesses), 'witnesses': witnesses})
    require(canonical(report['exposure']) == canonical(exposure), 'false artifact exposure')
    changes = [{'from': ids[a], 'to': ids[b],
                'changed': [names[j] for j in range(len(names)) if rows[a][j] != rows[b][j]]}
               for a in range(len(ids)) for b in sorted(adjacency[a]) if rows[a] != rows[b]]
    require(report['change_edges'] == changes, 'incorrect discrete change locus')


def check_finite(spec, report):
    data = finite_rows(spec)
    require(canonical(report['data']) == canonical(data), 'stored observations disagree with exact geometry or query')
    ps = [p.get('cost', 1) for p in spec.get('primitives', [])]
    ss = [s.get('cost', 1) for s in spec.get('site_selectors', [])]
    nodes = check_tree(report['sequential'], data['site_rows'], data['answers'], data['site_names'], ss)
    nodes += check_tree(report['parallel'], data['parallel_rows'], data['answers'], data['parallel_names'], ps + ss)
    check_classification(data, report['classification'], spec.get('salient'))
    check_edits(data, report['classification'], spec.get('edges', []), report['gestures'])
    require(canonical(report['metrics']) == canonical({'sequential_cost': report['sequential']['cost'],
                                  'parallel_cost': report['parallel']['cost'],
                                  'max_unwarranted_burden': max(r['unwarranted_burden'] for r in report['classification']),
                                  'exposure': report['gestures']['exposure']}), 'metrics differ from checked proofs')
    return {'cases': len(data['ids']), 'bellman_states': nodes}


def check(spec, report):
    require(report.get('schema') == 'q58-report/1', 'unsupported report schema')
    require(report.get('spec_sha256') == digest(spec), 'specification digest mismatch')
    require(report.get('name') == spec.get('name', ''), 'report name mismatch')
    require(report.get('mode') == spec.get('mode'), 'report mode mismatch')
    if spec['mode'] == 'finite':
        return check_finite(spec, report)
    if spec['mode'] == 'continuous':
        from check_motion import check_motion
        return check_motion(spec, report)
    if spec['mode'] == 'linear':
        from check_linear import check_linear
        return check_linear(spec, report)
    if spec['mode'] == 'product':
        from check_product import check_product
        return check_product(spec, report)
    raise ValueError('unsupported report mode')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('specification')
    parser.add_argument('report')
    args = parser.parse_args()
    with open(args.specification, encoding='utf-8') as stream:
        spec = json.load(stream)
    with open(args.report, encoding='utf-8') as stream:
        report = json.load(stream)
    result = check(spec, report)
    print(json.dumps({'verified': True, 'name': spec.get('name', ''), **result}, sort_keys=True))


if __name__ == '__main__':
    main()
