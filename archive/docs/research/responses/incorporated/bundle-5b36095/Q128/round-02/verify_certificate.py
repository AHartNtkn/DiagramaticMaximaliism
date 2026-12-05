#!/usr/bin/env python3
"""Independently verify a complete uniform-site convention certificate.

Usage: python verify_certificate.py SOURCE.json CERTIFICATE.json --use f,g
The promised operations are external: omitting --use requires every operation
in SOURCE, rather than trusting the certificate to choose an easier task.

This module never imports the compiler. It uses the separate exhaustive checker
to infer scalar signatures, brute-force all separating bases and site orders,
and find shortest NAND programs. It checks all native meanings and failure
witnesses in the supplied certificate rather than replacing it with new output.
"""
from __future__ import annotations

import argparse
from functools import lru_cache
from itertools import combinations, permutations, product
import json
from math import factorial
from pathlib import Path
import sys

from independent_check import (
    encode, infer_signature, minimum_bases, native, occupied_extent,
    run_nand, shortest_nand_programs, validate_source,
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same(actual, expected, message):
    require(json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True), message)


def keys(record, expected, message):
    require(type(record) is dict and set(record) == set(expected), message)


@lru_cache(maxsize=1)
def nand_reference():
    return shortest_nand_programs()


def check_program(program, truth, minimum):
    keys(program, ['truth_table', 'gates', 'output', 'gate_count'], 'Malformed NAND program')
    same(program['truth_table'], truth, 'NAND program claims the wrong truth function')
    require(type(program['gates']) is list, 'NAND gate list is malformed')
    same(program['gate_count'], len(program['gates']), 'NAND gate count differs from its program')
    same(program['gate_count'], minimum, 'NAND program is not minimum')
    for i, gate in enumerate(program['gates']):
        require(type(gate) is list and len(gate) == 2 and
                all(type(ref) is int and 0 <= ref < i+2 for ref in gate),
                'NAND gate references an invalid or future wire')
    require(type(program['output']) is int and 0 <= program['output'] < len(program['gates'])+2,
            'Invalid NAND output wire')
    for a, b in product((0, 1), repeat=2):
        result, _ = run_nand(program, a, b, 1)
        require(result == (truth >> (2*a+b) & 1), 'NAND program computes a different truth function')


def check_rejection(source, use, predicate, witness):
    keys(witness, ['operation', 'input_bits', 'pairs', 'output_bits'], 'Malformed predicate rejection')
    require(witness['operation'] in use, 'Predicate rejection names an unpromised operation')
    n = len(source['elements'])
    pairs = witness['pairs']
    require(type(pairs) is list and len(pairs) == 2 and all(
        type(pair) is list and len(pair) == 2 and all(type(x) is int and 0 <= x < n for x in pair)
        for pair in pairs), 'Predicate rejection has invalid native operands')
    bits = [[predicate >> x & 1 for x in pair] for pair in pairs]
    values = [predicate >> native(source, witness['operation'], *pair) & 1 for pair in pairs]
    require(bits[0] == bits[1] and values[0] != values[1],
            'Predicate rejection is not a conflicting Boolean-input bin')
    same(witness['input_bits'], bits[0], 'Wrong rejected input bits')
    same(witness['output_bits'], values, 'Wrong rejected output bits')


def cover_states(n, predicates):
    """Count reachable subproblems of the declared pivot recurrence; minima use brute force elsewhere."""
    pairs = list(combinations(range(n), 2))
    masks = [sum(1 << i for i, (a, b) in enumerate(pairs) if (p >> a & 1) != (p >> b & 1))
             for p in predicates]
    options = [[i for i, mask in enumerate(masks) if mask >> bit & 1] for bit in range(len(pairs))]
    if any(not row for row in options):
        return 0
    complete = (1 << len(pairs)) - 1
    reached, pending = {0}, [0]
    while pending:
        mask = pending.pop()
        if mask == complete:
            continue
        choices = min((row for bit, row in enumerate(options) if not (mask >> bit & 1)), key=len)
        for i in choices:
            successor = mask | masks[i]
            if successor not in reached:
                reached.add(successor)
                pending.append(successor)
    return len(reached)


