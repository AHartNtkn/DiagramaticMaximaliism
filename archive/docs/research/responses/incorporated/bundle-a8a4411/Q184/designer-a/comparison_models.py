#!/usr/bin/env python3
"""Construct and verify complete lawful continuations from the initial evidence.

This is mathematical investigator work after the first image inspection.
It never reads the private native source or calls its evaluator.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent
IDS = [f'a{i:02d}' for i in range(12)]
E = (0, 1, 2, 3)
R = (1, 2, 0, 3)
S = (1, 0, 3, 2)


def compose(p: tuple, q: tuple) -> tuple:
    return tuple(p[q[i]] for i in range(4))


def inverse(p: tuple) -> tuple:
    return tuple(p.index(i) for i in range(4))


def generated_permutations() -> list[tuple]:
    found = {E}
    frontier = [E]
    while frontier:
        q = frontier.pop()
        for p in (R, S):
            value = compose(p, q)
            if value not in found:
                found.add(value)
                frontier.append(value)
    return sorted(found)


def make_model(assignment: dict[str, tuple]) -> dict:
    reverse = {value: label for label, value in assignment.items()}
    return {'elements': IDS,
            'interpretation': {k: list(v) for k, v in assignment.items()},
            'operations': {
                'compose': {'arity': 2, 'table': [
                    [reverse[compose(assignment[x], assignment[y])] for y in IDS]
                    for x in IDS]},
                'inverse': {'arity': 1, 'table': [reverse[inverse(assignment[x])] for x in IDS]}}}


def value(model: dict, operation: str, args: list[str]) -> str:
    result = model['operations'][operation]['table']
    for arg in args:
        result = result[IDS.index(arg)]
    return result


def verify(model: dict, records: list[dict]) -> dict:
    m = lambda x, y: value(model, 'compose', [x, y])
    inv = lambda x: value(model, 'inverse', [x])
    closure_checks = 0
    for x, y in itertools.product(IDS, repeat=2):
        assert m(x, y) in IDS
        closure_checks += 1
    associativity_checks = 0
    for x, y, z in itertools.product(IDS, repeat=3):
        assert m(m(x, y), z) == m(x, m(y, z))
        associativity_checks += 1
    identity_checks = inverse_checks = 0
    for x in IDS:
        assert m('a00', x) == x == m(x, 'a00')
        identity_checks += 2
        assert m(inv(x), x) == 'a00' == m(x, inv(x))
        inverse_checks += 2
    for record in records:
        assert value(model, record['operation'], record['args']) == record['value']
    return {'closure_cells': closure_checks, 'associativity_triples': associativity_checks,
            'identity_equalities': identity_checks, 'inverse_equalities': inverse_checks,
            'initial_record_equalities': len(records)}


def main() -> None:
    started = time.perf_counter()
    records = [json.loads(line) for line in (HERE/'records_initial.jsonl').read_text().splitlines()]
    universe = generated_permutations()
    assert len(universe) == 12
    assignment = {'a00': E, 'a01': R, 'a02': compose(R, R), 'a03': S}
    assignment['a06'] = compose(R, S)
    assignment['a04'] = inverse(assignment['a06'])
    assignment['a08'] = compose(R, assignment['a04'])
    candidates = []
    attempted_assignments = 0
    for p in universe:
        trial = dict(assignment)
        trial.update(a05=p, a07=compose(R, p), a09=inverse(p))
        if len(set(trial.values())) != len(trial):
            continue
        remaining = sorted(set(universe)-set(trial.values()))
        assert len(remaining) == 2
        for a10, a11 in itertools.permutations(remaining):
            attempted_assignments += 1
            full = dict(trial, a10=a10, a11=a11)
            model = make_model(full)
            checks = verify(model, records)
            candidates.append((model, checks))
    test = {'operation': 'compose', 'args': ['a01', 'a06']}
    selected = {}
    for model, checks in candidates:
        result = value(model, test['operation'], test['args'])
        if result not in selected:
            selected[result] = (model, checks)
    if 'a09' not in selected or len(selected) < 2:
        raise RuntimeError('The creative guess has no verified alternative pair in this model family.')
    other = sorted(set(selected)-{'a09'})[0]
    names = [('continuation_H', 'a09'), ('continuation_K', other)]
    hashes = {}
    reports = []
    for name, result in names:
        model, checks = selected[result]
        file = HERE/(name+'.json')
        file.write_text(json.dumps(model, indent=2)+'\n')
        hashes[file.name] = hashlib.sha256(file.read_bytes()).hexdigest()
        reports.append({'name': name, 'test_result': result, 'checks': checks,
                        'permutation_assignment': model['interpretation']})
    report = {'time_utc': datetime.now(timezone.utc).isoformat(),
              'native_queries': 0, 'cached_initial_records_read': len(records),
              'permutations_generated': len(universe), 'full_candidate_assignments': attempted_assignments,
              'test': test, 'selected_continuations': reports, 'sha256': hashes,
              'wall_seconds': time.perf_counter()-started}
    (HERE/'comparison_models_report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
