#!/usr/bin/env python3
"""Immutable source manifest and post-freeze input provenance protocol."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import subprocess
import sys


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def safe_path(root,name):
    if not isinstance(name,str) or not name:
        raise ValueError('manifest path must be a nonempty string')
    pure=PurePosixPath(name)
    if pure.is_absolute() or '..' in pure.parts or str(pure)!=name:
        raise ValueError('manifest path must be normalized and relative')
    path=Path(root)/name
    if not path.resolve().is_relative_to(Path(root).resolve()):
        raise ValueError('manifest path escapes root')
    return path


SOURCE_SUFFIXES={'.py','.pyi','.js','.mjs','.cjs','.jsx','.ts','.tsx','.html','.htm',
                 '.sh','.bash','.zsh','.fish','.wasm'}
MUTABLE_RESULTS={'Q75-resolution.md','INDEPENDENT-REPRODUCTION.md'}
CACHE_DIRECTORIES={'__pycache__','.pytest_cache'}


def project_files(root):
    """Inventory recursively; symlink directories must not hide source files."""
    root=Path(root)
    for directory,folders,files in os.walk(root,followlinks=False):
        base=Path(directory)
        for name in folders+files:
            if (base/name).is_symlink():
                raise ValueError('symlink forbidden in frozen project: '+(base/name).relative_to(root).as_posix())
        folders[:]=sorted(name for name in folders if name not in CACHE_DIRECTORIES)
        for name in sorted(files):
            yield base/name


def executables(root):
    root=Path(root);names=set()
    for path in project_files(root):
        name=path.relative_to(root).as_posix()
        # This is the only executable artifact that is regenerated for W4.
        # run_all separately requires byte equality with a deterministic rebuild.
        if name=='explorer.html':continue
        if path.suffix.lower() in SOURCE_SUFFIXES or path.stat().st_mode & 0o111:
            names.add(name)
    return names


def json_documents(root):
    for path in project_files(root):
        if path.suffix.lower()=='.json':
            try:document=json.loads(path.read_text())
            except (ValueError,UnicodeError):continue
            if isinstance(document,dict):yield path,document


def holdout_inputs(root):
    root=Path(root)
    return {path.relative_to(root).as_posix():document for path,document in json_documents(root)
            if document.get('world')=='W4'}


def source_files(root):
    root=Path(root)
    names=executables(root)
    for path in project_files(root):
        name=path.relative_to(root).as_posix()
        if path.suffix.lower()=='.md' and name not in MUTABLE_RESULTS and not name.startswith('verification/'):
            names.add(name)
    for path,document in json_documents(root):
        if document.get('schema')=='q75.instance.v1' and document.get('world')!='W4':
            names.add(path.relative_to(root).as_posix())
    return sorted(names)


def timestamp(value,label):
    if not isinstance(value,str):raise ValueError(label+' must be a timestamp string')
    try:parsed=datetime.fromisoformat(value)
    except ValueError as exc:raise ValueError('invalid '+label) from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(label+' must include a timezone')
    return parsed


def selection_record(root,verified):
    root=Path(root)
    selection=json.loads((root/'holdout-selection.json').read_text())
    if not isinstance(selection,dict) or set(selection)!={'schema','manifest_sha256','begun_utc','nonce','rule'}:
        raise ValueError('invalid selection record fields')
    if selection['schema']!='q75.holdout-selection.v1':raise ValueError('invalid selection schema')
    if selection['manifest_sha256']!=verified['manifest_sha256']:
        raise ValueError('freeze changed after selection began')
    if not isinstance(selection['nonce'],str) or re.fullmatch('[0-9a-f]{48}',selection['nonce']) is None:
        raise ValueError('invalid selection nonce')
    if not isinstance(selection['rule'],str):raise ValueError('invalid selection rule')
    manifest=json.loads((root/'freeze-manifest.json').read_text())
    frozen=timestamp(manifest['created_utc'],'freeze timestamp')
    begun=timestamp(selection['begun_utc'],'selection timestamp')
    if not frozen<=begun<=datetime.now(timezone.utc):raise ValueError('invalid holdout event order')
    return selection


def bound_holdout(root,selection,name):
    inputs=holdout_inputs(root)
    if set(inputs)!={name}:raise ValueError('holdout input list does not match the single receipt')
    instance=inputs[name]
    if instance.get('schema')!='q75.instance.v1' or not isinstance(instance.get('id'),str):
        raise ValueError('invalid holdout instance metadata')
    provenance=instance.get('provenance')
    if not isinstance(provenance,dict) or provenance.get('selection_nonce')!=selection['nonce']:
        raise ValueError('holdout is not bound to the post-freeze selection record')
    return instance


def write_new(path,value):
    path=Path(path)
    try:
        with path.open('x',encoding='utf-8') as stream:
            json.dump(value,stream,indent=2,sort_keys=True);stream.write('\n')
    except FileExistsError as exc:
        raise ValueError('refusing to replace an existing protocol record: '+path.name) from exc


def create(root):
    root=Path(root)
    if (root/'freeze-manifest.json').exists():
        raise ValueError('refusing to refreeze sources')
    if (root/'holdout-selection.json').exists() or (root/'holdout-receipt.json').exists():
        raise ValueError('holdout protocol record exists before source freeze')
    if holdout_inputs(root):raise ValueError('holdout already exists before source freeze')
    files=[]
    for name in source_files(root):
        p=safe_path(root,name)
        files.append({'path':name,'sha256':sha(p),'bytes':p.stat().st_size})
    if not files:raise ValueError('no sources to freeze')
    result={'schema':'q75.freeze.v1','created_utc':now(),'files':files,
            'protocol':'Freeze all executable sources and W1-W3 inputs before holdout selection. Additional executable files are forbidden.'}
    write_new(root/'freeze-manifest.json',result)
    return verify(root)


def verify(root):
    root=Path(root);path=root/'freeze-manifest.json'
    manifest=json.loads(path.read_text())
    if not isinstance(manifest,dict) or set(manifest)!={'schema','created_utc','files','protocol'}:
        raise ValueError('invalid freeze record fields')
    if manifest.get('schema')!='q75.freeze.v1':raise ValueError('invalid freeze schema')
    if timestamp(manifest['created_utc'],'freeze timestamp')>datetime.now(timezone.utc):
        raise ValueError('freeze timestamp is in the future')
    if not isinstance(manifest['files'],list) or not manifest['files'] or not isinstance(manifest['protocol'],str):
        raise ValueError('invalid freeze inventory')
    names=[]
    for item in manifest['files']:
        if not isinstance(item,dict) or set(item)!={'path','sha256','bytes'}:
            raise ValueError('invalid manifest file record')
        if type(item['bytes']) is not int or item['bytes']<0 or not isinstance(item['sha256'],str) or re.fullmatch('[0-9a-f]{64}',item['sha256']) is None:
            raise ValueError('invalid manifest file digest or size')
        name=item['path'];names.append(name);p=safe_path(root,name)
        if not p.is_file() or p.stat().st_size!=item['bytes'] or sha(p)!=item['sha256']:
            raise ValueError('frozen file changed: '+name)
    if len(names)!=len(set(names)):raise ValueError('duplicate manifest path')
    extras=set(source_files(root))-set(names)
    if extras:raise ValueError('unfrozen source files: '+','.join(sorted(extras)))
    return {'status':'ok','files':len(names),'manifest_sha256':sha(path)}


def begin_holdout(root):
    root=Path(root);verified=verify(root)
    if holdout_inputs(root):raise ValueError('holdout input exists before selection record')
    selection={'schema':'q75.holdout-selection.v1','manifest_sha256':verified['manifest_sha256'],
               'begun_utc':now(),'nonce':secrets.token_hex(24),
               'rule':'Select and encode a new W4 instance only after this record. No executable source edits.'}
    write_new(root/'holdout-selection.json',selection)
    return selection


def finish_holdout(root,instance_name,report_name,description):
    root=Path(root);verified=verify(root)
    selection=selection_record(root,verified)
    ip=safe_path(root,instance_name);rp=safe_path(root,report_name)
    instance=bound_holdout(root,selection,instance_name)
    if ip==rp:raise ValueError('instance and report paths must differ')
    checked_input_hash,checked_report_hash=sha(ip),sha(rp)
    result=subprocess.run([sys.executable,'-I',str(root/'checker.py'),str(ip),str(rp)],capture_output=True,text=True,check=False)
    if result.returncode:raise ValueError('holdout checker failed: '+result.stdout+result.stderr)
    verdict=json.loads(result.stdout)
    if not isinstance(verdict,dict) or verdict.get('status')!='ok' or verdict.get('id')!=instance['id']:
        raise ValueError('holdout checker did not certify the selected instance')
    if sha(ip)!=checked_input_hash or sha(rp)!=checked_report_hash:
        raise ValueError('holdout input or report changed during isolated checking')
    receipt={'schema':'q75.holdout-receipt.v1','manifest_sha256':verified['manifest_sha256'],
             'selection_sha256':sha(root/'holdout-selection.json'),'finished_utc':now(),
             'instance':instance_name,'instance_sha256':checked_input_hash,'report':report_name,'report_sha256':checked_report_hash,
             'description':description,'checker':verdict}
    verify(root)
    if selection_record(root,verified)!=selection:raise ValueError('selection changed during isolated checking')
    write_new(root/'holdout-receipt.json',receipt)
    return receipt


def verify_holdout(root):
    root=Path(root);v=verify(root)
    selection=selection_record(root,v);receipt=json.loads((root/'holdout-receipt.json').read_text())
    expected={'schema','manifest_sha256','selection_sha256','finished_utc','instance','instance_sha256',
              'report','report_sha256','description','checker'}
    if not isinstance(receipt,dict) or set(receipt)!=expected or receipt.get('schema')!='q75.holdout-receipt.v1':
        raise ValueError('invalid holdout protocol schema')
    if selection['manifest_sha256']!=v['manifest_sha256'] or receipt['manifest_sha256']!=v['manifest_sha256']:
        raise ValueError('holdout manifest hash mismatch')
    if receipt['selection_sha256']!=sha(root/'holdout-selection.json'):
        raise ValueError('holdout selection record changed')
    begun=timestamp(selection['begun_utc'],'selection timestamp');finished=timestamp(receipt['finished_utc'],'receipt timestamp')
    if not begun<=finished<=datetime.now(timezone.utc):raise ValueError('invalid holdout event order')
    for field in ['instance','report']:
        if sha(safe_path(root,receipt[field]))!=receipt[field+'_sha256']:
            raise ValueError('holdout '+field+' changed')
    instance=bound_holdout(root,selection,receipt['instance'])
    verdict=receipt['checker']
    if not isinstance(verdict,dict) or verdict.get('status')!='ok' or verdict.get('id')!=instance['id']:
        raise ValueError('invalid recorded checker verdict')
    return {'status':'ok','id':instance['id'],'manifest_sha256':v['manifest_sha256'],
            'receipt_sha256':sha(root/'holdout-receipt.json')}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['create','verify','begin-holdout','finish-holdout','verify-holdout'])
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--instance');parser.add_argument('--report');parser.add_argument('--description',default='')
    args=parser.parse_args()
    if args.action=='create':r=create(args.root)
    elif args.action=='verify':r=verify(args.root)
    elif args.action=='begin-holdout':r=begin_holdout(args.root)
    elif args.action=='finish-holdout':
        if not args.instance or not args.report:parser.error('--instance and --report are required')
        r=finish_holdout(args.root,args.instance,args.report,args.description)
    else:r=verify_holdout(args.root)
    print(json.dumps(r,sort_keys=True))


if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError) as exc:
        print(json.dumps({'status':'rejected','reason':str(exc)}),file=sys.stderr)
        raise SystemExit(1)
