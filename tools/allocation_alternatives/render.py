#!/usr/bin/env python3
"""Render the no-loss allocation alternatives as an exact SVG and a self-contained explorer.

Run:
    python render.py --source source.json --output .

The source of every state, edge, maximality mark, and decoded assignment is
derive.derive.  Layout, typography, and colour are the renderer's conventions.
The HTML file needs no network connection and no external libraries.
"""

from __future__ import annotations

import argparse
import html
import itertools
import json
import math
from pathlib import Path

from derive import derive


INK = "#173348"
MUTED = "#526775"
GREEN = "#23764D"
BLUE = "#245C96"


def esc(value):
    return html.escape(str(value), quote=True)


def vec(values):
    return "(" + ", ".join(str(value) for value in values) + ")"


def plural(count, singular, plural_form=None):
    return singular if count == 1 else (plural_form or singular + "s")


def text(x, y, content, *, size=16, fill=INK, weight=400, anchor="start", family="sans-serif", extra=""):
    return (
        f'<text x="{x:g}" y="{y:g}" fill="{fill}" font-family="{family}" '
        f'font-size="{size:g}" font-weight="{weight}" text-anchor="{anchor}" {extra}>'
        f'{esc(content)}</text>'
    )


def cycle_text(cycle):
    people = [str(person) for person in cycle["persons"]]
    return "(" + " ".join(people) + ")"


def cycle_conflicts(cycles):
    return [
        (a["label"], b["label"])
        for a, b in itertools.combinations(cycles, 2)
        if set(a["persons"]) & set(b["persons"])
    ]


def canonical_edges(data, key):
    result = []
    for edge in data.get(key, []):
        if isinstance(edge, dict):
            result.append((str(edge["source"]), str(edge["target"])))
        else:
            result.append((str(edge[0]), str(edge[1])))
    return result


def arc_text(arc, source):
    if isinstance(arc, dict):
        person, holder = arc["source"], arc["target"]
    else:
        person, holder = arc
    baseline = dict(zip(map(str, source["persons"]), source["baseline"]))
    return f"{person} → task {baseline[str(holder)]} (holder {holder})"


def pareto_ranks(data):
    """Longest-path layers of the actual Pareto-cover DAG, including isolated states."""
    ids = [str(state["id"]) for state in data["states"]]
    incoming = dict.fromkeys(ids, 0)
    successors = {state_id: [] for state_id in ids}
    for start, end in canonical_edges(data, "pareto_covers"):
        if start not in successors or end not in incoming:
            raise ValueError(f"A Pareto edge refers to an absent state: {(start, end)}")
        successors[start].append(end)
        incoming[end] += 1
    ready = [state_id for state_id in ids if incoming[state_id] == 0]
    ranks = dict.fromkeys(ids, 0)
    visited = 0
    while ready:
        state_id = ready.pop(0)
        visited += 1
        for target in successors[state_id]:
            ranks[target] = max(ranks[target], ranks[state_id] + 1)
            incoming[target] -= 1
            if incoming[target] == 0:
                ready.append(target)
    if visited != len(ids):
        raise ValueError("Strict Pareto covers must form an acyclic graph.")
    return ranks


def pin_label(pinned):
    return ", ".join(str(person) for person in pinned) or "none"


