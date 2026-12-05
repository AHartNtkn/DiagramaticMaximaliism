/* Exact source-free operations on the delivered port graph. */
"use strict";
const PulseModel = (() => {
  function bits(s) {
    if (typeof s !== "string" || !/^[01]+$/.test(s)) throw Error("Enter a nonempty binary word.");
    return Array.from(s, Number);
  }
  function xor(a, b) {
    bits(a); bits(b);
    if (a.length !== b.length) throw Error("The words must have equal lengths.");
    return Array.from(a, (c,i) => String(Number(c)^Number(b[i]))).join("");
  }
  function shift(m,n) { const z = BigInt(m.target_shift), k=BigInt(n); return Number((z%k+k)%k); }
  function routes(m) {
    const target = m.states.map(() => [[],[]]);
    const press = m.states.map(() => [[],[]]);
    for (const a of m.arcs) { target[a.source][a.target].push(a); press[a.source][a.press].push(a); }
    return {target,press};
  }
  function trace(m,t,seed,routesGiven) {
    bits(t);
    if (m.mode === "zero") throw Error("For the zero law choose a freely emitted selection using Forward.");
    if (!Number.isInteger(seed) || seed<0 || seed>=m.states.length) throw Error("Invalid boundary word.");
    const rt = routesGiven || routes(m), d=shift(m,t.length);
    let state=seed, selection="", aligned="";
    const states=[seed], arc_ids=[], native_word=[];
    for(let i=0;i<t.length;i++) {
      const color=Number(t[(i+d)%t.length]), a=rt.target[state][color][0];
      if(!a) throw Error("No admitted arc has that target color.");
      selection += String(a.press); aligned += String(color);
      arc_ids.push(a.id); if(a.press) native_word.push(i);
      state=a.destination; states.push(state);
    }
    return {seed,terminal:state,closed:state===seed,states,arc_ids,aligned_target:aligned,selection,native_word};
  }
  function read(m,t) {
    bits(t);
    if(m.mode === "zero") {
      const site=t.indexOf("1"), ok=site<0;
      return {target:t,n:t.length,reachable:ok,witness_count:ok?(1n<<BigInt(t.length)):0n,
        selection_family:ok?"all binary words of length n":"empty",
        canonical_selection:ok?"0".repeat(t.length):null,shortest_native_word:ok?[]:null,
        obstruction:ok?null:{target_index:site,required_color:1,available_color:0},seams:[],traces:[]};
    }
    const rt=routes(m), traces=m.states.map((_,s)=>trace(m,t,s,rt));
    const closed=traces.filter(t=>t.closed);
    const less=(a,b)=>a.length!==b.length?a.length-b.length:(()=>{for(let i=0;i<a.length;i++){if(a[i]!==b[i])return a[i]-b[i];}return 0;})();
    const words=closed.map(t=>t.native_word).sort(less);
    return {target:t,n:t.length,reachable:closed.length>0,witness_count:BigInt(closed.length),
      shortest_native_word:words[0]??null,witnesses:closed.map(t=>({seed:t.seed,selection:t.selection,native_word:t.native_word})),
      seams:traces.map(t=>({seed:t.seed,terminal:t.terminal,closed:t.closed})),traces};
  }
  function forward(m,u) {
    const bs=bits(u), r=m.history_width,n=u.length,rt=routes(m),d=shift(m,n);
    let seed=0;
    for(let i=-r;i<0;i++) seed=(seed<<1)|bs[(i%n+n)%n];
    let state=seed;
    const output=Array(n).fill(0),arc_ids=[],states=[seed],native_word=[];
    for(let i=0;i<n;i++) {
      const a=rt.press[state][bs[i]][0];
      output[(i+d)%n]=a.target;arc_ids.push(a.id);if(bs[i])native_word.push(i);
      state=a.destination;states.push(state);
    }
    if(state!==seed)throw Error("The periodic boundary ports failed to match.");
    return {selection:u,target:output.join(""),seed,terminal:state,arc_ids,native_word,states,closed:true};
  }
  function cycles(m) {
    if(m.mode==="zero") return [];
    const rt=routes(m), seen=new Set(),result=[];
    for(let s=0;s<m.states.length;s++) if(!seen.has(s)) {
      const cycle=[];let t=s;
      while(!seen.has(t)) {seen.add(t);cycle.push(t);t=rt.target[t][0][0].destination;}
      if(t!==s)throw Error("Zero-color edges are not a permutation.");
      result.push(cycle);
    }
    return result;
  }
  function stringify(value) { return JSON.stringify(value,(_,v)=>typeof v==="bigint"?v.toString():v,2); }
  return {bits,xor,shift,routes,trace,read,forward,cycles,stringify};
})();
if(typeof module!=="undefined")module.exports=PulseModel;

