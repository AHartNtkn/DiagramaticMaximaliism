#!/usr/bin/env node
/** Exact runtime agreement and real offline browser event tests. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import vm from 'node:vm';

const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
assert.ok(fs.existsSync(path.join(here, 'runtime.js')), 'exact runtime has not been implemented');
const Q61 = require('./runtime.js');
const algebra = {id:'fixture-algebra',title:'Two exact operations',kind:'algebra',layout_enabled:true,
  tables:[{name:'C3',cells:[[0,1,2],[1,2,0],[2,0,1]]},{name:'Left projection',cells:[[0,0,0],[1,1,1],[2,2,2]]}]};
const order = {id:'fixture-order',title:'Four-point circle',kind:'order',n:4,
  relations:[[0,2],[0,3],[1,2],[1,3]],editable_pairs:[[0,2],[0,3],[1,2],[1,3]],layout_enabled:true};
const probability = {id:'fixture-probability',title:'Binary probability fiber',kind:'probability',layout_enabled:true};
const mechanical = {id:'fixture-mechanical',title:'Double well',kind:'mechanical',a:'1',b:'1',layout_enabled:true};
const polynomial = {id:'fixture-polynomial',title:'Exact polynomial path',kind:'polynomial_path',domain:['-1','1'],initial:'0',
  points:[{id:'A',x:['-1'],y:['0']},{id:'B',x:['0'],y:['0']},{id:'C',x:['1'],y:['0','1']}],
  predicates:[{id:'straight',type:'collinear',points:['A','B','C']}],task:{predicate:'straight'},layout_enabled:false};

let state=Q61.initial(algebra);
assert.deepEqual(state,{base:0,edit:null,order:[0,1,2],layout:'0'});
assert.deepEqual(Q61.observe(algebra,state),{table:[[0,1,2],[1,2,0],[2,0,1]],identity:0,left_cancel:true,right_cancel:true,
  associative:true,assoc_witness:null,left_collision:null,right_collision:null,translations:[[0,1,2],[1,2,0],[2,0,1]],order:[0,1,2],layout:'0'});
state=Q61.step(algebra,state,{type:'edit',row:0,col:1,value:0});
assert.deepEqual(Q61.observe(algebra,state).left_collision,[0,0,1,0]);
state=Q61.step(algebra,state,{type:'edit',row:1,col:1,value:1});
assert.deepEqual(Q61.observe(algebra,state).table,[[0,1,2],[1,1,0],[2,0,1]],'second edit must replace the first diagnostic edit');
const swapped=Q61.step(algebra,state,{type:'swap',a:0,b:1});
assert.deepEqual(Q61.observe(algebra,swapped).table,[[0,1,2],[1,1,0],[2,0,1]],'display reordering must not edit the operation');
assert.deepEqual(swapped.order,[1,0,2]);
assert.throws(()=>Q61.step(algebra,state,{type:'layout',value:'10000000000000000000000000000000001/10000000000000000000000000000000000'}));

state=Q61.initial(order);
assert.deepEqual(Q61.observe(order,state).betti,[1,1]);
assert.deepEqual(Q61.observe(order,state).beats,[]);
assert.throws(()=>Q61.step(order,state,{type:'collapse',point:0}));
state=Q61.step(order,state,{type:'toggle',a:0,b:2});
assert.deepEqual(Q61.observe(order,state).betti,[1]);
assert.ok(Q61.observe(order,state).beats.length>0);
const chain={...order,n:3,relations:[[0,1],[1,2]],editable_pairs:[[0,1],[1,2]]};
assert.deepEqual(Q61.step(chain,Q61.initial(chain),{type:'collapse',point:1}).edges,[[0,2]],'collapse must preserve induced comparabilities');

state=Q61.initial(probability);
assert.deepEqual(Q61.observe(probability,state).probabilities,['1/4','0','0','1/4','0','1/4','1/4','0']);
const refPairs=Q61.observe(probability,state).pairs;
for(const value of ['-1','-1/3','0','1/3','1']){
 const o=Q61.observe(probability,Q61.step(probability,state,{type:'fiber',value}));
 assert.deepEqual(o.pairs,refPairs);
 assert.equal(o.interaction_sign,value==='0'?0:-1);
}
assert.deepEqual(Q61.observe(probability,Q61.step(probability,state,{type:'copy',value:'1'})).probabilities,['1/2','0','0','0','0','0','0','1/2']);

state=Q61.initial(mechanical);
assert.deepEqual(Q61.observe(mechanical,state),{energy:'-1/8',gamma:'0',q:'1',sheet:1,p_squared:'1/4',marker_valid:true,
 level_type:'two_loops',well_type:'center',flow_conserves:true,energy_derivative:'0',layout:'0'});
assert.throws(()=>Q61.step(mechanical,state,{type:'phase',q:'-1',sheet:1}),'forbidden gap cannot be skipped by an endpoint-only phase drag');
assert.throws(()=>Q61.step(mechanical,state,{type:'phase',q:'1',sheet:-1}),'sheet cannot change away from a turning point');
assert.equal(Q61.observe(mechanical,Q61.step(mechanical,state,{type:'damping',value:'3'})).well_type,'node');
assert.equal(Q61.observe(mechanical,Q61.step(mechanical,state,{type:'energy',value:'-1'})).marker_valid,false);
const dampedTurning=Q61.step(mechanical,Q61.step(mechanical,state,{type:'energy',value:'-1/4'}),{type:'damping',value:'3'});
assert.equal(Q61.observe(mechanical,dampedTurning).energy_derivative,'0');
assert.equal(Q61.observe(mechanical,dampedTurning).flow_conserves,false,'zero instantaneous derivative at a turning point does not imply contour invariance');

state=Q61.initial(polynomial);
assert.equal(Q61.observe(polynomial,state).task,true);
assert.equal(Q61.observe(polynomial,Q61.step(polynomial,state,{type:'parameter',value:'1/10000000000000000000000000000000000'})).task,false);
assert.throws(()=>Q61.step(polynomial,state,{type:'parameter',value:'2'}));
const degenerate={...polynomial,predicates:[{id:'straight',type:'parallel',segments:[['A','A'],['A','C']]}]};
assert.equal(Q61.observe(degenerate,Q61.initial(degenerate)).task,false,'zero-length segments have no parallel direction');
const specialId={...polynomial,predicates:[{id:'__proto__',type:'collinear',points:['A','B','C']}],task:{predicate:'__proto__'}};
assert.equal(Q61.observe(specialId,Q61.initial(specialId)).task,true,'all declared string identifiers are data, including JavaScript prototype names');
assert.deepEqual(Q61.observe(specialId,Q61.initial(specialId)).predicates,JSON.parse('{"__proto__":true}'));
for(const spec of [algebra,order,probability,mechanical,polynomial]){
 assert.throws(()=>Q61.initial({...spec,unexpected:true}),'unrecognized source fields must fail closed');
 assert.throws(()=>Q61.initial({...spec,id:''}),'source IDs must be nonempty strings');
 assert.throws(()=>Q61.initial({...spec,title:''}),'source titles must be nonempty strings');
 assert.throws(()=>Q61.observe(spec,{...Q61.initial(spec),unexpected:true}),'unrecognized state fields must fail closed');
 assert.throws(()=>Q61.step(spec,Q61.initial(spec),{type:'reset',unexpected:true}),'unrecognized action fields must fail closed');
 const action=spec.kind==='polynomial_path'?'parameter':spec.kind==='mechanical'?'energy':spec.kind==='probability'?'fiber':'layout';
 for(const value of ['0.25','1e-3',0,'1/01','\u00850','\ufeff0','\u00a00'])assert.throws(()=>Q61.step(spec,Q61.initial(spec),{type:action,value}),'only exact integer/fraction strings with ASCII whitespace are admitted');
}
assert.throws(()=>Q61.observe(algebra,{...Q61.initial(algebra),order:[0,0,2]}),'display order must be a permutation');
assert.throws(()=>Q61.observe(order,{...Q61.initial(order),edges:[[2,0]]}),'generators must preserve the fixed linear extension');
assert.throws(()=>Q61.observe(probability,{...Q61.initial(probability),u:'2/2'}),'state rationals must be canonical');
const emptyPointId={...polynomial,points:polynomial.points.map(p=>({...p,id:p.id==='A'?'':p.id})),predicates:[{id:'straight',type:'collinear',points:['','B','C']}]};
assert.throws(()=>Q61.initial(emptyPointId),'point identifiers must be nonempty even when every selector agrees');
const emptyPredicateId={...polynomial,predicates:[{id:'',type:'collinear',points:['A','B','C']}],task:{predicate:''}};
assert.throws(()=>Q61.initial(emptyPredicateId),'predicate identifiers must be nonempty even when the task agrees');

const files=[];
function collect(p){
 if(!fs.existsSync(p))throw new Error(`Missing certificate input: ${p}`);
 if(fs.statSync(p).isDirectory()){for(const n of fs.readdirSync(p).sort())collect(path.join(p,n));}
 else if(p.endsWith('.json')){let data;try{data=JSON.parse(fs.readFileSync(p,'utf8'));}catch{return;}if(data.schema==='q61/1')files.push([p,data]);}
}
for(const p of process.argv.slice(2).filter(p=>!p.startsWith('--')))collect(path.resolve(p));
let replaySteps=0;
for(const [name,cert]of files){
 let s=Q61.initial(cert.source);
 assert.deepEqual(s,cert.initial_state,`${name}: initial state mismatch`);
 for(const item of cert.replay){
  s=Q61.step(cert.source,s,item.action);
  assert.deepEqual(s,item.state,`${name}: state after ${JSON.stringify(item.action)}`);
  assert.deepEqual(Q61.observe(cert.source,s),item.observation,`${name}: observation after ${JSON.stringify(item.action)}`);
  replaySteps++;
 }
}

const fixtures=[algebra,order,probability,mechanical,polynomial].map(source=>({schema:'q61/1',source,
 initial_state:Q61.initial(source),analysis:{laws:[],strata:[],exposure:[],synchronization:{},scope:{}},replay:[]}));
fixtures.find(c=>c.source.kind==='probability').analysis.exposure={catalogue:[{id:'joint_reference_reflection',witness:[{type:'fiber',value:'-1'}]}]};
// A hand-derived algebraic event: t²−2 has one root in (7/5,3/2), and
// (t²−2)² is positive at every rational snapshot but zero at that root.
const irrationalRoot={rational:null,interval:['7/5','3/2']};
const irrationalSpec={id:'fixture-irrational',title:'Irrational event passage',kind:'polynomial_path',layout_enabled:false,domain:['0','2'],initial:'0',
 points:[{id:'A',x:['0'],y:['0']},{id:'B',x:['1'],y:['0']},{id:'C',x:['0'],y:['4','0','-4','0','1']}],
 predicates:[{id:'above',type:'orientation',points:['A','B','C'],relation:'positive'},{id:'fixed',type:'coincident',points:['A','A']}],task:{predicate:'fixed'}};
fixtures.push({schema:'q61/1',source:irrationalSpec,initial_state:{t:'0'},analysis:{
 derived:{polynomial:['-2','0','1'],sturm:[['-2','0','1'],['0','2'],['2']],roots:[irrationalRoot],cells:[{kind:'point',location:irrationalRoot,truth:[false,true]}]},
 strata:{jumps:[{parameter:irrationalRoot,predicates:['above']}]},
 exposure:{catalogue:[{id:'above',witness:{actions:[{type:'parameter',value:'3/2'}],at:{polynomial:['-2','0','1'],root:irrationalRoot}}}]}},replay:[]});

// This DOM double implements tree/query/event interfaces, not mathematical behavior.
// All gestures below execute the listeners registered by the delivered runtime.
const unescape=s=>s.replace(/&(?:amp|lt|gt|quot|#39);/g,x=>({'&amp;':'&','&lt;':'<','&gt;':'>','&quot;':'"','&#39;':"'"}[x]));
class Element {
 constructor(tag,attributes={},doc=null){this.tagName=tag.toUpperCase();this.attributes=attributes;this.ownerDocument=doc;this.children=[];this.parentElement=null;this.listeners={};this._text='';this._value=undefined;}
 get id(){return this.attributes.id||'';}
 getAttribute(name){return this.attributes[name]??null;}
 get type(){return this.attributes.type||'';}
 get dataset(){return Object.fromEntries(Object.entries(this.attributes).filter(([k])=>k.startsWith('data-')).map(([k,v])=>[k.slice(5).replace(/-([a-z])/g,(_,c)=>c.toUpperCase()),v]));}
 get value(){if(this._value!==undefined)return this._value;if(this.tagName==='SELECT'){const options=this.children.filter(c=>c.tagName==='OPTION');const o=options.find(c=>'selected'in c.attributes)||options[0];return o?(o.attributes.value??o.textContent):'';}return this.attributes.value||'';}
 set value(v){this._value=String(v);}
 get textContent(){return this._text+this.children.map(c=>c.textContent).join('');}
 set textContent(s){this._text=String(s);this.children=[];}
 set innerHTML(html){
  this.children=[];this._text='';const stack=[this];
  const tags=/<\/?([a-z][\w:-]*)\b([^>]*?)\/?\s*>|([^<]+)/gi;let m;
  while((m=tags.exec(html))){
   if(m[3]){stack.at(-1)._text+=unescape(m[3]);continue;}
   const tag=m[1].toLowerCase();
   if(m[0][1]==='/'){for(let i=stack.length-1;i>0;i--)if(stack[i].tagName===tag.toUpperCase()){stack.length=i;break;}continue;}
   const attrs={};const ar=/([^\s=]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g;let a;
   while((a=ar.exec(m[2])))attrs[a[1]]=unescape(a[2]??a[3]??a[4]??'');
   const el=new Element(tag,attrs,this.ownerDocument);el.parentElement=stack.at(-1);el.parentElement.children.push(el);
   if(!['input','br','hr','meta','link','img'].includes(tag)&&!m[0].endsWith('/>'))stack.push(el);
  }
 }
 matches(selector){return selector.split(',').some(part=>{
  part=part.trim();const tag=part.match(/^[a-z][\w-]*/i);if(tag&&this.tagName!==tag[0].toUpperCase())return false;
  const id=part.match(/#([\w-]+)/);if(id&&this.id!==id[1])return false;
  for(const m of part.matchAll(/\.([\w-]+)/g))if(!(this.attributes.class||'').split(/\s+/).includes(m[1]))return false;
  for(const m of part.matchAll(/\[([^\]=]+)(?:=['"]?([^\]'"\s]+)['"]?)?\]/g))if(!(m[1]in this.attributes)||(m[2]!==undefined&&this.attributes[m[1]]!==m[2]))return false;
  return true;
 });}
 closest(selector){let el=this;while(el){if(el.matches(selector))return el;el=el.parentElement;}return null;}
 contains(el){while(el){if(el===this)return true;el=el.parentElement;}return false;}
 querySelectorAll(selector){
  const parts=selector.trim().split(/\s+/),out=[];
  const visit=el=>{for(const c of el.children){let ok=c.matches(parts.at(-1)),p=c.parentElement;for(let i=parts.length-2;ok&&i>=0;i--){while(p&&!p.matches(parts[i]))p=p.parentElement;if(!p)ok=false;else p=p.parentElement;}if(ok)out.push(c);visit(c);}};visit(this);return out;
 }
 querySelector(selector){return this.querySelectorAll(selector)[0]||null;}
 addEventListener(type,fn){(this.listeners[type]||(this.listeners[type]=[])).push(fn);}
 dispatchEvent(event){if(!event.target)event.target=this;for(const fn of this.listeners[event.type]||[])fn(event);if(event.bubbles&&this.parentElement)this.parentElement.dispatchEvent(event);else if(event.bubbles&&this.ownerDocument)this.ownerDocument.dispatchEvent(event);return true;}
 get viewBox(){const p=(this.attributes.viewBox||'0 0 600 300').split(/\s+/).map(Number);return {baseVal:{x:p[0],y:p[1],width:p[2],height:p[3]}};}
 getBoundingClientRect(){const v=this.viewBox.baseVal;return {left:0,top:0,x:0,y:0,width:v.width,height:v.height};}
 setPointerCapture(){}
}
class Document {
 constructor(){this.listeners={};this.root=new Element('div',{id:'q61-root'},this);this.certificate=new Element('script',{id:'q61-certificate'},this);}
 getElementById(id){if(id==='q61-root')return this.root;if(id==='q61-certificate')return this.certificate;return this.root.querySelector(`#${id}`);}
 addEventListener(type,fn){(this.listeners[type]||(this.listeners[type]=[])).push(fn);}
 dispatchEvent(event){for(const fn of this.listeners[event.type]||[])fn(event);}
}
const event=(type,extra={})=>({type,bubbles:true,preventDefault(){this.defaultPrevented=true;},...extra});
const native=x=>JSON.parse(JSON.stringify(x));
function compile(cert){return execFileSync('python3',['-c','import json,sys; from compile_html import render; print(render(json.load(sys.stdin)))'],{cwd:here,input:JSON.stringify(cert),encoding:'utf8',maxBuffer:8*1024*1024});}
function assertPaneAgreement(doc,spec,observation){
 if(spec.kind==='probability'){
  const rendered=doc.root.querySelectorAll('.marginals tbody tr').map(row=>row.querySelectorAll('td').map(cell=>cell.textContent));
  assert.deepEqual(rendered,native(observation.pairs),'rendered pairwise-marginal pane is not the canonical-state projection');
 }
}
let domPages=0,domEvents=0;
for(const cert of [...fixtures,...files.map(([,c])=>c)]){
 const doc=new Document(),html=compile(cert),scripts=[...html.matchAll(/<script(?: [^>]*)?>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
 assert.equal(scripts.length,3,'compiled document must embed data, runtime, and bootstrap');
 doc.certificate.textContent=scripts[0];
 const context={document:doc,console};context.window=context;vm.createContext(context);
 vm.runInContext(scripts[1],context,{timeout:10000});vm.runInContext(scripts[2],context,{timeout:10000});
 const app=context.q61App,get=id=>{const el=doc.getElementById(id);assert.ok(el,`${cert.source.id}: missing bound element ${id}`);return el;};
 const fire=(id,type,extra={})=>{get(id).dispatchEvent(event(type,extra));domEvents++;};
 const typeExact=(id,value)=>{get(id).value=value;fire(id,'keydown',{key:'Enter'});};
 const pointer=(id,x,y)=>{fire(id,'pointerdown',{pointerId:17});doc.dispatchEvent(event('pointermove',{pointerId:17,clientX:x,clientY:y}));doc.dispatchEvent(event('pointerup',{pointerId:17}));domEvents+=2;};
 assert.deepEqual(native(app.getState()),cert.initial_state);
 assertPaneAgreement(doc,cert.source,app.getObservation());
 assert.ok(doc.root.querySelectorAll('#q61-panes .pane').length>=2);
 if(cert.source.layout_enabled){
  typeExact('q61-layout-input','1/3');assert.equal(app.getState().layout,'1/3');
  get('q61-layout-range').value='75';fire('q61-layout-range','input');assert.equal(app.getState().layout,'3/4');
  pointer('q61-layout-handle',57.5,40);assert.equal(app.getState().layout,'-1/2');
 }
 fire('q61-reset','click');assert.deepEqual(native(app.getState()),cert.initial_state);
 if(cert.source.id==='fixture-algebra'){
  typeExact('q61-cell-0-1','0');assert.deepEqual(native(app.getObservation().left_collision),[0,0,1,0]);
  const rows=doc.root.querySelectorAll('[data-row]');rows[0].dispatchEvent(event('dragstart'));rows[2].dispatchEvent(event('drop'));domEvents+=2;
  assert.deepEqual(native(app.getState().order),[2,1,0]);
  assert.deepEqual(native(app.getObservation().table),[[0,0,2],[1,2,0],[2,0,1]]);
 }else if(cert.source.id==='fixture-order'){
  fire('q61-toggle-0-2','click');assert.deepEqual(native(app.getObservation().betti),[1]);
  fire('q61-collapse-0-up','click');assert.deepEqual(native(app.getState().active),[1,2,3]);
 }else if(cert.source.id==='fixture-probability'){
  typeExact('q61-fiber-input','-1/3');assert.deepEqual(native(app.getObservation().pairs),refPairs);
  pointer('q61-probability-handle',300,130);assert.equal(app.getState().u,'0');
  typeExact('q61-copy-input','1');assert.equal(app.getObservation().interaction_sign,1);
  assertPaneAgreement(doc,cert.source,app.getObservation());
  assert.match(get('q61-status').textContent,/uniform/);
  const denominator=10n**400n;
  typeExact('q61-fiber-input',`${denominator-1n}/${denominator}`);
  const infoMarker=get('q61-information-svg').querySelector('.marker');
  assert.ok(Math.abs(Number(infoMarker.attributes.cy)-60)<0.001,'rendering a bounded ratio of huge integers must not produce a false entropy coordinate');
  assert.match(get('q61-information-mode').textContent,/read.only/i);
  assert.equal(get('q61-information-svg').querySelector('[data-drag]'),null,'the noninjective information projection has no inverse drag');
  typeExact('q61-layout-input','1');fire('q61-witness-0','click');
  assert.deepEqual(native(app.getState()),{arm:'fiber',u:'-1',layout:'0'},'an array witness must replay from its certified initial state');
 }else if(cert.source.id==='fixture-mechanical'){
  for(const [id,key,want1,want2] of [['q61-energy-range','energy','-4/25','21/50'],['q61-damping-range','gamma','1','3']]){
   const oldRange=get(id);
   fire(id,'pointerdown',{pointerId:29,clientX:120,clientY:10});
   doc.dispatchEvent(event('pointermove',{pointerId:29,clientX:120,clientY:10}));domEvents++;
   assert.equal(app.getState()[key],want1,'range pointer motion must commit through the dispatcher');
   assert.notEqual(get(id),oldRange,'the test must continue after the original range was replaced');
   doc.dispatchEvent(event('pointermove',{pointerId:29,clientX:360,clientY:10}));domEvents++;
   assert.equal(app.getState()[key],want2,'range dragging must survive consecutive redraws');
   doc.dispatchEvent(event('pointerup',{pointerId:29}));domEvents++;
  }
  fire('q61-reset','click');
  get('q61-q-input').value='-1';fire('q61-phase-apply','click');
  assert.equal(app.getState().q,'1');assert.match(get('q61-status').textContent,/Refused/);
  pointer('q61-phase-handle',55+515*2.9/4,150);assert.equal(app.getState().q,'9/10');assert.equal(app.getState().sheet,1);
  typeExact('q61-damping-input','3');assert.match(get('q61-status').textContent,/crosses/);
  typeExact('q61-energy-input','-1/4');
  assert.equal(app.getObservation().level_type,'two_points');
  assert.ok(get('q61-level-point-left'));assert.ok(get('q61-level-point-right'));
 }else if(cert.source.id==='fixture-polynomial'){
  typeExact('q61-parameter-input','1/2');assert.equal(app.getObservation().task,false);
  pointer('q61-parameter-handle',300,42);assert.equal(app.getObservation().task,true);
 }else if(cert.source.id==='fixture-irrational'){
  typeExact('q61-parameter-input','2');
  assert.equal(app.getObservation().predicates.above,true,'the rational endpoint remains above');
  assert.match(get('q61-status').textContent,/certified event/i);
  assert.match(get('q61-status').textContent,/above=false/,'event feedback must report truth at the algebraic root');
  assert.match(get('q61-status').textContent,/7\/5.*3\/2/);
  typeExact('q61-parameter-input','0');typeExact('q61-parameter-input','1');
  assert.doesNotMatch(get('q61-status').textContent,/certified event/i,'a path not spanning the root interval must not claim passage');
  typeExact('q61-parameter-input','141/100');typeExact('q61-parameter-input','71/50');
  assert.match(get('q61-status').textContent,/above=false/,'Sturm comparison must detect passage when both endpoints are inside the same isolator');
  typeExact('q61-parameter-input','143/100');
  assert.doesNotMatch(get('q61-status').textContent,/certified event/i,'two endpoints on the same side inside an isolator must not claim passage');
  fire('q61-witness-0','click');
  assert.deepEqual(native(app.getState()),{t:'3/2'});
  assert.equal(app.getObservation().predicates.above,true);
  assert.match(get('q61-status').textContent,/above=false/,'structured exposure witnesses must retain their passed-event feedback');
 }
 fire('q61-reset','click');
 for(const item of cert.replay){
  const result=app.dispatch(item.action);assert.equal(result.ok,true,`${cert.source.id}: DOM replay refused ${JSON.stringify(item.action)}`);
  assert.deepEqual(native(app.getState()),item.state);
  assert.deepEqual(JSON.parse(get('q61-observation-json').textContent),item.observation);
  assertPaneAgreement(doc,cert.source,item.observation);
 }
 assert.deepEqual(JSON.parse(get('q61-state-json').textContent),native(app.getState()));
 domPages++;
}
// Mutate the delivered inline renderer, while retaining its correct canonical state
// and observation. A stale marginal pane must be detected by the same DOM gate.
let clientMutationsRejected=0;
{
 const cert=fixtures.find(c=>c.source.kind==='probability'),html=compile(cert);
 const needle='o.pairs.map((p,i)=>';
 assert.equal(html.split(needle).length-1,1,'the synchronization mutation must target one actual compiled projection');
 const mutated=html.replace(needle,"o.pairs.map(()=>['1/4','1/4','1/4','1/4']).map((p,i)=>");
 const scripts=[...mutated.matchAll(/<script(?: [^>]*)?>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
 const doc=new Document();doc.certificate.textContent=scripts[0];
 const context={document:doc,console};context.window=context;vm.createContext(context);
 vm.runInContext(scripts[1],context,{timeout:10000});vm.runInContext(scripts[2],context,{timeout:10000});
 // The broken pane initially agrees, then fails after a real input event.
 assertPaneAgreement(doc,cert.source,context.q61App.getObservation());
 const input=doc.getElementById('q61-copy-input');input.value='1';input.dispatchEvent(event('keydown',{key:'Enter'}));
 assert.deepEqual(native(context.q61App.getState()),{arm:'copy',u:'1',layout:'0'});
 assert.deepEqual(native(context.q61App.getObservation().pairs),[['1/2','0','0','1/2'],['1/2','0','0','1/2'],['1/2','0','0','1/2']]);
 assert.throws(()=>assertPaneAgreement(doc,cert.source,context.q61App.getObservation()),assert.AssertionError,'a stale rendered projection must fail synchronization verification');
 clientMutationsRejected++;
}
let browserCount=0;
if(process.argv.includes('--browser')){
 let chromium;
 try{({chromium}=require('playwright'));}catch{
  const modules=process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES;
  if(!modules)throw new Error('Browser verification requires Playwright; set CODEX_PRIMARY_RUNTIME_NODE_MODULES or omit --browser for standard-library DOM/event verification.');
  ({chromium}=require(path.join(modules,'playwright')));
 }
 const browser=await chromium.launch({headless:true,executablePath:fs.existsSync('/usr/bin/chromium')?'/usr/bin/chromium':undefined,args:['--no-sandbox']});
 try{
  for(const cert of [...fixtures,...files.map(([,c])=>c)]){
   const html=compile(cert);
   const page=await browser.newPage({viewport:{width:1440,height:1080}});
   const errors=[];const requests=[];
   page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>requests.push(r.url()));
   await page.setContent(html,{waitUntil:'load'});
   assert.deepEqual(await page.evaluate(()=>window.q61App.getState()),cert.initial_state);
   assert.equal(await page.locator('#q61-panes .pane').count()>=2,true);
   if(cert.source.layout_enabled){
    await page.locator('#q61-layout-input').fill('1/3');
    await page.locator('#q61-layout-input').press('Enter');
    assert.equal((await page.evaluate(()=>window.q61App.getState())).layout,'1/3');
    await page.locator('#q61-layout-range').evaluate(el=>{el.value='75';el.dispatchEvent(new Event('input',{bubbles:true}));});
    assert.equal((await page.evaluate(()=>window.q61App.getState())).layout,'3/4');
    const box=await page.locator('#q61-layout-handle').boundingBox();
    await page.mouse.move(box.x+box.width/2,box.y+box.height/2);await page.mouse.down();
    await page.mouse.move(box.x+box.width/2-35,box.y+box.height/2,{steps:4});await page.mouse.up();
    assert.notEqual((await page.evaluate(()=>window.q61App.getState())).layout,'3/4','pointer drag must alter the canonical state');
   }
   await page.locator('#q61-reset').click();
   assert.deepEqual(await page.evaluate(()=>window.q61App.getState()),cert.initial_state);
   if(cert.source.id==='fixture-algebra'){
    await page.locator('#q61-cell-0-1').fill('0');await page.locator('#q61-cell-0-1').press('Enter');
    assert.deepEqual((await page.evaluate(()=>window.q61App.getObservation())).left_collision,[0,0,1,0]);
   }else if(cert.source.id==='fixture-order'){
    await page.locator('#q61-toggle-0-2').click();
    assert.deepEqual((await page.evaluate(()=>window.q61App.getObservation())).betti,[1]);
   }else if(cert.source.id==='fixture-probability'){
    await page.locator('#q61-fiber-input').fill('-1/3');await page.locator('#q61-fiber-input').press('Enter');
    assert.deepEqual((await page.evaluate(()=>window.q61App.getObservation())).pairs,refPairs);
   }else if(cert.source.id==='fixture-mechanical'){
    await page.locator('#q61-q-input').fill('-1');await page.locator('#q61-phase-apply').click();
    assert.equal((await page.evaluate(()=>window.q61App.getState())).q,'1');
    assert.match(await page.locator('#q61-status').textContent(),/refus/i);
    const box=await page.locator('#q61-phase-handle').boundingBox();
    await page.mouse.move(box.x+box.width/2,box.y+box.height/2);await page.mouse.down();
    await page.mouse.move(box.x+box.width/2-10,box.y+box.height/2,{steps:3});await page.mouse.up();
    const moved=await page.evaluate(()=>window.q61App.getState());
    assert.notEqual(moved.q,'1');assert.equal(moved.sheet,1);
   }else if(cert.source.id==='fixture-polynomial'){
    await page.locator('#q61-parameter-input').fill('1/2');await page.locator('#q61-parameter-input').press('Enter');
    assert.equal((await page.evaluate(()=>window.q61App.getObservation())).task,false);
   }
   await page.locator('#q61-reset').click();
   for(const item of cert.replay){
    await page.evaluate(action=>window.q61App.dispatch(action),item.action);
    assert.deepEqual(await page.evaluate(()=>window.q61App.getState()),item.state);
    assert.deepEqual(JSON.parse(await page.locator('#q61-observation-json').textContent()),item.observation);
   }
   assert.deepEqual(errors,[],`browser errors in ${cert.source.id}`);
   assert.deepEqual(requests,[],`offline application made network requests in ${cert.source.id}`);
   await page.close();browserCount++;
  }
 }finally{await browser.close();}
}
console.log(JSON.stringify({status:'ok',hand_checked_worlds:5,certificates:files.length,replay_steps:replaySteps,dom_pages:domPages,dom_events:domEvents,client_mutations_rejected:clientMutationsRejected,browser_pages:browserCount}));
