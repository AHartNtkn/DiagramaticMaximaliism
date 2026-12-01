#!/usr/bin/env python3
"""Seal executable sources and disclosed fixtures; check before/after holdout use."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

NAME='freeze-manifest.json'
DOCS=('API.md','SCHEMA.md','PROOFS.md','VOCABULARY.md','REQUEST.md','integration/README.md')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)


def frozen_paths(root):
    root=Path(root)
    paths={p.relative_to(root).as_posix() for p in root.rglob('*')
           if p.is_file() and p.suffix in ('.py','.js') and '__pycache__' not in p.parts}
    paths.update(n for n in DOCS if (root/n).is_file())
    paths.update(p.relative_to(root).as_posix() for p in (root/'inputs').glob('*.json'))
    paths.update(p.relative_to(root).as_posix() for p in (root/'context').glob('*') if p.is_file())
    if (root/'integration/register-q81.patch').is_file():paths.add('integration/register-q81.patch')
    return sorted(paths)


def build_manifest(root):
    root=Path(root);files=[]
    for path in frozen_paths(root):
        p=root/path;files.append({'path':path,'sha256':sha(p),'bytes':p.stat().st_size})
    return {'schema':'q81-freeze-1','created_utc':datetime.now(timezone.utc).isoformat(),
            'files':files,'file_set_sha256':hashlib.sha256(canonical(files).encode()).hexdigest()}


def verify_manifest(root,manifest):
    root=Path(root).resolve()
    if type(manifest) is not dict or manifest.get('schema')!='q81-freeze-1':raise ValueError('invalid freeze schema')
    files=manifest.get('files')
    if type(files) is not list:raise ValueError('invalid manifest file list')
    if hashlib.sha256(canonical(files).encode()).hexdigest()!=manifest.get('file_set_sha256'):raise ValueError('manifest list digest mismatch')
    listed=[]
    for item in files:
        name=item.get('path')
        if type(name) is not str or Path(name).is_absolute() or '..' in Path(name).parts:raise ValueError('unsafe manifest path')
        p=(root/name).resolve()
        if not p.is_relative_to(root) or not p.is_file():raise ValueError('missing frozen file: '+name)
        if p.stat().st_size!=item.get('bytes') or sha(p)!=item.get('sha256'):raise ValueError('frozen file changed: '+name)
        listed.append(name)
    if listed!=frozen_paths(root):raise ValueError('frozen source set changed (added, removed or duplicated file)')
    return True


def create_manifest(root):
    root=Path(root);p=root/NAME
    if p.exists():raise ValueError('a freeze already exists; do not overwrite the experimental record')
    manifest=build_manifest(root);verify_manifest(root,manifest)
    with p.open('x',encoding='utf-8') as f:f.write(json.dumps(manifest,indent=2)+'\n')
    return manifest


def verify_holdout(root):
    root=Path(root);manifest=root/NAME;receipt_path=root/'holdout/selection-receipt.json'
    receipt=json.loads(receipt_path.read_text())
    if receipt.get('schema')!='q81-holdout-1':raise ValueError('holdout receipt schema mismatch')
    if receipt.get('freeze_sha256')!=sha(manifest):raise ValueError('holdout does not bind this freeze')
    path=receipt.get('input_path')
    if type(path) is not str or not path.startswith('holdout/') or '..' in Path(path).parts:raise ValueError('invalid holdout path')
    if receipt.get('input_sha256')!=sha(root/path):raise ValueError('holdout bytes changed')
    selected=json.loads((root/path).read_text())
    def semantic(x):
        if isinstance(x,dict):return {k:semantic(v) for k,v in x.items() if k not in ('id','title','metadata','notes','family')}
        if isinstance(x,list):return [semantic(v) for v in x]
        return x
    for disclosed_path in (root/'inputs').glob('*.json'):
        disclosed=json.loads(disclosed_path.read_text())
        if selected.get('id')==disclosed.get('id') or canonical(semantic(selected))==canonical(semantic(disclosed)):
            raise ValueError('holdout repeats a disclosed declaration')
    frozen=json.loads(manifest.read_text())
    if datetime.fromisoformat(receipt['selected_utc'])<=datetime.fromisoformat(frozen['created_utc']):raise ValueError('selection must follow freeze')
    return receipt


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--create',action='store_true');p.add_argument('--check',action='store_true')
    p.add_argument('--root',default=str(Path(__file__).resolve().parent));args=p.parse_args();root=Path(args.root)
    try:
        m=create_manifest(root) if args.create else json.loads((root/NAME).read_text())
        verify_manifest(root,m)
        print(json.dumps({'ok':True,'files':len(m['files']),'manifest_sha256':sha(root/NAME),'file_set_sha256':m['file_set_sha256']}))
        return 0
    except (ValueError,TypeError,KeyError,OSError) as e:
        print(json.dumps({'ok':False,'error':str(e)}),file=sys.stderr);return 1


if __name__=='__main__':raise SystemExit(main())
