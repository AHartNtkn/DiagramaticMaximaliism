#!/usr/bin/env python3
"""Reproduce Q82 certificates, tests, Node states and isolated verification.

Run: python3 run_all.py --clean-room
All runtime dependencies of the delivered package are Python and Node standard libraries.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def run(command, label, cwd=None):
    result = subprocess.run(command, cwd=cwd or ROOT, text=True, capture_output=True)
    text = result.stdout + result.stderr
    if result.returncode:
        sys.stderr.write(text)
        raise RuntimeError(label + ' failed, exit ' + str(result.returncode))
    print(label + ': PASS', flush=True)
    return {'label': label, 'command': [str(x) for x in command],
            'returncode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clean-room', action='store_true', help='also copy each checker alone into a fresh directory')
    args = parser.parse_args()
    node = shutil.which('node')
    require(node is not None, 'Node.js is required for the interactive agreement tests')
    inputs = list((ROOT / 'inputs').glob('*.json'))
    inputs.sort(key=lambda path: (json.loads(path.read_text())['title'], path.name))
    require(bool(inputs), 'no inputs')
    certs = [ROOT / 'certificates' / path.name for path in inputs]
    require(all(path.is_file() for path in certs), 'a stored certificate is missing')
    log = []
    manifest = ROOT / 'freeze-manifest.json'
    if manifest.exists():
        log.append(run([sys.executable, '-I', str(ROOT / 'checker.py'), '--manifest', str(manifest)], 'freeze manifest'))
    imports = []
    for n in ast.walk(ast.parse((ROOT / 'checker.py').read_text())):
        if isinstance(n, ast.Import):
            imports.extend(alias.name.split('.')[0] for alias in n.names)
        elif isinstance(n, ast.ImportFrom):
            require(n.level == 0, 'checker has a relative import')
            imports.append((n.module or '').split('.')[0])
    require(set(imports) <= sys.stdlib_module_names, 'checker has a non-stdlib import')
    require(not any(isinstance(n, ast.Assert) for n in ast.walk(ast.parse((ROOT / 'checker.py').read_text()))),
            'checker relies on an assert statement')
    log.append(run([sys.executable, '-I', '-m', 'unittest', 'discover', '-s', str(ROOT), '-p', 'test_*.py', '-v'],
                   'Python unit and forgery suite'))
    suite = log[-1]['stdout'] + log[-1]['stderr']
    count_match = re.search(r'Ran (\d+) tests?', suite)
    test_count = int(count_match.group(1)) if count_match else None
    log.append(run([node, str(ROOT / 'test_explorer.js'), *map(str, certs)], 'Node interactive/state agreement'))
    node_report = None
    for line in log[-1]['stdout'].splitlines():
        try:
            candidate = json.loads(line)
            if isinstance(candidate, dict):
                node_report = candidate
        except json.JSONDecodeError:
            continue
    log.append(run([sys.executable, '-I', str(ROOT / 'checker.py'), *map(str, certs)], 'all exact certificates'))
    replayed, isolated = [], []
    with tempfile.TemporaryDirectory(prefix='q82-replay-') as tmp:
        clean = Path(tmp)
        for name in ('synthesizer.py', 'explorer_template.html'):
            shutil.copyfile(ROOT / name, clean / name)
        (clean / 'inputs').mkdir()
        (clean / 'certificates').mkdir()
        rebuilt = []
        for inp, cert in zip(inputs, certs):
            shutil.copyfile(inp, clean / 'inputs' / inp.name)
            output = clean / 'certificates' / cert.name
            log.append(run([sys.executable, '-I', str(clean / 'synthesizer.py'), 'build',
                            str(clean / 'inputs' / inp.name), str(output)], 'regenerate ' + inp.stem, cwd=clean))
            require(output.read_bytes() == cert.read_bytes(), 'certificate regeneration changed ' + cert.name)
            require(json.loads(cert.read_text())['input'] == json.loads(inp.read_text()), 'input binding differs')
            replayed.append({'file': 'certificates/' + cert.name, 'sha256': sha(output)})
            rebuilt.append(output)
            if args.clean_room:
                with tempfile.TemporaryDirectory(prefix='q82-checker-alone-') as isolated_dir:
                    isolated_path = Path(isolated_dir)
                    shutil.copyfile(ROOT / 'checker.py', isolated_path / 'checker.py')
                    record = run([sys.executable, '-I', str(isolated_path / 'checker.py'), str(output)],
                                 'isolated checker ' + inp.stem, cwd=isolated_path)
                    log.append(record)
                    report = json.loads(record['stdout'])
                    require(report.get('isolated') is True, 'checker was not isolated')
                    require(report.get('no_sibling_imports') is True, 'checker imported sibling modules')
                    isolated.append(inp.stem)
        log.append(run([sys.executable, '-I', str(clean / 'synthesizer.py'), 'html',
                        str(clean / 'explorer.html'), *map(str, rebuilt)], 'regenerate offline explorer', cwd=clean))
        require((clean / 'explorer.html').read_bytes() == (ROOT / 'explorer.html').read_bytes(),
                'HTML regeneration is not byte-identical')
        replayed.append({'file': 'explorer.html', 'sha256': sha(clean / 'explorer.html')})
        log.append(run([node, str(ROOT / 'test_explorer.js'), *map(str, rebuilt)], 'Node regenerated data agreement', cwd=clean))
    if manifest.exists():
        log.append(run([sys.executable, '-I', str(ROOT / 'checker.py'), '--manifest', str(manifest)], 'unchanged freeze after replay'))
    report = {'status': 'VERIFIED', 'python_version': sys.version.split()[0],
              'node_version': subprocess.check_output([node, '--version'], text=True).strip(),
              'python_tests': test_count, 'certificate_count': len(certs),
              'persistence_certificate_count': sum(len(json.loads(path.read_text())['persistence']) for path in certs),
              'isolated_checker_count': len(isolated), 'isolated_inputs': isolated,
              'checker_imports': sorted(set(imports)), 'sibling_imports': [],
              'node_report': node_report, 'byte_identical_replays': replayed,
              'freeze_sha256': sha(manifest) if manifest.exists() else None,
              'commands': log}
    destination = ROOT / 'reports' / 'verification.json'
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: value for key, value in report.items() if key not in ('commands', 'node_report')}, indent=2))


if __name__ == '__main__':
    main()
