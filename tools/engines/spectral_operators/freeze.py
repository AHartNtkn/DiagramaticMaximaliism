#!/usr/bin/env python3
"""Create or verify the executable SHA-256 freeze manifest."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def covered(root=ROOT):
    return sorted(p.relative_to(root).as_posix() for p in root.rglob('*')
                  if p.is_file() and (p.suffix in ('.py','.js') or p.name=='workbench.html.in')
                  and '__pycache__' not in p.parts and 'results' not in p.relative_to(root).parts)
def verify(root=ROOT):
    m=json.loads((root/'freeze-manifest.json').read_text())
    if m['schema']!='q80.freeze.v1': raise ValueError('manifest schema')
    if covered(root)!=sorted(m['files']): raise ValueError('executable file set differs from freeze')
    for rel,h in m['files'].items():
        if digest(root/rel)!=h: raise ValueError('changed after freeze: '+rel)
    if digest(root/'data/base-input.json')!=m['base_input_sha256']: raise ValueError('base input changed after freeze')
    return {'files':len(m['files']),'manifest_sha256':digest(root/'freeze-manifest.json'),'frozen_at_utc':m['frozen_at_utc']}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--create',action='store_true');args=ap.parse_args()
    p=ROOT/'freeze-manifest.json'
    if args.create:
        if p.exists(): raise SystemExit('refusing to replace an existing freeze')
        if (ROOT/'data/holdout-input.json').exists(): raise SystemExit('holdout already selected; cannot claim post-freeze selection')
        m={'schema':'q80.freeze.v1','frozen_at_utc':datetime.now(timezone.utc).isoformat(),'files':{r:digest(ROOT/r) for r in covered()},'base_input_sha256':digest(ROOT/'data/base-input.json'),'holdout_policy':'All executable sources, HTML template, and tests frozen before separate agent selects data/holdout-input.json. No code edits after freeze.'}
        p.write_text(json.dumps(m,sort_keys=True,indent=2)+'\n')
    print(json.dumps(verify(),sort_keys=True))
if __name__=='__main__': main()
