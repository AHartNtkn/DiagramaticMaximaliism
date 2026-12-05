#!/usr/bin/env python3
"""Render the independently chosen complete native baselines and verify them.

Input: designer-results.json and the authorized native JSON definition.
Output: figures/native-staffing-grid.{svg,png},
        figures/native-telemetry-atlas.{svg,png},
        native-figure-verification.json.

The PNG renderer reads the finished SVG primitives. Verification reads the
finished SVG again, recovers the actual row/column/panel association from drawn
headers and geometry, and checks every native assignment and ternary valuation.
A new run resets the separate manual PNG-inspection record to pending.
"""
from __future__ import annotations

import datetime
import hashlib
import itertools
import json
import math
import re
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parent
FIGURES = ROOT / "figures"
FIGURES.mkdir(exist_ok=True)
DATA_PATH = ROOT / "designer-results.json"
SOURCE_PATH = ROOT / "inputs" / "transfer-native.json"
DATA = json.loads(DATA_PATH.read_text())
SOURCE = json.loads(SOURCE_PATH.read_text())
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
INK = "#162738"
MUTED = "#526273"
TEAL = "#12675d"
RED = "#a23643"
PINK = "#fff0f2"
LIGHT = "#f2f5f7"
BORDER = "#b5c1ca"
WHITE = "#ffffff"
FONT_PATHS = {
    ("sans", False): font_manager.findfont(font_manager.FontProperties(family="DejaVu Sans")),
    ("sans", True): font_manager.findfont(font_manager.FontProperties(family="DejaVu Sans", weight="bold")),
    ("mono", False): font_manager.findfont(font_manager.FontProperties(family="DejaVu Sans Mono")),
    ("mono", True): font_manager.findfont(font_manager.FontProperties(family="DejaVu Sans Mono", weight="bold")),
}


def tag(name):
    return "{" + NS + "}" + name


def bare(element):
    return element.tag.rsplit("}", 1)[-1]


def number(value):
    return f"{value:g}"


class SVG:
    def __init__(self, width, height, title):
        self.root = ET.Element(tag("svg"), {"width": str(width), "height": str(height),
                                           "viewBox": f"0 0 {width} {height}",
                                           "role": "img"})
        ET.SubElement(self.root, tag("title")).text = title
        self.width = width
        self.height = height
        self.rect("page-background", 0, 0, width, height, fill=WHITE, stroke="none")

    def group(self, identity, parent=None):
        return ET.SubElement(self.root if parent is None else parent, tag("g"), {"id": identity})

    def element(self, name, identity, attrs, parent):
        return ET.SubElement(self.root if parent is None else parent, tag(name), {"id": identity, **attrs})

    def rect(self, identity, x, y, w, h, fill=WHITE, stroke=BORDER, sw=1, rx=0, parent=None):
        attrs = {"x": number(x), "y": number(y), "width": number(w), "height": number(h),
                 "fill": fill, "stroke": stroke, "stroke-width": number(sw), "rx": number(rx)}
        return self.element("rect", identity, attrs, parent)

    def line(self, identity, x1, y1, x2, y2, stroke=INK, sw=1, parent=None):
        return self.element("line", identity, {"x1": number(x1), "y1": number(y1),
                            "x2": number(x2), "y2": number(y2), "stroke": stroke,
                            "stroke-width": number(sw)}, parent)

    def circle(self, identity, cx, cy, radius, fill=WHITE, stroke=TEAL, sw=2, parent=None):
        return self.element("circle", identity, {"cx": number(cx), "cy": number(cy),
                            "r": number(radius), "fill": fill, "stroke": stroke,
                            "stroke-width": number(sw)}, parent)

    def text(self, identity, x, y, value, size=17, fill=INK, anchor="start", bold=False,
             mono=False, parent=None):
        element = self.element("text", identity, {"x": number(x), "y": number(y),
                    "font-size": number(size), "fill": fill, "text-anchor": anchor,
                    "font-family": "DejaVu Sans Mono" if mono else "DejaVu Sans",
                    "font-weight": "bold" if bold else "normal"}, parent)
        element.text = value
        return element

    def save(self, path):
        ET.indent(self.root, space="  ")
        ET.ElementTree(self.root).write(path, encoding="utf-8", xml_declaration=True)


