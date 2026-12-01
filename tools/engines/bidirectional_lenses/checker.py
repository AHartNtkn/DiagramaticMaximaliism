#!/usr/bin/env python3
"""Independent exact Q73 certificate checker, executable with python3 -I.

The checker imports only Python's standard library. It reconstructs finite
claims from semantic source data; mathematical and LP validators are embedded
in this file before the frozen release. No compiler output is trusted as input
to a derivation, and no sibling Python module is imported or executed.
"""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import sys


def _ck_require(condition, message):
    if not condition:
        raise ValueError(message)


def _ck_json(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False)


def _ck_hash(value):
    return hashlib.sha256(_ck_json(value).encode('utf-8')).hexdigest()


def _ck_pairs(pairs):
    result = {}
    for key, value in pairs:
        _ck_require(key not in result, 'Duplicate JSON object key: ' + key)
        result[key] = value
    return result


def _ck_load(path):
    def invalid_constant(value):
        raise ValueError('Non-finite JSON number: ' + value)
    return json.loads(Path(path).read_text(encoding='utf-8'),
                      object_pairs_hook=_ck_pairs, parse_constant=invalid_constant)


def _ck_fraction(value):
    _ck_require(type(value) in (int, str), 'A rational must be an integer or exact string')
    try:
        if type(value) is int:
            _ck_require(abs(value) <= 9007199254740991, 'Use a rational string for an unsafe integer literal')
            return Fraction(value)
        _ck_require(value.isascii(), 'Exact rational strings must use ASCII characters')
        token = value.strip(' \t\n\r\f\v')
        if re.fullmatch(r'[+-]?[0-9]+[ \t\n\r\f\v]*/[ \t\n\r\f\v]*[+-]?[0-9]+', token):
            numerator, denominator = token.split('/')
            return Fraction(int(numerator), int(denominator))
        _ck_require(re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?', token) is not None,
                    'Invalid exact rational grammar')
        return Fraction(token)
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError('Invalid rational: ' + repr(value)) from error


def _ck_semantic(value):
    """Validate the JSON semantics that Python and JavaScript can preserve."""
    if value is None or type(value) in (str, bool):
        return
    if type(value) is int:
        _ck_require(abs(value) <= 9007199254740991, 'Semantic integer exceeds exact JavaScript range')
        return
    if type(value) is list:
        for item in value:
            _ck_semantic(item)
        return
    if type(value) is dict:
        _ck_require(all(type(key) is str and key.isascii() for key in value), 'Semantic field names must be ASCII')
        for item in value.values():
            _ck_semantic(item)
        return
    raise ValueError('Semantic JSON requires safe integers or rational strings, not floating numbers')


def _ck_shape(value, required, optional=(), where='record'):
    _ck_require(type(value) is dict, where + ' must be an object')
    keys = set(value)
    _ck_require(set(required) <= keys, where + ' is missing fields: ' + repr(sorted(set(required) - keys)))
    _ck_require(keys <= set(required) | set(optional), where + ' has unexpected fields: ' + repr(sorted(keys - set(required) - set(optional))))


def _ck_same(expected, supplied, where):
    """Strict JSON equality distinguishes booleans from integers and extra keys."""
    if _ck_json(expected) == _ck_json(supplied):
        return
    if type(expected) is dict and type(supplied) is dict:
        _ck_require(set(expected) == set(supplied), where + ': missing or unexpected keys')
        for key in expected:
            _ck_same(expected[key], supplied[key], where + '.' + key)
    elif type(expected) is list and type(supplied) is list:
        _ck_require(len(expected) == len(supplied), where + ': list length differs')
        for index, (left, right) in enumerate(zip(expected, supplied)):
            _ck_same(left, right, where + '[' + str(index) + ']')
    raise ValueError(where + ': claim differs from independent derivation')


