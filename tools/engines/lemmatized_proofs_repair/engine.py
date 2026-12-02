#!/usr/bin/env python3
"""Q116 exact finite-policy proof synthesis and certified nonlinear repair.

Usage: python engine.py request.json -o certificate.json
Input selects mathematical data schemas, never theorem or shape names.
"""
import argparse
import json
from pathlib import Path


VERSION = 'Q116-certificate/1'


def reject_number(value):
    raise ValueError('JSON decimals and nonfinite numbers are not exact inputs: ' + value)


def read_json(text):
    return json.loads(text, parse_float=reject_number, parse_constant=reject_number)


def exact_json(value):
    if isinstance(value, float):
        raise ValueError('floating-point inputs are prohibited')
    if isinstance(value, dict):
        if any(not isinstance(key, str) for key in value):
            raise ValueError('JSON record keys must be strings')
        for item in value.values():
            exact_json(item)
    elif isinstance(value, list):
        for item in value:
            exact_json(item)
    elif value is not None and not isinstance(value, (str, int, bool)):
        raise ValueError('input must be exact JSON data')


def solve(request):
    exact_json(request)
    if not isinstance(request, dict):
        raise ValueError('request must be a JSON record')
    kind = request.get('kind')
    try:
        if kind == 'proof':
            from proof_engine import solve as run
        elif kind in ('convex_repair', 'curve'):
            from repair_engine import solve as run
        elif kind == 'topology':
            from topology_engine import solve_topology as run
        elif kind == 'chart':
            from chart_engine import solve_chart as run
        elif kind == 'semialgebraic':
            result = {'status': 'INCONCLUSIVE',
                      'reason_code': 'UNSUPPORTED_SEMIALGEBRAIC_CLASS',
                      'reason': 'No complete synthesis policy for this general semialgebraic request is implemented.',
                      'scope': 'No nonexistence, undecidability, or instance-complexity conclusion is asserted.'}
            return {'version': VERSION, 'request': request, 'status': result['status'], 'result': result}
        else:
            result = {'status': 'INVALID_INPUT', 'reason': 'Unknown mathematical data schema.'}
            return {'version': VERSION, 'request': request, 'status': result['status'], 'result': result}
        result = run(request)
    except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError) as exc:
        result = {'status': 'INVALID_INPUT', 'reason': str(exc)}
    except (ArithmeticError, MemoryError, RecursionError) as exc:
        result = {'status': 'INCONCLUSIVE', 'reason_code': 'RESOURCE_OR_ALGEBRA_LIMIT',
                  'reason': str(exc), 'scope': 'No mathematical nonexistence assertion.'}
    exact_json(result)
    return {'version': VERSION, 'request': request, 'status': result['status'], 'result': result}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request', help='exact JSON specification')
    parser.add_argument('-o', '--output', help='certificate JSON path')
    args = parser.parse_args(argv)
    request = read_json(Path(args.request).read_text(encoding='utf-8'))
    output = json.dumps(solve(request), indent=2, ensure_ascii=False, allow_nan=False) + '\n'
    if args.output:
        Path(args.output).write_text(output, encoding='utf-8')
    else:
        print(output, end='')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
