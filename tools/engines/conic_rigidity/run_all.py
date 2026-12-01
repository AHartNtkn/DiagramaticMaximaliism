#!/usr/bin/env python3
"""Reproduce certificates, offline HTML, unit/forgery/Node tests and isolated replay."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
import freeze

ROOT=Path(__file__).resolve().parent


def run(args, cwd=ROOT):
    p=subprocess.run([str(x) for x in args],cwd=cwd,text=True,capture_output=True)
    if p.returncode:
        raise RuntimeError('command failed: '+str(args)+'\n'+p.stdout+'\n'+p.stderr)
    return p


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-blind',action='store_true')
    args=parser.parse_args()
    evidence=ROOT/'evidence'
    evidence.mkdir(exist_ok=True)
    frozen=(ROOT/'freeze-manifest.json').exists()
    if args.require_blind and not frozen:
        raise ValueError('the blind replay requires the pre-challenge manifest')
    report={'ok':False,'freeze_before':freeze.verify() if frozen else None}
    names=['worlds','interactive']
    if (ROOT/'data/blind-input.json').exists():
        names.append('blind')
    if args.require_blind and 'blind' not in names:
        raise ValueError('blind input not present')
    if 'blind' in names:
        receipt=json.loads((evidence/'blind-receipt.json').read_text())
        if receipt['manifest_sha256']!=sha(ROOT/'freeze-manifest.json'):
            raise ValueError('blind receipt references a different source freeze')
        if receipt['input_sha256']!=sha(ROOT/'data/blind-input.json'):
            raise ValueError('blind input does not match its selection receipt')
        manifest=json.loads((ROOT/'freeze-manifest.json').read_text())
        if receipt['selected_utc'] <= manifest['created_utc']:
            raise ValueError('blind selection timestamp does not follow the freeze')
        report['blind_receipt_verified']=True
    tests=run([sys.executable,'-m','unittest','discover','-s','tests','-v'])
    (evidence/'python-tests.log').write_text(tests.stdout+tests.stderr)
    found=re.search(r'Ran (\d+) tests?',tests.stderr)
    report['python_tests']=int(found.group(1)) if found else None
    regenerations=[]
    replays=[]
    with tempfile.TemporaryDirectory(prefix='q86-replay-') as tmp:
        tmp=Path(tmp)
        isolated=tmp/'isolated'
        isolated.mkdir()
        shutil.copy2(ROOT/'checker.py',isolated/'checker.py')
        for name in names:
            generated=tmp/(name+'.json')
            run([sys.executable,ROOT/'synth.py',ROOT/'data'/(name+'-input.json'),generated])
            delivered=ROOT/'data'/(name+'.json')
            if generated.read_bytes()!=delivered.read_bytes():
                raise ValueError('certificate regeneration differs: '+name)
            regenerations.append({'name':name,'sha256':sha(generated)})
            bundle=json.loads(generated.read_text())
            # Copy exactly one standalone checker plus one input into the replay directory.
            path=isolated/'input.json'
            path.write_bytes(generated.read_bytes())
            p=run([sys.executable,'-I','checker.py','input.json'],isolated)
            summary=json.loads(p.stdout)
            if not summary['ok']:
                raise ValueError('checker returned an unverified bundle')
            saved_expected=ROOT/'data'/(name+'-expected.json')
            if saved_expected.exists() and summary!=json.loads(saved_expected.read_text()):
                raise ValueError('saved checker summary differs: '+name)
            (evidence/(name+'-checker.json')).write_text(json.dumps(summary,indent=2)+'\n')
            replays.append({'bundle':name,'case':'all','cases':len(bundle['cases'])})
            for case in bundle['cases']:
                path.write_text(json.dumps({'schema':'q86-v1','cases':[case]}))
                out=json.loads(run([sys.executable,'-I','checker.py','input.json'],isolated).stdout)
                if not out['ok']:
                    raise ValueError('isolated case failed')
                replays.append({'bundle':name,'case':case['id']})
        html=tmp/'explorer.html'
        bundles=[ROOT/'data'/(name+'.json') for name in names]
        run([sys.executable,ROOT/'build_explorer.py',*bundles,'--output',html])
        if html.read_bytes()!=(ROOT/'explorer.html').read_bytes():
            raise ValueError('HTML regeneration differs')
        report['html_bytes']=html.stat().st_size
        report['html_sha256']=sha(html)
        text=html.read_text()
        if re.search(r'https?://',text.replace('http://www.w3.org/2000/svg','')):
            raise ValueError('offline HTML has an external non-SVG URL')
        node=run(['node',ROOT/'tests/node_agreement.js',*bundles,'--html',html])
        (evidence/'node-tests.log').write_text(node.stdout+node.stderr)
        report['node']=json.loads(node.stdout.strip().splitlines()[-1])
    report['certificate_regenerations']=regenerations
    report['isolated_replays']=replays
    report['isolated_replay_count']=len(replays)
    report['freeze_after']=freeze.verify() if frozen else None
    report['ok']=True
    (evidence/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('isolated_replays','certificate_regenerations')},indent=2))


if __name__=='__main__':
    main()
