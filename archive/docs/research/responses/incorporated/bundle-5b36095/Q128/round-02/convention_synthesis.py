#!/usr/bin/env python3
"""Synthesize uniform binary-site conventions from native binary operation tables.

Usage: python convention_synthesis.py SOURCE.json CERTIFICATE.json --use f,g
The source has exactly elements and operations. Each operation has name and a
flat n*n table of element indices. --use selects promised native operations;
omitting it promises all supplied operations. No display meanings, target
operation formulas, finished renderers, or subject names enter the search.

Physical programs have two input boards and NAND as their sole gate. A board
is a subset of registered sites. Integer bit zero is the leftmost site; blank
has occupied extent zero, otherwise extent is the last occupied site plus one.
The search retains every minimum separating predicate basis per induced physical
signature, then every site order minimizing total occupied extent over all native
values. It reports, without scalar pruning, the gate and extent-shortcut costs.

The construction is finite but exponential. Coverage concerns this uniform-site
grammar, minimum sites within each signature, and the stated layout objective.
It does not enumerate arbitrary geometries or replace native histories by effects.
"""
from __future__ import annotations

import argparse
from collections import deque
from copy import deepcopy
from functools import lru_cache
from itertools import combinations, permutations, product
import json
from pathlib import Path
import sys


SCHEMA = 'q128-02.uniform-binary-conventions/1'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(source, use=None):
    require(type(source) is dict and set(source) == {'elements', 'operations'},
            'Source keys must be exactly elements and operations')
    elements, operations = source['elements'], source['operations']
    require(type(elements) is list and bool(elements), 'elements must be nonempty')
    require(all(type(x) is str and x for x in elements) and len(set(elements)) == len(elements),
            'Element names must be distinct nonempty strings')
    require(type(operations) is list, 'operations must be a list')
    n, names = len(elements), []
    for op in operations:
        require(type(op) is dict and set(op) == {'name', 'table'},
                'Each operation must have exactly name and table')
        name, table = op['name'], op['table']
        require(type(name) is str and name and name not in names, 'Operation names must be distinct nonempty strings')
        require(type(table) is list and len(table) == n*n and
                all(type(x) is int and 0 <= x < n for x in table),
                'Each binary operation needs n*n integer element indices')
        names.append(name)
    if use is None:
        use = names
    elif isinstance(use, str):
        use = [name.strip() for name in use.split(',')] if use else []
    else:
        require(type(use) in (list, tuple), 'use must list native operation names')
        use = list(use)
    require(all(type(name) is str and name in names for name in use) and len(set(use)) == len(use),
            'Promised operation names must be distinct and declared')
    by_name = {op['name']: op for op in operations}
    return n, list(use), [by_name[name] for name in use]


def _program(instructions, truth):
    references = {12: 0, 10: 1}
    gates = []
    for a, b in instructions:
        gates.append([references[a], references[b]])
        references[(~(a & b)) & 15] = len(gates) + 1
    return {'truth_table': truth, 'gates': gates, 'output': references[truth],
            'gate_count': len(gates)}


@lru_cache(maxsize=1)
def _nand_search():
    # A truth table is a four-bit word with bit index 2*x+y. Programs are DAGs:
    # earlier wires can be reused freely. Recomputing an available function is
    # never needed in a minimum program, so search sets of available functions.
    start = frozenset((12, 10))
    pending = deque([(start, ())])
    seen = {start}
    found = {12: _program((), 12), 10: _program((), 10)}
    while pending and len(found) < 16:
        available, instructions = pending.popleft()
        if len(instructions) == 5:
            continue
        values = sorted(available)
        for i, a in enumerate(values):
            for b in values[i:]:
                result = (~(a & b)) & 15
                if result in available:
                    continue
                extended = instructions + ((a, b),)
                if result not in found:
                    found[result] = _program(extended, result)
                state = available | {result}
                if state not in seen:
                    seen.add(state)
                    pending.append((state, extended))
    require(len(found) == 16, 'Five NAND gates failed to generate all binary truth functions')
    return {truth: found[truth] for truth in range(16)}


def nand_programs():
    """One shortest NAND DAG per binary truth function, including zero-gate projections."""
    return deepcopy(_nand_search())


def apply_program(program, leftmask, rightmask, width):
    """Evaluate a NAND DAG on registered boards; bit 0 is the leftmost site."""
    require(type(width) is int and width >= 0, 'Board width must be a nonnegative integer')
    limit = (1 << width) - 1
    require(all(type(x) is int and 0 <= x <= limit for x in (leftmask, rightmask)),
            'Input board exceeds its registered sites')
    require(type(program) is dict and type(program.get('gates')) is list, 'Malformed NAND program')
    wires = [leftmask, rightmask]
    for gate in program['gates']:
        require(type(gate) is list and len(gate) == 2 and
                all(type(ref) is int and 0 <= ref < len(wires) for ref in gate),
                'A NAND gate must reference an input or earlier gate')
        wires.append((~(wires[gate[0]] & wires[gate[1]])) & limit)
    out = program.get('output')
    require(type(out) is int and 0 <= out < len(wires), 'Invalid NAND output reference')
    if 'gate_count' in program:
        require(type(program['gate_count']) is int and program['gate_count'] == len(program['gates']),
                'Declared gate count differs from the program')
    return wires[out]


