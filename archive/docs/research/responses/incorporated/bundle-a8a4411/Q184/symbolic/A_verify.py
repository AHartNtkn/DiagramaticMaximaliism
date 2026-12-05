#!/usr/bin/env python3
"""Verify the exact source A reconstruction from the 32 charged records.

No query, private source file, figure, designer file, or ledger is accessed.
The two proved generator functions determine all native operations.
"""
from collections import deque
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
NAMES = tuple(f'a{i:02d}' for i in range(12))
E, X, T = 'a00', 'a01', 'a03'

def read_records():
    paths = ('A_initial.jsonl', 'A_test01.jsonl', 'A_generators.jsonl')
    parts = [[json.loads(line) for line in (ROOT / name).read_text().splitlines()] for name in paths]
    assert tuple(map(len, parts)) == (24, 1, 7)
    records = sum(parts, [])
    assert all(r['source'] == 'A' and 'error' not in r for r in records)
    return records

def verify_seal(stem):
    expected = (ROOT / f'{stem}.sha256').read_text().split()[0]
    actual = hashlib.sha256((ROOT / f'{stem}.json').read_bytes()).hexdigest()
    assert actual == expected

def insert(mapping, key, value):
    assert key not in mapping or mapping[key] == value
    mapping[key] = value


def reconstruct(records):
    observed = {(r['operation'], tuple(r['args'])): r['value'] for r in records}
    assert observed['inverse', (X,)] == 'a02'
    assert observed['compose', (X, X)] == 'a02'
    assert observed['compose', (X, 'a02')] == E
    assert observed['inverse', (T,)] == T
    assert observed['compose', (X, T)] == 'a06'
    assert observed['inverse', ('a04',)] == 'a06'
    lx = {r['args'][1]: r['value'] for r in records if r['operation'] == 'compose' and r['args'][0] == X}
    # x^3=e implies Lx^3=id. Two consecutive known edges fix the third.
    changed = True
    while changed:
        before = len(lx)
        for y, z in list(lx.items()):
            if z in lx:
                insert(lx, lx[z], y)
        changed = len(lx) != before
    assert set(lx) == set(NAMES) == set(lx.values())
    assert all(lx[lx[lx[y]]] == y for y in NAMES)
    lt = {r['args'][1]: r['value'] for r in records if r['operation'] == 'compose' and r['args'][0] == T}
    # From t^2=e, (xt)^-1=t x^2, and inverse(a04)=xt:
    # t*a02=a04 and t*a04=a02. These are deductions, not source requests.
    for y, z in ((E, T), (T, E), ('a02', 'a04'), ('a04', 'a02')):
        insert(lt, y, z)
    for y, z in list(lt.items()):
        insert(lt, z, y)
    assert set(lt) == set(NAMES) == set(lt.values())
    assert all(lt[lt[y]] == y and lt[y] != y for y in NAMES)
    action = {'x': lx, 't': lt}
    words = {E: ()}
    queue = deque([E])
    while queue:
        y = queue.popleft()
        for letter, function in action.items():
            z = function[y]
            if z not in words:
                words[z] = (letter,) + words[y]
                queue.append(z)
    assert set(words) == set(NAMES)
    def multiply(a, b):
        for letter in reversed(words[a]):
            b = action[letter][b]
        return b
    product = {(a, b): multiply(a, b) for a in NAMES for b in NAMES}
    inverse = {}
    for a in NAMES:
        candidates = [b for b in NAMES if product[a, b] == E == product[b, a]]
        assert len(candidates) == 1
        inverse[a] = candidates[0]
    return observed, action, words, product, inverse


def rmap(v):
    alpha, beta = v
    return beta, alpha ^ beta


def rpow(v, n):
    for _ in range(n % 3):
        v = rmap(v)
    return v


def coordinate_product(a, b):
    v, i = a
    w, j = b
    w_rotated = rpow(w, i)
    return (v[0] ^ w_rotated[0], v[1] ^ w_rotated[1]), (i + j) % 3


def verify():
    verify_seal('A_prediction01')
    verify_seal('A_prediction02')
    records = read_records()
    observed, action, words, product, inverse = reconstruct(records)
    assert len(observed) == 32
    for r in records:
        actual = inverse[r['args'][0]] if r['operation'] == 'inverse' else product[tuple(r['args'])]
        assert actual == r['value']
    for a in NAMES:
        assert product[E, a] == a == product[a, E]
        for b in NAMES:
            for c in NAMES:
                assert product[product[a, b], c] == product[a, product[b, c]]
    vectors = {E: (0, 0), T: (1, 0), 'a08': (0, 1), 'a11': (1, 1)}
    xpowers = (E, X, 'a02')
    coordinates = {}
    for v_name, vector in vectors.items():
        for exponent, xpower in enumerate(xpowers):
            native = product[v_name, xpower]
            assert native not in coordinates
            coordinates[native] = vector, exponent
    assert set(coordinates) == set(NAMES)
    for a in NAMES:
        for b in NAMES:
            assert coordinates[product[a, b]] == coordinate_product(coordinates[a], coordinates[b])
    for a in NAMES:
        v, i = coordinates[a]
        assert coordinates[inverse[a]] == (rpow(v, -i), (-i) % 3)
    candidate_models = json.loads((ROOT / 'A_candidate_models.json').read_text())['models']
    candidate = {a: tuple(p) for a, p in candidate_models[1].items()}
    for a in NAMES:
        for b in NAMES:
            p, q = candidate[a], candidate[b]
            assert candidate[product[a, b]] == tuple(p[q[i]] for i in range(4))
    report = {'source': 'A', 'role': 'symbolic_a', 'native_requests': 32,
              'request_parts': {'initial': 24, 'first_discriminating_test': 1, 'generator_completion': 7},
              'remaining_native_budget': 96, 'repeated_requests': 0,
              'first_prediction': 'a07*a07=a00', 'first_observation': 'a07*a07=a10',
              'first_prediction_outcome': 'refuted',
              'generator_predictions_confirmed': 7,
              'native_elements_reached_by_generator_words': len(words),
              'derived_compose_cells': len(product), 'derived_inverse_cells': len(inverse),
              'native_requeries_for_verification': 0,
              'associativity_triples_checked': 12 ** 3,
              'coordinate_product_pairs_checked': 12 ** 2,
              'permutation_product_pairs_checked': 12 ** 2,
              'native_records_checked': len(records), 'seals_verified': 2,
              'invention_effort': 'Unmeasured; no timing or human-performance claim.'}
    derived = {'derivation': 'All cells deduced from 32 charged records and the declared group laws; no private native table was read.',
               'generator_functions': action, 'words': {a: ''.join(words[a]) or 'e' for a in NAMES},
               'coordinates': coordinates,
               'compose': {a: {b: product[a, b] for b in NAMES} for a in NAMES},
               'inverse': inverse}
    (ROOT / 'A_derived_operations.json').write_text(json.dumps(derived, indent=2, sort_keys=True) + '\n')
    (ROOT / 'A_check_report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, indent=2, sort_keys=True))
    print(json.dumps({'words': derived['words'], 'coordinates': coordinates}, indent=2, sort_keys=True))

if __name__ == '__main__':
    verify()