def svg_figure(source, data, *, pinned=()):
    """Produce a tailored finite-state figure, deriving its content from data."""
    people = [str(person) for person in source["persons"]]
    states = data["states"]
    cycles = data["cycles"]
    frontier = {str(state_id) for state_id in data["frontier"]}
    baseline = next(state for state in states if not state["cycle_ids"])
    state_ranks = pareto_ranks(data)
    ranks = sorted(set(state_ranks.values()))
    max_rank = max(ranks, default=0)
    max_width = max(sum(state_ranks[str(state["id"])] == rank for state in states) for rank in ranks)
    width = max(1400, 396 * max_width + 112)
    plot_top, plot_bottom = 430, max(830, 430 + 205 * max_rank)
    plot_panel_bottom = plot_bottom + 104
    height = plot_panel_bottom + 234
    node_w, node_h = 338, 124
    positions = {}
    for rank in ranks:
        row = [state for state in states if state_ranks[str(state["id"])] == rank]
        row_width = min(width - 112, 430 * len(row))
        spacing = row_width / len(row)
        for index, state in enumerate(row):
            x = width / 2 - row_width / 2 + spacing * (index + 0.5)
            y = plot_bottom - 205 * rank
            positions[str(state["id"])] = (x, y)

    labels_frontier = [state["label"] for state in states if str(state["id"]) in frontier]
    conflict_labels = [f"{a} with {b}" for a, b in cycle_conflicts(cycles)]
    fixed_people = [str(person) for person in data.get("fixed_persons", [])]
    discard = data.get("discarded_arcs", [])
    has_improvement = str(baseline["id"]) not in frontier
    scope_text = "Nobody receives less utility than in the distinguished assignment."
    if pinned:
        scope_text += " Pinned people: " + pin_label(pinned) + "."
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-labelledby="allocation-title allocation-desc">',
        '<title id="allocation-title">Derived legal alternatives to the distinguished assignment</title>',
        '<desc id="allocation-desc">Every state mark decodes to one complete assignment. '
        'Arrows are strict Pareto covers among the displayed alternatives. '
        'Green marks are Pareto maximal. Stroke interiors are not allocations.</desc>',
        '<defs><marker id="allocation-arrow" viewBox="0 0 10 10" refX="8.6" refY="5" '
        'markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
        '<path d="M 0 0 L 10 5 L 0 10 z" fill="#647D8E"/></marker></defs>',
        '<style>.state{cursor:pointer}.state:focus{outline:none}.state:focus rect,.state.selected rect'
        '{stroke:#7C3BB3;stroke-width:4}.state text{user-select:none}.state:hover rect{filter:brightness(.98)}</style>',
        f'<rect width="{width}" height="{height}" fill="#F3F6F8"/>',
        text(52, 92, "Which improvements can coexist?", size=34, weight=700),
        text(52, 124, scope_text, size=17, fill=MUTED),
        f'<rect x="{width - 371}" y="45" width="319" height="57" rx="12" fill="#DFEAF2"/>',
        text(width - 211.5, 69, f'{math.factorial(len(people))} candidate bijections → {len(states)} admissible', size=15, weight=700, anchor="middle"),
        text(width - 211.5, 89, f'{len(cycles)} primitive {plural(len(cycles), "change")} · {len(frontier)} maximal {plural(len(frontier), "choice")}', size=13, fill=MUTED, anchor="middle"),
        f'<rect x="48" y="154" width="{width - 96}" height="169" rx="16" fill="white" stroke="#D6E0E7"/>',
        text(72, 182, "THE PRIMITIVE CHANGES ARE DERIVED CYCLES", size=13, weight=700, fill=MUTED),
    ]
    if cycles:
        chip_width = min(236, (width - 160) / len(cycles) - 16)
        for index, cycle in enumerate(cycles):
            x = 72 + index * (chip_width + 16)
            parts += [
                f'<rect x="{x:g}" y="198" width="{chip_width:g}" height="44" rx="9" fill="#EDF2F6"/>',
                text(x + 14, 227, f'{cycle["label"]} = {cycle_text(cycle)}', size=20, weight=650),
            ]
    else:
        parts.append(text(72, 225, "No nontrivial cycle satisfies these constraints.", size=20, weight=600))
    conflict_text = "; ".join(conflict_labels) if conflict_labels else "none"
    parts.append(text(72, 267, "Incompatible exact changes: " + conflict_text + ".", size=16))
    if discard:
        desc = "; ".join(arc_text(arc, source) for arc in discard)
        exclusion = f"Discarded person-to-task {plural(len(discard), 'pair')}: {desc}. No return cycle completes {'it' if len(discard) == 1 else 'them'}."
    else:
        exclusion = "Every remaining eligible nontrivial arc participates in a return cycle."
    parts.append(text(72, 296, exclusion, size=15, fill=MUTED))
    parts += [
        f'<rect x="48" y="341" width="{width - 96}" height="{plot_panel_bottom - 341}" rx="16" fill="white" stroke="#D6E0E7"/>',
        text(72, 371, "EXACT ALTERNATIVES", size=13, weight=700, fill=MUTED),
        text(width - 72, 371, "Arrows: strict Pareto covers     Green: Pareto maximal", size=14, fill=MUTED, anchor="end"),
    ]

    for a, b in canonical_edges(data, "pareto_covers"):
        if a not in positions or b not in positions:
            raise ValueError(f"A Pareto edge refers to an absent state: {(a, b)}")
        ax, ay = positions[a]
        bx, by = positions[b]
        dx, dy = bx - ax, by - ay
        scale = min(node_w / 2 / abs(dx) if dx else float("inf"), node_h / 2 / abs(dy) if dy else float("inf"))
        length = math.hypot(dx, dy)
        start = (ax + scale * dx + 4 * dx / length, ay + scale * dy + 4 * dy / length)
        end = (bx - scale * dx - 10 * dx / length, by - scale * dy - 10 * dy / length)
        parts.append(
            f'<path d="M {start[0]:.2f} {start[1]:.2f} L {end[0]:.2f} {end[1]:.2f}" '
            'fill="none" stroke="#647D8E" stroke-width="2.5" marker-end="url(#allocation-arrow)"/>'
        )

    for state in states:
        state_id = str(state["id"])
        x, y = positions[state_id]
        x0, y0 = x - node_w / 2, y - node_h / 2
        is_frontier = state_id in frontier
        is_baseline = state_id == str(baseline["id"])
        fill = "#E9F5EE" if is_frontier else ("#EAF1FA" if is_baseline else "#F9FBFC")
        stroke = GREEN if is_frontier else (BLUE if is_baseline else "#9FB2C0")
        label = state["label"]
        aria = f'{label}; assigned tasks {vec(state["assignment"])}; utility {vec(state["utilities"])}'
        parts += [
            f'<g class="state" data-state-id="{esc(state_id)}" tabindex="0" role="button" aria-label="{esc(aria)}">',
            f'<rect x="{x0:g}" y="{y0:g}" width="{node_w}" height="{node_h}" rx="13" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
            text(x0 + 18, y0 + 30, label, size=25, weight=700, fill=stroke if is_frontier or is_baseline else INK),
            text(x0 + node_w - 17, y0 + 27, "MAXIMAL" if is_frontier else ("DISTINGUISHED" if is_baseline else ""), size=11, weight=700, fill=stroke, anchor="end"),
            text(x0 + 18, y0 + 58, "tasks   " + vec(state["assignment"]), size=17, family="monospace"),
            text(x0 + 18, y0 + 83, "utility " + vec(state["utilities"]), size=17, family="monospace"),
            text(x0 + 18, y0 + 108, "Changed people: " + (", ".join(map(str, state["changed_persons"])) or "none"), size=13, fill=MUTED),
            "</g>",
        ]

    order_text = "Tuple order: people " + ", ".join(people) + "."
    if fixed_people:
        order_text += f" Fixed in every displayed alternative: {', '.join(fixed_people)}."
    parts.append(text(72, plot_panel_bottom - 22, order_text, size=14, fill=MUTED))
    foot_y = plot_panel_bottom + 25
    parts += [
        f'<rect x="48" y="{foot_y}" width="{width - 96}" height="167" rx="16" fill="#E6EEF4"/>',
        text(72, foot_y + 30, "WHAT THE PICTURE ESTABLISHES", size=13, weight=700, fill=MUTED),
        text(72, foot_y + 59, "Maximal choices: " + ", ".join(labels_frontier) + ". " + ("The distinguished assignment permits strict improvement." if has_improvement else "The distinguished assignment is maximal under these constraints."), size=18, weight=650),
        text(72, foot_y + 88, "Only marked states are allocations. An arrow has no intermediate-allocation interpretation.", size=15),
        text(72, foot_y + 115, "Height is a topological Pareto layer; horizontal placement and distances are drawing conventions.", size=15),
        text(72, foot_y + 142, "A missing arrow does not prohibit reassignment: arrows encode Pareto covers, not every legal replacement.", size=15),
        "</svg>",
    ]
    return "\n".join(parts)


