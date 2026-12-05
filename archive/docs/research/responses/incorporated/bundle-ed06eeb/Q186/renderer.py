#!/usr/bin/env python3
"""Render Q186's derived conventions without a native multiplication table.

Usage: python renderer.py figure-input.json --out figures

The input supplies only one diagram per native value, Boolean truth functions,
and named demonstrations.  Transport products are calculated by following the
right diagram and then the left diagram.  The renderer does not know the group
or monoid names and never dispatches on an example's identity.

SVG and HTML generation use the Python standard library.  PNG generation uses
Pillow if it is installed.  Geometry, endpoint composition, and all demonstration
checks still run if Pillow is absent.
"""

from __future__ import annotations

import argparse
import html
import json
import math
from pathlib import Path
import textwrap

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = ImageDraw = ImageFont = None


GRID = 4
ROW_GAP = 80
INK = 4
CASING = 16
PORT_RADIUS = 10
BLACK = "#16212c"
GRAY = "#526270"
PALE = "#e8edf1"
LIGHT = "#f5f7f9"
WHITE = "#ffffff"
ACCENT = "#b25300"


def esc(value):
    return html.escape(str(value), quote=True)


def compose(left, right):
    """Ordinary function composition, with the right map traversed first."""
    if len(left) != len(right):
        raise ValueError("Maps have different numbers of registered ports")
    return [left[j] for j in right]


def scalar_product(truth, left, right):
    if len(truth) != 4 or any(x not in (0, 1) for x in truth):
        raise ValueError("Expected a two-input Boolean truth function")
    if len(left) != len(right):
        raise ValueError("Bit strings have different lengths")
    return [truth[2 * a + b] for a, b in zip(left, right)]


def rule_name(truth):
    names = {(0, 1, 1, 0): "XOR", (0, 0, 0, 1): "AND",
             (0, 1, 1, 1): "OR", (1, 0, 0, 1): "XNOR"}
    return names.get(tuple(truth), "F")


def lookup_result(case, value):
    if case["mode"] == "hybrid":
        matches = [e for e in case["elements"]
                   if e["map"] == value["map"] and e["bits"] == value["bits"]]
        if len(matches) != 1:
            raise ValueError(f"The joint diagrams are not faithful/closed: {value}")
        return matches[0]
    field = "map" if case["mode"] == "transport" else "bits"
    matches = [e for e in case["elements"] if e[field] == value]
    if len(matches) != 1:
        raise ValueError(f"The derived diagrams are not faithful/closed: {value}")
    return matches[0]


def layer_width(n):
    return max(260, 164 + 48 * (n - 1))


def route_points(source, target, n, x, y):
    """Two straight segments, with distinct departure positions for crossings.

    Every waypoint lies on the four-pixel grid.  A wire that keeps its row is
    reduced to one segment.  The rule is independent of the native example.
    """
    w = layer_width(n)
    start = (x, y + ROW_GAP * source)
    finish = (x + w, y + ROW_GAP * target)
    if source == target:
        return [start, finish]
    return [start, (x + 40 + 48 * source, start[1]), finish]


