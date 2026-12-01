'use strict';

// Contract tests: run with Node's standard library only. Explicit certificates
// are compared against the independently implemented isolated Python checker.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const cp = require('node:child_process');
const vm = require('node:vm');
const crypto = require('node:crypto');
const here = path.resolve(__dirname, '..');
assert.ok(fs.existsSync(path.join(here, 'workbench.js')), 'exact state implementation must exist');
const Q78 = require(path.join(here, 'workbench.js'));
assert.equal(typeof Q78.state, 'function', 'workbench exports the exact state evaluator');
assert.equal(typeof Q78.mount, 'function', 'workbench exports the DOM renderer');

const fixture = {
  schema: 'q78-certificate-v1', source_sha256: 'literal-test-fixture',
  source: {schema:'q78-input-v1', systems:[
    {id:'table',kind:'table',joint:[[['1/4','0','0'],['0','1/4','0']],[['0','1/4','0'],['1/4','0','0']]]},
    {id:'large',kind:'table',joint:[[['9007199254740993/18014398509481988'],['9007199254740995/18014398509481988']]]},
    {id:'transport',kind:'transport',x:['0','1'],y:['0','1'],mu:['1/2','1/2'],nu:['1/2','1/2'],cost:[['0','1'],['1','0']],candidate:[['0','1/2'],['1/2','0']]},
    {id:'cycle',kind:'markov',transition:[['0','1','0'],['0','0','1'],['1','0','0']],stationary:['1/3','1/3','1/3']},
    {id:'walk',kind:'martingale',nodes:[
      {id:'r',parent:null,prob:'1',value:'0'},
      {id:'l',parent:'r',prob:'1/2',value:'-1'}, {id:'h',parent:'r',prob:'1/2',value:'1'},
      {id:'ll',parent:'l',prob:'1/2',value:'-2'}, {id:'lh',parent:'l',prob:'1/2',value:'0'},
      {id:'hl',parent:'h',prob:'1/2',value:'0'}, {id:'hh',parent:'h',prob:'1/2',value:'2'}
    ]}
  ]},
  results:[
    {id:'transport',kind:'transport',plan:[['1/2','0'],['0','1/2']],phi:['0','0'],psi:['0','0'],slack:[['0','1'],['1','0']],primal:'0',dual:'0',strict_monge:true,weak_monge:true,unique:true,uniqueness_basis:'strict_monge'},
    {id:'cycle',kind:'markov',flux:[['0','1/3','0'],['0','0','1/3'],['1/3','0','0']],currents:[['0','1/3','-1/3'],['-1/3','0','1/3'],['1/3','-1/3','0']],reversible:false,witness:{i:0,j:1,current:'1/3'}},
    {id:'walk',kind:'martingale',cut_count:'5',tail:null}
  ]
};

function query(kind, system, extra={}) { const defaults=kind==='table'?{orientation:'xy'}:kind==='transport'?{plan:'optimal',steps:0}:kind==='markov'?{steps:0}:{stops:[]};return {kind, system, ...defaults,...extra}; }
let state = Q78.state(fixture, query('table','table'));
assert.deepEqual(state.matrix,[['1/4','1/4'],['1/4','1/4']]);
assert.equal(state.mass,'1'); assert.equal(state.independent,true);
assert.deepEqual(state.minors,['0']);
assert.deepEqual(state.rectangles[0],{row:0,col:0,x:'0',y:'0',width:'1/2',height:'1/2',area:'1/4'});
state = Q78.state(fixture, query('table','table',{z:0,orientation:'yx'}));
assert.deepEqual(state.matrix,[['1/2','0'],['0','1/2']]);
assert.equal(state.mass,'1/2'); assert.equal(state.independent,false);
assert.deepEqual(state.minors,['1/4']);
state = Q78.state(fixture, query('table','table',{z:2}));
assert.equal(state.null,true); assert.equal(state.independent,null);
assert.deepEqual(state.rectangles,[]); assert.deepEqual(state.minors,[]);
assert.equal(Q78.state(fixture,query('table','large')).matrix[0][0],'9007199254740993/18014398509481988');
assert.throws(()=>Q78.state(fixture,query('table','table',{z:3})));
assert.throws(()=>Q78.state(fixture,query('table','table',{orientation:'zx'})));