if(typeof document!=="undefined") (()=>{
  const data=JSON.parse(document.getElementById("models-data").textContent);
  const $=id=>document.getElementById(id), NS="http://www.w3.org/2000/svg";
  let model=data[0], result=null, selected=null, step=0;
  function svg(name,attrs,parent,text) {
    const e=document.createElementNS(NS,name);
    for(const [key,val]of Object.entries(attrs||{}))e.setAttribute(key,String(val));
    if(text!==undefined)e.textContent=text;
    if(parent)parent.appendChild(e);return e;
  }
  function stateName(i){return model.states[i]||"∅";}
  function message(text,failed=false){$("message").textContent=text;$("message").className=failed?"error":"";}
  function bounded(text){PulseModel.bits(text);if(text.length>2048)throw Error("This viewer admits at most 2048 sites. Use read_model.py for larger inputs.");return text;}
  function selectionList(){
    $("seed").replaceChildren();
    if(!result||!result.traces.length)return;
    for(const t of result.traces){const o=document.createElement("option");o.value=t.seed;o.textContent=`${stateName(t.seed)} → ${stateName(t.terminal)}${t.closed?" · closes":" · fails seam"}`;$("seed").appendChild(o);}
    const first=result.traces.find(t=>t.closed)||result.traces[0];$("seed").value=first.seed;selected=first;
  }
  function overview(){
    const cs=PulseModel.cycles(model);
    $("model-info").textContent=`${model.states.length} boundary words · ${model.arcs.length} labelled arcs · ${model.history_width} memory bits · target shift ${model.target_shift}. Native size n is chosen by your word length.`;
    $("cycles").textContent=model.mode==="zero"?"Zero law: two parallel zero-color loops; every press bit is free when the target is zero.":"Zero-color cycles: "+cs.map(c=>c.map(stateName).join(" → ")+" → "+stateName(c[0])).join("; ");
  }
  function draw(){
    const root=$("drawing");root.replaceChildren();
    if(!selected){$("selection").textContent="";$("native-word").textContent="";$("trace").textContent="";$("step-label").textContent="No selected threading";svg("text",{x:20,y:35},root,"Choose a press selection for the zero law, or inspect a nonzero-law threading.");return;}
    const n=selected.selection.length;step=Math.max(0,Math.min(step,n-1));
    $("step").max=n-1;$("step").value=step;$("step-label").textContent=`Tile ${step} of ${n}; native target index ${(step+PulseModel.shift(model,n))%n}`;
    const a=model.arcs[selected.arc_ids[step]],left=model.states[a.source],right=model.states[a.destination];
    const r=model.history_width,tileHeight=Math.max(150,48+32*r);
    root.setAttribute("viewBox",`0 0 1000 ${tileHeight+300}`);
    svg("text",{x:25,y:24,"font-size":16,"font-weight":650},root,`Admitted tile ${a.id}: exact port gluing`);
    svg("rect",{x:120,y:40,width:570,height:tileHeight-40,rx:8,fill:"#f1f5f9",stroke:"#94a3b8"},root);
    if(r){
      for(let j=0;j<r;j++){
        const y=70+j*32;
        svg("text",{x:30,y:y+5,"font-family":"monospace"},root,`u[${step-r+j}]`);
        svg("circle",{cx:145,cy:y,r:12,fill:left[j]==="1"?"#223d6b":"white",stroke:"#223d6b"},root);
        svg("text",{x:141,y:y+5,fill:left[j]==="1"?"white":"#223d6b","font-size":13},root,left[j]);
        svg("circle",{cx:665,cy:y,r:12,fill:right[j]==="1"?"#0c7967":"white",stroke:"#0c7967"},root);
        svg("text",{x:661,y:y+5,fill:right[j]==="1"?"white":"#0c7967","font-size":13},root,right[j]);
        svg("text",{x:700,y:y+5,"font-family":"monospace"},root,`u[${step-r+j+1}]`);
        if(j>0)svg("line",{x1:158,y1:y,x2:650,y2:y-32,stroke:"#94a3b8","stroke-width":2},root);
      }
      svg("text",{x:320,y:tileHeight-4,"font-size":12,fill:"#475569"},root,"Shift matching bits; append the chosen press bit.");
    }else svg("text",{x:185,y:90},root,"No memory ports; the seam is empty-word equality.");
    svg("text",{x:820,y:70,"font-size":16,fill:"#8b3b16"},root,`target = ${a.target}`);
    svg("text",{x:820,y:100,"font-size":16,fill:"#0c7967"},root,`press = ${a.press}`);
    svg("text",{x:820,y:130,"font-size":12},root,`arc ${a.id}`);
    const lo=Math.max(0,Math.min(step-3,n-9)),hi=Math.min(n,lo+9),top=tileHeight+45;
    svg("text",{x:25,y:top,"font-size":15,"font-weight":650},root,`Threading window [${lo}, ${hi}): exact labels identify every boundary`);
    for(let i=lo;i<=hi;i++){
      const x=50+(i-lo)*100;
      svg("circle",{cx:x,cy:top+65,r:24,fill:i===step?"#dbeafe":"#f8fafc",stroke:"#334155"},root);
      svg("text",{x,y:top+69,"text-anchor":"middle","font-size":model.history_width>6?10:12,"font-family":"monospace"},root,stateName(selected.states[i]));
      svg("text",{x,y:top+110,"text-anchor":"middle","font-size":11},root,`boundary ${i}`);
      if(i<hi){const edge=model.arcs[selected.arc_ids[i]];svg("line",{x1:x+25,y1:top+65,x2:x+75,y2:top+65,stroke:i===step?"#0c7967":"#94a3b8","stroke-width":3},root);svg("text",{x:x+50,y:top+42,"text-anchor":"middle","font-size":11},root,`t${edge.target}/u${edge.press}`);}
    }
    svg("text",{x:25,y:top+160,fill:selected.closed?"#0c7967":"#a13e18","font-size":16,"font-weight":650},root,`Seam: ${stateName(selected.seed)} ${selected.closed?"=":"≠"} ${stateName(selected.terminal)} — ${selected.closed?"closed native witness":"rejected threading"}`);
    svg("text",{x:25,y:top+192,"font-size":13},root,`Move labels read along this threading: ${selected.native_word.length} selected indices. Full word and trace appear below.`);
    $("selection").textContent=selected.selection;
    $("native-word").textContent=selected.native_word.length?selected.native_word.map(i=>`press(${i})`).join(", "):"empty word";
    $("trace").textContent=PulseModel.stringify(selected);
  }
  function renderSummary(){
    if(!result)return;
    $("summary").textContent=`${result.reachable?"Reachable":"Unreachable"} · ${result.witness_count.toString()} parity selections · ${result.shortest_native_word===null?"no native word":"shortest native word: "+result.shortest_native_word.length+" presses"}`;
    $("witnesses").replaceChildren();
    if(model.mode==="zero")$("witnesses").textContent=result.selection_family+(result.obstruction?`; target site ${result.obstruction.target_index} requires unavailable color 1`:"");
    else for(const w of result.witnesses){const b=document.createElement("button");b.className="witness";b.textContent=`${stateName(w.seed)}: ${w.selection} (${w.native_word.length} presses)`;b.onclick=()=>{$("seed").value=w.seed;selected=result.traces[w.seed];step=0;draw();};$("witnesses").appendChild(b);}
    $("seams").textContent=PulseModel.stringify(result.seams);
  }
  function reach(){
    try{const desired=bounded($("target").value.trim()),initial=$("initial").value.trim()||"0".repeat(desired.length);bounded(initial);const target=PulseModel.xor(desired,initial);result=PulseModel.read(model,target);step=0;selected=null;selectionList();renderSummary();draw();message(`Reading state change ${target}. Every seed and its seam is recorded.`);}catch(e){message(e.message,true);}
  }
  function forward(){
    try{const u=bounded($("press-input").value.trim()),path=PulseModel.forward(model,u);result=PulseModel.read(model,path.target);selectionList();selected=path;step=0;renderSummary();$("target").value=selected.target;$("initial").value="";draw();message(`This selection produces ${selected.target}. Its port path closes.`);}catch(e){message(e.message,true);}
  }
  function compose(){
    try{const u=bounded($("press-input").value.trim()),v=bounded($("second-input").value.trim());const w=PulseModel.xor(u,v),a=PulseModel.forward(model,u),b=PulseModel.forward(model,v),c=PulseModel.forward(model,w);if(c.target!==PulseModel.xor(a.target,b.target))throw Error("Composition check failed.");$("press-input").value=w;forward();message(`Selections compose to ${w}; effects ${a.target} XOR ${b.target} = ${c.target}.`);}catch(e){message(e.message,true);}
  }
  for(let i=0;i<data.length;i++){const option=document.createElement("option");option.value=i;option.textContent=data[i].name;$("model").appendChild(option);}
  $("model").onchange=()=>{model=data[Number($("model").value)];overview();reach();};
  $("reach").onclick=reach;$("forward").onclick=forward;$("compose").onclick=compose;
  $("seed").onchange=()=>{if(result?.traces.length){selected=result.traces[Number($("seed").value)];step=0;draw();}};
  $("step").oninput=()=>{step=Number($("step").value);draw();};
  $("previous").onclick=()=>{step--;draw();};$("next").onclick=()=>{step++;draw();};
  $("download").onclick=()=>{if(!result)return;const blob=new Blob([PulseModel.stringify({model:model.name,result,selected})],{type:"application/json"});const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="cyclic-pulse-reading.json";a.click();URL.revokeObjectURL(url);};
  overview();reach();
})();
