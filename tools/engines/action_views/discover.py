#!/usr/bin/env python3
"""Derive a finite action atlas from states and total unary command tables.

Build:  python discover.py SOURCE.json CERTIFICATE.json
Check:  python discover.py --verify SOURCE.json CERTIFICATE.json

The source has exactly two keys: states and commands. States are distinct
nonempty strings. Each command has exactly name and table; table entries are
zero-based state indices. No target sort, projection, or question is an input.

The fixed construction language generates reachable transformation tables,
all nonempty coordinate observations, all functional maps between their equality
classes, all remaining witnessed relations, nonempty inverse fibres, and kernels.
This is a restricted, explicit construction language, not arbitrary type search.
Words are read left to right. composition[a][b] applies a first and then b.
Empty fibres are omitted; their effect/output matrix entries are null.

Generation terminates for every finite nonempty source, but output can be large.
Verification checks each witness word against the source and closure under every
command. It does not call the discovery procedure or its construction helpers.
Only Python's standard library is required.
"""
from __future__ import annotations

import argparse
from collections import deque
from copy import deepcopy
from itertools import combinations, product
import json
from pathlib import Path
import sys


SCHEMA = 'dm.action-views/1'
CONVENTIONS = {
    'word_order': 'Apply command names from left to right; [] is the empty word.',
    'effect_equality': 'Two words are equal here iff they act equally on every source state.',
    'composition': 'composition[a][b] denotes first a, then b: x |-> b(a(x)).',
    'profile_equality': 'Two effects are equal at a profile iff all listed coordinate outputs agree.',
    'fibre_equality': 'Two nonempty inverse fibres are equal iff their source-state member sets agree.',
    'kernel_equality': 'Two kernels are equal iff their partitions of source states agree.',
    'history_warning': 'A shortest word witnesses an effect; equal effects do not identify actual histories.',
    'selection': 'Retain execution_incidence rows when traversing fibre/effect/output relations.',
    'ordering': 'Table and member ordering is a display convention; it does not break source symmetries semantically.',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_source(source):
    require(type(source) is dict and set(source) == {'states', 'commands'},
            'Source keys must be exactly states and commands; target kinds/maps are not parameters.')
    states, commands = source['states'], source['commands']
    require(type(states) is list and bool(states), 'states must be a nonempty list')
    require(all(type(s) is str and s for s in states), 'State names must be nonempty strings')
    require(len(set(states)) == len(states), 'State names must be distinct')
    require(type(commands) is list, 'commands must be a list')
    names, n = set(), len(states)
    for command in commands:
        require(type(command) is dict and set(command) == {'name', 'table'},
                'Each command needs exactly name and table')
        name, table = command['name'], command['table']
        require(type(name) is str and bool(name) and name not in names,
                'Command names must be distinct nonempty strings')
        names.add(name)
        require(type(table) is list and len(table) == n, 'Command table must have one entry per state')
        require(all(type(x) is int and 0 <= x < n for x in table),
                'Command targets must be integer state indices')
    return n


def compose(first, second):
    return tuple(second[x] for x in first)


def reachable_tables(source):
    n = len(source['states'])
    identity = tuple(range(n))
    words, pending = {identity: []}, deque([identity])
    while pending:
        first = pending.popleft()
        for command in source['commands']:
            result = compose(first, command['table'])
            if result not in words:
                words[result] = words[first] + [command['name']]
                pending.append(result)
    return sorted(words), words


def profile_record(tables, coordinates, identifier):
    observations = [tuple(table[x] for x in coordinates) for table in tables]
    values = sorted(set(observations))
    lookup = {value: i for i, value in enumerate(values)}
    labels = [lookup[value] for value in observations]
    return {
        'id': identifier, 'coordinates': coordinates, 'effect_to_class': labels,
        'classes': [{'id': i, 'values': list(value),
                     'effects': [e for e, label in enumerate(labels) if label == i]}
                    for i, value in enumerate(values)],
    }


def kernel_partition(table):
    return tuple(sorted(tuple(i for i, value in enumerate(table) if value == output)
                        for output in set(table)))


def discover(source):
    n = validate_source(source)
    tables, words = reachable_tables(source)
    index = {table: i for i, table in enumerate(tables)}
    profiles = [profile_record(tables, [x for x in range(n) if mask >> x & 1], f'p{mask}')
                for mask in range(1, 1 << n)]
    maps, relations = [], []
    for left in profiles:
        for right in profiles:
            images = [sorted({right['effect_to_class'][e] for e in cls['effects']})
                      for cls in left['classes']]
            base = {'source': left['id'], 'target': right['id']}
            if all(len(image) == 1 for image in images):
                maps.append({**base, 'map': [image[0] for image in images]})
            else:
                a, b = next((a, b) for a, b in combinations(range(len(tables)), 2)
                            if left['effect_to_class'][a] == left['effect_to_class'][b]
                            and right['effect_to_class'][a] != right['effect_to_class'][b])
                relations.append({**base, 'images': images, 'counterexample': {
                    'effects': [a, b], 'source_class': left['effect_to_class'][a],
                    'target_classes': [right['effect_to_class'][a], right['effect_to_class'][b]],
                }})
    fibre_witnesses = {}
    for e, table in enumerate(tables):
        for output in range(n):
            members = tuple(x for x in range(n) if table[x] == output)
            if members:
                fibre_witnesses.setdefault(members, []).append({'effect': e, 'output': output})
    member_sets = sorted(fibre_witnesses)
    fibre_index = {members: i for i, members in enumerate(member_sets)}
    fibres = [{'id': i, 'members': list(members), 'witnesses': fibre_witnesses[members]}
              for i, members in enumerate(member_sets)]
    fibre_matrix = [[fibre_index.get(tuple(x for x in range(n) if table[x] == output))
                     for output in range(n)] for table in tables]
    partitions = sorted({kernel_partition(table) for table in tables})
    kernel_index = {partition: i for i, partition in enumerate(partitions)}
    kernel_labels = [kernel_index[kernel_partition(table)] for table in tables]
    kernels = [{'id': i, 'blocks': [list(block) for block in partition],
                'effects': [e for e, label in enumerate(kernel_labels) if label == i],
                'fibres': [fibre_index[block] for block in partition]}
               for i, partition in enumerate(partitions)]
    return {
        'schema': SCHEMA, 'source': deepcopy(source), 'conventions': deepcopy(CONVENTIONS),
        'effects': [{'id': i, 'table': list(table), 'shortest_word': words[table]}
                    for i, table in enumerate(tables)],
        'identity': index[tuple(range(n))],
        'generator_effects': [index[tuple(command['table'])] for command in source['commands']],
        'append_command': [[index[compose(table, command['table'])] for command in source['commands']]
                           for table in tables],
        'composition': [[index[compose(first, second)] for second in tables] for first in tables],
        'profiles': profiles, 'factor_maps': maps, 'relational_transports': relations,
        'inverse_fibres': fibres, 'fibre_of_effect_output': fibre_matrix,
        'state_to_fibres': [[i for i, members in enumerate(member_sets) if x in members] for x in range(n)],
        'effect_output_incidence': [dict(witness, fibre=f['id'])
                                    for f in fibres for witness in f['witnesses']],
        'execution_incidence': [{'effect': e, 'input': x, 'output': table[x],
                                 'fibre': fibre_matrix[e][table[x]]}
                                for e, table in enumerate(tables) for x in range(n)],
        'kernels': kernels, 'effect_to_kernel': kernel_labels,
    }


def same(actual, expected, message):
    # JSON equality preserves the distinction between Boolean and integer values.
    require(json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True), message)