def _predicate_signature(n, operations, predicate):
    signature = []
    for op in operations:
        observations = {}
        for a in range(n):
            for b in range(n):
                bits = (predicate >> a & 1, predicate >> b & 1)
                answer = predicate >> op['table'][n*a+b] & 1
                if bits in observations and observations[bits][0] != answer:
                    previous, pair = observations[bits]
                    return None, {'operation': op['name'], 'input_bits': list(bits),
                                  'pairs': [pair, [a, b]], 'output_bits': [previous, answer]}
                observations.setdefault(bits, (answer, [a, b]))
        require(len(observations) == 4, 'A nonconstant predicate must realize all four input pairs')
        signature.append(sum(value[0] << (2*x+y) for (x, y), value in observations.items()))
    return tuple(signature), None


def _minimum_bases(n, predicates):
    pairs = list(combinations(range(n), 2))
    covers = [sum(1 << i for i, (a, b) in enumerate(pairs)
                  if (predicate >> a & 1) != (predicate >> b & 1)) for predicate in predicates]
    full = (1 << len(pairs)) - 1
    union = 0
    for cover in covers:
        union |= cover
    missing = [list(pair) for i, pair in enumerate(pairs) if not (union >> i & 1)]
    if missing:
        return None, [], missing, 0
    by_pair = [[i for i, cover in enumerate(covers) if cover >> bit & 1] for bit in range(len(pairs))]

    @lru_cache(None)
    def solve(covered):
        if covered == full:
            return 0, ((),)
        options = min((by_pair[bit] for bit in range(len(pairs)) if not (covered >> bit & 1)), key=len)
        best, families = n + 1, set()
        for candidate in options:
            count, suffixes = solve(covered | covers[candidate])
            if count + 1 < best:
                best, families = count + 1, set()
            if count + 1 == best:
                families.update(tuple(sorted((candidate,) + suffix)) for suffix in suffixes)
        return best, tuple(sorted(families))

    minimum, indexed = solve(0)
    bases = [[predicates[i] for i in indices] for indices in indexed]
    return minimum, sorted(bases), [], solve.cache_info().currsize


def _boards(n, order):
    return [sum((predicate >> native & 1) << site for site, predicate in enumerate(order))
            for native in range(n)]


def _shortcut(n, table, boards, which):
    first_failure = None
    for a in range(n):
        for b in range(n):
            left, right = boards[a], boards[b]
            choose_left = (left.bit_length() >= right.bit_length() if which == 'longer'
                           else left.bit_length() <= right.bit_length())
            actual = left if choose_left else right
            expected = boards[table[n*a+b]]
            if actual != expected and first_failure is None:
                first_failure = {'native_inputs': [a, b], 'expected_native': table[n*a+b],
                                 'left_board': left, 'right_board': right,
                                 'left_extent': left.bit_length(), 'right_extent': right.bit_length(),
                                 'actual_board': actual, 'expected_board': expected}
    return {'valid': first_failure is None, 'pairs_checked': n*n,
            'tie_rule': 'choose_first_input', 'failure': first_failure}


def _layout_record(source, operations, signature, programs, order, identifier):
    n, width = len(source['elements']), len(order)
    boards = _boards(n, order)
    shortcuts, costs = {}, {}
    for op, truth in zip(operations, signature):
        program = programs[truth]
        for a in range(n):
            for b in range(n):
                require(apply_program(program, boards[a], boards[b], width) == boards[op['table'][n*a+b]],
                        'Derived NAND program failed native readback')
        verdicts = {name: _shortcut(n, op['table'], boards, name) for name in ('longer', 'shorter')}
        shortcuts[op['name']] = verdicts
        possible = {'nand': program['gate_count']}
        possible.update({name: 1 for name, verdict in verdicts.items() if verdict['valid']})
        minimum = min(possible.values())
        costs[op['name']] = {'nand': program['gate_count'],
                             'longer': 1 if verdicts['longer']['valid'] else None,
                             'shorter': 1 if verdicts['shorter']['valid'] else None,
                             'minimum': minimum,
                             'minimizers': [name for name, cost in possible.items() if cost == minimum]}
    return {'id': identifier, 'site_order': list(order),
            'sites': [{'site': i, 'predicate_mask': predicate,
                       'true_indices': [x for x in range(n) if predicate >> x & 1],
                       'true_elements': [source['elements'][x] for x in range(n) if predicate >> x & 1]}
                      for i, predicate in enumerate(order)],
            'source_masks': boards,
            'source_rows': [[board >> i & 1 for i in range(width)] for board in boards],
            'occupied_extents': [board.bit_length() for board in boards],
            'total_extent': sum(board.bit_length() for board in boards),
            'shortcuts': shortcuts, 'operation_costs': costs,
            'cost_vector': [costs[op['name']]['minimum'] for op in operations]}


