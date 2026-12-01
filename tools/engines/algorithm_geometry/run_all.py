#!/usr/bin/env python3
"""Reproduce all worlds, independent checks, mutation rejections and offline output."""
import argparse
import ast
import copy
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import compiler
import verify_freeze

ROOT = pathlib.Path(__file__).resolve().parent


def run_command(name, command):
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, timeout=300)
    (ROOT / 'evidence' / (name + '.log')).write_text(result.stdout + result.stderr, encoding='utf-8')
    if result.returncode:
        raise RuntimeError(name + ' failed:\n' + result.stdout[-4000:] + result.stderr[-4000:])
    print(name + ': passed', flush=True)
    return result.stdout + result.stderr


def change_integer(value):
    """Change exactly one mathematical scalar; preserve all other fields."""
    if type(value) is int:
        return value + 1, True
    if type(value) is list:
        result = copy.deepcopy(value)
        for j, x in enumerate(value):
            result[j], changed = change_integer(x)
            if changed:
                return result, True
    if type(value) is dict:
        result = copy.deepcopy(value)
        for key, x in value.items():
            result[key], changed = change_integer(x)
            if changed:
                return result, True
    return copy.deepcopy(value), False


def mutations(original):
    tests = []
    def add(name, change):
        forged = copy.deepcopy(original)
        change(forged)
        tests.append((name, forged))
    add('forged_state', lambda r: r['snapshots'][0].__setitem__('state', {'forged': True}))
    add('broken_ledger', lambda r: r['snapshots'][0]['ledger'][0].__setitem__('holds', False))
    add('forged_tier', lambda r: r['snapshots'][0]['ledger'][0].__setitem__('tier', 'E' if r['snapshots'][0]['ledger'][0]['tier'] == 'A' else 'A'))
    add('nonmatching_potential', lambda r: r['snapshots'][0].__setitem__('potential', r['snapshots'][0]['potential'] + 1))
    add('fake_optimality', lambda r: r.__setitem__('certificate', change_integer(r['certificate'])[0]))
    add('fake_geometry', lambda r: r['snapshots'][0]['scene'].__setitem__('width', r['snapshots'][0]['scene']['width'] + 1))
    add('false_terminality', lambda r: r['snapshots'][0].__setitem__('terminal', not r['snapshots'][0]['terminal']))
    add('forged_source_hash', lambda r: r.__setitem__('spec_sha256', '0' * 64))
    add('false_work', lambda r: r['summary'].__setitem__('work', r['summary']['work'] + 1))
    add('unknown_claim', lambda r: r.__setitem__('unchecked_claim', True))
    if original['actions']:
        add('illegal_action', lambda r: r['actions'].__setitem__(0, None))
        add('premature_stop', lambda r: r.__setitem__('actions', []))
    else:
        add('postterminal_action', lambda r: r.__setitem__('actions', [None]))
    if original['attempts']:
        add('fake_illegal_witness', lambda r: r['attempts'][0]['result']['witness'].__setitem__('id', 'forged'))
    return tests


