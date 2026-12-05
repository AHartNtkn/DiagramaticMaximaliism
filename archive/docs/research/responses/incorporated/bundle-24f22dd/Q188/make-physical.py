#!/usr/bin/env python3
"""Make a printable, exactly decoded Q188 gap-token construction.

Run: python3 make-physical.py
Then open/print physical-figure.svg. No Python packages are required.
"""
from __future__ import annotations
from html import escape
from math import cos, sin, pi
from pathlib import Path
import importlib.util

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("native", ROOT / "verify-native.py")
native = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(native)


def figure(start, desired, required, forbidden, title, filename):
    bit = 1 << native.EDGES.index(desired)
    assert native.legal(start, required, forbidden) and not start & bit
    path = native.path_edges(start, *desired)
    vertices = [desired[0]]
    for edge in path:
        vertices.append(edge[1] if edge[0] == vertices[-1] else edge[0])
    cycle = path + [desired]
    outcomes = native.minimal_outcomes(start, bit, required, forbidden)
    removable = {native.edge_names(start & ~end)[0] for end in outcomes}
    outside = [name for name in native.edge_names(start) if name not in cycle]
    still_absent = [name for name in native.EDGES if name not in cycle and name not in outside]
    n = len(vertices)
    cx, cy, radius = 400, 340, 190
    pts = [(cx + radius * cos(-pi / 2 + 2*pi*i/n),
            cy + radius * sin(-pi / 2 + 2*pi*i/n)) for i in range(n)]
    p = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="800" viewBox="0 0 1000 800">',
         '<style>text{font-family:DejaVu Sans,sans-serif;fill:#183647} .small{font-size:15px} .body{font-size:18px} .label{font-size:19px;font-weight:700} .muted{fill:#526b77}</style>',
         '<rect width="1000" height="800" fill="#f8fafb"/>',
         '<text x="35" y="43" font-size="14" fill="#08736e">Q188 · PRINTABLE OPERATING FIGURE</text>',
         f'<text x="35" y="81" font-size="29" font-weight="700">{escape(title)}</text>',
         f'<text x="35" y="116" class="body">Intent: make {desired} present. Initial T = {{{", ".join(native.edge_names(start))}}}.</text>']
    for i, edge in enumerate(cycle):
        x1,y1 = pts[i];x2,y2 = pts[(i+1)%n]
        mx,my = (x1+x2)/2,(y1+y2)/2
        blocked = edge != desired and edge not in removable
        color = '#9aafb8' if blocked else '#0c7772'
        p += [f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="6"/>',
              f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="24" fill="white" stroke="{color}" stroke-width="3"/>']
        if edge == desired:
            p += [f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="30" fill="none" stroke="#ba6b09" stroke-width="2" stroke-dasharray="4 4"/>']
        p += [f'<text x="{mx:.2f}" y="{my+6:.2f}" text-anchor="middle" class="label">{"×" if blocked else "○"}</text>']
        dx,dy=mx-cx,my-cy
        length=max(1,(dx*dx+dy*dy)**.5)
        p += [f'<text x="{mx+45*dx/length:.2f}" y="{my+45*dy/length+6:.2f}" text-anchor="middle" class="label">{escape(edge)}</text>']
    for (x,y),vertex in zip(pts,vertices):
        p += [f'<circle cx="{x:.2f}" cy="{y:.2f}" r="19" fill="white" stroke="#183647" stroke-width="2"/>',
              f'<text x="{x:.2f}" y="{y+6:.2f}" text-anchor="middle" class="label">{vertex}</text>']
    p += [f'<text x="{cx}" y="{cy+30 if n == 3 else cy-16}" text-anchor="middle" class="body">{str(n)+"-cycle" if n == 3 else str(n)+" derived cycle edges"}</text>',
          f'<text x="{cx}" y="{cy+57 if n == 3 else cy+16}" text-anchor="middle" class="small muted">{"one gap" if n == 3 else "one token selects the absent edge"}</text>',
          '<rect x="700" y="155" width="265" height="390" rx="12" fill="white" stroke="#d4e0e5"/>',
          '<text x="720" y="190" class="label">Operate</text>',
          '<text x="720" y="225" class="small">1. Use one opaque token.</text>',
          f'<text x="720" y="253" class="small">2. Start on slot {desired}.</text>',
          '<text x="720" y="281" class="small">3. Move to any open slot</text>',
          f'<text x="739" y="306" class="small">other than {desired}.</text>',
          '<text x="720" y="342" class="small">Placing it commits the edit.</text>',
          '<text x="720" y="369" class="small">Lifting it is only a preview;</text>',
          '<text x="720" y="394" class="small">the last committed T persists.</text>',
          '<text x="720" y="431" class="small">× means a guarded slot.</text>',
          '<text x="720" y="458" class="small">No open destination:</text>',
          '<text x="720" y="483" class="small">the request is impossible.</text>',
          '<text x="720" y="519" class="small">Slot radius: 24/1000 page width.</text>',
          '<rect x="35" y="582" width="930" height="185" rx="12" fill="white" stroke="#d4e0e5"/>',
          '<text x="55" y="615" class="label">Exact readback after placement on edge f</text>',
          f'<text x="55" y="649" class="body">T = {{{", ".join(cycle)}}} minus {{f}}' + (f' union {{{", ".join(outside)}}}' if outside else '') + '.</text>',
          f'<text x="55" y="681" class="small">Outside this cycle, present: {", ".join(outside) or "none"}; absent: {", ".join(still_absent) or "none"}.</text>',
          f'<text x="55" y="713" class="small">First placement: add {desired}, remove f. Later: add the previous gap edge, remove f.</text>',
          '<text x="55" y="743" class="small">Every allowed placement gives a connected, acyclic graph with four edges. Labels fix native identity.</text>',
          '</svg>']
    (ROOT / filename).write_text('\n'.join(p) + '\n')


def main():
    figure(15, "AE", 0, 0, "Choose where to open the cycle", "physical-figure.svg")
    figure(15, "AE", 13, 0, "Three required edges leave one choice", "physical-one-choice.svg")
    figure(15, "AE", 15, 0, "Four required edges block the request", "physical-blocked.svg")
    figure(114, "AE", 0, 0, "A different tree yields a triangle", "physical-triangle.svg")
    print("Wrote four exact physical operating diagrams.")


if __name__ == "__main__":
    main()
