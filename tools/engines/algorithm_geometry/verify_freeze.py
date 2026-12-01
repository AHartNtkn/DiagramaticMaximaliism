#!/usr/bin/env python3
"""Verify exact core-source hashes without importing any execution implementation."""
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent


def verify(root=ROOT):
    manifest_path = root / 'freeze-manifest.json'
    raw = manifest_path.read_bytes()
    manifest = json.loads(raw)
    if manifest.get('format') != 'q76-freeze-v1' or not manifest.get('files'):
        raise ValueError('invalid manifest')
    for name, expected in manifest['files'].items():
        path = root / name
        if path.is_symlink() or root.resolve() not in path.resolve().parents:
            raise ValueError('nonlocal frozen source')
        observed = hashlib.sha256(path.read_bytes()).hexdigest()
        if observed != expected:
            raise ValueError('frozen source changed: ' + name)
    selection = root / 'holdout-selection.json'
    if selection.exists():
        record = json.loads(selection.read_bytes())
        if record['freeze_sha256'] != hashlib.sha256(raw).hexdigest():
            raise ValueError('holdout selected against another freeze')
    return {'status': 'ok', 'frozen_files': len(manifest['files']),
            'freeze_sha256': hashlib.sha256(raw).hexdigest()}


if __name__ == '__main__':
    try:
        print(json.dumps(verify(), sort_keys=True))
    except (OSError, ValueError, KeyError) as error:
        print(json.dumps({'status': 'rejected', 'reason': str(error)}))
        sys.exit(1)
