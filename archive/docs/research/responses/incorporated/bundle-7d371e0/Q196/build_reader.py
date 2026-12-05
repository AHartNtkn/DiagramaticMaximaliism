#!/usr/bin/env python3
"""Build a self-contained prediction-first HTML reader from verified results."""
from pathlib import Path
import json
from render_comparison import CASES, diagram

ROOT=Path(__file__).resolve().parent

HTML=r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Q196 — discover the consequential comparison</title>
<style>
:root{color-scheme:light;font-family:system-ui,sans-serif;color:#183447;background:#edf2f5;font-size:17px}
body{max-width:1180px;margin:0 auto;padding:24px}h1{font-size:2rem;margin:0 0 12px}h2{font-size:1.4rem;margin-top:0}
p{line-height:1.5}header,.controls,.prediction,#readback,.note{background:white;border:1px solid #cad6df;border-radius:12px;padding:22px;margin-bottom:18px}
header p{max-width:85ch}label{display:block;margin:8px 0}select,button,textarea{font:inherit;border:1px solid #8aa0b0;border-radius:6px;padding:9px;background:white;color:inherit}
select{max-width:100%}button{background:#183447;color:white;cursor:pointer;margin-top:12px}button:disabled{background:#8b99a2;cursor:default}
fieldset{border:1px solid #cad6df;border-radius:8px;margin:16px 0;padding:12px}fieldset label{display:inline-flex;gap:8px;margin-right:24px}
input[type=checkbox]{width:20px;height:20px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:18px}
textarea{width:100%;box-sizing:border-box;min-height:90px}#figure svg{width:100%;height:auto;display:block;margin-bottom:18px}
#readback h3{border-top:1px solid #cad6df;padding-top:20px}table{border-collapse:collapse;width:100%;font-size:.9rem;margin:12px 0}th,td{text-align:left;padding:9px;border:1px solid #cad6df}th{background:#edf2f5}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f2f6f8;padding:13px;font-size:.86rem}summary{cursor:pointer;font-weight:600;margin:14px 0}
.status{font-weight:650}.small{font-size:.88rem}.inset{border-left:4px solid #6b8e9f;padding-left:16px}.muted{color:#526674}[hidden]{display:none!important}
@media(max-width:650px){body{padding:10px}.grid{grid-template-columns:1fr}header,.controls,.prediction,#readback,.note{padding:16px}#figure{overflow:auto}#figure svg{min-width:780px}h1{font-size:1.6rem}}
</style></head><body>
<header><h1>Discover what the comparison must preserve</h1>
<p>Two static native specifications answer a controller’s request question. Staffing must complete every requested job in one window. Telemetry must recover every active bit for every possible message. The client-to-channel installation is only partly known.</p>
<p>Choose a request and inspect the figure. Record a prediction for each account before revealing its assignment, decoder, or collision. The three telemetry panels preserve the installation ambiguity.</p></header>
<section class="controls" aria-label="Choose a comparison"><div class="grid"><label>Native premises and grounding<br>
<select id="scenario"><option value="transfer">Original native accounts and evidence</option><option value="worker_unavailable">Changed premise: Sable cannot work</option><option value="willow_response_01">Hypothetical added Willow result (0,1)</option><option value="willow_response_10">Hypothetical added Willow result (1,0)</option></select></label>
<label>Intended use<br><select id="use"><option value="named">Promise service to these named clients</option><option value="count">Serve some group of a chosen size</option></select></label></div>
<fieldset id="named-controls"><legend>Requested clients</legend><label><input id="client0" type="checkbox">Birch</label><label><input id="client1" type="checkbox" checked>Maple</label><label><input id="client2" type="checkbox" checked>Pine</label><label><input id="client3" type="checkbox">Willow</label></fieldset>
<label id="count-controls" hidden>How many clients, with identities free?<br><select id="count"><option>0</option><option>1</option><option selected>2</option><option>3</option><option>4</option></select></label>
<p id="question" class="status"></p><p id="scenario-note" class="small"></p></section>
<div id="figure" aria-label="Conditional comparison diagram"></div>
<section class="prediction"><h2>Record predictions</h2><div class="grid"><label>Staffing<br><select id="staff-prediction"><option value="">Choose a prediction</option><option value="yes">Can fulfill the request</option><option value="no">Cannot fulfill the request</option></select></label>
<label>Telemetry, under the surviving installations<br><select id="tele-prediction"><option value="">Choose a prediction</option><option value="yes">Can fulfill it under every installation</option><option value="no">Cannot fulfill it under any installation</option><option value="depends">The decision depends on the installation</option></select></label></div>
<label>Optional trace or proposed separating test<textarea id="reason" placeholder="Name the marks you used, or describe an allowed test."></textarea></label>
<button id="reveal" disabled>Record predictions and reveal native checks</button><p class="small muted">Changing a request, use, premise, or grounding hides the checks and starts a new prediction.</p></section>
<section id="readback" hidden aria-live="polite"></section>
<section class="note"><h2>What the marks mean</h2><p>Common client labels denote request roles. They do not identify worker assignments with message vectors. Staffing uses an existential assignment claim; telemetry uses a universal recovery claim. The receiver knows the native active-channel list. A resolved admission decision does not supply a client-labelled decoder independently of the missing installation dictionary.</p>
<p>All alternative installations have equal evidential status here. Their counts are not probabilities. Added Willow records in the scenario selector are hypothetical branches of a permitted future calibration; none has been observed in this exercise.</p>
<details><summary>Native specifications</summary><p>Rowan and Sable can each complete one client’s entire unit job or remain idle. Every worker is initially eligible for every client; no client can be assigned twice. A request is admitted when some admissible assignment serves every requested client.</p><p>Channels copper, silver, gold, iron carry arbitrary unknown active bits. Inactive bits are known zero. Over the field with two elements, L = copper + gold + iron and R = silver + gold. An active list is admitted exactly when every active message is uniquely recoverable from that list and (L,R).</p><p>Each client uses one distinct channel. The supplied commissioning record says Birch alone at known bit one produced (1,1). A future test may activate one named client alone at known bit one and record (L,R).</p></details></section>
<script id="source-data" type="application/json">__DATA__</script>
<script id="figure-data" type="application/json">__FIGURES__</script>
<script id="reader-code">
"use strict";
const sourceData=JSON.parse(document.getElementById("source-data").textContent);
const figureData=JSON.parse(document.getElementById("figure-data").textContent);
const el=id=>document.getElementById(id);
const esc=value=>String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const records=[];
const pretty=value=>"<pre>"+esc(JSON.stringify(value,null,2))+"</pre>";
function named(mask,names){return names.filter((_,j)=>(mask&(1<<j))!==0);}
function activeCase(){return sourceData[el("scenario").value];}
function requestMask(){let q=0;for(let j=0;j<4;j++)if(el("client"+j).checked)q|=1<<j;return q;}
function aggregate(values){return values.every(Boolean)?"yes":values.every(v=>!v)?"no":"depends";}
function verdictLabel(value){return {yes:"Can fulfill under every surviving interpretation",no:"Cannot fulfill under any surviving interpretation",depends:"Depends on the surviving interpretation"}[value];}
function useState(){const r=activeCase(), q=requestMask(), count=Number(el("count").value), mode=el("use").value;
  if(mode==="named")return {r,q,count,mode,staff:r.staffing.queries[q].admitted?"yes":"no",tele:aggregate(r.interpretations.map(w=>w.requests[q].admitted))};
  const max=qs=>Math.max(...qs.map(q=>named(q,r.clients).length));
  return {r,q,count,mode,staff:max(r.staffing.feasible_requests)>=count?"yes":"no",tele:aggregate(r.interpretations.map(w=>max(w.feasible_requests)>=count))};
}
function update(){const s=useState();el("named-controls").hidden=s.mode!=="named";el("count-controls").hidden=s.mode!=="count";
  const names=named(s.q,s.r.clients);
  el("question").textContent=s.mode==="named"?"Predict both native guarantees for: "+(names.length?names.join(" and "):"the empty request")+"; no other clients are requested.":"Predict whether each account can serve some group of "+s.count+" clients, with identities chosen freely.";
  el("scenario-note").textContent=el("scenario").value.startsWith("willow_")?"Hypothetical grounding: inspect the consequences of this possible observation; it has not been obtained.":el("scenario").value==="worker_unavailable"?"Sable's eligibility is empty. The installation evidence is unchanged.":"Only the supplied Birch commissioning record is known. Six dictionaries remain, grouped into three request policies.";
  el("figure").innerHTML=figureData[el("scenario").value];
  el("readback").hidden=true;el("readback").innerHTML="";el("staff-prediction").value="";el("tele-prediction").value="";el("reason").value="";el("reveal").disabled=true;
}
function predictionChanged(){el("reveal").disabled=!el("readback").hidden||!(el("staff-prediction").value&&el("tele-prediction").value);}
function nativeStaff(s){const row=s.r.staffing.queries[s.q];
  if(row.admitted)return "<p>An admissible worker assignment completes every requested job:</p>"+pretty(row.witness);
  return "<p>No admissible assignment covers this request. The complete native enumeration checked "+s.r.staffing.configurations.length+" assignments; zero cover it. Worker eligibility is:</p>"+pretty(s.r.source.staffing.eligibility);
}
function telemetryChecks(s){let out="";
  for(const p of s.r.policy_classes){const worlds=p.world_ids.map(i=>s.r.interpretations[i]), mapping=worlds[0].mapping;
    const silver=s.r.clients.find(c=>mapping[c]==="silver");
    out+="<h3>If "+esc(silver)+" uses silver</h3><p>"+(worlds[0].requests[s.q].admitted?"The native recovery guarantee holds.":"The native recovery guarantee fails.")+" This decision agrees across "+worlds.length+" surviving dictionaries in this class.</p>";
    for(const w of worlds){const native=s.r.telemetry.queries[w.requests[s.q].active_mask];
      out+="<details><summary>Native check for dictionary "+esc(s.r.clients.map(c=>c+" → "+w.mapping[c]).join("; "))+"</summary>";
      out+="<p>Known active-channel list: "+esc(native.active_channels.join(", ")||"empty")+". All other channel bits are known zero.</p>";
      if(native.guaranteed_recovery){out+="<p>Complete decoder on the native receiver image; each received pair has exactly one active message.</p><table><thead><tr><th>Received (L,R)</th><th>Recovered native active message</th></tr></thead><tbody>";
        for(const d of native.decoder)out+="<tr><td>"+esc(JSON.stringify(d.received))+"</td><td>"+esc(JSON.stringify(d.message))+"</td></tr>";
        out+="</tbody></table>";
      }else{out+="<p>Two distinct allowed native messages have the same received pair. The receiver cannot uniquely recover both.</p>"+pretty(native.first_collision);}
      out+="</details>";
    }
  }return out;
}
function observationText(plan){if(plan.cost===0)return "<p>No further observation is needed for this decision. All surviving dictionaries give the same answer.</p>";
  if(plan.cost===null)return "<p>The permitted observations cannot distinguish the required decisions.</p>";
  let out="<p>Minimum worst-case number of additional observations for this request: <strong>"+plan.cost+"</strong>. All equally optimal first tests are listed.</p>";
  for(const t of plan.optimal_tests){out+="<p><strong>Activate only "+esc(t.test)+" at known bit one.</strong></p><ul>";
    for(const b of t.branches){let next=b.continuation;out+="<li>Received "+esc(JSON.stringify(b.answer))+": "+(next.cost===0?(next.decision?"approve the telemetry request":"reject the telemetry request"):"further tests required; worst-case additional count "+next.cost)+".</li>";}
    out+="</ul>";
  }return out;
}
function countChecks(s){const names=q=>named(q,s.r.clients).join(", ")||"empty";let out="<p>Here the identities may be chosen. Equal maximum cardinality can answer this use even when named pair promises differ.</p>";
  const columns=[{name:"Staffing",qs:s.r.staffing.feasible_requests},...s.r.policy_classes.map(p=>({name:"Telemetry, "+s.r.clients.find(c=>s.r.interpretations[p.world_ids[0]].mapping[c]==="silver")+" silver",qs:p.feasible_requests}))];
  out+="<table><thead><tr><th>Native alternative</th><th>Maximum group size</th><th>A group of the requested size, if one exists</th></tr></thead><tbody>";
  for(const c of columns){const max=Math.max(...c.qs.map(q=>named(q,s.r.clients).length)), witness=c.qs.find(q=>named(q,s.r.clients).length===s.count);
    out+="<tr><td>"+esc(c.name)+"</td><td>"+max+"</td><td>"+esc(witness===undefined?"No such group":names(witness))+"</td></tr>";}
  return out+"</tbody></table><p>No installation observation is required for this cardinality decision.</p>";
}
function reveal(){if(el("reveal").disabled||!el("readback").hidden)return false;const s=useState(), record={scenario:el("scenario").value,use:s.mode,request:s.mode==="named"?named(s.q,s.r.clients):s.count,staffing_prediction:el("staff-prediction").value,telemetry_prediction:el("tele-prediction").value,trace:el("reason").value,recorded_at:new Date().toISOString()};records.push(record);
  let out="<h2>Recorded prediction and native readback</h2><p>Staffing prediction: <strong>"+esc(record.staffing_prediction)+"</strong>; telemetry prediction: <strong>"+esc(record.telemetry_prediction)+"</strong>. Recorded before these checks were revealed.</p>";
  if(record.trace)out+="<p class='inset'>"+esc(record.trace)+"</p>";
  out+="<p>Native staffing result: <strong>"+(s.staff==="yes"?"can fulfill":"cannot fulfill")+"</strong>. Telemetry: <strong>"+verdictLabel(s.tele)+"</strong>.</p>";
  out+="<p>Prediction agreement: staffing "+(s.staff===record.staffing_prediction?"matches":"differs")+"; telemetry "+(s.tele===record.telemetry_prediction?"matches":"differs")+".</p>";
  if(s.mode==="named"){out+="<h3>Staffing evidence</h3>"+nativeStaff(s)+"<h3>Attainable calibration for this request</h3>"+observationText(s.r.query_decisions[s.q].observation_plan.plan);
    out+="<p>To determine the entire admission policy for all future requests, the current worst-case additional observation count is "+s.r.full_policy_observation_plan.plan.cost+".</p>"+telemetryChecks(s);
  }else out+=countChecks(s);
  out+="<p class='small'>The certificates refer to native channel messages. A service admission decision need not settle which physical channel carries each client or provide a single client-labelled decoder.</p>";
  el("readback").innerHTML=out;el("readback").hidden=false;el("reveal").disabled=true;return true;
}
for(const id of ["scenario","use","count","client0","client1","client2","client3"])el(id).addEventListener("change",update);
for(const id of ["staff-prediction","tele-prediction"])el(id).addEventListener("change",predictionChanged);
el("reveal").addEventListener("click",reveal);
globalThis.Q196Reader={update,predictionChanged,reveal,useState,records};
update();
</script></body></html>'''


def main():
    data={c:json.loads((ROOT/"results"/(c+".json")).read_text()) for c in CASES}
    figures={c:diagram(data[c],c) for c in CASES}
    encode=lambda v:json.dumps(v,separators=(",",":")).replace("<","\\u003c")
    final=HTML.replace("__DATA__",encode(data)).replace("__FIGURES__",encode(figures))
    path=ROOT/"Q196-reader.html"
    path.write_text(final)
    print(path, len(final.encode()),"bytes")


if __name__=="__main__":
    main()
