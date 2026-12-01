#!/usr/bin/env python3
"""Freeze and replay core-source bytes. A local hash ledger is not a timestamp authority."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path, PurePosixPath


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_paths(root):
    root=Path(root)
    paths=[]
    for p in root.rglob('*'):
        relative=p.relative_to(root)
        if p.is_file() and p.suffix in ('.py','.js','.cjs') and '__pycache__' not in relative.parts:
            # Only this explicitly reserved directory may acquire a data-only
            # encoder after the freeze. The core imports nothing from it.
            if relative.parts[0] != 'holdout':
                paths.append(relative.as_posix())
    paths += [p for p in ('SCHEMA.md','PROOFS.md','VOCABULARY.md') if (root/p).is_file()]
    return sorted(paths)


def safe_path(root, relative):
    if type(relative) is not str:
        raise ValueError('manifest path is not a string')
    p=PurePosixPath(relative)
    if p.is_absolute() or not p.parts or any(x in ('..','.') for x in p.parts):
        raise ValueError('unsafe manifest path')
    root=Path(root).resolve(); q=root/relative
    if q.is_symlink() or not q.is_file() or not q.resolve().is_relative_to(root):
        raise ValueError('manifest path is absent or not a local regular file: '+relative)
    return q


def create_manifest(root,paths):
    if not paths or len(paths)!=len(set(paths)):
        raise ValueError('nonempty distinct path list required')
    entries=[]
    for relative in sorted(paths):
        p=safe_path(root,relative)
        entries.append(dict(path=relative,bytes=p.stat().st_size,sha256=digest(p)))
    return dict(schema='q69-freeze-v1',algorithm='sha256',
        created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        protocol='All listed executable and analysis sources frozen before world-4 selection. Later data-only encoding cannot modify these paths.',
        provenance_limit='Local chronological record; no external trusted timestamp or cryptographic guarantee of a human author\'s prior ignorance.',
        files=entries)


def verify_manifest(root,manifest):
    if manifest.get('schema')!='q69-freeze-v1' or manifest.get('algorithm')!='sha256':
        raise ValueError('unknown manifest schema or digest algorithm')
    entries=manifest.get('files')
    if not isinstance(entries,list) or not entries:
        raise ValueError('empty manifest')
    verified=[]
    for e in entries:
        if not isinstance(e,dict) or set(e)!= {'path','bytes','sha256'}:
            raise ValueError('invalid manifest entry')
        if e['path'] in verified:raise ValueError('duplicate frozen path')
        p=safe_path(root,e['path'])
        if type(e['bytes']) is not int or e['bytes']!=p.stat().st_size or e['sha256']!=digest(p):
            raise ValueError('frozen bytes changed: '+e['path'])
        verified.append(e['path'])
    if sorted(verified) != source_paths(root):
        raise ValueError('manifest source coverage differs from the current core source set')
    return verified


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['create','verify'])
    parser.add_argument('--root',default=str(Path(__file__).resolve().parent))
    parser.add_argument('--manifest',default='freeze-manifest.json')
    args=parser.parse_args();root=Path(args.root);out=root/args.manifest
    if args.action=='create':
        if out.exists():raise SystemExit('refusing to overwrite an existing freeze')
        paths=source_paths(root)
        m=create_manifest(root,paths);out.write_text(json.dumps(m,indent=2,sort_keys=True)+'\n')
    else:
        m=json.loads(out.read_text());verify_manifest(root,m)
    print(json.dumps(dict(status='ok',files=len(m['files']),manifest_sha256=digest(out)),sort_keys=True))


if __name__=='__main__':main()