class _ck_FiniteAudit:
    """Array-based finite audit, independently implemented from the compiler."""

    def __init__(self, world):
        _ck_require(type(world) is dict and type(world.get('id')) is str,
                    'World identifier must be a string')
        self.world = world
        panes = world.get('panes')
        records = world.get('states')
        _ck_require(type(panes) is list and len(panes) > 0, 'World needs nonempty pane list')
        _ck_require(type(records) is list and len(records) > 0, 'World needs nonempty state list')
        self.panes = panes
        self.pane_count = len(panes)
        _ck_require(all(type(s) is dict and type(s.get('id')) is str and s['id'].isascii() for s in records),
                    'State identifiers must be ASCII strings')
        self.records = sorted(records, key=lambda s: s['id'])
        self.names = [s['id'] for s in self.records]
        _ck_require(len(self.names) == len(set(self.names)), 'Duplicate state identifier')
        self.number = {name: index for index, name in enumerate(self.names)}
        self.n = len(self.names)
        self.marks = []
        self.targets = []
        self.target_number = []
        for pane in panes:
            _ck_require(type(pane) is dict and type(pane.get('marks')) is list and
                        type(pane.get('targets')) is list, 'Malformed pane')
            _ck_require(type(pane.get('id')) is str and pane['id'].isascii(), 'Pane identifier must be ASCII')
            marks = pane['marks']
            _ck_require(all(type(mark) is str and mark.isascii() for mark in marks) and len(set(marks)) == len(marks),
                        'Marks must be distinct ASCII strings')
            _ck_semantic(pane['targets'])
            values = [_ck_json(value) for value in pane['targets']]
            _ck_require(len(set(values)) == len(values), 'Duplicate pane target')
            self.marks.append(list(marks))
            self.targets.append(values)
            self.target_number.append({value: i for i, value in enumerate(values)})
        self.project = []
        self.features = []
        feature_by_value = [{} for _ in panes]
        for record in self.records:
            _ck_require(type(record.get('views')) is list and len(record['views']) == self.pane_count,
                        'State view arity differs from pane count')
            _ck_require(type(record.get('features')) is list and len(record['features']) == self.pane_count,
                        'State observation arity differs from pane count')
            _ck_semantic(record['views'])
            _ck_semantic(record['features'])
            raw_metric = record.get('metric', [])
            _ck_require(type(raw_metric) is list, 'Metric coordinates must be a list')
            for coefficient in raw_metric:
                _ck_fraction(coefficient)
            view_row, feature_row = [], []
            for pane in range(self.pane_count):
                value = _ck_json(record['views'][pane])
                _ck_require(value in self.target_number[pane], 'State projects outside target set')
                observed = record['features'][pane]
                _ck_require(type(observed) is dict and set(observed) <= set(self.marks[pane]),
                            'State has unknown semantic mark')
                feature_key = _ck_json(observed)
                previous = feature_by_value[pane].setdefault(value, feature_key)
                _ck_require(previous == feature_key, 'Observation is not a function of pane value')
                view_row.append(self.target_number[pane][value])
                feature_row.append({mark: _ck_json(value) for mark, value in observed.items()})
            self.project.append(view_row)
            self.features.append(feature_row)
        self.changed = {}
        for pane in range(self.pane_count):
            for before in range(self.n):
                for after in range(self.n):
                    left, right = self.features[before][pane], self.features[after][pane]
                    changed = []
                    for mark in sorted(self.marks[pane]):
                        if (mark in left) != (mark in right) or (mark in left and left[mark] != right[mark]):
                            changed.append(mark)
                    self.changed[pane, before, after] = changed
        distance = world.get('distance', {'kind': 'discrete'})
        _ck_require(type(distance) is dict and distance.get('kind') in ('discrete', 'l1', 'hamming'),
                    'Unsupported exact distance')
        kind = distance['kind']
        coordinates = []
        if kind != 'discrete':
            for record in self.records:
                raw = record.get('metric')
                _ck_require(type(raw) is list and len(raw) > 0, 'Metric coordinates must be nonempty')
                coordinates.append(tuple(_ck_fraction(value) for value in raw))
            _ck_require(len({len(row) for row in coordinates}) == 1, 'Metric coordinate arity mismatch')
        self.distance = []
        for a in range(self.n):
            row = []
            for b in range(self.n):
                if kind == 'discrete':
                    value = Fraction(a != b)
                elif kind == 'hamming':
                    value = Fraction(sum(x != y for x, y in zip(coordinates[a], coordinates[b])))
                else:
                    value = sum((abs(x - y) for x, y in zip(coordinates[a], coordinates[b])), Fraction(0))
                _ck_require(a == b or value > 0, 'Distance does not separate distinct states')
                row.append(value)
            self.distance.append(row)
        self.edits = None
        if 'edits' in world:
            _ck_require(type(world['edits']) is list and len(world['edits']) == self.pane_count,
                        'Local edit relation arity')
            self.edits = []
            for pane, pairs in enumerate(world['edits']):
                _ck_require(type(pairs) is list, 'Local edits must be listed')
                relation = set()
                for pair in pairs:
                    _ck_require(type(pair) is list and len(pair) == 2, 'Local edit pair malformed')
                    left, right = map(_ck_json, pair)
                    _ck_require(left in self.target_number[pane] and right in self.target_number[pane],
                                'Local edit uses unknown target')
                    relation.add((self.target_number[pane][left], self.target_number[pane][right]))
                self.edits.append(relation)
        self.transitions = None
        if 'lift_transitions' in world:
            raw_relations = world['lift_transitions']
            _ck_require(type(raw_relations) is list and len(raw_relations) == self.pane_count,
                        'Admissible transition relation arity')
            self.transitions = []
            for pairs in raw_relations:
                _ck_require(type(pairs) is list, 'Admissible transitions must be listed')
                relation = set()
                for pair in pairs:
                    _ck_require(type(pair) is list and len(pair) == 2 and
                                pair[0] in self.number and pair[1] in self.number,
                                'Admissible transition uses unknown state')
                    relation.add((self.number[pair[0]], self.number[pair[1]]))
                self.transitions.append(relation)
        self.interventions = {(a, pane): set() for a in range(self.n) for pane in range(self.pane_count)}
        if 'interventions' in world:
            _ck_require(type(world['interventions']) is list, 'Interventions must be listed')
            for intervention in world['interventions']:
                _ck_shape(intervention, ('from', 'to', 'pane'), where='intervention')
                a, b, pane = intervention['from'], intervention['to'], intervention['pane']
                _ck_require(a in self.number and b in self.number and type(pane) is int and
                            0 <= pane < self.pane_count, 'Unknown intervention endpoint or pane')
                before, after = self.number[a], self.number[b]
                _ck_require(self.legal(before, pane, self.project[after][pane]) and
                            self.transition(before, after, pane), 'Intervention violates edit contract')
                self.interventions[before, pane].add(after)
        else:
            for a in range(self.n):
                for pane in range(self.pane_count):
                    self.interventions[a, pane] = {
                        b for b in range(self.n)
                        if self.project[a][pane] != self.project[b][pane] and
                        self.legal(a, pane, self.project[b][pane]) and self.transition(a, b, pane)}
        self.actions = []
        supplied_group = world.get('group')
        if not supplied_group:
            self.actions.append(('identity', tuple(range(self.n)),
                                 tuple(tuple(range(len(values))) for values in self.targets),
                                 tuple({mark: mark for mark in marks} for marks in self.marks)))
        else:
            _ck_require(type(supplied_group) is list, 'Symmetries must be a complete finite list')
            group_names = []
            for symmetry in supplied_group:
                _ck_shape(symmetry, ('id', 'stateAction', 'viewAction', 'markAction'), where='symmetry')
                name = symmetry['id']
                _ck_require(type(name) is str and name.isascii(), 'Symmetry identifier must be an ASCII string')
                group_names.append(name)
                state_action = symmetry['stateAction']
                _ck_require(type(state_action) is dict and set(state_action) == set(self.names) and
                            set(state_action.values()) == set(self.names), 'State action is not a permutation')
                state_permutation = tuple(self.number[state_action[s]] for s in self.names)
                _ck_require(type(symmetry['viewAction']) is list and
                            len(symmetry['viewAction']) == self.pane_count and
                            type(symmetry['markAction']) is list and
                            len(symmetry['markAction']) == self.pane_count, 'Symmetry pane arity')
                view_permutations, mark_permutations = [], []
                for pane in range(self.pane_count):
                    pairs = symmetry['viewAction'][pane]
                    _ck_require(type(pairs) is list and all(type(pair) is list and len(pair) == 2 for pair in pairs),
                                'Malformed view action')
                    keys = [_ck_json(pair[0]) for pair in pairs]
                    images = [_ck_json(pair[1]) for pair in pairs]
                    _ck_require(len(keys) == len(self.targets[pane]) and
                                set(keys) == set(images) == set(self.targets[pane]),
                                'View action is not a permutation')
                    mapping = dict(zip(keys, images))
                    view_permutations.append(tuple(self.target_number[pane][mapping[value]]
                                                   for value in self.targets[pane]))
                    mark_map = symmetry['markAction'][pane]
                    _ck_require(type(mark_map) is dict and set(mark_map) == set(self.marks[pane]) and
                                set(mark_map.values()) == set(self.marks[pane]),
                                'Mark action is not a permutation')
                    mark_permutations.append(mark_map)
                self.actions.append((name, state_permutation, tuple(view_permutations), tuple(mark_permutations)))
            _ck_require(len(set(group_names)) == len(group_names), 'Duplicate symmetry identifier')
        self._audit_actions()
        if 'laws' in world:
            _ck_require(type(world['laws']) is list, 'Law declarations must be a list')
            self.laws = world['laws']
        else:
            self.laws = [{'id': 'pane_grammar_' + str(i), 'kind': 'pane_grammar', 'pane': i}
                         for i in range(self.pane_count)]
            self.laws.append({'id': 'joint_coupling', 'kind': 'projection_membership',
                              'panes': list(range(self.pane_count))})
        law_names = []
        for law in self.laws:
            _ck_require(type(law) is dict and type(law.get('id')) is str and law['id'].isascii(),
                        'Law identifier must be an ASCII string')
            law_names.append(law['id'])
            if law.get('kind') == 'pane_grammar':
                _ck_shape(law, ('id', 'kind', 'pane'), ('description',), 'Grammar law')
                scope = [law['pane']]
            else:
                _ck_require(law.get('kind') == 'projection_membership', 'Unknown law predicate')
                _ck_shape(law, ('id', 'kind', 'panes'), ('description',), 'Projection law')
                scope = law['panes']
                _ck_require(type(scope) is list and scope and len(scope) == len(set(scope)),
                            'Projection law requires distinct nonempty pane indices')
            _ck_require(all(type(i) is int and 0 <= i < self.pane_count for i in scope),
                        'Law refers to an unknown pane')
        _ck_require(len(set(law_names)) == len(law_names), 'Duplicate law identifier')
        self.update_table = {}

    def legal(self, state, pane, target):
        return self.edits is None or (self.project[state][pane], target) in self.edits[pane]

    def transition(self, before, after, pane):
        return self.transitions is None or (before, after) in self.transitions[pane]

    def _action_signature(self, states, views, marks):
        return (tuple(states), tuple(tuple(row) for row in views),
                tuple(tuple(row[mark] for mark in self.marks[pane]) for pane, row in enumerate(marks)))

    def _audit_actions(self):
        signatures = set()
        for name, permutation, views, marks in self.actions:
            signatures.add(self._action_signature(permutation, views, marks))
            for a in range(self.n):
                for b in range(self.n):
                    _ck_require(self.distance[a][b] == self.distance[permutation[a]][permutation[b]],
                                'Distance is not invariant under ' + name)
                for pane in range(self.pane_count):
                    _ck_require(self.project[permutation[a]][pane] == views[pane][self.project[a][pane]],
                                'Projection is not equivariant under ' + name)
                    for b in range(self.n):
                        mapped_changes = sorted(marks[pane][mark] for mark in self.changed[pane, a, b])
                        _ck_require(mapped_changes == self.changed[pane, permutation[a], permutation[b]],
                                    'Semantic mark sensitivity is not equivariant')
            for pane in range(self.pane_count):
                if self.edits is not None:
                    _ck_require({(views[pane][a], views[pane][b]) for a, b in self.edits[pane]} == self.edits[pane],
                                'Local edit relation is not equivariant')
                if self.transitions is not None:
                    _ck_require({(permutation[a], permutation[b]) for a, b in self.transitions[pane]} == self.transitions[pane],
                                'Admissible transition relation is not equivariant')
                intervention_pairs = {(a, b) for a in range(self.n) for b in self.interventions[a, pane]}
                _ck_require({(permutation[a], permutation[b]) for a, b in intervention_pairs} == intervention_pairs,
                            'Intervention relation is not equivariant')
        identity = self._action_signature(range(self.n),
                                         [range(len(values)) for values in self.targets],
                                         [{mark: mark for mark in marks} for marks in self.marks])
        _ck_require(identity in signatures, 'Group action omits identity')
        for _, left, left_views, left_marks in self.actions:
            for _, right, right_views, right_marks in self.actions:
                states = tuple(left[right[a]] for a in range(self.n))
                views = tuple(tuple(left_views[pane][right_views[pane][target]]
                                    for target in range(len(self.targets[pane])))
                              for pane in range(self.pane_count))
                marks = tuple({mark: left_marks[pane][right_marks[pane][mark]] for mark in self.marks[pane]}
                              for pane in range(self.pane_count))
                _ck_require(self._action_signature(states, views, marks) in signatures,
                            'Action list is not closed under composition')

    def update(self, before, pane, target):
        cache_key = before, pane, target
        if cache_key in self.update_table:
            return self.update_table[cache_key]
        _ck_require(self.legal(before, pane, target), 'Internal request outside legal edit domain')
        raw_indices = [a for a in range(self.n) if self.project[a][pane] == target]
        admitted = [a for a in raw_indices if self.transition(before, a, pane)]
        stabilizer = [action for action in self.actions if action[1][before] == before and
                      action[2][pane][target] == target]
        costs = {a: self.distance[before][a] for a in admitted}
        minimum = min(costs.values()) if costs else None
        best = [a for a in admitted if costs[a] == minimum]
        fixed = [a for a in admitted if all(action[1][a] == a for action in stabilizer)]
        fixed_best = [a for a in best if a in fixed]
        selected = None
        if len(admitted) == 0:
            classification, reason = 'coupled_infeasible', 'empty_admissible_fiber'
        elif len(admitted) == 1:
            classification, reason = 'unique_sync', 'singleton_fiber'
            selected = self.names[admitted[0]]
        elif len(fixed_best) == 1:
            classification, reason = 'canonical_equivariant_lift', 'unique_fixed_minimizer'
            selected = self.names[fixed_best[0]]
        else:
            classification = 'ambiguous_multi_lift'
            reason = 'no_fixed_minimizer' if not fixed_best else 'multiple_fixed_minimizers'
        obstruction = []
        if best and not fixed_best:
            for a in best:
                mover = next(action for action in stabilizer if action[1][a] != a)
                obstruction.append({'candidate': self.names[a], 'symmetry': mover[0],
                                    'image': self.names[mover[1][a]]})
        infeasibility = None
        if not admitted:
            infeasibility = {'law': 'admissible_joint_state', 'raw_fiber_size': len(raw_indices),
                             'excluded_states': list(self.names)}
            for diagnostic in self.world.get('diagnostics', []):
                _ck_require(type(diagnostic) is dict and 'pane' in diagnostic and 'target' in diagnostic,
                            'Malformed domain diagnostic')
                if diagnostic['pane'] == pane and _ck_json(diagnostic['target']) == self.targets[pane][target]:
                    infeasibility['domain_diagnostic'] = diagnostic
                    break
        result = {
            'source': self.names[before], 'pane': pane, 'target_index': target,
            'classification': classification, 'reason': reason,
            'raw_fiber': [self.names[a] for a in raw_indices],
            'fiber': [self.names[a] for a in admitted], 'fiber_size': len(admitted),
            'minimum_distance': str(minimum) if minimum is not None else None,
            'minimizers': [self.names[a] for a in best], 'stabilizer': [action[0] for action in stabilizer],
            'fixed_fiber': [self.names[a] for a in fixed],
            'fixed_minimizers': [self.names[a] for a in fixed_best], 'selected': selected,
            'equivariant_minimum_obstructed': bool(admitted and not fixed_best),
            'equivariant_any_lift_obstructed': bool(admitted and not fixed),
            'obstruction': obstruction, 'infeasibility': infeasibility}
        self.update_table[cache_key] = result
        return result

    def dependency(self, before, pane, mark, mode):
        alternatives = []
        for after in sorted(self.interventions[before, pane]):
            support = self.changed[pane, before, after]
            if (mode == 'strict' and support == [mark]) or (mode == 'anchored' and mark in support):
                alternatives.append((after, support))
        targets, witnesses = {}, {}
        for target_pane in range(self.pane_count):
            if target_pane == pane:
                continue
            mark_witnesses = {}
            for after, support in alternatives:
                for dependent in self.changed[target_pane, before, after]:
                    if dependent not in mark_witnesses:
                        mark_witnesses[dependent] = {'from': self.names[before], 'to': self.names[after],
                                                    'source_support': support}
            targets[str(target_pane)] = sorted(mark_witnesses)
            witnesses[str(target_pane)] = mark_witnesses
        return {'source': self.names[before], 'pane': pane, 'mark': mark, 'mode': mode,
                'perturbation_count': len(alternatives), 'vacuous': not alternatives,
                'targets': targets, 'witnesses': witnesses}

    def law_certificate(self):
        ledger = []
        for law in self.laws:
            grammar = law['kind'] == 'pane_grammar'
            scope = [law['pane']] if grammar else law['panes']
            permitted_projections = {tuple(row[j] for j in scope) for row in self.project}
            pane_reports = []
            for pane in range(self.pane_count):
                violations = []
                for before in range(self.n):
                    for target in range(len(self.targets[pane])):
                        if not self.legal(before, pane, target):
                            continue
                        projected = tuple(target if j == pane else self.project[before][j] for j in scope)
                        if not grammar and projected not in permitted_projections:
                            violations.append({'source': self.names[before], 'target_index': target})
                pane_reports.append({'pane': pane, 'raw_tier': 'E' if violations else 'A',
                                     'violations': len(violations),
                                     'counterexample': violations[0] if violations else None})
            ledger.append({'id': law['id'], 'kind': law['kind'],
                           'description': law.get('description', law['id']), 'panes': pane_reports,
                           'coupled_tier': 'A' if grammar else 'E'})
        return ledger

    def certificate(self):
        updates = []
        for before in range(self.n):
            for pane in range(self.pane_count):
                for target in range(len(self.targets[pane])):
                    if self.legal(before, pane, target):
                        updates.append(self.update(before, pane, target))
        lens_results = []
        for pane in range(self.pane_count):
            target_count = len(self.targets[pane])
            selected = {}
            for before in range(self.n):
                for target in range(target_count):
                    if self.legal(before, pane, target):
                        chosen = self.update(before, pane, target)['selected']
                        selected[before, target] = self.number[chosen] if chosen is not None else None
            total = all(chosen is not None for chosen in selected.values())
            getput = all(selected.get((before, self.project[before][pane])) == before
                         for before in range(self.n))
            putget = all(chosen is None or self.project[chosen][pane] == target
                         for (_, target), chosen in selected.items())
            tested = undefined = 0
            failure = None
            for before in range(self.n):
                for first_target in range(target_count):
                    first = selected.get((before, first_target))
                    for last_target in range(target_count):
                        direct = selected.get((before, last_target))
                        sequential = selected.get((first, last_target)) if first is not None else None
                        if first is None or direct is None or sequential is None:
                            undefined += 1
                        else:
                            tested += 1
                            if sequential != direct and failure is None:
                                failure = {'source': self.names[before], 'first_target': first_target,
                                           'last_target': last_target, 'first_result': self.names[first],
                                           'sequential_result': self.names[sequential],
                                           'direct_result': self.names[direct]}
            sizes = [sum(row[pane] == target for row in self.project) for target in range(target_count)]
            unequal = None
            for a in range(target_count):
                for b in range(a + 1, target_count):
                    if sizes[a] != sizes[b] and unequal is None:
                        unequal = [a, b]
            full = self.edits is None and self.transitions is None
            exists = bool(sizes and all(size > 0 for size in sizes) and len(set(sizes)) == 1) if full else None
            lens_results.append({'pane': pane, 'total': total, 'PutGet': putget, 'GetPut': getput,
                                 'PutPut': failure is None, 'putput_checked': tested,
                                 'putput_undefined': undefined, 'putput_counterexample': failure,
                                 'fiber_sizes': sizes, 'total_set_lens_exists': exists,
                                 'unequal_fiber_witness': unequal,
                                 'scope': 'full Cartesian update domain' if full else 'partial edit domain'})
        view_tuples = {tuple(row) for row in self.project}
        ledger = []
        for pane in range(self.pane_count):
            bad, infeasible, count = [], [], 0
            for before in range(self.n):
                for target in range(len(self.targets[pane])):
                    if not self.legal(before, pane, target):
                        continue
                    count += 1
                    edited = list(self.project[before])
                    edited[pane] = target
                    counterexample = {'source': self.names[before], 'target_index': target}
                    if tuple(edited) not in view_tuples:
                        bad.append(counterexample)
                    if not self.update(before, pane, target)['fiber']:
                        infeasible.append(counterexample)
            ledger.append({'pane': pane, 'raw_coupling_tier': 'E' if bad else 'A',
                           'legal_raw_edits': count, 'raw_coupling_violations': len(bad),
                           'raw_counterexample': bad[0] if bad else None,
                           'every_target_liftable': not infeasible,
                           'infeasible_edits': len(infeasible),
                           'infeasible_counterexample': infeasible[0] if infeasible else None})
        dependencies = []
        for before in range(self.n):
            for pane in range(self.pane_count):
                for mark in sorted(self.marks[pane]):
                    for mode in ('strict', 'anchored'):
                        dependencies.append(self.dependency(before, pane, mark, mode))
        kinds = ('unique_sync', 'canonical_equivariant_lift', 'ambiguous_multi_lift', 'coupled_infeasible')
        return {'id': self.world['id'], 'source_sha256': _ck_hash(self.world), 'states': self.n,
                'classification_counts': {kind: sum(item['classification'] == kind for item in updates)
                                          for kind in kinds},
                'updates': updates, 'lenses': lens_results,
                'absorption': {'law': 'joint_view_tuple_membership', 'panes': ledger,
                               'certified_update_tier': 'E',
                               'reason': 'This implementation uses an external finite relation guard.'},
                'dependencies': dependencies, 'law_ledger': self.law_certificate()}


