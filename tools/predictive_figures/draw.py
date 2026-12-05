"""Produce an offline reading board from a finite deterministic model."""
import argparse
from html import escape
import json
from pathlib import Path

from discover import derive, load_native


def table(head, rows):
    cells = ''.join('<th scope="col">' + escape(str(value)) + '</th>' for value in head)
    body = []
    for row in rows:
        body.append('<tr>' + ''.join('<td>' + escape(str(value)) + '</td>' for value in row) + '</tr>')
    return '<table><thead><tr>' + cells + '</tr></thead><tbody>' + ''.join(body) + '</tbody></table>'


def board(data, factor_index):
    result = derive(data)
    quotient = result['quotient']
    factors = result['product_factors']
    if factor_index is None:
        factor_index = 1 if factors else 0
    if factor_index < 0 or (factor_index and factor_index > len(factors)):
        raise ValueError(f"Available products: 1 through {len(factors)}; use 0 for the class board.")
    classes = quotient['classes']
    readings = quotient['observations']

    def unit(i):
        return f'U{i}'

    def value(v):
        return json.dumps(v, ensure_ascii=False)

    body = []
    if factors and factor_index:
        factor = factors[factor_index - 1]
        cells = factor['cells']
        body.append(f'<h2>Product {factor_index} of {len(factors)}</h2><p>Locate the starting class. '
                    'Apply each action to its row and column separately using the guides below. '
                    'Read the resulting class and observations at their intersection.</p>')
        cell_rows = []
        for row_number, row in enumerate(cells):
            cell_rows.append([f'R{row_number}'] + [unit(i) + ' · ' + ', '.join(
                name + '=' + value(labels[i]) for name, labels in readings.items()) for i in row])
        body.append(table([''] + [f'C{i}' for i in range(len(cells[0]))], cell_rows))
        for axis, letter in [('row', 'R'), ('column', 'C')]:
            moves = factor[axis + '_actions']
            n = len(factor[axis + '_classes'])
            body.append(table(['Action'] + [letter + str(i) for i in range(n)],
                              [[name] + [letter + str(i) for i in dest] for name, dest in moves.items()]))
    else:
        body.append('<h2>Predictive classes</h2><p>Find the native starting state, then follow the column for each action. '
                    'Read the observations on the destination row.</p>')
        if not factors:
            body.append('<p>No exact product of two proper action-compatible coordinates exists for these classes.</p>')

    headers = ['Class', 'Native states'] + list(readings) + list(quotient['actions'])
    rows = [[unit(i), ', '.join(states)] + [value(labels[i]) for labels in readings.values()]
            + [unit(moves[i]) for moves in quotient['actions'].values()] for i, states in enumerate(classes)]
    body.append('<h2>Native dictionary and transitions</h2>' + table(headers, rows))
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><title>Predictive classes and their coordinates</title>'
            '<style>body{font:16px/1.5 system-ui;color:#172e33;background:#fffdf7;max-width:85rem;margin:2rem auto;padding:0 1rem}'
            'table{border-collapse:collapse;margin:1rem 0}th,td{padding:.5rem .8rem;border:1px solid #a0b6af;text-align:left}'
            'th{background:#e0efec}</style><h1>Predictive classes and their coordinates</h1>' + ''.join(body) + '</html>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--factor', type=int, help='which product to draw (1-based); 0 selects the class board')
    args = parser.parse_args()
    try:
        if args.source.resolve() == args.output.resolve():
            raise ValueError('Choose an output path distinct from the native input.')
        data = load_native(args.source)
        args.output.write_text(board(data, args.factor), encoding='utf-8')
    except (OSError, ValueError) as exc:
        parser.exit(2, str(exc) + '\n')


if __name__ == '__main__':
    main()
