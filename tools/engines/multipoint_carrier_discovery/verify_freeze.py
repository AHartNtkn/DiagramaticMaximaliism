#!/usr/bin/env python3
"""Read-only SHA-256 verification of the pre-holdout freeze and holdout inputs."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-holdout',action='store_true')
    args=parser.parse_args()
    root=Path(__file__).resolve().parent
    manifest_path=root/'FREEZE.json'
    manifest=json.loads(manifest_path.read_text())
    if manifest.get('schema') != 'q101.freeze/1':
        raise ValueError('wrong freeze schema')
    files=manifest['files']
    if not {'engine.py','checker.py','PROOFS.md','SCHEMA.md'} <= set(files):
        raise ValueError('required core files missing from freeze')
    for name,wanted in files.items():
        rel=PurePosixPath(name)
        if rel.is_absolute() or '..' in rel.parts:
            raise ValueError('unsafe manifest path')
        path=root/rel
        if not path.is_file() or digest(path) != wanted:
            raise ValueError('frozen file mismatch: '+name)
    holdout=root/'holdout'/'pre-execution.json'
    count=0
    if args.require_holdout or holdout.exists():
        pre=json.loads(holdout.read_text())
        if pre.get('schema') != 'q101.holdout-pre-execution/1' or pre.get('freeze_sha256') != digest(manifest_path):
            raise ValueError('holdout freeze binding mismatch')
        sources=sorted((root/'holdout').glob('*.spec.json'))
        expected={path.name:digest(path) for path in sources}
        if len(expected)<2 or expected != pre.get('specs'):
            raise ValueError('holdout source digest mismatch')
        count=len(expected)
    print(json.dumps({'valid':True,'frozen_files':len(files),'holdout_specs':count},sort_keys=True))


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,TypeError) as error:
        print('FAIL: '+str(error),file=sys.stderr)
        raise SystemExit(1)