def shortcut_failure(source, operation, codes, which):
    failures = {}
    for a, b in product(range(len(codes)), repeat=2):
        left, right = codes[a], codes[b]
        take_left = (occupied_extent(left) >= occupied_extent(right) if which == 'longer'
                     else occupied_extent(left) <= occupied_extent(right))
        actual = left if take_left else right
        target = native(source, operation, a, b)
        if actual != codes[target]:
            failures[a, b] = {'native_inputs': [a, b], 'expected_native': target,
                              'left_board': left, 'right_board': right,
                              'left_extent': occupied_extent(left), 'right_extent': occupied_extent(right),
                              'actual_board': actual, 'expected_board': codes[target]}
    return failures


def check_layout(source, use, signature, operations, basis, order, row, identifier, programs):
    fields = ['id', 'site_order', 'sites', 'source_masks', 'source_rows', 'occupied_extents',
              'total_extent', 'shortcuts', 'operation_costs', 'cost_vector']
    keys(row, fields, 'Malformed layout')
    n, width = len(source['elements']), len(basis)
    codes = [encode(order, x) for x in range(n)]
    require(len(set(codes)) == n, 'Reported basis does not distinguish all native elements')
    same(row['id'], identifier, 'Wrong layout identifier')
    same(row['site_order'], list(order), 'Minimum layout is omitted, repeated, or reordered')
    same(row['sites'], [{'site': i, 'predicate_mask': p,
                         'true_indices': [x for x in range(n) if p >> x & 1],
                         'true_elements': [source['elements'][x] for x in range(n) if p >> x & 1]}
                        for i, p in enumerate(order)], 'Site legend differs from its native true set')
    same(row['source_masks'], codes, 'Native member board is wrong')
    same(row['source_rows'], [[code >> i & 1 for i in range(width)] for code in codes],
         'Printed native row is wrong or has reversed site order')
    same(row['occupied_extents'], [occupied_extent(code) for code in codes], 'Wrong occupied extents')
    same(row['total_extent'], sum(occupied_extent(code) for code in codes), 'Wrong total occupied extent')
    keys(row['shortcuts'], use, 'Missing or extra operation shortcut checks')
    expected_costs = {}
    for name, truth in zip(use, signature):
        for a, b in product(range(n), repeat=2):
            result, _ = run_nand(operations[name]['nand_program'], codes[a], codes[b], width)
            require(result == codes[native(source, name, a, b)], 'Physical readback disagrees with native operation')
        checks = row['shortcuts'][name]
        keys(checks, ['longer', 'shorter'], 'Missing extent shortcut verdict')
        successful = []
        for which in ('longer', 'shorter'):
            check = checks[which]
            keys(check, ['valid', 'pairs_checked', 'tie_rule', 'failure'], 'Malformed shortcut verdict')
            failures = shortcut_failure(source, name, codes, which)
            same(check['valid'], not bool(failures), 'Incorrect extent shortcut validity')
            same(check['pairs_checked'], n*n, 'Shortcut checker did not cover the native operand pairs')
            same(check['tie_rule'], 'choose_first_input', 'Wrong extent tie rule')
            if failures:
                witness = check['failure']
                require(type(witness) is dict and type(witness.get('native_inputs')) is list,
                        'Missing invalid-shortcut counterexample')
                pair = tuple(witness['native_inputs'])
                require(pair in failures, 'Shortcut counterexample does not fail')
                same(witness, failures[pair], 'Shortcut failure data is incorrect')
            else:
                same(check['failure'], None, 'A valid shortcut lists a failure')
                successful.append(which)
        candidates = {'nand': programs[truth]['gate_count']}
        candidates.update({which: 1 for which in successful})
        best = min(candidates.values())
        expected_costs[name] = {'nand': programs[truth]['gate_count'],
                                'longer': 1 if 'longer' in successful else None,
                                'shorter': 1 if 'shorter' in successful else None,
                                'minimum': best,
                                'minimizers': [kind for kind, value in candidates.items() if value == best]}
    same(row['operation_costs'], expected_costs, 'Wrong physical operation costs or minimizers')
    same(row['cost_vector'], [expected_costs[name]['minimum'] for name in use], 'Wrong operation cost vector')


