#!/usr/bin/env python3
"""Generic finite-map incidence and typed-calculation SVG geometry."""
from __future__ import annotations

from dataclasses import dataclass, field
from collections import Counter
from html import escape
import json
import math
import re


COLORS = {
    "ink": "#172d3a", "muted": "#526a7a", "line": "#cdd9e1",
    "paper": "#f1f6f9", "choice": "#bc5000", "focus": "#008e9c",
    "target": "#9d2342", "good": "#236548",
}


def key_text(value):
    """A reversible key spelling; native identities never depend on pixels."""
    if isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_.:/+-]+", value):
        return value
    text = json.dumps(value, ensure_ascii=True, separators=(",", ":"))
    return text.replace(" ", r"\u0020")


@dataclass
class SVG:
    width: int
    height: int
    title: str
    items: list = field(default_factory=list)
    labels: list = field(default_factory=list)
    counts: dict = field(default_factory=lambda: {
        "binary_sites": 0, "membership_dots": 0, "native_records": 0,
        "native_argument_references": 0, "scope_frames": 0,
        "focus_frames": 0, "selection_rings": 0, "target_headers": 0,
    })

    def text(self, x, y, value, size=17, fill=None, weight="normal",
             anchor="start", mono=False, attributes=""):
        value = str(value)
        self.labels.append(value)
        family = "DejaVu Sans Mono,monospace" if mono else "DejaVu Sans,sans-serif"
        self.items.append(
            f'<text x="{x:g}" y="{y:g}" font-family="{family}" '
            f'font-size="{size:g}" fill="{fill or COLORS["ink"]}" '
            f'font-weight="{weight}" text-anchor="{anchor}" {attributes}>'
            f'{escape(value)}</text>'
        )

    def rect(self, x, y, width, height, fill="white", stroke=None,
             stroke_width=1, radius=0, attributes=""):
        self.items.append(
            f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" '
            f'rx="{radius:g}" fill="{fill}" stroke="{stroke or "none"}" '
            f'stroke-width="{stroke_width:g}" {attributes}/>'
        )

    def line(self, x1, y1, x2, y2, stroke=None, width=1, attributes=""):
        self.items.append(
            f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" '
            f'stroke="{stroke or COLORS["line"]}" stroke-width="{width:g}" {attributes}/>'
        )

    def circle(self, x, y, radius, fill="none", stroke=None, width=1, attributes=""):
        self.items.append(
            f'<circle cx="{x:g}" cy="{y:g}" r="{radius:g}" fill="{fill}" '
            f'stroke="{stroke or "none"}" stroke-width="{width:g}" {attributes}/>'
        )

    def path(self, path, stroke=None, width=1.5, attributes=""):
        self.items.append(
            f'<path d="{path}" fill="none" stroke="{stroke or COLORS["muted"]}" '
            f'stroke-width="{width:g}" {attributes}/>'
        )

    def paragraph(self, x, y, lines, size=17, spacing=26, fill=None):
        for index, line in enumerate(lines):
            self.text(x, y + index * spacing, line, size=size, fill=fill)
        return y + len(lines) * spacing

    def heading(self, subtitle=""):
        self.text(34, 45, self.title, size=27, weight="bold")
        if subtitle:
            self.text(34, 78, subtitle, size=16, fill=COLORS["muted"])
        self.line(34, 98, self.width - 34, 98)

    def render(self):
        definitions = (
            '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" '
            'markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{COLORS["muted"]}"/>'
            '</marker></defs>'
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}" role="img">'
            f'<title>{escape(self.title)}</title>{definitions}'
            '<rect width="100%" height="100%" fill="white"/>'
            + "".join(self.items) + "</svg>"
        )

    def accounting(self):
        return {
            **self.counts,
            "printed_label_count": len(self.labels),
            "printed_label_characters": sum(map(len, self.labels)),
            "printed_labels": self.labels,
            "rendered_element_counts": dict(Counter(re.findall(r"<([a-zA-Z][a-zA-Z0-9]*)\b", self.render()))),
        }


