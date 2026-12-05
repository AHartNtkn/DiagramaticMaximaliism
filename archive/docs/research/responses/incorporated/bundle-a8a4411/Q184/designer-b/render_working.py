#!/usr/bin/env python3
"""Replay a later literal sheet, keeping the frozen initial renderer unchanged."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from render_records import render


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--records', type=Path, required=True)
    parser.add_argument('--svg', type=Path, required=True)
    parser.add_argument('--title', required=True)
    parser.add_argument('--native-cells', type=int, required=True)
    parser.add_argument('--history', type=Path, nargs='*', default=[])
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    render(root / 'B.schema.json', args.records, args.svg, args.title)
    svg = args.svg.read_text()
    svg = svg.replace('Source B · role designer_b · initial query budget: 24 of 128 cells · No derived feature is calculated by this renderer.',
                      f'Source B · role designer_b · cumulative native calls: {args.native_cells} of 128 · Literal records only; nominal columns.')
    if args.history:
        current = [json.loads(line) for line in args.records.read_text().splitlines() if line]
        history = [json.loads(line) for path in args.history for line in path.read_text().splitlines() if line]
        schema = json.loads((root / 'B.schema.json').read_text())
        operations = sorted(schema['operations'])
        elements = schema['elements']
        max_rows = max(sum(r['operation'] == op for r in current) for op in operations)
        matrix_start = 202 + max_rows * 48 + 90
        tree = ET.fromstring(svg)
        for panel, op in enumerate(operations):
            known = {tuple(r['args']) for r in history if r['operation'] == op}
            left = 24 + panel * 800
            centers = {(str(left + 75 + bi * 21 + 10.5), str(matrix_start + 20 + (ai + 1) * 21 + 14)): (a, b)
                       for ai, a in enumerate(elements) for bi, b in enumerate(elements)}
            for node in tree.iter('{http://www.w3.org/2000/svg}text'):
                if node.text == '?' and centers.get((node.get('x'), node.get('y'))) in known:
                    node.text = 'k'
        for node in tree.iter('{http://www.w3.org/2000/svg}text'):
            if node.text == '+ = displayed above; ? = uninspected, not zero or absent':
                node.text = '+ shown here; k queried earlier; ? not queried'
        ET.register_namespace('', 'http://www.w3.org/2000/svg')
        svg = ET.tostring(tree, encoding='unicode') + '\n'
    args.svg.write_text(svg)


if __name__ == '__main__':
    main()