def path_length(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


def proper_intersection(a, b, c, d):
    vx, vy = b[0] - a[0], b[1] - a[1]
    ux, uy = d[0] - c[0], d[1] - c[1]
    denominator = vx * uy - vy * ux
    if abs(denominator) < 1e-10:
        return None
    qx, qy = c[0] - a[0], c[1] - a[1]
    t = (qx * uy - qy * ux) / denominator
    s = (qx * vy - qy * vx) / denominator
    # Common endpoints are connections, not crossings.  The particular input
    # drawings are separately checked for near-intersection clearance.
    if 1e-9 < t < 1 - 1e-9 and 1e-9 < s < 1 - 1e-9:
        return (a[0] + t * vx, a[1] + t * vy)
    return None


def layer_geometry(mapping):
    n = len(mapping)
    if sorted(set(mapping)) != sorted(set(int(v) for v in mapping)):
        raise ValueError("Port targets must be integers")
    if any(v < 0 or v >= n for v in mapping):
        raise ValueError("Port target outside the registered set")
    routes = [route_points(i, j, n, 0, 0) for i, j in enumerate(mapping)]
    crossings = []
    for i in range(n):
        for j in range(i + 1, n):
            for a, b in zip(routes[i], routes[i][1:]):
                for c, d in zip(routes[j], routes[j][1:]):
                    point = proper_intersection(a, b, c, d)
                    if point is not None:
                        crossings.append({"wires": [i, j], "point": point})
    crossing_distances = [math.dist(a["point"], b["point"])
                          for i, a in enumerate(crossings)
                          for b in crossings[i + 1:]]
    vertex_distances = [math.dist(a["point"], p) for a in crossings
                        for route in routes for p in route]
    minimum_crossing = min(crossing_distances, default=None)
    minimum_vertex = min(vertex_distances, default=None)
    if minimum_crossing is not None and minimum_crossing < CASING + GRID:
        raise ValueError("Crossings are too close for the stated finite clearance")
    if minimum_vertex is not None and minimum_vertex < CASING + GRID:
        raise ValueError("A crossing is too close to a route vertex")
    return {
        "ports": n,
        "width_px": layer_width(n),
        "height_between_outer_ports_px": ROW_GAP * (n - 1),
        "routes": [{"source": i, "target": j,
                    "points": routes[i], "segments": len(routes[i]) - 1,
                    "length_px": path_length(routes[i])}
                   for i, j in enumerate(mapping)],
        "edge_count": n,
        "straight_segment_count": sum(len(p) - 1 for p in routes),
        "centerline_length_px": sum(path_length(p) for p in routes),
        "crossing_count": len(crossings),
        "crossings": crossings,
        "minimum_crossing_separation_px": minimum_crossing,
        "minimum_crossing_to_vertex_px": minimum_vertex,
        "indegrees": [mapping.count(i) for i in range(n)],
    }


class Canvas:
    """The same exact primitives produce the SVG and its PNG preview."""

    def __init__(self, width, height):
        self.width = int(width)
        self.height = int(height)
        self.parts = [f'<svg xmlns="http://www.w3.org/2000/svg" '
                      f'width="{self.width}" height="{self.height}" '
                      f'viewBox="0 0 {self.width} {self.height}" '
                      f'role="img">', '<rect width="100%" height="100%" fill="white"/>']
        if Image is not None:
            self.raster = Image.new("RGB", (self.width, self.height), WHITE)
            self.draw = ImageDraw.Draw(self.raster)
        else:
            self.raster = self.draw = None

    def polyline(self, points, color=BLACK, width=INK):
        coords = " ".join(f"{x:.4f},{y:.4f}" for x, y in points)
        self.parts.append(f'<polyline points="{coords}" fill="none" '
                          f'stroke="{color}" stroke-width="{width}" '
                          'stroke-linecap="round" stroke-linejoin="round"/>')
        if self.draw is not None:
            self.draw.line(points, fill=color, width=width, joint="curve")
            r = width / 2
            for x, y in points:
                self.draw.ellipse((x-r, y-r, x+r, y+r), fill=color)

    def polygon(self, points, color=BLACK):
        coords = " ".join(f"{x:.4f},{y:.4f}" for x, y in points)
        self.parts.append(f'<polygon points="{coords}" fill="{color}"/>')
        if self.draw is not None:
            self.draw.polygon(points, fill=color)

    def circle(self, x, y, radius, fill=WHITE, stroke=BLACK, width=2):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="{radius}" '
                          f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')
        if self.draw is not None:
            self.draw.ellipse((x-radius, y-radius, x+radius, y+radius),
                              fill=fill, outline=stroke, width=width)

    def rect(self, x, y, width, height, fill=LIGHT, stroke=None, radius=8):
        stroke_attr = f' stroke="{stroke}"' if stroke is not None else ""
        self.parts.append(f'<rect x="{x}" y="{y}" width="{width}" '
                          f'height="{height}" rx="{radius}" fill="{fill}"{stroke_attr}/>')
        if self.draw is not None:
            self.draw.rounded_rectangle((x, y, x+width, y+height), radius,
                                        fill=fill, outline=stroke)

    def text(self, x, y, value, size=16, color=BLACK, anchor="start", bold=False):
        weight = "bold" if bold else "normal"
        self.parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
                          f'dominant-baseline="middle" font-family="DejaVu Sans, sans-serif" '
                          f'font-size="{size}" font-weight="{weight}" fill="{color}">'
                          f'{esc(value)}</text>')
        if self.draw is not None:
            filename = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
            try:
                font = ImageFont.truetype(filename, size)
            except OSError:
                font = ImageFont.load_default()
            pil_anchor = {"start": "lm", "middle": "mm", "end": "rm"}[anchor]
            self.draw.text((x, y), str(value), font=font, fill=color, anchor=pil_anchor)

    def save(self, base):
        base = Path(base)
        base.with_suffix(".svg").write_text("\n".join(self.parts + ["</svg>"]), encoding="utf-8")
        if self.raster is not None:
            self.raster.save(base.with_suffix(".png"))