def paint_incidence(svg, x, y, *, table_id, title, rows, columns, marks,
                    row_heading="input", column_heading="output",
                    cell_width=58, cell_height=40, selected_rows=(),
                    current_rows=(), target_columns=()):
    """Render one exact binary map/relation table, independent of native kind."""
    if len(marks) != len(rows) or any(len(row) != len(columns) for row in marks):
        raise ValueError("Incidence dimensions do not match the decoded keys")
    if any(type(bit) is not int or bit not in (0, 1) for row in marks for bit in row):
        raise ValueError("Incidence marks must be binary")
    row_labels = list(map(key_text, rows))
    column_labels = list(map(key_text, columns))
    left = max(90, 11 * max([len(s) for s in row_labels] + [len(row_heading)]) + 16)
    cell_width = max(cell_width, 10 * max([len(s) for s in column_labels] + [1]) + 16)
    grid_x, grid_y = x + left, y + 92
    svg.text(x, y + 22, title, size=21, weight="bold")
    svg.text(grid_x - 14, y + 57, row_heading, size=15, anchor="end", mono=True)
    svg.text(grid_x, y + 57, column_heading, size=15, mono=True)
    for column, label in enumerate(column_labels):
        cx = grid_x + (column + 0.5) * cell_width
        svg.text(cx, grid_y - 12, label, size=15, anchor="middle", mono=True)
        if column in target_columns:
            svg.line(cx - cell_width * 0.32, grid_y - 6,
                     cx + cell_width * 0.32, grid_y - 6,
                     stroke=COLORS["target"], width=3)
            svg.counts["target_headers"] += 1
    for row, label in enumerate(row_labels):
        cy = grid_y + (row + 0.5) * cell_height
        svg.text(grid_x - 14, cy + 5, label, size=15, anchor="end", mono=True)
        for column, bit in enumerate(marks[row]):
            cx = grid_x + (column + 0.5) * cell_width
            attributes = (
                f'data-table-id="{escape(table_id, quote=True)}" '
                f'data-row="{row}" data-column="{column}" data-bit="{bit}"'
            )
            svg.items.append(f'<g class="incidence-site" {attributes}>')
            svg.rect(cx - cell_width / 2, cy - cell_height / 2,
                     cell_width, cell_height, stroke=COLORS["line"])
            if bit:
                svg.circle(cx, cy, 4.5, fill=COLORS["ink"])
                svg.counts["membership_dots"] += 1
            if row in current_rows and bit:
                svg.rect(cx - cell_width / 2 + 4, cy - cell_height / 2 + 4,
                         cell_width - 8, cell_height - 8, fill="none",
                         stroke=COLORS["focus"], stroke_width=2,
                         attributes='stroke-dasharray="3 2"')
                svg.counts["focus_frames"] += 1
            if row in selected_rows and bit:
                svg.circle(cx, cy, min(cell_width, cell_height) * 0.37,
                           stroke=COLORS["choice"], width=2.3)
                svg.counts["selection_rings"] += 1
            svg.items.append("</g>")
            svg.counts["binary_sites"] += 1
    return {
        "x": grid_x, "y": grid_y,
        "width": len(columns) * cell_width + left,
        "height": len(rows) * cell_height + 92,
        "cell_width": cell_width, "cell_height": cell_height,
        "rows": rows, "columns": columns, "marks": marks,
    }


