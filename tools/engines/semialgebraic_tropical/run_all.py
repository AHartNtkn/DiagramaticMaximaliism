#!/usr/bin/env python3
"""Replay in a fresh directory; check frozen bytes before and after."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest(root, required):
    path=root/'freeze_manifest.json'
    if not path.exists():
        if required:
            raise RuntimeError('freeze manifest is missing')
        return {'status':'preflight','checked':0}
    manifest=json.loads(path.read_text(encoding='utf-8'))
    for candidate in root.rglob('*'):
        if candidate.is_file() and candidate.suffix in ('.py','.js','.html') and candidate.relative_to(root).as_posix() not in manifest['files']:
            raise RuntimeError('executable source added after freeze: '+candidate.relative_to(root).as_posix())
    for name,expected in manifest['files'].items():
        file=root/name
        if not file.is_file() or digest(file)!=expected:
            raise RuntimeError('frozen file changed: '+name)
    return {'status':'verified','checked':len(manifest['files']),'manifest_sha256':digest(path)}


def execute(command,cwd):
    proc=subprocess.run(command,cwd=cwd,capture_output=True,text=True,check=False)
    if proc.returncode:
        raise RuntimeError('command failed: '+' '.join(command)+'\n'+proc.stdout+'\n'+proc.stderr)
    return proc.stdout.strip()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preflight',action='store_true')
    parser.add_argument('--output')
    args=parser.parse_args()
    root=Path(__file__).resolve().parent
    before=verify_manifest(root,not args.preflight)
    if not args.preflight and not (root/'holdout_receipt.json').exists():
        raise RuntimeError('holdout receipt is missing')
    records=[]
    with tempfile.TemporaryDirectory(prefix='q89-replay-') as temporary:
        copy=Path(temporary)/'package'
        shutil.copytree(root,copy,ignore=shutil.ignore_patterns('__pycache__','replay-results.json'))
        execute([sys.executable,'-I','build_checker.py'],copy)
        if (copy/'checker.py').read_bytes()!=(root/'checker.py').read_bytes():
            raise RuntimeError('checker is not reproduced from source sections')
        execute([sys.executable,'-I','make_worlds.py'],copy)
        names=['world1','world2','world3']
        if (root/'data'/'world4.input.json').exists():
            names.append('world4')
        for name in names:
            input_name='data/'+name+'.input.json'
            cert_name='data/'+name+'.certificate.json'
            if (copy/input_name).read_bytes()!=(root/input_name).read_bytes():
                raise RuntimeError('baseline input is not reproducible: '+name)
            execute([sys.executable,'-I','engine.py',input_name,cert_name],copy)
            if (copy/cert_name).read_bytes()!=(root/cert_name).read_bytes():
                raise RuntimeError('certificate is not reproduced: '+name)
            isolated=Path(temporary)/('isolated-'+name)
            isolated.mkdir()
            for source,destination in [('checker.py','checker.py'),(input_name,'input.json'),(cert_name,'certificate.json')]:
                shutil.copy2(copy/source,isolated/destination)
            output=execute([sys.executable,'-I','checker.py','input.json','certificate.json'],isolated)
            records.append({'dataset':name,**json.loads(output)})
        python_result=json.loads(execute([sys.executable,'-I','unit_tests.py'],copy))
        forgery_result=json.loads(execute([sys.executable,'-I','forgery_suite.py'],copy))
        execute([sys.executable,'-I','build_explorer.py'],copy)
        if (copy/'explorer.html').read_bytes()!=(root/'explorer.html').read_bytes():
            raise RuntimeError('explorer is not byte-reproducible')
        if (copy/'data'/'node_cases.json').read_bytes()!=(root/'data'/'node_cases.json').read_bytes():
            raise RuntimeError('BigInt agreement cases are not reproducible')
        node_result=json.loads(execute(['node','node_tests.js'],copy))
        for name in ['algebra_unit_tests.py','tropical_unit_tests.py']:
            if (copy/name).exists():
                execute([sys.executable,'-I',name],copy)
        if (root/'holdout_receipt.json').exists():
            receipt=json.loads((root/'holdout_receipt.json').read_text())
            if receipt.get('accepted') is not True or receipt.get('result')!='passed' or not receipt.get('expected_checks') or not all(x.get('passed') is True for x in receipt['expected_checks']):
                raise RuntimeError('holdout result or expected checks failed')
            if receipt['attempt']!=1 or receipt['source_changed'] is not False:
                raise RuntimeError('holdout first-attempt/unchanged-source receipt is invalid')
            if receipt['manifest_sha256']!=digest(root/'freeze_manifest.json'):
                raise RuntimeError('holdout receipt refers to a different freeze')
            for kind in ['input','certificate']:
                if receipt[kind+'_sha256']!=digest(root/'data'/('world4.'+kind+'.json')):
                    raise RuntimeError('holdout file digest mismatch')
        copied=verify_manifest(copy,not args.preflight)
    after=verify_manifest(root,not args.preflight)
    if before!=after:
        raise RuntimeError('source changed during replay')
    result={'status':'passed','python_version':sys.version.split()[0],
            'freeze_before':before,'freeze_after':after,'clean_copy_freeze':copied,
            'datasets':records,'python_tests':python_result,'forgery_tests':forgery_result,'node_tests':node_result,
            'checker_reproduced':True,'explorer_reproduced':True,'isolated_checker_sibling_files':0}
    output=json.dumps(result,sort_keys=True,separators=(',',':'))+'\n'
    if args.output:
        Path(args.output).write_text(output,encoding='ascii')
    sys.stdout.write(output)


if __name__=='__main__':
    try:
        main()
    except (ValueError,RuntimeError,OSError,KeyError) as error:
        sys.stderr.write(str(error)+'\n')
        sys.exit(2)
