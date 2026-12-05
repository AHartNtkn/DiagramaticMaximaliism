#!/usr/bin/env python3
"""Construct and check symbolic candidate groups using only A's initial records.

This program never opens a private native table, a ledger, or the query interface.
The recalled candidate family is the even permutations of four letters.
"""
from itertools import permutations
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent

def compose(p, q):
    return tuple(p[q[i]] for i in range(4))

def inverse(p):
    return tuple(p.index(i) for i in range(4))

def even(p):
    return sum(p[i] > p[j] for i in range(4) for j in range(i + 1, 4)) % 2 == 0

def construct():
    group = tuple(p for p in permutations(range(4)) if even(p))
    identity = tuple(range(4))
    x = (1, 2, 0, 3)
    t = (1, 0, 3, 2)
    base = {'a00': identity, 'a01': x, 'a02': compose(x, x), 'a03': t,
            'a06': compose(x, t)}
    base['a04'] = inverse(base['a06'])
    base['a08'] = compose(x, base['a04'])
    records = [json.loads(line) for line in (ROOT / 'A_initial.jsonl').read_text().splitlines()]
    models = []
    for v in group:
        assigned = base | {'a05': v, 'a09': inverse(v), 'a07': compose(x, v)}
        if len(set(assigned.values())) != len(assigned):
            continue
        remaining = [p for p in group if p not in assigned.values()]
        for pair in permutations(remaining):
            model = assigned | dict(zip(('a10', 'a11'), pair))
            if all((inverse(model[r['args'][0]]) if r['operation'] == 'inverse'
                    else compose(*(model[a] for a in r['args']))) == model[r['value']]
                   for r in records):
                models.append(dict(sorted(model.items())))
    return group, models, records

def verify(group, models, records):
    identity = tuple(range(4))
    assert len(group) == len(set(group)) == 12
    for p in group:
        assert compose(identity, p) == p == compose(p, identity)
        assert inverse(p) in group
        assert compose(p, inverse(p)) == identity == compose(inverse(p), p)
        for q in group:
            assert compose(p, q) in group
            for r in group:
                assert compose(compose(p, q), r) == compose(p, compose(q, r))
    for model in models:
        assert len(set(model.values())) == len(group)
        assert set(model.values()) == set(group)
        for r in records:
            actual = inverse(model[r['args'][0]]) if r['operation'] == 'inverse' else compose(*(model[a] for a in r['args']))
            assert actual == model[r['value']]
    return {'candidate_group_elements': len(group), 'candidate_labelings': len(models),
            'associativity_triples_checked': len(group) ** 3,
            'closure_pairs_checked': len(group) ** 2,
            'initial_records_checked_per_labeling': len(records)}

if __name__ == '__main__':
    group, models, records = construct()
    checks = verify(group, models, records)
    predictions = []
    for index, model in enumerate(models, 1):
        labels = {p: a for a, p in model.items()}
        predictions.append({'model': index,
                            'square_a07': labels[compose(model['a07'], model['a07'])],
                            'a01_times_a06': labels[compose(model['a01'], model['a06'])]})
    payload = {'recognition': 'Prior mathematical family: even permutations of four letters, denoted A4. Candidate laws are checked here rather than assumed from the name.',
               'initial_records_sha256': hashlib.sha256((ROOT / 'A_initial.jsonl').read_bytes()).hexdigest(),
               'checks': checks, 'models': models, 'predictions': predictions}
    (ROOT / 'A_candidate_models.json').write_text(json.dumps(payload, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'checks': checks, 'predictions': predictions}, sort_keys=True))
