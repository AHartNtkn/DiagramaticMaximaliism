#!/usr/bin/env python3
"""Render the Q128-03 evidence with one generic binary-incidence painter.

No arguments: read certificates/<stem>.json, write SVG/PNG figures, a
self-contained HTML gallery, figure-data.json, and an exhaustive JS-reader
verification. Explanatory arrangement is authored; table keys and membership
bits are read mechanically from the compiler's emitted incidence tables.
"""

from __future__ import annotations

from copy import deepcopy
from html import escape
from itertools import product
from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import textwrap
import xml.etree.ElementTree as ET

from family_synthesis import plan_edits


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures"
INK = "#172b3a"
MUTED = "#536979"
GRID = "#bdcad2"
SELECT = "#c45d12"
FOCUS = "#078a94"
RED = "#a62e3b"
PAPER = "#ffffff"
PALE = "#f2f6f8"
FONT = "DejaVu Sans, sans-serif"
MONO = "DejaVu Sans Mono, monospace"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fmt(row):
    return "(" + ", ".join(display_key(value) for value in row) + ")"


def display_key(value):
    """Reversibly print native string keys; preserve plain fresh-case labels.

    Plain keys use a restricted ASCII alphabet with single internal spaces.
    Everything else is an escaped JSON string literal. Explicit tuple keys
    use a JSON array, so a literal native string that resembles a tuple is
    distinguished by its outer string quotation marks.
    """
    if isinstance(value, (list, tuple)):
        return json.dumps(list(value), ensure_ascii=True, separators=(",", ":")).replace(" ", "\\u0020")
    text = str(value)
    if (text and text == text.strip() and "  " not in text
            and re.fullmatch(r"[A-Za-z0-9 _./:+-]+", text)):
        return text
    return json.dumps(text, ensure_ascii=True).replace(" ", "\\u0020")


def verify_key_rendering():
    cases = ["", " ", "  ", "\n", "\t", "\r", "a", " a", "a ", "a b", "a  b",
             "a\nb", "a\tb", "1", '"1"', "\\n", '"\\n"', "a,b", "(a)", "[]", "a|b",
             "a\x00b", "a\u200bb", 'a"b', "a\\b", "é", "e\u0301", "\\u00e9", "<a&b>", "a\u00a0b"]
    printed = [display_key(value) for value in cases]
    assert len(set(printed)) == len(cases)
    decoded = [json.loads(value) if value.startswith('"') else value for value in printed]
    assert decoded == cases
    tuple_cases = [["1", "2"], ["a,b", "c"], ["a", "b,c"], [""], ["\n", "é"]]
    assert [json.loads(display_key(row)) for row in tuple_cases] == tuple_cases
    assert not (set(printed) & {display_key(row) for row in tuple_cases})
    all_keys = cases + tuple_cases
    sample = Canvas(900, 150 + len(all_keys) * 30, "Key roundtrip check", "Synthetic strings and tuple keys.")
    spec = {"id": "key-roundtrip", "row_title": "key", "column_title": "membership",
            "row_keys": all_keys, "col_keys": ["site"], "marks": [[1] for _ in all_keys],
            "cell_tuples": [[[key]] for key in all_keys]}
    paint_incidence(sample, spec, 500, 100, 80, 30)
    parsed = ET.fromstring(sample.svg())
    svg_labels = [node.text for node in parsed.iter() if node.tag.endswith("}text")
                  and node.get("text-anchor") == "end" and node.get("x") == "487"]
    assert svg_labels == [display_key(key) for key in all_keys]
    assert all(not any(char in label for char in "\n\r\t") and "  " not in label for label in svg_labels)
    assert [json.loads(label) if label.startswith(('"', '[')) else label for label in svg_labels] == all_keys
    return {"verified": True, "distinct_native_string_keys": len(cases), "explicit_tuple_keys": len(tuple_cases),
            "actual_svg_label_roundtrips": len(all_keys), "svg_whitespace_collisions_excluded": True,
            "string_key_rule": "Safe ASCII keys denote themselves. Other native strings are escaped JSON string literals. Tuple keys are JSON arrays of native strings.",
            "printed_and_original_keys": [{"native": a, "printed": b} for a, b in zip(cases, printed)]}


def xml(value):
    return escape(str(value), quote=True)


class Canvas:
    def __init__(self, width, height, title, description):
        self.width, self.height = width, height
        self.title, self.description = title, description
        self.items, self.tables, self.text_labels = [], [], []
        self.rect(0, 0, width, height, PAPER)

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=1, radius=0, extra=""):
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def line(self, x1, y1, x2, y2, stroke=GRID, sw=1, extra=""):
        self.items.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def circle(self, x, y, r, fill=INK, stroke="none", sw=1, extra=""):
        self.items.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def text(self, x, y, value, size=18, fill=INK, weight=400, anchor="start", mono=False, extra=""):
        self.text_labels.append(str(value))
        self.items.append(f'<text x="{x}" y="{y}" font-family="{MONO if mono else FONT}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}" {extra}>{xml(value)}</text>')

    def lines(self, x, y, values, size=18, gap=27, fill=INK, mono=False):
        for j, value in enumerate(values):
            self.text(x, y + j * gap, value, size, fill, mono=mono)

    def paragraph(self, x, y, value, width=65, size=18, gap=27, fill=INK):
        lines = textwrap.wrap(value, width=width, break_long_words=False)
        self.lines(x, y, lines, size, gap, fill)
        return y + len(lines) * gap

    def header(self, number, title, subtitle):
        self.text(36, 43, number + "  /  " + title, 27, weight=700)
        self.text(36, 78, subtitle, 17, MUTED)
        self.line(36, 99, self.width - 36, 99)

    def legend(self, y, x=38):
        self.circle(x + 7, y - 5, 5)
        self.text(x + 23, y, "marked incidence", 15)
        self.rect(x + 205, y - 16, 20, 20, PAPER, GRID)
        self.text(x + 234, y, "blank incidence", 15)
        self.circle(x + 430, y - 6, 12, "none", SELECT, 2.6)
        self.text(x + 449, y, "selection / queried value", 15)
        self.rect(x + 718, y - 18, 24, 24, "none", FOCUS, 2, extra='stroke-dasharray="4 2"')
        self.text(x + 752, y, "distinguished focus", 15)

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '
                + f'{self.width} {self.height}" width="{self.width}" height="{self.height}" role="img">'
                + f'<title>{xml(self.title)}</title><desc>{xml(self.description)}</desc>'
                + "\n".join(self.items) + "</svg>")


