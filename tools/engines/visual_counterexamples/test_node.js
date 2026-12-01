#!/usr/bin/env node
'use strict';
// State and real input-handler agreement for the exact script bytes in the HTML.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const os = require('os');
const assert = require('assert/strict');
const cp = require('child_process');
const ROOT = __dirname;
assert.ok(fs.existsSync(path.join(ROOT, 'viewer.js')), 'viewer.js must exist and export the exact state evaluator');
const api = require(path.join(ROOT, 'viewer.js'));
assert.equal(typeof api.state, 'function', 'viewer must export state(result, front, t)');
assert.equal(typeof api.init, 'function', 'viewer must export browser init(document)');

function fixtures() {
  const polynomial = {claim:{kind:'polynomial', terms:[{c:'1',e:[0,0]},{c:'-1',e:[2,0]},{c:'2',e:[1,1]},{c:'-1',e:[0,2]}]},front:[{path:{start:['0','0'],end:['2','0']}}]};
  const graph = {claim:{kind:'graph'},front:[{witness:{n:3},path:{start_edges:[[0,1],[1,2]],end_edges:[[0,1],[0,2],[1,2]]}}]};
  const polygons = {claim:{kind:'polygons',bound:'3',polygons:[[['-1','0','0','-1']],[['0','-1','0','-1']],[['1','1','1','0']]]},front:[{path:{start:'0',end:'1',multipliers:['1/3','0','0','0','0','1/3','0','0','0','0','1/3','0','0','0','0']}}]};
  return {polynomial, graph, polygons};
}
const f = fixtures();
assert.deepEqual(api.state(f.polynomial,0,'1/3'),{front:0,t:'1/3',truth:true,boundary:false,values:{point:['2/3','0'],f:'5/9'}});
assert.deepEqual(api.state(f.polynomial,0,'1/2'),{front:0,t:'1/2',truth:true,boundary:true,values:{point:['1','0'],f:'0'}});
assert.equal(api.state(f.polynomial,0,'1').values.f,'-3');
assert.deepEqual(api.state(f.graph,0,'1/2'),{front:0,t:'1/2',truth:true,boundary:false,values:{edges:[[0,1],[1,2]],monochromatic_min:0}});
assert.deepEqual(api.state(f.graph,0,'1'),{front:0,t:'1',truth:false,boundary:true,values:{edges:[[0,1],[0,2],[1,2]],monochromatic_min:1}});
assert.deepEqual(api.state(f.polygons,0,'1/3'),{front:0,t:'1/3',truth:true,boundary:false,values:{parameter:'1/3',separation_gap:'-1/9'}});
assert.equal(api.state(f.polygons,0,'1/2').boundary,true);
assert.equal(api.state(f.polygons,0,'1').values.separation_gap,'1/3');
for (const bad of ['NaN','1.0','2/4','01','-0','1/0','1/-2','-1/3','4/3',1,null]) assert.throws(()=>api.state(f.polynomial,0,bad),undefined,`Reject invalid t ${bad}`);
assert.throws(()=>api.state(f.polynomial,3,'0'));
const enormous='9007199254740993123456789/18014398509481986246913579';
const huge=api.state(f.polynomial,0,enormous);
assert.equal(huge.t,enormous);
assert.equal(huge.truth,true);
assert.notEqual(huge.values.f,'0','arbitrary precision prevents rounding a strict sign to zero');

