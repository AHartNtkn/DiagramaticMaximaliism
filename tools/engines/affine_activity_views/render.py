"""Render affine-view certificates as exact SVGs and an offline inspection trial.

The renderer uses certificate matrices and labels only.  It neither imports a
synthesizer nor dispatches on the mathematical subject.  ``render_certificate``
returns absolute paths to the SVG panels and the single HTML trial it writes.
"""

from __future__ import annotations

import html
import json
import re
import textwrap
from pathlib import Path
from typing import Any


def _integer(value: Any) -> int:
    if isinstance(value, bool):
        raise ValueError("A bit mask must be an integer, not a Boolean")
    if isinstance(value, int) and value >= 0:
        return value
    if isinstance(value, str) and re.fullmatch(r"[0-9]+", value):
        return int(value)
    raise ValueError(f"Invalid nonnegative integer mask: {value!r}")


def _dot(a: int, b: int) -> int:
    return (a & b).bit_count() & 1


def _mask(indices: list[int]) -> int:
    result = 0
    for index in indices:
        result ^= 1 << index
    return result


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "subject"


def _expression(mask: int, variables: list[str], constant: int = 0) -> str:
    terms = [str(label) for index, label in enumerate(variables) if mask >> index & 1]
    if constant:
        terms.append("1")
    return " ⊕ ".join(terms) if terms else "0"


def validate_display(cert: dict[str, Any]) -> None:
    subject, model, views = cert["subject"], cert["model"], cert["views"]
    variables = subject["variables"]
    m, d = model["n_source"], model["dimension"]
    if type(m) is not int or type(d) is not int or not 0 <= d <= m:
        raise ValueError("Source and affine dimensions must satisfy 0 <= d <= m")
    if len(variables) != m or not all(isinstance(v, str) for v in variables):
        raise ValueError("Source variable labels must be strings, one per coordinate")
    instance = subject["instance"]
    if len(instance) != m or any(type(v) is not int or v not in (0, 1) for v in instance):
        raise ValueError("The source instance needs one bit per source coordinate")
    x = sum(value << index for index, value in enumerate(instance))
    base = _integer(model["base_state"])
    normal = [_integer(row) for row in model["normal_rows"]]
    free = model["free_indices"]
    if base >= 1 << m or len(normal) != m or any(row >= 1 << d for row in normal):
        raise ValueError("The affine parameterization has the wrong dimensions")
    if len(free) != d or len(set(free)) != d or any(type(i) is not int or not 0 <= i < m for i in free):
        raise ValueError("Invalid free-coordinate indices")
    for index in free:
        if base >> index & 1:
            raise ValueError("Free coordinates of the base state must be zero")
    for j, index in enumerate(free):
        if normal[index] != 1 << j:
            raise ValueError("Free source coordinates must agree with parameter coordinates")
    z = sum(instance[index] << j for j, index in enumerate(free))
    decoded = base ^ sum(_dot(row, z) << index for index, row in enumerate(normal))
    if decoded != x:
        raise ValueError("The supplied source instance does not satisfy its affine parameterization")
    for mapping in subject.get("maps", []):
        if len(mapping["outputs"]) != len(mapping["rows"]):
            raise ValueError("Each structural-map row needs an output label")
        for row in mapping["rows"]:
            if any(type(i) is not int or not 0 <= i < m for i in row):
                raise ValueError("A structural-map row refers to an invalid source coordinate")
    for equation in subject.get("equations", []):
        terms = equation["terms"]
        if any(type(i) is not int or not 0 <= i < m for i in terms):
            raise ValueError("A source equation refers to an invalid source coordinate")
        if equation["value"] not in (0, 1) or _dot(_mask(terms), x) != equation["value"]:
            raise ValueError("The source instance violates an equation")
    if not views:
        raise ValueError("A certificate must offer at least one alternative view")
    ids = [view["id"] for view in views]
    if len(set(ids)) != len(ids):
        raise ValueError("View identifiers must be distinct")
    for view in views:
        for key in ("rows", "inverse", "row_source", "row_constants", "labels", "roles", "unit_edits", "instance_bits"):
            if len(view[key]) != d:
                raise ValueError(f"View {view['id']}: {key} must have dimension entries")
        rows, inverse = ([_integer(row) for row in view[key]] for key in ("rows", "inverse"))
        if any(row >= 1 << d for row in rows + inverse):
            raise ValueError("A view matrix has the wrong width")
        for i in range(d):
            for j in range(d):
                column = sum(((inverse[k] >> j) & 1) << k for k in range(d))
                if _dot(rows[i], column) != int(i == j):
                    raise ValueError(f"View {view['id']} has an incorrect inverse")
        source_rows = [_integer(row) for row in view["row_source"]]
        edits = [_integer(delta) for delta in view["unit_edits"]]
        if any(row >= 1 << m for row in source_rows + edits):
            raise ValueError("A source row or edit has the wrong width")
        for i in range(d):
            bit = view["instance_bits"][i]
            constant = view["row_constants"][i]
            if type(bit) is not int or bit not in (0, 1) or type(constant) is not int or constant not in (0, 1):
                raise ValueError("Stored values and affine offsets must be bits")
            pulled = 0
            for k in range(m):
                if source_rows[i] >> k & 1:
                    pulled ^= normal[k]
            if pulled != rows[i] or _dot(source_rows[i], base) != constant:
                raise ValueError("A stored expression disagrees with its centered affine row")
            if _dot(rows[i], z) != bit or (_dot(source_rows[i], x) ^ constant) != bit:
                raise ValueError("A stored preview bit disagrees with the source instance")
            dual = sum(((inverse[k] >> i) & 1) << k for k in range(d))
            expected = sum(_dot(row, dual) << k for k, row in enumerate(normal))
            if edits[i] != expected:
                raise ValueError("A one-cell source edit disagrees with the inverse view")
            for equation in subject.get("equations", []):
                if _dot(_mask(equation["terms"]), edits[i]):
                    raise ValueError("A displayed edit does not preserve a source equation")


