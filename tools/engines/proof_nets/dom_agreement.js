#!/usr/bin/env node
/* Execute the actual HTML scripts under a small DOM/event model, then compare
   semantic states and emitted SVG incidences with the isolated Python checker.
   This tests event wiring and SVG data, not browser CSS layout or perception. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),os=require('node:os');
const cp=require('node:child_process'),assert=require('node:assert/strict'),V=require('./viewer.js');
const html=fs.readFileSync(path.resolve(process.argv[2]||'inspector.html'),'utf8');
const width=Number(process.argv[3]||1280);
class TextNode {
  constructor(text){this.text=String(text);this.parentElement=null;}
  get textContent(){return this.text;}
}
class Element {
  constructor(tag,doc){this.tagName=tag.toLowerCase();this.doc=doc;this.attributes=new Map();this.children=[];
    this.parentElement=null;this.style={};this.events=new Map();this.disabled=false;this.hidden=false;this.checked=false;
    this._value=undefined;this.viewBox={baseVal:{width:0,height:0}};
    this.classList={add:(...c)=>this.setClasses([...this.classes(),...c]),remove:(...c)=>this.setClasses(this.classes().filter(x=>!c.includes(x))),
      toggle:(c,force)=>{const found=this.classes().includes(c),wanted=force===undefined?!found:!!force;
        this.setClasses(wanted?[...this.classes(),c]:this.classes().filter(x=>x!==c));return wanted;},contains:c=>this.classes().includes(c)};
  }
  classes(){return (this.getAttribute('class')||'').split(/\s+/).filter(Boolean);}
  setClasses(c){this.setAttribute('class',[...new Set(c)].join(' '));}
  set className(v){this.setAttribute('class',v);}get className(){return this.getAttribute('class')||'';}
  set id(v){this.setAttribute('id',v);}get id(){return this.getAttribute('id')||'';}
  set value(v){this._value=String(v);}get value(){if(this.tagName==='select'&&this._value===undefined){const o=this.children.find(x=>x.tagName==='option');return o?o.value:'';}return this._value===undefined?(this.getAttribute('value')||''):this._value;}
  set textContent(v){this.replaceChildren(new TextNode(v));}get textContent(){return this.children.map(x=>x.textContent).join('');}
  get dataset(){return Object.fromEntries([...this.attributes].filter(([k])=>k.startsWith('data-')).map(([k,v])=>[k.slice(5).replace(/-([a-z])/g,(_,c)=>c.toUpperCase()),v]));}
  get clientWidth(){if(this.classes().includes('pane'))return width>760?(width-80)/2:width-28;return this.parentElement?this.parentElement.clientWidth:width;}
  get scrollWidth(){return width;}
  setAttribute(k,v){this.attributes.set(k,String(v));if(k==='id')this.doc.ids.set(String(v),this);
    if(k==='viewBox'){const a=String(v).split(/\s+/).map(Number);this.viewBox.baseVal={x:a[0],y:a[1],width:a[2],height:a[3]};}}
  getAttribute(k){return this.attributes.has(k)?this.attributes.get(k):null;}
  removeAttribute(k){this.attributes.delete(k);}
  append(...items){for(let child of items){if(typeof child!=='object')child=new TextNode(child);child.parentElement=this;this.children.push(child);}}
  appendChild(child){this.append(child);return child;}
  replaceChildren(...items){this.children=[];if(this.tagName==='select')this._value=undefined;this.append(...items);}
  addEventListener(k,f){if(!this.events.has(k))this.events.set(k,[]);this.events.get(k).push(f);}
  dispatchEvent(e){e.target=this;if(!e.preventDefault)e.preventDefault=()=>{};const handler=this['on'+e.type];if(handler)handler(e);
    for(const f of this.events.get(e.type)||[])f(e);return true;}
  click(){if(!this.disabled)this.dispatchEvent({type:'click'});}
  setPointerCapture(){}
  getBoundingClientRect(){return {x:0,y:0,left:0,top:0,width:this.viewBox.baseVal.width||this.clientWidth,
    height:this.viewBox.baseVal.height||Number.parseFloat(this.style.height)||20};}
  matches(selector){const tag=selector.match(/^[A-Za-z][\w-]*/);if(tag&&this.tagName!==tag[0].toLowerCase())return false;
    const id=selector.match(/#([\w-]+)/);if(id&&this.id!==id[1])return false;
    for(const a of selector.matchAll(/\[([\w-]+)(?:="([^"]*)")?\]/g))if(!this.attributes.has(a[1])||(a[2]!==undefined&&this.getAttribute(a[1])!==a[2]))return false;
    return true;}
  querySelectorAll(selector){const out=[];function walk(n){for(const c of n.children){if(c instanceof Element){if(c.matches(selector))out.push(c);walk(c);}}}walk(this);return out;}
  querySelector(selector){return this.querySelectorAll(selector)[0]||null;}
}
class Document {
  constructor(){this.ids=new Map();this.documentElement=new Element('html',this);this.body=new Element('body',this);this.documentElement.append(this.body);}
  createElement(tag){return new Element(tag,this);}createElementNS(ns,tag){return this.createElement(tag);}
  getElementById(id){return this.ids.get(id)||null;}querySelectorAll(s){return this.documentElement.querySelectorAll(s);}querySelector(s){return this.documentElement.querySelector(s);}
}
function parse(html){const doc=new Document(),stack=[doc.body];const content=html.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,'').replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi,'');
  for(const m of content.matchAll(/<[^>]+>|[^<]+/g)){const token=m[0];if(token.startsWith('<!'))continue;
    if(token.startsWith('</')){if(stack.length>1)stack.pop();continue;}
    if(token.startsWith('<')){const name=token.match(/^<([\w-]+)/);if(!name)continue;const e=doc.createElement(name[1]);
      for(const a of token.matchAll(/([\w-]+)(?:="([^"]*)")?/g)){if(a.index===1)continue;e.setAttribute(a[1],a[2]===undefined?'':a[2]);if(a[1]==='checked')e.checked=true;}
      stack[stack.length-1].append(e);if(!['meta','link','input','br','hr'].includes(e.tagName)&&!token.endsWith('/>'))stack.push(e);
    }else stack[stack.length-1].append(token);
  }return doc;
}
const doc=parse(html),scripts=new Map();
for(const s of html.matchAll(/<script id="([^"]+)"[^>]*>\n([\s\S]*?)\n<\/script>/g))scripts.set(s[1],s[2]);
const evidence=JSON.parse(scripts.get('q65-data'));const dataNode=doc.createElement('script');dataNode.id='q65-data';dataNode.textContent=scripts.get('q65-data');doc.body.append(dataNode);
const sandbox={document:doc,console,Map,Set,JSON,Math,Number,String,Object,Array,Error,Boolean,
  setTimeout:()=>0,clearTimeout:()=>{},innerWidth:width,Event:class{constructor(type){this.type=type;}}};
