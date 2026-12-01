/* Exercise the JavaScript actually embedded in the delivered HTML. Node stdlib only. */
'use strict';
const fs=require('fs'), vm=require('vm'), assert=require('assert');
const file=process.argv[2] || 'Q85-explorer.html';
assert(fs.existsSync(file),'compiled offline explorer must exist');
const html=fs.readFileSync(file,'utf8');
const urls=html.match(/(?:https?:)?\/\/[^\s"'<>]+/g)||[];
assert(urls.every(u=>u==='http://www.w3.org/2000/svg'),'no external non-SVG URLs');
assert(!/<script[^>]+src=/i.test(html));
assert(!/<link[^>]+href=/i.test(html));
const json=html.match(/<script id="q85-data" type="application\/json">([\s\S]*?)<\/script>/);
assert(json,'embedded certificate data');
const script=html.match(/<script id="q85-code">([\s\S]*?)<\/script>/);
assert(script,'embedded semantic and event code');
const data=JSON.parse(json[1]);
class Element {
  constructor(tag='div',id=''){this.tagName=tag.toUpperCase();this.id=id;this.children=[];this.attributes={};this.listeners={};this.value='';this.textContent='';this.disabled=false;this.style={};this.dataset={};}
  appendChild(e){this.children.push(e);e.parentNode=this;return e;}
  append(...es){es.forEach(e=>this.appendChild(e));}
  replaceChildren(...es){this.children=[];this.append(...es);}
  setAttribute(k,v){this.attributes[k]=String(v);if(k==='id')this.id=String(v);}
  getAttribute(k){return this.attributes[k];}
  addEventListener(k,f){(this.listeners[k] ||= []).push(f);}
  dispatchEvent(e){e.target ||= this;e.currentTarget=this;(this.listeners[e.type]||[]).forEach(f=>f(e));return true;}
  getBoundingClientRect(){return {left:0,top:0,width:640,height:480};}
  setPointerCapture(){}
  releasePointerCapture(){}
  querySelectorAll(){return [];}
}
const ids={};for(const m of html.matchAll(/\bid="([^"]+)"/g))ids[m[1]]=new Element('div',m[1]);
ids['q85-data'].textContent=json[1];
const document={getElementById:id=>ids[id]||null,createElement:t=>new Element(t),createElementNS:(ns,t)=>new Element(t),addEventListener:()=>{}};
const context={document,console,BigInt,Math,JSON,Number,String,Array,Map,Set,Object,Error,RangeError,requestAnimationFrame:f=>f(),globalThis:null};context.globalThis=context;
vm.createContext(context);vm.runInContext(script[1],context,{filename:'embedded-explorer.js'});
const E=context.Q85;assert(E,'exported semantic API');
let rationalCases=0,foldCases=0,groupCases=0,weightCases=0,peelCases=0,invariantCases=0,eventCases=0;
const plain=x=>JSON.parse(JSON.stringify(x));
const vstr=v=>Array.from(v,x=>E.R.of(x).toString());
const sorted=v=>v.map(x=>JSON.stringify(x)).sort();
assert.strictEqual(E.R.of('-6/8').toString(),'-3/4');rationalCases++;
assert.strictEqual(E.R.of('0.125').toString(),'1/8');rationalCases++;
assert.strictEqual(E.R.of('1/3').add(E.R.of('2/3')).toString(),'1');rationalCases++;
assert.throws(()=>E.R.of('1/0'));rationalCases++;
for(const root of data.roots){
  for(const f of root.folds){const got=E.fold(root,f.point);assert.deepStrictEqual(vstr(got.point),vstr(f.folded));assert(got.point.every(x=>x.cmp(0)>=0));foldCases++;}
  for(const g of root.group){const p=E.matVec(g.matrix,root.cartan.map(()=>1));const state=E.describePoint(root,p);assert.deepStrictEqual(plain(state.signs),g.signs);assert.strictEqual(state.separating,g.length);assert.strictEqual(state.chamber,g.word.join(' ')||'e');groupCases++;}
  for(const w of root.weights){const state=E.weightState(w);assert.strictEqual(state.dimension,w.dimension);assert.deepStrictEqual(sorted(state.extremal),sorted(w.orbit));for(const e of w.character){assert.strictEqual(E.weightAt(w,e.weight),e.mult);weightCases++;}}
  for(const t of root.tensors){let prev=t.character;for(let step=0;step<=t.peel.length;step++){const state=E.tensorState(t,step);const wanted=step===0?t.character:t.peel[step-1].remaining;assert.deepStrictEqual(plain(state.character),wanted);assert.strictEqual(state.remainingDimension,wanted.reduce((s,e)=>s+e.mult,0));if(step===t.peel.length)assert.strictEqual(state.remainingDimension,0);prev=wanted;peelCases++;}}
}
for(const inv of data.invariants){for(const p of [[0,0],[1,0],[2,1],['1/3','-2/5']]){if(inv.input.generators[0].length!==2)continue;const a=E.invariantState(inv,p);assert(a.relations.every(x=>x==='0'));for(const g of inv.group){const b=E.invariantState(inv,E.matVec(g,p));assert.deepStrictEqual(plain(a.values),plain(b.values));}invariantCases++;}}
const app=E.app;assert(app,'actual mount executed');
for(let i=0;i<data.roots.length;i++){
  ids['system-select'].value=String(i);ids['system-select'].dispatchEvent({type:'change'});eventCases++;assert.strictEqual(app.snapshot().rootId,data.roots[i].id);
  const inputs=ids['coordinate-inputs'].children.filter(c=>c.tagName==='LABEL').map(l=>l.children.find(c=>c.tagName==='INPUT'));
  assert.strictEqual(inputs.length,data.roots[i].cartan.length);
  inputs[0].value='-3/2';inputs[0].dispatchEvent({type:'change'});eventCases++;assert.strictEqual(app.snapshot().point[0],'-3/2');
  const before=app.snapshot().point;const b=ids['reflect-controls'].children[0];b.dispatchEvent({type:'click'});eventCases++;
  const after=E.reflect(data.roots[i],0,before);assert.deepStrictEqual(app.snapshot().point,vstr(after));
  ids['chamber-svg'].dispatchEvent({type:'pointerdown',clientX:380,clientY:120,pointerId:1,preventDefault(){}});eventCases++;
  const downPoint=plain(app.snapshot().point);
  for(let repeat=0;repeat<3;repeat++){ids['chamber-svg'].dispatchEvent({type:'pointermove',clientX:380,clientY:120,pointerId:1,preventDefault(){}});eventCases++;assert.deepStrictEqual(plain(app.snapshot().point),downPoint,'stationary pointer must preserve the exact point');}
  assert.notDeepStrictEqual(downPoint,vstr(after),'pointer must move semantic state');
  ids['chamber-svg'].dispatchEvent({type:'pointermove',clientX:125,clientY:310,pointerId:1,preventDefault(){}});eventCases++;
  ids['chamber-svg'].dispatchEvent({type:'pointerup',clientX:125,clientY:310,pointerId:1,preventDefault(){}});eventCases++;
  const snap=app.snapshot(),want=E.fold(data.roots[i],snap.point);assert.deepStrictEqual(snap.folded,vstr(want.point));
  if(data.roots[i].tensors.length){ids['tensor-select'].value='0';ids['tensor-select'].dispatchEvent({type:'change'});eventCases++;ids['peel-step'].value=String(data.roots[i].tensors[0].peel.length);ids['peel-step'].dispatchEvent({type:'input'});eventCases++;assert.strictEqual(app.snapshot().remainingDimension,0);}
  else {assert(ids['peel-step'].disabled,'system without tensors must disable peeling');assert(ids['peel-next'].disabled);}
}
for(let i=0;i<data.invariants.length;i++){ids['quotient-select'].value=String(i);ids['quotient-select'].dispatchEvent({type:'change'});eventCases++;ids['quotient-x'].value='2';ids['quotient-y'].value='1';ids['quotient-x'].dispatchEvent({type:'change'});eventCases++;assert(app.snapshot().invariant.relations.every(x=>x==='0'));}
// Invalid editor text must preserve the last valid semantic state.
if(data.roots.length){const before=app.snapshot().point;const input=ids['coordinate-inputs'].children[0].children.find(c=>c.tagName==='INPUT');input.value='1/0';input.dispatchEvent({type:'change'});eventCases++;assert.deepStrictEqual(app.snapshot().point,before);assert(ids['error-message'].textContent.length>0);}
function finiteGeometry(e){for(const [key,value] of Object.entries(e.attributes)){if(['cx','cy','r','x','y','x1','x2','y1','y2','points'].includes(key))assert(!/NaN|Infinity/.test(value),'finite SVG '+key+'='+value);}for(const child of e.children)finiteGeometry(child);}
for(const id of ['chamber-svg','weight-svg','quotient-svg'])finiteGeometry(ids[id]);
console.log(JSON.stringify({ok:true,roots:data.roots.length,quotients:data.invariants.length,rationalCases,foldCases,groupCases,weightCases,peelCases,invariantCases,eventCases,externalUrls:0}));
