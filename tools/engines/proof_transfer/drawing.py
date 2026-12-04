"""Generate an interactive exchange diagram from the actual input and discovered roles."""
from __future__ import annotations

import json
from fractions import Fraction
from html import escape
from pathlib import Path

import exchange


def h(value):
    return escape(str(value), quote=True)


def atom(record):
    return record["relation"] + "(" + ", ".join(record["args"]) + ")"


def expression(coefficients, names):
    terms = []
    for coefficient, name in zip(coefficients, names):
        a = Fraction(coefficient)
        if not a:
            continue
        magnitude = "" if abs(a) == 1 else str(abs(a)) + "·"
        term = magnitude + name
        terms.append((a < 0, term))
    if not terms:
        return "0"
    return ("−" if terms[0][0] else "") + terms[0][1] + "".join(
        (" − " if negative else " + ") + term for negative, term in terms[1:])


def diagram(name, cert, values):
    k = len(cert["blocks"])
    gates = cert.get("residual_gates", [])
    height = max(320, 130 + 112 * k, 150 + 100 * len(gates))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 {height}" role="img" aria-label="{h(name)} discovered proof">',
           '<rect width="1120" height="100%" fill="#f8fafb"/>',
           '<g font-family="sans-serif" font-size="16" fill="#152d3d">',
           f'<text x="24" y="30" font-weight="700" font-size="22">{h(name)} — proof roles discovered from native laws</text>',
           '<text x="24" y="56">h=0 chooses u; h=1 chooses v. Equality concerns switch bits, not native truth values.</text>']
    for j, gate in enumerate(gates):
        gy = 115 + j * 102
        for i, coefficient in enumerate(gate["coefficients"]):
            if not Fraction(coefficient):
                continue
            y = 117 + i * 112
            out.append(f'<path d="M 430 {y} C 510 {y},550 {gy},630 {gy}" fill="none" stroke="#9f7b3e" stroke-width="2"/>')
            out.append(f'<text x="457" y="{y-5}" font-size="12">{h(coefficient)}</text>')
    for i, group in enumerate(cert["blocks"]):
        y = 78 + i * 112
        color = "#d5ecd9" if values[i] else "#e5edf4"
        edge_marks = [e["mark"] for e in cert["equalities"] if e["left"] in group]
        marks = ", ".join(edge_marks)
        if len(marks) > 48:
            marks = marks[:45] + "…"
        out += [f'<a href="#{name}-B{i+1}"><rect id="{name}-rect-{i}" x="24" y="{y}" width="406" height="88" rx="9" fill="{color}" stroke="#3e657c"/>',
                f'<text x="38" y="{y+23}" font-weight="700">[B{i+1}] {len(group)} native fact(s)</text>',
                f'<text id="{name}-value-{i}" x="38" y="{y+46}">h = {values[i]}</text>',
                f'<text x="38" y="{y+69}" font-size="12">{h(marks or "Singleton; no equality premise needed.")}</text></a>']
        if gates and all(not Fraction(g["coefficients"][i]) for g in gates):
            out += [f'<path d="M430 {y+42} H630" stroke="#398553" stroke-width="2"/>',
                    f'<text x="650" y="{y+47}" fill="#276f42">Zero column: this group can flip freely.</text>']
    if gates:
        for j, gate in enumerate(gates):
            y = 78 + j * 102
            expr = expression(gate["coefficients"], cert["block_marks"])
            out += [f'<a href="#{name}-{gate["mark"]}"><rect x="630" y="{y}" width="465" height="82" rx="9" fill="#fff0d5" stroke="#a27832"/>',
                    f'<text x="645" y="{y+23}" font-weight="700">[{gate["mark"]}] {h(expr)} = 0</text>',
                    f'<text id="{name}-gate-{j}" x="645" y="{y+48}" font-size="14">Check this balance after propagating P2.</text>',
                    f'<text x="645" y="{y+69}" font-size="12">Click for original-law combination.</text></a>']
    elif cert["independent"]:
        out += ['<rect x="630" y="78" width="465" height="140" rx="9" fill="#dbefdf" stroke="#398553"/>',
                '<text x="647" y="109" font-weight="700">[Z] Every residual constraint is tautological.</text>',
                '<text x="647" y="143">P4: select any whole B groups.</text>',
                '<text x="647" y="178">P5: decode x=u+(v−u)h.</text>']
    else:
        out += ['<text x="645" y="110">Use the exact accepted-tuple relation below.</text>']
    out.append('</g></svg>')
    return "\n".join(out)


