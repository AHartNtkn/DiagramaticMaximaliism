#!/usr/bin/env python3
"""Exact finite verification and reconstruction, separate from all renderers."""
from __future__ import annotations

from datetime import datetime, timezone
import itertools
import json
from pathlib import Path
import time
from build_action_sheet import derive_action, load_records, IDS

HERE=Path(__file__).resolve().parent


def verify_and_reconstruct(output_dir=HERE):
    start=time.perf_counter()
    records=load_records()
    data=derive_action(records)
    actions={x:tuple(p) for x,p in data['right_actions'].items()}
    for p in actions.values():
        assert sorted(p)==[0,1,2,3]
    comparisons=0
    for x,y in itertools.combinations(IDS,2):
        assert actions[x] != actions[y], (x,y,'indistinguishable row actions')
        comparisons+=1
    decode={p:x for x,p in actions.items()}
    compose=[]
    for x in IDS:
        row=[]
        for y in IDS:
            # Right action: first x, then y.
            composed=tuple(actions[y][actions[x][i]] for i in range(4))
            assert composed in decode
            row.append(decode[composed])
        compose.append(row)
    inverse=[]
    for x in IDS:
        inv=tuple(actions[x].index(i) for i in range(4))
        assert inv in decode
        inverse.append(decode[inv])
    model={'source':'A','elements':IDS,'operations':{
        'compose':{'arity':2,'table':compose},'inverse':{'arity':1,'table':inverse}},
        'provenance':'Reconstructed from 72 inspected native cells plus the declared group laws, through the faithful four-row right action. No private table read.'}
    def value(op,args):
        v=model['operations'][op]['table']
        for a in args: v=v[IDS.index(a)]
        return v
    for rec in records:
        assert value(rec['operation'],rec['args'])==rec['value']
    triples=0
    for x,y,z in itertools.product(IDS,repeat=3):
        assert value('compose',[value('compose',[x,y]),z]) == value('compose',[x,value('compose',[y,z])])
        triples+=1
    for x in IDS:
        assert value('compose',['a00',x])==x==value('compose',[x,'a00'])
        assert value('compose',[value('inverse',[x]),x])=='a00'==value('compose',[x,value('inverse',[x])])
    output_dir.mkdir(parents=True,exist_ok=True)
    (output_dir/'reconstructed_A.table.json').write_text(json.dumps(model,indent=2)+'\n')
    report={'time_utc':datetime.now(timezone.utc).isoformat(),'native_queries':0,
            'cached_records_read':len(records),'row_action_products_evaluated_from_cache':48,
            'permutation_checks':12,'distinct_action_pair_checks':comparisons,
            'distinct_native_actions':len(decode),'compose_cells_reconstructed':144,
            'inverse_cells_reconstructed':12,'cached_record_matches':len(records),
            'reconstructed_associativity_triples_checked':triples,
            'reconstructed_identity_equalities_checked':24,
            'reconstructed_inverse_equalities_checked':24,
            'right_actions':data['right_actions'],
            'working_move':{'x':'a06','y':'a07','composed_destinations':[actions['a07'][actions['a06'][i]] for i in range(4)],
                            'decoded_result':value('compose',['a06','a07'])},
            'wall_seconds':time.perf_counter()-start}
    (output_dir/'action_verification.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


if __name__=='__main__':
    print(json.dumps(verify_and_reconstruct(),indent=2))
