#!/usr/bin/env python3
"""Render exact bridge fibres and residual experiments, without recomputing claims."""
from __future__ import annotations
import argparse
import html
import itertools as it
import json
from pathlib import Path


def esc(x):
    return html.escape(str(x), quote=True)


def finish_svg(parts):
    value = "".join(parts)
    styles = {
        'class="head"': 'font-family="DejaVu Sans,Arial,sans-serif" font-size="22" font-weight="600" fill="#18232c"',
        'class="small muted"': 'font-family="DejaVu Sans,Arial,sans-serif" font-size="14" fill="#52616e"',
        'class="small"': 'font-family="DejaVu Sans,Arial,sans-serif" font-size="14" fill="#18232c"',
        'class="label"': 'font-family="DejaVu Sans,Arial,sans-serif" font-size="17" fill="#18232c"',
        'class="link"': 'stroke="#bfc8ce" stroke-width="1.2" fill="none"',
    }
    for source, target in styles.items():
        value = value.replace(source, target)
    return value


def label_lines(monoid, effect):
    words = monoid["recipes"][effect]
    if not words:
        return ["unit"]
    label = " · ".join(words)
    if len(label) <= 15:
        return [label]
    if len(words) <= 2 and all(len(w) <= 15 for w in words):
        return [words[0] + " ;", words[1]]
    return ["see effect key"]


def recipe(monoid, effect):
    return " then ".join(monoid["recipes"][effect]) or "do nothing"


def word_name(monoid, native_word):
    return " ; ".join(recipe(monoid, x) for x in native_word) or "do nothing"


def answer_name(values):
    return {(True,): "equal for every lift", (False,): "unequal for every lift",
            (False, True): "depends on the lift"}[tuple(values)]


def profile(result):
    bridges = result["bridges"]
    if not bridges:
        return "No common quotient satisfies the supplied interpretation constraints."
    if bridges[0]["size"] == 1:
        return "The common quotient has one element: it retains no compositional distinction. Any native reading is conditional on that vacuous abstraction."
    counts = sorted({len(b["probes"]) for b in bridges})
    lengths = sorted({str(b["shortest_length"]) for b in bridges})
    if all(b["all_lengths_agree"] for b in bridges):
        return f"All {len(bridges)} retained alignments are effect isomorphisms; every eligible redundancy test agrees at every length."
    if all(b["shortest_length"] is not None for b in bridges):
        return f"Across all {len(bridges)} retained alignments: shortest residual length {', '.join(lengths)}; {', '.join(map(str, counts))} shortest tests per alignment."
    return f"{len(bridges)} alignments retained; inspect their conditional results. Absence is bounded by length {result['probe_bound']}."


def evidence(monoid, record):
    cert = record["certificate"]
    before = recipe(monoid, record["prefix_effect"])
    after = recipe(monoid, record["full_effect"])
    if cert["kind"] == "distinguishing_state":
        return (f"Native input {cert['input']!r}: the prefix returns {cert['prefix_output']!r}; "
                f"the full sequence returns {cert['full_output']!r}. The functions differ. "
                "This is an existential input witness, not a claim that every input gives different outputs.")
    if cert["kind"] == "distinguishing_worlds":
        return (f"Native worlds {cert['worlds'][0]!r} and {cert['worlds'][1]!r} give the same prefix readings "
                f"({cert['prefix_agrees']}) and the same full readings ({cert['full_agrees']}). "
                "The extra readout separates worlds that the prefix cannot distinguish.")
    relation = "transformation" if monoid["kind"] == "actions" else "equality partition"
    return (f"The prefix and full sequence have the same exact {relation}: {cert['vector']}. "
            f"Their normalized native effect is {before!r}. The full-effect recipe is {after!r}.")


