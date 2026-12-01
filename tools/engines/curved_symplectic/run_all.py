#!/usr/bin/env python3
"""Reproduce proofs' finite witnesses, independent checks, UI states and integrity.

No third-party Python or Node modules are used. --pre-freeze is exclusively the
preparation gate; the default requires the preserved freeze manifest.
"""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def compare_bytes(a, b):
    if Path(a).read_bytes() != Path(b).read_bytes():
        raise ValueError(f'deterministic reproduction differs: {Path(a).name}')
    return sha(a)


def audit_checker(path):
    tree = ast.parse(Path(path).read_text(encoding='utf-8'))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(x.name.split('.')[0] for x in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level or node.module is None:
                raise ValueError('checker has a relative import')
            imported.add(node.module.split('.')[0])
        elif isinstance(node, ast.Call):
            name = node.func.id if isinstance(node.func, ast.Name) else node.func.attr if isinstance(node.func, ast.Attribute) else ''
            if name in {'__import__', 'import_module', 'eval', 'exec'}:
                raise ValueError('checker has a dynamic code/import operation')
        elif isinstance(node, ast.Constant) and type(node.value) is float:
            raise ValueError('checker has a floating-point constant')
    extra = imported-set(sys.stdlib_module_names)
    if extra:
        raise ValueError('checker has non-stdlib imports: '+', '.join(sorted(extra)))
    return {'imports': sorted(imported), 'sibling_imports': [], 'floating_constants': 0}


def command(args, cwd, log):
    result = subprocess.run([str(a) for a in args], cwd=cwd, capture_output=True, text=True, timeout=180)
    text = result.stdout + result.stderr
    Path(log).parent.mkdir(parents=True, exist_ok=True)
    Path(log).write_text(text, encoding='utf-8')
    if result.returncode:
        raise ValueError(f'command failed ({result.returncode}): {args[0]} {args[1:]}\n{text[-4500:]}')
    return result.stdout, result.stderr


def _node_counts(stdout):
    match = re.search(r'\{[^\n]*\}', stdout)
    if not match:
        raise ValueError('Node did not report its agreement counts')
    return json.loads(match.group(0))


def run(root=ROOT, pre_freeze=False, clean_room=False):
    root = Path(root).resolve()
    reports = root/'reports'
    reports.mkdir(exist_ok=True)
    manifest = root/'freeze-manifest.json'
    inputs = sorted((root/'inputs').glob('*.json'), key=lambda p: (p.name != 'training.json', p.name))
    holdouts = [p for p in inputs if p.name != 'training.json']
    if pre_freeze and holdouts:
        raise ValueError('pre-freeze run must not select or encode holdout inputs')
    if not pre_freeze and not manifest.exists():
        raise ValueError('freeze-manifest.json is required; use --pre-freeze before the recorded freeze')
    report = {'status': 'PASS', 'phase': 'pre-freeze' if pre_freeze else 'frozen-replay',
              'utc': datetime.now(timezone.utc).isoformat(), 'python': sys.version.split()[0],
              'checker_audit': audit_checker(root/'checker.py')}
    report['node_version'] = subprocess.check_output(['node', '--version'], text=True).strip()
    if manifest.exists():
        command([sys.executable, '-I', root/'checker.py', '--manifest', manifest], root, reports/'manifest-check.log')
        report['manifest_files'] = len(json.loads(manifest.read_text())['files'])
        report['manifest_sha256'] = sha(manifest)
    elif not pre_freeze:
        raise ValueError('manifest disappeared')
    out, err = command([sys.executable, '-I', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_*.py', '-v'],
                       root, reports/'unit-tests.log')
    match = re.search(r'Ran (\d+) tests?', out+err)
    if not match:
        raise ValueError('unit test runner did not report a test count')
    report['unit_tests'] = int(match.group(1))
    reproduced, systems, isolated = {}, [], 0
    with TemporaryDirectory(prefix='q84-replay-') as temporary:
        tmp = Path(temporary)
        command([sys.executable, root/'make_inputs.py', '--out', tmp/'training.json'], root, reports/'training-regeneration.log')
        reproduced['inputs/training.json'] = compare_bytes(root/'inputs/training.json', tmp/'training.json')
        checker_dir = tmp/'checker-alone'
        checker_dir.mkdir()
        shutil.copy2(root/'checker.py', checker_dir/'checker.py')
        cert_paths = []
        for source in inputs:
            name = source.stem
            rebuilt = tmp/(name+'-certificate.json')
            command([sys.executable, root/'synthesizer.py', source, '--out', rebuilt], root, reports/(name+'-synthesis.log'))
            expected = root/'certificates'/(name+'.json')
            reproduced['certificates/'+name+'.json'] = compare_bytes(expected, rebuilt)
            states = reports/('checker-'+name+'-states.json')
            command([sys.executable, '-I', checker_dir/'checker.py', rebuilt, '--input', source, '--states', states],
                    checker_dir, reports/(name+'-isolated-checker.log'))
            isolated += 1
            if set(p.name for p in checker_dir.iterdir()) != {'checker.py'}:
                raise ValueError('isolated checker directory acquired sibling files')
            cert = json.loads(rebuilt.read_text())
            recomputed = json.loads(states.read_text())
            if cert != recomputed:
                raise ValueError('independent checker states disagree')
            systems.append({'input': source.name, 'meshes': len(cert['meshes']), 'maps': len(cert['maps']),
                            'input_sha256': cert['input_sha256'],
                            'loops': sum(len(m['loops']) for m in cert['meshes'])})
            cert_paths.append(rebuilt)
        html = tmp/'explorer.html'
        baseline = root/'training-explorer.html'
        if baseline.exists():
            training_html = tmp/'training-explorer.html'
            command([sys.executable, root/'compile_explorer.py', cert_paths[0], '--out', training_html],
                    root, reports/'training-html-regeneration.log')
            reproduced['training-explorer.html'] = compare_bytes(baseline, training_html)
        command([sys.executable, root/'compile_explorer.py', *cert_paths, '--out', html], root, reports/'html-regeneration.log')
        reproduced['explorer.html'] = compare_bytes(root/'explorer.html', html)
        out, _ = command(['node', root/'test_explorer.js', html], root, reports/'node-agreement.log')
        report['node_agreement'] = _node_counts(out)
        command(['node', root/'test_geometry.js', html], root, reports/'svg-geometry.log')
        command([sys.executable, '-I', root/'review_audit.py'], root, reports/'independent-probes.log')
        report['independent_geometry_and_invariance_probes'] = True
        command([sys.executable, root/'forgery_suite.py', root/'certificates/training.json', root/'inputs/training.json',
                 '--out', reports/'forgeries.json'], root, reports/'forgery-replay.log')
        forged = json.loads((reports/'forgeries.json').read_text())
        report['forgeries'] = {k: forged[k] for k in ('positive_controls', 'total', 'rejected', 'counts')}
    report['systems'] = systems
    report['isolated_replays'] = isolated
    report['byte_identical_artifacts'] = reproduced
    if holdouts:
        event = json.loads((root/'freeze-event.json').read_text())
        selection = json.loads((reports/'holdout-selection.json').read_text())
        if event['manifest_sha256'] != sha(manifest) or selection['manifest_sha256'] != sha(manifest):
            raise ValueError('holdout selection does not reference this preserved freeze')
        if selection['selected_at_utc'] <= event['created_at_utc']:
            raise ValueError('self-recorded holdout selection is not after freeze')
        for source in holdouts:
            if selection['input_files'].get(source.name) != sha(source):
                raise ValueError('holdout input differs from selection receipt')
        report['holdout_protocol'] = {'freeze_precedes_selection': True, 'inputs_match_selection': True,
                                     'external_timestamp_claimed': False}
        audit = reports/'holdout_audit.py'
        if audit.exists():
            command([sys.executable, '-I', audit, root], root, reports/'holdout-independent-audit.log')
            report['holdout_independent_audit'] = True
    if clean_room:
        with TemporaryDirectory(prefix='q84-clean-copy-') as temporary:
            clone = Path(temporary)/'q84'
            shutil.copytree(root, clone, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            args = [sys.executable, clone/'run_all.py']
            if pre_freeze:
                args.append('--pre-freeze')
            command(args, clone, reports/'clean-room-replay.log')
            second = json.loads((clone/'reports'/'verification.json').read_text())
            if second['byte_identical_artifacts'] != reproduced:
                raise ValueError('fresh-copy artifact digests disagree')
            report['clean_room'] = {'passed': True, 'unit_tests': second['unit_tests'],
                                    'isolated_replays': second['isolated_replays'],
                                    'reproduced_artifacts': len(reproduced)}
    if manifest.exists():
        command([sys.executable, '-I', root/'checker.py', '--manifest', manifest], root, reports/'manifest-after-replay.log')
    path = reports/'verification.json'
    path.write_text(json.dumps(report, sort_keys=True, indent=2)+'\n', encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pre-freeze', action='store_true', help='run training gates before selecting any holdout')
    parser.add_argument('--clean-room', action='store_true', help='repeat all gates from a fresh copy')
    args = parser.parse_args()
    try:
        result = run(pre_freeze=args.pre_freeze, clean_room=args.clean_room)
        print(json.dumps({k: result[k] for k in ('status', 'phase', 'unit_tests', 'isolated_replays', 'node_agreement', 'forgeries')}, sort_keys=True))
        return 0
    except (ValueError, OSError, subprocess.SubprocessError, KeyError) as error:
        print('REPLAY FAILED: '+str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