def paint_incidence(canvas, spec, x, y, cell=51, row_height=None, selected=(), focus=(), pin_columns=(), dim=False):
    """The sole membership painter: arbitrary finite row/column keys + bitmap.

    A site is blank or bears one filled dot. Outlined rings and dashed frames
    are separate overlays; they never replace or recolor the membership dot.
    The same function paints native-coordinate grids, tuple lists, witness
    incidences, argument rows, and the interactive boards.
    """
    row_height = row_height or cell
    row_keys, col_keys = spec["row_keys"], spec["col_keys"]
    marks, cell_tuples = spec["marks"], spec["cell_tuples"]
    assert len(marks) == len(row_keys) == len(cell_tuples)
    assert all(len(row) == len(col_keys) for row in marks)
    assert all(bit in (0, 1) for row in marks for bit in row)
    selected, focus = set(selected), set(focus)
    canvas.items.append(f'<g data-table-id="{xml(spec["id"])}"' + (' opacity="0.38"' if dim else '') + '>')
    canvas.text(x, y - 77, spec.get("title", ""), 19, weight=700)
    if spec.get("groups"):
        for name, start, length in spec["groups"]:
            canvas.text(x + (start + length / 2) * cell, y - 42, display_key(name), 17, anchor="middle", mono=True)
            canvas.line(x + start * cell + 5, y - 31, x + (start + length) * cell - 5, y - 31, GRID)
    else:
        canvas.text(x + len(col_keys) * cell / 2, y - 42, display_key(spec.get("column_title", "")), 17, anchor="middle", mono=True)
    canvas.text(x - 14, y - 42, display_key(spec.get("row_title", "")), 16, anchor="end", mono=True)
    for j, label in enumerate(col_keys):
        canvas.text(x + (j + .5) * cell, y - 11, display_key(label), 16, anchor="middle", mono=True)
        if j in pin_columns:
            canvas.line(x + j * cell + 9, y - 4, x + (j + 1) * cell - 9, y - 4, SELECT, 4)
    for i, label in enumerate(row_keys):
        canvas.text(x - 13, y + (i + .5) * row_height + 5, display_key(label), 15, anchor="end", mono=True)
        for j, bit in enumerate(marks[i]):
            left, top = x + j * cell, y + i * row_height
            cx, cy = left + cell / 2, top + row_height / 2
            meaning = xml(json.dumps(cell_tuples[i][j], separators=(",", ":")))
            canvas.items.append(f'<g class="incidence-site" data-table-id="{xml(spec["id"])}" data-tuple="{meaning}" data-mark="{bit}">')
            canvas.rect(left, top, cell, row_height, PAPER, GRID, .9)
            if bit:
                canvas.circle(cx, cy, min(cell, row_height) * .105)
            if (i, j) in focus:
                canvas.rect(left + 4, top + 4, cell - 8, row_height - 8, "none", FOCUS, 2,
                            extra='class="focus-marker" stroke-dasharray="4 2"')
            canvas.circle(cx, cy, min(cell, row_height) * .36, "none", SELECT, 2.4,
                          extra='class="selection-marker" style="display:' + ('inline' if (i, j) in selected else 'none') + '"')
            canvas.items.append("</g>")
    for _, start, _ in spec.get("groups", [])[1:]:
        canvas.line(x + start * cell, y - 31, x + start * cell, y + len(row_keys) * row_height, MUTED, 1.9)
    canvas.items.append("</g>")
    canvas.tables.append({
        "id": spec["id"], "title": spec.get("title", ""),
        "row_keys": row_keys, "column_keys": col_keys, "groups": spec.get("groups", []),
        "membership_bits": marks, "decoded_site_keys": cell_tuples,
        "selected_sites": sorted(map(list, selected)), "focus_sites": sorted(map(list, focus)),
        "pin_columns": list(pin_columns), "sites": len(row_keys) * len(col_keys),
        "marked_sites": sum(sum(row) for row in marks),
        "native_headers": spec.get("native_headers", 0),
        "witness_headers": spec.get("witness_headers", 0),
        "row_keys_printed": len(row_keys), "column_keys_printed": len(col_keys), "dimmed": dim,
        "printed_row_keys": [display_key(k) for k in row_keys],
        "printed_column_keys": [display_key(k) for k in col_keys],
        "row_key_characters_printed": sum(len(display_key(k)) for k in row_keys),
        "column_key_characters_printed": sum(len(display_key(k)) for k in col_keys),
        "group_header_characters_printed": sum(len(display_key(name)) for name, _, _ in spec.get("groups", [])),
        "focus_marker_count": len(focus), "selection_marker_count": len(selected),
    })


def native_table(chart, variables):
    domains = {v["name"]: v["values"] for v in variables}
    lookup = {tuple(row): mark for row, mark in zip(chart["tuples"], chart["marks"])}
    if len(chart["scope"]) == 2:
        a, b = chart["scope"]
        rows, cols = domains[a], domains[b]
        tuples = [[list((x, y)) for y in cols] for x in rows]
        return {"id": chart["id"], "title": display_key(a) + " × " + display_key(b),
                "row_title": a, "column_title": b, "row_keys": rows, "col_keys": cols,
                "marks": [[lookup[tuple(t)] for t in row] for row in tuples],
                "cell_tuples": tuples, "native_headers": 2}
    return {"id": chart["id"], "title": " / ".join(display_key(name) for name in chart["scope"]),
            "row_title": "tuple", "column_title": "extends",
            "row_keys": [list(t) for t in chart["tuples"]], "col_keys": ["yes"],
            "marks": [[m] for m in chart["marks"]],
            "cell_tuples": [[t] for t in chart["tuples"]], "native_headers": len(chart["scope"])}


def native_cells(spec, chart, assignment, names):
    target = tuple(assignment[names.index(name)] for name in chart["scope"])
    return [(i, j) for i, row in enumerate(spec["cell_tuples"]) for j, values in enumerate(row)
            if tuple(values) == target]


