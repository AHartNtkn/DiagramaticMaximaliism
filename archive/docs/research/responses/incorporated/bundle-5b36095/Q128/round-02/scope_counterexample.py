#!/usr/bin/env python3
"""Check why uniform-local completeness excludes mixed NAND/extent programs.

The four-element native algebra has XOR multiplication and a conservative
selection operation defined by the native ranks 0,1,2,2 (ties retain the first
argument). The identity two-bit code implements these by XOR and longer-extent
selection, but no faithful uniform-local binary code preserves both operations.
This is a checked boundary witness, not an expansion of the synthesis grammar.
"""
from __future__ import annotations

from itertools import product
import json
from pathlib import Path

from convention_synthesis import synthesize
from independent_check import figure_row, run_nand
from verify_certificate import verify_certificate


def check():
    names = ['a', 'b', 'c', 'd']
    ranks = [0, 1, 2, 2]
    source = {'elements': names, 'operations': [
        {'name': 'combine', 'table': [a ^ b for a, b in product(range(4), repeat=2)]},
        {'name': 'select', 'table': [a if ranks[a] >= ranks[b] else b
                                   for a, b in product(range(4), repeat=2)]},
    ]}
    certificate = synthesize(source)
    verdict = verify_certificate(source, certificate)
    if certificate['families']:
        raise AssertionError('The local grammar unexpectedly admits the boundary algebra')
    codes = list(range(4))
    if len(set(codes)) != 4 or [code.bit_length() for code in codes] != ranks:
        raise AssertionError('The proposed mixed-language code is not faithful or has wrong extents')
    program = certificate['nand_library']['6']
    pair_checks = []
    for a, b in product(range(4), repeat=2):
        xor_result, _ = run_nand(program, codes[a], codes[b], 2)
        extent_result = codes[a] if codes[a].bit_length() >= codes[b].bit_length() else codes[b]
        actual = {'combine': xor_result, 'select': extent_result}
        for operation in source['operations']:
            expected_native = operation['table'][4*a+b]
            if actual[operation['name']] != codes[expected_native]:
                raise AssertionError('The mixed physical realization failed a native operand pair')
        pair_checks.append({'native_inputs': [names[a], names[b]],
                            'input_rows': [figure_row(codes[a], 2), figure_row(codes[b], 2)],
                            'xor_result': names[xor_result],
                            'extent_result': names[extent_result]})
    admitted = [row for row in certificate['predicate_audit'] if 'truth_tables' in row]
    if [(row['mask'], row['truth_tables']) for row in admitted] != [(3, [9, 8]), (12, [6, 14])]:
        raise AssertionError('The independently verified local obstruction changed')
    return {
        'verified': True,
        'source': source,
        'native_selection_ranks': dict(zip(names, ranks)),
        'native_selection_ties': 'retain the first argument',
        'faithful_mixed_code': {name: figure_row(code, 2) for name, code in zip(names, codes)},
        'mixed_realization': {'combine': {'primitive': 'NAND', 'program': program},
                              'select': {'primitive': 'longer extent', 'tie_rule': 'first input'}},
        'mixed_native_operand_pairs_checked': len(pair_checks),
        'mixed_operation_equalities_checked': 2 * len(pair_checks),
        'mixed_pair_checks': pair_checks,
        'uniform_local_verification': verdict,
        'uniform_local_admitted_predicates': admitted,
        'uniform_local_inseparable_pairs': [
            {'truth_tables': row['truth_tables'], 'predicate_masks': row['predicate_masks'],
             'native_pairs': [[names[a], names[b]] for a, b in row['inseparable_pairs']]}
            for row in certificate['signatures']],
        'conclusion': 'This faithful mixed NAND/extent realization has no faithful uniform-local '
                      'realization. Extent choices are only post-search shortcuts in the compiler; '
                      'its existence and refusal theorem excludes mixed programs.',
    }


def main():
    result = check()
    output = Path(__file__).resolve().parent / 'scope-counterexample.json'
    output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'written': str(output), 'verified': result['verified'],
                      'mixed_operation_equalities_checked': result['mixed_operation_equalities_checked'],
                      'uniform_local_families': result['uniform_local_verification']['families']}))


if __name__ == '__main__':
    main()