def isolated_checks():
    by_digest = {}
    for path in sorted((ROOT / 'specs').glob('*.json')):
        by_digest[hashlib.sha256(path.read_bytes()).hexdigest()] = path
    results = {'full_replays': 0, 'endpoint_witnesses': 0, 'mutation_rejections': 0,
               'endpoint_forgery_rejections': 0, 'steps': 0, 'snapshots': 0,
               'illegal_attempts': 0, 'isolated_checker_imports': [], 'cases': []}
    syntax = ast.parse((ROOT / 'checker.py').read_text())
    imports = []
    for node in ast.walk(syntax):
        if isinstance(node, ast.Import):
            imports.extend(x.name.split('.')[0] for x in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                raise AssertionError('checker imports a relative module')
            imports.append(node.module.split('.')[0])
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {'eval', 'exec', '__import__'}:
            raise AssertionError('dynamic source execution in checker')
    if not set(imports) <= sys.stdlib_module_names:
        raise AssertionError('nonstdlib checker imports')
    results['isolated_checker_imports'] = sorted(set(imports))
    with tempfile.TemporaryDirectory(prefix='q76-independent-') as temporary:
        clean = pathlib.Path(temporary)
        shutil.copy2(ROOT / 'checker.py', clean / 'checker.py')
        # These files must never be imported, even in a directory controlled by another program.
        for poison in ('compiler.py', 'sitecustomize.py'):
            (clean / poison).write_text("raise RuntimeError('sibling import reached')\n")
        for path in sorted((ROOT / 'runs').glob('*.json')):
            original = compiler.loads(path.read_text())
            trusted = by_digest[original['spec_sha256']]
            shutil.copy2(trusted, clean / 'source.json')
            target = clean / 'run.json'
            def check(record, endpoint=False):
                target.write_text(compiler.dumps(record))
                command = [sys.executable, '-I', str(clean / 'checker.py'), '--spec', str(clean / 'source.json'), '--run', str(target)]
                if endpoint:
                    command.append('--certificate-only')
                response = subprocess.run(command, cwd=clean, text=True, capture_output=True, timeout=60)
                if response.returncode not in (0, 1):
                    raise AssertionError('checker failed operationally: ' + response.stdout + response.stderr)
                return response.returncode == 0
            if not check(original) or not check(original, True):
                raise AssertionError('valid source-bound run rejected: ' + path.name)
            results['full_replays'] += 1
            results['endpoint_witnesses'] += 1
            results['steps'] += len(original['actions'])
            results['snapshots'] += len(original['snapshots'])
            results['illegal_attempts'] += len(original['attempts'])
            rejected = []
            for name, forged in mutations(original):
                if check(forged):
                    raise AssertionError('forgery accepted: ' + path.name + ':' + name)
                rejected.append(name)
                results['mutation_rejections'] += 1
            forged = copy.deepcopy(original)
            forged['certificate'], changed = change_integer(forged['certificate'])
            if not changed:
                forged['certificate'] = {'forged': True}
            if check(forged, True):
                raise AssertionError('false independent endpoint witness accepted')
            results['endpoint_forgery_rejections'] += 1
            results['cases'].append({'file': path.name, 'rejected': rejected})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prefreeze', action='store_true', help='run before the first manifest exists; never bypass a present manifest')
    args = parser.parse_args()
    manifest = ROOT / 'freeze-manifest.json'
    frozen = verify_freeze.verify() if manifest.exists() else None
    if frozen is None and not args.prefreeze:
        raise RuntimeError('freeze-manifest.json is absent; use --prefreeze only before freezing')
    run_command('generate', [sys.executable, 'generate.py'])
    pytests = run_command('python-tests', [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_*.py', '-v'])
    jstests = run_command('node-tests', ['node', '--test-reporter=tap', '--test', 'tests/test_engine.js'])
    run_command('html-build', [sys.executable, 'build_html.py', 'catalogue.json', 'workbench.html'])
    replay = run_command('node-replay', ['node', 'tests/replay.js', 'catalogue.json', 'runs'])
    independent = isolated_checks()
    print('isolated full/endpoint/mutation checks: passed', flush=True)
    html_path = ROOT / 'workbench.html'
    html_before = html_path.read_bytes()
    run_command('html-rebuild', [sys.executable, 'build_html.py', 'catalogue.json', 'workbench.html'])
    if html_path.read_bytes() != html_before:
        raise AssertionError('nondeterministic HTML build')
    final_frozen = verify_freeze.verify() if manifest.exists() else None
    if frozen != final_frozen:
        raise AssertionError('freeze changed during reproduction')
    result = {'status': 'ok', 'python': sys.version.split()[0],
              'freeze': final_frozen, 'independent': independent,
              'node_replay': json.loads(replay.strip().splitlines()[-1]),
              'html': {'bytes': len(html_before), 'sha256': hashlib.sha256(html_before).hexdigest(),
                       'deterministic_rebuild': True},
              'python_test_summary': [line for line in pytests.splitlines() if line.startswith('Ran ') or line == 'OK'],
              'node_test_summary': [line for line in jstests.splitlines() if line.startswith('# tests ') or line.startswith('# pass ') or line.startswith('# fail ')]}
    (ROOT / 'evidence' / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'independent'}, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
