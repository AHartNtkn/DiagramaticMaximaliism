#!/usr/bin/env python3
"""Verify Q184-03 and replay its figures in a disposable copy, without oracle calls.

Python 3.10+, Node.js and Inkscape must be on PATH for the complete replay.
The supplied historical files are never used as output locations.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): digest(p)
            for p in sorted(root.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts}


def load(root: Path, name: str):
    return json.loads((root / name).read_text())


def verify_package(root: Path) -> dict:
    manifest = load(root, 'PACKAGE-MANIFEST.json')
    checked = 0
    for name, metadata in manifest['files'].items():
        file = root / name
        assert file.is_file(), f'Missing packaged file: {name}'
        assert file.stat().st_size == metadata['bytes'], f'Length mismatch: {name}'
        assert digest(file) == metadata['sha256'], f'Hash mismatch: {name}'
        checked += 1
    assert checked == manifest['file_count']
    assert set(files(root)) == set(manifest['files']) | {'PACKAGE-MANIFEST.json'}
    return {'files_checked': checked, 'every_packaged_file_matches': True}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path,
                        help='An empty directory outside this package for regenerated files and the report.')
    parser.add_argument('--hashes-only', action='store_true',
                        help='Check the complete package manifest without running mathematical or image replays.')
    args = parser.parse_args()
    verified = verify_package(ROOT)
    if args.hashes_only:
        print(json.dumps({'status': 'passed', 'package': verified}, indent=2))
        return
    dependencies = {name: shutil.which(name) for name in ('node', 'inkscape')}
    absent = [name for name, command in dependencies.items() if command is None]
    if absent:
        raise SystemExit('Full replay requires these programs on PATH: ' + ', '.join(absent)
                         + '. Use --hashes-only to check the archived bytes without them.')
    if args.output_dir:
        output = args.output_dir.resolve()
        if output == ROOT or ROOT in output.parents or output in ROOT.parents:
            raise SystemExit('The replay output must be outside the supplied package and its ancestors.')
        if output.exists() and any(output.iterdir()):
            raise SystemExit('Use an empty output directory; existing work will not be overwritten.')
        output.mkdir(parents=True, exist_ok=True)
    else:
        output = Path(tempfile.mkdtemp(prefix='q184-03-replay-')).resolve()
    original = files(ROOT)
    run = output / 'package-copy'
    shutil.copytree(ROOT, run, ignore=shutil.ignore_patterns('__pycache__'))
    logdir = output / 'logs'
    logdir.mkdir()
    env = os.environ.copy()
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    events = []
    ledger_before = files(run / 'custodian/ledgers')

    def execute(label: str, command: list[str]) -> None:
        result = subprocess.run(command, cwd=output, env=env, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        (logdir / (label + '.stdout.txt')).write_text(result.stdout)
        (logdir / (label + '.stderr.txt')).write_text(result.stderr)
        events.append({'stage': label, 'returncode': result.returncode})
        if result.returncode:
            raise RuntimeError(f'{label} failed. See {logdir / (label + ".stderr.txt")}')

    def py(label: str, script: str, *arguments: str) -> None:
        execute(label, [sys.executable, str(run / script), *map(str, arguments)])

    # Verify chronological commitments before any local report is regenerated.
    py('independent-record-audit', 'review/audit_checks.py')
    audit = load(run, 'review/AUDIT-CHECKS.json')
    assert audit['method_hash_matches']
    for name, check in audit['hash_manifests'].items():
        if check['mismatches']:
            assert name == 'designer-b/second.sha256.json'
            assert set(check['mismatches']) == {'render_working.py'}
            assert check['version_resolution']['historical_bytes_match_original_manifest']
    py('committed-native-audit', 'review/native_audit_checks.py')
    py('source-and-version-provenance', 'review/provenance_audit_checks.py')
    py('designer-a-history', 'designer-a/audit.py')
    py('designer-b-proof', 'designer-b/verify_all.py')
    py('symbolic-a-proof', 'symbolic/A_verify.py')
    py('symbolic-b-proof', 'symbolic/B_verify.py')
    py('designer-a-figure-replay', 'designer-a/replay_all.py', '--output-dir', output / 'figures-a')
    py('designer-b-figure-replay', 'designer-b/replay.py', '--output-dir', output / 'figures-b')
    workbench_before = digest(run / 'Q184-03-workbench.html')
    reader_before = digest(run / 'Q184-03-reader.html')
    py('build-workbench', 'build_workbench.py')
    py('build-reader', 'build_reader.py')
    assert digest(run / 'Q184-03-workbench.html') == workbench_before
    assert digest(run / 'Q184-03-reader.html') == reader_before
    execute('workbench-state-checks', [dependencies['node'], str(run / 'check_workbench.js')])
    native = load(run, 'review/NATIVE-AUDIT-CHECKS.json')
    assert native['new_native_oracle_calls'] == 0
    assert files(run / 'custodian/ledgers') == ledger_before
    assert files(ROOT) == original, 'The supplied historical package changed during replay.'
    a = load(output, 'figures-a/replay_report.json')
    b = load(output, 'figures-b/replay_report.json')
    result = {
        'status': 'passed', 'completed_utc': datetime.now(timezone.utc).isoformat(),
        'package': verified, 'stages': events,
        'original_package_unchanged': True, 'all_native_ledgers_unchanged': True,
        'new_native_oracle_requests': 0,
        'figure_replay': {'A': len(a['figure_byte_matches']) // 2,
                          'B': b['figure_count'], 'every_svg_and_png_byte_matches': True},
        'standalone_html_rebuilds_byte_identical': True,
        'native_table_audit_evaluations': native['direct_loaded_native_table_evaluations_total'],
        'additional_provenance_table_comparisons': load(run, 'review/PROVENANCE-AUDIT.json')['direct_committed_table_comparisons_this_audit'],
        'workbench_local_table_lookups': load(run, 'review/WORKBENCH-CHECKS.json')['local_embedded_table_lookups_this_check'],
        'historical_investigator_requests': {role: check['records'] for role, check in audit['fixed_records'].items()},
        'scope': 'Exact mathematics, chronology, files and local state transitions. No browser interaction or human perception study.',
        'output_directory': str(output)
    }
    (output / 'REPRODUCTION-RESULT.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
