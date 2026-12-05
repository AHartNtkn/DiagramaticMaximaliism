#!/usr/bin/env node
"use strict";
// Execute the actual HTML script against an explicit DOM test double. This
// tests handlers and exact semantics; it does not test browser layout or input.
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");

class Element {
  constructor(id) { this.id=id; this.value=""; this.innerHTML=""; this.textContent=""; this.className=""; this.disabled=false; this.listeners=new Map(); this.captured=new Set(); }
  addEventListener(type, fn) { if(!this.listeners.has(type))this.listeners.set(type,[]); this.listeners.get(type).push(fn); }
  fire(type, extra={}) { const e={button:0,pointerId:1,clientX:0,clientY:0,key:"",preventDefault(){},...extra}; for(const fn of this.listeners.get(type)||[])fn(e); }
  getBoundingClientRect() { return {left:0,top:0,x:0,y:0,width:640,height:480}; }
  setPointerCapture(id) { this.captured.add(id); }
  releasePointerCapture(id) { this.captured.delete(id); }
  hasPointerCapture(id) { return this.captured.has(id); }
  focus() {}
  click() { this.fire("click"); }
}

const htmlPath=path.join(__dirname,"transfer.html"),html=fs.readFileSync(htmlPath,"utf8");
const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
assert.equal(scripts.length,1);
const elements=new Map();
for(const match of html.matchAll(/\bid="([^"]+)"/g))elements.set(match[1],new Element(match[1]));
const get=id=>{assert(elements.has(id),"Unknown element "+id);return elements.get(id);};
get("mode").value="full";get("target").value="2/5";
const context={window:{},document:{getElementById:get,createElement:tag=>new Element(tag)},Blob,URL,setTimeout,console};
vm.createContext(context);vm.runInContext(scripts[0][1],context,{filename:htmlPath});
const api=context.window.TransferAPI;
const copy=x=>JSON.parse(JSON.stringify(x));
const initial=[["1","0"],["0","2"]];
const outcomes={};
const state=()=>copy(api.state());
const click=(x,y)=>{get("figure").fire("pointerdown",{clientX:x,clientY:y});get("figure").fire("pointerup",{clientX:x,clientY:y});};

assert.deepEqual(state().matrix,initial);
const allStates=api.samples().map(s=>({sample:copy(s),matrix:api.decode(s)}));
assert.equal(allStates.length,480);
fs.writeFileSync(path.join(__dirname,"transfer-device-states.json"),JSON.stringify(copy(allStates),null,2)+"\n");

get("figure").fire("pointerdown",{clientX:150,clientY:240});
get("figure").fire("pointermove",{clientX:218,clientY:104});
assert.deepEqual(state().matrix,initial);
assert.match(get("stateLabel").textContent,/Preview/);
get("figure").fire("pointerup",{clientX:218,clientY:104});
const left=state();assert.equal(left.matrix[0][1],"2/5");assert.equal(left.sample.s,-1);
outcomes.leftTargetFromPointerHandler=left.matrix;
click(422,104);
const right=state();assert.equal(right.matrix[0][1],"2/5");assert.equal(right.sample.s,1);
assert.notDeepEqual(left.matrix,right.matrix);
assert.equal(right.lastCommitPath.rule,"two linear t paths through top seam");
outcomes.rightTargetFromPointerHandler=right.matrix;
fs.writeFileSync(path.join(__dirname,"transfer-example-state.json"),JSON.stringify(right,null,2)+"\n");

click(430,360);outcomes.secondStart=state().matrix;
click(180,330);outcomes.secondAction=state().matrix;
assert.notDeepEqual(outcomes.secondStart,outcomes.secondAction);

get("mode").value="left";get("mode").fire("change");
assert.deepEqual(state().matrix,initial);assert.equal(api.samples().length,241);
click(422,104);assert.deepEqual(state().matrix,initial);assert.match(get("eventStatus").textContent,/Refused/);
click(218,104);assert.deepEqual(state().matrix,left.matrix);
outcomes.restrictedRightBranchRejected=true;

const beforeRequest=state().matrix;
get("target").value="3/5";get("applyTarget").click();
assert.match(get("taskStatus").textContent,/Impossible in the native family/);assert.deepEqual(state().matrix,beforeRequest);
get("target").value="1/4";get("applyTarget").click();
assert.match(get("taskStatus").textContent,/no exact snap point/);assert.deepEqual(state().matrix,beforeRequest);
get("target").value="1/0";get("applyTarget").click();
assert.match(get("taskStatus").textContent,/Zero denominator/);assert.deepEqual(state().matrix,beforeRequest);
outcomes.nativeImpossibilityResolutionLimitationAndBadInputDistinguished=true;