def font_for(element, scale=1):
    mono = "Mono" in element.attrib.get("font-family", "")
    bold = element.attrib.get("font-weight") == "bold"
    size = float(element.attrib.get("font-size", "17"))
    return ImageFont.truetype(FONT_PATHS[("mono" if mono else "sans", bold)], round(size * scale))


def text_anchor(element):
    return {"start": "ls", "middle": "ms", "end": "rs"}[element.attrib.get("text-anchor", "start")]


def text_bounds(element):
    x, y = float(element.attrib["x"]), float(element.attrib["y"])
    left, top, right, bottom = font_for(element).getbbox(element.text or "", anchor=text_anchor(element))
    return x + left, y + top, x + right, y + bottom


def render_png(svg_path, png_path):
    """Render exactly the elementary SVG vocabulary emitted above, at 2x then downsample."""
    root = ET.parse(svg_path).getroot()
    width, height = int(root.attrib["width"]), int(root.attrib["height"])
    scale = 2
    image = Image.new("RGB", (width * scale, height * scale), WHITE)
    draw = ImageDraw.Draw(image)
    for element in root.iter():
        kind = bare(element)
        attrs = element.attrib
        fill = attrs.get("fill", WHITE)
        fill = None if fill == "none" else fill
        stroke = attrs.get("stroke", "none")
        stroke = None if stroke == "none" else stroke
        sw = max(1, round(float(attrs.get("stroke-width", "1")) * scale))
        if kind == "rect":
            x, y, w, h = (float(attrs[name]) * scale for name in ("x", "y", "width", "height"))
            radius = float(attrs.get("rx", "0")) * scale
            if radius:
                draw.rounded_rectangle((x, y, x + w, y + h), radius, fill=fill, outline=stroke, width=sw)
            else:
                draw.rectangle((x, y, x + w, y + h), fill=fill, outline=stroke, width=sw)
        elif kind == "circle":
            x, y, radius = (float(attrs[name]) * scale for name in ("cx", "cy", "r"))
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=fill, outline=stroke, width=sw)
        elif kind == "line":
            coords = tuple(float(attrs[name]) * scale for name in ("x1", "y1", "x2", "y2"))
            draw.line(coords, fill=stroke, width=sw)
        elif kind == "text":
            xy = (float(attrs["x"]) * scale, float(attrs["y"]) * scale)
            draw.text(xy, element.text or "", font=font_for(element, scale), fill=fill, anchor=text_anchor(element))
        else:
            assert kind in {"svg", "g", "title"}, kind
    image = image.resize((width, height), Image.Resampling.LANCZOS)
    image.save(png_path)


