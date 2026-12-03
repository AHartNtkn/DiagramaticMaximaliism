"""Render exact incidence rows from a checked common-mark certificate as standalone SVG."""
import argparse
from html import escape
import json
from pathlib import Path


COLORS = ['#176b87', '#b24c63', '#647b25', '#8757a6', '#b16d14', '#357a63',
          '#8b526b', '#4667a5', '#78654a', '#39788d', '#8e5a30', '#777777']


def render(source, result, title=None):
    if result.get('status') != 'optimal':
        raise ValueError('render needs a feasible synthesized certificate')
    design = result['design']
    by_id = {c['id']: c for c in source['contexts']}
    colors = {m['id']: COLORS[i % len(COLORS)] for i, m in enumerate(design['global_marks'])}
    widths = [max(265, 132 + 48 * len(c['marks'])) for c in design['contexts']]
    max_rows = max(len(c['vertices']) for c in source['contexts'])
    matrix_top = 148
    panel_height = 80 + 30 * max_rows
    footer_top = matrix_top + panel_height + 35
    correspondence_rows = sum(max(1, len(e['pairs'])) for e in design['correspondences'])
    height = footer_top + 85 + 24 * correspondence_rows
    width = max(920, sum(widths) + 24 * (len(widths) + 1))
    heading = title or source.get('description') or 'Source-derived coherent incidence'
    if len(heading) > 95:
        heading = heading[:92] + '...'
    elements = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
                '<rect width="100%" height="100%" fill="#f7f9fb"/>',
                '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#203044}.title{font-size:23px;font-weight:700}.small{font-size:13px}.label{font-size:14px}.mono{font-family:monospace;font-size:12px}</style>',
                f'<text x="24" y="36" class="title">{escape(heading)}</text>',
                '<text x="24" y="64" class="small">A dot is an incidence. Distinct columns are distinct local records, even when their dot patterns agree.</text>',
                '<text x="24" y="86" class="small">The w-labels name a selected global identity; the listed correspondences justify transport across each source attachment.</text>']
    x = 24
    for display, panel_width in zip(design['contexts'], widths):
        vertices = by_id[display['id']]['vertices']
        elements += [f'<rect x="{x}" y="108" width="{panel_width}" height="{panel_height+40}" rx="8" fill="white" stroke="#d7e0e8"/>',
                     f'<text x="{x+16}" y="133" class="label" font-weight="700">Context {escape(display["id"])}</text>']
        for j, mark in enumerate(display['marks']):
            cx = x + 116 + 48 * j
            color = colors[mark['global_id']]
            elements += [f'<text x="{cx}" y="160" text-anchor="middle" class="mono">{escape(mark["id"])}</text>',
                         f'<text x="{cx}" y="177" text-anchor="middle" class="mono" style="fill:{color}">{escape(mark["global_id"])}</text>']
        for row, vertex in enumerate(vertices):
            cy = 202 + 30 * row
            elements.append(f'<text x="{x+15}" y="{cy+4}" class="mono">{escape(vertex)}</text>')
            for j, mark in enumerate(display['marks']):
                cx = x + 116 + 48 * j
                present = vertex in mark['support']
                elements.append(f'<circle cx="{cx}" cy="{cy}" r="{5 if present else 2}" fill="{colors[mark["global_id"]] if present else "#e1e7ed"}"/>')
        incidences = sum(len(m['support']) for m in display['marks'])
        elements.append(f'<text x="{x+16}" y="{matrix_top+panel_height-8}" class="small">{len(display["marks"])} records · {incidences} incidences</text>')
        x += panel_width + 24
    metrics = result['metrics']
    elements += [f'<text x="24" y="{footer_top}" class="label" font-weight="700">Local records {metrics["local_records"]} · global identities {metrics["global_records"]} · variable storage {metrics["stored_cells"]} words</text>',
                 f'<text x="24" y="{footer_top+23}" class="small">Visibility threshold {result["threshold"]}; {result["source"]["unknown_pair_count"]} source pairs remain unspecified. A chosen marked completion does not settle their source truth.</text>']
    y = footer_top + 55
    for link in design['correspondences']:
        label = escape(link['left'] + ' ↔ ' + link['right'])
        for i, pair in enumerate(link['pairs'] or [None]):
            row = ('no exposed records' if pair is None else
                   f'{pair["left"]} ↔ {pair["right"]}; trace = {{{", ".join(pair["trace"])}}}')
            elements.append(f'<text x="24" y="{y}" class="mono">{label if i == 0 else ""}</text>')
            elements.append(f'<text x="260" y="{y}" class="mono">{escape(row)}</text>')
            y += 24
    elements.append('</svg>')
    return '\n'.join(elements) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('certificate', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--title')
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(json.loads(args.source.read_text()),
                                  json.loads(args.certificate.read_text()), args.title))


if __name__ == '__main__':
    main()