def synthesize(source, use=None):
    n, names, operations = validate(source, use)
    programs = nand_programs()
    groups, audit = {}, []
    for predicate in range(1, (1 << n) - 1):
        signature, rejection = _predicate_signature(n, operations, predicate)
        row = {'mask': predicate, 'true_indices': [x for x in range(n) if predicate >> x & 1],
               'true_elements': [source['elements'][x] for x in range(n) if predicate >> x & 1]}
        if rejection is None:
            groups.setdefault(signature, []).append(predicate)
            row['truth_tables'] = list(signature)
        else:
            row['rejection'] = rejection
        audit.append(row)
    # A singleton requires zero sites. With no sites all physical signatures are
    # vacuously valid; explicitly retain them instead of selecting an arbitrary one.
    if n == 1:
        groups = {signature: [] for signature in product(range(16), repeat=len(operations))}
    signatures, families = [], []
    layouts_tested = 0
    for signature, predicates in sorted(groups.items()):
        sid = f'g{len(signatures)}'
        minimum, bases, missing, cover_states = _minimum_bases(n, predicates)
        record = {'id': sid, 'truth_tables': list(signature), 'predicate_masks': predicates,
                  'operations': {op['name']: {'truth_table': truth, 'nand_program': deepcopy(programs[truth]),
                                               'nand_gates': programs[truth]['gate_count']}
                                 for op, truth in zip(operations, signature)},
                  'minimum_sites': minimum, 'minimum_bases': bases,
                  'inseparable_pairs': missing, 'cover_states_explored': cover_states, 'family_ids': []}
        for basis in bases:
            fid = f'f{len(families)}'
            best, orders = None, []
            for order in permutations(basis):
                layouts_tested += 1
                score = sum(board.bit_length() for board in _boards(n, order))
                if best is None or score < best:
                    best, orders = score, []
                if score == best:
                    orders.append(order)
            layouts = [_layout_record(source, operations, signature, programs, order, f'{fid}/l{i}')
                       for i, order in enumerate(orders)]
            families.append({'id': fid, 'signature': sid, 'predicate_masks': basis, 'width': minimum,
                             'minimum_total_extent': best, 'layouts': layouts})
            record['family_ids'].append(fid)
        signatures.append(record)
    return {'schema': SCHEMA, 'source': deepcopy(source), 'use': names,
            'physical': {
                'alphabet': ['blank', 'marked'], 'primitive_gate': 'NAND',
                'gate_semantics': 'At every registered site, output is NOT(left AND right).',
                'truth_table_index': 'bit (2*left+right); X=12, Y=10',
                'program_references': '0=left board; 1=right board; 2+i=gate i; fanout is allowed',
                'bit_order': 'site 0 is leftmost; source_rows print site 0 first',
                'extent': 'last occupied site index plus one, or zero for an empty board; fixed left origin',
                'layout_objective': 'sum of occupied extents over every native element',
                'shortcuts': 'Post-search shortcut only: return the longer or shorter input board; equal extents select the first input.',
                'operation_price': 'one unit per whole-board NAND gate or one per verified extent choice',
                'cost_vector_order': names,
            },
            'nand_library': {str(truth): programs[truth] for truth in range(16)},
            'predicate_audit': audit, 'signatures': signatures, 'families': families,
            'statistics': {
                'native_elements': n, 'native_pairs_per_operation': n*n,
                'nonconstant_predicates_considered': (1 << n) - 2,
                'admitted_predicates': sum('truth_tables' in row for row in audit),
                'rejected_predicates': sum('rejection' in row for row in audit),
                'induced_signatures': len(signatures),
                'separating_signatures': sum(row['minimum_sites'] is not None for row in signatures),
                'minimum_bases': len(families), 'site_orders_tested': layouts_tested,
                'minimum_layouts': sum(len(family['layouts']) for family in families),
            },
            'finding_work': {
                'predicate_candidates': (1 << n) - 2,
                'full_native_compatibility_pair_test_bound': ((1 << n) - 2) * len(operations) * n*n,
                'cover_subproblems_explored': sum(row['cover_states_explored'] for row in signatures),
                'site_orders_tested': layouts_tested,
                'accounting_scope': 'Discrete stage counts; the native pair-test count is a conservative full-scan '
                                    'bound. These are not wall times or counts of every CPU operation. '
                                    'The reusable physical NAND compilation is reported separately by the independent checker.',
            },
            'coverage': {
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
            }}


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
    parser.add_argument('output', type=Path)
    parser.add_argument('--use', help='Comma-separated native operations to preserve; default is all')
    args = parser.parse_args(argv)
    try:
        require(args.source.resolve() != args.output.resolve(), 'Source and output paths must differ')
        certificate = synthesize(load_json(args.source), args.use)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(certificate, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        print(json.dumps({'written': str(args.output), **certificate['statistics']}, sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError, KeyError, IndexError) as error:
        print('convention synthesis: ' + str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