def _svg(cert: dict[str, Any], view: dict[str, Any]) -> str:
    subject, model = cert["subject"], cert["model"]
    variables = [str(v) for v in subject["variables"]]
    m, d = model["n_source"], model["dimension"]
    left = 340
    step = 54
    grid_width = max(step, m * step)
    first_x = left + step / 2
    second_x = left + grid_width + 82 + step / 2
    width = max(1100, int(second_x + grid_width - step / 2 + 28))
    label_lines = max((len(str(label)) for label in variables), default=1)
    header = 190 + min(120, max(0, label_lines - 7) * 5)
    rows_info = []
    y = header
    for i in range(d):
        expression = _expression(_integer(view["row_source"][i]), variables, view["row_constants"][i])
        name_lines = textwrap.wrap(str(view["labels"][i]), width=32) or [""]
        expression_lines = textwrap.wrap(expression, width=36) or ["0"]
        row_height = max(88, 26 + 17 * len(name_lines) + 15 * len(expression_lines))
        rows_info.append((i, y, row_height, name_lines, expression_lines))
        y += row_height
    if not d:
        y += 62
    height = y + 118
    esc = html.escape
    title = f"{subject['name']} — {view['title']}"
    pieces = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="sans-serif" fill="#182b35" role="img" aria-labelledby="title desc">',
        f'<title id="title">{esc(title)}</title>',
        '<desc id="desc">An exact instance depiction. Left incidence dots identify original source terms in each stored bit. Right incidence dots identify source bits toggled by changing that stored cell. Every panel is an alternative encoding.</desc>',
        '<style>text{font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;fill:#182b35}.small{font-size:12px;fill:#52656d}.label{font-size:13px}.formula{font-size:12px;fill:#52656d}.heading{font-size:13px;font-weight:700}.bit{font-size:24px;font-weight:700;fill:white}.col{font-size:12px}.map{fill:#087e8b}.coordinate{fill:#405c73}</style>',
        f'<rect width="{width}" height="{height}" rx="12" fill="#fbfcfa"/>',
        f'<text x="24" y="36" font-size="21" font-weight="700">{esc(str(subject["name"]))}</text>',
        f'<text x="24" y="64" font-size="16">{esc(str(view["title"]))}</text>',
        f'<text x="24" y="88" class="small">Alternative view · {d} stored bits · {m} original source coordinates · every operation is over F₂</text>',
        '<text x="24" y="120" class="heading">STORED CELL / SOURCE EXPRESSION</text>',
        f'<text x="{left}" y="120" class="heading">SOURCE SUPPORT</text>',
        f'<text x="{second_x - step / 2}" y="120" class="heading">SOURCE FLIPS FOR ONE CELL TOGGLE</text>',
    ]
    for index, label in enumerate(variables):
        for x in (first_x + index * step, second_x + index * step):
            pieces.append(f'<text class="col" transform="translate({x},{header - 35}) rotate(-48)">{esc(label)}</text>')
    for i, top, row_height, name_lines, expression_lines in rows_info:
        center = top + row_height / 2
        color = "#087e8b" if view["roles"][i] == "map" else "#405c73"
        pieces.append(f'<rect x="14" y="{top}" width="{width - 28}" height="{row_height - 4}" rx="7" fill="{"#eef5f3" if i % 2 == 0 else "#f5f7f6"}"/>')
        pieces.append(f'<rect x="26" y="{center - 22}" width="42" height="44" rx="8" fill="{color}"/>')
        pieces.append(f'<text x="47" y="{center + 8}" text-anchor="middle" class="bit">{view["instance_bits"][i]}</text>')
        text_y = top + 22
        for k, line in enumerate(name_lines):
            prefix = f"{i + 1:02d} · " if k == 0 else ""
            pieces.append(f'<text x="82" y="{text_y}" class="label">{esc(prefix + line)}</text>')
            text_y += 17
        for line in expression_lines:
            pieces.append(f'<text x="82" y="{text_y}" class="formula">{esc(line)}</text>')
            text_y += 15
        for start_x, mask, filled in ((first_x, _integer(view["row_source"][i]), color), (second_x, _integer(view["unit_edits"][i]), "#c36b2d")):
            for j in range(m):
                active = bool(mask >> j & 1)
                pieces.append(f'<circle cx="{start_x + j * step}" cy="{center}" r="{6 if active else 3}" fill="{filled if active else "#d8e1e1"}"/>')
    if not d:
        pieces.append(f'<text x="24" y="{header + 29}" class="label">Dimension zero: the source equations determine every coordinate; no stored bits or nonzero edits are needed.</text>')
    build = view["build"]
    pieces.extend([
        f'<text x="24" y="{y + 27}" class="small">Build: {build["source_reads"]} source reads · {build["display_writes"]} display writes · {build["xors"]} XORs. Solid dots mean coefficient 1; faint dots mean 0.</text>',
        f'<text x="24" y="{y + 51}" class="small">A left row denotes its printed affine source expression. A right row denotes the exact source translation induced by toggling that cell.</text>',
        f'<text x="24" y="{y + 75}" class="small">This is an instance preview, not an inspection trial. Simultaneously maintaining several alternative views adds their costs.</text>',
        '</svg>',
    ])
    svg = "\n".join(pieces) + "\n"
    # Explicit attributes preserve exact type sizes in SVG consumers that do
    # not implement stylesheet selectors (including some PDF converters).
    attributes = {
        "small": 'font-size="12" fill="#52656d"',
        "label": 'font-size="13"',
        "formula": 'font-size="12" fill="#52656d"',
        "heading": 'font-size="13" font-weight="700"',
        "bit": 'font-size="24" font-weight="700" fill="white"',
        "col": 'font-size="12"',
    }
    for class_name, values in attributes.items():
        svg = svg.replace(f'class="{class_name}"', f'class="{class_name}" {values}')
    return svg


