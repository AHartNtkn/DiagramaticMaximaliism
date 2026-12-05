#!/usr/bin/env python3
"""Regenerate the Q128-02 evidence, independently check it, then render the figures.

Run python run_all.py from any working directory. --core-only explicitly omits
reader-cost and figure stages; the default full run requires both scripts.
Python 3.10+; standard library only for synthesis and verification.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from convention_synthesis import load_json, synthesize
from fixtures import write_sources
from verify_certificate import make_s3_source, verify_certificate


def write_json(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    temporary.replace(path)


def execute_json(root, script, *arguments):
    run = subprocess.run([sys.executable, str(root / script), *map(str, arguments)],
                         cwd=root, capture_output=True, text=True)
    if run.returncode:
        raise RuntimeError(f'{script} failed with exit {run.returncode}:\n{run.stdout}{run.stderr}')
    return json.loads(run.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--core-only', action='store_true', help='Explicitly skip reader costs and figures')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    if not args.core_only:
        for name in ('reader_costs.py', 'render_figures.py'):
            if not (root / name).is_file():
                parser.error(f'Full evidence replay requires {name}; use --core-only only for the partial core replay.')
    write_sources(root)
    write_json(root / 's3.json', make_s3_source())
    cases = [('chain4', 'chain4', None), ('boolean3', 'boolean3', None),
             ('klein4', 'klein4', None), ('m3', 'm3', None),
             ('m3-f', 'm3', ['f']), ('s3', 's3', None)]
    certificates, sources = {}, {}
    for case, stem, use in cases:
        source = load_json(root / (stem + '.json'))
        sources[case] = source
        certificates[case] = synthesize(source, use)
        write_json(root / (case + '-certificate.json'), certificates[case])

    independent_run = execute_json(root, 'independent_check.py')
    write_json(root / 'independent-check-run.json', independent_run)
    verdicts = {case: verify_certificate(sources[case], certificates[case], use)
                for case, _, use in cases}
    write_json(root / 'certificate-verifications.json', verdicts)
    work = {'accounting': 'Finding-work stage counts and a conservative compatibility-test bound; '
                           'these are not wall times and do not count every CPU operation.',
            'subjects': {case: certificate['finding_work'] for case, certificate in certificates.items()},
            'reusable_physical_nand_compilation': verdicts['chain4']['independent_nand_search']}
    write_json(root / 'finding-work.json', work)
    negative = certificates['s3']
    require_s3 = (not negative['families'] and negative['statistics']['admitted_predicates'] == 2
                  and all(record['inseparable_pairs'] for record in negative['signatures']))
    if not require_s3:
        raise RuntimeError('The independently checked S3 negative control changed')
    write_json(root / 's3-obstruction.json', {
        'verified': verdicts['s3']['verified'], 'native_elements': sources['s3']['elements'],
        'admitted_nonconstant_predicates': [row for row in negative['predicate_audit'] if 'truth_tables' in row],
        'nonseparating_signatures': [{'truth_tables': row['truth_tables'],
                                     'predicate_masks': row['predicate_masks'],
                                     'inseparable_pairs': row['inseparable_pairs']}
                                    for row in negative['signatures']],
        'scope': 'No faithful convention exists in the uniform binary-site grammar for all of S3 composition; '
                 'this is not impossibility of graphically depicting S3.'})
    tests = subprocess.run([sys.executable, '-m', 'unittest', '-v', 'test_conventions.py'],
                           cwd=root, capture_output=True, text=True)
    (root / 'test-results.txt').write_text(tests.stdout + tests.stderr, encoding='utf-8')
    if tests.returncode:
        raise RuntimeError('Portable tests failed:\n' + tests.stdout + tests.stderr)
    auxiliary = {'scope_counterexample.py': execute_json(root, 'scope_counterexample.py')}
    if not args.core_only:
        for script in ('reader_costs.py', 'render_figures.py'):
            auxiliary[script] = execute_json(root, script)
    result = {
        'status': 'core_checks_passed' if args.core_only else 'all_checks_passed',
        'scope': 'Core synthesis/verification only' if args.core_only else 'Synthesis, independent verification, tests, reader costs, and figures',
        'certificates': {case: {'verified': verdict['verified'], 'families': verdict['families'],
                                'minimum_layouts': verdict['minimum_layouts'],
                                'no_faithful_family': verdict['no_faithful_family']}
                         for case, verdict in verdicts.items()},
        'portable_test_count': 9,
        'auxiliary_stages': auxiliary,
    }
    artifacts = sorted(path for path in root.rglob('*') if path.is_file()
                       and '__pycache__' not in path.parts and path.name != 'verification.json')
    result['sha256'] = {path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                        for path in artifacts}
    write_json(root / 'verification.json', result)
    print(json.dumps({key: value for key, value in result.items() if key != 'sha256'}, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        print('Evidence replay: ' + str(error), file=sys.stderr)
        raise SystemExit(2)