def svg(result, bridge_index=0, probe_index=0, left_lift=0, right_lift=0):
    width = 1200
    bridge = result["bridges"][bridge_index] if result["bridges"] else None
    k = bridge["size"] if bridge else 1
    height = 270 + 94 * k
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">',
             f'<title id="title">{esc(result["title"])}</title>',
             '<desc id="desc">Each row is one common quotient class. Lines identify the native effects mapped to that class. An open outer ring marks the prefix effect; an orange inner disk marks the full effect. Distinct marked native nodes mean unequal effects, witnessed on a native input or pair of worlds. A selected alignment is conditional.</desc>',
             '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6" fill="#bd4e19"/></marker></defs>',
             '<style>text{font-family:DejaVu Sans,Arial,sans-serif;fill:#18232c} .small{font-size:14px}.label{font-size:17px}.head{font-size:22px;font-weight:600}.muted{fill:#52616e}.link{stroke:#bfc8ce;stroke-width:1.2;fill:none}</style>',
             f'<rect width="{width}" height="{height}" fill="#fff"/>',
             f'<text x="30" y="36" class="head">{esc(result["title"])}</text>',
             f'<text x="30" y="65" class="small muted">{esc(profile(result))}</text>']
    if bridge is None:
        parts.append('<text x="30" y="120" class="label">No admissible alignment. A drawing of corresponding native effects is unwarranted.</text></svg>')
        return finish_svg(parts)
    probe = bridge["probes"][probe_index] if bridge["probes"] else None
    records = {"left": probe["left_lifts"][left_lift], "right": probe["right_lifts"][right_lift]} if probe else {}
    parts += [f'<text x="30" y="95" class="small">Conditional drawing: alignment {bridge_index+1} of {len(result["bridges"])}. Row names are local quotient codes.</text>',
              '<text x="240" y="135" text-anchor="middle" class="head">Native account A</text>',
              '<text x="600" y="135" text-anchor="middle" class="head">Common effect</text>',
              '<text x="960" y="135" text-anchor="middle" class="head">Native account B</text>']
    if probe:
        pword = " · ".join('q'+str(c) for c in probe["word"][:probe["cut"]]) or "unit"
        word = " · ".join('q'+str(c) for c in probe["word"])
        parts.append(f'<text x="600" y="164" text-anchor="middle" class="label">{esc(pword)} = {esc(word)} in the common quotient</text>')
    else:
        parts.append(f'<text x="600" y="164" text-anchor="middle" class="label">{esc(bridge.get("absence_reason", ""))}</text>')
    positions = {"left": {}, "right": {}}
    for c in range(k):
        y = 214 + c * 94
        active = probe is not None and c == probe["common_effect"]
        parts.append(f'<rect x="22" y="{y-32}" width="1156" height="76" rx="6" fill="{"#fff0e5" if active else "#f6f8f9"}"/>')
        for side, center in (("left", 255), ("right", 945)):
            ids = [a for a, target in enumerate(bridge[side+"_map"]) if target == c]
            spacing = min(92, 410/max(1,len(ids)))
            for j, a in enumerate(ids):
                x = center + (j - (len(ids)-1)/2)*spacing
                positions[side][a] = (x, y)
                parts.append(f'<path class="link" d="M{x},{y} L600,{y}"/>')
        parts += [f'<circle data-target="{c}" cx="600" cy="{y}" r="24" fill="#e6eef3" stroke="#6f8290" stroke-width="1.5"/>',
                  f'<text x="600" y="{y+5}" text-anchor="middle" class="label">q{c}</text>']
        for side in ("left", "right"):
            for a, target in enumerate(bridge[side+"_map"]):
                if target != c:
                    continue
                x, yy = positions[side][a]
                rec = records.get(side)
                prefix = rec is not None and rec["prefix_effect"] == a
                final = rec is not None and rec["full_effect"] == a
                parts.append(f'<circle data-native="{side}" data-effect="{a}" data-quotient="{c}" cx="{x}" cy="{yy}" r="20" fill="#fff" stroke="#70838f" stroke-width="1.4"/>')
                if prefix:
                    parts.append(f'<circle data-prefix="{side}" data-effect="{a}" cx="{x}" cy="{yy}" r="26" fill="none" stroke="#18232c" stroke-width="2.6"/>')
                if final:
                    parts.append(f'<circle data-full="{side}" data-effect="{a}" cx="{x}" cy="{yy}" r="13" fill="#e89460"/>')
                prefix_code = "A" if side == "left" else "B"
                parts.append(f'<text x="{x}" y="{yy+5}" text-anchor="middle" class="small">{prefix_code}{a}</text>')
                for line_index, line in enumerate(label_lines(result[side],a)):
                    parts.append(f'<text x="{x}" y="{yy+40+line_index*15}" text-anchor="middle" class="small muted">{esc(line)}</text>')
    if probe:
        for side in ("left", "right"):
            rec = records[side]
            if rec["prefix_effect"] != rec["full_effect"]:
                x1,y1 = positions[side][rec["prefix_effect"]]
                x2,y2 = positions[side][rec["full_effect"]]
                parts.append(f'<path d="M{x1},{y1-27} Q{(x1+x2)/2},{y1-65} {x2},{y2-27}" fill="none" stroke="#bd4e19" stroke-width="2" marker-end="url(#arrow)"/>')
        y = height - 39
        parts += [f'<text x="260" y="{y}" text-anchor="middle" class="label">A: {esc(answer_name(probe["left_answers"]))}</text>',
                  f'<text x="940" y="{y}" text-anchor="middle" class="label">B: {esc(answer_name(probe["right_answers"]))}</text>']
    parts.append(f'<text x="600" y="{height-11}" text-anchor="middle" class="small muted">Outer ring: prefix. Orange disk: full sequence. A ring and disk at one node mean the suffix is redundant.</text></svg>')
    return finish_svg(parts)


