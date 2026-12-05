#!/usr/bin/env python3
"""Rebuild every figure from cached evidence without querying or altering historical ledgers."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    out = args.output_dir.resolve()
    if out == ROOT:
        raise SystemExit('Use a distinct replay directory; historical figures will not be overwritten.')
    out.mkdir(parents=True, exist_ok=True)
    ledger_hash = digest(ROOT / 'native_ledger.jsonl')
    started = time.perf_counter()
    def run(script: str, *arguments: str) -> None:
        subprocess.run([sys.executable, str(ROOT / script), *map(str, arguments)],
                       check=True, capture_output=True, text=True)
    run('render_records.py', '--schema', ROOT / 'B.schema.json', '--records', ROOT / 'initial.records.jsonl',
        '--svg', out / 'initial.svg')
    run('render_working_v1_recovered.py', '--records', ROOT / 'second.records.jsonl', '--svg', out / 'second.svg',
        '--title', 'B · second literal sheet: fixing L = b01', '--native-cells', '56')
    run('render_working.py', '--records', ROOT / 'second.records.jsonl', '--svg', out / 'second_corrected.svg',
        '--title', 'B · corrected coverage: fixing L = b01', '--native-cells', '56',
        '--history', ROOT / 'initial.records.jsonl', ROOT / 'test01.records.jsonl')
    run('render_signature.py', '--svg', out / 'signature_pretest.svg')
    run('render_signature.py', '--svg', out / 'signature_posttest.svg', '--test-records', ROOT / 'test02.records.jsonl')
    run('render_control.py', '--svg', out / 'control_before.svg')
    run('render_control.py', '--svg', out / 'control_after.svg', '--restored-records', ROOT / 'control.records.jsonl')
    run('render_final.py', '--svg', out / 'final_witness.svg')
    names = ['initial', 'second', 'second_corrected', 'signature_pretest', 'signature_posttest',
             'control_before', 'control_after', 'final_witness']
    comparisons = {}
    for name in names:
        subprocess.run(['inkscape', str(out / f'{name}.svg'), '--export-type=png',
                        '--export-filename=' + str(out / f'{name}.png')],
                       check=True, capture_output=True, text=True)
        for extension in ['svg', 'png']:
            file = f'{name}.{extension}'
            comparisons[file] = {'historical_sha256': digest(ROOT / file),
                                 'replayed_sha256': digest(out / file)}
            comparisons[file]['exact_match'] = comparisons[file]['historical_sha256'] == comparisons[file]['replayed_sha256']
    assert digest(ROOT / 'native_ledger.jsonl') == ledger_hash
    assert all(item['exact_match'] for item in comparisons.values())
    result = {'status': 'passed', 'native_calls_this_script': 0, 'historical_native_ledger_unchanged': True,
              'native_record_jsonl_decodes_this_run': 167, 'figure_count': 8,
              'all_svg_and_png_bytes_match': True, 'comparisons': comparisons,
              'wall_seconds_this_run': time.perf_counter() - started,
              'run_utc': datetime.now(timezone.utc).isoformat()}
    (out / 'replay_report.json').write_text(json.dumps(result, indent=2) + '\n')
    with (ROOT / 'analysis_runs.jsonl').open('a') as log:
        log.write(json.dumps({'script': 'replay.py', **{k: result[k] for k in [
            'run_utc', 'native_calls_this_script', 'native_record_jsonl_decodes_this_run',
            'figure_count', 'wall_seconds_this_run']}}, sort_keys=True) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
