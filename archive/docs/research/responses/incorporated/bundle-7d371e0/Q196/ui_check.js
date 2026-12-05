#!/usr/bin/env node
"use strict";
// Exercise the actual inline application in a minimal DOM. This verifies state
// transitions, hidden-before-recording behavior and data wiring, not browser
// typography. Static SVG geometry is independently decoded by the renderer.
const fs=require("node:fs"), path=require("node:path"), vm=require("node:vm"), assert=require("node:assert/strict");
const root=__dirname, html=fs.readFileSync(path.join(root,"Q196-reader.html"),"utf8");
class Element{
  constructor(id){this.id=id;this.value="";this.checked=false;this.hidden=false;this.disabled=false;this.innerHTML="";this.textContent="";this.listeners={};}
  addEventListener(type,fn){(this.listeners[type]??=[]).push(fn);}
  dispatch(type){for(const fn of this.listeners[type]??[])fn();}
}
const elements={};
for(const m of html.matchAll(/<(\w+)\b([^>]*\bid="([^"]+)"[^>]*)>/g)){
  const [whole,tag,attributes,id]=m;assert(!elements[id],"duplicate element id "+id);
  const e=elements[id]=new Element(id);e.checked=/\bchecked\b/.test(attributes);e.hidden=/\bhidden\b/.test(attributes);e.disabled=/\bdisabled\b/.test(attributes);
  if(tag==="select"){
    const rest=html.slice(m.index+whole.length).split("</select>")[0];
    const options=[...rest.matchAll(/<option([^>]*)>([^<]*)<\/option>/g)];
    const selected=options.find(x=>/\bselected\b/.test(x[1]))??options[0];
    e.value=/value="([^"]*)"/.exec(selected[1])?.[1]??selected[2];
  }
  if(tag==="script")e.textContent=html.slice(m.index+whole.length).split("</script>")[0];
}
const context={document:{getElementById(id){assert(elements[id],"missing DOM id "+id);return elements[id];}},Date,JSON};
vm.createContext(context);vm.runInContext(elements["reader-code"].textContent,context,{filename:"Q196-reader.html:inline"});
const app=context.Q196Reader, el=id=>elements[id], data=JSON.parse(el("source-data").textContent);
assert(el("readback").hidden);assert(el("reveal").disabled);assert.equal(app.records.length,0);
assert.equal(app.reveal(),false);assert.equal(app.records.length,0);
el("staff-prediction").value="yes";el("staff-prediction").dispatch("change");assert(el("reveal").disabled);
let namedChecks=0,countChecks=0;
function recordAndCheck(staff,tele){
  assert(el("readback").hidden);assert.equal(el("readback").innerHTML,"");
  el("staff-prediction").value=staff;el("staff-prediction").dispatch("change");assert(el("reveal").disabled);
  el("tele-prediction").value=tele;el("tele-prediction").dispatch("change");assert(!el("reveal").disabled);
  el("reason").value="<script>do-not-execute</script>";const before=app.records.length;
  el("reveal").dispatch("click");assert.equal(app.records.length,before+1);assert(!el("readback").hidden);assert(el("reveal").disabled);
  assert(el("readback").innerHTML.includes("staffing matches; telemetry matches"));
  assert(el("readback").innerHTML.includes("&lt;script&gt;do-not-execute&lt;/script&gt;"));
  assert(!el("readback").innerHTML.includes("<script>do-not-execute"));
  el("tele-prediction").dispatch("change");assert(el("reveal").disabled);assert.equal(app.reveal(),false);assert.equal(app.records.length,before+1);
}
for(const [caseName,r] of Object.entries(data)){
  el("scenario").value=caseName;el("scenario").dispatch("change");assert(el("figure").innerHTML.includes("Whole-request"));
  for(let q=0;q<16;q++){
    el("use").value="named";for(let j=0;j<4;j++)el("client"+j).checked=Boolean(q&(1<<j));el("client0").dispatch("change");
    assert(!el("named-controls").hidden);assert(el("count-controls").hidden);
    const staff=r.staffing.queries[q].admitted?"yes":"no",values=new Set(r.interpretations.map(w=>w.requests[q].admitted));
    const tele=values.size===2?"depends":values.has(true)?"yes":"no";
    assert.equal(app.useState().staff,staff);assert.equal(app.useState().tele,tele);
    recordAndCheck(staff,tele);assert(el("readback").innerHTML.includes("Native check for dictionary"));
    assert.equal((el("readback").innerHTML.match(/<summary>Native check for dictionary/g)||[]).length,r.interpretations.length);
    if(tele!=="yes")assert(el("readback").innerHTML.includes("Two distinct allowed native messages"));
    if(staff==="yes")assert(el("readback").innerHTML.includes("An admissible worker assignment"));
    else assert(el("readback").innerHTML.includes("zero cover it"));
    namedChecks++;
  }
  for(let n=0;n<=4;n++){
    el("use").value="count";el("count").value=String(n);el("use").dispatch("change");
    assert(el("named-controls").hidden);assert(!el("count-controls").hidden);
    const staff=n<=(caseName==="worker_unavailable"?1:2)?"yes":"no",tele=n<=2?"yes":"no";
    recordAndCheck(staff,tele);assert(el("readback").innerHTML.includes("No installation observation is required"));countChecks++;
  }
}
const report={harness:"Actual inline script in a minimal DOM; no browser layout claim",named_request_cases:namedChecks,cardinality_use_cases:countChecks,recorded_predictions:app.records.length,
  verifies:["native result wiring across every selectable request and scenario","reveal requires both recorded predictions","one readback per request selection","request and use changes clear prior verdicts","all literal dictionary native certificates available","HTML escaping of the recorded trace"]};
fs.writeFileSync(path.join(root,"ui-verification.json"),JSON.stringify(report,null,2)+"\n");process.stdout.write(JSON.stringify(report,null,2)+"\n");