sandbox.window=sandbox;sandbox.addEventListener=()=>{};vm.createContext(sandbox);
vm.runInContext(scripts.get('q65-viewer'),sandbox,{filename:'embedded-viewer.js'});
vm.runInContext(scripts.get('q65-inspector'),sandbox,{filename:'embedded-inspector.js'});
assert.ok(sandbox.Q65InspectorState,'initial render');
function segment(el){
  assert.equal(el.tagName,'line','a Q58 segment must be a straight SVG line');
  assert.equal(el.style.strokeDasharray,'none','selected segment must be solid');
  return [['x1','y1'],['x2','y2']].map(keys=>keys.map(k=>{
    const n=el.getAttribute(k);
    assert.ok(n!==null && /^-?\d+$/.test(n),'exact integral SVG coordinate '+k);
    return BigInt(n);
  }));
}
function orient(a,b,p){return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]);}
function proper([a,b],[c,d]){
  return orient(a,b,c)*orient(a,b,d)<0n && orient(c,d,a)*orient(c,d,b)<0n;
}
function meets(s,t){
  const on=([a,b],p)=>orient(a,b,p)===0n &&
    (p[0]-a[0])*(p[0]-b[0])<=0n && (p[1]-a[1])*(p[1]-b[1])<=0n;
  return proper(s,t)||t.some(p=>on(s,p))||s.some(p=>on(t,p));
}
function cycleGeometry(panel,w,activeEdges){
  const selected=panel.querySelectorAll('[data-spatial-ink="true"]');
  const bridges=panel.querySelectorAll('[data-edge-id]'),junctions=panel.querySelectorAll('[data-spatial-junction]');
  assert.equal(bridges.length,w.edges.length);assert.equal(junctions.length,w.edges.length+1);
  assert.equal(selected.length,bridges.length+junctions.length);
  const slots=junctions.map((j,i)=>{
    assert.ok(selected.includes(j)); const [a,b]=segment(j);
    assert.equal(a[1],b[1]); assert.ok(a[0]<b[0] && (a[0]+b[0])%2n===0n);
    const source=w.vertices[i%w.vertices.length];
    assert.equal(j.getAttribute('data-source-vertex'),source);
    assert.equal(j.getAttribute('data-terminal'),i===0?'start':i===w.edges.length?'end':'internal');
    return [(a[0]+b[0])/2n,a[1]];
  });
  const byId=new Map(activeEdges.map(e=>[e.id,e]));
  bridges.forEach((e,i)=>{
    assert.ok(selected.includes(e));assert.equal(e.getAttribute('data-edge-id'),w.edges[i]);
    const original=byId.get(w.edges[i]),from=w.vertices[i],to=w.vertices[(i+1)%w.edges.length];
    assert.equal(e.getAttribute('data-source'),original.u);assert.equal(e.getAttribute('data-target'),original.v);
    assert.deepStrictEqual([original.u,original.v].sort(),[from,to].sort());
    assert.equal(e.getAttribute('data-path-from'),from);assert.equal(e.getAttribute('data-path-to'),to);
    assert.deepStrictEqual(segment(e),[slots[i],slots[i+1]]);
    assert.equal(slots[i][0],slots[i+1][0]);assert.ok(slots[i][1]<slots[i+1][1]);
  });
  // The generic Q58 call operates on closed segments, including both terminal junctions.
  const segs=selected.map(segment), start=selected.indexOf(junctions[0]), end=selected.indexOf(junctions.at(-1));
  const reached=new Set([start]),todo=[start];
  while(todo.length){
    const i=todo.pop();
    for(let j=0;j<segs.length;j++)if(!reached.has(j)&&meets(segs[i],segs[j])){reached.add(j);todo.push(j);}
  }
  assert.ok(reached.has(end),'terminal junctions must be connected through selected closed segments');
  return slots.length;
}
function separationGeometry(panel,w,activeEdges){
  const selected=panel.querySelectorAll('[data-spatial-ink="true"]'),edges=panel.querySelectorAll('[data-edge-id]');
  const probe=panel.querySelector('[data-spatial-probe]'),side=new Set(w.vertices);
  assert.ok(probe && selected.includes(probe));assert.equal(selected.length,activeEdges.length+1);
  assert.equal(edges.length,activeEdges.length);
  const [p,q]=segment(probe),zero=p[0];assert.equal(zero,q[0]);assert.ok(p[1]<q[1]);
  const lattice=new Set(),ys=new Set(),seen=new Set(),byId=new Map(activeEdges.map(e=>[e.id,e]));
  const labels=panel.querySelectorAll('[data-row-edge]');
  assert.equal(labels.length,2*edges.length);
  let boundary=0;
  for(const el of edges){
    assert.ok(selected.includes(el));const id=el.getAttribute('data-edge-id'),e=byId.get(id);
    assert.ok(e && !seen.has(id));seen.add(id);
    assert.equal(el.getAttribute('data-source'),e.u);assert.equal(el.getAttribute('data-target'),e.v);
    const [a,b]=segment(el);assert.equal(a[1],b[1]);assert.ok(!ys.has(a[1]));ys.add(a[1]);
    assert.ok(p[1]<a[1] && a[1]<q[1]);assert.notEqual(a[0],b[0]);assert.notEqual(a[0],zero);assert.notEqual(b[0],zero);
    assert.equal(a[0]<zero,side.has(e.u));assert.equal(b[0]<zero,side.has(e.v));
    const closedLabels=labels.filter(x=>x.getAttribute('data-row-edge')===id);
    for(const [k,who] of [e.u,e.v].entries()){
      const lab=closedLabels.find(x=>x.getAttribute('data-row-end')===String(k));
      assert.ok(lab);assert.equal(lab.getAttribute('data-source-vertex'),who);
      assert.equal(lab.textContent,who);assert.equal(BigInt(lab.getAttribute('x')),k?b[0]:a[0]);
    }
    // Same-side rows have two adjacent nonzero slots, straddling rows have symmetric interior slots.
    const left=side.has(e.u),right=side.has(e.v),cross=left!==right;
    const factors=cross?[left?-1n:1n,right?-1n:1n]:left?[-2n,-1n]:[1n,2n];
    for(const [k,x] of [a[0],b[0]].entries()){
      assert.equal((x-zero)%factors[k],0n);lattice.add((x-zero)/factors[k]);
    }
    if(cross)boundary++;
  }
  assert.ok(lattice.size<=1 && [...lattice].every(n=>n>0n));
  let pairs=0,crossings=0;const segs=selected.map(segment);
  for(let i=0;i<segs.length;i++)for(let j=i+1;j<segs.length;j++){
    pairs++;if(proper(segs[i],segs[j]))crossings++;
  }
  assert.equal(crossings,boundary,'generic all-unordered-pairs proper crossings must count exactly the boundary');
  return {pairs,crossings};
}
const requests=V.requests(evidence),directory=fs.mkdtempSync(path.join(os.tmpdir(),'q65-dom-'));
let states=0,edges=0,buttonSteps=0,toggles=0,dragChecks=0;
let separationPairs=0,separationCrossings=0,cycleJunctions=0;
try {
  const input=path.join(directory,'evidence.json'),actions=path.join(directory,'actions.json'),checker=path.join(directory,'checker.py');
  fs.writeFileSync(input,JSON.stringify(evidence));fs.writeFileSync(actions,JSON.stringify(requests));fs.copyFileSync(path.join(__dirname,'checker.py'),checker);
  const checked=cp.spawnSync('python3',['-I',checker,input,'--views',actions],{cwd:directory,encoding:'utf8',maxBuffer:64*1024*1024,timeout:120000});
  assert.equal(checked.status,0,checked.stderr);const expected=JSON.parse(checked.stdout),records=new Map(evidence.records.map(r=>[r.name,r]));
  const sort=a=>a.sort((x,y)=>x.id<y.id?-1:x.id>y.id?1:0),json=x=>JSON.parse(JSON.stringify(x));
  for(let i=0;i<requests.length;i++){
    const q=requests[i],r=records.get(q.record),get=id=>doc.getElementById(id);
    doc.querySelector('[data-world="'+r.kind+'"]').click();get('example').value=r.name;get('example').dispatchEvent({type:'change'});
    if(r.kind==='rewrite'&&q.controls.peak!==undefined){get('peak').value=String(q.controls.peak);get('peak').dispatchEvent({type:'change'});}
    for(let k=0;k<(q.controls.step||0);k++){assert.ok(!get('next').disabled);get('next').click();buttonSteps++;}
    for(const[id,side]of Object.entries(q.controls.switching||{}))if(sandbox.Q65InspectorState.view.switching[id]!==side){
      const b=get('switches').querySelectorAll('button').find(x=>x.getAttribute('aria-label').startsWith('Switch par '+id+';'));assert.ok(b);b.click();toggles++;}
    const v=json(sandbox.Q65InspectorState.view);assert.deepStrictEqual(v,expected[i],'selected DOM state '+JSON.stringify(q));
    const paths=get('first').querySelectorAll('[data-edge-id]');
    if(r.kind==='mll'){
      const actual=sort(paths.filter(e=>e.getAttribute('data-active')==='true').map(e=>({id:e.getAttribute('data-edge-id'),u:e.getAttribute('data-source'),v:e.getAttribute('data-target')})));
      assert.deepStrictEqual(actual,v.edges,'MLL SVG active incidence');edges+=actual.length;
      if(v.highlight&&v.highlight.kind==='cycle'){
        cycleJunctions+=cycleGeometry(get('second'),v.highlight,v.edges);
      }
      if(v.highlight&&v.highlight.kind==='separation'){
        const result=separationGeometry(get('second'),v.highlight,v.edges);
        separationPairs+=result.pairs;separationCrossings+=result.crossings;
      }
    }else if(r.kind==='sharing'){
      const wanted=[];for(const[id,n]of Object.entries(v.nodes)){n.ports.forEach((t,p)=>wanted.push({id:id+':'+p,u:id,v:t}));if(n.op==='var')wanted.push({id:id+':binder',u:id,v:n.binder});}
      const actual=sort(paths.map(e=>({id:e.getAttribute('data-edge-id'),u:e.getAttribute('data-source'),v:e.getAttribute('data-target')})));
      assert.deepStrictEqual(actual,sort(wanted),'sharing SVG port incidence');edges+=actual.length;
      for(const e of paths.filter(e=>e.getAttribute('data-edge-id').endsWith(':binder')))assert.ok(e.getAttribute('marker-end'),'visible binder arrow');
    }else{
      const actual=get('first').querySelectorAll('[data-rewrite-step]').map(e=>JSON.parse(e.getAttribute('data-rewrite-step'))),wanted=[];
      if(v.count){const p=r.certificate.peaks[v.peak];for(const arm of ['left','right'])wanted.push(p[arm],...p[arm+'_steps'].slice(0,v.step));}
      assert.deepStrictEqual(actual,wanted,'diamond must show every real rule step');for(const s of actual)assert.deepStrictEqual(V.ruleStep(r.input,s),s.after);edges+=actual.length;
    }
    if(i<5&&paths.length){const group=get('first').querySelector('g[data-node]');if(group){const before=paths.map(e=>e.getAttribute('d'));
      group.dispatchEvent({type:'pointerdown',clientX:100,clientY:100,pointerId:1});group.dispatchEvent({type:'pointermove',clientX:130,clientY:115,pointerId:1});
      const after=paths.map(e=>e.getAttribute('d'));assert.notDeepStrictEqual(after,before,'drag must update edges during move');group.dispatchEvent({type:'pointerup'});dragChecks++;}}
    states++;
  }
  console.log(JSON.stringify({ok:true,states,drawn_edges:edges,button_steps:buttonSteps,switch_toggles:toggles,drag_checks:dragChecks,width,
    separation_segment_pairs:separationPairs,separation_proper_crossings:separationCrossings,cycle_junction_segments:cycleJunctions,
    scope:'DOM/event model and emitted SVG incidence; not browser layout',checker_isolated:true}));
}finally{fs.rmSync(directory,{recursive:true,force:true});}