def _browser_payload(cert: dict[str, Any]) -> str:
    payload = json.loads(json.dumps({key: cert[key] for key in ("subject", "model", "views")}))
    model = payload["model"]
    model["base_state"] = str(_integer(model["base_state"]))
    for key in ("normal_rows", "constraint_rows"):
        model[key] = [str(_integer(value)) for value in model.get(key, [])]
    for view in payload["views"]:
        for key in ("rows", "inverse", "row_source", "unit_edits"):
            view[key] = [str(_integer(value)) for value in view[key]]
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


_STYLE = r"""
:root{color-scheme:light;--ink:#182b35;--muted:#52656d;--line:#d7e2df;--teal:#087e8b;--orange:#aa531e;--paper:#fbfcfa;--soft:#edf5f2}
*{box-sizing:border-box}body{margin:0;background:#f1f5f2;color:var(--ink);font:15px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1360px;margin:auto;padding:32px 24px 70px}h1{font-size:30px;line-height:1.2;margin:0 0 12px}h2{font-size:19px;line-height:1.3;margin:0 0 12px}h3{font-size:15px;margin:16px 0 8px}p{margin:8px 0}.eyebrow{color:var(--teal);font-size:12px;font-weight:750;letter-spacing:.12em;text-transform:uppercase;margin-bottom:8px}.muted,.note{color:var(--muted);font-size:13px}.lead{max-width:1050px}.card{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:22px;margin-top:20px}.toolbar,.buttons,.metrics,.summary{display:flex;flex-wrap:wrap;gap:10px;align-items:center}.toolbar{justify-content:space-between}.choice{min-width:240px}.choice label{display:block;font-size:12px;font-weight:700;margin-bottom:5px}select,button{font:inherit;border-radius:7px;border:1px solid #a7bfbb;background:white;color:var(--ink);padding:8px 12px}select{max-width:100%}button{cursor:pointer;font-size:13px;font-weight:650}button.primary{background:var(--teal);border-color:var(--teal);color:white}button:hover:enabled{filter:brightness(.96)}button:disabled{opacity:.46;cursor:default}button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #e9b65e;outline-offset:3px}.columns{display:grid;grid-template-columns:minmax(290px,.8fr) minmax(440px,1.4fr);gap:20px}.columns>.card{min-width:0}.question-terms{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}.term{display:flex;gap:7px;align-items:center;padding:6px 9px;border:1px solid var(--line);border-radius:6px;background:white;overflow-wrap:anywhere}input[type=checkbox]{accent-color:var(--teal);width:16px;height:16px}.expression{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;overflow-wrap:anywhere;font-size:14px;padding:10px 12px;border-radius:6px;background:var(--soft)}.metrics{align-items:stretch;gap:8px;margin-top:13px}.metric{min-width:100px;background:var(--soft);padding:10px 12px;border-radius:8px;flex:1}.metric strong{font-size:22px;line-height:1.2;display:block}.metric span{display:block;font-size:11px;color:var(--muted)}.status{padding:10px 13px;background:#eef5f6;border-left:3px solid var(--teal);margin:12px 0;font-size:13px}.status.warning{background:#fff4e8;border-color:var(--orange)}.stored{display:flex;flex-direction:column;gap:9px;margin-top:16px}.cell{display:grid;grid-template-columns:44px minmax(0,1fr) auto;gap:12px;align-items:center;border:1px solid var(--line);border-radius:9px;padding:11px;background:white}.cell.required{border-color:var(--teal);box-shadow:inset 3px 0 var(--teal)}.value{font:700 24px/1.2 ui-monospace,SFMono-Regular,Consolas,monospace;text-align:center;border-radius:6px;padding:8px 0;color:white;background:#405c73}.cell.map .value{background:var(--teal)}.cell-title{font-weight:650;font-size:13px;overflow-wrap:anywhere}.cell-formula{font-size:12px;color:var(--muted);overflow-wrap:anywhere}.cell-actions{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}.cell-actions button{padding:6px 9px;font-size:12px}.tag{font-size:10px;font-weight:700;color:var(--teal);margin-left:6px}.result{font-size:17px;font-weight:650}.detail-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}.scroll{max-height:250px;overflow:auto;overflow-wrap:anywhere}ol.log{font:12px/1.65 ui-monospace,SFMono-Regular,Consolas,monospace;padding-left:24px;margin:8px 0}table{border-collapse:collapse;width:100%;font-size:13px}td,th{border-bottom:1px solid var(--line);text-align:left;padding:7px 8px;vertical-align:top}th{color:var(--muted);font-size:11px}.source-values{display:flex;flex-wrap:wrap;gap:7px;margin:10px 0}.source-value{padding:5px 8px;border:1px solid var(--line);border-radius:5px;background:white;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:12px}.hidden{display:none}.footer{max-width:1100px;margin-top:22px;font-size:12px;color:var(--muted)}@media(max-width:900px){.columns,.detail-grid{grid-template-columns:1fr}.cell{grid-template-columns:42px minmax(0,1fr)}.cell-actions{grid-column:2}.toolbar{align-items:flex-start}main{padding:24px 15px}h1{font-size:25px}}
"""


