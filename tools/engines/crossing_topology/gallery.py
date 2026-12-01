#!/usr/bin/env python3
"""Build the self-contained Q63 certificate gallery; Python standard library only.

Usage: python3 gallery.py --data-dir /path/to/certificates --output gallery.html

No mathematical assertion is inferred from rendered coordinates. Face cycles and
the Fano-to-Heawood incidence isomorphism are derived with discrete arithmetic.
The browser uses approximate coordinates solely to draw SVG paths.
"""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path


def face_cycles(rotation):
    """Return the cycles of the dart permutation (u,v) -> (v,next_v(u))."""
    successor = {}
    for u, row in enumerate(rotation):
        for i, v in enumerate(row):
            successor[v, u] = (u, row[(i + 1) % len(row)])
    unseen, result = set(successor), []
    while unseen:
        dart = min(unseen)
        cycle = []
        while dart in unseen:
            unseen.remove(dart)
            cycle.append(dart)
            dart = successor[dart]
        if dart != cycle[0]:
            raise ValueError("Rotation face did not close")
        result.append(cycle)
    return result


def incidence_isomorphism(subject, graph):
    """Find an exact type-preserving isomorphism onto the given Levi graph."""
    npoints = len(subject["points"])
    adjacency = {v: set() for v in range(graph["n"])}
    for u, v in graph["edges"]:
        adjacency[u].add(v)
        adjacency[v].add(u)
    point_vertices = [i for i, c in enumerate(graph["vertex_colors"]) if c == 0]
    line_vertices = [i for i, c in enumerate(graph["vertex_colors"]) if c == 1]
    if len(point_vertices) != npoints:
        raise ValueError("Incompatible point type")
    graph_blocks = {frozenset(adjacency[v]): v for v in line_vertices}
    for permutation in itertools.permutations(point_vertices):
        points = dict(zip(subject["points"], permutation))
        translated = [frozenset(points[p] for p in block["points"]) for block in subject["blocks"]]
        if set(translated) == set(graph_blocks):
            lines = {b["id"]: graph_blocks[t] for b, t in zip(subject["blocks"], translated)}
            return {"points": points, "blocks": lines}
    raise ValueError("No incidence isomorphism")


def load_data(directory):
    data = {}
    for key, name in [("incidence", "incidence_data.json"), ("graphs", "graph_data.json"), ("braids", "braid_data.json")]:
        data[key] = json.loads((directory / name).read_text(encoding="utf-8"))
    data["derived"] = {"faces": {}}
    for graph in data["graphs"]["certificates"]:
        faces = face_cycles(graph["surface"]["rotation"])
        if graph["n"] - len(graph["edges"]) + len(faces) != 2 - 2 * graph["surface"]["genus"]:
            raise ValueError("Surface Euler characteristic disagrees with face cycles")
        data["derived"]["faces"][graph["id"]] = faces
    fano = next(c for c in data["incidence"] if c["id"] == "fano_pg_2_2")
    heawood = next(c for c in data["graphs"]["certificates"] if c["id"] == "Heawood")
    data["derived"]["fano_heawood"] = incidence_isomorphism(fano, heawood)
    return data


