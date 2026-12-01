#!/usr/bin/env python3
"""Create or verify an immutable, relative-path source manifest."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_files(root):
    return sorted(p for p in Path(root).rglob('*')
                  if p.is_file() and p.suffix in ('.py','.js')
                  and '__pycache__' not in p.parts)


def create(root):
    root=Path(root)
    records=[{'path':p.relative_to(root).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}
             for p in source_files(root)]
    return {'schema':'q79.freeze.v1','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'scope':'Every Python and JavaScript source file, including synthesizer, checker, compiler, tests and freeze verifier.',
            'selection_policy':'No fourth-world input is selected or encoded until this manifest exists and verification succeeds.',
            'files':records,
            'source_set_sha256':hashlib.sha256(json.dumps(records,sort_keys=True,separators=(',',':')).encode()).hexdigest()}


def verify(root,manifest):
    root=Path(root)
    if manifest.get('schema')!='q79.freeze.v1':
        raise ValueError('bad freeze schema')
    records=manifest['files']
    names=[r['path'] for r in records]
    if len(names)!=len(set(names)) or names!=sorted(names):
        raise ValueError('duplicate or unsorted freeze paths')
    actual=[p.relative_to(root).as_posix() for p in source_files(root)]
    if names!=actual:
        raise ValueError('frozen source file set changed')
    for r in records:
        p=root/r['path']
        if Path(r['path']).is_absolute() or '..' in Path(r['path']).parts:
            raise ValueError('unsafe manifest path')
        if p.stat().st_size!=r['bytes'] or sha(p)!=r['sha256']:
            raise ValueError('frozen source changed: '+r['path'])
    h=hashlib.sha256(json.dumps(records,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if h!=manifest['source_set_sha256']:
        raise ValueError('source-set digest mismatch')
    return True


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['create','verify']);p.add_argument('--root',default=str(Path(__file__).resolve().parent))
    a=p.parse_args();root=Path(a.root); target=root/'freeze-manifest.json'
    if a.action=='create':
        if target.exists():
            raise SystemExit('Refusing to overwrite an existing freeze manifest.')
        value=create(root);target.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
    else:
        value=json.loads(target.read_text());verify(root,value)
    print(json.dumps({'status':'ok','source_files':len(value['files']),'source_set_sha256':value['source_set_sha256']},sort_keys=True))


if __name__=='__main__':main()