def arrow(canvas, points, color=BLACK):
    before, endpoint = points[-2], points[-1]
    dx, dy = endpoint[0] - before[0], endpoint[1] - before[1]
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    tip = (endpoint[0] - 15 * ux, endpoint[1] - 15 * uy)
    base = (tip[0] - 11 * ux, tip[1] - 11 * uy)
    canvas.polygon([tip, (base[0] + 5 * px, base[1] + 5 * py),
                    (base[0] - 5 * px, base[1] - 5 * py)], color)


def draw_layer(canvas, mapping, x, y):
    # A wide white under-stroke makes every crossing an explicit underpass.
    # Only numbered ports are junctions; every source has one outgoing route.
    for source, target in enumerate(mapping):
        points = route_points(source, target, len(mapping), x, y)
        canvas.polyline(points, WHITE, CASING)
        canvas.polyline(points)
        arrow(canvas, points)


def bit_string(bits):
    return "".join(map(str, bits))


def wrap_lines(value, width):
    return textwrap.wrap(value, width=width, break_long_words=False,
                         break_on_hyphens=False) or [""]


def demo_transport(case, demo):
    by_id = {e["id"]: e for e in case["elements"]}
    left, right = by_id[demo["left"]], by_id[demo["right"]]
    product = compose(left["map"], right["map"])
    hybrid = case["mode"] == "hybrid"
    result_bits = scalar_product(case["truth"], left["bits"], right["bits"]) if hybrid else None
    result = lookup_result(case, {"map": product, "bits": result_bits} if hybrid else product)
    if demo.get("expected", result["id"]) != result["id"]:
        raise AssertionError("Derived endpoint composition disagrees with the named demonstration")
    n, w = len(case["ports"]), layer_width(len(case["ports"]))
    width = max(820, 2 * w + 340)
    graph_y = 176
    last_y = graph_y + ROW_GAP * (n - 1)
    band_y = last_y + 44
    height = band_y + (232 if hybrid else 184)
    canvas = Canvas(width, height)
    canvas.text(32, 28, case["title"], 23, bold=True)
    for i, line in enumerate(wrap_lines(case.get("obstruction", ""), int((width-64)/8))[:2]):
        canvas.text(32, 58 + 21*i, line, 14, GRAY)
    canvas.text(32, 111, f'{left["label"]} · {right["label"]} = {result["label"]}', 23, bold=True)
    x0 = 64
    canvas.text(x0 + w/2, 145, f'First: {right["label"]}', 17, anchor="middle", bold=True)
    canvas.text(x0 + 3*w/2, 145, f'Then: {left["label"]}', 17, anchor="middle", bold=True)
    draw_layer(canvas, right["map"], x0, graph_y)
    draw_layer(canvas, left["map"], x0+w, graph_y)
    for column in range(3):
        for i, label in enumerate(case["ports"]):
            x, y = x0 + column*w, graph_y + i*ROW_GAP
            canvas.circle(x, y, PORT_RADIUS, WHITE, BLACK, 3)
            canvas.text(x, y, label, 11, anchor="middle", bold=True)
    result_x = x0 + 2*w + 36
    canvas.text(result_x, graph_y, "Read each path", 15, bold=True)
    paths = []
    for i in range(n):
        middle = right["map"][i]
        end = left["map"][middle]
        words = [case["ports"][j] for j in (i, middle, end)]
        canvas.text(result_x, graph_y+29+i*24, " → ".join(words), 15)
        paths.append([i, middle, end])
    canvas.text(32, last_y+27, "Numbered ports join routes. A gap at a crossing is an underpass.", 14, GRAY)
    baseline_truth = case.get("baseline_truth", case.get("truth"))
    left_baseline = left.get("baseline", left.get("bits"))
    right_baseline = right.get("baseline", right.get("bits"))
    baseline = scalar_product(baseline_truth, left_baseline, right_baseline)
    same = [e["label"] for e in case["elements"] if e.get("baseline", e.get("bits")) == baseline]
    canvas.rect(24, band_y, width-48, 166 if hybrid else 118)
    if hybrid:
        canvas.text(40, band_y+21, "Retain the original binary site and read it jointly with the routes", 16, bold=True)
        for group, (title, values) in enumerate([
                ("Left", left["bits"]), ("Right", right["bits"]), ("Result", result_bits)]):
            center = 100 + group*180
            canvas.text(center, band_y+50, title, 14, anchor="middle", bold=True)
            for j, bit in enumerate(values):
                x = center + 44*(j-(len(values)-1)/2)
                canvas.circle(x, band_y+81, 18, BLACK if bit else WHITE, BLACK, 3)
                canvas.text(x, band_y+81, bit, 16, WHITE if bit else BLACK, anchor="middle", bold=True)
        canvas.text(190, band_y+81, rule_name(case["truth"]), 16, anchor="middle")
        canvas.text(370, band_y+81, "=", 20, anchor="middle")
        canvas.text(564, band_y+61, "Joint native answer", 14, bold=True)
        canvas.text(564, band_y+87, result["label"], 22, bold=True)
        canvas.text(40, band_y+120, "The binary result alone is identical for: " + ", ".join(same), 14)
        canvas.text(40, band_y+145, "The endpoint list and retained bit distinguish the full native value.", 13, GRAY)
    else:
        canvas.text(40, band_y+21, "Original independent strip", 16, bold=True)
        formula = (f'{bit_string(left_baseline)} {rule_name(baseline_truth)} '
                   f'{bit_string(right_baseline)} = {bit_string(baseline)}')
        canvas.text(40, band_y+49, formula, 18)
        canvas.text(40, band_y+78, "That result is identical for: " + ", ".join(same), 15)
        for i, line in enumerate(wrap_lines(demo.get("caption", ""), int((width-80)/7.5))[:1]):
            canvas.text(40, band_y+100+18*i, line, 13, GRAY)
    canvas.text(32, height-31,
                f'Grid: {GRID}px; row separation: {ROW_GAP}px; ink: {INK}px; crossing casing: {CASING}px.',
                12, GRAY)
    footer = ("Read route endpoints and the retained strip jointly. No multiplication table is stored."
              if hybrid else "The displayed answer is computed from route endpoints; no multiplication table is stored.")
    canvas.text(32, height-13, footer, 12, GRAY)
    lg, rg = layer_geometry(left["map"]), layer_geometry(right["map"])
    read_lengths = [rg["routes"][i]["length_px"] + lg["routes"][right["map"][i]]["length_px"]
                    for i in range(n)]
    metrics = {
        "left": left["id"], "right": right["id"], "result": result["id"],
        "computed_map": product, "paths": paths,
        "registered_ports_in_product_figure": 3*n,
        "route_links_in_product_figure": 2*n,
        "straight_segments_in_product_figure": lg["straight_segment_count"] + rg["straight_segment_count"],
        "crossings_in_product_figure": lg["crossing_count"] + rg["crossing_count"],
        "centerline_ink_length_px": lg["centerline_length_px"] + rg["centerline_length_px"],
        "individual_trace_lengths_px": read_lengths,
        "all_paths_trace_length_px": sum(read_lengths),
        "all_paths_grid_steps": sum(math.ceil(length / GRID) for length in read_lengths),
        "baseline_result": baseline, "baseline_indistinguishable_labels": same,
        "canvas_width_px": width, "canvas_height_px": height,
    }
    if hybrid:
        metrics.update({"computed_bits": result_bits,
                        "retained_binary_sites_per_value": len(result_bits),
                        "retained_binary_marks_in_product_figure": 3*len(result_bits),
                        "retained_Boolean_evaluations": len(result_bits)})
    return canvas, metrics


