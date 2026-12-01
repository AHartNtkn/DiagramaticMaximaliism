#!/usr/bin/env python3
"""Generate a same-task continuous pair with reading and exposure comparisons.

    python product_examples.py --n 2 --output examples

The base task is ai=bi for all independent split pairs in (0,1)^(2n). Both displays
also have the same optional diagonal-dissection layout family t in [1/4,3/4].
The full interval is the warrant universe in both specifications. The table's
protocol locks t=1/2; the geometric display's protocol moves from 1/2 to 1/4.
The main input remains fixed, and the auxiliary four-way congruence disappears
only under the latter protocol. The legal area identities remain true in both.
"""

import argparse
import copy
import json
from pathlib import Path

from continuous_examples import diagonal_dissection, linear_pair


def product_pair(n=2):
    table, geometry = linear_pair(n)
    layout = diagonal_dissection()
    return (
        {
            'mode': 'product', 'name': f'product_table_locked_n{n}', 'base': table,
            'layout': copy.deepcopy(layout), 'protocol': 'locked_at_half',
            'initial_parameter': '1/2', 'final_parameter': '1/2',
            'description': 'Same nonconstant base task and full independent layout warrant family; the table layout protocol is locked at the accidental four-way congruence.',
        },
        {
            'mode': 'product', 'name': f'product_geometry_drag_n{n}', 'base': geometry,
            'layout': copy.deepcopy(layout), 'protocol': 'full',
            'initial_parameter': '1/2', 'final_parameter': '1/4',
            'description': 'Same nonconstant base task and full independent layout warrant family; a legal layout drag falsifies four-way congruence while preserving the mathematical input and area identities.',
        },
    )


def write_examples(directory, n=2):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    paths = []
    for spec in product_pair(n):
        path = directory / (spec['name'] + '.json')
        with path.open('w', encoding='utf-8') as stream:
            json.dump(spec, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write('\n')
        paths.append(path)
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--n', type=int, default=2)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent / 'examples')
    parser.add_argument('--reports', type=Path, help='optionally analyze generated product specifications')
    args = parser.parse_args()
    paths = write_examples(args.output, args.n)
    result = {'specifications': [str(path) for path in paths]}
    if args.reports is not None:
        from product import analyze_product
        args.reports.mkdir(parents=True, exist_ok=True)
        summaries = []
        for path in paths:
            with path.open(encoding='utf-8') as stream:
                report = analyze_product(json.load(stream))
            destination = args.reports / (path.stem + '.report.json')
            with destination.open('w', encoding='utf-8') as stream:
                json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
                stream.write('\n')
            summaries.append({'report': str(destination), 'metrics': report['metrics']})
        result['reports'] = summaries
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
