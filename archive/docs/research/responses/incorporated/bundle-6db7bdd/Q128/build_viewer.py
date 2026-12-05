#!/usr/bin/env python3
"""Build the self-contained generic contextual-operation workbench."""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path

from geometry import SVG, key_text, paint_incidence


ROOT = Path(__file__).resolve().parent


def table_card(table, title, row_heading, column_heading, identifier):
    rows, columns, marks = table["rows"], table["columns"], table["marks"]
    left = max(90, 11 * max([len(key_text(v)) for v in rows] + [len(row_heading)]) + 16)
    cw = max(52, 10 * max([len(key_text(v)) for v in columns] + [1]) + 16)
    width, height = int(max(left + len(columns) * cw + 38, len(title) * 13 + 30)), int(40 * len(rows) + 118)
    svg = SVG(width, height, title)
    paint_incidence(svg, 12, 0, table_id=identifier, title=title, rows=rows,
                    columns=columns, marks=marks, row_heading=row_heading,
                    column_heading=column_heading, cell_width=cw, cell_height=40)
    return svg.render(), svg.accounting()


def public_model(model):
    names = (
        "schema", "name", "method_sha256", "compiler_sha256", "source_sha256",
        "algebra_id", "model_id", "sorts", "inputs", "nodes", "output",
        "output_sort", "use", "primitive_tables", "polynomial_banks",
        "initial_state", "scope_profiles", "profile_groups", "refinement_trace",
        "work", "physical_cost",
    )
    return {name: model[name] for name in names if name in model}


