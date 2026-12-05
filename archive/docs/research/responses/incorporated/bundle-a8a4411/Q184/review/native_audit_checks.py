#!/usr/bin/env python3
"""Check released committed tables offline; do not call sources/query.py.

This is post-prediction review, not either investigator's acquisition phase.
Native-table evaluations are counted separately from new evaluator requests.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT/path).read_text())


def records(path):
    return [json.loads(line) for line in (ROOT/path).read_text().splitlines() if line]


def digest(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()


def main():
    release=read('evidence/source-release.json')
    assert 'v3_audit' in release['authorized_readers']
    authorized=set(release['authorized_files'])
    commitments=read('sources/commitments.json')
    tables={}
    counts=Counter()
    sections={}
    for source in ['A','B']:
        path=f'custodian/private/{source}.table.json'
        assert path in authorized
        assert digest(path)==commitments['native_table_sha256'][source]
        tables[source]=read(path)
    indices={s:{x:i for i,x in enumerate(t['elements'])} for s,t in tables.items()}
    def native(source,operation,*args):
        counts[source]+=1
        table=tables[source]['operations'][operation]['table']
        for x in args:
            table=table[indices[source][x]]
        assert table in indices[source]
        return table
    def mark(section, before):
        sections[section]={s:counts[s]-before[s] for s in tables}
    result={'audit_timestamp_utc':datetime.now(timezone.utc).isoformat(),
            'source_release_utc':release['released_utc'],
            'native_evaluator_requests':0,
            'loaded_committed_native_cells':668,
            'committed_table_hashes_match':True,
            'record_files':{},'native_laws':{},'A_reconstructions':{},'ledger_checks':{}}

    before=counts.copy()
    ids=tables['A']['elements']
    c=lambda x,y:native('A','compose',x,y)
    inv=lambda x:native('A','inverse',x)
    for x,y in itertools.product(ids,repeat=2):
        assert c(x,y) in ids
    for x,y,z in itertools.product(ids,repeat=3):
        assert c(c(x,y),z)==c(x,c(y,z))
    for x in ids:
        assert c('a00',x)==x==c(x,'a00')
        assert c(inv(x),x)=='a00'==c(x,inv(x))
    result['native_laws']['A']={'closure_cells':144,'associativity_triples':1728,
                               'identity_equalities':24,'inverse_equalities':24}
    mark('native_A_declared_laws',before)

    before=counts.copy()
    ids=tables['B']['elements']
    m=lambda x,y:native('B','meet',x,y)
    j=lambda x,y:native('B','join',x,y)
    for f in [m,j]:
        for x in ids:
            assert f(x,x)==x
        for x,y in itertools.product(ids,repeat=2):
            assert f(x,y)==f(y,x)
        for x,y,z in itertools.product(ids,repeat=3):
            assert f(f(x,y),z)==f(x,f(y,z))
    for x,y in itertools.product(ids,repeat=2):
        assert m(x,j(x,y))==x
        assert j(x,m(x,y))==x
    result['native_laws']['B']={'idempotence_equalities':32,'commutativity_equalities':512,
                               'associativity_triples':8192,'absorption_equalities':512}
    mark('native_B_declared_laws',before)

    before=counts.copy()
    record_paths=sorted((ROOT/'designer-a').glob('records_*.jsonl'))
    record_paths+=sorted((ROOT/'designer-b').glob('*.records.jsonl'))
    record_paths+=[ROOT/'symbolic'/p for p in ['A_initial.jsonl','A_test01.jsonl','A_generators.jsonl',
                                            'B_initial.jsonl','B_test01.jsonl','B_test_tail.jsonl']]
    for path in record_paths:
        rows=records(str(path.relative_to(ROOT)))
        for rec in rows:
            assert 'error' not in rec
            assert native(rec['source'],rec['operation'],*rec['args'])==rec['value']
        result['record_files'][str(path.relative_to(ROOT))]=len(rows)
    mark('fixed_record_cells_against_native_tables',before)

    before=counts.copy()
    graphical=read('designer-a/reconstructed_A.table.json')
    symbolic=read('symbolic/A_derived_operations.json')
    ids=tables['A']['elements']
    for xi,x in enumerate(ids):
        for yi,y in enumerate(ids):
            v=native('A','compose',x,y)
            assert graphical['operations']['compose']['table'][xi][yi]==v
            assert symbolic['compose'][x][y]==v
        v=native('A','inverse',x)
        assert graphical['operations']['inverse']['table'][xi]==v
        assert symbolic['inverse'][x]==v
    result['A_reconstructions']={'graphical_native_cell_equalities':156,
                                'symbolic_native_cell_equalities':156,
                                'native_values_loaded_for_these_comparisons':156}
    mark('both_A_reconstructions_against_native',before)

    before=counts.copy()
    s=lambda x:(m('b01',x),j('b01',x))
    assert s('b02')==s('b03')==('b00','b04')
    assert m('b02','b03')=='b00'
    assert j('b02','b03')=='b04'
    assert s(m('b02','b02'))!=s(m('b03','b02'))
    assert s(j('b02','b02'))!=s(j('b03','b02'))
    assert m('b01',j('b02','b03'))=='b01'
    assert j(m('b01','b02'),m('b01','b03'))=='b00'
    assert m('b03',j('b01','b02'))=='b03'
    assert j(m('b03','b01'),m('b03','b02'))=='b00'
    result['B_conclusions']={'graphical_signature_meet_failure':True,
                             'graphical_signature_join_failure':True,
                             'graphical_distributivity_counterexample':True,
                             'symbolic_distributivity_counterexample':True}
    mark('B_reported_native_consequences',before)

    ledger_release_path=ROOT/'evidence/ledger-release.json'
    if ledger_release_path.exists():
        ledger_release=read('evidence/ledger-release.json')
        assert 'v3_audit' in ledger_release['authorized_readers']
        authorized.update(ledger_release['authorized_files'])
        result['ledger_release_utc']=ledger_release['released_utc']
    ledger_authorized=any(p in authorized for p in ['custodian/ledgers/*.jsonl','custodian/ledgers'])
    if ledger_authorized:
        before=counts.copy()
        ledger_events={}
        for path in sorted((ROOT/'custodian/ledgers').glob('*.jsonl')):
            events=records(str(path.relative_to(ROOT)))
            ledger_events[path.name]=events
            seen=set()
            repeats=0
            errors=Counter()
            values=0
            for ordinal,event in enumerate(events,1):
                assert event['request_number']==ordinal
                assert event['cell_budget']==128
                rec=event['record']
                req=event['request']
                source=event['source']
                expected_error=None
                if ordinal>128:
                    expected_error='cell_budget_exhausted'
                elif not isinstance(req,dict) or set(req)!={'operation','args'}:
                    expected_error='request_requires_exactly_operation_and_args'
                elif not isinstance(req['operation'],str) or req['operation'] not in tables[source]['operations']:
                    expected_error='unknown_operation'
                elif not isinstance(req['args'],list) or len(req['args'])!=tables[source]['operations'][req['operation']]['arity']:
                    expected_error='wrong_arity'
                elif any(not isinstance(x,str) or x not in indices[source] for x in req['args']):
                    expected_error='unknown_native_identifier'
                if expected_error is not None:
                    assert rec=={'source':source,'request':req,'error':expected_error}
                    errors[expected_error]+=1
                else:
                    expected={'source':source,'operation':req['operation'],'args':req['args'],
                              'value':native(source,req['operation'],*req['args'])}
                    assert rec==expected
                    values+=1
                key=json.dumps(req,sort_keys=True,separators=(',',':'))
                repeats+=key in seen
                seen.add(key)
            if path.name.startswith(('designer_','symbolic_')):
                assert len(events)<=128 and not errors
            result['ledger_checks'][path.name]={'requests':len(events),'repeated_requests':repeats,
                                                'successful_native_values':values,'error_responses':dict(errors),
                                                'first_timestamp':events[0]['timestamp_utc'] if events else None,
                                                'last_timestamp':events[-1]['timestamp_utc'] if events else None,
                                                'every_response_matches_interface_and_committed_table':True}
        mark('ledger_record_cells_against_native_tables',before)
        result['chronology_checks']={}
        sequence=[
            ('designer-a/prequery_freeze.json','time_utc','designer_a--A.jsonl',1,24,False),
            ('designer-a/prediction_01_freeze.json','time_utc','designer_a--A.jsonl',25,1,False),
            ('designer-a/action_inquiry_freeze.json','time_utc','designer_a--A.jsonl',37,36,False),
            ('designer-a/prediction_02_freeze.json','time_utc','designer_a--A.jsonl',73,1,False),
            ('designer-a/resource_control_freeze.json','time_utc','designer_a--A.jsonl',74,1,True),
            ('designer-b/INITIAL_FROZEN.json','frozen_utc','designer_b--B.jsonl',1,24,False),
            ('designer-b/PREDICTION_01.json','frozen_utc','designer_b--B.jsonl',25,4,False),
            ('designer-b/PREDICTION_02.json','frozen_utc','designer_b--B.jsonl',57,2,False),
            ('designer-b/CONTROL_FROZEN.json','frozen_utc','designer_b--B.jsonl',59,1,True),
            ('symbolic/A_prediction01.json','timestamp_utc','symbolic_a--A.jsonl',25,1,False),
            ('symbolic/A_prediction02.json','timestamp_utc','symbolic_a--A.jsonl',26,7,False),
            ('symbolic/B_prediction01.json','timestamp_utc','symbolic_b--B.jsonl',25,3,False),
            ('symbolic/B_test_tail_plan.json','timestamp_utc','symbolic_b--B.jsonl',28,1,False),
        ]
        for path,timekey,ledger,start,length,expected_repeat in sequence:
            stamp=read(path)[timekey]
            events=ledger_events[ledger]
            next_stamp=events[start-1]['timestamp_utc']
            assert datetime.fromisoformat(stamp)<datetime.fromisoformat(next_stamp)
            key=lambda event:json.dumps(event['request'],sort_keys=True,separators=(',',':'))
            old={key(event) for event in events[:start-1]}
            previously_queried=[key(event) in old for event in events[start-1:start-1+length]]
            assert all(repeated==expected_repeat for repeated in previously_queried)
            result['chronology_checks'][path]={
                'freeze_utc':stamp,'next_request_ordinal':start,
                'next_request_utc':next_stamp,'batch_length':length,
                'frozen_before_next_request':True,
                'every_test_cell_previously_queried':expected_repeat}
    else:
        result['ledger_status']='Not read: durable release does not authorize ledgers.'
    result['direct_loaded_native_table_evaluations_by_phase']=sections
    result['direct_loaded_native_table_evaluations_total']=dict(counts)
    result['new_native_oracle_calls']=0
    (ROOT/'review/NATIVE-AUDIT-CHECKS.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