def frame_data(result, bi, pi, li, ri):
    bridge = result["bridges"][bi]
    probe = bridge["probes"][pi]
    records = {"left": probe["left_lifts"][li], "right": probe["right_lifts"][ri]}
    descriptions = {}
    for side in ("left", "right"):
        m, rec = result[side], records[side]
        descriptions[side] = {"prefix": word_name(m, rec["native_word"][:probe["cut"]]),
                              "full": word_name(m, rec["native_word"]), "evidence": evidence(m, rec),
                              "status": answer_name(probe[side+"_answers"]),
                              "recipe_list": [f'{"A" if side == "left" else "B"}{j}: {recipe(m,j)}' for j in range(m["size"])]}
    return {"svg": svg(result,bi,pi,li,ri), "left": descriptions["left"], "right": descriptions["right"],
            "selection": {"bridge":bi, "probe":pi, "left_lift":li, "right_lift":ri},
            "label": f"Test {pi+1}; native choices A {li+1}, B {ri+1}"}


HTML_START = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Q196 — deriving a comparison</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f8f9;color:#18232c;font:16px/1.5 system-ui,sans-serif}main{max-width:1260px;margin:auto;padding:26px}h1{font-size:29px;margin:0 0 8px}h2{font-size:20px}p{max-width:1000px}label{display:flex;flex-direction:column;gap:5px}select,button{font:inherit;padding:9px;border:1px solid #a4afb7;border-radius:5px;background:white;color:#18232c}button{cursor:pointer;background:#18232c;color:white}button:disabled{opacity:.45;cursor:default}.controls,.predictions{display:flex;gap:18px;flex-wrap:wrap;align-items:end;margin:18px 0}.controls label{flex:1;min-width:210px}.predictions label{min-width:240px}.diagram{background:white;border:1px solid #dbe0e3;overflow:auto}.diagram svg{display:block;max-width:100%;height:auto;min-width:760px}.note{color:#52616e}.native{display:grid;grid-template-columns:1fr 1fr;gap:24px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px;background:white;padding:16px}details{margin-top:18px}summary{cursor:pointer}#verdict{font-weight:600}#native-check{padding:20px;background:#e9f2ec;border-radius:6px}#recipes{font-size:14px}table{border-collapse:collapse;width:100%}td,th{padding:8px;text-align:left;border-bottom:1px solid #d4dce1}@media(max-width:700px){main{padding:14px}.native{grid-template-columns:1fr}.controls{gap:12px}}
</style></head><body><main>
<h1>What the common effect forgets</h1>
<p>Each line maps a native effect to a common quotient class. The highlighted test compares a sequence with a proper prefix whose common effects agree. Predict whether the suffix can be omitted for <em>every native input</em>, then inspect the native checks.</p>
<div class="controls"><label>Account pair<select id="case"></select></label><label>Conditional alignment<select id="bridge"></select></label><label>Derived test and native lifts<select id="frame"></select></label></div>
<p id="summary" aria-live="polite"></p><p id="condition" class="note"></p>
<div id="diagram" class="diagram"></div>
<div id="selected" class="native"></div>
<div id="prediction-panel"><div class="predictions"><label>A: across all permitted lifts<select id="prediction-a"><option value="">Choose from the marks</option><option>equal for every lift</option><option>unequal for every lift</option><option>depends on the lift</option></select></label><label>B: across all permitted lifts<select id="prediction-b"><option value="">Choose from the marks</option><option>equal for every lift</option><option>unequal for every lift</option><option>depends on the lift</option></select></label><button id="check" disabled>Check native accounts</button></div>
<p class="note">“Unequal for every lift” quantifies over allowed native action choices. Unequal functions require a distinguishing input; they need not differ at every input. Measurement equality means equal distinguishability of worlds, not equal output values.</p></div>
<section id="native-check" hidden aria-live="polite"><div id="verdict"></div><div id="evidence" class="native"></div></section>
<details><summary>Native effect keys and both source descriptions</summary><div id="recipes" class="native"></div><div id="sources" class="native"></div></details>
<details><summary>Interpretation, scope, and evidence</summary><p>All maximum common quotients satisfying supplied constraints are retained. A selected alignment is a conditional choice; the summary quantifies over the full retained family. Equal row positions assert equality of quotient values, not equality of native states. The algorithm derives both the quotient and the residual test. It never infers physical meanings from names.</p><p>The report and executable bundle give the formal proof, complete native tables, independent checks, presentation changes, and total cost accounting. The figures claim exact native predictions; no reading-speed advantage has been measured.</p><p>The even/odd parity comparison deliberately agrees as information structure while differing in calibrated output values. Open its source tables: at world (0,0), the third value is zero on one side and one on the other. Whether output polarity may be renamed is an additional grounding question.</p></details>
<script id="data" type="application/json">'''

HTML_END = '''</script><script>
"use strict";
const data=JSON.parse(document.getElementById("data").textContent);
const get=id=>document.getElementById(id);
const escaped=x=>String(x).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let current=null;
function options(el,values){el.innerHTML=values.map((x,i)=>`<option value="${i}">${escaped(x)}</option>`).join("");}
function chooseCase(){const c=data[Number(get("case").value)];options(get("bridge"),c.bridge_count?c.bridges.map((b,i)=>`Alignment ${i+1} of ${c.bridge_count}`):["No admissible alignment"]);get("summary").textContent=c.profile;get("sources").innerHTML=["left","right"].map(s=>`<div><h2>${s==="left"?"A":"B"}: native source</h2><pre>${escaped(JSON.stringify(c.sources[s],null,2))}</pre></div>`).join("");chooseBridge();}
function chooseBridge(){const c=data[Number(get("case").value)],b=c.bridges[Number(get("bridge").value)||0];options(get("frame"),b.frames.map(f=>f.label));get("condition").textContent=c.bridge_count?`The drawing uses alignment ${Number(get("bridge").value)+1}. Its named matches are conditional. The statement above retains all ${c.bridge_count} alignments.`:"No alignment satisfies the supplied grounding. No corresponding marks are asserted.";chooseFrame();}
function chooseFrame(){const c=data[Number(get("case").value)],b=c.bridges[Number(get("bridge").value)||0];current=b.frames[Number(get("frame").value)||0];get("diagram").innerHTML=current.svg;get("native-check").hidden=true;get("prediction-a").value="";get("prediction-b").value="";get("check").disabled=true;get("prediction-panel").hidden=!current.left;get("selected").innerHTML=current.left?["left","right"].map(s=>`<div><h2>${s==="left"?"A":"B"}: selected native sequence</h2><p><b>Prefix:</b> ${escaped(current[s].prefix)}<br><b>Full:</b> ${escaped(current[s].full)}</p></div>`).join(""):"";get("recipes").innerHTML=["left","right"].map(s=>`<div><h2>${s==="left"?"A":"B"}: exact effect keys</h2><p>${c.effect_keys[s].map(escaped).join("<br>")}</p></div>`).join("");}
get("case").addEventListener("change",chooseCase);get("bridge").addEventListener("change",chooseBridge);get("frame").addEventListener("change",chooseFrame);
for(const id of ["prediction-a","prediction-b"])get(id).addEventListener("change",()=>{get("check").disabled=!(get("prediction-a").value&&get("prediction-b").value);});
get("check").addEventListener("click",()=>{const correct=get("prediction-a").value===current.left.status&&get("prediction-b").value===current.right.status;get("verdict").textContent=correct?"Both predictions match the exact native checks.":"At least one prediction differs from the computed effect relation. Compare the native evidence below.";get("evidence").innerHTML=["left","right"].map(s=>`<div><h2>${s==="left"?"A":"B"}: ${escaped(current[s].status)}</h2><p>${escaped(current[s].evidence)}</p></div>`).join("");get("native-check").hidden=false;});
options(get("case"),data.map(c=>c.title));chooseCase();
</script></main></body></html>
'''


def render(paths, out):
    out.mkdir(parents=True, exist_ok=True)
    cases = []
    for path in paths:
        result = json.loads(path.read_text())
        (out / (path.stem + ".svg")).write_text(svg(result))
        bridges = []
        for bi, b in enumerate(result["bridges"]):
            frames = []
            for pi, p in enumerate(b["probes"]):
                for li, ri in it.product(range(len(p["left_lifts"])), range(len(p["right_lifts"]))):
                    frames.append(frame_data(result, bi, pi, li, ri))
            if not frames:
                frames.append({"svg": svg(result, bi), "label": "Certified agreement or bounded absence"})
            bridges.append({"frames": frames})
        if not bridges:
            bridges = [{"frames": [{"svg": svg(result), "label": "No admissible alignment"}]}]
        cases.append({"title": result["title"], "result_name":path.name, "profile": profile(result), "bridges": bridges,
                      "bridge_count":len(result["bridges"]),
                      "effect_keys":{s:[f'{"A" if s == "left" else "B"}{j}: {recipe(result[s],j)}' for j in range(result[s]["size"])] for s in ("left","right")},
                      "sources": {s: result[s]["source"] for s in ("left", "right")}})
    encoded = json.dumps(cases, ensure_ascii=False).replace("</", "<\\/")
    (out / "comparisons.html").write_text(HTML_START + encoded + HTML_END)
    return out / "comparisons.html"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = render(args.results, args.out)
    print(result)


if __name__ == "__main__":
    main()
