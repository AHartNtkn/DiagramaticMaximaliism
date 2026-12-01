#!/usr/bin/env python3
"""Hash frozen rules before receiving a new mathematical control."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import platform
import sys
import sympy


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def aggregate(files):
    return hashlib.sha256(json.dumps(files,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def make(root,manifest):
    if manifest.exists():raise ValueError('refusing to overwrite an existing freeze manifest')
    if any((root/'holdout').rglob('*.json')):
        raise ValueError('refusing to freeze after a holdout JSON record already exists')
    selected=sorted(set([*root.glob('*.py'),*root.glob('tests/*.py'),*root.glob('specs/*.json'),
                         root/'VOCABULARY.md',root/'SCHEMA.md',root/'requirements.txt',
                         root/'SCOPE-PROOFS.md',root/'docs/CONTRACT.md',root/'README-render.md']))
    files={str(p.relative_to(root)):sha(p) for p in selected}
    data={'schema':'cg-freeze/1','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'sha256':aggregate(files),'files':files,
          'environment':{'python':platform.python_version(),'sympy':sympy.__version__},
          'fourth_specification_present':False}
    manifest.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    return data


def verify(root,manifest):
    data=json.loads(manifest.read_text())
    wrong=[name for name,digest in data['files'].items() if not(root/name).is_file() or sha(root/name)!=digest]
    if wrong:raise ValueError('frozen files differ: '+', '.join(wrong))
    if aggregate(data['files'])!=data['sha256']:raise ValueError('manifest aggregate mismatch')
    return {'verified':True,'sha256':data['sha256'],'file_count':len(data['files'])}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation',choices=['create','verify']);parser.add_argument('manifest',type=Path)
    args=parser.parse_args();root=Path(__file__).resolve().parent
    try:result=make(root,args.manifest) if args.operation=='create' else verify(root,args.manifest)
    except (ValueError,OSError) as exc:print(json.dumps({'verified':False,'error':str(exc)}));return 1
    print(json.dumps({k:v for k,v in result.items() if k!='files'},sort_keys=True));return 0


if __name__=='__main__':sys.exit(main())
