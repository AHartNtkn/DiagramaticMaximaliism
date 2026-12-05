#!/usr/bin/env python3
"""Rebuild Q190's checked data, exact SVG figures, and offline HTML replay.

Run with Python 3.10+ and the standard library:
    python3 build_gallery.py
No server, browser library, package installation, or network is needed.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from html import escape
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import geometric_controls as geometry
import token_synthesis as tokens


BLUE = "#236e8a"
ORANGE = "#dd7b37"
GREEN = "#4a8365"
INK = "#17313c"
MUTED = "#536971"


def svg_text(x, y, text, size=18, color=INK, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(text))}</text>')


def pigment_palette(count):
    """Distinct opaque RGB pigments; white is reserved for blank cells."""
    if not 0 <= count <= (1 << 24) - 1:
        raise ValueError("An RGB SVG permits at most 2^24-1 nonwhite pigments.")
    colors = [BLUE, ORANGE, GREEN, "#8b668b", "#8a8349"][:count]
    used = set(colors) | {"#ffffff"}
    index = 0
    while len(colors) < count:
        color = f"#{((index * 0x9e3779) & 0xffffff):06x}"
        index += 1
        if color not in used:
            used.add(color)
            colors.append(color)
    return colors


def field_svg(design, x, y, cell=76):
    inverse = {position: name for name, position in design["registration"].items()}
    palette = pigment_palette(max(design["pixels"].values(), default=-1) + 1)
    pieces = []
    for i in range(design["canvas_width"]):
        key = str(i)
        color = palette[design["pixels"][key]] if key in design["pixels"] else "#ffffff"
        pieces.append(f'<rect x="{x+i*cell}" y="{y}" width="{cell}" height="66" fill="{color}"/>')
        pieces.append(svg_text(x+(i+.5)*cell, y-12, i, 13, MUTED, anchor="middle"))
        pieces.append(svg_text(x+(i+.5)*cell, y+95, inverse.get(i, "blank"),
                               21 if i in inverse else 13, INK if i in inverse else MUTED,
                               600 if i in inverse else 400, "middle"))
    pieces.append(f'<rect x="{x}" y="{y}" width="{cell*design["canvas_width"]}" height="66" fill="none" stroke="#afbec3"/>')
    return "".join(pieces)


def token_figure(data):
    search = next(s for s in data["both_actions"]["ac_bd"]["searches"] if s["canvas_width"] == 5)
    compact = search["task_only_tie_choice"]
    robust = min((e["design"] for e in search["score_witnesses"]), key=tokens.design_score)
    assert compact["primary"] == robust["primary"] == "pigment"
    assert compact["alternate_error_fraction"]["numerator"] == 1
    assert robust["alternate_error_fraction"]["numerator"] == 0
    pieces = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="492" viewBox="0 0 1160 492" role="img" aria-labelledby="title desc">',
        '<title id="title">Synthesis of an equivalence-class selection convention</title>',
        '<desc id="desc">Both five-cell drawings have four names, two pigments, and one-command intended selection. The compact a,b,c,d field admits a wrong foreground selection. The synthesized a,c,blank,b,d field makes both physical operations correct.</desc>',
        '<rect width="1160" height="492" fill="#f8faf9"/>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
        svg_text(40, 44, "FROM A BLANK FIELD TO A READING CONVENTION", 13, BLUE, 700),
        svg_text(40, 84, "Native classes: {a,c} and {b,d}", 30, INK, 650),
        svg_text(40, 117, "One taught rule in both drawings: tap the seed, then select its pigment.", 18),
        '<rect x="28" y="142" width="542" height="263" rx="10" fill="white" stroke="#d8e2e4"/>',
        '<rect x="590" y="142" width="542" height="263" rx="10" fill="white" stroke="#d8e2e4"/>',
        svg_text(52, 176, "Primary task alone", 23, INK, 650),
        svg_text(614, 176, "Both physical commands correct", 23, INK, 650),
        field_svg(compact, 95, 216),
        field_svg(robust, 657, 216),
        svg_text(52, 346, "Seed a · pigment → {a,c}", 19),
        svg_text(52, 375, "Seed a · foreground → {a,b,c,d}   ✕", 18, "#a14235"),
        svg_text(614, 346, "Seed a · pigment → {a,c}", 19),
        svg_text(614, 375, "Seed a · foreground → {a,c}   ✓", 18, "#24634d"),
        svg_text(40, 442, "Matched: five allocated cells, four occupied cells, four labels, best intended cost = 1.", 18),
        svg_text(40, 473, "If the other command is chosen with probability p: loss p → 0. Occupied span: 4 → 5.", 18),
        '</g></svg>',
    ]
    return "".join(pieces)


def constructed_figure(constructions):
    """Render arbitrary completed cell assignments, without choosing a convention."""
    feasible = [item for item in constructions if item["feasible"]]
    max_width = max((item["canvas_width"] for item in feasible), default=1)
    longest_name = max((len(name) for item in feasible
                       for name in item["design"]["registration"]), default=1)
    cell = max(64, 11 * longest_name + 12)
    width = max(1000, 100 + max_width * cell)
    height = 128 + 230 * len(constructions)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#f8faf9"/>',
             '<g font-family="DejaVu Sans,Arial,sans-serif">',
             svg_text(35, 45, "A fresh native partition: constructed diagrams", 28, INK, 650),
             svg_text(35, 78, "One globally taught primary command. Every printed assignment is checked against the native classes.", 17),
             svg_text(35, 105, "Labels are outside the active field. JSON supplies every native return and the exact optimality certificate.", 16, MUTED)]
    for index, item in enumerate(constructions):
        y = 150 + 230 * index
        if not item["feasible"]:
            parts += [svg_text(35, y, f"Width {item['canvas_width']}: no feasible primary", 23, "#a14235", 650),
                      svg_text(35, y+35, item["obstruction"]["reason"], 17)]
            continue
        d = item["design"]
        loss = d["controller_error_probability"]
        rate = Fraction(loss["numerator"], loss["denominator"])
        parts += [svg_text(35, y, f"Width {d['canvas_width']} · primary: {d['primary']} · conditional loss: {rate}", 22, INK, 650),
                  field_svg(d, 40, y+40, cell),
                  svg_text(35, y+177, f"Best intended cost: 1 command · occupied cells: {d['ink_cells']} · occupied span: {d['occupied_span']}", 17)]
    parts += ['</g></svg>']
    return "".join(parts)


def make_cases(data):
    names = {
        "ac_bd": "Two classes: {a,c}, {b,d}",
        "ad_bc": "Changed source: {a,d}, {b,c}",
        "ab_c_d": "Three classes: {a,b}, {c}, {d}",
        "together": "One class: {a,b,c,d}",
    }
    cases = []
    for source, result in data["both_actions"].items():
        for search in result["searches"]:
            if source == "ab_c_d" and search["canvas_width"] < 6:
                continue
            if source != "ab_c_d" and search["canvas_width"] != 5:
                continue
            if not search["score_witnesses"]:
                continue
            best = min((e["design"] for e in search["score_witnesses"]), key=tokens.design_score)
            cases.append({"label": names[source], "partition": search["partition"],
                          "task": search["task_only_tie_choice"], "audited": best})
    for case in cases:
        for kind in ("task", "audited"):
            design = case[kind]
            for seed, proof in design["per_query"].items():
                expected = next(set(block) for block in case["partition"] if seed in block)
                assert set(proof["required"]) == expected
    return cases


HTML_PREFIX = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Q190 · Joint diagram synthesis</title>
<style>
:root{color-scheme:light;--ink:#17313c;--muted:#536971;--blue:#236e8a;--line:#d8e2e4;--paper:#f8faf9;--good:#24634d;--bad:#a14235}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}
main{max-width:1160px;margin:auto;padding:38px 24px 65px}header{padding:12px 0 23px;border-bottom:1px solid var(--line)}h1{font-size:clamp(30px,5vw,46px);letter-spacing:-.025em;line-height:1.15;margin:10px 0 18px}h2{font-size:27px;line-height:1.25;margin:0 0 16px}h3{font-size:20px;margin:12px 0}p{max-width:90ch}.eyebrow{color:var(--blue);font-weight:700;letter-spacing:.12em;font-size:12px}.note{font-size:14px;color:var(--muted)}section{margin-top:34px;padding:26px;background:white;border:1px solid var(--line);border-radius:12px}.controls{display:flex;flex-wrap:wrap;gap:16px;align-items:end;margin:20px 0}label{font-size:14px;font-weight:600;display:flex;flex-direction:column;gap:6px}select,button,input{font:inherit}select,button{border:1px solid #b3c5cb;border-radius:6px;background:white;color:var(--ink);padding:9px 12px}button{cursor:pointer}button:hover{background:#eaf2f3}button.primary{background:var(--blue);color:white;border-color:var(--blue)}button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid #dfa868;outline-offset:3px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}.card{border:1px solid var(--line);border-radius:10px;padding:17px;min-width:0}.field{display:flex;width:100%;margin:16px 0 44px;min-height:64px}.cell{height:64px;position:relative;flex:1;min-width:0;border:0}.cell.seed:before{content:'seed';position:absolute;top:-23px;left:0;right:0;text-align:center;font-size:12px;color:var(--blue);font-weight:700}.cell.selected:after{content:'';position:absolute;inset:4px;border:3px solid #fff;outline:2px solid #17313c;border-radius:1px}.cell span{position:absolute;top:70px;left:0;right:0;color:var(--ink);text-align:center;font-size:17px;font-weight:600}.cell.empty{background:#fff!important;box-shadow:inset 0 0 0 1px #e0e7e8}.cell.empty span{font-size:11px;font-weight:400;color:var(--muted)}.readout{min-height:115px;background:#f5f8f7;border-radius:7px;padding:12px;margin-top:12px}.good{color:var(--good)}.bad{color:var(--bad)}.metrics{font-size:14px;color:var(--muted);margin:9px 0}.figure svg{width:100%;height:auto;display:block}.figure{overflow:auto;margin:18px 0}.divider{height:1px;background:var(--line);margin:20px 0}.rowbuttons{display:flex;gap:8px;flex-wrap:wrap}.mono{overflow-wrap:anywhere;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:15px}.wide{width:100%;border-collapse:collapse;font-size:15px}.wide th,.wide td{padding:10px;text-align:left;border-bottom:1px solid var(--line)}#routeSvg svg{width:100%;height:auto;max-height:280px}.summary{background:#edf4f4;border-left:4px solid var(--blue);padding:13px 17px}.badge{display:inline-block;border:1px solid var(--line);padding:3px 8px;border-radius:5px;font-size:13px}footer{padding-top:32px;color:var(--muted);font-size:13px}@media(max-width:740px){.grid{grid-template-columns:1fr}main{padding:20px 12px}section{padding:18px}.wide{font-size:13px}}
</style></head><body><main>
<header><div class="eyebrow">Q190 · COMPLETE CONSTRUCTION AND NATIVE REPLAY</div>
<h1>Invent the marks and the reading rule together</h1>
<p>These designs begin with native equivalence classes and blank physical cells. The search chooses name positions, pigments, and the primary command. The replay checks what both available commands actually select.</p>
<p class="note">All error probabilities are consequences of stated controllers. This page reports no observations of human attention or misunderstanding. The full proofs and scope are in the accompanying resolution.</p></header>
<section><h2>1. Select a native equivalence class</h2>
<p>Two calibrated commands are available: select all cells with the seed's <strong>pigment</strong>, or select its entire adjacent <strong>foreground run</strong>. Both cost one action. The teaching budget permits one primary command for all seed names. Labels are outside the selectable field.</p>
<div class="controls"><label>Native source<select id="source"></select></label><label>Seed name<select id="seed"></select></label><label>Alternate-command probability p <input id="prob" type="range" min="0" max="1" step="0.05" value="0.5"><span id="probLabel"></span></label></div>
<div class="grid" id="stripPanels"></div>
<p class="note">The panels have the same allocated field. Colored cells have no blank space between adjacent addresses. A literal blank cell interrupts foreground selection. Click either operation to recover its actual native set; no drawing defect is pre-labelled as a penalty.</p>
<div class="summary" id="nativeSummary"></div>
</section>
<section><h2>2. A forbidden terminal with the same intended trace cost</h2>
<p>The two drawings have the same endpoints, allocated canvas, total stroke length, and prescribed path turn angles. A correct trace costs one uninterrupted gesture in either. The crossed drawing also admits route choices that terminate at the other native endpoint.</p>
<div class="figure">__TRACE_SVG__</div>
<div class="controls"><label>Starting name<select id="routeStart"><option>A</option><option>B</option></select></label><label>Continuation choices<select id="routeBits"><option value="00">No switches</option><option value="10">Switch at first intersection</option><option value="01">Switch at second intersection</option><option value="11">Switch at both intersections</option></select></label></div>
<div id="routeSvg"></div><div class="readout" id="routeResult"></div>
<p class="note">At each intersection the stipulated controller switches trajectories independently with probability 1/4. Exactly one switch gives a wrong terminal, so total error is 3/8. This is not a crossing-count penalty or a measured human rate.</p>
</section>
<section><h2>3. Change the use: preserve the two actual swaps</h2>
<p>The endpoint permutation is the identity in both cases, but the two-swap history differs from a no-swap history. Removing the exchange evidence fails the history task. A chronological token table gives a different graphical convention for preserving that evidence.</p>
<div class="figure">__HISTORY_SVG__</div></section>
<section><h2>4. Equal now, independently adjustable, or locked together?</h2>
<p>Two filled rows each cover length three. Their cut positions are both one in the displayed state. Equality in this state holds under either law; compulsory equality does not.</p>
<div class="figure">__SEAM_SVG__</div>
<div class="controls"><label>Native law<select id="law"><option value="independent">Independent: one coordinate per elementary edit</option><option value="locked">Locked: both coordinates per elementary edit</option></select></label><label>Physical arrangement<select id="separation"><option value="joined">Touching rows</option><option value="separated">Rows separated by resolved blank band</option></select></label><label>Seeded row<select id="seamSeed"><option>U</option><option>V</option></select></label></div>
<div class="rowbuttons"><button id="localCut">Select the cut in the seeded row</button><button id="wholeCut">Select the whole uninterrupted interface</button><button id="bothCut">Select the two local cuts in succession</button></div>
<div class="readout" id="seamResult"></div>
<p class="note">A whole-interface command follows a straight interface with the same ordered pigment pair. Outer edges have the background as one pigment and are excluded by that generic rule. A two-coordinate change is a legal final state under the independent law, but requires two elementary updates.</p>
</section>
<section><h2>5. What the construction proves</h2>
<table class="wide"><thead><tr><th>Resource or requirement</th><th>Exact consequence in the one-primary-command field</th></tr></thead><tbody>
<tr><td>n names in k native classes, r pigments</td><td>Pigment primary: W ≥ n and r ≥ k.</td></tr>
<tr><td>Foreground primary</td><td>W ≥ n + k − 1; each class occupies a separate consecutive run.</td></tr>
<tr><td>Both operations correct</td><td>W ≥ n + k − 1 and r ≥ k.</td></tr>
<tr><td>Two two-name classes, two pigments</td><td>At p &gt; 0, (W,error) = (4,p) and (5,0) are incomparable.</td></tr>
<tr><td>Three classes of sizes 2,1,1; two pigments</td><td>Foreground primary needs W ≥ 6; the best uniform-seed error is p/2.</td></tr>
<tr><td>Seven-cell exhaustive comparison</td><td>13,440 raw drawings; 2,352 admit a correct primary; 96 are correct under both commands.</td></tr>
</tbody></table>
<p>With a larger teaching program, a query-dependent choice of commands can admit other drawings. With other physical operations, other conventions can be synthesized. The general bounded theorem covers finite programs and primitive rasters; these field formulas remain specific to the stated scope.</p>
<p class="mono">python3 token_synthesis.py --constructive --partition '[["u","w"],["v"],["x","y"]]' --widths 5,7 --pigments 3 --p 1/3</p>
</section>
<footer>Rebuild all data, figures, and this page with <span class="mono">python3 build_gallery.py</span>. Python 3.10+; standard library only. No external scripts, fonts, images, or network calls are used.</footer>
</main>
<script>
const DATA = __DATA__;
const COLORS = ['#236e8a','#dd7b37','#4a8365','#8b668b'];
const byId = id => document.getElementById(id);
const sorted = xs => [...xs].sort();
const same = (a,b) => JSON.stringify(sorted(a))===JSON.stringify(sorted(b));
const fmt = xs => '{'+sorted(xs).join(', ')+'}';
const esc = s => String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let lastActions={task:null,audited:null};
function selectedNames(design,seed,action){
  const start=design.registration[seed], occupied=new Set(Object.keys(design.pixels).map(Number));
  let selection;
  if(action==='pigment') selection=[...occupied].filter(x=>design.pixels[x]===design.pixels[start]);
  else {const found=new Set([start]),todo=[start];while(todo.length){const x=todo.pop();for(const y of [x-1,x+1])if(occupied.has(y)&&!found.has(y)){found.add(y);todo.push(y);}}selection=[...found];}
  return Object.keys(design.registration).filter(name=>selection.includes(design.registration[name]));
}
function currentCase(){return DATA.cases[Number(byId('source').value)];}
function refreshSeeds(){const names=Object.keys(currentCase().task.registration).sort();byId('seed').innerHTML=names.map(n=>'<option>'+esc(n)+'</option>').join('');lastActions={task:null,audited:null};renderStrips();}
function perform(kind,action){lastActions[kind]=action;renderStrips();}
function renderStrips(){
 const c=currentCase(),seed=byId('seed').value,p=Number(byId('prob').value);byId('probLabel').textContent=p.toFixed(2)+' (assumed)';
 const required=c.partition.find(block=>block.includes(seed));
 byId('stripPanels').innerHTML=['task','audited'].map(kind=>{
   const d=c[kind],action=lastActions[kind],returned=action?selectedNames(d,seed,action):[],ok=action?same(returned,required):null;
   const inverse={};Object.entries(d.registration).forEach(([name,x])=>inverse[x]=name);
   const coefficient=d.alternate_error_fraction.numerator/d.alternate_error_fraction.denominator;
   let cells='';for(let x=0;x<d.canvas_width;x++){const occupied=Object.hasOwn(d.pixels,String(x));const name=inverse[x];const classes=['cell',occupied?'':'empty',name===seed?'seed':'',returned.includes(name)?'selected':''].join(' ');cells+='<div class="'+classes+'" style="background:'+(occupied?COLORS[d.pixels[x]%COLORS.length]:'#fff')+'"><span>'+esc(name??'blank')+'</span></div>';}
   return '<article class="card"><h3>'+(kind==='task'?'Primary task only: deterministic tie':'Minimum alternate-command loss')+'</h3><div class="metrics">Primary: '+d.primary+' · intended optimum: 1 command<br>Allocated width: '+d.canvas_width+' · occupied span: '+d.occupied_span+' · occupied cells: '+d.ink_cells+'<br>Conditional error: '+(p*coefficient).toFixed(3)+'</div><div class="field">'+cells+'</div><div class="rowbuttons"><button data-kind="'+kind+'" data-action="pigment"'+(d.primary==='pigment'?' class="primary"':'')+'>Select pigment</button><button data-kind="'+kind+'" data-action="flood"'+(d.primary==='flood'?' class="primary"':'')+'>Select foreground</button></div><div class="readout">'+(action?'<strong class="'+(ok?'good':'bad')+'">'+(ok?'Native check passed':'Native check failed')+'</strong><br>'+esc(action)+' returns '+esc(fmt(returned))+'<br>Required class: '+esc(fmt(required)):'Choose an operation. The returned set is computed from cell pigments and adjacency, then checked against the native partition.')+'</div></article>';
 }).join('');
 byId('stripPanels').querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>perform(b.dataset.kind,b.dataset.action)));
 byId('nativeSummary').textContent='Native partition: '+c.partition.map(fmt).join(' | ')+'. A correct symbolic answer alone does not perform the required nonempty selection; one physical command is a proved minimum.';
}
function svgPath(vertices){return vertices.map((p,i)=>(i?'L':'M')+(60+Number(p[0])*130)+','+(190-Number(p[1])*42)).join(' ');}
function rational(s){if(typeof s==='number')return s;const a=s.split('/').map(Number);return a.length===1?a[0]:a[0]/a[1];}
function renderRoute(){const start=byId('routeStart').value,bits=byId('routeBits').value;
 const r=DATA.routes.find(r=>r.start===start&&r.switches.join('')===bits);
 const convert=pts=>pts.map(p=>p.map(rational));
 let svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 250" role="img" aria-label="Selected physical route"><rect width="780" height="250" rx="8" fill="#f5f8f7"/>';
 for(const [name,pts] of Object.entries(DATA.crossed))svg+='<path d="'+svgPath(convert(pts))+'" fill="none" stroke="'+(name==='A'?COLORS[0]:COLORS[1])+'" opacity=".3" stroke-width="8"/>';
 svg+='<path d="'+svgPath(convert(r.vertices))+'" fill="none" stroke="#17313c" stroke-width="4" stroke-linejoin="round"/>';
 for(const [label,x,y] of [['A',25,196],['B',25,112],['1',733,196],['2',733,112]])svg+='<text x="'+x+'" y="'+y+'" fill="#17313c" font-size="22" font-family="system-ui">'+label+'</text>';
 svg+='</svg>';byId('routeSvg').innerHTML=svg;
 byId('routeResult').innerHTML='<strong class="'+(r.forbidden_terminal?'bad':'good')+'">'+(r.forbidden_terminal?'Native endpoint check failed':'Native endpoint check passed')+'</strong><br>Start '+start+'; switches '+bits.split('').join(', ')+'; terminal '+r.terminal+'. Required terminal: '+(start==='A'?'1':'2')+'.<br>Probability of this branch history when each independent switch has probability 1/4: '+r.probability+'.';
}
let seamAction='local';
function renderSeam(){const law=byId('law').value,joined=byId('separation').value==='joined',seed=byId('seamSeed').value;
 const selected=seamAction==='both'?['U','V']:seamAction==='whole'&&joined?['U','V']:[seed];
 const allowed=law==='independent'?selected.length===1:selected.length===2;
 const cost=seamAction==='both'?2:1;
 const after=['U','V'].map(row=>selected.includes(row)?2:1);
 byId('seamResult').innerHTML='<strong class="'+(allowed?'good':'bad')+'">'+(allowed?'Elementary edit accepted':'Elementary edit rejected')+'</strong><br>Selected cuts: '+esc(fmt(selected))+' in '+cost+' selection command'+(cost===1?'':'s')+'. Proposed state: ('+after.join(',')+').<br>Equal now: true. Forced equal by the law: '+(law==='locked'?'true':'false')+'. Independent one-cut change permitted: '+(law==='independent'?'true':'false')+'.'+(!allowed&&law==='independent'?'<br>The proposed final state is legal, but reaching it requires two elementary native updates.':'');
}
byId('source').innerHTML=DATA.cases.map((c,i)=>'<option value="'+i+'">'+esc(c.label)+'</option>').join('');
byId('source').addEventListener('change',refreshSeeds);byId('seed').addEventListener('change',()=>{lastActions={task:null,audited:null};renderStrips();});byId('prob').addEventListener('input',renderStrips);
byId('routeStart').addEventListener('change',renderRoute);byId('routeBits').addEventListener('change',renderRoute);
for(const id of ['law','separation','seamSeed'])byId(id).addEventListener('change',renderSeam);
for(const [id,mode] of [['localCut','local'],['wholeCut','whole'],['bothCut','both']])byId(id).addEventListener('click',()=>{seamAction=mode;renderSeam();});
refreshSeeds();renderRoute();renderSeam();
</script></body></html>'''


def make_html(data, geometric, svg_files):
    payload = {
        "cases": make_cases(data),
        "routes": geometric["trace_controls"]["all_route_choice_histories"],
        "crossed": geometric["trace_controls"]["crossed_paths"],
    }
    html = HTML_PREFIX.replace("__DATA__", json.dumps(payload, separators=(",", ":")).replace("</", "<\\/"))
    for key, filename in (("__TRACE_SVG__", "trace_controls.svg"),
                          ("__HISTORY_SVG__", "history_controls.svg"),
                          ("__SEAM_SVG__", "seam_controls.svg")):
        html = html.replace(key, svg_files[filename])
    return html


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--partition", help="JSON array of classes for a fresh constructed SVG and JSON")
    parser.add_argument("--widths", default="4,5,7", help="comma-separated widths for --partition")
    parser.add_argument("--pigments", type=int, default=2, help="available pigment count for --partition")
    parser.add_argument("--actions", default="pigment,flood", help="available commands for --partition")
    parser.add_argument("--p", default="1/2", help="assumed alternate-command probability for --partition")
    args = parser.parse_args()
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    if args.partition is not None:
        try:
            partition = json.loads(args.partition)
            if not isinstance(partition, list) or any(not isinstance(block, list) for block in partition):
                raise ValueError("--partition must be a JSON array of arrays of native names.")
            widths = sorted({int(x.strip()) for x in args.widths.split(",") if x.strip()})
            actions = tuple(x.strip() for x in args.actions.split(",") if x.strip())
            if not widths:
                raise ValueError("At least one width is required.")
            constructions = [tokens.constructive_optimum(partition, width,
                             args.pigments, actions, Fraction(args.p)) for width in widths]
        except (ValueError, TypeError, ZeroDivisionError) as error:
            parser.error(str(error))
        svg = constructed_figure(constructions)
        ET.fromstring(svg)
        (out / "new-diagrams.svg").write_text(svg, encoding="utf-8")
        (out / "new-designs.json").write_text(json.dumps(constructions, indent=2)+"\n", encoding="utf-8")
        print(json.dumps({"checked": True, "figure": str(out / "new-diagrams.svg"),
                          "native_checks": str(out / "new-designs.json")}))
        return
    data = tokens.demonstration()
    geometric = geometry.verify_all()
    geometry.render_all(out)
    (out / "token-results.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    (out / "geometric_controls.json").write_text(json.dumps(geometric, indent=2) + "\n", encoding="utf-8")
    fresh_partition = (("u", "w"), ("v",), ("x", "y"))
    fresh = tokens.solve(fresh_partition, widths=(5, 7), pigments=3, p=Fraction(1, 3))
    tokens.verify_output(fresh)
    tokens.verify_constructive_against_search(fresh)
    (out / "fresh-five.json").write_text(json.dumps(fresh, indent=2) + "\n", encoding="utf-8")
    constructions = [tokens.constructive_optimum(fresh_partition, width,
                     pigments=3, p=Fraction(1, 3)) for width in (5, 7)]
    entries = [{"design": item["design"], "tied_conventions": None}
               for item in constructions if item["feasible"]]
    frontier = [entry for entry in entries if not any(
        tokens.dominates(tokens.design_score(other["design"]),
                         tokens.design_score(entry["design"])) for other in entries)]
    direct = {"method": "constructive_optimum", "constructions": constructions,
              "pareto": sorted(frontier, key=lambda e: tokens.design_score(e["design"]))}
    (out / "constructive-fresh-five.json").write_text(json.dumps(direct, indent=2) + "\n", encoding="utf-8")
    (out / "fresh-five.svg").write_text(constructed_figure(constructions), encoding="utf-8")
    token_svg = token_figure(data)
    ET.fromstring(token_svg)
    (out / "token_synthesis.svg").write_text(token_svg, encoding="utf-8")
    svg_files = {name: (out / name).read_text(encoding="utf-8")
                 for name in ("trace_controls.svg", "history_controls.svg", "seam_controls.svg")}
    for svg in svg_files.values():
        ET.fromstring(svg)
    html = make_html(data, geometric, svg_files)
    assert "__DATA__" not in html and "__TRACE_SVG__" not in html
    (out / "Q190-gallery.html").write_text(html, encoding="utf-8")
    print(json.dumps({"checked": True, "directory": str(out.resolve()),
                      "raw_main_candidates": 13440,
                      "fresh_names": 5,
                      "figures": 5,
                      "gallery": "Q190-gallery.html"}))


if __name__ == "__main__":
    main()
