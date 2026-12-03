"""Render supplied exact root-order evidence as a standalone SVG.

This module does not import synthesis code, evaluate polynomials, choose roots,
or establish a theorem. Exact root order, signs, multiplicities, crossing counts
and the position of the current coordinate come from the checked session snapshot.
Rank spacing preserves order and equality on the proof rail.

Optional exact evidence fields:
    odd_crossings: number of odd-multiplicity roots strictly to the right;
    point_root_index: zero-based index of an equal root, or None;
    roots_left_of_point: number of distinct roots strictly to its left.

Optional snapshot fields:
    assumptions: exact source/model/hypotheses description;
    uniform_cells: supplied global legal-chart coverage records.

All labels are XML-escaped by ElementTree. Long visible labels retain their
complete text in a title element. Approximate values play no role in placement.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import textwrap
import xml.etree.ElementTree as ET


_WIDTH = 1100
_LEFT = 44
_RIGHT = 1056
_AXIS_LEFT = 78
_AXIS_RIGHT = 1022
_INK = "#182a38"
_MUTED = "#526675"
_LINE = "#c8d3da"
_ACCENT = "#0c6976"
_POINT = "#8a4d1e"


def _clean(value) -> str:
    """Retain XML 1.0 characters, replacing prohibited control characters."""
    text = str(value)
    return "".join(
        char if (
            ord(char) in (9, 10, 13)
            or 0x20 <= ord(char) <= 0xD7FF
            or 0xE000 <= ord(char) <= 0xFFFD
            or 0x10000 <= ord(char) <= 0x10FFFF
        ) else "\ufffd"
        for char in text
    )


def _element(parent, tag: str, **attributes):
    return ET.SubElement(
        parent, tag,
        {name.rstrip("_").replace("_", "-"): str(value)
         for name, value in attributes.items()}
    )


def _text(parent, x, y, value, *, size=14, color=_INK, weight="400",
          limit=140, anchor="start", mono=False, max_width=None):
    original = _clean(value)
    visible = " ".join(original.split())
    if len(visible) > limit:
        visible = visible[:max(0, limit - 1)] + "\u2026"
    if max_width is None:
        if anchor == "end":
            max_width = x - 64
        elif anchor == "middle":
            max_width = 2 * min(x - 64, 1036 - x)
        else:
            max_width = 1036 - x
    max_width = max(12, max_width)
    if anchor == "end":
        left, local_x = x - max_width, max_width
    elif anchor == "middle":
        left, local_x = x - max_width / 2, max_width / 2
    else:
        left, local_x = x, 0
    # A viewport also bounds unusually wide Unicode glyphs. The complete label
    # stays inspectable even if the font clips it before the character cutoff.
    viewport = _element(parent, "svg", x=f"{left:.2f}", y=f"{y - 1.4 * size:.2f}",
                        width=f"{max_width:.2f}", height=f"{1.9 * size:.2f}",
                        overflow="hidden")
    node = _element(viewport, "text", x=f"{local_x:.2f}", y=f"{1.4 * size:.2f}",
                    font_size=size, fill=color, font_weight=weight,
                    text_anchor=anchor)
    if mono:
        node.set("font-family", "ui-monospace, SFMono-Regular, Consolas, monospace")
    node.text = visible
    ET.SubElement(node, "title").text = original
    return node


def _rule(parent, x1, y1, x2, y2, *, color=_LINE, width=1, dash=None):
    node = _element(parent, "line", x1=f"{x1:.2f}", y1=f"{y1:.2f}",
                    x2=f"{x2:.2f}", y2=f"{y2:.2f}",
                    stroke=color, stroke_width=width)
    if dash:
        node.set("stroke-dasharray", dash)
    return node


def _ordered_positions(evidence):
    """Place distinct roots and the inspected point by certified order only."""
    count = len(evidence.get("roots", []))
    equal = evidence.get("point_root_index")
    left = evidence.get("roots_left_of_point")
    if type(equal) is int and 0 <= equal < count:
        slots, point_slot, between = count, equal, False
    elif type(left) is int and 0 <= left <= count:
        slots, point_slot, between = count + 1, left, True
    else:
        slots, point_slot, between = count, None, False
    def position(i):
        return _AXIS_LEFT + 20 + (_AXIS_RIGHT - _AXIS_LEFT - 40) * (i + 1) / (slots + 1)
    if slots > 32:
        return [], None
    roots = [position(j + int(between and j >= point_slot)) for j in range(count)]
    return roots, position(point_slot) if point_slot is not None else None


def _label_positions(targets):
    """Separate ordinal labels while retaining their supplied exact order."""
    gap = 46
    positions = []
    for index, target in enumerate(targets):
        lower = _AXIS_LEFT + index * gap
        if positions:
            lower = max(lower, positions[-1] + gap)
        upper = _AXIS_RIGHT - (len(targets) - index - 1) * gap
        positions.append(min(upper, max(lower, target)))
    return positions


def _lines(value, width=130):
    return textwrap.wrap(
        " ".join(_clean(value).split()), width=width,
        break_long_words=True, break_on_hyphens=False
    ) or [""]


def _sign(value):
    return {-1: "\u22121 (negative)", 0: "0 (zero)", 1: "+1 (positive)"}.get(
        value, _clean(value)
    )


def _symbol(value):
    return {-1: "\u22121", 0: "0", 1: "+1"}.get(value, _clean(value))


def _proof_line(evidence):
    """Format the supplied proof facts without checking or deriving their truth."""
    if evidence.get("zero_polynomial") is True:
        return "Identically zero \u21d2 sign = 0 at every point of this row's domain."
    equal_root = evidence.get("point_root_index")
    if type(equal_root) is int and 0 <= equal_root < len(evidence.get("roots", [])):
        return (
            f"Current coordinate = r{equal_root + 1} "
            f"\u21d2 polynomial value = 0; supplied sign = {_sign(evidence.get('sign'))}."
        )
    crossings = evidence.get("odd_crossings")
    if type(crossings) is int and crossings >= 0:
        return (
            f"Sign = ({_symbol(evidence.get('leading_sign'))}) "
            f"\u00d7 (\u22121)^{crossings} = {_sign(evidence.get('sign'))}."
        )
    return (
        f"Supplied sign = {_sign(evidence.get('sign'))}; "
        "the exact odd-crossing count was not supplied."
    )


def _evidence_height(evidence):
    count = len(evidence.get("roots", []))
    lanes = max(1, math.ceil(count / 16))
    table_rows = math.ceil(count / 2)
    return 288 + lanes * 25 + table_rows * 25


def _render_evidence(parent, evidence, index, top):
    roots = evidence.get("roots", [])
    height = _evidence_height(evidence)
    group = _element(parent, "g", aria_label=f"Polynomial evidence {index + 1}")
    _element(group, "rect", x=_LEFT, y=top, width=_RIGHT - _LEFT,
             height=height, rx=12, fill="#ffffff", stroke="#d9e1e6")
    _text(group, 64, top + 29, f"{index + 1:02d}   ROOT-ORDER SIGN EVIDENCE",
          size=12, color=_ACCENT, weight="700")
    _text(group, 64, top + 55, evidence.get("polynomial", ""),
          size=16, weight="600", limit=104, mono=True)
    variable = evidence.get("variable", "u")
    _text(group, 64, top + 80, f"Source coordinate: {variable}; all other coordinates are fixed at this state.", size=12, color=_MUTED)

    root_positions, point_x = _ordered_positions(evidence)
    axis_y = top + 132
    _rule(group, _AXIS_LEFT, axis_y, _AXIS_RIGHT, axis_y,
          color="#81939f", width=2,
          dash="4 4" if evidence.get("zero_polynomial") is True else None)
    _rule(group, _AXIS_LEFT, axis_y, _AXIS_LEFT + 7, axis_y - 4,
          color="#81939f", width=2)
    _rule(group, _AXIS_LEFT, axis_y, _AXIS_LEFT + 7, axis_y + 4,
          color="#81939f", width=2)
    _rule(group, _AXIS_RIGHT, axis_y, _AXIS_RIGHT - 7, axis_y - 4,
          color="#81939f", width=2)
    _rule(group, _AXIS_RIGHT, axis_y, _AXIS_RIGHT - 7, axis_y + 4,
          color="#81939f", width=2)

    # Draw the selected point only when its certified rank is available.
    if point_x is not None:
        _rule(group, point_x, axis_y - 28, point_x, axis_y + 10,
              color=_POINT, width=2)
        _element(group, "polygon", data_current_coordinate="true",
                 points=f"{point_x - 5:.2f},{axis_y - 29:.2f} "
                        f"{point_x + 5:.2f},{axis_y - 29:.2f} "
                        f"{point_x:.2f},{axis_y - 20:.2f}",
                 fill=_POINT)
        if point_x < 300:
            point_anchor = "start"
        elif point_x > 800:
            point_anchor = "end"
        else:
            point_anchor = "middle"
        _text(group, point_x, axis_y - 39,
              f"current: {evidence.get('point_label', '')}",
              size=13, color=_POINT, weight="600", anchor=point_anchor, limit=64)

    else:
        _text(group, 78, axis_y - 34, "Current coordinate: " + str(evidence.get("point_label", "")),
              size=13, color=_POINT)
    if roots and not root_positions:
        _text(group, 78, axis_y + 30, "The ordered table below gives the separate roots in this dense stack.",
              size=13, color=_MUTED)

    lanes = max(1, math.ceil(len(roots) / 16))
    for lane in range(lanes if root_positions else 0):
        start = lane * 16
        selected = roots[start:start + 16]
        label_positions = _label_positions(root_positions[start:start + 16])
        for local, root in enumerate(selected):
            ordinal = start + local
            tick_x = root_positions[ordinal]
            label_x = label_positions[local]
            label_y = axis_y + 34 + lane * 25
            multiplicity = root.get("multiplicity", "?")
            odd = type(multiplicity) is int and multiplicity % 2 == 1
            _rule(group, tick_x, axis_y - 7, tick_x, axis_y + 8,
                  color=_ACCENT, width=1.5)
            _element(group, "circle", cx=f"{tick_x:.2f}", cy=axis_y,
                     r=3.5, data_root_index=ordinal, fill=_ACCENT if odd else "#ffffff",
                     stroke=_ACCENT, stroke_width=1.5)
            _rule(group, tick_x, axis_y + 10, label_x, label_y - 13,
                  color="#a8bcc5", width=0.8)
            label = _text(group, label_x, label_y, f"r{ordinal + 1}",
                          size=12, color=_ACCENT, weight="700", anchor="middle")
            label.find("title").text = _clean(
                f"r{ordinal + 1} = {root.get('label', '')}; "
                f"multiplicity {multiplicity}. Exact ordinal supplied by the runtime."
            )
    if not roots:
        _text(group, 78, axis_y + 34,
              "Zero polynomial: every coordinate is a zero."
              if evidence.get("zero_polynomial") is True
              else "No isolated real roots in the supplied root list.",
              size=13, color=_MUTED)

    legend_y = axis_y + 38 + lanes * 25
    _text(group, 64, legend_y,
          "Rank spacing is illustrative. The marks encode exact order and equality. Read numerical values from their labels.",
          size=12, color=_MUTED, limit=150)
    table_y = legend_y + 27
    for ordinal, root in enumerate(roots):
        column = ordinal % 2
        row = ordinal // 2
        equal, left_count = evidence.get("point_root_index"), evidence.get("roots_left_of_point")
        order = ("at current" if ordinal == equal else "below current" if type(left_count) is int and ordinal < left_count
                 else "above current" if type(left_count) is int else "")
        text = (
            f"r{ordinal + 1} {order} = {root.get('label', '')}"
            f"   [multiplicity {root.get('multiplicity', '?')}]"
        )
        _text(group, 76 + 488 * column, table_y + row * 25,
              text, size=12, limit=65, mono=True, max_width=460)

    table_rows = math.ceil(len(roots) / 2)
    facts_y = table_y + table_rows * 25 + 15
    variations = evidence.get("sturm_variations", [])
    if isinstance(variations, (list, tuple)) and len(variations) == 2:
        sturm = f"{variations[0]} \u2192 {variations[1]}"
    else:
        sturm = "not supplied"
    crossings = evidence.get("odd_crossings")
    count_label = str(crossings) if type(crossings) is int and crossings >= 0 else "not supplied"
    _text(group, 64, facts_y,
          f"Leading sign: {_symbol(evidence.get('leading_sign'))}     "
          f"Odd crossings to the right: {count_label}     "
          f"Sturm variations: {sturm}",
          size=13, weight="500", limit=138)
    _text(group, 64, facts_y + 24, evidence.get("identity", ""),
          size=12, color=_MUTED, limit=135, mono=True)
    _text(group, 64, facts_y + 54, _proof_line(evidence),
          size=16, weight="600", limit=110)
    return top + height


def _render_fibres(parent, rows, top):
    height = 88 + 36 * len(rows)
    _element(parent, "rect", x=_LEFT, y=top, width=_RIGHT - _LEFT,
             height=height, rx=12, fill="#ffffff", stroke="#d9e1e6")
    _text(parent, 64, top + 30, "EXACT FIBRE COUNTS", size=12,
          color=_ACCENT, weight="700")
    _text(parent, 64, top + 58, "Parameter cell", size=12, color=_MUTED, weight="600")
    _text(parent, 434, top + 58, "Total", size=12, color=_MUTED, weight="600")
    _text(parent, 524, top + 58, "Class counts", size=12, color=_MUTED, weight="600")
    for index, row in enumerate(rows):
        y = top + 86 + index * 36
        _rule(parent, 64, y - 18, 1036, y - 18, color="#edf1f4")
        _text(parent, 64, y, row.get("parameter_cell", ""), size=13, limit=47, mono=True, max_width=348)
        _text(parent, 434, y, row.get("total", ""), size=13, limit=12, mono=True, max_width=74)
        counts = row.get("class_counts", {})
        text = "  \u00b7  ".join(f"{key}: {value}" for key, value in counts.items())
        _text(parent, 524, y, text, size=13, limit=67)
    return top + height


def _assumptions_height(description):
    return 64 + 19 * len(_lines(description, 132))


def _render_assumptions(parent, description, top):
    height = _assumptions_height(description)
    group = _element(parent, "g", aria_label="Source, model and hypotheses")
    ET.SubElement(group, "title").text = _clean(description)
    _element(group, "rect", x=_LEFT, y=top, width=_RIGHT - _LEFT,
             height=height, rx=12, fill="#ffffff", stroke="#d9e1e6")
    _text(group, 64, top + 29, "SOURCE, MODEL AND HYPOTHESES",
          size=12, color=_ACCENT, weight="700")
    for index, line in enumerate(_lines(description, 132)):
        _text(group, 64, top + 55 + index * 19, line,
              size=12, mono=True, limit=132, max_width=972)
    return top + height


def _uniform_height(rows):
    return 132 + 34 * max(1, len(rows))


def _render_uniform(parent, rows, top):
    height = _uniform_height(rows)
    group = _element(parent, "g", aria_label="Global legal-chart coverage")
    _element(group, "rect", x=_LEFT, y=top, width=_RIGHT - _LEFT,
             height=height, rx=12, fill="#ffffff", stroke="#d9e1e6")
    _text(group, 64, top + 29, "GLOBAL LEGAL-CHART COVERAGE",
          size=12, color=_ACCENT, weight="700")
    _text(group, 64, top + 53,
          "Coverage certified by all CAD root stacks, not finite sampling.",
          size=13, weight="600")
    _text(group, 64, top + 76,
          "H = hypotheses; P = claim on the whole chart; — = no claim verdict supplied.",
          size=12, color=_MUTED)
    columns = [(64, "Chart"), (184, "Free coordinates"), (410, "H"),
               (524, "Task signs"), (944, "P")]
    for x, heading in columns:
        _text(group, x, top + 105, heading, size=12, color=_MUTED, weight="600")
    for index, row in enumerate(rows):
        y = top + 133 + index * 34
        _rule(group, 64, y - 18, 1036, y - 18, color="#edf1f4")
        _text(group, 64, y, row.get("chart", ""), size=13, mono=True,
              limit=12, max_width=100)
        _text(group, 184, y, row.get("parameters", ""), size=13, mono=True,
              limit=18, max_width=190)
        h = row.get("hypotheses")
        _text(group, 410, y, "true" if h is True else ("false" if h is False else "—"),
              size=13, max_width=88)
        signs = "(" + ", ".join(_symbol(sign) for sign in row.get("task_signs", [])) + ")"
        _text(group, 524, y, signs, size=13, mono=True, limit=49, max_width=390)
        p = row.get("claim")
        _text(group, 944, y, "true" if p is True else ("false" if p is False else "—"),
              size=13, weight="600", max_width=92)
    if not rows:
        _text(group, 64, top + 133, "No chart records supplied.", size=13, color=_MUTED)
    return top + height


def render_svg(snapshot: dict, path: str) -> None:
    """Write a 1100-pixel-wide SVG of the exact evidence supplied in snapshot."""
    if not isinstance(snapshot, dict):
        raise TypeError("snapshot must be a dictionary")
    evidence = snapshot.get("evidence", [])
    fibres = snapshot.get("fiber_counts", [])
    assumptions = snapshot.get("assumptions", "")
    uniform = snapshot.get("uniform_cells")
    source = "  \u00b7  ".join(
        f"{name} = {value}" for name, value in snapshot.get("source", {}).items()
    )
    views = "  \u00b7  ".join(
        f"{name} = {value}" for name, value in snapshot.get("view_coordinates", {}).items()
    )
    task_lines = []
    verdict = snapshot.get("verdict", {})
    if verdict.get("nonvacuous") is False:
        task_lines.append("Vacuous implication: the legal source and hypotheses hold together nowhere.")
    for key in ("counterexample", "witness"):
        if verdict.get(key) is not None:
            task_lines += _lines("Certified " + key + ": " + json.dumps(verdict[key], ensure_ascii=False))
    if "current_condition" in snapshot:
        task_lines += _lines("Witness condition at this state: " + ("met" if snapshot["current_condition"] else "not met"))
    for axis in snapshot.get("view_axes", []):
        lo, hi = axis["image_window"]
        task_lines += _lines(f'{axis["display"]} = ({axis["scale"]})·{axis["source"]} + ({axis["offset"]}); '
                             f'displayed window [{lo}, {hi}].')
    params = snapshot.get("location", {}).get("parameters")
    if params:
        task_lines += _lines("Open-cell interpolation parameters: " + json.dumps(params, ensure_ascii=False))
    if "value" in snapshot:
        task_lines += _lines("Value of " + snapshot.get("value_expression", "the requested expression") +
                             " at this state: " + (snapshot["value"] if isinstance(snapshot["value"], str) else json.dumps(snapshot["value"], ensure_ascii=False)))
    if "classification" in snapshot:
        task_lines += _lines("At this source state: " + ", ".join(name + " = " + str(value).lower()
                             for name, value in snapshot["classification"].items()))
    if snapshot.get("fiber_parameter") and fibres:
        name = snapshot["fiber_parameter"]
        task_lines += _lines("Fibre at " + name + " = " + str(snapshot["source"][name]) +
                             " (source and hypotheses). " +
                             ("Meets requested count." if fibres[0].get("selected") is True else
                              "Does not meet requested count." if fibres[0].get("selected") is False else ""))
    source_lines = _lines("Source: " + (source or "(no source coordinates)"))
    view_lines = _lines(
        f"Chart {snapshot.get('chart_id', '?')}: "
        + (views or "(no displayed coordinates)")
    )
    note_lines = _lines(snapshot.get("note", ""), 133)
    start = 184 + 20 * (len(source_lines) + len(view_lines) + len(task_lines))
    total = start + sum(_evidence_height(row) + 18 for row in evidence)
    if assumptions:
        total += _assumptions_height(assumptions) + 18
    if not evidence:
        total += 68
    if uniform is not None:
        total += _uniform_height(uniform) + 18
    if fibres:
        total += 88 + 36 * len(fibres) + 18
    total += 32 + 19 * len(note_lines) + 42

    root = ET.Element(
        "svg", {
            "xmlns": "http://www.w3.org/2000/svg",
            "width": str(_WIDTH), "height": str(total),
            "viewBox": f"0 0 {_WIDTH} {total}",
            "role": "img", "aria-labelledby": "proof-title proof-description",
            "font-family": "Inter, ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif",
        }
    )
    ET.SubElement(root, "title", {"id": "proof-title"}).text = _clean(
        snapshot.get("title", "Root-order proof")
    )
    ET.SubElement(root, "desc", {"id": "proof-description"}).text = (
        "Exact root labels, multiplicities, crossing counts and identities support "
        "the supplied sign conclusions. Numerical spacing is illustrative. Root "
        "ordinals preserve the exact order without implying numerical distance."
    )
    _element(root, "rect", x=0, y=0, width=_WIDTH, height=total, fill="#f4f7f9")
    _text(root, _LEFT, 43, snapshot.get("title", "Root-order proof"),
          size=26, weight="650", limit=72)
    _text(root, _LEFT, 69,
          "ROOT-ORDER PROOF  \u00b7  EXACT ORDINALS",
          size=11, color=_MUTED, weight="600", limit=130)
    _rule(root, _LEFT, 85, _RIGHT, 85, color="#d5dfe5")
    _text(root, _LEFT, 109, "CURRENT HYPOTHESES", size=11, color=_MUTED, weight="600")
    _text(root, _LEFT, 133, "met" if snapshot.get("current_hypotheses") is True else "not met",
          size=17, weight="600")
    _text(root, 295, 109, "CLAIM AT THIS STATE", size=11, color=_MUTED, weight="600")
    claim = snapshot.get("current_claim")
    claim_label = "true" if claim is True else ("false" if claim is False else "not asserted")
    _text(root, 295, 133, claim_label, size=17, weight="600")
    _text(root, 575, 109, "THEOREM ON ITS DECLARED DOMAIN",
          size=11, color=_MUTED, weight="600")
    _text(root, 575, 133, snapshot.get("theorem_status", "not supplied"),
          size=16, weight="600", limit=47)
    cursor = 166
    for line in source_lines + view_lines + task_lines:
        _text(root, _LEFT, cursor, line, size=13, color=_MUTED, limit=145, mono=True)
        cursor += 20
    cursor = start
    if assumptions:
        cursor = _render_assumptions(root, assumptions, cursor) + 18
    if not evidence:
        _text(root, _LEFT, cursor + 25, "No root-order evidence supplied.",
              size=16, weight="500")
        cursor += 68
    for index, row in enumerate(evidence):
        cursor = _render_evidence(root, row, index, cursor) + 18
    if uniform is not None:
        cursor = _render_uniform(root, uniform, cursor) + 18
    if fibres:
        cursor = _render_fibres(root, fibres, cursor) + 18
    cursor += 12
    for line in note_lines:
        _text(root, _LEFT, cursor, line, size=13, color=_MUTED, limit=145)
        cursor += 19
    _text(root, _LEFT, total - 23,
          "Inspect full labels in their tooltips. Filled root marks have odd multiplicity; open marks have even multiplicity.",
          size=11, color=_MUTED, limit=155)

    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(root, space="  ")
    destination.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        + ET.tostring(root, encoding="unicode") + "\n",
        encoding="utf-8",
    )
