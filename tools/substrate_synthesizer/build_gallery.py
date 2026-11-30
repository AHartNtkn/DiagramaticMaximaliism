#!/usr/bin/env python3
"""Render emitted bundles and SVG files as one offline interactive document.

The gallery never synthesizes scenes, chooses a transfer theory, or recomputes
rankings. Its data is the saved bundle.json and exact SVG for each scene.
"""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

TITLES = {
    "z6": "ℤ/6ℤ · independent factors", "z4": "ℤ/4ℤ · a quotient without a nontrivial product",
    "sierpinski": "Two-point Sierpiński space", "circle": "Four-point finite circle",
    "circle_flip": "Finite circle · one incidence removed", "path4": "Four-state path",
    "square4": "Four-state square", "diagonal4": "Square with one diagonal",
    "k23": "K₂,₃ · a distance-cut obstruction", "c5": "Cyclic group of order five",
    "loop5": "Nonassociative loop of order five", "latin_flip": "Order-five loop · one operation value changed",
}
READINGS = {
    "raw_table": "Read a cell at its argument address. Outputs are independently parameterized; this baseline absorbs zero structural laws.",
    "symmetric_table": "The carrier stores an unordered argument address for each symmetric binary operation. The displayed matrix mirrors that address; other operations retain full tables.",
    "fiber_bundle": "Locate each argument's fibre, read the quotient output, and read the residual digit typed by that output fibre. Select the member at that local index. Application links display the decoded output.",
    "product_grid": "Read each argument's two coordinates, apply the displayed factor tables, and invert the resulting coordinate pair. Fibre regions display the coordinate partitions.",
    "latin_table": "Read an operation cell. Permitted row parameters decode to permutations; column cancellation, identity, and associativity remain external conditions.",
    "translation_matching": "L(a) maps x to a*x. In a composition pane, compare the two-edge route with the direct edge from the same start. Equal endpoints mean a*(b*x)=(a*b)*x. Every triple is drawn; row parameters enforce permutations.",
    "order_hasse": "Read the point's class anchor and the column's generator flags. Incidence holds when a generator reaches the point class along rising edges, including the zero-edge path.",
    "order_regions": "Read the class anchor and generator flags. A generator precedes the point class exactly when its region union is included in the point class's region union.",
    "simple_graph": "Unordered edge membership gives a next step. The declared distance reader scans every unordered edge slot and reconstructs shortest paths.",
    "cut_panel": "Read binary coordinate rows. Adjacency is Hamming distance one. The checked isometry condition permits Hamming distance as the distance reading. Cut regions mark zero-side states.",
    "symmetric_distance": "Read a mirrored distance cell. The diagonal is zero and off-diagonal values are positive. Adjacency means value one; triangle inequality and graph-distance fidelity remain external.",
    "raw_matrix": "Read one Boolean incidence cell. Independent cell values make this a baseline with zero absorbed structural laws.",
    "sign_rail": "These Boolean cells display precomputed property verdicts. They encode no original operation or relation and absorb zero structural laws; this negative baseline does not qualify.",
}
METRICS = [("marks", "Marks", "↓"), ("proper_crossings", "Proper crossings", "↓"),
           ("node_edge_hits", "Node–edge hits", "↓"), ("coincidences", "Coincident sites", "↓"),
           ("forced_crossings", "Restricted crossing bound", "↓"), ("enclosure_pairs", "Strict enclosures", "↑"),
           ("reflection_matches", "Reflection matches", "↑"), ("translation_matches", "Translation matches", "↑"),
           ("grid_alignment_pairs", "Aligned site pairs", "↑"), ("convex_regions", "Convex regions", "↑"),
           ("compactness_sum", "Compactness sum", "↑"), ("crossing_free_reach_pairs", "Clean reachable pairs", "↑")]

