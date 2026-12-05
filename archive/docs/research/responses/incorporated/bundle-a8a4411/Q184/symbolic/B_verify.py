#!/usr/bin/env python3
"""Check B's sealed alternatives and native counterexample using 28 records.

The private native tables, source query program, figures, designer files, and
ledgers are never accessed. No additional source cell is requested.
"""
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent


def seal(stem):
    expected = (ROOT / f'{stem}.sha256').read_text().split()[0]
    actual = hashlib.sha256((ROOT / f'{stem}.json').read_bytes()).hexdigest()
    assert expected == actual


def verify():
    seal('B_prediction01')
    seal('B_test_tail_plan')
    prediction = json.loads((ROOT / 'B_prediction01.json').read_text())
    assert prediction['candidate_models_sha256'] == hashlib.sha256((ROOT / 'B_candidate_models.json').read_bytes()).hexdigest()
    assert prediction['initial_records_sha256'] == hashlib.sha256((ROOT / 'B_initial.jsonl').read_bytes()).hexdigest()
    paths = ('B_initial.jsonl', 'B_test01.jsonl', 'B_test_tail.jsonl')
    parts = [[json.loads(line) for line in (ROOT / name).read_text().splitlines()] for name in paths]
    assert tuple(map(len, parts)) == (24, 3, 1)
    records = sum(parts, [])
    assert all(r['source'] == 'B' and 'error' not in r for r in records)
    observed = {(r['operation'], tuple(r['args'])): r['value'] for r in records}
    assert len(observed) == len(records) == 28
    def native(op, a, b):
        if (op, (a, b)) in observed:
            return observed[op, (a, b)]
        if (op, (b, a)) in observed:
            return observed[op, (b, a)]
        if a == b:
            return a
        raise ValueError(f'Uninspected, non-idempotent cell: {op}({a},{b})')
    x, y, z = 'b03', 'b01', 'b02'
    joined = native('join', y, z)
    p = native('meet', x, y)
    q = native('meet', x, z)
    lhs = native('meet', x, joined)
    rhs = native('join', p, q)
    assert (joined, p, q, lhs, rhs) == ('b04', 'b00', 'b00', 'b03', 'b00')
    assert lhs != rhs
    # These are exact membership tests for I(a)={w | meet(w,a)=w}.
    assert native('meet', x, joined) == x
    assert native('meet', x, y) != x
    assert native('meet', x, z) != x
    # Pointwise membership proof of the distributive identity for sets.
    for member_x, member_y, member_z in product((False, True), repeat=3):
        assert (member_x and (member_y or member_z)) == ((member_x and member_y) or (member_x and member_z))
    module_spec = spec_from_file_location('b_candidates', ROOT / 'B_candidates.py')
    candidates = module_from_spec(module_spec)
    module_spec.loader.exec_module(candidates)
    models = candidates.construct()
    initial_checks = {name: candidates.verify(ops, parts[0]) for name, ops in models.items()}
    surviving_examples = []
    for name, operations in models.items():
        if all(candidates.evaluate(operations, r['operation'], *r['args']) == r['value'] for r in records):
            surviving_examples.append(name)
    assert surviving_examples == ['Three_atoms_then_chain']
    report = {'source': 'B', 'role': 'symbolic_b', 'native_requests': 28,
              'request_parts': {'initial': 24, 'first_test_batch': 3, 'test_tail': 1},
              'remaining_native_budget': 100, 'repeated_requests': 0,
              'native_requeries_for_verification': 0,
              'first_conjecture': 'meet(b03,join(b01,b02)) = join(meet(b03,b01),meet(b03,b02))',
              'first_conjecture_outcome': 'refuted', 'left_value': lhs, 'right_value': rhs,
              'seals_verified': 2, 'fully_checked_initial_alternatives': len(models),
              'candidate_associativity_checks': len(models) * 2 * 16 ** 3,
              'candidate_commutativity_checks': len(models) * 2 * 16 ** 2,
              'candidate_absorption_checks': len(models) * 2 * 16 ** 2,
              'candidate_idempotence_checks': len(models) * 2 * 16,
              'initial_record_checks_across_candidates': len(models) * len(parts[0]),
              'set_distributivity_truth_assignments_checked': 8,
              'provided_examples_consistent_with_all_28_records': surviving_examples,
              'scope': 'Exact native counterexample. No claim of full native-table reconstruction or source classification.',
              'invention_effort': 'Unmeasured; no timing or human-performance claim.'}
    witness = {'x': x, 'y': y, 'z': z,
               'join_y_z': joined, 'meet_x_y': p, 'meet_x_z': q,
               'meet_x_join_y_z': lhs, 'join_meet_x_y_meet_x_z': rhs,
               'consequences': ['The inspected native lattice fails meet-over-join distributivity.',
                                'The function a -> meet(b03,a) fails to preserve this binary join.',
                                'The principal lower set of b04 strictly exceeds the union of those of b01 and b02, witnessed by b03.',
                                'No injective map from B to sets can preserve both meet as intersection and join as union.'],
               'initial_alternative_checks': initial_checks}
    (ROOT / 'B_check_report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    (ROOT / 'B_counterexample.json').write_text(json.dumps(witness, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, indent=2, sort_keys=True))

if __name__ == '__main__':
    verify()
