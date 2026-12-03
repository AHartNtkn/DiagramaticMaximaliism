"""Render the complete two registered grids and their paired observations."""
from __future__ import annotations

import html
import math


COLORS = ("#ffffff", "#2563b8", "#dc8a27", "#7861b4")
INK = "#17243a"
MUTED = "#53647b"
LINE = "#d9e1eb"
BACKGROUND = "#f2f5f9"
def _escape(value):
    return html.escape(str(value), quote=True)


def _find(scene):
    if scene.get("baseline_event", {}).get("kind") == "acquire_right":
        return None
    return next((operation for operation in scene["operations"]
                 if operation.get("task") == "find"), None)


def _acquisition_count(scene):
    if scene.get("baseline_event", {}).get("kind") == "acquire_right":
        return sum(operation["new_probes"] for operation in scene["operations"])
    return sum(operation["new_probes"] for operation in scene["operations"]
               if operation.get("task") == "acquire_right")


def _outcome(operation):
    if operation is None:
        return "No find requested"
    result = operation["result"]
    if result["kind"] == "witness":
        return "Witness ({}, {})".format(*result["pair"])
    if result["kind"] == "negative":
        return "No compatible pair"
    return str(result)


def _ranges(values, maximum=8):
    numbers = sorted(set(int(value) for value in values))
    if not numbers:
        return "none"
    runs = []
    first = last = numbers[0]
    for number in numbers[1:]:
        if number == last + 1:
            last = number
        else:
            runs.append((first, last))
            first = last = number
    runs.append((first, last))
    text = [str(first) if first == last else f"{first}–{last}"
            for first, last in runs[:maximum]]
    if len(runs) > maximum:
        text.append(f"… {len(runs) - maximum} more ranges")
    return ", ".join(text)


def _set_text(row):
    members = [index + 1 for index, value in enumerate(row) if value]
    return "∅" if not members else "{" + _ranges(members, 5) + "}"


def _geometry(scene):
    c = scene["convention"]
    width, height = c["columns"] + 2, c["inner_rows"] + 2
    footprint = width * height
    if footprint != c["footprint"]:
        raise ValueError(f"{scene['name']}: footprint does not match grid dimensions")
    for side in ("left", "right"):
        grid = scene[side]["grid"]
        if len(grid) != footprint or any(type(bit) is not int or bit not in (0, 1) for bit in grid):
            raise ValueError(f"{scene['name']}: invalid complete {side} binary grid")
    interior = c["columns"] * c["inner_rows"]
    padding = interior - c["header_bits"] - c["data_cells"]
    if padding < 0:
        raise ValueError("negative interior padding")
    return width, height, footprint, footprint - interior, padding


def _svg_text(out, x, y, text, *, size=16, weight=400, fill=INK, extra=""):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
               f'fill="{fill}" {extra}>{_escape(text)}</text>')


