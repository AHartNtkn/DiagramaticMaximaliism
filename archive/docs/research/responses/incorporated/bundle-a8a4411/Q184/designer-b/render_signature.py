#!/usr/bin/env python3
"""Draw copied native records and an explicit operation-context test; do not solve it."""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def render(output: Path, test_file: Path | None) -> None:
    records = [json.loads(line) for line in (ROOT / 'second.records.jsonl').read_text().splitlines() if line]
    lookup = {(r['operation'], *r['args']): r['value'] for r in records}
    tested = {} if test_file is None else {(r['operation'], *r['args']): r['value']
              for r in [json.loads(line) for line in test_file.read_text().splitlines() if line]}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="920" viewBox="0 0 1280 920">',
           '<rect width="1280" height="920" fill="#fbfaf5"/>',
           '<style>text{font-family:DejaVu Sans,sans-serif;fill:#172735}</style>']
    def t(x: int, y: int, value: str, size: int = 18, bold: bool = False) -> None:
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{"bold" if bold else "normal"}">{escape(value)}</text>')
    def rect(x: int, y: int, width: int, height: int, fill: str = '#edf2f5') -> None:
        svg.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="12" fill="{fill}" stroke="#afbac3"/>')
    t(32, 44, 'B · can equal two-result signatures support a quotient?', 27, True)
    t(32, 76, 'Working move: copy two rows from each native-operation panel; compare their ordered result pairs.', 18)
    t(32, 105, 'New chosen definition: s(y) = (meet(b01,y), join(b01,y)). It was not calculated in the initial renderer.', 18)
    for x, right in [(40, 'b02'), (660, 'b03')]:
        rect(x, 140, 575, 230)
        t(x + 20, 176, f'Native input label: {right}', 23, True)
        for line, name in enumerate(['meet', 'join']):
            result = lookup[(name, 'b01', right)]
            t(x + 20, 222 + line * 48, f'{name}   L:b01   R:{right}   →   result:{result}', 21)
        pair = (lookup[('meet', 'b01', right)], lookup[('join', 'b01', right)])
        t(x + 20, 332, f's({right}) = ({pair[0]}, {pair[1]})', 24, True)
    t(493, 408, 'Equal pairs; distinct labels', 20, True)
    svg.append('<path d="M 330 374 L 330 401 L 475 401 M 950 374 L 950 401 L 783 401" fill="none" stroke="#b8831f" stroke-width="3"/>')
    t(40, 452, 'Proposed move: replace each native label by its s-pair, then compute meet/join on pairs.', 21)
    t(40, 485, 'Required check: changing a representative with equal s must not change the resulting s-pair.', 19)
    rect(40, 520, 575, 180, '#eaf3eb')
    t(60, 557, 'Known context (declared idempotence)', 21, True)
    t(60, 599, 'meet   L:b02   R:b02   →   result:b02', 22)
    t(60, 650, 's(result) = s(b02) = (b00, b04)', 22)
    rect(660, 520, 575, 180, '#fff1db')
    t(680, 557, 'Replace first argument by b03', 21, True)
    result = tested.get(('meet', 'b02', 'b03'), '? uninspected')
    t(680, 599, f'meet   L:b03   R:b02   →   {result}', 22)
    t(680, 650, 'Apply s to the native result and compare.', 19)
    t(40, 747, 'Additional context: join   L:b02   R:b03   →   ' + tested.get(('join', 'b02', 'b03'), '? uninspected'), 22)
    t(40, 790, 'Before test: the construction predicts both new results belong to {b02, b03}.', 19)
    t(40, 824, 'One lawful continuation has chain branches; another has incomparable branches. Both fit the inspected rows.', 18)
    t(40, 874, 'Roles stay explicit. Labels stay distinct until the proposed equivalence is stated. A dashed/blank test is not a native value.', 16)
    svg.append('</svg>')
    output.write_text('\n'.join(svg) + '\n')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--svg', type=Path, required=True)
    parser.add_argument('--test-records', type=Path)
    args = parser.parse_args()
    render(args.svg, args.test_records)


if __name__ == '__main__':
    main()
