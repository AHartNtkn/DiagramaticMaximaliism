#!/usr/bin/env python3
"""Create the one-time Q82 code freeze, before an unseen input is selected."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--create', action='store_true', required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    target = root / 'freeze-manifest.json'
    if target.exists():
        raise SystemExit('Refusing to overwrite an existing freeze manifest.')
    if (root / 'inputs' / 'holdout.json').exists() or (root / 'HOLDOUT.md').exists():
        raise SystemExit('Refusing to freeze after a holdout input has been recorded.')
    names = ['synthesizer.py', 'checker.py', 'explorer_template.html', 'test_explorer.js',
             'test_core.py', 'test_worlds.py', 'test_properties.py', 'test_checker.py',
             'run_all.py', 'freeze.py', 'make_training_inputs.py', 'SCHEMA.md']
    names += sorted(str(p.relative_to(root)) for p in (root / 'inputs').glob('*.json'))
    for name in names:
        if not (root / name).is_file():
            raise SystemExit('Missing freeze dependency: ' + name)
    data = {'schema': 'q82-freeze-v1',
            'created_utc': datetime.now(timezone.utc).isoformat(),
            'stage': 'Executable code and training inputs frozen before holdout selection',
            'files': {name: digest(root / name) for name in sorted(names)}}
    target.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps({'status': 'FROZEN', 'files': len(names), 'sha256': digest(target),
                      'created_utc': data['created_utc']}))


if __name__ == '__main__':
    main()