def paint_calculation(svg, x, y, width, height, *, inputs, nodes, output,
                      assignment, node_values=None, scope=(), selected=None,
                      title="Native calculation"):
    """Draw native input identity and ordered argument references explicitly."""
    node_values = node_values or {}
    by_id = {node["id"]: node for node in nodes}
    input_ids = {record["id"] for record in inputs}
    depths, active = {}, set()

    def ref_depth(ref):
        return node_depth(ref["node"]) if "node" in ref else 0

    def node_depth(identifier):
        if identifier in depths:
            return depths[identifier]
        if identifier in active:
            raise ValueError("Native calculation is cyclic")
        active.add(identifier)
        node = by_id[identifier]
        depth = 1 + max([ref_depth(ref) for ref in node["arguments"]] + [0])
        active.remove(identifier)
        depths[identifier] = depth
        return depth

    for node in nodes:
        node_depth(node["id"])
    layers = {}
    for record in inputs:
        layers.setdefault(0, []).append(("input", record["id"]))
    for node in nodes:
        layers.setdefault(depths[node["id"]], []).append(("node", node["id"]))
    if not layers:
        layers[0] = []
    max_depth = max(layers)
    horizontal = width / max(1, max_depth + 1)
    box_width = min(188, horizontal - 28)
    box_height = max(62, 16 * max([len(n["arguments"]) for n in nodes] + [0]) + 20)
    long_edges = [(node["id"], i) for node in nodes for i, ref in enumerate(node["arguments"])
                  if "constant" not in ref and depths[node["id"]] -
                  (0 if "input" in ref else depths[ref["node"]]) > 1]
    long_rank = {edge: i for i, edge in enumerate(long_edges)}
    routing_height = 18 * len(long_edges)
    if height - 100 - routing_height < max(map(len, layers.values()), default=0) * (box_height + 6):
        raise ValueError("Calculation height is too small for disjoint native records and reference routing")
    positions = {}
    for depth, members in layers.items():
        for j, member in enumerate(members):
            cx = x + horizontal * (depth + 0.5)
            cy = y + 65 + routing_height + (height - 100 - routing_height) * (j + 0.5) / max(1, len(members))
            positions[member] = (cx, cy)
    svg.text(x, y + 24, title, size=21, weight="bold")
    for node in nodes:
        end_x, end_y = positions[("node", node["id"])]
        count = len(node["arguments"])
        for index, ref in enumerate(node["arguments"]):
            port_y = end_y + (index - (count - 1) / 2) * 16
            port_x = end_x - box_width / 2
            if "constant" in ref:
                value = ref["constant"]
                svg.text(port_x - 32, port_y + 5, key_text(value["value"]),
                         size=13, anchor="end", mono=True)
                svg.line(port_x - 29, port_y, port_x, port_y,
                         attributes='marker-end="url(#arrow)"')
            else:
                key = ("input", ref["input"]) if "input" in ref else ("node", ref["node"])
                if key[0] == "input" and key[1] not in input_ids:
                    raise ValueError("Unknown native input reference")
                start_x, start_y = positions[key]
                start_x += box_width / 2
                middle = (start_x + port_x) / 2
                if (node["id"], index) in long_rank:
                    rank = long_rank[(node["id"], index)]
                    lane_y = y + 48 + 18 * rank
                    offset = (horizontal - box_width) * (0.2 + 0.3 * (rank + 1) / (len(long_edges) + 1))
                    svg.path(
                        f"M {start_x:g} {start_y:g} H {start_x + offset:g} V {lane_y:g} "
                        f"H {port_x - offset:g} V {port_y:g} H {port_x:g}",
                        attributes='marker-end="url(#arrow)"'
                    )
                else:
                    svg.path(
                        f"M {start_x:g} {start_y:g} C {middle:g} {start_y:g}, "
                        f"{middle:g} {port_y:g}, {port_x:g} {port_y:g}",
                        attributes='marker-end="url(#arrow)"'
                    )
            svg.text(port_x - 7, port_y + 4, str(index + 1), size=10,
                     anchor="end", fill=COLORS["muted"])
            svg.counts["native_argument_references"] += 1
    for kind, identifier in positions:
        cx, cy = positions[(kind, identifier)]
        chosen = kind == "input" and identifier in scope
        svg.rect(cx - box_width / 2, cy - box_height / 2, box_width, box_height,
                 fill=COLORS["paper"] if kind == "node" else "white",
                 stroke=COLORS["choice"] if chosen else COLORS["line"],
                 stroke_width=2.5 if chosen else 1.2, radius=7,
                 attributes=f'data-native-kind="{kind}" data-native-id="{escape(identifier, quote=True)}"')
        svg.counts["native_records"] += 1
        if chosen:
            svg.counts["scope_frames"] += 1
        if kind == "input":
            svg.text(cx, cy - 5, key_text(identifier), size=14, anchor="middle", mono=True)
            svg.text(cx, cy + 20, key_text(assignment[identifier]), size=17,
                     anchor="middle", weight="bold")
            if identifier == selected:
                svg.circle(cx - box_width / 2 + 7, cy - box_height / 2 + 7, 6,
                           fill=COLORS["choice"])
                svg.counts["selection_rings"] += 1
        else:
            node = by_id[identifier]
            svg.text(cx, cy - 7, key_text(node["operation"]), size=14,
                     anchor="middle", weight="bold")
            value = node_values.get(identifier)
            suffix = " = " + key_text(value) if value is not None else ""
            svg.text(cx, cy + 18, key_text(identifier) + suffix,
                     size=12, anchor="middle", mono=True)
    if "node" in output or "input" in output:
        key = ("node", output["node"]) if "node" in output else ("input", output["input"])
        cx, cy = positions[key]
        svg.text(cx, cy + box_height / 2 + 24, "whole output",
                 size=13, anchor="middle", fill=COLORS["focus"])
    else:
        svg.text(x + 12, y + 70, "whole output = " + key_text(output["constant"]["value"]),
                 size=17, fill=COLORS["focus"])
    return {"positions": {kind + ":" + key: value for (kind, key), value in positions.items()},
            "scope": list(scope), "selected": selected}


def legend(svg, y):
    svg.circle(41, y - 5, 4.5, fill=COLORS["ink"])
    svg.text(55, y, "marked incidence", size=14)
    svg.rect(225, y - 14, 15, 15, stroke=COLORS["line"])
    svg.text(250, y, "blank incidence", size=14)
    svg.circle(432, y - 6, 10, stroke=COLORS["choice"], width=2)
    svg.text(449, y, "chosen replacement / scope", size=14)
    svg.rect(724, y - 16, 19, 19, fill="none", stroke=COLORS["focus"],
             attributes='stroke-dasharray="3 2"')
    svg.text(753, y, "current binding", size=14)
    svg.line(950, y - 2, 978, y - 2, stroke=COLORS["target"], width=3)
    svg.text(990, y, "desired whole value", size=14)