state = Q78.state(fixture,query('transport','transport',{plan:'candidate',steps:0}));
assert.equal(state.cost,'1'); assert.equal(state.dual_gap,'1');
assert.deepEqual(state.crossings,[{i:0,k:1,j:0,l:1}]);
state = Q78.state(fixture,query('transport','transport',{plan:'candidate',steps:5}));
assert.equal(state.cost,'0'); assert.equal(state.dual_gap,'0');
assert.deepEqual(state.plan,[['1/2','0'],['0','1/2']]);
assert.deepEqual(state.improvements,['1']); assert.deepEqual(state.crossings,[]);
assert.deepEqual(Q78.state(fixture,query('transport','transport',{plan:'monotone',steps:0})).plan,state.plan);
assert.throws(()=>Q78.state(fixture,query('transport','transport',{steps:10001})));
assert.throws(()=>Q78.state(fixture,query('transport','transport',{steps:-1})));
state = Q78.state(fixture,query('markov','cycle',{steps:2,distribution:['1','0','0']}));
assert.deepEqual(state,{distribution:['0','0','1'],mass:'1',stationary:false});
assert.equal(Q78.state(fixture,query('markov','cycle',{steps:25})).stationary,true);
assert.throws(()=>Q78.state(fixture,query('markov','cycle',{steps:1,distribution:['1','1','0']})));
assert.throws(()=>Q78.state(fixture,query('markov','cycle',{steps:1,distribution:['2/2','0','0']})));
assert.throws(()=>Q78.state(fixture,query('markov','cycle',{steps:1,distribution:['1','-0','0']})));
assert.deepEqual(Q78.state(fixture,query('markov','cycle',{steps:1000000000000,distribution:['1','0','0']})).distribution,['0','1','0']);
assert.throws(()=>Q78.state(fixture,query('markov','cycle',{steps:Number.MAX_SAFE_INTEGER+1})));
assert.throws(()=>Q78.state(fixture,query('table','table',{unknown:'extra'})));
assert.throws(()=>Q78.state(fixture,{kind:'transport',system:'transport'}));
const stationaryLarge=cp.spawnSync(process.execPath,['-e',`const Q78=require(${JSON.stringify(path.join(here,'workbench.js'))});const d={source:{systems:[{id:'mix',kind:'markov',transition:[['2/3','1/3'],['1/3','2/3']],stationary:['1/2','1/2']}]}};process.stdout.write(JSON.stringify(Q78.state(d,{kind:'markov',system:'mix',steps:Number.MAX_SAFE_INTEGER})));`],{encoding:'utf8',timeout:1500});
assert.equal(stationaryLarge.status,0,'a known stationary vector must remain evaluable at every safe step count without expanding irrelevant matrix powers');
assert.deepEqual(JSON.parse(stationaryLarge.stdout),{distribution:['1/2','1/2'],mass:'1',stationary:true});
state = Q78.state(fixture,query('martingale','walk',{stops:['r','l']}));
assert.deepEqual(state,{cut:[{id:'r',mass:'1',value:'0',moment:'0'}],mass:'1',mean:'0',initial:'0',balanced:true});
state = Q78.state(fixture,query('martingale','walk',{stops:['l']}));
assert.deepEqual(state.cut,[{id:'hh',mass:'1/4',value:'2',moment:'1/2'},{id:'hl',mass:'1/4',value:'0',moment:'0'},{id:'l',mass:'1/2',value:'-1',moment:'-1/2'}]);
for(const stops of [['ll'],['l','l'],['absent']]) assert.throws(()=>Q78.state(fixture,query('martingale','walk',{stops})));
assert.throws(()=>Q78.state(fixture,query('table','absent')));
assert.throws(()=>Q78.state(fixture,query('table','walk')));

const sparse={source:{systems:[{id:'sparse',kind:'table',joint:[[['0','0'],['0','0']],[['1/3','0'],['2/3','0']],[['0','0'],['0','0']]]}]},results:[]};
state=Q78.state(sparse,query('table','sparse',{z:0}));
assert.deepEqual(state.row_sums,['0','1','0']);assert.equal(state.independent,true);
assert.deepEqual(state.rectangles,[{row:1,col:0,x:'0',y:'0',width:'1',height:'1/3',area:'1/3'},{row:1,col:1,x:'0',y:'1/3',width:'1',height:'2/3',area:'2/3'}]);
const unicode={source:{systems:[{id:'unicode',kind:'martingale',nodes:[{id:'root',parent:null,prob:'1',value:'0'},{id:'𐀀',parent:'root',prob:'1/2',value:'1'},{id:'\ue000',parent:'root',prob:'1/2',value:'-1'}]}]},results:[]};
assert.deepEqual(Q78.state(unicode,query('martingale','unicode')).cut.map(n=>n.id),['\ue000','𐀀']);

