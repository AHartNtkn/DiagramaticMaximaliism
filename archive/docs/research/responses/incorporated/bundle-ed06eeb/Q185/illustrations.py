#!/usr/bin/env python3
"""Draw the supplied donor and the failed atomic reuse from inputs.json.

These are input/baseline illustrations, not successful target designs.  The
target diagrams are generated separately by design.py.  The SVG primitives are
also rasterized by design.make_png, so the PNG and SVG show the same marks.

Run: python3 illustrations.py
"""

import argparse
from html import escape
import json
from pathlib import Path

from design import make_png


INK = "#183047"
MUTED = "#425b70"
ARROW = "#334155"
BLUE = "#236394"


def svg_start(width, height):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L9,5 L0,10 Z" fill="#334155"/></marker></defs>',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#fbfcfe"/>',
    ]


def text(x, y, value, size=16, color=INK, bold=False, center=False, mono=False):
    family = "DejaVu Sans Mono,monospace" if mono else "DejaVu Sans,sans-serif"
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'font-weight="{"bold" if bold else "normal"}" fill="{color}" '
        f'text-anchor="{"middle" if center else "start"}">{escape(str(value))}</text>'
    )


def rect(x, y, width, height, fill="#ffffff", stroke="#d8e3ed", radius=12, stroke_width=1.2):
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>'
    )


def arrow(path):
    return f'<path d="{path}" fill="none" stroke="{ARROW}" stroke-width="2.2" marker-end="url(#arrow)"/>'


def point(parts, x, y, label, initial=False):
    parts.append(rect(x - 32, y - 32, 64, 64, fill="#eaf3fc" if initial else "#f2f5f8", stroke=BLUE if initial else "#8095a8", radius=32, stroke_width=1.7))
    parts.append(text(x, y + 9, label, size=25, bold=True, center=True, mono=True))


def donor_figure(source, destination):
    names = source["vertices"]
    edges = [tuple(edge) for edge in source["edges"]]
    start, finish = source["worked_query"]
    shortcut = (start, finish)
    assert names == ["S", "A", "B"]
    assert set(edges) == {(0, 1), (1, 2), (0, 2)}
    assert source["worked_answer"] is True
    assert source["journey_law"]["maximum_moves"] is None
    assert source["counterfactual_journey_law"]["maximum_moves"] == 1

    parts = svg_start(1280, 540)
    parts.append(text(28, 40, "Donor: journeys along directed roads", size=25, bold=True))
    parts.append(text(28, 71, "A point denotes a town. An arrow denotes one permitted move between its endpoints.", color=MUTED))
    parts.append(rect(24, 100, 604, 354))
    parts.append(rect(652, 100, 604, 354))

    for offset, panel_edges, panel_title in (
        (0, edges, "Original worked figure"),
        (628, [edge for edge in edges if edge != shortcut], "First probe: remove the direct road S to B"),
    ):
        parts.append(text(48 + offset, 136, panel_title, size=18, bold=True))
        positions = {i: (118 + 202 * i + offset, 262) for i in range(3)}
        for u, v in panel_edges:
            x1, y1 = positions[u]
            x2, y2 = positions[v]
            if (u, v) == shortcut:
                parts.append(arrow(f"M {x1+28} {y1-18} C {x1+105} {y1-130} {x2-105} {y2-130} {x2-28} {y2-18}"))
            else:
                parts.append(arrow(f"M {x1+32} {y1} L {x2-32} {y2}"))
        for i, (x, y) in positions.items():
            point(parts, x, y, names[i], initial=i == start)
        parts.append(text(positions[start][0], 316, "start", size=13, color=BLUE, center=True))
        parts.append(text(positions[finish][0], 316, "destination", size=13, color=MUTED, center=True))

    parts.append(text(48, 359, "Worked query: can S reach B?  Answer: true.", size=16, bold=True))
    parts.append(text(48, 390, "The direct road succeeds under both journey laws.", size=15, color=MUTED))
    parts.append(text(48, 419, "The original pixels stay fixed when the premise changes.", size=15, color=MUTED))
    parts.append(text(676, 359, "Unlimited moves: follow S to A, then A to B.", size=16, bold=True))
    parts.append(text(676, 390, "At most one move: no journey from S can finish at B.", size=15, color=MUTED))
    parts.append(text(676, 419, "The two candidate accounts now predict different answers.", size=15, color=MUTED))
    parts.append(text(28, 494, "The probe changes only the road set. Its answer identifies which journey law the reader may use.", size=16, color=MUTED))
    parts.append("</svg>")
    destination.write_text("\n".join(parts) + "\n", encoding="utf-8")


