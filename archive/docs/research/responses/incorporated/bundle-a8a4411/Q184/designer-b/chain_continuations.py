#!/usr/bin/env python3
"""Construct and exhaustively verify two lawful continuations of initial evidence."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def chain_table(order: list[str]) -> dict:
    labels = sorted(order)
    rank = {label: i for i, label in enumerate(order)}
    return {'elements': labels, 'order': order,
            'operations': {
                'meet': [[min((a, b), key=rank.__getitem__) for b in labels] for a in labels],
                'join': [[max((a, b), key=rank.__getitem__) for b in labels] for a in labels]}}


def verify(model: dict, evidence: list[dict]) -> dict:
    labels = model['elements']
    index = {label: i for i, label in enumerate(labels)}
    def op(name: str, a: str, b: str) -> str:
        return model['operations'][name][index[a]][index[b]]
    checks = 0
    for name in ['meet', 'join']:
        for x in labels:
            assert op(name, x, x) == x
            checks += 1
        for x, y in itertools.product(labels, repeat=2):
            assert op(name, x, y) == op(name, y, x)
            checks += 1
        for x, y, z in itertools.product(labels, repeat=3):
            assert op(name, op(name, x, y), z) == op(name, x, op(name, y, z))
            checks += 1
    for x, y in itertools.product(labels, repeat=2):
        assert op('meet', x, op('join', x, y)) == x
        assert op('join', x, op('meet', x, y)) == x
        checks += 2
    for record in evidence:
        assert op(record['operation'], *record['args']) == record['value']
        checks += 1
    return {'law_and_evidence_assertions': checks,
            'meet_b00_b12': op('meet', 'b00', 'b12')}


def main() -> None:
    evidence = [json.loads(line) for line in (ROOT / 'initial.records.jsonl').read_text().splitlines()]
    labels = [f'b{i:02}' for i in range(16)]
    models = {'C': chain_table(labels),
              'D': chain_table(['b12'] + labels[:12] + labels[13:])}
    results = {}
    for name, model in models.items():
        results[name] = verify(model, evidence)
        (ROOT / f'initial.continuation.{name}.json').write_text(json.dumps(model, indent=2) + '\n')
    requests = [{'operation': 'meet', 'args': ['b00', f'b{i:02}']} for i in range(12, 16)]
    (ROOT / 'test01.requests.json').write_text(json.dumps(requests, indent=2) + '\n')
    prediction = {
        'frozen_utc': datetime.now(timezone.utc).isoformat(),
        'question': 'Does the displayed b00 constant-meet/right-pass-through-join behavior extend to all sixteen labels?',
        'prediction': [{'request': request, 'value': 'b00'} for request in requests],
        'judgement': 'Pattern extension from twelve aligned meet outputs; explicitly not entailed by the current evidence.',
        'live_continuations': results,
        'lawful_models_sha256': {name: hashlib.sha256((ROOT / f'initial.continuation.{name}.json').read_bytes()).hexdigest()
                                for name in models},
        'why_meet_tests_suffice': 'If meet(b00,y)=b00, then commutativity and join absorption give join(y,b00)=join(y,meet(y,b00))=y.'
    }
    (ROOT / 'PREDICTION_01.json').write_text(json.dumps(prediction, indent=2) + '\n')
    digest = hashlib.sha256((ROOT / 'PREDICTION_01.json').read_bytes()).hexdigest()
    (ROOT / 'PREDICTION_01.sha256').write_text(digest + '  PREDICTION_01.json\n')
    print(json.dumps({'prediction_sha256': digest, 'model_checks': results,
                      'native_calls_this_script': 0, 'cached_initial_record_reads': len(evidence)}, indent=2))


if __name__ == '__main__':
    main()
