"use strict";
const data = JSON.parse(document.querySelector("#data").textContent);
const spec = data.spec, dynamic = spec.signature === "partial_unary_operations";
const graph = spec.signature === "symmetric_irreflexive_relation";
const id = key => document.getElementById(key);
const make = (tag,text) => {const node=document.createElement(tag); if(text!==undefined) node.textContent=text; return node;};
function option(select, value, text) {const el=make("option",text);el.value=value;select.append(el);}
function button(label, callback) {const el=make("button",label);el.onclick=callback;id("controls").append(el);}
function selector(label, values) {
  const wrap=make("label",label+" "), el=make("select");
  values.forEach((s,i)=>option(el,i,s));wrap.append(el);id("controls").append(wrap);return el;
}
function table(headers,rows,focus=[],highlight=[]) {
  const el=make("table"), head=make("tr");
  headers.forEach(h=>head.append(make("th",h)));el.append(head);
  rows.forEach(([label,...cells],i)=>{
    const tr=make("tr"), h=make("th",label); if(focus.includes(i))h.className="focus";tr.append(h);
    cells.forEach((val,j)=>{const td=make("td",val);if(val==="●") td.className=highlight.includes(j)?"match":"on";tr.append(td);});el.append(tr);
  });
  id("scene").replaceChildren(el);
}
const words = s => s.replaceAll("_"," ");
function costText(cost) {return Object.entries(cost).map(([name,v])=>v+" "+words(name)).join(" · ");}
function labelRecord(d,i) {return (d.constructor==="coordinate_probe"?"Resource ":d.constructor==="incidence_witness"?"Mark ":"Record ")+i;}
let selected, controls=[], state=0, cumulative={}, stopped=false;
function incidences(names, lists, headers, focus, witnesses) {
  table(["Source",...headers.map(h=>labelRecord(selected,h))],
        names.map((s,i)=>[s,...headers.map(h=>lists[i].includes(h)?"●":"·")]),focus,witnesses);
}
function staticScene(args,result) {
  const d=selected, db=d.stored_description, w=result.witnesses;
  if(d.constructor==="incidence_witness") {
    if(graph) incidences(spec.states,db.state_to_marks,db.mark_headers,args,w);
    else {
      const names=[],rows=[],focus=[];
      spec.sorts.forEach((sort,r)=>sort.forEach((s,i)=>{
        if(args[r]===i)focus.push(names.length);names.push("Role "+(r+1)+" · "+s); rows.push(db.role_state_to_marks[r][i]);
      }));
      incidences(names,rows,db.mark_headers,focus,w);
      if(!spec.sorts.length) id("scene").prepend(make("p","Nullary marks: "+(db.mark_headers.join(", ")||"none")));
    }
  } else if(d.constructor==="tuple_records" || d.constructor==="direct_sparse") {
    if("nullary_presence" in db) {
      table(["Nullary tuple","Presence"],[["()",String(Boolean(db.nullary_presence[0]))]]);return;
    }
    const rows=db.projections||db.true_pairs||db.true_tuples||[];
    const sorts=graph?[spec.states,spec.states]:spec.sorts;
    const normalized=graph?[...args].sort((a,b)=>a-b):args;
    const matches=rows.flatMap((x,i)=>JSON.stringify(x)===JSON.stringify(normalized)?[i]:[]);
    table(["Record",...sorts.map((_,i)=>"Role "+(i+1))],rows.map((row,k)=>[k,...row.map((x,i)=>sorts[i][x])]),matches);
  } else if(d.constructor.startsWith("quotient")) {
    const sorts=graph?[spec.states]:spec.sorts;
    const maps=graph?[db.source_to_class]:db.source_to_class_by_role;
    const rows=[],focus=[];
    sorts.forEach((sort,r)=>sort.forEach((s,i)=>{
      if(graph?args.includes(i):args[r]===i)focus.push(rows.length);
      rows.push([graph?s:"Role "+(r+1)+" · "+s,maps[r][i]]);
    }));
    table(["Source","Class"],rows,focus);
  } else if(graph) {
    table(["Source",...spec.states],spec.states.map((s,i)=>[s,...spec.states.map((_,j)=>d.transactions[[i,j].join(",")].answer?"●":"·")]),args);
  } else {
    table(["Source tuple","Answer"],Object.entries(d.transactions).map(([key,r])=>[
      key?key.split(",").map((x,j)=>spec.sorts[j][Number(x)]).join(" × "):"()",String(r.answer)]));
  }
}
function query() {
  const args=controls.map(s=>Number(s.value));
  if(controls.some(s=>s.selectedIndex<0)) {id("answer").textContent="An empty source sort leaves no query tuple.";id("scene").replaceChildren();return;}
  const r=selected.transactions[args.join(",")];
  id("answer").textContent=(r.answer?"True":"False")+
    (r.witnesses.length?" · "+r.witnesses.map(i=>labelRecord(selected,i)).join(", "):"");
  id("cost").textContent="This query: "+costText(r.cost);staticScene(args,r);
}
function commandScene(active=[],blockers=[]) {
  const d=selected,db=d.stored_description, snapshot=d.transactions[state].state;
  id("tiles").replaceChildren();
  if(d.constructor==="coordinate_probe") {
    snapshot.forEach((v,i)=>{const el=make("span","Resource "+i+" = "+v);
      el.className="tile "+(blockers.includes(i)?"match":v?"on":"");id("tiles").append(el);});
    incidences(spec.states,db.state_to_coordinates,db.coordinate_headers,[state],active);
    if(spec.identify_state===false) id("scene").prepend(make("p","Highlighted row: external source trace. The deployed reader has no endpoint-identification task."));
  } else if(d.constructor==="quotient_table") {
    id("tiles").append(make("span","Current class: "+snapshot));
    table(["Class",...spec.commands],db.quotient_delta.map((row,i)=>[i,...row.map(x=>x===null?"blocked":x)]),[snapshot]);
  } else {
    id("tiles").append(make("span","Source register: "+spec.states[snapshot]));
    const commandRow=d.transactions[state].steps;
    table(["Command","Result"],commandRow.map((r,i)=>[spec.commands[i],r.enabled?spec.states[r.reference_next]:"blocked"]));
  }
}
function reset() {
  state=Number(controls[0].value);stopped=false;cumulative={...selected.transactions[state].cost};
  id("answer").textContent="Loaded "+spec.states[state];id("trace").replaceChildren();
  id("cost").textContent="Cumulative: "+costText(cumulative);commandScene();
}
function step() {
  if(stopped) return;
  const command=Number(controls[1].value), r=selected.transactions[state].steps[command];
  const old=selected.transactions[state].state, effects=selected.stored_description.command_effects;
  Object.keys(cumulative).forEach(k=>cumulative[k]+=r.cost[k]);
  const detail=effects?effects[command].map(([i,tag])=>"R"+i+" "+tag+" ("+old[i]+" → "+
    (r.blockers.includes(i)?"undefined":r.enabled?r.after[i]:"unchanged")+")").join(", "):"";
  state=r.reference_next;stopped=!r.enabled;
  const outcome=(r.enabled?"Enabled":"Blocked · no writes applied")+
      (r.endpoint!==null?" · endpoint "+spec.states[r.endpoint]:"")+
      (r.blockers.length?" · failed guard "+r.blockers.map(i=>"R"+i).join(", "):"")+
      (r.witnesses.length?" · "+r.witnesses.map(i=>labelRecord(selected,i)).join(", "):"")+
      (!r.enabled?" · reset to start another run":"");
  id("answer").textContent=outcome;id("trace").append(make("li",spec.commands[command]+" → "+outcome+(detail?" · "+detail:"")));
  id("cost").textContent="Cumulative: "+costText(cumulative);commandScene(r.witnesses,r.blockers);
}
function selectDesign() {
  selected=data.designs.find(d=>d.id===id("design").value);
  id("description").textContent=selected.variable_data_fields+" variable fields · "+selected.reader.rule;
  id("stored").textContent=JSON.stringify(selected.stored_description,null,2);
  ["controls","scene","tiles","trace","cost","answer"].forEach(k=>id(k).replaceChildren());
  if(dynamic) {
    id("operation").textContent="Run commands";
    if(!spec.states.length) {
      id("answer").textContent="The source has no states from which to start a command run.";return;
    }
    controls=[selector("Initial source",spec.states),selector("Command",spec.commands)];
    controls[0].value=spec.initial??0;controls[0].onchange=reset;
    if(spec.commands.length)button("Apply command",step);
    button("Reset",reset);reset();
  } else {
    id("operation").textContent="Inspect a query";
    const sorts=graph?[spec.states,spec.states]:spec.sorts;
    controls=sorts.map((names,i)=>selector("Role "+(i+1),names));
    controls.forEach(s=>s.onchange=query);
    if(graph&&spec.states.length>1)controls[1].value=1;
    query();
  }
}
function selectProfile() {
  const profile=data.profiles[id("profile").value],winners=profile.winner_ids||[];
  id("winners").textContent=winners.length?"Minimum "+profile.minimum_variable_data_fields+" variable fields · "+
      winners.map(words).join(", "):profile.reason||words(profile.status);
  const select=id("design");select.replaceChildren();
  data.designs.forEach(d=>option(select,d.id,words(d.id)+" · "+d.variable_data_fields+" fields"+
      (winners.includes(d.id)?" · winner":profile.admissible_design_ids?.includes(d.id)?"":" · outside profile")));
  select.value=winners[0]||data.designs[0].id;selectDesign();
}
id("title").textContent=spec.name;
id("core").textContent=data.records===null?"No Boolean resource family covers all source obligations. "+
  data.uncovered.map(([type,s,t])=>type==="block"?"Block "+spec.commands[t]+" at "+spec.states[s]:
   "Separate "+spec.states[s]+" and "+spec.states[t]).join(" · "):
  "Within the structural class, the minimum is "+data.records+" records. The separate minimum field cost is "+data.fields+".";
Object.entries(data.profiles).forEach(([name,p])=>{if(p.status!=="not_applicable")option(id("profile"),name,words(name));});
id("profile").onchange=selectProfile;id("design").onchange=selectDesign;selectProfile();
