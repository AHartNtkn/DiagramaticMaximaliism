#!/usr/bin/env python3
"""Run the declared exploratory batch and draw it without printing values."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main() -> None:
    if (ROOT / 'second.records.jsonl').exists():
        raise SystemExit('Second records already exist; refusing duplicate requests.')
    requests = [{'operation': op, 'args': ['b01', f'b{i:02}']}
                for i in range(2, 16) for op in ['join', 'meet']]
    (ROOT / 'second.requests.json').write_text(json.dumps(requests, indent=2) + '\n')
    subprocess.run([sys.executable, str(ROOT.parent / 'sources/query.py'), 'designer_b', 'B',
                    '@' + str(ROOT / 'second.requests.json'), '--out', str(ROOT / 'second.records.jsonl')],
                   check=True, capture_output=True, text=True)
    subprocess.run([sys.executable, str(ROOT / 'render_working.py'), '--records', str(ROOT / 'second.records.jsonl'),
                    '--svg', str(ROOT / 'second.svg'), '--title', 'B · second literal sheet: fixing L = b01', '--native-cells', '56'], check=True)
    subprocess.run(['inkscape', str(ROOT / 'second.svg'), '--export-type=png', '--export-filename=' + str(ROOT / 'second.png')],
                   check=True, capture_output=True, text=True)
    names = ['STEP_02_PLAN.md', 'second.requests.json', 'second.records.jsonl', 'second.svg', 'second.png', 'render_working.py', 'prepare_second.py']
    manifest = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in names}
    (ROOT / 'second.sha256.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps({'native_cells_this_batch': 28, 'cumulative_native_cells': 56, 'sha256': manifest}, indent=2))


if __name__ == '__main__':
    main()
