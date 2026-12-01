#!/usr/bin/env python3
"""Create or verify the immutable pre-challenge SHA-256 source manifest."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_paths(root):
    names=set()
    for pattern in ('**/*.py','**/*.js','**/*template.html','data/worlds*.json','data/interactive*.json'):
        names.update(str(p.relative_to(root)) for p in root.glob(pattern) if p.is_file())
    names.update(('PROOFS.md','SCHEMA.md','VOCABULARY.md','REQUEST.md'))
    return names


def verify(root=ROOT):
    manifest=json.loads((root/'freeze-manifest.json').read_text())
    if set(manifest['files']) != source_paths(root):
        raise ValueError('frozen source inventory differs from current inventory')
    failures=[]
    for name,wanted in manifest['files'].items():
        path=root/name
        if not path.is_file() or digest(path)!=wanted:
            failures.append(name)
    if failures:
        raise ValueError('frozen files changed or missing: '+', '.join(failures))
    return {'ok':True,'files':len(manifest['files']),
            'manifest_sha256':digest(root/'freeze-manifest.json')}


def create():
    target=ROOT/'freeze-manifest.json'
    if target.exists():
        raise ValueError('manifest already exists; refusal to silently refreeze')
    names=source_paths(ROOT)
    data={'algorithm':'SHA-256','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'protocol':'Freeze all engine, checker, compiler, tests, known inputs and mathematical-contract sources before selecting blind data.',
          'files':{name:digest(ROOT/name) for name in sorted(names)}}
    target.write_text(json.dumps(data,indent=2)+'\n')
    return verify()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--create',action='store_true')
    args=p.parse_args()
    print(json.dumps(create() if args.create else verify(),indent=2))


if __name__=='__main__':
    main()
