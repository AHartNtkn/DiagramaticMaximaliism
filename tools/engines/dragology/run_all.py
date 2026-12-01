#!/usr/bin/env python3
"""Reproduce all Q69 certificate, isolation, pointer, compiler and freeze gates.

Default: verify saved reports and demo byte-for-byte. --rebuild regenerates
reports and demo from the supplied data before replay. No source is modified.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from analyzer import analyze
from freeze import verify_manifest, digest, safe_path

ROOT=Path(__file__).resolve().parent


def distinct_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('duplicate JSON key: '+key)
        result[key]=value
    return result


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'),object_pairs_hook=distinct_pairs)


def check_report(input_path,report_path):
    data=read_json(input_path);saved=read_json(report_path);recomputed=analyze(data)
    if saved!=recomputed:raise ValueError('producer replay differs: '+str(report_path))
    with tempfile.TemporaryDirectory(prefix='q69-checker-cwd-') as cwd:
        result=subprocess.run([sys.executable,'-I',str(ROOT/'checker.py'),str(Path(input_path).resolve()),str(Path(report_path).resolve())],
                              cwd=cwd,text=True,capture_output=True,check=False)
    if result.returncode:raise ValueError('independent checker failed: '+result.stderr+result.stdout)
    verdict=json.loads(result.stdout)
    return dict(**verdict,input_file=Path(input_path).name,report_sha256=digest(report_path))


def verify_holdout(root):
    receipt_path=root/'holdout-receipt.json'
    if not receipt_path.is_file():return dict(status='not_present')
    receipt=read_json(receipt_path)
    if receipt.get('schema')!='q69-holdout-v1':raise ValueError('unknown holdout receipt schema')
    if receipt.get('freeze_manifest_sha256')!=digest(root/'freeze-manifest.json'):
        raise ValueError('holdout receipt does not bind the frozen manifest bytes')
    files=receipt.get('data_files')
    if not isinstance(files,list) or not files:raise ValueError('holdout has no data files')
    checked=[]
    for item in files:
        relative=item['path'];p=safe_path(root,relative)
        if not relative.startswith('data/') or digest(p)!=item['sha256']:
            raise ValueError('holdout input bytes changed')
        d=read_json(p)
        if d.get('world')!='4':raise ValueError('holdout data must declare world 4')
        checked.append(relative)
    encoder=receipt.get('encoder')
    if encoder:
        p=safe_path(root,encoder['path'])
        if not encoder['path'].startswith('holdout/') or digest(p)!=encoder['sha256']:
            raise ValueError('holdout encoder bytes changed')
    return dict(status='verified',receipt_sha256=digest(receipt_path),data_files=checked,
                freeze_manifest_sha256=receipt['freeze_manifest_sha256'],domain=receipt.get('domain'))


def invoke(command,log,cwd=ROOT):
    result=subprocess.run(command,cwd=cwd,text=True,capture_output=True,check=False,
                          env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
    log.append(dict(command=[str(c) for c in command],exit_code=result.returncode,
                    stdout=result.stdout,stderr=result.stderr))
    if result.returncode:raise ValueError('gate failed: '+' '.join(map(str,command))+'\n'+result.stderr+result.stdout)
    return result.stdout


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuild',action='store_true')
    p.add_argument('--log',type=Path)
    p.add_argument('--require-holdout',action='store_true')
    args=p.parse_args()
    evidence=dict(schema='q69-replay-v1',started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  python=sys.version,commands=[],reports=[])
    exit_code=0
    try:
        manifest=ROOT/'freeze-manifest.json'
        if manifest.exists():
            paths=verify_manifest(ROOT,read_json(manifest))
            evidence['freeze']=dict(status='verified',files=len(paths),sha256=digest(manifest))
        else:evidence['freeze']=dict(status='not_yet_frozen')
        evidence['holdout']=verify_holdout(ROOT)
        if args.require_holdout and evidence['holdout']['status']!='verified':
            raise ValueError('a verified post-freeze holdout is required')
        invoke([sys.executable,'-m','unittest','discover','-s','tests','-v'],evidence['commands'])
        print('PASS Python unit and adversarial tests',flush=True)
        data_files=sorted((ROOT/'data').glob('*.json'))
        if not data_files:raise ValueError('no system datasets')
        (ROOT/'reports').mkdir(exist_ok=True)
        for path in data_files:
            target=ROOT/'reports'/path.name
            if args.rebuild:target.write_text(json.dumps(analyze(read_json(path)),sort_keys=True,indent=2)+'\n')
            evidence['reports'].append(check_report(path,target))
            print('PASS isolated checker '+path.stem,flush=True)
        text=invoke(['node',str(ROOT/'test_pointer.cjs'),str(ROOT/'data')],evidence['commands'])
        evidence['pointer_summary']=json.loads(text.strip().splitlines()[-1])
        print('PASS Node pointer/checker agreement',flush=True)
        with tempfile.TemporaryDirectory(prefix='q69-html-replay-') as tmp:
            html=Path(tmp)/'demo.html'
            invoke([sys.executable,str(ROOT/'compile_demo.py'),str(ROOT/'data'),'--output',str(html)],evidence['commands'])
            if args.rebuild:(ROOT/'demo.html').write_bytes(html.read_bytes())
            if html.read_bytes()!=(ROOT/'demo.html').read_bytes():raise ValueError('saved HTML differs from deterministic compilation')
            evidence['demo']=dict(sha256=digest(html),bytes=html.stat().st_size,external_resources=0)
        print('PASS deterministic offline HTML compilation',flush=True)
        ui=ROOT/'ui_tests.cjs'
        if not ui.is_file():raise ValueError('DOM routing test source missing')
        dom=invoke(['node',str(ui),'--dom',str(ROOT/'demo.html')],evidence['commands'])
        evidence['dom_summary']=json.loads(dom.strip().splitlines()[-1])
        print('PASS compiled-page DOM event routing (test double)',flush=True)
        evidence['native_browser']=dict(status='not_a_core_replay_gate',
            scope='Optional real-browser test needs an installed Chromium binary. DOM test double and Node handler tests do not certify browser paint or native SVG CTM.')
        if manifest.exists():verify_manifest(ROOT,read_json(manifest))
        evidence['status']='ok'
    except (ValueError,OSError,KeyError,subprocess.SubprocessError) as exc:
        evidence['status']='failed';evidence['error']=str(exc);exit_code=1
        print(str(exc),file=sys.stderr)
    evidence['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    if args.log:
        args.log.parent.mkdir(parents=True,exist_ok=True)
        args.log.write_text(json.dumps(evidence,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in evidence.items() if k not in ('commands','python','reports')},sort_keys=True))
    return exit_code


if __name__=='__main__':raise SystemExit(main())
