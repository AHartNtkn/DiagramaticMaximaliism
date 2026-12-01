/* DOM/SVG rendering. Semantic selection is delegated to tested Q65.view. */
(function () {
  'use strict';
  const data = JSON.parse(document.getElementById('q65-data').textContent);
  const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg';
  let world = 'mll', record, step = 0, peak = 0, switching = {}, selected = null;
  const positions = new Map();
  const titles = {'mll_connected_cycle':'Connected switching with a cycle','mll_separated':'A disconnected switching',
    'mll_subtle':'One good switching, one bad switching','mll_axiom_cut':'Axiom cut',
    'mll_principal':'Tensor/par cut elimination','mll_independent':'Independent cuts',
    'mll_nonplanar':'Correct net with a K3,3 minor','sharing-shared':'One redex used twice',
    'sharing-copied':'Two distinct redex vertices','sharing-first-order':'Unshare a constructor',
    'sharing-capture':'Binding across a beta step','sharing-copy-beta':'Copy a redex, then reduce',
    'word-join':'Joining word overlaps','word-mutation':'One-character nonconfluent mutation',
    'path-join':'Port-path confluence','term-join':'First-order term overlaps'};
  const label = r => Object.hasOwn(titles,r.name) ? titles[r.name] : r.name;
  function svgEl(tag, attrs = {}, text) {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function text(svg, x, y, content, cls = '', anchor = 'middle') {
    svg.append(svgEl('text', {x, y, class: cls, 'text-anchor': anchor}, content));
  }
  function setup(svg, height = 360) {
    svg.replaceChildren();
    const width = Math.max(280, Math.floor(svg.parentElement.clientWidth));
    svg.setAttribute('viewBox', `0 0 ${width} ${height}`); svg.style.height = height + 'px';
    return {width, height};
  }
  function pretty(term) {
    if (term === null) return '∅';
    if (typeof term === 'string') return JSON.stringify(term);
    if (Array.isArray(term)) {
      if (term[0] === 'var') return '#' + term[1];
      if (term[0] === 'lam') return '(λ. ' + pretty(term[2]) + ')';
      if (term[0] === 'app') return '(' + pretty(term[1]) + ' ' + pretty(term[2]) + ')';
      return term[1] + (term[2].length ? '(' + term[2].map(pretty).join(', ') + ')' : '');
    }
    if (Object.hasOwn(term, 'var')) return '?' + JSON.stringify(term.var);
    return JSON.stringify(term.fun) + '(' + term.args.map(pretty).join(', ') + ')';
  }
  function sceneLayout(nodes, edges, width, height, roots, mode) {
    const result = new Map(), ids = nodes.map(n => n.id);
    if (mode === 'circle') {
      ids.forEach((id, i) => {
        const angle = 2 * Math.PI * i / ids.length - Math.PI / 2;
        result.set(id, {x: width/2 + (width/2-56)*Math.cos(angle),
          y:height/2+(height/2-52)*Math.sin(angle)});
      });
      return result;
    }
    // A DFS forest assigns disjoint horizontal intervals to sibling subtrees.
    // Cross-links of a cyclic graph remain visible, but have no planarity guarantee.
    const adjacency = new Map(ids.map(id=>[id,[]]));
    for (const e of edges) if (!e.binder && !e.inactive) {
      adjacency.get(e.u).push(e.v);
      if (!roots) adjacency.get(e.v).push(e.u);
    }
    const visited=new Set(), placements=new Map();
    let leaves=0, maxDepth=0;
    function place(id,depth) {
      visited.add(id); maxDepth=Math.max(maxDepth,depth);
      const start=leaves;
      for (const child of adjacency.get(id)) if(!visited.has(child)) place(child,depth+1);
      if(start===leaves) leaves++;
      placements.set(id,{column:(start+leaves-1)/2,depth});
    }
    for(const id of [...(roots||[]),...ids]) if(!visited.has(id)) place(id,0);
    for(const [id,p] of placements) result.set(id,{
      x:leaves<2?width/2:35+p.column*(width-70)/(leaves-1),
      y:maxDepth===0?height/2:42+p.depth*(height-90)/maxDepth
    });
    return result;
  }
  function marker(svg,id,color) {
    const defs=svgEl('defs'), m=svgEl('marker',{id,viewBox:'0 0 10 10',refX:9,refY:5,
      markerWidth:6,markerHeight:6,orient:'auto-start-reverse'});
    m.append(svgEl('path',{d:'M 0 1 L 10 5 L 0 9 z',fill:color}));defs.append(m);svg.append(defs);
    return 'url(#'+id+')';
  }
  function edgeAttrs(e) {
    return {'data-edge-id':e.id,'data-source':e.u,'data-target':e.v,'data-active':String(!e.inactive),
      class:'edge '+(e.binder?'binder ':'')+(e.cut?'cut ':'')+(e.inactive?'inactive ':'')+(e.highlight?'witness ':'')};
  }
  function drawScene(svg, nodes, edges, options = {}) {
    const height = options.height || Math.max(330, Math.min(850,nodes.length*24));
    const {width}=setup(svg,height),mode=options.mode||'layered';
    if(mode==='strips'){drawStrips(svg,nodes,edges,width);return;}
    const key=JSON.stringify([record.name,step,svg.id,mode]);
    const base=sceneLayout(nodes,edges,width,height,options.roots,mode);
    const points=new Map(nodes.map(n=>[n.id,positions.get(key+':'+n.id)||base.get(n.id)]));
    const binderArrow=marker(svg,svg.id+'-binder-arrow','var(--gold)');
    const bundles=new Map(), updates=new Map(nodes.map(n=>[n.id,[]]));
    for(const e of edges){
      const pair=JSON.stringify([e.u,e.v].sort());
      if(!bundles.has(pair))bundles.set(pair,[]);
      bundles.get(pair).push(e);
    }
    for(const bundle of bundles.values()) bundle.forEach((e,index)=>{
      const line=svgEl('path',edgeAttrs(e));svg.append(line);
      if(e.binder)line.setAttribute('marker-end',binderArrow);
      const label=options.edgeLabels||e.label!==undefined?svgEl('text',
        {class:'minor edge-label','text-anchor':'middle'},e.label===undefined?e.id:e.label):null;
      if(label)svg.append(label);
      function paint(){
        const a=points.get(e.u), b=points.get(e.v);
        const dx=b.x-a.x,dy=b.y-a.y,len=Math.hypot(dx,dy)||1;
        const orientation=e.u<e.v?1:-1;
        const shift=bundle.length===1?(e.binder?33:0):(index-(bundle.length-1)/2)*42;
        const cx=(a.x+b.x)/2-orientation*dy/len*shift,cy=(a.y+b.y)/2+orientation*dx/len*shift;
        if(e.u===e.v){
          const radius=34+index*20;
          line.setAttribute('d',`M${a.x-10},${a.y-15} C${a.x-radius},${a.y-radius*2} ${a.x+radius},${a.y-radius*2} ${a.x+10},${a.y-15}`);
          if(label){label.setAttribute('x',a.x);label.setAttribute('y',a.y-radius);}
        }else{
          // End pointers at the visible boundary of the binder glyph.
          const ex=b.x-cx,ey=b.y-cy,tail=Math.hypot(ex,ey)||1;
          const bx=e.binder?b.x-19*ex/tail:b.x,by=e.binder?b.y-19*ey/tail:b.y;
          line.setAttribute('d',`M${a.x},${a.y} Q${cx},${cy} ${bx},${by}`);
          if(label){label.setAttribute('x',(a.x+2*cx+bx)/4);label.setAttribute('y',(a.y+2*cy+by)/4-5);}
        }
      }
      updates.get(e.u).push(paint);if(e.v!==e.u)updates.get(e.v).push(paint);paint();
    });
    for(const node of nodes){
      const origin=points.get(node.id),source=node.source||node.id;
      const group=svgEl('g',{'data-node':node.id,'data-source-vertex':source,role:'button','aria-label':node.label+'; '+node.id});
      group.append(svgEl('circle',{cx:origin.x,cy:origin.y,r:19,class:'node '+(selected===source?'selected':'')}));
      group.append(svgEl('text',{x:origin.x,y:origin.y+4,'text-anchor':'middle'},node.label));
      group.append(svgEl('text',{x:origin.x,y:origin.y+36,'text-anchor':'middle',class:'minor'},node.id));
      if(node.fan>1){
        group.append(svgEl('circle',{cx:origin.x+20,cy:origin.y-17,r:9,class:'junction'}));
        group.append(svgEl('text',{x:origin.x+20,y:origin.y-13,'text-anchor':'middle'},String(node.fan)));
      }
      group.addEventListener('click',()=>{selected=source;render();});
      let drag=null;
      group.addEventListener('pointerdown',ev=>{
        const start=points.get(node.id);drag={x:ev.clientX,y:ev.clientY,start};
        group.setPointerCapture(ev.pointerId);ev.preventDefault();
      });
      group.addEventListener('pointermove',ev=>{
        if(!drag)return;const rect=svg.getBoundingClientRect();
        const at={x:Math.max(25,Math.min(width-25,drag.start.x+(ev.clientX-drag.x)*width/rect.width)),
          y:Math.max(25,Math.min(height-40,drag.start.y+(ev.clientY-drag.y)*height/rect.height))};
        points.set(node.id,at);positions.set(key+':'+node.id,at);
        group.setAttribute('transform',`translate(${at.x-origin.x},${at.y-origin.y})`);
        for(const update of updates.get(node.id))update();
      });
      group.addEventListener('pointerup',()=>{drag=null;});
      group.addEventListener('pointercancel',()=>{drag=null;});
      svg.append(group);
    }
  }
  function drawStrips(svg,nodes,edges,width){
    const incident=new Set(edges.flatMap(e=>[e.u,e.v])),isolates=nodes.filter(n=>!incident.has(n.id));
    setup(svg,Math.max(240,(edges.length+isolates.length)*48+56));
    const arrow=marker(svg,svg.id+'-strip-arrow','var(--gold)');
    const labels=new Map(nodes.map(n=>[n.id,n.label]));
    text(svg,width/2,22,'Equal endpoint IDs specify the gluing','minor');
    edges.forEach((e,i)=>{
      const y=54+i*48;
      const line=svgEl('path',{...edgeAttrs(e),d:`M45,${y} L${width-45},${y}`});
      if(e.binder)line.setAttribute('marker-end',arrow);svg.append(line);
      for(const [id,x] of [[e.u,45],[e.v,width-45]]){
        svg.append(svgEl('circle',{cx:x,cy:y,r:4,class:'junction','data-source-vertex':id}));
        text(svg,x,y-10,labels.get(id)+' · '+id,'minor');
      }
      text(svg,width/2,y+17,e.id,'minor');
    });
    isolates.forEach((n,i)=>text(svg,width/2,54+(i+edges.length)*48,n.id+' · '+n.label+' (isolated)'));
  }
  function spatialSegment(svg, coordinates, attributes){
    const segment=svgEl('line',{...coordinates,...attributes,'data-spatial-ink':'true'});
    segment.style.strokeDasharray='none';
    svg.append(segment);
    return segment;
  }
  function drawCycle(svg,w,edges){
    const ids=[...w.vertices,w.vertices[0]],byId=new Map(edges.map(e=>[e.id,e]));
    const {width}=setup(svg,78*ids.length+35),x=Math.floor(width*.27);
    text(svg,width/2,20,'Split-vertex path','minor');
    for(let i=0;i<w.edges.length;i++){
      const e=byId.get(w.edges[i]),y=50+78*i;
      spatialSegment(svg,{x1:x,y1:y,x2:x,y2:y+78},{
        ...edgeAttrs(e),'data-path-from':ids[i],'data-path-to':ids[i+1]});
      text(svg,x+14,y+44,e.id,'minor','start');
    }
    ids.forEach((id,i)=>{
      const y=50+78*i,terminal=i===0||i===ids.length-1;
      spatialSegment(svg,{x1:x-7,y1:y,x2:x+7,y2:y},{class:'edge witness',
        'data-node':id,'data-source-vertex':id,'data-spatial-junction':i,
        'data-terminal':terminal?(i===0?'start':'end'):'internal'});
      text(svg,x+14,y+4,id+(terminal?' · same split vertex':''),'','start');
    });
  }
  function drawSeparation(svg,w,edges){
    const side=new Set(w.vertices),height=48*edges.length+84;
    const {width}=setup(svg,height),zero=Math.floor(width/2),unit=Math.floor(width/6);
    // This affine image of {-2,-1,0,1,2} preserves all proper interior intersections.
    const x=slot=>zero+slot*unit;
    text(svg,x(-1.5),19,'Selected side','minor');text(svg,x(1.5),19,'Complement','minor');
    spatialSegment(svg,{x1:zero,y1:33,x2:zero,y2:height-18},{class:'probe','data-spatial-probe':'true'});
    edges.forEach((e,i)=>{
      const a=side.has(e.u),b=side.has(e.v),y=56+48*i;
      const [u,v]=a===b?(a?[-2,-1]:[1,2]):[a?-1:1,b?-1:1];
      spatialSegment(svg,{x1:x(u),y1:y,x2:x(v),y2:y},edgeAttrs(e));
      for(const [end,slot,id] of [[0,u,e.u],[1,v,e.v]]){
        svg.append(svgEl('text',{x:x(slot),y:y-7,'text-anchor':'middle',class:'minor',
          'data-row-edge':e.id,'data-row-end':end,'data-source-vertex':id},id));
      }
      text(svg,(x(u)+x(v))/2,y+16,e.id,'minor');
    });
  }
  function mllRender(v) {
    const s=record.certificate.states[step], w=record.certificate.witness;
    $('first-title').textContent='Selected switching';$('second-title').textContent='Obstruction or next local rewrite';
    const nodes=v.nodes.map(id=>({id,label:s.nodes[id].op==='atom'?s.nodes[id].name+(s.nodes[id].pol==='-'?'⁻':'⁺'):
      s.nodes[id].op==='tensor'?'⊗':'⅋'}));
    const highlight=new Set(v.highlight ? v.highlight.edges:[]);
    const edges=v.edges.map(e=>({...e,cut:e.id.startsWith('cut:'),highlight:highlight.has(e.id)}));
    const overlay=$('all-premises').checked, displayEdges=[...edges];
    if(overlay)for(const [id,selectedSide] of Object.entries(v.switching)){
      const other=selectedSide==='L'?'R':'L';
      displayEdges.push({id:'prem:'+id+':'+other,u:id,v:s.nodes[id][other==='L'?'left':'right'],inactive:true});
    }
    drawScene($('first'),nodes,displayEdges,{mode:$('layout').value});
    const bad=!v.diagnostic.connected||!v.diagnostic.acyclic;
    $('status').className='status'+(bad?' bad':'');
    $('status').replaceChildren(); const strong=document.createElement('strong');
    strong.textContent=bad?'This switching fails. ':'This switching is a tree. ';$('status').append(strong,
      `${v.nodes.length} vertices · ${v.edges.length} active edges · ${v.diagnostic.components.length} connected class(es). `+
      (record.certificate.status==='valid'?'All switchings were checked.':'One good switching does not certify the proof structure.'));
    $('first-note').textContent='Drag vertices to change the layout. Dotted premise edges, when shown, are inactive. The ⅋ buttons select the active premise.';
    if(v.highlight) {
      const wt=v.highlight;
      if(wt.kind==='cycle')drawCycle($('second'),wt,edges);
      else drawSeparation($('second'),wt,edges);
      $('second-note').textContent=wt.kind==='cycle'?`Shortest switched cycle: ${wt.edges.length} edges. The highlighted path joins two marks for source vertex ${wt.vertices[0]}.`:
        `Minimum separated side: ${wt.vertices.length} vertices. Each horizontal row is one active edge. Its endpoint IDs give its incidence. No segment pair crosses properly.`;
    } else {
      const next=record.certificate.steps[step];
      const nextIds=new Set(next ? next.rule==='principal'?[next.tensor,next.par]:next.removed.concat(next.replacement):[]);
      drawScene($('second'),nodes.map(n=>({...n})),edges.map(e=>({...e,highlight:nextIds.has(e.u)&&nextIds.has(e.v)})),{mode:'circle'});
      $('second-note').textContent=next?`Next: ${next.rule} reduction at cut ${next.cut}. The external formula interface is preserved.`:
        w?'Use “Show obstruction” to select the certified bad switching.':'Cut-free. This view shows the active switching edges.';
    }
    $('detail').textContent='Cycle and separation are checked on the selected undirected graph. Marked strips use explicit endpoint identifications; their disconnected drawing alone is not a DR test.';
  }
  function sharingRender(v) {
    $('first-title').textContent='Stored graph: one vertex per ID';$('second-title').textContent='Tree unfolding: one vertex per path';
    const counts=new Map(Object.keys(v.nodes).map(k=>[k,0]));for(const n of Object.values(v.nodes))for(const t of n.ports)counts.set(t,counts.get(t)+1);
    const nlabel=n=>n.op==='ctor'?n.name:n.op==='lam'?'λ':n.op==='app'?'@':'var';
    const nodes=Object.entries(v.nodes).map(([id,n])=>({id,label:nlabel(n),fan:counts.get(id)})), edges=[];
    for(const [id,n] of Object.entries(v.nodes)) {
      n.ports.forEach((t,i)=>edges.push({id:id+':'+i,u:id,v:t,label:String(i)}));
      if(n.op==='var')edges.push({id:id+':binder',u:id,v:n.binder,binder:true});
    }
    drawScene($('first'),nodes,edges,{roots:[v.root],mode:$('layout').value});
    const tn=[],te=[];
    function walk(id,path,binders) {
      const n=v.nodes[id];tn.push({id:path,label:nlabel(n),source:id});
      const env=new Map(binders);if(n.op==='lam')env.set(id,path);
      if(n.op==='var')te.push({id:path+':binder',u:path,v:env.get(n.binder),binder:true});
      n.ports.forEach((t,i)=>{const next=path+'.'+i;te.push({id:next,u:path,v:next,label:String(i)});walk(t,next,env);});
    }
    walk(v.root,'ε',new Map());drawScene($('second'),tn,te,{roots:['ε'],mode:'layered'});
    $('status').className='status';$('status').textContent=`${nodes.length} stored vertices · ${tn.length} unfolded vertices. `+
      (v.next?`Next gesture: ${v.next.move.op} at ${v.next.move.at}.`:'End of the certified trace.');
    $('first-note').textContent='A small numbered junction marks fan-out. Select a vertex to highlight every tree path referring to it.';
    $('second-note').textContent='Dashed arrows point to lambda binders. #0 denotes the nearest binder in the exact tree text.';
    $('detail').textContent=pretty(v.tree)+(v.next?' · '+(v.next.move.op==='copy'?'Copy preserves this unfolding.':
      `This beta gesture contracts ${v.next.sites} tree redex(es).`):'');
    const claims=(data.comparisons||[]).filter(c=>c.left===record.name||c.right===record.name);
    if(claims.length){
      const box=$('comparison');box.classList.remove('hidden');box.replaceChildren();
      for(const c of claims){
        const row=document.createElement('p');
        row.textContent=JSON.stringify(c.left)+' ↔ '+JSON.stringify(c.right)+
          ' · Equal initial unfoldings: '+c.same_unfolding+
          ' · Equal final beta-normal forms: '+(c.same_normal_form===null?'undetermined':c.same_normal_form)+
          ' · Isomorphic initial graphs: '+c.isomorphic;
        box.append(row);
      }
    }
  }
  function linesFor(value,width,advance=8){
    const chars=Array.from(value),limit=Math.max(3,Math.floor(width/advance));
    const lines=[];
    for(let k=0;k<chars.length;k+=limit)lines.push(chars.slice(k,k+limit).join(''));
    return lines.length?lines:[''];
  }
  function termBlock(svg,x,y,lines,css='state-term'){
    lines.forEach((line,i)=>text(svg,x,y+i*17,line,css));
  }
  function rewriteRender(v){
    $('first-title').textContent='Critical peak and its rewrite steps';
    $('second-title').textContent='Current branch states';
    const first=$('first'),second=$('second');
    const {width:w}=setup(first,270),{width:sw}=setup(second,270);
    if(!v.count){
      text(first,w/2,110,'No critical overlaps');text(second,sw/2,110,'Empty overlap catalogue');
    }else{
      const p=record.certificate.peaks[v.peak],arms=['left','right'].map(arm=>
        [p[arm],...p[arm+'_steps'].slice(0,v.step)]);
      const sourceLines=linesFor(pretty(v.source),w-32);
      const labels=arms.map(arm=>arm.map(s=>linesFor(pretty(s.after),w*.44)));
      const rules=arms.map(arm=>arm.map(s=>linesFor(JSON.stringify(s.rule)+' @ '+JSON.stringify(s.position),w*.43,7)));
      const depth=Math.max(...arms.map(arm=>arm.length)),rows=[];
      let bottom=36+17*sourceLines.length;
      for(let i=0;i<depth;i++){
        const edgeRows=Math.max(...rules.map(arm=>arm[i]?.length||0));
        const tagRows=Math.max(...labels.map(arm=>arm[i]?.length||0));
        const top=bottom+46+edgeRows*14;
        rows.push({start:bottom+3,top});bottom=top+17*tagRows;
      }
      setup(first,bottom+76);
      const arrow=marker(first,'rewrite-arrow','var(--muted)');
      text(first,w/2,17,'Common source','minor');termBlock(first,w/2,36,sourceLines);
      const xcol=[w*.25,w*.75];
      arms.forEach((arm,side)=>arm.forEach((s,i)=>{
        const x=xcol[side],{start,top}=rows[i],dest=top-15;
        const sx=i===0?w/2:x, sy=i===0?start:rows[i-1].top+17*labels[side][i-1].length+3;
        const path=svgEl('path',{class:'edge','marker-end':arrow,
          d:`M${sx},${sy} C${x},${sy+12} ${x},${dest-12} ${x},${dest}`,
          'data-rewrite-step':JSON.stringify(s),'data-arm':side?'right':'left','data-depth':i+1});
        first.append(path);
        rules[side][i].forEach((line,j)=>text(first,x,start+18+14*j,line,'minor edge-label'));
        termBlock(first,x,top,labels[side][i]);
      }));
      const end=v.step===Math.max(p.left_steps.length,p.right_steps.length);
      if(end&&v.outcome==='join'){
        const upper=arms.map((arm,j)=>rows[arm.length-1].top+17*labels[j].at(-1).length+3);
        const y=bottom+20;
        first.append(svgEl('path',{class:'equality',fill:'none','data-relation':'structural-equality',
          d:`M${xcol[0]},${upper[0]} V${y} H${xcol[1]} V${upper[1]}`}));
        text(first,w/2,y+23,'≡  identical endpoint','minor');
      }else if(end&&v.outcome==='disjoint'){
        text(first,w/2,bottom+30,'Distinct normal forms','minor');
      }
      const leftLines=linesFor(pretty(v.left),sw-32),rightLines=linesFor(pretty(v.right),sw-32);
      const ry=88+17*leftLines.length;
      setup(second,Math.max(235,ry+52+17*rightLines.length));
      text(second,sw/2,25,'Left branch','minor');termBlock(second,sw/2,48,leftLines);
      text(second,sw/2,ry,'Right branch','minor');termBlock(second,sw/2,ry+23,rightLines);
    }
    $('status').className='status'+(v.status==='nonconfluent'?' bad':'');
    $('status').textContent=`System: ${v.status}. Complete catalogue: ${v.count} critical peak(s). `+
      (v.count?`Selected peak: ${v.peak+1}; certificate: ${v.outcome}.`:'');
    $('first-note').textContent='Each arrow is one rule application. Its label gives the rule ID and redex position. The dotted bracket identifies equal endpoints.';
    $('second-note').textContent=v.outcome==='disjoint'?'The checker established both normality and disjoint complete descendant sets.':
      'Advance the branches to inspect each certified continuation.';
    $('detail').textContent=record.input.domain==='path'?
      'Each quoted word is the canonical code for a directed path from source to sink. Vertex IDs are quotiented by label- and boundary-preserving isomorphism.':
      record.input.domain==='term'?'Child-port paths are zero based. ? marks a variable. Quoted function names are followed by their ordered arguments.':
      'Word offsets count Unicode code points from zero. An empty quoted word denotes the empty sequence.';
    $('rules').replaceChildren();for(const rule of record.input.rules){
      const e=document.createElement('span');e.textContent=JSON.stringify(rule.id)+': '+pretty(rule.lhs)+' → '+pretty(rule.rhs);$('rules').append(e);
    }
  }
  function render() {
    try {
      const v=Q65.view(record,{step,peak,switching});
      $('comparison').classList.add('hidden');$('rules').replaceChildren();$('switches').replaceChildren();
      const max=world==='rewrite'?(v.count?Math.max(record.certificate.peaks[peak].left_steps.length,
        record.certificate.peaks[peak].right_steps.length):0):record.certificate.states.length-1;
      $('prev').disabled=step===0;$('next').disabled=step>=max;$('step-label').textContent=`State ${step} of ${max}`;
      $('next').textContent=world==='sharing'&&v.next?'Apply '+v.next.move.op:world==='rewrite'?'Advance both branches':'Next reduction';
      $('layout-label').classList.toggle('hidden',world==='rewrite');$('all-premises-label').classList.toggle('hidden',world!=='mll');$('peak-label').classList.toggle('hidden',world!=='rewrite');
      const hasWitness=world==='mll'?!!record.certificate.witness:world==='rewrite'&&record.certificate.witness!==null;
      $('obstruction').classList.toggle('hidden',!hasWitness);
      if(world==='mll'){
        for(const [id,side]of Object.entries(v.switching)){const button=document.createElement('button');button.textContent=`⅋ ${id}: ${side}`;
          button.setAttribute('aria-label',`Switch par ${id}; current side ${side}`);button.onclick=()=>{switching={...v.switching,[id]:side==='L'?'R':'L'};render();};$('switches').append(button);}
        mllRender(v);
      }else if(world==='sharing')sharingRender(v);else rewriteRender(v);
      $('state').textContent=JSON.stringify(v,null,2);
      window.Q65InspectorState={record:record.name,controls:{step,peak,switching:Q65.copy(switching)},view:v};
    } catch(e){$('status').className='status error';$('status').textContent=e.message;throw e;}
  }
  function selectRecord() {
    record=data.records.find(r=>r.name===$('example').value);step=0;peak=0;switching={};selected=null;
    $('peak').replaceChildren();if(world==='rewrite')record.certificate.peaks.forEach((p,i)=>{const o=document.createElement('option');
      o.value=String(i);o.textContent=`${i+1}: ${p.outer} / ${p.inner} · ${p.outcome}`;$('peak').append(o);});
    render();
  }
  function selectWorld(w) {
    world=w;document.querySelectorAll('[data-world]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.world===world)));
    $('example').replaceChildren();for(const r of data.records.filter(r=>r.kind===world)){const o=document.createElement('option');o.value=r.name;o.textContent=label(r);$('example').append(o);}selectRecord();
  }
  document.querySelectorAll('[data-world]').forEach(b=>b.onclick=()=>selectWorld(b.dataset.world));
  $('all-premises').onchange=render;$('example').onchange=selectRecord;$('layout').onchange=render;$('peak').onchange=()=>{peak=Number($('peak').value);step=0;render();};
  $('prev').onclick=()=>{step--;switching={};render();};$('next').onclick=()=>{step++;switching={};render();};
  $('reset').onclick=()=>{positions.clear();render();};
  $('obstruction').onclick=()=>{step=0;if(world==='mll')switching=Q65.copy(record.certificate.witness.switching);
    else {peak=record.certificate.witness;$('peak').value=String(peak);}render();};
  let resize;window.addEventListener('resize',()=>{clearTimeout(resize);resize=setTimeout(render,80);});
  const kinds=new Set(data.records.map(r=>r.kind));
  for(const tab of document.querySelectorAll('[data-world]'))tab.hidden=!kinds.has(tab.dataset.world);
  selectWorld(['mll','sharing','rewrite'].find(k=>kinds.has(k)));
})();