def _verify(source, certificate, use):
    validate_source(source)
    names = [operation['name'] for operation in source['operations']]
    if use is None:
        use = names
    elif isinstance(use, str):
        use = [name.strip() for name in use.split(',')] if use else []
    else:
        require(type(use) in (list, tuple), 'Promised uses must list native operation names')
        use = list(use)
    require(all(type(name) is str and name in names for name in use) and len(set(use)) == len(use),
            'Promised operations are undeclared or repeated')
    top = ['schema', 'source', 'use', 'physical', 'nand_library', 'predicate_audit',
           'signatures', 'families', 'statistics', 'finding_work', 'coverage']
    keys(certificate, top, 'Malformed or incomplete certificate')
    same(certificate['schema'], 'q128-02.uniform-binary-conventions/1', 'Wrong certificate schema')
    same(certificate['source'], source, 'Certificate refers to a different native source')
    same(certificate['use'], use, 'Certificate changes the promised native operations')
    physical = {
        'alphabet': ['blank', 'marked'], 'primitive_gate': 'NAND',
        'gate_semantics': 'At every registered site, output is NOT(left AND right).',
        'truth_table_index': 'bit (2*left+right); X=12, Y=10',
        'program_references': '0=left board; 1=right board; 2+i=gate i; fanout is allowed',
        'bit_order': 'site 0 is leftmost; source_rows print site 0 first',
        'extent': 'last occupied site index plus one, or zero for an empty board; fixed left origin',
        'layout_objective': 'sum of occupied extents over every native element',
        'shortcuts': 'Post-search shortcut only: return the longer or shorter input board; equal extents select the first input.',
        'operation_price': 'one unit per whole-board NAND gate or one per verified extent choice',
        'cost_vector_order': use,
    }
    same(certificate['physical'], physical, 'Wrong or incomplete physical convention contract')
    programs, nand_summary = nand_reference()
    keys(certificate['nand_library'], [str(t) for t in range(16)], 'NAND library does not cover all 16 functions')
    for truth in range(16):
        check_program(certificate['nand_library'][str(truth)], truth, programs[truth]['gate_count'])
    n = len(source['elements'])
    audit = certificate['predicate_audit']
    require(type(audit) is list and len(audit) == (1 << n)-2, 'Predicate coverage is incomplete')
    groups, rejected = {}, 0
    for predicate, row in enumerate(audit, 1):
        signature = infer_signature(source, use, predicate)
        fields = ['mask', 'true_indices', 'true_elements', 'rejection' if signature is None else 'truth_tables']
        keys(row, fields, 'Malformed scalar-predicate audit record')
        same(row['mask'], predicate, 'Predicate is omitted or repeated')
        same(row['true_indices'], [x for x in range(n) if predicate >> x & 1], 'Wrong predicate members')
        same(row['true_elements'], [source['elements'][x] for x in range(n) if predicate >> x & 1],
             'Wrong predicate native names')
        if signature is None:
            rejected += 1
            check_rejection(source, use, predicate, row['rejection'])
        else:
            same(row['truth_tables'], list(signature), 'Wrong induced physical signature')
            groups.setdefault(signature, []).append(predicate)
    if n == 1:
        groups = {signature: [] for signature in product(range(16), repeat=len(use))}
    signatures, families = certificate['signatures'], certificate['families']
    require(type(signatures) is list and len(signatures) == len(groups), 'Signature coverage is incomplete')
    require(type(families) is list, 'Families must be a list')
    expected_family_count = minimum_layout_count = site_orders = cover_count = separating_signatures = 0
    for sindex, ((signature, predicates), record) in enumerate(zip(sorted(groups.items()), signatures)):
        keys(record, ['id', 'truth_tables', 'predicate_masks', 'operations', 'minimum_sites',
                      'minimum_bases', 'inseparable_pairs', 'cover_states_explored', 'family_ids'], 'Malformed signature')
        sid = f'g{sindex}'
        same(record['id'], sid, 'Wrong signature identifier')
        same(record['truth_tables'], list(signature), 'Wrong signature truth tables')
        same(record['predicate_masks'], predicates, 'Compatible predicates are omitted or repeated')
        keys(record['operations'], use, 'Missing native-operation realization')
        for name, truth in zip(use, signature):
            operation = record['operations'][name]
            keys(operation, ['truth_table', 'nand_program', 'nand_gates'], 'Malformed derived operation')
            same(operation['truth_table'], truth, 'Wrong derived operation truth table')
            same(operation['nand_gates'], programs[truth]['gate_count'], 'Wrong operation gate minimum')
            check_program(operation['nand_program'], truth, programs[truth]['gate_count'])
        bases = minimum_bases(predicates, n)
        minimum = len(bases[0]) if bases else None
        missing = [[a,b] for a,b in combinations(range(n), 2)
                   if all((p >> a & 1) == (p >> b & 1) for p in predicates)]
        explored = cover_states(n, predicates)
        cover_count += explored
        same(record['minimum_sites'], minimum, 'Wrong minimum number of sites')
        same(record['minimum_bases'], [list(basis) for basis in bases], 'Minimum basis coverage is incomplete')
        same(record['inseparable_pairs'], missing, 'Wrong inseparability obstruction')
        same(record['cover_states_explored'], explored, 'Wrong pair-cover work count')
        if bases:
            separating_signatures += 1
        family_ids = []
        for basis in bases:
            require(expected_family_count < len(families), 'A minimum separating family was omitted')
            family = families[expected_family_count]
            fid = f'f{expected_family_count}'
            expected_family_count += 1
            family_ids.append(fid)
            keys(family, ['id', 'signature', 'predicate_masks', 'width', 'minimum_total_extent', 'layouts'],
                 'Malformed family')
            same(family['id'], fid, 'Wrong family identifier')
            same(family['signature'], sid, 'Family has the wrong physical signature')
            same(family['predicate_masks'], list(basis), 'Family has the wrong native basis')
            same(family['width'], minimum, 'Wrong family width')
            trials = [(sum(occupied_extent(encode(order, x)) for x in range(n)), order)
                      for order in permutations(basis)]
            site_orders += factorial(len(basis))
            optimum = min(score for score, _ in trials)
            orders = [order for score, order in trials if score == optimum]
            same(family['minimum_total_extent'], optimum, 'Wrong layout optimum')
            layouts = family['layouts']
            require(type(layouts) is list and len(layouts) == len(orders), 'A tied minimum layout was omitted or repeated')
            minimum_layout_count += len(layouts)
            for lindex, (order, layout) in enumerate(zip(orders, layouts)):
                check_layout(source, use, signature, record['operations'], basis, order, layout,
                             f'{fid}/l{lindex}', programs)
        same(record['family_ids'], family_ids, 'Signature-to-family references are wrong')
    require(len(families) == expected_family_count, 'Certificate has extra or repeated families')
    expected_statistics = {
        'native_elements': n, 'native_pairs_per_operation': n*n,
        'nonconstant_predicates_considered': (1 << n)-2,
        'admitted_predicates': (1 << n)-2-rejected, 'rejected_predicates': rejected,
        'induced_signatures': len(groups), 'separating_signatures': separating_signatures,
        'minimum_bases': expected_family_count, 'site_orders_tested': site_orders,
        'minimum_layouts': minimum_layout_count,
    }
    same(certificate['statistics'], expected_statistics, 'Wrong summary statistics')
    work = {'predicate_candidates': (1 << n)-2,
            'full_native_compatibility_pair_test_bound': ((1 << n)-2) * len(use) * n*n,
            'cover_subproblems_explored': cover_count, 'site_orders_tested': site_orders}
    keys(certificate['finding_work'], list(work) + ['accounting_scope'], 'Incomplete finding-work account')
    for key, value in work.items():
        same(certificate['finding_work'][key], value, f'Wrong finding-work stage count: {key}')
    same(certificate['finding_work']['accounting_scope'],
         'Discrete stage counts; the native pair-test count is a conservative full-scan '
         'bound. These are not wall times or counts of every CPU operation. '
         'The reusable physical NAND compilation is reported separately by the independent checker.',
         'Wrong finding-work accounting scope')
    coverage = {
        'scope': 'All nonconstant scalar predicates; all induced uniform binary signatures; '
                 'all minimum separating bases per signature; all minimum-extent site permutations.',
        'no_faithful_family': not bool(families),
        'program_scope': 'Shortest fanout-allowed two-input NAND DAGs; all 16 functions occur within five gates.',
        'omissions': 'Constant predicates cannot help separate native values and are unnecessary in minimum bases. '
                     'Larger bases, nonuniform per-site operation rules, mixed NAND/extent programs '
                     'and arbitrary geometries are outside this comparison.',
        'term_warrant': 'Verified preservation extends to every finite term over the promised operations '
                        'by structural induction; injective code equality is native element equality.',
        'selection': 'No scalar pruning of faithful signatures, polarity alternatives, bases or tied minimum layouts.',
    }
    same(certificate['coverage'], coverage, 'Wrong or incomplete coverage contract')
    return {'verified': True, 'native_elements': n, 'promised_operations': use,
            'predicates_checked': (1 << n)-2, 'signatures': len(groups),
            'separating_signatures': separating_signatures, 'families': expected_family_count,
            'minimum_layouts': minimum_layout_count, 'no_faithful_family': not bool(families),
            'finding_work': work, 'independent_nand_search': deepcopy_json(nand_summary),
            'scope': 'Complete native predicate, minimum-basis and minimum-layout verification; '
                     'stage counts are not wall times or every CPU operation.'}