get("reset").click();
get("figure").fire("pointerdown",{clientX:150,clientY:240});
get("figure").fire("pointermove",{clientX:218,clientY:104});
get("figure").fire("pointermove",{clientX:422,clientY:104});
get("figure").fire("pointerup",{clientX:422,clientY:104});
assert.deepEqual(state().matrix,initial);outcomes.invalidReleaseKeepsCommittedMatrix=true;

// Release coordinates are authoritative even if no pointermove was delivered.
get("figure").fire("pointerdown",{clientX:218,clientY:104});
get("figure").fire("pointerup",{clientX:422,clientY:104});
assert.deepEqual(state().matrix,initial);
assert.match(get("eventStatus").textContent,/Refused/);
outcomes.forbiddenReleaseWithoutMoveIsRejected=true;

assert(api.pointerSample(320,240).error);
assert(api.pointerSample(320,30,true).sample);
assert(api.pointerSample(320,0,true).error);
assert(api.pointerSample(321,100).error);
api.commit({s:-1,k:120});const top=state().matrix;
get("figure").fire("keydown",{key:"ArrowLeft"});
assert.match(get("eventStatus").textContent,/Boundary/);assert.deepEqual(state().matrix,top);
api.commit({s:-1,k:-120});const bottom=state().matrix;
get("figure").fire("keydown",{key:"ArrowRight"});
assert.match(get("eventStatus").textContent,/Boundary/);assert.deepEqual(state().matrix,bottom);

get("mode").value="full";get("mode").fire("change");
get("figure").fire("keydown",{key:"ArrowRight"});assert.deepEqual(state().matrix,initial);
get("figure").fire("keydown",{key:"Escape"});assert.deepEqual(state().matrix,initial);
get("figure").fire("keydown",{key:"ArrowRight"});get("figure").fire("keydown",{key:"Enter"});
assert.notDeepEqual(state().matrix,initial);get("undo").click();assert.deepEqual(state().matrix,initial);
outcomes.keyboardBoundaryPreviewCancelCommitAndUndo=true;

// Only the pointer that started a drag may move, cancel, or commit it.
api.reset();
get("figure").fire("pointerdown",{pointerId:11,clientX:150,clientY:240});
get("figure").fire("pointerdown",{pointerId:22,clientX:422,clientY:104});
get("figure").fire("pointermove",{pointerId:22,clientX:422,clientY:104});
get("figure").fire("pointercancel",{pointerId:22});
get("figure").fire("pointerup",{pointerId:22,clientX:422,clientY:104});
assert.deepEqual(state().matrix,initial);
assert(get("figure").hasPointerCapture(11));
get("figure").fire("pointerup",{pointerId:11,clientX:218,clientY:104});
assert.deepEqual(state().matrix,left.matrix);
assert(!get("figure").hasPointerCapture(11));
outcomes.nonownerPointerCannotMoveCancelOrCommit=true;

// Every exact sample is selectable by its own displayed point in either brief.
let hitChecks=0;
for(const mode of ["full","left"]){
  api.setMode(mode);
  for(const sample of api.samples()){
    const m=api.decode(sample),fraction=s=>{const [n,d="1"]=s.split("/");return Number(n)/Number(d);};
    const picked=copy(api.pointerSample(320+170*fraction(m.u),240-170*fraction(m.v),true));
    assert.deepEqual(picked.sample,copy(sample));hitChecks++;
  }
}
outcomes.exactSampleHitChecks=hitChecks;
api.setMode("full");api.setTarget("2/5");api.reset();
const svg='<svg xmlns="http://www.w3.org/2000/svg" width="640" height="480" viewBox="0 0 640 480"><rect width="640" height="480" fill="white"/><style>text{font-family:sans-serif;fill:#516371}</style>'+get("scene").innerHTML+'</svg>\n';
fs.writeFileSync(path.join(__dirname,"transfer-initial.svg"),svg);
const result={result:"PASS",validationKind:"actual HTML script and event handlers executed with a DOM test double; not a browser or human trial",statesExportedForIndependentNativeCheck:allStates.length,outcomes};
fs.writeFileSync(path.join(__dirname,"transfer-dom-results.json"),JSON.stringify(result,null,2)+"\n");
console.log(JSON.stringify(result,null,2));