CSS = r"""
:root{color-scheme:light;--ink:#182d40;--muted:#536a7c;--line:#d5e1e9;--blue:#15527e}*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:90px}body{margin:0;background:#eff4f7;color:var(--ink);font:15px/1.55 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}a{color:var(--blue);text-underline-offset:3px}button,select,input{font:inherit}button,select{border:1px solid #bccbd6;border-radius:5px;background:white;color:var(--ink);padding:7px 10px}button{cursor:pointer}button:hover{background:#eef6fa}button:focus-visible,select:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid #65a9cd;outline-offset:3px}
.masthead{background:#153249;color:white;padding:34px max(24px,calc((100vw - 1480px)/2))}.eyebrow{font-size:12px;font-weight:650;letter-spacing:.14em;text-transform:uppercase;color:#aacee2}.masthead h1{font-size:clamp(28px,3vw,42px);line-height:1.16;letter-spacing:-.03em;margin:10px 0 15px}.masthead p{color:#d3e3ed;max-width:1100px;margin:0}.counts{display:flex;gap:32px;flex-wrap:wrap;margin-top:25px}.count strong{display:block;font-size:27px;line-height:1.2}.count span{font-size:12px;color:#bfd5e4}.toolbar{position:sticky;top:0;z-index:10;background:#fffffff5;border-bottom:1px solid var(--line);padding:12px max(24px,calc((100vw - 1480px)/2));display:flex;align-items:center;gap:20px;flex-wrap:wrap}.toolbar label{font-size:13px;font-weight:650}.toolbar select{margin-left:10px;max-width:70vw}.toolbar .hint{margin-left:auto;font-size:12px;color:var(--muted)}main{max-width:1530px;margin:auto;padding:25px}.method{background:white;border:1px solid var(--line);border-left:4px solid #528eaf;border-radius:6px;padding:16px 20px;margin-bottom:28px}.method p{margin:0 0 9px}.method p:last-child{margin-bottom:0}.scope{font-size:13px;color:var(--muted);max-width:1150px;margin:9px 0 15px}.chapter{background:white;border:1px solid #cfdee7;border-radius:9px;margin-bottom:38px;overflow:hidden}.chapter-head{background:#f7fafb;padding:23px 26px;border-bottom:1px solid var(--line)}.chapter-head .eyebrow{color:#51748d}.chapter-head h2{font-size:26px;letter-spacing:-.02em;line-height:1.25;margin:6px 0 10px}.chapter-head p{color:var(--muted);margin:0}.chapter-body{padding:24px 26px}.facts{display:flex;gap:8px;flex-wrap:wrap;margin-top:15px}.fact{background:#eaf1f5;border-radius:4px;padding:4px 8px;font-size:12px;color:#3c586d}.section-title{font-size:18px;margin:0 0 12px}.task-picker{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-bottom:15px}.task-picker label{font-weight:650}.task-picker select{flex:1;min-width:220px;max-width:100%}.frontiers{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:15px}.frontier{border:1px solid #c5dbe6;border-radius:6px;background:#eff6fa;padding:14px 16px}.frontier h4{margin:0 0 8px;font-size:14px}.frontier p{font-size:12px;color:var(--muted);margin:9px 0 0}.chips{display:flex;flex-wrap:wrap;gap:7px;min-height:24px}.chip{display:inline-flex;border:1px solid #b3cbd9;background:white;border-radius:4px;padding:4px 8px;font-size:12px;line-height:1.3;text-decoration:none}.chip.baseline{border-style:dashed;color:#66717c}.diagnostic{padding:12px 15px;background:#f7f9fb;border:1px solid #dce5ec;border-radius:5px}.diagnostic h5{font-size:12px;margin:14px 0 5px}.diagnostic h5:first-child{margin-top:0}.table-scroll{overflow:auto;border:1px solid var(--line);border-radius:5px;margin-bottom:14px}table{border-collapse:collapse;width:100%;font-size:12px;font-variant-numeric:tabular-nums}th,td{padding:9px 11px;text-align:left;vertical-align:top;border-bottom:1px solid #dfe8ee}th{white-space:nowrap;background:#eaf2f7;color:#36566e;font-weight:650}tr:last-child td{border-bottom:0}.comparison-table{min-width:1200px}.comparison-table th:first-child,.comparison-table td:first-child{position:sticky;left:0;background:#f7fafc;min-width:175px;z-index:1}.comparison-table tr:hover td{background:#edf6fa}.yes{color:#086453;font-weight:650}.no{color:#78533f}.badge{display:inline-block;border-radius:4px;padding:4px 7px;font-size:11px;line-height:1.35;background:#e2f2ec;color:#185b49;font-weight:650}.badge.baseline{background:#eaf0f4;color:#526875}.mono,code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}code{font-size:.92em;background:#edf2f5;padding:1px 4px;border-radius:3px}details{margin:10px 0}summary{font-weight:600;font-size:13px;color:#29536f;cursor:pointer;padding:4px 0}pre{background:#f4f8fa;border:1px solid #dbe6ed;border-radius:5px;padding:13px;margin:8px 0 0;overflow:auto;max-height:440px;font:11.5px/1.5 ui-monospace,SFMono-Regular,Consolas,monospace}.scene{margin-top:27px;padding-top:25px;border-top:2px solid #dfe8ef;scroll-margin-top:95px}.scene-header{display:flex;align-items:flex-start;justify-content:space-between;gap:14px}.scene-index{font-size:12px;color:#56798f;font-weight:650}.scene h3{font-size:20px;margin:4px 0 6px;letter-spacing:-.01em}.reading{color:#425d72;max-width:1120px;margin:10px 0 14px}.focus{font-size:12px;color:var(--muted);margin:6px 0 12px}.task-strip{display:flex;gap:20px;flex-wrap:wrap;padding:10px 13px;background:#edf5f8;border-radius:5px;font-size:12px}.metric-grid{display:grid;grid-template-columns:repeat(7,minmax(115px,1fr));gap:1px;background:#dce6ed;border:1px solid #dce6ed;border-radius:6px;overflow:hidden;margin:14px 0}.metric{padding:10px 11px;background:#f5f9fb}.metric strong{display:block;font-size:19px;line-height:1.3;font-weight:600;font-variant-numeric:tabular-nums}.metric span{display:block;font-size:10.5px;color:#557185;margin-top:2px}.laws{display:grid;grid-template-columns:1fr 1fr;gap:17px;margin:18px 0}.law-panel h4{font-size:14px;margin:0 0 8px}.law-panel .table-scroll{max-height:270px;margin:0}.law-panel table{font-size:11.5px}.law-panel p{font-size:12px;color:var(--muted)}.law-id{overflow-wrap:anywhere}.proof-rule{font-size:10.5px;color:#516e83}.figure{border:1px solid #c9dce7;border-radius:6px;overflow:hidden;margin-top:16px}.figure-controls{display:flex;gap:8px;align-items:center;flex-wrap:wrap;background:#eff5f9;padding:9px 11px;border-bottom:1px solid #d7e4ec}.figure-controls button{font-size:12px;padding:4px 9px}.figure-controls input{width:130px;accent-color:#246b94}.figure-controls output{min-width:40px;font-size:12px}.figure-controls .hint{margin-left:auto;font-size:11px;color:#537186}.viewport{overflow:auto;max-height:640px;min-height:170px;background:white;padding:12px}.svg-stage{display:block;max-width:none}.svg-stage>svg{display:block;width:100%;height:100%;max-width:none}.certificate-grid{display:grid;grid-template-columns:1fr 1fr;gap:0 20px}.certificate-grid details{min-width:0}.empty{color:#6b7c89;font-style:italic}.footer{padding:10px 5px 35px;font-size:12px;color:#5d788b}
@media(max-width:1050px){.metric-grid{grid-template-columns:repeat(4,minmax(100px,1fr))}.laws,.certificate-grid{grid-template-columns:1fr}.toolbar .hint{display:none}.chapter-head,.chapter-body{padding:19px}}@media(max-width:650px){main{padding:12px}.masthead{padding:25px 20px}.toolbar{padding:10px 16px}.frontiers{grid-template-columns:1fr}.counts{gap:20px}.metric-grid{grid-template-columns:repeat(2,minmax(100px,1fr))}.scene-header{display:block}.scene-header>.badge{margin-top:5px}.chapter-head h2{font-size:23px}.figure-controls .hint{display:none}}@media print{body{background:white}.toolbar,.figure-controls{display:none}.chapter[hidden]{display:block!important}.chapter{break-before:page;border:0}.viewport{overflow:visible;max-height:none;padding:0}.svg-stage{width:100%!important;height:auto!important}.svg-stage>svg{height:auto!important}.table-scroll{overflow:visible}.comparison-table{min-width:0}.masthead{background:white;color:#182d40}.masthead p,.count span,.eyebrow{color:#536a7c}}
"""

