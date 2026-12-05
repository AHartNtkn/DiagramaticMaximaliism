'use strict';
const fs=require('fs');
const path=require('path');
const vm=require('vm');
const assert=require('assert/strict');
const drawing=require('./Q182-02-reader.js');
const build=require('./Q182-02-build-figures.cjs');
const data=JSON.parse(fs.readFileSync(path.join(__dirname,'Q182-02-figure-data.json'),'utf8'));
let checks=0;
function equal(a,b,message){assert.deepEqual(a,b,message);checks++;}
function ok(value,message){assert.ok(value,message);checks++;}
function nativeMap(map,value) {
  if(map.values) return map.values[String(value)];
  if(map.formula&&map.formula.kind==='piecewise_translation') {
    const piece=map.formula.pieces.find(([lo,hi])=>value>=lo&&(hi===null||value<hi));
    assert.ok(piece,'Native formula covers input');return value+piece[2];
  }
  throw Error('Unsupported source map in reader check.');
}
function nativeWord(scene,word,value) {
  return [...word].reverse().reduce((state,name)=>nativeMap(scene.native.source_maps[name],state),value);
}
function nativeStep(scene,value) {
  if(drawing.isSplit(scene))return nativeWord(scene,[...scene.native.g_word,...scene.native.f_word],value);
  return scene.native.source_table[String(value)];
}
const endpointChecks=[];
for(const scene of data.scenarios) {
  const before=JSON.stringify(scene.points);
  for(const point of scene.points) {
    if(drawing.isSplit(scene)) {
      equal(String(nativeWord(scene,scene.native.f_word,point.id)),String(point.column),scene.id+' native column');
      const anchor=nativeWord(scene,scene.native.g_word,point.column);
      equal(String(anchor)===String(point.id),Boolean(point.selected),scene.id+' native star');
    }
    for(const count of [0,1,2,3,9]) {
      const trace=drawing.trajectory(scene,point.id,count);
      let expected=point.id;
      for(let j=1;j<=count;j++){expected=nativeStep(scene,expected);equal(String(trace[j].id),String(expected),scene.id+' endpoint from native source');}
      equal(trace.length,count+1,'Trace has one initial state and one state per application');
    }
  }
  equal(JSON.stringify(scene.points),before,'Native point marks are immutable');
  const svg=(drawing.isSplit(scene)?drawing.splitSvg:drawing.cycleSvg)(scene,{trace:drawing.trajectory(scene,drawing.defaultStart(scene),1),progress:1});
  equal((svg.match(/data-state=/g)||[]).length,scene.points.length,'Exactly one selectable mark per displayed native state');
  const src=drawing.sourceText(scene);
  ok(!/\b(?:verdict|counterexample|proved|refuted)\b/i.test(src),'Native-source text does not print a producer verdict');
  endpointChecks.push({id:scene.id,displayed_states:scene.points.length,counts:[0,1,2,3,9],status:'pass'});
}
const json=JSON.stringify(data);
for(const prohibited of ['audit_only_native_witness','producer_verdict','target_result','gf_table'])ok(!json.includes(prohibited),'Reader source excludes '+prohibited);
const html=build.html(data);
ok(!/<script[^>]+src=|<link[^>]+href=|fetch\(/i.test(html),'Reader HTML has no external dependency');
for(const prefix of ['split','composite','cycle']) for(const name of ['section','scene','state','count','run','reset','figure','record','source','question','census'])ok(html.includes(`id="${prefix}-${name}"`),'Required controller element exists');

// Exercise the actual browser controller against its minimal DOM contract.
// This is a controller test; it is not a browser layout or accessibility audit.
class Element {
  constructor(id,value=''){this.id=id;this.value=value;this.textContent='';this.handlers=new Map();this.hidden=false;this._html='';}
  set innerHTML(value){this._html=value;if(/<option/.test(value)){const options=[...value.matchAll(/<option value="([^"]*)"([^>]*)>/g)];if(!options.some(m=>m[1]===this.value))this.value=(options.find(m=>m[2].includes('selected'))||options[0]||['',''])[1];}}
  get innerHTML(){return this._html;}
  addEventListener(type,handler){this.handlers.set(type,handler);}
  fire(type,event={}){const handler=this.handlers.get(type);assert.ok(handler,`${this.id} event ${type}`);handler(event);}
}
const elements=new Map();
for(const match of html.matchAll(/id="([^"]+)"/g))elements.set(match[1],new Element(match[1]));
for(const prefix of ['split','composite','cycle'])elements.get(prefix+'-count').value=prefix==='cycle'?'9':'1';
const documentHandlers=new Map();
const doc={hidden:false,getElementById:id=>{assert.ok(elements.has(id),'Element exists: '+id);return elements.get(id);},addEventListener:(type,handler)=>documentHandlers.set(type,handler)};
let frameId=0,now=0;const pendingFrames=new Map();
const context={document:doc,window:{Q182_READER_DATA:data},requestAnimationFrame:fn=>{const id=++frameId;pendingFrames.set(id,fn);return id;},cancelAnimationFrame:id=>pendingFrames.delete(id)};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,'Q182-02-reader.js'),'utf8'),context,{filename:'Q182-02-reader.js'});
const el=id=>elements.get(id);
function change(id,value){el(id).value=String(value);el(id).fire('change');}
function animate(prefix) {
  el(prefix+'-run').fire('click');let limit=100;
  while(pendingFrames.size&&limit--){const batch=[...pendingFrames];pendingFrames.clear();for(const [,fn] of batch)fn(now);now+=650;}
  ok(limit>0,'Animation terminates');
}
equal(el('split-record').textContent,'0: 0','Initial finite probe');
animate('split');equal(el('split-record').textContent,'0: 0  →  1: 0','Equal finite probe');
change('split-scene',1);animate('split');equal(el('split-record').textContent,'0: 0  →  1: 2','Changed finite probe');
change('split-count',2);animate('split');equal(el('split-record').textContent,'0: 0  →  1: 2  →  2: 2','Second reading');
ok(el('split-question').textContent.includes('first and second destinations'),'Question changes with application count');
change('split-scene',2);change('split-count',1);animate('split');equal(el('split-record').textContent,'0: 0  →  1: 1','Infinite native probe');
ok(el('split-census').textContent.includes('No finite census'),'Infinite census is open');
change('composite-scene',1);animate('composite');equal(el('composite-record').textContent,'0: b2  →  1: b1','Composite word probe');
ok(el('composite-source').textContent.includes('r: B → D'),'Primitive native tables remain inspectable');
animate('cycle');ok(el('cycle-record').textContent.endsWith('9: cedar'),'Original nine-step endpoint');
change('cycle-scene',1);animate('cycle');ok(el('cycle-record').textContent.endsWith('9: fern'),'Changed nine-step endpoint');
change('cycle-state','moss');animate('cycle');ok(el('cycle-record').textContent.endsWith('9: moss'),'Changed fixed native value');
const mark={getAttribute:()=> 'fern'};
el('cycle-figure').fire('click',{target:{closest:()=>mark}});equal(el('cycle-state').value,'fern','Mark click selects native state');
let prevented=false;
el('cycle-figure').fire('keydown',{key:'Enter',preventDefault:()=>{prevented=true;},target:{closest:()=>({getAttribute:()=> 'cedar'})}});
ok(prevented,'Keyboard selection consumes Enter');equal(el('cycle-state').value,'cedar','Keyboard selects native state');
el('cycle-run').fire('click');ok(pendingFrames.size>0,'Run schedules animation');
doc.hidden=true;documentHandlers.get('visibilitychange')();equal(pendingFrames.size,0,'Hidden document stops animation');
el('cycle-reset').fire('click');equal(el('cycle-record').textContent,'0: cedar','Reset restores selected native state');
const report={status:'pass',assertions:checks,reader_scenes:data.scenarios.length,endpoint_checks:endpointChecks,controller_contract:'Initialization, input/state/count changes, run/reset, click/keyboard selection, native-source disclosure and hidden-page cancellation exercised.',visual_check:'SVGs rasterized to PNG and visually inspected. No real browser runtime or browser layout/accessibility audit was performed.'};
fs.writeFileSync(path.join(__dirname,'Q182-02-reader-checks.json'),JSON.stringify(report,null,2)+'\n');
process.stdout.write(JSON.stringify(report,null,2)+'\n');
