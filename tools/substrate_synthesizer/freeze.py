#!/usr/bin/env python3
"""Create or verify the exact, prospective Q55 revision-2 content freeze."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
EXCLUDED=['finite commutative rings','finite topologies','reversible edit graphs',
          'cyclic group and nonassociative order-5 loops','S3 (revision-1 transfer)']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def aggregate(files):
    return hashlib.sha256(json.dumps(files,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def source_files():
    files=list(ROOT.glob('*.py'))
    files.extend(ROOT/name for name in ('README.md','SCHEMA.md','CONTRACT.md','VOCABULARY.md',
                 'PROOFS.md','observations.json','test_inputs.json','Q55-request-02.md'))
    files.extend((ROOT/'inputs').glob('*.json'))
    return sorted({p.relative_to(ROOT).as_posix() for p in files})


def create(path):
    path=Path(path)
    if path.exists():
        raise ValueError('refusing to overwrite an existing freeze; verify it instead')
    files={name:sha(ROOT/name) for name in source_files()}
    record={'format':'q55r2-content-freeze-v1',
            'created_at':datetime.now(timezone.utc).isoformat(),
            'files':files,'aggregate_sha256':aggregate(files),
            'excluded_transfer_families':EXCLUDED,
            'selection_status':'No new transfer theory selected at freeze creation.'}
    path.write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
    return verify(path)


def verify(path):
    path=Path(path)
    record=json.loads(path.read_text())
    files=record['files']
    if not files or aggregate(files)!=record['aggregate_sha256']:
        raise ValueError('invalid aggregate content hash')
    for name,digest in files.items():
        p=(ROOT/name).resolve()
        if Path(name).is_absolute() or not p.is_relative_to(ROOT):
            raise ValueError('frozen path escapes project')
        if sha(p)!=digest:
            raise ValueError('frozen file changed: '+name)
    return {'status':'verified','file_count':len(files),'aggregate_sha256':record['aggregate_sha256'],
            'manifest_sha256':sha(path),'created_at':record['created_at']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['create','verify'])
    p.add_argument('manifest',nargs='?',type=Path,default=ROOT/'freeze.json')
    args=p.parse_args()
    result=create(args.manifest) if args.action=='create' else verify(args.manifest)
    print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    main()
