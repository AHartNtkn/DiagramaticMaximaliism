#!/usr/bin/env python3
"""Draw the already-verified counterexample and the five-label closed sublattice."""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--svg', type=Path, required=True)
    args = parser.parse_args()
    proof = json.loads((ROOT / 'proof.json').read_text())
    assert proof['distributivity_left'] == 'b01' and proof['distributivity_right'] == 'b00'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="1030" viewBox="0 0 1280 1030">',
           '<rect width="1280" height="1030" fill="#fbfaf5"/>',
           '<style>text{font-family:DejaVu Sans,sans-serif;fill:#172735}</style>']
    def t(x: int, y: int, value: str, size: int = 20, bold: bool = False, anchor: str = 'start') -> None:
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}">{escape(value)}</text>')
    def panel(x: int, y: int, width: int, height: int, fill: str) -> None:
        svg.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="12" fill="{fill}" stroke="#b8bfc5"/>')
    t(30, 45, 'B · equal two-result signatures do not permit substitution', 28, True)
    t(30, 82, 's(y) = (meet(b01,y), join(b01,y)); the attempted quotient fails for both native operations.', 20)
    panel(30, 120, 1220, 270, '#edf2f5')
    t(50, 161, 'Equal input signatures', 23, True)
    t(50, 201, 's(b02) = (b00,b04) = s(b03)', 25)
    t(50, 248, 'Meet with b02', 22, True)
    t(50, 287, 'meet(b02,b02) = b02   →   s = (b00,b04)', 22)
    t(50, 328, 'meet(b03,b02) = b00   →   s = (b00,b01)', 22)
    t(700, 248, 'Join with b02', 22, True)
    t(700, 287, 'join(b02,b02) = b02', 22)
    t(700, 328, 'join(b03,b02) = b04', 22)
    t(700, 365, 'Their s-pairs: (b00,b04) ≠ (b01,b04)', 20)
    t(50, 365, 'Output pairs differ although input pairs agree.', 20, True)
    panel(30, 425, 520, 410, '#fff1db')
    t(50, 465, 'Five native labels, closed under both operations', 17, True)
    nodes = {'b04': (290, 525), 'b01': (130, 635), 'b02': (290, 635), 'b03': (450, 635), 'b00': (290, 750)}
    for middle in ['b01', 'b02', 'b03']:
        for end in ['b00', 'b04']:
            x1, y1 = nodes[middle]
            x2, y2 = nodes[end]
            svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#8f7c50" stroke-width="3"/>')
    for label, (x, y) in nodes.items():
        svg.append(f'<circle cx="{x}" cy="{y}" r="30" fill="#ffffff" stroke="#8b5b0c" stroke-width="2"/>')
        t(x, y + 7, label, 22, True, 'middle')
    t(50, 806, 'Upward relation: x ≤ y iff meet(x,y)=x.', 18)
    t(590, 466, 'Concrete distributivity failure', 24, True)
    t(590, 514, 'meet(b01, join(b02,b03))', 23)
    t(590, 553, '= meet(b01,b04) = b01', 23)
    t(590, 615, 'join(meet(b01,b02), meet(b01,b03))', 23)
    t(590, 654, '= join(b00,b00) = b00', 23)
    t(590, 712, 'b01 and b00 are distinct native labels.', 21, True)
    t(590, 759, 'This final order depiction follows the proof.', 18)
    t(590, 789, 'The earlier literal sheets generated the question.', 18)
    t(30, 882, 'Boundary: s compresses the b01 row, but equal s-pairs cannot be used as interchangeable native arguments.', 20)
    t(30, 921, 'Native source cost: 59 evaluator requests = 58 distinct cells + 1 explicit restoration replay.', 20)
    t(30, 960, 'All displayed claims are derived from saved literal records and declared laws; no complete native table was inspected.', 18)
    t(30, 1000, 'Prior mathematics and designer choices are itemized in REPORT.md; the original failed prediction is retained.', 17)
    svg.append('</svg>')
    args.svg.write_text('\n'.join(svg) + '\n')


if __name__ == '__main__':
    main()
