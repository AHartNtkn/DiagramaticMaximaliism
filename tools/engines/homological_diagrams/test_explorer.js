#!/usr/bin/env node
'use strict';
// All tests execute the JavaScript shipped in the offline explorer.
// No npm packages, browser downloads, or network calls are required.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const base = __dirname;
const templatePath = path.join(base, 'explorer_template.html');
assert.ok(fs.existsSync(templatePath), 'the offline explorer implementation must exist');
const html = fs.readFileSync(templatePath, 'utf8');
const script = [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)]
  .filter(m => !/application\/json/i.test(m[1])).map(m => m[2]).join('\n');
assert.ok(script.trim(), 'the explorer must ship executable JavaScript');
const context = vm.createContext({console});
vm.runInContext(script, context, {filename:'explorer_template.html'});
const E = context.Q82;
assert.ok(E, 'the explorer must expose its actual engine as Q82');
assert.equal(typeof E.parseCertificateJSON,'function','embedded certificate integers must have a lossless parser');
const plain = x => JSON.parse(JSON.stringify(x));
const equal = (actual, expected, label) => assert.deepEqual(plain(actual), plain(expected), label);
let assertions = 0, sampleCount = 0, parameterCount = 0, uiCount = 0;
function check(f) { f(); assertions++; }
function gcd(a,b) { a=a<0n?-a:a; b=b<0n?-b:b; while(b) [a,b]=[b,a%b]; return a; }
function q(s) { const [a,b='1']=String(s).split('/'); return [BigInt(a),BigInt(b)]; }
function canon(n,d=1n) { if(d<0n){n=-n;d=-d;} const g=gcd(n,d); n/=g;d/=g;return d===1n?String(n):`${n}/${d}`; }
function cmp(a,b) { const [n,d]=q(a),[m,e]=q(b); const x=n*e-m*d;return x<0n?-1:x>0n?1:0; }
function plus(a,b) {const [n,d]=q(a),[m,e]=q(b);return canon(n*e+m*d,d*e);}
function times(a,b) {const [n,d]=q(a),[m,e]=q(b);return canon(n*m,d*e);}
function minus(a,b) {const [m,e]=q(b);return plus(a,canon(-m,e));}
function interpolate(a,b,k,n) {return plus(a,times(minus(b,a),`${k}/${n}`));}
const triIntervals = [
  {dim:0,birth:'0',death:null,birth_index:0,death_index:null,cycle:[0],killer:null,zero:false},
  {dim:0,birth:'0',death:'1',birth_index:1,death_index:3,cycle:[0,1],killer:[3],zero:false},
  {dim:0,birth:'0',death:'1',birth_index:2,death_index:4,cycle:[0,2],killer:[4],zero:false},
  {dim:1,birth:'1',death:'2',birth_index:5,death_index:6,cycle:[3,4,5],killer:[6],zero:false}
];
const triP = {name:'f',values:['0','0','0','1','1','1','2'],order:[0,1,2,3,4,5,6],
  R:[[],[],[],[0,1],[0,2],[],[3,4,5]],V:[[0],[1],[2],[3],[4],[3,4,5],[6]],intervals:triIntervals};
const triG = {...triP,name:'g',values:triP.values.map(x=>plus(x,'1/3')),
  intervals:triIntervals.map(x=>({...x,birth:plus(x.birth,'1/3'),death:x.death===null?null:plus(x.death,'1/3')}))};
