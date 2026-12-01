#!/usr/bin/env python3
"""Self-contained offline comparison of all checked controls and transfers."""
import argparse
from html import escape
import json
from pathlib import Path
from engine import scene_svg


PAGE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Q59 · Compositional synthesis</title>
<style>
:root{color-scheme:light;--ink:#172b3a;--muted:#526675;--line:#cbd8df;--paper:#f5f8fa;--a:#006b5c;--e:#916017;--u:#68717a;--accent:#175c91}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.48 system-ui,sans-serif}header{background:#102f43;color:white;padding:28px max(24px,4vw)}header small{letter-spacing:.13em;text-transform:uppercase;color:#a9d5e9}h1{font-size:30px;line-height:1.2;margin:9px 0}header p{max-width:1050px;margin:8px 0 0;color:#d0e2eb}main{max-width:1560px;margin:auto;padding:22px}.toolbar,.card{border:1px solid var(--line);border-radius:11px;background:white}.toolbar{display:flex;flex-wrap:wrap;gap:16px;padding:16px;align-items:end}.field{display:flex;flex-direction:column;gap:5px;min-width:180px;flex:1}label,.label{font-size:12px;font-weight:700;letter-spacing:.04em;color:var(--muted)}select,button,input{font:inherit}select{width:100%;border:1px solid #9aafbc;border-radius:6px;padding:9px;background:white;color:var(--ink)}button{border:1px solid #9aafbc;border-radius:5px;background:white;padding:5px 9px;cursor:pointer}button:hover{background:#eaf3f8}.summary{display:flex;flex-wrap:wrap;gap:9px;margin:14px 0}.badge{display:inline-block;border-radius:5px;background:#e7eff5;padding:4px 9px;font-size:12px}.a{background:#ddf1e9;color:var(--a)}.e{background:#fff1d9;color:var(--e)}.u{background:#e9ecef;color:var(--u)}.bad{background:#f9e2e4;color:#923945}.columns{display:grid;grid-template-columns:1fr 1fr;gap:16px}.card{overflow:hidden;min-width:0}.cardhead{padding:16px;border-bottom:1px solid var(--line)}.cardhead h2{font-size:18px;margin:9px 0 5px}.cardhead p{color:var(--muted);font-size:13px;margin:5px 0}.viewport{height:365px;overflow:auto;background:#fff;border-bottom:1px solid var(--line)}.drawing{min-width:100%;height:auto}.drawing svg{display:block;max-width:none;width:100%;height:auto;min-height:300px}.zoombar{display:flex;align-items:center;gap:10px;padding:9px 15px;border-bottom:1px solid var(--line)}.content{padding:15px}table{border-collapse:collapse;width:100%;font-size:13px}th{text-align:left;color:var(--muted);font-weight:600}td,th{padding:7px 8px;border-bottom:1px solid #e2e9ee;vertical-align:top}td:last-child{white-space:normal}.tablewrap{overflow:auto}details{margin-top:12px}summary{cursor:pointer;font-size:13px;font-weight:600}pre{background:#f3f6f8;border:1px solid #dae3e9;border-radius:5px;padding:10px;overflow:auto;max-height:280px;font:12px/1.5 ui-monospace,monospace}.footnote{color:var(--muted);font-size:12px}.section{margin-top:20px}.section h2{font-size:19px;margin:0 0 10px}.taskgrid{display:grid;grid-template-columns:2fr 1fr;gap:16px}.status{font-weight:650}.swatch{font-weight:700;padding:2px 5px;border-radius:4px}.metrics th:first-child{min-width:165px}footer{padding:25px 5px;color:var(--muted);font-size:12px}@media(max-width:850px){.columns,.taskgrid{grid-template-columns:1fr}main{padding:12px}.viewport{height:310px}h1{font-size:25px}}:focus-visible{outline:3px solid #e49e39;outline-offset:3px}
</style></head><body>
<header><small>Diagrammatic Maximalism · Q59</small><h1>Composed grammars, explicit proof boundaries</h1>
<p>Compare native geometry, universal law ledgers, independently checked task answers, and unweighted spatial measurements. Every external law has a valid counterconfiguration. Source fidelity and universal grammatical enforcement are separate checks.</p></header>
<main><section class="toolbar" aria-label="Comparison controls"><div class="field"><label for="subject">FINITE INPUT</label><select id="subject"></select></div><div class="field"><label for="left">LEFT VIEW</label><select id="left"></select></div><div class="field"><label for="right">RIGHT VIEW</label><select id="right"></select></div></section>
<div class="summary" id="summary"></div><section class="columns"><article class="card" id="leftcard"></article><article class="card" id="rightcard"></article></section>
<section class="card section"><div class="content"><h2>Tasks and exact observations</h2><div class="taskgrid"><div class="field"><label for="task">TASK</label><select id="task"></select></div><div class="field"><label for="assignment">ASSIGNMENT INDEX</label><input id="assignment" type="range" min="0" max="0" value="0"><span id="assignmentlabel" class="footnote"></span></div></div><div class="tablewrap"><table id="taskresults"></table></div><details><summary>Typed task expression</summary><pre id="expression"></pre></details></div></section>
<section class="card section"><div class="content"><h2>Parallel spatial comparison</h2><p class="footnote">Each axis is retained separately. Alignment counts describe decorated marks; they are not claims about semantic automorphisms or measured human speed. A zero forced-crossing bound can be a general lower bound.</p><div class="tablewrap"><table id="metrics" class="metrics"></table></div></div></section>
<section class="card section"><div class="content"><h2>Search and scope</h2><p>The finite search enumerates the disclosed typed productions. Incomparable absorption profiles enable operation overlays. Final selection requires source-scoped law-set inclusion and the complete spatial Pareto order. The retained Q55 layouts are compiled into explicit primitive terms.</p><p class="footnote">A: universal across the stated parametric grammar. E: external, with a checked counterconfiguration. L: no local rewrite rules are declared. Counterconfiguration sizes may differ from the displayed input; inspect each ledger’s scope. Unbounded mathematical theorems are separate from the implementation’s finite resource limits.</p><details><summary>Complete search certificate</summary><pre id="search"></pre></details></div></section>
<footer id="footer"></footer></main>
<script type="application/json" id="data">__DATA__</script>
<script>
'use strict';
const DATA=JSON.parse(document.getElementById('data').textContent), $=id=>document.getElementById(id), esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pretty=x=>JSON.stringify(x,null,2), val=x=>Array.isArray(x)&&x.length===2&&x.every(Number.isInteger)?x[0]+'/'+x[1]:typeof x==='object'?JSON.stringify(x):String(x);
let current;
function label(s){return s.origin+' · '+s.title+' · #'+s.id}
function option(v,t){const o=document.createElement('option');o.value=v;o.textContent=t;return o}
function countA(s){return s.ledger.entries.filter(x=>x.status==='A').length}
function setSubject(){current=DATA.inputs[Number($('subject').value)];for(const id of ['left','right']){$(id).replaceChildren(...current.scenes.map(s=>option(s.id,label(s))))}const qualifying=current.scenes.filter(s=>s.ledger.qualifies), sorted=[...qualifying].sort((a,b)=>countA(a)-countA(b)||a.id-b.id);$('left').value=(sorted[0]||current.scenes[0]).id;$('right').value=(sorted[sorted.length-1]||current.scenes[current.scenes.length-1]).id;$('task').replaceChildren(...current.tasks.map((t,i)=>option(i,t.id+' · '+Object.keys(t.expression)[0])));$('assignment').value=0;refresh()}
function scene(id){return current.scenes.find(s=>s.id===Number($(id).value))}
function panel(which){const s=scene(which), entries=s.ledger.entries;let rows=entries.map((e,i)=>'<tr><td>'+esc(e.law)+(e.scope?'<br><small>'+esc(JSON.stringify(e.scope))+'</small>':'')+'</td><td><span class="swatch '+e.status.toLowerCase()+'">'+e.status+'</span></td><td>'+esc(e.holds?'true':'false')+'</td><td>'+esc(e.rule)+(e.countercode?'<details><summary>Counterconfiguration</summary><pre>'+esc(pretty(e.countercode))+'</pre></details>':'')+'</td></tr>').join('');$(which+'card').innerHTML='<div class="cardhead"><span class="badge '+(s.ledger.qualifies?'a':'u')+'">'+(s.ledger.qualifies?'Qualifying':'Non-qualifying baseline')+'</span><h2>'+esc(s.title)+'</h2><p>'+esc(s.origin)+' · '+countA(s)+' absorbed law entries · '+entries.filter(e=>e.status==='E').length+' external entries</p></div><div class="viewport"><div class="drawing" id="'+which+'drawing">'+s.svg+'</div></div><div class="zoombar"><label for="'+which+'zoom">ZOOM</label><input id="'+which+'zoom" type="range" min="70" max="250" value="100" aria-label="'+which+' diagram zoom"><span class="footnote">Exact SVG geometry</span></div><div class="content"><p class="footnote">'+esc(s.ledger.parameter_scope)+'</p><div class="tablewrap"><table><thead><tr><th>Law</th><th>Class</th><th>Input</th><th>Proof / refutation</th></tr></thead><tbody>'+rows+'</tbody></table></div><details><summary>Compositional term</summary><pre>'+esc(pretty(s.term))+'</pre></details></div>';$ (which+'zoom').addEventListener('input',e=>$(which+'drawing').style.width=e.target.value+'%')}
function tasks(){const idx=Number($('task').value), a=scene('left'),b=scene('right'),ta=a.quality.tasks[idx],tb=b.quality.tasks[idx],max=Math.max(ta.cases,tb.cases)-1;$('assignment').max=max;if(Number($('assignment').value)>max)$('assignment').value=0;const i=Number($('assignment').value);$('assignmentlabel').textContent='Assignment '+i+' of '+(max+1)+' (canonical finite enumeration)';const selection=current.selection.tasks[idx];const row=(name,l,r)=>'<tr><th>'+esc(name)+'</th><td>'+esc(l)+'</td><td>'+esc(r)+'</td></tr>';let html='<tr><th>Observation</th><th>Left</th><th>Right</th></tr>';html+=row('Answer at assignment',ta.unsupported?'Unsupported':JSON.stringify(ta.answers[i]),tb.unsupported?'Unsupported':JSON.stringify(tb.answers[i]));html+=row('Probes at assignment',ta.unsupported?'—':ta.costs[i],tb.unsupported?'—':tb.costs[i]);html+=row('Total / worst probes',ta.unsupported?'—':ta.total+' / '+ta.worst,tb.unsupported?'—':tb.total+' / '+tb.worst);html+=row('On law frontier',selection.law_frontier.includes(a.id),selection.law_frontier.includes(b.id));html+=row('On absorption + spatial frontier',selection.absorption_spatial_frontier.includes(a.id),selection.absorption_spatial_frontier.includes(b.id));$('taskresults').innerHTML=html;$('expression').textContent=pretty(current.tasks[idx]);}
function metrics(){const a=scene('left').quality,b=scene('right').quality;const keys=['marks','proper_crossings','node_edge_hits','coincidences','forced_crossings','enclosure_pairs','reflection_matches','translation_matches','grid_alignment_pairs','convex_regions','compactness_sum','crossing_free_reach_pairs'];$('metrics').innerHTML='<tr><th>Axis</th><th>Left</th><th>Right</th></tr>'+['collapsed_pairs','omitted_entries'].map(k=>'<tr><th>'+esc(k)+'</th><td>'+a.loss[k]+'</td><td>'+b.loss[k]+'</td></tr>').join('')+keys.map(k=>'<tr><th>'+esc(k)+'</th><td>'+esc(val(a[k]))+'</td><td>'+esc(val(b[k]))+'</td></tr>').join('')}
function refresh(){panel('left');panel('right');tasks();metrics();const verified=current.verification&&current.verification.accepted;$('summary').innerHTML='<span class="badge '+(verified?'a':'bad')+'">'+(verified?'Independent checker accepted':'No verification record')+'</span><span class="badge">'+current.scenes.length+' active views</span><span class="badge">'+current.tasks.length+' tasks</span><span class="badge">Sort sizes '+current.sizes.join(' × ')+'</span>';$('search').textContent=pretty(current.search);$('footer').textContent=DATA.inputs.length+' finite inputs · Offline: no network requests or external libraries · Source digest: '+(DATA.source_digest||'not frozen when this gallery was built')}
$('subject').replaceChildren(...DATA.inputs.map((x,i)=>option(i,x.name.replaceAll('_',' '))));let initial=DATA.inputs.findIndex(x=>x.name==='transfer_05');$('subject').value=initial<0?0:initial;$('subject').addEventListener('change',setSubject);$('left').addEventListener('change',refresh);$('right').addEventListener('change',refresh);$('task').addEventListener('change',()=>{$('assignment').value=0;tasks()});$('assignment').addEventListener('input',tasks);setSubject();
</script></body></html>'''


def build(results, output):
    root = Path(__file__).resolve().parent
    records = []
    for path in sorted(Path(results).glob("*/bundle.json")):
        bundle = json.loads(path.read_text())
        legacy = bundle["legacy"]
        by_id = {q["scene"]: q for q in bundle["quality"]}
        scenes = []
        for s in legacy["scenes"]:
            if s["id"] not in by_id:
                continue
            scenes.append({"id": s["id"], "origin": "Compiled", "title": s["substrate"],
                           "term": bundle["expansions"][s["id"]], "ledger": bundle["expansion_ledgers"][s["id"]],
                           "quality": by_id[s["id"]], "svg": scene_svg(s, legacy)})
        for s in bundle["scenes"]:
            title = s["ledger"]["schema"].replace("overlay:", "overlay ").replace('"', '')
            scenes.append({"id": s["id"], "origin": "Composed", "title": title,
                           "term": s["term"], "ledger": s["ledger"], "quality": by_id[s["id"]],
                           "svg": scene_svg(s, legacy)})
        verification = path.parent / "verification.json"
        records.append({"name": path.parent.name, "sizes": legacy["normalized"]["sizes"], "tasks": legacy["tasks"],
                        "scenes": scenes, "selection": bundle["selection"], "search": bundle["search"],
                        "verification": json.loads(verification.read_text()) if verification.exists() else None})
    if not records:
        raise ValueError("no result bundles found")
    freeze = root / "freeze.json"
    data = {"inputs": records, "source_digest": json.loads(freeze.read_text())["source_digest"] if freeze.exists() else None}
    encoded = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    Path(output).write_text(PAGE.replace("__DATA__", encoded), encoding="utf-8")
    return {"inputs": len(records), "views": sum(len(x["scenes"]) for x in records), "bytes": Path(output).stat().st_size}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("results")
    parser.add_argument("output")
    args = parser.parse_args()
    print(json.dumps(build(args.results, args.output), sort_keys=True))


if __name__ == "__main__":
    main()