def witness_table(display, title="One common witness row"):
    variables = display["variables"]
    column_pairs = [(v["name"], value) for v in variables for value in v["values"]]
    incidences = {i["variable"]: {tuple(t): bit for t, bit in zip(i["tuples"], i["marks"])}
                  for i in display["incidences"]}
    rows = display["witnessIds"]
    groups, at = [], 0
    for variable in variables:
        groups.append((variable["name"], at, len(variable["values"])))
        at += len(variable["values"])
    return {"id": "common-witness", "title": title, "row_title": "W",
            "row_keys": rows, "col_keys": [value for _, value in column_pairs], "groups": groups,
            "marks": [[incidences[name][(w, value)] for name, value in column_pairs] for w in rows],
            "cell_tuples": [[[w, name, value] for name, value in column_pairs] for w in rows],
            "native_headers": len(variables), "witness_headers": len(variables)}


def decode_witness(display):
    """Decode exclusively from emitted marks; the audit-key table is not used."""
    result = {}
    for w in display["witnessIds"]:
        row = []
        for variable in display["variables"]:
            incidence = next(i for i in display["incidences"] if i["variable"] == variable["name"])
            values = [t[1] for t, bit in zip(incidence["tuples"], incidence["marks"]) if t[0] == w and bit]
            assert len(values) == 1
            row.append(values[0])
        result[w] = tuple(row)
    return result


def witness_cells(spec, display, row):
    decoded = decode_witness(display)
    w = next(w for w, values in decoded.items() if tuple(row) == values)
    i = display["witnessIds"].index(w)
    return [(i, j) for j, bit in enumerate(spec["marks"][i]) if bit]


def display_model(cert, label):
    result = {"label": label, "variables": deepcopy(cert["source"]["variables"]),
              "focusRow": cert["focus_row"], "variationKind": cert["variation_kind"]}
    if cert["display_choice"] == "common-witness":
        lift = cert["witness_lift"]
        result.update(kind="witness", witnessIds=lift["witness_ids"],
                      incidences=[{k: i[k] for k in ("id", "variable", "tuples", "marks")}
                                  for i in lift["incidences"]])
    else:
        family = next(f for f in cert["families"] if f["id"] == cert["display_choice"])
        charts = [c for c in cert["charts"] if c["id"] in family["chart_ids"]]
        result.update(kind="native", charts=[{k: c[k] for k in ("id", "scope", "tuples", "marks")} for c in charts],
                      equalityLinks=family["equality_links"])
    if cert["variation_kind"] == "native_steps":
        result["routeEvidence"] = {
            "paths": [{"target": p["target"], "rows": p["rows"], "stepIndices": p["step_indices"]}
                      for p in cert["variation_paths"]],
            "edges": cert["native_step_edges"],
            "meaning": "Separately supplied native-step evidence; endpoint readers do not consult this field."
        }
    return result


def argument_table(variables, rows, title, table_id):
    groups, col_keys, at = [], [], 0
    for variable in variables:
        groups.append((variable["name"], at, len(variable["values"])))
        col_keys.extend(variable["values"])
        at += len(variable["values"])
    columns = [(i, value) for i, v in enumerate(variables) for value in v["values"]]
    return {"id": table_id, "title": title, "row_title": "stage", "row_keys": [str(i) for i in range(len(rows))],
            "col_keys": col_keys, "groups": groups,
            "marks": [[int(row[i] == value) for i, value in columns] for row in rows],
            "cell_tuples": [[[str(r), variables[i]["name"], value] for i, value in columns] for r in range(len(rows))],
            "native_headers": len(variables), "witness_headers": len(variables)}