def native_legend(name, spec, cert):
    records = {r["id"]: r for r in spec["facts"]}
    out = []
    for i, group in enumerate(cert["blocks"]):
        out += [f'<details id="{name}-B{i+1}"><summary>[B{i+1}] complete native legend and equality paths</summary>',
                '<table><thead><tr><th>Fact ID</th><th>Native atom</th><th>u</th><th>v</th></tr></thead><tbody>']
        for f in group:
            out.append(f'<tr><td><code>{h(f)}</code></td><td><code>{h(atom(records[f]))}</code></td><td>{spec["u"][f]}</td><td>{spec["v"][f]}</td></tr>')
        out += ['</tbody></table>']
        for edge in cert["equalities"]:
            if edge["left"] in group:
                out.append(f'<p><a href="#{name}-{edge["mark"]}">[{edge["mark"]}]</a> h({h(edge["left"])}) = h({h(edge["right"])})</p>')
        out.append('</details>')
    return "\n".join(out)


def proof_legend(name, spec, cert):
    laws, disputed, matrix, row_names = exchange.restricted(spec)
    native = {law["id"]: law["formula"] for law in laws}
    out = []
    for claim in cert["equalities"] + cert.get("residual_gates", []):
        mark = claim["mark"]
        title = (f'h({claim["left"]}) = h({claim["right"]})' if "left" in claim
                 else expression(claim["coefficients"], cert["block_marks"]) + " = 0")
        out += [f'<details id="{name}-{mark}"><summary>[{mark}] {h(title)}</summary>']
        if "lambda" in claim:
            out.append('<p>The following weighted sum of original restricted laws proves this mark.</p>')
            out.append('<table><thead><tr><th>Weight</th><th>Native law</th><th>Restricted equation</th></tr></thead><tbody>')
            for weight, row, row_name in zip(claim["lambda"], matrix, row_names):
                if not Fraction(weight):
                    continue
                out.append(f'<tr><td>{h(weight)}</td><td>{h(row_name)}</td><td>{h(expression(row, ["h("+f+")" for f in disputed]))} = 0</td></tr>')
            out.append('</tbody></table>')
            out.append('<p>Exact rational arithmetic checks the claimed coefficient vector. Native law syntax is available below.</p>')
        else:
            out.append('<p>Every assignment in the complete legal-switch table has the indicated equality; the checker independently enumerates the native laws.</p>')
        out.append('</details>')
    if cert["mode"] == "exact":
        out += ['<details><summary>Complete accepted quotient tuples: alternatives</summary>',
                '<pre>' + h(json.dumps(cert["quotient_relation"])) + '</pre></details>']
    if matrix is not None:
        out += ['<details><summary>P3: original restricted rows before and after equality substitution</summary>',
                '<p>The same native row may reference both a freely switchable group and coupled groups. Its individual positive and negative terms remain visible here before cancellation.</p>',
                '<table><thead><tr><th>Native law</th><th>Before substitution</th><th>After substitution</th></tr></thead><tbody>']
        position = {f: i for i, f in enumerate(disputed)}
        for row, row_name in zip(matrix, row_names):
            quotient_row = [sum(row[position[f]] for f in group) for group in cert["blocks"]]
            out.append('<tr><td>' + h(row_name) + '</td><td>' + h(expression(row, ['h('+f+')' for f in disputed])) + ' = 0</td><td>' + h(expression(quotient_row, cert["block_marks"])) + ' = 0</td></tr>')
        out.append('</tbody></table></details>')
    out += ['<details><summary>Native laws, endpoint bindings, and proof certificate</summary>',
            '<h4>Native laws</h4><pre>' + h(json.dumps(laws, indent=2)) + '</pre>',
            '<h4>Certificate</h4><pre>' + h(json.dumps(cert, indent=2)) + '</pre></details>']
    return "\n".join(out)


