#!/usr/bin/env python3
"""Render checked affine marks, with optional order-preserving rank reflow."""
from __future__ import annotations
import argparse
import json
from fractions import Fraction as F
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

from check import check, require

COLORS = ['#176B87', '#A23B72', '#B85C00', '#447044', '#5C4DA8', '#6A6672']


def mark_binding(panel, record, role):
    """Stable source references; quoteattr also preserves XML attribute whitespace."""
    require(isinstance(record, str), 'SVG record identifiers must be strings')
    return f'data-panel="{panel}" data-record={quoteattr(record)} data-role="{role}"'


def reflow(scene):
    panels = []
    comparisons = 0
    for panel in scene['per_panel']:
        keys = sorted({F(value) for marks in panel['marks'].values() for value in marks.values()})
        rank = {value: i for i, value in enumerate(keys)}
        mapped = {rid: {role: rank[F(value)] for role, value in marks.items()}
                  for rid, marks in panel['marks'].items()}
        for left, right in zip(keys, keys[1:]):
            require(left < right and rank[left]+1 == rank[right], 'rank reflow corrupts order')
            comparisons += 1
        panels.append({'normal': panel['normal'], 'kind': panel['kind'],
                       'lower': panel['lower'], 'upper': panel['upper'],
                       'keys': list(map(str, keys)), 'marks': mapped})
    return {'records': scene['records'], 'record_index': scene['record_index'], 'panels': panels,
            'adjacent_order_checks': comparisons}


def linear_form(normal):
    terms = []
    for i, value in enumerate(normal):
        a = int(value)
        if a:
            coefficient = '' if abs(a) == 1 else str(abs(a))+'·'
            term = coefficient+'x'+str(i+1)
            terms.append(('− ' if a < 0 else ('+ ' if terms else ''))+term)
    return ' '.join(terms) or '0'


def render(certificate, output, rank_mode=False):
    source = certificate['source']
    check(source, certificate)
    require(certificate['status'] in ('full_dimensional', 'all_space'),
            'only full-dimensional and whole-space sources have a diagram')
    scene = certificate['scene']
    rank_scene = reflow(scene)
    records = scene['records']
    for label in [source.get("name", "")] + [record['id'] for record in records]:
        require(all(ch in "\t\n\r" or 0x20 <= ord(ch) <= 0xd7ff or
                    0xe000 <= ord(ch) <= 0xfffd or 0x10000 <= ord(ch) <= 0x10ffff
                    for ch in label), "SVG labels must use XML characters")
    panels = scene['per_panel']
    maximum_keys = max((len(p['keys']) for p in rank_scene['panels']), default=1)
    rank_step = max(24, 780 // max(1, maximum_keys-1))
    width = max(960, 180+rank_step*max(0, maximum_keys-1)) if rank_mode else 960
    per_height = 104+len(records)*37
    height = 104+max(1, len(panels))*per_height
    coordinate_mode = 'rank' if rank_mode else 'affine-illustrative'
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" data-coordinate-mode="{coordinate_mode}">',
           '<rect width="100%" height="100%" fill="#FCFCFA"/>',
           '<style>text{font-family:DejaVu Sans,sans-serif;fill:#202B33} .title{font-size:22px;font-weight:bold}.sub{font-size:13px}.label{font-size:14px;font-weight:bold}.tick{font-size:11px;fill:#56636D}</style>',
           f'<text x="32" y="36" class="title">{escape(source.get("name", "Pair feasibility"))}</text>',
           f'<text x="32" y="61" class="sub">{"Order-preserving rank reflow" if rank_mode else "Affine scalar positions (illustrative; rounded decimals)"}; each record is drawn before a queried pair is named.</text>',
           '<text x="32" y="83" class="sub">Bars denote closed intervals on the horizontal scale. Circles denote points; diamonds denote shifted thresholds.</text>']
    for pi, panel in enumerate(panels):
        ytop = 104+pi*per_height
        source_keys = sorted({F(value) for marks in panel['marks'].values() for value in marks.values()})
        if not source_keys:
            continue
        positions = {v: F(i) for i, v in enumerate(source_keys)} if rank_mode else {v: v for v in source_keys}
        smallest, largest = min(positions.values()), max(positions.values())
        if smallest == largest:
            smallest, largest = smallest-1, largest+1
        def xcoord(v):
            if rank_mode:
                return 130+int(positions[F(v)])*rank_step
            return 130+float((positions[F(v)]-smallest)/(largest-smallest))*780
        def coord(v):
            return str(v) if isinstance(v, int) else f'{v:.6f}'
        form = escape(linear_form(panel['normal']))
        direction_label = ('point(y) ≤ threshold(x)' if panel['upper'] is not None
                           else 'threshold(x) ≤ point(y)')
        kind_label = {'order':'directed order: '+direction_label, 'overlap':'overlap of interval projections',
                      'point_interval':'point between interval endpoints'}[panel['kind']]
        svg.append(f'<text x="32" y="{ytop+22}" class="label">{pi+1}. {form} — {kind_label}</text>')
        yend = ytop+54+len(records)*37
        for key in source_keys:
            x = xcoord(key)
            svg.append(f'<line x1="{coord(x)}" y1="{ytop+38}" x2="{coord(x)}" y2="{yend}" stroke="#E2E6E8" stroke-width="1"/>')
            label = str(positions[key]) if rank_mode else str(key)
            svg.append(f'<text x="{coord(x)}" y="{yend+17}" text-anchor="middle" class="tick">{escape(label)}</text>')
        for ri, record in enumerate(records):
            rid = record['id']
            marks = panel['marks'][rid]
            y = ytop+56+ri*37
            color = COLORS[ri % len(COLORS)]
            label = escape(rid).replace('\r', '&#13;')
            svg.append(f'<text x="42" y="{y+5}" class="label">{label}</text>')
            if 'lo' in marks:
                low, high = xcoord(marks['lo']), xcoord(marks['hi'])
                svg.append(f'<line {mark_binding(pi, rid, "interval")} x1="{coord(low)}" y1="{y}" x2="{coord(high)}" y2="{y}" stroke="{color}" stroke-width="7" stroke-linecap="butt"/>')
                for role, x in (('lo', low), ('hi', high)):
                    svg.append(f'<line {mark_binding(pi, rid, role)} x1="{coord(x)}" y1="{y-8}" x2="{coord(x)}" y2="{y+8}" stroke="{color}" stroke-width="2"/>')
            if 'point' in marks:
                x = xcoord(marks['point'])
                svg.append(f'<circle {mark_binding(pi, rid, "point")} cx="{coord(x)}" cy="{y}" r="5" fill="{color}" stroke="#FCFCFA" stroke-width="1"/>')
            if 'threshold' in marks:
                x = xcoord(marks['threshold'])
                svg.append(f'<path {mark_binding(pi, rid, "threshold")} d="M {coord(x)},{y-8} L {coord(x+6)},{y} L {coord(x)},{y+8} L {coord(x-6)},{y} Z" fill="none" stroke="{color}" stroke-width="2"/>')
    svg.append('</svg>')
    output.write_text('\n'.join(svg)+'\n')
    return rank_scene


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--rank', action='store_true')
    args = parser.parse_args()
    certificate = json.loads(args.certificate.read_text())
    ranks = render(certificate, args.output, args.rank)
    args.output.with_suffix('.ranks.json').write_text(json.dumps(ranks, indent=2)+'\n')
    print(json.dumps({'output':str(args.output),
                      'adjacent_order_checks':ranks['adjacent_order_checks']}))


if __name__ == '__main__':
    main()
