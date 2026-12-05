#!/usr/bin/env python3
"""Audit cached history and freezes; never call a native evaluator."""
from __future__ import annotations

from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import time

HERE=Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    started=time.perf_counter()
    phases=[('initial',24),('test01',1),('completion',11),('action',36),
            ('calculator_check',1),('resource_check',1)]
    events=[json.loads(line) for line in (HERE/'native_ledger.jsonl').read_text().splitlines()]
    offset=0
    records=[]
    for name,count in phases:
        requests=json.loads((HERE/f'requests_{name}.json').read_text())
        got=[json.loads(line) for line in (HERE/f'records_{name}.jsonl').read_text().splitlines()]
        assert len(requests)==len(got)==count
        for i,(request,record) in enumerate(zip(requests,got)):
            event=events[offset+i]
            assert event['role']=='designer_a' and event['source']=='A'
            assert event['request_number']==offset+i+1
            assert event['request']==request and event['record']==record
            assert 'error' not in record
        offset+=count
        records.extend(got)
    assert offset==len(events)==74
    distinct={(r['operation'],tuple(r['args'])) for r in records}
    assert len(distinct)==73
    frozen_names=['prequery_freeze.json','prequestion_hashes.json','prediction_01_freeze.json',
                  'action_inquiry_freeze.json','prediction_02_freeze.json','resource_control_freeze.json']
    freeze_checks={}
    for name in frozen_names:
        manifest=json.loads((HERE/name).read_text())
        matches={filename:sha(HERE/filename)==expected for filename,expected in manifest['sha256'].items()}
        assert all(matches.values()),(name,matches)
        freeze_checks[name]=len(matches)
    model=json.loads((HERE/'reconstructed_A.table.json').read_text())
    index={x:i for i,x in enumerate(model['elements'])}
    for record in records:
        val=model['operations'][record['operation']]['table']
        for x in record['args']:val=val[index[x]]
        assert val==record['value']
    report={'time_utc':datetime.now(timezone.utc).isoformat(),'native_queries':0,
            'native_requests_in_history':len(events),'distinct_native_cells':len(distinct),
            'distinct_compose_cells':sum(op=='compose' for op,_ in distinct),
            'distinct_inverse_cells':sum(op=='inverse' for op,_ in distinct),
            'repeated_native_requests':len(events)-len(distinct),'remaining_native_budget':128-len(events),
            'literal_record_file_lines_parsed':len(records),'copied_ledger_events_parsed':len(events),
            'literal_record_matches_against_reconstruction':len(records),
            'freeze_file_hash_checks':freeze_checks,
            'sum_recorded_native_evaluation_wall_seconds':sum(e['evaluation_wall_seconds'] for e in events),
            'first_native_request_utc':events[0]['timestamp_utc'],
            'last_native_request_utc':events[-1]['timestamp_utc'],
            'source_generator_or_private_native_table_read':False,
            'audit_wall_seconds':time.perf_counter()-started}
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
