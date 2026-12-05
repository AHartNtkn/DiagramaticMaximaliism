#!/usr/bin/env python3
"""Independent exact audit of source B, without importing either evaluator or designer.

The public native measurement table is checked against the defining equations.
Derived checks use its six basis experiments. These are reviewer deductions,
not inputs supplied to the applying designer.
"""
from fractions import Fraction as Q
from pathlib import Path
import csv
import json

ROOT=Path(__file__).resolve().parents[1]
B=(0,1,2,9,10,11)
J=(3,4,5,6,7,8)


def main():
    src=ROOT/'sources'/'B'
    with (src/'edges.csv').open() as f:
        edges=[(int(r['u']),int(r['v']),Q(r['conductance'])) for r in csv.DictReader(f)]
    with (src/'measurements.csv').open() as f:
        records=list(csv.DictReader(f))
    assert len(records)==64 and len(edges)==18
    adjacent={v:set() for v in range(12)}
    for u,v,c in edges:
        assert c>0;adjacent[u].add(v);adjacent[v].add(u)
    reached={0};todo=[0]
    while todo:
        for w in adjacent[todo.pop()]:
            if w not in reached:reached.add(w);todo.append(w)
    assert len(reached)==12
    current_checks=interior_checks=injection_checks=boundary_checks=0
    for e,r in enumerate(records):
        assert int(r['experiment_id'])==e
        t=[Q(r[f't_{v}']) for v in range(12)]
        net=[Q(0) for _ in range(12)]
        for k,(u,v,c) in enumerate(edges):
            value=c*(t[u]-t[v]);assert value==Q(r[f'j_{k}'])
            current_checks+=1;net[u]+=value;net[v]-=value
        for v in J:assert net[v]==0;interior_checks+=1
        for i,v in enumerate(B):
            assert t[v]==((e>>i)&1);boundary_checks+=1
            assert net[v]==Q(r[f'q_{v}']);injection_checks+=1
    numerical=[k for k in records[0] if k!='experiment_id']
    linear_checks=0
    for e,r in enumerate(records):
        for field in numerical:
            predicted=sum((Q(records[1<<i][field]) for i in range(6) if (e>>i)&1),Q(0))
            assert predicted==Q(r[field]);linear_checks+=1
    response=[[Q(records[1<<j][f'q_{b}']) for j in range(6)] for b in B]
    harmonic=[[Q(records[1<<j][f't_{v}']) for j in range(6)] for v in range(12)]
    assert all(response[i][j]==response[j][i] for i in range(6) for j in range(6))
    assert all(sum(row,Q(0))==0 for row in response)
    assert all(response[i][j]<0 for i in range(6) for j in range(6) if i!=j)
    assert all(sum(row,Q(0))==1 and all(x>=0 for x in row) for row in harmonic)
    energy_checks=0
    for e,r in enumerate(records):
        s=[Q((e>>i)&1) for i in range(6)];t=[Q(r[f't_{v}']) for v in range(12)]
        edge_energy=sum((c*(t[u]-t[v])**2 for u,v,c in edges),Q(0))
        boundary_work=sum((s[i]*Q(r[f'q_{b}']) for i,b in enumerate(B)),Q(0))
        assert edge_energy==boundary_work;energy_checks+=1
    stringify=lambda rows:[[str(x) for x in row] for row in rows]
    report={'passed':True,'source_read':'public sources/B only; no evaluator, designer or sealed-author imports',
            'connected_vertices':len(reached),'native_records_checked':64,
            'native_equation_checks':{'edge_current':current_checks,'interior_balance':interior_checks,
                                      'boundary_prescription':boundary_checks,'boundary_injection':injection_checks},
            'linear_reconstruction_checks':linear_checks,'energy_identity_checks':energy_checks,
            'boundary_response_matrix':stringify(response),'harmonic_extension_rows':stringify(harmonic),
            'new_full_native_model_evaluations':0,
            'work_scope':'Checks existing exact native records and deductions from them; arithmetic and record inspections are additional reviewer work.'}
    out=ROOT/'independent'/'network-audit.json';out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('boundary_response_matrix','harmonic_extension_rows')},indent=2))


if __name__=='__main__':main()
