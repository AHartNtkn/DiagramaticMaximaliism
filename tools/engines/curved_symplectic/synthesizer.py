#!/usr/bin/env python3
"""Synthesize Q84 certificates through one exact, system-independent engine."""
import argparse
import json
from pathlib import Path
import sys
from exact_core import evaluate, loads


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='q84-input-v1 JSON file')
    parser.add_argument('--out', required=True, help='output certificate path')
    args = parser.parse_args(argv)
    try:
        source = loads(Path(args.input).read_text(encoding='utf-8'))
        certificate = evaluate(source)
        path = Path(args.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(certificate, sort_keys=True, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
        print(json.dumps({'status': 'SYNTHESIZED', 'input_sha256': certificate['input_sha256'],
                          'meshes': len(certificate['meshes']), 'maps': len(certificate['maps']), 'output': str(path)}))
        return 0
    except (ValueError, OSError, TypeError, KeyError) as error:
        print('SYNTHESIS REJECTED: '+str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
