#!/usr/bin/env python3
"""Draw the exact retained resource, two alternatives, and optional restored observation."""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--svg', type=Path, required=True)
    parser.add_argument('--restored-records', type=Path)
    args = parser.parse_args()
    restored = None
    if args.restored_records:
        rows = [json.loads(line) for line in args.restored_records.read_text().splitlines() if line]
        assert len(rows) == 1 and rows[0]['operation'] == 'meet' and rows[0]['args'] == ['b02', 'b03']
        restored = rows[0]['value']
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="800" viewBox="0 0 1240 800">',
           '<rect width="1240" height="800" fill="#fbfaf5"/>',
           '<style>text{font-family:DejaVu Sans,sans-serif;fill:#172735}</style>']
    def t(x: int, y: int, value: str, size: int = 19, bold: bool = False) -> None:
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{"bold" if bold else "normal"}">{escape(value)}</text>')
    def panel(x: int, y: int, width: int, height: int, fill: str) -> None:
        svg.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="12" fill="{fill}" stroke="#b8bfc5"/>')
    t(30, 45, 'B · reader-resource control: remove the cross-label probe cards', 26, True)
    if restored is None:
        t(30, 82, 'The reader retains 56 fixed-anchor cells (L=b00 or b01); the two b02/b03 probe cells are absent.', 19)
    else:
        t(30, 82, 'The 56 fixed-anchor cells remain. The original probe cards were removed; one observation is restored below.', 19)
    t(30, 112, 'Native identifiers and the declared lattice laws remain available. The original source is unchanged.', 19)
    panel(30, 150, 1180, 120, '#edf2f5')
    t(52, 187, 'Retained fact: s(b02) = (b00,b04) = s(b03)', 24, True)
    t(52, 226, 'Reopened inquiry: may one perform meet and join on s-pairs independently of native representatives?', 19)
    panel(30, 307, 565, 175, '#eaf3eb')
    panel(645, 307, 565, 175, '#fff1db')
    t(50, 347, 'Lawful continuation: chain branches', 21, True)
    t(50, 386, 'Agrees with all 56 retained native records.', 19)
    t(50, 423, 'meet(b02,b03) = b02', 23)
    t(50, 460, 'Both quotient operations are well-defined.', 19)
    t(665, 347, 'Lawful continuation: fork branches', 21, True)
    t(665, 386, 'Agrees with all 56 retained native records.', 19)
    t(665, 423, 'meet(b02,b03) = b00', 23)
    t(665, 460, 'The quotient operations are not well-defined.', 19)
    t(30, 537, 'Extra observation: request one literal native cell, meet(b02,b03).', 23, True)
    if restored is None:
        t(30, 582, 'Restored result: ?  — the changed current evidence cannot decide this inquiry.', 21)
    else:
        t(30, 582, f'Restored result: {restored}  — separately charged repeated evaluator request.', 21)
        t(30, 623, 'Then meet(b02,b02) and meet(b03,b02) have unequal s-pairs: (b00,b04) and (b00,b01).', 19)
        t(30, 661, 'Conclusion restored: the proposed meet on signature pairs is not well-defined.', 21, True)
    t(30, 726, 'This is an explicit evidence-removal control. The designer knew the historical result; it is not a fresh blind trial.', 17)
    t(30, 759, 'Source B cumulative native cost after restoration: 59 requests, including this repeated cell.', 17)
    svg.append('</svg>')
    args.svg.write_text('\n'.join(svg) + '\n')


if __name__ == '__main__':
    main()