// Only DOM primitives are supplied. The real mount, event handlers, state
// arithmetic, SVG geometry and accessible attributes all execute unchanged.
class Element {
  constructor(tag, ownerDocument) { this.tagName=tag; this.ownerDocument=ownerDocument; this.children=[]; this.attributes={}; this.listeners={}; this._text=''; this.value=''; this.checked=false; }
  appendChild(child) { this.children.push(child); child.parentNode=this; return child; }
  append(...children) { for(const c of children) this.appendChild(typeof c==='string'?this.ownerDocument.createTextNode(c):c); }
  replaceChildren(...children) { this.children=[]; this._text=''; this.append(...children); }
  setAttribute(k,v) { this.attributes[k]=String(v); if(k==='value') this.value=String(v); }
  getAttribute(k) { return this.attributes[k] ?? null; }
  removeAttribute(k) { delete this.attributes[k]; }
  addEventListener(event, fn) { (this.listeners[event] ||= []).push(fn); }
  dispatch(event, extra={}) { for(const fn of this.listeners[event] || []) fn({type:event,target:this,preventDefault(){},...extra}); }
  set textContent(t) { this._text=String(t); this.children=[]; }
  get textContent() { return this._text+this.children.map(c=>c.textContent).join(''); }
  querySelector(selector) { return this.querySelectorAll(selector)[0] || null; }
  querySelectorAll(selector) {
    const match = el => {
      const attr=selector.match(/^\[([^=\]]+)(?:="([^"]*)")?\]$/);
      if(attr) return el.getAttribute(attr[1])!==null && (attr[2]===undefined || el.getAttribute(attr[1])===attr[2]);
      if(selector.startsWith('#')) return el.getAttribute('id')===selector.slice(1);
      return el.tagName.toLowerCase()===selector.toLowerCase();
    };
    const out=[]; const visit=el=>{for(const c of el.children){if(match(c))out.push(c);visit(c);}}; visit(this); return out;
  }
}
class DOM {
  createElement(tag) {return new Element(tag,this);}
  createElementNS(ns,tag) {return new Element(tag,this);}
  createTextNode(text) {const e=new Element('#text',this);e.textContent=text;return e;}
}
const dom=new DOM(), root=dom.createElement('main');
const ui=Q78.mount(fixture,root);
assert.equal(ui.getQuery().system,'table');
let slice=root.querySelector('[data-control="slice"]'); assert.ok(slice,'conditioning control is rendered');
slice.value='0'; slice.dispatch('change');
assert.equal(ui.getState().mass,'1/2');
assert.equal(root.querySelector('[data-cell="0,0"]').getAttribute('data-area'),'1/2');
let orientation=root.querySelector('[data-control="orientation"]'); orientation.value='yx';orientation.dispatch('change');
assert.equal(ui.getQuery().orientation,'yx');
ui.setQuery(query('transport','transport',{plan:'candidate',steps:0}));
assert.equal(root.querySelectorAll('[data-transport-edge]').length,2);
assert.equal(root.querySelector('[data-transport-edge="0,1"]').querySelector('line').getAttribute('stroke-width'),'14','visible transport width must be proportional to mass without an additive floor');
root.querySelector('[data-action="uncross"]').dispatch('click');
assert.equal(ui.getState().cost,'0');
assert.equal(ui.getState().improvements[0],'1');
root.querySelector('[data-transport-edge="0,0"]').dispatch('click');
assert.ok(root.querySelector('[data-inspection]').textContent.includes('slack'));
ui.setQuery(query('markov','cycle',{steps:0,distribution:['1','0','0']}));
root.querySelector('[data-action="advance"]').dispatch('click');
assert.deepEqual(ui.getState().distribution,['0','1','0']);
ui.setQuery(query('martingale','walk',{stops:[]}));
assert.equal(root.querySelector('[data-branch="l"]').getAttribute('stroke-width'),'6','martingale branch width must be proportional to unconditional mass');
root.querySelector('[data-stop="l"]').dispatch('click');
assert.deepEqual(ui.getQuery().stops,['l']);
root.querySelector('[data-stop="r"]').dispatch('click');
assert.equal(ui.getState().cut.length,1);
assert.equal(root.querySelector('[data-stop="l"]').getAttribute('data-dormant'),'true');
root.querySelector('[data-stop="r"]').dispatch('click');
assert.deepEqual(ui.getState().cut.map(c=>c.id),['hh','hl','l']);
assert.equal(root.querySelectorAll('[data-stop="ll"]').length,0,'leaf nodes cannot be toggled as stops');
assert.ok(root.textContent.includes('pixel'),'render explains exact rationals versus pixel approximation');
const enormous='1'+'0'.repeat(5000),hugeDocument={source:{systems:[{id:'huge',kind:'martingale',nodes:[{id:'only',parent:null,prob:'1',value:enormous}]}]},results:[]};
const hugeRoot=dom.createElement('main'),hugeUI=Q78.mount(hugeDocument,hugeRoot);
assert.equal(hugeUI.getState().mean,enormous);
for(const circle of hugeRoot.querySelectorAll('circle'))for(const attr of ['cx','cy','r'])assert.ok(Number.isFinite(Number(circle.getAttribute(attr))),'large values must yield finite normalized SVG coordinates');
const stopRootButton=hugeRoot.querySelector('[data-action="stop-root"]');assert.ok(stopRootButton);stopRootButton.dispatch('click');assert.equal(hugeUI.getState().cut.length,1);