_SCRIPT = r"""
"use strict";
const data = JSON.parse(document.getElementById("certificate").textContent);
const m = data.model.n_source, d = data.model.dimension;
const variables = data.subject.variables;
const normal = data.model.normal_rows.map(BigInt);
const base = BigInt(data.model.base_state);
const views = data.views.map(v => ({...v, rows:v.rows.map(BigInt), inverse:v.inverse.map(BigInt), row_source:v.row_source.map(BigInt), unit_edits:v.unit_edits.map(BigInt)}));
const $ = id => document.getElementById(id);
const bit = (mask, index) => Number((mask >> BigInt(index)) & 1n);
const indices = (mask, width) => Array.from({length:width}, (_,i)=>i).filter(i=>bit(mask,i));
const parity = (mask, vector, width) => {let result=0;for(let i=0;i<width;i++)if(bit(mask,i))result ^= vector[i];return result;};
const expression = (mask, constant=0) => {const terms=indices(mask,m).map(i=>variables[i]);if(constant)terms.push("1");return terms.length?terms.join(" ⊕ "):"0";};
const labelList = values => values.length ? values.join(", ") : "none";
function element(tag, text, className){const e=document.createElement(tag);if(text!==undefined)e.textContent=String(text);if(className)e.className=className;return e;}
let active=0, y=[], known=new Map(), compiled=null, answer=null, phase="hidden", queryReads=0, queryXors=0;
let totalReads=0, totalWrites=0, totalCompileXors=0, totalCompileReads=0, compileCount=0, previewReads=0, checkReads=0, checkXors=0;
let editIncidences=0, editDeltaScans=0, messages=[];
const checks=[];
function log(message){messages.push(message);if(messages.length>150)messages.shift();renderLog();}
function renderLog(){const target=$("log");target.replaceChildren();messages.forEach(message=>target.append(element("li",message)));}
function metric(id,value){$(id).textContent=String(value);}
function current(){return views[active];}
function maskOf(vector){let result=0n;vector.forEach((value,i)=>{if(value)result |= 1n<<BigInt(i);});return result;}
function decodedSource(){const v=current();const z=v.inverse.map(row=>parity(row,y,d));return normal.map((row,i)=>bit(base,i)^parity(row,z,d));}
function clearReadTrial(){known=new Map();answer=null;queryReads=0;queryXors=0;$("source-check").classList.add("hidden");if(compiled&&compiled.required.length===0)answer=compiled.constant;}
function reset(){
  y=[...current().instance_bits];compiled=null;phase="hidden";totalReads=0;totalWrites=0;totalCompileXors=0;totalCompileReads=0;compileCount=0;previewReads=0;checkReads=0;checkXors=0;editIncidences=0;editDeltaScans=0;messages=[];clearReadTrial();
  $("edit-details").textContent="Choose a cell's Toggle button to derive and execute its source translation. No source values are revealed by this explanation.";
  $("compile-details").textContent="No route compiled. Select any affine observation of the original source coordinates.";
  $("question-expression").textContent="No observation compiled.";
  $("route").textContent="No cell route yet.";
  $("build-summary").textContent=`This trial resets to the original instance. Build charge: ${current().build.source_reads} source reads, ${current().build.display_writes} stored-bit writes, and ${current().build.xors} XORs. No other mutable view is maintained.`;
  log(`Built alternative “${current().title}” from the original instance; ${d} display writes are charged separately from edits.`);
  render();
}
function changedQuestion(){compiled=null;clearReadTrial();$("question-expression").textContent="Question changed; compile its route.";$("route").textContent="No current route.";$("compile-details").textContent="Route compilation reads source coefficients and fixed matrix metadata; it does not inspect the mutable displayed bits.";render();}
function compile(){
  if(phase!=="hidden")return;
  const selected=checks.map((c,i)=>c.checked?i:-1).filter(i=>i>=0);let q=0n,constant=$("constant").checked?1:0;
  const a=Array(d).fill(0), routeBits=Array(d).fill(0);let xors=0,metadata=0;
  for(const i of selected){q|=1n<<BigInt(i);constant^=bit(base,i);xors++;metadata++;for(let k=0;k<d;k++){a[k]^=bit(normal[i],k);xors++;metadata++;}}
  for(let k=0;k<d;k++)if(a[k])for(let j=0;j<d;j++){routeBits[j]^=bit(current().inverse[k],j);xors++;metadata++;}
  const required=routeBits.map((value,i)=>value?i:-1).filter(i=>i>=0);
  compiled={q,sourceConstant:$("constant").checked?1:0,constant,required,compileXors:xors,compileMetadata:metadata};
  compileCount++;totalCompileXors+=xors;totalCompileReads+=metadata;clearReadTrial();
  $("question-expression").textContent=expression(q,compiled.sourceConstant);
  $("route").textContent=`Reader: ${constant} ${required.length?"⊕ "+required.map(i=>`cell ${i+1}`).join(" ⊕ "):""}. Required inspections from a fresh hidden view: ${required.length}.`;
  $("compile-details").textContent=`Compilation: ${m} question coefficients scanned; ${metadata} fixed coefficient bits read; ${xors} scalar XORs; ${d} route flags scanned; ${required.length} addresses emitted. The address list is reusable while this view and observation are fixed.`;
  log(`Compiled ${expression(q,compiled.sourceConstant)}; emitted cells [${required.map(i=>i+1).join(", ")}]; no mutable bits read.`);
  render();
}
function evaluateKnown(){
  if(!compiled||answer!==null||compiled.required.some(i=>!known.has(i)))return;
  let value=compiled.required.length?known.get(compiled.required[0]):compiled.constant;
  for(const i of compiled.required.slice(1)){value^=known.get(i);queryXors++;}
  if(compiled.required.length&&compiled.constant){value^=1;queryXors++;}
  answer=value;
  log(`Reader returned ${answer} after ${queryReads} inspections in this read trial and ${queryXors} XORs.`);
}
function inspect(index){
  if(phase!=="hidden"||known.has(index))return;
  known.set(index,y[index]);queryReads++;totalReads++;
  log(`Inspect cell ${index+1}: ${y[index]}.`);evaluateKnown();render();
}
function runReader(){if(phase!=="hidden"||!compiled)return;for(const index of compiled.required)if(!known.has(index))inspect(index);evaluateKnown();render();}
function toggle(index){
  if(phase!=="hidden")return;
  const delta=current().unit_edits[index], affected=indices(delta,m);let tested=0;
  const equationFailures=[];
  (data.subject.equations||[]).forEach((equation,k)=>{let p=0;for(const i of equation.terms){p^=bit(delta,i);tested++;}if(p)equationFailures.push(k+1);});
  if(equationFailures.length){$("edit-details").textContent=`Blocked: the certified edit fails source equations ${equationFailures.join(", ")}.`;return;}
  const preserved=[],changed=[];
  (data.subject.maps||[]).forEach(mapping=>mapping.rows.forEach((row,k)=>{let p=0;for(const i of row){p^=bit(delta,i);tested++;}(p?changed:preserved).push(`${mapping.name}: ${mapping.outputs[k]}`);}));
  editIncidences+=tested;editDeltaScans+=m;y[index]^=1;totalWrites++;clearReadTrial();
  const details=$("edit-details");details.replaceChildren();
  details.append(element("p",`One stored-cell toggle changes source coordinates: ${labelList(affected.map(i=>variables[i]))}.`));
  details.append(element("p",`Preserved source equations: all ${(data.subject.equations||[]).length}. Preserved structural-map outputs: ${labelList(preserved)}.`));
  details.append(element("p",`Changed structural-map outputs: ${labelList(changed)}.`));
  details.append(element("p",`Edit charge: one toggle write and zero value inspections. Explanation work: ${m} delta flags scanned and ${tested} map/equation incidences checked. Earlier readings are cleared; the current observation route remains valid.`,"note"));
  log(`Toggle cell ${index+1}; source translation support [${affected.map(i=>variables[i]).join(", ")}]; all source equations preserved.`);render();
}
function preview(){if(phase!=="hidden")return;phase="preview";previewReads+=d;log(`Construction preview revealed all ${d} stored bits. Reset before measuring another hidden trial.`);render();}
function verify(){
  if(phase!=="hidden"||!compiled||answer===null)return;
  const source=decodedSource();checkReads+=d;let localXors=0;
  for(const row of current().inverse)localXors+=indices(row,d).length;
  for(const row of normal)localXors+=indices(row,d).length+1;
  let expected=compiled.sourceConstant;for(const i of indices(compiled.q,m)){expected^=source[i];localXors++;}
  checkXors+=localXors;phase="checked";
  const target=$("source-values");target.replaceChildren();source.forEach((value,i)=>target.append(element("span",`${variables[i]} = ${value}`,"source-value")));
  $("check-result").textContent=`${expected===answer?"PASS":"FAIL"}: source evaluation = ${expected}; reader returned ${answer}. Independent evaluation used ${d} display reads and ${localXors} XORs; these are verification costs, separate from the reader's ${queryReads} inspections.`;
  $("source-check").classList.remove("hidden");log(`Verified source answer ${expected}; revealed current source values. Reset to begin another hidden trial.`);render();
}
function renderCells(){
  const target=$("stored");target.replaceChildren();
  if(!d){target.append(element("p","Dimension zero: the source equations determine every source coordinate. No stored cells or nonzero source translations are needed.","note"));return;}
  const required=new Set(compiled?compiled.required:[]);
  current().labels.forEach((label,i)=>{
    const row=element("div",undefined,`cell ${current().roles[i]==="map"?"map":"coordinate"}${required.has(i)?" required":""}`);
    const visible=phase!=="hidden"||known.has(i);row.append(element("div",visible?y[i]:"?","value"));
    const description=element("div");const title=element("div",`${i+1}. ${label}`,"cell-title");if(required.has(i))title.append(element("span","IN ROUTE","tag"));description.append(title,element("div",expression(current().row_source[i],current().row_constants[i]),"cell-formula"));row.append(description);
    const actions=element("div",undefined,"cell-actions");const read=element("button",known.has(i)?"Inspected":"Inspect");read.type="button";read.disabled=phase!=="hidden"||known.has(i);read.addEventListener("click",()=>inspect(i));
    const edit=element("button","Toggle");edit.type="button";edit.disabled=phase!=="hidden";edit.addEventListener("click",()=>toggle(i));actions.append(read,edit);row.append(actions);target.append(row);
  });
}
function render(){
  renderCells();metric("reads",queryReads);metric("reader-xors",queryXors);metric("total-reads",totalReads);metric("writes",totalWrites);metric("compile-count",compileCount);metric("compile-xors",totalCompileXors);metric("compile-reads",totalCompileReads);metric("preview-reads",previewReads);metric("check-reads",checkReads);metric("check-xors",checkXors);
  $("edit-work").textContent=`Edit explanation totals: ${editDeltaScans} delta flags scanned; ${editIncidences} structural incidences checked.`;
  $("compile").disabled=phase!=="hidden";$("run").disabled=phase!=="hidden"||!compiled;$("verify").disabled=phase!=="hidden"||!compiled||answer===null;$("preview").disabled=phase!=="hidden";
  checks.forEach(c=>c.disabled=phase!=="hidden");$("constant").disabled=phase!=="hidden";
  const mode=$("mode");mode.className="status"+(phase!=="hidden"?" warning":"");
  mode.textContent=phase==="hidden"?"Hidden-value trial. Labels and incidence are public metadata; source values remain hidden. A new compile or edit starts a fresh read trial, while cumulative work remains counted.":phase==="preview"?"Preview mode: all stored values are visible. Reset to the original instance before measuring another hidden trial.":"Outcome checked: source and stored values are now visible. Reset to the original instance before measuring another hidden trial.";
  $("answer").textContent=answer===null?"Reader has not returned a value.":`Reader result: ${answer}`;
  $("read-progress").textContent=compiled?`${compiled.required.filter(i=>known.has(i)).length} of ${compiled.required.length} required cells inspected. Previously inspected values are retained for this read trial.`:"Compile an observation to identify its required cells. You may also inspect any cell directly.";
}
views.forEach((v,i)=>{const option=element("option",v.title);option.value=String(i);$("view").append(option);});
variables.forEach((label,i)=>{const wrapper=element("label",undefined,"term");const input=document.createElement("input");input.type="checkbox";input.value=String(i);input.addEventListener("change",changedQuestion);checks.push(input);wrapper.append(input,element("span",label));$("terms").append(wrapper);});
$("constant").addEventListener("change",changedQuestion);$("view").addEventListener("change",()=>{active=Number($("view").value);reset();});$("compile").addEventListener("click",compile);$("run").addEventListener("click",runReader);$("verify").addEventListener("click",verify);$("preview").addEventListener("click",preview);$("reset").addEventListener("click",reset);
reset();
"""


