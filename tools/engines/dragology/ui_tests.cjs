#!/usr/bin/env node
'use strict';
// Native Chromium PointerEvents dispatched by Playwright mouse input.
// Every finite event decision is replayed through python3 -I checker.py.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process');
const {pathToFileURL}=require('node:url');
const base=__dirname,domMode=process.argv.includes('--dom');
const html=path.resolve((domMode?(process.argv[3]&&!process.argv[3].startsWith('--')?process.argv[3]:null):process.argv[2])||path.join(base,'demo.html'));
const shot=process.argv[3]?path.resolve(process.argv[3]):null;
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'q69-browser-'));
let browser,decisionCalls=0,renderChecks=0,drags=0,continuousDecisions=0;
async function main(){
  if(domMode)return runDom();
  const {chromium}=require(require.resolve('playwright',{paths:[__dirname,process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules']}));
  assert(fs.existsSync(html),'compiled offline HTML must exist');
  const executablePath=process.env.Q69_CHROMIUM||(fs.existsSync('/usr/bin/chromium')?'/usr/bin/chromium':undefined);
  browser=await chromium.launch({headless:true,executablePath,args:['--no-sandbox','--disable-dev-shm-usage']});
  const page=await browser.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1});
  const errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url()))external.push(r.url());});
  await page.goto(pathToFileURL(html).href);await page.waitForFunction(()=>!!window.Q69App);
  const systems=await page.evaluate(()=>Q69App.entries.map(e=>e.system||e));
  assert(systems.length>0);
  const files=new Map();for(const d of systems){const f=path.join(temp,'system-'+files.size+'.json');fs.writeFileSync(f,JSON.stringify(d));files.set(d.id,f);}
  async function checkDecision(){
    const state=await page.evaluate(()=>{const c=Q69App.controller;return {id:c.system.id,layout:c.layoutId,source:c.gesture?.source,handle:c.gesture?.handle,decision:c.lastDecision,state:c.state,primary:document.querySelector('#stage').dataset.state,secondary:document.querySelector('#secondary').dataset.state,thumbs:[...document.querySelectorAll('#thumbnails svg')].map(s=>s.dataset.state),views:[...document.querySelectorAll('#views [data-state]')].map(s=>s.dataset.state)};});
    assert(state.source,'native pointerdown froze a source');assert(state.decision);
    const result=cp.spawnSync('python3',['-I',path.join(base,'checker.py'),'--pointer',files.get(state.id),state.layout,state.source,state.handle,...state.decision.pointer],{encoding:'utf8'});
    assert.equal(result.status,0,result.stderr+result.stdout);const truth=JSON.parse(result.stdout);
    assert.deepEqual(state.decision.nearest,truth.nearest);assert.equal(state.decision.winner,truth.winner);assert.equal(state.decision.distance2,truth.distance2);assert.equal(state.state,truth.winner);
    for(const s of [state.primary,state.secondary,...state.thumbs,...state.views])assert.equal(s,state.state,'native move synchronizes every visible pane');
    decisionCalls++;
  }
  async function screenPoint(point,flip=false){return await page.evaluate(({p,flip})=>{const sv=document.getElementById('stage'),a=new DOMPoint(new Q69.Fraction(p[0]).toNumber(),new Q69.Fraction(p[1]).toNumber()*(flip?-1:1));const b=a.matrixTransform(sv.getScreenCTM());return {x:b.x,y:b.y};},{p:point,flip});}
  for(let index=0;index<systems.length;index++){
    const d=systems[index];await page.selectOption('#system',String(index));
    const choices=d.kind==='finite'?d.layouts:d.candidates;
    for(const choice of choices){
      await page.selectOption('#layout',choice.id);
      assert(await page.locator('#stage [data-handle]').count()>0,'each declared rendering exposes its draggable record');
      if(d.kind==='finite'){
        const states=await page.evaluate(()=>[...document.querySelectorAll('#thumbnails svg')].map(n=>n.dataset.state));
        assert.equal(states.length,d.layouts.length);assert(states.every(s=>s===d.initial));
      }
      renderChecks++;
    }
    if(d.kind!=='finite')continue;
    const candidate=choices.map(l=>({l,groups:d.handles.map(h=>({h,targets:[...new Set(d.transitions.filter(t=>t.source===d.initial&&t.handle===h).map(t=>t.target))]}))})).flatMap(({l,groups})=>groups.map(v=>({l,...v}))).find(v=>v.targets.length>=2&&new Set(v.targets.map(s=>[v.l.renders[s][v.h].x,v.l.renders[s][v.h].y].join(','))).size>=2);
    if(!candidate)continue;
    await page.selectOption('#layout',candidate.l.id);await page.locator('#stage').scrollIntoViewIfNeeded();
    const sourceRecord=candidate.l.renders[d.initial][candidate.h];
    const p=await screenPoint([String(sourceRecord.x),String(sourceRecord.y)]);await page.mouse.move(p.x,p.y);await page.mouse.down();
    const actual=await page.evaluate(()=>{const g=Q69App.controller.gesture;return g?{source:g.source,handle:g.handle,targets:g.targets.map(t=>({id:t.id,point:t.anchor.map(a=>a.toString())}))}:null;});
    assert(actual,'a native press on a rendered handle starts a gesture');await checkDecision();
    for(const target of actual.targets){const q=await screenPoint(target.point);await page.mouse.move(q.x,q.y);await checkDecision();}
    const source=choices.find(l=>l.id===candidate.l.id).renders[actual.source][actual.handle];const q=await screenPoint([String(source.x),String(source.y)]);await page.mouse.move(q.x,q.y);await checkDecision();
    const expected=await page.evaluate(()=>Q69App.controller.state);await page.mouse.up();
    assert.equal(await page.evaluate(()=>Q69App.controller.committed),expected,'native pointerup commits the exact last preview');
    assert.equal(await page.evaluate(()=>Q69App.controller.gesture),null);drags++;
  }
  // A second native drag after CSS zoom, viewport resize and page scrolling
  // exercises the actual inverse SVG screen transform, not a guessed scale.
  const finiteIndex=systems.findIndex(d=>d.kind==='finite'&&d.layouts.length>2);
  if(finiteIndex>=0){
    await page.setViewportSize({width:1050,height:800});await page.selectOption('#system',String(finiteIndex));await page.evaluate(()=>{document.body.style.zoom='0.85';window.scrollTo(0,80);});
    const start=await page.evaluate(()=>{const c=Q69App.controller,h=c.system.handles.find(h=>c.system.transitions.some(t=>t.source===c.committed&&t.handle===h)),r=c.system.layouts.find(l=>l.id===c.layoutId).renders[c.committed][h];return [String(r.x),String(r.y)];});
    const p=await screenPoint(start);await page.mouse.move(p.x,p.y);await page.mouse.down();await checkDecision();
    const target=await page.evaluate(()=>Q69App.controller.gesture.targets.at(-1).anchor.map(a=>a.toString()));const q=await screenPoint(target);await page.mouse.move(q.x,q.y);await checkDecision();await page.keyboard.press('Escape');
    assert.equal(await page.evaluate(()=>Q69App.controller.gesture),null);await page.mouse.up();drags++;
    await page.evaluate(()=>document.body.style.zoom='');
  }
  const circle=systems.flatMap((d,i)=>d.kind==='continuous'?d.candidates.map(c=>({d,i,c})):[]).find(o=>o.c.geometry.type==='circle'&&o.c.geometry.cover>1);
  if(circle){
    await page.setViewportSize({width:1440,height:1000});await page.selectOption('#system',String(circle.i));await page.selectOption('#layout',circle.c.id);await page.locator('#stage').scrollIntoViewIfNeeded();
    const points=await page.evaluate(()=>{const g=Q69App.controller.geometry(),F=Q69.Fraction,x=new F(g.center[0]),y=new F(g.center[1]),r=new F(g.radius);return [[x.add(r),y],[x,y.add(r)],[x.sub(r),y],[x,y.sub(r)],[x.add(r),y]].map(p=>p.map(v=>v.toString()));});
    const p=await screenPoint(points[0],true);await page.mouse.move(p.x,p.y);await page.mouse.down();const firstLift=await page.evaluate(()=>Q69App.controller.current);for(const u of points.slice(1)){const q=await screenPoint(u,true);await page.mouse.move(q.x,q.y);}await page.mouse.up();
    const lift=await page.evaluate(()=>Q69App.controller.current);assert(Math.abs(lift.phase-firstLift.phase-2*Math.PI)<1e-8);assert.equal(BigInt(lift.turns)-BigInt(firstLift.turns),1n);assert.equal(lift.sheet,(firstLift.sheet+1)%circle.c.geometry.cover);drags++;
    await page.uncheck('#memory');await page.evaluate(()=>{const c=Q69App.controller,g=c.geometry();c.query([new Q69.Fraction(g.center[0]).add(g.radius).toString(),String(g.center[1])]);});assert.equal(await page.evaluate(()=>Q69App.controller.current.sheet),0);
  }
  const displayIndex=systems.findIndex(d=>d.kind==='finite'&&d.layouts.length>=5);
  await page.setViewportSize({width:1440,height:1000});await page.selectOption('#system',String(displayIndex>=0?displayIndex:0));
  const preferred=await page.locator('#layout option').evaluateAll(ns=>ns.find(n=>n.value==='wiring')?.value||ns[0].value);await page.selectOption('#layout',preferred);await page.evaluate(()=>window.scrollTo(0,0));
  if(shot){fs.mkdirSync(path.dirname(shot),{recursive:true});await page.screenshot({path:shot,fullPage:true});}
  await page.setViewportSize({width:390,height:844});
  const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth+1);assert.equal(overflow,false,'mobile workspace has no horizontal page overflow');
  assert.deepEqual(errors,[],'no browser exceptions');assert.deepEqual(external,[],'offline HTML makes no external requests');
  process.stdout.write(JSON.stringify({ok:true,scope:'native Chromium PointerEvents via Playwright mouse; exact checker replay; all renderings; scaled/scrolled SVG transform; mobile layout; circle lift',systems:systems.length,renderings:renderChecks,native_drags:drags,independent_decisions:decisionCalls,external_requests:external.length,screenshot:shot})+'\n');
}

