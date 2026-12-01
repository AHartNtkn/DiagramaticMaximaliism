#!/usr/bin/env node
'use strict';
/* Node's stdlib-only DOM adapter drives the same event handlers as the HTML.
 * It supplies tree mutation, layout rectangles, input values, and event delivery;
 * no mathematical state transition is duplicated here.
 */
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const cp = require('node:child_process');
const assert = require('node:assert/strict');
const R = require('./runtime.js');

class ElementStub {
  constructor(tagName, ownerDocument) {
    this.tagName = tagName.toUpperCase(); this.ownerDocument = ownerDocument;
    this.children = []; this.parentNode = null; this.attributes = {}; this.listeners = {};
    this.style = {}; this.value = ''; this.disabled = false; this.className = ''; this._text = '';
  }
  get firstChild() { return this.children[0] || null; }
  appendChild(child) {
    if (child.parentNode) child.parentNode.removeChild(child);
    child.parentNode = this; this.children.push(child);
    if (this.tagName === 'SELECT' && this.children.length === 1) this.value = child.value;
    return child;
  }
  removeChild(child) {
    const i = this.children.indexOf(child); if(i<0) throw new Error('Child is not attached');
    this.children.splice(i,1); child.parentNode = null; return child;
  }
  setAttribute(name,value) {
    this.attributes[name] = String(value);
    if(name==='value') this.value = String(value);
    if(name==='class') this.className = String(value);
    if(name==='id') this.id = String(value);
  }
  getAttribute(name) {return Object.prototype.hasOwnProperty.call(this.attributes,name)?this.attributes[name]:null;}
  set textContent(value) { for(const child of this.children)child.parentNode=null;this.children=[];this._text=String(value); }
  get textContent() {return this._text+this.children.map(x=>x.textContent).join('');}
  addEventListener(type,listener) {(this.listeners[type] ||= []).push(listener);}
  dispatchEvent(event) {
    event.target ||= this; event.currentTarget=this;
    event.preventDefault ||= function(){this.defaultPrevented=true;};
    event.stopPropagation ||= function(){this.stopped=true;};
    for(const listener of this.listeners[event.type]||[])listener(event);
    if(event.bubbles&&!event.stopped&&this.parentNode)this.parentNode.dispatchEvent(event);
    return !event.defaultPrevented;
  }
  getBoundingClientRect() {return {left:0,top:0,width:640,height:480,right:640,bottom:480};}
  setPointerCapture(id) {this.pointerCapture=id;}
  releasePointerCapture(id) {if(this.pointerCapture===id)this.pointerCapture=undefined;}
}

class DocumentStub {
  constructor() {
    this.body = new ElementStub('body',this);
    this.defaultView = {};
  }
  createElement(tag) {return new ElementStub(tag,this);}
  createElementNS(namespace,tag) {return this.createElement(tag);}
  getElementById(id) {
    function visit(e){if(e.id===id)return e;for(const c of e.children){const a=visit(c);if(a)return a;}return null;}
    return visit(this.body);
  }
}

function canonicalState(row) {
  return Object.fromEntries(['point','actual_signs','actual_state','retained_signs','retained_state','updated'].map(k=>[k,row[k]]));
}

function pointerReplay(ui,points) {
  if(!points.length)return [];
  // Initialization resets memory once; subsequent updates go through actual DOM
  // pointer/input listeners. Exact text-input changes to non-plotted variables
  // are also retained in the returned sampled history.
  const spec=ui.spec,axes=ui.axes;
  function quantized(p){return p.map((x,i)=>{
    if(!axes.includes(i))return R.Rational.from(x).toString();
    const lo=R.Rational.from(spec.bounds[i][0]),hi=R.Rational.from(spec.bounds[i][1]);
    return R.quantize(spec.bounds[i],R.Rational.from(x).sub(lo).div(hi.sub(lo)).toNumber());
  });}
  ui.reset(quantized(points[0]));
  const start=ui.history.length;
  points.forEach((p,i)=>{
    if(i)for(let k=0;k<p.length;k++)if(!axes.includes(k)&&R.Rational.from(p[k]).cmp(ui.point[k])!==0){
      const input=ui.doc.getElementById('q72-input-'+k);input.value=String(p[k]);input.dispatchEvent({type:'change'});
    }
    const plot=ui.pointToPlot(p);
    ui.parameterSvg.dispatchEvent({type:i?'pointermove':'pointerdown',clientX:plot[0],clientY:plot[1],pointerId:1});
  });
  ui.parameterSvg.dispatchEvent({type:'pointerup',pointerId:1});
  const rows=ui.history.slice(start);
  // The initial pointerdown repeats the initialization value, so its retained
  // state is initial but step() correctly says no subsequent change. The
  // returned independent trace starts here and therefore marks its first row.
  if(rows.length)rows[0]={...rows[0],updated:true};
  return rows;
}

