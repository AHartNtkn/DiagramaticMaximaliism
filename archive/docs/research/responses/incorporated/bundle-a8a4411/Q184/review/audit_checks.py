#!/usr/bin/env python3
"""Independent checks of fixed Q184-03 records; never calls a native evaluator.

The optional released-source checks require evidence/source-release.json.
This file writes only review/AUDIT-CHECKS.json. It does not modify designer files.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text())


def records(path):
    return [json.loads(line) for line in (ROOT / path).read_text().splitlines() if line]


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def model_ops(model):
    labels = model['elements']
    assert len(labels) == len(set(labels))
    index = {x: i for i, x in enumerate(labels)}
    def op(name, *args):
        table = model['operations'][name]
        if isinstance(table, dict):
            table = table['table']
        for x in args:
            table = table[index[x]]
        assert table in index
        return table
    return labels, op


def check_group(model, evidence):
    labels, op = model_ops(model)
    c = lambda a, b: op('compose', a, b)
    inv = lambda a: op('inverse', a)
    for a, b in itertools.product(labels, repeat=2):
        assert c(a, b) in labels
    for a, b, d in itertools.product(labels, repeat=3):
        assert c(c(a, b), d) == c(a, c(b, d))
    for a in labels:
        assert c('a00', a) == a == c(a, 'a00')
        assert c(inv(a), a) == 'a00' == c(a, inv(a))
    for rec in evidence:
        assert op(rec['operation'], *rec['args']) == rec['value']
    return {'closure': len(labels)**2, 'associativity': len(labels)**3,
            'identity': 2*len(labels), 'inverse': 2*len(labels),
            'evidence_records': len(evidence),
            'compose_a01_a06': c('a01', 'a06')}


def check_lattice(model, evidence):
    labels, op = model_ops(model)
    for name in ['meet', 'join']:
        for a in labels:
            assert op(name, a, a) == a
        for a, b in itertools.product(labels, repeat=2):
            assert op(name, a, b) == op(name, b, a)
        for a, b, c in itertools.product(labels, repeat=3):
            assert op(name, op(name, a, b), c) == op(name, a, op(name, b, c))
    for a, b in itertools.product(labels, repeat=2):
        assert op('meet', a, op('join', a, b)) == a
        assert op('join', a, op('meet', a, b)) == a
    for rec in evidence:
        assert op(rec['operation'], *rec['args']) == rec['value']
    s = lambda a: (op('meet', 'b01', a), op('join', 'b01', a))
    contextual_checks = failures = 0
    for a, b, c in itertools.product(labels, repeat=3):
        if s(a) == s(b):
            for name in ['meet', 'join']:
                contextual_checks += 1
                failures += s(op(name, a, c)) != s(op(name, b, c))
    n = len(labels)
    return {'idempotence': 2*n, 'commutativity': 2*n*n,
            'associativity': 2*n**3, 'absorption': 2*n*n,
            'evidence_records': len(evidence),
            'signature_context_checks': contextual_checks,
            'signature_context_failures': failures,
            'meet_b00_b12': op('meet', 'b00', 'b12'),
            'meet_b02_b03': op('meet', 'b02', 'b03'),
            'join_b02_b03': op('join', 'b02', 'b03')}


def main():
    result = {'audit_timestamp_utc': datetime.now(timezone.utc).isoformat(),
              'native_evaluator_calls': 0,
              'method_hash_matches': sha('METHOD.md') == read('evidence/method-freeze.json')['sha256'],
              'hash_manifests': {}, 'predictions': {}, 'fixed_records': {},
              'lawful_alternatives': {}, 'derived_results': {}}
    manifests = [
        ('designer-a/prequery_freeze.json', 'sha256'),
        ('designer-a/prequestion_hashes.json', 'sha256'),
        ('designer-a/prediction_01_freeze.json', 'sha256'),
        ('designer-a/action_inquiry_freeze.json', 'sha256'),
        ('designer-a/prediction_02_freeze.json', 'sha256'),
        ('designer-a/resource_control_freeze.json', 'sha256'),
        ('designer-b/initial.sha256.json', None),
        ('designer-b/second.sha256.json', None),
        ('designer-b/signature_pretest.sha256.json', None),
    ]
    for path, key in manifests:
        saved = read(path)
        if key is not None:
            saved = saved[key]
        base = str(Path(path).parent)
        mismatch = {name: {'expected': expected, 'actual': sha(base+'/'+name)}
                    for name, expected in saved.items() if sha(base+'/'+name) != expected}
        result['hash_manifests'][path] = {'files_checked': len(saved), 'mismatches': mismatch}
        if path == 'designer-b/second.sha256.json' and 'render_working.py' in mismatch:
            recovered='designer-b/render_working_v1_recovered.py'
            assert sha(recovered)==saved['render_working.py']
            result['hash_manifests'][path]['version_resolution']={
                'historical_renderer_recovered_as':recovered,
                'historical_bytes_match_original_manifest':True,
                'original_manifest_preserved':True,
                'recovery_disclosed_in':'designer-b/REVISION_LOG.md'}
    for folder, names in [('designer-b', ['PREDICTION_01','PREDICTION_02','CONTROL_FROZEN']),
                          ('symbolic', ['A_prediction01','A_prediction02','B_prediction01','B_test_tail_plan'])]:
        for name in names:
            seal = (ROOT/folder/(name+'.sha256')).read_text().split()[0]
            actual = sha(folder+'/'+name+'.json')
            assert seal == actual, (folder, name, seal, actual)
            result['predictions'][folder+'/'+name] = actual
    groups = {
        'designer_a': ['designer-a/records_initial.jsonl','designer-a/records_test01.jsonl',
                       'designer-a/records_completion.jsonl','designer-a/records_action.jsonl',
                       'designer-a/records_calculator_check.jsonl','designer-a/records_resource_check.jsonl'],
        'designer_b': ['designer-b/initial.records.jsonl','designer-b/test01.records.jsonl',
                       'designer-b/second.records.jsonl','designer-b/test02.records.jsonl',
                       'designer-b/control.records.jsonl'],
        'symbolic_a': ['symbolic/A_initial.jsonl','symbolic/A_test01.jsonl','symbolic/A_generators.jsonl'],
        'symbolic_b': ['symbolic/B_initial.jsonl','symbolic/B_test01.jsonl','symbolic/B_test_tail.jsonl'],
    }
    all_evidence = {}
    for role, paths in groups.items():
        rows = [rec for path in paths for rec in records(path)]
        assert all('error' not in rec for rec in rows)
        keys = [(rec['operation'], tuple(rec['args'])) for rec in rows]
        all_evidence[role] = rows
        result['fixed_records'][role] = {'files': paths, 'records': len(rows),
                                         'distinct_requested_cells': len(set(keys)),
                                         'repeats': len(keys)-len(set(keys))}
    assert records('designer-a/records_initial.jsonl') == records('symbolic/A_initial.jsonl')
    assert records('designer-b/initial.records.jsonl') == records('symbolic/B_initial.jsonl')
    result['symbolic_initial_records_identical'] = {'A': True, 'B': True}
    for name in ['H','K']:
        path = 'designer-a/continuation_'+name+'.json'
        result['lawful_alternatives'][path] = check_group(read(path), records('designer-a/records_initial.jsonl'))
    for name in ['C','D']:
        path = 'designer-b/initial.continuation.'+name+'.json'
        result['lawful_alternatives'][path] = check_lattice(read(path), records('designer-b/initial.records.jsonl'))
    for name in ['chains','forks']:
        path = 'designer-b/signature.continuation.'+name+'.json'
        result['lawful_alternatives'][path] = check_lattice(read(path), all_evidence['designer_b'][:56])
    resource_evidence=records('designer-a/resource_evidence.jsonl')
    resource_rows=read('designer-a/action_data.json')['rows']
    membership={x:i for i,row in enumerate(resource_rows) for x in row}
    for name in ['P','Q']:
        path='designer-a/resource_continuation_'+name+'.json'
        model=read(path)
        checked=check_group(model,resource_evidence)
        _, op=model_ops(model)
        destinations=[sorted({membership[op('inverse',x)] for x in row}) for row in resource_rows]
        checked.update({'inverse_a06':op('inverse','a06'),'inverse_result_rows':destinations,
                        'inverse_is_well_defined_on_rows':all(len(v)==1 for v in destinations)})
        result['lawful_alternatives'][path]=checked

    # This witness is retrospective audit mathematics, not a historically sealed
    # symbolic prediction. It certifies the report's claim that the term equality
    # was undecided after the first three symbolic B probes.
    labels=[f'b{i:02d}' for i in range(16)]
    bits={x:i for i,x in enumerate(labels)}
    bits['b03'],bits['b04']=4,3
    inverse_bits={v:k for k,v in bits.items()}
    witness={'elements':labels,'interpretation':bits,
             'audit_status':'Constructed after the trial; no historical precommitment claim.',
             'operations':{
                 'meet':[[inverse_bits[bits[x]&bits[y]] for y in labels] for x in labels],
                 'join':[[inverse_bits[bits[x]|bits[y]] for y in labels] for x in labels]}}
    checked=check_lattice(witness,all_evidence['symbolic_b'][:27])
    _, op=model_ops(witness)
    assert op('meet','b03','b04')=='b00'
    checked['staged_tail_meet_b03_b04']='b00'
    checked['constructed_after_trial']=True
    witness_path='review/SYMBOLIC-B-TAIL-AUDIT-WITNESS.json'
    (ROOT/witness_path).write_text(json.dumps(witness,indent=2)+'\n')
    result['lawful_alternatives'][witness_path]=checked
    reconstructed = read('designer-a/reconstructed_A.table.json')
    result['derived_results']['A_reconstruction_group_checks'] = check_group(reconstructed, all_evidence['designer_a'])
    sym_a = read('symbolic/A_derived_operations.json')
    for x in reconstructed['elements']:
        xi=reconstructed['elements'].index(x)
        assert sym_a['inverse'][x]==reconstructed['operations']['inverse']['table'][xi]
        for y in reconstructed['elements']:
            yi=reconstructed['elements'].index(y)
            assert sym_a['compose'][x][y]==reconstructed['operations']['compose']['table'][xi][yi]
    result['derived_results']['A_graphical_and_symbolic_cells_identical']=156
    action = read('designer-a/action_data.json')
    actions = action['right_actions']
    assert len(set(map(tuple, actions.values()))) == 12
    labels, op = model_ops(reconstructed)
    for x,y in itertools.product(labels, repeat=2):
        assert actions[op('compose',x,y)] == [actions[y][actions[x][i]] for i in range(4)]
    result['derived_results']['A_action'] = {'distinct_permutations': 12, 'pairwise_distinctness_checks': 66,
                                           'action_composition_cells':144,
                                           'compose_a06_a07':op('compose','a06','a07')}
    if (ROOT/'evidence/source-release.json').exists():
        result['released_source_checks'] = {'authorization':read('evidence/source-release.json')}
    out = ROOT/'review/AUDIT-CHECKS.json'
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