def staffing_figure():
    svg = SVG(1280, 1125, "Staffing: complete native worker-assignment grid")
    svg.text("staff-title", 40, 46, "Staffing — every native worker assignment", size=29, bold=True)
    instructions = [
        "Choose Rowan’s row and Sable’s column. Each cell prints that exact worker assignment.",
        "A circle marks an admissible assignment. A crossed square marks a forbidden repeated client.",
        "For a requested client set, service is possible iff an admissible cell assigns every requested client.",
        "Each worker completes at most one whole job in this service window. Idle completes no job."]
    for i, text in enumerate(instructions):
        svg.text(f"staff-instruction-{i}", 40, 83 + 27 * i, text, size=18)
    svg.text("staff-sable-axis", 737, 211, "SABLE’S ASSIGNMENT", size=17, bold=True, anchor="middle")
    svg.text("staff-rowan-axis", 40, 251, "ROWAN", size=17, bold=True)
    choices = [SOURCE["staffing"]["idle_label"]] + SOURCE["staffing"]["clients"]
    x0, y0, cw, ch = 238, 275, 196, 148
    admitted = {tuple(cell["worker_assignment"][worker] for worker in ("Rowan", "Sable"))
                for cell in DATA["native_staffing_baseline_cells"]}
    for c, label in enumerate(choices):
        svg.text(f"staff-column-{c}", x0 + c * cw + cw / 2, y0 - 21, label, size=21,
                 anchor="middle", bold=True)
    for r, label in enumerate(choices):
        svg.text(f"staff-row-{r}", x0 - 25, y0 + r * ch + ch / 2 + 7, label, size=21,
                 anchor="end", bold=True)
    for r, row_label in enumerate(choices):
        for c, col_label in enumerate(choices):
            identity = f"staff-cell-{r}-{c}"
            group = svg.group(identity)
            x, y = x0 + c * cw, y0 + r * ch
            valid = (row_label, col_label) in admitted
            svg.rect(identity + "-background", x + 2, y + 2, cw - 4, ch - 4,
                     fill=WHITE if valid else LIGHT, stroke=BORDER if valid else RED,
                     sw=1.2, rx=5, parent=group)
            svg.text(identity + "-row-value", x + 13, y + 47, f"Rowan → {row_label}",
                     size=17, parent=group)
            svg.text(identity + "-column-value", x + 13, y + 76, f"Sable → {col_label}",
                     size=17, parent=group)
            if valid:
                svg.circle(identity + "-admitted", x + cw - 18, y + 20, 7, sw=2, parent=group)
                served = [client for client in SOURCE["staffing"]["clients"]
                          if client in (row_label, col_label)]
                svg.text(identity + "-service", x + 13, y + 116,
                         "Served: " + (", ".join(served) if served else "none"),
                         size=14, fill=TEAL, parent=group)
            else:
                svg.rect(identity + "-forbidden-square", x + cw - 26, y + 12, 16, 16,
                         fill=WHITE, stroke=RED, sw=1.5, parent=group)
                svg.line(identity + "-cross-a", x + cw - 25, y + 13, x + cw - 11, y + 27,
                         stroke=RED, sw=1.8, parent=group)
                svg.line(identity + "-cross-b", x + cw - 25, y + 27, x + cw - 11, y + 13,
                         stroke=RED, sw=1.8, parent=group)
                svg.text(identity + "-forbidden-label", x + 13, y + 116,
                         "FORBIDDEN", size=14, bold=True, fill=RED, parent=group)
    svg.text("staff-footer-count", 40, 1062,
             "Complete grid: 25 worker-choice pairs = 21 admissible assignments + 4 forbidden pairs.", size=18)
    svg.text("staff-footer-identity", 40, 1092,
             "Different cells denote different worker assignments, even when they serve the same client set.", size=17, fill=MUTED)
    path = FIGURES / "native-staffing-grid.svg"
    svg.save(path)
    return path


