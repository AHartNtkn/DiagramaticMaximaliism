'use strict';
const fs=require('fs');
const path=require('path');
const draw=require('./Q182-03-reader.js');

function pick(value,keys) {return Object.fromEntries(keys.filter(k=>Object.hasOwn(value,k)).map(k=>[k,JSON.parse(JSON.stringify(value[k]))]));}
function assembleData(directory=__dirname) {
  const source=JSON.parse(fs.readFileSync(path.join(directory,'reader-data.json'),'utf8'));
  const ids=['return_two','return_two_one_law','return_two_alternative_law','two_separate_witnesses__witness_1','two_separate_witnesses__witness_2','one_joint_witness','return_two_fresh_case'];
  const scenarios=ids.map(id=>{
    const matches=source.scenarios.filter(s=>s.id===id);
    if(matches.length!==1)throw Error('Expected exactly one reader scene '+id);
    return pick(matches[0],['id','native_id','obligation_index','obligation_count','n','map_name','scope','predicate','predicate_label','palette','allowed_lengths','witness_free_lengths','specimen','residual','selected_certificate','geometry','legend','additional_model']);
  });
  return {schema:'q182-03-figure-data-v1',scenarios};
}
function resolveSharp() {
  try{return require('sharp');}catch{}
  const root=process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES;
  if(root)try{return require(path.join(root,'sharp'));}catch{}
  return null;
}
function html(data) {
  const source=fs.readFileSync(path.join(__dirname,'Q182-03-reader.js'),'utf8');
  const json=JSON.stringify(data).replace(/</g,'\\u003c');
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Q182 · A complete scope reading</title>
<style>:root{--ink:#1e313b;--muted:#536b78;--line:#c5d2da}*{box-sizing:border-box}body{margin:0;background:#f1f5f7;color:var(--ink);font:17px/1.55 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1180px;margin:auto;padding:34px 24px 65px}h1,h2{line-height:1.2;letter-spacing:-.02em}h1{font-size:34px;margin:8px 0 17px}h2{font-size:24px;margin:0 0 13px}.eyebrow{font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--muted)}p{margin:11px 0}.lead{color:var(--muted)}section{background:white;border:1px solid var(--line);border-radius:8px;padding:24px;margin-top:24px}.legend{background:#e8eff3;border-left:4px solid #738e9e;padding:13px 19px}.figure{border:1px solid #dce5ea;border-radius:5px;overflow:auto}.figure svg{display:block;width:100%;height:auto}.controls{display:flex;align-items:center;flex-wrap:wrap;gap:11px;margin:15px 0}select,button{font:inherit;border:1px solid #93aab9;border-radius:5px;background:#fff;color:var(--ink);padding:8px 12px}button{cursor:pointer}button:disabled{cursor:default;color:#8a979f;background:#f0f3f5}button:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #6598b7;outline-offset:2px}.readout{background:#edf2f5;padding:11px 15px;border-left:4px solid #6c8797;font-weight:600}summary{cursor:pointer;font-weight:600}pre{font:14px/1.6 ui-monospace,SFMono-Regular,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;background:#edf2f5;padding:14px}.foot{font-size:14px;color:var(--muted)}.static{overflow:auto}.static svg{min-width:1050px}.static.witness svg{min-width:950px}@media(max-width:650px){main{padding:22px 12px 40px}h1{font-size:28px}section{padding:16px}select{max-width:100%}.figure:not(.static) svg{min-width:700px}}</style></head><body><main>
<div class="eyebrow">Q182 · READER VIEW</div><h1>What makes a required state unavoidable?</h1>
<p class="lead">Keep one complete native operation fixed while changing the laws that define the legal family. Use all lawful segment lengths to test what the family forces.</p>
<div class="legend"><p>One unit cell denotes one distinct native state. Within a labelled segment, p sends each label to the next and its last label back to its first. A d-unit segment returns after r applications exactly when d divides r.</p><p>Every lawful operation partitions the complete population into such segments. The palette lists every length up to the population size that divides every stated power. ★ marks lengths satisfying the requested state predicate; ○ marks the other lengths.</p><p>To ask whether the required state can be avoided, assemble the complete population using only ○ lengths. Unlabelled units count states in a possible operation; this assembly does not change the specimen. The full residual diagram shows every fitting choice at every reachable remainder. Row names identify equal remainders; a diagram row does not stand for one privileged history.</p></div>
<section><h2>1. The unchanged native specimen</h2><div class="figure" id="specimen"></div><p class="foot">Whole-segment order and the choice of a first label within a segment may change without changing these length tests. A drawn order is not an extra native law.</p></section>
<section><h2>2. Choose a scope and assemble its available lengths</h2><div class="controls"><label for="scope">Scope</label><select id="scope"></select></div><p>Choose any available ○ length. Gray units are already assigned; white units remain unfilled. Changing the scope resets this trial and keeps the original native specimen above fixed.</p><div class="figure" id="packing"></div><div class="controls" id="choices"></div><div class="controls"><button type="button" id="undo">Undo last segment</button><button type="button" id="reset">Reset assembly</button></div><p class="readout" id="remaining" aria-live="polite"></p><details><summary>Native source data</summary><pre id="native"></pre></details></section>
<section><h2>3. Complete choices for the selected scope</h2><p>Begin at R13. Each gray prefix is one permitted next segment; the arrow names the row for the remaining units. All fitting choices are present. Positive terminal rows leave units unfilled; row R0, if present, records exact completion.</p><div class="figure" id="certificate"></div></section>
<section><h2>4. Compare the three scopes at once</h2><p>The middle panel supplies one additional lawful operation. It demonstrates an available assembly; it is not a claim to enumerate that scope's operations. The operable panel above also exposes that scope's complete residual diagram.</p><div class="figure static">${draw.mainFigure(data)}</div></section>
<section><h2>5. Check which native state can serve as a witness</h2><div class="figure static witness">${draw.witnessFigure(data)}</div></section>
<p class="foot">The reader displays native data, exact unit lengths and complete assembly relations. It displays no producer search history or global verdict badge. No external resources are loaded.</p>
</main><script>window.Q182_READER_DATA=${json};</script><script>${source}</script></body></html>`;
}
async function main() {
  const data=assembleData();
  fs.writeFileSync(path.join(__dirname,'Q182-03-figure-data.json'),JSON.stringify(data,null,2)+'\n');
  fs.writeFileSync(path.join(__dirname,'Q182-03-reader.html'),html(data));
  const outputs=[['Q182-03-core-figure',draw.coreFigure(data)],['Q182-03-scope-figure',draw.mainFigure(data)],['Q182-03-witness-figure',draw.witnessFigure(data)]];
  const sharp=resolveSharp();
  if(!sharp)process.stderr.write('Optional sharp package unavailable; complete SVGs and HTML will still be written.\n');
  for(const [name,svg] of outputs){fs.writeFileSync(path.join(__dirname,name+'.svg'),svg);if(sharp)await sharp(Buffer.from(svg)).png().toFile(path.join(__dirname,name+'.png'));process.stdout.write(name+'.svg'+(sharp?' and '+name+'.png':'')+'\n');}
  process.stdout.write('Q182-03-reader.html\n');
}
if(require.main===module)main().catch(error=>{process.stderr.write(error.stack+'\n');process.exitCode=1;});
module.exports={assembleData,html};
