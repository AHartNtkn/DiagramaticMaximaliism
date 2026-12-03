(() => {
  const D = JSON.parse(document.getElementById("checked-data").textContent);
  const id = s => document.getElementById(s);
  const scene=id("scene"), controls=id("controls"), result=id("result");
  function el(type, text, parent, cls) {
    const e=document.createElement(type); if (text!==null) e.textContent=text;
    if(cls) e.className=cls; parent.appendChild(e); return e;
  }
  function button(parent,label,fn) {const e=el("button",label,parent); e.type="button";e.onclick=fn; return e;}
  function select(parent,label,names,fn) {
    const wrap=el("label",label+" ",parent), s=el("select",null,wrap);
    names.forEach((n,i)=>s.add(new Option(n,i))); if(fn)s.onchange=()=>fn(Number(s.value)); return s;
  }
  function tile(parent,label,value,active) {
    const c=el("div",null,parent,"tile"+(active?" active":""));el("small",label,c);el("strong",value,c);
    return c;
  }
  function secondary(title) {id("secondary").hidden=false;id("secondary-title").textContent=title;return id("secondary-body");}
  function row(parent) {return el("div",null,parent,"row");}
  function table(parent,heads,rows) {
    const t=el("table",null,parent), h=el("tr",null,t);heads.forEach(v=>el("th",v,h));
    rows.forEach(items=>{const r=el("tr",null,t);items.forEach(v=>el("td",v,r));});
  }
  id("status").textContent=D.status==="INFEASIBLE"?"The requested budget is infeasible in this model.":"The construction passed the source-bound checker.";
  if(D.family==="finite" && !D.programs) {
    id("scene-title").textContent="Why the budget fails";
    if (!D.example) {result.textContent=D.states.length+" distinct states require more than "+D.bits+" bits.";return;}
    const entry=D.example, nodes=entry.proof.nodes;
    el("p","All "+D.count+" interpretations fail. Inspect one interpretation and its losing choices for "+entry.name+".",scene);
    table(scene,["Word", "Decoded source"],entry.decoder.map((s,w)=>[w.toString(2).padStart(D.bits,"0"),s<0?"unused":D.states[s]]));
    const detail=secondary("Follow the refutation");
    function show(index) {
      detail.replaceChildren();const n=nodes[index];
      el("p",n.reads+" reads and "+n.writes+" writes remain; compatible source/memory pairs: "+n.pairs.map(([s,m])=>D.states[s]+" / "+m).join(", ")+".",detail);
      if(!n.actions.length) el("p","No admissible next instruction distinguishes or correctly updates every remaining case.",detail);
      n.actions.forEach(([op,i,b,next])=>button(detail,op+" cell "+i+(op==="read"?" returning ":" ← ")+b,()=>show(next)));
      if(index!==entry.proof.root)button(detail,"Start again",()=>show(entry.proof.root));
    }
    show(entry.proof.root);return;
  }
  if(D.family==="finite") {
    let memory=BigInt(D.loader[0]);
    const bit=i=>Number((memory>>BigInt(i))&1n);
    const source=select(controls,"Load source",D.states,i=>{memory=BigInt(D.loader[i]);result.textContent="Loaded "+D.states[i]+".";draw([]);});
    function draw(touched) {
      scene.replaceChildren();
      el("p","Represented source: "+D.states[D.decoder[Number(memory)]],row(scene));
      for(let i=0;i<D.bits;i++)tile(scene,"Cell "+i,bit(i),touched.includes(i));
      if(!D.bits)el("p","Empty memory word",scene);
    }
    const commands=[...D.programs.query.map(r=>["Query",...r]),...D.programs.update.map(r=>["Edit",...r])];
    if(commands.length) {
      const choose=select(controls,"Routine",commands.map(([op,n])=>op+" "+n));
      button(controls,"Run",()=>{
        const [kind,name,program]=commands[Number(choose.value)];let node=program;
        const trace=[], touched=[];
        while(node[0]==="read" || node[0]==="write") {
          const i=node[1];touched.push(i);
          if(node[0]==="read") {const b=bit(i);trace.push("Read cell "+i+" → "+b);node=node[2+b];}
          else {const b=node[2],mask=1n<<BigInt(i);memory=b?(memory|mask):(memory & ~mask);trace.push("Write cell "+i+" ← "+b);node=node[3];}
        }
        const state=D.states[D.decoder[Number(memory)]];
        source.value=String(D.decoder[Number(memory)]); draw(touched);
        result.textContent=[kind+" "+name,...trace,node[0]==="return"?"Answer: "+node[1]:"Represented source: "+state].join("\n");
      });
    }
    table(secondary("Memory interpretation"),["Word (high bit first)","Source"],D.decoder.map((s,w)=>[D.bits?w.toString(2).padStart(D.bits,"0"):"empty",s===-1?"unused":D.states[s]]));
    draw([]);return;
  }
  if(D.family==="parity") {
    if(!D.witness) {
      id("scene-title").textContent="Why the budget fails";
      el("p",D.proof==="information-counting"?"The prefix answers distinguish every input word. At least "+D.n+" mutable bits are needed.":"The complete tree search excludes every interval-summary design at these budgets.",scene);
      if(D.frontier.length)table(secondary("Attainable query/edit frontier"),["Worst query reads","Worst edit writes"],D.frontier);
      return;
    }
    const w=D.witness, bits=Array(D.n).fill(0);
    const prefix=(a,b)=>bits.slice(a,b).reduce((v,k)=>v^k,0);
    const menu=select(controls,"Position",bits.map((_,i)=>String(i+1)));
    function draw(route) {
      scene.replaceChildren();
      const source=D.presentation==="raw-bits"?bits:bits.map((_,i)=>prefix(0,i+1));
      el("p",(D.presentation==="raw-bits"?"Raw bits: ":"Cumulative parities: ")+source.join(" "),row(scene));
      w.edges.forEach(([a,b],i)=>tile(scene,"Cell "+i+" · ["+(a+1)+", "+b+"]",prefix(a,b),route.includes(i)));
    }
    button(controls,"Read prefix",()=>{const i=Number(menu.value),r=w.query_routes[i];
      draw(r);result.textContent="Inspect "+r.map(j=>"cell "+j).join(", ")+". XOR = "+r.reduce((v,j)=>v^prefix(...w.edges[j]),0)+".";});
    button(controls,"Flip bit",()=>{const i=Number(menu.value);bits[i]^=1;const r=w.edit_routes[i];
      draw(r);result.textContent="Flip source bit "+(i+1)+". Toggle "+r.map(j=>"cell "+j).join(", ")+".";});
    const ledger=secondary("Checked resource costs");
    el("h3","Using the stored display",ledger);
    table(ledger,["Measure","Count"],Object.entries(w.resources).map(([k,v])=>[k.replaceAll("_"," "),v]));
    el("h3","Loading from "+D.presentation,ledger);
    table(ledger,["Measure","Count"],Object.entries(w.loading).map(([k,v])=>[k.replaceAll("_"," "),v]));
    el("h3","Maintaining the source encoding",ledger);
    table(ledger,["Flipped bit","Source bit inspections","Source bit writes"],
      bits.map((_,i)=>[i+1,w.source_sustaining_bit_inspections[i],w.source_sustaining_bit_writes[i]]));
    draw([]);return;
  }
  if(D.family==="automaton") {
    let current=D.start,history="";
    function draw() {
      scene.replaceChildren();el("p","Word: "+JSON.stringify(history),row(scene));
      tile(scene,"Monitor state",current,true);tile(scene,"Avoids forbidden factors",D.accepting[current]?"yes":"no",false);
      const r=row(scene);D.alphabet.forEach((a,i)=>button(r,"Append "+JSON.stringify(a)+" → "+D.transition[current][i],()=>{history+=a;current=D.transition[current][i];draw();}));
    }
    button(controls,"Start over",()=>{current=D.start;history="";draw();});
    result.textContent=D.minimum+" persistent states are necessary. Forbidden factors: "+D.forbidden.map(v=>JSON.stringify(v)).join(", ")+
      (D.budget!==null?" · supplied budget: "+D.budget:"")+".";
    const container=secondary("Distinguish two histories");
    if(D.distinguishing_suffixes.length) {
      const box=el("p",null,container);
      const show=i=>{const [a,b,s]=D.distinguishing_suffixes[i];
        const run=k=>Array.from(s).reduce((p,x)=>D.transition[p][D.alphabet.indexOf(x)],k);
        box.textContent=JSON.stringify(D.histories[a])+" and "+JSON.stringify(D.histories[b])+" are separated by suffix "+
          JSON.stringify(s)+". The two extended histories "+(D.accepting[run(a)]?"avoid / contain":"contain / avoid")+" a forbidden factor.";};
      select(container,"State pair",D.distinguishing_suffixes.map(([a,b])=>a+" and "+b),show);show(0);
    } else el("p","One state suffices for every history.",container);
    draw();return;
  }
  const selected=new Set(), lower=new Map(),upper=new Map();
  D.chains.flat().forEach(v=>{lower.set(v,[]);upper.set(v,[]);});
  D.order.forEach(([a,b])=>{lower.get(b).push(a);upper.get(a).push(b);});
  function toggle(item) {
    const removing=selected.has(item), stack=[item], visited=new Set();
    while(stack.length){const v=stack.pop();if(visited.has(v))continue;visited.add(v);
      if(removing)selected.delete(v);else selected.add(v);stack.push(...(removing?upper:lower).get(v));}
    draw();
  }
  function draw() {
    scene.replaceChildren();
    D.chains.forEach((chain,i)=>{const line=row(scene);el("b","Chain "+(i+1),line);
      chain.forEach(x=>{const b=button(line,x,()=>toggle(x));b.classList.toggle("filled",selected.has(x));b.setAttribute("aria-pressed",selected.has(x));});});
    const cuts=D.chains.map(c=>c.filter(x=>selected.has(x)).length);
    const source=D.coordinates.find(([,v])=>v.every((a,i)=>a===cuts[i]));
    result.textContent="Cuts: ("+cuts.join(", ")+"). Ideal: {"+Array.from(selected).join(", ")+"}."+(source?" Source label: "+source[0]+".":"");
  }
  el("p","Minimum dimension: "+D.dimension+". The elements {"+D.antichain.join(", ")+"} are pairwise incomparable.",secondary("Dimension certificate"));
  draw();
})();
