"""Run one post-freeze claim, retaining its first attempt without code changes."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import argparse
import freeze

ROOT=Path(__file__).resolve().parent

def canonical(value): return json.dumps(value,sort_keys=True,separators=(',',':'))
def utc_now(): return datetime.now(timezone.utc).isoformat()
def date(value):
    parsed=datetime.fromisoformat(value)
    if parsed.tzinfo is None: raise ValueError('audit timestamp needs an explicit timezone')
    return parsed

def expected_gallery_bundle(root=ROOT):
    root=Path(root); items=json.loads((root/'results/bundle.json').read_text())['items']
    selection=json.loads((root/'blind/selection.json').read_text())
    claim=json.loads((root/'blind/claim.json').read_text()); result=json.loads((root/'blind/result.json').read_text())
    return {'schema':'q62.bundle.v1','items':items+[{'id':'D01','family':'D','title':selection['title'],
            'claim':claim,'result':result}]}

def run(replay=False,root=ROOT):
    root=Path(root); before=freeze.verify(root); directory=root/'blind'
    selection_path=directory/'selection.json'; claim_path=directory/'claim.json'
    selection_bytes=selection_path.read_bytes(); claim_bytes=claim_path.read_bytes()
    selection=json.loads(selection_bytes); claim=json.loads(claim_bytes)
    source_sha=hashlib.sha256(claim_bytes).hexdigest(); selection_sha=hashlib.sha256(selection_bytes).hexdigest(); start=utc_now()
    if selection.get('manifest_sha256')!=before['manifest_sha256']: raise ValueError('selection did not bind this frozen implementation')
    if selection.get('claim_sha256')!=source_sha: raise ValueError('claim differs from the input sealed at selection')
    if not date(before['created_at'])<=date(selection['selected_at'])<=date(start): raise ValueError('selection timestamp outside freeze-to-run interval')
    training=json.loads((root/'claims/training.json').read_text())['items']
    if any(canonical(item['claim'])==canonical(claim) for item in training): raise ValueError('holdout repeats a training input')
    if not all(selection.get(k) for k in ['excluded_class','exclusion_reason','title']): raise ValueError('missing excluded-class accounting')
    bound={'manifest_sha256':before['manifest_sha256'],'selection_sha256':selection_sha,'claim_sha256':source_sha}
    if replay:
        attempt=json.loads((directory/'attempt.json').read_text()); original=json.loads((directory/'run.json').read_text())
        if any(attempt.get(k)!=v or original.get(k)!=v for k,v in bound.items()): raise ValueError('attempt or run source binding changed')
        if original.get('status')=='execution_error': raise ValueError('the retained first attempt failed to execute')
        if original.get('started_at')!=attempt.get('started_at'): raise ValueError('run does not correspond to the first attempt')
        if not date(selection['selected_at'])<=date(original['started_at'])<=date(original['finished_at'])<=date(start): raise ValueError('original run chronology is invalid')
        if original.get('result_sha256')!=freeze.digest(directory/'result.json'): raise ValueError('archived result bytes changed')
    else:
        if (directory/'run.json').exists(): raise ValueError('holdout already recorded; use --replay')
        attempt={'schema':'q62.holdout-attempt.v1','started_at':start,**bound}
        with (directory/'attempt.json').open('x') as f:
            json.dump(attempt,f,indent=2); f.write('\n')
    try:
        with tempfile.TemporaryDirectory(prefix='q62-blind-check-') as tmp:
            p=Path(tmp); (p/'claim.json').write_bytes(claim_bytes)
            process=subprocess.run([sys.executable,str(root/'engine.py'),str(p/'claim.json')],cwd=root,capture_output=True,text=True)
            if process.returncode: raise RuntimeError('frozen engine failed: '+process.stderr)
            record=json.loads(process.stdout)
            shutil.copy2(root/'checker.py',p/'checker.py'); (p/'result.json').write_text(json.dumps(record))
            checked=subprocess.run([sys.executable,'-I','checker.py','result.json','--claim','claim.json'],cwd=p,capture_output=True,text=True)
            if checked.returncode not in (0,2): raise RuntimeError('isolated holdout rejection: '+checked.stdout+checked.stderr)
            receipt=json.loads(checked.stdout)
        after=freeze.verify(root)
        if before['manifest_sha256']!=after['manifest_sha256'] or source_sha!=freeze.digest(claim_path) or selection_sha!=freeze.digest(selection_path):
            raise ValueError('frozen inputs changed during holdout')
        report={'schema':'q62.holdout-run.v1','started_at':start,'finished_at':utc_now(),**bound,
          'engine_returncode':process.returncode,'engine_stderr':process.stderr,'status':record['status'],
          'checker_returncode':checked.returncode,'checker_receipt':receipt,
          'frozen_before_and_after':True,'postselection_source_changes':0}
        if replay:
            old=json.loads((directory/'result.json').read_text())
            if canonical(old)!=canonical(record): raise ValueError('frozen holdout replay differs from original result')
            for key in ['engine_returncode','engine_stderr','status','checker_returncode','checker_receipt','frozen_before_and_after','postselection_source_changes']:
                if canonical(original.get(key))!=canonical(report[key]): raise ValueError('original run receipt mismatch: '+key)
            return {'replay_verified':True,**report}
        with (directory/'result.json').open('x') as f:
            json.dump(record,f,indent=2); f.write('\n')
        report['result_sha256']=freeze.digest(directory/'result.json')
        with (directory/'run.json').open('x') as f:
            json.dump(report,f,indent=2); f.write('\n')
        return report
    except Exception as error:
        if not replay and not (directory/'run.json').exists():
            with (directory/'run.json').open('x') as f:
                json.dump({'schema':'q62.holdout-run.v1','started_at':start,'finished_at':utc_now(),**bound,
                           'status':'execution_error','error':str(error)},f,indent=2); f.write('\n')
        raise

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--replay',action='store_true'); a=p.parse_args()
    print(json.dumps(run(a.replay),indent=2))

if __name__=='__main__': main()