function verifyPython(checker,specFile,points,expected) {
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'q72-pointer-'));
  try {
    const file=path.join(dir,'points.json');fs.writeFileSync(file,JSON.stringify(points));
    const run=cp.spawnSync('python3',['-I',checker,'--trace',specFile,file],{encoding:'utf8',maxBuffer:32*1024*1024});
    if(run.status!==0)throw new Error('Isolated Python trace failed: '+(run.stderr||run.stdout));
    assert.deepEqual(expected.map(canonicalState),JSON.parse(run.stdout),'DOM/runtime trace differs from independent Python checker');
  }finally{fs.rmSync(dir,{recursive:true,force:true});}
}

function verifyPythonSegments(checker,spec,segments) {
  if(!segments.length)return;
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'q72-segments-'));
  try{
    const raw={...spec,samples:[],traces:[],homotopies:[],corners:[],scene:{},
      paths:segments.map((s,i)=>({id:'pointer_segment_'+i,vertices:[s.a,s.b],invariants:[]}))};
    const file=path.join(dir,'segments.json');fs.writeFileSync(file,JSON.stringify(raw));
    const script="import json,runpy,sys; m=runpy.run_path(sys.argv[1]); s=json.load(open(sys.argv[2])); print(json.dumps([p['edges'][0]['joint'] for p in m['derive'](s)['paths']]))";
    const run=cp.spawnSync('python3',['-I','-c',script,checker,file],{encoding:'utf8',maxBuffer:32*1024*1024});
    if(run.status!==0)throw new Error('Isolated live-segment analysis failed: '+(run.stderr||run.stdout));
    assert.deepEqual(segments.map(s=>s.joint),JSON.parse(run.stdout),'Live pointer-segment events differ from independent Python checker');
  }finally{fs.rmSync(dir,{recursive:true,force:true});}
}