def telemetry_figure():
    svg = SVG(1710, 1770, "Telemetry: complete native receiver-fibre atlas")
    svg.text("telemetry-title", 36, 44, "Telemetry — every native receiver fibre", size=29, bold=True)
    instructions = [
        "Read a four-position word in channel order: copper, silver, gold, iron. A dash means inactive (known zero).",
        "Choose the exact active-set panel, then the received-pair column (L,R). Every printed word is one native configuration.",
        "A circle marks exactly one valuation; a crossed square marks a collision. The number ×n is that column’s multiplicity.",
        "An active set supplies the promised service iff every nonempty output column has exactly one word.",
        "All active bits must be recovered for every allowed valuation. The atlas lists all 81 configurations in 16 active-set panels."]
    for i, text in enumerate(instructions):
        svg.text(f"telemetry-instruction-{i}", 36, 78 + 26 * i, text, size=18)
    svg.text("telemetry-native-equations", 36, 222,
             "Native equations: L = copper + gold + iron;  R = silver + gold. All sums are modulo 2.", size=18, bold=True)
    pw, ph, gap = 396, 294, 18
    x0, y0 = 36, 250
    for index, panel in enumerate(DATA["native_telemetry_baseline_atlas"]):
        row, col = divmod(index, 4)
        x, y = x0 + col * (pw + gap), y0 + row * (ph + gap)
        identity = f"atlas-panel-{index}"
        group = svg.group(identity)
        svg.rect(identity + "-background", x, y, pw, ph, fill=WHITE, stroke=BORDER, sw=1.3, rx=6, parent=group)
        active = panel["active_channels"]
        svg.text(identity + "-active", x + 12, y + 28,
                 "Active: " + (", ".join(active) if active else "none"),
                 size=16, bold=True, parent=group)
        svg.text(identity + "-received-label", x + pw / 2, y + 54,
                 "received (L,R)", size=14, fill=MUTED, anchor="middle", parent=group)
        for output_index, column in enumerate(panel["output_columns"]):
            cx = x + 10 + output_index * 94
            cy = y + 90
            column_id = identity + f"-column-{output_index}"
            column_group = svg.group(column_id, parent=group)
            words = column["native_ternary_words"]
            count = len(words)
            color = TEAL if count == 1 else RED if count > 1 else MUTED
            svg.rect(column_id + "-background", cx, cy, 90, 135,
                     fill=WHITE if count == 1 else PINK if count > 1 else LIGHT,
                     stroke=color if count else BORDER, sw=1.2, rx=4, parent=column_group)
            received = column["received"]
            svg.text(column_id + "-output", cx + 45, y + 78,
                     f"({received['L']},{received['R']})", size=19, anchor="middle", bold=True,
                     parent=column_group)
            if count:
                for word_index, word in enumerate(words):
                    svg.text(column_id + f"-word-{word_index}", cx + 45, cy + 28 + word_index * 29,
                             word, size=22, mono=True, anchor="middle", fill=INK, parent=column_group)
            else:
                svg.text(column_id + "-empty", cx + 45, cy + 31, "empty", size=15,
                         fill=MUTED, anchor="middle", parent=column_group)
            marker_x, marker_y = cx + 23, y + 252
            if count == 1:
                svg.circle(column_id + "-unique", marker_x, marker_y - 6, 8,
                           fill=WHITE, stroke=TEAL, sw=2, parent=column_group)
            elif count > 1:
                svg.rect(column_id + "-collision-square", marker_x - 8, marker_y - 14, 16, 16,
                         fill=WHITE, stroke=RED, sw=1.7, parent=column_group)
                svg.line(column_id + "-collision-cross-a", marker_x - 7, marker_y - 13,
                         marker_x + 7, marker_y + 1, stroke=RED, sw=1.7, parent=column_group)
                svg.line(column_id + "-collision-cross-b", marker_x - 7, marker_y + 1,
                         marker_x + 7, marker_y - 13, stroke=RED, sw=1.7, parent=column_group)
            svg.text(column_id + "-multiplicity", cx + (40 if count else 45), marker_y,
                     "×" + str(count), size=20, fill=color,
                     anchor="start" if count else "middle", parent=column_group)
    base = 1510
    svg.line("compression-rule", 36, base - 14, 1674, base - 14, stroke=BORDER, sw=1.3)
    svg.text("compression-title", 36, base + 18,
             "Derived algebraic compression — native channel columns", size=21, bold=True)
    svg.text("compression-derivation", 36, base + 47,
             "For each channel, evaluate the native equations with that channel alone active at bit 1. This derives the column below.", size=17)
    for index, channel in enumerate(SOURCE["telemetry"]["channels"]):
        x = 36 + index * 414
        group = svg.group(f"compression-column-{index}")
        svg.rect(f"compression-background-{index}", x, base + 64, 396, 66,
                 fill=LIGHT, stroke=BORDER, rx=4, parent=group)
        svg.text(f"compression-channel-{index}", x + 20, base + 105, channel, size=21, bold=True, parent=group)
        values = DATA["native_singleton_receiver_signatures"][channel]
        svg.text(f"compression-vector-{index}", x + 365, base + 105,
                 f"({values[0]},{values[1]})", size=25, mono=True, anchor="end", parent=group)
    svg.text("compression-evaluation", 36, base + 166,
             "For any active valuation, sum its bit-1 columns modulo 2. The resulting pair is its output column in the atlas.", size=18)
    svg.text("compression-injectivity", 36, base + 195,
             "Recovery requires distinct valuations to have distinct sums. The atlas makes every equality of sums explicit.", size=18)
    svg.text("compression-scope", 36, base + 224,
             "These are native channel calculations; no installation correspondence or client names are used.", size=17, fill=MUTED)
    path = FIGURES / "native-telemetry-atlas.svg"
    svg.save(path)
    return path


def by_id(root, identity):
    matches = [el for el in root.iter() if el.attrib.get("id") == identity]
    assert len(matches) == 1, (identity, len(matches))
    return matches[0]


def rect_bounds(element):
    x, y, w, h = (float(element.attrib[name]) for name in ("x", "y", "width", "height"))
    return x, y, x + w, y + h


def inside(bounds, rectangle, tolerance=0):
    left, top, right, bottom = bounds
    x0, y0, x1, y1 = rectangle
    return left >= x0 - tolerance and top >= y0 - tolerance and right <= x1 + tolerance and bottom <= y1 + tolerance


def close(a, b):
    return abs(a - b) < 0.01


def rgb(hex_color):
    return tuple(int(hex_color[i:i + 2], 16) for i in (1, 3, 5))


def verify_text_extent(root):
    width, height = float(root.attrib["width"]), float(root.attrib["height"])
    all_text = [element for element in root.iter() if bare(element) == "text"]
    for element in all_text:
        assert inside(text_bounds(element), (0, 0, width, height)), (element.attrib["id"], text_bounds(element))
    return len(all_text)


