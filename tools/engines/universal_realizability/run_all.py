#!/usr/bin/env python3
"""Reproduce the exact fragment, isolated verification, and offline explorer."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify_freeze(required=False):
    file=ROOT/'freeze-manifest.json'
    if not file.exists():
        if required:raise ValueError('freeze manifest required')
        return {'present':False}
    data=json.loads(file.read_text())
    required={str(p.relative_to(ROOT)) for p in list(ROOT.glob('*.py'))+list(ROOT.glob('*.js'))}
    required|={'SCHEMA.md','fixtures/algebra.json','fixtures/convex.json','fixtures/interactive.json','fixtures/cohomology.json'}
    if data.get('schema')!='q83.freeze/1' or set(data.get('files',{}))!=required:
        raise ValueError('freeze manifest does not cover the complete required inventory')
    for name,expected in data['files'].items():
        path=(ROOT/name).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file() or sha(path)!=expected:
            raise ValueError('frozen file mismatch: '+name)
    return {'present':True,'files':len(data['files']),'manifest_sha256':sha(file)}

def run(command,name,logs):
    proc=subprocess.run(command,cwd=ROOT,capture_output=True,text=True)
    (logs/(name+'.txt')).write_text(proc.stdout+proc.stderr)
    if proc.returncode:
        raise RuntimeError(name+' failed:\n'+proc.stdout+proc.stderr)
    return {'command':command,'exit_code':proc.returncode,'stdout':proc.stdout.strip(),'stderr':proc.stderr.strip()}

def verify_holdout(freeze,fixtures):
    manifest=json.loads((ROOT/'freeze-manifest.json').read_text())
    receipt=json.loads((ROOT/'holdout-receipt.json').read_text())
    name=receipt['input_file'];relative=Path(name)
    if relative.is_absolute() or len(relative.parts)!=2 or relative.parts[0]!='fixtures' or relative.suffix!='.json' or str(relative)!=name:
        raise ValueError('holdout must name a direct relative fixture path')
    if name in manifest['files']:
        raise ValueError('holdout receipt names a pre-freeze known fixture')
    added={str(p.relative_to(ROOT)) for p in fixtures if str(p.relative_to(ROOT)) not in manifest['files']}
    if added!={name}:raise ValueError('holdout receipt must bind the unique post-freeze fixture')
    if receipt['frozen_manifest_sha256']!=freeze['manifest_sha256']:raise ValueError('holdout used a different frozen manifest')
    if sha(ROOT/relative)!=receipt['input_file_sha256']:raise ValueError('holdout input changed after first run')
    if type(receipt['first_run_exit_code']) is not int or receipt['first_run_exit_code']!=0:raise ValueError('post-freeze first run did not pass')
    chronology=[datetime.fromisoformat(value) for value in (manifest['created_utc'],receipt['selected_utc'],receipt['first_run_started_utc'])]
    if any(value.tzinfo is None for value in chronology) or not chronology[0]<=chronology[1]<=chronology[2]:
        raise ValueError('invalid recorded freeze/selection/execution chronology')
    return receipt

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-holdout',action='store_true')
    args=parser.parse_args()
    freeze=verify_freeze(args.require_holdout)
    fixtures=sorted((ROOT/'fixtures').glob('*.json'))
    if len(fixtures)<4:raise ValueError('four known fixtures required')
    if args.require_holdout:
        verify_holdout(freeze,fixtures)
        if len(fixtures)<5:raise ValueError('fifth fixture required')
    logs=ROOT/'verification';logs.mkdir(exist_ok=True)
    reports=ROOT/'reports';reports.mkdir(exist_ok=True)
    out={'scope':'verified finite/rational fragment, not affirmative completion of original universal specification','freeze':freeze,'inputs':[]}
    with tempfile.TemporaryDirectory() as temp:
        isolated=Path(temp)
        shutil.copy2(ROOT/'checker.py',isolated/'checker.py')
        for fixture in fixtures:
            report=reports/fixture.name
            producer=run([sys.executable,str(ROOT/'kernel.py'),str(fixture),str(report)],'produce-'+fixture.stem,logs)
            shutil.copy2(fixture,isolated/'input.json');shutil.copy2(report,isolated/'report.json')
            checked=run([sys.executable,'-I',str(isolated/'checker.py'),str(isolated/'input.json'),str(isolated/'report.json')],'check-'+fixture.stem,logs)
            out['inputs'].append({'file':fixture.name,'sha256':sha(fixture),'producer':producer,'isolated_checker':json.loads(checked['stdout'])})
    out['unit_tests']=run([sys.executable,'-m','unittest','discover','-v'],'python-tests',logs)
    out['compiler']=run([sys.executable,str(ROOT/'compiler.py')],'compiler',logs)
    out['node_tests']=run(['node',str(ROOT/'test_explorer.js')],'node-tests',logs)
    out['freeze_after']=verify_freeze(args.require_holdout)
    if out['freeze_after']!=freeze:raise ValueError('freeze manifest changed during verification')
    out['passed']=True
    (ROOT/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'passed':True,'fixture_count':len(fixtures),'frozen_files':freeze.get('files',0),'node':out['node_tests']['stdout'],'verification_file':'verification.json'},sort_keys=True))

if __name__=='__main__':main()