def build(paths, output):
    models = [public_model(json.loads(path.read_text())) for path in paths]
    libraries, metadata = [], []
    for index, model in enumerate(models):
        cards, counts = [], []
        aliases = {f["id"]: "f" + str(i).zfill(3) for i, f in enumerate(
            f for bank in model["polynomial_banks"] for f in bank["functions"])}
        for table in model["primitive_tables"]:
            title = "Native operation " + key_text(table["id"])
            card, count = table_card(table, title, "arguments", key_text(table["result"]), "primitive:" + table["id"])
            cards.append('<details class="map-card"><summary>' + escape(title) + "</summary>" + card + "</details>")
            counts.append({"kind": "primitive", "id": table["id"], **count})
        for bank in model["polynomial_banks"]:
            function_cards = []
            for table in bank["functions"]:
                title = aliases[table["id"]] + ": " + key_text(bank["input_sort"]) + " to " + key_text(table["output_sort"])
                card, count = table_card(table, title, "replacement", "result", table["id"])
                function_cards.append(
                    '<details class="map-card"><summary>' + escape(title) + "</summary>" + card +
                    '<p class="derivation-label">Exact function key: ' + escape(table["id"]) + '. Construction witness: ' +
                    escape(json.dumps(table["derivation"], ensure_ascii=True, sort_keys=True)) + "</p></details>"
                )
                counts.append({"kind": "polynomial", "input_sort": bank["input_sort"], "id": table["id"], **count})
            cards.append('<details class="bank"><summary>Derived function bank for ' +
                         escape(key_text(bank["input_sort"])) + " (" + str(len(bank["functions"])) +
                         " typed maps)</summary>" + "".join(function_cards) + "</details>")
        libraries.append('<section data-library-model="' + str(index) + '"' +
                         ("" if index == 0 else " hidden") + ">" + "".join(cards) + "</section>")
        metadata.append({
            "model_name": model.get("name"), "model_id": model["model_id"],
            "stored_and_inspectable_incidence_sites": sum(c["binary_sites"] for c in counts),
            "printed_library_label_characters": sum(c["printed_label_characters"] for c in counts),
            "library_maps": counts,
            "function_alias_definitions": [{"alias": alias, "function_id": identifier} for identifier, alias in aliases.items()],
        })
    encoded = json.dumps(models, ensure_ascii=True, separators=(",", ":"))
    encoded = encoded.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
    figure_record = ROOT / "figure-data.json"
    illustrations = json.loads(figure_record.read_text())["figures"] if figure_record.is_file() else []
    gallery = '<details class="panel"><summary>Worked readings and exact native returns (' + str(len(illustrations)) + ' figures)</summary>'
    for figure in illustrations:
        gallery += '<details><summary>' + escape(figure["name"]) + '</summary>' + (ROOT / figure["svg"]).read_text() + '</details>'
    gallery += '</details>'
    css = """
    :root{font-family:system-ui,Arial,sans-serif;color:#172d3a;background:#f5f8fa}
    *{box-sizing:border-box}body{margin:0}main{max-width:1320px;margin:auto;padding:28px}
    h1{font-size:29px;margin:0 0 12px}h2{font-size:22px;margin:0 0 14px}
    p{line-height:1.5}header>p{max-width:1000px;color:#526a7a}.panel{background:white;border:1px solid #d4e0e6;border-radius:10px;padding:22px;margin:18px 0}
    .row{display:flex;gap:18px;flex-wrap:wrap;align-items:end}.row>label{display:flex;flex-direction:column;gap:7px}
    label{font-size:15px}select,button{font:inherit;padding:8px;border:1px solid #9cb0bd;border-radius:5px;background:white;color:#172d3a}
    button{cursor:pointer}button.primary{background:#173f50;color:white;border-color:#173f50}button:disabled{opacity:.42;cursor:default}
    fieldset{border:1px solid #cdd9e1;margin:16px 0;padding:12px}fieldset label{display:inline-block;margin:5px 18px 5px 0}
    #native-picture,#response-picture{overflow:auto}svg{display:block;max-width:100%;height:auto;background:white}
    .key{font:14px monospace;fill:#172d3a}.native-value{font:15px monospace;fill:#172d3a}.port{font:10px monospace;fill:#526a7a}
    .reference{stroke:#708594;stroke-width:1.5;fill:none}.native-record{fill:#f4f8fa;stroke:#c5d4de;stroke-width:1.5}.selected-scope{stroke:#bc5000;stroke-width:3}
    .site{fill:white;stroke:#cdd9e1;stroke-width:1}.membership{fill:#172d3a}.choice-ring{fill:none;stroke:#bc5000;stroke-width:2.5}
    .current-frame{fill:none;stroke:#008e9c;stroke-width:2;stroke-dasharray:3 2}.target-line{stroke:#9d2342;stroke-width:3}
    pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px;background:#f1f6f9;padding:14px;border-radius:5px}
    .native-readback{padding:14px;background:#edf5f7;border-left:4px solid #008e9c;font-family:monospace}
    #commitment{padding:14px;background:#fff4e9;border-left:4px solid #bc5000}
    #error{color:#9d2342;font-weight:600;min-height:1.4em}summary{cursor:pointer;font-weight:600;padding:12px}
    details{margin:12px 0;border:1px solid #d4e0e6;border-radius:6px}details>p{padding:0 14px}details>pre{margin:12px}
    .map-card>svg{max-width:none}.map-card{overflow:auto}.derivation-label{font-family:monospace;font-size:12px;overflow-wrap:anywhere}
    [hidden]{display:none!important}.note{color:#526a7a;font-size:14px}.badge{display:inline-block;padding:4px 9px;border-radius:5px;background:#e8f0f5}
    """
    template = """<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Q128-04: native commitments and derived response maps</title>
    <style>__CSS__</style></head><body><main id="app">
    <header><h1>Keep the native commitment through a change of viewpoint</h1>
    <p>Select a native input record after construction. Request a replacement or desired whole value.
    The model derives eligible scopes and their response maps. Choose a scope explicitly before returning an exact native edit.</p></header>
    <section class="panel"><div class="row">
      <label>Native model<select id="model"></select></label>
      <button id="reset">Reset this model</button><span class="badge">Assignment version <span id="version"></span></span>
    </div><p class="note">Changing this model selector changes the native brief. Entering the response view below keeps the chosen model and operation commitment.</p></section>
    <section class="panel"><h2>1. State the operation</h2><div class="row">
      <label>Selected editable record<select id="selected-input"></select></label>
      <label>Intention<select id="intention"><option value="achievement">Achieve a desired whole value</option><option value="substitution">Perform a specified substitution</option></select></label>
      <label>Scope commitment<select id="scope-mode"><option value="one">This one native record</option><option value="discover">Discover all permitted collective scopes</option><option value="chosen">Use an explicitly chosen scope</option></select></label>
      <label id="replacement-field" hidden>Replacement<select id="replacement"></select></label>
    </div>
    <fieldset id="scope-records" hidden></fieldset>
    <fieldset id="target-field"><legend>Desired whole values (select any set)</legend><div id="targets"></div></fieldset>
    <label><input type="checkbox" id="require-change" checked>Require an actual change of native input value</label>
    <p><button class="primary" id="find">Find exact native realizations</button></p><p id="error" role="alert"></p></section>
    <section id="overview-panel" class="panel"><h2>Native overview</h2><div id="native-picture"></div>
      <p class="native-readback"><span id="native-state"></span><br>Whole output: <strong id="native-output"></strong></p>
      <p class="note">A record ID denotes one editable native record. Multiple references to it preserve that identity. Different IDs remain distinct when their values agree. Numbered arrowheads identify ordered argument ports; crossing reference lines do not join.</p></section>
    <section class="panel"><h2>2. Choose the exact commitment</h2><p id="scope-summary"></p>
      <div class="row"><label>Native realization<select id="realization"></select></label><button id="enter" disabled>Enter its response view</button><button id="apply-overview" disabled>Apply the chosen edit in this overview</button></div>
      <p class="note">Stay in the overview when the listed exact realization already answers the task. A separate response panel is optional.</p>
      <details><summary>Derived response classes and their distinct scope witnesses</summary><div id="context-groups"></div></details>
    </section>
    <section id="response-panel" class="panel" hidden><h2>Derived response view</h2><p id="commitment"></p>
      <div id="response-picture"></div>
      <p class="note">A dot means this replacement gives this whole value. Teal frames show the current common value; orange rings show the chosen replacement; underlined columns are desired outcomes.
      Equal response maps do not identify the native records that will be changed.</p>
      <details><summary>Actual calculation-to-response derivation</summary><pre id="derivation"></pre></details>
      <div class="row"><button id="back">Return without editing</button><button id="commit" class="primary" disabled>Apply exactly this native edit and return</button></div>
    </section>
    <section class="panel"><h2>3. Continue with a qualified commitment</h2><div class="row">
      <button id="resume-scope">Resume the same previously chosen scope</button>
      <button id="rebase-command">Preserve the previous substitution command</button>
      <button id="rebase-effect">Preserve the previous desired effect</button>
    </div><p><label><input type="checkbox" id="rediscover">Explicitly allow rediscovery of the scope during rebase</label></p>
      <p class="note">Rebase derives a new context from the current native assignment and law. A no-longer-eligible scope is reported. It is not silently replaced by a new grouping.</p>
      <pre id="history"></pre>
    </section>
    <details class="panel"><summary>Reader work and retained context</summary><pre id="work"></pre>
      <p class="note">The counters distinguish decoding compiled marks, deriving contextual maps, and reading a query. These are program operations, not measured human time. The report also charges teaching, entry, return, native writes, and orientation.</p></details>
    <details class="panel"><summary>Inspect the entire compiled geometric library</summary>
      <p>These native operation and polynomial-map incidences were constructed before the selected query. The bank includes maps realizable by some term.
      A native edit of this calculation additionally requires an actual scope-to-response derivation. A bank map alone does not authorize an edit.</p>
      <p>Short function names f000, f001, and so on are local display aliases. Each expanded map gives its exact key. Native input identities and values keep their original keys.</p>
      __LIBRARIES__
    </details>
    __GALLERY__
    <footer><p class="note">No network or native answer service is used. The reader decodes these compiled incidence marks, composes their maps, and patches the retained native input assignment.</p></footer>
    </main><script>window.CONTEXT_MODELS=__MODELS__;</script><script>__READER__</script><script>__VIEWER__</script></body></html>"""
    html = (template.replace("__CSS__", css).replace("__LIBRARIES__", "".join(libraries))
            .replace("__MODELS__", encoded).replace("__GALLERY__", gallery).replace("__READER__", (ROOT / "reader.js").read_text())
            .replace("__VIEWER__", (ROOT / "viewer.js").read_text()))
    output.write_text(html)
    report = {
        "schema": "q128-04.workbench-geometry/1",
        "models": metadata,
        "inspectable_library_binary_sites": sum(m["stored_and_inspectable_incidence_sites"] for m in metadata),
        "html_bytes": len(html.encode()),
        "model_json_bytes": len(encoded.encode()),
        "illustrative_figure_count": len(illustrations),
        "illustrative_figure_binary_sites": sum(f["geometry"]["binary_sites"] for f in illustrations),
        "scope": "All library incidences are inspectable. The active response and native calculation are redrawn from the same compiled model; their repeated sites and retained dynamic state are additional.",
    }
    (output.parent / "workbench-geometry.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "Q128-04-workbench.html")
    args = parser.parse_args()
    report = build(args.models, args.output)
    print(json.dumps({k: v for k, v in report.items() if k != "models"}, indent=2))


if __name__ == "__main__":
    main()
