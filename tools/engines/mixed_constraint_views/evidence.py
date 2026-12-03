#!/usr/bin/env python3
"""Source-audited, dynamic evidence for the exact cut coordinate.

``audit_ruler`` checks every source truth set using ``verify_ruler``, freezes a
copy of the checked model, and builds one coordinate lookup per variable. This
is O(N) work and storage for N source nodes. A coordinate has a numbered proof
group and at most two source-node references; warm operations do not traverse
the state order or a variable's incidence list.

``find_evidence`` scans c current commitments and an optional *additional*
probe literal. State bits give lower/upper bounds, flag bits give an equality
or a forbidden point. The maximum lower bound L and minimum upper bound U
either cross, or a scan over forbidden points finds a cut or explicitly covers
[L,U]. At most c+2 candidate points are inspected; the global cut domain is
never enumerated. Dictionary access is one primitive lookup, as in engine.py.
Finding is O(c); a separated-bound proof has two reasons, and a covering proof
has at most c+1 forbidden-point reasons. A positive proof is one cut, whose
checking scans *all* current commitments and the probe. Negative checking reads
only its cited subset: O(1) for crossed bounds, O(k) for a k-point cover.

``check_evidence`` is the warm checker and requires an AuditedRuler returned by
the source auditor. ``verify_evidence`` is the cold checker: it takes source
tables and a proposed model and performs that audit itself. Neither checker
calls the finder or trusts its claimed restrictions. Probe literals never
replace an existing commitment, including a commitment to the same variable.

Counters report logical scalar mark reads separately from source-table bit
reads, coordinate/reason/commitment records, and candidate points. Identifier
string comparisons, dictionary internals and JSON byte processing are
not scalar marks. Model serialization is explicitly charged at audit
and export, never hidden in a warm query. Python heap bytes are not claimed.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any, Mapping

from engine import Instance
from structure import Ruler, verify_ruler


@dataclass(frozen=True)
class Coordinate:
    kind: str
    index: int
    rhs: int | None
    source_group: int
    source_nodes: tuple[str, ...]
    source_node_count: int

    def to_dict(self):
        result = {'kind': self.kind, 'index': self.index,
                  'source_group': self.source_group,
                  'source_nodes': list(self.source_nodes)}
        if self.kind == 'flag':
            result['rhs'] = self.rhs
        return result


@dataclass(frozen=True)
class AuditedRuler:
    """Immutable snapshot; obtain it from audit_ruler, not the constructor."""
    states: tuple[str, ...]
    cut_count: int
    coordinates: Mapping[str, Coordinate]
    _model_json: str

    def to_dict(self):
        """Materialize the full model for export; O(N), not a warm query."""
        return json.loads(self._model_json)

    def storage(self):
        """Packed logical cache payload, separate from source/model proof text."""
        width = max(1, self.cut_count.bit_length())
        groups = json.loads(self._model_json)['proof']['groups']
        group_count = len(groups)
        group_width = max(1, group_count.bit_length())
        source_node_count = sum(len(group['sources']) for group in groups)
        source_count_width = max(1, source_node_count.bit_length())
        flags = sum(c.kind == 'flag' for c in self.coordinates.values())
        return {'coordinate_records': len(self.coordinates),
                'coordinate_index_bits': len(self.coordinates) * width,
                'coordinate_kind_and_rhs_bits': len(self.coordinates) + flags,
                'source_group_index_bits': len(self.coordinates) * group_width,
                'source_node_references': sum(len(c.source_nodes) for c in self.coordinates.values()),
                'cached_source_node_count_bits': len(self.coordinates) * source_count_width,
                'source_node_count_field_width': source_count_width,
                'global_cut_count_bits': max(1, self.cut_count.bit_length()),
                'immutable_model_json_bytes': len(self._model_json.encode('utf-8')),
                'note': 'Each cached incidence count uses a fixed bit_length(N) field for N source nodes. Index payload and source references supplement the existing ruler proof. Dictionary storage, identifiers, Python heap bytes and the retained source tables are additional.'}


def _counts():
    return {'table_bit_inspections': 0, 'mark_inspections': 0,
            'commitment_records_inspected': 0, 'coordinate_records_inspected': 0,
            'reason_records_checked': 0, 'restriction_records_derived': 0,
            'cut_candidates_inspected': 0, 'affected_records': 0}


def _finish(counters, counts):
    if counters is not None:
        counters.update(counts)


def _model_snapshot(model):
    raw = model.to_dict() if isinstance(model, Ruler) else model
    if not isinstance(raw, dict):
        raise ValueError('A ruler model must be a dictionary or Ruler')
    payload = {key: raw[key] for key in ('states', 'flags', 'proof')}
    # A JSON round-trip detaches every mutable list/dictionary from the builder.
    snapshot_json = json.dumps(payload, ensure_ascii=False)
    payload = json.loads(snapshot_json)
    states, flags, proof = payload['states'], payload['flags'], payload['proof']
    if (not isinstance(states, list) or not states or
            any(not isinstance(v, str) for v in states) or
            not isinstance(flags, dict) or not isinstance(proof, dict) or
            set(proof) != {'rule', 'groups'} or proof.get('rule') != 'one_cut_exact' or
            not isinstance(proof.get('groups'), list)):
        raise ValueError('Malformed ruler model')
    if 'cut_count' in raw and (type(raw['cut_count']) is not int or raw['cut_count'] != len(states) + 1):
        raise ValueError('The cut domain disagrees with the state order')
    for var, flag in flags.items():
        if (not isinstance(var, str) or not isinstance(flag, dict) or
                set(flag) != {'position', 'rhs', 'sources'} or
                type(flag.get('position')) is not int or not 0 < flag['position'] < len(states) or
                type(flag.get('rhs')) is not int or flag['rhs'] not in (0, 1) or
                not isinstance(flag.get('sources'), list)):
            raise ValueError('Malformed flag coordinate')
    for group in proof['groups']:
        if (not isinstance(group, dict) or set(group) - {'sources', 'order', 'equation', 'eliminated'} or
                not isinstance(group.get('sources'), list) or
                not 1 <= len(group['sources']) <= 2 or
                any(not isinstance(name, str) for name in group['sources'])):
            raise ValueError('Malformed source group')
        if 'eliminated' in group and not isinstance(group['eliminated'], str):
            raise ValueError('Malformed eliminated-variable annotation')
        if 'order' in group and (not isinstance(group['order'], list) or
                                 any(not isinstance(var, str) for var in group['order'])):
            raise ValueError('Malformed source order')
        if 'equation' in group:
            eq = group['equation']
            if (not isinstance(eq, dict) or set(eq) != {'variables', 'rhs'} or
                    type(eq.get('rhs')) is not int or eq['rhs'] not in (0, 1) or
                    not isinstance(eq.get('variables'), list) or
                    any(not isinstance(var, str) for var in eq['variables'])):
                raise ValueError('Malformed affine source equation')
    payload['cut_count'] = len(states) + 1
    return payload, Ruler(tuple(states), flags, proof, {}), len(snapshot_json.encode('utf-8'))


def audit_ruler(instance: Instance, model: Ruler | dict, counters=None) -> AuditedRuler:
    """Check every local truth set before deriving coordinate lookups."""
    counts = {'table_bit_inspections': 0, 'mark_inspections': 0,
              'coordinate_records_built': 0, 'source_group_records': 0,
              'serialized_model_bytes': 0, 'snapshot_json_bytes': 0}
    try:
        payload, snapshot, counts['snapshot_json_bytes'] = _model_snapshot(model)
        source_check = {}
        valid = verify_ruler(instance, snapshot, source_check)
        counts['table_bit_inspections'] += source_check['audit_table_bit_inspections']
        counts['mark_inspections'] += source_check['audit_mark_inspections']
        counts['source_assignment_records_checked'] = source_check['audit_assignment_records']
        if not valid:
            raise ValueError('The proposed ruler is not equivalent to the supplied source tables')
        groups = snapshot.proof['groups']
        state_groups, flag_groups = {}, {}
        for number, group in enumerate(groups):
            counts['source_group_records'] += 1
            counts['mark_inspections'] += 1 + len(group.get('order', ()))
            for var in group.get('order', ()):
                state_groups.setdefault(var, number)
            if 'equation' in group:
                for var in group['equation']['variables']:
                    counts['mark_inspections'] += 1
                    if var in snapshot.flags:
                        flag_groups[var] = number
        coordinates = {}
        for index, var in enumerate(snapshot.states):
            group = state_groups[var]
            coordinates[var] = Coordinate('state', index, None, group,
                                           tuple(groups[group]['sources']), len(instance.members[var]))
            counts['mark_inspections'] += 4
        for var, flag in snapshot.flags.items():
            group = flag_groups[var]
            coordinates[var] = Coordinate('flag', flag['position'], flag['rhs'], group,
                                           tuple(groups[group]['sources']), len(instance.members[var]))
            counts['mark_inspections'] += 5
        counts['coordinate_records_built'] = len(coordinates)
        model_json = json.dumps(payload, separators=(',', ':'), ensure_ascii=False)
        counts['serialized_model_bytes'] = len(model_json.encode('utf-8'))
        return AuditedRuler(tuple(snapshot.states), len(snapshot.states) + 1,
                            MappingProxyType(coordinates), model_json)
    finally:
        _finish(counters, counts)


def _probe(audited, probe):
    if probe is None:
        return None
    if (not isinstance(probe, dict) or set(probe) != {'variable', 'value'} or
            not isinstance(probe['variable'], str) or probe['variable'] not in audited.coordinates or
            type(probe['value']) is not int or probe['value'] not in (0, 1)):
        raise ValueError('A probe must give one known variable and a Boolean value')
    return {'variable': probe['variable'], 'value': probe['value']}


def _literal_reason(audited, variable, bit, origin, counts):
    counts['commitment_records_inspected'] += 1
    counts['mark_inspections'] += 2
    if not isinstance(variable, str) or variable not in audited.coordinates or type(bit) is not int or bit not in (0, 1):
        raise ValueError('A commitment must name a known variable and a Boolean value')
    coordinate = audited.coordinates[variable]
    counts['coordinate_records_inspected'] += 1
    counts['restriction_records_derived'] += 1
    counts['mark_inspections'] += 4 + (coordinate.kind == 'flag')
    if coordinate.kind == 'state':
        restriction = {'op': 'ge', 'value': coordinate.index + 1} if bit else {'op': 'le', 'value': coordinate.index}
    else:
        restriction = {'op': 'ne' if bit == coordinate.rhs else 'eq', 'value': coordinate.index}
    return {'origin': origin, 'variable': variable, 'value': bit,
            'coordinate': coordinate.to_dict(), 'restriction': restriction}


def _domain_bound(side, value):
    return {'value': value, 'reason': {'origin': 'cut_domain', 'side': side}}


def find_evidence(audited: AuditedRuler, commitments: Mapping[str, int], probe=None, counters=None) -> dict:
    """Find a sufficient contradiction or one satisfying cut without editing C."""
    counts = _counts()
    try:
        probe = _probe(audited, probe)
        counts['mark_inspections'] += 3 + (2 if probe is not None else 0)
        lower, upper = _domain_bound('lower', 0), _domain_bound('upper', audited.cut_count - 1)
        holes = {}

        def add(reason):
            nonlocal lower, upper
            op, value = reason['restriction']['op'], reason['restriction']['value']
            counts['mark_inspections'] += 2
            if op in ('ge', 'eq'):
                counts['mark_inspections'] += 1
                if value > lower['value']:
                    lower = {'value': value, 'reason': reason}
            if op in ('le', 'eq'):
                counts['mark_inspections'] += 1
                if value < upper['value']:
                    upper = {'value': value, 'reason': reason}
            if op == 'ne':
                counts['mark_inspections'] += 1
                holes.setdefault(value, reason)

        for variable, bit in commitments.items():
            add(_literal_reason(audited, variable, bit, 'commitment', counts))
        if probe is not None:
            add(_literal_reason(audited, probe['variable'], probe['value'], 'probe', counts))
        counts['mark_inspections'] += 2
        L, U = lower['value'], upper['value']
        if L > U:
            proof = {'rule': 'separated_bounds', 'lower': lower, 'upper': upper}
            feasible = False
        else:
            candidate = L
            while candidate <= U:
                counts['cut_candidates_inspected'] += 1
                counts['mark_inspections'] += 2
                if candidate not in holes:
                    break
                candidate += 1
            if candidate <= U:
                proof = {'rule': 'witness_cut', 'cut': candidate}
                feasible = True
            else:
                # Each integer here has a different cited forbidden-point key;
                # the interval therefore has at most c+1 entries.
                proof = {'rule': 'covered_interval', 'lower': lower, 'upper': upper,
                         'excluded': [{'position': position, 'reason': holes[position]}
                                      for position in range(L, U + 1)]}
                counts['mark_inspections'] += U - L + 1
                feasible = False
        return {'kind': 'ruler-cut-evidence-v1',
                'cut_domain': [0, audited.cut_count - 1], 'probe': probe,
                'feasible': feasible, 'proof': proof}
    finally:
        _finish(counters, counts)


def check_evidence(audited: AuditedRuler, commitments: Mapping[str, int], certificate: dict,
                   probe=None, counters=None) -> bool:
    """Check a dynamic proof against audited coordinates and the *current* C.

    Precondition: C is a validated current commitment map, as maintained by the
    application. Cold APIs validate every entry first. A negative proof may
    cite a sufficient subset. Its commitment references
    are looked up by variable and checked for the exact current bit. A positive
    cut is tested against every current commitment. Thus withdrawing a cited
    premise invalidates a negative proof; unrelated additional premises do not.
    """
    counts = _counts()
    try:
        probe = _probe(audited, probe)
        counts['mark_inspections'] += 7 + (2 if probe is not None else 0)
        if (not isinstance(certificate, dict) or certificate.get('kind') != 'ruler-cut-evidence-v1' or
                certificate.get('cut_domain') != [0, audited.cut_count - 1] or
                any(type(x) is not int for x in certificate['cut_domain']) or
                certificate.get('probe') != probe or type(certificate.get('feasible')) is not bool):
            return False
        if _probe(audited, certificate.get('probe')) != probe:
            return False
        proof = certificate['proof']
        if not isinstance(proof, dict):
            return False

        def coordinate_for(variable, bit):
            counts['commitment_records_inspected'] += 1
            counts['mark_inspections'] += 2
            if (not isinstance(variable, str) or variable not in audited.coordinates or
                    type(bit) is not int or bit not in (0, 1)):
                raise ValueError('Invalid literal')
            counts['coordinate_records_inspected'] += 1
            coordinate = audited.coordinates[variable]
            counts['mark_inspections'] += 4 + (coordinate.kind == 'flag')
            return coordinate

        def check_reason(reason):
            counts['reason_records_checked'] += 1
            counts['mark_inspections'] += 3
            if not isinstance(reason, dict):
                raise ValueError('Invalid reason')
            origin, variable, bit = reason['origin'], reason['variable'], reason['value']
            if origin == 'commitment':
                counts['mark_inspections'] += 2
                if variable not in commitments or type(commitments[variable]) is not int or commitments[variable] != bit:
                    raise ValueError('Reason does not identify a current commitment')
            elif origin == 'probe':
                counts['mark_inspections'] += 2
                if probe is None or variable != probe['variable'] or bit != probe['value']:
                    raise ValueError('Reason does not identify the additional probe')
            else:
                raise ValueError('Unknown premise origin')
            coordinate = coordinate_for(variable, bit)
            # Reconstruct the restriction independently of find_evidence.
            if coordinate.kind == 'state':
                op = 'le' if bit == 0 else 'ge'
                value = coordinate.index + bit
            elif coordinate.kind == 'flag':
                op = 'ne' if (bit ^ coordinate.rhs) == 0 else 'eq'
                value = coordinate.index
            else:
                raise ValueError('Unknown audited coordinate')
            expected_coordinate = {'kind': coordinate.kind, 'index': coordinate.index,
                                   'source_group': coordinate.source_group,
                                   'source_nodes': list(coordinate.source_nodes)}
            if coordinate.kind == 'flag':
                expected_coordinate['rhs'] = coordinate.rhs
            counts['mark_inspections'] += 5 + (coordinate.kind == 'flag')
            if (reason != {'origin': origin, 'variable': variable, 'value': bit,
                           'coordinate': expected_coordinate,
                           'restriction': {'op': op, 'value': value}} or
                    type(reason['coordinate']['index']) is not int or
                    type(reason['coordinate']['source_group']) is not int or
                    type(reason['restriction']['value']) is not int or
                    (coordinate.kind == 'flag' and type(reason['coordinate']['rhs']) is not int)):
                raise ValueError('The claimed restriction or source provenance is incorrect')
            return op, value

        def bound(record, side):
            counts['mark_inspections'] += 2
            if not isinstance(record, dict) or set(record) != {'value', 'reason'} or type(record['value']) is not int:
                raise ValueError('Malformed bound')
            value, reason = record['value'], record['reason']
            if not 0 <= value <= audited.cut_count - 1:
                raise ValueError('Bound lies outside the audited integer cut domain')
            if reason == {'origin': 'cut_domain', 'side': side}:
                counts['reason_records_checked'] += 1
                if value != (0 if side == 'lower' else audited.cut_count - 1):
                    raise ValueError('Incorrect global-domain bound')
            else:
                op, inferred = check_reason(reason)
                if value != inferred or op not in (('ge', 'eq') if side == 'lower' else ('le', 'eq')):
                    raise ValueError('The cited literal does not imply this bound')
            return value

        rule = proof['rule']
        counts['mark_inspections'] += 1
        if rule == 'separated_bounds':
            if set(proof) != {'rule', 'lower', 'upper'} or certificate['feasible']:
                return False
            L, U = bound(proof['lower'], 'lower'), bound(proof['upper'], 'upper')
            counts['mark_inspections'] += 2
            return L > U
        if rule == 'covered_interval':
            if set(proof) != {'rule', 'lower', 'upper', 'excluded'} or certificate['feasible']:
                return False
            L, U = bound(proof['lower'], 'lower'), bound(proof['upper'], 'upper')
            excluded = proof['excluded']
            counts['mark_inspections'] += 4
            if (L > U or not isinstance(excluded, list) or len(excluded) != U - L + 1 or
                    len(excluded) > len(commitments) + int(probe is not None)):
                return False
            for offset, item in enumerate(excluded):
                counts['mark_inspections'] += 2
                if (not isinstance(item, dict) or set(item) != {'position', 'reason'} or
                        type(item['position']) is not int or item['position'] != L + offset):
                    return False
                op, position = check_reason(item['reason'])
                if op != 'ne' or position != item['position']:
                    return False
            return True
        if rule == 'witness_cut':
            if set(proof) != {'rule', 'cut'} or not certificate['feasible']:
                return False
            cut = proof['cut']
            counts['mark_inspections'] += 2
            if type(cut) is not int or not 0 <= cut < audited.cut_count:
                return False

            def satisfies(variable, bit):
                coordinate = coordinate_for(variable, bit)
                counts['mark_inspections'] += 2
                value = (int(coordinate.index < cut) if coordinate.kind == 'state'
                         else coordinate.rhs ^ int(cut == coordinate.index))
                return value == bit

            for variable, bit in commitments.items():
                if not satisfies(variable, bit):
                    return False
            return probe is None or satisfies(probe['variable'], probe['value'])
        return False
    except (KeyError, TypeError, ValueError, IndexError, AttributeError):
        return False
    finally:
        _finish(counters, counts)


def _validate_cold_commitments(audited, commitments, counters):
    """Validate the external commitment map once; not part of a warm proof."""
    counters.update({'records': 0, 'mark_inspections': 0, 'table_bit_inspections': 0})
    if not isinstance(commitments, Mapping):
        return False
    for variable, bit in commitments.items():
        counters['records'] += 1
        counters['mark_inspections'] += 2
        if (not isinstance(variable, str) or variable not in audited.coordinates or
                type(bit) is not int or bit not in (0, 1)):
            return False
    return True


def verify_evidence(instance: Instance | dict, model: Ruler | dict, commitments: Mapping[str, int],
                    certificate: dict, probe=None, counters=None) -> bool:
    """Cold checker; the caller supplies source tables, never builder trust.

    Raw-source loading, source auditing, complete commitment validation and
    proof checking have separate counters. An already loaded Instance incurs
    no additional source-loading charge.
    """
    loading_counts, audit_counts, commitment_counts, proof_counts = {}, {}, {}, {}
    try:
        if isinstance(instance, dict):
            instance = Instance.from_dict(instance)
            loading_counts.update(instance.load_stats)
        audited = audit_ruler(instance, model, audit_counts)
        if not _validate_cold_commitments(audited, commitments, commitment_counts):
            return False
        return check_evidence(audited, commitments, certificate, probe, proof_counts)
    except (KeyError, TypeError, ValueError, IndexError, AttributeError):
        return False
    finally:
        if counters is not None:
            counters.update({'source_loading_' + k: v for k, v in loading_counts.items()})
            counters.update({'source_audit_' + k: v for k, v in audit_counts.items()})
            counters.update({'cold_commitment_validation_' + k: v for k, v in commitment_counts.items()})
            counters.update(proof_counts)


def restriction_text(reason):
    op = {'ge': '≥', 'le': '≤', 'eq': '=', 'ne': '≠'}[reason['restriction']['op']]
    return f't {op} {reason["restriction"]["value"]}'


def commitment_display(audited, commitments, counters=None):
    """O(c) display extraction, charged separately from proof finding."""
    counts, rows, holes = _counts(), [], {}
    try:
        for variable, bit in commitments.items():
            reason = _literal_reason(audited, variable, bit, 'commitment', counts)
            rows.append({'variable': variable, 'value': bit, 'rule': restriction_text(reason),
                         'coordinate': reason['coordinate']})
            if reason['restriction']['op'] == 'ne':
                holes.setdefault(reason['restriction']['value'], []).append(variable)
        return rows, [{'position': p, 'variables': names} for p, names in holes.items()]
    finally:
        _finish(counters, counts)


def evidence_lines(certificate, commitment_count):
    """Visible inference lines for an already independently checked proof."""
    proof, lines, seen = certificate['proof'], [], set()
    probe = certificate['probe']

    def premise(record):
        reason = record['reason']
        if reason['origin'] == 'cut_domain':
            text = f'Loaded theorem: integer cuts satisfy {certificate["cut_domain"][0]} ≤ t ≤ {certificate["cut_domain"][1]}.'
        else:
            coordinate = reason['coordinate']
            label = 'Additional probe' if reason['origin'] == 'probe' else 'Current commitment'
            law = (f'{reason["variable"]} = [{coordinate["index"]} < t]' if coordinate['kind'] == 'state'
                   else f'{reason["variable"]} = {coordinate["rhs"]} XOR [t = {coordinate["index"]}]')
            text = (f'{label} {reason["variable"]} = {reason["value"]}; {law} '
                    f'⇒ {restriction_text(reason)}. '
                    f'Source group {coordinate["source_group"]}: {", ".join(coordinate["source_nodes"])}.')
        if text not in seen:
            seen.add(text)
            lines.append(text)

    if proof['rule'] in ('separated_bounds', 'covered_interval'):
        premise(proof['upper'])
        premise(proof['lower'])
        L, U = proof['lower']['value'], proof['upper']['value']
        if proof['rule'] == 'separated_bounds':
            lines.append(f'These premises require {L} ≤ t ≤ {U}; {L} > {U}. No integer cut, hence no completion, satisfies them.')
        else:
            for item in proof['excluded']:
                premise({'reason': item['reason']})
            lines.append(f'Every integer in [{L}, {U}] is explicitly excluded ({U - L + 1} positions). No completion satisfies these premises.')
    else:
        extra = f' and the additional probe {probe["variable"]} = {probe["value"]}' if probe else ''
        lines.append(f't = {proof["cut"]} lies in the audited integer cut domain and satisfies all {commitment_count} current commitments{extra}.')
        lines.append('The exact source equivalence gives one completion at this cut. Other cuts may also survive; this witness does not describe all completions.')
    return lines


def source_insights(audited):
    """Before-selection consequences of the loaded theorem; O(N) at load."""
    first, last = audited.states[0], audited.states[-1]
    insights = [f'{first} ≥ {last}: the discovered state order propagates this inequality across the supplied constraints.',
                f'Before commitments there are exactly {audited.cut_count} completions, one for each integer cut 0 ≤ t ≤ {audited.cut_count - 1}.']
    flags = [(v, c) for v, c in audited.coordinates.items() if c.kind == 'flag']
    if flags:
        insights.append('Every derived flag differs from its recorded rhs only at its recorded cut. For any flags at distinct positions, at most one can differ from its rhs in a completion.')
        var, coordinate = flags[0]
        insights.append(f'{var} differs from {coordinate.rhs} exactly at t = {coordinate.index}; committing that difference selects one complete assignment.')
        other = next(((v, c) for v, c in flags[1:] if c.index != coordinate.index), None)
        if other is not None:
            v, c = other
            insights.append(f'{var} ≠ {coordinate.rhs} and {v} ≠ {c.rhs} cannot both hold: they require distinct cuts {coordinate.index} and {c.index}.')
    return insights


def verify_bundle(bundle, counters=None):
    """Check the JSON exported by /api/evidence, including selected-bit tests."""
    counts, audit_counts, commitment_counts, proof_counts = {}, {}, {}, {}
    try:
        if (bundle.get('kind') != 'cut-evidence-bundle-v1' or
                any(key not in bundle for key in ('selected', 'domain', 'selected_tests'))):
            return False
        source = Instance.from_dict(bundle['source'])
        counts.update({'source_loading_' + key: value for key, value in source.load_stats.items()})
        audited = audit_ruler(source, bundle['model'], audit_counts)
        counts.update({'source_audit_' + key: value for key, value in audit_counts.items()})
        valid_commitments = _validate_cold_commitments(audited, bundle['commitments'], commitment_counts)
        counts.update({'cold_commitment_validation_' + key: value for key, value in commitment_counts.items()})
        if not valid_commitments:
            return False
        if not check_evidence(audited, bundle['commitments'], bundle['certificate'],
                              bundle.get('probe'), proof_counts):
            return False
        counts.update(proof_counts)
        if 'selected_tests' in bundle:
            tests = bundle['selected_tests']
            if not isinstance(tests, list) or len(tests) != 2 or [item['value'] for item in tests] != [0, 1]:
                return False
            attained = []
            for item in tests:
                probe = {'variable': bundle['selected'], 'value': item['value']}
                tested = {}
                checked = check_evidence(audited, bundle['commitments'], item['certificate'], probe, tested)
                for key, value in tested.items():
                    counts['selected_' + key] = counts.get('selected_' + key, 0) + value
                if not checked:
                    return False
                if item['certificate']['feasible']:
                    attained.append(item['value'])
            if (bundle.get('domain') != attained or not isinstance(bundle['domain'], list) or
                    any(type(bit) is not int for bit in bundle['domain'])):
                return False
        return True
    except (KeyError, TypeError, ValueError, IndexError, AttributeError):
        return False
    finally:
        counts.update({'source_audit_' + key: value for key, value in audit_counts.items()})
        counts.update({'cold_commitment_validation_' + key: value for key, value in commitment_counts.items()})
        counts.update(proof_counts)
        _finish(counters, counts)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Independently check an exported cut-evidence JSON bundle.')
    parser.add_argument('certificate', type=Path)
    args = parser.parse_args(argv)
    try:
        bundle = json.loads(args.certificate.read_text())
        counters = {}
        valid = verify_bundle(bundle, counters)
        print(json.dumps({'verified': valid, 'counters': counters}, indent=2))
        return 0 if valid else 1
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    raise SystemExit(main())