def export(canvas, stem, interpretation):
    svg = canvas.svg()
    path = OUT / (stem + ".svg")
    path.write_text(svg, encoding="utf-8")
    ink = shutil.which("inkscape")
    if not ink:
        raise RuntimeError("Inkscape is required for PNG reproduction; SVG and HTML remain standard text artifacts.")
    subprocess.run([ink, str(path), "--export-type=png", "--export-filename=" + str(OUT / (stem + ".png")),
                    "--export-background=white", "--export-background-opacity=1"],
                   check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return {"stem": stem, "title": canvas.title, "description": canvas.description,
            "width": canvas.width, "height": canvas.height, "tables": canvas.tables,
            "drawn_binary_sites": sum(t["sites"] for t in canvas.tables),
            "drawn_native_headers": sum(t["native_headers"] for t in canvas.tables),
            "printed_text_labels": canvas.text_labels,
            "printed_text_characters": sum(len(label) for label in canvas.text_labels),
            "interpretation": interpretation, "svg": svg}


def make_figures(replacement, steps, displays):
    names, variables = replacement["variable_order"], replacement["source"]["variables"]
    focus, chosen, ghost = replacement["focus_row"], ["3", "1", "3"], ["1", "2", "3"]
    pair_charts = [c for c in replacement["charts"] if len(c["scope"]) == 2]
    assert len(pair_charts) == 3 and all(all(c["marks"]) for c in pair_charts)
    figures = []

    c = Canvas(1200, 690, "Pairwise availability does not settle joint legality",
               "All three pair projections of the twelve ultrametrics are full. The three marked choices for 1,2,3 cannot be one ultrametric.")
    c.header("01", "Three correct partial readings; one impossible joint reading",
             "Simultaneous replacement • native key: d_AB=d(A,B), d_AC=d(A,C), d_BC=d(B,C) • value order 1, 2, 3")
    witnesses = [["1", "2", "2"], ["1", "3", "3"], ["3", "2", "3"]]
    for index, (chart, witness) in enumerate(zip(pair_charts, witnesses)):
        spec = native_table(chart, variables)
        x = 106 + index * 382
        paint_incidence(c, spec, x, 220, 58, selected=native_cells(spec, chart, ghost, names))
        native_choice = [ghost[names.index(name)] for name in chart["scope"]]
        c.text(x - 55, 425, "Queried pair " + fmt(native_choice) + " is marked.", 16)
        c.text(x - 55, 451, "One native completion: " + fmt(witness), 16)
    c.rect(36, 479, 1128, 107, PALE, radius=8)
    c.text(53, 510, "Bind each coordinate name to one value: d_AB=1; d_AC=2; d_BC=3.", 18, weight=700)
    c.text(53, 541, "Native check: 3 = d(B,C) > max(d(B,A), d(A,C)) = max(1,2) = 2.", 18, RED)
    c.text(53, 570, "All six permitted scopes leave 15 invalid assignments unresolved; the unary tables exclude none.", 16)
    c.legend(641)
    figures.append(export(c, "01-pairwise-obstruction", {
        "native_question": "Can one ultrametric have distances (1,2,3)?",
        "queried_assignment": ghost, "partial_native_witnesses": witnesses,
        "all_pair_sites_marked": True, "surviving_ghost_count": len(replacement["obstruction"]["all_surviving_ghosts"]),
        "family_status": "Incomplete under the two-native-coordinate restriction."}))

    wdisplay = displays[0]
    spec = witness_table(wdisplay)
    decoded = decode_witness(wdisplay)
    selected = ["1", "2", "2"]
    selected_w = next(w for w, row in decoded.items() if row == tuple(selected))
    pin_cols = [j for j, (_, name, value) in enumerate(spec["cell_tuples"][0])
                if (name, value) in (("d_AB", "1"), ("d_AC", "2"))]
    c = Canvas(1200, 830, "Read a complete distance function from one witness row",
               "The 12 by 9 incidence board has a mark for each coordinate value of each witness. Pins AB=1 and AC=2 have exactly one common row, which reads 1,2,2.")
    c.header("02", "A complete family using one common witness identity",
             "Rows are derived alternatives W; the native distance tuple is decoded from three marks in the same row.")
    paint_incidence(c, spec, 112, 205, 54, 36,
                    selected=witness_cells(spec, wdisplay, selected), focus=witness_cells(spec, wdisplay, focus), pin_columns=pin_cols)
    sets = {}
    for name, value in (("d_AB", "1"), ("d_AC", "2")):
        coordinate = names.index(name)
        sets[name] = [w for w, row in decoded.items() if row[coordinate] == value]
    c.text(651, 160, "Read the marks", 23, weight=700)
    c.lines(651, 204, ["Pin d_AB=1", "Matching rows: " + ", ".join(sets["d_AB"]),
                       "", "Pin d_AC=2", "Matching rows: " + ", ".join(sets["d_AC"])], 17, 28)
    c.text(651, 386, "One row satisfies both pins: " + selected_w, 19, SELECT, 700)
    c.lines(651, 425, ["Follow that same row across all groups:",
                       "d_AB=1;  d_AC=2;  d_BC=2.",
                       "The decoded native ultrametric is (1,2,2).", "",
                       "Dashed frames retain focus (2,3,3).",
                       "Orange rings select the alternative (1,2,2).",
                       "Membership dots remain unchanged."], 17, 28)
    c.rect(36, 664, 1128, 80, PALE, radius=8)
    c.text(53, 693, "Quantified reading: there is ONE w with every prescribed incidence I_i(w,value).", 18, weight=700)
    c.text(53, 724, "108 binary sites = 12 witness rows × 9 coordinate-value columns. No second tuple table is used.", 17)
    c.legend(792)
    figures.append(export(c, "02-common-witness-board", {
        "pins": {"d_AB": "1", "d_AC": "2"}, "selected_witness_id": selected_w,
        "decoded_selection": selected, "witness_row_sets": sets,
        "reading_data": "Incidence marks only; decoded_key_audit is neither read nor drawn.",
        "family_status": replacement["stopping"]["status"]}))

    family = next(f for f in steps["families"] if f["id"] == steps["display_choice"])
    charts = [next(c for c in steps["charts"] if c["id"] == id_) for id_ in family["chart_ids"]]
    ablation = family["ablation_witnesses"][0]
    lost = ablation["removed_chart"]
    ablation_ghost = ablation["missing_demand"]["row"]
    c = Canvas(1200, 1010, "A complete native-coordinate family and an essential-chart ablation",
               "The three step-reachable pair tables consistently select 3,1,3. Removing the first chart admits a ghost rejected by its blank site.")
    c.header("03", "A different editing use yields three sufficient native charts",
             "One-distance steps from (2,3,3) • seven reachable alternatives • selected assignment (3,1,3)")
    for index, chart in enumerate(charts):
        table = native_table(chart, variables)
        paint_incidence(c, table, 106 + 382 * index, 219, 57,
                        selected=native_cells(table, chart, chosen, names), focus=native_cells(table, chart, focus, names))
    c.text(40, 426, "The orange markers all bind d_AB=3, d_AC=1, d_BC=3. The closest labelled pair is {A,C}.", 18)
    c.text(40, 456, "Equality links: d_AB in charts 1=2; d_AC in charts 1=3; d_BC in charts 2=3.", 17, weight=700)
    c.line(36, 477, 1164, 477)
    c.text(40, 513, "Ablation: remove chart " + str([chart["id"] for chart in charts].index(lost) + 1) + "; test " + fmt(ablation_ghost), 22, weight=700)
    for index, chart in enumerate(charts):
        table = native_table(chart, variables)
        if chart["id"] == lost:
            table["title"] += " — removed"
        paint_incidence(c, table, 106 + 382 * index, 638, 50,
                        selected=native_cells(table, chart, ablation_ghost, names), dim=chart["id"] == lost)
        target = tuple(ablation_ghost[names.index(name)] for name in chart["scope"])
        marked = next(bit for row, bit in zip(chart["tuples"], chart["marks"]) if tuple(row) == target)
        c.text(51 + 382 * index, 819, "Omitted blank was the rejection." if chart["id"] == lost else "Queried pair remains marked.", 16,
               RED if not marked else INK)
    c.rect(36, 847, 1128, 76, PALE, radius=8)
    c.text(53, 876, "One complete family: 27 sites + 6 coordinate headers = 33 primary units; all three charts are essential.", 17, weight=700)
    c.text(53, 906, "The lower row repeats tables to explain deletion; it is not another required family.", 17)
    c.legend(973)
    figures.append(export(c, "03-native-family-and-ablation", {
        "selected_assignment": chosen, "complete_family_id": family["id"],
        "equality_links": family["equality_links"], "cost_vector": family["cost_vector"],
        "primary_family_cost": family["primary_cost"], "ablation": ablation,
        "duplicate_explanatory_tables": len(charts)}))

    replacement_argument = plan_edits(replacement, dict(zip(names, focus)), dict(zip(names, ["1", "2", "2"])))
    native_argument = plan_edits(steps, dict(zip(names, focus)), dict(zip(names, chosen)))
    replace_path = [[row[name] for name in names] for row in replacement_argument["path"]]
    native_path = [[row[name] for name in names] for row in native_argument["path"]]
    assert replace_path == [["2", "3", "3"], ["1", "3", "3"], ["1", "2", "2"]]
    assert native_path == [["2", "3", "3"], ["3", "3", "3"], ["3", "1", "3"]]
    edge_indices = native_argument["step_indices"]
    c = Canvas(1200, 820, "A simultaneous patch and a supplied-step route have different permissions",
               "Two argument boards record distances at each stage. The replacement argument changes two distances together in its last patch. The permitted step route changes one distance at each stage.")
    c.header("04", "Legal endpoints and licensed steps answer different questions",
             "Argument rows use the same incidence encoding; stage order is supplied by this argument, not recovered history.")
    left = argument_table(variables, replace_path, "Replacement argument", "replacement-argument")
    right = argument_table(variables, native_path, "Supplied native-step route", "native-step-argument")
    paint_incidence(c, left, 99, 218, 43, 48, focus=[(0, j) for j, b in enumerate(left["marks"][0]) if b])
    paint_incidence(c, right, 699, 218, 43, 48, focus=[(0, j) for j, b in enumerate(right["marks"][0]) if b])
    c.lines(39, 405, ["233 → 133 → 122", "First patch: d_AB changes 2 → 1.",
                      "Last patch: d_AC and d_BC change 3 → 2 together.",
                      "Its one-distance intermediates 132 and 123 are illegal.",
                      "The last patch is indivisible under endpoint values.",
                      "It is not a permitted one-distance step."], 17, 29)
    c.lines(639, 405, ["233 → 333 → 313", "First step: d_AB changes 2 → 3.",
                       "Second step: d_AC changes 3 → 1.",
                       "Both directed edges are explicitly supplied:",
                       "native_step_edges[" + str(edge_indices[0]) + "] and [" + str(edge_indices[1]) + "] (zero-based).",
                       "Each intermediate metric has diameter 3."], 17, 29)
    c.rect(36, 617, 1128, 109, PALE, radius=8)
    c.text(53, 648, "Target (1,2,2): a legal replacement, but unreachable from (2,3,3) by the permitted one-distance steps.", 17, weight=700)
    c.text(53, 678, "Native invariant: a legal ultrametric has at least two maximal distances; one legal change preserves the maximum.", 17)
    c.text(53, 707, "No actual past history is inferred. The replacement argument and the supplied-step route are separately priced evidence.", 16)
    c.legend(782)
    figures.append(export(c, "04-native-edit-evidence", {
        "replacement_argument": replace_path, "step_path": native_path,
        "generic_replacement_derivation": replacement_argument,
        "generic_native_step_derivation": native_argument,
        "native_step_indices_zero_based": edge_indices,
        "indivisible_simultaneous_patch": {"from": ["1", "3", "3"], "to": ["1", "2", "2"], "coordinates": ["d_AC", "d_BC"]},
        "unreachable_legal_target": ["1", "2", "2"]}))

    queries = [("d_AB", "1"), ("d_AC", "2"), ("d_BC", "3")]
    row_sets = [[w for w, row in decoded.items() if row[names.index(name)] == value] for name, value in queries]
    assert not set.intersection(*(set(s) for s in row_sets))
    independent_rows = ["w002", "w001", "w008"]
    selected_cells = []
    for w, (name, value) in zip(independent_rows, queries):
        i = spec["row_keys"].index(w)
        j = next(j for j, (_, n, v) in enumerate(spec["cell_tuples"][i]) if n == name and v == value)
        assert spec["marks"][i][j]
        selected_cells.append((i, j))
    pin_columns = [next(j for j, (_, n, v) in enumerate(spec["cell_tuples"][0]) if n == name and v == value) for name, value in queries]
    c = Canvas(1200, 890, "Independent witness rows cannot replace one common witness",
               "Each of three prescribed distances has supporting witness rows, but their row-set intersection is empty. Picking a different witness for each value falsely admits 1,2,3.")
    c.header("05", "The common witness binding is essential",
             "Query d_AB=1, d_AC=2, d_BC=3 • every circled site is marked • the circles do not lie on one row")
    paint_incidence(c, spec, 112, 205, 54, 36, selected=selected_cells, pin_columns=pin_columns)
    c.text(651, 159, "Read the supporting row identities", 22, weight=700)
    yy = 202
    for (name, value), rows in zip(queries, row_sets):
        c.text(651, yy, name + "=" + value, 18, weight=700)
        c.paragraph(651, yy + 28, "{" + ", ".join(rows) + "}", width=42, size=16, gap=25)
        yy += 105
    c.text(651, 533, "First two row sets intersect at {w001}.", 17)
    c.text(651, 565, "That row has d_BC=2, not 3.", 18, RED, 700)
    c.text(651, 598, "All three row sets have empty intersection.", 18, RED, 700)
    c.rect(36, 663, 1128, 135, PALE, radius=8)
    c.text(53, 695, "Broken binding: a row for d_AB=1, a possibly different row for d_AC=2, and another row for d_BC=3.", 17)
    c.text(53, 727, "Correct binding: ONE w must satisfy I_AB(w,1), I_AC(w,2), and I_BC(w,3). None does.", 18, weight=700)
    c.text(53, 760, "Native consequence: the mixed distances (1,2,3) fail 3 ≤ max(1,2). Each isolated incidence was read correctly.", 17, RED)
    c.legend(852)
    figures.append(export(c, "05-common-binding", {
        "pins": dict(queries), "supporting_witness_rows": dict(zip((n for n, _ in queries), row_sets)),
        "independently_chosen_rows": independent_rows, "common_witness_intersection": [],
        "false_joint_assignment": ghost}))
    return figures


def interactive_svg(model, index):
    if model["kind"] == "witness":
        table = witness_table(model, "Immutable incidence marks; selection overlays update")
        c = Canvas(max(850, 160 + len(table["col_keys"]) * 64), max(260, 190 + len(table["row_keys"]) * 34),
                   "Interactive common-witness incidence board", "Click a marked row or use the pins. Read a native assignment from one common witness row.")
        paint_incidence(c, table, 115, 115, 64, 34, focus=witness_cells(table, model, model["focusRow"]))
    else:
        names = [v["name"] for v in model["variables"]]
        tables = [native_table(chart, model["variables"]) for chart in model["charts"]]
        columns = min(3, len(tables))
        panel_width = max(380, max(125 + len(t["col_keys"]) * 56 for t in tables))
        panel_height = max(300, max(150 + len(t["row_keys"]) * 56 for t in tables))
        panel_rows = (len(tables) + columns - 1) // columns
        c = Canvas(30 + columns * panel_width, panel_rows * panel_height + 55,
                   "Interactive coherent native chart family", "The same selected assignment determines the markers in all charts. Clicking a mark adds that chart tuple as pins.")
        for j, (chart, table) in enumerate(zip(model["charts"], tables)):
            paint_incidence(c, table, 102 + (j % columns) * panel_width, 115 + (j // columns) * panel_height, 56,
                            focus=native_cells(table, chart, model["focusRow"], names))
        links = [link["variable"] + " in " + ",".join(link["charts"]) for link in model.get("equalityLinks", [])]
        c.text(36, c.height - 23, "Identical native names bind identical values: " + "; ".join(links) + ".", 16)
    return c.svg(), c.tables


def characteristic_address(code, row):
    address = 0
    for value, domain in zip(row, code["ordered_native_domains"]):
        address = address * len(domain) + domain.index(value)
    return address


def characteristic_decode(code, address):
    row = [None] * len(code["native_coordinates"])
    for i in reversed(range(len(row))):
        address, remainder = divmod(address, len(code["ordered_native_domains"][i]))
        row[i] = code["ordered_native_domains"][i][remainder]
    assert address == 0
    return row


def make_characteristic_figure(replacement, steps):
    """Draw the stronger generic address code; import no native-law recipe."""
    baseline = load(ROOT / "stronger-baselines.json")
    assert baseline["schema"] == "q128-03.stronger-baselines/1"
    stems = ("ultrametric-replacement", "ultrametric-steps")
    codes = [baseline["cases"][stem]["characteristic_vector"] for stem in stems]
    for code, certificate in zip(codes, (replacement, steps)):
        assert code["native_coordinates"] == certificate["variable_order"]
        assert code["ordered_native_domains"] == certificate["domains"]
        assert len(code["membership_bits"]) == 27
    assert codes[0]["native_coordinates"] == codes[1]["native_coordinates"]
    assert codes[0]["ordered_native_domains"] == codes[1]["ordered_native_domains"]
    query = ["1", "2", "2"]
    focus = replacement["focus_row"]
    query_address = characteristic_address(codes[0], query)
    focus_address = characteristic_address(codes[0], focus)
    assert query_address == 4 and focus_address == 17
    assert characteristic_decode(codes[0], query_address) == query
    assert characteristic_decode(codes[0], focus_address) == focus
    c = Canvas(1200, 1210, "A stronger binary-vector baseline with an explicit tuple-address decoder",
               "Two 27-site characteristic vectors use the same mixed-radix address convention. Address4 decodes to1,2,2 and is marked only for replacement. Address17 is the focus2,3,3 in both. This broader encoding is outside the frozen projection grammar.")
    c.header("06", "A stronger binary baseline: one addressed site per native tuple",
             "Baseline diagnostic • one shared address decoder • 27 membership sites for each use • no full-tuple lookup table")
    c.rect(36, 117, 1128, 135, PALE, radius=8)
    c.text(53, 146, "Ordered keys: d_AB:(1,2,3); d_AC:(1,2,3); d_BC:(1,2,3). Each radix is 3.", 17, weight=700)
    c.text(53, 177, "Encode: j = 9 r_AB + 3 r_AC + r_BC, where r_i is the zero-based index in its ordered native domain.", 16)
    c.text(53, 207, "Decode right to left: start q=j; for i=BC,AC,AB set (q,r_i)=divmod(q,3), then read d_i=D_i[r_i].", 16)
    c.text(53, 235, "Addresses run 0…26; the rightmost native coordinate varies fastest. Marked means the decoded tuple is in S.", 15)
    labels = ("Replacement", "Native steps")
    records = []
    for index, (code, label) in enumerate(zip(codes, labels)):
        bits = code["membership_bits"]
        table = {"id": "characteristic-" + str(index), "title": label + ": " + str(sum(bits)) + " marked addresses",
                 "row_title": "j", "column_title": "in S", "row_keys": [str(j) for j in range(len(bits))],
                 "col_keys": ["site"], "marks": [[bit] for bit in bits],
                 "cell_tuples": [[[str(j)]] for j in range(len(bits))], "native_headers": 0}
        x = 141 + 600 * index
        paint_incidence(c, table, x, 349, 70, 24,
                        selected=[(query_address, 0)], focus=[(focus_address, 0)])
        tx = 253 + 600 * index
        c.text(tx, 372, "Read the same address", 19, weight=700)
        c.lines(tx, 408, ["j = 4", "4 = 9·0 + 3·1 + 1", "digits: (0,1,1)", "native values: (1,2,2)"], 16, 28)
        c.lines(tx, 537, ["The queried site is marked.", "This simultaneous replacement", "is licensed." ] if index == 0 else
                ["The queried site is blank.", "This legal ultrametric is", "unreachable by the supplied steps."], 16, 27,
                INK if index == 0 else RED)
        c.lines(tx, 672, ["Focus j = 17", "17 = 9·1 + 3·2 + 2", "native values: (2,3,3)", "Its site is marked in both uses."], 16, 28)
        c.lines(tx, 835, ["27 site inspections per full scan.", "The decoder, domain keys, address", "labels, and selection operations", "have separate costs."], 16, 27)
        records.append({"source": stems[index], "code": code, "query_address": query_address,
                        "query_bit": bits[query_address], "focus_address": focus_address})
    c.rect(36, 1030, 1128, 99, PALE, radius=8)
    c.text(53, 1060, "The address decoder accesses all three native coordinates. This is a broader encoding grammar.", 18, weight=700)
    c.text(53, 1090, "54 displayed sites; 54 printed address labels; one shared decoder; two focus frames and two query rings.", 16)
    c.text(53, 1117, "The 27-site replacement vector is smaller than the 108-site witness board; the restricted native-family optimum is unchanged.", 15)
    c.legend(1172)
    return export(c, "06-characteristic-vector-baseline", {
        "baseline_source": "stronger-baselines.json", "baseline_schema": baseline["schema"],
        "records": records, "queried_native_assignment": query,
        "shared_decoder_recipe_count": 1, "shared_decoder_native_coordinate_headers": 3,
        "shared_decoder_ordered_native_domain_key_tokens": 9, "shared_decoder_radix_integer_tokens": 3,
        "printed_address_key_tokens": 54, "focus_marker_glyphs": 2, "query_marker_glyphs": 2,
        "full_native_tuple_lookup_table": False,
        "scope": "A generic characteristic vector with a mixed-radix address decoder. Outside the frozen native-coordinate projection grammar; not an additional permanent view of its selected family."})


def make_html(figures, displays, interactive):
    data = json.dumps(displays, separators=(",", ":")).replace("<", "\\u003c")
    reader = (ROOT / "reader.js").read_text(encoding="utf-8")
    route_tables = []
    parts = ['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Q128-03 — Read one mathematical alternative across a family of figures</title>
<style>
:root{font-family:system-ui,sans-serif;color:#172b3a;background:#e9eff2;line-height:1.5}*{box-sizing:border-box}body{margin:0}main{max-width:1280px;margin:auto;padding:28px 24px 80px}h1{font-size:clamp(26px,3.8vw,42px);line-height:1.15;max-width:1000px}h2{font-size:25px;line-height:1.3;margin:0 0 12px}p{max-width:1000px}code{font-family:ui-monospace,monospace}section{margin:26px 0;background:white;border:1px solid #c9d5dc;border-radius:12px;overflow:hidden}header,figcaption,.reader-controls,.reader-copy{padding:22px 28px}header{border-bottom:1px solid #dce5ea}figure{margin:0}figure svg{display:block;width:100%;height:auto}figcaption{border-top:1px solid #dce5ea;font-size:16px;color:#435b6c}a{color:#086f79}button,select{font:inherit;padding:8px 11px;border:1px solid #9caeb9;border-radius:5px;background:white;color:#172b3a}button{cursor:pointer}button:hover{background:#eaf3f4}label{display:inline-flex;align-items:center;gap:8px;margin:5px 18px 8px 0}.controls-line{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0 15px}.selection-note{font-weight:650;color:#93480c}[data-reader-board]{overflow:auto;padding:0 20px}[data-reader-board] svg{display:block;width:100%;height:auto;min-width:720px}.incidence-site[data-mark="1"]{cursor:pointer}.incidence-site:hover rect:first-child{fill:#f9eee4}.checks{font-size:14px;color:#536979}.key{background:#f2f6f8;border-left:4px solid #078a94;padding:12px 16px}footer{padding:18px 4px;font-size:14px;color:#536979}details{margin:14px 0}summary{cursor:pointer}
</style><main>
<h1>Read one mathematical alternative across a family of figures</h1>
<p>Three labelled points A, B, C have distances in {1,2,3}. An ultrametric satisfies <code>d(P,R) ≤ max(d(P,Q), d(Q,R))</code>. The distinguished metric is <code>(d_AB,d_AC,d_BC)=(2,3,3)</code>. Coordinate and value orders are explicit; point labels are retained.</p>
<p>One frozen construction language draws every table below: blank or marked sites, decoded native keys, and separate focus or selection markers. The two uses differ in permission: simultaneous legal replacement, or explicitly supplied steps changing exactly one distance.</p>
<p class="key">A black dot is membership. An orange ring selects or queries a value. A dashed teal frame identifies the distinguished focus. Selecting a value never changes the membership mark.</p>
<p class="checks">This interactive reader demonstrates the two committed ultrametric briefs. The reusable Python reader accepts the full frozen string-valued interface. Generic figure keys that need escaping are printed as JSON string literals; tuple keys use JSON arrays, while ordinary safe ASCII keys denote themselves.</p>
<section id="reader"><header><h2>Read and select from the displayed family</h2><p>Choose a use, add or remove pins, then select one decoded distance function. A selection retains the same native values across every chart. Clicking a native-chart mark adds its values as pins; clicking a compatible witness row selects that row.</p></header>
<div class="reader-controls"><div class="controls-line"><label>Use <select data-mode></select></label><button type="button" data-clear>Remove every pin</button><button type="button" data-focus>Return to focus</button></div>
<div data-pins></div><div class="controls-line"><label>Selection <select data-choice aria-label="Select a decoded native assignment"></select></label></div>
<p data-status aria-live="polite"></p><p data-binding class="selection-note"></p></div>''']
    for i, svg in enumerate(interactive):
        parts.append(f'<div data-reader-board="{i}"' + (" hidden" if i else "") + ">" + svg + "</div>")
    parts.append('''<div class="reader-copy"><p>The endpoint reader scans only these immutable chart tuples and binary marks. It does not use a saved solution list, a separately decoded witness key, or a native membership oracle. Removing a pin recomputes from the original marks. If a pin excludes the selection, the selection clears.</p><p class="checks">The separate Node verification checks all 64 pin contexts per use, retained selections, and every single-pin addition/removal against the independently enumerated native distance functions.</p></div><div data-route-evidence hidden><div class="reader-copy"><h2>Separately supplied native-step route</h2><p data-route-note></p><p>This route runs from the distinguished focus to the selected endpoint. Pins constrain the endpoint; a route is not claimed to preserve those pins at every intermediate stage. No earlier actual history is reconstructed.</p></div>''')
    for i, model in enumerate(displays):
        for record in model.get("routeEvidence", {}).get("paths", []):
            route_canvas = Canvas(850, 230 + 44 * len(record["rows"]), "Native-step route read by stage", "Each row is one native distance function on a supplied route; follow the stages in numerical order.")
            table = argument_table(model["variables"], record["rows"], "Read stages in order: " + " → ".join(str(j) for j in range(len(record["rows"]))), "interactive-native-path")
            paint_incidence(route_canvas, table, 118, 112, 62, 44,
                            focus=[(0, j) for j, bit in enumerate(table["marks"][0]) if bit])
            for j, edge_index in enumerate(record["stepIndices"]):
                a, b = record["rows"][j:j+2]
                changed = [v["name"] for k, v in enumerate(model["variables"]) if a[k] != b[k]]
                route_canvas.text(42, 152 + 44 * len(record["rows"]) + 26 * j,
                                  f"Stage {j} → {j+1}: supplied edge [{edge_index}]; changed coordinates: " + ", ".join(changed), 16)
            parts.append('<div class="reader-copy" data-route-model="' + str(i) + '" data-route-target="' + xml(json.dumps(record["target"])) + '" hidden>' + route_canvas.svg() + '</div>')
            route_tables.append({"model_index": i, "target": record["target"],
                                 "supplied_step_indices": record["stepIndices"], "tables": route_canvas.tables,
                                 "printed_text_characters": sum(len(label) for label in route_canvas.text_labels)})
    parts.append('</div></section>')
    captions = [
        "All three pair prescriptions are extendable, but their joint assignment is not an ultrametric. The native-coordinate restriction leaves a consequential question unresolved.",
        "An additional finite domain W supplies a common identity for each complete alternative. The full native tuple is recovered from the marks on one row; no second tuple list is required.",
        "Changing the permitted use changes the reachable alternative relation. Three native-coordinate charts now suffice; the ablation identifies the exact information lost by deleting one.",
        "A derived legal simultaneous patch does not become a supplied native step. Each route states its own permission and source evidence.",
        "Correctly reading every isolated incidence is insufficient after the common-row identity is broken. The empty intersection is the joint answer.",
        "The characteristic-vector baseline uses the same binary alphabet with an explicitly priced, broader address-decoder grammar. It needs 27 sites in either case. These diagnostic boards are not additional required views of the synthesized family."
    ]
    for figure, caption in zip(figures, captions):
        parts.append('<section><figure>' + figure["svg"] + '<figcaption>' + xml(caption) + '</figcaption></figure></section>')
    parts.append('''<footer>Native definition: C. Perez-Garcia and W. H. Schikhof, <em>Locally Convex Spaces over Non-Archimedean Valued Fields</em>, Definition 1.1.1, pp. 1–2, <a href="https://assets.cambridge.org/97805211/92439/excerpt/9780521192439_excerpt.pdf">Cambridge University Press excerpt</a>. The finite domains, distinguished metric, and editing permissions are declared by this experiment. The input hashes, certificates, native proofs, exact costs, and reproducible checks are provided separately with this gallery.</footer></main>''')
    parts.append('<style>[data-route-target] svg{display:block;width:100%;height:auto}</style><script id="display-data" type="application/json">' + data + '</script><script>' + reader + '\nIncidenceReader.attachGallery(JSON.parse(document.getElementById("display-data").textContent));</script></html>')
    (ROOT / "Q128-03-figures.html").write_text("\n".join(parts), encoding="utf-8")
    return route_tables


def main():
    OUT.mkdir(exist_ok=True)
    replacement = load(ROOT / "certificates" / "ultrametric-replacement.json")
    steps = load(ROOT / "certificates" / "ultrametric-steps.json")
    displays = [display_model(replacement, "Simultaneous legal replacement"),
                display_model(steps, "Supplied one-distance steps from focus")]
    figures = make_figures(replacement, steps, displays)
    figures.append(make_characteristic_figure(replacement, steps))
    key_check = verify_key_rendering()
    (ROOT / "key-rendering-verification.json").write_text(json.dumps(key_check, indent=2) + "\n", encoding="utf-8")
    interactive, interactive_tables = [], []
    for i, model in enumerate(displays):
        svg, tables = interactive_svg(model, i)
        interactive.append(svg)
        interactive_tables.append(tables)
    route_tables = make_html(figures, displays, interactive)
    route_records = [p for d in displays for p in d.get("routeEvidence", {}).get("paths", [])]
    retained_edges = [e for d in displays for e in d.get("routeEvidence", {}).get("edges", [])]
    static_sites = sum(f["drawn_binary_sites"] for f in figures)
    endpoint_sites = sum(t["sites"] for tables in interactive_tables for t in tables)
    cached_route_sites = sum(t["sites"] for route in route_tables for t in route["tables"])
    metadata = {"schema": "q128-03.figure-data/1", "membership_painter": "paint_incidence",
                "generic_input": "Finite row keys, column keys, tuple keys, and a binary bitmap; no subject-dependent membership glyph or geometry.",
                "key_encoding": key_check["string_key_rule"],
                "key_encoding_verification": "key-rendering-verification.json",
                "interactive_scope": "Demonstration for the two committed fresh inputs; the general Python reader is the complete frozen interface.",
                "figures": [{k: v for k, v in f.items() if k != "svg"} for f in figures],
                "interactiveDisplays": displays, "interactive_drawn_tables": interactive_tables,
                "cached_interactive_route_tables": route_tables,
                "cached_route_binary_sites": cached_route_sites,
                "cached_route_native_headers": sum(t["native_headers"] for r in route_tables for t in r["tables"]),
                "cached_route_native_rows": sum(len(p["rows"]) for p in route_records),
                "cached_route_native_values": sum(len(row) for p in route_records for row in p["rows"]),
                "cached_route_target_lookup_values": sum(len(p["target"]) for p in route_records),
                "cached_route_step_references": sum(len(p["stepIndices"]) for p in route_records),
                "retained_native_edge_records": len(retained_edges),
                "retained_native_edge_endpoint_values": sum(len(e["from"]) + len(e["to"]) for e in retained_edges),
                "html_embedded_relation_sites": static_sites + endpoint_sites + cached_route_sites,
                "embedded_relation_site_breakdown": {"static_explanatory_figures": static_sites,
                                                      "interactive_endpoint_boards": endpoint_sites,
                                                      "cached_route_boards": cached_route_sites},
                "self_contained_html_bytes": (ROOT / "Q128-03-figures.html").stat().st_size,
                "accounting": "Drawn-site counts include explanatory repetitions. Complete-family cost is stated separately; gallery pedagogy is not silently charged as the minimum family."}
    (ROOT / "figure-data.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    node = os.environ.get("CODEX_PRIMARY_RUNTIME_NODE") or shutil.which("node")
    if not node:
        raise RuntimeError("Node is required to verify the actual JavaScript reader.")
    result = subprocess.run([node, str(ROOT / "verify_reader.js")], check=True, text=True, capture_output=True)
    print(result.stdout.strip())
    print(json.dumps({"svg_figures": len(figures), "png_figures": len(figures),
                      "gallery": str(ROOT / "Q128-03-figures.html"), "figure_metadata": str(ROOT / "figure-data.json")}, indent=2))


if __name__ == "__main__":
    main()