HTML_TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Allocation alternatives</title>
<style>
:root{color-scheme:light;--ink:#173348;--muted:#526775;--line:#d6e0e7;--blue:#245c96;--green:#23764d}
*{box-sizing:border-box}body{margin:0;background:#f3f6f8;color:var(--ink);font-family:system-ui,-apple-system,Segoe UI,sans-serif;line-height:1.48}
header{max-width:1740px;margin:0 auto;padding:24px 28px 13px}.eyebrow{margin:0;color:var(--muted);font-size:12px;font-weight:750;letter-spacing:.09em}h1{font-size:29px;line-height:1.2;margin:8px 0 9px}header p:last-child{margin:0;font-size:15px;color:var(--muted)}
main{max-width:1740px;margin:auto;padding:6px 22px 28px;display:grid;grid-template-columns:minmax(0,1fr) 330px;gap:18px;align-items:start}.diagram{background:white;border:1px solid var(--line);border-radius:14px;overflow:auto}.diagram svg{display:block;width:100%;height:auto;min-width:670px}.side{display:grid;gap:15px}.card{padding:19px;border:1px solid var(--line);border-radius:14px;background:white}h2{font-size:18px;margin:0 0 10px}h3{font-size:14px;margin:18px 0 7px}p{margin:8px 0;font-size:14px}.muted{color:var(--muted)}.pins{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}.pin{border:1px solid #cad8e2;border-radius:8px;padding:7px 9px;display:flex;gap:7px;align-items:center;font-size:14px}.pin:has(input:checked){background:#eaf1fa;border-color:var(--blue)}input{accent-color:var(--blue)}button{font:inherit;border:1px solid #adbfce;border-radius:7px;padding:7px 11px;background:#f4f8fb;color:var(--ink);cursor:pointer}button:hover{background:#e5eef6}button:focus-visible,input:focus-visible{outline:3px solid #8b5ac4;outline-offset:2px}.status{padding:10px 12px;background:#edf3f7;border-radius:8px;font-size:14px}.read-label{display:flex;align-items:center;gap:10px}.read-label strong{font-size:26px}.badge{font-size:11px;font-weight:750;background:#e9f5ee;color:var(--green);padding:4px 7px;border-radius:5px}.badge.base{background:#eaf1fa;color:var(--blue)}table{width:100%;border-collapse:collapse;font-size:13px}th,td{padding:7px 5px;border-bottom:1px solid #e2e9ee;text-align:right}th:first-child,td:first-child{text-align:left}th{color:var(--muted);font-weight:650}.baseline-entry{background:#eaf1fa;font-weight:750}.full{grid-column:1/-1}.details-grid{display:grid;grid-template-columns:minmax(340px,1fr) minmax(340px,1fr);gap:25px}.callout{border-left:3px solid #688da8;padding-left:12px;margin:14px 0}code{background:#edf2f6;padding:1px 4px;border-radius:3px}a{color:var(--blue)}.links{display:flex;flex-wrap:wrap;gap:14px}.state-list button{margin:3px 3px 3px 0;padding:3px 7px;font-size:13px}.empty{color:var(--muted)}
@media(max-width:1050px){main{grid-template-columns:1fr}.side{grid-template-columns:1fr 1fr}.diagram svg{min-width:700px}.details-grid{grid-template-columns:1fr}}@media(max-width:620px){header{padding:20px 17px}main{padding:5px 12px 20px}.side{grid-template-columns:1fr}h1{font-size:25px}.card{padding:16px}}
</style>
</head>
<body>
<header><h1>Read a legal alternative from the derived picture</h1><p>Select a state for its full assignment. Pin a person to add the requirement that they keep their baseline task.</p></header>
<main>
<section class="diagram" id="diagram" aria-label="Derived comparison diagram"></section>
<aside class="side">
<section class="card"><h2>Comparison constraints</h2><p class="muted">Every displayed assignment gives each person at least their baseline utility.</p><h3>People who must keep their baseline tasks</h3><div class="pins" id="pins"></div><button id="reset" type="button">Clear pins</button><p class="status" id="status" aria-live="polite"></p><p class="muted">Cycle names stay attached to the same exact changes when constraints remove alternatives.</p></section>
<section class="card" aria-label="Exact state readout"><h2>Selected alternative</h2><div id="readout" aria-live="polite"></div></section>
</aside>
<section class="card full"><div class="details-grid"><div><h2>Native source</h2><p>Each row is a person; each column is a task. A legal assignment is a bijection. Blue entries specify the distinguished assignment.</p><div id="source-table"></div><p class="muted">Utilities are compared separately for each person. The construction does not add them into a social score.</p></div><div><h2>What the visible relations mean</h2><p><strong>State:</strong> one full, deterministic assignment. The tuple lists assigned tasks in the displayed person order.</p><p><strong>Arrow:</strong> a strict Pareto cover. Everyone weakly prefers the target, at least one person strictly prefers it, and no displayed assignment lies strictly between.</p><p><strong>Green state:</strong> no displayed assignment strictly Pareto dominates it.</p><p><strong>Exact extension:</strong> retain every changed person–task pair and add disjoint primitive cycles. Its covers are listed in the selected-state readout. <span id="order-note"></span></p><p><strong>Single-cycle replacement:</strong> two complete assignments differ by one nontrivial cycle relative to each other. These neighbors are listed separately; they need not improve every person.</p><div class="callout"><p>Only marked states denote allocations. Stroke interiors, horizontal positions, and distances have no assignment meaning. Height gives a topological Pareto layer: the longest cover path from a minimal state. A missing arrow does not prohibit a legal reassignment.</p></div><p class="muted">The no-loss comparison rule is an explicit task choice. Pinning people changes that rule and recomputes its permitted comparison family.</p></div></div></section>
</main>
<script id="allocation-data" type="application/json">__DATA__</script>
<script>
'use strict';
const payload=JSON.parse(document.getElementById('allocation-data').textContent);
const source=payload.source;
const people=source.persons.map(String);
let mask=0, selected=null;
const el=id=>document.getElementById(id);
const escapeText=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const edges=(data,key)=>(data[key]||[]).map(edge=>Array.isArray(edge)?edge:[edge.source,edge.target]);
function active(){return payload.variants[String(mask)];}
function stateById(id){return active().data.states.find(state=>String(state.id)===String(id));}
function nodeButtons(ids){
  if(!ids.length)return '<span class="empty">none</span>';
  return [...new Set(ids.map(String))].map(id=>{const state=stateById(id);return '<button type="button" data-select="'+escapeText(id)+'">'+escapeText(state.label)+'</button>';}).join('');
}
function selectState(id){
  const data=active().data;
  const state=stateById(id)||data.states.find(item=>item.cycle_ids.length===0);
  selected=String(state.id);
  window.currentAssignment=state.assignment;
  document.querySelectorAll('#diagram .state').forEach(node=>node.classList.toggle('selected',node.dataset.stateId===selected));
  const isMax=data.frontier.map(String).includes(selected), isBase=state.cycle_ids.length===0;
  const badge=isMax?'<span class="badge">PARETO MAXIMAL</span>':(isBase?'<span class="badge base">DISTINGUISHED</span>':'');
  const rows=people.map((person,i)=>'<tr><td>'+escapeText(person)+'</td><td>'+escapeText(state.assignment[i])+'</td><td>'+escapeText(state.utilities[i])+'</td><td>'+escapeText(state.gains[i])+'</td></tr>').join('');
  const pareto=edges(data,'pareto_covers').filter(([a,b])=>String(a)===selected).map(([a,b])=>b);
  const extension=edges(data,'extension_covers').filter(([a,b])=>String(a)===selected).map(([a,b])=>b);
  const exchange=edges(data,'exchange_edges').filter(([a,b])=>String(a)===selected||String(b)===selected).map(([a,b])=>String(a)===selected?b:a);
  el('readout').innerHTML='<div class="read-label"><strong>'+escapeText(state.label)+'</strong>'+badge+'</div>'+
    '<table><thead><tr><th>Person</th><th>Task</th><th>Utility</th><th>Gain</th></tr></thead><tbody>'+rows+'</tbody></table>'+
    '<p>Changed people: <strong>'+escapeText(state.changed_persons.join(', ')||'none')+'</strong>.</p>'+
    '<h3>Immediate Pareto improvements</h3><div class="state-list">'+nodeButtons(pareto)+'</div>'+
    '<h3>Exact extensions</h3><div class="state-list">'+nodeButtons(extension)+'</div>'+
    '<h3>Single-cycle replacements</h3><div class="state-list">'+nodeButtons(exchange)+'</div>';
  el('readout').querySelectorAll('[data-select]').forEach(button=>button.addEventListener('click',()=>selectState(button.dataset.select)));
}
function refresh(){
  const variant=active();
  const previous=window.currentAssignment||null;
  el('diagram').innerHTML=variant.svg;
  const data=variant.data;
  const comparable=key=>JSON.stringify(edges(data,key).map(edge=>edge.map(String).join('->')).sort());
  el('order-note').textContent=comparable('pareto_covers')===comparable('extension_covers')?'The two cover relations coincide for these constraints.':'The two cover relations differ; the readout lists them separately.';
  el('status').textContent=data.states.length+' admissible '+(data.states.length===1?'assignment':'assignments')+' · '+data.frontier.length+' Pareto-maximal '+(data.frontier.length===1?'choice':'choices')+'.';
  el('diagram').querySelectorAll('.state').forEach(node=>{
    node.addEventListener('click',()=>{selectState(node.dataset.stateId);window.currentAssignment=stateById(selected).assignment;});
    node.addEventListener('keydown',event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();selectState(node.dataset.stateId);window.currentAssignment=stateById(selected).assignment;}});
  });
  const retained=previous&&data.states.find(state=>JSON.stringify(state.assignment)===JSON.stringify(previous));
  selectState(retained?retained.id:data.states.find(state=>state.cycle_ids.length===0).id);
  window.currentAssignment=stateById(selected).assignment;
}
el('pins').innerHTML=people.map((person,index)=>'<label class="pin"><input type="checkbox" data-index="'+index+'">'+escapeText(person)+'</label>').join('');
el('pins').querySelectorAll('input').forEach(input=>input.addEventListener('change',()=>{const bit=1<<Number(input.dataset.index);mask=input.checked?(mask|bit):(mask&~bit);refresh();}));
el('reset').addEventListener('click',()=>{mask=0;el('pins').querySelectorAll('input').forEach(input=>{input.checked=false;});refresh();});
el('source-table').innerHTML='<table><thead><tr><th>Person / task</th>'+source.tasks.map(task=>'<th>'+escapeText(task)+'</th>').join('')+'</tr></thead><tbody>'+people.map((person,i)=>'<tr><th>'+escapeText(person)+'</th>'+source.utilities[i].map((value,j)=>'<td'+(String(source.tasks[j])===String(source.baseline[i])?' class="baseline-entry"':'')+'>'+escapeText(value)+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
refresh();
</script>
</body>
</html>
'''


def html_explorer(source):
    people = source["persons"]
    if len(people) > 8:
        raise ValueError("The standalone explorer precomputes pin choices for at most 8 people. Use --static-only for larger sources.")
    variants = {}
    for mask in range(1 << len(people)):
        pinned = [person for index, person in enumerate(people) if mask & (1 << index)]
        data = derive(source, pinned=pinned)
        variants[str(mask)] = {"data": data, "svg": svg_figure(source, data, pinned=pinned)}
    payload = json.dumps({"source": source, "variants": variants}, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return HTML_TEMPLATE.replace("__DATA__", payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).with_name("example.json"))
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    parser.add_argument("--static-only", action="store_true")
    args = parser.parse_args()
    source = json.loads(args.source.read_text(encoding="utf-8"))
    data = derive(source)
    page = None if args.static_only else html_explorer(source)
    args.output.mkdir(parents=True, exist_ok=True)
    svg_path = args.output / "alternatives.svg"
    svg_path.write_text(svg_figure(source, data), encoding="utf-8")
    print(svg_path)
    if page is not None:
        html_path = args.output / "explorer.html"
        html_path.write_text(page, encoding="utf-8")
        print(html_path)


if __name__ == "__main__":
    main()
