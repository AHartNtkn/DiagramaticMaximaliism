'use strict';
const fs=require('fs');
const path=require('path');
const drawing=require('./Q182-02-reader.js');

function pick(value,keys) {
  return Object.fromEntries(keys.filter(key=>Object.hasOwn(value,key)).map(key=>[key,JSON.parse(JSON.stringify(value[key]))]));
}
function assembleData(directory=__dirname) {
  const basic=JSON.parse(fs.readFileSync(path.join(directory,'reader-data.json'),'utf8'));
  const independent=JSON.parse(fs.readFileSync(path.join(directory,'independent-reader.json'),'utf8'));
  const ids=['finite_six','finite_surplus','infinite_shift','typed_composite_split','typed_composite_split_changed','three_values_return_nine','three_values_return_nine_changed'];
  const supplied=[...basic.scenarios,...independent.scenarios];
  const scenes=ids.map(id=>{
    const matches=supplied.filter(scene=>scene.id===id);
    if(matches.length!==1)throw Error(`Expected exactly one reader scene named ${id}.`);
    const source=matches[0];
    const scene=pick(source,['id','kind','matrix','census','question','premises']);
    scene.points=source.points.map(point=>pick(point,['id','x','y','selected','column']));
    if(source.columns)scene.columns=source.columns.map(column=>pick(column,['id','x','selected']));
    // Native constraints and primitive data come only from reader metadata.
    // Compiler search records, certificates, audit answers and verdicts are not imported.
    scene.native=pick(source.native,['f_word','g_word','f_table','g_table','f_formula','g_formula','source_sets','source_maps','source_laws','cardinality_premise','map_name','labels','successor','source_table','constraints']);
    if(id==='infinite_shift') {
      scene.columns=scene.columns.filter(column=>Number(column.id)>=0&&Number(column.id)<=4);
      if(scene.columns.length!==5)throw Error('The infinite reader source must supply columns 0 through 4.');
      const displayed=new Set(scene.columns.map(column=>String(column.id)));
      scene.points=scene.points.filter(point=>displayed.has(String(point.column)));
      scene.census.continuation='All native indices a >= 5 continue to the right.';
      scene.displayed_column_limit=5;
    }
    return scene;
  });
  return {format:'Q182-reader-v2',note:'Reader-only source data and affine actions; no producer target verdicts.',scenarios:scenes};
}

function resolveSharp() {
  try{return require('sharp');}catch{}
  const modulesRoot=process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES;
  if(modulesRoot)try{return require(path.join(modulesRoot,'sharp'));}catch{}
  return null;
}