function allCuts(system) {
  const children=new Map(system.nodes.map(n=>[n.id,[]]));
  for(const n of system.nodes) if(n.parent!==null) children.get(n.parent).push(n.id);
  const root=system.nodes.find(n=>n.parent===null).id;
  const walk=id=>{
    const cs=children.get(id); if(!cs.length)return [[]];
    let products=[[]]; for(const child of cs)products=products.flatMap(a=>walk(child).map(b=>a.concat(b)));
    return [[id],...products];
  };
  return walk(root);
}
// The recurrence is tested on a fixed depth-four binary tree, not on the
// implementation's cut counter. It must visit all 677 distinct frontiers.
const fair4={nodes:[]};
function walk4(id,parent,depth,value) {fair4.nodes.push({id,parent,prob:parent===null?'1':'1/2',value:String(value)});if(depth<4){walk4(id+'0',id,depth+1,value-1);walk4(id+'1',id,depth+1,value+1);}}
walk4('root',null,0,0);fair4.id='fair4';fair4.kind='martingale';
const cuts4=allCuts(fair4); assert.equal(cuts4.length,677);
const cutDocument={source:{systems:[fair4]},results:[]};
const signatures=new Set();
for(const stops of cuts4){const s=Q78.state(cutDocument,query('martingale','fair4',{stops}));assert.equal(s.mass,'1');assert.equal(s.mean,'0');assert.equal(s.balanced,true);signatures.add(s.cut.map(n=>n.id).join(','));}
assert.equal(signatures.size,677);

