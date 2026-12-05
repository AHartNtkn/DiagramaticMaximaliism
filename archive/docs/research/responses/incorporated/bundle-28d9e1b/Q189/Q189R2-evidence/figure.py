#!/usr/bin/env python3
"""Generate the exact Q189R2 parts-and-phases figure.

The SVG generator uses only the Python standard library. PNG rendering uses
the installed Inkscape command-line application.

Run:
    python3 figure.py
    python3 figure.py --out-dir another-directory
"""

from __future__ import annotations

import argparse
from html import escape
from pathlib import Path
import shutil
import subprocess


WIDTH = 1600
HEIGHT = 1020
INK = "#172033"
MUTED = "#536174"
BLUE = "#2456a6"
PANEL_X = (40, 555, 1070)
PANEL_Y = 114
PANEL_WIDTH = 490
PANEL_HEIGHT = 770


def text(x: float, y: float, value: str, *, size: int = 18,
         colour: str = INK, weight: str = "400", anchor: str = "start",
         italic: bool = False) -> str:
    style = "font-style:italic;" if italic else ""
    return (
        f'<text x="{x:g}" y="{y:g}" font-size="{size}" '
        f'fill="{colour}" font-weight="{weight}" text-anchor="{anchor}" '
        f'style="{style}">{escape(value)}</text>'
    )


def line(start: tuple[float, float], finish: tuple[float, float],
         *, stroke: str = INK, width: float = 2.4) -> str:
    return (f'<line x1="{start[0]:g}" y1="{start[1]:g}" '
            f'x2="{finish[0]:g}" y2="{finish[1]:g}" '
            f'stroke="{stroke}" stroke-width="{width:g}" '
            'stroke-linecap="round"/>')


def midpoint(first: tuple[float, float], second: tuple[float, float]
             ) -> tuple[float, float]:
    return ((first[0] + second[0]) / 2, (first[1] + second[1]) / 2)


def contact(point: tuple[float, float], name: str, value: int,
            label_dx: float, label_dy: float) -> str:
    if value not in (0, 1):
        raise ValueError("A native Boolean contact must have value zero or one")
    fill = INK if value else "#ffffff"
    return (
        f'<circle data-observation="{name}" data-value="{value}" '
        f'cx="{point[0]:g}" cy="{point[1]:g}" r="11.5" '
        f'fill="{fill}" stroke="{INK}" stroke-width="2.3"/>'
        + text(point[0] + label_dx, point[1] + label_dy, name,
               size=24, anchor="middle", italic=True)
    )


def triangle(panel_x: float, *, spoke_value: int | None) -> list[str]:
    top = (panel_x + 245, 220)
    left = (panel_x + 70, 500)
    right = (panel_x + 420, 500)
    centre = (panel_x + 245, (220 + 500 + 500) / 3)
    result = [
        f'<path d="M {top[0]:g},{top[1]:g} '
        f'L {left[0]:g},{left[1]:g} L {right[0]:g},{right[1]:g} Z" '
        'fill="#f8fafc" stroke="#172033" stroke-width="2.6" '
        'stroke-linejoin="round"/>'
    ]
    if spoke_value is not None:
        result.extend(line(centre, point, stroke="#64748b", width=2.2)
                      for point in (top, left, right))
        result.extend([
            contact(midpoint(centre, top), "a", spoke_value, 23, -3),
            contact(midpoint(centre, left), "b", spoke_value, -18, -18),
            contact(midpoint(centre, right), "c", spoke_value, 18, -18),
        ])
        for vertices in ((top, left, centre), (left, right, centre),
                         (right, top, centre)):
            cx = sum(point[0] for point in vertices) / 3
            cy = sum(point[1] for point in vertices) / 3
            result.append(text(cx, cy + 5, "even", size=15,
                               colour=MUTED, anchor="middle"))
    else:
        result.extend([
            text(panel_x + 245, 416, "d + e + f = 0", size=25,
                 weight="500", anchor="middle"),
            text(panel_x + 245, 448, "outer parity", size=17,
                 colour=MUTED, anchor="middle"),
        ])
    result.extend([
        contact(midpoint(top, left), "d", 0, -29, 5),
        contact(midpoint(left, right), "e", 0, 0, 41),
        contact(midpoint(top, right), "f", 0, 29, 5),
    ])
    return result