def verify(source, certificate):
    _ck_shape(source, ('schema',), ('worlds', 'lp_models'), 'source')
    _ck_require(source['schema'] == 'q73-source-v1', 'Unsupported source schema')
    _ck_shape(certificate, ('schema', 'source_sha256', 'worlds', 'lp_models'), where='certificate')
    _ck_require(certificate['schema'] == 'q73-certificate-v1', 'Unsupported certificate schema')
    _ck_require(certificate['source_sha256'] == _ck_hash(source), 'Source digest differs')
    worlds = source.get('worlds', [])
    models = source.get('lp_models', [])
    _ck_require(type(worlds) is list and type(models) is list, 'Source families must be lists')
    _ck_require(type(certificate['worlds']) is list and len(certificate['worlds']) == len(worlds),
                'Finite world certificate count differs')
    _ck_require(type(certificate['lp_models']) is list and len(certificate['lp_models']) == len(models),
                'LP certificate count differs')
    world_ids = [world.get('id') for world in worlds]
    _ck_require(all(type(name) is str for name in world_ids) and len(set(world_ids)) == len(world_ids),
                'World identifiers must be distinct strings')
    lp_ids = [item.get('id') for item in models]
    _ck_require(all(type(name) is str for name in lp_ids) and len(set(lp_ids)) == len(lp_ids),
                'LP identifiers must be distinct strings')
    mathematics = []
    states = updates = dependencies = 0
    for index, world in enumerate(worlds):
        audit = _ck_FiniteAudit(world)
        math_result = validate_mathematics(world)
        expected = audit.certificate()
        _ck_same(expected, certificate['worlds'][index], 'worlds[' + str(index) + ']')
        mathematics.append({'id': world['id'], **math_result})
        states += expected['states']
        updates += len(expected['updates'])
        dependencies += len(expected['dependencies'])
    lp_summaries = []
    for index, item in enumerate(models):
        _ck_shape(item, ('id', 'model'), ('dependency_indices', 'title', 'nearest_queries'), 'LP source')
        claim = certificate['lp_models'][index]
        fields = ('id', 'analysis', 'dependencies') + (('nearest',) if 'nearest_queries' in item else ())
        _ck_shape(claim, fields, where='LP certificate')
        _ck_require(claim['id'] == item['id'], 'LP identifier differs')
        for row in item['model']['A']:
            for value in row:
                _ck_fraction(value)
        for value in item['model']['b'] + item['model']['c']:
            _ck_fraction(value)
        indices = item.get('dependency_indices', [])
        _ck_require(type(indices) is list and all(type(i) is int for i in indices),
                    'LP dependency indices must be an integer list')
        result = validate_lp_certificate(item['model'], claim['analysis'], claim['dependencies'], indices)
        nearest_count = 0
        if 'nearest_queries' in item:
            queries = item['nearest_queries']
            _ck_require(type(queries) is list and type(claim['nearest']) is list and
                        len(queries) == len(claim['nearest']), 'Nearest-lift query coverage differs')
            for baseline, nearest in zip(queries, claim['nearest']):
                _ck_shape(baseline, ('x', 'y'), where='Nearest-lift reference')
                for values in baseline.values():
                    _ck_require(type(values) is list, 'Nearest-lift reference must use coordinate lists')
                    for value in values:
                        _ck_fraction(value)
                validate_lp_lift(item['model'], claim['analysis'], baseline, nearest)
                nearest_count += 1
        lp_summaries.append({'id': item['id'], 'result': result, 'nearest_queries': nearest_count})
    return {'status': 'verified', 'finite_worlds': len(worlds), 'states': states,
            'updates': updates, 'dependency_queries': dependencies,
            'mathematical_domains': mathematics, 'lp_models': len(models), 'lp_checks': lp_summaries}


