/* Literal working-sheet replay. No inferred native property is computed. */
(function (global) {
  "use strict";
  const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const key = r => JSON.stringify([r.operation, r.args]);
  function initialState(source, data) {
    return {source, order:[...data.schema.sources[source].elements],
      records:data.initial[source].map(r=>({...r,args:[...r.args]})),
      calls:data.initial[source].length, history:[], highlights:[], cards:[], notes:""};
  }
  function lookup(table, operation, args) {
    const def=table.operations[operation];
    if(!def || args.length!==def.arity || args.some(a=>!table.elements.includes(a))) throw Error("Invalid native input");
    let value=def.table;
    for(const a of args) value=value[table.elements.indexOf(a)];
    return value;
  }
  function validOrder(order, elements) {
    return order.length===elements.length && new Set(order).size===elements.length && order.every(x=>elements.includes(x));
  }
  function ask(state, data, operation, args, prediction, question) {
    if(state.calls>=128) throw Error("This replay has reached its 128-cell budget. Export the record before starting a new replay.");
    const query={operation,args:[...args]};
    const before={ordinal:state.calls+1,question,prediction,request:query,
      known_before:state.records.some(r=>key(r)===key(query)),time:new Date().toISOString()};
    // Prediction is recorded before the only native lookup performed here.
    state.history.push(before); state.calls++;
    const value=lookup(data.tables[state.source],operation,args);
    before.value=value;
    before.prediction_matches=prediction==="undecided"?null:prediction===value;
    if(!state.records.some(r=>key(r)===key(query)))state.records.push({source:state.source,...query,value});
    return before;
  }
  function groups(state, schema, extra) {
    const result=new Map();
    function insert(op, fixed) {
      const id=JSON.stringify([op,fixed]);
      if(!result.has(id))result.set(id,{operation:op,fixed,records:[]});
      return result.get(id);
    }
    for(const r of state.records)insert(r.operation,schema.operations[r.operation].arity===1?null:r.args[0]).records.push(r);
    if(extra)insert(extra.operation,schema.operations[extra.operation].arity===1?null:extra.fixed);
    return [...result.values()];
  }
  function drawSVG(state, schema, extra) {
    const panels=groups(state,schema,extra), width=Math.max(1050,150+state.order.length*74), ph=230;
    const height=90+panels.length*ph, position=new Map(state.order.map((x,i)=>[x,125+i*74]));
    let out=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" role="img" aria-label="Literal native records and uninspected cells"><defs><marker id="head" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="#426c85"/></marker></defs><rect width="100%" height="100%" fill="#fff"/><text x="24" y="30" font-size="19" font-family="sans-serif">Source ${state.source}: ${state.calls} / 128 native requests · ? means uninspected</text><text x="24" y="57" font-size="13" font-family="sans-serif">Click a track label to highlight matching track marks. Crossings, distances and slopes assert no native law.</text>`;
    for(let p=0;p<panels.length;p++){
      const g=panels[p], top=80+p*ph, y1=top+65,y2=top+155;
      out+=`<rect x="15" y="${top}" width="${width-30}" height="215" rx="8" fill="#f5f8fa" stroke="#bfccd5"/><text x="30" y="${top+27}" font-family="sans-serif" font-size="17">${esc(g.operation)}(${g.fixed===null?"x":esc(g.fixed)+", x"})</text>`;
      out+=`<text x="30" y="${y1+5}" font-size="12" font-family="sans-serif">input x</text><text x="30" y="${y2+5}" font-size="12" font-family="sans-serif">result</text>`;
      const found=new Map(g.records.map(r=>[r.args[r.args.length-1],r]));
      for(const id of state.order){
        const r=found.get(id), x=position.get(id);
        if(r){
          out+=`<line x1="${x}" y1="${y1+14}" x2="${position.get(r.value)}" y2="${y2-17}" stroke="#426c85" stroke-width="1.7" marker-end="url(#head)"/><text x="${x}" y="${top+196}" text-anchor="middle" font-size="12" font-family="sans-serif">→ ${esc(r.value)}</text>`;
        }else out+=`<text x="${x}" y="${top+196}" text-anchor="middle" font-size="18" font-family="sans-serif" fill="#735b4b">?</text>`;
      }
      for(const y of [y1,y2])for(const id of state.order){
        const x=position.get(id), chosen=state.highlights.includes(id);
        out+=`<g class="native-mark" data-native="${esc(id)}" tabindex="0" role="button" aria-label="Highlight ${esc(id)}"><rect x="${x-28}" y="${y-14}" width="56" height="28" rx="4" fill="${chosen?"#f8d978":"#ffffff"}" stroke="#72899b"/><text x="${x}" y="${y+5}" text-anchor="middle" font-family="sans-serif" font-size="13">${esc(id)}</text></g>`;
      }
    }
    return out+"</svg>";
  }
  const api={initialState,lookup,validOrder,ask,groups,drawSVG,key};
  if(typeof module!=="undefined" && module.exports)module.exports=api;
  global.WorkingSheet=api;
  if(typeof document==="undefined")return;
  const data=JSON.parse(document.getElementById("native-data").textContent);
  const states={A:initialState("A",data),B:initialState("B",data)};
  let active="A";
  const el=id=>document.getElementById(id), state=()=>states[active], schema=()=>data.schema.sources[active];
  function options(select, values, selected){select.innerHTML=values.map(v=>`<option value="${esc(v)}">${esc(v)}</option>`).join("");if(values.includes(selected))select.value=selected;}
  function setSource(){
    active=el("source").value;
    options(el("operation"),Object.keys(schema().operations));
    options(el("arg1"),schema().elements);options(el("arg2"),schema().elements);
    options(el("prediction"),["undecided",...schema().elements]);
    el("order").value=state().order.join(" ");el("notes").value=state().notes;
    el("laws").innerHTML=schema().declared_laws.map(x=>`<li>${esc(x)}</li>`).join("");
    render();
  }
  function render(){
    const unary=schema().operations[el("operation").value].arity===1;
    el("arg2-wrap").hidden=unary;
    el("sheet").innerHTML=drawSVG(state(),schema(),{operation:el("operation").value,fixed:el("arg1").value});
    el("history").innerHTML=state().history.map(r=>`<tr><td>${r.ordinal}</td><td>${esc(r.question)}</td><td>${esc(r.request.operation)}(${r.request.args.map(esc).join(", ")})</td><td>${esc(r.prediction)}</td><td>${esc(r.value)}</td><td>${r.known_before?"already inspected":"new cell"}</td></tr>`).join("");
    el("cards").innerHTML=state().cards.map((r,i)=>`<div class="card" draggable="true" data-card="${i}"><strong>${esc(r.operation)}</strong><br>arguments: ${r.args.map(esc).join(", ")}<br>result: ${esc(r.value)}</div>`).join("");
    options(el("record-choice"),state().records.map((r,i)=>`${i}: ${r.operation}(${r.args.join(",")}) → ${r.value}`));
    el("count").textContent=`${state().records.length} distinct cells visible; ${state().calls} requests charged.`;
  }
  el("source").addEventListener("change",setSource);
  for(const id of ["operation","arg1"])el(id).addEventListener("change",render);
  el("query").addEventListener("click",()=>{
    try{
      const op=el("operation").value, args=[el("arg1").value];
      if(schema().operations[op].arity===2)args.push(el("arg2").value);
      const result=ask(state(),data,op,args,el("prediction").value,el("question").value.trim());
      el("message").textContent=`Recorded prediction, then queried: ${op}(${args.join(", ")}) = ${result.value}.`;
      render();
    }catch(e){el("message").textContent=e.message;}
  });
  el("apply-order").addEventListener("click",()=>{
    const order=el("order").value.trim().split(/[\s,]+/);
    if(!validOrder(order,schema().elements)){el("message").textContent="Enter each native identifier exactly once.";return;}
    state().order=order;render();el("message").textContent="Every copy was reordered consistently; native records are unchanged.";
  });
  el("sheet").addEventListener("click",event=>{
    const mark=event.target.closest("[data-native]");if(!mark)return;
    const id=mark.dataset.native, set=new Set(state().highlights);set.has(id)?set.delete(id):set.add(id);
    state().highlights=[...set];render();
  });
  el("sheet").addEventListener("keydown",event=>{if(event.key==="Enter"||event.key===" "){const mark=event.target.closest("[data-native]");if(mark){event.preventDefault();mark.dispatchEvent(new MouseEvent("click",{bubbles:true}));}}});
  el("copy-record").addEventListener("click",()=>{const i=Number(el("record-choice").value.split(":")[0]);if(Number.isInteger(i)&&state().records[i]){state().cards.push({...state().records[i]});render();}});
  let dragged=null;
  el("cards").addEventListener("dragstart",event=>{const c=event.target.closest("[data-card]");if(c){dragged=Number(c.dataset.card);event.dataTransfer.setData("text/plain",String(dragged));}});
  el("cards").addEventListener("dragover",event=>event.preventDefault());
  el("cards").addEventListener("drop",event=>{event.preventDefault();const c=event.target.closest("[data-card]");if(c&&dragged!==null){const to=Number(c.dataset.card),[item]=state().cards.splice(dragged,1);state().cards.splice(to,0,item);dragged=null;render();}});
  el("notes").addEventListener("input",()=>state().notes=el("notes").value);
  el("export").addEventListener("click",()=>{
    const blob=new Blob([JSON.stringify({scope:"User replay; distinct from historical trial",states},null,2)],{type:"application/json"});
    const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="working-sheet-record.json";a.click();URL.revokeObjectURL(url);
  });
  el("reset").addEventListener("click",()=>{if(!confirm("Start a separate replay for this source? Export the current record first if needed."))return;states[active]=initialState(active,data);setSource();el("message").textContent="New replay started; this does not alter the archived historical record.";});
  setSource();
})(typeof globalThis!=="undefined"?globalThis:this);