SCRIPT = r"""
const records=JSON.parse(document.getElementById('gallery-data').textContent);
const display=value=>value===null?'unsupported':Array.isArray(value)?(value[1]===1?String(value[0]):value[0]+'/'+value[1]):String(value);
function fillChips(target,ids,record){target.replaceChildren();for(const id of ids){const scene=record.scenes.find(s=>s.id===id),link=document.createElement('a');link.href='#'+scene.anchor;link.className='chip'+(scene.qualifies?'':' baseline');link.textContent=id+' · '+scene.substrate+(scene.qualifies?'':' · baseline');target.append(link);}if(!ids.length){const e=document.createElement('span');e.className='empty';e.textContent='No alternatives in this subset';target.append(e);}}
function selectTask(chapter,index){const record=records[Number(chapter.dataset.record)],comparison=record.comparisons[index];for(const mode of ['sequential','joint'])for(const scope of ['structural_frontier','feasible_frontier','frontier'])fillChips(chapter.querySelector('[data-frontier="'+mode+'-'+scope+'"]'),comparison[mode][scope],record);for(const row of chapter.querySelectorAll('tr[data-scene]')){const id=Number(row.dataset.scene),q=record.quality.find(q=>q.scene===id),task=q.tasks[index];row.querySelector('[data-total]').textContent=display(task.total);row.querySelector('[data-worst]').textContent=display(task.worst);for(const mode of ['sequential','joint']){const cell=row.querySelector('[data-front="'+mode+'"]'),present=comparison[mode].structural_frontier.includes(id);cell.textContent=present?'frontier':'—';cell.className=present?'yes':'';}}for(const scene of chapter.querySelectorAll('.scene')){const task=record.quality.find(q=>q.scene===Number(scene.dataset.scene)).tasks[index];scene.querySelector('[data-task-total]').textContent=display(task.total);scene.querySelector('[data-task-worst]').textContent=display(task.worst);scene.querySelector('[data-task-cases]').textContent=task.cases;scene.querySelector('[data-task-supported]').textContent=task.unsupported?'unsupported':'supported';scene.querySelector('[data-selected-task]').textContent=record.task_labels[index];}chapter.querySelector('[data-comparison-json]').textContent=JSON.stringify(comparison,null,2);}
for(const chapter of document.querySelectorAll('.chapter')){const picker=chapter.querySelector('.task-choice');picker.addEventListener('change',()=>selectTask(chapter,Number(picker.value)));selectTask(chapter,Number(picker.value));}
document.getElementById('input-choice').addEventListener('change',function(){for(const chapter of document.querySelectorAll('.chapter'))chapter.hidden=this.value!=='all'&&chapter.id!==this.value;});
function zoom(figure,scale,fit=false){const stage=figure.querySelector('.svg-stage');scale=Math.max(.05,Math.min(3,scale));stage.style.width=Number(stage.dataset.width)*scale+'px';stage.style.height=Number(stage.dataset.height)*scale+'px';figure.dataset.scale=scale;figure.dataset.fit=fit?'true':'false';figure.querySelector('output').textContent=Math.round(scale*100)+'%';figure.querySelector('input').value=Math.round(scale*100);}
for(const figure of document.querySelectorAll('.figure')){const slider=figure.querySelector('input');slider.addEventListener('input',()=>zoom(figure,Number(slider.value)/100));figure.querySelector('[data-zoom="fit"]').addEventListener('click',()=>zoom(figure,(figure.querySelector('.viewport').clientWidth-24)/Number(figure.querySelector('.svg-stage').dataset.width),true));figure.querySelector('[data-zoom="native"]').addEventListener('click',()=>zoom(figure,1));figure.querySelector('[data-zoom="out"]').addEventListener('click',()=>zoom(figure,Number(figure.dataset.scale||1)/1.25));figure.querySelector('[data-zoom="in"]').addEventListener('click',()=>zoom(figure,Number(figure.dataset.scale||1)*1.25));}
window.addEventListener('resize',()=>{for(const figure of document.querySelectorAll('.figure[data-fit="true"]'))zoom(figure,(figure.querySelector('.viewport').clientWidth-24)/Number(figure.querySelector('.svg-stage').dataset.width),true);});
"""


