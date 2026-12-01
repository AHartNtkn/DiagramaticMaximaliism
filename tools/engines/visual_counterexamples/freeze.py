#!/usr/bin/env python3
"""Create once, or verify, the prospective Q74 source freeze."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/'freeze-manifest.json'
DOCS=('DESIGN.md','SCHEMA.md','VOCABULARY.md','PROOFS.md','Q74-request-01.md')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def frozen_paths():
    paths={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*')
           if p.is_file() and p.suffix in ('.py','.js') and '__pycache__' not in p.parts}
    paths.update(DOCS)
    paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'claims').glob('*.json'))
    return sorted(paths)

def verify():
    data=json.loads(MANIFEST.read_text())
    if data.get('schema')!='q74-freeze-v1':
        raise ValueError('bad freeze schema')
    records=data['files']
    paths=[r['path'] for r in records]
    if paths!=frozen_paths():
        raise ValueError('frozen source set changed (including added source files)')
    for row in records:
        p=ROOT/row['path']
        if not p.is_file() or p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:
            raise ValueError('frozen source mismatch: '+row['path'])
    return dict(ok=True,files=len(records),manifest_sha256=sha(MANIFEST),frozen_utc=data['frozen_utc'])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['create','verify'])
    args=parser.parse_args()
    if args.action=='create':
        if MANIFEST.exists():
            raise ValueError('freeze already exists; never silently refreeze a holdout')
        records=[]
        for name in frozen_paths():
            p=ROOT/name
            records.append(dict(path=name,bytes=p.stat().st_size,sha256=sha(p)))
        data=dict(schema='q74-freeze-v1',frozen_utc=datetime.now(timezone.utc).isoformat(),
                  selection_rule='Select and encode blind false and true claims only after this manifest exists; never modify frozen sources afterward.',files=records)
        MANIFEST.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    print(json.dumps(verify(),sort_keys=True))

if __name__=='__main__':
    try: main()
    except (OSError,ValueError,KeyError,TypeError) as e:
        print(json.dumps({'ok':False,'error':str(e)}),file=sys.stderr)
        sys.exit(1)