def svg_source() -> str:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" '
        f'height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
        'aria-labelledby="figure-title figure-description">',
        '<title id="figure-title">One outer assignment, two native states</title>',
        '<desc id="figure-description">Two diagrams have three triangular '
        'parity faces. In the first all six side contacts are zero. In the '
        'second the three centre spokes a, b, c are one while the perimeter '
        'd, e, f is zero. Each face has even parity. The third diagram exports '
        'only the perimeter. Feasibility export retains its parity relation; '
        'count export adds multiplicity two; probe export exposes phase t=a, '
        'with b=t+d and c=t+f, and multiplicity one for a fixed phase.</desc>',
        '<style>text{font-family:"DejaVu Sans",Arial,sans-serif;}</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        text(40, 49, "One outer assignment, two native states",
             size=32, weight="600"),
        text(40, 82, "Contacts carry Boolean values. Every face has even parity; arithmetic is in F₂.",
             size=19, colour=MUTED),
    ]
    for x in PANEL_X:
        parts.append(
            f'<rect x="{x}" y="{PANEL_Y}" width="{PANEL_WIDTH}" '
            f'height="{PANEL_HEIGHT}" rx="10" fill="#ffffff" '
            'stroke="#cbd5e1" stroke-width="1.5"/>'
        )
    parts.extend([
        text(PANEL_X[0] + 25, 151, "Native state: t = 0", size=24,
             weight="600", colour=BLUE),
        text(PANEL_X[1] + 25, 151, "Native state: t = 1", size=24,
             weight="600", colour=BLUE),
        text(PANEL_X[2] + 25, 151, "Promote the perimeter", size=24,
             weight="600", colour=BLUE),
        text(PANEL_X[0] + 25, 181, "Three parity triangles", size=17, colour=MUTED),
        text(PANEL_X[1] + 25, 181, "The same three triangles", size=17, colour=MUTED),
        text(PANEL_X[2] + 25, 181, "One reusable parity part", size=17, colour=MUTED),
    ])
    parts.extend(triangle(PANEL_X[0], spoke_value=0))
    parts.extend(triangle(PANEL_X[1], spoke_value=1))
    parts.extend(triangle(PANEL_X[2], spoke_value=None))
    for panel, state in ((0, "0, 0, 0"), (1, "1, 1, 1")):
        x = PANEL_X[panel]
        parts.extend([
            text(x + 245, 586, f"(a, b, c) = ({state})", size=23,
                 anchor="middle"),
            text(x + 245, 625, "(d, e, f) = (0, 0, 0)", size=23,
                 anchor="middle"),
            line((x + 28, 660), (x + 462, 660), stroke="#dbe2ea", width=1),
            text(x + 28, 700, "Each of the three faces obeys", size=18),
            text(x + 28, 730,
                 "0 + 0 + 0 = 0" if panel == 0 else "1 + 1 + 0 = 0",
                 size=24, weight="500"),
            text(x + 28, 787, "The old observations differ.", size=19),
            text(x + 28, 817, "The perimeter values agree.", size=19),
        ])
    x = PANEL_X[2]
    parts.extend([
        text(x + 245, 577, "The perimeter assignment 000 is shown.",
             size=16, colour=MUTED, anchor="middle"),
        text(x + 25, 618, "Choose one export promise", size=18, weight="600"),
        line((x + 25, 632), (x + 465, 632), stroke="#dbe2ea", width=1),
        text(x + 25, 662, "Feasibility only", size=18, weight="600"),
        text(x + 25, 689, "Expose the outer parity relation.", size=17),
        text(x + 25, 730, "Count original states", size=18, weight="600"),
        text(x + 25, 757, "Outer parity with multiplicity ×2.", size=17),
        text(x + 25, 798, "Retain access to old probes", size=18, weight="600"),
        text(x + 25, 825, "Expose t = a;  b = t + d,  c = t + f.", size=17),
        text(x + 25, 852, "At a fixed phase: multiplicity 1.", size=17,
             colour=BLUE, weight="500"),
        '<circle cx="53" cy="924" r="9" fill="#ffffff" stroke="#172033" stroke-width="2"/>',
        text(73, 931, "0", size=20),
        '<circle cx="129" cy="924" r="9" fill="#172033" stroke="#172033" stroke-width="2"/>',
        text(149, 931, "1", size=20),
        text(210, 930, "Only the edge contacts are native observations; triangle vertices have no native value.",
             size=19),
        text(40, 979, "The policies are alternatives. With t exposed, fixing (d,e,f,t) gives one state; summing over t gives two.",
             size=19, colour=MUTED),
        '</svg>',
    ])
    return "\n".join(parts) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    svg = args.out_dir / "parts-and-phases.svg"
    png = args.out_dir / "parts-and-phases.png"
    svg.write_text(svg_source(), encoding="utf-8")
    executable = shutil.which("inkscape")
    if executable is None:
        raise SystemExit(f"Created {svg}; PNG rendering requires Inkscape")
    subprocess.run([executable, str(svg), "--export-type=png",
                    f"--export-filename={png}", "--export-background=#ffffff"],
                   check=True, capture_output=True, text=True)
    if not png.is_file() or png.stat().st_size == 0:
        raise RuntimeError("Inkscape did not produce a PNG")
    print(svg.resolve())
    print(png.resolve())


if __name__ == "__main__":
    main()