function queriesFor(document) {
  const queries=[];
  for(const s of document.source.systems) {
    if(s.kind==='table') for(const z of [null,...s.joint[0][0].map((_,i)=>i)])for(const orientation of ['xy','yx'])queries.push(query(s.kind,s.id,{z,orientation}));
    if(s.kind==='transport')for(const plan of ['optimal','monotone',...(s.candidate?['candidate']:[])])for(const steps of [0,1,2,10,100])queries.push(query(s.kind,s.id,{plan,steps}));
    if(s.kind==='markov')for(const steps of [0,1,2,5,9,100]){queries.push(query(s.kind,s.id,{steps}));for(let i=0;i<s.stationary.length;i++)queries.push(query(s.kind,s.id,{steps,distribution:s.stationary.map((_,j)=>i===j?'1':'0')}));}
    if(s.kind==='martingale') {
      const cuts=allCuts(s); for(const stops of cuts)queries.push(query(s.kind,s.id,{stops}));
      const internals=s.nodes.filter(n=>s.nodes.some(c=>c.parent===n.id)).map(n=>n.id);queries.push(query(s.kind,s.id,{stops:internals}));
    }
  }
  return queries;
}
const args=process.argv.slice(2);
const certificates=args.length?args:[...(fs.existsSync(path.join(here,'certificate.json'))?[path.join(here,'certificate.json')]:[])];
let compared=0;
for(const certificate of certificates) {
  const full=path.resolve(certificate), document=JSON.parse(fs.readFileSync(full,'utf8'));
  const queries=queriesFor(document), dir=fs.mkdtempSync(path.join(os.tmpdir(),'q78-node-'));
  try {
    const file=path.join(dir,'queries.json');fs.writeFileSync(file,JSON.stringify(queries));
    const result=cp.spawnSync('python3',['-I',path.join(here,'checker.py'),full,'--states',file],{encoding:'utf8',maxBuffer:64*1024*1024});
    assert.equal(result.status,0,`checker rejected ${certificate}: ${result.stdout}\n${result.stderr}`);
    const expected=JSON.parse(result.stdout);assert.equal(expected.ok,true);assert.equal(expected.states.length,queries.length);
    for(let i=0;i<queries.length;i++)assert.deepEqual(Q78.state(document,queries[i]),expected.states[i],`${certificate} query ${JSON.stringify(queries[i])}`);
    // Rendering each supplied system exercises generic dimensions and all kinds.
    for(const s of document.source.systems){const first=queries.find(q=>q.system===s.id);const target=dom.createElement('main');const mounted=Q78.mount(document,target);mounted.setQuery(first);assert.deepEqual(mounted.getState(),Q78.state(document,first));assert.ok(target.querySelector('svg'));}
    // Compile and execute the delivered HTML, not just its source module.
    // Missing inlining, unsafe JSON embedding, or a broken bootstrap fails here.
    assert.ok(fs.existsSync(path.join(here,'compile_html.py')),'offline compiler must exist');
    const output=path.join(dir,'workbench.html');
    const compiled=cp.spawnSync('python3',['-I',path.join(here,'compile_html.py'),full,output],{encoding:'utf8',maxBuffer:4*1024*1024});
    assert.equal(compiled.status,0,`HTML compilation failed: ${compiled.stdout}\n${compiled.stderr}`);
    const html=fs.readFileSync(output,'utf8'), scripts=[...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)];
    const pageRoot=dom.createElement('main'), dataElement=dom.createElement('script');
    const embedded=scripts.find(s=>/\bid="q78-data"/.test(s[1]));assert.ok(embedded,'certificate must be embedded');
    dataElement.textContent=embedded[2];
    assert.deepEqual(JSON.parse(dataElement.textContent),document,'compilation preserves the exact certificate');
    const context=vm.createContext({document:{getElementById:id=>id==='q78-data'?dataElement:id==='q78-root'?pageRoot:null},console});
    for(const script of scripts)if(!/\btype="application\/json"/.test(script[1])){assert.ok(!/\bsrc=/.test(script[1]),'scripts must be offline');vm.runInContext(script[2],context,{timeout:30000});}
    assert.ok(pageRoot.querySelector('svg'),'the delivered HTML boots and renders an SVG');
    assert.equal(pageRoot.getAttribute('data-kind'),document.source.systems[0].kind);
    const forged=JSON.parse(JSON.stringify(document));forged.source_sha256='0'.repeat(64);
    const forgedPath=path.join(dir,'forged.json'),forgedOutput=path.join(dir,'forged.html');fs.writeFileSync(forgedPath,JSON.stringify(forged));
    const denied=cp.spawnSync('python3',['-I',path.join(here,'compile_html.py'),forgedPath,forgedOutput],{encoding:'utf8'});
    assert.notEqual(denied.status,0,'compiler must reject an unverified certificate');assert.equal(fs.existsSync(forgedOutput),false);
    const escaped=JSON.parse(JSON.stringify(document));escaped.source.systems[0].title='</script><script>globalThis.Q78_INJECTED=1</script> & <test> \u2028';
    const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
    escaped.source_sha256=crypto.createHash('sha256').update(JSON.stringify(canonical(escaped.source)),'utf8').digest('hex');
    const escapedPath=path.join(dir,'escaped.json'),escapedOutput=path.join(dir,'escaped.html');fs.writeFileSync(escapedPath,JSON.stringify(escaped));
    const safe=cp.spawnSync('python3',['-I',path.join(here,'compile_html.py'),escapedPath,escapedOutput],{encoding:'utf8'});
    assert.equal(safe.status,0,`valid title with HTML syntax must compile: ${safe.stdout}\n${safe.stderr}`);
    const safeScripts=[...fs.readFileSync(escapedOutput,'utf8').matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)];
    const safeData=safeScripts.find(s=>/\bid="q78-data"/.test(s[1]));dataElement.textContent=safeData[2];
    for(const script of safeScripts)if(!/\btype="application\/json"/.test(script[1]))vm.runInContext(script[2],context,{timeout:30000});
    assert.equal(context.Q78_INJECTED,undefined,'certificate titles must remain data, never executable scripts');
    assert.ok(pageRoot.textContent.includes(escaped.source.systems[0].title));
    compared+=queries.length;
    console.log(`PASS ${path.basename(certificate)}: ${queries.length} checker-agreement queries`);
  } finally {fs.rmSync(dir,{recursive:true,force:true});}
}
console.log(`PASS exact literal states, 677 distinct depth-four cuts, DOM events and SVG attributes; ${compared} isolated-checker comparisons`);
