#!/usr/bin/env python3
"""Build a self-contained offline reader from checked native discrete packets.

The discrete panel uses every discrete *.certificate.json in --generated.
The continuous panel evaluates two explicit smooth sphere controls.  Build-time
Python checks prove the formulas and integer certificates; browser geometry is
floating point and is not used as existence evidence.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import sympy as S

import affine
import discrete
from draw_common import exact_checks


def native_packets(generated):
    packets = []
    references = []
    for path in sorted(generated.glob("*.certificate.json")):
        packet = json.loads(path.read_text())
        if packet.get("family") != "discrete":
            continue
        stem = path.name.removesuffix(".certificate.json")
        source = json.loads(path.with_name(stem+".source.json").read_text())
        compiled, certificate = packet["compiled"], packet["linear_certificate"]
        discrete.check_decision(source, compiled, certificate)
        affine.check_integer(compiled["matrix"], compiled["rhs"], certificate, compiled["nvars"])
        plural = discrete.minimum_invariant_plural_sets(source, compiled)
        # Native data and checked evidence remain separate JSON entries.
        row = {"source": source, "compiled": compiled, "certificate": certificate,
               "plural": plural, "packet": packet,
               "files": {"source": stem+".source.json", "certificate": path.name}}
        if certificate["verdict"] == "YES":
            row["solution_tuple"] = discrete.decode_solution(source, compiled, certificate["solution"])
        packets.append(row)
        queries = []
        for wi, witness in enumerate(compiled["witnesses"]):
            original = discrete.native_tuple(source, compiled, witness)
            fixed_all = all(c["witness_images"][wi] == wi for c in compiled["comparisons"])
            for ci, comparison in enumerate(compiled["comparisons"]):
                transformed_index = comparison["witness_images"][wi]
                transformed = discrete.native_tuple(source, compiled, compiled["witnesses"][transformed_index])
                queries.append({"witness": wi, "comparison": ci, "original": original,
                    "transformed": transformed, "same": wi == transformed_index, "fixed_all": fixed_all,
                    "native_map": discrete.native_comparison(source, compiled, ci)})
        cardinalities = []
        sizes = [len(orbit["indices"]) for orbit in plural["all_orbits"]]
        for m in range(1, 13):
            possible = [True]+[False]*m
            for k in range(1, m+1):
                possible[k] = any(k >= size and possible[k-size] for size in sizes)
            order = certificate["obstruction_order"]
            cardinalities.append({"m": m, "necessary": order != "infinite" and m % order == 0,
                                  "exists": possible[m]})
        references.append({"name": source["name"], "queries": queries, "cardinalities": cardinalities})
    if not packets:
        raise ValueError("No generated discrete source/certificate pairs were found")
    return packets, references


def sphere_controls():
    checks = exact_checks()
    a0 = checks["displayed_sphere_system"]
    matrix = [[1], [-1]]
    zero_rhs = [0, 0]
    a2_certificate = affine.solve_integer(matrix, zero_rhs)
    affine.check_integer(matrix, zero_rhs, a2_certificate)
    controls = {
        "0": {"native": "x in S^2; x dot v = 0; norm(v) = 1; v must be continuous",
              "matrix": a0["matrix"], "rhs": a0["rhs"], "cochain": a0["cochain"],
              "certificate": a0["certificate"],
              "derivation": "Reflection frames give F_N^T F_S = Rot(2 theta + pi). The equator arrow f_N has oriented hemisphere degrees (0,2). A correction changes them by (t,-t).",
              "promise": "The absolute sphere admits no continuous singleton or continuous unordered m-multiset for any fixed positive m. No boundary prescription is being discussed."},
        "2": {"native": "x in S^2; (x+2e3) dot v = 0; norm(v) = 1; v must be continuous",
              "matrix": matrix, "rhs": zero_rhs, "cochain": [0, 0], "certificate": a2_certificate,
              "derivation": "n=x+2e3 has n3>=1. The projected e1 has squared norm (n2^2+n3^2)/(n dot n)>0. Its normalization extends over both hemisphere disks, deriving face degrees (0,0).",
              "promise": "The normalized projection of e1 is one continuous global arrow. Both disks use this same formula."},
        "proof": {"exact_checks": checks["exact_check_count"],
                  "frame_transition": checks["sphere_transition"],
                  "puncture_coordinates": checks["puncture_inset"],
                  "projection_reasoning": checks["projection_reasoning"]}}
    points = [S.Matrix([S.Rational(3, 5), 0, S.Rational(4, 5)]),
              S.Matrix([S.Rational(1, 3), S.Rational(2, 3), S.Rational(2, 3)]),
              S.Matrix([1, 1, 1])/S.sqrt(3), S.Matrix([1, 0, 0]),
              S.Matrix([0, 0, 1]), S.Matrix([0, 0, -1])]
    e1, e2, e3 = S.eye(3).columnspace()
    refs = []
    def frame(n, pole):
        u = n/S.sqrt(n.dot(n))
        if S.simplify(1+pole.dot(u)) == 0:
            return None
        h = pole+u
        reflection = S.eye(3)-h*h.T/(1+pole.dot(u))
        return reflection*S.Matrix.hstack(e1, e2 if pole == e3 else -e2)
    def numerical(v):
        return [float(S.N(x, 35)) for x in v]
    for pi, point in enumerate(points):
        for shift in (0, 2):
            normal = point+shift*e3
            north, south = frame(normal, e3), frame(normal, -e3)
            record = {"point": numerical(point), "shift": shift,
                      "north": None if north is None else numerical(north[:, 0]),
                      "south": None if south is None else numerical(south[:, 0]),
                      "transition": None if north is None or south is None else
                          [[float(S.N((north.T*south)[i, j], 35)) for j in range(2)] for i in range(2)]}
            if shift == 2:
                v = e1-normal*normal[0]/normal.dot(normal)
                v /= S.sqrt(v.dot(v))
                record["projection"] = numerical(v)
            refs.append(record)
    return controls, refs


HTML = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Q149 · One compatibility calculation</title>
<style>
:root{--ink:#172438;--muted:#617185;--line:#d6e0eb;--blue:#2468a2;--orange:#ba6210;--green:#237c59;--red:#b43b42;--bg:#f3f6fa}*{box-sizing:border-box}body{margin:0;font:14px/1.5 system-ui,sans-serif;color:var(--ink);background:var(--bg)}header{padding:26px max(22px,calc((100vw - 1400px)/2));background:var(--ink);color:white}h1{font-size:28px;margin:0 0 5px;font-weight:650}header p{color:#ced9e6;max-width:1080px;margin:0}nav{display:flex;gap:20px;margin-top:12px}nav a{color:white}main{max-width:1444px;margin:auto;padding:22px}.section{margin-bottom:30px;scroll-margin-top:12px}.section>h2{font-size:23px;margin:0 0 8px}.intro{color:var(--muted);margin:0 0 16px}.bar,.controls{display:flex;gap:12px;align-items:end;flex-wrap:wrap}.bar{margin-bottom:16px}label{display:block;font-size:12px;font-weight:650;color:var(--muted);margin-bottom:3px}select,input,button{font:inherit;border:1px solid #bac7d6;border-radius:6px;padding:8px 10px;background:white;color:var(--ink)}select{max-width:100%}button{cursor:pointer}button:hover{background:#edf4fb;border-color:var(--blue)}button:disabled{opacity:.5;cursor:not-allowed}input[type=number]{width:110px}#caseSelect{min-width:300px}.grid{display:grid;grid-template-columns:minmax(430px,1fr) minmax(430px,1fr);gap:18px}.card{padding:18px;background:white;border:1px solid var(--line);border-radius:9px;margin-bottom:18px;box-shadow:0 2px 4px #182b4808}.card h3{font-size:17px;margin:0 0 12px}.card h4{font-size:14px;margin:16px 0 6px}.note{border-left:3px solid var(--blue);background:#f1f6fc;padding:9px 12px;margin:10px 0}.good{color:var(--green)}.bad{color:var(--red)}.muted,.small{color:var(--muted)}.small{font-size:12px}.badge{padding:8px 13px;border-radius:6px;font-weight:650;background:#e8eef5}.badge.yes{background:#e4f1e9;color:var(--green)}.badge.no{background:#fae8ea;color:var(--red)}.bar .badge{margin-left:auto}pre,code,.mono{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}pre{white-space:pre-wrap;overflow:auto;overflow-wrap:anywhere;max-height:260px;font-size:12px;background:#f4f7fb;border-radius:6px;padding:10px;margin:8px 0}details{margin-top:10px}summary{cursor:pointer;color:var(--blue)}table{border-collapse:collapse;width:100%;font-size:12px}th,td{border-bottom:1px solid #e1e8f1;padding:7px 6px;text-align:left;vertical-align:top}th{color:var(--muted)}.table-scroll{overflow:auto;max-height:400px}.tuple{padding:8px 10px;border:1px solid var(--line);border-radius:5px;margin:6px 0;background:#fbfcfe}.selected-row{background:#edf4fb}.row-button{padding:2px 6px;font-size:12px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}.formula{font-family:ui-monospace,monospace;font-size:13px;padding:8px;background:#f6f8fb;border-radius:6px}svg{display:block;width:100%;background:#fbfcfe;border-radius:6px}#tupleGraphic{height:190px}#sphereGraphic{height:340px}.error{padding:9px;background:#faeef0;color:var(--red);border-radius:5px}.output{font-size:12px}.full{grid-column:1/-1}.card p{margin:8px 0}.columns{display:flex;gap:16px;flex-wrap:wrap}.columns>div{flex:1;min-width:200px}.footer{font-size:12px;color:var(--muted);padding:2px 0 12px}a{color:var(--blue)}@media(max-width:1000px){.grid{grid-template-columns:1fr}.bar .badge{margin-left:0}main{padding:14px}}@media(max-width:550px){#caseSelect{min-width:0;width:100%}.pair{grid-template-columns:1fr}.bar>div{width:100%}header{padding:20px}h1{font-size:24px}}
</style></head><body>
<header><h1>One compatibility calculation</h1><p>Native renamings and continuous plane constraints derive integer equations. Inspect a complete witness, compare its readings, and inspect the same arithmetic certificate used by both families.</p><nav><a href="#renamings">Finite renamings</a><a href="#sphere">Sphere continuity</a></nav></header>
<main>
<section id="renamings" class="section"><h2>Finite renamings</h2><p class="intro">A witness may have several dependent slots. The reader moves and selects complete legal tuples; it never chooses each slot independently.</p>
<div class="bar"><div><label for="caseSelect">NATIVE SOURCE</label><select id="caseSelect"></select></div><div id="discreteStatus" class="badge"></div></div>
<div class="grid"><div>
<article class="card"><h3>Inspect a legal complete tuple</h3><div class="controls"><div><label for="witnessSelect">NATIVE WITNESS</label><select id="witnessSelect"></select></div><div><label for="comparisonSelect">DERIVED COMPARISON</label><select id="comparisonSelect"></select></div></div><svg id="tupleGraphic" viewBox="0 0 620 190" role="img" aria-label="The selected native tuple and its renamed tuple"></svg><div id="comparisonResult" class="note"></div><div id="sameChoice"></div><div id="nativeMap" class="table-scroll"></div><p class="small">Names identify token records. Screen positions add no native relation. Equality below means the same token in every declared slot.</p></article>
<article class="card"><h3>Native information and dependencies</h3><div id="sourceSummary"></div><div id="nativeRelations"></div><h4>Legal-tuple predicate</h4><pre id="nativePredicate"></pre><details><summary>Full native source JSON</summary><pre id="sourceJson"></pre></details></article>
<article class="card"><h3>Plural alternatives preserve tuple dependencies</h3><div id="pluralSummary"></div><div id="pluralOrbits"></div><div class="controls"><div><label for="multiplicity">NUMBER m OF COMPLETE TUPLES, WITH REPETITION</label><input id="multiplicity" type="number" value="2" min="1" max="1000" step="1"></div></div><div id="multiplicityResult" class="note"></div><p class="small">For a renaming-invariant multiset, every tuple in one symmetry orbit has the same multiplicity. The exact possible sizes are sums of orbit sizes with nonnegative integer coefficients. The class-order test alone is necessary.</p></article>
</div><div>
<article class="card"><h3>All comparison obligations at once</h3><div id="integerSummary"></div><p class="small">The row blocks below are simultaneous requirements. Passing the selected comparison does not establish the other rows.</p><div id="comparisonBlocks" class="table-scroll"></div><details><summary>Derived coordinate chart and complete integer system</summary><pre id="integerSystem"></pre></details></article>
<article class="card"><h3>Common integer certificate</h3><div id="certificateHeadline"></div><pre id="certificateEvidence"></pre><div id="certificateCheck" class="small"></div><details><summary>Full checked certificate, including Smith transformations</summary><pre id="certificateJson"></pre></details><details><summary>Release-obligation repair search, when generated</summary><pre id="repairSearch"></pre></details><p class="small">The Python builder rechecks the native compilation, the integer solution or contradiction, and the Smith identity. The browser independently rechecks the displayed integer solution or contradiction with BigInt. The class order is read from the checked Smith certificate.</p></article>
</div></div></section>

<section id="sphere" class="section"><h2>Continuous choices on the same sphere</h2><p class="intro">The point x is the native input. A chart label is retained auxiliary information. Two valid local readings at the same x can disagree.</p>
<div class="bar"><div><label for="shiftSelect">NATIVE PLANE EQUATION</label><select id="shiftSelect"><option value="0">a = 0 · x · v = 0</option><option value="2">a = 2 · (x + 2e₃) · v = 0</option></select></div><div id="surfaceStatus" class="badge"></div></div>
<div class="grid"><div>
<article class="card"><h3>Query an original point and a stated construction</h3><div class="controls"><div><label for="latitude">LATITUDE (DEGREES)</label><input id="latitude" type="number" min="-90" max="90" step="1" value="30"></div><div><label for="longitude">LONGITUDE (DEGREES)</label><input id="longitude" type="number" min="-180" max="180" step="1" value="45"></div><div><label for="modeSelect">CONSTRUCTION</label><select id="modeSelect"></select></div></div><div class="controls" style="margin-top:10px"><button id="overlapPoint">Overlap point (1,1,1)/√3</button><button id="southPole">South pole</button><button id="equatorPoint">Equator</button></div><div id="constructionPromise" class="note"></div><div id="surfaceError"></div><svg id="sphereGraphic" viewBox="0 0 620 340" role="img" aria-label="Original sphere point and two local arrows in ambient coordinates"></svg><pre id="surfaceOutput"></pre><p class="small">This drawing and its decimal coordinates use floating point. Pole guards reject a numerical query at or too close to an excluded normal direction. They do not decide global existence.</p></article>
<article class="card"><h3>Compare local readings at exactly the same x</h3><pre id="overlapOutput"></pre><p class="small">F<sub>N</sub><sup>T</sup>F<sub>S</sub> converts coordinates of one physical arrow. Coordinate conversion does not turn two independently chosen first frame vectors into the same arrow.</p></article>
</div><div>
<article class="card"><h3>Exact evidence behind this control</h3><div id="surfaceDerivation"></div><pre id="surfaceCertificate"></pre><div id="surfaceInference" class="note"></div><details><summary>Checked formulas and domains</summary><pre id="surfaceProof"></pre></details><p class="small">For a = 0, each individual loop admits a closed choice; the degree-two discrepancy prevents filling both disks. The displayed finite-multiset impossibility concerns the absolute sphere and a fixed positive cardinality.</p></article>
<article class="card"><h3>The common operation and its limit</h3><p>Both panels solve A z = b over the integers and calculate the order of α = [b] modulo im(A). A nonzero row combination proves that the proposed corrections cannot satisfy every obligation.</p><p>For finite affine actions, the sum of m selected coordinates obeys the equations with right side m b. For circle phases, their product has the transition raised to its mth power. Thus either construction requires m α = 0.</p><p>Actual finite tuple collections are determined by symmetry orbits. For the tangent sphere, α has infinite order, so no fixed finite collection of arrows can be globally continuous. A punctured section plus a center chart remains a valid local cover with a nonzero overlap discrepancy.</p><p class="small">The exact CLI and source/certificate files retain the algebraic query path. This page does not replace them with numerical evidence.</p></article>
</div></div></section>
<footer class="footer">Offline reader: no network, backend, or external library. All currently generated discrete cases are embedded. Rebuild with <code>python3 build_reader.py</code> after generating new source/certificate pairs.</footer>
</main>
<script id="embedded-data" type="application/json">__DATA__</script>
<script id="reader-model">__MODEL__</script>
<script id="reader-ui">__UI__</script>
</body></html>
'''


MODEL = r'''"use strict";
(() => {
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0), norm=a=>Math.sqrt(dot(a,a));
const sub=(a,b)=>a.map((x,i)=>x-b[i]);
const unit=a=>{const n=norm(a);if(!(n>0))throw Error('Zero normal or arrow in numerical query.');return a.map(x=>x/n);};
const nativeTuple=(d,wi)=>d.compiled.witnesses[wi].map(i=>d.source.tokens[d.compiled.canonical_to_native[i]]);
function nativeMap(d,ci){
 const order=d.compiled.canonical_to_native,images=d.compiled.comparisons[ci].token_images;
 return Object.fromEntries(order.map((ni,i)=>[d.source.tokens[ni],d.source.tokens[order[images[i]]]]));
}
function discreteQuery(d,wi,ci){
 if(!Number.isInteger(wi)||wi<0||wi>=d.compiled.witnesses.length)throw Error('Unknown legal tuple.');
 if(!Number.isInteger(ci)||ci<0||ci>=d.compiled.comparisons.length)throw Error('Unknown derived comparison.');
 const target=d.compiled.comparisons[ci].witness_images[wi];
 return {original:nativeTuple(d,wi),transformed:nativeTuple(d,target),same:target===wi,
   fixed_all:d.compiled.comparisons.every(c=>c.witness_images[wi]===wi),native_map:nativeMap(d,ci),target};
}
function integerEvidence(matrix,rhs,certificate){
 const A=matrix.map(r=>r.map(BigInt)),b=rhs.map(BigInt),n=certificate.shape[1];
 if(certificate.verdict==='YES'){
  const z=certificate.solution.map(BigInt),lhs=A.map(row=>row.reduce((s,x,j)=>s+x*z[j],0n));
  return {valid:z.length===n&&lhs.every((x,i)=>x===b[i]),kind:'solution',lhs:lhs.map(String),rhs:b.map(String),solution:z.map(String)};
 }
 const o=certificate.obstruction,ell=o.row_combination.map(BigInt),q=BigInt(o.modulus);
 const left=Array.from({length:n},(_,j)=>A.reduce((s,row,i)=>s+ell[i]*row[j],0n));
 const right=b.reduce((s,x,i)=>s+ell[i]*x,0n);
 const valid=ell.length===A.length&&right===BigInt(o.value)&&(q===0n?left.every(x=>x===0n)&&right!==0n:left.every(x=>x%q===0n)&&right%q!==0n);
 return {valid,kind:'contradiction',row_combination:ell.map(String),left:left.map(String),right:String(right),modulus:String(q)};
}
function multiplicity(d,m){
 if(!Number.isInteger(m)||m<1||m>1000)throw Error('Enter an integer m from 1 to 1000.');
 const order=d.certificate.obstruction_order,necessary=order!=='infinite'&&BigInt(m)%BigInt(order)===0n;
 const sizes=d.plural.all_orbits.map(o=>o.indices.length),reachable=Array(m+1).fill(false);reachable[0]=true;
 for(let k=1;k<=m;k++)reachable[k]=sizes.some(s=>k>=s&&reachable[k-s]);
 return {m,necessary,exists:reachable[m],orbit_sizes:sizes};
}
function pointFromAngles(latitude,longitude){
 if(!Number.isFinite(latitude)||latitude< -90||latitude>90||!Number.isFinite(longitude)||longitude< -180||longitude>180)throw Error('Latitude must lie in [-90,90], longitude in [-180,180].');
 if(latitude===90)return [0,0,1];if(latitude===-90)return [0,0,-1];
 const p=latitude*Math.PI/180,t=longitude*Math.PI/180;
 return [Math.cos(p)*Math.cos(t),Math.cos(p)*Math.sin(t),Math.sin(p)];
}
function normalFrame(normal,which){
 const u=unit(normal),sign=which==='north'?1:which==='south'?-1:null;
 if(sign===null)throw Error('Unknown frame label.');
 const denominator=1+sign*u[2];
 if(denominator<=1e-12)throw Error(which==='north'?'N frame excludes the south normal pole.':'S frame excludes the north normal pole.');
 const h=[u[0],u[1],u[2]+sign];
 const first=[1,0,0].map((x,i)=>x-h[i]*h[0]/denominator);
 const second=[0,sign,0].map((x,i)=>x-h[i]*sign*h[1]/denominator);
 return [first,second];
}
function transition(N,S){return N.map(a=>S.map(b=>dot(a,b)));}
function surfaceQuery(point,shift,mode){
 if(![0,2].includes(shift)||point.length!==3||!point.every(Number.isFinite)||Math.abs(norm(point)-1)>1e-9)throw Error('Query must use a unit sphere point and a=0 or a=2.');
 const normal=point.map((x,i)=>x+(i===2?shift:0)),frames={},errors={};
 for(const label of ['north','south']){try{frames[label]=normalFrame(normal,label);}catch(e){frames[label]=null;errors[label]=e.message;}}
 let vector=null,error=null;
 try{
  if(mode==='north'||mode==='south'){if(!frames[mode])throw Error(errors[mode]);vector=frames[mode][0];}
  else if(mode==='punctured'){
   if(shift!==0)throw Error('This punctured-section label is defined for the a=0 control.');
   if(!frames.north)throw Error('The punctured section -f_N excludes the original south pole.');
   vector=frames.north[0].map(x=>-x);
  }else if(mode==='projection'){
   if(shift!==2)throw Error('The global projection rule is available only for a=2.');
   vector=unit([1,0,0].map((x,i)=>x-normal[i]*normal[0]/dot(normal,normal)));
  }else throw Error('Unknown construction.');
 }catch(e){error=e.message;}
 return {point,shift,normal,frames,frame_errors:errors,vector,error,
   transition:frames.north&&frames.south?transition(frames.north,frames.south):null,
   disagreement:frames.north&&frames.south?norm(sub(frames.north[0],frames.south[0])):null};
}
globalThis.Q149Reader={dot,norm,sub,nativeTuple,nativeMap,discreteQuery,integerEvidence,multiplicity,
                     pointFromAngles,normalFrame,transition,surfaceQuery};
})();
'''


UI = r'''"use strict";
(() => {
const DATA=JSON.parse(document.getElementById('embedded-data').textContent),M=Q149Reader;
const $=id=>document.getElementById(id),SVG='http://www.w3.org/2000/svg';
const state={index:0,witness:0,comparison:0,lastDiscrete:null,lastSurface:null,lastMultiplicity:null};
const data=()=>DATA.discrete[state.index];
const fmt=x=>Math.abs(x)<1e-12?'0':Number(x.toPrecision(9)).toString();
const vector=v=>'['+v.map(fmt).join(', ')+']';
const tuple=(d,t)=>'('+d.compiled.witness_variables.map((name,i)=>name+' = '+t[i]).join('; ')+')';
const pretty=s=>s.replaceAll('_',' ');
function node(tag,text='',className=''){const e=document.createElement(tag);e.textContent=text;if(className)e.className=className;return e;}
function svg(tag,attrs,text=''){const e=document.createElementNS(SVG,tag);for(const [k,v]of Object.entries(attrs))e.setAttribute(k,v);if(text)e.textContent=text;return e;}
function options(id,rows){const list=rows.map(([label,value])=>{const e=node('option',label);e.value=String(value);return e;});$(id).replaceChildren(...list);if(list.length)$(id).value=list[0].value;}
function table(headers,rows){const t=node('table'),h=node('thead'),tr=node('tr');headers.forEach(x=>tr.append(node('th',x)));h.append(tr);t.append(h);const body=node('tbody');for(const row of rows){const r=node('tr');for(const value of row){const cell=node('td');cell.append(typeof value==='string'?node('span',value):value);r.append(cell);}body.append(r);}t.append(body);return t;}
function equation(coefficients,rhs,nprimary){const terms=[];coefficients.forEach((c,j)=>{if(c)terms.push((c>0&&terms.length?'+':'')+c+'·'+(j<nprimary?'y'+j:'k'+(j-nprimary)));});return (terms.join(' ')||'0')+' = '+rhs;}
function comparisonName(d,i){const map=M.nativeMap(d,i),changed=Object.entries(map).filter(([a,b])=>a!==b);return i+' · '+(changed.length?changed.map(([a,b])=>a+'→'+b).join(', '):'identity on native tokens');}
function renderTupleGraphic(d,q){const target=$('tupleGraphic');target.replaceChildren();const width=620,n=q.original.length,step=width/(n+1);
 for(const [row,values,color]of [[0,q.original,'#2468a2'],[1,q.transformed,'#ba6210']]){
  const y=row?142:56;target.append(svg('text',{x:12,y:y-30,fill:'#617185','font-size':11},row?'after comparison':'selected native tuple'));
  values.forEach((name,i)=>{const x=step*(i+1);target.append(svg('rect',{x:x-82,y:y-20,width:164,height:39,rx:7,fill:'white',stroke:color,'stroke-width':2}));target.append(svg('text',{x,y:y+5,'text-anchor':'middle',fill:color,'font-size':14,'font-weight':600},name));if(row===0)target.append(svg('text',{x,y:15,'text-anchor':'middle',fill:'#617185','font-size':11},d.compiled.witness_variables[i]));});
 }
 for(let i=0;i<n;i++){const x=step*(i+1);target.append(svg('line',{x1:x,y1:79,x2:x,y2:111,stroke:'#7c8ba0','stroke-width':1.5}));target.append(svg('path',{d:`M ${x-4} 105 L ${x} 112 L ${x+4} 105`,fill:'none',stroke:'#7c8ba0','stroke-width':1.5}));}
}
function renderSource(d){const mode=d.source.compatibility.mode;
 $('sourceSummary').textContent=d.source.tokens.length+' native token records; '+d.compiled.witnesses.length+' complete legal tuples. Compatibility: '+(mode==='identity_frame'?'identity-frame restriction; the retained names are additional structure.':'all source-preserving renamings.');
 const parts=[];for(const [name,rel]of Object.entries(d.source.relations||{})){
  const shown=rel.tuples.slice(0,8).map(t=>'('+t.join(', ')+')').join(', ');
  parts.push(node('p',name+' (arity '+rel.arity+'): '+shown+(rel.tuples.length>8?' … ['+rel.tuples.length+' tuples; all in source JSON]':'')));
 }if(!parts.length)parts.push(node('p','No native relations.','muted'));
 for(const [name,values]of Object.entries(d.source.scores||{}))parts.push(node('p','Score '+name+': '+Object.entries(values).map(([t,v])=>t+' = '+v).join('; ')));
 $('nativeRelations').replaceChildren(...parts);$('nativePredicate').textContent=JSON.stringify(d.source.witness,null,2);$('sourceJson').textContent=JSON.stringify(d.source,null,2);
}
function renderBlocks(d){const c=d.compiled,rows=[];
 for(const block of c.row_blocks){const i=block.comparison,q=M.discreteQuery(d,state.witness,i),button=node('button',block.id,'row-button');button.addEventListener('click',()=>{$('comparisonSelect').value=String(i);renderDiscrete();});
  const equations=block.rows.length?block.rows.map(r=>'r'+r+': '+equation(c.matrix[r],c.rhs[r],c.primary_variables)).join('\n'):'No nontrivial equation rows.';
  const detail=node('div');detail.append(node('div',comparisonName(d,i)));detail.append(node('pre',equations));
  rows.push([button,detail,node('span',q.same?'same complete tuple':'moves this tuple',q.same?'good':'bad')]);
 }
 $('comparisonBlocks').replaceChildren(rows.length?table(['Obligation','Derived equations','Selected witness'],rows):node('p','No nontrivial comparison obligation remains.','good'));
 $('integerSummary').textContent=c.rhs.length+' integer rows, '+c.nvars+' correction variables; '+c.comparisons.length+' derived native renamings. Affine field modulus p = '+c.modulus+'.';
 $('integerSystem').textContent=JSON.stringify({chart:c.witnesses.map((_,i)=>({native_tuple:M.nativeTuple(d,i),coordinate:c.coordinate_chart[i]})),matrix:c.matrix,rhs:c.rhs,provenance:c.row_provenance},null,2);
}
function renderCertificate(d){const c=d.certificate,e=M.integerEvidence(d.compiled.matrix,d.compiled.rhs,c);
 $('certificateHeadline').textContent='Class order ord(α) = '+(c.obstruction_order==='infinite'?'∞':c.obstruction_order)+'. '+(c.verdict==='YES'?'The full integer system is solvable.':'The full integer system is inconsistent.');
 if(e.kind==='solution')$('certificateEvidence').textContent='z = ['+e.solution.join(', ')+']\nA z = ['+e.lhs.join(', ')+']\nb = ['+e.rhs.join(', ')+']\nDecoded complete tuple: '+tuple(d,d.solution_tuple.tuple);
 else{
  const support=c.obstruction.row_combination.map((weight,i)=>({weight,i})).filter(x=>x.weight).map(({weight,i})=>'r'+i+' × '+weight+' ['+comparisonName(d,d.compiled.row_provenance[i].comparison)+']');
  $('certificateEvidence').textContent='Native equation rows used:\n'+support.join('\n')+'\n\nℓ A = ['+e.left.join(', ')+']\nℓ b = '+e.right+'\n'+(e.modulus==='0'?'Exact integer contradiction: the left side is zero; the right side is nonzero.':'Every coefficient on the left is divisible by '+e.modulus+'; the right side is not.');
 }
 $('certificateCheck').textContent=e.valid?'BigInt check passed for the displayed integer witness.':'INVALID: displayed integer evidence failed its independent browser check.';$('certificateCheck').className=e.valid?'small good':'error';
 $('certificateJson').textContent=JSON.stringify(c,null,2);
 $('repairSearch').textContent=d.packet.repair_search?JSON.stringify(d.packet.repair_search,null,2):'No release-obligation search was generated for this packet. The plural tuple alternatives are independently available.';
}
function renderPlural(d){const p=d.plural;
 $('pluralSummary').textContent='Least invariant nonempty set: '+p.minimum_cardinality+' complete tuple'+(p.minimum_cardinality===1?'':'s')+'. Each orbit below is a whole tuple choice, not independent token pools.';
 $('pluralOrbits').replaceChildren(...p.all_orbits.map((orbit,i)=>node('div','Orbit '+i+' · size '+orbit.indices.length+': { '+orbit.tuples.map(t=>tuple(d,t)).join(' ; ')+' }', 'tuple')));
 renderMultiplicity();
}
function renderMultiplicity(){try{const d=data(),r=M.multiplicity(d,Number($('multiplicity').value));state.lastMultiplicity=r;
 $('multiplicityResult').className='note';$('multiplicityResult').textContent='m = '+r.m+': class-order condition '+(r.necessary?'passes':'fails')+'; an invariant multiset of complete legal tuples '+(r.exists?'exists':'does not exist')+'. Orbit sizes: '+r.orbit_sizes.join(', ')+'.';
 }catch(e){state.lastMultiplicity=null;$('multiplicityResult').className='error';$('multiplicityResult').textContent=e.message;}}
function renderDiscrete(){const d=data();state.witness=Number($('witnessSelect').value);state.comparison=Number($('comparisonSelect').value);const q=M.discreteQuery(d,state.witness,state.comparison);state.lastDiscrete=q;
 $('comparisonResult').textContent=q.same?'This comparison returns exactly the same complete tuple.':'This comparison returns a different complete tuple.';$('comparisonResult').className='note '+(q.same?'good':'bad');
 $('sameChoice').textContent=q.fixed_all?'This selected tuple satisfies every required comparison.':'This selected tuple fails at least one required comparison, even if the currently displayed comparison fixes it.';$('sameChoice').className=q.fixed_all?'good':'bad';
 $('nativeMap').replaceChildren(table(['Native token','Image under selected renaming'],Object.entries(q.native_map)));
 renderTupleGraphic(d,q);renderBlocks(d);renderCertificate(d);
}
function loadCase(index){if(!Number.isInteger(index)||index<0||index>=DATA.discrete.length)throw Error('Unknown source case.');state.index=index;const d=data();$('caseSelect').value=String(index);
 options('witnessSelect',d.compiled.witnesses.map((_,i)=>[tuple(d,M.nativeTuple(d,i)),i]));
 options('comparisonSelect',d.compiled.comparisons.map((_,i)=>[comparisonName(d,i),i]));
 if(d.solution_tuple)$('witnessSelect').value=String(d.solution_tuple.canonical_witness_index);
 if(d.compiled.generator_comparisons.length)$('comparisonSelect').value=String(d.compiled.generator_comparisons[0]);
 if(!d.solution_tuple){const action=d.compiled.comparisons[Number($('comparisonSelect').value)],fixed=action.witness_images.findIndex((image,i)=>image===i);if(fixed>=0)$('witnessSelect').value=String(fixed);}
 $('discreteStatus').className='badge '+(d.certificate.verdict==='YES'?'yes':'no');$('discreteStatus').textContent=d.certificate.verdict==='YES'?'YES · invariant complete tuple exists':'NO · no invariant complete tuple';
 renderSource(d);renderPlural(d);renderDiscrete();
}
function setSurfaceModes(){const a=Number($('shiftSelect').value);
 options('modeSelect',a===0?[['N frame first vector · excludes south pole','north'],['S frame first vector · excludes north pole','south'],['Punctured section −f_N · excludes south pole','punctured']]:[['Global normalized projection of e₁','projection'],['N frame first vector','north'],['S frame first vector · guard required','south']]);
 renderSurface();
}
function projected(v){return [310+118*(.86*v[0]-.5*v[1]),182+118*(.23*v[0]+.4*v[1]-.89*v[2])];}
function line3(target,a,b,color,width=1,dash=''){const p=projected(a),q=projected(b),attrs={x1:p[0],y1:p[1],x2:q[0],y2:q[1],stroke:color,'stroke-width':width};if(dash)attrs['stroke-dasharray']=dash;target.append(svg('line',attrs));}
function arrow3(target,origin,v,color){const tip=origin.map((x,i)=>x+.58*v[i]),a=projected(origin),b=projected(tip),dx=b[0]-a[0],dy=b[1]-a[1],n=Math.hypot(dx,dy);line3(target,origin,tip,color,3);if(n>1){const ux=dx/n,uy=dy/n;target.append(svg('path',{d:`M ${b[0]-9*ux+4*uy} ${b[1]-9*uy-4*ux} L ${b[0]} ${b[1]} L ${b[0]-9*ux-4*uy} ${b[1]-9*uy+4*ux}`,fill:'none',stroke:color,'stroke-width':3}));}}
function renderSphereGraphic(q){const target=$('sphereGraphic');target.replaceChildren();
 for(const lat of [-60,-30,0,30,60]){let last=null;for(let lon=-180;lon<=180;lon+=6){const p=M.pointFromAngles(lat,lon);if(last)line3(target,last,p,'#dce4ee',.8);last=p;}}
 for(let lon=-180;lon<180;lon+=30){let last=null;for(let lat=-90;lat<=90;lat+=6){const p=M.pointFromAngles(lat,lon);if(last)line3(target,last,p,'#dce4ee',.8);last=p;}}
 [[1.35,0,0],[0,1.35,0],[0,0,1.35]].forEach((v,i)=>{line3(target,[0,0,0],v,'#bac7d6',1);const p=projected(v);target.append(svg('text',{x:p[0]+4,y:p[1],fill:'#617185','font-size':11},'x'+(i+1)));});
 if(q.frames.south)arrow3(target,q.point,q.frames.south[0],'#ba6210');
 if(q.vector)arrow3(target,q.point,q.vector,'#2468a2');
 const p=projected(q.point);target.append(svg('circle',{cx:p[0],cy:p[1],r:4.5,fill:'#172438'}));target.append(svg('text',{x:p[0]+7,y:p[1]-8,fill:'#172438','font-size':13},'same native x'));
 target.append(svg('text',{x:12,y:317,fill:'#2468a2','font-size':12},'Blue: selected construction'));target.append(svg('text',{x:290,y:317,fill:'#ba6210','font-size':12},'Orange: independent S-frame first vector'));
}
function renderSurface(){const a=Number($('shiftSelect').value),mode=$('modeSelect').value,control=DATA.sphere[String(a)];
 $('surfaceStatus').className='badge '+(control.certificate.verdict==='YES'?'yes':'no');$('surfaceStatus').textContent=control.certificate.verdict==='YES'?'YES · global arrow exists':'NO · global arrow impossible';
 const promises={north:'N first vector is defined where the unit normal u ≠ −e₃. At a=0 this excludes the original south pole.',south:'S first vector is defined where u ≠ e₃. It is a local reading; the label is part of the query.',punctured:'The section −f_N is continuous on S² minus its south pole. A separate S chart covers the omitted point and differs on the overlap.',projection:'For a=2, normalize e₁ − n(n·e₁)/(n·n). Its positive norm makes this one global formula.'};
 $('constructionPromise').textContent=promises[mode];$('surfaceError').textContent='';$('surfaceError').className='';
 try{const point=M.pointFromAngles(Number($('latitude').value),Number($('longitude').value)),q=M.surfaceQuery(point,a,mode);state.lastSurface=q;renderSphereGraphic(q);
  let text='Original x = '+vector(point)+'\nNative normal n = '+vector(q.normal)+'\n';
  if(q.vector)text+='Selected v = '+vector(q.vector)+'\nn·v = '+fmt(M.dot(q.normal,q.vector))+'\n‖v‖ = '+fmt(M.norm(q.vector));
  else{text+='No arrow is returned for this construction at the queried point.';$('surfaceError').textContent=q.error;$('surfaceError').className='error';}
  $('surfaceOutput').textContent=text;
  let overlap='Same original x = '+vector(point)+'\n';
  for(const label of ['north','south'])overlap+=(label==='north'?'f_N':'f_S')+' = '+(q.frames[label]?vector(q.frames[label][0]):'undefined: '+q.frame_errors[label])+'\n';
  if(q.transition){const T=q.transition,N=q.frames.north,S=q.frames.south,converted=N[0].map((x,i)=>T[0][0]*x+T[1][0]*N[1][i]);
   overlap+='\n‖f_N − f_S‖ = '+fmt(q.disagreement)+'\nT = F_Nᵀ F_S =\n  '+vector(T[0])+'\n  '+vector(T[1])+'\n\nF_N (T e₁) = '+vector(converted)+'\nf_S           = '+vector(S[0])+'\nConversion residual = '+fmt(M.norm(M.sub(converted,S[0])))+'\n\nThe converted coordinates describe f_S; the N local rule still chooses f_N.';
  }else overlap+='\nNo two-chart overlap comparison is defined at this normal direction.';
  $('overlapOutput').textContent=overlap;
 }catch(e){state.lastSurface=null;$('surfaceError').textContent=e.message;$('surfaceError').className='error';$('surfaceOutput').textContent='No query result.';$('overlapOutput').textContent='No overlap query result.';$('sphereGraphic').replaceChildren();}
 $('surfaceDerivation').textContent=control.derivation;
 const evidence=M.integerEvidence(control.matrix,control.rhs,control.certificate);
 $('surfaceCertificate').textContent='Native: '+control.native+'\n\nDerived cochain c = '+JSON.stringify(control.cochain)+'\nA = '+JSON.stringify(control.matrix)+'\nb = −c = '+JSON.stringify(control.rhs)+'\n\nShared solver verdict: '+control.certificate.verdict+'\nOrder of α: '+(control.certificate.obstruction_order==='infinite'?'∞':control.certificate.obstruction_order)+'\nBrowser BigInt check: '+(evidence.valid?'passed':'FAILED')+'\n\n'+JSON.stringify(evidence,null,2);
 $('surfaceInference').textContent=control.promise;$('surfaceProof').textContent=JSON.stringify({proof:DATA.sphere.proof,certificate:control.certificate},null,2);
}
function boot(){options('caseSelect',DATA.discrete.map((d,i)=>[pretty(d.source.name),i]));
 $('caseSelect').addEventListener('change',()=>loadCase(Number($('caseSelect').value)));
 $('witnessSelect').addEventListener('change',renderDiscrete);$('comparisonSelect').addEventListener('change',renderDiscrete);$('multiplicity').addEventListener('input',renderMultiplicity);
 $('shiftSelect').addEventListener('change',setSurfaceModes);$('modeSelect').addEventListener('change',renderSurface);$('latitude').addEventListener('input',renderSurface);$('longitude').addEventListener('input',renderSurface);
 $('overlapPoint').addEventListener('click',()=>{$('latitude').value=String(Math.asin(1/Math.sqrt(3))*180/Math.PI);$('longitude').value='45';renderSurface();});
 $('southPole').addEventListener('click',()=>{$('latitude').value='-90';$('longitude').value='0';renderSurface();});
 $('equatorPoint').addEventListener('click',()=>{$('latitude').value='0';$('longitude').value='40';renderSurface();});
 const first=DATA.discrete.findIndex(d=>d.source.name==='two_colored_pairs');loadCase(first<0?0:first);setSurfaceModes();
}
globalThis.Q149ReaderUI={state,data:DATA,loadCase,renderDiscrete,renderSurface,renderMultiplicity,setSurfaceModes,boot};boot();
})();
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generated", type=Path, default=Path(__file__).resolve().parent/"generated")
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    packets, discrete_references = native_packets(args.generated)
    sphere, sphere_references = sphere_controls()
    data = {"format": "q149-offline-reader-1", "discrete": packets, "sphere": sphere}
    # Raw integers are parsed losslessly by JavaScript for all current packets.
    # Fail the build rather than silently rounding a future large certificate.
    def safe_numbers(value):
        if type(value) is int and abs(value) > 2**53-1:
            raise ValueError("An integer exceeds JavaScript's lossless JSON range; encode it as a decimal string before building")
        if isinstance(value, list):
            for item in value: safe_numbers(item)
        if isinstance(value, dict):
            for item in value.values(): safe_numbers(item)
    safe_numbers(data)
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = HTML.replace("__DATA__", encoded).replace("__MODEL__", MODEL).replace("__UI__", UI)
    (args.out_dir/"reader.html").write_text(html, encoding="utf-8")
    refs = {"discrete": discrete_references, "sphere": sphere_references,
            "proof": "Native tuples/maps calculated by discrete.py; sphere reference vectors obtained from exact SymPy reflection/projector formulas."}
    (args.out_dir/"reader_reference.json").write_text(json.dumps(refs, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"html": str((args.out_dir/"reader.html").resolve()),
        "discrete_cases": len(packets), "native_queries": sum(len(r["queries"]) for r in discrete_references),
        "sphere_reference_queries": len(sphere_references), "exact_formula_checks": sphere["proof"]["exact_checks"]}, indent=2))


if __name__ == "__main__":
    main()