// This intentionally small DOM double supplies only platform methods used by
// the production renderer. It is not a browser, HTML/CSS engine, or substitute
// for the optional native test above. Its purpose is to execute the compiled
// script, route real registered handler functions, and inspect emitted SVG.
function runDom(){
  const vm=require('node:vm'),source=fs.readFileSync(html,'utf8');
  const normalize=x=>JSON.parse(JSON.stringify(x));
  const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
  const attrName=s=>'data-'+s.replace(/[A-Z]/g,x=>'-'+x.toLowerCase());
  class Element {
    constructor(tag){this.tagName=tag;this.attributes={};this.children=[];this.parentElement=null;this.listeners={};this._text='';this.value='';this.checked=false;this.hidden=false;this.captureIds=new Set();this.dataset=new Proxy({},{get:(_,k)=>this.attributes[attrName(k)],set:(_,k,v)=>{this.attributes[attrName(k)]=String(v);return true;}});this.classList={add:n=>{this.attributes.class=((this.attributes.class||'')+' '+n).trim();}};}
    setAttribute(k,v){this.attributes[k]=String(v);}
    getAttribute(k){return this.attributes[k]??null;}
    set textContent(s){this._text=String(s);this.children=[];}
    get textContent(){return this._text+this.children.map(c=>c.textContent).join('');}
    append(...nodes){for(const n of nodes){if(n.tagName==='#fragment'){this.append(...n.children);continue;}n.parentElement=this;this.children.push(n);}if(this.tagName==='select'&&!this.children.some(o=>o.value===this.value))this.value=this.children[0]?.value||'';}
    replaceChildren(...nodes){for(const n of this.children)n.parentElement=null;this.children=[];this._text='';this.append(...nodes);}
    addEventListener(type,fn){(this.listeners[type]??=[]).push(fn);}
    dispatchEvent(e){e.target??=this;e.currentTarget=this;e.preventDefault??=()=>{};for(const fn of this.listeners[e.type]||[])fn(e);if(typeof this['on'+e.type]==='function')this['on'+e.type](e);if(e.bubbles!==false&&this.parentElement)this.parentElement.dispatchEvent(e);return true;}
    closest(selector){if(selector==='[data-handle]'&&Object.hasOwn(this.attributes,'data-handle'))return this;return this.parentElement?.closest(selector)||null;}
    setPointerCapture(id){this.captureIds.add(id);}
    releasePointerCapture(id){this.captureIds.delete(id);}
    hasPointerCapture(id){return this.captureIds.has(id);}
    createSVGPoint(){return {x:0,y:0,matrixTransform(m){return {x:m.a*this.x+m.c*this.y+m.e,y:m.b*this.x+m.d*this.y+m.f};}};}
    getScreenCTM(){const m={a:2.5,b:0,c:0,d:1.75,e:37,f:-83};return {...m,inverse:()=>({a:1/m.a,b:0,c:0,d:1/m.d,e:-m.e/m.a,f:-m.f/m.d})};}
    serialize(){const attrs=Object.entries(this.attributes).map(([k,v])=>' '+k+'="'+esc(v)+'"').join('');return '<'+this.tagName+attrs+'>'+esc(this._text)+this.children.map(c=>c.serialize()).join('')+'</'+this.tagName+'>';}
  }
  const elements=new Map(),document={listeners:{},getElementById:id=>elements.get(id),createElement:tag=>new Element(tag),createElementNS:(_,tag)=>new Element(tag),createDocumentFragment:()=>new Element('#fragment'),addEventListener(type,fn){(this.listeners[type]??=[]).push(fn);}};
  for(const match of source.matchAll(/<([a-zA-Z][\w-]*)\b([^>]*\bid="([^"]+)"[^>]*)>/g)){const e=new Element(match[1]);e.setAttribute('id',match[3]);e.checked=/\bchecked\b/.test(match[2]);e.hidden=/\bhidden\b/.test(match[2]);elements.set(match[3],e);}
  const context={document,window:{},console};vm.createContext(context);
  for(const script of source.matchAll(/<script>([\s\S]*?)<\/script>/g))vm.runInContext(script[1],context,{filename:'compiled-demo-script'});
  const app=context.window.Q69App,Q=context.Q69;assert(app,'compiled boot script mounted the real application');
  const systems=normalize(app.entries.map(e=>e.system||e));
  const stage=elements.get('stage'),files=new Map();for(const d of systems){const file=path.join(temp,'dom-'+files.size+'.json');fs.writeFileSync(file,JSON.stringify(d));files.set(d.id,file);}
  const walk=node=>[node,...node.children.flatMap(walk)];
  function choose(id,value){const el=elements.get(id);el.value=value;el.dispatchEvent({type:'change',bubbles:false});}
  function checkSvg(){for(const n of walk(stage))for(const value of Object.values(n.attributes))assert(!/(?:^|[ ,])(?:NaN|Infinity|-Infinity)(?:$|[ ,])/.test(value),'emitted SVG attributes are finite');}
  function checkSync(){const c=app.controller;assert.equal(stage.dataset.state,c.state);assert.equal(elements.get('secondary').dataset.state,c.state);for(const el of walk(elements.get('thumbnails')).filter(n=>n.tagName==='svg'))assert.equal(el.dataset.state,c.state);for(const el of walk(elements.get('views')).filter(n=>n.dataset.state!==undefined))assert.equal(el.dataset.state,c.state);checkSvg();}
  function send(type,point,handle){const c=app.controller,g=c.gesture,frame=g?{source:g.source,handle:g.handle,layout:g.layoutId}:null;let target=stage;
    if(type==='pointerdown'){target=walk(stage).find(n=>n.getAttribute('data-handle')===handle);assert(target,'real SVG renderer emits the handle used by pointer routing');}
    const x=new Q.Fraction(point[0]).toNumber(),y=new Q.Fraction(point[1]).toNumber();target.dispatchEvent({type,clientX:2.5*x+37,clientY:1.75*y-83,pointerId:41,button:0,bubbles:true});
    const frozen=frame||{source:c.gesture.source,handle:c.gesture.handle,layout:c.gesture.layoutId};
    const result=cp.spawnSync('python3',['-I',path.join(base,'checker.py'),'--pointer',files.get(c.system.id),frozen.layout,frozen.source,frozen.handle,...c.lastDecision.pointer],{encoding:'utf8'});assert.equal(result.status,0,result.stderr+result.stdout);const oracle=JSON.parse(result.stdout);assert.deepEqual(normalize(c.lastDecision.nearest),oracle.nearest);assert.equal(c.lastDecision.distance2,oracle.distance2);assert.equal(c.state,oracle.winner);checkSync();decisionCalls++;
  }
  function sendContinuous(type,point){const c=app.controller,target=type==='pointerdown'?walk(stage).find(n=>n.getAttribute('data-handle')==='continuous'):stage;const x=new Q.Fraction(point[0]).toNumber(),y=new Q.Fraction(point[1]).toNumber();target.dispatchEvent({type,clientX:2.5*x+37,clientY:-1.75*y-83,pointerId:42,button:0,bubbles:true});const result=cp.spawnSync('python3',['-I',path.join(base,'checker.py'),'--project',files.get(c.system.id),c.layoutId,...c.current.exact.pointer],{encoding:'utf8'});assert.equal(result.status,0,result.stderr+result.stdout);const oracle=JSON.parse(result.stdout);assert.equal(c.current.exact.multiplicity,oracle.multiplicity);assert.equal(c.current.exact.parameter_fibre,oracle.parameter_fibre);checkSvg();continuousDecisions++;}
  const svgIndex=process.argv.indexOf('--svg-dir'),svgDir=svgIndex>=0?path.resolve(process.argv[svgIndex+1]):null;if(svgDir)fs.mkdirSync(svgDir,{recursive:true});let serialized=0,liftClicks=0,queryClicks=0;
  for(let i=0;i<systems.length;i++){
    const d=systems[i];choose('system',String(i));const choices=d.kind==='finite'?d.layouts:d.candidates;
    for(const choice of choices){choose('layout',choice.id);assert(walk(stage).some(n=>n.getAttribute('data-handle')),'all declared renderings emit a draggable handle');checkSvg();if(d.kind==='finite')checkSync();renderChecks++;}
    if(d.kind==='finite'){
      const choice=choices[0];choose('layout',choice.id);const handle=d.handles.find(h=>d.transitions.some(t=>t.source===d.initial&&t.handle===h));
      if(handle){const r=choice.renders[d.initial][handle];send('pointerdown',[String(r.x),String(r.y)],handle);assert(stage.hasPointerCapture(41));const frozen=normalize(app.controller.gesture.targets.map(t=>({id:t.id,point:t.anchor.map(a=>a.toString())})));for(const t of frozen)send('pointermove',t.point);send('pointermove',[String(r.x),String(r.y)]);send('pointerup',[String(r.x),String(r.y)]);assert(!stage.hasPointerCapture(41));assert.equal(app.controller.gesture,null);drags++;}
      for(const button of elements.get('lift-queries').children){const before=app.controller.committed;button.dispatchEvent({type:'click',bubbles:false});const result=elements.get('lift-result').textContent;assert(/\d+ lifts?:/.test(result));if(result.includes('State preserved.'))assert.equal(app.controller.committed,before);checkSync();liftClicks++;}
      elements.get('reset').dispatchEvent({type:'click',bubbles:false});assert.equal(app.controller.committed,d.initial);
      const withLines=choices.find(l=>Object.values(l.renders[d.initial]).some(r=>r.kind==='line'));if(withLines)choose('layout',withLines.id);
    }else{
      for(const button of elements.get('queries').children){button.dispatchEvent({type:'click',bubbles:false});checkSvg();queryClicks++;}
      elements.get('reset').dispatchEvent({type:'click',bubbles:false});
      const start=app.controller.current.point.map(n=>Q.Fraction.decimal(n).toString());sendContinuous('pointerdown',start);assert(stage.hasPointerCapture(42));
      for(const query of d.queries||[]){const p=Array.isArray(query)?query:query.point;if(p)sendContinuous('pointermove',p.map(String));}
      sendContinuous('pointerup',start);assert(!stage.hasPointerCapture(42));assert.equal(app.controller.gesture,null);drags++;
      elements.get('reset').dispatchEvent({type:'click',bubbles:false});
    }
    if(svgDir){stage.setAttribute('xmlns','http://www.w3.org/2000/svg');stage.setAttribute('width','1200');stage.setAttribute('height','700');stage.setAttribute('style','font-family:DejaVu Sans,sans-serif;background:#101827');fs.writeFileSync(path.join(svgDir,String(i+1).padStart(2,'0')+'-'+d.id.replace(/[^A-Za-z0-9_-]/g,'_')+'.svg'),stage.serialize());serialized++;}
  }
  assert(!/<script[^>]+src=|<link[^>]+href=/i.test(source));
  process.stdout.write(JSON.stringify({ok:true,scope:'compiled-page runtime through minimal DOM test double; synthetic SVG CTM; no browser paint',systems:systems.length,renderings:renderChecks,routed_gestures:drags,independent_decisions:decisionCalls,continuous_event_decisions:continuousDecisions,lift_query_clicks:liftClicks,continuous_query_clicks:queryClicks,serialized_svg:serialized})+'\n');
}
main().catch(e=>{console.error(e);process.exitCode=1;}).finally(async()=>{if(browser)await browser.close();fs.rmSync(temp,{recursive:true,force:true});});
