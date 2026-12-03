#!/usr/bin/env python3
"""Build a self-contained replay from trusted compiler/checker output."""
import argparse
import json
from pathlib import Path

import sympy as sp

from expressions import read_expression
from render import formula, source_roots


def approx(z):
    a,b = z.evalf(17).as_real_imag()
    return [float(a), float(b)]


def make_data(catalog, checked):
    n = catalog['degree']
    x = sp.Symbol('X')
    model = {'polynomial':checked['polynomial'], 'coefficients':[], 'charts':[]}
    for r,i in catalog['coefficients']:
        model['coefficients'].append(approx(sp.Rational(r)+sp.I*sp.Rational(i)))
    for chart,checks in zip(catalog['charts'],checked['charts'],strict=True):
        if chart['tree'] != checks['tree']:
            raise ValueError('Chart/check tree mismatch')
        view = {'formula':formula(chart['tree']), 'roots':sorted(source_roots(chart['tree'])), 'branches':[]}
        for lift,branch in zip(chart['branches'],checks['branches'],strict=True):
            if lift['z'] != branch['z']:
                raise ValueError('Chart/check lift mismatch')
            paths = []
            for i,path in enumerate(branch['paths']):
                if path['slot'] != i:
                    raise ValueError('Expected paths in scalar slot order')
                direction = sp.Poly(read_expression(path['source_direction']),x)
                exact_step = sp.Rational(path['dyadic_step'])
                paths.append({**path, 'step':float(exact_step),
                              'direction':[approx(direction.nth(j)) for j in range(n)]})
            if len(paths) != n:
                raise ValueError('Missing certified path')
            view['branches'].append({'values':lift['approx_witness'], 'exact':branch['exact_witness'],
                                     'z':lift['z'], 'paths':paths})
        model['charts'].append(view)
    return model