const triangle = {schema:'q82-certificate-v1',input:{id:'fixture-filled-simplex',title:'A filled simplex'},
  complex:{vertices:[0,1,2],edges:[[0,1],[0,2],[1,2]],faces:[[0,1,2]],simplices:[[0],[1],[2],[0,1],[0,2],[1,2],[0,1,2]],positions:{0:[0,0],1:[1,0],2:[0.5,1]}},
  boundaries:{d1:[[-1,-1,0],[1,0,-1],[0,1,1]],d2:[[1],[-1],[1]]},
  snf:{torsion:[]},homology:{betti_Q:[1,0,0],betti_F2:[1,0,0],free_rank:0,torsion:[]},
  queries:[{name:'face boundary',z:[1,-1,1],Z:{kind:'bound',chain:[1]},Q:{kind:'bound',chain:['1']},F2:{kind:'bound',chain:[1]}}],
  field_queries:[{name:'parity boundary',ring:'F2',z:[1,1,1],witness:{kind:'bound',chain:[1]}},{name:'half boundary',ring:'Q',z:['1/2','-1/2','1/2'],witness:{kind:'bound',chain:['1/2']}}],
  mv:null,persistence:[triP,triG],
  family:{range:['-1/2','1/2'],affine:[['0','1'],['0','-1'],['0','0'],['1','0'],['1','0'],['1','0'],['2','0']],walls:['0'],samples:[]},
  matchings:[{left:'f',right:'g',epsilon:'1/3',distance:'1/3',permutation:[0,1,2,3,4,5,6,7],strict_hall:{left:[0],neighbors:[]}}]};
const graphP = {name:'f',values:['0','0','0','0','1','1','1','1'],order:[0,1,2,3,4,5,6,7],
  R:[[],[],[],[],[0,1],[0,3],[1,2],[]],V:[[0],[1],[2],[3],[4],[5],[6],[4,5,6,7]],intervals:[
    {dim:0,birth:'0',death:null,birth_index:0,death_index:null,cycle:[0],killer:null,zero:false},
    {dim:0,birth:'0',death:'1',birth_index:1,death_index:4,cycle:[0,1],killer:[4],zero:false},
    {dim:0,birth:'0',death:'1',birth_index:2,death_index:6,cycle:[1,2],killer:[6],zero:false},
    {dim:0,birth:'0',death:'1',birth_index:3,death_index:5,cycle:[0,3],killer:[5],zero:false},
    {dim:1,birth:'1',death:null,birth_index:7,death_index:null,cycle:[4,5,6,7],killer:null,zero:false}
  ]};
const graph = {schema:'q82-certificate-v1',input:{id:'fixture-loop-cover',title:'A loop with a cover'},
  complex:{vertices:[0,1,2,3],edges:[[0,1],[0,3],[1,2],[2,3]],faces:[],simplices:[[0],[1],[2],[3],[0,1],[0,3],[1,2],[2,3]],positions:{0:[0,0],1:[1,0],2:[1,1],3:[0,1]}},
  boundaries:{d1:[[-1,-1,0,0],[1,0,-1,0],[0,0,1,-1],[0,1,0,1]],d2:[[],[],[],[]]},
  snf:{torsion:[]},homology:{betti_Q:[1,1,0],betti_F2:[1,1,0],free_rank:1,torsion:[]},
  queries:[{name:'loop',z:[1,-1,1,1],Q:{kind:'separate',alpha:['1','0','0','0'],pairing:'1'},F2:{kind:'separate',alpha:[1,0,0,0],pairing:1},Z:{kind:'obstruct',row:0,modulus:0,detector:[1,0,0,0],pairing:1}}],
  mv:{query:'loop',A:{vertices:[0,1,2],edges:[0,2],faces:[]},B:{vertices:[0,2,3],edges:[1,3],faces:[]},overlap:{vertices:[0,2],edges:[],faces:[]},a:[1,0,1,0],b:[0,1,0,-1],p:[-1,0,1,0],components:[[0],[2]],component_sums:[-1,1],betti_A_Q:[1,0,0],betti_B_Q:[1,0,0]},
  persistence:[graphP],family:null,matchings:[]};

