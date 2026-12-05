#!/usr/bin/env python3
"""Render actual graphical conventions and gate executions from certificates.

The sole mark painter draws equal binary sites.  It receives certificate codes,
or intermediate boards obtained by executing the certificate's NAND program.
It never calls a native operation to obtain a board to paint.  Native operation
tables are used to derive legends and to validate final readback independently.

No private construction values from fixtures.py are imported or inspected.
Native label ordering breaks otherwise equal layout ties; these choices are
documented in the generated HTML and figure-data.json.
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle


INK = "#2166a5"
TEXT = "#172b3a"
MUTED = "#526574"
FRAME = "#aab8c3"
PAPER = "#ffffff"
BLANK = "#f1f5f8"
ACCENT = "#a25a14"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 15,
    "svg.fonttype": "none",
    "axes.unicode_minus": False,
    "savefig.facecolor": PAPER,
})


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def row(mask: int, width: int) -> str:
    return "".join(str((mask >> site) & 1) for site in range(width))


def axes(fig, rect, xlim, ylim):
    ax = fig.add_axes(rect)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    return ax


def label(ax, x, y, text, size=16, color=TEXT, weight="normal", ha="left", va="center"):
    return ax.text(x, y, text, fontsize=size, color=color, fontweight=weight,
                   ha=ha, va=va, linespacing=1.2)


def paint_binary_sites(ax, mask, width, x, y, unit=0.62, emphasis=False):
    """The same painter is used for every source and every intermediate board."""
    require(0 <= mask < (1 << width), "Board does not fit its declared sites")
    for site in range(width):
        marked = (mask >> site) & 1
        ax.add_patch(Rectangle(
            (x + site * unit, y), unit, unit,
            facecolor=INK if marked else BLANK,
            edgecolor=PAPER, linewidth=0.9,
        ))
    ax.add_patch(Rectangle(
        (x, y), width * unit, unit,
        facecolor="none", edgecolor=TEXT if emphasis else FRAME,
        linewidth=2.3 if emphasis else 1.0,
    ))


def site_labels(ax, names, x, y, unit=0.62, size=15):
    for site, name in enumerate(names):
        label(ax, x + (site + 0.5) * unit, y, name, size=size, color=MUTED, ha="center")


def arrow(ax, start, end, color=MUTED, width=1.8):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=15,
                               linewidth=width, color=color))


def save(fig, folder: Path, stem: str) -> dict:
    folder.mkdir(parents=True, exist_ok=True)
    png, svg = folder / f"{stem}.png", folder / f"{stem}.svg"
    fig.savefig(png, dpi=180, bbox_inches="tight", pad_inches=0.16)
    fig.savefig(svg, bbox_inches="tight", pad_inches=0.16,
                metadata={"Creator": "render_figures.py", "Date": None})
    plt.close(fig)
    return {"png": str(png), "svg": str(svg)}


def matching_layouts(certificate: dict, signature: dict[str, int]) -> list[dict]:
    signature_ids = {
        item["id"] for item in certificate["signatures"]
        if {name: operation["truth_table"] for name, operation in item["operations"].items()} == signature
    }
    return [layout for family in certificate["families"] if family["signature"] in signature_ids
            for layout in family["layouts"]]


def native_relation_legends(source: dict, layout: dict, orientation="below") -> list[int]:
    """Find j with h(x) iff f(j,x)=x, or h(x) iff f(x,j)=j."""
    n = len(source["elements"])
    operation = next(item for item in source["operations"] if item["name"] == "f")
    result = []
    for predicate in layout["site_order"]:
        matches = []
        for j in range(n):
            interpreted = 0
            for x in range(n):
                value = operation["table"][j * n + x] == x if orientation == "below" else operation["table"][x * n + j] == j
                interpreted |= int(value) << x
            if interpreted == predicate:
                matches.append(j)
        require(bool(matches), "No native relation explains a displayed predicate")
        result.append(min(matches))
    return result


def choose_lattice_layout(certificate: dict, signature: dict[str, int], orientation="below") -> tuple[dict, list[str]]:
    source = certificate["source"]
    candidates = matching_layouts(certificate, signature)
    require(bool(candidates), "Requested physical signature has no faithful layout")
    chosen = min(candidates, key=lambda item: tuple(native_relation_legends(source, item, orientation)))
    indices = native_relation_legends(source, chosen, orientation)
    return chosen, [source["elements"][index] for index in indices]


def choose_klein_layout(certificate: dict) -> dict:
    names = certificate["source"]["elements"]
    u, v = names.index("u"), names.index("v")
    candidates = matching_layouts(certificate, {"f": 6})
    chosen = min(candidates, key=lambda item: (
        item["source_masks"][u].bit_count() + item["source_masks"][v].bit_count(),
        0 if item["source_masks"][u] == 1 else 1,
        tuple(item["site_order"]),
    ))
    require(chosen["source_masks"][u] == 1 and chosen["source_masks"][v] == 2,
            "Klein tie rule did not choose the advertised generator coordinates")
    return chosen


def execute_from_marks(certificate: dict, layout: dict, operation: str, left_name: str, right_name: str) -> dict:
    source = certificate["source"]
    names = source["elements"]
    left_index, right_index = names.index(left_name), names.index(right_name)
    family = next(item for item in certificate["families"] if any(x["id"] == layout["id"] for x in item["layouts"]))
    signature = next(item for item in certificate["signatures"] if item["id"] == family["signature"])
    program = signature["operations"][operation]["nand_program"]
    width = len(layout["site_order"])
    full = (1 << width) - 1
    registers = [layout["source_masks"][left_index], layout["source_masks"][right_index]]
    trace = []
    for gate_index, (a, b) in enumerate(program["gates"]):
        require(a < len(registers) and b < len(registers), "Invalid physical wire reference")
        value = full ^ (registers[a] & registers[b])
        registers.append(value)
        trace.append({"wire": gate_index + 2, "inputs": [a, b], "mask": value, "row": row(value, width)})
    output = registers[program["output"]]
    inverse = {code: names[index] for index, code in enumerate(layout["source_masks"])}
    require(output in inverse, "Physical result has no native decoding")
    decoded = inverse[output]
    # Validation is deliberately after executing the marks.  The native answer
    # does not supply the board or any intermediate board to the painter.
    table = next(item["table"] for item in source["operations"] if item["name"] == operation)
    require(decoded == names[table[left_index * len(names) + right_index]], "Native readback failed")
    return {
        "layout_id": layout["id"], "operation": operation, "width": width,
        "input_native_ids": [left_name, right_name], "input_masks": registers[:2],
        "input_rows": [row(mask, width) for mask in registers[:2]],
        "program": program, "trace": trace, "output_mask": output,
        "output_row": row(output, width), "decoded_native_id": decoded,
    }


def trace_panel(ax, trace: dict, site_names: list[str], top=7.5, gap=1.03,
                label_x=0.1, board_x=4.5, unit=0.68, show_readback=True):
    width = trace["width"]
    site_labels(ax, site_names, board_x, top + unit + 0.26, unit, size=15)
    entries = [
        (f"wire 0  ·  element {trace['input_native_ids'][0]}", trace["input_masks"][0], False),
        (f"wire 1  ·  element {trace['input_native_ids'][1]}", trace["input_masks"][1], False),
    ]
    for gate in trace["trace"]:
        a, b = gate["inputs"]
        entries.append((f"wire {gate['wire']}  =  NAND({a}, {b})", gate["mask"], gate["wire"] == trace["program"]["output"]))
    for index, (text, mask, final) in enumerate(entries):
        y = top - index * gap
        label(ax, label_x, y + unit / 2, text, size=17, weight="bold" if final else "normal")
        paint_binary_sites(ax, mask, width, board_x, y, unit, emphasis=final)
    if show_readback:
        final_y = top - (len(entries) - 1) * gap
        label(ax, board_x + width * unit + 0.35, final_y + unit / 2,
              f"readback: {trace['decoded_native_id']}", size=17, weight="bold")
    return top - (len(entries) - 1) * gap


def convention_overview(folder: Path, chain: dict, chain_layout: dict, chain_sites: list[str],
                        boolean: dict, boolean_layout: dict, boolean_sites: list[str]) -> dict:
    fig = plt.figure(figsize=(13.4, 8.0))
    fig.text(0.035, 0.96, "The same painter, two derived conventions", fontsize=24, fontweight="bold", color=TEXT)
    left = axes(fig, [0.035, 0.06, 0.44, 0.83], (0, 6.5), (0, 9.6))
    right = axes(fig, [0.52, 0.06, 0.44, 0.83], (0, 6.5), (0, 9.6))
    label(left, 0.1, 9.25, "CHAIN", 19, weight="bold")
    label(left, 0.1, 8.68, "Thresholds form an ordered extent", 16, color=MUTED)
    label(right, 0.1, 9.25, "BOOLEAN ALGEBRA", 19, weight="bold")
    label(right, 0.1, 8.68, "Independent native predicates", 16, color=MUTED)
    board_x, unit = 2.05, 0.66
    site_labels(left, chain_sites, board_x, 8.05, unit)
    site_labels(right, boolean_sites, board_x, 8.05, unit)
    label(left, 0.1, 8.05, "site j", 14, color=MUTED)
    label(right, 0.1, 8.05, "site j", 14, color=MUTED)
    source_names = chain["source"]["elements"]
    order = sorted(range(len(source_names)), key=lambda i: chain_layout["source_masks"][i].bit_length())
    for count, index in enumerate(order):
        y = 6.85 - count * 1.42
        label(left, 0.4, y + unit / 2, source_names[index], 21, weight="bold")
        paint_binary_sites(left, chain_layout["source_masks"][index], 3, board_x, y, unit)
    label(left, 0.1, 1.68, "f: select the longer extent", 17)
    label(left, 0.1, 1.08, "g: select the shorter extent", 17)
    label(left, 0.1, 0.4, "Both rules checked on every native pair.", 14, color=MUTED)
    for index, name in enumerate(boolean["source"]["elements"]):
        y = 7.0 - index * 0.88
        label(right, 0.45, y + unit / 2, name, 20, weight="bold")
        paint_binary_sites(right, boolean_layout["source_masks"][index], 3, board_x, y, unit)
    return save(fig, folder, "01-derived-conventions")


def boolean_trace_figure(folder: Path, trace: dict, sites: list[str]) -> dict:
    fig = plt.figure(figsize=(12.5, 6.5))
    fig.text(0.035, 0.95, "Compute native g(a, f) from the marks", fontsize=24, fontweight="bold", color=TEXT)
    fig.text(0.035, 0.88, "One physical rule: each NAND output is blank exactly where both inputs are marked.",
             fontsize=15, color=MUTED)
    ax = axes(fig, [0.035, 0.08, 0.93, 0.72], (0, 11), (0, 5.2))
    trace_panel(ax, trace, sites, top=3.95, gap=1.03, board_x=4.6, unit=0.69, show_readback=False)
    label(ax, 7.22, 1.22, "Read the marked site: g", 18, weight="bold")
    return save(fig, folder, "02-boolean-nand-trace")


def klein_trace_figure(folder: Path, trace: dict) -> dict:
    fig = plt.figure(figsize=(12.4, 8.0))
    fig.text(0.035, 0.95, "The group operation derives a cancellation rule", fontsize=23, fontweight="bold", color=TEXT)
    fig.text(0.035, 0.89, "Native f(u, w): the same NAND substrate now compiles to four gates.",
             fontsize=16, color=MUTED)
    fig.text(0.035, 0.84, "Site x is true on {u, w}; site y is true on {v, w}.",
             fontsize=14, color=MUTED)
    ax = axes(fig, [0.035, 0.05, 0.93, 0.74], (0, 10.8), (0, 7.4))
    trace_panel(ax, trace, ["x", "y"], top=6.05, gap=1.0, board_x=4.55, unit=0.82)
    return save(fig, folder, "03-klein-nand-trace")


def faithful_and_quotient(folder: Path, boolean: dict, layout: dict, sites: list[str]) -> tuple[dict, dict]:
    source = boolean["source"]
    names = source["elements"]
    a = names.index("a")
    codes = layout["source_masks"]
    full = (1 << len(sites)) - 1
    # Derive the alternate layout by code complementation, then demand an exact
    # match to one of the independently synthesized dual layouts.
    negatives = [full ^ code for code in codes]
    candidates = matching_layouts(boolean, {"f": 8, "g": 14})
    negative_layout = next(item for item in candidates if item["source_masks"] == negatives)
    preimage = [index for index, code in enumerate(codes) if code & 1]
    require([names[index] for index in preimage] == ["a", "c", "d", "e"], "Wrong feature preimage")
    fig = plt.figure(figsize=(13.2, 8.1))
    fig.text(0.035, 0.96, "A faithful change of convention and a lossy question", fontsize=23, fontweight="bold", color=TEXT)
    ax = axes(fig, [0.035, 0.05, 0.93, 0.84], (0, 12.6), (0, 8.0))
    label(ax, 0.15, 7.75, "FULL NATIVE MEMBER", 16, color=MUTED, weight="bold")
    label(ax, 0.2, 6.9, "a", 23, weight="bold")
    site_labels(ax, sites, 1.0, 7.47, 0.78)
    paint_binary_sites(ax, codes[a], 3, 1.0, 6.5, 0.78, emphasis=True)
    arrow(ax, (3.75, 6.9), (6.28, 6.9))
    label(ax, 5.0, 7.42, "complement every site", 16, ha="center")
    label(ax, 6.65, 6.9, "a", 23, weight="bold")
    site_labels(ax, sites, 7.45, 7.47, 0.78)
    paint_binary_sites(ax, negatives[a], 3, 7.45, 6.5, 0.78, emphasis=True)
    label(ax, 7.45, 5.95, "Same native member", 16, color=MUTED)
    arrow(ax, (2.16, 6.15), (2.16, 4.35))
    label(ax, 0.18, 5.25, "retain only", 15, color=MUTED)
    label(ax, 0.18, 4.77, "one site", 15, color=MUTED)
    label(ax, 0.15, 3.9, "QUOTIENT ANSWER", 16, color=MUTED, weight="bold")
    paint_binary_sites(ax, 1, 1, 1.77, 2.37, 0.78, emphasis=True)
    label(ax, 2.17, 1.8, "f(e, x) = x", 16, ha="center")
    arrow(ax, (3.35, 2.76), (6.15, 2.76))
    label(ax, 4.75, 3.22, "all compatible members", 15, ha="center")
    for count, index in enumerate(preimage):
        y = 4.15 - count * 1.03
        label(ax, 6.6, y + 0.39, names[index], 21, weight="bold")
        paint_binary_sites(ax, negatives[index], 3, 7.45, y, 0.78)
    label(ax, 7.45, 0.35, "First site: blank in all four.", 14, color=MUTED)
    output = save(fig, folder, "04-faithful-and-quotient")
    return output, {
        "positive_layout_id": layout["id"], "dual_layout_id": negative_layout["id"],
        "same_native_id": "a", "positive_row": row(codes[a], 3), "dual_row": row(negatives[a], 3),
        "quotient_predicate": "f(e,x)=x", "quotient_value": 1,
        "preimage": [names[index] for index in preimage],
        "dual_preimage_rows": {names[index]: row(negatives[index], 3) for index in preimage},
    }


def m3_figure(folder: Path, certificate: dict, layout: dict, sites: list[str], trace: dict) -> dict:
    fig = plt.figure(figsize=(13.5, 7.4))
    fig.text(0.035, 0.95, "A changed use admits a convention", fontsize=23, fontweight="bold", color=TEXT)
    fig.text(0.035, 0.89, "M₃ with f alone: each site states x ≤ the indicated native atom.", fontsize=16, color=MUTED)
    left = axes(fig, [0.035, 0.07, 0.35, 0.75], (0, 5.7), (0, 7.7))
    right = axes(fig, [0.43, 0.07, 0.53, 0.75], (0, 8.7), (0, 7.7))
    label(left, 0.1, 7.25, "DISCOVERED CODES", 16, weight="bold")
    site_labels(left, sites, 1.25, 6.55, 0.72)
    for index, name in enumerate(certificate["source"]["elements"]):
        y = 5.45 - index * 1.05
        label(left, 0.25, y + 0.36, name, 20, weight="bold")
        paint_binary_sites(left, layout["source_masks"][index], 3, 1.25, y, 0.72)
    label(right, 0.0, 7.25, "EXECUTE f(p, q)", 16, weight="bold")
    trace_panel(right, trace, sites, top=5.45, gap=1.05, label_x=0,
                board_x=4.35, unit=0.63, show_readback=False)
    label(right, 4.35, 1.5, "Blank decodes to s.", 16, weight="bold")
    label(right, 0.0, 0.35, "No faithful family was found for both f and g.", 14, color=MUTED)
    return save(fig, folder, "05-m3-restricted-use")


def klein_alternatives(folder: Path, certificate: dict, layout: dict) -> tuple[dict, dict]:
    first, second = layout["site_order"]
    parity = first ^ second
    candidates = matching_layouts(certificate, {"f": 6})
    alternative = next(item for item in candidates if item["site_order"] == [parity, second])
    third = next(item for item in candidates if item["site_order"] == [first, parity])
    names = certificate["source"]["elements"]
    questions = {"x": first, "y": second, "p": parity}

    def inspections(selected, predicate):
        answers = [(predicate >> index) & 1 for index in range(len(names))]
        if len(set(answers)) == 1:
            return 0
        for site in range(2):
            branches = [{answers[index] for index, mask in enumerate(selected["source_masks"])
                         if ((mask >> site) & 1) == bit} for bit in (0, 1)]
            if all(len(branch) <= 1 for branch in branches):
                return 1
        return 2

    selected_views = {"I": layout, "II": alternative, "III": third}
    costs = {name: {question: inspections(selected, predicate)
                    for question, predicate in questions.items()}
             for name, selected in selected_views.items()}
    require([tuple(costs[name].values()) for name in selected_views]
            == [(1, 1, 2), (2, 1, 1), (1, 2, 1)], "Wrong three-question inspection profiles")
    complete_costs = [
        {"layout_id": item["id"], "cost_vector": [inspections(item, predicate) for predicate in questions.values()]}
        for family in certificate["families"] for item in family["layouts"]
    ]
    require(len(complete_costs) == 12, "Klein comparison omitted an emitted layout")
    require({tuple(item["cost_vector"]) for item in complete_costs}
            == {(1, 1, 2), (2, 1, 1), (1, 2, 1)}, "An omitted layout changes the three-question frontier")
    require([row(mask, 2) for mask in third["source_masks"]] == ["00", "11", "01", "10"],
            "Wrong third-basis native codes")

    fig = plt.figure(figsize=(15.0, 8.4))
    fig.text(0.035, 0.95, "Three faithful portrayals, three native questions", fontsize=23, fontweight="bold", color=TEXT)
    fig.text(0.035, 0.89, "p = x XOR y. The cost table compares all emitted minimum-site layouts.",
             fontsize=16, color=MUTED)
    left = axes(fig, [0.035, 0.24, 0.28, 0.59], (0, 4.5), (0, 6.2))
    middle = axes(fig, [0.355, 0.24, 0.28, 0.59], (0, 4.5), (0, 6.2))
    right = axes(fig, [0.675, 0.24, 0.28, 0.59], (0, 4.5), (0, 6.2))
    for ax, title, selected, headers in [
        (left, "PORTRAYAL I", layout, ["x", "y"]),
        (middle, "PORTRAYAL II", alternative, ["p", "y"]),
        (right, "PORTRAYAL III", third, ["x", "p"]),
    ]:
        label(ax, 0.15, 5.95, title, 18, weight="bold")
        site_labels(ax, headers, 1.4, 5.3, 0.70, 15)
        for index, name in enumerate(names):
            y = 4.3 - index * 1.02
            label(ax, 0.35, y + 0.35, name, 21, weight="bold")
            paint_binary_sites(ax, selected["source_masks"][index], 2, 1.4, y, 0.70)
    table_axes = fig.add_axes([0.08, 0.065, 0.84, 0.19])
    table_axes.axis("off")
    table = table_axes.table(
        cellText=[
            ["Track position 0: x", costs["I"]["x"], costs["II"]["x"], costs["III"]["x"]],
            ["Track position 2: y", costs["I"]["y"], costs["II"]["y"], costs["III"]["y"]],
            ["Permutation parity: p", costs["I"]["p"], costs["II"]["p"], costs["III"]["p"]],
        ],
        colLabels=["Native question", "I", "II", "III"],
        colWidths=[0.58, 0.14, 0.14, 0.14], cellLoc="center", loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(14)
    table.scale(1, 1.55)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor(FRAME)
        cell.set_linewidth(0.6)
        cell.set_text_props(color=TEXT, weight="bold" if r == 0 else "normal")
        cell.set_facecolor(BLANK if r == 0 else PAPER)
        if c == 0:
            cell.set_text_props(ha="left")
    fig.text(0.035, 0.025, "Worst-case site inspections. The native ID is hidden; gate and decoding costs are separate.",
             fontsize=14, color=MUTED)
    output = save(fig, folder, "06-klein-faithful-alternatives")
    return output, {
        "first_layout_id": layout["id"], "second_layout_id": alternative["id"],
        "third_layout_id": third["id"],
        "first_site_order": layout["site_order"], "second_site_order": alternative["site_order"],
        "third_site_order": third["site_order"],
        "native_question_true_sets": {"x": ["u", "w"], "y": ["v", "w"], "p": ["u", "v"]},
        "coordinate_inspections": costs,
        "question_order": ["track_position_0", "track_position_2", "permutation_parity"],
        "all_emitted_layout_inspection_vectors": complete_costs,
        "two_question_restriction": "For track position 0 and parity alone, the III cost class attains (1,1) and dominates I/II.",
        "scope": "Inspections only; physical combination gates and finding/decoding costs are separate.",
        "basis_change_scope": "Semantic bijection only; implementation requires an additional cross-site action or native decoding and re-encoding. No pointwise gate implementation of this basis change is claimed.",
    }


def embedded_svg(path: Path, accessible_label: str, prefix: str) -> str:
    source = path.read_text(encoding="utf-8")
    source = source[source.index("<svg"):]
    # Standalone matplotlib SVGs repeat group IDs.  Prefix every ID and internal
    # reference so the combined HTML has one unambiguous document-wide ID space.
    identifiers = set(re.findall(r'\bid="([^"]+)"', source))
    for identifier in sorted(identifiers, key=len, reverse=True):
        replacement = prefix + "-" + identifier
        source = source.replace(f'id="{identifier}"', f'id="{replacement}"')
        source = source.replace(f'url(#{identifier})', f'url(#{replacement})')
        source = source.replace(f'href="#{identifier}"', f'href="#{replacement}"')
    return source.replace("<svg ", f'<svg role="img" aria-label="{html.escape(accessible_label, quote=True)}" ', 1)


def write_html(directory: Path, figures: list[dict]) -> Path:
    sections = []
    for index, entry in enumerate(figures, 1):
        sections.append(
            f'<section id="figure-{index}"><h2>{html.escape(entry["heading"])}</h2>'
            + embedded_svg(Path(entry["svg"]), entry["heading"], f"diagram-{index}")
            + '<div class="caption">' + entry["caption"] + '</div></section>'
        )
    document = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Q128-02 · Derived graphical conventions</title>
<style>
:root{color-scheme:light;font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:#172b3a;background:#edf2f6}
body{margin:0}main{max-width:1180px;margin:0 auto;padding:35px 24px 70px}header{padding:8px 4px 20px}h1{font-size:34px;line-height:1.2;margin:0 0 16px}header p{font-size:18px;line-height:1.55;max-width:1000px}h2{font-size:24px;line-height:1.25;margin:0 0 16px}
section{background:#fff;border:1px solid #d3dde5;border-radius:8px;margin:25px 0;padding:25px}svg{display:block;width:100%;height:auto;max-width:100%;overflow:visible}.caption{font-size:17px;line-height:1.6;max-width:1040px}.caption p{margin:14px 0 0}.caption code,header code,footer code{font-size:.94em;background:#f0f4f7;border-radius:3px;padding:1px 4px}.legend{display:inline-block;width:15px;height:15px;vertical-align:-2px;background:#2166a5;border:1px solid #aab8c3;margin-right:6px}.blank{background:#f1f5f8}footer{font-size:15px;line-height:1.6;padding:10px 4px;color:#526574}@media(max-width:650px){main{padding:20px 10px}section{padding:14px}h1{font-size:28px}.caption{font-size:16px}}@media print{body{background:#fff}main{padding:0}section{break-inside:avoid;border:0;padding:10px 0}svg{max-height:78vh}h1{font-size:25px}}
</style></head><body><main><header>
<h1>Derived graphical conventions: actual figures and readings</h1>
<p>Every board below is painted by the same routine: one equal rectangle per binary site. The source-specific site meanings, codes, and operation programs come from the synthesis certificates. Native answers are read from boards produced by the displayed physical steps.</p>
<p><span class="legend"></span>marked&nbsp;&nbsp; <span class="legend blank"></span>blank. A frame identifies the available sites; it is not a native mark. Site zero is on the left. NAND makes a site blank exactly when both input sites are marked.</p>
</header>""" + "\n".join(sections) + """
<footer>Reproduction: run <code>python render_figures.py</code> beside the source certificates and <code>independent-results.json</code>. The renderer reads no private fixture bit assignment. It finds native legends by exhaustive relation tests, executes certificate NAND programs on the input boards, and checks native readback after execution. SVGs are embedded here; this file has no external assets or scripts. Complete selected layouts and gate traces are recorded in <code>figures/figure-data.json</code>.</footer>
</main></body></html>"""
    target = directory / "Q128-02-figures.html"
    target.write_text(document, encoding="utf-8")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    directory = args.directory
    folder = directory / "figures"
    certificates = {
        name: load(directory / filename)
        for name, filename in {
            "chain": "chain4-certificate.json", "boolean": "boolean3-certificate.json",
            "klein": "klein4-certificate.json", "m3": "m3-f-certificate.json",
            "m3_both": "m3-certificate.json",
        }.items()
    }
    independent = load(directory / "independent-results.json")
    chain_layout, chain_sites = choose_lattice_layout(certificates["chain"], {"f": 14, "g": 8})
    boolean_layout, boolean_sites = choose_lattice_layout(certificates["boolean"], {"f": 14, "g": 8})
    require(boolean_sites == ["e", "g", "h"], "Native-ID layout tie convention changed")
    expected = independent["boolean_figure_and_selection_probes"]["positive_rows"]
    require({name: row(boolean_layout["source_masks"][i], 3) for i, name in enumerate(certificates["boolean"]["source"]["elements"])} == expected,
            "Certificate and independent Boolean codes disagree")
    boolean_trace = execute_from_marks(certificates["boolean"], boolean_layout, "g", "a", "f")
    klein_layout = choose_klein_layout(certificates["klein"])
    klein_trace = execute_from_marks(certificates["klein"], klein_layout, "f", "u", "w")
    m3_layout, m3_sites = choose_lattice_layout(certificates["m3"], {"f": 8}, "above")
    m3_trace = execute_from_marks(certificates["m3"], m3_layout, "f", "p", "q")
    require(certificates["m3_both"]["coverage"]["no_faithful_family"], "Both-operation M3 refusal is missing")
    figures = []
    figures.append({
        **convention_overview(folder, certificates["chain"], chain_layout, chain_sites,
                              certificates["boolean"], boolean_layout, boolean_sites),
        "heading": "1. Ordered extent versus independent marks",
        "caption": "<p>A site labelled <code>j</code> states the derived native predicate <code>f(j,x)=x</code>. The renderer finds each label by testing the native operation table; it does not receive atom or threshold labels as input. For the chain, the three predicates are linearly ordered by implication, and minimum occupied extent orders them into left prefixes. Every native value is therefore identified by its extent.</p><p>The Boolean source yields independent predicates. All eight combinations occur. Choosing the longer input is insufficient: the boards with only the first site and only the second site marked have a join with both sites marked. The six Boolean site orders have equal extent cost; this figure breaks that symmetry by increasing native index of the predicate parameter, giving <code>e,g,h</code>.</p>",
    })
    figures.append({
        **boolean_trace_figure(folder, boolean_trace, boolean_sites),
        "heading": "2. Recover a native result and witness from the marks",
        "caption": "<p>The inputs are the actual figures of native elements <code>a</code> and <code>f</code>. Execute each displayed NAND gate site by site. The first gate marks the complement of their common sites; the second complements that intermediate board. The final board has only the site labelled native element <code>g</code> marked.</p><p>The learned legend therefore supplies the native witness <code>g</code>. Under this certified positive convention, the result is the meet of the inputs. No native answer was used to paint an intermediate or final board.</p>",
    })
    figures.append({
        **klein_trace_figure(folder, klein_trace),
        "heading": "3. The same physical gate derives cancellation for a different source",
        "caption": "<p>The Klein-group table produces a different physical program: four NAND gates implement XOR. Execute the displayed wires. A site marked in both input boards is blank in the result; a site marked in exactly one is marked. The final board decodes to native element <code>v</code>.</p><p>The XOR signature has three minimum two-predicate bases; the XNOR signature contributes three more. This figure chooses an XOR basis minimizing the total ink of native elements <code>u</code> and <code>v</code>, then conventionally places the mark for <code>u</code> first. This tie rule is additional display order, not a native law.</p>",
    })
    faithful_files, faithful_data = faithful_and_quotient(folder, certificates["boolean"], boolean_layout, boolean_sites)
    figures.append({
        **faithful_files,
        "heading": "4. Changing a faithful portrayal differs from forgetting information",
        "caption": "<p>The top path complements all sites and preserves the native member <code>a</code>. Its target is an independently certified negative convention, with each mark stating the absence of the corresponding positive predicate.</p><p>The lower path deliberately discards the full-member selection and retains only <code>f(e,x)=x</code>. This quotient answer has four native preimages: <code>a,c,d,e</code>. In the negative convention their first sites are all blank; the other sites remain unresolved. If the original full selection were retained, only <code>a</code> would survive. Collapsing these two transports would incorrectly treat a one-site answer as a complete native value.</p>",
    })
    figures.append({
        **m3_figure(folder, certificates["m3"], m3_layout, m3_sites, m3_trace),
        "heading": "5. A changed use changes what the convention warrants",
        "caption": "<p>For the nondistributive five-element diamond, no separating scalar-predicate family preserves both native operations in this language. Restricting the use to <code>f</code> yields a faithful negative convention. The displayed sites state <code>f(x,j)=j</code>, or <code>x≤j</code>, for native atoms <code>p,q,r</code>.</p><p>Starting with the actual figures of <code>p</code> and <code>q</code>, two NAND gates produce the blank board. The code table decodes blank as native top <code>s</code>. This validates their join. It supplies no warrant for applying the same rule to the omitted native operation <code>g</code>.</p>",
    })
    alternative_files, alternative_data = klein_alternatives(folder, certificates["klein"], klein_layout)
    figures.append({
        **alternative_files,
        "heading": "6. Compare the complete emitted family on three native questions",
        "caption": "<p>All three columns depict the same four native group members. With <code>p=x XOR y</code>, the bases are I=<code>(x,y)</code>, II=<code>(p,y)</code>, and III=<code>(x,p)</code>. All bases and their native multiplication programs are certified. Across all twelve emitted minimum-site layouts, the three-question inspection vectors are exactly <code>(1,1,2)</code>, <code>(2,1,1)</code>, and <code>(1,2,1)</code>. These three vectors are incomparable.</p><p>The native questions use the separately declared action in which <code>u</code> swaps positions 0 and 1, <code>v</code> swaps positions 2 and 3, and <code>w</code> performs both swaps. Thus <code>x</code> tracks position 0, <code>y</code> tracks position 2, and <code>p</code> gives permutation parity. Their true sets are respectively <code>{u,w}</code>, <code>{v,w}</code>, and <code>{u,v}</code>.</p><p><strong>If only tracking position 0 and reading parity are requested, the III cost class wins with <code>(1,1)</code>.</strong> I and II do not form the frontier for that two-question brief. Including the third native question is what produces the displayed three-way tradeoff. This frontier is conditional on the minimum two-site requirement: allowing the redundant three-site code <code>(x,y,p)</code> makes all three questions readable in one site inspection each.</p><p>Matching native identifiers derives same-member correspondences between the bases. Changing a basis combines two sites. Its implementation requires an additional cross-site action or a native decoding and re-encoding route, with its own cost. The allowed pointwise NAND gates do not implement these basis changes by themselves.</p><p>For the inspection comparison, the selected input is an <strong>unlabeled strip</strong> whose convention is known. Its native identifier is hidden. The labeled tables above explain the codebook; they are not the query input. Only inspections of individually selected sites reveal the selected value. Whole-strip matching and native-action lookup are not free observations. Gate execution, finding the convention, and native decoding have separate costs.</p>",
    })
    data = {
        "provenance": "Source masks from synthesis certificates; intermediate masks only from executing NAND gates.",
        "chain_layout_id": chain_layout["id"], "chain_site_native_legends": chain_sites,
        "boolean_layout_id": boolean_layout["id"], "boolean_site_native_legends": boolean_sites,
        "boolean_nand_trace": boolean_trace, "klein_nand_trace": klein_trace,
        "faithful_and_quotient": faithful_data, "m3_nand_trace": m3_trace,
        "m3_site_native_legends": m3_sites, "klein_alternative_portrayals": alternative_data,
        "figures": [{key: value for key, value in item.items() if key != "caption"} for item in figures],
    }
    (folder / "figure-data.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    html_path = write_html(directory, figures)
    print(json.dumps({"html": str(html_path), "figures": data["figures"], "figure_data": str(folder / "figure-data.json")}, indent=2))


if __name__ == "__main__":
    main()