class Element {
  constructor(id) { this.id=id; this.value=''; this.textContent=''; this.innerHTML=''; this.disabled=false; this.hidden=false; this.attrs={}; this.events={}; this.dataset={}; this.children=[]; }
  addEventListener(type, fn) { (this.events[type] ||= []).push(fn); }
  setAttribute(k,v) { this.attrs[k]=String(v); }
  removeAttribute(k) { delete this.attrs[k]; }
  appendChild(v) { this.children.push(v); return v; }
  replaceChildren(...v) { this.children=v; }
  dispatch(type) { assert.ok(this.events[type]?.length,`${this.id} binds ${type}`); for(const fn of this.events[type]) fn({target:this,preventDefault(){}}); }
}
function documentHarness(data) {
  const elements = {};
  const ids=['q74-data','case-select','front-select','path-slider','exact-t','apply-t','restart','finish','threshold-before','threshold-after','status','title','summary','quality','threshold','readout','diagram','evidence','error','time-value','slider-label','case-count','axis-label','path-description'];
  for(const id of ids) elements[id]=new Element(id);
  elements['q74-data'].textContent=JSON.stringify(data);
  const doc={readyState:'complete',getElementById:id=>elements[id]||null,createElement:tag=>new Element(tag),createElementNS:(ns,tag)=>new Element(tag),addEventListener(){}};
  return {doc,elements};
}
function rational(a,b=1n) {
  a=BigInt(a); b=BigInt(b); let x=a<0n?-a:a,y=b; while(y){const z=x%y;x=y;y=z;} a/=x;b/=x;return b===1n?String(a):`${a}/${b}`;
}
function parseR(s){const a=s.split('/');return [BigInt(a[0]),BigInt(a[1]||'1')];}
function addR(a,b){const [x,y]=parseR(a),[u,v]=parseR(b);return rational(x*v+u*y,y*v);}
function cmpR(a,b){const [x,y]=parseR(a),[u,v]=parseR(b);return x*v<u*y?-1:x*v>u*y?1:0;}
function samplesFor(result, front) {
  const values=new Set(['0','1']);
  for(let i=0;i<=100;i++)values.add(rational(i,100));
  if(front===(result.selected===null?0:result.selected))for(let i=0;i<=1000;i++)values.add(rational(i,1000));
  values.add('1/3');values.add('2/3');
  const threshold=result.front[front].path.threshold;
  if(threshold.kind==='rational') {
    values.add(threshold.value);
    for(const h of ['1/1000','1/1048576']) for(const s of [h,'-'+h]) { const t=addR(threshold.value,s);if(cmpR(t,'0')>=0&&cmpR(t,'1')<=0)values.add(t); }
  } else if(threshold.kind==='algebraic') {
    values.add(threshold.lo);values.add(threshold.hi);
    for(const t of [addR(threshold.lo,'-1/1048576'),addR(threshold.hi,'1/1048576')])if(cmpR(t,'0')>=0&&cmpR(t,'1')<=0)values.add(t);
    const [a,b]=parseR(threshold.lo),[c,d]=parseR(threshold.hi);values.add(rational(a*d+c*b,2n*b*d));
  }
  return [...values].map(t=>({front,t}));
}
function run(cmd,args,options={}) {const r=cp.spawnSync(cmd,args,{encoding:'utf8',maxBuffer:64*1024*1024,...options});assert.equal(r.status,0,`${cmd} ${args.join(' ')}\n${r.stderr}\n${r.stdout}`);return r.stdout;}
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'q74-node-'));
try {
  let htmlFile=process.argv[2];
  if(!htmlFile) {
    const resultDir=path.join(ROOT,'results');
    assert.ok(fs.existsSync(resultDir),'results/ must exist for embedded-HTML / checker agreement');
    const resultFiles=fs.readdirSync(resultDir).filter(s=>s.endsWith('.json')).sort().map(s=>path.join(resultDir,s));
    assert.ok(resultFiles.length,'At least one result JSON is required');
    htmlFile=path.join(tmp,'explorer.html');
    run('python3',[path.join(ROOT,'render.py'),htmlFile,...resultFiles]);
  }
  const html=fs.readFileSync(htmlFile,'utf8');
  const scriptMatch=html.match(/<script id="q74-runtime">([\s\S]*?)<\/script>/);
  const dataMatch=html.match(/<script id="q74-data" type="application\/json">([\s\S]*?)<\/script>/);
  assert.ok(scriptMatch,'HTML embeds a named runtime script');assert.ok(dataMatch,'HTML embeds result JSON');
  assert.equal(scriptMatch[1],fs.readFileSync(path.join(ROOT,'viewer.js'),'utf8'),'embedded JavaScript must be byte-identical to viewer.js');
  assert.ok(!/<script\b[^>]*\bsrc\s*=/i.test(html),'HTML has no external scripts');
  assert.ok(!/(?:fetch\s*\(|XMLHttpRequest|https?:\/\/)/.test(scriptMatch[1]),'runtime has no network requests or imports');
  const data=JSON.parse(dataMatch[1]);
  assert.ok(Array.isArray(data.results)&&data.results.length,'HTML data has a results array');
  const {doc,elements}=documentHarness(data);
  const context={console,document:doc,module:{exports:{}},setTimeout:fn=>fn(),clearTimeout(){}};
  context.window=context;context.globalThis=context;
  vm.createContext(context);vm.runInContext(scriptMatch[1],context,{filename:'embedded-q74.js'});
  const embedded=context.module.exports;
  assert.equal(typeof embedded.state,'function');
  const app=context.Q74_APP || embedded.init(doc);
  let total=0, handlerTotal=0, fronts=0;
  const kinds=new Set();
  for(let ci=0;ci<data.results.length;ci++) {
    const result=data.results[ci];kinds.add(result.claim.kind);
    elements['case-select'].value=String(ci);elements['case-select'].dispatch('change');
    if(result.claim.kind==='polygons')assert.equal(elements.summary.textContent,'Claim: for every u in ['+result.claim.parameter.join(', ')+'], pairwise intersections of the three specified polygons imply a triple intersection.','polygon summary must bind the exact affine family and parameter interval');
    if(result.status!=='refuted') {assert.equal(elements['path-slider'].disabled,true);continue;}
    const samples=[];for(let fi=0;fi<result.front.length;fi++)samples.push(...samplesFor(result,fi));
    const resultPath=path.join(tmp,`result-${ci}.json`),samplePath=path.join(tmp,`samples-${ci}.json`),claimPath=path.join(tmp,`claim-${ci}.json`);
    fs.writeFileSync(resultPath,JSON.stringify(result));fs.writeFileSync(samplePath,JSON.stringify(samples));fs.writeFileSync(claimPath,JSON.stringify(result.claim));
    const checked=JSON.parse(run('python3',['-I',path.join(ROOT,'checker.py'),resultPath,'--claim',claimPath,'--states',samplePath]));
    const checkedMap=new Map(checked.states.map(s=>[s.front+'|'+s.t,s]));
    assert.equal(checked.ok,true);assert.equal(checked.states.length,samples.length);
    for(let k=0;k<samples.length;k++) {
      const sample=samples[k], expected=checked.states[k];
      assert.deepEqual(JSON.parse(JSON.stringify(embedded.state(result,sample.front,sample.t))),expected,`state mismatch case ${ci}, front ${sample.front}, t ${sample.t}`);
      if(String(elements['front-select'].value)!==String(sample.front)) {elements['front-select'].value=String(sample.front);elements['front-select'].dispatch('change');}
      elements['exact-t'].value=sample.t;elements['apply-t'].dispatch('click');
      assert.deepEqual(JSON.parse(JSON.stringify(app.getState())),expected,`bound exact-input handler mismatch case ${ci}, front ${sample.front}, t ${sample.t}`);
      assert.equal(elements['error'].textContent,'','valid exact inputs should not display errors');
      total++;handlerTotal++;
    }
    for(let fi=0;fi<result.front.length;fi++) {
      elements['front-select'].value=String(fi);elements['front-select'].dispatch('change');
      const positions=result.claim.kind==='graph'?[0,1]:Array.from({length:101},(_,i)=>i*10);
      for(const pos of positions) {
        elements['path-slider'].value=String(pos);elements['path-slider'].dispatch('input');
        const t=result.claim.kind==='graph'?String(pos):rational(pos,1000);
        assert.deepEqual(JSON.parse(JSON.stringify(app.getState())),checkedMap.get(fi+'|'+t),'real slider input handler agrees directly with the isolated Python checker');handlerTotal++;
      }
      if(result.claim.kind!=='graph') {
        const rectangle=elements.diagram.innerHTML.match(/<rect[^>]+class="plot-bg"[^>]*\/>/);assert.ok(rectangle,'coordinate plot has a domain frame');
        const attrs=Object.fromEntries([...rectangle[0].matchAll(/([\w-]+)="([^"]*)"/g)].map(a=>[a[1],a[2]]));
        const numeric=s=>{const [a,b]=parseR(s);return Number(a)/Number(b);};
        const domain=result.claim.kind==='polynomial'?result.claim.domain:[['-'+result.claim.bound,result.claim.bound],['-'+result.claim.bound,result.claim.bound]];
        const sx=Number(attrs.width)/(numeric(domain[0][1])-numeric(domain[0][0])),sy=Number(attrs.height)/(numeric(domain[1][1])-numeric(domain[1][0]));
        assert.ok(Math.abs(sx-sy)<1e-7,'equal coordinate units must have equal pixel lengths, so certified L-infinity basins draw as squares');
      }
      if(result.claim.kind==='graph') {
        elements.finish.dispatch('click');
        const segments=[...elements.diagram.innerHTML.matchAll(/<line[^>]*data-lift-edge="[^"]+"[^>]*\/>/g)].map(m=>{const attrs=Object.fromEntries([...m[0].matchAll(/([\w-]+)="([^"]*)"/g)].map(a=>[a[1],a[2]]));return {vertices:attrs['data-lift-edge'].split(',').map(Number),a:[Number(attrs.x1),Number(attrs.y1)],b:[Number(attrs.x2),Number(attrs.y2)]};});
        assert.equal(segments.length,result.front[fi].path.end_edges.length*2,'SVG draws every exact double-cover edge');
        const orient=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
        for(let a=0;a<segments.length;a++)for(let b=a+1;b<segments.length;b++){const p=segments[a],q=segments[b];if(p.vertices.some(v=>q.vertices.includes(v)))continue;const crossing=orient(p.a,p.b,q.a)*orient(p.a,p.b,q.b)<0&&orient(q.a,q.b,p.a)*orient(q.a,q.b,p.b)<0;assert.equal(crossing,false,'nonincident double-cover strokes must not cross');}
      }
      fronts++;
    }
    elements['exact-t'].value='NaN';elements['apply-t'].dispatch('click');assert.ok(elements['error'].textContent.length,'malformed exact input displays a readable error');
  }
  // JSON script escaping is essential even though title/id have no algorithmic role.
  const hostile=JSON.parse(JSON.stringify(data.results[0]));hostile.claim.title='</script><script>globalThis.Q74_INJECTED=true</script><b>&\u2028 __RUNTIME__ __DATA__ __STYLE__';
  const hostilePath=path.join(tmp,'hostile.json');fs.writeFileSync(hostilePath,JSON.stringify(hostile));
  // Claim binding changes when title changes. Recompute the documented canonical digest.
  run('python3',['-c','import json,hashlib,sys;p=sys.argv[1];x=json.load(open(p));x["claim_sha256"]=hashlib.sha256(json.dumps(x["claim"],sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest();json.dump(x,open(p,"w"))',hostilePath]);
  const hostileHTML=path.join(tmp,'hostile.html');run('python3',[path.join(ROOT,'render.py'),hostileHTML,hostilePath]);
  const h=fs.readFileSync(hostileHTML,'utf8');assert.ok(!h.includes('</script><script>globalThis.Q74_INJECTED'),'title cannot break the JSON script element');
  const hd=h.match(/<script id="q74-data" type="application\/json">([\s\S]*?)<\/script>/)[1];assert.equal(JSON.parse(hd).results[0].claim.title,hostile.claim.title);
  const dh=documentHarness(JSON.parse(hd));const hx={console,document:dh.doc,module:{exports:{}},setTimeout:fn=>fn()};hx.window=hx;hx.globalThis=hx;vm.createContext(hx);vm.runInContext(scriptMatch[1],hx);assert.equal(hx.Q74_INJECTED,undefined);assert.equal(dh.elements.title.textContent,hostile.claim.title,'title is written through textContent');
  // Absolute-scale stress tests use already public regression families, before freeze.
  const tiny=rational(1n,2n**120n),tinyHalfNegative=rational(-1n,2n**121n),polynomialTiny=rational(1n,2n**60n);
  const geometryClaims=[
    {schema:'q74-claim-v1',id:'tiny-polygons-regression',title:'Tiny polygon geometry',kind:'polygons',bound:tiny,parameter:['-2','2'],deceptive:'-1',search_height:1,polygons:[[['1','0','0','0']],[['0','1','0','0']],[['-1','-1','0',tinyHalfNegative]]]},
    {schema:'q74-claim-v1',id:'tiny-polynomial-regression',title:'Tiny polynomial geometry',kind:'polynomial',domain:[['-'+polynomialTiny,polynomialTiny],['-'+polynomialTiny,polynomialTiny]],deceptive:[polynomialTiny,'0'],search_height:1,terms:[{c:'-1',e:[0,0]},{c:String(2n**120n),e:[2,0]}]}
  ];
  for(let gi=0;gi<geometryClaims.length;gi++) {
    const claimPath=path.join(tmp,`geometry-claim-${gi}.json`),resultPath=path.join(tmp,`geometry-result-${gi}.json`),htmlPath=path.join(tmp,`geometry-${gi}.html`);
    fs.writeFileSync(claimPath,JSON.stringify(geometryClaims[gi]));run('python3',[path.join(ROOT,'synth.py'),claimPath,resultPath]);run('python3',[path.join(ROOT,'render.py'),htmlPath,resultPath]);
    const gh=fs.readFileSync(htmlPath,'utf8'),gd=JSON.parse(gh.match(/<script id="q74-data" type="application\/json">([\s\S]*?)<\/script>/)[1]),gdoc=documentHarness(gd),gc={document:gdoc.doc,module:{exports:{}}};gc.globalThis=gc;vm.createContext(gc);vm.runInContext(scriptMatch[1],gc);assert.ok(gc.Q74_APP,'tiny geometry initializes');gdoc.elements.finish.dispatch('click');
    assert.equal(gdoc.elements.error.textContent,'','tiny geometry has no runtime error');assert.ok(!/NaN|Infinity/.test(gdoc.elements.diagram.innerHTML),'tiny exact geometry must not produce nonfinite SVG coordinates');
    const rect=gdoc.elements.diagram.innerHTML.match(/<rect[^>]+class="plot-bg"[^>]*\/>/)[0],a=Object.fromEntries([...rect.matchAll(/([\w-]+)="([^"]*)"/g)].map(m=>[m[1],m[2]]));assert.ok(Number(a.width)>0&&Number(a.height)>0,'tiny domains retain a visible extent');
  }
  const badInput=path.join(tmp,'invalid.json'),protectedOutput=path.join(tmp,'protected.html');fs.writeFileSync(protectedOutput,'KEEP');
  for(const invalid of ['{"schema":"q74-result-v1","schema":"q74-result-v1"}','{"schema":"q74-result-v1","x":NaN}','{"schema":"q74-result-v1","x":0.5}',JSON.stringify({...data.results[0],claim_sha256:'0'.repeat(64)})]) {
    fs.writeFileSync(badInput,invalid);const failed=cp.spawnSync('python3',[path.join(ROOT,'render.py'),protectedOutput,badInput],{encoding:'utf8'});assert.notEqual(failed.status,0,'renderer rejects invalid input');assert.equal(fs.readFileSync(protectedOutput,'utf8'),'KEEP','failed render preserves existing output');assert.equal(JSON.parse(failed.stderr).ok,false,'renderer failures use readable structured errors');
  }
  console.log(JSON.stringify({ok:true,result_count:data.results.length,worlds:[...kinds].sort(),fronts,exact_checker_states:total,bound_handler_states:handlerTotal,embedded_bytes:Buffer.byteLength(scriptMatch[1]),malicious_title_escaped:true,invalid_renderer_inputs_rejected:4,tiny_geometry_regressions:geometryClaims.length}));
} finally { fs.rmSync(tmp,{recursive:true,force:true}); }