def render_svg(scene, destination):
    c = scene["convention"]
    gw, gh, footprint, frame, padding = _geometry(scene)
    scale = 18
    pane = max(310, gw * scale + 48)
    width = 3 * pane + 64
    grid_y = 180
    grid_bottom = grid_y + gh * scale
    operation = _find(scene)
    probes = [] if operation is None else operation["probes"]
    shown = probes[:36]
    chip_width, chip_height = 110, 27
    chips_per_row = max(1, (width - 64) // chip_width)
    chip_rows = math.ceil(len(shown) / chips_per_row)
    annotation_y = grid_bottom + 48
    height = annotation_y + 207 + chip_rows * chip_height
    before = {} if operation is None else operation["cache_before"]
    left_cache, right_cache = before.get("left", {}), before.get("right", {})
    new_probes = 0 if operation is None else operation["new_probes"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           f'<title>{_escape(scene["name"])}</title>',
           '<desc>Complete saved binary grids. Search observations are printed below the grids and do not change any grid mark.</desc>',
           f'<rect width="{width}" height="{height}" fill="{BACKGROUND}"/>',
           '<g font-family="DejaVu Sans,Arial,sans-serif">']
    _svg_text(out, 32, 38, scene["name"], size=24, weight=700)
    _svg_text(out, 32, 68,
              f"{c['mode']} · n={c['n']} · {_outcome(operation)} · {new_probes} new find probes",
              size=17, fill=MUTED)
    _svg_text(out, 32, 96,
              f"Each grid: {gw} × {gh} = {footprint} cells; data {c['data_cells']} + header {c['header_bits']} + frame {frame} + padding {padding}.",
              size=15, fill=MUTED)
    _svg_text(out, 32, 126, "Paired key:", size=13, fill=MUTED)
    for index, (label, color) in enumerate((("Left only", COLORS[1]), ("Right only", COLORS[2]),
                                           ("Both bits 1", COLORS[3]), ("Both bits 0", COLORS[0]))):
        x = 130 + index * 155
        out.append(f'<rect x="{x}" y="113" width="15" height="15" rx="2" fill="{color}" stroke="{LINE}"/>')
        _svg_text(out, x + 23, 126, label, size=13, fill=MUTED)
    for view, label in enumerate(("LEFT BINARY LAYER", "RIGHT BINARY LAYER", "PAIRED OCCUPANCY")):
        x0 = 32 + view * pane + 22
        _svg_text(out, x0, 157, label, size=14, weight=700)
        for col in range(gw):
            _svg_text(out, x0 + col * scale + scale / 2, grid_y - 7,
                      col, size=10, fill=MUTED, extra='text-anchor="middle"')
        for row in range(gh):
            _svg_text(out, x0 - 7, grid_y + row * scale + scale * .73,
                      row, size=10, fill=MUTED, extra='text-anchor="end"')
        for position, (left, right) in enumerate(zip(scene["left"]["grid"], scene["right"]["grid"])):
            code = left if view == 0 else 2 * right if view == 1 else left + 2 * right
            x, y = x0 + (position % gw) * scale, grid_y + (position // gw) * scale
            out.append(f'<rect x="{x}" y="{y}" width="{scale}" height="{scale}" '
                       f'fill="{COLORS[code]}" stroke="{LINE}" stroke-width="0.65"/>')
        _svg_text(out, x0, grid_bottom + 24,
                  f"{footprint} complete cells · {sum(scene['left' if view == 0 else 'right']['grid'])} occupied" if view < 2
                  else f"{footprint} sites · two bits per site", size=13, fill=MUTED)
    out.append(f'<line x1="32" y1="{annotation_y - 12}" x2="{width - 32}" y2="{annotation_y - 12}" stroke="{LINE}"/>')
    if operation is None:
        acquisition_count = _acquisition_count(scene)
        _svg_text(out, 32, annotation_y + 12,
                  f"No find requested. Acquisition probes: {acquisition_count}.", size=16, weight=600)
    else:
        _svg_text(out, 32, annotation_y + 12,
                  f"Evidence before find: left {len(left_cache)} observed bits; right {len(right_cache)} observed bits.", size=16, weight=600)
        _svg_text(out, 32, annotation_y + 37,
                  f"Cached left addresses: {_ranges(left_cache)}.", size=13, fill=MUTED)
        _svg_text(out, 32, annotation_y + 58,
                  f"Cached right addresses: {_ranges(right_cache)}.", size=13, fill=MUTED)
    label = "New find observations: address → (left bit, right bit)"
    if len(probes) > len(shown):
        label += f". Showing {len(shown)} of {len(probes)}; complete order is in JSON."
    _svg_text(out, 32, annotation_y + 91, label, size=14, weight=600)
    for index, probe in enumerate(shown):
        x = 32 + (index % chips_per_row) * chip_width
        y = annotation_y + 105 + (index // chips_per_row) * chip_height
        out.append(f'<rect x="{x}" y="{y}" width="103" height="22" rx="5" fill="#e8eef7"/>')
        _svg_text(out, x + 7, y + 15,
                  f"{probe['address']} → {probe['left']}{probe['right']}", size=12, fill=INK)
    foot_y = annotation_y + 135 + chip_rows * chip_height
    _svg_text(out, 32, foot_y,
              f"Data address a uses interior slot {c['header_bits']} + a; columns={c['columns']}. Headers, frames and padding remain unaltered.",
              size=13, fill=MUTED)
    _svg_text(out, 32, foot_y + 25,
              f"Presentation charge: 3 grid views × {footprint} sites = {3 * footprint} rendered sites; {width} × {height} = {width * height:,} output pixels.",
              size=13, fill=MUTED)
    out.extend(["</g>", "</svg>"])
    text = "\n".join(out) + "\n"
    destination.write_text(text, encoding="utf-8")
