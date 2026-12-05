#!/usr/bin/env python3
"""Build two explicit complete lawful native continuations from finite orders."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path

from chain_continuations import verify

ROOT = Path(__file__).resolve().parent


def branch_model(chains: bool) -> dict:
    labels = [f'b{i:02}' for i in range(16)]
    upper = ['b01', 'b04', 'b07', 'b14', 'b15']
    groups = [(['b02', 'b03'], 'b04'), (['b05', 'b06'], 'b07'),
              (['b08', 'b11'], 'b14'), (['b09', 'b10', 'b12', 'b13'], 'b15')]
    relation = {(x, x) for x in labels} | {('b00', x) for x in labels}
    edges = list(zip(upper, upper[1:]))
    for group, ceiling in groups:
        edges.extend((element, ceiling) for element in group)
        if chains:
            edges.extend(zip(group, group[1:]))
    relation.update(edges)
    for k in labels:
        for a in labels:
            for b in labels:
                if (a, k) in relation and (k, b) in relation:
                    relation.add((a, b))
    assert all(a == b or (b, a) not in relation for a, b in relation)
    operations = {'meet': [], 'join': []}
    for a in labels:
        meet_row, join_row = [], []
        for b in labels:
            lowers = [x for x in labels if (x, a) in relation and (x, b) in relation]
            uppers = [x for x in labels if (a, x) in relation and (b, x) in relation]
            greatest = [x for x in lowers if all((y, x) in relation for y in lowers)]
            least = [x for x in uppers if all((x, y) in relation for y in uppers)]
            assert len(greatest) == 1 and len(least) == 1
            meet_row.append(greatest[0])
            join_row.append(least[0])
        operations['meet'].append(meet_row)
        operations['join'].append(join_row)
    return {'elements': labels, 'construction': 'chain branches' if chains else 'fork branches',
            'upper_chain': upper, 'groups_and_ceilings': groups,
            'generating_order_pairs': edges, 'operations': operations}


def signature_check(model: dict) -> dict:
    labels = model['elements']
    index = {x: i for i, x in enumerate(labels)}
    def op(name: str, a: str, b: str) -> str:
        return model['operations'][name][index[a]][index[b]]
    def signature(x: str) -> tuple[str, str]:
        return op('meet', 'b01', x), op('join', 'b01', x)
    checks = 0
    failures = []
    for y, z, w in itertools.product(labels, repeat=3):
        if signature(y) == signature(z):
            for name in ['meet', 'join']:
                checks += 1
                if signature(op(name, y, w)) != signature(op(name, z, w)):
                    failures.append({'operation': name, 'y': y, 'z': z, 'w': w,
                                     'left_signature': signature(op(name, y, w)),
                                     'right_signature': signature(op(name, z, w))})
    return {'quotient_well_defined': not failures, 'context_checks': checks,
            'failure_count': len(failures), 'first_failure': failures[0] if failures else None,
            'meet_b02_b03': op('meet', 'b02', 'b03'), 'join_b02_b03': op('join', 'b02', 'b03')}


def main() -> None:
    evidence = [json.loads(line) for filename in ['initial.records.jsonl', 'test01.records.jsonl', 'second.records.jsonl']
                for line in (ROOT / filename).read_text().splitlines() if line]
    outcomes = {}
    for name, chains in [('chains', True), ('forks', False)]:
        model = branch_model(chains)
        checks = verify(model, evidence)
        quotient = signature_check(model)
        (ROOT / f'signature.continuation.{name}.json').write_text(json.dumps(model, indent=2) + '\n')
        outcomes[name] = {'law_and_evidence_assertions': checks['law_and_evidence_assertions'], **quotient}
    assert outcomes['chains']['quotient_well_defined']
    assert not outcomes['forks']['quotient_well_defined']
    requests = [{'operation': name, 'args': ['b02', 'b03']} for name in ['meet', 'join']]
    (ROOT / 'test02.requests.json').write_text(json.dumps(requests, indent=2) + '\n')
    prediction = {
        'frozen_utc': datetime.now(timezone.utc).isoformat(),
        'question': 'Can native elements be replaced by s(y)=(meet(b01,y),join(b01,y)) with well-defined meet and join?',
        'current_judgement': 'Provisionally yes; paired repeated outputs suggest trying to suppress the label distinctions. This judgement is not entailed by the evidence.',
        'concrete_test_predictions': [{'request': r, 'result_in': ['b02', 'b03']} for r in requests],
        'direction_not_predicted': 'The nominal spelling order gives no reason to choose b02 rather than b03 as the meet result.',
        'success_scope': 'These two predictions, if correct, check only one equivalence class in one context. They do not prove quotient well-definedness.',
        'failure_scope': 'An output with a different s-pair supplies a context separating b02 and b03 despite equal s-pairs.',
        'models': outcomes,
        'model_hashes': {name: hashlib.sha256((ROOT / f'signature.continuation.{name}.json').read_bytes()).hexdigest()
                         for name in outcomes},
        'native_cells_before_test': len(evidence), 'native_test_cells': 2,
        'cached_record_reads_model_construction': len(evidence)
    }
    (ROOT / 'PREDICTION_02.json').write_text(json.dumps(prediction, indent=2) + '\n')
    digest = hashlib.sha256((ROOT / 'PREDICTION_02.json').read_bytes()).hexdigest()
    (ROOT / 'PREDICTION_02.sha256').write_text(digest + '  PREDICTION_02.json\n')
    print(json.dumps({'prediction_sha256': digest, 'models': outcomes, 'native_calls_this_script': 0}, indent=2))


if __name__ == '__main__':
    main()
