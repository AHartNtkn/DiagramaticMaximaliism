#!/usr/bin/env python3
"""Hash or verify all executable Q61 synthesis/checking/compiler sources."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


def inventory(root):
    root=Path(root)
    paths={p.relative_to(root).as_posix() for suffix in ('*.py','*.js','*.mjs') for p in root.glob(suffix) if p.is_file()}
    for dirname in ('tests','specs','regressions'):
        folder=root/dirname
        if folder.exists():
            paths.update(p.relative_to(root).as_posix() for p in folder.rglob('*') if p.is_file() and p.suffix in ('.py','.js','.mjs','.json') and '__pycache__' not in p.parts)
    for name in ('CONTRACT.md','SCHEMA.md','VOCABULARY.md','PROOFS.md'):
        if (root/name).is_file(): paths.add(name)
    return sorted(paths)


def _aggregate(files):
    raw=json.dumps(files,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
    return hashlib.sha256(raw).hexdigest()


def create(root):
    root=Path(root)
    files={name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in inventory(root)}
    return dict(schema='q61/freeze/1',created_utc=datetime.now(timezone.utc).isoformat(),
                files=files,aggregate_sha256=_aggregate(files),
                chronology_claim='Created before holdout selection in this execution; not a trusted external timestamp.')


def verify(root,manifest):
    root=Path(root); errors=[]
    if manifest.get('schema')!='q61/freeze/1': return ['unknown manifest schema']
    files=manifest.get('files',{})
    if _aggregate(files)!=manifest.get('aggregate_sha256'): errors.append('manifest aggregate mismatch')
    current=set(inventory(root))
    for name,expected in files.items():
        if name not in current: errors.append('missing:'+name)
        elif hashlib.sha256((root/name).read_bytes()).hexdigest()!=expected: errors.append('changed:'+name)
    errors += ['added:'+name for name in sorted(current-set(files))]
    return errors


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['create','verify'])
    parser.add_argument('manifest',nargs='?',default='freeze-manifest.json')
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
    args=parser.parse_args(); path=Path(args.manifest)
    if args.command=='create':
        if path.exists(): raise SystemExit('Refusing to replace an existing freeze manifest.')
        manifest=create(args.root)
        path.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
        print(json.dumps(dict(status='frozen',files=len(manifest['files']),aggregate_sha256=manifest['aggregate_sha256'])))
    else:
        manifest=json.loads(path.read_text()); errors=verify(args.root,manifest)
        print(json.dumps(dict(status='rejected' if errors else 'ok',files=len(manifest['files']),errors=errors,
                              aggregate_sha256=manifest['aggregate_sha256'])))
        raise SystemExit(bool(errors))


if __name__=='__main__': main()