def demo_scalar(case, demo):
    by_id = {e["id"]: e for e in case["elements"]}
    left, right = by_id[demo["left"]], by_id[demo["right"]]
    bits = scalar_product(case["truth"], left["bits"], right["bits"])
    result = lookup_result(case, bits)
    if demo.get("expected", result["id"]) != result["id"]:
        raise AssertionError("Scalar calculation disagrees with the named demonstration")
    n = len(bits)
    width = max(820, 320 + n*112)
    canvas = Canvas(width, 478)
    canvas.text(32, 28, case["title"], 23, bold=True)
    for i, line in enumerate(wrap_lines(case.get("obstruction", ""), int((width-64)/8))[:2]):
        canvas.text(32, 61+21*i, line, 14, GRAY)
    name = rule_name(case["truth"])
    canvas.text(32, 112, f'{left["label"]} · {right["label"]} = {result["label"]}', 23, bold=True)
    x0 = 300
    for i, label in enumerate(case["ports"]):
        canvas.text(x0+i*112, 151, f'Site {label}', 15, anchor="middle", bold=True)
        canvas.polyline([(x0+i*112, 171), (x0+i*112, 348)], PALE, 2)
    for row, (prefix, element, row_bits) in enumerate([
            ("Left operand", left, left["bits"]),
            ("Right operand", right, right["bits"]),
            ("Result", result, bits)]):
        y = 196 + row*70
        canvas.text(48, y, f'{prefix}: {element["label"]}', 17, bold=(row==2))
        for i, bit in enumerate(row_bits):
            canvas.circle(x0+i*112, y, 20, BLACK if bit else WHITE, BLACK, 3)
            canvas.text(x0+i*112, y, bit, 17, WHITE if bit else BLACK,
                        anchor="middle", bold=True)
    canvas.rect(24, 385, width-48, 61)
    for i, (a, b, c) in enumerate(zip(left["bits"], right["bits"], bits)):
        canvas.text(x0+i*112, 408, f'{a} {name} {b} = {c}', 15, anchor="middle")
    canvas.text(40, 432, "Use the same Boolean operation at each registered site. No route moves between sites.", 13, GRAY)
    canvas.text(32, 463, "A filled mark denotes 1; an open mark denotes 0. Two sites distinguish all four native values.", 12, GRAY)
    return canvas, {
        "left": left["id"], "right": right["id"], "result": result["id"],
        "computed_bits": bits, "registered_sites_per_value": n,
        "visible_bit_marks": 3*n, "Boolean_evaluations": n,
        "canvas_width_px": width, "canvas_height_px": 478,
    }