// Detect float-based equality, wrong signs, and acceptance of zero denominators.
assert.equal(typeof E.createState(triangle).loadFieldQuery,'function','field-specific queries must load without inventing integral witnesses');
check(()=>assert.equal(E.Rat.str(E.Rat.parse('9007199254740993/9007199254740992')),'9007199254740993/9007199254740992'));
check(()=>assert.equal(E.Rat.cmp(E.Rat.parse('9007199254740993/9007199254740992'),E.Rat.parse('1')),1));
check(()=>assert.equal(E.Rat.str(E.Rat.add(E.Rat.parse('-2/3'),E.Rat.parse('5/6'))),'1/6'));
check(()=>assert.equal(E.Rat.str(E.Rat.parse('-.125')),'-1/8'));
check(()=>assert.throws(()=>E.Rat.parse('1/0')));
check(()=>assert.throws(()=>E.Rat.parse('NaN')));
check(()=>assert.throws(()=>E.Rat.parse('1/2/3')));
check(()=>equal(E.parseCertificateJSON('{"large":9007199254740993,"negative":-9007199254740993,"safe":17,"coordinate":1.25,"quoted":"9007199254740993 and \\"quoted\\""}'),
  {large:'9007199254740993',negative:'-9007199254740993',safe:17,coordinate:1.25,quoted:'9007199254740993 and "quoted"'}));
