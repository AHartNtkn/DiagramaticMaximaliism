#!/usr/bin/env python3
"""Reproduce every frozen control and prospective transfer without code edits."""
import argparse
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from freeze import sha,verify

ROOT=Path(__file__).resolve().parent


def write_json(path,value):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')


def summarize(name,bundle):
    scene_rows=[]
    csv_rows=[]
    for scene,q in zip(bundle['scenes'],bundle['quality']):
        tasks=[]
        for ti,t in enumerate(q['tasks']):
            c=bundle['comparisons'][ti]
            entry={'task':ti,'task_id':bundle['tasks'][ti]['id'],'cases':t['cases'],
                   'supported':not t['unsupported'],'total_probes':t['total'],'worst_probes':t['worst'],
                   'sequential_front':scene['id'] in c['sequential']['frontier'],
                   'joint_front':scene['id'] in c['joint']['frontier']}
            tasks.append(entry)
            csv_rows.append({'input':name,'scene':scene['id'],'substrate':scene['substrate'],
                'qualifies':scene['ledger']['qualifies'],**entry,
                **q['loss'],**{k:json.dumps(v) if type(v) is list else v
                              for k,v in q.items() if k not in ('scene','loss','tasks')}})
        scene_rows.append({'scene':scene['id'],'substrate':scene['substrate'],
            'focus':scene['focus'],'qualifies':scene['ledger']['qualifies'],
            'absorbed':scene['ledger']['absorbed'],'external':scene['ledger']['external'],
            'admitted_count':len(scene['ledger']['illegal_states']['admitted']),
            **{k:v for k,v in q.items() if k not in ('scene','tasks')},'tasks':tasks})
    return {'input':name,'structural':bundle['structural'],'scenes':scene_rows,
            'comparisons':bundle['comparisons']},csv_rows


def reproduce(destination,run_tests=True):
    destination=Path(destination).resolve()
    destination.mkdir(parents=True,exist_ok=True)
    frozen=ROOT/'freeze.json'
    before=verify(frozen) if frozen.exists() else None
    evidence={'status':'running','freeze_before':before,'inputs':[]}
    try:
        # Regenerate developmental fixtures separately; never overwrite a frozen input.
        with tempfile.TemporaryDirectory(prefix='q55r2-fixtures-') as directory:
            run=subprocess.run([sys.executable,str(ROOT/'fixtures.py'),'--out',directory],
                               capture_output=True,text=True,check=True,timeout=180)
            evidence['fixture_generation']=json.loads(run.stdout)
            manifest=json.loads((ROOT/'test_inputs.json').read_text())
            for entry in manifest['fixtures']:
                if (Path(directory)/entry['input']).read_bytes()!=(ROOT/entry['input']).read_bytes():
                    raise AssertionError('fixture changed: '+entry['input'])
            if (Path(directory)/'test_inputs.json').read_bytes()!=(ROOT/'test_inputs.json').read_bytes():
                raise AssertionError('fixture expectation manifest changed')
        from synth import synthesize,write_outputs
        from checker import check
        from evaluate import OBSERVATIONS
        if json.loads((ROOT/'observations.json').read_text()) != OBSERVATIONS:
            raise AssertionError('observation file differs from evaluator contract')
        paths=[ROOT/e['input'] for e in manifest['fixtures']]
        paths.extend(sorted((ROOT/'inputs').glob('transfer*.json')))
        if len({p.stem for p in paths})!=len(paths):
            raise ValueError('duplicate input basename')
        raws,bundles,summaries,rows={},{},[],[]
        for path in paths:
            raw=json.loads(path.read_text())
            bundle=synthesize(raw)
            checked=check(raw,bundle,OBSERVATIONS)
            if checked.get('accepted') is not True:
                raise AssertionError('checker rejected '+path.stem)
            write_outputs(bundle,destination/path.stem)
            write_json(destination/path.stem/'verification.json',checked)
            raws[path.stem],bundles[path.stem]=raw,bundle
            summary,newrows=summarize(path.stem,bundle)
            summaries.append(summary);rows.extend(newrows)
            evidence['inputs'].append({'input':path.relative_to(ROOT).as_posix(),
                'sha256':sha(path),'accepted':True,'scenes':len(bundle['scenes']),
                'qualifying':sum(s['ledger']['qualifies'] for s in bundle['scenes']),
                'bundle_sha256':sha(destination/path.stem/'bundle.json'),
                'transfer':path.stem.startswith('transfer')})
        write_json(destination/'summary.json',{'inputs':summaries})
        if rows:
            out=io.StringIO(newline='')
            writer=csv.DictWriter(out,fieldnames=list(rows[0]))
            writer.writeheader();writer.writerows(rows)
            (destination/'summary.csv').write_text(out.getvalue())
        if run_tests:
            from test_pipeline import run_validation,verify_isolation,ValidationContext
            evidence['pipeline']=run_validation(raws,bundles)
            transfer_names=[p.stem for p in paths if p.stem.startswith('transfer')]
            if transfer_names:
                evidence['transfer_isolation']=verify_isolation(ValidationContext(raws,bundles),transfer_names)
        evidence['counts']={'inputs':len(paths),'scenes':sum(len(b['scenes']) for b in bundles.values()),
            'tasks':sum(len(b['tasks']) for b in bundles.values()),
            'task_assignments':sum(t['cases'] for b in bundles.values() for t in b['quality'][0]['tasks']),
            'supported_scene_assignments':sum(t['cases'] for b in bundles.values() for q in b['quality']
                                              for t in q['tasks'] if not t['unsupported']),
            'law_entries':sum(len(s['ledger']['absorbed'])+len(s['ledger']['external'])
                              for b in bundles.values() for s in b['scenes'])}
        evidence['status']='passed'
    except Exception as e:
        evidence['status']='failed'
        evidence['error']={'type':type(e).__name__,'message':str(e)}
        raise
    finally:
        if before is not None:
            after=verify(frozen)
            if after!=before:
                raise AssertionError('freeze changed during reproduction')
            evidence['freeze_after']=after
        write_json(destination/'validation.json',evidence)
    return evidence


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results',type=Path,default=ROOT/'results')
    p.add_argument('--skip-pipeline-tests',action='store_true')
    args=p.parse_args()
    result=reproduce(args.results,not args.skip_pipeline_tests)
    print(json.dumps({'status':result['status'],**result['counts'],
                      'freeze_verified':result.get('freeze_after') is not None}))


if __name__=='__main__':
    main()