function section(prefix,heading,intro,cycle=false) {
  return `<section id="${prefix}-section"><h2>${heading}</h2><p>${intro}</p>
<div class="controls"><label>Native input <select id="${prefix}-scene"></select></label><label>Starting native state <select id="${prefix}-state"></select></label><label>Applications <select id="${prefix}-count">${cycle?'<option value="1">One</option><option value="2">Two</option><option value="3">Three</option><option value="9" selected>Nine</option>':'<option value="1">One</option><option value="2">Two</option>'}</select></label></div>
<p class="question" id="${prefix}-question"></p><div class="figure" id="${prefix}-figure"></div>
<div class="controls"><button type="button" id="${prefix}-run">${cycle?'Apply native operation':'Read column, then star'}</button><button type="button" id="${prefix}-reset">Reset probe</button></div>
<div class="record"><strong>Observed probe labels</strong><div id="${prefix}-record" aria-live="polite"></div></div>
<p class="census" id="${prefix}-census"></p><details><summary>Native source data and premises</summary><pre id="${prefix}-source"></pre></details></section>`;
}
function html(data) {
  const source=fs.readFileSync(path.join(__dirname,'Q182-02-reader.js'),'utf8');
  const json=JSON.stringify(data).replace(/</g,'\\u003c');
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Q182 · Reader figure: native marks and a probe</title>
<style>:root{--ink:#1d303a;--muted:#526874;--line:#c8d5dc;--probe:#a35a00}*{box-sizing:border-box}body{margin:0;background:#f2f5f7;color:var(--ink);font:17px/1.55 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1200px;margin:auto;padding:36px 24px 60px}h1,h2{line-height:1.2;letter-spacing:-.02em}h1{font-size:34px;margin:9px 0 17px}h2{font-size:24px;margin:0 0 13px}.eyebrow{font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--muted)}p{margin:11px 0}.lead{max-width:1000px;color:var(--muted)}section{background:white;border:1px solid var(--line);border-radius:10px;padding:25px;margin-top:25px}.legend{padding:15px 20px;border-left:4px solid #6b8797;background:#eaf0f4}.controls{display:flex;gap:14px;align-items:end;flex-wrap:wrap;margin:15px 0}.controls label{display:flex;flex-direction:column;gap:5px;flex:1;min-width:180px}select,button{font:inherit;color:var(--ink);padding:8px 12px;background:white;border:1px solid #98aebc;border-radius:5px}button{cursor:pointer}button:hover{background:#edf3f6}button:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #6095b5;outline-offset:2px}.figure{border:1px solid #dde5e9;border-radius:7px;overflow:hidden}.figure svg{display:block;width:100%;height:auto}.question{font-weight:600}.record{background:#f7f5ef;padding:12px 16px;border-left:4px solid var(--probe);overflow-wrap:anywhere}.record div{margin-top:5px;font:16px/1.7 ui-monospace,SFMono-Regular,Consolas,monospace}.census{font-size:15px;color:var(--muted)}details{margin-top:15px}summary{cursor:pointer;font-weight:600}pre{font:14px/1.65 ui-monospace,SFMono-Regular,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;background:#edf2f5;padding:15px;border-radius:6px}.foot{font-size:14px;color:var(--muted);margin-top:25px}.probe-key{display:inline-block;width:17px;height:17px;border:2px solid var(--probe);border-radius:50%;vertical-align:-3px;margin:0 4px}.mark-key{display:inline-block;width:13px;height:13px;border:2px solid var(--ink);border-radius:50%;vertical-align:-1px;margin:0 4px}@media(max-width:650px){main{padding:22px 12px 36px}h1{font-size:28px}section{padding:17px}.controls label{min-width:150px}.record div{font-size:14px}}</style></head><body><main>
<div class="eyebrow">Q182 · READER VIEW</div><h1>Read the native marks. Move a separate probe.</h1>
<p class="lead">The premises, native values and source operations are visible here. Use the probe to recover the requested conclusions. The producer's derivation and truth verdicts are not displayed.</p>
<div class="legend"><p><span class="mark-key"></span> A labelled point denotes one native state; it stays fixed. <span class="probe-key"></span> The outlined probe indicates the state currently being read.</p><p>In a fibre figure, every point in column <strong>a</strong> has that column's native value. A star <strong>★</strong> marks the state selected by the second native operation. Point labels and column headers have different roles, even when they use the same numeral.</p></div>
${section('split','1. A finite census and an open continuation','Premise: f(g(a)) = a. Read f first and then g. Compare equal finite sets, unequal finite sets, and the natural-number input. A second application asks a different question about the same operation.')}
${section('composite','2. An independently specified composite operation','The native premise is q(r(s(t(a)))) = a. Read r, then q, then t, then s. Column headers give q(r(b)); stars mark s(t(a)). Compare the original finite census with the input after one B-state is added.')}
${section('cycle','3. An independently specified nine-step question','There are three named native values: cedar, fern and moss. The source operation ρ is a permutation. Compare the premise “no fixed value” with “at most one fixed value.” The native marks occupy the same positions in both inputs.',true)}
<p class="foot">Click a native mark, or choose it from the starting-state list, to place the probe. Each button run starts at that selected state. The dashed trace records probe movement; it does not move or identify native values. No external resources are loaded.</p>
</main><script>window.Q182_READER_DATA=${json};</script><script>${source}</script></body></html>`;
}
async function main() {
  const dataPath=path.join(__dirname,'Q182-02-figure-data.json');
  const data=assembleData();
  fs.writeFileSync(dataPath,JSON.stringify(data,null,2)+'\n');
  fs.writeFileSync(path.join(__dirname,'Q182-02-reader.html'),html(data));
  const figures=[['Q182-02-fibres',drawing.mainFigure(data)],['Q182-02-permutations',drawing.permutationFigure(data)],['Q182-02-composite',drawing.compositeFigure(data)]];
  const sharp=resolveSharp();
  if(!sharp)process.stderr.write('Optional sharp package unavailable; complete SVGs and HTML will still be exported.\n');
  for(const [name,svg] of figures) {
    if(!svg)continue;
    fs.writeFileSync(path.join(__dirname,name+'.svg'),svg);
    if(sharp)await sharp(Buffer.from(svg)).png().toFile(path.join(__dirname,name+'.png'));
    process.stdout.write(name+'.svg'+(sharp?' and '+name+'.png':'')+'\n');
  }
  process.stdout.write('Q182-02-reader.html\n');
}
if(require.main===module)main().catch(error=>{process.stderr.write(error.stack+'\n');process.exitCode=1;});
module.exports={html,assembleData};
