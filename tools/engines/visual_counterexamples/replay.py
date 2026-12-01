#!/usr/bin/env python3
"""Reproduce Q74 results, isolated checks, tests, HTML and prospective controls."""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent

def run(args,cwd=ROOT):
    p=subprocess.run(list(map(str,args)),cwd=cwd,capture_output=True,text=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
    if p.returncode:
        raise RuntimeError('command failed: '+' '.join(map(str,args))+'\n'+p.stdout+'\n'+p.stderr)
    return p

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def audit_checker():
    tree=ast.parse((ROOT/'checker.py').read_text())
    imports=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import): imports.extend(a.name.split('.')[0] for a in n.names)
        if isinstance(n,ast.ImportFrom):
            if n.level: raise ValueError('relative checker import')
            imports.append((n.module or '').split('.')[0])
    bad=sorted(set(imports)-sys.stdlib_module_names)
    if bad: raise ValueError('non-stdlib checker imports: '+repr(bad))
    return sorted(set(imports))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pre-freeze',action='store_true',help='integration run before the prospective experiment')
    args=parser.parse_args()
    report={'schema':'q74-replay-v1','started_utc':datetime.now(timezone.utc).isoformat(),'python':sys.version.split()[0]}
    if not args.pre_freeze:
        report['freeze_before']=json.loads(run([sys.executable,'freeze.py','verify']).stdout)
    report['checker_imports']=audit_checker()
    tests=run([sys.executable,'-m','unittest','discover','-s',ROOT,'-p','test_*.py','-v'])
    (ROOT/'test-output.txt').write_text(tests.stdout+tests.stderr)
    report['unit_summary']=[line for line in tests.stderr.splitlines() if line.startswith('Ran ') or line=='OK']
    inputs=sorted((ROOT/'claims').glob('*.json'))
    if not args.pre_freeze:
        selection=json.loads((ROOT/'blind'/'selection.json').read_text())
        if selection.get('manifest_sha256')!=report['freeze_before']['manifest_sha256']:
            raise ValueError('blind selection does not bind this freeze')
        inputs += [ROOT/'blind'/'false-claim.json',ROOT/'blind'/'true-claim.json']
        report['selection']=selection
    cases=[]
    for source in inputs:
        is_blind=source.parent.name=='blind'
        target=(ROOT/'blind'/source.name.replace('-claim','-result')) if is_blind else (ROOT/'results'/source.name)
        with tempfile.TemporaryDirectory() as td:
            work=Path(td)
            generated=work/'generated.json'
            run([sys.executable,ROOT/'synth.py',source,generated])
            if target.exists() and target.read_bytes()!=generated.read_bytes():
                raise ValueError('saved result did not reproduce byte-for-byte: '+str(target))
            if not target.exists():
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(generated.read_bytes())
            # The checker is the sole executable Python source in this directory.
            shutil.copy2(ROOT/'checker.py',work/'checker.py')
            shutil.copy2(source,work/'claim.json')
            cp=run([sys.executable,'-I','checker.py','generated.json','--claim','claim.json'],cwd=work)
            checked=json.loads(cp.stdout)
        value=json.loads(target.read_text())
        if is_blind and source.name=='false-claim.json' and value['status']!='refuted':
            raise ValueError('blind false claim was not refuted')
        if is_blind and source.name=='true-claim.json' and (value['status']!='proved' or value['front']):
            raise ValueError('true control must have a checked universal proof and no refutation')
        cases.append(dict(input=source.relative_to(ROOT).as_posix(),result=target.relative_to(ROOT).as_posix(),status=value['status'],search=value['search'],front=[x['quality'] for x in value['front']],isolated=checked,result_sha256=sha(target)))
    report['cases']=cases
    result_paths=[ROOT/c['result'] for c in cases]
    with tempfile.TemporaryDirectory() as td:
        html=Path(td)/'explorer.html'
        run([sys.executable,ROOT/'render.py',html,*result_paths])
        final=ROOT/'explorer.html'
        if final.exists() and not args.pre_freeze and final.read_bytes()!=html.read_bytes():
            raise ValueError('HTML did not reproduce')
        else:
            final.write_bytes(html.read_bytes())
    node=run(['node',ROOT/'test_node.js',ROOT/'explorer.html'])
    report['node']=node.stdout.strip()
    report['html_sha256']=sha(ROOT/'explorer.html')
    report['node_version']=run(['node','--version']).stdout.strip()
    if not args.pre_freeze:
        report['freeze_after']=json.loads(run([sys.executable,'freeze.py','verify']).stdout)
        if report['freeze_after']!=report['freeze_before']: raise ValueError('freeze changed')
    report['completed_utc']=datetime.now(timezone.utc).isoformat()
    report['ok']=True
    (ROOT/('pre-freeze-report.json' if args.pre_freeze else 'replay-report.json')).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(report,indent=2,sort_keys=True))

if __name__=='__main__':
    try: main()
    except (ValueError,RuntimeError,OSError,KeyError) as e:
        print(str(e),file=sys.stderr)
        sys.exit(1)