def verify_staffing(svg_path, png_path):
    root = ET.parse(svg_path).getroot()
    image = Image.open(png_path).convert("RGB")
    assert image.size == (int(root.attrib["width"]), int(root.attrib["height"]))
    rows = [element for element in root.iter() if bare(element) == "text"
            and re.fullmatch(r"staff-row-\d+", element.attrib.get("id", ""))]
    columns = [element for element in root.iter() if bare(element) == "text"
               and re.fullmatch(r"staff-column-\d+", element.attrib.get("id", ""))]
    assert len(rows) == len(columns) == 5
    groups = [element for element in root.iter() if bare(element) == "g"
              and re.fullmatch(r"staff-cell-\d+-\d+", element.attrib.get("id", ""))]
    assert len(groups) == 25
    expected = {tuple(cell["worker_assignment"][worker] for worker in ("Rowan", "Sable"))
                for cell in DATA["native_staffing_baseline_cells"]}
    inspected, seen, accepted = [], set(), set()
    for group in groups:
        identity = group.attrib["id"]
        background = by_id(group, identity + "-background")
        bounds = rect_bounds(background)
        cx, cy = (bounds[0] + bounds[2]) / 2, (bounds[1] + bounds[3]) / 2
        # Recover native labels from actual positioned axis text, not group identifiers.
        row_headers = [el for el in rows if close(float(el.attrib["y"]) - 7, cy)]
        col_headers = [el for el in columns if close(float(el.attrib["x"]), cx)]
        assert len(row_headers) == len(col_headers) == 1
        row_label, col_label = row_headers[0].text, col_headers[0].text
        assert float(row_headers[0].attrib["x"]) < bounds[0]
        assert float(col_headers[0].attrib["y"]) < bounds[1]
        actual_assignments = {}
        for text in group.iter(tag("text")):
            assert inside(text_bounds(text), bounds), (identity, text.text, text_bounds(text), bounds)
            if " → " in text.text:
                worker, client = text.text.split(" → ")
                actual_assignments[worker] = client
        assert actual_assignments == {"Rowan": row_label, "Sable": col_label}
        pair = (row_label, col_label)
        assert pair not in seen
        seen.add(pair)
        circles = list(group.iter(tag("circle")))
        crossed_squares = [el for el in group.iter(tag("rect")) if "forbidden-square" in el.attrib["id"]]
        valid = pair in expected
        assert (len(circles), len(crossed_squares)) == ((1, 0) if valid else (0, 1))
        if valid:
            served = [client for client in SOURCE["staffing"]["clients"] if client in pair]
            expected_text = "Served: " + (", ".join(served) if served else "none")
            assert by_id(group, identity + "-service").text == expected_text
            accepted.add(pair)
        else:
            assert row_label == col_label != SOURCE["staffing"]["idle_label"]
            assert by_id(group, identity + "-forbidden-label").text == "FORBIDDEN"
            assert len(list(group.iter(tag("line")))) == 2
        sample = (round(bounds[0] + 12), round(bounds[1] + 12))
        assert image.getpixel(sample) == rgb(WHITE if valid else LIGHT), (identity, sample)
        inspected.append({"actual_cell_bounds": list(bounds), "row_header": row_label,
                          "column_header": col_label, "drawn_worker_assignments": actual_assignments,
                          "admissible": valid, "png_background_sample": list(sample)})
    assert accepted == expected and len(accepted) == 21
    labels = [SOURCE["staffing"]["idle_label"]] + SOURCE["staffing"]["clients"]
    assert seen == set(itertools.product(labels, repeat=2))
    return {"all_25_cells_spatially_checked": inspected, "admitted_cells": 21, "forbidden_cells": 4,
            "text_elements_within_canvas": verify_text_extent(root),
            "actual_axis_to_cell_labels_match_native_data": True,
            "png_background_pixels_match_actual_cell_status": True}


def word_output(word):
    values = dict(zip(SOURCE["telemetry"]["channels"], (0 if ch == "-" else int(ch) for ch in word)))
    outputs = []
    for name in ("L", "R"):
        value = 0
        for channel in SOURCE["telemetry"]["received_equations"][name]:
            value ^= values[channel]
        outputs.append(value)
    return tuple(outputs)


