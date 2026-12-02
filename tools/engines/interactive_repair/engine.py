"""Q103 exact interactive diagram synthesis CLI. Python standard library only."""
import argparse
import json
import pathlib
import sys
from finite_input import loads


def solve(spec):
    if not isinstance(spec, dict):
        raise ValueError('Input must be a JSON record')
    if spec.get('schema') == 'q103.finite/1':
        from finite_engine import solve as finite_solve
        return finite_solve(spec)
    if spec.get('schema') == 'q103.pl/1':
        from pl_engine import solve as pl_solve
        return pl_solve(spec)
    if spec.get('schema') == 'q103.affine/1':
        from affine_search import solve as affine_solve
        return affine_solve(spec)
    raise ValueError('Unsupported specification schema')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    parser.add_argument('output', nargs='?')
    args = parser.parse_args()
    try:
        result = solve(loads(pathlib.Path(args.input).read_text(encoding='utf-8')))
    except (OSError, ValueError) as exc:
        print('invalid: ' + str(exc), file=sys.stderr)
        return 1
    text = json.dumps(result, sort_keys=True, indent=2) + '\n'
    if args.output:
        pathlib.Path(args.output).write_text(text, encoding='utf-8')
    else:
        print(text, end='')
    return 0


if __name__ == '__main__':
    sys.exit(main())