HTML_TEMPLATE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Q186 · Read the derived diagrams</title>
<style>
:root{color-scheme:light;--ink:#16212c;--muted:#526270;--paper:#f5f7f9;--accent:#b25300}
*{box-sizing:border-box}body{margin:0;background:#fff;color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:1180px;margin:0 auto;padding:28px 24px 60px}h1{font-size:30px;line-height:1.2;margin:0 0 12px}
h2{font-size:23px;margin:0 0 8px}p{margin:10px 0}.intro{max-width:85ch;color:var(--muted)}
section{margin-top:32px;border:1px solid #ccd5dd;border-radius:10px;overflow:hidden}.head{padding:20px 22px;background:var(--paper)}
.controls{display:flex;gap:18px;align-items:end;flex-wrap:wrap;margin:18px 0 8px}label{display:flex;flex-direction:column;gap:5px;font-weight:600}
select,button{font:inherit;padding:7px 11px;border:1px solid #97a7b4;border-radius:5px;background:white;color:var(--ink)}
button{cursor:pointer}button[aria-pressed=true]{background:#ffecd9;border-color:var(--accent);color:#7b3500}
.panel{padding:18px 22px}.graph{overflow:auto}svg{max-width:100%;height:auto;min-width:620px;display:block}
.answer{font-size:21px;font-weight:700}.muted{color:var(--muted)}.traces{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
.baseline{background:var(--paper);padding:13px 16px;border-radius:6px;margin-top:12px}.legend{font-size:14px;color:var(--muted)}
.bitrows{display:grid;gap:13px;max-width:760px;margin:20px 0}.bitrow{display:flex;align-items:center;gap:24px}.rowlabel{width:190px}
.bit{width:44px;height:44px;border:3px solid var(--ink);border-radius:50%;display:inline-grid;place-items:center;font-weight:700}
.one{background:var(--ink);color:white}.path-eq{font-variant-numeric:tabular-nums}.verify{font-size:14px;padding-top:12px;color:var(--muted)}
details{margin-top:12px}summary{cursor:pointer}pre{white-space:pre-wrap;background:var(--paper);padding:16px;border-radius:6px}
@media(max-width:650px){main{padding:20px 12px}h1{font-size:26px}.panel,.head{padding:15px}.rowlabel{width:130px}.bitrow{gap:14px}}
</style></head><body><main>
<h1>Read the derived diagrams</h1>
<p class="intro">Choose two native values. For a route diagram, start at a numbered port,
follow the right operand, and then follow the left operand. The full list of endpoints identifies
the product. A gap at a crossing is an underpass; numbered ports are the only junctions.
A diagram with a retained strip must be read jointly with that strip. The last example
keeps only the original independent binary sites.</p>
<p class="intro">This page stores the derived diagram for each individual value. Products are computed
by endpoint composition or the displayed Boolean rule. It stores no native multiplication table.</p>
<div id="cases"></div><p id="verification" class="verify"></p>
<details><summary>Geometry and reading convention</summary><p>Port rows are 80 pixels apart.
Waypoints use a 4-pixel grid. Route strokes are 4 pixels wide; a 16-pixel white casing marks
crossing underpasses. Route lengths and crossing clearances are recorded in the accompanying
geometry-metrics.json. Highlighting a path is optional; it does not change its endpoints.</p></details>
</main><script type="application/json" id="data">__DATA__</script><script>
"use strict";
const data = JSON.parse(document.getElementById("data").textContent);
const eq = (a,b) => a.length===b.length && a.every((x,i)=>x===b[i]);
const compose = (left,right) => right.map(j=>left[j]);
const scalar = (truth,left,right) => left.map((a,i)=>truth[2*a+right[i]]);
const escapeHTML = s => String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const operationName = f => ({"0110":"XOR","0001":"AND","0111":"OR","1001":"XNOR"}[f.join("")] || "F");
const widthFor = n => Math.max(260,164+48*(n-1));
function points(i,j,n,x,y){const a=[x,y+80*i],z=[x+widthFor(n),y+80*j];return i===j?[a,z]:[a,[x+40+48*i,a[1]],z]}
function wire(ps,color="#16212c"){
 const coord=ps.map(p=>p.join(",")).join(" ");
 const a=ps[ps.length-2],b=ps[ps.length-1],l=Math.hypot(b[0]-a[0],b[1]-a[1]);
 const u=[(b[0]-a[0])/l,(b[1]-a[1])/l],v=[-u[1],u[0]],tip=[b[0]-15*u[0],b[1]-15*u[1]],base=[tip[0]-11*u[0],tip[1]-11*u[1]];
 const arrow=[tip,[base[0]+5*v[0],base[1]+5*v[1]],[base[0]-5*v[0],base[1]-5*v[1]]].map(p=>p.join(",")).join(" ");
 return `<polyline points="${coord}" fill="none" stroke="white" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/><polyline points="${coord}" fill="none" stroke="${color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><polygon points="${arrow}" fill="${color}"/>`;
}
function transportSVG(c,l,r,selected){
 const n=c.ports.length,w=widthFor(n),x0=34,y0=66,W=2*w+90,H=80*(n-1)+105;
 let s=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Two route diagrams composed by following the right operand first"><rect width="100%" height="100%" fill="white"/>`;
 s+=`<g font-family="system-ui,sans-serif" font-size="16" fill="#16212c" text-anchor="middle"><text x="${x0+w/2}" y="24">First: ${escapeHTML(r.label)}</text><text x="${x0+1.5*w}" y="24">Then: ${escapeHTML(l.label)}</text></g>`;
 [r.map,l.map].forEach((m,k)=>m.forEach((j,i)=>s+=wire(points(i,j,n,x0+k*w,y0))));
 if(selected!==null){const j=r.map[selected];s+=wire(points(selected,j,n,x0,y0),"#b25300");s+=wire(points(j,l.map[j],n,x0+w,y0),"#b25300")}
 for(let k=0;k<3;k++)for(let i=0;i<n;i++){
  const chosen=selected!==null && i===[selected,r.map[selected],l.map[r.map[selected]]][k];
  s+=`<circle cx="${x0+k*w}" cy="${y0+80*i}" r="10" fill="${chosen?"#ffecd9":"white"}" stroke="${chosen?"#b25300":"#16212c"}" stroke-width="3"/><text x="${x0+k*w}" y="${y0+80*i}" dominant-baseline="middle" text-anchor="middle" font-family="system-ui,sans-serif" font-size="11" font-weight="700">${escapeHTML(c.ports[i])}</text>`;
 }
 return s+"</svg>";
}
function resolve(c,value){const found=c.mode==="hybrid"?c.elements.filter(e=>eq(e.map,value.map)&&eq(e.bits,value.bits)):c.elements.filter(e=>eq(e[c.mode==="transport"?"map":"bits"],value));if(found.length!==1)throw Error("Diagrams fail faithfulness or closure");return found[0]}
function valueOf(c,e){return c.mode==="hybrid"?{map:e.map,bits:e.bits}:e[c.mode==="transport"?"map":"bits"]}
function operate(c,a,b){return c.mode==="hybrid"?{map:compose(a.map,b.map),bits:scalar(c.truth,a.bits,b.bits)}:c.mode==="transport"?compose(a,b):scalar(c.truth,a,b)}
function valueEqual(c,a,b){return c.mode==="hybrid"?eq(a.map,b.map)&&eq(a.bits,b.bits):eq(a,b)}
function bitRow(label,e,bits){return `<div class="bitrow"><span class="rowlabel">${escapeHTML(label)}: <b>${escapeHTML(e.label)}</b></span>${bits.map(x=>`<span class="bit ${x?"one":""}">${x}</span>`).join("")}</div>`}
function buildCase(c,index){
 const box=document.createElement("section");
 box.innerHTML=`<div class="head"><h2>${escapeHTML(c.title)}</h2><p class="muted">${escapeHTML(c.obstruction||"")}</p><div class="controls"><label>Left operand<select class="left"></select></label><label>Right operand<select class="right"></select></label></div></div><div class="panel"><div class="answer"></div><p class="muted order"></p><div class="graph"></div><div class="traces"></div><div class="baseline"></div></div>`;
 document.getElementById("cases").appendChild(box);
 const ls=box.querySelector(".left"),rs=box.querySelector(".right"),byId=Object.fromEntries(c.elements.map(e=>[e.id,e]));
 for(const e of c.elements){for(const select of [ls,rs]){const o=document.createElement("option");o.value=e.id;o.textContent=e.label;select.appendChild(o)}}
 ls.value=c.initial.left;rs.value=c.initial.right;let selected=null;
 const update=()=>{
  const l=byId[ls.value],r=byId[rs.value],value=operate(c,valueOf(c,l),valueOf(c,r)),z=resolve(c,value);
  box.querySelector(".answer").textContent=`${l.label} · ${r.label} = ${z.label}`;
  const graph=box.querySelector(".graph"),traces=box.querySelector(".traces"),baseline=box.querySelector(".baseline");traces.innerHTML="";
  if(c.mode!=="scalar"){
   box.querySelector(".order").textContent=`Follow ${r.label} first, then ${l.label}. Read the destination of every starting port.`;
   graph.innerHTML=transportSVG(c,l,r,selected)+(c.mode==="hybrid"?`<p><b>Retained binary strip — read jointly with the route endpoints</b></p><div class="bitrows">${bitRow("Left operand",l,l.bits)}${bitRow("Right operand",r,r.bits)}${bitRow("Result",z,value.bits)}</div>`:"");
   const clear=document.createElement("button");clear.textContent="No highlight";clear.setAttribute("aria-pressed",String(selected===null));clear.onclick=()=>{selected=null;update()};traces.appendChild(clear);
   for(let i=0;i<c.ports.length;i++){const j=r.map[i],k=l.map[j],button=document.createElement("button");button.className="path-eq";button.textContent=[i,j,k].map(t=>c.ports[t]).join(" → ");button.setAttribute("aria-pressed",String(selected===i));button.onclick=()=>{selected=i;update()};traces.appendChild(button)}
   const bt=c.baseline_truth||c.truth,lb=l.baseline||l.bits,rb=r.baseline||r.bits,b=scalar(bt,lb,rb),same=c.elements.filter(e=>eq(e.baseline||e.bits,b)).map(e=>e.label);
   baseline.innerHTML=`<b>${c.mode==="hybrid"?"Retained strip":"Original strip"}:</b> ${escapeHTML(lb.join(""))} ${operationName(bt)} ${escapeHTML(rb.join(""))} = ${b.join("")}<br><span class="muted">That bit result alone is identical for: ${escapeHTML(same.join(", "))}.</span>`;
  }else{
   box.querySelector(".order").textContent=`Apply ${operationName(c.truth)} independently at each registered site.`;
   graph.innerHTML=`<div class="bitrows">${bitRow("Left operand",l,l.bits)}${bitRow("Right operand",r,r.bits)}${bitRow("Result",z,value)}</div>`;
   baseline.innerHTML=`${l.bits.map((a,i)=>`${a} ${operationName(c.truth)} ${r.bits[i]} = ${value[i]}`).join("; &nbsp; ")}<br><span class="muted">Every native value already has a distinct strip. The original medium is retained.</span>`;
  }
 };
 ls.onchange=()=>{selected=null;update()};rs.onchange=()=>{selected=null;update()};update();
}
const checks=[];
for(const c of data.cases){let products=0,associative=0;const get=e=>valueOf(c,e),op=(a,b)=>operate(c,a,b);
 for(const a of c.elements)for(const b of c.elements){resolve(c,op(get(a),get(b)));products++;for(const d of c.elements){if(!valueEqual(c,op(op(get(a),get(b)),get(d)),op(get(a),op(get(b),get(d)))))throw Error("Nonassociative derived operation");associative++}}
 checks.push({id:c.id,products,associativityChecks:associative});}
data.cases.forEach(buildCase);
document.getElementById("verification").textContent=`Local verification: ${checks.reduce((n,c)=>n+c.products,0)} endpoint/bit products are closed; ${checks.reduce((n,c)=>n+c.associativityChecks,0)} three-factor checks pass. These checks use only the displayed single-value diagrams.`;
window.Q186={compose,scalar,resolve,valueOf,operate,valueEqual,checks,data};
</script></body></html>'''


def interactive_data(data):
    cases = []
    for case in data["cases"]:
        copied = {key: value for key, value in case.items() if key != "demos"}
        copied["initial"] = {key: case["demos"][0][key] for key in ("left", "right")}
        cases.append(copied)
    return {"cases": cases}


def render_all(data, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    metrics = {"grid_px": GRID, "row_separation_px": ROW_GAP, "ink_width_px": INK,
               "crossing_casing_px": CASING, "port_radius_px": PORT_RADIUS,
               "length_rule": "Sum Euclidean lengths of explicitly drawn straight segments.",
               "reading_rule": "Trace each starting port through both layers; common suffixes may be traversed more than once.",
               "cases": []}
    outputs = []
    for case in data["cases"]:
        case_metrics = {"id": case["id"], "mode": case["mode"], "demos": []}
        if case["mode"] in ("transport", "hybrid"):
            case_metrics["individual_elements"] = {
                e["id"]: layer_geometry(e["map"]) for e in case["elements"]}
        elif case["mode"] != "scalar":
            raise ValueError("Unknown derived physical convention")
        for number, demo in enumerate(case["demos"], 1):
            canvas, demo_metrics = (demo_transport(case, demo) if case["mode"] in ("transport", "hybrid")
                                     else demo_scalar(case, demo))
            base = output / f'{case["id"]}-demo-{number}'
            canvas.save(base)
            demo_metrics["svg"] = base.with_suffix(".svg").name
            if canvas.raster is not None:
                demo_metrics["png"] = base.with_suffix(".png").name
            case_metrics["demos"].append(demo_metrics)
            outputs.append(str(base.with_suffix(".svg")))
        metrics["cases"].append(case_metrics)
    (output / "geometry-metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    safe_data = json.dumps(interactive_data(data), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html_path = output / "q186-interactive.html"
    html_path.write_text(HTML_TEMPLATE.replace("__DATA__", safe_data), encoding="utf-8")
    outputs.append(str(html_path))
    return {"outputs": outputs, "case_count": len(metrics["cases"]),
            "demonstration_count": sum(len(c["demos"]) for c in metrics["cases"]),
            "png_previews": Image is not None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, default=Path("figures"))
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    print(json.dumps(render_all(data, args.out), indent=2))


if __name__ == "__main__":
    main()