def verify_telemetry(svg_path, png_path):
    root = ET.parse(svg_path).getroot()
    image = Image.open(png_path).convert("RGB")
    assert image.size == (int(root.attrib["width"]), int(root.attrib["height"]))
    panel_groups = [el for el in root.iter() if bare(el) == "g"
                    and re.fullmatch(r"atlas-panel-\d+", el.attrib.get("id", ""))]
    assert len(panel_groups) == 16
    expected_panels = {tuple(panel["active_channels"]): panel for panel in DATA["native_telemetry_baseline_atlas"]}
    seen_panels, seen_words = set(), set()
    checked_words, checked_columns = [], []
    shapes = {"empty": 0, "unique_circle": 0, "collision_crossed_square": 0}
    for group in panel_groups:
        identity = group.attrib["id"]
        background = by_id(group, identity + "-background")
        panel_bounds = rect_bounds(background)
        active_header = by_id(group, identity + "-active")
        assert inside(text_bounds(active_header), panel_bounds)
        assert active_header.text.startswith("Active: ")
        active_label = active_header.text[len("Active: "):]
        active = () if active_label == "none" else tuple(active_label.split(", "))
        assert active in expected_panels and active not in seen_panels
        seen_panels.add(active)
        expected_columns = {tuple(c["received"][name] for name in ("L", "R")): c["native_ternary_words"]
                            for c in expected_panels[active]["output_columns"]}
        output_groups = [el for el in group if bare(el) == "g"]
        assert len(output_groups) == 4
        seen_outputs = set()
        for column in output_groups:
            column_id = column.attrib["id"]
            rectangle = by_id(column, column_id + "-background")
            bounds = rect_bounds(rectangle)
            assert inside(bounds, panel_bounds)
            header = by_id(column, column_id + "-output")
            match = re.fullmatch(r"\(([01]),([01])\)", header.text)
            assert match
            output = tuple(int(value) for value in match.groups())
            assert output not in seen_outputs
            seen_outputs.add(output)
            assert close(float(header.attrib["x"]), (bounds[0] + bounds[2]) / 2)
            assert panel_bounds[1] < float(header.attrib["y"]) < bounds[1]
            actual_word_elements = [el for el in column.iter(tag("text"))
                                    if re.fullmatch(r"[01-]{4}", el.text or "")]
            actual_word_elements.sort(key=lambda el: float(el.attrib["y"]))
            actual_words = [el.text for el in actual_word_elements]
            assert actual_words == expected_columns[output], (active, output, actual_words)
            for element in actual_word_elements:
                assert inside(text_bounds(element), bounds), (active, output, element.text)
                assert close(float(element.attrib["x"]), float(header.attrib["x"]))
                word = element.text
                assert tuple(channel for channel, character in zip(SOURCE["telemetry"]["channels"], word)
                             if character != "-") == active
                assert word_output(word) == output
                assert word not in seen_words
                seen_words.add(word)
                checked_words.append({"word": word, "actual_active_panel": list(active),
                                      "actual_received_column": list(output),
                                      "actual_text_anchor": [float(element.attrib["x"]), float(element.attrib["y"])],
                                      "actual_text_bounds": list(text_bounds(element)),
                                      "native_equations_confirm_output": True})
            count = len(actual_words)
            multiplicity = by_id(column, column_id + "-multiplicity")
            assert multiplicity.text == "×" + str(count)
            assert inside(text_bounds(multiplicity), panel_bounds)
            circles = list(column.iter(tag("circle")))
            crossed_squares = [el for el in column.iter(tag("rect")) if "collision-square" in el.attrib["id"]]
            lines = list(column.iter(tag("line")))
            if count == 0:
                assert not circles and not crossed_squares and not lines
                assert by_id(column, column_id + "-empty").text == "empty"
                shapes["empty"] += 1
            elif count == 1:
                assert len(circles) == 1 and not crossed_squares and not lines
                shapes["unique_circle"] += 1
            else:
                assert not circles and len(crossed_squares) == 1 and len(lines) == 2
                assert inside(rect_bounds(crossed_squares[0]), panel_bounds)
                shapes["collision_crossed_square"] += 1
            sample = (round(bounds[0] + 6), round(bounds[1] + 6))
            wanted = WHITE if count == 1 else PINK if count > 1 else LIGHT
            assert image.getpixel(sample) == rgb(wanted), (active, output, sample, image.getpixel(sample))
            checked_columns.append({"active_channels": list(active), "received": list(output),
                                    "actual_column_bounds": list(bounds), "drawn_multiplicity": count,
                                    "symbol": "empty" if count == 0 else "circle" if count == 1 else "crossed square",
                                    "png_background_sample": list(sample)})
        assert seen_outputs == set(itertools.product((0, 1), repeat=2))
    assert seen_panels == set(expected_panels)
    assert seen_words == {"".join(chars) for chars in itertools.product("-01", repeat=4)}
    assert len(checked_words) == 81 and len(checked_columns) == 64
    assert shapes == {"empty": 13, "unique_circle": 29, "collision_crossed_square": 22}
    compression = []
    for index, channel in enumerate(SOURCE["telemetry"]["channels"]):
        group = by_id(root, f"compression-column-{index}")
        label = by_id(group, f"compression-channel-{index}")
        vector = by_id(group, f"compression-vector-{index}")
        bounds = rect_bounds(by_id(group, f"compression-background-{index}"))
        assert inside(text_bounds(label), bounds) and inside(text_bounds(vector), bounds)
        assert label.text == channel
        word = "".join("1" if c == channel else "-" for c in SOURCE["telemetry"]["channels"])
        expected = word_output(word)
        assert vector.text == f"({expected[0]},{expected[1]})"
        assert list(expected) == DATA["native_singleton_receiver_signatures"][channel]
        compression.append({"drawn_native_channel": label.text, "drawn_signature": list(expected),
                            "derivation_word": word, "actual_panel_bounds": list(bounds)})
    # Check the algebraic compression for every printed valuation, not only its unit vectors.
    for word in seen_words:
        total = [0, 0]
        for index, character in enumerate(word):
            if character == "1":
                signature = compression[index]["drawn_signature"]
                total = [a ^ b for a, b in zip(total, signature)]
        assert tuple(total) == word_output(word)
    return {"all_81_valuations_spatially_checked": checked_words,
            "all_64_receiver_columns_spatially_checked": checked_columns,
            "all_16_active_panels_present": True, "all_81_ternary_words_present_once": True,
            "multiplicity_symbols": shapes, "drawn_native_compression_checked": compression,
            "compression_agrees_with_native_equations_for_all_81_valuations": True,
            "text_elements_within_canvas": verify_text_extent(root),
            "native_telemetry_figure_uses_no_client_channel_mapping": True}


