#!/usr/bin/env python3
"""Literal ordered evaluation; no derived mathematical feature is an input."""
import csv
import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent

def module(subject):
    spec=importlib.util.spec_from_file_location('native_'+subject, ROOT/'source-copy'/subject/'evaluator.py')
    result=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

def serial(x):
    if isinstance(x,Fraction): return str(x)
    if isinstance(x,dict): return {k:serial(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)): return [serial(v) for v in x]
    return x

def main():
    A=module('A');B=module('B')
    p=ROOT/'probes';p.mkdir(exist_ok=True)
    records=[]
    for x in A.ELEMENTS:
        records.append({'sequence':len(records)+1,'source':'A','operation':'entries','arguments':[x],'result':list(A.entries(x))})
    with (ROOT/'source-copy/A/elements.csv').open() as f:
        rows=list(csv.reader(f))[1:]
    assert [[r['arguments'][0],*r['result']] for r in records]==[[int(x) for x in row] for row in rows]
    for name,fn,csvname in [('add',A.add,'addition.csv'),('multiply',A.multiply,'multiplication.csv')]:
        table=[]
        for x in A.ELEMENTS:
            row=[]
            for y in A.ELEMENTS:
                z=fn(x,y);row.append(z)
                records.append({'sequence':len(records)+1,'source':'A','operation':name,'arguments':[x,y],'result':z})
            table.append(row)
        with (ROOT/'source-copy/A'/csvname).open() as f:
            stored=list(csv.reader(f))
        assert table==[[int(x) for x in row[1:]] for row in stored[1:]]
        assert [int(x) for x in stored[0][1:]]==list(A.ELEMENTS)
        assert [int(row[0]) for row in stored[1:]]==list(A.ELEMENTS)
    with (p/'A-literal.jsonl').open('w') as f:
        for r in records:f.write(json.dumps(r,separators=(',',':'))+'\n')
    with (ROOT/'source-copy/B/measurements.csv').open() as f:
        measurements=list(csv.DictReader(f))
    with (ROOT/'source-copy/B/experiments.csv').open() as f:
        experiments=list(csv.DictReader(f))
    brecords=[]
    for e in B.EXPERIMENTS:
        r=B.evaluate(e)
        assert [Fraction(experiments[e]['s_'+str(v)]) for v in B.BOUNDARY]==r['boundary']
        for prefix,key,indices in [('t','temperature',B.VERTICES),('j','current',range(18)),('q','injection',B.BOUNDARY)]:
            assert [Fraction(measurements[e][prefix+'_'+str(i)]) for i in indices]==r[key]
        brecords.append({'sequence':len(brecords)+1,'source':'B','operation':'experiment','arguments':[e],'result':serial(r)})
    with (p/'B-literal.jsonl').open('w') as f:
        for r in brecords:f.write(json.dumps(r,separators=(',',':'))+'\n')
    summary={'A':{'entry_projections':16,'add_evaluations':256,'multiply_evaluations':256,'table_mismatches':0},'B':{'complete_equilibrium_evaluations':64,'table_mismatches':0},'probe_order':'A entries; A addition lexicographic pairs; A multiplication lexicographic pairs; B increasing experiment identifiers'}
    (p/'literal-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary))
    print('A multiplication literal table:')
    print((ROOT/'source-copy/A/multiplication.csv').read_text())
    print('B literal evaluations e=0,...,7:')
    for r in brecords[:8]: print(json.dumps(r,separators=(',',':')))

if __name__=='__main__':main()