def verify(source, certificate):
    """Independently check all derived members and their correspondences."""
    n = validate_source(source)
    require(type(certificate) is dict, 'Certificate must be a JSON object')
    required = {'schema', 'source', 'conventions', 'effects', 'identity', 'generator_effects',
                'append_command', 'composition', 'profiles', 'factor_maps', 'relational_transports',
                'inverse_fibres', 'fibre_of_effect_output', 'state_to_fibres',
                'effect_output_incidence', 'execution_incidence', 'kernels', 'effect_to_kernel'}
    same(sorted(certificate), sorted(required), 'Certificate keys differ from the declared schema')
    same(certificate['schema'], SCHEMA, 'Wrong certificate schema')
    same(certificate['source'], source, 'Certificate source differs from the supplied source')
    same(certificate['conventions'], CONVENTIONS, 'Equality or composition conventions differ')
    commands = {command['name']: command['table'] for command in source['commands']}
    # Witness words prove reachability. Closure under native commands and
    # inclusion of the empty word prove that no generated effect is missing.
    rows = certificate['effects']
    require(isinstance(rows, list) and rows, 'Missing effect records')
    expected_tables = []
    distances = {}
    identity = tuple(range(n))
    for row in rows:
        table, word = row['table'], row['shortest_word']
        require(type(table) is list and len(table) == n and
                all(type(x) is int and 0 <= x < n for x in table), 'Invalid effect table')
        require(type(word) is list, 'Expected a word witnessing the effect')
        table = tuple(table)
        expected_tables.append(table)
        distances[table] = len(word)
    require(expected_tables == sorted(set(expected_tables)), 'Duplicate or unordered effects')
    require(distances.get(identity) == 0, 'The empty word must witness the identity')
    for table in expected_tables:
        for command in commands.values():
            successor = tuple(command[x] for x in table)
            require(successor in distances, 'A command leads to an omitted effect')
            require(distances[successor] <= distances[table] + 1, 'An effect has a shorter witness')
    effects = certificate['effects']
    require(type(effects) is list and len(effects) == len(expected_tables), 'Reachable effect coverage is wrong')
    for e, (row, table) in enumerate(zip(effects, expected_tables)):
        require(type(row) is dict and set(row) == {'id', 'table', 'shortest_word'}, 'Malformed effect record')
        same(row['id'], e, 'Effect ID is not its table index')
        same(row['table'], list(table), 'Effect table list differs from exhaustive reachability')
        word = row['shortest_word']
        require(type(word) is list and all(type(name) is str and name in commands for name in word),
                'Effect witness uses an undeclared command')
        for start in range(n):
            end = start
            for name in word:
                end = commands[name][end]
            require(end == table[start], 'Source word does not witness its claimed effect')
    index = {table: e for e, table in enumerate(expected_tables)}
    same(certificate['identity'], index[identity], 'Wrong identity effect')
    same(certificate['generator_effects'], [index[tuple(c['table'])] for c in source['commands']],
         'Wrong source-command effect map')
    same(certificate['append_command'], [[index[tuple(c['table'][table[x]] for x in range(n))]
                                        for c in source['commands']] for table in expected_tables],
         'Command closure table is wrong')
    same(certificate['composition'], [[index[tuple(right[left[x]] for x in range(n))]
                                      for right in expected_tables] for left in expected_tables],
         'Composition table is wrong')
    profiles = certificate['profiles']
    require(type(profiles) is list and len(profiles) == (1 << n) - 1, 'Observation-profile coverage is wrong')
    checked_profiles = {}
    for mask, profile in enumerate(profiles, 1):
        coordinates = [x for x in range(n) if mask & (1 << x)]
        classes = []
        labels = [None] * len(expected_tables)
        # Any supported profile value must be the observation of a certified effect.
        for values in sorted({tuple(f[x] for x in coordinates) for f in expected_tables}):
            members = [e for e, table in enumerate(expected_tables)
                       if all(table[x] == value for x, value in zip(coordinates, values))]
            if members:
                cid = len(classes)
                classes.append({'id': cid, 'values': list(values), 'effects': members})
                for e in members:
                    labels[e] = cid
        expected = {'id': f'p{mask}', 'coordinates': coordinates,
                    'effect_to_class': labels, 'classes': classes}
        same(profile, expected, f'Wrong quotient or member equality for profile p{mask}')
        checked_profiles[profile['id']] = expected
    actual_maps, actual_relations = {}, {}
    for rows, destination, label in [(certificate['factor_maps'], actual_maps, 'factor map'),
                                      (certificate['relational_transports'], actual_relations, 'relation')]:
        require(type(rows) is list, f'{label} records must be a list')
        for row in rows:
            require(type(row) is dict and 'source' in row and 'target' in row, f'Malformed {label}')
            pair = row['source'], row['target']
            require(pair not in destination and all(p in checked_profiles for p in pair),
                    f'Duplicate or undeclared {label} endpoints')
            destination[pair] = row
    require(not (set(actual_maps) & set(actual_relations)), 'A correspondence is both a function and a refusal')
    same(sorted(set(actual_maps) | set(actual_relations)),
         sorted(product(checked_profiles, repeat=2)), 'Correspondence coverage is incomplete')
    for pair in product(checked_profiles, repeat=2):
        left, right = (checked_profiles[p] for p in pair)
        images = []
        for a in left['classes']:
            images.append([b['id'] for b in right['classes']
                           if any(e in b['effects'] for e in a['effects'])])
        functional = all(len(image) == 1 for image in images)
        require((pair in actual_maps) == functional, f'Wrong functionality claim at {pair}')
        if functional:
            same(actual_maps[pair], {'source': pair[0], 'target': pair[1],
                                     'map': [image[0] for image in images]}, f'Wrong factor map at {pair}')
        else:
            row = actual_relations[pair]
            same(sorted(row), ['counterexample', 'images', 'source', 'target'], 'Malformed relation record')
            same(row['images'], images, f'Wrong relational images at {pair}')
            witness = row['counterexample']
            require(type(witness) is dict and set(witness) == {'effects', 'source_class', 'target_classes'},
                    'Malformed failure-of-function witness')
            two = witness['effects']
            require(type(two) is list and len(two) == 2 and
                    all(type(e) is int and 0 <= e < len(expected_tables) for e in two), 'Bad witness effect IDs')
            a, b = two
            la, lb = left['effect_to_class'][a], left['effect_to_class'][b]
            ra, rb = right['effect_to_class'][a], right['effect_to_class'][b]
            require(la == lb and ra != rb, 'Counterexample does not disprove functionality')
            same(witness['source_class'], la, 'Wrong counterexample source class')
            same(witness['target_classes'], [ra, rb], 'Wrong counterexample target classes')
    subsets = sorted(tuple(x for x in range(n) if mask >> x & 1) for mask in range(1, 1 << n))
    expected_fibres = []
    for members in subsets:
        witnesses = [{'effect': e, 'output': y} for e, table in enumerate(expected_tables) for y in range(n)
                     if all((x in members) == (table[x] == y) for x in range(n))]
        if witnesses:
            expected_fibres.append({'id': len(expected_fibres), 'members': list(members), 'witnesses': witnesses})
    same(certificate['inverse_fibres'], expected_fibres, 'Inverse-fibre equality, coverage, or witnesses are wrong')
    by_members = {tuple(f['members']): f['id'] for f in expected_fibres}
    matrix = [[by_members.get(tuple(x for x in range(n) if table[x] == y)) for y in range(n)]
              for table in expected_tables]
    same(certificate['fibre_of_effect_output'], matrix, 'Wrong effect/output-to-fibre map')
    same(certificate['state_to_fibres'], [[f['id'] for f in expected_fibres if x in f['members']]
                                        for x in range(n)], 'Wrong state/fibre incidence')
    same(certificate['effect_output_incidence'], [dict(witness, fibre=f['id'])
                                                for f in expected_fibres for witness in f['witnesses']],
         'Wrong effect/output/fibre incidence')
    same(certificate['execution_incidence'], [{'effect': e, 'input': x, 'output': table[x],
                                              'fibre': matrix[e][table[x]]}
                                             for e, table in enumerate(expected_tables) for x in range(n)],
         'Execution incidence loses or adds original state witnesses')
    expected_kernels, kernel_labels = [], [None] * len(expected_tables)
    # The nonempty inverse images already checked above partition each effect's inputs.
    subsets_by_id = [tuple(f["members"]) for f in expected_fibres]
    supported_partitions = {tuple(sorted(subsets_by_id[b] for b in row if b is not None))
                            for row in matrix}
    for partition in sorted(supported_partitions):
        relation = {(a, b) for block in partition for a in block for b in block}
        members = [e for e, table in enumerate(expected_tables)
                   if all(((a, b) in relation) == (table[a] == table[b])
                          for a in range(n) for b in range(n))]
        if members:
            kid = len(expected_kernels)
            expected_kernels.append({'id': kid, 'blocks': [list(block) for block in partition],
                                     'effects': members, 'fibres': [by_members[block] for block in partition]})
            for e in members:
                kernel_labels[e] = kid
    same(certificate['kernels'], expected_kernels, 'Kernel partitions or kernel/fibre incidence are wrong')
    same(certificate['effect_to_kernel'], kernel_labels, 'Wrong effect-to-kernel map')
    return {'verified': True, 'generator_edges_checked': len(effects) * len(commands), 'effects': len(effects),
            'profiles': len(profiles), 'functional_correspondences': len(actual_maps),
            'many_valued_correspondences': len(actual_relations), 'nonempty_fibres': len(expected_fibres),
            'kernels': len(expected_kernels), 'execution_records': len(effects) * n,
            'scope': 'Complete for the declared finite construction grammar on this source.'}


def load_json(path):
    def distinct(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f'Duplicate JSON key: {key}')
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=distinct)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true', help='Check an existing certificate; never regenerate it')
    parser.add_argument('source', type=Path)
    parser.add_argument('certificate', type=Path)
    args = parser.parse_args(argv)
    try:
        require(args.source.resolve() != args.certificate.resolve(), 'Source and certificate paths must differ')
        source = load_json(args.source)
        if args.verify:
            result = verify(source, load_json(args.certificate))
            print(json.dumps(result, sort_keys=True))
        else:
            result = discover(source)
            args.certificate.parent.mkdir(parents=True, exist_ok=True)
            args.certificate.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
            print(json.dumps({'written': str(args.certificate), 'effects': len(result['effects']),
                              'profiles': len(result['profiles']), 'nonempty_fibres': len(result['inverse_fibres'])}))
        return 0
    except (OSError, ValueError, TypeError, KeyError, IndexError) as error:
        print('action views: ' + str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