def dump(value):
    return json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)


def pre(value, attrs=""):
    return f'<pre{attrs}>{escape(dump(value))}</pre>'


def number(value):
    if value is None:
        return "unsupported"
    if type(value) is list and len(value)==2:
        return str(value[0]) if value[1]==1 else f"{value[0]}/{value[1]}"
    return str(value)


def badge(qualifies):
    return '<span class="badge">Law absorbing</span>' if qualifies else '<span class="badge baseline">Baseline · zero absorbed laws</span>'


def law_table(entries,absorbed):
    if not entries:
        return '<p class="empty">None.</p>'
    parts=['<div class="table-scroll"><table><thead><tr><th>Law</th><th>Scope</th><th>'+('Proof rule' if absorbed else 'Holds in this instance')+'</th></tr></thead><tbody>']
    for entry in entries:
        result='<span class="proof-rule mono">'+escape(entry['proof_rule'])+'</span>' if absorbed else '<span class="'+('yes' if entry['holds'] else 'no')+'">'+str(entry['holds']).lower()+'</span>'
        parts.append('<tr><td class="law-id mono">'+escape(entry['law'])+'</td><td class="mono">'+escape(json.dumps(entry['scope'],sort_keys=True))+'</td><td>'+result+'</td></tr>')
    return ''.join(parts)+'</tbody></table></div>'


