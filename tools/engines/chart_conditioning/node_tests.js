#!/usr/bin/env node
/* Execute the exact script shipped in the generated page, then compare its
 * decisions against the independent isolated Python checker. No npm modules. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const vm = require('node:vm');
const cp = require('node:child_process');
const crypto = require('node:crypto');
const root = __dirname;
let checks = 0, checkerQueries = 0;
function check(value, message) { assert.ok(value, message); checks++; }
function equal(actual, expected, message) {
  assert.deepEqual(JSON.parse(JSON.stringify(actual)), expected, message); checks++;
}
function canonical(x) {
  if (Array.isArray(x)) return '[' + x.map(canonical).join(',') + ']';
  if (x && typeof x === 'object') return '{' + Object.keys(x).sort().map(k => JSON.stringify(k) + ':' + canonical(x[k])).join(',') + '}';
  return JSON.stringify(x);
}
function fixture() {
  const instance = {schema:'q75.instance.v1', id:'ui-rational-order', world:'test',
    title:'Exact order threshold fixture', points:[{id:'a',xy:['1/4','1/2']},{id:'b',xy:['1/2','1/2']}], lines:[],
    predicates:[{id:'order',kind:'order',left:'a',right:'b',axis:0},{id:'sites',kind:'d2',sites:['a','b']}],
    charts:[{id:'raw',kind:'affine',matrix:[['1','0'],['0','1']],offset:['0','0']},{id:'stretch',kind:'affine',matrix:[['2','0'],['0','1']],offset:['-1/4','0']}],
    required_laws:['order_x'],structures:[],regions:[],programs:[],grid_resolutions:[1,2,3,4,8]};
  const ledger=['affine_combination','collinearity','convexity','face_lattice','incidence','order_x','orientation','root_order','segment_topology'];
  const candidate=(id,xy,mu,kappa,grid,similar)=>({id,valid:true,points:[{id:'a',xy:['1/4','1/2']},{id:'b',xy:[xy,'1/2']}],lines:[],ledger:[...ledger,...(similar?['euclidean_similarity']:[])].sort(),margins:[{id:'order',value:mu},{id:'sites',value:mu}],mu,kappa,grid_safe_N:grid,snaps:[]});
  return {instance,report:{schema:'q75.certificate.v1',id:instance.id,instance_sha256:crypto.createHash('sha256').update(canonical(instance)).digest('hex'),candidates:[candidate('raw','1/2','1/8','8',5,true),candidate('stretch','3/4','1/4','4',3,false)],best:'stretch',optima:[]}};
}
function unitHTML(temp) {
  const builder = path.join(root,'build_explorer.py');
  check(fs.existsSync(builder), 'missing builder: tests require an actual generated HTML artifact');
  const {instance,report}=fixture();
  const ip=path.join(temp,'unit-instance.json'),rp=path.join(temp,'unit-report.json'),hp=path.join(temp,'unit-explorer.html');
  fs.writeFileSync(ip,JSON.stringify(instance));fs.writeFileSync(rp,JSON.stringify(report));
  const built=cp.spawnSync('python3',[builder,hp,ip,rp],{encoding:'utf8'});
  assert.equal(built.status,0,built.stderr || built.stdout);
  const first=fs.readFileSync(hp,'utf8');
  const rebuilt=cp.spawnSync('python3',[builder,hp,ip,rp],{encoding:'utf8'});
  assert.equal(rebuilt.status,0,rebuilt.stderr);
  equal(fs.readFileSync(hp,'utf8'),first,'deterministic builder');
  return hp;
}
function pageHarness(html) {
  const dataMatch=html.match(/<script id="q75-data" type="application\/json">([\s\S]*?)<\/script>/);
  const engineMatch=html.match(/<script id="q75-engine">([\s\S]*?)<\/script>/);
  check(Boolean(dataMatch && engineMatch),'page must embed dataset and executable engine');
  const nodes={};
  for(const m of html.matchAll(/\bid="([^"]+)"/g)) nodes[m[1]]={id:m[1],value:'',textContent:'',innerHTML:'',checked:false,className:'',dataset:{},listeners:{},
    addEventListener(kind,fn){(this.listeners[kind]??=[]).push(fn);},
    dispatch(kind){for(const fn of this.listeners[kind]||[])fn({target:this,type:kind});},
    setAttribute(k,v){this[k]=v;},getAttribute(k){return this[k];}};
  nodes['q75-data'].textContent=dataMatch[1];
  const document={getElementById:id=>nodes[id]||null};
  const context={document,console,BigInt,Map,Set,Math,JSON,Number,String,Boolean,Object,Array,Error,RegExp};
  context.window=context;context.globalThis=context;
  vm.createContext(context);vm.runInContext(engineMatch[1],context,{filename:'generated-explorer.html',timeout:10000});
  check(Boolean(context.Q75),'generated page exports Q75 API');
  return {api:context.Q75,nodes,data:JSON.parse(dataMatch[1])};
}
function coreChecks(api) {
  // These literals catch binary-float decisions, sign errors, half-tie changes,
  // equality accepted as strictness, and false disjointness at a snapped touch.
  equal(api.str(api.rat('18/24')),'3/4','rational normalization');
  equal(api.str(api.rat('-0.125')),'-1/8','decimal input is exact');
  equal(api.cmp('9007199254740993/9007199254740992','1'),1,'comparison beyond double precision');
  equal(api.str(api.mul('999999999999999999999','1/3')),'333333333333333333333','large rational product');
  equal(api.str(api.snap('1/4','2')),'1/2','positive half-up tie');
  equal(api.str(api.snap('-1/4','2')),'0','negative half-up tie');
  equal(api.str(api.snap('-3/4','2')),'-1/2','negative floor arithmetic');
  equal(api.str(api.snap('1/9007199254740993','9007199254740993')),'1/9007199254740993','large grid resolution');
  assert.throws(()=>api.rat('1/0'));checks++;
  assert.throws(()=>api.snap('1/2','0'));checks++;
  assert.throws(()=>api.rat(0.1),/exact|string/i);checks++;
  assert.throws(()=>api.snap('1/2',9007199254740992),/exact|string/i);checks++;
  const scene={points:[{id:'a',xy:['0','0']},{id:'b',xy:['1','0']},{id:'c',xy:['1/2','0']},{id:'d',xy:['1/2','1']},{id:'e',xy:['0','1']},{id:'f',xy:['1','1']},{id:'g',xy:['1/2','-1']}],lines:[{id:'x',abc:['1','0','0']}]};
  const cases=[
    [{kind:'line_side',point:'a',line:'x',sign:1},false],
    [{kind:'line_side',point:'b',line:'x',sign:1},true],
    [{kind:'order',left:'a',right:'c',axis:0},true],
    [{kind:'order',left:'a',right:'c',axis:1},false],
    [{kind:'orientation',points:['a','b','d'],sign:1},true],
    [{kind:'orientation',points:['a','b','c'],sign:1},false],
    [{kind:'orientation',points:['a','d','b'],sign:1},false],
    [{kind:'vertex_edge',point:'c',edge:['a','b']},false],
    [{kind:'vertex_edge',point:'d',edge:['a','b']},true],
    [{kind:'edge_edge',edges:[['a','b'],['e','f']]},true],
    [{kind:'edge_edge',edges:[['a','b'],['c','d']]},false],
    [{kind:'edge_edge',edges:[['a','b'],['g','d']]},false],
    [{kind:'d2',sites:['a','b','d']},true]
  ];
  for(const [predicate,want]of cases)equal(api.evaluate(scene,predicate),want,'exact '+predicate.kind+' truth');
  const duplicate={points:[{id:'a',xy:['1/2','1/2']},{id:'b',xy:['2/4','2/4']}],lines:[]};
  equal(api.evaluate(duplicate,{kind:'d2',sites:['a','b']}),false,'D2 compares rational positions');
  assert.throws(()=>api.evaluate(scene,{kind:'unknown'}));checks++;
  const {instance,report}=fixture(),raw=report.candidates[0];
  equal(api.decide(instance,raw,'1/16','1'),{robust:true,failed:[],gridCertified:false},'strict noise succeeds while grid certificate fails');
  equal(api.decide(instance,raw,'1/8','2'),{robust:false,failed:['order','sites'],gridCertified:false},'boundary is not robust and grid coalesces');
  equal(api.decide(instance,raw,'0','4'),{robust:true,failed:[],gridCertified:false},'grid-error equality does not satisfy the strict certificate');
  equal(api.decide(instance,raw,'3/16','5'),{robust:false,failed:[],gridCertified:true},'noise and grid budgets are independent');
}
function controlChecks(api,nodes,data) {
  const system=data.systems[0],accepted=system.report.candidates.filter(c=>c.valid);
  nodes.epsilon.value='0';nodes.epsilon.dispatch('input');
  check(api.state.last.raw.robust,'epsilon input updates strict decision');
  nodes.epsilon.value=nodes['raw-mu'].textContent;nodes.epsilon.dispatch('input');
  check(!api.state.last.raw.robust,'equality input removes strict certificate');
  nodes.resolution.value='2';nodes.resolution.dispatch('input');
  equal(String(api.state.N),'2','resolution control updates grid');
  nodes['resolution-slider'].value='7';nodes['resolution-slider'].dispatch('input');
  equal(String(api.state.N),'128','resolution slider updates exact power-of-two grid');
  nodes['noise-slider'].value='1000';nodes['noise-slider'].dispatch('input');
  check(!api.state.last.selected.robust,'noise slider exactly at selected mu is not robust');
  if(accepted.length>1){nodes.chart.value=accepted[0].id;nodes.chart.dispatch('change');equal(api.state.chart,accepted[0].id,'chart event changes selected comparison');}
  if(data.systems.length>1){const second=data.systems[data.systems.length-1];nodes.world.value=String(second.instance.world);nodes.world.dispatch('change');nodes.system.value=second.instance.id;nodes.system.dispatch('change');equal(api.state.system,second.instance.id,'world and system events switch dataset');}
  nodes.epsilon.value='1/0';nodes.epsilon.dispatch('input');
  check(Boolean(nodes['input-error'].textContent),'malformed rational input is visibly rejected');
  nodes.epsilon.value='0';nodes.epsilon.dispatch('input');
  equal(nodes['input-error'].textContent,'','valid input clears error');
  check(nodes['raw-svg'].innerHTML.includes('<circle'),'original scene renders points');
  check(nodes['chart-svg'].innerHTML.includes('<circle'),'preconditioned scene renders points');
}
function renderingChecks(html) {
  function revisedPage(pair) {
    pair.report.instance_sha256=crypto.createHash('sha256').update(canonical(pair.instance)).digest('hex');
    const payload={schema:'q75.explorer.v1',systems:[pair]};
    return pageHarness(html.replace(/(<script id="q75-data" type="application\/json">)[\s\S]*?(<\/script>)/,(_,a,b)=>a+JSON.stringify(payload)+b));
  }
  const grouped=fixture();
  grouped.instance.points[0].xy[1]='1/4';grouped.instance.points[1].xy[1]='1/4';
  grouped.instance.points.push({id:'c',xy:['1/4','3/4']},{id:'d',xy:['1/2','3/4']});
  grouped.instance.predicates.push({id:'other-sites',kind:'d2',sites:['c','d']});
  for(const candidate of grouped.report.candidates){
    candidate.points[0].xy[1]='1/4';candidate.points[1].xy[1]='1/4';
    candidate.points.push({id:'c',xy:[candidate.points[0].xy[0],'3/4']},{id:'d',xy:[candidate.points[1].xy[0],'3/4']});
    candidate.margins.push({id:'other-sites',value:candidate.mu});
  }
  const groupedSVG=revisedPage(grouped).nodes['raw-svg'].innerHTML;
  const cells=[...groupedSVG.matchAll(/<polygon points="([^"]+)"/g)].map(m=>m[1].split(' ').map(p=>p.split(',')[1]));
  equal(cells.length,4,'two independent two-site families render four cells');
  check(cells.every(ys=>ys.includes('35')&&ys.includes('435')),'independent D2 diagrams retain their own full-height cells');
  const huge=fixture(),D=10n**400n;
  huge.instance.points[0].xy[0]=String(D/4n+1n)+'/'+String(D);
  huge.instance.points[1].xy[0]=String(D/2n+1n)+'/'+String(D);
  huge.report.candidates[0].points=JSON.parse(JSON.stringify(huge.instance.points));
  huge.report.candidates[1].points[0].xy[0]=String(D/8n+1n)+'/'+String(D/2n);
  huge.report.candidates[1].points[1].xy[0]=String(3n*D/8n+1n)+'/'+String(D/2n);
  const hugeNodes=revisedPage(huge).nodes;
  for(const id of ['raw-svg','chart-svg'])check(!/NaN|Infinity/.test(hugeNodes[id].innerHTML),'large exact rational coordinates paint finite SVG coordinates');
}
function agreement(api,data,temp) {
  const checker=path.join(root,'checker.py');
  check(fs.existsSync(checker),'independent checker exists');
  for(let i=0;i<data.systems.length;i++){
    const s=data.systems[i],ip=path.join(temp,`instance-${i}.json`),rp=path.join(temp,`report-${i}.json`);
    fs.writeFileSync(ip,s.instance_json || JSON.stringify(s.instance));fs.writeFileSync(rp,s.report_json || JSON.stringify(s.report));
    for(const candidate of s.report.candidates.filter(c=>c.valid)){
      const mu=api.rat(candidate.mu),eps=[api.str(api.div(mu,'2')),api.str(mu),api.str(api.mul(mu,'3/2'))];
      const boundary=candidate.grid_safe_N===null?[]:[String(candidate.grid_safe_N),...(BigInt(candidate.grid_safe_N)>1n?[String(BigInt(candidate.grid_safe_N)-1n)]:[])];
      const ns=[...new Set(['1','2','3',...s.instance.grid_resolutions.map(String),...boundary])];
      const queries=eps.map((e,j)=>[e,ns[j%ns.length]]).concat(ns.map(n=>['0',n]));
      for(const [epsilon,N]of queries){
        const proc=cp.spawnSync('python3',['-I',checker,'--query',ip,rp,candidate.id,epsilon,N],{encoding:'utf8',timeout:30000});
        assert.equal(proc.status,0,`${s.instance.id}/${candidate.id}: ${proc.stderr || proc.stdout}`);
        const want=JSON.parse(proc.stdout),got=api.decide(s.instance,candidate,epsilon,N);
        equal({robust:got.robust,failed:got.failed},{robust:want.robust,failed:want.failed},`${s.instance.id}/${candidate.id} eps=${epsilon} N=${N}`);checkerQueries++;
        equal(got.gridCertified,candidate.grid_safe_N!==null&&BigInt(N)>=BigInt(candidate.grid_safe_N),'exact grid gate agrees with checker-verified strict integer threshold');
      }
      for(const snap of candidate.snaps)equal(api.decide(s.instance,candidate,'0',String(snap.N)).failed,snap.failed,'reported snapped witness');
    }
  }
}
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'q75-node-'));
try{
  const supplied=process.argv.slice(2).filter(a=>a!=='--unit');
  const htmlPath=supplied[0] || unitHTML(temp),html=fs.readFileSync(htmlPath,'utf8');
  const {api,nodes,data}=pageHarness(html);
  coreChecks(api);controlChecks(api,nodes,data);renderingChecks(html);
  if(supplied.length && !process.argv.includes('--unit'))agreement(api,data,temp);
  console.log(JSON.stringify({status:'ok',checks,checker_queries:checkerQueries,systems:data.systems.length,html:path.basename(htmlPath)}));
}finally{fs.rmSync(temp,{recursive:true,force:true});}