check(()=>assert.throws(()=>E.parseCertificateJSON('{"n":01}')));
check(()=>assert.equal(E.simplexCompare(['9007199254740993'],['9007199254740992']),1));
const huge=plain(triangle),hugeInteger='9007199254740993',vertexID=x=>String(BigInt(x)+9007199254740992n);
huge.complex.vertices=huge.complex.vertices.map(vertexID);huge.complex.edges=huge.complex.edges.map(x=>x.map(vertexID));huge.complex.faces=huge.complex.faces.map(x=>x.map(vertexID));huge.complex.simplices=huge.complex.simplices.map(x=>x.map(vertexID));
huge.complex.positions=Object.fromEntries(Object.entries(huge.complex.positions).map(([key,value])=>[vertexID(key),value]));
huge.queries=[{name:'large integral boundary',z:[hugeInteger,'-'+hugeInteger,hugeInteger],Z:{kind:'bound',chain:[hugeInteger]},Q:{kind:'bound',chain:[hugeInteger]},F2:{kind:'bound',chain:[1]}}];
const hugeJSON=JSON.stringify(huge).replace(/"(-?900719925474099[234])"(?=[:,\]])/g,'$1');
// Object keys remain JSON strings; only integer values are emitted unquoted.
const hugeDecoded=E.parseCertificateJSON(hugeJSON.replace(/([,{])(-?900719925474099[234]):/g,'$1"$2":'));
const hugeState=E.createState(hugeDecoded);hugeState.loadQuery(0);
check(()=>equal(hugeState.derive().boundary,[hugeInteger,'-'+hugeInteger,hugeInteger]));
check(()=>assert.equal(hugeState.derive().boundsPainted,true));
check(()=>equal(E.reduce(hugeDecoded,triP.values).intervals,triIntervals));

function rank(columns) {
  const pivots=new Map();let r=0;
  for(let x of columns){while(x){const p=x.toString(2).length-1;if(pivots.has(p))x^=pivots.get(p);else{pivots.set(p,x);r++;break;}}}
  return r;
}
function bettiAt(cert,values,tau) {
  const n0=cert.complex.vertices.length,n1=cert.complex.edges.length;
  const active=values.map(v=>cmp(v,tau)<=0),nv=active.slice(0,n0).filter(Boolean).length,
    ne=active.slice(n0,n0+n1).filter(Boolean).length,nf=active.slice(n0+n1).filter(Boolean).length;
  const cols1=cert.complex.edges.map((_,j)=>active[n0+j]?cert.boundaries.d1.reduce((x,row,i)=>x|((BigInt(Math.abs(row[j])%2))<<BigInt(i)),0n):0n);
  const cols2=cert.complex.faces.map((_,j)=>active[n0+n1+j]?cert.boundaries.d2.reduce((x,row,i)=>x|((BigInt(Math.abs(row[j])%2))<<BigInt(i)),0n):0n);
  const r1=rank(cols1),r2=rank(cols2);return [nv-r1,ne-r1-r2,nf-r2];
}
function verifyPersistence(cert,p) {
  const actual=E.reduce(cert,p.values);
  for(const key of ['values','order','R','V','intervals'])check(()=>equal(actual[key],p[key],`${cert.input.id} ${p.name}: ${key}`));
  sampleCount++;
  const state=E.createState(cert);state.setFiltration(p.name);
  for(const tau of [...new Set(p.values.flatMap(v=>[minus(v,'1/9007199254740993'),v,plus(v,'1/9007199254740993')]))]){
    state.setThreshold(tau);
    check(()=>equal(state.activeIndices(),p.values.flatMap((v,i)=>cmp(v,tau)<=0?[i]:[]),'threshold membership is exact'));
    const alive=[0,0,0];for(const b of actual.intervals)if(cmp(b.birth,tau)<=0&&(b.death===null||cmp(tau,b.death)<0))alive[b.dim]++;
    check(()=>equal(alive,bettiAt(cert,p.values,tau),'barcode equals independently computed sublevel Betti ranks'));
  }
}
function verifyCertificate(cert) {
  for(const p of cert.persistence)verifyPersistence(cert,p);
  if(cert.family)for(let k=0;k<=16;k++){
    const t=interpolate(...cert.family.range,k,16),want=cert.family.affine.map(([a,b])=>plus(a,times(b,t)));
    const s=E.createState(cert);s.setParameter(t);check(()=>equal(s.values,want,'rational affine evaluation'));
    const sorted=want.map((_,i)=>i).sort((i,j)=>cmp(want[i],want[j])||cert.complex.simplices[i].length-cert.complex.simplices[j].length||i-j);
    check(()=>equal(s.persistence.order,sorted,'rational filtration order'));
    for(const tau of new Set(want)){
      s.setThreshold(tau);const alive=[0,0,0];for(const b of s.persistence.intervals)if(cmp(b.birth,tau)<=0&&(b.death===null||cmp(tau,b.death)<0))alive[b.dim]++;
      check(()=>equal(alive,bettiAt(cert,want,tau),'family barcode agrees with independent ranks'));
    }
    parameterCount++;
  }
  for(let i=0;i<cert.queries.length;i++)for(const ring of ['Z','Q','F2']){
    const s=E.createState(cert);s.setRing(ring);s.loadQuery(i);const d=s.derive();
    check(()=>assert.equal(d.isCycle,true,'loaded query is a cycle'));
    if(cert.queries[i][ring].kind==='bound')check(()=>assert.equal(d.boundsPainted,true,'loaded bounding chain has exact boundary'));
    else check(()=>assert.notEqual(d.pairing,'0','loaded separating witness pairs nontrivially'));
    check(()=>assert.equal(d.witnessValid,true,'the displayed witness is checked by the live arithmetic engine'));
  }
  for(let i=0;i<cert.snf.torsion.length;i++){
    const s=E.createState(cert);s.loadTorsion(i,'chain');check(()=>assert.equal(s.derive().boundsPainted,true,'integral torsion bounding multiple'));
    s.loadTorsion(i,'gamma');check(()=>assert.equal(s.derive().isCycle,true));
    s.setRing('F2');check(()=>assert.equal(s.derive().isCycle,true));
  }
  for(let i=0;i<(cert.field_queries||[]).length;i++){
    const s=E.createState(cert);s.loadFieldQuery(i);check(()=>assert.equal(s.ring,cert.field_queries[i].ring));check(()=>assert.equal(s.derive().witnessValid,true));
    s.setRing('Z');check(()=>assert.equal(s.witness,null,'changing a field-specific query to integers clears its witness'));check(()=>assert.ok(s.derive().edge.every(x=>x==='0'),'changing a field-specific query clears the old field coefficients'));
  }
  for(let i=0;i<cert.matchings.length;i++){
    const info=E.matchingInfo(cert,i);check(()=>assert.equal(info.valid,true,'stored matching and strict Hall witness are exact'));
    check(()=>assert.equal(info.distance,cert.matchings[i].distance));
  }
}
verifyCertificate(triangle);verifyCertificate(graph);

// Catch dropped orientation signs, non-field coefficient coercion, and lost state.
const paint=E.createState(triangle);
paint.paintFace(0,'1','toggle');check(()=>equal(paint.derive().boundary,['1','-1','1']));
check(()=>equal(paint.derive().boundarySquared,['0','0','0']));
paint.copyBoundary();check(()=>assert.equal(paint.derive().boundsPainted,true));
paint.paintEdge(0,'1','toggle');check(()=>assert.equal(paint.derive().isCycle,false));
paint.setRing('F2');check(()=>equal(paint.derive().boundary,['1','1','1']));
paint.setRing('Q');paint.paintFace(0,'1/2','set');check(()=>equal(paint.derive().boundary,['1/2','-1/2','1/2']));
check(()=>assert.throws(()=>paint.setRing('Z')));check(()=>assert.equal(paint.ring,'Q'));
check(()=>assert.throws(()=>paint.setRing('F2')));paint.clear();paint.setRing('Z');
check(()=>assert.throws(()=>paint.paintEdge(0,'1/3','set')));
const cover=E.createState(graph);cover.loadMV();cover.setCover('overlap');
check(()=>equal(cover.derive().vertexBoundary,['0','0','0','0']));
check(()=>equal(cover.mvDerived().p,['-1','0','1','0']));
check(()=>equal(cover.mvDerived().componentSums,['-1','1']));
check(()=>equal(cover.visibleIndices(),[0,2]));
cover.setRing('F2');check(()=>equal(cover.mvDerived().componentSums,['1','1']));
const exact=E.createState(triangle);exact.setParameter('9007199254740992/18014398509481985');
check(()=>assert.equal(exact.values[0],'9007199254740992/18014398509481985'));
const previous=exact.t;check(()=>assert.throws(()=>exact.setParameter('3/4')));check(()=>assert.equal(exact.t,previous));
exact.setParameterGrid(333);check(()=>assert.equal(exact.t,'-167/1000'));
exact.setThreshold('9007199254740992/9007199254740993');check(()=>equal(exact.activeIndices(),[0,1,2]));
const forged=plain(triangle);forged.matchings[0].distance='0';check(()=>assert.equal(E.matchingInfo(forged,0).valid,false));

// A small DOM double supplies browser primitives; production event handlers,
// rendering, arithmetic and state transitions are executed without replacements.
class Node {
  constructor(id){this.id=id;this.value='';this.textContent='';this.innerHTML='';this.checked=false;this.hidden=false;this.disabled=false;this.dataset={};this.listeners={};this.attributes={};}
  addEventListener(type,f){(this.listeners[type]??=[]).push(f);}
  setAttribute(k,v){this.attributes[k]=String(v);}
  getAttribute(k){return this.attributes[k]??null;}
  closest(selector){const m=selector.match(/^\[data-([\w-]+)\]$/);if(!m)return null;const k=m[1].replace(/-([a-z])/g,(_,x)=>x.toUpperCase());return this.dataset[k]===undefined?null:this;}
  dispatch(type,extra={}){const ev={type,target:this,currentTarget:this,preventDefault(){},...extra};for(const f of this.listeners[type]??[])f(ev);uiCount++;}
}
const nodes=new Map([...html.matchAll(/\bid="([^"]+)"/g)].map(m=>[m[1],new Node(m[1])]));
const doc={getElementById(id){assert.ok(nodes.has(id),`document element #${id} exists`);return nodes.get(id);}};
const app=E.mount(doc,[triangle,graph]);
const element=id=>doc.getElementById(id);
element('paint-coefficient').value='1';const faceTarget=new Node('face');faceTarget.dataset.face='0';
element('complex-svg').dispatch('click',{target:faceTarget});check(()=>equal(app.state.derive().boundary,['1','-1','1']));
element('copy-boundary').dispatch('click');check(()=>assert.equal(app.state.derive().boundsPainted,true));
element('ring-select').value='F2';element('ring-select').dispatch('change');check(()=>equal(app.state.derive().boundary,['1','1','1']));
element('t-exact').value='1/7';element('t-exact').dispatch('change');check(()=>assert.equal(app.state.values[0],'1/7'));
element('t-grid').value='333';element('t-grid').dispatch('input');check(()=>assert.equal(app.state.t,'-167/1000'));
element('tau-exact').value='1/2';element('tau-exact').dispatch('change');check(()=>equal(app.state.activeIndices(),[0,1,2]));
element('tau-exact').value='1/0';element('tau-exact').dispatch('change');check(()=>assert.equal(app.state.tau,'1/2'));check(()=>assert.ok(element('message').textContent.length));
element('query-select').value='0';element('query-select').dispatch('change');check(()=>assert.equal(app.state.derive().boundsPainted,true));
element('query-select').value='field:0';element('query-select').dispatch('change');check(()=>equal(app.state.z,['1','1','1']));check(()=>assert.equal(app.state.derive().witnessValid,true));
element('query-select').value='field:1';element('query-select').dispatch('change');check(()=>assert.equal(app.state.ring,'Q'));check(()=>equal(app.state.derive().boundary,['1/2','-1/2','1/2']));
element('ring-select').value='Z';element('ring-select').dispatch('change');check(()=>equal(app.state.z,['0','0','0']));check(()=>assert.equal(app.state.witness,null));
element('show-matching').checked=true;element('show-matching').dispatch('change');check(()=>assert.equal(app.state.showMatching,true));
check(()=>assert.ok(element('diagram-svg').innerHTML.includes('data-match='),'matching overlay is rendered'));
const intervalTarget=new Node('interval');intervalTarget.dataset.interval='3';element('barcode-svg').dispatch('click',{target:intervalTarget});
check(()=>assert.equal(app.state.selectedInterval,3));
element('t-exact').value='-1/7';element('t-exact').dispatch('change');check(()=>assert.equal(app.state.selectedInterval,3,'parameter scrubbing keeps the selected barcode row visible'));
element('paint-interval').dispatch('click');check(()=>assert.equal(app.state.derive().boundsPainted,true));
element('world-select').value='1';element('world-select').dispatch('change');check(()=>assert.equal(app.state.cert.input.id,graph.input.id));
element('query-select').value='0';element('query-select').dispatch('change');
check(()=>assert.ok(element('complex-svg').innerHTML.includes('data-witness-edge="0"'),'the integral detector is drawn on its nonzero edge support'));
element('ring-select').value='F2';element('ring-select').dispatch('change');
check(()=>assert.ok(element('complex-svg').innerHTML.includes('α=1'),'the field cocycle weight is drawn in the canonical edge orientation'));
element('ring-select').value='Z';element('ring-select').dispatch('change');
element('mv-load').dispatch('click');element('cover-select').value='overlap';element('cover-select').dispatch('change');
check(()=>equal(app.state.visibleIndices(),[0,2]));check(()=>assert.ok(element('mv-detail').textContent.includes('-1')));
element('clear-paint').dispatch('click');check(()=>equal(app.state.derive().edge,['0','0','0','0']));
check(()=>assert.ok(element('incidence-body').innerHTML.includes('[0,3]'),'abstract incidence table is generated from simplex vertex IDs'));

function verifyUI(cert) {
  const localNodes=new Map([...html.matchAll(/\bid="([^"]+)"/g)].map(m=>[m[1],new Node(m[1])]));
  const localDoc={getElementById(id){assert.ok(localNodes.has(id));return localNodes.get(id);}};
  const ui=E.mount(localDoc,[cert]),n=id=>localDoc.getElementById(id);
  check(()=>assert.equal(n('message').textContent,''));
  for(let i=0;i<cert.queries.length;i++){
    n('query-select').value=String(i);n('query-select').dispatch('change');
    for(const ring of ['Q','F2','Z']){n('ring-select').value=ring;n('ring-select').dispatch('change');check(()=>assert.equal(ui.state.derive().witnessValid,true));check(()=>assert.equal(n('message').textContent,''));}
  }
  for(let i=0;i<(cert.field_queries||[]).length;i++){
    n('query-select').value='field:'+i;n('query-select').dispatch('change');check(()=>assert.equal(ui.state.derive().witnessValid,true));check(()=>assert.equal(ui.state.ring,cert.field_queries[i].ring));
    n('ring-select').value='Z';n('ring-select').dispatch('change');check(()=>assert.equal(n('query-select').value,''));check(()=>assert.equal(n('message').textContent,''));
  }
  if(cert.family){n('t-grid').value='317';n('t-grid').dispatch('input');check(()=>assert.equal(ui.state.t,interpolate(...cert.family.range,317,1000)));}
  n('tau-grid').value='317';n('tau-grid').dispatch('input');
  const lo=ui.state.values.reduce((a,b)=>cmp(a,b)<0?a:b),hi=ui.state.values.reduce((a,b)=>cmp(a,b)>0?a:b);
  check(()=>assert.equal(ui.state.tau,interpolate(minus(lo,'1/2'),plus(hi,'1/2'),317,1000)));
  if(cert.mv){n('mv-load').dispatch('click');n('cover-select').value='overlap';n('cover-select').dispatch('change');check(()=>assert.equal(ui.state.mvDerived().equal,true));check(()=>assert.equal(n('message').textContent,''));}
  for(let i=0;i<cert.snf.torsion.length;i++){
    n('torsion-select').value=String(i);n('torsion-select').dispatch('change');
    n('torsion-gamma').dispatch('click');check(()=>assert.equal(ui.state.derive().isCycle,true));
    n('torsion-multiple').dispatch('click');check(()=>equal(ui.state.z,cert.snf.torsion[i].cycle.map(x=>times(x,cert.snf.torsion[i].order))));
    n('torsion-chain').dispatch('click');check(()=>assert.equal(ui.state.derive().boundsPainted,true));
  }
  if(cert.matchings.length){n('show-matching').checked=true;n('show-matching').dispatch('change');for(let i=0;i<cert.matchings.length;i++){n('matching-select').value=String(i);n('matching-select').dispatch('change');check(()=>assert.equal(n('message').textContent,''));}}
}

// A directory argument is intentionally generic: post-freeze certificates are
// replayed without editing the test program or naming a new topological world.
let paths=process.argv.slice(2);
if(!paths.length&&fs.existsSync(path.join(base,'certificates')))paths=[path.join(base,'certificates')];
const files=[];
for(const p of paths){const stat=fs.statSync(p);if(stat.isDirectory())for(const name of fs.readdirSync(p).sort())if(name.endsWith('.json'))files.push(path.join(p,name));else{}else files.push(p);}
let external=0;
for(const filename of files){const data=E.parseCertificateJSON(fs.readFileSync(filename,'utf8'));const certs=Array.isArray(data)?data:[data];for(const cert of certs)if(cert.schema==='q82-certificate-v1'){verifyCertificate(cert);verifyUI(cert);external++;}}
const compiled=path.join(base,'explorer.html');
if(fs.existsSync(compiled)){
  const compiledHtml=fs.readFileSync(compiled,'utf8'),dataMatch=compiledHtml.match(/<script\b[^>]*id="q82-data"[^>]*>([\s\S]*?)<\/script>/);
  check(()=>assert.ok(dataMatch,'compiled explorer embeds its certificates'));
  const embedded=E.parseCertificateJSON(dataMatch[1]);check(()=>assert.ok(embedded.length>0));
  for(const cert of embedded)check(()=>assert.ok(cert.schema==='q82-certificate-v1'));
}
console.log(JSON.stringify({status:'PASS',assertions,persistence_samples:sampleCount,rational_parameters:parameterCount,ui_events:uiCount,external_certificates:external,engine:'actual embedded JavaScript',arithmetic:'BigInt exact rationals'}));
