#!/usr/bin/env python3
"""One-time freeze before the holdout is selected or inspected."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def main():
    root=Path(__file__).resolve().parent
    target=root/'freeze_manifest.json'
    if target.exists():
        raise RuntimeError('a freeze already exists; refusing to overwrite')
    if (root/'data'/'world4.input.json').exists() or (root/'holdout_receipt.json').exists():
        raise RuntimeError('holdout must not exist at initial freeze')
    excluded={'freeze_manifest.json','holdout_receipt.json','holdout-selection.json','replay-results.json','REPLAY.md','MANIFEST.sha256'}
    files={}
    for path in sorted(root.rglob('*')):
        relative=path.relative_to(root).as_posix()
        if not path.is_file() or '__pycache__' in path.parts or relative in excluded or relative.startswith('data/world4.'):
            continue
        files[relative]=hashlib.sha256(path.read_bytes()).hexdigest()
    record={'schema':'q89.freeze.v1','created_utc':datetime.now(timezone.utc).isoformat(),
            'holdout_present':False,'files':files,
            'scope':'All shipped code, proofs, schemas, baseline inputs/certificates, and explorer bytes; later receipt and holdout data are separately hashed.'}
    target.write_text(json.dumps(record,sort_keys=True,separators=(',',':'))+'\n',encoding='ascii')
    print(json.dumps({'frozen_files':len(files),'manifest_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'created_utc':record['created_utc']},sort_keys=True))


if __name__=='__main__':
    main()
