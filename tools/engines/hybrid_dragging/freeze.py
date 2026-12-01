#!/usr/bin/env python3
"""Create once, then verify the pre-holdout executable-source SHA-256 freeze."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def executable_files(root):
    return sorted(p for p in root.rglob('*') if p.is_file() and p.suffix in ('.py','.js')
                  and '__pycache__' not in p.parts and not any(part.startswith('.') for part in p.relative_to(root).parts))


def create(root,manifest_path):
    root=Path(root).resolve();manifest_path=Path(manifest_path).resolve()
    if manifest_path.exists():
        raise FileExistsError('Refusing to overwrite an existing freeze manifest')
    paths=executable_files(root)
    paths += [root/name for name in ['SCHEMA.md','VOCABULARY.md','checker-interface.md'] if (root/name).is_file()]
    paths += sorted((root/'worlds').glob('*.json'))
    files={str(p.relative_to(root)):digest(p) for p in sorted(set(paths))}
    result={'schema':'q72-freeze-1','created_utc':datetime.now(timezone.utc).isoformat(),
            'purpose':'All executable sources, checker schema, and declared controls frozen before holdout selection.',
            'files':files,'aggregate_sha256':hashlib.sha256(canonical(files)).hexdigest(),
            'control_inputs':[str(p.relative_to(root)) for p in sorted((root/'worlds').glob('*.json'))]}
    manifest_path.write_text(json.dumps(result,indent=2)+'\n')
    return result


def verify(root,manifest_path):
    root=Path(root).resolve();manifest_path=Path(manifest_path).resolve()
    data=json.loads(manifest_path.read_text())
    if data.get('schema')!='q72-freeze-1':
        raise ValueError('Unknown source-freeze schema')
    files=data['files']
    if hashlib.sha256(canonical(files)).hexdigest()!=data['aggregate_sha256']:
        raise ValueError('Freeze file-map digest mismatch')
    for name,expected in files.items():
        file=(root/name).resolve()
        if not file.is_relative_to(root) or not file.is_file() or digest(file)!=expected:
            raise ValueError('Frozen source changed or disappeared: '+name)
    for file in executable_files(root):
        if str(file.relative_to(root)) not in files:
            raise ValueError('Unfrozen executable source added: '+str(file.relative_to(root)))
    return {'verified':True,'files':len(files),'aggregate_sha256':data['aggregate_sha256'],
            'manifest_sha256':digest(manifest_path)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation',choices=['create','verify'])
    parser.add_argument('manifest',nargs='?',default='freeze-manifest.json')
    args=parser.parse_args();root=Path(__file__).resolve().parent
    path=Path(args.manifest)
    if not path.is_absolute():path=root/path
    try:
        result=create(root,path) if args.operation=='create' else verify(root,path)
        print(json.dumps(result,indent=2))
    except (ValueError,OSError,KeyError) as error:
        parser.exit(1,str(error)+'\n')


if __name__=='__main__':main()
