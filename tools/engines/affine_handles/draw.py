#!/usr/bin/env python3
"""Render an exact synthesized chart and its competing raw-coordinate view.

SVG pixel placement is illustrative. Text and certificate values remain exact.
No graphics packages are required.
"""
import argparse
from fractions import Fraction as F
import html
import json
from pathlib import Path


def linear_label(row, labels):
    terms = []
    for a, key in zip(map(F,row), labels):
        if not a:
            continue
        magnitude = abs(a)
        body = key if magnitude == 1 else f"{magnitude}·{key}"
        if not terms:
            terms.append(("−" if a < 0 else "")+body)
        else:
            terms.append((" − " if a < 0 else " + ")+body)
    return "".join(terms) or "0"


def draw(certificate, output):
    labels = certificate["labels"]
    step = next((s for t in certificate["traces"] for s in t["steps"]), None)
    if step is None:
        enabled = {c["id"] for c in certificate["circuits"] if c["initial_parameter_interval"] != ["0", "0"]}
        chart = next((c for c in certificate["charts"] if c["circuit"] in enabled),
                     next(iter(certificate["charts"]), None))
        before = after = certificate["initial"]
        if chart:
            positions = [str(sum(F(a) * F(x) for a, x in zip(row, before))) for row in chart["rows"]]
            displayed_names = [linear_label(row, labels) for row in chart["rows"]]
            picture_before = picture_after = positions
            pivot = chart["pivot"]
        else:
            displayed_names, picture_before, picture_after, pivot = labels, before, after, None
    else:
        chart = next(c for c in certificate["charts"] if c["id"] == step["chart"])
        displayed_names = [linear_label(row, labels) for row in chart["rows"]]
        before, after = step["before"], step["after"]
        picture_before, picture_after, pivot = step["picture_before"], step["picture_after"], step["pivot"]
    caption = ("The active chart coordinate is " + labels[pivot] if pivot is not None
               else "The specified observations fix every quantity.")
    if step is None and chart and not enabled:
        caption += " (blocked by the bounds at this state)"
    n = len(labels)
    width, height = 1320, 155 + n*64 + 85
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#f7f8fb"/>',
             '<style>text{font-family:DejaVu Sans,Arial,sans-serif;fill:#172338} .title{font-size:25px;font-weight:700} .sub{font-size:16px;fill:#475569} .label{font-size:16px} .val{font-size:14px;fill:#475569}</style>',
             '<text x="36" y="45" class="title">A drawing derived from the preserved quantities</text>',
             '<text x="36" y="74" class="sub">Both panels represent the same quantities, subject to the same linear observations.</text>',
             '<circle cx="1050" cy="105" r="6" fill="white" stroke="#64748b" stroke-width="2"/>',
             '<text x="1064" y="110" class="val">before</text>',
             '<circle cx="1155" cy="105" r="6" fill="#157f83"/>',
             '<text x="1169" y="110" class="val">after</text>']
    panels = [
        (24,"Raw quantities",labels,before,after),
        (672,"Derived coordinates",displayed_names,picture_before,picture_after)
    ]
    for offset, title, names, before_values, after_values in panels:
        parts += [f'<rect x="{offset}" y="122" width="624" height="{n*64+75}" rx="14" fill="white" stroke="#dde3eb"/>',
                  f'<text x="{offset+22}" y="154" class="label" font-weight="700">{title}</text>']
        values = [F(v) for v in before_values+after_values]
        minimum, maximum = min(F(0),min(values)),max(F(1),max(values))
        span = maximum-minimum
        left, right = offset+210, offset+465
        def coordinate(value):
            return left + float((F(value)-minimum)/span)*(right-left)
        for i,(name,before,after) in enumerate(zip(names,before_values,after_values)):
            y = 191+i*64
            a,b = coordinate(before),coordinate(after)
            changed = F(before) != F(after)
            parts.append(f'<text x="{offset+22}" y="{y+5}" class="label">{html.escape(name)}</text>')
            parts.append(f'<line x1="{left}" y1="{y}" x2="{right}" y2="{y}" stroke="#dce3eb" stroke-width="3"/>')
            if changed:
                parts.append(f'<line x1="{a}" y1="{y}" x2="{b}" y2="{y}" stroke="#157f83" stroke-width="4"/>')
            parts.append(f'<circle cx="{a}" cy="{y}" r="7" fill="white" stroke="#64748b" stroke-width="2"/>')
            if changed:
                parts.append(f'<circle cx="{b}" cy="{y}" r="7" fill="#157f83"/>')
            else:
                parts.append(f'<circle cx="{b}" cy="{y}" r="3" fill="#157f83"/>')
            description = f"{before} → {after}" if changed else str(before)
            parts.append(f'<text x="{offset+483}" y="{y+5}" class="val">{html.escape(description)}</text>')
        count = sum(F(a) != F(b) for a,b in zip(before_values,after_values))
        parts.append(f'<text x="{offset+22}" y="{191+n*64-10}" class="sub">{count} mark'+('s move' if count != 1 else ' moves')+'</text>')
    parts += [f'<text x="36" y="{height-24}" class="sub">{html.escape(caption)}</text>', '</svg>']
    Path(output).write_text("\n".join(parts)+"\n",encoding="utf-8")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    draw(json.loads(args.certificate.read_text()),args.output)
