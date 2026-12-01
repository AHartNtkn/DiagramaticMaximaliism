#!/usr/bin/env python3
"""Reproduce every certificate, isolated verdict, experiment, interval audit and view."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from synthesize import synthesize
from symbolic import digest

ROOT=Path(__file__).resolve().parent


def run_command(args,logname,allow_failure=False,extra_env=None):
    result=subprocess.run([sys.executable,*args],cwd=ROOT,capture_output=True,text=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1',**(extra_env or {})})
    (ROOT/'reports'/logname).write_text(result.stdout+result.stderr)
    if result.returncode and not allow_failure:raise RuntimeError('verification failed: '+' '.join(args)+'; see reports/'+logname)
    print('replayed',' '.join(args),'exit',result.returncode,flush=True)
    return result


def reproduce(renderer=True,experiments=True):
    (ROOT/'artifacts').mkdir(exist_ok=True);(ROOT/'reports').mkdir(exist_ok=True)
    frozen=(ROOT/'freeze-manifest.json').exists()
    if frozen:run_command(['freeze.py','verify'],'freeze-before.txt')
    run_command(['-m','unittest','discover','-s','tests','-v'],'unit-tests.txt',extra_env={'Q60_SKIP_RENDERER_TESTS':'0' if renderer else '1'})
    inputs=sorted((ROOT/'specs').glob('*.json'))
    if (ROOT/'holdout'/'spec.json').exists():inputs.append(ROOT/'holdout'/'spec.json')
    results=[]
    for input_path in inputs:
        stem='holdout' if input_path.parent.name=='holdout' else input_path.stem
        spec=json.loads(input_path.read_text());certificate=synthesize(spec)
        spec_copy=ROOT/'artifacts'/(stem+'.input.json');cert_path=ROOT/'artifacts'/(stem+'.certificate.json');verdict_path=ROOT/'artifacts'/(stem+'.verdict.json')
        spec_copy.write_text(json.dumps(spec,indent=2,sort_keys=True)+'\n');cert_path.write_text(json.dumps(certificate,indent=2,sort_keys=True)+'\n')
        replay=run_command(['-I','checker.py',str(spec_copy),str(cert_path),'--out',str(verdict_path)],stem+'-checker.txt',allow_failure=stem=='holdout')
        if stem!='holdout' and certificate['status']!='certified':raise RuntimeError('development control is uncertified')
        if replay.returncode==0 and certificate['status']!='certified':raise RuntimeError('unsupported result accepted')
        results.append({'input':stem,'input_sha256':digest(spec),'certificate_sha256':digest(certificate),
                        'status':'Certified' if replay.returncode==0 else 'Uncertified diagnostic','reason':certificate.get('reason')})
    if experiments:run_command(['experiments.py'],'experiments.txt')
    run_command(['audit_intervals.py','--out','reports/interval-audit.json'],'interval-audit.txt')
    run_command(['render.py'],'render.txt')
    run_command(['check_gallery.py','--out','reports/gallery-verification.json'],'gallery-verification.txt')
    if renderer:run_command(['slicer_renderer_test.py','--out','reports/renderer-runtime'],'renderer-runtime.txt')
    if frozen:run_command(['freeze.py','verify'],'freeze-after.txt')
    report={'status':'passed','frozen_source_verified':frozen,'development_controls':len(results)-(1 if inputs[-1].parent.name=='holdout' else 0),
            'views':results,'experiments_replayed':experiments,'renderer_replayed':renderer}
    (ROOT/'reports'/'reproduction.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':'passed','views':len(results),'frozen_source_verified':frozen},sort_keys=True))
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--skip-renderer',action='store_true');parser.add_argument('--skip-experiments',action='store_true')
    args=parser.parse_args();reproduce(not args.skip_renderer,not args.skip_experiments)