def atomic_figure(targets, destination):
    by_id = {target["id"]: target for target in targets}
    persistent = by_id["persistent"]
    consuming = by_id["consuming"]
    fields = persistent["fields"]
    assert fields == ["a", "b", "c", "d"]
    for key in ("fields", "initial", "goal_at_least", "rules"):
        assert persistent[key] == consuming[key]
    incidences = [
        (fields[i], fields[j], rule["name"])
        for rule in persistent["rules"]
        for i, n in enumerate(rule["input"]) if n > 0
        for j, m in enumerate(rule["output"]) if m > 0
    ]
    assert set(incidences) == {("a", "c", "r"), ("a", "d", "s"), ("b", "d", "s")}

    parts = svg_start(1100, 610)
    parts.append(text(28, 40, "Literal atomic reuse: one drawing for both target laws", size=24, bold=True))
    parts.append(text(28, 72, "Each point denotes one fact name or token species. Each arrow records an input/output incidence.", size=15, color=MUTED))
    parts.append(rect(24, 101, 1052, 414))
    parts.append(text(55, 141, "Initially available: a, b", size=18, bold=True, color=BLUE))
    parts.append(text(55, 174, "Question: can c and d be available together?", size=17))

    positions = {"a": (246, 259), "b": (246, 411), "c": (823, 259), "d": (823, 411)}
    for left, right, rule in incidences:
        x1, y1 = positions[left]
        x2, y2 = positions[right]
        if y1 == y2:
            path = f"M {x1+32} {y1} L {x2-32} {y2}"
            label_x, label_y = (x1+x2)/2, y1-15
        else:
            path = f"M {x1+30} {y1+12} C {x1+192} {y1+12} {x2-192} {y2-12} {x2-30} {y2-12}"
            label_x, label_y = (x1+x2)/2, (y1+y2)/2-16
        parts.append(arrow(path))
        parts.append(text(label_x, label_y, rule, size=21, color=BLUE, bold=True, center=True, mono=True))

    for field, (x, y) in positions.items():
        point(parts, x, y, field, initial=persistent["initial"][fields.index(field)] > 0)

    parts.append(text(55, 485, "The two arrows labelled s record the two premises of one rule.", size=15, color=MUTED))
    parts.append(text(28, 553, "The incidence drawing records neither persistence nor consumption; it gives no mark for a joint state.", size=15, color=MUTED))
    parts.append(text(28, 584, "Both native systems have exactly these input/output incidences and exactly this initial atomic presence.", size=15, color=MUTED))
    parts.append("</svg>")
    destination.write_text("\n".join(parts) + "\n", encoding="utf-8")


def run(input_path, out):
    packet = json.loads(input_path.read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    donor_path = out / "donor.svg"
    atomic_path = out / "failed_atomic.svg"
    donor_figure(packet["donor"], donor_path)
    atomic_figure(packet["targets"], atomic_path)
    images = [make_png(path) for path in (donor_path, atomic_path)]
    assert all(images), "PNG rendering requires matplotlib. SVG files were written successfully."
    return {"files": [str(path) for path in (donor_path, donor_path.with_suffix(".png"), atomic_path, atomic_path.with_suffix(".png"))]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("inputs.json"))
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("generated"))
    arguments = parser.parse_args()
    print(json.dumps(run(arguments.input, arguments.out), indent=2))