PAGE = r'''<!doctype html>
<html lang="en"><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Polynomial gesture replay</title>
<style>
:root{font:16px/1.5 system-ui,sans-serif;color:#152f32;background:#f5f7f4;color-scheme:light}
*{box-sizing:border-box}body{margin:0}main{max-width:920px;margin:auto;padding:32px clamp(16px,4vw,46px) 48px}
h1{font-size:clamp(1.8rem,4vw,2.6rem);letter-spacing:-.045em;margin:0}h2{font-size:1.12rem;margin:0 0 .85rem}
p{margin:.5em 0 1em}section{background:white;border:1px solid #c6d2cb;border-radius:8px;padding:18px 22px;margin:16px 0}
label{display:block;font-weight:600}select,input,button{font:inherit}select,button,input[type=number]{border:1px solid #788a86;border-radius:4px;background:white;padding:.4em .6em;color:inherit}
button{cursor:pointer}button[type=submit]{background:#175854;color:white}code,output,dd{font: .9rem/1.55 ui-monospace,monospace;overflow-wrap:anywhere}
.controls,form,.ends{display:flex;gap:14px;align-items:end;flex-wrap:wrap}.controls label{flex:1}select{display:block;width:100%}.ends{justify-content:space-between;align-items:start}.ends code{max-width:48%}
input[type=range]{width:100%;accent-color:#126565;cursor:ew-resize;height:44px;touch-action:pan-y}
.track{padding:12px 14px;background:#e9f3ee;margin:12px 0;border-radius:5px}
dl{display:grid;grid-template-columns:minmax(9em,13em) minmax(0,1fr);gap:8px 14px;margin:0}dd{margin:0}
dd,dt{min-width:0}dt{color:#374e4a}details{margin-top:16px}summary{cursor:pointer;font-weight:600}
:focus-visible{outline:3px solid #b55b22;outline-offset:3px}#err{color:#81230f}
@media(max-width:540px){dl{grid-template-columns:1fr;gap:0}dd{margin:0 0 .7em}.controls label{min-width:110px}section{padding:14px}.ends{font-size:.8em}}
</style>
<main><h1>Polynomial gesture replay</h1>
<p>This replay offers one certified segment per slot for every regular lift in this trial. Exact certificates establish legality along each segment. Decimal values approximate the marks and coefficients. Selecting a chart, lift or slot returns to the original polynomial.</p>
<section><h2>Choose a scalar</h2>
<div class="controls"><label>Chart<select id="chart"></select></label><label>Lift<select id="lift"></select></label><label>Slot<select id="slot"></select></label><button id="reset" type="button">Reset</button></div>
<dl style="margin-top:16px"><dt>Source at capture</dt><dd id="source"></dd><dt>Chart expression</dt><dd id="formula"></dd><dt>Captured scalars</dt><dd id="frozen"></dd></dl></section>
<section><h2 id="mark"></h2><p>Drag the mark along its real displacement. The imaginary part and all other scalars stay fixed. Arrow keys move one tick.</p>
<div class="track"><label for="drag" id="markvalue"></label><input type="range" id="drag" min="0" max="1000" step="1" value="0"><div class="ends"><code id="left"></code><code id="right"></code></div></div>
<form id="form"><label>Command tick <input id="cmd" type="number" step="1" min="0" max="1000" required></label><span>/ 1000</span><button type="submit">Apply</button></form>
<p id="err" role="status"></p>
<dl><dt>Path parameter</dt><dd id="parameter"></dd><dt>Selected scalar, exact</dt><dd id="selection"></dd><dt>Source polynomial, exact</dt><dd id="current"></dd><dt>Coefficients, approximate</dt><dd id="coeffs"></dd></dl></section>
<section><h2>Preservation certificates</h2><dl><dt>Source direction D(X)</dt><dd id="direction"></dd>
<dt>Greatest fixed factor G(X)</dt><dd id="factor"></dd><dt>Retained roots</dt><dd id="retained"></dd></dl>
<details><summary>Whole-segment regularity</summary><p>The checker verified that both expressions below stay nonzero for every real u from 0 to 1.</p>
<dl><dt>Discriminant</dt><dd id="disc"></dd><dt>Chart Jacobian determinant</dt><dd id="jac"></dd></dl></details></section></main>
<script type="application/json" id="data">__DATA__</script>
<script>
"use strict";
const el = id => document.getElementById(id);
const model = JSON.parse(el("data").textContent);
function options(id, names) {
  el(id).replaceChildren(...names.map((label,i)=>new Option(label,i)));
}
function put(id, value) { el(id).textContent=value; }
function number(x) { return Number(x.toPrecision(9)).toString(); }
function complex(z) {
  if (!z[1]) return number(z[0]);
  return number(z[0])+(z[1]<0?" − ":" + ")+number(Math.abs(z[1]))+"i";
}
function active() {
  const c=model.charts[+el("chart").value], b=c.branches[+el("lift").value], i=+el("slot").value;
  return {c,b,i,p:b.paths[i],root:c.roots.includes(i)};
}
function setTick(j) {
  if (!Number.isInteger(j)||j<0||j>1000) return;
  const {b,i,p,root}=active(), increment=j*p.step/1000, s=root?-1:1;
  el("drag").value=String(j); el("cmd").value=String(j);
  put("err",""); put("parameter",j+"/1000");
  put("selection","t"+i+" = ("+b.exact[i]+") + ("+j+"/1000) × ("+p.dyadic_step+")");
  put("current","("+model.polynomial+") + ("+j+"/1000) × ("+p.dyadic_step+") × ("+p.source_direction+")");
  put("coeffs",model.coefficients.map(([a,b],k)=>{
    const d=p.direction[k];return "a"+k+" ≈ "+complex([a+increment*d[0],b+increment*d[1]]);
  }).join("   ·   ")+"   ·   leading coefficient = 1");
  const [a,bim]=b.values[i], v=complex([s*(a+increment),s*bim]);
  put("markvalue",(root?"Source root":"Scalar")+" ≈ "+v);
  el("drag").setAttribute("aria-valuetext","tick "+j+" of 1000, "+(root?"source root":"scalar")+" approximately "+v);
}
function selectSlot() {
  const {c,b,i,p,root}=active();
  put("formula",c.formula); put("frozen",b.exact.map((v,k)=>"t"+k+" = "+v).join("   ·   "));
  put("mark",root?"Source root r = −t"+i:"Scalar t"+i);
  el("drag").dir=root?"rtl":"ltr";
  const s=root?-1:1, [r,im]=b.values[i];
  const start="Start ≈ "+complex([s*r,s*im]), end="End ≈ "+complex([s*(r+p.step),s*im]);
  put("left",root?end:start); put("right",root?start:end);
  put("direction",p.source_direction);put("factor",p.fixed_factor);
  put("retained",String(p.fixed_root_count));put("disc",p.discriminant);put("jac",p.jacobian_on_path);
  setTick(0);
}
function selectLift() {
  const c=model.charts[+el("chart").value], b=c.branches[+el("lift").value];
  options("slot",b.values.map((v,i)=>"t"+i+(c.roots.includes(i)?" · root":" · scalar")));
  selectSlot();
}
function selectChart(){
  const c=model.charts[+el("chart").value];
  options("lift",c.branches.map((b,i)=>(i+1)+" / "+c.branches.length));
  selectLift();
}
options("chart",model.charts.map((c,i)=>(i+1)+" / "+model.charts.length));
put("source",model.polynomial);
el("chart").addEventListener("change",selectChart);
el("lift").addEventListener("change",selectLift);
el("slot").addEventListener("change",selectSlot);
el("reset").addEventListener("click",()=>setTick(0));
el("drag").addEventListener("input",()=>setTick(el("drag").valueAsNumber));
el("form").addEventListener("submit",e=>{
  e.preventDefault();const j=el("cmd").valueAsNumber;
  if(el("cmd").checkValidity()) setTick(j);else put("err","Enter a whole tick from 0 to 1000.");
});
selectChart();
</script></html>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('charts', type=Path)
    parser.add_argument('checks', type=Path)
    parser.add_argument('-o','--output', type=Path, default=Path('gesture-demo.html'))
    args = parser.parse_args()
    data = make_data(json.loads(args.charts.read_text()), json.loads(args.checks.read_text()))
    encoded = json.dumps(data, ensure_ascii=True, allow_nan=False, separators=(',',':')).replace('<',r'\u003c')
    args.output.write_text(PAGE.replace('__DATA__',encoded))


if __name__ == '__main__':
    main()
