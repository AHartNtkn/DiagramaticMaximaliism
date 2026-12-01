#!/usr/bin/env python3
"""Create once, or verify, Q64's pre-disclosure code commitment."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_paths(root):
    names={p.name for p in root.glob('*.py')}
    names.update(['SCHEMA.md','PROOFS.md','VOCABULARY.md','BLIND-PROTOCOL.md',
                  'fixtures/controls.json','controls.cert.json'])
    return sorted(names)


def create(root=ROOT):
    path=root/'freeze-manifest.json'
    if path.exists():
        raise ValueError('An existing freeze is not overwritten. A new round requires a new directory and a fresh unseen control.')
    entries=[]
    for name in frozen_paths(root):
        p=root/name
        if not p.is_file(): raise ValueError('Required pre-freeze file is missing: '+name)
        entries.append(dict(path=name,sha256=sha(p),bytes=p.stat().st_size))
    manifest=dict(version=1,created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        condition='No fourth control has been selected or encoded. Disclose this manifest SHA-256 before selection.',
        scope='All top-level Python source, structural schema, universal proofs, vocabulary, blind protocol, disclosed raw control and its certificate.',
        entries=entries)
    path.write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    return dict(valid=True,manifest_sha256=sha(path),files=len(entries),created_utc=manifest['created_utc'])


def verify(root=ROOT):
    path=root/'freeze-manifest.json'; manifest=json.loads(path.read_text(encoding='utf-8'))
    if manifest.get('version')!=1 or not isinstance(manifest.get('entries'),list): raise ValueError('Invalid manifest')
    listed=[]
    for item in manifest['entries']:
        name=item['path']; p=(root/name).resolve()
        if not p.is_relative_to(root.resolve()) or name in listed: raise ValueError('Invalid manifest path')
        listed.append(name)
        if not p.is_file() or p.stat().st_size!=item['bytes'] or sha(p)!=item['sha256']:
            raise ValueError('Frozen bytes changed: '+name)
    if sorted(listed)!=frozen_paths(root): raise ValueError('Frozen source list changed')
    return dict(valid=True,manifest_sha256=sha(path),files=len(listed),created_utc=manifest['created_utc'])


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('action',choices=['create','verify']); args=ap.parse_args()
    print(json.dumps(create() if args.action=='create' else verify(),sort_keys=True))


if __name__=='__main__':
    main()