def deepcopy_json(value):
    return json.loads(json.dumps(value))


def verify_certificate(source, certificate, use=None):
    try:
        return _verify(source, certificate, use)
    except (AssertionError, TypeError, KeyError, IndexError, AttributeError) as error:
        raise ValueError('Malformed or invalid certificate: ' + str(error)) from error


def make_s3_source():
    """Native composition table; no graphical target or parity predicate is supplied."""
    states = list(permutations(range(3)))
    index = {state: i for i, state in enumerate(states)}
    return {'elements': ['p' + ''.join(map(str, state)) for state in states],
            'operations': [{'name': 'compose', 'table': [
                index[tuple(right[left[x]] for x in range(3))] for left in states for right in states]}]}


def load_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f'Duplicate JSON key: {key}')
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=unique)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('certificate', type=Path)
    parser.add_argument('--use', help='Comma-separated promised native operations; default is all')
    parser.add_argument('--output', type=Path, help='Also save the verification summary')
    args = parser.parse_args(argv)
    try:
        if args.output:
            require(args.output.resolve() not in {args.source.resolve(), args.certificate.resolve()},
                    'Verification output must differ from its inputs')
        verdict = verify_certificate(load_json(args.source), load_json(args.certificate), args.use)
        text = json.dumps(verdict, indent=2, ensure_ascii=False) + '\n'
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text, encoding='utf-8')
        print(text, end='')
        return 0
    except (OSError, ValueError) as error:
        print('certificate check: ' + str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
