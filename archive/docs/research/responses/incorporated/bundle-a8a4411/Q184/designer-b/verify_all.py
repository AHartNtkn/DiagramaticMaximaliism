#!/usr/bin/env python3
"""Verify saved evidence, lawful alternatives and the exact counterexample; no native calls."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time

from chain_continuations import verify
from signature_continuations import signature_check

ROOT = Path(__file__).resolve().parent
FILES = ['initial.records.jsonl', 'test01.records.jsonl', 'second.records.jsonl',
         'test02.records.jsonl', 'control.records.jsonl']


def derive(records: list[dict]) -> tuple[dict, dict]:
    known, reasons = {}, {}
    def add(operation: str, a: str, b: str, value: str, reason: dict) -> bool:
        key = (operation, a, b)
        if key in known:
            assert known[key] == value, (key, known[key], value)
            return False
        known[key], reasons[key] = value, reason
        return True
    for number, record in enumerate(records, 1):
        add(record['operation'], *record['args'], record['value'], {'rule': 'native record', 'request_number': number})
    for i in range(16):
        x = f'b{i:02}'
        for operation in ['meet', 'join']:
            add(operation, x, x, x, {'rule': 'declared idempotence'})
    changed = True
    while changed:
        changed = False
        for (operation, a, b), value in list(known.items()):
            premise = [operation, a, b]
            changed |= add(operation, b, a, value, {'rule': 'declared commutativity', 'premise': premise})
            other = 'join' if operation == 'meet' else 'meet'
            changed |= add(other, a, value, a, {'rule': 'declared absorption', 'premise': premise})
            changed |= add(other, b, value, b, {'rule': 'declared absorption and commutativity', 'premise': premise})
    return known, reasons


def main() -> None:
    started = time.perf_counter()
    records = [json.loads(line) for name in FILES for line in (ROOT / name).read_text().splitlines() if line]
    assert len(records) == 59
    keys = {(r['operation'], *r['args']) for r in records}
    assert len(keys) == 58
    known, reasons = derive(records)
    def op(name: str, a: str, b: str) -> str:
        return known[(name, a, b)]
    def signature(x: str) -> tuple[str, str]:
        return op('meet', 'b01', x), op('join', 'b01', x)
    labels = [f'b{i:02}' for i in range(16)]
    assert all(op('meet', 'b00', x) == 'b00' and op('join', 'b00', x) == x for x in labels)
    assert signature('b02') == signature('b03') == ('b00', 'b04')
    meet_pair = [signature(op('meet', x, 'b02')) for x in ['b02', 'b03']]
    join_pair = [signature(op('join', x, 'b02')) for x in ['b02', 'b03']]
    assert meet_pair == [('b00', 'b04'), ('b00', 'b01')]
    assert join_pair == [('b00', 'b04'), ('b01', 'b04')]
    left = op('meet', 'b01', op('join', 'b02', 'b03'))
    right = op('join', op('meet', 'b01', 'b02'), op('meet', 'b01', 'b03'))
    assert (left, right) == ('b01', 'b00') and left != right
    five = labels[:5]
    five_tables = {name: [[op(name, a, b) for b in five] for a in five] for name in ['meet', 'join']}
    assert all(value in five for table in five_tables.values() for row in table for value in row)
    groups = {}
    for label in labels:
        groups.setdefault('|'.join(signature(label)), []).append(label)
    assert len(groups) == 10
    proof = {
        'native_requests': len(records), 'distinct_native_cells': len(keys),
        'derived_known_cells_using_only_idempotence_commutativity_absorption': len(known),
        'signature_definition': 's(y)=(meet(b01,y),join(b01,y))',
        'signature_classes': groups,
        'equal_input_signatures': list(signature('b02')),
        'meet_context_output_signatures': meet_pair, 'join_context_output_signatures': join_pair,
        'distributivity_left': left, 'distributivity_right': right,
        'five_labels': five, 'five_label_tables': five_tables,
        'required_native_values': [r for r in records[:-1] if (r['operation'], *r['args']) in {
            ('meet', 'b01', 'b02'), ('join', 'b01', 'b02'), ('meet', 'b01', 'b03'),
            ('join', 'b01', 'b03'), ('meet', 'b01', 'b04'), ('join', 'b01', 'b04'),
            ('meet', 'b02', 'b03'), ('join', 'b02', 'b03'), ('meet', 'b00', 'b01'),
            ('join', 'b00', 'b01')}]
    }
    (ROOT / 'proof.json').write_text(json.dumps(proof, indent=2) + '\n')
    derivations = [{'operation': key[0], 'args': list(key[1:]), 'value': value, 'reason': reasons[key]}
                   for key, value in sorted(known.items())]
    (ROOT / 'derived_cells_with_provenance.json').write_text(json.dumps(derivations, indent=2) + '\n')
    model_checks = {}
    for name in ['C', 'D']:
        model = json.loads((ROOT / f'initial.continuation.{name}.json').read_text())
        model_checks[f'initial_{name}'] = verify(model, records[:24])
    for name in ['chains', 'forks']:
        model = json.loads((ROOT / f'signature.continuation.{name}.json').read_text())
        model_checks[f'signature_{name}'] = {**verify(model, records[:56]), **signature_check(model)}
    assert model_checks['signature_chains']['quotient_well_defined']
    assert not model_checks['signature_forks']['quotient_well_defined']
    for manifest_name in ['initial.sha256.json', 'signature_pretest.sha256.json']:
        for name, expected in json.loads((ROOT / manifest_name).read_text()).items():
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, (manifest_name, name)
    for name, expected in json.loads((ROOT / 'second.sha256.json').read_text()).items():
        actual_name = 'render_working_v1_recovered.py' if name == 'render_working.py' else name
        assert hashlib.sha256((ROOT / actual_name).read_bytes()).hexdigest() == expected, ('second manifest', name)
    for name in ['PREDICTION_01', 'PREDICTION_02', 'CONTROL_FROZEN']:
        expected = (ROOT / f'{name}.sha256').read_text().split()[0]
        assert hashlib.sha256((ROOT / f'{name}.json').read_bytes()).hexdigest() == expected
    ledger = [json.loads(line) for line in (ROOT / 'native_ledger.jsonl').read_text().splitlines() if line]
    assert len(ledger) == 59
    assert [item['record'] for item in ledger] == records
    assert [item['request_number'] for item in ledger] == list(range(1, 60))
    timeline = {}
    for freeze_file, first_request in [('INITIAL_FROZEN.json', 1), ('PREDICTION_01.json', 25),
                                        ('PREDICTION_02.json', 57), ('CONTROL_FROZEN.json', 59)]:
        frozen = json.loads((ROOT / freeze_file).read_text())['frozen_utc']
        requested = ledger[first_request - 1]['timestamp_utc']
        assert datetime.fromisoformat(frozen) < datetime.fromisoformat(requested)
        timeline[freeze_file] = {'recorded_frozen_utc': frozen, 'next_request_number': first_request,
                                 'native_request_utc': requested, 'before_request': True}
    summary = {
        'status': 'passed', 'native_calls_this_script': 0,
        'native_requests_total': 59, 'distinct_native_cells_total': 58,
        'native_record_jsonl_decodes_this_run': 118,
        'generated_model_table_cells_read_this_run': 2048,
        'law_and_evidence_assertions_this_run': sum(x['law_and_evidence_assertions'] for x in model_checks.values()),
        'signature_context_checks_this_run': sum(x.get('context_checks', 0) for x in model_checks.values()),
        'source_evaluation_wall_seconds_sum_from_ledger': sum(x['evaluation_wall_seconds'] for x in ledger),
        'retained_resource_models': model_checks, 'timeline': timeline,
        'wall_seconds_this_run': time.perf_counter() - started,
        'run_utc': datetime.now(timezone.utc).isoformat()
    }
    (ROOT / 'verification.json').write_text(json.dumps(summary, indent=2) + '\n')
    with (ROOT / 'analysis_runs.jsonl').open('a') as log:
        log.write(json.dumps({'script': 'verify_all.py', **{k: summary[k] for k in [
            'run_utc', 'native_calls_this_script', 'native_record_jsonl_decodes_this_run',
            'generated_model_table_cells_read_this_run', 'law_and_evidence_assertions_this_run',
            'signature_context_checks_this_run', 'wall_seconds_this_run']}}, sort_keys=True) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