def inline_svg(path,prefix):
    root=ET.fromstring(Path(path).read_text(encoding='utf-8'))
    if root.tag!='{'+SVG_NS+'}svg':
        raise ValueError(f'Not an SVG: {path}')
    ids={e.get('id'):prefix+'-'+e.get('id') for e in root.iter() if e.get('id')}
    for element in root.iter():
        if element.get('id') in ids:
            element.set('id',ids[element.get('id')])
        for key,value in list(element.attrib.items()):
            for old,new in ids.items():
                value=value.replace('url(#'+old+')','url(#'+new+')')
                if value=='#'+old:
                    value='#'+new
            element.set(key,value)
    _,_,width,height=map(float,root.attrib['viewBox'].split())
    if width<=0 or height<=0:
        raise ValueError('SVG dimensions must be positive')
    return ET.tostring(root,encoding='unicode'),width,height


def facts(bundle):
    structural=bundle['structural']; result=[]
    for algebra in structural.get('algebras',[]):
        n=bundle['normalized']['sizes'][algebra['sort']]
        proper=sum(1<len(c['blocks'])<n for c in algebra['congruences'])
        result.append(f"sort {algebra['sort']}: {proper} proper congruences · {len(algebra['products'])} binary products")
    for law in structural.get('operation_laws',[]):
        result.append(f"operation {law['operation']}: associative={str(law['associative']).lower()} · row cancellation={str(law['row_bijective']).lower()}")
    graph_ids={g['relation'] for g in structural.get('graphs',[])}
    for graph in structural.get('graphs',[]):
        obstruction=graph['obstruction']
        result.append(f"relation {graph['relation']}: "+('exact binary distance coordinates' if obstruction is None else 'obstruction '+str(obstruction.get('type','recorded'))))
    for inc in structural.get('incidences',[]):
        if inc['relation'] not in graph_ids:
            result.append(f"relation {inc['relation']}: {len(inc['point_classes'])} point classes · topology={str(inc['topology']).lower()}")
    return result


def crossing_scope(kind):
    if kind=='simple_graph':
        return 'Crossing bound: exact minimum over convex vertex orders only.'
    if kind=='order_hasse':
        return 'Crossing bound: exact minimum over class permutations within the existing equal-height coordinate slots only.'
    return 'Crossing bound: zero is a universal lower bound; no minimum for this template is claimed.'


def matching_closure(scene):
    """Compare actual C-edge endpoints without reading a supplied truth table."""
    nodes={tuple(n['key']):n for n in scene['geometry']['nodes']}
    outgoing={key:[] for key in nodes}
    for edge in scene['geometry']['edges']:
        outgoing[tuple(edge['a'])].append(tuple(edge['b']))
    starts=sorted(key for key in nodes if len(key)==5 and key[0]=='C' and key[3]==0)
    matches=0;failure=None
    for source in starts:
        middle=[key for key in outgoing[source] if key[:3]==source[:3] and key[3]==1]
        direct=[key for key in outgoing[source] if key[:3]==source[:3] and key[3]==2]
        if len(middle)!=1 or len(direct)!=1:
            raise ValueError('Composition start must have exactly one first-stage and one direct edge')
        second=[key for key in outgoing[middle[0]] if key[:3]==source[:3] and key[3]==2]
        if len(second)!=1:
            raise ValueError('Composition intermediate site must have exactly one second edge')
        if direct[0]==second[0]:
            matches+=1
        elif failure is None:
            failure={'a':source[1],'b':source[2],'x':source[4],
                     'direct':direct[0][4],'two_edge':second[0][4]}
    return {'matching_traces':matches,'traces':len(starts),'first_failure':failure}