STYLE = """
:root{color-scheme:light;font-family:system-ui,sans-serif;color:#172f3e;background:#f6f8fb}
body{max-width:1220px;margin:28px auto;padding:0 22px;line-height:1.5}h1{font-size:30px;line-height:1.2}h2{margin-top:36px}
nav{display:flex;gap:20px;flex-wrap:wrap;padding:14px 0;border-bottom:1px solid #cbd6de}a{color:#075580}
section{background:white;border:1px solid #d9e0e6;border-radius:12px;margin-top:24px;padding:22px}
svg{width:100%;height:auto}details{border:1px solid #d7e1e8;padding:12px;margin:10px 0;border-radius:6px}summary{cursor:pointer;font-weight:600}
table{border-collapse:collapse;width:100%;font-size:14px;margin:12px 0}td,th{padding:8px;border-bottom:1px solid #dfe5e9;text-align:left}
code,pre{font-family:ui-monospace,monospace;font-size:13px}pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:500px;overflow:auto;background:#f1f5f8;padding:14px}
.controls{display:flex;gap:20px;flex-wrap:wrap;padding:12px;background:#eef4f7}.status{padding:14px;margin-top:10px;border-radius:6px}
.good{background:#e0f1e4}.bad{background:#ffe7dc}.meta{color:#526976;font-size:14px}.boundary{border-left:5px solid #a6782f;padding:12px 18px;background:#fff4dc}
"""


SCRIPT = r"""
const data=JSON.parse(document.getElementById('data').textContent);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const gcd=(a,b)=>{a=a<0n?-a:a; b=b<0n?-b:b;while(b){[a,b]=[b,a%b]}return a};
const frac=s=>{let p=String(s).split('/');return [BigInt(p[0]),BigInt(p[1]||'1')]};
const add=(a,b)=>{let n=a[0]*b[1]+b[0]*a[1],d=a[1]*b[1],g=gcd(n,d);return[n/g,d/g]};
const show=a=>a[1]===1n?String(a[0]):a[0]+'/'+a[1];
function arith(e,v){if(typeof e==='string')return BigInt(e);if('fact'in e)return BigInt(v[e.fact]);if('indicator'in e)return formula(e.indicator,v)?1n:0n;if('add'in e)return e.add.reduce((a,x)=>a+arith(x,v),0n);if('mul'in e)return BigInt(e.mul[0])*arith(e.mul[1],v);throw Error('Unsupported arithmetic');}
function formula(e,v){if(typeof e==='boolean')return e;if('eq'in e)return arith(e.eq[0],v)===arith(e.eq[1],v);if('le'in e)return arith(e.le[0],v)<=arith(e.le[1],v);if('same'in e)return JSON.stringify(e.same[0])===JSON.stringify(e.same[1]);if('not'in e)return !formula(e.not,v);if('and'in e)return e.and.every(x=>formula(x,v));if('or'in e)return e.or.some(x=>formula(x,v));throw Error('Unsupported formula');}
function render(name){let d=data[name], c=d.cert,s=d.spec,q=c.blocks.map((_,i)=>Number(document.getElementById(name+'-choice-'+i).checked));let native=Object.assign(Object.create(null),s.u);c.blocks.forEach((g,i)=>g.forEach(f=>native[f]=s.u[f]+(s.v[f]-s.u[f])*q[i]));
c.blocks.forEach((g,i)=>{document.getElementById(name+'-rect-'+i).setAttribute('fill',q[i]?'#d5ecd9':'#e5edf4');document.getElementById(name+'-value-'+i).textContent='h = '+q[i];});
(c.residual_gates||[]).forEach((g,j)=>{let sum=g.coefficients.reduce((a,x,i)=>add(a,q[i]?frac(x):[0n,1n]),[0n,1n]);document.getElementById(name+'-gate-'+j).textContent='Current selection: '+show(sum)+' = 0'+(sum[0]===0n?' ✓':' — false');});
let bad=d.laws.filter(l=>!formula(l.formula,native));let status=document.getElementById(name+'-status');status.className='status '+(bad.length?'bad':'good');status.textContent=bad.length?'This complete selection fails native law(s): '+bad.map(l=>l.id).join(', '):'This complete selection satisfies every native law. P5 reads back the actual selected tuples below.';
let out=Object.create(null);for(let rel of Object.keys(s.relations)){let rows=s.facts.filter(f=>f.relation===rel&&native[f.id]===1).map(f=>f.args);out[rel]=s.relations[rel].function?rows.map(a=>({input:a.slice(0,-1),output:a[a.length-1]})):rows;}document.getElementById(name+'-readback').textContent=JSON.stringify(out,null,2);
}
Object.keys(data).forEach(name=>{data[name].cert.blocks.forEach((_,i)=>document.getElementById(name+'-choice-'+i).addEventListener('change',()=>render(name)));render(name)});
document.querySelectorAll('a[href^="#"]').forEach(a=>a.addEventListener('click',()=>{let t=document.getElementById(a.getAttribute('href').slice(1));if(t&&t.tagName==='DETAILS')t.open=true;}));
"""