def main():
    expected_hash = DATA["authorized_input_sha256"]["inputs/transfer-native.json"]
    assert hashlib.sha256(SOURCE_PATH.read_bytes()).hexdigest() == expected_hash
    staffing_svg = staffing_figure()
    telemetry_svg = telemetry_figure()
    staffing_png = staffing_svg.with_suffix(".png")
    telemetry_png = telemetry_svg.with_suffix(".png")
    render_png(staffing_svg, staffing_png)
    render_png(telemetry_svg, telemetry_png)
    checks = {"staffing": verify_staffing(staffing_svg, staffing_png),
              "telemetry": verify_telemetry(telemetry_svg, telemetry_png)}
    artifacts = [staffing_svg, staffing_png, telemetry_svg, telemetry_png]
    report = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "input_results_sha256": hashlib.sha256(DATA_PATH.read_bytes()).hexdigest(),
        "native_json_sha256": expected_hash,
        "renderer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "artifact_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                            for path in artifacts},
        "rasterization": "PNG is rendered from the finished SVG primitives, at twice resolution and downsampled.",
        "verification_method": "Read actual SVG labels and geometry; derive row/column associations from positioned headers; check native equations for each printed valuation; check PNG background pixels at the verified coordinates.",
        "checks": checks,
        "all_programmatic_checks_passed": True,
        "manual_png_inspection": {"status": "pending", "reason": "A new renderer run requires a fresh visual inspection."},
    }
    (ROOT / "native-figure-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"all_programmatic_checks_passed": True,
                      "staffing_cells": len(checks["staffing"]["all_25_cells_spatially_checked"]),
                      "telemetry_valuations": len(checks["telemetry"]["all_81_valuations_spatially_checked"]),
                      "telemetry_output_columns": len(checks["telemetry"]["all_64_receiver_columns_spatially_checked"]),
                      "telemetry_multiplicity_symbols": checks["telemetry"]["multiplicity_symbols"],
                      "artifacts": [str(path) for path in artifacts]}, indent=2))


if __name__ == "__main__":
    main()
