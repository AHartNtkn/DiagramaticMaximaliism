#!/usr/bin/env python3
"""Render the family-independent refinement scene grammar as portable SVG and HTML.

The renderer reads only scene fields (title, plots, equations, views and
interaction). It does not inspect kind, certificates, answer labels or traces.
Coordinates are exact rational ranks. Pixel distances never assert magnitude.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from hashlib import sha256
from html import escape
import json
import sys
from pathlib import Path
import textwrap

if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)


SVG_STYLE = """
text { font-family: system-ui, -apple-system, 'Segoe UI', sans-serif; fill: #17324d; }
.title { font-size: 28px; font-weight: 700; }
.section-title { font-size: 21px; font-weight: 650; }
.body { font-size: 14px; }
.small { font-size: 12px; fill: #4b6278; }
.mono { font-family: ui-monospace, 'DejaVu Sans Mono', monospace; font-size: 13px; }
.tick { font-family: ui-monospace, 'DejaVu Sans Mono', monospace; font-size: 13px; }
.grid-line { stroke: #dbe3eb; stroke-width: 1; }
.zero-line { stroke: #294a68; stroke-width: 2.5; }
.mark-circle { fill: #0b796e; stroke: white; stroke-width: 2.5; }
.group-box { fill: #f5f8fb; stroke: #d4dfe9; stroke-width: 1.2; }
.node-box { fill: white; stroke: #9dafc1; stroke-width: 1.4; }
.node { outline: none; }
.node-label { font-size: 15px; font-weight: 600; }
.node-meta { font-size: 11px; fill: #53697e; }
.static-edge { fill: none; stroke: #91a3b7; stroke-width: 1.5; }
.node.selected .node-box,.node.projected .node-box { stroke:#2868b2; stroke-width:3; fill:#eaf3ff; }
.node.preview .node-box { stroke:#087e72; stroke-width:3; stroke-dasharray:7 4; fill:#e9f7f2; }
.node.ambiguous .node-box { stroke:#ba6500; stroke-width:3; }
.node.outcome .node-box { fill:#fff6e9; }
.node.disabled-node .node-box { stroke-dasharray:4 3; }
.disabled-glyph { fill:#fff2ee; stroke:#b94327; stroke-width:2; }
.disabled-cross { stroke:#b94327; stroke-width:2; }
.static-edge.active { stroke:#087e72; stroke-width:3; }
.static-edge.outcome-edge { stroke:#ba6500; stroke-width:3; }
"""

PAGE_STYLE = """
:root { color-scheme: light; --ink:#17324d; --muted:#52687d; --blue:#2868b2; --teal:#087e72; --amber:#ba6500; }
* { box-sizing:border-box; }
body { margin:0; background:#edf2f7; color:var(--ink); font:15px/1.55 system-ui,-apple-system,'Segoe UI',sans-serif; }
main { max-width:1320px; margin:auto; padding:32px 28px 64px; }
h1 { font-size:30px; line-height:1.25; margin:0 0 12px; overflow-wrap:anywhere; }
h2 { font-size:21px; margin:0 0 12px; }
h3 { font-size:16px; margin:0 0 8px; }
p { margin:8px 0; }
.eyebrow { color:var(--teal); font:700 11px/1.4 system-ui,sans-serif; letter-spacing:.15em; margin-bottom:9px; }
.intro { max-width:1000px; color:var(--muted); margin-bottom:22px; }
.card { background:white; border:1px solid #d6e0ea; border-radius:14px; padding:22px; margin:20px 0; box-shadow:0 3px 14px #15304b05; }
.scroll { overflow:auto; max-width:100%; }
.plot-svg { display:block; }
.controls { display:flex; flex-wrap:wrap; align-items:end; gap:12px; padding:14px; background:#f4f8fc; border:1px solid #d8e3ed; border-radius:9px; }
label { display:grid; gap:4px; font-size:12px; font-weight:650; }
select,button { font:inherit; border:1px solid #a9bccc; border-radius:6px; background:white; color:var(--ink); padding:8px 12px; }
button { cursor:pointer; }
button:hover { border-color:var(--teal); background:#ecf8f5; }
button:focus-visible,select:focus-visible,summary:focus-visible { outline:3px solid #74a9e4; outline-offset:3px; }
button:disabled { cursor:not-allowed; opacity:.5; background:#f0f2f4; }
.primary { background:var(--teal); color:white; border-color:var(--teal); font-weight:600; }
.primary:hover { background:#066c62; color:white; }
.status { padding:12px 4px 6px; min-height:48px; overflow-wrap:anywhere; }
.status strong { color:var(--teal); }
.view-grid { display:grid; grid-template-columns:repeat(2,minmax(470px,1fr)); gap:16px; align-items:start; }
.pane { border:1px solid #d4dfe9; border-radius:10px; background:white; padding:12px; }
.pane svg { display:block; width:100%; height:auto; }
.node[role=button] { cursor:pointer; }
.node[role=button]:hover .node-box,.node[role=button]:focus .node-box { stroke:#2868b2; stroke-width:3; }
.node.selected .node-box { stroke:#2868b2; stroke-width:3.5; fill:#eaf3ff; }
.node.projected .node-box { stroke:#2868b2; stroke-width:3; fill:#eaf3ff; }
.node.preview .node-box { stroke:#087e72; stroke-width:3; stroke-dasharray:7 4; fill:#e9f7f2; }
.node.ambiguous .node-box { stroke:#ba6500; stroke-width:3; }
.node.outcome .node-box { fill:#fff6e9; }
.node.witness .node-box { stroke:#7b4bb2; stroke-width:4; }
.operation-path { fill:none; stroke:#8fa7bd; stroke-width:1.8; opacity:.42; pointer-events:none; }
.operation-path.active { stroke:#087e72; stroke-width:3.5; opacity:1; }
.outcome-path { fill:none; stroke:#ba6500; stroke-width:3; cursor:pointer; opacity:.9; pointer-events:stroke; }
.outcome-path:hover,.outcome-path:focus { stroke:#7b4bb2; stroke-width:5; outline:none; }
.outcome-hit { fill:none; stroke:transparent; stroke-width:18; cursor:pointer; pointer-events:stroke; }
.edge-number { fill:white; stroke:#ba6500; stroke-width:1.5; pointer-events:none; }
.edge-number-text { font:700 11px system-ui,sans-serif; fill:#985300; text-anchor:middle; pointer-events:none; }
.outcome-buttons { display:flex; flex-wrap:wrap; gap:9px; margin:12px 0; }
.outcome-buttons button { border-color:#d4a86c; background:#fff8ef; text-align:left; }
.outcome-buttons button.active { border-color:#7b4bb2; background:#f5edff; }
.legend { display:flex; flex-wrap:wrap; gap:16px; font-size:12px; color:var(--muted); margin:10px 0; }
.key { display:inline-block; width:12px; height:12px; border:3px solid; border-radius:3px; vertical-align:-2px; margin-right:5px; }
.key.blue { border-color:#2868b2; }.key.green { border-color:#087e72; border-style:dashed; }.key.orange { border-color:#ba6500; }.key.purple { border-color:#7b4bb2; }
.pulse .node-box { animation:pulse 1s ease-out 2; }
@keyframes pulse { 0%,100% { filter:none; } 45% { filter:drop-shadow(0 0 6px #0c9b88); } }
@media(prefers-reduced-motion:reduce) { .pulse .node-box { animation:none; } }
details { margin:12px 0 0; border-top:1px solid #e4ebf1; padding-top:10px; }
summary { cursor:pointer; font-weight:600; }
ul { padding-left:24px; } li { margin:5px 0; overflow-wrap:anywhere; }
.equation { font:14px/1.7 ui-monospace,'DejaVu Sans Mono',monospace; white-space:pre-wrap; overflow-wrap:anywhere; padding:10px 12px; background:#f5f8fb; border-radius:6px; }
.empty { color:var(--muted); font-style:italic; }
noscript { display:block; background:#fff4dd; padding:12px; border-radius:7px; }
@media(max-width:700px) { main { padding:20px 12px 40px; } .card { padding:14px; } h1 { font-size:25px; } }
"""


def _e(value):
    return escape(str(value), quote=True)


def _id(prefix, *parts):
    raw = json.dumps(parts, ensure_ascii=True, separators=(",", ":"))
    return prefix + "-" + sha256(raw.encode()).hexdigest()[:16]


def _lines(value, width=90):
    result = []
    for paragraph in str(value).splitlines() or [""]:
        result.extend(textwrap.wrap(paragraph, width=max(8, width),
                                    replace_whitespace=False) or [""])
    return result


def _text(value, x, y, cls="body", width=None, line_height=20, anchor=None):
    rows = _lines(value, width) if width else [str(value)]
    attr = f' text-anchor="{anchor}"' if anchor else ""
    spans = "".join(f'<tspan x="{x}" dy="{0 if i == 0 else line_height}">{_e(row)}</tspan>'
                    for i, row in enumerate(rows))
    return f'<text x="{x}" y="{y}" class="{cls}"{attr}>{spans}</text>'


def _rational(value):
    return Fraction(str(value))


def _rstr(value):
    value = Fraction(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _ticks(plot):
    dimensions = len(plot["axes"])
    if dimensions not in (1, 2):
        raise ValueError("A plot needs one or two axes")
    supplied = plot.get("ticks", [[] for _ in range(dimensions)])
    if len(supplied) != dimensions:
        raise ValueError("There must be one tick list per axis")
    values = [{Fraction(0), *(_rational(x) for x in axis)} for axis in supplied]
    for mark in plot["marks"]:
        if len(mark["coords"]) != dimensions:
            raise ValueError("Mark coordinate dimension does not match axes")
        for i, coordinate in enumerate(mark["coords"]):
            values[i].add(_rational(coordinate))
    return [sorted(axis) for axis in values]


def _preview(members):
    short = [str(s) if len(str(s)) <= 26 else str(s)[:23] + "…" for s in members[:3]]
    suffix = f"; +{len(members)-3} more" if len(members) > 3 else ""
    return ", ".join(short) + suffix


def _member_labels(bundle):
    """Resolve a mark's atom ID to its displayed name when the views agree."""
    labels = {}
    for view in bundle.get("views", []):
        for node in view["nodes"]:
            key, label = node["id"], node["label"]
            if key in labels and labels[key] != label:
                labels[key] = key
            else:
                labels[key] = label
    return labels


def _plot_scene(plot, labels):
    ticks = _ticks(plot)
    dimension = len(ticks)
    title_rows = _lines(plot["title"], 90)
    intro_rows = _lines(plot.get("explanation", ""), 112)
    top = 52 + 26 * (len(title_rows) - 1) + 20 * len(intro_rows)
    body = [_text(plot["title"], 24, 34, "section-title", 90, 26),
            _text(plot.get("explanation", ""), 24, 62 + 26 * (len(title_rows) - 1), "body", 112)]
    if dimension == 1:
        # Vertical rail grows with the number of distinct rationals; no shrinking.
        label_width = max(80, max(len(_rstr(t)) for t in ticks[0]) * 8 + 16)
        rail_x = 44 + label_width
        width = max(1040, rail_x + 780)
        step = 82
        y_top = top + 58
        y_bottom = y_top + (len(ticks[0]) - 1) * step
        height = y_bottom + 92
        positions = {value: y_bottom - i * step for i, value in enumerate(ticks[0])}
        body += [_text(plot["axes"][0] + " · increasing upward", 24, top + 25, "body", 110),
                 f'<line x1="{rail_x}" y1="{y_top-15}" x2="{rail_x}" y2="{y_bottom+15}" class="zero-line"/>']
        for value in ticks[0]:
            y = positions[value]
            cls = "zero-line" if value == 0 else "grid-line"
            body.append(f'<g data-axis="0" data-tick-value="{_e(_rstr(value))}">'
                        f'<line x1="{rail_x-9}" y1="{y}" x2="{width-30}" y2="{y}" class="{cls}"/>'
                        + _text(_rstr(value), rail_x-16, y+5, "tick", anchor="end") + '</g>')
        for mark in plot["marks"]:
            x, y = rail_x, positions[_rational(mark["coords"][0])]
            members = [labels.get(key, key) for key in mark.get("members", [])]
            label = f'{mark["id"]} · {len(members)} member' + ("s" if len(members) != 1 else "")
            body.append(f'<g data-mark-id="{_e(mark["id"])}" data-x="{x}" data-y="{y}">'
                        f'<title>{_e(label + ": " + ", ".join(map(str, members)))}</title>'
                        f'<circle cx="{x}" cy="{y}" r="8" class="mark-circle"/>'
                        + _text(label, x+25, y-8, "body", 85)
                        + _text(_preview(members), x+25, y+14, "small", 100, 16) + '</g>')
        body.append(_text("Equal gaps encode rank. Only order, equality and incidence with the 0 tick carry evidence.",
                          24, height-25, "small", 120))
    else:
        max_x_label = max(len(_rstr(t)) for t in ticks[0])
        max_y_label = max(len(_rstr(t)) for t in ticks[1])
        x_step, y_step = max(154, max_x_label * 8 + 28), 100
        left = max(100, max_y_label * 8 + 28)
        x0, y0 = left, top + 38
        right = x0 + max(1, len(ticks[0])-1) * x_step
        bottom = y0 + max(1, len(ticks[1])-1) * y_step
        width, height = max(1040, right+220), bottom+125
        x_positions = {v: x0+i*x_step for i, v in enumerate(ticks[0])}
        y_positions = {v: bottom-i*y_step for i, v in enumerate(ticks[1])}
        zx, zy = x_positions[Fraction(0)], y_positions[Fraction(0)]
        body.append(f'<rect x="{zx}" y="{y0-18}" width="{right-zx+26}" height="{zy-y0+18}" fill="#edf8f2"/>')
        for i, axis in enumerate(ticks):
            for value in axis:
                cls = "zero-line" if value == 0 else "grid-line"
                if i == 0:
                    x = x_positions[value]
                    segment = f'<line x1="{x}" y1="{y0-18}" x2="{x}" y2="{bottom+18}" class="{cls}"/>'
                    label = _text(_rstr(value), x, bottom+43, "tick", anchor="middle")
                else:
                    y = y_positions[value]
                    segment = f'<line x1="{x0-18}" y1="{y}" x2="{right+26}" y2="{y}" class="{cls}"/>'
                    label = _text(_rstr(value), x0-25, y+5, "tick", anchor="end")
                body.append(f'<g data-axis="{i}" data-tick-value="{_e(_rstr(value))}">{segment}{label}</g>')
        body += [_text(plot["axes"][0] + " →", x0, bottom+77, "body", 90),
                 _text("↑ " + plot["axes"][1], 24, top+8, "body", 110)]
        for mark in plot["marks"]:
            x, y = x_positions[_rational(mark["coords"][0])], y_positions[_rational(mark["coords"][1])]
            members = [labels.get(key, key) for key in mark.get("members", [])]
            preview = _preview(members)
            title = f'{mark["id"]}; coordinates ({", ".join(map(str,mark["coords"]))}); {len(members)} members: ' + ", ".join(map(str,members))
            body.append(f'<g data-mark-id="{_e(mark["id"])}" data-x="{x}" data-y="{y}">'
                        f'<title>{_e(title)}</title><circle cx="{x}" cy="{y}" r="8" class="mark-circle"/>'
                        + _text(str(mark["id"]) + f" · n={len(members)}", x+13, y-13, "small", 23, 15)
                        + _text(preview, x+13, y+11, "small", 23, 15) + '</g>')
        body.append(_text("Right/up of 0: positive. On 0: zero. Equal gaps encode rank, not magnitude.",
                          24, height-15, "small", 120))
    return "".join(body), width, height


def _path(start, end, index=0):
    sx, sy, sw, sh = start
    tx, ty, tw, th = end
    if start == end:
        x, y = sx+sw/2, sy
        return f"M {x-17:g} {y:g} C {x-55:g} {y-42:g}, {x+55:g} {y-42:g}, {x+17:g} {y:g}"
    if abs(ty-sy) > 10:
        right = max(sx+sw, tx+tw) + 20 + 7*(index % 3)
        return f"M {sx+sw:g} {sy+sh/2:g} C {right:g} {sy+sh/2:g}, {right:g} {ty+th/2:g}, {tx+tw:g} {ty+th/2:g}"
    return f"M {sx+sw/2:g} {sy:g} C {sx+sw/2:g} {sy-42:g}, {tx+tw/2:g} {ty-42:g}, {tx+tw/2:g} {ty:g}"


def _view_scene(view, decoration=None):
    decoration = decoration or {}
    width = 560
    title_rows = _lines(view["title"], 44)
    y = 58 + max(0, len(title_rows)-1)*26
    body = [_text(view["title"], 16, 31, "section-title", 44, 26)]
    nodes = list(view.get("nodes", []))
    groups = list(view.get("groups", []))
    group_ids = {g["id"] for g in groups}
    if any(node.get("group") not in group_ids for node in nodes):
        raise ValueError("Every node must name a declared group")
    if len({node["id"] for node in nodes}) != len(nodes):
        raise ValueError("Node IDs must be unique within a view")
    positions = {}
    node_parts = []
    if not nodes and not groups:
        body.append(_text("No states", 30, y+30, "body"))
        y += 66
    for group in groups:
        members = [n for n in nodes if n.get("group") == group["id"]]
        group_rows = _lines(group.get("label", group["id"]), 64)
        group_y = y
        node_y = y + 26 + len(group_rows)*18 + 24
        group_nodes = []
        for row_start in range(0, len(members), 2):
            row = members[row_start:row_start+2]
            row_height = max(72, max(34+20*len(_lines(n["label"],19 if n["id"] in decoration.get("disabled",()) else 22))
                                     +14*min(2,len(_lines(n.get("meta",""),30))) for n in row))
            for column, node in enumerate(row):
                x, w = 30 + column*248, 220
                disabled = node["id"] in decoration.get("disabled", ())
                label_width = 19 if disabled else 22
                label_rows = _lines(node["label"], label_width)
                meta_rows = _lines(node.get("meta", ""), 30)[:2]
                positions[node["id"]] = (x,node_y,w,row_height)
                label_y = node_y+26
                meta_y = label_y + len(label_rows)*20+3
                classes = ["node"] + list(decoration.get("classes", {}).get(node["id"], []))
                if disabled:
                    classes.append("disabled-node")
                glyph = ""
                if disabled:
                    gx, gy = x+w-18, node_y+20
                    glyph = (f'<rect x="{gx-9}" y="{gy-9}" width="18" height="18" rx="4" class="disabled-glyph"/>'
                             f'<path d="M {gx-4} {gy-4} L {gx+4} {gy+4} M {gx-4} {gy+4} L {gx+4} {gy-4}" class="disabled-cross"/>')
                group_nodes.append(
                    f'<g class="{_e(" ".join(classes))}" id="{_id("node",view["id"],node["id"])}" '
                    f'data-node-id="{_e(node["id"])}" data-x="{x}" data-y="{node_y}" '
                    f'data-width="{w}" data-height="{row_height}" aria-label="{_e(node["label"])}" '
                    + ('data-outcome-kind="disabled"' if disabled else '') + '>'
                    f'<title>{_e(str(node["label"])+": "+str(node.get("meta","")))}</title>'
                    f'<rect class="node-box" x="{x}" y="{node_y}" width="{w}" height="{row_height}" rx="9"/>'
                    + _text(node["label"],x+12,label_y,"node-label",label_width,20)
                    + _text("\n".join(meta_rows),x+12,meta_y,"node-meta",30,14) + glyph + '</g>')
            node_y += row_height+54
        if not members:
            group_nodes.append(_text("No states", 30, node_y, "small"))
            node_y += 28
        group_height = node_y-group_y-24
        body.append(f'<rect class="group-box" x="14" y="{group_y}" width="532" height="{group_height}" rx="12"/>'
                    + _text(group.get("label",group["id"]),30,group_y+26,"body",64,18))
        node_parts.extend(group_nodes)
        y = group_y+group_height+22
    marker_id = _id("arrow",view["id"])
    body.append('<defs>'+''.join(
        f'<marker id="{marker_id+suffix}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{color}"/></marker>'
        for suffix,color in [("","#91a3b7"),("-active","#087e72"),("-outcome","#ba6500")])+'</defs>')
    for i, edge in enumerate(list(view.get("edges", [])) + list(decoration.get("edges", []))):
        if edge["from"] not in positions or edge["to"] not in positions:
            raise ValueError("Edge endpoint is not a node in its view")
        d = _path(positions[edge["from"]], positions[edge["to"]], i)
        edge_class = "static-edge " + edge.get("class", "")
        marker = marker_id + ("-outcome" if "outcome-edge" in edge_class else "-active" if "active" in edge_class else "")
        body.append(f'<path class="{_e(edge_class.strip())}" data-edge-id="{_e(edge["id"])}" data-from="{_e(edge["from"])}" '
                    f'data-to="{_e(edge["to"])}" d="{d}" marker-end="url(#{marker})"><title>{_e(edge.get("label",""))}</title></path>')
    body.append('<g class="dynamic-edges"></g>')
    body.extend(node_parts)
    body.append('<g class="dynamic-overlays"></g>')
    return "".join(body), width, max(150,y)


def _svg(body, width, height, attrs="", include_style=True):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" {attrs}>'
            + (f'<style>{SVG_STYLE}</style>' if include_style else "") + body + '</svg>')


def render_svg(bundle, *, evidence_only=False):
    """Return one standalone SVG, with scrolling-scale rank charts and views."""
    title_rows = _lines(bundle.get("title", "Generated construction"), 78)
    y = 60+32*(len(title_rows)-1)
    width = 1160
    pieces = [_text(bundle.get("title","Generated construction"),24,38,"title",78,32)]
    equations = bundle.get("equations", [])
    for equation in equations:
        rows = _lines(equation, 125)
        pieces.append(_text(equation,24,y+16,"mono",125,20))
        y += 20*len(rows)+10
    if equations:
        y += 16
    labels = _member_labels(bundle)
    views = [] if evidence_only else bundle.get("views", [])
    decorations = {}
    interaction = None if evidence_only else bundle.get("interaction")
    if interaction and interaction.get("operations"):
        op = interaction["operations"][0]
        source = interaction["initial_source"]
        target = interaction["initial_target"]
        preview = op["steps"].get(source)
        projected = interaction["projection"][source]
        preview_target = "bottom" if preview is None else interaction["projection"][preview]
        source_classes = {source:["selected"]}
        if preview is not None:
            source_classes.setdefault(preview, []).append("preview")
        target_classes = {projected:["projected"]}
        target_classes.setdefault(target, []).append("ambiguous")
        target_classes.setdefault(preview_target, []).append("preview")
        outcomes = op["outcomes"].get(target, [])
        for outcome in outcomes:
            target_classes.setdefault(outcome["node"], []).append("outcome")
        decorations[interaction["source_view"]] = {
            "classes":source_classes,
            "edges":[{"id":"step-"+str(start),"from":start,"to":end,"label":op["name"],
                      "class":"active" if start == source else ""}
                     for start,end in op["steps"].items() if end is not None]}
        decorations[interaction["target_view"]] = {
            "classes":target_classes,"disabled":["bottom"],
            "edges":[{"id":"outcome-"+str(i),"from":target,"to":outcome["node"],
                      "label":"witness "+str(labels.get(outcome["witness"], outcome["witness"])),"class":"outcome-edge"}
                     for i,outcome in enumerate(outcomes)]}
        caption = ("Initial operation: " + str(op["name"]) + ". Blue: selected source and image. "
                   "Green dashed: exact edit preview. Orange arrows: all outcomes for the selected related node. "
                   "A crossed node is disabled; a self-loop is an unchanged target.")
        pieces.append(_text(caption,24,y+12,"small",146,18))
        y += 18*len(_lines(caption,146))+22
    for i in range(0,len(views),2):
        row_height = 0
        for column,view in enumerate(views[i:i+2]):
            content,vw,vh = _view_scene(view, decorations.get(view["id"]))
            pieces.append(f'<g data-view-id="{_e(view["id"])}" transform="translate({column*580+10},{y})">{content}</g>')
            row_height=max(row_height,vh)
        y += row_height+24
    for plot in bundle.get("plots", []):
        content,pw,ph = _plot_scene(plot, labels)
        pieces.append(f'<g data-plot-id="{_e(plot["id"])}" transform="translate(0,{y})">{content}</g>')
        width=max(width,pw)
        y+=ph+30
    background=f'<rect width="{width}" height="{max(120,y+8)}" fill="white"/>'
    return _svg(background+"".join(pieces),width,max(120,y+8),f'aria-label="{_e(bundle.get("title","Generated construction"))}"')


def _view_html(view, decoration=None):
    body,width,height=_view_scene(view, decoration)
    return '<section class="pane">'+_svg(body,width,height,f'data-view-id="{_e(view["id"])}" aria-label="{_e(view["title"])}"')+'</section>'


def render_html(bundle):
    """Return a self-contained local HTML viewer; no network or libraries needed."""
    parts=['<!doctype html><html lang="en"><head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           f'<title>{_e(bundle.get("title","Generated construction"))}</title>',
           f'<style>{PAGE_STYLE}</style></head><body><main>',
           '<div class="eyebrow">REFINEMENT DIAGRAM</div>',
           f'<h1>{_e(bundle.get("title","Generated construction"))}</h1>',
           '<p class="intro">Exact labels identify the mathematical values. Rank charts preserve order and equality; equal visual gaps do not assert equal numerical differences. Hover over a mark or inspect its full member list below.</p>']
    labels = _member_labels(bundle)
    views=list(bundle.get("views",[]))
    interaction=bundle.get("interaction")
    if interaction:
        by_id={view["id"]:view for view in views}
        required=[interaction["source_view"],interaction["target_view"]]
        if len(set(required))!=2 or any(key not in by_id for key in required):
            raise ValueError("Interaction requires two distinct declared views")
        parts += ['<section class="card" id="interactive-view"><h2>Inspect an object and preview an edit</h2>',
                  '<p>Choose a source node to inspect its exact step. Choose a related node to draw every possible outcome. Select an outcome arrow or button to reveal a source witness.</p>',
                  '<div class="controls"><label>Named operation<select id="operation-select" aria-label="Named operation"></select></label>',
                  '<button class="primary" id="apply-edit" type="button">Apply edit</button>',
                  '<button id="reset-view" type="button">Reset selection</button></div>',
                  '<div class="status" id="step-status" role="status" aria-live="polite"></div>',
                  '<div class="legend"><span><i class="key blue"></i>Selected source and its image</span><span><i class="key green"></i>Exact edit preview</span><span><i class="key orange"></i>Related-view possibilities</span><span><i class="key purple"></i>Revealed witness</span></div>',
                  '<div class="scroll"><div class="view-grid">',
                  _view_html(by_id[required[0]]),_view_html(by_id[required[1]], {"disabled":["bottom"]}),
                  '</div></div><h3>Outcomes for the selected related node</h3>',
                  '<div id="outcome-status" aria-live="polite"></div><div class="outcome-buttons" id="outcome-buttons"></div>',
                  '<noscript>JavaScript is required for selection and edit controls. The exact scene labels and geometric plots below remain available.</noscript></section>']
        views=[v for v in views if v["id"] not in required]
    if views:
        parts.append('<section class="card"><h2>Object views</h2><div class="scroll"><div class="view-grid">')
        parts.extend(_view_html(view) for view in views)
        parts.append('</div></div></section>')
    if bundle.get("equations"):
        parts.append('<section class="card"><h2>Exact relations</h2>')
        parts.extend(f'<div class="equation">{_e(eq)}</div>' for eq in bundle["equations"])
        parts.append('</section>')
    for plot in bundle.get("plots",[]):
        content,width,height=_plot_scene(plot, labels)
        parts.append('<section class="card"><div class="scroll">'+_svg(content,width,height,f'class="plot-svg" data-plot-id="{_e(plot["id"])}" aria-label="{_e(plot["title"])}"')+'</div>')
        parts.append('<details><summary>Exact mark coordinates and all members</summary><ul>')
        for mark in plot["marks"]:
            members = [labels.get(key, key) for key in mark.get("members", [])]
            parts.append(f'<li><strong>{_e(mark["id"])}</strong> — coordinates ({_e(", ".join(map(str,mark["coords"])))}) — '
                         f'{len(members)} {"member" if len(members) == 1 else "members"}: {_e(", ".join(map(str,members)))}</li>')
        parts.append('</ul></details></section>')
    payload=json.dumps(bundle,ensure_ascii=True,separators=(",",":"))
    # HTML parsing ends script elements before JavaScript/JSON parsing. Escape <.
    payload=payload.replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    script=Path(__file__).with_name("viewer.js").read_text(encoding="utf-8")
    if "</script" in script.lower():
        raise ValueError("Viewer source cannot contain an HTML script end tag")
    parts += ['</main>',f'<script id="bundle-data" type="application/json">{payload}</script>',f'<script>{script}</script>','</body></html>']
    return "".join(parts)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle",type=Path,help="JSON scene bundle")
    parser.add_argument("output",type=Path,help="Output .html or .svg")
    args=parser.parse_args()
    bundle=json.loads(args.bundle.read_text(encoding="utf-8"))
    if args.output.suffix.lower() not in (".html",".svg"):
        parser.error("Output extension must be .html or .svg")
    result=render_svg(bundle) if args.output.suffix.lower()==".svg" else render_html(bundle)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(result,encoding="utf-8")


if __name__=="__main__":
    main()
