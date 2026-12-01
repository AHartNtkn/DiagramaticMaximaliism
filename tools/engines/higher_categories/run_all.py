#!/usr/bin/env python3
"""Regenerate, independently check, test, and verify the frozen Q79 package."""
import argparse
import ast
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import freeze


ROOT=Path(__file__).resolve().parent


def run(args,cwd=ROOT):
    p=subprocess.run([str(x) for x in args],cwd=cwd,capture_output=True,text=True)
    if p.returncode:
        raise RuntimeError('Command failed: '+' '.join(map(str,args))+'\n'+p.stdout+'\n'+p.stderr)
    return p


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit_checker():
    imports=[]
    for n in ast.walk(ast.parse((ROOT/'checker.py').read_text())):
        if isinstance(n,ast.Import):imports.extend(v.name.split('.')[0] for v in n.names)
        if isinstance(n,ast.ImportFrom):
            if n.level:raise RuntimeError('checker has relative import')
            imports.append(n.module.split('.')[0])
    if not set(imports)<=sys.stdlib_module_names:
        raise RuntimeError('non-stdlib checker import')
    return {'stdlib_only':True,'sibling_imports':0,'imports':sorted(set(imports))}


def reproduce(require_holdout=False,browser=False):
    manifest_path=ROOT/'freeze-manifest.json'
    manifest=json.loads(manifest_path.read_text()) if manifest_path.exists() else None
    if require_holdout and manifest is None:raise RuntimeError('freeze manifest required')
    if manifest:freeze.verify(ROOT,manifest)
    sources=sorted((ROOT/'worlds').glob('world*.json'))
    if not sources:raise RuntimeError('no calculus inputs')
    if require_holdout and not(ROOT/'worlds'/'world4.json').exists():raise RuntimeError('post-freeze holdout required')
    holdout=None
    if (ROOT/'holdout-receipt.json').exists():
        holdout=json.loads((ROOT/'holdout-receipt.json').read_text())
        if manifest is None or holdout['freeze_manifest_sha256']!=sha(manifest_path):
            raise RuntimeError('holdout does not bind this source freeze')
        if holdout['input_sha256']!=sha(ROOT/'worlds'/'world4.json'):
            raise RuntimeError('holdout input changed')
        if holdout['source_set_sha256']!=manifest['source_set_sha256']:
            raise RuntimeError('holdout source-set mismatch')
        if datetime.datetime.fromisoformat(holdout['selected_utc'])<=datetime.datetime.fromisoformat(manifest['created_utc']):
            raise RuntimeError('holdout receipt does not postdate freeze')
    elif require_holdout:raise RuntimeError('holdout selection receipt missing')
    with tempfile.TemporaryDirectory(prefix='q79-reproduction-') as d:
        stage=Path(d);certs=stage/'certificates';certs.mkdir()
        isolated=stage/'isolated';isolated.mkdir();shutil.copy2(ROOT/'checker.py',isolated/'checker.py')
        checked=[];counts={'states':0,'moves':0,'faces':0}
        for req in sources:
            cert=certs/req.name
            run([sys.executable,ROOT/'synthesizer.py',req,cert])
            delivered=ROOT/'certificates'/req.name
            if not delivered.exists() or cert.read_bytes()!=delivered.read_bytes():
                raise RuntimeError('delivered certificate differs from fresh synthesis: '+req.name)
            p=run([sys.executable,'-I',isolated/'checker.py',cert,'--request',req],cwd=isolated)
            outcome=json.loads(p.stdout)
            if outcome['status']!='ok':raise RuntimeError('isolated checker rejected')
            checked.append({'file':req.name,'input_sha256':sha(req),'certificate_sha256':sha(cert),**outcome})
            for k in counts:counts[k]+=outcome['counts'][k]
        html=stage/'explorer.html'
        run([sys.executable,ROOT/'build_explorer.py',certs,html])
        if (ROOT/'explorer.html').exists() and (ROOT/'explorer.html').read_bytes()!=html.read_bytes():
            raise RuntimeError('delivered explorer differs from deterministic rebuild')
        text=html.read_text()
        urls=re.findall(r'https?://[^\s\"\'<>]+',text)
        if any(url!='http://www.w3.org/2000/svg' for url in urls):raise RuntimeError('external URL in offline HTML')
        if re.search(r'<(?:script|link|iframe|img)\b[^>]*(?:src|href)\s*=',text,re.I):raise RuntimeError('external resource reference')
        tests=run([sys.executable,'-m','unittest','discover','-v'])
        match=re.search(r'Ran (\d+) tests?',tests.stderr)
        if not match or not tests.stderr.rstrip().endswith('OK'):raise RuntimeError('unit result unrecognized')
        node=json.loads(run(['node',ROOT/'test_explorer.js',certs,html]).stdout.strip().splitlines()[-1])
        real_browser=json.loads(run(['node',ROOT/'test_browser.js',html]).stdout.strip().splitlines()[-1]) if browser else {'status':'not_requested'}
        report={'schema':'q79.reproduction.v1','status':'ok','python_version':sys.version.split()[0],
                'node_version':run(['node','--version']).stdout.strip(),'python_tests':int(match.group(1)),
                'isolated_checker':audit_checker(),'worlds':checked,'counts':counts,'node_interactive':node,
                'browser':real_browser,'offline_html':{'bytes':html.stat().st_size,'sha256':sha(html),'external_resources':0,
                                                     'deterministic_rebuild':True},
                'freeze':{'verified':manifest is not None,'source_files':len(manifest['files']) if manifest else 0,
                          'source_set_sha256':manifest['source_set_sha256'] if manifest else None},
                'holdout_verified':holdout is not None}
    if manifest:freeze.verify(ROOT,manifest)
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--require-holdout',action='store_true');p.add_argument('--browser',action='store_true')
    p.add_argument('--report',type=Path);a=p.parse_args()
    try:
        report=reproduce(a.require_holdout,a.browser)
        if a.report:a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
        print(json.dumps(report,sort_keys=True))
    except (RuntimeError,ValueError,KeyError,OSError) as e:
        print(json.dumps({'status':'failed','reason':str(e)}),file=sys.stderr);return 1
    return 0


if __name__=='__main__':sys.exit(main())