HTML = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Q63 — Diagrams, decoders, and certified costs</title>
<style>
:root{--ink:#162b3c;--muted:#5c6c76;--paper:#f5f6f3;--card:#fff;--line:#dce3e5;--purple:#614ab3;--purple-light:#f0edfa;--teal:#167c80;--amber:#bb751d;--coral:#c74c49;--navy:#294b66;--shadow:0 9px 30px #18384c08}
*{box-sizing:border-box}.controls>*{max-width:100%}.control,.cardhead>div{min-width:0}.metric .value{overflow-wrap:anywhere}body{margin:0;background:var(--paper);color:var(--ink);font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-size:15px;line-height:1.5}button,select,input{font:inherit}button,select{cursor:pointer}button:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #a991ef;outline-offset:3px}button{color:inherit}a{color:var(--purple)}header,main,footer{max-width:1540px;margin:auto;padding-left:38px;padding-right:38px}header{padding-top:30px}header .top{display:flex;justify-content:space-between;align-items:center;gap:20px}.eyebrow{font-size:11px;letter-spacing:.15em;text-transform:uppercase;font-weight:750;color:var(--teal)}.offline{font-size:12px;color:var(--muted);border:1px solid var(--line);padding:6px 12px;border-radius:30px}.offline:before{content:"";display:inline-block;width:6px;height:6px;background:var(--teal);border-radius:100%;margin-right:8px}h1{font-size:clamp(28px,3vw,42px);line-height:1.17;letter-spacing:-.045em;font-weight:650;margin:19px 0 12px}header p{max-width:990px;margin:0;color:var(--muted);font-size:16px}.tabs{display:flex;gap:7px;border-bottom:1px solid var(--line);margin-top:29px}.tabs button{border:0;border-bottom:3px solid transparent;padding:13px 22px;background:transparent;font-weight:650;font-size:14px}.tabs button[aria-selected=true]{border-bottom-color:var(--purple);color:var(--purple);background:var(--purple-light);border-radius:8px 8px 0 0}.tabs .number{font:11px ui-monospace,monospace;margin-right:9px;opacity:.7}main{padding-top:24px}.panel[hidden]{display:none}.sectionline{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;margin-bottom:18px}h2{font-size:21px;line-height:1.25;letter-spacing:-.025em;margin:0 0 6px;font-weight:650}.sectionline p{margin:0;color:var(--muted);max-width:900px;font-size:14px}.controls{display:flex;align-items:center;gap:12px;flex-wrap:wrap;background:#ecefec;border:1px solid #e2e7e3;border-radius:10px;padding:13px 15px;margin-bottom:18px}.control{display:flex;gap:8px;align-items:center;font-size:12px;color:var(--muted)}select{min-height:35px;border:1px solid #ced7dc;background:white;border-radius:6px;padding:5px 30px 5px 9px;color:var(--ink);max-width:360px;font-size:13px}.check{display:flex;align-items:center;gap:6px;font-size:12px;white-space:nowrap}.check input{accent-color:var(--purple);width:15px;height:15px}.grow{flex:1}.plain{background:white;border:1px solid #cfd8dc;border-radius:6px;padding:7px 11px;font-size:12px}.compare{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px;align-items:start}.card{background:var(--card);border:1px solid var(--line);border-radius:13px;box-shadow:var(--shadow);overflow:hidden}.cardhead{padding:19px 22px 14px;display:flex;justify-content:space-between;gap:16px;min-height:91px}.kicker{font-size:10px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);font-weight:700;margin-bottom:6px}h3{margin:0;font-size:17px;line-height:1.3;font-weight:650;letter-spacing:-.015em}.badge{font-size:11px;font-weight:700;white-space:nowrap;border-radius:30px;padding:5px 9px;align-self:flex-start;background:var(--purple-light);color:var(--purple)}.badge.teal{background:#e9f4f1;color:var(--teal)}.canvas{border-top:1px solid #eef1f1;border-bottom:1px solid #eef1f1;background:linear-gradient(135deg,#fdfefd,#fafbfa);position:relative}.canvas svg{display:block;width:100%;height:auto;min-height:350px;max-height:510px}.cardfoot{padding:16px 22px 19px}.metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:13px}.metric .value{font-size:24px;font-weight:650;line-height:1.1;letter-spacing:-.035em}.metric .label{font-size:10px;line-height:1.35;margin-top:6px;color:var(--muted)}.metric .value.small{font-size:18px}.note{font-size:12px;line-height:1.55;color:var(--muted);margin:0}.note strong{color:var(--ink);font-weight:600}.subcontrols{padding:11px 16px;background:#fbfcfc;border-bottom:1px solid #eef1f1;display:flex;gap:10px;align-items:center;flex-wrap:wrap;min-height:57px}.subcontrols select{max-width:205px;min-height:29px;font-size:11px}.subcontrols .control{font-size:11px}.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:11px;color:var(--muted);padding:0 0 12px}.dot{display:inline-block;height:8px;width:8px;border-radius:50%;background:var(--ink);margin-right:5px}.dot.teal{background:var(--teal)}.dot.amber{background:var(--amber)}.diamond{display:inline-block;height:8px;width:8px;border:1.5px solid var(--coral);transform:rotate(45deg);margin:0 6px 0 2px}.strip{display:flex;flex-wrap:wrap;align-items:center;gap:12px;background:#eef2f4;border:1px solid #dfe6e9;border-radius:9px;padding:13px 16px;margin-top:18px;color:var(--muted);font-size:12px}.strip b{font-weight:650;color:var(--ink)}.tablecard{border:1px solid var(--line);border-radius:11px;overflow:hidden;background:white;margin-top:20px}.tabletitle{padding:13px 18px;font-size:13px;font-weight:650;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;gap:20px}.tabletitle span{font-weight:400;color:var(--muted);font-size:11px}table{width:100%;border-collapse:collapse;font-size:12px}th,td{text-align:left;padding:10px 16px;border-bottom:1px solid #edf0f1}th{font-size:10px;letter-spacing:.03em;color:var(--muted);font-weight:650;background:#fbfcfc}tr:last-child td{border-bottom:0}tr.selectable{cursor:pointer}tr.selectable:hover{background:#f7f6fc}tr.selected{background:var(--purple-light)}td:first-child{font-weight:550}td.num{text-align:center;font-variant-numeric:tabular-nums}.muted{color:var(--muted)}.mono{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}.chiprow{display:flex;gap:6px;flex-wrap:wrap}.chip{border:1px solid #dbe2e6;border-radius:5px;background:#fff;padding:3px 7px;font-size:10px;white-space:nowrap}.chip.active{background:var(--purple-light);border-color:#b7a5e6;color:var(--purple)}.summaryblock{margin-top:20px;border:1px solid var(--line);border-radius:10px;background:white}.summaryblock summary{padding:13px 17px;font-size:12px;font-weight:600;cursor:pointer}.summarybody{padding:0 17px 17px;font-size:12px;color:var(--muted)}pre{font-size:11px;white-space:pre-wrap;overflow-wrap:anywhere;padding:14px;background:#f5f7f7;border:1px solid var(--line);border-radius:7px;max-height:320px;overflow:auto}.status{padding:12px 15px;border:1px solid #dce6e5;background:#edf5f2;border-radius:8px;font-size:12px;min-height:63px;margin-top:18px}.status .changed{color:var(--coral);font-weight:700}.status .same{color:var(--teal);font-weight:700}.twonotes{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:20px}.twonotes article{background:#edf0ed;border-radius:9px;padding:16px 18px}.twonotes h4{margin:0 0 7px;font-size:12px}.twonotes p{font-size:12px;color:var(--muted);margin:0}footer{padding-top:26px;padding-bottom:28px;color:var(--muted);font-size:11px;display:flex;justify-content:space-between;gap:20px}.svg-label{font-family:Inter,ui-sans-serif,system-ui,sans-serif;fill:var(--ink);paint-order:stroke;stroke:#fff;stroke-width:3px;stroke-linejoin:round}.svg-small{font-size:11px}.svg-tiny{font-size:9px}.svg-muted{fill:var(--muted)}.svg-edge{fill:none;stroke-linecap:round;stroke-linejoin:round}.interactive{cursor:pointer}.interactive:focus{outline:none;filter:drop-shadow(0 0 3px #a58cdb)}.faded{opacity:.14}.warning-empty{padding:30px;min-height:420px}.warning-empty h4{font-size:19px}.divider{height:1px;background:var(--line);margin:15px 0}.matrix-label{font-size:11px}.wrap-table{overflow:auto}
@media(min-width:1350px){.canvas svg{min-height:430px}}@media(max-width:1000px){header,main,footer{padding-left:20px;padding-right:20px}.compare{gap:14px}.cardhead{padding:16px}.cardfoot{padding:15px}.metric .value{font-size:21px}.metrics{gap:8px}.canvas svg{min-height:300px}.controls{gap:9px}.tabletitle span{display:none}}@media(max-width:760px){.compare,.twonotes{grid-template-columns:1fr}.sectionline{display:block}.tabs button{padding:12px 11px;font-size:12px}.tabs .number{display:none}header .offline{display:none}.controls{align-items:stretch}.control{flex-wrap:wrap}.control select{max-width:100%}.grow{display:none}.metrics{gap:13px}.canvas svg{min-height:330px;max-height:none}.tablecard{overflow:auto}table{min-width:540px}footer{display:block}h1{font-size:31px}.sectionline h2{font-size:20px}.cardhead{min-height:83px}.twonotes{gap:12px}.offline{display:none}}
@media print{.tabs,.controls,.subcontrols,footer button{display:none}.panel[hidden]{display:block}.panel{break-before:page}.compare{grid-template-columns:1fr 1fr}.card{break-inside:avoid;box-shadow:none}.canvas svg{min-height:0}.tablecard{break-inside:avoid}body{background:white}header{padding-top:0}}
</style>
</head>
<body>
<header>
 <div class="top"><div class="eyebrow">DiagramaticMaximalism · Q63</div><div class="offline">Self-contained · works offline</div></div>
 <h1>Diagrams, decoders, and certified costs.</h1>
 <p>Compare what geometric incidence, surface adjacency, and crossing signs preserve. Every displayed count refers to the embedded certificate data; SVG coordinates are for viewing.</p>
 <nav class="tabs" role="tablist" aria-label="Comparisons">
  <button role="tab" aria-selected="true" aria-controls="incidence-panel" id="incidence-tab" data-tab="incidence"><span class="number">01</span>Incidence &amp; Fano</button>
  <button role="tab" aria-selected="false" aria-controls="graph-panel" id="graph-tab" data-tab="graph"><span class="number">02</span>Plane &amp; surfaces</button>
  <button role="tab" aria-selected="false" aria-controls="braid-panel" id="braid-tab" data-tab="braid"><span class="number">03</span>Braids &amp; permutations</button>
 </nav>
</header>
<main>
<section class="panel" id="incidence-panel" role="tabpanel" aria-labelledby="incidence-tab">
 <div class="sectionline"><div><h2 id="incidence-heading">The Fano incidence structure, in two media</h2><p id="incidence-intro">Left: membership on marked geometric supports. Right: point–block membership becomes adjacency in the typed Heawood graph.</p></div></div>
 <div class="controls">
  <label class="control">Subject <select id="incidence-subject" aria-label="Incidence subject"></select></label>
  <label class="control">Layout <select id="incidence-layout" aria-label="Geometric layout"></select></label>
  <label class="control">Point <select id="incidence-point" aria-label="Highlight point"></select></label>
  <label class="control">Block <select id="incidence-block" aria-label="Highlight block"></select></label>
  <label class="check"><input type="checkbox" id="incidence-labels" checked>Labels</label>
 </div>
 <div class="compare">
  <article class="card"><div class="cardhead"><div><div class="kicker">Geometric incidence decoder</div><h3 id="incidence-left-title">Six segments + one circle</h3></div><span class="badge" id="incidence-left-badge">Exact witness</span></div>
   <div class="subcontrols"><span class="note" id="incidence-field"></span></div>
   <div class="canvas" id="incidence-drawing"></div>
   <div class="cardfoot"><div class="metrics" id="incidence-metrics"></div><div class="legend" id="incidence-legend"></div><p class="note" id="incidence-left-note"></p></div>
  </article>
  <article class="card"><div class="cardhead"><div><div class="kicker" id="incidence-right-kicker">Typed graph on an orientable surface</div><h3 id="incidence-right-title">Heawood graph · torus</h3></div><span class="badge teal" id="incidence-right-badge">0 crossings</span></div>
   <div class="subcontrols" id="incidence-atlas-controls"><label class="control">Face <select id="incidence-face" aria-label="Highlight Heawood face"></select></label><label class="control">Paired edge <select id="incidence-edge" aria-label="Highlight paired Heawood edge"></select></label></div>
   <div class="canvas" id="incidence-right"></div>
   <div class="cardfoot"><div class="metrics" id="incidence-right-metrics"></div><p class="note" id="incidence-right-note"></p><div class="divider"></div><div class="chiprow" id="incidence-map"></div></div>
  </article>
 </div>
 <div class="strip" id="incidence-strip"></div>
 <div class="tablecard" id="fano-comparison"><div class="tabletitle">Four exact Fano layouts<span>Select a row to inspect its witness.</span></div><table><thead><tr><th>Layout</th><th>Field</th><th>Curved primitives</th><th>Unmarked pair crossings</th><th>Euclidean group order</th><th>Topological group order</th></tr></thead><tbody id="fano-table-body"></tbody></table></div>
 <details class="summaryblock"><summary>Decoder and exact certificate values</summary><div class="summarybody"><p id="incidence-definition"></p><pre id="incidence-exact"></pre></div></details>
</section>

<section class="panel" id="graph-panel" role="tabpanel" aria-labelledby="graph-tab" hidden>
 <div class="sectionline"><div><h2>Keep the graph. Change the ambient surface.</h2><p>Each plane path follows its rational certificate, including the declared crossing order. The surface atlas is reconstructed from the certified cyclic neighbor orders.</p></div></div>
 <div class="controls"><label class="control">Graph <select id="graph-subject" aria-label="Graph subject"></select></label><label class="check"><input type="checkbox" id="graph-labels" checked>Vertex and edge IDs</label><label class="check"><input type="checkbox" id="graph-crossings" checked>Mark artificial intersections</label><label class="check" id="graph-incidental-wrap"><input type="checkbox" id="graph-incidental">Use the avoidable K₄ crossing</label><span class="grow"></span><button class="plain" id="graph-clear">Clear selection</button></div>
 <div class="compare">
  <article class="card"><div class="cardhead"><div><div class="kicker">Plane · original graph paths</div><h3 id="graph-plane-title"></h3></div><span class="badge" id="graph-plane-badge"></span></div>
   <div class="subcontrols"><span class="note" id="graph-plane-subtitle"></span></div><div class="canvas" id="graph-plane"></div>
   <div class="cardfoot"><div class="metrics" id="graph-plane-metrics"></div><div class="legend"><span><i class="dot"></i>graph vertex</span><span><i class="diamond"></i>artificial intersection; no graph vertex</span></div><p class="note" id="graph-plane-note"></p></div>
  </article>
  <article class="card"><div class="cardhead"><div><div class="kicker">Closed orientable surface · face gluing atlas</div><h3 id="graph-surface-title"></h3></div><span class="badge teal">0 crossings on the quotient</span></div>
   <div class="subcontrols"><label class="control">Face <select id="graph-face" aria-label="Highlight surface face"></select></label><label class="control">Paired edge <select id="graph-edge" aria-label="Highlight paired surface edge"></select></label></div><div class="canvas" id="graph-surface"></div>
   <div class="cardfoot"><div class="metrics" id="graph-surface-metrics"></div><p class="note" id="graph-surface-note"></p></div>
  </article>
 </div>
 <div class="strip" id="graph-selection"></div>
 <div class="tablecard"><div class="tabletitle">Certified graph costs and symmetry groups<span>Group orders refer to the selected witnesses, unless labeled abstract.</span></div><table><thead><tr><th>Graph</th><th>Vertices / edges</th><th>Plane crossing minimum</th><th>Orientable genus minimum</th><th>Abstract group</th><th>Plane map group</th><th>Surface map group</th></tr></thead><tbody id="graph-table-body"></tbody></table></div>
 <div class="twonotes"><article><h4>How the atlas is decoded</h4><p>Every face walk is unfolded into a polygon. Glue the two sides with the same edge ID, matching equal endpoint IDs and reversing the boundary traversal. Repeated vertex labels are copies of one vertex in this unfolding. Polygon distances and angles have no metric meaning.</p></article><article><h4>Which symmetry group is being counted?</h4><p>The plane map fixes the designated outer face. The closed surface map has no outer face. Both allow a global orientation reversal. Euclidean plane isometries form a separate group; typed graph symmetries also preserve vertex types.</p></article></div>
 <details class="summaryblock"><summary>Rotation, face walks, and exact path data</summary><div class="summarybody"><pre id="graph-exact"></pre></div></details>
</section>

<section class="panel" id="braid-panel" role="tabpanel" aria-labelledby="braid-tab" hidden>
 <div class="sectionline"><div><h2>For a braid, crossing signs change the denotation.</h2><p>Read words from top to bottom. For a positive generator, the right incoming strand passes over. Forgetting over/under gives the endpoint permutation.</p></div></div>
 <div class="controls"><label class="control">Certificate <select id="braid-subject" aria-label="Braid example"></select></label><label class="check"><input type="checkbox" id="braid-shortest">Show shortest certified word</label><label class="control">Letter <select id="braid-position" aria-label="Selected braid letter"></select></label><label class="control">Edit <select id="braid-edit" aria-label="Braid edit"><option value="none">Unchanged</option><option value="flip">Reverse sign</option><option value="delete">Delete letter</option></select></label></div>
 <div class="compare">
  <article class="card"><div class="cardhead"><div><div class="kicker">Signed braid · boundary fixed</div><h3 id="braid-signed-title"></h3></div><span class="badge" id="braid-n"></span></div><div class="subcontrols"><span class="mono" id="braid-word" style="font-size:13px"></span></div><div class="canvas" id="braid-signed"></div><div class="cardfoot"><div class="metrics" id="braid-signed-metrics"></div><p class="note">A gap marks the <strong>underpassing</strong> strand. Strand colors track top endpoint labels. The crossing sign uses the convention printed above; it is not inferred from screen slope.</p></div></article>
  <article class="card"><div class="cardhead"><div><div class="kicker">Permutation · crossing sign forgotten</div><h3>Unsigned adjacent transpositions</h3></div><span class="badge teal" id="permutation-n"></span></div><div class="subcontrols"><span class="mono" id="permutation-word" style="font-size:13px"></span></div><div class="canvas" id="braid-permutation"></div><div class="cardfoot"><div class="metrics" id="braid-permutation-metrics"></div><p class="note">The diagram records only which top label reaches each bottom slot. Its crossings have <strong>no over/under datum</strong>. The shortest adjacent-transposition length equals the inversion count of that permutation.</p></div></article>
 </div>
 <div class="status" id="braid-status" aria-live="polite"></div>
 <div class="strip" id="braid-boundary"></div>
 <div class="tablecard"><div class="tabletitle">The same laws have different statuses in different media<span>A = ambient/native equality · L = local diagram rule · E = external computation</span></div><table><thead><tr><th>Law / query</th><th>Signed plane projection</th><th>Spatial geometric braid</th><th>Permutation semantics</th></tr></thead><tbody><tr><td>Far commutativity, |i−j| ≥ 2</td><td>A</td><td>A</td><td>Native equality</td></tr><tr><td>Inverse cancellation</td><td>L (Reidemeister II)</td><td>A</td><td>sᵢ² = 1</td></tr><tr><td>Artin relation</td><td>L (Reidemeister III)</td><td>A</td><td>Adjacent-transposition relation</td></tr><tr><td>Reverse one crossing sign</td><td>May change the braid</td><td>May change the braid</td><td>Always unchanged</td></tr><tr><td>Exact equality test</td><td>E · faithful Artin action</td><td>E · faithful Artin action</td><td>Compare endpoint permutations</td></tr></tbody></table></div>
 <div class="twonotes"><article><h4>Individual edits do not partition the minimum</h4><p>In σ₁σ₁⁻¹, deleting either crossing alone changes the braid. Deleting both preserves it, and the certified minimum is 0. Select “Removable R2 pair” and inspect each edit.</p></article><article><h4>Invariant boundaries</h4><p>Equal writhe and equal closure linking numbers do not imply braid equality. The pure commutator certificate gives a counterexample. Artin action equality decides fixed-strand braid equality here; it does not decide equivalence of link closures.</p></article></div>
 <details class="summaryblock"><summary>Exact Artin action and certified lower / upper bounds</summary><div class="summarybody"><p>Signed integers encode free-group letters: −i denotes xᵢ⁻¹. The browser recomputes the action by exact integer-word substitution and adjacent inverse cancellation. The certified minimum below belongs to the selected original braid; an edited word is not assigned that minimum.</p><pre id="braid-exact"></pre></div></details>
</section>
</main>
<footer><span>Q63 · Data-driven SVG gallery. No network requests or external libraries.</span><span>Verification belongs to the standalone checker. <button class="plain" id="download-data">Save embedded data</button></span></footer>
<script type="application/json" id="certificate-data">__DATA__</script>
<script>
'use strict';
const DATA=JSON.parse(document.getElementById('certificate-data').textContent);
const $=id=>document.getElementById(id), NS='http://www.w3.org/2000/svg';
const C={ink:'#162b3c',muted:'#5c6c76',purple:'#614ab3',teal:'#167c80',amber:'#bb751d',coral:'#c74c49',navy:'#294b66',line:'#cdd8dd'};
const graphs=DATA.graphs.certificates, subjects=DATA.incidence, braids=DATA.braids.examples;
const heawood=graphs.find(g=>g.id==='Heawood'), fano=subjects.find(s=>s.id==='fano_pg_2_2');
const map=DATA.derived.fano_heawood;
const names={fano_pg_2_2:'Fano · PG(2,2)',affine_ag_2_3:'Affine plane · AG(2,3)',pappus_9_3:'Pappus · 9₃',desargues_10_3:'Desargues · 10₃',K4:'K₄',K5:'K₅',K33:'K₃,₃',Heawood:'Heawood',MobiusKantor:'Möbius–Kantor'};
const layoutNames={six_segments_one_circle:'Rational median layout',rational_incircle_three_crossings:'Rational incircle layout',equilateral_six_segments_one_circle:'Equilateral layout',rational_apex_inside_two_crossings:'Rational apex-inside layout',rational_straight:'Rational straight supports'};
const braidNames={B3_identity:'Identity · 3 strands',B3_positive_generator:'Positive generator',B3_negative_generator:'Negative generator',B3_removable_R2_pair:'Removable R2 pair',B3_positive_R3:'Positive R3 word',B3_negative_R3:'Negative R3 word',B3_pure_commutator:'Pure commutator',B4_far_commutation:'Far commutation · 4 strands',B4_mixed_far_commutation:'Mixed-sign far commutation',B4_contextual_R3:'Contextual R3 · 4 strands'};
const state={incidence:0,layout:2,point:'',block:'',ifFace:'',ifEdge:'',graph:3,gFace:'',gEdge:'',gVertex:'',braid:1,position:0};
function elem(tag,attrs={},parent){const e=document.createElementNS(NS,tag);for(const[k,v]of Object.entries(attrs))e.setAttribute(k,String(v));if(parent)parent.appendChild(e);return e}
function textSvg(parent,x,y,text,attrs={}){const e=elem('text',{x,y,...attrs},parent);e.textContent=text;return e}
function title(e,s){const t=elem('title',{},e);t.textContent=s;return e}
function svgRoot(id,label,width=640,height=490){const box=$(id);box.replaceChildren();return elem('svg',{viewBox:`0 0 ${width} ${height}`,role:'img','aria-label':label},box)}
function opt(value,text){const e=document.createElement('option');e.value=value;e.textContent=text;return e}
function options(id,rows,value){const e=$(id);e.replaceChildren(...rows.map(([v,t])=>opt(v,t)));e.value=String(value)}
function clearElement(id){$(id).replaceChildren()}
function html(id,value){$(id).innerHTML=value}
function metric(value,label){return `<div class="metric"><div class="value${String(value).length>8?' small':''}">${value}</div><div class="label">${label}</div></div>`}
function rational(x){const a=String(x).split('/');return Number(a[0])/(a.length===2?Number(a[1]):1)}
function scalar(x,d=0){return Array.isArray(x)?rational(x[0])+rational(x[1])*Math.sqrt(d):rational(x)}
function xy(a,d=0){return a.map(x=>scalar(x,d))}
function transform(points,width=640,height=490,padding=49){const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);let minx=Math.min(...xs),maxx=Math.max(...xs),miny=Math.min(...ys),maxy=Math.max(...ys);let scale=Math.min((width-2*padding)/(maxx-minx||1),(height-2*padding)/(maxy-miny||1));const cx=(minx+maxx)/2,cy=(miny+maxy)/2;return{point:p=>[width/2+(p[0]-cx)*scale,height/2-(p[1]-cy)*scale],scale}}
function edgeKey(u,v){return Math.min(u,v)+','+Math.max(u,v)}
function interact(e,label,callback){e.setAttribute('tabindex','0');e.setAttribute('role','button');e.setAttribute('aria-label',label);e.classList.add('interactive');e.addEventListener('click',callback);e.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();callback()}})}
function activateTab(key){document.querySelectorAll('[data-tab]').forEach(e=>{const active=e.dataset.tab===key;e.setAttribute('aria-selected',active?'true':'false');e.tabIndex=active?0:-1});for(const k of['incidence','graph','braid'])$(k+'-panel').hidden=k!==key;if(key==='graph')renderGraph();else if(key==='braid')renderBraids();else renderIncidence()}
document.querySelectorAll('[data-tab]').forEach(e=>{e.addEventListener('click',()=>activateTab(e.dataset.tab));e.addEventListener('keydown',ev=>{if(!['ArrowLeft','ArrowRight','Home','End'].includes(ev.key))return;ev.preventDefault();const tabs=[...document.querySelectorAll('[data-tab]')];let n=tabs.indexOf(e);if(ev.key==='Home')n=0;else if(ev.key==='End')n=tabs.length-1;else n=(n+(ev.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length;activateTab(tabs[n].dataset.tab);tabs[n].focus()})});

function drawIncidence(subject,realization){
 const svg=svgRoot('incidence-drawing',`${names[subject.id]} geometric support witness`);
 if(!realization){
  const coords=subject.finite_model.point_coordinates;
  const pts=coords.map(c=>c.slice(0,2));const tr=transform(pts,640,490,110);
  const chosen=subject.blocks.find(b=>b.id===state.block);const members=new Set(chosen?chosen.points:[]);
  coords.forEach((p,i)=>{const label=subject.points[i],pos=tr.point(p.slice(0,2));let fill=members.has(label)?C.purple:C.teal;if(state.point===label)fill=C.purple;const g=elem('g',{},svg);elem('circle',{cx:pos[0],cy:pos[1],r:20,fill:fill,'fill-opacity':members.size&&!members.has(label)?.18:1},g);textSvg(g,...pos,`(${p[0]},${p[1]})`,{'text-anchor':'middle','dominant-baseline':'middle',fill:'white','font-size':12});textSvg(g,pos[0],pos[1]+38,label,{'text-anchor':'middle',class:'svg-label svg-small'});interact(g,`Point ${label}`,()=>{state.point=state.point===label?'':label;state.block='';renderIncidence()});title(g,`Finite-field point ${label}: (${p.join(',')})`)});
  textSvg(svg,320,35,'Finite-field point labels; no real supporting lines are asserted',{'text-anchor':'middle',class:'svg-label svg-small svg-muted'});return;
 }
 const points=Object.fromEntries(Object.entries(realization.points).map(([p,v])=>[p,xy(v,realization.quadratic_field)]));
 const bounds=Object.values(points).slice();for(const p of Object.values(realization.primitives)){if(p.kind==='circle'){const[u,v,w]=p.equation.map(rational),cx=-u/2,cy=-v/2,r=Math.sqrt(cx*cx+cy*cy-w);bounds.push([cx-r,cy-r],[cx+r,cy+r])}}
 const tr=transform(bounds,640,490,49);const incident=new Set(subject.blocks.filter(b=>b.points.includes(state.point)).map(b=>b.id));
 for(const[id,p]of Object.entries(realization.primitives)){
  const active=state.block?state.block===id:state.point?incident.has(id):true;const attr={fill:'none',stroke:p.kind==='circle'?C.purple:C.navy,'stroke-width':active&&(state.point||state.block)?3.4:2.2,opacity:active?1:.14,'stroke-linecap':'round'};let path;
  if(p.kind==='segment'){const a=tr.point(points[p.endpoints[0]]),b=tr.point(points[p.endpoints[1]]);path=elem('line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],...attr},svg)}else{const[u,v,w]=p.equation.map(rational),c=[-u/2,-v/2],pos=tr.point(c),r=Math.sqrt(c[0]*c[0]+c[1]*c[1]-w);path=elem('circle',{cx:pos[0],cy:pos[1],r:r*tr.scale,...attr},svg)}
  title(path,`Block ${id}: ${subject.blocks.find(b=>b.id===id).points.join(', ')}`);interact(path,`Select block ${id}`,()=>{state.block=state.block===id?'':id;state.point='';renderIncidence()});
 }
 const selectedMembers=new Set((subject.blocks.find(b=>b.id===state.block)||{points:[]}).points);
 for(const[id,p]of Object.entries(points)){const pos=tr.point(p),active=state.block?selectedMembers.has(id):state.point?state.point===id:true;const g=elem('g',{opacity:active?1:.32},svg);elem('circle',{cx:pos[0],cy:pos[1],r:state.point===id?7.5:5.5,fill:state.point===id?C.purple:C.ink,stroke:'white','stroke-width':1.5},g);if($('incidence-labels').checked){let dy=pos[1]<100?-13:pos[1]>390?22:-12;let dx=id==='O'?14:0;if(subject.id==='fano_pg_2_2'){const offsets={A:[0,-15],B:[-9,20],C:[9,20],D:[0,23],E:[12,-9],F:[-12,-9],O:[14,-12]};[dx,dy]=offsets[id]}const align=id==='O'?'start':'middle';textSvg(g,pos[0]+dx,pos[1]+dy,id,{'text-anchor':align,class:'svg-label','font-size':14,'font-weight':650})}title(g,`${id}: ${JSON.stringify(realization.points[id])}`);interact(g,`Select point ${id}`,()=>{state.point=state.point===id?'':id;state.block='';renderIncidence()})}
}

function drawMatrix(subject){
 const svg=svgRoot('incidence-right',`${names[subject.id]} exact incidence matrix`);const left=102,top=73,w=470/subject.blocks.length,h=300/subject.points.length;
 subject.blocks.forEach((b,j)=>{textSvg(svg,left+(j+.5)*w,top-12,b.id,{'text-anchor':'start',transform:`rotate(-45 ${left+(j+.5)*w} ${top-12})`,class:'svg-label matrix-label'});subject.points.forEach((p,i)=>{const yes=b.points.includes(p),active=(!state.point||state.point===p)&&(!state.block||state.block===b.id);const cell=elem('g',{opacity:active?1:.27},svg);elem('rect',{x:left+j*w+2,y:top+i*h+2,width:w-4,height:h-4,rx:4,fill:yes?'#e1f0ed':'#f0f3f4'},cell);if(yes)elem('circle',{cx:left+(j+.5)*w,cy:top+(i+.5)*h,r:Math.min(w,h)*.15,fill:C.teal},cell);title(cell,`${p} ${yes?'belongs to':'does not belong to'} ${b.id}`);interact(cell,`Select block ${b.id}`,()=>{state.block=state.block===b.id?'':b.id;state.point='';renderIncidence()})})});subject.points.forEach((p,i)=>{textSvg(svg,left-18,top+(i+.5)*h+4,p,{'text-anchor':'end',class:'svg-label matrix-label'})});textSvg(svg,320,420,'A filled cell denotes membership in the named block.',{'text-anchor':'middle',class:'svg-label svg-small svg-muted'});
}

function drawAtlas(container,graph,sel,callbacks,extra={}){
 const faces=DATA.derived.faces[graph.id],edgeIds=new Map(graph.edges.map(([u,v],i)=>[edgeKey(u,v),i]));
 const count=faces.length,cols=count<=4?2:3,rows=Math.ceil(count/cols),width=660,height=rows===3?550:490,cellw=width/cols,cellh=(height-30)/rows;
 const svg=svgRoot(container,`${names[graph.id]} surface face-polygon gluing atlas`,width,height),selectedFace=sel.face===''?-1:Number(sel.face),selectedEdge=sel.edge===''?-1:Number(sel.edge);
 const activeEdges=extra.activeEdges||null,activeVertices=extra.activeVertices||null;
 faces.forEach((face,f)=>{
  const row=Math.floor(f/cols),col=f%cols,rowCount=Math.min(cols,count-row*cols),cx=(width-rowCount*cellw)/2+(col+.5)*cellw,cy=21+(row+.5)*cellh;
  const radius=Math.min(cellw*.32,cellh*.34,86);const start=-Math.PI/2-Math.PI/face.length;
  const ps=face.map((_,i)=>[cx+radius*Math.cos(start+i*2*Math.PI/face.length),cy+radius*Math.sin(start+i*2*Math.PI/face.length)]);
  const group=elem('g',{'data-face':f},svg);const fill=selectedFace===f?'#eae4fa':'#edf2f1';const pg=elem('polygon',{points:ps.map(p=>p.join(',')).join(' '),fill,stroke:'none'},group);interact(pg,`Select face F${f}`,()=>callbacks.face(selectedFace===f?'':String(f)));
  textSvg(group,cx,cy+4,`F${f}`,{'text-anchor':'middle',fill:selectedFace===f?C.purple:'#85969d','font-size':15,'font-weight':600});
  face.forEach(([u,v],i)=>{
   const e=edgeIds.get(edgeKey(u,v)),a=ps[i],b=ps[(i+1)%ps.length],edgeSelected=e===selectedEdge,incident=activeEdges?activeEdges.has(e):true,selectedVertex=sel.vertex===''?null:Number(sel.vertex),nearVertex=selectedVertex===null||u===selectedVertex||v===selectedVertex;
   const fade=(selectedEdge>=0&&!edgeSelected)||(!incident)||(!nearVertex);
   const color=edgeSelected?C.purple:activeEdges&&incident?C.purple:C.navy;
   const line=elem('line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:color,'stroke-width':edgeSelected?4.5:2.1,opacity:fade?.18:1,'stroke-linecap':'round'},group);title(line,`e${e}: v${u} → v${v}, face F${f}; paired with the reversed dart`);interact(line,`Select paired edge e${e}`,()=>callbacks.edge(edgeSelected?'':String(e)));
   const dx=b[0]-a[0],dy=b[1]-a[1],length=Math.hypot(dx,dy),mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2;
   // Arrows follow the face traversal; paired sides traverse one edge oppositely.
   const ax=mx+dx/length*6,ay=my+dy/length*6,tx=dx/length,ty=dy/length;
   elem('path',{d:`M ${ax-7*tx+3*ty} ${ay-7*ty-3*tx} L ${ax} ${ay} L ${ax-7*tx-3*ty} ${ay-7*ty+3*tx}`,fill:'none',stroke:color,'stroke-width':1.5,opacity:fade?.18:1},group);
   if(extra.labels!==false){const rad=Math.hypot(mx-cx,my-cy);const lx=mx+(mx-cx)/rad*15,ly=my+(my-cy)/rad*15;const label=textSvg(group,lx,ly+3,`e${e}`,{'text-anchor':'middle',class:'svg-label svg-tiny',opacity:fade?.35:1,fill:edgeSelected?C.purple:C.muted});interact(label,`Select paired edge e${e}`,()=>callbacks.edge(edgeSelected?'':String(e)))}
  });
  face.forEach(([u],i)=>{
   const p=ps[i],isSelected=sel.vertex!==''&&Number(sel.vertex)===u,hasActive=activeVertices?activeVertices.has(u):true,fade=!hasActive;
   const color=graph.vertex_colors?(graph.vertex_colors[u]===0?C.teal:C.amber):C.ink;const dot=elem('circle',{cx:p[0],cy:p[1],r:isSelected?5.5:4.2,fill:color,stroke:'white','stroke-width':1.2,opacity:fade?.23:1},group);title(dot,`v${u}${extra.vertexNames&&extra.vertexNames[u]?' = '+extra.vertexNames[u]:''}; unfolded copy of this graph vertex`);if(callbacks.vertex)interact(dot,`Select vertex v${u}`,()=>callbacks.vertex(isSelected?'':String(u)));
   if(extra.labels!==false){const dx=p[0]-cx,dy=p[1]-cy,len=Math.hypot(dx,dy);textSvg(group,p[0]+dx/len*13,p[1]+dy/len*13+3,String(u),{'text-anchor':'middle',class:'svg-label svg-small','font-weight':600,opacity:fade?.3:1})}
  });
 });
 textSvg(svg,width/2,height-9,'Equal edge IDs are glued. Equal vertex IDs denote one vertex in the quotient.',{'text-anchor':'middle',class:'svg-label svg-small svg-muted'});
}

function incidenceControls(reset=false){
 const s=subjects[state.incidence];if(reset){state.layout=0;state.point='';state.block='';state.ifFace='';state.ifEdge=''}
 options('incidence-subject',subjects.map((s,i)=>[i,names[s.id]]),state.incidence);
 options('incidence-layout',s.realizations.length?s.realizations.map((r,i)=>[i,layoutNames[r.id]||r.id]):[['','Finite-field membership']],s.realizations.length?state.layout:'');$('incidence-layout').disabled=!s.realizations.length;
 options('incidence-point',[['','All points'],...s.points.map(p=>[p,p])],state.point);options('incidence-block',[['','All blocks'],...s.blocks.map(b=>[b.id,b.id])],state.block);
}
function renderIncidence(){
 incidenceControls();const s=subjects[state.incidence],r=s.realizations[state.layout],isFano=s.id===fano.id;
 $('incidence-heading').textContent=isFano?'The Fano incidence structure, in two media':`${names[s.id]} · geometric and combinatorial incidence`;
 $('incidence-intro').textContent=isFano?'Left: membership on marked geometric supports. Right: point–block membership becomes adjacency in the typed Heawood graph.':'The geometric witness and membership ledger use the same named points and blocks. An absent real witness is stated explicitly.';
 $('incidence-left-title').textContent=r?(isFano?'Six segments + one circle':`${s.blocks.length} straight segments`):'Finite affine plane over 𝔽₃';
 $('incidence-left-badge').textContent=r?'Exact witness':'Straight real witness obstructed';
 $('incidence-field').textContent=r?`${layoutNames[r.id]||r.id} · coefficient field ${r.quadratic_field?'ℚ(√'+r.quadratic_field+')':'ℚ'}`:'Coordinates are finite-field labels. The drawn grid is only an index.';
 drawIncidence(s,r);
 html('incidence-legend',r?'<span><i class="dot"></i>marked point</span>'+(r.curved_count?'<span style="color:var(--purple)">purple support = circle</span>':'<span>segments span the declared line members</span>'):'<span><i class="dot teal"></i>finite-field point label</span><span>purple = selected membership</span>');
 html('incidence-metrics',metric(s.points.length,'marked points')+metric(s.blocks.length,'blocks / supports')+metric(r?r.curved_count:'—','curved primitives')+metric(r?r.intersection_counts.unmarked_pair_crossings:'—','unmarked pair crossings'));
 $('incidence-left-note').innerHTML=r?'A marked point belongs to a block exactly when it lies on its supporting line or circle. <strong>An unmarked intersection adds no incidence.</strong> Counts are primitive-pair events; tangencies are counted separately.':'The finite model supplies all point–block memberships. The Sylvester–Gallai obstruction excludes an injective, noncollinear realization by exact real supporting-line incidence.';
 $('incidence-atlas-controls').hidden=!isFano;$('fano-comparison').hidden=!isFano;clearElement('incidence-map');
 if(isFano){
  const faces=DATA.derived.faces[heawood.id];options('incidence-face',[['','All faces'],...faces.map((_,i)=>[i,'Face F'+i])],state.ifFace);options('incidence-edge',[['','All edge pairs'],...heawood.edges.map(([u,v],i)=>[i,`e${i} · ${u}—${v}`])],state.ifEdge);
  const vertexNames=Object.fromEntries([...Object.entries(map.points),...Object.entries(map.blocks)].map(([k,v])=>[v,k]));let activeVertices=null,activeEdges=null;
  if(state.point||state.block){const v=state.point?map.points[state.point]:map.blocks[state.block];activeVertices=new Set([v]);activeEdges=new Set();heawood.edges.forEach(([a,b],i)=>{if(a===v||b===v){activeEdges.add(i);activeVertices.add(a);activeVertices.add(b)}})}
  drawAtlas('incidence-right',heawood,{face:state.ifFace,edge:state.ifEdge,vertex:''},{face:v=>{state.ifFace=v;renderIncidence()},edge:v=>{state.ifEdge=v;renderIncidence()},vertex:v=>{if(v===''){state.point='';state.block=''}else{const id=vertexNames[Number(v)];if(Object.hasOwn(map.points,id)){state.point=state.point===id?'':id;state.block=''}else{state.block=state.block===id?'':id;state.point=''}}renderIncidence()}},{activeVertices,activeEdges,vertexNames,labels:$('incidence-labels').checked});
  $('incidence-right-kicker').textContent='Typed graph on an orientable surface';$('incidence-right-title').textContent='Heawood graph · torus';$('incidence-right-badge').textContent='0 crossings on the quotient';
  html('incidence-right-metrics',metric(heawood.n,'graph vertices')+metric(heawood.edges.length,'incidence edges')+metric(faces.length,'faces after gluing')+metric(heawood.surface.genus,'orientable genus'));
  $('incidence-right-note').innerHTML='<strong>Glue equally labeled edges, matching their vertex IDs.</strong> Every polygon unfolds one face; repeated labels denote copies of the same quotient vertex. Teal vertices are points; amber vertices are blocks. These polygons assert no Euclidean symmetry.';
  for(const[id,v]of [...Object.entries(map.points),...Object.entries(map.blocks)]){const b=document.createElement('button');b.className='chip'+((state.point===id||state.block===id)?' active':'');b.textContent=`${v} = ${id}`;b.addEventListener('click',()=>{if(Object.hasOwn(map.points,id)){state.point=state.point===id?'':id;state.block=''}else{state.block=state.block===id?'':id;state.point=''}renderIncidence()});$('incidence-map').appendChild(b)}
  html('incidence-strip',`<b>Different costs, same incidence relation.</b><span>Curve minimum: <b>${r.curve_minimum.value}</b> in the segment/circle language. Typed abstract automorphism order: <b>${s.automorphisms.order}</b>. Primitive-kind order: <b>${r.symmetry.primitive_colored.order}</b>. Selected layout metric order: <b>${r.symmetry.euclidean.order}</b>.</span>`);
  const body=$('fano-table-body');body.replaceChildren();fano.realizations.forEach((v,i)=>{const tr=document.createElement('tr');tr.className='selectable'+(i===state.layout?' selected':'');tr.tabIndex=0;const top=v.symmetry.topological?v.symmetry.topological.order:`≥ ${v.symmetry.euclidean.order}; exact not certified`;tr.innerHTML=`<td>${layoutNames[v.id]}</td><td>${v.quadratic_field?'ℚ(√'+v.quadratic_field+')':'ℚ'}</td><td class="num">${v.curved_count}</td><td class="num">${v.intersection_counts.unmarked_pair_crossings}</td><td class="num">${v.symmetry.euclidean.order}</td><td>${top}</td>`;const choose=()=>{state.layout=i;renderIncidence()};tr.addEventListener('click',choose);tr.addEventListener('keydown',e=>{if(e.key==='Enter')choose()});body.appendChild(tr)});
 }else{
  drawMatrix(s);$('incidence-right-kicker').textContent='Exact combinatorial membership';$('incidence-right-title').textContent='Point × block incidence matrix';$('incidence-right-badge').textContent='Type-preserving data';
  const memberships=s.blocks.reduce((a,b)=>a+b.points.length,0);html('incidence-right-metrics',metric(s.points.length,'point IDs')+metric(s.blocks.length,'block IDs')+metric(memberships,'memberships')+metric(s.automorphisms.order,'abstract group order'));
  $('incidence-right-note').innerHTML='Rows are named points; columns are named blocks. A filled cell is exactly a declared membership. Selecting a block highlights its members in both views.';
  html('incidence-strip',`<b>${names[s.id]}.</b><span>${r?'Certified curve minimum: <b>'+r.curve_minimum.value+'</b>. Exact metric symmetry order: <b>'+r.symmetry.euclidean.order+'</b>.':'An exact finite model and the real supporting-line obstruction are supplied.'} Abstract type-preserving automorphism order: <b>${s.automorphisms.order}</b>.</span>`);
 }
 $('incidence-definition').textContent='The geometry decoder tests every named point against every complete supporting line or circle. Segment endpoints must span all members of their block. Graph adjacency uses a separate vertex for each point and for each block. Neither decoder turns an arbitrary drawn crossing into a new named point. The four Fano crossing totals are witness costs; a global crossing minimum over all mixed realizations is not asserted here.';
 $('incidence-exact').textContent=JSON.stringify({subject:s.id,points:s.points,blocks:s.blocks,realization:r?{...r,symmetry:Object.fromEntries(Object.entries(r.symmetry).map(([k,v])=>[k,{order:v.order,...(v.proof?{proof:v.proof}:{})}]))}:null,obstructions:{sylvester_gallai:!!s.sg_obstruction,pseudoline:!!s.pseudoline_obstruction},...(isFano?{fano_to_heawood:map}:{})},null,2);
}

function drawPlane(g,p){
 const svg=svgRoot('graph-plane',`${names[g.id]} certified plane drawing`);const ps=p.positions.map(v=>xy(v)),tr=transform(ps,640,490,51),positions=ps.map(tr.point),edgeSelected=state.gEdge===''?-1:Number(state.gEdge),vertexSelected=state.gVertex===''?-1:Number(state.gVertex),labels=$('graph-labels').checked;
 for(let e=0;e<g.edges.length;e++){const[u,v]=g.edges[e],ids=[u,...p.edge_crossing_orders[e].map(k=>g.n+k),v],pts=ids.map(i=>positions[i]),active=(edgeSelected<0||edgeSelected===e)&&(vertexSelected<0||u===vertexSelected||v===vertexSelected),color=edgeSelected===e?C.purple:C.navy;const path=elem('polyline',{points:pts.map(p=>p.join(',')).join(' '),fill:'none',stroke:color,'stroke-width':edgeSelected===e?4:2.2,opacity:active?1:.15,'stroke-linejoin':'round','stroke-linecap':'round'},svg);title(path,`e${e}: v${u}—v${v}${p.edge_crossing_orders[e].length?'; crosses at '+p.edge_crossing_orders[e].map(k=>'x'+k).join(', '):''}`);interact(path,`Select edge e${e}`,()=>{state.gEdge=state.gEdge===String(e)?'':String(e);state.gVertex='';renderGraph()});
  if(labels){let longest=0,mi=0;for(let i=0;i<pts.length-1;i++){const l=Math.hypot(pts[i+1][0]-pts[i][0],pts[i+1][1]-pts[i][1]);if(l>longest){longest=l;mi=i}}const a=pts[mi],b=pts[mi+1],mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy);textSvg(svg,mx-dy/l*7,my+dx/l*7,`e${e}`,{'text-anchor':'middle',class:'svg-label svg-tiny',opacity:active?.8:.18})}
 }
 if($('graph-crossings').checked){p.crossings.forEach(([a,b],i)=>{const[x,y]=positions[g.n+i],d=7.2;const marker=elem('path',{d:`M ${x} ${y-d} L ${x+d} ${y} L ${x} ${y+d} L ${x-d} ${y} Z`,fill:'none',stroke:C.coral,'stroke-width':1.6,'stroke-dasharray':'2.4 1.3'},svg);title(marker,`Artificial intersection x${i} of original edges e${a} and e${b}; not a graph vertex`);if(labels)textSvg(svg,x+10,y-9,`x${i}`,{class:'svg-label svg-small',fill:C.coral})})}
 for(let v=0;v<g.n;v++){const[x,y]=positions[v],active=vertexSelected<0||vertexSelected===v||(g.edges.some(([a,b])=>(a===vertexSelected&&b===v)||(b===vertexSelected&&a===v))),group=elem('g',{opacity:active?1:.22},svg),color=g.vertex_colors?(g.vertex_colors[v]===0?C.teal:C.amber):C.ink;elem('circle',{cx:x,cy:y,r:vertexSelected===v?7.8:6,fill:color,stroke:'white','stroke-width':1.6},group);if(labels){const dx=x-320,dy=y-245,l=Math.hypot(dx,dy)||1;textSvg(group,x+dx/l*15,y+dy/l*15+4,String(v),{'text-anchor':'middle',class:'svg-label svg-small','font-weight':700})}title(group,`Graph vertex v${v}; exact position ${JSON.stringify(p.positions[v])}`);interact(group,`Select vertex v${v}`,()=>{state.gVertex=state.gVertex===String(v)?'':String(v);state.gEdge='';renderGraph()})}
}
function renderGraph(){
 const g=graphs[state.graph],incidental=g.id==='K4'&&$('graph-incidental').checked,p=incidental?g.incidental_example:g.planar,faces=DATA.derived.faces[g.id];
 options('graph-subject',graphs.map((g,i)=>[i,names[g.id]]),state.graph);$('graph-incidental-wrap').hidden=g.id!=='K4';options('graph-face',[['','All faces'],...faces.map((_,i)=>[i,`Face F${i}`])],state.gFace);options('graph-edge',[['','All edge pairs'],...g.edges.map(([u,v],i)=>[i,`e${i} · ${u}—${v}`])],state.gEdge);
 $('graph-plane-title').textContent=`${names[g.id]} · ${incidental?'avoidable crossing witness':'minimum-crossing witness'}`;$('graph-plane-badge').textContent=`${p.claimed_crossings} ${p.claimed_crossings===1?'crossing':'crossings'}`;
 $('graph-plane-subtitle').textContent='Original edges are polylines through their certified crossing records.';
 drawPlane(g,p);drawAtlas('graph-surface',g,{face:state.gFace,edge:state.gEdge,vertex:state.gVertex},{face:v=>{state.gFace=v;renderGraph()},edge:v=>{state.gEdge=v;state.gVertex='';renderGraph()},vertex:v=>{state.gVertex=v;state.gEdge='';renderGraph()}},{labels:$('graph-labels').checked});
 html('graph-plane-metrics',metric(p.claimed_crossings,'crossings in this drawing')+metric(g.lower_bound.value,'certified crossing minimum')+metric(g.symmetry.plane_automorphisms.length,'minimum-witness plane map group')+metric(g.symmetry.plane_euclidean_isometries.length,'minimum-witness isometry group'));
 $('graph-plane-note').innerHTML=incidental?'The displayed K₄ drawing has one avoidable crossing. The certified minimum is 0. Symmetry numbers above refer to the separate minimum-crossing witness.':'A hollow diamond marks a degree-4 record used by the plane certificate. The original graph has no vertex there: the two paths retain their original edge IDs. No over/under choice is part of this graph drawing.';
 $('graph-surface-title').textContent=`${names[g.id]} · ${g.surface.genus===0?'sphere':'torus'}`;
 html('graph-surface-metrics',metric(g.surface.genus,'minimum orientable genus')+metric(faces.length,'face polygons')+metric(g.n-g.edges.length+faces.length,'Euler characteristic')+metric(g.symmetry.surface_automorphisms.length,'surface map group order'));
 const typed=g.symmetry.color_preserving_surface_automorphisms;$('graph-surface-note').innerHTML=`<strong>${g.n} vertices and ${g.edges.length} edges on the quotient.</strong> Each original edge has exactly two polygon-side copies. ${typed?'The subgroup preserving both vertex types has order <strong>'+typed.length+'</strong>. ':''}The atlas unfolds a combinatorial embedding; polygon shapes have no metric claim.`;
 let selection='Select an edge to highlight both polygon sides and its plane path. Select a vertex to highlight its incident paths.';
 if(state.gEdge!==''){const e=Number(state.gEdge),[u,v]=g.edges[e],where=[];faces.forEach((f,k)=>f.forEach(([a,b])=>{if(edgeKey(a,b)===edgeKey(u,v))where.push(`F${k}: ${a}→${b}`)}));selection=`<b>e${e}: v${u}—v${v}.</b> Paired directed sides: ${where.join(' · ')}.`}else if(state.gVertex!==''){const v=Number(state.gVertex),edges=g.edges.flatMap(([a,b],i)=>a===v||b===v?['e'+i]:[]);selection=`<b>Vertex v${v}.</b> Incident edges: ${edges.join(', ')}. All polygon labels ${v} denote this same quotient vertex.`}else if(state.gFace!==''){const f=Number(state.gFace);selection=`<b>Face F${f}.</b> Directed boundary: ${faces[f].map(([u])=>u).join(' → ')} → ${faces[f][0][0]}.`}
 html('graph-selection',selection);
 const body=$('graph-table-body');body.replaceChildren();graphs.forEach((a,i)=>{const tr=document.createElement('tr');tr.className='selectable'+(i===state.graph?' selected':'');tr.tabIndex=0;tr.innerHTML=`<td>${names[a.id]}</td><td>${a.n} / ${a.edges.length}</td><td class="num">${a.lower_bound.value}</td><td class="num">${a.surface.genus}</td><td class="num">${a.symmetry.automorphisms.length}</td><td class="num">${a.symmetry.plane_automorphisms.length}</td><td class="num">${a.symmetry.surface_automorphisms.length}</td>`;const choose=()=>{state.graph=i;state.gFace='';state.gEdge='';state.gVertex='';$('graph-incidental').checked=false;renderGraph()};tr.addEventListener('click',choose);tr.addEventListener('keydown',ev=>{if(ev.key==='Enter')choose()});body.appendChild(tr)});
 $('graph-exact').textContent=JSON.stringify({id:g.id,vertices:g.n,edges:g.edges,planar:p,lower_bound:g.lower_bound,surface:g.surface,face_darts:faces},null,2);
}

const subDigits=['₀','₁','₂','₃','₄','₅','₆','₇','₈','₉'];
function genText(a,sign=true){return(sign?'σ':'s')+String(Math.abs(a)).split('').map(x=>subDigits[+x]).join('')+(sign&&a<0?'⁻¹':'')}
function wordText(w,sign=true){return w.length?w.map(a=>genText(a,sign)).join(' '):'1 (identity)'}
function permutation(n,word){const p=Array.from({length:n},(_,i)=>i+1);for(const a of word){const i=Math.abs(a)-1;[p[i],p[i+1]]=[p[i+1],p[i]]}return p}
function inversions(p){let count=0;for(let i=0;i<p.length;i++)for(let j=i+1;j<p.length;j++)if(p[i]>p[j])count++;return count}
function artin(n,word){
 const results=[];for(let basis=1;basis<=n;basis++){let expression=[basis];for(const generator of [...word].reverse()){const i=Math.abs(generator),next=[];for(const letter of expression){const j=Math.abs(letter);let subst;if(generator>0&&j===i)subst=[i+1];else if(generator>0&&j===i+1)subst=[-i-1,i,i+1];else if(generator<0&&j===i)subst=[i,i+1,-i];else if(generator<0&&j===i+1)subst=[i];else subst=[j];if(letter<0)subst=subst.slice().reverse().map(a=>-a);for(const a of subst){if(next.length&&next[next.length-1]===-a)next.pop();else next.push(a)}}expression=next}results.push(expression)}return results;
}
function drawBraid(container,n,word,signed,selected){
 const svg=svgRoot(container,signed?'Signed top-to-bottom braid diagram':'Unsigned permutation diagram',640,490),palette=[C.teal,C.purple,C.amber,C.coral];
 const top=61,bottom=420,step=(bottom-top)/Math.max(word.length,1),gap=n===3?140:110,left=320-gap*(n-1)/2,labels=Array.from({length:n},(_,i)=>i+1),x=i=>left+i*gap;
 const line=(path,color,width=3)=>elem('path',{d:path,fill:'none',stroke:color,'stroke-width':width,'stroke-linecap':'round','stroke-linejoin':'round'},svg);
 textSvg(svg,31,35,'TOP',{'font-size':10,fill:C.muted,'letter-spacing':1});textSvg(svg,31,463,'BOTTOM',{'font-size':10,fill:C.muted,'letter-spacing':1});
 for(let i=0;i<n;i++){textSvg(svg,x(i),37,String(i+1),{'text-anchor':'middle',class:'svg-label','font-size':15,'font-weight':650});elem('circle',{cx:x(i),cy:top,r:4,fill:signed?palette[i%palette.length]:C.navy},svg)}
 if(!word.length){for(let i=0;i<n;i++)line(`M ${x(i)} ${top} L ${x(i)} ${bottom}`,signed?palette[i%palette.length]:C.navy)}
 word.forEach((a,k)=>{const pair=Math.abs(a)-1,y=top+k*step,y2=y+step;
  if(k===selected)elem('rect',{x:72,y:y+2,width:496,height:step-4,rx:8,fill:'#f0edfa',opacity:.65},svg);
  for(let i=0;i<n;i++)if(i!==pair&&i!==pair+1)line(`M ${x(i)} ${y} L ${x(i)} ${y2}`,signed?palette[(labels[i]-1)%palette.length]:C.navy);
  const pathL=`M ${x(pair)} ${y} C ${x(pair)} ${y+step*.44} ${x(pair+1)} ${y+step*.56} ${x(pair+1)} ${y2}`;
  const pathR=`M ${x(pair+1)} ${y} C ${x(pair+1)} ${y+step*.44} ${x(pair)} ${y+step*.56} ${x(pair)} ${y2}`;
  if(signed){const over=a>0?pathR:pathL,under=a>0?pathL:pathR,overLabel=labels[a>0?pair+1:pair],underLabel=labels[a>0?pair:pair+1];line(under,palette[(underLabel-1)%palette.length]);line(over,'#fcfdfc',9);title(line(over,palette[(overLabel-1)%palette.length]),`${genText(a)}: ${a>0?'right':'left'} incoming strand passes over`)}else{line(pathL,C.navy);line(pathR,C.navy)}
  const e=textSvg(svg,43,y+step/2+4,signed?genText(a):genText(a,false),{'text-anchor':'middle',fill:k===selected?C.purple:C.muted,'font-size':12,'font-weight':k===selected?700:400});title(e,`Letter ${k+1}`);
  [labels[pair],labels[pair+1]]=[labels[pair+1],labels[pair]];
 });
 for(let i=0;i<n;i++){elem('circle',{cx:x(i),cy:bottom,r:4,fill:signed?palette[(labels[i]-1)%palette.length]:C.navy},svg);textSvg(svg,x(i),450,String(labels[i]),{'text-anchor':'middle',class:'svg-label','font-size':15,'font-weight':650});textSvg(svg,x(i),471,'slot '+(i+1),{'text-anchor':'middle','font-size':10,fill:C.muted})}
}
function renderBraids(){
 const b=braids[state.braid],base=($('braid-shortest').checked?b.crossing_bounds.upper_witness:b.word).slice();state.position=Math.max(0,Math.min(state.position,base.length-1));
 options('braid-subject',braids.map((b,i)=>[i,braidNames[b.id]||b.id]),state.braid);options('braid-position',base.length?base.map((a,i)=>[i,`${i+1}: ${genText(a)}`]):[['','No crossings']],base.length?state.position:'');$('braid-position').disabled=!base.length;$('braid-edit').disabled=!base.length;
 if(!base.length)$('braid-edit').value='none';const edit=$('braid-edit').value,word=base.slice();if(edit==='flip')word[state.position]*=-1;else if(edit==='delete')word.splice(state.position,1);
 const p=permutation(b.n,word),a=artin(b.n,word),baseAction=artin(b.n,base),sameBraid=JSON.stringify(a)===JSON.stringify(baseAction),sourceActionMatches=JSON.stringify(baseAction)===JSON.stringify(b.artin_images),samePerm=JSON.stringify(p)===JSON.stringify(permutation(b.n,base)),writhe=word.reduce((a,b)=>a+Math.sign(b),0),min=b.crossing_bounds.exact?b.crossing_bounds.lower:`${b.crossing_bounds.lower}–${b.crossing_bounds.upper}`,inv=inversions(p);
 $('braid-signed-title').textContent=braidNames[b.id]||b.id;$('braid-n').textContent=`B${subDigits[b.n]}`;$('permutation-n').textContent=`S${subDigits[b.n]}`;$('braid-word').textContent=wordText(word);$('permutation-word').textContent=wordText(word,false);
 drawBraid('braid-signed',b.n,word,true,edit==='delete'?-1:state.position);drawBraid('braid-permutation',b.n,word,false,edit==='delete'?-1:state.position);
 html('braid-signed-metrics',metric(word.length,'crossings displayed')+metric(writhe,'displayed writhe')+metric(min,'original braid minimum')+metric(b.n,'strands, boundary fixed'));
 html('braid-permutation-metrics',metric(inv,'permutation crossing minimum')+metric(p.join(' '),'bottom slot → top label')+metric(word.length,'crossings in this trace')+metric('± → same','sign reversal in Sₙ'));
 $('braid-status').innerHTML=edit==='none'?`<strong>Selected certified braid:</strong> ${wordText(base)}. ${sourceActionMatches?'Its Artin action agrees with the stored certificate.':'Its Artin action DOES NOT match the stored certificate; verify the input data.'} Select a letter and change its sign or delete it to compare the two decoders.`:`<strong>${edit==='flip'?'Sign reversed':'Letter deleted'} at original position ${state.position+1}.</strong> Braid denotation: <span class="${sameBraid?'same':'changed'}">${sameBraid?'unchanged':'changed'}</span>. Endpoint permutation: <span class="${samePerm?'same':'changed'}">${samePerm?'unchanged':'changed'}</span>. Equality is checked against the unedited word by exact free-group action and exact permutation comparison.`;
 html('braid-boundary',`<b>Certified minimum scope.</b><span>${b.crossing_bounds.exact?'The original braid has exact minimum <b>'+b.crossing_bounds.lower+'</b>.':'The original braid has certified bounds <b>'+b.crossing_bounds.lower+' ≤ minimum ≤ '+b.crossing_bounds.upper+'</b>.'} ${b.crossing_bounds.lower_method==='bounded_exhaustion'?'The lower bound uses finite exhaustion; the witness has '+b.crossing_bounds.upper+' letters.':'The lower bound uses elementary invariants.'} Edits above do not inherit this minimum.</span>`);
 $('braid-exact').textContent=JSON.stringify({certificate:b.id,convention:DATA.braids.artin_convention,unedited_word:base,displayed_word:word,displayed_action:a,displayed_bottom_labels:p,displayed_writhe:writhe,braid_unchanged:sameBraid,permutation_unchanged:samePerm,original_crossing_bounds:b.crossing_bounds},null,2);
}

$('incidence-subject').addEventListener('change',e=>{state.incidence=Number(e.target.value);incidenceControls(true);renderIncidence()});$('incidence-layout').addEventListener('change',e=>{state.layout=Number(e.target.value);renderIncidence()});$('incidence-point').addEventListener('change',e=>{state.point=e.target.value;state.block='';renderIncidence()});$('incidence-block').addEventListener('change',e=>{state.block=e.target.value;state.point='';renderIncidence()});$('incidence-labels').addEventListener('change',renderIncidence);$('incidence-face').addEventListener('change',e=>{state.ifFace=e.target.value;renderIncidence()});$('incidence-edge').addEventListener('change',e=>{state.ifEdge=e.target.value;renderIncidence()});
$('graph-subject').addEventListener('change',e=>{state.graph=Number(e.target.value);state.gFace='';state.gEdge='';state.gVertex='';$('graph-incidental').checked=false;renderGraph()});for(const id of['graph-labels','graph-crossings','graph-incidental'])$(id).addEventListener('change',renderGraph);$('graph-face').addEventListener('change',e=>{state.gFace=e.target.value;renderGraph()});$('graph-edge').addEventListener('change',e=>{state.gEdge=e.target.value;state.gVertex='';renderGraph()});$('graph-clear').addEventListener('click',()=>{state.gFace='';state.gEdge='';state.gVertex='';renderGraph()});
$('braid-subject').addEventListener('change',e=>{state.braid=Number(e.target.value);state.position=0;$('braid-edit').value='none';renderBraids()});$('braid-shortest').addEventListener('change',()=>{state.position=0;$('braid-edit').value='none';renderBraids()});$('braid-position').addEventListener('change',e=>{state.position=Number(e.target.value);renderBraids()});$('braid-edit').addEventListener('change',renderBraids);
$('download-data').addEventListener('click',()=>{const a=document.createElement('a'),url=URL.createObjectURL(new Blob([JSON.stringify(DATA,null,2)],{type:'application/json'}));a.href=url;a.download='q63_gallery_data.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)});
renderIncidence();renderGraph();renderBraids();
window.Q63Gallery={data:DATA,state,artin,permutation,inversions,activateTab,renderGraph,renderIncidence,renderBraids};
</script>
</body>
</html>'''


def generate(data_directory, output):
    data = load_data(data_directory)
    encoded = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("<", "\\u003c").replace("&", "\\u0026")
    result = HTML.replace("__DATA__", encoded)
    output.write_text(result, encoding="utf-8")
    return {"output": str(output.resolve()), "bytes": output.stat().st_size, "incidence_subjects": len(data["incidence"]), "graph_subjects": len(data["graphs"]["certificates"]), "braid_examples": len(data["braids"]["examples"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--output", type=Path, default=Path("gallery.html"))
    args = parser.parse_args()
    print(json.dumps(generate(args.data_dir, args.output), indent=2))


if __name__ == "__main__":
    main()
