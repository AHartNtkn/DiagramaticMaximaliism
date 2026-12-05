#!/usr/bin/env python3
"""Draw literal native records on nominal-identifier columns; perform no algebra."""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path


def render(schema_path: Path, records_path: Path, output: Path, title: str) -> None:
    schema = json.loads(schema_path.read_text())
    elements = schema['elements']
    operations = sorted(schema['operations'])
    records = [json.loads(line) for line in records_path.read_text().splitlines() if line]
    if any('error' in row for row in records):
        raise ValueError('A native query returned an error; no cell values printed.')
    positions = {element: index for index, element in enumerate(elements)}
    grouped = {operation: [r for r in records if r['operation'] == operation]
               for operation in operations}
    max_rows = max(map(len, grouped.values()), default=0)
    panel_width = 800
    row_height = 48
    body_start = 202
    matrix_start = body_start + max_rows * row_height + 90
    width = 40 + panel_width * len(operations)
    height = matrix_start + 445
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#fbfaf5"/>',
             '<style>text{font-family:DejaVu Sans,sans-serif;fill:#172735} .small{font-size:13px} .label{font-size:15px} .title{font-size:28px;font-weight:bold} .mono{font-family:DejaVu Sans Mono,monospace}</style>']

    def text(x: float, y: float, value: str, size: int = 15, anchor: str = 'start', weight: str = 'normal', color: str = '#172735') -> None:
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" style="fill:{color}">{escape(value)}</text>')

    text(28, 44, title, 28, weight='bold')
    text(28, 74, 'Every row is one native operation-table record. L and R are its ordered arguments; the labelled ring is its result.', 17)
    text(28, 102, 'Horizontal position is the spelling order b00, b01, …, b15. It asserts no algebraic order, distance or rank.', 17)
    text(28, 130, 'Equal printed identifiers denote the same native element. Distinct identifiers denote distinct native elements.', 17)
    for panel, operation in enumerate(operations):
        left = 24 + panel * panel_width
        rows = grouped[operation]
        axis_left = left + 187
        dx = 37
        text(left, 170, operation, 25, weight='bold')
        text(left, 196, 'Native arguments', 14)
        text(axis_left, 170, 'RESULT IDENTIFIER', 13)
        for index, element in enumerate(elements):
            x = axis_left + index * dx
            text(x, 195, element, 12, 'middle')
            parts.append(f'<line x1="{x}" y1="202" x2="{x}" y2="{body_start + max_rows * row_height}" stroke="#e0e5e8" stroke-width="1"/>')
        for index, row in enumerate(rows):
            y = body_start + index * row_height
            if index % 2 == 0:
                parts.append(f'<rect x="{left}" y="{y}" width="775" height="{row_height}" fill="#eaf0f4" fill-opacity="0.5"/>')
            a, b = row['args']
            text(left, y + 29, f'L:{a}  R:{b}', 15)
            parts.append(f'<line x1="{left + 150}" y1="{y + 24}" x2="{axis_left + positions[row["value"]] * dx - 18}" y2="{y + 24}" stroke="#aab6be" stroke-width="1"/>')
            x = axis_left + positions[row['value']] * dx
            parts.append(f'<rect x="{x - 19}" y="{y + 10}" width="38" height="28" rx="14" fill="#fff6d8" stroke="#8b5b0c" stroke-width="1.5"/>')
            text(x, y + 29, row['value'], 12, 'middle', weight='bold')
        text(left, matrix_start - 40, f'{operation}: inspected input pairs', 18, weight='bold')
        text(left, matrix_start - 16, '+ = displayed above; ? = uninspected, not zero or absent', 14)
        seen = {tuple(row['args']) for row in rows}
        cell = 21
        mx = left + 75
        my = matrix_start + 20
        text(mx + 8 * cell, matrix_start + 2, 'R argument →', 14, 'middle')
        text(left, my + 14, 'L ↓', 14)
        for index, element in enumerate(elements):
            text(mx + index * cell + cell / 2, my + 14, element[1:], 10, 'middle')
            text(mx - 8, my + (index + 1) * cell + 14, element, 10, 'end')
        for ai, a in enumerate(elements):
            for bi, b in enumerate(elements):
                inspected = (a, b) in seen
                x, y = mx + bi * cell, my + (ai + 1) * cell
                fill = '#f6dc97' if inspected else '#eef0f1'
                parts.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{fill}" stroke="#c9ced1" stroke-width="0.5"/>')
                text(x + cell / 2, y + 14, '+' if inspected else '?', 11, 'middle')
        text(left + 450, matrix_start + 66, 'Allowed physical moves', 17, weight='bold')
        for line_no, line in enumerate(['Copy or juxtapose native rows.', 'Follow equal printed labels.', 'Trace a finite labelled path.', 'Reorder every column by one', 'stated identifier permutation.', 'Mark a suspected equality or', 'difference without erasing labels.', 'Request an additional native cell.', 'Keep unknown cells marked ?.']):
            text(left + 450, matrix_start + 94 + line_no * 24, line, 14)
    text(28, height - 26, 'Source B · role designer_b · initial query budget: 24 of 128 cells · No derived feature is calculated by this renderer.', 15)
    parts.append('</svg>')
    output.write_text('\n'.join(parts) + '\n')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--schema', type=Path, required=True)
    parser.add_argument('--records', type=Path, required=True)
    parser.add_argument('--svg', type=Path, required=True)
    parser.add_argument('--title', default='B · literal working sheet before any question')
    args = parser.parse_args()
    render(args.schema, args.records, args.svg, args.title)


if __name__ == '__main__':
    main()
