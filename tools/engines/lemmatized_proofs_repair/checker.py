#!/usr/bin/env python3
"""Independent Q116 mathematical certificate checker.

Usage: python checker.py certificate.json [--request original-request.json]
No synthesis implementation or synthesis arithmetic is imported.
"""
import argparse
import json
from pathlib import Path
import sys

# Isolated CLI execution still needs this checker’s sibling arithmetic modules.
if __name__ == "__main__" and sys.flags.isolated:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_math import need


def _reject(value):
    raise ValueError('a decimal or nonfinite JSON number is not an exact certificate')


def read_json(text):
    return json.loads(text, parse_float=_reject, parse_constant=_reject)


def _exact(value):
    need(not isinstance(value, float), 'floating-point certificate value')
    if isinstance(value, dict):
        need(all(isinstance(key, str) for key in value), 'nonstring JSON key')
        for item in value.values():
            _exact(item)
    elif isinstance(value, list):
        for item in value:
            _exact(item)
    else:
        need(value is None or isinstance(value, (int, str, bool)), 'non-JSON certificate value')


def verify(certificate, request=None):
    """Raise ValueError for a failed assertion; return a verification record."""
    _exact(certificate)
    need(isinstance(certificate, dict) and certificate.get('version') == 'Q116-certificate/1',
         'unrecognized certificate version')
    spec, result = certificate['request'], certificate['result']
    need(isinstance(spec, dict) and isinstance(result, dict), 'invalid certificate records')
    if request is not None:
        _exact(request)
        need(spec == request, 'certificate does not address the supplied mathematical request')
    status = certificate['status']
    need(status == result.get('status'), 'inconsistent result status')
    need(status in ('CERTIFIED', 'PROVED', 'OBSTRUCTED', 'INCONCLUSIVE', 'INVALID', 'INVALID_INPUT'),
         'unknown mathematical status')
    kind = spec.get('kind')
    if kind == 'topology' and status not in ('INVALID', 'INVALID_INPUT'):
        from checker_topology_chart import check_topology
        check_topology(spec, result)
    elif kind == 'chart' and status not in ('INVALID', 'INVALID_INPUT'):
        from checker_topology_chart import check_chart
        check_chart(spec, result)
    elif status in ('CERTIFIED', 'PROVED', 'OBSTRUCTED'):
        if kind == 'proof':
            from checker_proof import check_proof
            check_proof(spec, result)
        elif kind == 'convex_repair':
            from checker_repair import check_convex
            check_convex(spec, result)
        elif kind == 'curve':
            from checker_repair import check_curve
            check_curve(spec, result)
        else:
            raise ValueError('no checker for the asserted mathematical schema')
    else:
        need(status in ('INCONCLUSIVE', 'INVALID', 'INVALID_INPUT'), 'uncertified positive result')
        need('certificate' not in result, 'nondecision has an unchecked positive certificate')
    if status == 'INCONCLUSIVE':
        return {'valid': True, 'mathematical_status': 'INCONCLUSIVE',
                'meaning': 'No existence or nonexistence conclusion. Any emitted topology/chart certificates were verified; scope diagnostics are not theorems.'}
    if status in ('INVALID', 'INVALID_INPUT'):
        return {'valid': True, 'mathematical_status': 'NO_MATHEMATICAL_CLAIM',
                'meaning': 'The solver declined the request. No correctness claim for input rejection is certified.'}
    return {'valid': True, 'mathematical_status': status,
            'meaning': 'Every positive assertion in the supported certificate schema was independently verified.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate')
    parser.add_argument('--request')
    args = parser.parse_args(argv)
    try:
        certificate = read_json(Path(args.certificate).read_text(encoding='utf-8'))
        request = read_json(Path(args.request).read_text(encoding='utf-8')) if args.request else None
        answer = verify(certificate, request)
    except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError) as error:
        answer = {'valid': False, 'reason': str(error)}
    print(json.dumps(answer, indent=2, allow_nan=False))
    return 0 if answer['valid'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