def scene_html(directory,bundle,scene,q,anchor,task_label):
    kind=scene['substrate'];ledger=scene['ledger'];task=q['tasks'][0]
    svg,width,height=inline_svg(directory/f"{scene['id']:02d}-{kind}.svg",anchor)
    focus=[]
    for field in ('sorts','operations','relations'):
        names=[str(bundle['maps'][field][i]) for i in scene['focus'][field]]
        if names: focus.append(field+': '+', '.join(names))
    parts=[f'<article class="scene" id="{anchor}" data-scene="{scene["id"]}"><div class="scene-header"><div><div class="scene-index">SCENE {scene["id"]}</div><h3>{escape(kind.replace("_"," "))}</h3></div>{badge(ledger["qualifies"])}</div>',
           '<p class="focus">'+escape('; '.join(focus) or 'No original sort, operation, or relation in focus.')+'</p>',
           '<p class="reading">'+escape(READINGS.get(kind,'Read the declared geometric primitives; full semantics appear in the certificate.'))+'</p>',
           '<div class="task-strip"><span>Task: <strong data-selected-task>'+escape(task_label)+'</strong></span>',
           '<span>Total probes: <strong data-task-total>'+number(task['total'])+'</strong></span>',
           '<span>Worst: <strong data-task-worst>'+number(task['worst'])+'</strong></span>',
           '<span>Cases: <strong data-task-cases>'+str(task['cases'])+'</strong></span>',
           '<strong data-task-supported>'+('unsupported' if task['unsupported'] else 'supported')+'</strong></div><div class="metric-grid">']
    for key,label,direction in METRICS:
        parts.append('<div class="metric"><strong>'+escape(number(q[key]))+'</strong><span>'+escape(label+' '+direction)+'</span></div>')
    for key,label in (('collapsed_pairs','Omitted-sort pairs'),('omitted_entries','Omitted argument slots')):
        parts.append('<div class="metric"><strong>'+str(q['loss'][key])+'</strong><span>'+label+' ↓</span></div>')
    parts.append('</div><p class="scope">'+escape(crossing_scope(kind))+'</p><div class="laws">')
    parts.append('<section class="law-panel"><h4>Absorbed laws · '+str(len(ledger['absorbed']))+'</h4>'+law_table(ledger['absorbed'],True)+'</section>')
    parts.append('<section class="law-panel"><h4>External checks · '+str(len(ledger['external']))+'</h4>'+law_table(ledger['external'],False)+'</section></div>')
    if kind=='translation_matching':
        closure=matching_closure(scene)
        parts.append('<div class="method"><p><strong>Composition closure from displayed edges: '
                     +str(closure['matching_traces'])+'/'+str(closure['traces'])+' matching traces.</strong> '
                     +'The two-edge path is 0 → 1 → 2; the direct comparison is 0 → 2.</p>')
        if closure['first_failure'] is not None:
            f=closure['first_failure'];names=bundle['maps']['elements'][scene['code']['sort']]
            text=f"First failing displayed trace: a={names[f['a']]}, b={names[f['b']]}, x={names[f['x']]}. Direct endpoint (a*b)*x={names[f['direct']]}; two-edge endpoint a*(b*x)={names[f['two_edge']]}."
            parts.append('<p class="scope">'+escape(text)+'</p>')
        parts.append('</div>')
    parts.extend(['<div class="figure" data-scale="1"><div class="figure-controls"><button type="button" data-zoom="fit">Fit width</button><button type="button" data-zoom="native">100%</button>',
                  '<button type="button" data-zoom="out" aria-label="Zoom out">−</button><input aria-label="Diagram zoom" type="range" min="5" max="300" step="5" value="100">',
                  '<button type="button" data-zoom="in" aria-label="Zoom in">+</button><output>100%</output><span class="hint">Scroll both axes · hover marks for exact keys and values</span></div>',
                  f'<div class="viewport" tabindex="0" aria-label="Scrollable {escape(kind,quote=True)} diagram"><div class="svg-stage" data-width="{width:g}" data-height="{height:g}" style="width:{width:g}px;height:{height:g}px">{svg}</div></div></div>'])
    illegal=ledger['illegal_states']
    parts.append('<details><summary>Illegal states · '+str(len(illegal['excluded']))+' excluded classes · '+str(len(illegal['admitted']))+' admitted countercodes</summary><p class="scope">Excluded entries name laws whose negations are unrepresentable by a well-formed carrier code. Admitted entries provide complete countercodes for the stated fixed parameters.</p>'+pre(illegal)+'</details>')
    if 'input_obligations' in ledger:
        parts.append('<details><summary>Complete input obligations · absorbed, external, and omitted structural laws</summary>'+pre(ledger['input_obligations'])+'</details>')
    parts.append('<div class="certificate-grid">')
    for label,value in [('Complete law ledger and proof-rule identifiers',ledger),('Complete quality certificate and task answers',q),('Unlabelled scene, parameters, and geometry',scene),('Geometry only · coordinates and pane membership',scene['geometry'])]:
        parts.append('<details><summary>'+label+'</summary>'+pre(value)+'</details>')
    return ''.join(parts)+'</div></article>'


def frontier_links(record,ids):
    scenes={scene['id']:scene for scene in record['scenes']}
    if not ids:
        return '<span class="empty">No alternatives in this subset</span>'
    return ''.join('<a class="chip'+('' if scenes[i]['qualifies'] else ' baseline')+'" href="#'+scenes[i]['anchor']+'">'
                   +escape(str(i)+' · '+scenes[i]['substrate']+('' if scenes[i]['qualifies'] else ' · baseline'))+'</a>' for i in ids)