def integer_strings(value):
    """Preserve exact integer literals through the HTML JSON/BigInt boundary."""
    if type(value) is int:
        return str(value)
    if isinstance(value, dict):
        return {key: integer_strings(item) for key, item in value.items()}
    if isinstance(value, list):
        return [integer_strings(item) for item in value]
    return value


def write_diagram(spec, cert, output, binding=None):
    """Render one checked native problem, including the facts each mark binds."""
    name = "exchanges"
    values = [0] * len(cert["blocks"])
    laws = exchange.native_laws(spec)
    # Only the browser's formula interpreter needs exact source coefficients.
    payload = {name: {"spec": {key: spec[key] for key in ("facts", "u", "v", "relations")},
                      "cert": {key: cert[key] for key in ("blocks", "disputed", "residual_gates")
                               if key in cert}, "laws": integer_strings(laws)}}
    controls = "".join(
        f'<label><input id="{name}-choice-{i}" type="checkbox"> Select B{i + 1}</label>'
        for i in range(len(values)))
    binding_panel = ""
    if binding:
        status = binding["bindings"]["P4"]["status"]
        binding_panel = (f'<details open><summary>Transferred instruction</summary>'
                         f'<p>Free switching of every group: {h(status)}.</p>'
                         '<p>Each selected group must satisfy the remaining source constraints.</p>'
                         f'<pre>{h(json.dumps(binding["bindings"]["P4"], indent=2))}</pre></details>')
    data = json.dumps(payload, separators=(",", ":")).replace("<", "\\u003c")
    title = h(spec.get("name", "Exchange choices"))
    markup = (f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" '
              f'content="width=device-width,initial-scale=1"><title>{title}</title><style>{STYLE}</style>'
              f'<body><h1>{title}</h1><p>Start with the first object. Select a group to take its facts '
              'from the second object. Inspect a group to see which facts must change together.</p>'
              f'{binding_panel}{diagram(name, cert, values)}<div class="controls">{controls}</div>'
              f'<p id="{name}-status" class="status" aria-live="polite"></p>'
              f'<details open><summary>Result in source terms</summary><pre id="{name}-readback"></pre></details>'
              f'<h2>Native parts in each group</h2>{native_legend(name, spec, cert)}'
              f'<h2>Proof behind each mark</h2>{proof_legend(name, spec, cert)}'
              f'<script type="application/json" id="data">{data}</script><script>{SCRIPT}</script></body></html>')
    Path(output).write_text(markup, encoding="utf-8")
