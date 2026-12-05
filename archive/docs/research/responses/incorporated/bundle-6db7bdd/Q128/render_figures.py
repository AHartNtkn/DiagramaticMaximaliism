#!/usr/bin/env python3
"""Render exact illustrative readings with the generic incidence/calculation painter."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess

from context_synthesis import MarkReader, initial_state, derive_profile, query, commit
from geometry import SVG, COLORS, key_text, paint_incidence, paint_calculation, legend

ROOT = Path(__file__).resolve().parent
FIGURES = ROOT / "figures"
records = []


def read(name):
    return json.loads((ROOT / name).read_text())


def scope_text(scope):
    return "{" + ", ".join(scope) + "}"


def patch_text(model, assignment):
    return "; ".join(p["id"] + "=" + assignment[p["id"]] for p in model["inputs"])


def map_panel(svg, x, y, model, state, scope, title, chosen=None, targets=()):
    reader = MarkReader(model)
    profile = derive_profile(reader, state, scope)
    table = reader.functions[profile["function_id"]][1]
    current_rows = [i for i, row in enumerate(table["rows"]) if row[0] == profile["current_value"]]
    chosen_rows = [i for i, row in enumerate(table["rows"]) if row[0] == chosen]
    target_columns = [j for j, value in enumerate(table["columns"]) if value in targets]
    paint_incidence(svg, x, y, table_id=profile["function_id"], title=title,
                    rows=table["rows"], columns=table["columns"], marks=table["marks"],
                    row_heading="replace", column_heading="whole",
                    current_rows=current_rows, selected_rows=chosen_rows,
                    target_columns=target_columns)
    return {"scope": profile["scope"], "current_value": profile["current_value"],
            "chosen_value": chosen, "targets": list(targets), "function_id": profile["function_id"],
            "rows": table["rows"], "columns": table["columns"], "marks": table["marks"],
            "values": list(reader.function_vector(profile["function_id"]))}


def save(svg, name, interpretation):
    FIGURES.mkdir(exist_ok=True)
    target = FIGURES / (name + ".svg")
    target.write_text(svg.render())
    inkscape = shutil.which("inkscape")
    if not inkscape:
        raise RuntimeError("Inkscape is needed to reproduce the delivered PNG figures")
    png = FIGURES / (name + ".png")
    result = subprocess.run([inkscape, str(target), "--export-type=png", "--export-filename=" + str(png),
                             "--export-width=" + str(svg.width)], capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr)
    records.append({"name": name, "svg": str(target.relative_to(ROOT)), "png": str(png.relative_to(ROOT)),
                    "svg_sha256": sha256(target.read_bytes()).hexdigest(),
                    "png_sha256": sha256(png.read_bytes()).hexdigest(),
                    "interpretation": interpretation, "geometry": svg.accounting()})


def fresh_figures():
    model = read("models/capped-paths-base.json")
    law = read("models/capped-paths-minimax.json")
    state = initial_state(model)
    late = read("late-query-commit.json")
    selected = next(q["specification"]["p"] for q in late["queries"] if q["id"] == "q02_discover_zero")
    choice = next(c for c in late["planned_choices"] if c["after_query"] == "q02_discover_zero")
    scope, value = choice["scope"], choice["value"]
    answer = query(model, state, selected, targets=["0"], scope_mode="discover", require_change=True)
    index = next(i for i, r in enumerate(answer["realizations"]) if set(r["scope"]) == set(scope) and r["value"] == value)
    change = commit(model, state, answer, index)
    whole, vertices = MarkReader(model).evaluate(state["assignment"])
    svg = SVG(1320, 1220, "A selected native edge acquires a derived response role")
    svg.heading("Later query: select uv; achieve whole score 0; require a genuine input change.")
    paint_calculation(svg, 28, 110, 1264, 540, inputs=model["inputs"], nodes=model["nodes"],
                      output=model["output"], assignment=state["assignment"], node_values=vertices,
                      scope=scope, selected=selected, title="Native calculation — orange frames retain the chosen joint edit")
    svg.text(38, 646, "Numbered arrowheads identify ordered argument ports; crossing reference lines do not join.", size=16, fill=COLORS["muted"])
    left = map_panel(svg, 38, 670, model, state, [selected], "One record: K={uv}", chosen=value, targets=["0"])
    right = map_panel(svg, 450, 670, model, state, scope, "Chosen K={su, uv, vt}", chosen=value, targets=["0"])
    svg.paragraph(870, 708, ["Singleton fiber: empty.", "Discovery: " + str(len(answer["realizations"])) + " exact realizations.",
                           str(len(answer["minimal_successful_scopes"])) + " minimal scopes remain.",
                           "The reader chose the shown K.", "The source supplied no edit group."], size=17, spacing=31)
    svg.rect(38, 960, 1244, 125, fill="#edf5f7", stroke=COLORS["line"], radius=8)
    svg.text(58, 994, "Exact native return", size=23, weight="bold")
    svg.text(58, 1029, patch_text(model, change["state"]["assignment"]), size=22, mono=True)
    svg.text(58, 1065, "Whole score = " + change["whole"] + "; assignment version = 1. All other edge records retain their values.", size=18)
    legend(svg, 1172)
    save(svg, "01-fresh-handoff", {"initial_whole": whole, "selected": selected, "late_query_commit_sha256": sha256((ROOT / "late-query-commit.json").read_bytes()).hexdigest(),
                                   "panels": [left, right], "all_realizations": answer["realizations"],
                                   "minimal_scopes": answer["minimal_successful_scopes"], "native_return": change["state"]})

    current = change["state"]
    wanted = query(model, current, selected, targets=["1"], scope_mode="chosen", scope=scope, require_change=True)
    discovered = query(model, current, selected, targets=["1"], scope_mode="discover", require_change=True)
    second_index = next(i for i, r in enumerate(discovered["realizations"]) if r["scope"] == [selected] and r["value"] == "1")
    second = commit(model, current, discovered, second_index)
    svg = SVG(1320, 680, "Continue from the native edit; do not silently regroup")
    svg.heading("The later intention is whole score 1, starting from the first exact native return.")
    a = map_panel(svg, 40, 125, model, current, scope, "Retain K={su, uv, vt}", chosen="1", targets=["1"])
    b = map_panel(svg, 500, 125, model, current, [selected], "Explicitly choose K={uv}", chosen="1", targets=["1"])
    svg.paragraph(950, 170, ["Old scope: no solution.", "Smaller scope: set uv to 1.", "Same selected record;", "different committed edit."], size=17, spacing=31)
    svg.text(40, 440, "Second native return: " + patch_text(model, second["state"]["assignment"]), size=22, mono=True)
    svg.text(40, 482, "Whole score = " + second["whole"] + ". The original scope now has values su=0, uv=1, vt=0.", size=21)
    svg.text(40, 526, "Reusing the old uniform scope is rejected: its records no longer have one current value.", size=20, fill=COLORS["target"])
    legend(svg, 626)
    save(svg, "02-fresh-continuation", {"panels": [a, b], "retained_scope_realizations": wanted["realizations"],
                                       "rediscovered_realizations": discovered["realizations"], "native_return": second["state"]})

    law_state = initial_state(law)
    svg = SVG(1320, 690, "A law change separates the command from its desired effect")
    svg.heading("Same edge IDs and cost categories; along changes from capped addition to maximum.")
    old_scope = ["su", "ut"]
    a = map_panel(svg, 30, 130, model, state, old_scope, "Sum law; K={su, ut}", chosen="2+", targets=["2+"])
    b = map_panel(svg, 465, 130, law, law_state, old_scope, "Max law; same K", chosen="2+", targets=["2+"])
    c = map_panel(svg, 900, 130, law, law_state, ["su", "sv"], "Example K={su, sv}", chosen="2+", targets=["2+"])
    svg.paragraph(38, 450, ["Preserve the command: set su and ut to 2+; the new whole score is 1.",
                           "Preserve the desired score 2+ with that scope: no solution.",
                           "Explicitly rediscover: minimal scopes containing su are {su, sv} and {su, vt}.",
                           "Each new scope meets every route. That native role was inferred after construction."], size=21, spacing=37)
    legend(svg, 642)
    save(svg, "03-law-and-intention", {"panels": [a, b, c], "new_effect_query": query(law, law_state, "su", targets=["2+"], scope_mode="discover", require_change=True)})


def word_figures():
    model = read("models/word.json")
    state = initial_state(model)
    pair = ["position0", "position2"]
    svg = SVG(1320, 690, "ABAB: one selected letter, two different native commands")
    svg.heading("The request supplies the block interpretation. This is a commitment control, not the fresh discovery.")
    a = map_panel(svg, 35, 120, model, state, ["position0"], "Change only position0: xBAB", chosen="B")
    b = map_panel(svg, 35, 355, model, state, pair, "Change the original repeated-position role: xBxB", chosen="B")
    svg.text(40, 590, "Native returns: BBAB for {position0}; BBBB for {position0, position2}.", size=22, weight="bold")
    legend(svg, 647)
    save(svg, "04-word-commitments", {"panels": [a, b]})
    changed = commit(model, state, query(model, state, "position0", kind="substitution", scope_mode="chosen", scope=pair, value="B"))
    state = changed["state"]
    svg = SVG(1320, 690, "BBBB: retain the old role or explicitly select a new one")
    svg.heading("Recomputing the shortest block must not replace an earlier operation commitment.")
    a = map_panel(svg, 35, 120, model, state, pair, "Retained old scope {position0, position2}", chosen="A")
    b = map_panel(svg, 35, 355, model, state, [p["id"] for p in model["inputs"]], "New primitive-role scope: all four positions", chosen="A")
    svg.text(40, 590, "Native returns: ABAB for the retained scope; AAAA for the newly selected scope.", size=22, weight="bold")
    legend(svg, 647)
    save(svg, "05-word-continuation", {"panels": [a, b]})


def loss_figure():
    model = read("models/mask.json")
    state = initial_state(model)
    svg = SVG(1320, 650, "Equal response maps do not identify the native patch")
    svg.heading("Native inputs x=0 and y=0; the whole calculation always returns 0.")
    a = map_panel(svg, 55, 145, model, state, ["x"], "K={x}", chosen="1")
    b = map_panel(svg, 505, 145, model, state, ["x", "y"], "K={x, y}", chosen="1")
    svg.paragraph(940, 188, ["Same typed map.", "Same replacement.", "Same whole output.", "Different native return."], size=19, spacing=35)
    svg.text(55, 415, "Return x=1, y=0", size=25, mono=True)
    svg.text(505, 415, "Return x=1, y=1", size=25, mono=True)
    svg.text(55, 493, "Retain the exact scope, or retain both possibilities and request an explicit choice.", size=23)
    svg.text(55, 533, "A constant-one bank map exists, but no eligible scope lifts it to an edit of this calculation.", size=19, fill=COLORS["target"])
    legend(svg, 608)
    save(svg, "06-equal-effects-distinct-edits", {"panels": [a, b], "no_lift_query": query(model, state, "x", targets=["1"], scope_mode="discover")})


def discovery_figure():
    model = read("models/capped-paths-base.json")
    state = initial_state(model)
    svg = SVG(1320, 650, "Counterfactual probes discover three response classes")
    svg.heading("All 31 eligible scopes give 2+ at the current value 1. That initial agreement identifies no role.")
    panels = []
    ordered = sorted(model["profile_groups"], key=lambda g: tuple(MarkReader(model).function_vector(g["function_id"])))
    for index, group in enumerate(ordered):
        x = 30 + 435 * index
        count = len(group["scopes"])
        panels.append(map_panel(svg, x, 135, model, state, group["scopes"][0], str(count) + (" distinct native scope" if count == 1 else " distinct native scopes"), chosen="0"))
        svg.text(x + 5, 390, "Example K=" + scope_text(group["scopes"][0]), size=18, mono=True)
    svg.paragraph(40, 460, ["Testing replacement 0 separates the provisional class into sizes 15, 15, and 1.",
                           "Testing 2+ completes the finite check. Equal maps retain every distinct scope witness.",
                           "The classes and all 31 memberships are derived before the later uv / target-0 query."], size=21, spacing=35)
    legend(svg, 608)
    save(svg, "07-discovery-by-probes", {"panels": panels, "groups": model["profile_groups"], "refinement_trace": model["refinement_trace"]})


def main():
    fresh_figures()
    word_figures()
    loss_figure()
    discovery_figure()
    report = {"schema": "q128-04.figure-evidence/1", "figures": records,
              "basis": "All incidence marks and native calculation values are read from the fixed compiled models. These static figures illustrate the separately sealed later choices; they do not alter the compiler or native sources."}
    (ROOT / "figure-data.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"figures": len(records), "binary_sites": sum(r["geometry"]["binary_sites"] for r in records)}, indent=2))


if __name__ == "__main__":
    main()
