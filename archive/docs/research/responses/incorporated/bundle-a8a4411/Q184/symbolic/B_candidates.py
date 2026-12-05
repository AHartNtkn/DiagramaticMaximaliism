#!/usr/bin/env python3
"""Lawful symbolic alternatives for B's initial anchor records.

Only B_initial.jsonl is read. All candidate operations are constructed here.
No source query, private file, figure, designer file, or ledger is accessed.
"""
from itertools import product
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
IDS = tuple(f'b{i:02d}' for i in range(16))

def operations_from_order(leq):
    operations = {'meet': {}, 'join': {}}
    for a, b in product(range(16), repeat=2):
        lower = [c for c in range(16) if leq(c, a) and leq(c, b)]
        upper = [c for c in range(16) if leq(a, c) and leq(b, c)]
        glb = [c for c in lower if all(leq(d, c) for d in lower)]
        lub = [c for c in upper if all(leq(c, d) for d in upper)]
        assert len(glb) == len(lub) == 1
        operations['meet'][a, b] = glb[0]
        operations['join'][a, b] = lub[0]
    return operations

def construct():
    boolean = operations_from_order(lambda a, b: a & b == a)
    m3_chain = operations_from_order(lambda a, b: a == b or a == 0 or
                                     (a in (1, 2, 3) and b >= 4) or
                                     (a >= 4 and b >= 4 and a <= b))
    diamond = operations_from_order(lambda a, b: a == b or a == 0 or b == 15)
    return {'Boolean_four_bits': boolean, 'Three_atoms_then_chain': m3_chain,
            'Fourteen_atoms': diamond}

def evaluate(operations, op, a, b):
    return IDS[operations[op][IDS.index(a), IDS.index(b)]]

def verify(operations, initial):
    meet, join = operations['meet'], operations['join']
    for a in range(16):
        assert meet[a, a] == a == join[a, a]
        for b in range(16):
            assert meet[a, b] == meet[b, a]
            assert join[a, b] == join[b, a]
            assert meet[a, join[a, b]] == a == join[a, meet[a, b]]
            for c in range(16):
                assert meet[meet[a, b], c] == meet[a, meet[b, c]]
                assert join[join[a, b], c] == join[a, join[b, c]]
    for record in initial:
        assert evaluate(operations, record['operation'], *record['args']) == record['value']
    x, y, z = 3, 1, 2
    lhs = meet[x, join[y, z]]
    rhs = join[meet[x, y], meet[x, z]]
    return {'lhs': IDS[lhs], 'rhs': IDS[rhs], 'equal': lhs == rhs,
            'initial_test_predictions': [IDS[join[y, z]], IDS[meet[x, y]], IDS[meet[x, z]]],
            'associativity_triples_per_operation': 16 ** 3,
            'commutativity_pairs_per_operation': 16 ** 2,
            'absorption_pairs_per_identity': 16 ** 2,
            'initial_records_checked': len(initial)}

if __name__ == '__main__':
    initial_path = ROOT / 'B_initial.jsonl'
    initial = [json.loads(line) for line in initial_path.read_text().splitlines()]
    models = construct()
    checks = {name: verify(operations, initial) for name, operations in models.items()}
    tables = {name: {op: [[operations[op][a, b] for b in range(16)] for a in range(16)]
                     for op in ('meet', 'join')} for name, operations in models.items()}
    payload = {'initial_records_sha256': hashlib.sha256(initial_path.read_bytes()).hexdigest(),
               'recognition': 'Prior mathematical distinction: intersection/union satisfy distributivity; general lattice laws need not. The three finite alternatives are constructed and checked directly.',
               'identifier_index': list(IDS), 'models': tables, 'checks': checks}
    (ROOT / 'B_candidate_models.json').write_text(json.dumps(payload, indent=2, sort_keys=True) + '\n')
    print(json.dumps(checks, indent=2, sort_keys=True))