def build(results,destination,manifest=None):
    results,destination=Path(results),Path(destination)
    manifest_path=Path(manifest) if manifest else ROOT/'test_inputs.json'
    manifest_data=json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else {'fixtures':[]}
    fixtures={Path(item['input']).stem:item for item in manifest_data.get('fixtures',[])}
    bundles={p.parent.name:(p.parent,json.loads(p.read_text(encoding='utf-8'))) for p in sorted(results.glob('*/bundle.json'))}
    if not bundles:
        raise ValueError(f'No bundle.json files under {results}')
    names=[name for name in fixtures if name in bundles]+sorted(set(bundles)-set(fixtures))
    scene_count=sum(len(bundle['scenes']) for _,bundle in bundles.values())
    qualifying_count=sum(scene['ledger']['qualifies'] for _,bundle in bundles.values() for scene in bundle['scenes'])
    task_count=sum(len(bundle['tasks']) for _,bundle in bundles.values())
    parts=['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>Q55 revision 2 · structural synthesis gallery</title><style>'+CSS+'</style></head><body>',
           '<header class="masthead"><div class="eyebrow">Q55 · Revision 2</div><h1>Structural synthesis, with the evidence visible</h1>',
           '<p>Finite tables become geometric views through a fixed catalogue of structural analyses and carriers. Compare law absorption, exact observation cost, and parallel spatial metrics for the same input and task.</p><div class="counts">']
    for count,label in ((len(names),'inputs'),(scene_count,'emitted scenes'),(qualifying_count,'law-absorbing scenes'),(task_count,'formal tasks')):
        parts.append('<div class="count"><strong>'+str(count)+'</strong><span>'+label+'</span></div>')
    parts.append('</div></header><nav class="toolbar" aria-label="Input selection"><label for="input-choice">Input<select id="input-choice"><option value="all">All inputs</option>')
    for index,name in enumerate(names):
        parts.append(f'<option value="input-{index:02d}">{escape(name+" · "+TITLES.get(name,name))}</option>')
    parts.extend(['</select></label><span class="hint">Self-contained HTML · inline vector diagrams · no network assets</span></nav><main>',
                  '<section class="method"><p><strong>Primary frontiers use supported, law-absorbing views.</strong> They are recomputed within that eligible subset. Supported baselines appear in the separate feasible comparison. The diagnostic comparison includes unsupported views with explicitly censored probe costs; it is not a list of task solutions.</p>',
                  '<p>The sequential comparison minimizes display loss, unsupported cases, total probes, and worst probes. The joint comparison adds every stated spatial cost and benefit. Each axis is compared separately; no scalar weights are used.</p>',
                  '<details><summary>Observation model and spatial metric scopes</summary><p class="scope">Probe charges follow an eager reader with no cache or Boolean short circuit. They are not measurements of human time. Public query identifiers are given; their equality costs zero even when the display omits their sort. Unsupported totals and worst costs are null; diagnostic vectors use zero probe lower bounds and separately count unsupported cases.</p>',
                  '<p class="scope">A mark is a node, cell, edge, or region tile. Enclosures are strict inclusions of nonempty region unions. Compactness sums exact union-area/convex-hull-area fractions. Clean reachable pairs are unordered node pairs connected after deleting crossed edges and edges through nonincident nodes. Alignment and geometric reflection/translation matching use declared panes; these scores do not certify semantic automorphisms.</p>',
                  '<p class="scope">Simple-graph crossing bounds minimize convex vertex orders. Hasse bounds minimize permutations within existing equal-height coordinate slots. Other views report zero as a universal lower bound, without claiming a template minimum.</p></details></section>'])
    records=[]
    for index,name in enumerate(names):
        directory,bundle=bundles[name];chapter_id=f'input-{index:02d}'
        descriptions={item['task']:item['description'] for item in fixtures.get(name,{}).get('tasks',[])}
        labels=[f'{i} · {descriptions.get(task["id"],task["id"])}' for i,task in enumerate(bundle['tasks'])]
        quality={item['scene']:item for item in bundle['quality']}
        record={'name':name,'task_labels':labels,'quality':bundle['quality'],'comparisons':bundle['comparisons'],
                'scenes':[{'id':scene['id'],'substrate':scene['substrate'],'qualifies':scene['ledger']['qualifies'],
                           'anchor':chapter_id+'-scene-'+str(scene['id'])} for scene in bundle['scenes']]}
        records.append(record)
        first=bundle['comparisons'][0]
        parts.append(f'<section class="chapter" id="{chapter_id}" data-record="{index}"><header class="chapter-head"><div class="eyebrow">INPUT {escape(name)}</div><h2>{escape(TITLES.get(name,name))}</h2>')
        parts.append('<p>'+str(len(bundle['scenes']))+' scenes · '+str(sum(scene['ledger']['qualifies'] for scene in bundle['scenes']))
                     +' qualifying · sort sizes '+escape(', '.join(map(str,bundle['normalized']['sizes'])))+'</p><div class="facts">')
        parts.extend('<span class="fact">'+escape(fact)+'</span>' for fact in facts(bundle))
        parts.append('</div></header><div class="chapter-body"><h3 class="section-title">Compare one formal task</h3><div class="task-picker">')
        parts.append(f'<label for="task-{index}">Task</label><select id="task-{index}" class="task-choice">')
        parts.extend(f'<option value="{i}">{escape(label)}</option>' for i,label in enumerate(labels))
        parts.append('</select></div><div class="frontiers">')
        for mode,label in (('sequential','Sequential · structural frontier'),('joint','Joint · structural frontier')):
            parts.append('<section class="frontier"><h4>'+label+f'</h4><div class="chips" data-frontier="{mode}-structural_frontier">'
                         +frontier_links(record,first[mode]['structural_frontier'])+'</div><p>Supported tasks and at least one absorbed law.</p></section>')
        parts.append('</div><details><summary>Feasible and diagnostic frontiers · baselines and unsupported views</summary><div class="diagnostic">')
        for scope,explanation in (('feasible_frontier','Feasible · supported views, including baselines'),('frontier','Diagnostic · all views, including unsupported views')):
            for mode in ('sequential','joint'):
                parts.append('<h5>'+escape(mode.title()+' / '+explanation)+f'</h5><div class="chips" data-frontier="{mode}-{scope}">'
                             +frontier_links(record,first[mode][scope])+'</div>')
        parts.append('</div></details><p class="scope">The table gives representative columns. Primary frontier membership uses every axis of the complete comparison vector and excludes disqualified baselines. Equal vectors remain distinct alternatives.</p>')
        headers=['View','Absorbed laws','Total probes ↓','Worst probes ↓','Marks ↓','Crossings ↓','Restricted bound ↓','Enclosures ↑','Reflections ↑','Clean reach ↑','Sequential','Joint']
        parts.append('<div class="table-scroll"><table class="comparison-table"><thead><tr>'+''.join('<th>'+escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>')
        for scene in bundle['scenes']:
            q=quality[scene['id']];anchor=chapter_id+'-scene-'+str(scene['id'])
            parts.append(f'<tr data-scene="{scene["id"]}"><td><a href="#{anchor}">{scene["id"]} · {escape(scene["substrate"])}</a></td><td>'
                         +str(len(scene['ledger']['absorbed']))+(' · baseline' if not scene['ledger']['qualifies'] else '')+'</td>')
            parts.append('<td data-total>'+number(q['tasks'][0]['total'])+'</td><td data-worst>'+number(q['tasks'][0]['worst'])+'</td>')
            for key in ('marks','proper_crossings','forced_crossings','enclosure_pairs','reflection_matches','crossing_free_reach_pairs'):
                parts.append('<td>'+escape(number(q[key]))+'</td>')
            for mode in ('sequential','joint'):
                present=scene['id'] in first[mode]['structural_frontier']
                parts.append(f'<td data-front="{mode}"'+(' class="yes"' if present else '')+'>'+('frontier' if present else '—')+'</td>')
            parts.append('</tr>')
        parts.append('</tbody></table></div><details><summary>Complete selected-task comparison · axes, vectors, and dominance pairs</summary>'
                     +pre(first,' data-comparison-json')+'</details><div class="certificate-grid">')
        for label,value in [('Normalized input, identity bindings, and task syntax',{'normalized':bundle['normalized'],'maps':bundle['maps'],'tasks':bundle['tasks']}),
                            ('Complete structural discovery certificate',bundle['structural']),('Exact observation policy',bundle['observations'])]:
            parts.append('<details><summary>'+label+'</summary>'+pre(value)+'</details>')
        parts.append('</div>')
        for scene in bundle['scenes']:
            parts.append(scene_html(directory,bundle,scene,quality[scene['id']],chapter_id+'-scene-'+str(scene['id']),labels[0]))
        parts.append('</div></section>')
    parts.append('<footer class="footer">Generated from emitted bundle.json and SVG files. Certificates, countercodes, exact geometry, and comparison vectors are embedded. Display labels identify existing semantic marks.</footer></main>')
    data=json.dumps(records,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('&','\\u0026').replace('<','\\u003c').replace('>','\\u003e')
    parts.append('<script type="application/json" id="gallery-data">'+data+'</script><script>'+SCRIPT+'</script></body></html>')
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(''.join(parts),encoding='utf-8')
    return len(names)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('results',type=Path)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--manifest',type=Path)
    args=parser.parse_args(argv)
    print(json.dumps({'inputs':build(args.results,args.destination,args.manifest),'gallery':str(args.destination)}))


if __name__=='__main__':
    main()