def verify_manifest(path):
    manifest_path = Path(path).resolve()
    manifest = _ck_load(manifest_path)
    _ck_require(type(manifest) is dict and manifest.get('schema') == 'q73-freeze-v1',
                'Unsupported freeze manifest schema')
    declared = manifest.get('files')
    _ck_require(type(declared) is dict and len(declared) > 0, 'Manifest must list files and digests')
    root = manifest_path.parent
    checked_paths = []
    own_path = Path(__file__).resolve()
    own_listed = False
    for name, expected_hash in declared.items():
        _ck_require(type(name) is str and type(expected_hash) is str and len(expected_hash) == 64 and
                    all(c in '0123456789abcdef' for c in expected_hash), 'Malformed manifest entry')
        relative = Path(name)
        _ck_require(not relative.is_absolute() and '..' not in relative.parts, 'Unsafe manifest file path')
        absolute = (root / relative).resolve()
        _ck_require(absolute.is_relative_to(root), 'Manifest path escapes root')
        _ck_require(absolute.is_file(), 'Manifest file is absent: ' + name)
        actual_hash = hashlib.sha256(absolute.read_bytes()).hexdigest()
        _ck_require(actual_hash == expected_hash, 'Frozen source digest differs: ' + name)
        own_listed = own_listed or absolute == own_path
        checked_paths.append(name)
    _ck_require(own_listed, 'Manifest does not commit the executing checker file')
    return {'status': 'verified', 'files': len(checked_paths),
            'manifest_sha256': hashlib.sha256(manifest_path.read_bytes()).hexdigest()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('certificate')
    parser.add_argument('--manifest')
    args = parser.parse_args(argv)
    try:
        result = verify(_ck_load(args.source), _ck_load(args.certificate))
        if args.manifest:
            result['freeze_manifest'] = verify_manifest(args.manifest)
    except (ValueError, KeyError, TypeError, IndexError, OSError, StopIteration,
            ZeroDivisionError, OverflowError) as error:
        print(json.dumps({'status': 'rejected', 'reason': str(error)}, sort_keys=True), file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


"""Independent mathematical validation for known pre-freeze declarations.

This module imports no encoder or compiler. Its source may be embedded verbatim
in the isolated checker. Graph ranks use graph traversal; fundamental witnesses
use basis exchange rather than the encoder's forest paths and cuts.
"""

from itertools import combinations as _dc_combinations
from itertools import permutations as _dc_permutations
from itertools import product as _dc_product
from fractions import Fraction as _dc_Fraction
import json as _dc_json


def _dc_key(value):
    return _dc_json.dumps(value, sort_keys=True, separators=(",", ":"))


def _dc_require(condition, message):
    if not condition:
        raise ValueError("Mathematical input invalid: " + message)


def _dc_equal(actual, expected, message):
    _dc_require(_dc_key(actual) == _dc_key(expected), message)


def _dc_graph(graph):
    vertices = sorted(graph["vertices"])
    edges = sorted([list(e) for e in graph["edges"]])
    _dc_require(all(isinstance(v, str) for v in vertices) and len(set(vertices)) == len(vertices), "vertex labels")
    _dc_require(all(len(e) == 3 and isinstance(e[0], str) and e[1] in vertices and e[2] in vertices for e in edges), "edge records")
    _dc_require(len({e[0] for e in edges}) == len(edges), "edge IDs")
    return {"vertices": vertices, "edges": edges}


def _dc_parts(graph, selected=None):
    vertices = sorted(graph["vertices"])
    chosen = {e[0] for e in graph["edges"]} if selected is None else set(selected)
    _dc_require(chosen <= {e[0] for e in graph["edges"]}, "unknown rank edge")
    adjacency = {v: set() for v in vertices}
    for edge, u, v in graph["edges"]:
        if edge in chosen:
            adjacency[u].add(v)
            adjacency[v].add(u)
    unseen, result = set(vertices), []
    while unseen:
        todo, reached = [min(unseen)], set()
        while todo:
            vertex = todo.pop()
            if vertex not in reached:
                reached.add(vertex)
                todo.extend(adjacency[vertex] - reached)
        unseen -= reached
        result.append(sorted(reached))
    return sorted(result)


def _dc_rank(graph, selected=None):
    return len(graph["vertices"]) - len(_dc_parts(graph, selected))


def _dc_subsets(ground):
    ground = sorted(ground)
    return [list(xs) for k in range(len(ground) + 1) for xs in _dc_combinations(ground, k)]


def _dc_minor(base, deleted, contracted):
    base = _dc_graph(base)
    ground = {e[0] for e in base["edges"]}
    _dc_require(not set(deleted) & set(contracted) and set(deleted) | set(contracted) <= ground, "minor edge statuses")
    blocks = _dc_parts(base, contracted)
    quotient = {v: f"q{i}" for i, block in enumerate(blocks) for v in block}
    return {"vertices": [f"q{i}" for i in range(len(blocks))],
            "edges": [[e, quotient[u], quotient[v]] for e, u, v in base["edges"] if e not in set(deleted) | set(contracted)],
            "vertexParts": {f"q{i}": block for i, block in enumerate(blocks)}}


def _dc_embedding(graph, certificate):
    graph = _dc_graph(graph)
    incident = {v: [] for v in graph["vertices"]}
    mate, tail = {}, {}
    for edge, u, v in graph["edges"]:
        a, b = edge + ":0", edge + ":1"
        mate[a], mate[b] = b, a
        tail[a], tail[b] = u, v
        incident[u].append(a)
        incident[v].append(b)
    rotations = certificate["rotation"]
    _dc_require(set(rotations) == set(incident), "rotation vertices")
    successor = {}
    for vertex in incident:
        ds = rotations[vertex]
        _dc_equal(sorted(ds), sorted(incident[vertex]), "rotation dart incidence")
        for index, dart in enumerate(ds):
            successor[dart] = ds[(index + 1) % len(ds)]
    unseen, faces = set(mate), []
    while unseen:
        dart = min(unseen)
        face = []
        while dart not in face:
            _dc_require(dart in unseen, "face permutation traversal")
            unseen.remove(dart)
            face.append(dart)
            dart = successor[mate[dart]]
        _dc_require(dart == face[0], "face cycle closes")
        faces.append(face)
    faces.sort()
    parts = _dc_parts(graph)
    membership = {v: i for i, part in enumerate(parts) for v in part}
    face_parts = [membership[tail[face[0]]] for face in faces]
    for vertex in sorted(incident):
        if not incident[vertex]:
            faces.append([])
            face_parts.append(membership[vertex])
    if not graph["vertices"]:
        faces, face_parts = [[]], [-1]
    _dc_equal(certificate["faces"], faces, "face cycles")
    _dc_equal(certificate["faceComponents"], face_parts, "face connected part")
    _dc_equal(certificate["components"], parts, "graph connected parts")
    _dc_require(not graph["vertices"] or len(graph["vertices"]) - len(graph["edges"]) + len(faces) == 2 * len(parts), "nonzero rotation genus")
    _dc_require(certificate["globalFaceCount"] == (len(faces) - len(parts) + 1 if graph["vertices"] else 1), "global face count")
    return faces, face_parts


def _dc_dual(graph, certificate):
    graph = _dc_graph(graph)
    faces, face_parts = _dc_embedding(graph, certificate)
    first = {part: face_parts.index(part) for part in set(face_parts)}
    outer = set(first.values())
    face_vertex, count = {}, 1
    for i in range(len(faces)):
        if i in outer:
            face_vertex[i] = "f0"
        else:
            face_vertex[i] = f"f{count}"
            count += 1
    dart_vertex = {dart: face_vertex[i] for i, face in enumerate(faces) for dart in face}
    return {"vertices": [f"f{i}" for i in range(count)],
            "edges": [[e, dart_vertex[e + ":0"], dart_vertex[e + ":1"]] for e, _, _ in graph["edges"]]}


def _dc_fundamental(graph, forest=None):
    graph = _dc_graph(graph)
    ground = sorted(e[0] for e in graph["edges"])
    rank = _dc_rank(graph)
    if forest is None:
        forest = list(next(xs for xs in _dc_combinations(ground, rank) if _dc_rank(graph, xs) == rank))
    else:
        forest = sorted(forest)
    _dc_require(len(forest) == rank and _dc_rank(graph, forest) == rank, "spanning forest basis")
    outside = sorted(set(ground) - set(forest))
    exchange = {(t, e) for t in forest for e in outside
                if _dc_rank(graph, (set(forest) - {t}) | {e}) == rank}
    return {"forest": forest,
            "cycles": {e: sorted([e] + [t for t in forest if (t, e) in exchange]) for e in outside},
            "cuts": {t: sorted([t] + [e for e in outside if (t, e) in exchange]) for t in forest}}


def _dc_graph_features(graph, ground, deleted=(), contracted=()):
    parts = graph.get("vertexParts", {vertex: [vertex] for vertex in graph["vertices"]})
    endpoints = {e: sorted([parts[u], parts[v]]) for e, u, v in graph["edges"]}
    return {f"edge:{e}": {"endpoints": endpoints.get(e),
                            "status": "deleted" if e in deleted else "contracted" if e in contracted else "present"}
            for e in ground}


def _dc_witness_features(data, ground):
    return {**{f"cycle:{e}": data["cycles"].get(e) for e in ground},
            **{f"cut:{e}": data["cuts"].get(e) for e in ground}}


def _dc_vsub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _dc_cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _dc_segment_intersections(a, b, c, d, permitted):
    """Use exact line-intersection parameters, independently of encoder tests."""
    u, v, w = _dc_vsub(b, a), _dc_vsub(d, c), _dc_vsub(c, a)
    denominator = _dc_cross(u, v)
    if denominator:
        t, s = _dc_cross(w, v) / denominator, _dc_cross(w, u) / denominator
        if 0 <= t <= 1 and 0 <= s <= 1:
            point = (a[0] + t * u[0], a[1] + t * u[1])
            _dc_require(point in permitted, "unintended polyline intersection")
        return
    if _dc_cross(w, u):
        return
    axis = 0 if u[0] else 1
    lower = max(min(a[axis], b[axis]), min(c[axis], d[axis]))
    upper = min(max(a[axis], b[axis]), max(c[axis], d[axis]))
    if lower > upper:
        return
    _dc_require(lower == upper, "overlapping polyline segments")
    t = (lower - a[axis]) / u[axis]
    point = (a[0] + t * u[0], a[1] + t * u[1])
    _dc_require(point in permitted, "undeclared polyline contact")


def _dc_check_route_geometry(graph, vertices, routes):
    _dc_require(set(vertices) == set(graph["vertices"]) and all(len(p) == 2 for p in vertices.values()), "drawing vertex coordinates")
    _dc_require(len(set(vertices.values())) == len(vertices), "distinct drawn vertices")
    endpoints = {e: (u, v) for e, u, v in graph["edges"]}
    _dc_require(set(routes) == set(endpoints), "drawing edge set")
    for e, (u, v) in endpoints.items():
        path = routes[e]
        _dc_require(len(path) >= (4 if u == v else 2) and all(len(p) == 2 for p in path), "polyline arity")
        _dc_require(path[0] == vertices[u] and path[-1] == vertices[v], "polyline graph endpoints")
        segments = list(zip(path, path[1:]))
        _dc_require(all(a != b for a, b in segments), "zero-length route segment")
        for a, b in segments:
            direction = _dc_vsub(b, a)
            for vertex, point in vertices.items():
                if vertex in (u, v):
                    continue
                delta = _dc_vsub(point, a)
                if _dc_cross(direction, delta) == 0:
                    axis = 0 if direction[0] else 1
                    parameter = delta[axis] / direction[axis]
                    _dc_require(not 0 <= parameter <= 1, "edge passes through an unrelated vertex")
        for i, (a, b) in enumerate(segments):
            for j in range(i + 1, len(segments)):
                allowed = {b} if j == i + 1 else {vertices[u]} if u == v and i == 0 and j == len(segments) - 1 else set()
                _dc_segment_intersections(a, b, *segments[j], allowed)
    for e, f in _dc_combinations(sorted(routes), 2):
        allowed = {vertices[v] for v in set(endpoints[e]) & set(endpoints[f])}
        for a, b in zip(routes[e], routes[e][1:]):
            for c, d in zip(routes[f], routes[f][1:]):
                _dc_segment_intersections(a, b, c, d, allowed)


def _dc_plane_scene(graph, scene, marks):
    graph = _dc_graph(graph)
    geometry = scene["geometry"]
    vertices = {v: tuple(_dc_Fraction(x) for x in p) for v, p in geometry["vertices"].items()}
    routes = {e: [tuple(_dc_Fraction(x) for x in p) for p in path] for e, path in geometry["edges"].items()}
    _dc_check_route_geometry(graph, vertices, routes)
    scale = _dc_Fraction(scene["projection"]["scale"])
    offset = tuple(_dc_Fraction(x) for x in scene["projection"]["offset"])
    _dc_require(scale > 0 and len(offset) == 2, "positive rational scene projection")

    def projected(point):
        return tuple(_dc_Fraction(str(round(float(scale * x + d), 5))) for x, d in zip(point, offset))

    nodes = scene["nodes"]
    _dc_require(all(node["tag"] in ("polyline", "circle", "text", "rect") for node in nodes), "graph scene primitive whitelist")
    _dc_require(all("mark" not in node or node["mark"] in marks for node in nodes), "scene uses local declared marks")
    polylines = [node for node in nodes if node["tag"] == "polyline"]
    _dc_require(len(polylines) == len(routes) and {node.get("mark") for node in polylines} == {"edge:" + e for e in routes}, "one marked SVG polyline per graph edge")
    rendered_routes = {}
    for node in polylines:
        edge = node["mark"][5:]
        actual = [tuple(_dc_Fraction(x) for x in point.split(",")) for point in node["attrs"]["points"].split()]
        _dc_require(actual == [projected(p) for p in routes[edge]], "SVG polyline agrees with checked rational route")
        _dc_require(all(0 <= p[0] <= scene["width"] and 0 <= p[1] <= scene["height"] for p in actual), "SVG route bounds")
        rendered_routes[edge] = actual
    circles = [node for node in nodes if node["tag"] == "circle"]
    _dc_require(len(circles) == len(vertices) and {node.get("vertex") for node in circles} == set(vertices), "one SVG circle per vertex")
    rendered_vertices = {}
    for node in circles:
        attrs = node["attrs"]
        point = (_dc_Fraction(str(attrs["cx"])), _dc_Fraction(str(attrs["cy"])))
        _dc_require(point == projected(vertices[node["vertex"]]) and _dc_Fraction(str(attrs["r"])) > 0, "SVG vertex circle agrees with geometry")
        rendered_vertices[node["vertex"]] = point
    _dc_check_route_geometry(graph, rendered_vertices, rendered_routes)
    labels = [node for node in nodes if node["tag"] == "text" and "vertex" in node]
    _dc_require(len(labels) == len(vertices) and {node["vertex"] for node in labels} == set(vertices), "one SVG vertex label")
    _dc_require(all(node["text"] == node["vertex"] for node in labels), "SVG vertex label identity")


def _dc_cycle_cut_scene(data, scene, marks):
    rows = [("cycle:" + e, "C(" + e + ")", values) for e, values in sorted(data["cycles"].items())]
    rows += [("cut:" + e, "D(" + e + ")", values) for e, values in sorted(data["cuts"].items())]
    ground = sorted(m[6:] for m in marks if m.startswith("cycle:"))
    observations = {mark: set(values) for mark, _, values in rows}
    nodes = scene["nodes"]
    _dc_require(all(node["tag"] in ("rect", "text", "circle") for node in nodes), "cycle/cut scene primitives")
    _dc_require(all("mark" not in node or node["mark"] in marks for node in nodes), "cycle/cut local marks")
    circles = [node for node in nodes if node["tag"] == "circle"]
    required = {(mark, edge) for mark in observations for edge in ground}
    _dc_require(len(circles) == len(required) and {(node.get("mark"), node.get("edge")) for node in circles} == required, "complete SVG cycle/cut incidence matrix")
    for node in circles:
        member = node["edge"] in observations[node["mark"]]
        _dc_require(node["attrs"]["fill"] == ("#1d4ed8" if member else "#cbd5e1"), "SVG witness incidence color")
        _dc_require(_dc_Fraction(str(node["attrs"]["r"])) == (_dc_Fraction(7, 2) if member else _dc_Fraction(3, 2)), "SVG witness incidence radius")
    texts = [node for node in nodes if node["tag"] == "text" and "mark" in node]
    _dc_require({(node["mark"], node["text"]) for node in texts} == {(mark, label) for mark, label, _ in rows}, "SVG cycle/cut row labels")


def _dc_graph_scenes(world, missing=()):
    missing = set(missing)
    for pane_index, pane in enumerate(world["panes"]):
        _dc_require(len(pane["scenes"]) == len(pane["targets"]), "one scene slot per declared target")
        for target, scene in zip(pane["targets"], pane["scenes"]):
            if (pane_index, _dc_key(target)) in missing:
                _dc_require(scene is None, "nonplanar target has no plane scene")
            elif pane_index < 2:
                _dc_require(isinstance(scene, dict), "feasible graph target has a scene")
                _dc_plane_scene(target, scene, pane["marks"])
            else:
                _dc_cycle_cut_scene(target, scene, pane["marks"])


def _dc_nonplanarity(graph, witness):
    graph = _dc_graph(graph)
    kind = witness["kind"]
    _dc_require(kind in ("K5", "K33"), "forbidden minor kind")
    branches, trees = witness["branchSets"], witness["branchTrees"]
    _dc_require(len(branches) == (5 if kind == "K5" else 6) and len(trees) == len(branches), "minor branch count")
    flattened = [v for branch in branches for v in branch]
    _dc_require(all(branches) and len(set(flattened)) == len(flattened) and set(flattened) <= set(graph["vertices"]), "disjoint nonempty branches")
    edges = {e: (u, v) for e, u, v in graph["edges"]}
    for branch, tree in zip(branches, trees):
        _dc_require(len(set(tree)) == len(tree) == len(branch) - 1 and all(e in edges for e in tree), "branch tree edge count")
        _dc_require(all(set(edges[e]) <= set(branch) for e in tree), "branch tree incidence")
        branch_graph = {"vertices": branch, "edges": [[e, *edges[e]] for e in tree]}
        _dc_require(len(_dc_parts(branch_graph)) == 1, "connected minor branch")
    required = set(_dc_combinations(range(5), 2)) if kind == "K5" else set(_dc_product(range(3), range(3, 6)))
    connections = witness["connectingEdges"]
    _dc_require(len(connections) == len(required) and {(a, b) for a, b, e in connections} == required, "forbidden minor adjacency")
    _dc_require(len({e for a, b, e in connections}) == len(connections), "distinct connecting edges")
    for a, b, e in connections:
        _dc_require(e in edges, "connecting edge exists")
        u, v = edges[e]
        _dc_require((u in branches[a] and v in branches[b]) or (v in branches[a] and u in branches[b]), "connecting edge incidence")


def _dc_permutation(world, n):
    _dc_require(n in (3, 4), "permutation order")
    expected = set(_dc_permutations(range(n)))
    seen = set()
    for state in world["states"]:
        matrix, wiring, cycle_view = state["views"]
        p = tuple(wiring["permutation"])
        _dc_require(p in expected and p not in seen, "permutation enumeration")
        seen.add(p)
        _dc_equal(matrix, {"matrix": [[int(p[i] == j) for j in range(n)] for i in range(n)]}, "permutation matrix")
        cycles, used = [], set()
        for start in range(n):
            if start in used:
                continue
            cycle, current = [start], p[start]
            while current != start:
                _dc_require(current not in used and current not in cycle, "cycle traversal")
                cycle.append(current)
                current = p[current]
            used.update(cycle)
            cycles.append(cycle)
        _dc_equal(cycle_view, {"cycles": cycles}, "full cycles include fixed points")
        observations = [{f"cell:{i}:{j}": int(p[i] == j) for i in range(n) for j in range(n)},
                        {f"wire:{i}": p[i] for i in range(n)}, {f"arc:{i}": p[i] for i in range(n)}]
        _dc_equal(state["features"], observations, "permutation mark observations")
    _dc_require(seen == expected, "complete symmetric group")


def _dc_evaluate(word, n):
    values = list(range(n))
    for j in word:
        _dc_require(type(j) is int and 1 <= j < n, "swap generator")
        values[j - 1:j + 1] = values[j - 1:j + 1][::-1]
    return tuple(values)


def _dc_histories(world, n):
    _dc_require(n in (3, 4), "history order")
    length_bound = n * (n - 1) // 2
    expected = set()
    for length in range(length_bound + 1):
        for word in _dc_product(range(1, n), repeat=length):
            p = _dc_evaluate(word, n)
            inversions = sum(p[i] > p[j] for i in range(n) for j in range(i + 1, n))
            if inversions == length:
                expected.add(word)
    seen = set()
    for state in world["states"]:
        history, endpoint = state["views"]
        word = tuple(history["word"])
        _dc_require(word in expected and word not in seen and history["n"] == n, "reduced history enumeration")
        seen.add(word)
        p = _dc_evaluate(word, n)
        _dc_equal(endpoint, {"permutation": list(p)}, "evaluated reduced word")
        observations = [{f"step:{i}": word[i] if i < len(word) else None for i in range(length_bound)},
                        {f"wire:{i}": p[i] for i in range(n)}]
        _dc_equal(state["features"], observations, "history/endpoint mark observations")
    _dc_require(seen == expected, "complete reduced-word domain")
    by_word = {tuple(s["views"][0]["word"]): s["id"] for s in world["states"]}
    reversal = next((g for g in world["group"] if g["id"] == "diagram_reversal"), None)
    _dc_require(reversal is not None, "diagram automorphism is declared")
    _dc_equal(reversal["stateAction"], {sid: by_word[tuple(n - j for j in word)] for word, sid in by_word.items()}, "diagram automorphism on words")


def _dc_graph_minors(world, math):
    base = _dc_graph(math["baseGraph"])
    dual_base = _dc_dual(base, math["embedding"])
    _dc_equal(math["baseDual"], dual_base, "base geometric dual")
    ground = sorted(e[0] for e in base["edges"])
    expected_statuses = {((), ())} | {((e,), ()) for e in ground} | {((), (e,)) for e in ground}
    seen_statuses = set()
    state_ids = {s["id"] for s in world["states"]}
    _dc_require(state_ids == set(math["minorOperations"]), "minor evidence states")
    for state in world["states"]:
        evidence = math["minorOperations"][state["id"]]
        deleted, contracted = evidence["deleted"], evidence["contracted"]
        status = (tuple(sorted(deleted)), tuple(sorted(contracted)))
        _dc_require(status in expected_statuses and status not in seen_statuses, "one-edge minor enumeration")
        seen_statuses.add(status)
        primal = _dc_minor(base, deleted, contracted)
        dual = _dc_minor(dual_base, contracted, deleted)
        primal["minor"] = {"deleted": deleted, "contracted": contracted}
        dual["minor"] = {"deleted": contracted, "contracted": deleted}
        _dc_equal(state["views"][0], primal, "primal deletion/contraction")
        _dc_equal(state["views"][1], dual, "dual contraction/deletion")
        _dc_embedding(primal, evidence["primalEmbedding"])
        active = {e[0] for e in primal["edges"]}
        rank_primal, rank_dual = [], []
        for subset in _dc_subsets(active):
            rp, rd = _dc_rank(primal, subset), _dc_rank(dual, subset)
            rank_primal.append([subset, rp])
            rank_dual.append([subset, rd])
            _dc_require(rd == len(subset) + _dc_rank(primal, active - set(subset)) - _dc_rank(primal), "cycle-matroid dual rank identity")
        _dc_equal(evidence["primalRanks"], rank_primal, "primal rank table")
        _dc_equal(evidence["dualRanks"], rank_dual, "dual rank table")
        data = _dc_fundamental(primal)
        data["minor"] = {"deleted": deleted, "contracted": contracted}
        dual_data = _dc_fundamental(dual, active - set(data["forest"]))
        _dc_equal(state["views"][2], data, "fundamental primal cycle/cut pane")
        _dc_equal(evidence["dualForest"], dual_data, "complementary dual forest")
        _dc_equal(data["cycles"], dual_data["cuts"], "primal cycles equal dual cuts")
        _dc_equal(data["cuts"], dual_data["cycles"], "primal cuts equal dual cycles")
        _dc_equal(state["features"], [_dc_graph_features(primal, ground, deleted, contracted),
                                      _dc_graph_features(dual, ground, contracted, deleted),
                                      _dc_witness_features(data, ground)], "graph/witness mark observations")
    _dc_require(seen_statuses == expected_statuses, "complete one-edge minor domain")
    _dc_graph_scenes(world)


def _dc_boundary(world, math):
    base, ambient = _dc_graph(math["baseGraph"]), _dc_graph(math["ambientGraph"])
    dual = _dc_dual(base, math["embedding"])
    _dc_nonplanarity(ambient, math["witness"])
    _dc_equal(base["vertices"], ambient["vertices"], "boundary vertex set")
    base_edges, ambient_edges = {tuple(e) for e in base["edges"]}, {tuple(e) for e in ambient["edges"]}
    _dc_require(base_edges < ambient_edges and len(ambient_edges - base_edges) == 1, "one forbidden edge added")
    _dc_require(len(world["states"]) == 1, "boundary coupled domain")
    state = world["states"][0]
    data = _dc_fundamental(base)
    _dc_equal(_dc_graph(state["views"][0]), base, "boundary primal graph")
    _dc_equal(state["views"][1], dual, "boundary geometric dual")
    _dc_equal(state["views"][2], data, "boundary fundamental witnesses")
    missing = next(iter(ambient_edges - base_edges))[0]
    ground = sorted(e[0] for e in ambient["edges"])
    _dc_equal(state["features"], [_dc_graph_features(base, ground, [missing]),
                                  _dc_graph_features(dual, ground, [missing]),
                                  _dc_witness_features(data, ground)], "boundary mark observations")
    _dc_require(len(world["panes"][0]["targets"]) == 2, "boundary ambient targets")
    _dc_require({_dc_key(_dc_graph(v)) for v in world["panes"][0]["targets"]} == {_dc_key(base), _dc_key(ambient)}, "boundary target graphs")
    diagnostics = [d for d in world.get("diagnostics", []) if d["pane"] == 0 and _dc_graph(d["target"]) == ambient]
    _dc_require(len(diagnostics) == 1 and diagnostics[0]["law"] == "planarity_for_geometric_dual", "named planarity diagnostic")
    _dc_nonplanarity(ambient, diagnostics[0]["witness"])
    _dc_graph_scenes(world, [(0, _dc_key(diagnostics[0]["target"]))])


def _dc_law_bindings(world, kind):
    """Bind reserved law names to predicates, independently of encoder metadata."""
    if kind == "permutation":
        expected = {
            "bijective_matching": {"kind": "pane_grammar", "pane": 0},
            "endpoint_bijection": {"kind": "pane_grammar", "pane": 1},
            "full_labeled_cycles": {"kind": "pane_grammar", "pane": 2},
            "matrix_wire_consistency": {"kind": "projection_membership", "panes": [0, 1]},
            "wire_cycle_consistency": {"kind": "projection_membership", "panes": [1, 2]},
        }
    elif kind == "reduced_words":
        expected = {
            "reduced_word_grammar": {"kind": "pane_grammar", "pane": 0},
            "endpoint_bijection": {"kind": "pane_grammar", "pane": 1},
            "word_evaluation_consistency": {"kind": "projection_membership", "panes": [0, 1]},
        }
    else:
        expected = {
            "abstract_graph_grammar": {"kind": "pane_grammar", "pane": 0},
            "dual_graph_grammar": {"kind": "pane_grammar", "pane": 1},
            "forest_witness_grammar": {"kind": "pane_grammar", "pane": 2},
            "dual_cycle_matroid_consistency": {"kind": "projection_membership", "panes": [0, 1]},
            "fundamental_witness_consistency": {"kind": "projection_membership", "panes": [0, 2]},
        }
        if kind == "plane_graph_minors":
            expected.update({
                "declared_finite_minor_family_primal": {"kind": "projection_membership", "panes": [0]},
                "declared_finite_minor_family_dual": {"kind": "projection_membership", "panes": [1]},
            })
        elif kind == "planarity_boundary":
            expected["planarity_for_geometric_dual"] = {"kind": "projection_membership", "panes": [0]}
        else:
            raise ValueError("No reserved law bindings for unknown mathematical domain")
    declarations = world["laws"]
    _dc_require(len(declarations) == len(expected) and {law["id"] for law in declarations} == set(expected),
                "complete distinct reserved law IDs for known domain")
    for law in declarations:
        binding = {field: law[field] for field in ("kind", "pane", "panes") if field in law}
        _dc_equal(binding, expected[law["id"]], "reserved law predicate binding: " + law["id"])


def validate_mathematics(world):
    """Reject false known-domain evidence; do not claim proofs for unseen domains."""
    math = world.get("mathematics", {})
    kind = math.get("kind")
    if kind not in ("permutation", "reduced_words", "plane_graph_minors", "planarity_boundary"):
        return {"kind": kind, "verified": False, "scope": "declared-relation-only"}
    try:
        _dc_law_bindings(world, kind)
        if kind == "permutation":
            _dc_permutation(world, math["n"])
        elif kind == "reduced_words":
            _dc_histories(world, math["n"])
        elif kind == "plane_graph_minors":
            _dc_graph_minors(world, math)
        else:
            _dc_boundary(world, math)
        for index, pane in enumerate(world["panes"]):
            expected = {_dc_key(s["views"][index]) for s in world["states"]}
            if kind == "planarity_boundary" and index == 0:
                expected.add(_dc_key(math["ambientGraph"]))
            actual = {_dc_key(v) for v in pane["targets"]}
            _dc_require(actual == expected, "exact known-domain native target grammar")
        return {"kind": kind, "verified": True, "scope": "independently-recomputed-mathematics"}
    except (KeyError, TypeError, IndexError, StopIteration, ZeroDivisionError) as error:
        raise ValueError("Malformed mathematical input: " + str(error)) from error


"""Standalone arithmetic validation of Q73 LP certificates; no producer imports.

Dual generators are derived independently by generic Gaussian elimination.
"""
from fractions import Fraction
from itertools import combinations
import re


class LPValidationError(ValueError):
    pass


def _lpv_require(condition, message):
    if not condition:
        raise LPValidationError(message)


def _lpv_q(value):
    if isinstance(value, Fraction):
        return value
    _lpv_require(type(value) is int or isinstance(value, str), "Rational input must be integer or string")
    if type(value) is int:
        _lpv_require(abs(value) <= 9007199254740991, "Numeric literals must be safe integers; use a rational string")
        return Fraction(value)
    _lpv_require(value.isascii(), "Rational input strings must be ASCII")
    text = value.strip(" \t\n\r\f\v")
    try:
        if re.fullmatch(r"[+-]?[0-9]+[ \t\n\r\f\v]*/[ \t\n\r\f\v]*[+-]?[0-9]+", text):
            numerator, denominator = text.split("/")
            return Fraction(int(numerator), int(denominator))
        _lpv_require(re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", text) is not None, "Invalid rational parameter syntax")
        return Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise LPValidationError("Invalid rational parameter") from exc


def _lpv_vector(value):
    return tuple(map(_lpv_q, value))


def _lpv_dot(a, b):
    _lpv_require(len(a) == len(b), "Dot-product dimension mismatch")
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def _lpv_unique_solution(rows, rhs, variables):
    matrix = [list(a) + [b] for a, b in zip(rows, rhs)]
    pivots, next_row = [], 0
    for j in range(variables):
        pivot = next((i for i in range(next_row, len(matrix)) if matrix[i][j]), None)
        if pivot is None:
            continue
        matrix[pivot], matrix[next_row] = matrix[next_row], matrix[pivot]
        scale = matrix[next_row][j]
        matrix[next_row] = [v / scale for v in matrix[next_row]]
        for i in range(len(matrix)):
            if i != next_row:
                scale = matrix[i][j]
                matrix[i] = [x - scale * y for x, y in zip(matrix[i], matrix[next_row])]
        pivots.append(j)
        next_row += 1
    if any(not any(row[:-1]) and row[-1] for row in matrix) or len(pivots) != variables:
        return None
    solution = [Fraction(0)] * variables
    for i, j in enumerate(pivots):
        solution[j] = matrix[i][-1]
    return tuple(solution)


def _lpv_rank(rows):
    if not rows:
        return 0
    matrix, pivot_row = [list(a) for a in rows], 0
    for column in range(len(matrix[0])):
        row = next((i for i in range(pivot_row, len(matrix)) if matrix[i][column]), None)
        if row is None:
            continue
        matrix[row], matrix[pivot_row] = matrix[pivot_row], matrix[row]
        for i in range(pivot_row + 1, len(matrix)):
            scale = matrix[i][column] / matrix[pivot_row][column]
            matrix[i] = [a - scale * b for a, b in zip(matrix[i], matrix[pivot_row])]
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    return pivot_row


def _lpv_dual_generators(A, c):
    m, vertices, rays = len(A), set(), set()
    for count in range(3):
        for support in combinations(range(m), count):
            rows = [[A[j][k] for j in support] for k in range(2)]
            weights = _lpv_unique_solution(rows, c, count)
            if weights is not None and all(w >= 0 for w in weights):
                vector = [Fraction(0)] * m
                for j, w in zip(support, weights):
                    vector[j] = w
                vertices.add(tuple(vector))
    for count in range(1, 4):
        for support in combinations(range(m), count):
            rows = [[A[j][k] for j in support] for k in range(2)] + [[Fraction(1)] * count]
            weights = _lpv_unique_solution(rows, [Fraction(0), Fraction(0), Fraction(1)], count)
            if weights is not None and all(w > 0 for w in weights):
                vector = [Fraction(0)] * m
                for j, w in zip(support, weights):
                    vector[j] = w
                rays.add(tuple(vector))
    return sorted(vertices), sorted(rays)


def _lpv_cone_member(generators, target):
    if not any(target):
        return True
    for count in (1, 2):
        for support in combinations(range(len(generators)), count):
            coefficients = _lpv_unique_solution([[generators[j][k] for j in support] for k in range(2)], target, count)
            if coefficients is not None and all(t >= 0 for t in coefficients):
                return True
    return False


def _lpv_primal_point(A, b, x):
    x = _lpv_vector(x)
    _lpv_require(len(x) == 2 and all(_lpv_dot(a, x) <= z for a, z in zip(A, b)), "Invalid primal feasible point")
    return x


def _lpv_dual_point(A, c, y):
    y = _lpv_vector(y)
    _lpv_require(len(y) == len(A) and all(v >= 0 for v in y), "Invalid nonnegative dual point")
    _lpv_require(tuple(sum((a[k] * v for a, v in zip(A, y)), Fraction(0)) for k in range(2)) == tuple(c), "Dual equations fail")
    return y


def _lpv_pair(A, b, c, x, y):
    x, y = _lpv_primal_point(A, b, x), _lpv_dual_point(A, c, y)
    _lpv_require(_lpv_dot(c, x) == _lpv_dot(b, y), "Duality gap is nonzero")
    return x, y


def _lpv_polyhedron(A, b, face):
    _lpv_require([_lpv_vector(a) for a in face["A"]] == list(A) and _lpv_vector(face["b"]) == tuple(b), "Wrong polyhedron inequalities")
    anchor = _lpv_primal_point(A, b, face["anchor"])
    generators = [_lpv_primal_point(A, b, x) for x in face["generators"]]
    _lpv_require(bool(generators), "Missing polyhedron generator points")
    rays = [_lpv_vector(v) for v in face["rays"]]
    _lpv_require(all(len(v) == 2 and any(v) and all(_lpv_dot(a, v) <= 0 for a in A) for v in rays), "Invalid primal recession ray")
    vertices = set()
    for i, j in combinations(range(len(A)), 2):
        x = _lpv_unique_solution([A[i], A[j]], [b[i], b[j]], 2)
        if x is not None and all(_lpv_dot(a, x) <= z for a, z in zip(A, b)):
            vertices.add(x)
    _lpv_require([_lpv_vector(x) for x in face["vertices"]] == sorted(vertices), "Incomplete or spurious primal vertex list")
    rank = _lpv_rank(A)
    if rank == 2:
        _lpv_require(bool(vertices), "Nonempty pointed polyhedron must have a vertex")
        _lpv_require(vertices <= set(generators), "Missing extreme-point generator")
        for a in A:
            if any(a):
                for direction in ((-a[1], a[0]), (a[1], -a[0])):
                    if all(_lpv_dot(row, direction) <= 0 for row in A):
                        _lpv_require(_lpv_cone_member(rays, direction), "Missing extreme recession direction")
    elif rank == 1:
        normal = next(a for a in A if any(a))
        coordinate = next(j for j in range(2) if normal[j])
        lower, upper = [], []
        for a, bound in zip(A, b):
            ratio = a[coordinate] / normal[coordinate]
            if ratio > 0:
                upper.append(bound / ratio)
            elif ratio < 0:
                lower.append(bound / ratio)
        tangent = (-normal[1], normal[0])
        _lpv_require(_lpv_cone_member(rays, tangent) and _lpv_cone_member(rays, tuple(-v for v in tangent)), "Missing lineality direction")
        projections = [_lpv_dot(normal, x) for x in generators]
        if lower:
            _lpv_require(min(projections) == max(lower), "Missing lower quotient endpoint")
        else:
            _lpv_require(any(_lpv_dot(normal, v) < 0 for v in rays), "Missing lower unbounded quotient direction")
        if upper:
            _lpv_require(max(projections) == min(upper), "Missing upper quotient endpoint")
        else:
            _lpv_require(any(_lpv_dot(normal, v) > 0 for v in rays), "Missing upper unbounded quotient direction")
    else:
        for direction in ((Fraction(1), Fraction(0)), (Fraction(-1), Fraction(0)), (Fraction(0), Fraction(1)), (Fraction(0), Fraction(-1))):
            _lpv_require(_lpv_cone_member(rays, direction), "Full-plane recession cone is incomplete")
    dimension = _lpv_rank([tuple(v[k] - anchor[k] for k in range(2)) for v in generators] + rays)
    _lpv_require(face["dimension"] == dimension and face["bounded"] == (not rays), "Wrong face dimension or boundedness")
    _lpv_require(face["generator_semantics"] == "conv(generators)+cone(rays)", "Wrong primal generator semantics")
    return dimension


def _lpv_verify_result(model, result):
    """Verify statuses, complete real solution faces, and certificates directly."""
    A, b, c = [_lpv_vector(a) for a in model["A"]], _lpv_vector(model["b"]), _lpv_vector(model["c"])
    _lpv_require(result["model"] == {"A": [[str(x) for x in a] for a in A], "b": list(map(str, b)), "c": list(map(str, c))}, "Model changed")
    p, d, coupling = result["primal"], result["dual"], result["coupling"]
    dv, dr = _lpv_dual_generators(A, c)
    _lpv_require([_lpv_vector(v) for v in d["vertices"]] == dv, "Dual vertex enumeration is incomplete")
    _lpv_require([_lpv_vector(v) for v in d["rays"]] == dr, "Dual recession enumeration is incomplete")
    _lpv_require(p["status"] in ("optimal", "infeasible", "unbounded") and d["status"] in ("optimal", "infeasible", "unbounded"), "Unknown LP status")
    if p["status"] == "infeasible":
        y = _lpv_dual_point(A, (Fraction(0), Fraction(0)), p["farkas"])
        _lpv_require(_lpv_dot(b, y) < 0, "Farkas scalar is not negative")
    else:
        _lpv_primal_point(A, b, p["feasible_point"])
        _lpv_polyhedron(A, b, p["feasible_region"])
    if d["status"] == "infeasible":
        direction = _lpv_vector(d["infeasibility_witness"])
        _lpv_require(len(direction) == 2 and all(_lpv_dot(a, direction) <= 0 for a in A) and _lpv_dot(c, direction) > 0, "Invalid dual separating witness")
        _lpv_require(not dv, "Feasible dual mislabeled infeasible")
    else:
        _lpv_dual_point(A, c, d["feasible_point"])
    if p["status"] == "unbounded":
        direction = _lpv_vector(p["improving_ray"])
        _lpv_require(len(direction) == 2 and all(_lpv_dot(a, direction) <= 0 for a in A) and _lpv_dot(c, direction) > 0, "Invalid primal improving ray")
        _lpv_require(d["status"] == "infeasible", "Unbounded primal requires infeasible dual")
    if d["status"] == "unbounded":
        ray = _lpv_dual_point(A, (Fraction(0), Fraction(0)), d["improving_ray"])
        _lpv_require(_lpv_dot(b, ray) < 0 and p["status"] == "infeasible", "Invalid dual improving ray")
    if p["status"] != "optimal":
        _lpv_require(d["status"] != "optimal" and coupling["status"] == "infeasible" and coupling["fiber_cardinality"] == "zero" and coupling["classification"] == "coupled_infeasible", "Invalid empty optimal-pair fiber")
        return True
    _lpv_require(d["status"] == "optimal", "One-sided optimal status")
    x, y = _lpv_pair(A, b, c, p["optimal_point"], d["optimal_point"])
    value = _lpv_dot(c, x)
    _lpv_require(_lpv_q(p["value"]) == value == _lpv_q(d["value"]), "Incorrect optimal value")
    pdim = _lpv_polyhedron(A + [c, tuple(-v for v in c)], b + (value, -value), p["optimal_face"])
    expected_vertices = [v for v in dv if _lpv_dot(b, v) == value]
    expected_rays = [v for v in dr if not _lpv_dot(b, v)]
    df = d["optimal_face"]
    _lpv_require([_lpv_vector(v) for v in df["vertices"]] == expected_vertices and [_lpv_vector(v) for v in df["rays"]] == expected_rays, "Incomplete dual optimal face")
    anchor = _lpv_dual_point(A, c, df["anchor"])
    _lpv_require(_lpv_dot(b, anchor) == value, "Dual optimal-face anchor is suboptimal")
    ddim = _lpv_rank([tuple(a - v for a, v in zip(z, anchor)) for z in expected_vertices] + expected_rays)
    _lpv_require(df["dimension"] == ddim and df["bounded"] == (not expected_rays), "Wrong dual optimal-face dimension")
    dimension = pdim + ddim
    _lpv_require(coupling["status"] == "feasible" and coupling["fiber_dimension"] == dimension and coupling["fiber_cardinality"] == ("one" if dimension == 0 else "continuum") and coupling["classification"] == ("unique_sync" if dimension == 0 else "ambiguous_multi_lift"), "Incorrect optimal-pair cardinality")
    _lpv_require(len(result["complementary_slackness"]) == len(A), "Missing complementary-slackness rows")
    for i, row in enumerate(result["complementary_slackness"]):
        slack = b[i] - _lpv_dot(A[i], x)
        _lpv_require(row == {"index": i, "slack": str(slack), "dual": str(y[i]), "active": slack == 0, "positive": y[i] > 0, "product": "0"}, "Incorrect complementary-slackness predicate")
    return True


def _lpv_strict_certificate(rows, bounds, strict, certificate):
    weights = _lpv_vector(certificate["multipliers"])
    _lpv_require(len(weights) == len(rows) and all(w >= 0 for w in weights), "Invalid Farkas multiplier vector")
    for j in range(3):
        _lpv_require(sum((w * a[j] for w, a in zip(weights, rows)), Fraction(0)) == 0, "Farkas linear combination is not zero")
    rhs = _lpv_dot(weights, bounds)
    has_strict = any(w > 0 and s for w, s in zip(weights, strict))
    _lpv_require(rhs < 0 or (rhs == 0 and has_strict), "Strict Farkas alternative does not contradict feasibility")
    _lpv_require(_lpv_q(certificate["rhs"]) == rhs and certificate["strict"] == has_strict, "Incorrect derived Farkas bound")


def _lpv_in_cell(t, cell):
    lower = None if cell["lower"] is None else _lpv_q(cell["lower"])
    upper = None if cell["upper"] is None else _lpv_q(cell["upper"])
    if cell["kind"] == "point":
        return t == lower == upper
    return (lower is None or lower < t) and (upper is None or t < upper)


def _lpv_verify_dependencies(model, index, certificate):
    """Verify full parameter partition and both directions of exact provenance.

    Every positive dependency needs an actual changed optimal pair. Every absent
    primal mark needs strict Farkas certificates for all variation alternatives;
    absent dual marks follow from independently reconstructed vertex/ray ranges.
    """
    A, b, c = [_lpv_vector(a) for a in model["A"]], _lpv_vector(model["b"]), _lpv_vector(model["c"])
    _lpv_require(certificate["scope"] == "all_rational_fixed_complement_optimal_pairs", "Wrong dependency scope")
    _lpv_require(certificate["source"] == {"parameter": "b", "index": index, "baseline": str(b[index])}, "Wrong dependency source")
    vertices, rays = _lpv_dual_generators(A, c)
    _lpv_require([_lpv_vector(v) for v in certificate["dual_vertices"]] == vertices and [_lpv_vector(v) for v in certificate["dual_rays"]] == rays, "Parametric generator enumeration incomplete")
    vertex_costs = [(_lpv_dot(b, v) - b[index] * v[index], v[index]) for v in vertices]
    ray_costs = [(_lpv_dot(b, v) - b[index] * v[index], v[index]) for v in rays]
    for key, costs in (("vertex_costs", vertex_costs), ("ray_costs", ray_costs)):
        _lpv_require(certificate[key] == [{"constant": str(a), "slope": str(d)} for a, d in costs], "Wrong affine objective")
    roots = {-a / slope for a, slope in ray_costs if slope}
    for (a, slope), (aa, ss) in combinations(vertex_costs, 2):
        if slope != ss:
            roots.add((aa - a) / (slope - ss))
    roots = sorted(roots)
    _lpv_require(_lpv_vector(certificate["critical_values"]) == tuple(roots), "Missing critical parameter value")
    expected_cells, limits = [], [None] + roots + [None]
    for lo, hi in zip(limits, limits[1:]):
        expected_cells.append(("open_interval", lo, hi))
        if hi is not None:
            expected_cells.append(("point", hi, hi))
    cells = certificate["cells"]
    _lpv_require(len(cells) == len(expected_cells), "Missing sign-arrangement cell")
    eligible = []
    for i, (cell, (kind, lo, hi)) in enumerate(zip(cells, expected_cells)):
        _lpv_require((cell["kind"], None if cell["lower"] is None else _lpv_q(cell["lower"]), None if cell["upper"] is None else _lpv_q(cell["upper"])) == (kind, lo, hi), "Malformed sign cell")
        t = _lpv_q(cell["sample"])
        _lpv_require(_lpv_in_cell(t, cell), "Sample outside sign cell")
        negative = [j for j, (a, slope) in enumerate(ray_costs) if a + slope * t < 0]
        if not vertices or negative:
            _lpv_require(cell["coupled_status"] == "infeasible" and cell["negative_ray_indices"] == negative and cell["reason"] == ("dual_infeasible" if not vertices else "primal_infeasible"), "False coupled infeasibility")
            continue
        values = [a + slope * t for a, slope in vertex_costs]
        value = min(values)
        iv = [j for j, v in enumerate(values) if v == value]
        ir = [j for j, (a, slope) in enumerate(ray_costs) if a + slope * t == 0]
        _lpv_require(cell["coupled_status"] == "feasible" and cell["optimal_vertex_indices"] == iv and cell["zero_ray_indices"] == ir, "False optimal-face sign cell")
        a, slope = vertex_costs[iv[0]]
        _lpv_require(cell["value_affine"] == {"constant": str(a), "slope": str(slope)}, "Incorrect affine value on cell")
        expected_ranges = []
        for k in range(len(A)):
            low = min(vertices[j][k] for j in iv)
            high = None if any(rays[j][k] > 0 for j in ir) else max(vertices[j][k] for j in iv)
            expected_ranges.append({"min": str(low), "max": None if high is None else str(high), "max_unbounded": high is None, "can_be_positive": high is None or high > 0, "can_be_zero": low == 0})
        _lpv_require(cell["dual_coordinate_ranges"] == expected_ranges, "False coordinate range on sign cell")
        if kind != "point" or t != b[index]:
            _lpv_require(t != b[index], "Changed parameter witness uses unchanged baseline")
            eligible.append(i)
    if certificate["base_status"] == "no_optimal_pair":
        _lpv_require(certificate["base_witness"] is None and all(not indices for indices in certificate["dependent"].values()), "Dependency without base state")
        _lpv_require(not any(cell["coupled_status"] == "feasible" and _lpv_in_cell(b[index], cell) for cell in cells), "Base optimal pair incorrectly omitted")
        return True
    x0, y0 = _lpv_pair(A, b, c, certificate["base_witness"]["x"], certificate["base_witness"]["y"])
    _lpv_require(certificate["perturbations_exist"] == bool(eligible), "Wrong empty-perturbation classification")
    expected_objective = [index] if eligible else []
    _lpv_require(certificate["dependent"]["dual_objective"] == expected_objective, "Wrong coefficient dependency")
    active0 = [_lpv_dot(a, x0) == z for a, z in zip(A, b)]
    positive0 = [v > 0 for v in y0]
    expected_dual = {"dual_coordinates": [], "dual_positive": []}
    for j in range(len(A)):
        for mark in expected_dual:
            for k in eligible:
                bounds = cells[k]["dual_coordinate_ranges"][j]
                lo = _lpv_q(bounds["min"])
                hi = None if bounds["max"] is None else _lpv_q(bounds["max"])
                varied = (lo != y0[j] or hi is None or hi != y0[j]) if mark == "dual_coordinates" else ((lo == 0) if positive0[j] else (hi is None or hi > 0))
                if varied:
                    expected_dual[mark].append(j)
                    break
    for key, indices in expected_dual.items():
        _lpv_require(certificate["dependent"][key] == indices, "False complete dual dependency map")
    mark_counts = {"primal_coordinates": 2, "dual_coordinates": len(A), "primal_active": len(A), "dual_positive": len(A)}
    for mark, count in mark_counts.items():
        indices = certificate["dependent"][mark]
        _lpv_require(indices == sorted(set(indices)) and all(0 <= j < count for j in indices), "Malformed dependent index set")
        for j in range(count):
            key = mark + ":" + str(j)
            if j in indices:
                w = certificate["witnesses"][key]
                t = _lpv_q(w["parameter"])
                _lpv_require(w["cell"] in eligible and t != b[index] and _lpv_in_cell(t, cells[w["cell"]]), "Invalid counterfactual parameter witness")
                bb = list(b)
                bb[index] = t
                x, y = _lpv_pair(A, bb, c, w["x"], w["y"])
                varied = {"primal_coordinates": lambda: x[j] != x0[j], "dual_coordinates": lambda: y[j] != y0[j], "primal_active": lambda: (_lpv_dot(A[j], x) == bb[j]) != active0[j], "dual_positive": lambda: (y[j] > 0) != positive0[j]}[mark]()
                _lpv_require(varied, "Highlighted mark does not change")
                continue
            invariant = certificate["invariance_certificates"][key]
            if mark in expected_dual:
                _lpv_require(invariant == {"kind": "all_parametric_dual_face_ranges", "cells": eligible}, "Incorrect dual invariance coverage")
                continue
            _lpv_require(invariant["kind"] == "strict_fourier_motzkin_alternatives", "Missing strict primal invariance certificate")
            records = {(t["cell"], t["baseline_side"], t["variation"]): t["certificate"] for t in invariant["tests"]}
            _lpv_require(len(records) == len(invariant["tests"]), "Duplicate invariance alternative")
            expected_keys = set()
            for cell_index in eligible:
                cell = cells[cell_index]
                rows = [(Fraction(-int(k == index)),) + a for k, a in enumerate(A)]
                rhs = [Fraction(0) if k == index else z for k, z in enumerate(b)]
                strict = [False] * len(rows)
                alpha, beta = _lpv_q(cell["value_affine"]["constant"]), _lpv_q(cell["value_affine"]["slope"])
                rows.extend([(-beta,) + c, (beta,) + tuple(-v for v in c)])
                rhs.extend([alpha, -alpha])
                strict.extend([False, False])
                if cell["lower"] is not None:
                    rows.append((Fraction(-1), Fraction(0), Fraction(0)))
                    rhs.append(-_lpv_q(cell["lower"]))
                    strict.append(cell["kind"] == "open_interval")
                if cell["upper"] is not None:
                    rows.append((Fraction(1), Fraction(0), Fraction(0)))
                    rhs.append(_lpv_q(cell["upper"]))
                    strict.append(cell["kind"] == "open_interval")
                exclusions = [(None, [], [], [])] if cell["kind"] == "point" else [(0, [(Fraction(1), Fraction(0), Fraction(0))], [b[index]], [True]), (1, [(Fraction(-1), Fraction(0), Fraction(0))], [-b[index]], [True])]
                if mark == "primal_coordinates":
                    row = tuple(Fraction(int(k == j + 1)) for k in range(3))
                    variations = [([row], [x0[j]], [True]), ([tuple(-v for v in row)], [-x0[j]], [True])]
                else:
                    row = (Fraction(-int(j == index)),) + A[j]
                    bound = Fraction(0) if j == index else b[j]
                    variations = [([row], [bound], [True])] if active0[j] else [([row, tuple(-v for v in row)], [bound, -bound], [False, False])]
                for side, erows, erhs, estrict in exclusions:
                    for variation, (vrows, vrhs, vstrict) in enumerate(variations):
                        test_key = (cell_index, side, variation)
                        expected_keys.add(test_key)
                        _lpv_require(test_key in records, "Missing universal primal invariance alternative")
                        _lpv_strict_certificate(rows + erows + vrows, rhs + erhs + vrhs, strict + estrict + vstrict, records[test_key])
            _lpv_require(set(records) == expected_keys, "Spurious universal invariance alternatives")
    return True


def _lpv_keys(value, keys, label):
    _lpv_require(isinstance(value, dict) and set(value) == set(keys), label + ": unexpected or missing fields")


def _lpv_canonical(value):
    _lpv_require(isinstance(value, str), "Expected canonical rational string")
    try:
        parsed = Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise LPValidationError("Invalid rational string") from exc
    _lpv_require(str(parsed) == value, "Noncanonical rational string")


def _lpv_canonical_vector(value, size=None):
    _lpv_require(isinstance(value, list) and (size is None or len(value) == size), "Rational vector has wrong shape")
    for x in value:
        _lpv_canonical(x)


def _lpv_int(value):
    _lpv_require(type(value) is int, "Expected integer index or dimension")


def _lpv_bool(value):
    _lpv_require(type(value) is bool, "Expected Boolean predicate")


def _lpv_indices(value, maximum=None):
    _lpv_require(isinstance(value, list), "Expected index list")
    for i in value:
        _lpv_int(i)
        _lpv_require(i >= 0 and (maximum is None or i < maximum), "Index out of range")
    _lpv_require(value == sorted(set(value)), "Index list must be sorted without duplicates")


def _lpv_matrix(value, rows=None, columns=None):
    _lpv_require(isinstance(value, list) and (rows is None or len(value) == rows), "Matrix has wrong row count")
    for row in value:
        _lpv_canonical_vector(row, columns)


def _lpv_optional_vector(value, size):
    if value is not None:
        _lpv_canonical_vector(value, size)


def _lpv_model_schema(model, canonical=False):
    _lpv_keys(model, ("A", "b", "c"), "LP model")
    _lpv_require(isinstance(model["A"], list) and isinstance(model["b"], list) and isinstance(model["c"], list), "LP model arrays required")
    _lpv_require(len(model["A"]) == len(model["b"]) and len(model["c"]) == 2, "LP model dimensions disagree")
    _lpv_require(all(isinstance(a, list) and len(a) == 2 for a in model["A"]), "Primal dimension must equal two")
    for value in [x for a in model["A"] for x in a] + model["b"] + model["c"]:
        _lpv_require(type(value) is int or isinstance(value, str), "Rational input must be integer or string")
        _lpv_q(value)
        if canonical:
            _lpv_canonical(value)


def _lpv_primal_face_schema(face):
    _lpv_keys(face, ("A", "b", "anchor", "vertices", "generators", "rays", "dimension", "bounded", "generator_semantics"), "Primal face")
    _lpv_matrix(face["A"], columns=2)
    _lpv_canonical_vector(face["b"], len(face["A"]))
    _lpv_canonical_vector(face["anchor"], 2)
    for key in ("vertices", "generators", "rays"):
        _lpv_matrix(face[key], columns=2)
    _lpv_int(face["dimension"])
    _lpv_bool(face["bounded"])
    _lpv_require(face["generator_semantics"] == "conv(generators)+cone(rays)", "Wrong primal face semantics")


def _lpv_dual_face_schema(face, size):
    _lpv_keys(face, ("vertices", "rays", "anchor", "dimension", "bounded", "generator_semantics"), "Dual face")
    _lpv_matrix(face["vertices"], columns=size)
    _lpv_matrix(face["rays"], columns=size)
    _lpv_canonical_vector(face["anchor"], size)
    _lpv_int(face["dimension"])
    _lpv_bool(face["bounded"])
    _lpv_require(face["generator_semantics"] == "conv(vertices)+cone(rays)", "Wrong dual face semantics")


def _lpv_analysis_schema(model, result):
    _lpv_model_schema(model)
    m = len(model["A"])
    _lpv_keys(result, ("model", "convention", "primal", "dual", "coupling", "complementary_slackness", "selection"), "LP analysis")
    _lpv_model_schema(result["model"], canonical=True)
    _lpv_require(result["convention"] == "primal_max_dual_min", "Wrong primal/dual convention")
    _lpv_require(result["selection"] == "Displayed witnesses are deterministic computational choices, not canonical or equivariant lifts.", "Wrong witness selection claim")
    p, d = result["primal"], result["dual"]
    _lpv_require(isinstance(p, dict) and p.get("status") in ("optimal", "infeasible", "unbounded"), "Invalid primal status")
    _lpv_require(isinstance(d, dict) and d.get("status") in ("optimal", "infeasible", "unbounded"), "Invalid dual status")
    pkeys = ("status", "feasible_point", "vertices", "optimal_point", "value", "improving_ray", "farkas", "optimal_face")
    _lpv_keys(p, pkeys + (("feasible_region",) if p["status"] != "infeasible" else ()), "Primal certificate")
    _lpv_keys(d, ("status", "feasible_point", "vertices", "rays", "optimal_point", "value", "improving_ray", "infeasibility_witness", "optimal_face"), "Dual certificate")
    _lpv_matrix(p["vertices"], columns=2)
    _lpv_matrix(d["vertices"], columns=m)
    _lpv_matrix(d["rays"], columns=m)
    for side, size in ((p, 2), (d, m)):
        for key in ("feasible_point", "optimal_point", "improving_ray"):
            _lpv_optional_vector(side[key], size)
        if side["value"] is not None:
            _lpv_canonical(side["value"])
        _lpv_require((side["feasible_point"] is None) == (side["status"] == "infeasible"), "Wrong feasible-base presence")
        _lpv_require((side["optimal_point"] is not None) == (side["status"] == "optimal"), "Wrong optimum witness presence")
        _lpv_require((side["value"] is not None) == (side["status"] == "optimal"), "Wrong optimal-value presence")
        _lpv_require((side["optimal_face"] is not None) == (side["status"] == "optimal"), "Wrong optimal-face presence")
        _lpv_require((side["improving_ray"] is not None) == (side["status"] == "unbounded"), "Wrong improving-ray presence")
    _lpv_optional_vector(p["farkas"], m)
    _lpv_optional_vector(d["infeasibility_witness"], 2)
    _lpv_require((p["farkas"] is not None) == (p["status"] == "infeasible"), "Wrong primal Farkas presence")
    _lpv_require((d["infeasibility_witness"] is not None) == (d["status"] == "infeasible"), "Wrong dual separation presence")
    if p["status"] != "infeasible":
        _lpv_primal_face_schema(p["feasible_region"])
        _lpv_require(p["vertices"] == p["feasible_region"]["vertices"], "Mismatched primal vertex summaries")
    else:
        _lpv_require(p["vertices"] == [], "Infeasible primal has vertices")
    if p["status"] == "optimal":
        _lpv_primal_face_schema(p["optimal_face"])
        _lpv_dual_face_schema(d["optimal_face"], m)
    coupling = result["coupling"]
    _lpv_keys(coupling, ("status", "classification", "law", "fiber_cardinality", "fiber_dimension", "reason"), "LP coupling")
    _lpv_require(coupling["law"] == "primal_dual_optimal_pair", "Wrong coupling law")
    if coupling["fiber_dimension"] is not None:
        _lpv_int(coupling["fiber_dimension"])
    _lpv_require((coupling["fiber_dimension"] is not None) == (p["status"] == "optimal"), "Wrong fiber dimension presence")
    reason = "All optimal lifts are the Cartesian product of the stated primal and dual optimal faces." if p["status"] == "optimal" else "No feasible primal point; Farkas multiplier names the inconsistent constraint combination." if p["status"] == "infeasible" else "The primal objective improves along a feasible recession ray; no dual feasible vector exists."
    _lpv_require(coupling["reason"] == reason, "Incorrect coupled diagnostic")
    _lpv_require(isinstance(result["complementary_slackness"], list), "Complementary-slackness list required")
    if p["status"] != "optimal":
        _lpv_require(result["complementary_slackness"] == [], "No optimal-pair witnesses exist")
    for row in result["complementary_slackness"]:
        _lpv_keys(row, ("index", "slack", "dual", "active", "positive", "product"), "Complementary-slackness row")
        _lpv_int(row["index"])
        for key in ("slack", "dual", "product"):
            _lpv_canonical(row[key])
        _lpv_bool(row["active"])
        _lpv_bool(row["positive"])


def _lpv_dependency_schema(model, index, certificate):
    _lpv_model_schema(model)
    m = len(model["A"])
    _lpv_int(index)
    _lpv_require(0 <= index < m, "Dependency source out of range")
    _lpv_keys(certificate, ("scope", "source", "semantics", "base_witness", "perturbations_exist", "dependent", "witnesses", "invariance_certificates", "critical_values", "dual_vertices", "dual_rays", "vertex_costs", "ray_costs", "cells", "base_status"), "LP global dependency")
    _lpv_keys(certificate["source"], ("parameter", "index", "baseline"), "LP source mark")
    _lpv_int(certificate["source"]["index"])
    _lpv_canonical(certificate["source"]["baseline"])
    _lpv_require(certificate["semantics"] == "A mark is dependent iff some rational t != baseline and some optimal pair at t changes that mark relative to the stated base pair.", "Incorrect dependency quantification")
    _lpv_require(certificate["base_status"] in ("no_optimal_pair", "optimal_pair"), "Invalid base-pair status")
    _lpv_bool(certificate["perturbations_exist"])
    if certificate["base_status"] == "optimal_pair":
        _lpv_keys(certificate["base_witness"], ("x", "y"), "Base optimal pair")
        _lpv_canonical_vector(certificate["base_witness"]["x"], 2)
        _lpv_canonical_vector(certificate["base_witness"]["y"], m)
    else:
        _lpv_require(certificate["base_witness"] is None and not certificate["perturbations_exist"], "No-base dependency must be undefined")
    counts = {"dual_objective": m, "primal_coordinates": 2, "dual_coordinates": m, "primal_active": m, "dual_positive": m}
    _lpv_keys(certificate["dependent"], counts, "Dependency mark families")
    for key, size in counts.items():
        _lpv_indices(certificate["dependent"][key], size)
    _lpv_canonical_vector(certificate["critical_values"])
    _lpv_matrix(certificate["dual_vertices"], columns=m)
    _lpv_matrix(certificate["dual_rays"], columns=m)
    for key in ("vertex_costs", "ray_costs"):
        _lpv_require(isinstance(certificate[key], list), "Affine cost list required")
        for item in certificate[key]:
            _lpv_keys(item, ("constant", "slope"), "Affine cost")
            _lpv_canonical(item["constant"])
            _lpv_canonical(item["slope"])
    _lpv_require(isinstance(certificate["cells"], list), "Sign-cell list required")
    ncell, nv, nr = len(certificate["cells"]), len(certificate["dual_vertices"]), len(certificate["dual_rays"])
    for cell in certificate["cells"]:
        _lpv_require(isinstance(cell, dict) and cell.get("coupled_status") in ("feasible", "infeasible"), "Invalid sign-cell status")
        keys = ("kind", "lower", "upper", "sample", "coupled_status", "reason", "negative_ray_indices", "optimal_vertex_indices", "zero_ray_indices", "value_affine")
        _lpv_keys(cell, keys + (("dual_coordinate_ranges",) if cell["coupled_status"] == "feasible" else ()), "Parametric sign cell")
        _lpv_require(cell["kind"] in ("point", "open_interval"), "Invalid sign-cell kind")
        for key in ("lower", "upper"):
            if cell[key] is not None:
                _lpv_canonical(cell[key])
        _lpv_canonical(cell["sample"])
        _lpv_indices(cell["negative_ray_indices"], nr)
        _lpv_indices(cell["optimal_vertex_indices"], nv)
        _lpv_indices(cell["zero_ray_indices"], nr)
        if cell["coupled_status"] == "infeasible":
            _lpv_require(cell["value_affine"] is None and cell["optimal_vertex_indices"] == [] and cell["zero_ray_indices"] == [], "Infeasible cell has optimal witnesses")
        else:
            _lpv_require(cell["reason"] is None and cell["negative_ray_indices"] == [], "Feasible cell has an infeasibility claim")
            _lpv_keys(cell["value_affine"], ("constant", "slope"), "Affine optimal value")
            _lpv_canonical(cell["value_affine"]["constant"])
            _lpv_canonical(cell["value_affine"]["slope"])
            _lpv_require(isinstance(cell["dual_coordinate_ranges"], list) and len(cell["dual_coordinate_ranges"]) == m, "Wrong dual coordinate-range count")
            for bounds in cell["dual_coordinate_ranges"]:
                _lpv_keys(bounds, ("min", "max", "max_unbounded", "can_be_positive", "can_be_zero"), "Dual coordinate range")
                _lpv_canonical(bounds["min"])
                if bounds["max"] is not None:
                    _lpv_canonical(bounds["max"])
                for key in ("max_unbounded", "can_be_positive", "can_be_zero"):
                    _lpv_bool(bounds[key])
    expected_witnesses = {mark + ":" + str(j) for mark in counts if mark != "dual_objective" for j in certificate["dependent"][mark]}
    expected_invariants = {mark + ":" + str(j) for mark, size in counts.items() if mark != "dual_objective" for j in range(size) if j not in certificate["dependent"][mark]} if certificate["base_status"] == "optimal_pair" else set()
    _lpv_keys(certificate["witnesses"], expected_witnesses, "Changed-mark witnesses")
    _lpv_keys(certificate["invariance_certificates"], expected_invariants, "Unchanged-mark certificates")
    for w in certificate["witnesses"].values():
        _lpv_keys(w, ("cell", "parameter", "x", "y"), "Changed optimal pair")
        _lpv_int(w["cell"])
        _lpv_require(0 <= w["cell"] < ncell, "Counterfactual cell index out of range")
        _lpv_canonical(w["parameter"])
        _lpv_canonical_vector(w["x"], 2)
        _lpv_canonical_vector(w["y"], m)
    for key, invariant in certificate["invariance_certificates"].items():
        if key.startswith("dual_"):
            _lpv_keys(invariant, ("kind", "cells"), "Dual invariance certificate")
            _lpv_indices(invariant["cells"], ncell)
        else:
            _lpv_keys(invariant, ("kind", "tests"), "Primal invariance certificate")
            _lpv_require(isinstance(invariant["tests"], list), "Alternative list required")
            for test in invariant["tests"]:
                _lpv_keys(test, ("cell", "baseline_side", "variation", "certificate"), "Strict Farkas alternative")
                _lpv_int(test["cell"])
                _lpv_require(0 <= test["cell"] < ncell, "Alternative cell out of range")
                _lpv_require(test["baseline_side"] is None or type(test["baseline_side"]) is int and test["baseline_side"] in (0, 1), "Invalid baseline exclusion")
                _lpv_int(test["variation"])
                _lpv_require(test["variation"] in (0, 1), "Invalid witness variation")
                f = test["certificate"]
                _lpv_keys(f, ("multipliers", "rhs", "strict"), "Strict Farkas multiplier certificate")
                _lpv_canonical_vector(f["multipliers"])
                _lpv_canonical(f["rhs"])
                _lpv_bool(f["strict"])


def validate_lp_analysis(model, analysis):
    """Validate exact schema and the complete primal/dual certificate."""
    _lpv_analysis_schema(model, analysis)
    return _lpv_verify_result(model, analysis)


def validate_lp_dependencies(model, index, dependency):
    """Validate exact schema and all existential/universal provenance claims."""
    _lpv_dependency_schema(model, index, dependency)
    return _lpv_verify_dependencies(model, index, dependency)


def validate_lp_certificate(model, analysis, dependencies, dependency_indices):
    """Entrypoint for static embedding in an isolated checker.

    `dependencies` is either a list aligned with `dependency_indices`, or a JSON
    object with exactly their canonical decimal-string keys. No producer import
    or feasibility solver is used during validation.
    """
    validate_lp_analysis(model, analysis)
    _lpv_indices(dependency_indices, len(model["A"]))
    if isinstance(dependencies, dict):
        _lpv_keys(dependencies, {str(i) for i in dependency_indices}, "LP dependency coverage")
        dependency_list = [dependencies[str(i)] for i in dependency_indices]
    else:
        _lpv_require(isinstance(dependencies, list) and len(dependencies) == len(dependency_indices), "LP dependency list coverage mismatch")
        dependency_list = dependencies
    for index, dependency in zip(dependency_indices, dependency_list):
        validate_lp_dependencies(model, index, dependency)
    return True


def _lpv_projection_kkt(B, d, E, f, reference, point, certificate):
    _lpv_keys(certificate, ("point", "equality_multipliers", "inequality_multipliers", "distance_squared"), "Euclidean projection KKT")
    _lpv_canonical_vector(certificate["point"], len(reference))
    _lpv_canonical_vector(certificate["equality_multipliers"], len(E))
    _lpv_canonical_vector(certificate["inequality_multipliers"], len(B))
    _lpv_canonical(certificate["distance_squared"])
    _lpv_require(_lpv_vector(certificate["point"]) == tuple(point), "KKT point differs from selected pair")
    equality = _lpv_vector(certificate["equality_multipliers"])
    inequality = _lpv_vector(certificate["inequality_multipliers"])
    _lpv_require(all(mult >= 0 for mult in inequality), "Negative KKT inequality multiplier")
    for row, bound, mult in zip(B, d, inequality):
        slack = bound - _lpv_dot(row, point)
        _lpv_require(slack >= 0 and mult * slack == 0, "KKT primal feasibility or complementarity fails")
    _lpv_require(all(_lpv_dot(row, point) == target for row, target in zip(E, f)), "KKT equality fails")
    for k in range(len(reference)):
        residual = point[k] - reference[k]
        residual += sum((mult * row[k] for mult, row in zip(equality, E)), Fraction(0))
        residual += sum((mult * row[k] for mult, row in zip(inequality, B)), Fraction(0))
        _lpv_require(residual == 0, "Euclidean KKT stationarity fails")
    distance = sum(((value - origin) ** 2 for value, origin in zip(point, reference)), Fraction(0))
    _lpv_require(_lpv_q(certificate["distance_squared"]) == distance, "Incorrect squared projection distance")
    return distance


def validate_lp_lift(model, analysis, baseline_witness, claim):
    """Independently certify the unique Euclidean nearest optimal pair.

    KKT sufficiency plus strict convexity proves global optimality and
    uniqueness; the validator never enumerates QP active sets or calls a solver.
    Equivariance of the selected pair is conditional on Euclidean isometries
    preserving the coupling relation. Multipliers need not be unique.
    """
    validate_lp_analysis(model, analysis)
    A, b, c = [_lpv_vector(a) for a in model["A"]], _lpv_vector(model["b"]), _lpv_vector(model["c"])
    m = len(A)
    _lpv_keys(baseline_witness, ("x", "y"), "Euclidean reference pair")
    for name, size in (("x", 2), ("y", m)):
        vector = baseline_witness[name]
        _lpv_require(isinstance(vector, list) and len(vector) == size, "Euclidean reference dimension mismatch")
        for value in vector:
            _lpv_require(type(value) is int or isinstance(value, str), "Euclidean reference must be rational")
            _lpv_q(value)
    x0, y0 = _lpv_vector(baseline_witness["x"]), _lpv_vector(baseline_witness["y"])
    _lpv_keys(claim, ("policy", "model", "baseline_witness", "status", "classification", "fiber_dimension", "witness", "distance_squared", "primal_kkt", "dual_kkt"), "Euclidean lift")
    _lpv_require(claim["policy"] == "euclidean", "Unsupported distance policy")
    _lpv_model_schema(claim["model"], canonical=True)
    _lpv_require(claim["model"] == analysis["model"], "Euclidean target model changed")
    _lpv_keys(claim["baseline_witness"], ("x", "y"), "Euclidean reference certificate")
    _lpv_canonical_vector(claim["baseline_witness"]["x"], 2)
    _lpv_canonical_vector(claim["baseline_witness"]["y"], m)
    _lpv_require(claim["baseline_witness"] == {"x": list(map(str, x0)), "y": list(map(str, y0))}, "Euclidean reference pair changed")
    _lpv_require(claim["status"] == analysis["coupling"]["status"] and claim["fiber_dimension"] == analysis["coupling"]["fiber_dimension"], "Euclidean target fiber mislabeled")
    if claim["status"] == "infeasible":
        _lpv_require(claim["classification"] == "coupled_infeasible" and all(claim[key] is None for key in ("witness", "distance_squared", "primal_kkt", "dual_kkt")), "Empty optimal fiber has a nearest-point claim")
        return True
    _lpv_int(claim["fiber_dimension"])
    _lpv_require(claim["classification"] == ("unique_sync" if claim["fiber_dimension"] == 0 else "canonical_equivariant_lift"), "Wrong explicit-metric lift classification")
    _lpv_keys(claim["witness"], ("x", "y"), "Nearest optimal pair")
    _lpv_canonical_vector(claim["witness"]["x"], 2)
    _lpv_canonical_vector(claim["witness"]["y"], m)
    _lpv_canonical(claim["distance_squared"])
    x, y = _lpv_pair(A, b, c, claim["witness"]["x"], claim["witness"]["y"])
    value = _lpv_q(analysis["primal"]["value"])
    primal_distance = _lpv_projection_kkt(A, b, [c], [value], x0, x, claim["primal_kkt"])
    dual_B = [tuple(Fraction(-int(i == j)) for j in range(m)) for i in range(m)]
    dual_E = [tuple(a[k] for a in A) for k in range(2)] + [b]
    dual_distance = _lpv_projection_kkt(dual_B, [Fraction(0)] * m, dual_E, c + (value,), y0, y, claim["dual_kkt"])
    _lpv_require(_lpv_q(claim["distance_squared"]) == primal_distance + dual_distance, "Wrong total squared distance")
    return True




if __name__ == '__main__':
    raise SystemExit(main())
