#!/usr/bin/env node
'use strict';
/* Independent exact arithmetic audit of the same inline JavaScript used by the explorer.
   Usage: node node_agreement.js [--html PAGE.html] INPUT CERT [INPUT CERT ...]
   With no pairs, only the built-in precision and exhaustive small-order tests run.
   --browser PAGE.html also exercises the actual page in headless Chromium. */
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const cp = require('node:child_process');
const os = require('node:os');
let checks = 0;
function check(ok, message) { checks++; if (!ok) throw new Error(message); }
function stable(x) {
  if (typeof x === 'bigint') return x.toString();
  if (Array.isArray(x)) return x.map(stable);
  if (x && typeof x === 'object') return Object.fromEntries(Object.keys(x).sort().map(k => [k, stable(x[k])]));
  return x;
}
function equal(a, b, message) { check(JSON.stringify(stable(a)) === JSON.stringify(stable(b)), message); }
function exactParse(text) {
  return JSON.parse(text.replace(/"(?:\\.|[^"\\])*"|-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/g,
    token => token[0] === '"' ? token : (() => { if (!/^-?[0-9]+$/.test(token)) throw Error('Nonintegral JSON number'); return JSON.stringify(token); })()));
}
const args = process.argv.slice(2), pairs = [];
let html = path.join(__dirname, 'explorer_template.html'), browserFile = null;
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--html') html = args[++i];
  else if (args[i] === '--browser') browserFile = args[++i];
  else pairs.push(args[i]);
}
check(pairs.length % 2 === 0, 'Expected INPUT CERT pairs');
check(fs.existsSync(html), 'Explorer math core has not been implemented');
const source = fs.readFileSync(html, 'utf8');
const urls = source.match(/https?:\/\/[^\s"'<>]+/g) || [];
check(urls.every(url => url === 'http://www.w3.org/2000/svg'), 'External non-SVG URL in standalone HTML');
const embedded = source.match(/<script id="q90-data" type="application\/json">([\s\S]*?)<\/script>/);
if (embedded && embedded[1] !== '__Q90_DATA__') {
  const data = JSON.parse(embedded[1]);
  const hasNumber = x => typeof x === 'number' || (Array.isArray(x) ? x.some(hasNumber) : x && typeof x === 'object' ? Object.values(x).some(hasNumber) : false);
  check(!hasNumber(data), 'All embedded integer values must be decimal strings');
}
const coreMatch = source.match(/<script id="q90-core">([\s\S]*?)<\/script>/);
check(!!coreMatch, 'Missing inline q90-core script');
const context = vm.createContext({});
vm.runInContext(coreMatch[1], context, {timeout: 10000, filename: html + ':q90-core'});
const Q = context.Q90;
check(!!Q, 'Missing Q90 exact math API');

// An independent graph reconstruction: DFS from each source, then cover removal.
function independentOrder(p) {
  const n = p.events.length, adjacency = Array.from({length: n}, () => []);
  for (const [a, b] of p.edges) adjacency[Number(a)].push(Number(b));
  const rel = Array.from({length: n}, () => Array(n).fill(false));
  for (let a = 0; a < n; a++) {
    const stack = [...adjacency[a]];
    while (stack.length) { const b = stack.pop(); if (rel[a][b]) continue; rel[a][b] = true; stack.push(...adjacency[b]); }
  }
  const covers = [];
  for (let a = 0; a < n; a++) for (let b = 0; b < n; b++)
    if (rel[a][b] && !rel[a].some((v, k) => v && rel[k][b])) covers.push([a, b]);
  return {rel, covers};
}
function member(m, i) { return (BigInt(m) & (1n << BigInt(i))) !== 0n; }
function independentIdeals(p, rel) {
  const accepted = [], legal = [], size = 1n << BigInt(p.events.length);
  for (let m = 0n; m < size; m++) {
    let ideal = true;
    for (let b = 0; b < p.events.length; b++) if (member(m, b))
      for (let a = 0; a < p.events.length; a++) if (rel[a][b] && !member(m, a)) ideal = false;
    if (ideal) {
      accepted.push(m);
      if (p.conflict.every(([a,b]) => !(member(m, Number(a)) && member(m, Number(b))))) legal.push(m);
    }
  }
  return {accepted, legal};
}
function independentLinearizations(p, rel) {
  const full = (1n << BigInt(p.events.length)) - 1n, cache = new Map();
  function go(m) {
    if (m === full) return 1n;
    if (cache.has(m)) return cache.get(m);
    let count = 0n;
    for (let b = 0; b < p.events.length; b++) if (!member(m, b) && rel.every((row, a) => !row[b] || member(m, a))) count += go(m | (1n << BigInt(b)));
    cache.set(m, count); return count;
  }
  return go(0n);
}
function auditPoset(p, c, name) {
  const {rel, covers} = independentOrder(p), model = Q.order(p);
  equal(model.rel, rel, name + ': reconstructed order');
  equal(model.hasse, covers, name + ': covers');
  if (c) { equal(c.hasse, covers.map(x => x.map(String)), name + ': certificate covers'); }
  const {accepted, legal} = independentIdeals(p, rel), ideals = Q.ideals(p);
  equal(ideals, accepted, name + ': all ideals');
  equal(Q.configurations(p), legal, name + ': conflict-free configurations');
  if (c) { equal(accepted, c.ideal_masks, name + ': certified ideals'); equal(legal, c.configuration_masks, name + ': certified configurations'); }
  const size = 1n << BigInt(p.events.length);
  for (let m = 0n; m < size; m++) {
    const actual = Q.cut(p, m), valid = accepted.includes(m);
    equal(actual.consistent, valid, name + ': cut ' + m);
    if (!valid) {
      check(actual.witness !== null, name + ': missing backward-arrow witness');
      const [a,b] = actual.witness.map(Number);
      check(covers.some(([x,y]) => a === x && b === y) && !member(m,a) && member(m,b), name + ': invalid backward cover arrow');
    }
    const conflict = p.conflict.some(([a,b]) => member(m, Number(a)) && member(m, Number(b)));
    equal(actual.conflictFree, !conflict, name + ': conflict check');
  }
  const lc = independentLinearizations(p, rel), summary = Q.summary(p);
  equal(summary.linearizations, lc, name + ': linearization count');
  let fp = 0n;
  for (let a = 0; a < p.events.length; a++) for (let b = a + 1; b < p.events.length; b++) if (!rel[a][b] && !rel[b][a]) fp++;
  equal(summary.falsePairs, fp, name + ': false comparisons');
  equal(summary.nodes, BigInt(p.events.length), name + ': event count');
  equal(summary.arrows, BigInt(covers.length), name + ': cover count');
  equal(summary.cuts, BigInt(accepted.length), name + ': ideal count');
  if (!c) return;
  equal(lc, c.linearization_count, name + ': certified linearizations');
  equal(fp, c.false_order_pairs, name + ': certified false comparisons');
  const clocks = Q.clocks(p, c.chains);
  equal(clocks, c.clocks, name + ': vector clocks');
  for (let a = 0; a < p.events.length; a++) for (let b = 0; b < p.events.length; b++) {
    const componentOrder = clocks[a].every((v, i) => v <= clocks[b][i]);
    equal(componentOrder, a === b || rel[a][b], name + ': clock faithfulness');
  }
  for (const cut of c.cuts) {
    const actual = Q.cut(p, BigInt(cut.mask));
    equal(actual.consistent, cut.consistent, name + ': supplied cut');
  }
  const d = c.dimension;
  if (BigInt(d.upper) <= 2n && p.events.length) {
    const coords = Q.coordinates(d);
    for (let a = 0; a < p.events.length; a++) for (let b = 0; b < p.events.length; b++)
      equal(coords[a][0] <= coords[b][0] && coords[a][1] <= coords[b][1], a === b || rel[a][b], name + ': 2D coordinates');
  }
  if (d.obstruction) {
    equal(BigInt(d.obstruction.rows.length), lc, name + ': obstruction row count');
    const distinct = new Set();
    for (const row of d.obstruction.rows) {
      distinct.add(row.order.join(','));
      const tour = Q.tournament(p, row.order), rank = [];
      row.order.forEach((e, i) => { rank[Number(e)] = i; });
      for (let a = 0; a < p.events.length; a++) for (let b = 0; b < p.events.length; b++) if (a !== b)
        equal(tour[a][b], rel[a][b] || (!rel[b][a] && rank[a] > rank[b]), name + ': reverse-extension tournament');
      const [a,b,z] = row.cycle.map(Number);
      check(tour[a][b] && tour[b][z] && tour[z][a], name + ': triangle');
    }
    equal(BigInt(distinct.size), lc, name + ': all extensions listed once');
  }
}
function independentEnabled(n, m, t) { return n.places.every((_, p) => BigInt(m[p]) >= BigInt(n.pre[p][t])); }
function independentFire(n, m, t) { return n.places.map((_, p) => BigInt(m[p]) - BigInt(n.pre[p][t]) + BigInt(n.post[p][t])); }
function lex(a,b) { for (let i = 0; i < a.length; i++) { if (a[i] < b[i]) return -1; if (a[i] > b[i]) return 1; } return 0; }
function auditNet(n,c,name) {
  const start = n.initial.map(BigInt), queue = [start], seen = new Map([[start.join(','), 0]]), edges = [];
  for (let cursor = 0; cursor < queue.length; cursor++) {
    const m = queue[cursor], enabled = n.transitions.map((_, t) => independentEnabled(n,m,t));
    equal(Q.enabled(n,m), enabled, name + ': enabled at ' + m);
    for (let t = 0; t < enabled.length; t++) {
      if (!enabled[t]) { let rejected = false; try { Q.fire(n,m,t); } catch (_) { rejected = true; } check(rejected, name + ': disabled transition rejected'); continue; }
      const next = independentFire(n,m,t);
      equal(Q.fire(n,m,t), next, name + ': exact firing');
      let target = seen.get(next.join(','));
      if (target === undefined) { target = queue.length; seen.set(next.join(','), target); queue.push(next); }
      edges.push([cursor,t,target]);
    }
    check(queue.length <= 200000, 'Independent audit exceeded finite graph limit');
  }
  const sorted = [...queue].sort(lex), index = new Map(sorted.map((m,i) => [m.join(','), i]));
  equal(sorted,c.reachable,name + ': exact reachable set');
  const converted = edges.map(([a,t,b]) => [index.get(queue[a].join(',')),t,index.get(queue[b].join(','))]).sort(lex);
  equal(converted.map(x => x.map(String)),c.reach_edges,name + ': all firing edges');
  const incidence = n.pre.map((row,p) => row.map((v,t) => BigInt(n.post[p][t]) - BigInt(v)));
  equal(Q.incidence(n),incidence,name + ': incidence');
  equal(incidence,c.incidence,name + ': certified incidence');
  for (const ray of c.s_invariants) {
    for (let t = 0; t < n.transitions.length; t++) equal(ray.reduce((s,v,p) => s + BigInt(v)*incidence[p][t],0n),0n,name + ': S-ray null equation');
    const expected = ray.reduce((s,v,p) => s + BigInt(v)*start[p],0n);
    for (const m of queue) equal(Q.dot(ray,m),expected,name + ': S-ray conservation');
  }
  for (const ray of c.t_invariants) for (let p = 0; p < n.places.length; p++) equal(ray.reduce((s,v,t) => s + BigInt(v)*incidence[p][t],0n),0n,name + ': T-ray null equation');
  const siphons = [], traps = [];
  for (let mask = 1n; mask < (1n << BigInt(n.places.length)); mask++) {
    let s = true, r = true;
    for (let t = 0; t < n.transitions.length; t++) {
      const consumes = n.places.some((_,p) => member(mask,p) && BigInt(n.pre[p][t]) > 0n);
      const produces = n.places.some((_,p) => member(mask,p) && BigInt(n.post[p][t]) > 0n);
      if (produces && !consumes) s = false;
      if (consumes && !produces) r = false;
    }
    if (s) siphons.push(mask); if (r) traps.push(mask);
  }
  equal(Q.placeSets(n).siphons,siphons,name + ': siphons'); equal(Q.placeSets(n).traps,traps,name + ': traps');
  equal(siphons,c.siphons,name + ': certified siphons'); equal(traps,c.traps,name + ': certified traps');
  for (let i = 0; i < n.queries.length; i++) {
    const query = n.queries[i], cert = c.queries[i], result = Q.query(n,c,query);
    equal(result.reachable,seen.has(query.marking.join(',')),name + ': query reachability');
    equal(result.reachable,cert.reachable,name + ': query certificate');
    if (query.counts !== null) {
      const predicted = start.map((v,p) => v + query.counts.reduce((s,x,t) => s + BigInt(x)*incidence[p][t],0n));
      equal(result.predicted,predicted,name + ': query state equation');
      equal(predicted,query.marking,name + ': supplied counts');
      equal(result.firingCount,query.counts.reduce((s,x) => s + BigInt(x),0n),name + ': count sum');
    } else equal(result.predicted,null,name + ': absent counts');
  }
  for (let i = 0; i < n.traces.length; i++) {
    let m = start;
    equal(m,c.traces[i].markings[0],name + ': trace initial');
    n.traces[i].steps.forEach((t,k) => { check(independentEnabled(n,m,Number(t)),name + ': trace enabled'); m = Q.fire(n,m,Number(t)); equal(m,c.traces[i].markings[k+1],name + ': trace marking'); });
    equal(Q.enabled(n,m).every(x => !x),c.traces[i].deadlock,name + ': trace deadlock');
  }
}
// Exhaustive acyclic edge subsets on four events; reversals and relabellings are covered by fixtures.
const possible = [[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]];
for (let mask = 0; mask < 64; mask++) auditPoset({events:['a','b','c','d'],edges:possible.filter((_,i) => mask & (1 << i)),conflict:[]},null,'small-order-' + mask);
auditPoset({events:[],edges:[],conflict:[]},null,'empty');
const huge = '900719925474099312345678901234567890';
const precisionNet = {places:['p','q'],transitions:['move'],pre:[[huge],['0']],post:[['0'],[huge]],initial:[huge,'0']};
equal(Q.fire(precisionNet,precisionNet.initial,0),[0n,BigInt(huge)],'BigInt token precision');
equal(Q.dot([huge,huge],[huge,huge]),2n*BigInt(huge)**2n,'BigInt invariant precision');
equal(Q.query(precisionNet,{reachable:[precisionNet.initial]}, {marking:['0',huge],counts:['1']}).predicted,[0n,BigInt(huge)],'BigInt query precision');
for (let i = 0; i < pairs.length; i += 2) {
  const input = exactParse(fs.readFileSync(pairs[i],'utf8')), cert = exactParse(fs.readFileSync(pairs[i+1],'utf8'));
  check(input.posets.length === cert.posets.length && input.nets.length === cert.nets.length,'Input/certificate lengths');
  input.posets.forEach((p,j) => auditPoset(p,cert.posets[j],path.basename(pairs[i]) + '/' + p.id));
  input.nets.forEach((n,j) => auditNet(n,cert.nets[j],path.basename(pairs[i]) + '/' + n.id));
}
async function browserAudit(file) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(),'q90-browser-'));
  let browser;
  try {
    browser = cp.spawn(process.env.CHROMIUM || 'chromium',['--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--no-first-run','--remote-debugging-port=0','--user-data-dir=' + dir,'about:blank'],{stdio:['ignore','ignore','pipe']});
    const wsURL = await new Promise((resolve,reject) => {
      let err = ''; const timer = setTimeout(() => reject(new Error('Chromium startup timed out: ' + err.slice(-1000))),20000);
      browser.stderr.on('data', chunk => { err += chunk.toString(); const m = err.match(/DevTools listening on (ws:\/\/[^\s]+)/); if (m) { clearTimeout(timer); resolve(m[1]); } });
      browser.on('error',reject); browser.on('exit',code => { if (!err.includes('DevTools listening')) { clearTimeout(timer); reject(new Error('Chromium exit ' + code + ': ' + err)); } });
    });
    const ws = new WebSocket(wsURL); await new Promise((resolve,reject) => { ws.addEventListener('open',resolve,{once:true}); ws.addEventListener('error',reject,{once:true}); });
    let seq = 0; const pending = new Map(), errors = [];
    ws.addEventListener('message',evt => { const msg = JSON.parse(evt.data); if (msg.id) { const p = pending.get(msg.id); if (p) { pending.delete(msg.id); clearTimeout(p.timer); msg.error ? p.reject(Error(JSON.stringify(msg.error))) : p.resolve(msg.result); } } else if (msg.method === 'Runtime.exceptionThrown') errors.push(msg.params.exceptionDetails.text); });
    function send(method,params={},sessionId) { return new Promise((resolve,reject) => { const id = ++seq; const timer = setTimeout(() => { pending.delete(id); reject(Error('CDP timeout: ' + method)); },15000); pending.set(id,{resolve,reject,timer}); ws.send(JSON.stringify({id,method,params,...(sessionId ? {sessionId} : {})})); }); }
    const {targetId} = await send('Target.createTarget',{url:'about:blank'});
    const {sessionId} = await send('Target.attachToTarget',{targetId,flatten:true});
    await send('Runtime.enable',{},sessionId); await send('Page.enable',{},sessionId);
    await send('Page.navigate',{url:'file://' + path.resolve(file)},sessionId);
    async function evaluate(expression) { const r = await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true},sessionId); if (r.exceptionDetails) throw Error(JSON.stringify(r.exceptionDetails)); return r.result.value; }
    await evaluate("new Promise((resolve,reject)=>{let k=0;const t=setInterval(()=>{if(window.Q90_APP_READY){clearInterval(t);resolve(true)}else if(++k>100){clearInterval(t);reject(Error('App did not initialize'))}},25)})");
    const result = await evaluate(`(async()=>{
      const failures=[],counts={worlds:0,posets:0,nets:0,frontiers:0,views:0,firings:0,traces:0},data=JSON.parse(document.getElementById('q90-data').textContent);
      const change=(el,value)=>{el.value=value;el.dispatchEvent(new Event('change',{bubbles:true}));};
      const world=document.getElementById('world-select');
      for(let w=0;w<world.options.length;w++){
        change(world,String(w));counts.worlds++;
        const psel=document.getElementById('poset-select');
        for(let p=0;p<psel.options.length;p++){
          document.getElementById('tab-poset').click();change(psel,String(p));counts.posets++;
          for(const mode of ['lanes','dominance','lattice']){document.querySelector('[data-view="'+mode+'"]').click();if(!document.querySelector('#poset-canvas svg'))failures.push('Missing '+mode+' SVG');counts.views++;}
          document.querySelector('[data-view="lanes"]').click();
          const sliderCount=document.querySelectorAll('.lane-slider').length;
          for(let lane=0;lane<sliderCount;lane++){const slider=document.querySelectorAll('.lane-slider')[lane];slider.value=slider.max;slider.dispatchEvent(new Event('input',{bubbles:true}));if(!slider.isConnected)failures.push('Range input replaced during its input event');counts.frontiers++;}
          const cut=document.getElementById('cut-select');for(const option of cut.options){if(option.value!=='custom'){change(cut,option.value);const data=JSON.parse(document.getElementById('q90-data').textContent),expected=data[w].certificate.posets[p].cuts[Number(option.value)].consistent,actual=document.getElementById('cut-status').textContent.includes('Inconsistent cut');if(expected===actual)failures.push('Cut verdict mismatch');}}
          const config=document.getElementById('configuration-overlay');config.click();config.click();
        }
        const nsel=document.getElementById('net-select');
        for(let n=0;n<nsel.options.length;n++){
          document.getElementById('tab-net').click();change(nsel,String(n));counts.nets++;
          if(!document.querySelector('#net-canvas svg'))failures.push('Missing net SVG');
          const before=document.getElementById('marking-values').textContent;
          const enabled=document.querySelector('#transition-buttons button:not(:disabled)');
          if(enabled){enabled.click();document.getElementById('net-undo').click();if(document.getElementById('marking-values').textContent!==before)failures.push('Undo mismatch');counts.firings++;}
          const trace=document.getElementById('trace-select');for(const option of trace.options){if(option.value==='none')continue;change(trace,option.value);let k=0;while(!document.getElementById('trace-next').disabled&&k++<10000){document.getElementById('trace-next').click();}if(k>=10000)failures.push('Trace did not terminate');const cert=data[w].certificate.nets[n].traces[Number(option.value)],actual=Array.from(document.querySelectorAll('#marking-values tbody tr'),row=>row.children[2].textContent);if(JSON.stringify(actual)!==JSON.stringify(cert.markings.at(-1)))failures.push('Displayed trace marking differs from certificate');if(document.getElementById('firing-status').textContent.includes('Dead marking')!==cert.deadlock)failures.push('Displayed deadlock verdict mismatch');counts.traces++;}
          document.getElementById('net-reset').click();
          const query=document.getElementById('query-select');for(const option of query.options){if(option.value==='none')continue;change(query,option.value);const target=data[w].input.nets[n].queries[Number(option.value)],actual=Array.from(document.querySelectorAll('#marking-values tbody tr'),row=>row.children[3].textContent);if(JSON.stringify(actual)!==JSON.stringify(target.marking))failures.push('Displayed target integer mismatch');if(target.counts!==null&&!document.getElementById('query-equation').textContent.includes('('+target.counts.join(', ')+')'))failures.push('Displayed firing-count vector mismatch');}
          for(const id of ['siphon-select','trap-select']){const select=document.getElementById(id);if(select.options.length>1)change(select,select.options[1].value);}
        }
      }
      document.getElementById('theme-toggle').click();document.getElementById('theme-toggle').click();
      const ids=Array.from(document.querySelectorAll('[id]'),e=>e.id);if(new Set(ids).size!==ids.length)failures.push('Duplicate DOM ids break SVG marker references');
      const numeric=x=>typeof x==='number'||(Array.isArray(x)?x.some(numeric):x&&typeof x==='object'?Object.values(x).some(numeric):false);if(numeric(data))failures.push('Non-string integer in embedded JSON');
      return {failures,counts,title:document.title};
    })()`);
    equal(result.failures,[],'Browser control audit: '+JSON.stringify(result.failures)); equal(errors,[],'Browser runtime exceptions');
    const drag = await evaluate(`(()=>{
      const data=JSON.parse(document.getElementById('q90-data').textContent),change=(id,value)=>{const el=document.getElementById(id);el.value=String(value);el.dispatchEvent(new Event('change',{bubbles:true}));};
      for(let w=0;w<data.length;w++)for(let p=0;p<data[w].input.posets.length;p++){
        const c=data[w].certificate.posets[p];if(!c.chains.length)continue;
        change('world-select',w);document.getElementById('tab-poset').click();change('poset-select',p);document.querySelector('[data-view="lanes"]').click();
        for(let i=0;i<c.chains.length;i++){const slider=document.getElementById('lane-'+i);slider.value='0';slider.dispatchEvent(new Event('input',{bubbles:true}));}
        const svg=document.querySelector('#poset-canvas svg'),handle=document.querySelector('[data-frontier="0"]');handle.scrollIntoView({block:'center'});const r=handle.getBoundingClientRect(),xs=Number(handle.querySelector('rect').getAttribute('x'))+12,ys=JSON.parse(document.getElementById('poset-canvas').dataset.frontiers)[0],end=new DOMPoint(xs,ys.at(-1)).matrixTransform(svg.getScreenCTM());
        return {start:[r.x+r.width/2,r.y+r.height/2],end:[end.x,end.y],expected:String(c.chains[0].reduce((m,e)=>m|(1n<<BigInt(e)),0n))};
      }return null;
    })()`);
    if (drag) {
      await send('Input.dispatchMouseEvent',{type:'mouseMoved',x:drag.start[0],y:drag.start[1]},sessionId);
      await send('Input.dispatchMouseEvent',{type:'mousePressed',x:drag.start[0],y:drag.start[1],button:'left',clickCount:1},sessionId);
      await send('Input.dispatchMouseEvent',{type:'mouseMoved',x:drag.end[0],y:drag.end[1],button:'left',buttons:1},sessionId);
      await send('Input.dispatchMouseEvent',{type:'mouseReleased',x:drag.end[0],y:drag.end[1],button:'left',clickCount:1},sessionId);
      const actual = await evaluate("document.getElementById('cut-members').textContent.match(/mask ([0-9]+)/)[1]");
      equal(actual,drag.expected,'Actual pointer frontier drag updates exact membership');
    }
    await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false},sessionId);
    const viewport=await evaluate('({width:innerWidth,document:document.documentElement.scrollWidth})');
    check(viewport.document<=viewport.width,'Mobile page overflows viewport: '+JSON.stringify(viewport));
    console.log(JSON.stringify({browser:result},null,2));
    await send('Browser.close'); ws.close();
  } finally { if (browser && !browser.killed) browser.kill(); fs.rmSync(dir,{recursive:true,force:true,maxRetries:5,retryDelay:100}); }
}
(async () => {
  if (browserFile) await browserAudit(browserFile);
  console.log(JSON.stringify({status:'PASS',checks,fixture_pairs:pairs.length/2,core:path.basename(html)}));
})().catch(error => { console.error(error.stack); process.exitCode=1; });
