#!/usr/bin/env python3
"""Replay all distributed finite inputs, isolated certificates, tests and gallery."""
import argparse
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path


ROOT=Path(__file__).resolve().parent


def run(args, log):
    p=subprocess.run([sys.executable,*args],cwd=ROOT,text=True,capture_output=True)
    log.write_text(p.stdout+p.stderr,encoding='utf-8')
    if p.returncode:
        raise RuntimeError('Command failed: '+repr(args)+'; see '+str(log))
    return p.stdout


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--skip-tests',action='store_true'); args=ap.parse_args()
    logs=ROOT/'logs'; logs.mkdir(exist_ok=True)
    frozen=None
    if (ROOT/'freeze-manifest.json').exists():
        frozen=json.loads(run(['-I','freeze.py','verify'],logs/'freeze-before.json'))
    if not args.skip_tests:
        run(['-m','unittest','discover','-v'],logs/'test-suite.txt')
    inputs=sorted((ROOT/'fixtures').glob('*.json'))
    if not inputs: raise RuntimeError('No inputs')
    replay=[]; pairs=[]
    for raw in inputs:
        cert=ROOT/(raw.stem+'.cert.json')
        run(['-I','engine.py',str(raw),str(cert)],logs/(raw.stem+'-producer.json'))
        checked=json.loads(run(['-I','-O','checker.py',str(raw),str(cert)],logs/(raw.stem+'-checker.json')))
        replay.append(dict(input=str(raw.relative_to(ROOT)),certificate=cert.name,
            raw_file_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),checked=checked))
        pairs.append((str(raw),str(cert)))
    primary=next((p for p in pairs if Path(p[0]).stem=='controls'),pairs[0])
    cmd=['-I','gallery.py',*primary,str(ROOT/'Q64-gallery.html')]
    for pair in pairs:
        if pair!=primary: cmd.extend(['--extra',*pair])
    run(cmd,logs/'gallery.txt')
    if frozen is not None:
        after=json.loads(run(['-I','freeze.py','verify'],logs/'freeze-after.json'))
        if after!=frozen: raise RuntimeError('Freeze state changed during replay')
    report=dict(status='passed',generated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        tests_ran=not args.skip_tests,freeze=frozen,replays=replay,gallery='Q64-gallery.html',
        limits=['Runtime checks use exact source geometry; screen rasterization is approximate.',
                'A code hash binds bytes, not an independently authenticated historical timestamp.'])
    (ROOT/'verification.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(status='passed',inputs=len(replay),tests_ran=not args.skip_tests,freeze_verified=frozen is not None,gallery='Q64-gallery.html'),sort_keys=True))


if __name__=='__main__':
    main()
