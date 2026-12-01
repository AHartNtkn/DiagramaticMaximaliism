#!/usr/bin/env python3
"""Create a one-time integrity manifest before a new transfer input is supplied."""
import datetime
import hashlib
import json
from pathlib import Path


def main():
    root=Path(__file__).resolve().parent;target=root/'freeze-manifest.json'
    if target.exists():raise SystemExit('Refusing to replace an existing freeze manifest')
    selected=sorted([p for p in root.iterdir() if p.is_file() and (p.suffix in ['.py','.html','.js'] or p.name in
                     ['incidence_data.json','graph_data.json','braid_data.json','graph_lower_bound_audit.json','PROOFS.md','VOCABULARY.md','SCHEMA.md'])]+[root/'reports'/'training.json'])
    files={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in selected}
    manifest={'schema':'q63.freeze.v1','created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'scope':'executable code, tests, exact training inputs, gallery, proof and schema contracts',
              'transfer_policy':'new input supplied after this manifest; no frozen-file edits or repairs thereafter',
              'timestamp_status':'local process record, not an external timestamp authority',
              'files':files}
    target.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    print(json.dumps({'manifest_sha256':digest,'files':len(files),'created_at_utc':manifest['created_at_utc']}))


if __name__=='__main__':main()