def _html(cert: dict[str, Any]) -> str:
    title = html.escape(str(cert["subject"]["name"]))
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} · affine-view trial</title><style>{_STYLE}</style></head>
<body><main>
<div class="eyebrow">Source activities from affine views</div><h1>{title}</h1>
<p class="lead">Choose an alternative depiction, form an observation in the original source coordinates, and inspect its evidence. Toggle a stored bit to execute the source translation derived from that view.</p>
<p class="note">This is an offline trial with an explicit bit-cell device. The counters describe that device and its fixed matrix algorithms; they make no claim about total human effort or browser execution time. Only the active mutable view is maintained. Switching views resets the source to its original instance and charges a new build.</p>
<section class="card"><div class="toolbar"><div class="choice"><label for="view">ALTERNATIVE VIEW</label><select id="view"></select></div><div class="buttons"><button id="preview" type="button">Show construction preview</button><button id="reset" type="button">Reset hidden trial</button></div></div><p id="build-summary" class="note"></p><div id="mode" class="status" role="status"></div></section>
<div class="columns"><section class="card"><h2>1. Express a source observation</h2><p class="note">Select any subset of source coordinates. Their XOR, optionally plus 1, is the question. No question list is supplied.</p><div id="terms" class="question-terms"></div><label class="term"><input id="constant" type="checkbox"><span>Add constant 1</span></label><div class="buttons" style="margin-top:14px"><button id="compile" class="primary" type="button">Compile route</button></div><h3>Original source expression</h3><div id="question-expression" class="expression"></div><h3>Compiled reader</h3><p id="route"></p><p id="compile-details" class="note"></p><div class="buttons"><button id="run" class="primary" type="button">Run reader</button><button id="verify" type="button">Check outcome and reveal source</button></div><div class="metrics"><div class="metric"><strong id="reads">0</strong><span>current-trial inspections R</span></div><div class="metric"><strong id="reader-xors">0</strong><span>current-trial reader XORs</span></div></div><p id="answer" class="result" aria-live="polite"></p><p id="read-progress" class="note"></p></section>
<section class="card"><h2>2. Inspect or manipulate stored cells</h2><p class="note">A teal outline marks a compiled query's route. Inspect reveals one stored bit and costs one read. Toggle changes a bit without reading its old value and costs one write. All other cell values stay hidden.</p><div id="stored" class="stored"></div></section></div>
<section class="card"><h2>Derived source edit</h2><div id="edit-details" class="scroll"></div><p id="edit-work" class="note"></p></section>
<section id="source-check" class="card hidden"><h2>Independent source check</h2><p id="check-result"></p><div id="source-values" class="source-values"></div><p class="note">Revealing the source ends the hidden-value trial. A reset restores the original instance and hides all values.</p></section>
<section class="card"><h2>Work since the last rebuild</h2><div class="metrics"><div class="metric"><strong id="total-reads">0</strong><span>reader inspections</span></div><div class="metric"><strong id="writes">0</strong><span>edit toggle writes</span></div><div class="metric"><strong id="compile-count">0</strong><span>observations compiled</span></div><div class="metric"><strong id="compile-reads">0</strong><span>compilation metadata bits read</span></div><div class="metric"><strong id="compile-xors">0</strong><span>compilation scalar XORs</span></div></div><div class="metrics"><div class="metric"><strong id="preview-reads">0</strong><span>preview bit revelations</span></div><div class="metric"><strong id="check-reads">0</strong><span>verification display reads</span></div><div class="metric"><strong id="check-xors">0</strong><span>verification XORs</span></div></div><p class="note">Build costs appear above. Compilation scans and emitted addresses are reported with each route. Edit explanations scan fixed incidence data separately. Reset or switching starts a new accounting interval; it does not assert that earlier work was free.</p></section>
<section class="card"><h2>Procedure transcript</h2><div class="scroll"><ol id="log" class="log"></ol></div></section>
<p class="footer">The source is an affine model over F₂. A compiled observation is correct on every legal state of that model. Cell toggles are the basis-dual translations printed by the certificate. These guarantees cover the declared affine language and device. They do not assert an optimal drawing for every possible activity. Source values stored in the offline file are the input to the trial; hiding them is an inspection protocol, not an access-control mechanism.</p>
</main><script type="application/json" id="certificate">{_browser_payload(cert)}</script><script>{_SCRIPT}</script></body></html>
"""


def render_certificate(cert: dict[str, Any], out_dir: Path) -> list[str]:
    """Write one SVG per alternative and one self-contained HTML trial.

    Raise ``ValueError`` if a displayed source expression, inverse, preview bit,
    or one-cell edit disagrees with the certificate's affine parameterization.
    Every generated path is returned as an absolute string.
    """
    validate_display(cert)
    destination = Path(out_dir).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    paths = []
    used = set()
    for index, view in enumerate(cert["views"]):
        suffix = _slug(str(view["id"]))
        filename = f"{suffix}.svg"
        if filename in used:
            filename = f"{suffix}-{index + 1}.svg"
        used.add(filename)
        path = destination / filename
        path.write_text(_svg(cert, view), encoding="utf-8")
        paths.append(str(path))
    trial = destination / "trial.html"
    trial.write_text(_html(cert), encoding="utf-8")
    paths.append(str(trial))
    return paths


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    result = render_certificate(json.loads(args.certificate.read_text(encoding="utf-8")), args.output_directory)
    print(json.dumps(result, indent=2))