function verifyOne(specFile,certificateFile,checker) {
  const spec=R.parseJSON(fs.readFileSync(specFile,'utf8'));
  const certificate=certificateFile?R.parseJSON(fs.readFileSync(certificateFile,'utf8')):null;
  if(certificate){const checked=cp.spawnSync('python3',['-I',checker,specFile,certificateFile],{encoding:'utf8',maxBuffer:32*1024*1024});
    if(checked.status!==0)throw new Error('Isolated certificate verification failed: '+(checked.stderr||checked.stdout));}
  let edgeEventsChecked=0;
  if(certificate)for(const p of [...certificate.paths,...certificate.homotopies.flatMap(h=>h.candidates)])for(const edge of p.edges){
    assert.deepEqual(R.segmentEvents(spec,edge.a,edge.b),edge.joint,'Exact JS segment events differ from checked certificate');
    for(const w of edge.walls)assert.deepEqual(R.analyzePolynomial(w.polynomial),w.analysis,'Exact JS wall root analysis differs from checked certificate');
    for(const inv of edge.invariants)assert.deepEqual(R.analyzePolynomial(inv.polynomial),inv.analysis,'Exact JS invariant analysis differs from checked certificate');
    edgeEventsChecked++;
  }
  const ui=R.mount([spec],certificate?[certificate]:[],new DocumentStub());
  const exact=[],pointer=[];
  for(const trace of spec.traces||[]) {
    const rows=R.replay(spec,trace.points);
    verifyPython(checker,specFile,trace.points,rows);
    if(certificate){const certTrace=(certificate.traces||[]).find(t=>t.id===trace.id);assert.ok(certTrace,'Certificate trace missing: '+trace.id);assert.deepEqual(rows.map(canonicalState),certTrace.states);}
    exact.push({id:trace.id,points:trace.points.length,states:rows.map(canonicalState)});
    const domRows=pointerReplay(ui,trace.points);
    verifyPython(checker,specFile,domRows.map(r=>r.point),domRows);
    verifyPythonSegments(checker,spec,ui.segments);
    pointer.push({id:trace.id,samples:domRows.length,states:domRows.map(canonicalState),segments:ui.segments,branch_words:ui.branchWords,branch_problems:ui.branchProblems});
  }
  // Worlds without named traces still exercise live handlers on supplied samples.
  if(!(spec.traces||[]).length) {
    const points=(spec.samples||[]).map(s=>s.point);
    if(points.length){const rows=pointerReplay(ui,points);verifyPython(checker,specFile,rows.map(r=>r.point),rows);verifyPythonSegments(checker,spec,ui.segments);pointer.push({id:'sample_pointer_replay',samples:rows.length,states:rows.map(canonicalState),segments:ui.segments,branch_words:ui.branchWords,branch_problems:ui.branchProblems});}
  }
  // Every permitted play button path is probed by the same slider listener used
  // in the browser. Its whole-edge legality was independently checked above.
  const playback=[];
  for(let i=0;i<ui.motions.length;i++) {
    const select=ui.doc.getElementById('q72-motion');select.value=String(i);select.dispatchEvent({type:'change'});
    const slider=ui.doc.getElementById('q72-progress');
    for(const k of [0,1024,2048,3072,4096]){slider.value=String(k);slider.dispatchEvent({type:'input'});}
    const rows=ui.history;verifyPython(checker,specFile,rows.map(r=>r.point),rows);
    const allOrderedActions=(ui.motions[i].edge_certificates||[]).flatMap(e=>e.joint.events.filter(x=>x.action_status==='ordered').flatMap(x=>x.actions));
    for(const c of spec.corners||[])if(!Object.prototype.hasOwnProperty.call(ui.branchProblems,c.id))assert.deepEqual(ui.branchWords[c.id],allOrderedActions,'A displayed register silently skipped certified playback actions');
    if(ui.motions[i].type==='corner_path')for(const c of certificate.corners||[]){const b=c.path_binding;if(!b||!b.holds)continue;const expected=b.lhs_path===ui.motions[i].id?b.lhs_actions:b.rhs_path===ui.motions[i].id?b.rhs_actions:null;
      if(expected){assert.deepEqual(ui.branchWords[c.id],expected,'Playback event word differs from checked path binding');const raw=spec.corners.find(x=>x.id===c.id),action=R.cornerActions(raw).action(expected),wanted=b.lhs_path===ui.motions[i].id?c.lhs:c.rhs;assert.deepEqual(action,wanted,'Playback branch action differs from checker');}}
    playback.push({id:ui.motions[i].id,samples:rows.length,endpoint:ui.point,branch_words:ui.branchWords,branch_problems:ui.branchProblems});
  }
  return {id:spec.id,exact_trace_count:exact.length,pointer_trace_count:pointer.length,
    exact_samples:exact.reduce((s,t)=>s+t.points,0),pointer_samples:pointer.reduce((s,t)=>s+t.samples,0),
    quantization:{steps_per_bound_interval:R.GRID,exact_predicates:'BigInt rationals'},
    edge_events_checked:edgeEventsChecked,live_segments_checked:pointer.reduce((n,t)=>n+t.segments.length,0),exact_traces:exact,pointer_traces:pointer,playback,passed:true};
}

function cli(argv) {
  const options={};for(let i=0;i<argv.length;i++){const a=argv[i];if(a==='--help'){console.log('node replay.js [--spec spec.json --certificate cert.json] [--checker checker.py] [--report report.json]\nWithout --spec, verify every worlds/*.json against certificates/<stem>.json.');return;}if(!['--spec','--certificate','--checker','--report','--worlds','--certificates'].includes(a)||!argv[i+1])throw new Error('Unknown or incomplete option: '+a);options[a.slice(2)]=argv[++i];}
  const base=__dirname,checker=path.resolve(options.checker||path.join(base,'checker.py'));
  let results;
  if(options.spec)results=[verifyOne(path.resolve(options.spec),options.certificate?path.resolve(options.certificate):null,checker)];
  else{const worlds=path.resolve(options.worlds||path.join(base,'worlds')),certs=path.resolve(options.certificates||path.join(base,'certificates'));results=fs.readdirSync(worlds).filter(f=>f.endsWith('.json')).sort().map(f=>verifyOne(path.join(worlds,f),path.join(certs,f),checker));}
  const report={schema:'q72-pointer-replay-1',worlds:results,passed:results.every(x=>x.passed)};
  if(options.report)fs.writeFileSync(options.report,JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({passed:report.passed,worlds:results.map(r=>({id:r.id,exact_samples:r.exact_samples,pointer_samples:r.pointer_samples,edge_events_checked:r.edge_events_checked,live_segments_checked:r.live_segments_checked,playbacks:r.playback.length}))},null,2));
}

module.exports={DocumentStub,ElementStub,pointerReplay,canonicalState,verifyOne};
if(require.main===module){try{cli(process.argv.slice(2));}catch(e){console.error(e.stack||e.message);process.exitCode=1;}}
