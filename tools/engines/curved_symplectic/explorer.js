'use strict';
(() => {
  // Rational strings are the exact public state. BigInts provide every arithmetic operation.
  const frac = x => { const [n,d='1'] = x.split('/'); return [BigInt(n), BigInt(d)]; };
  function reduced(n,d) {
    if (d === 0n) throw new Error('zero denominator');
    if (d < 0n) { n=-n; d=-d; }
    let a=n<0n ? -n : n, b=d;
    while (b) [a,b]=[b,a%b];
    n/=a; d/=a;
    return d === 1n ? String(n) : String(n)+'/'+String(d);
  }
  function sum(x,y) { const [a,b]=frac(x), [c,d]=frac(y); return reduced(a*d+b*c,b*d); }
  function neg(x) { const [n,d]=frac(x); return reduced(-n,d); }
  const sub = (x,y) => sum(x,neg(y));
  function mul(x,y) { const [a,b]=frac(x), [c,d]=frac(y); return reduced(a*c,b*d); }
  function div(x,y) { const [a,b]=frac(x), [c,d]=frac(y); return reduced(a*d,b*c); }
  function cmp(x,y) { const [a,b]=frac(x), [c,d]=frac(y), delta=a*d-b*c; return delta<0n ? -1 : delta>0n ? 1 : 0; }
  function mod2(x) { const [n,d]=frac(x), m=2n*d; return reduced(((n%m)+m)%m,d); }
  const total = xs => xs.reduce(sum,'0');
  const edgeKey = (a,b) => JSON.stringify(a<b ? [a,b] : [b,a]);
  // For each crossed primal edge a→b, the dual 2-chain coefficients of its
  // endpoint cells must satisfy c(b)-c(a)=signed flow. Boundary cells have
  // coefficient zero. A consistent potential is equivalent to a bounding chain.
  function nonzeroHomology(vertices,edges,boundary,crossings) {
    const signed=new Map(), neighbors=new Map(vertices.map(v=>[v,[]]));
    for(const {edge:[a,b]} of crossings) {
      const key=edgeKey(a,b);
      signed.set(key,(signed.get(key)||0n)+(a<b?1n:-1n));
    }
    for(const key of edges.keys()) {
      const [a,b]=JSON.parse(key), d=signed.get(key)||0n;
      neighbors.get(a).push([b,d]); neighbors.get(b).push([a,-d]);
    }
    const start=boundary.size?boundary.values().next().value:vertices[0];
    const coeff=new Map([[start,0n]]), queue=[start];
    for(let i=0;i<queue.length;i++) {
      const a=queue[i];
      for(const [b,d] of neighbors.get(a)) {
        const v=coeff.get(a)+d;
        if(boundary.has(b)&&v!==0n) return true;
        if(coeff.has(b)) { if(coeff.get(b)!==v) return true; }
        else { coeff.set(b,v); queue.push(b); }
      }
    }
    return false;
  }
  function mesh(source) {
    const edges=new Map(), incident=new Map(source.vertices.map(id => [id,[]]));
    const faces=new Map(source.faces.map(f => [f.id,f])), directions=new Map();
    for (const f of source.faces) {
      const ds=['0'];
      for(let i=0;i<f.vertices.length;i++) {
        const a=f.vertices[i], b=f.vertices[(i+1)%f.vertices.length], key=edgeKey(a,b);
        if (!edges.has(key)) edges.set(key,[]);
        edges.get(key).push({f,i,a,b});
        incident.get(a).push({f,i});
        if(i) ds.push(sum(ds[i-1],sub('1',f.angles[i])));
      }
      directions.set(f.id,ds);
    }
    const boundary=new Set();
    let boundaryEdges=0;
    const neighbors=new Map(source.faces.map(f=>[f.id,[]]));
    for(const sides of edges.values()) {
      if(sides.length===1) {
        boundaryEdges++; boundary.add(sides[0].a); boundary.add(sides[0].b);
      } else {
        const [a,b]=sides;
        neighbors.get(a.f.id).push({exit:a,enter:b});
        neighbors.get(b.f.id).push({exit:b,enter:a});
      }
    }
    const fans=new Map();
    const vertices=source.vertices.map(id => {
      const corners=incident.get(id);
      const rays=new Map(corners.map(c => [c.f.vertices[(c.i+1)%c.f.vertices.length],c]));
      let c=corners.find(({f,i}) => edges.get(edgeKey(id,f.vertices[(i+1)%f.vertices.length])).length===1) || corners[0];
      const fan=[];
      for(let k=0;k<corners.length;k++) {
        fan.push(c);
        c=rays.get(c.f.vertices[(c.i+c.f.vertices.length-1)%c.f.vertices.length]);
      }
      fans.set(id,fan);
      const angle_sum=total(corners.map(({f,i})=>f.angles[i]));
      const onBoundary=boundary.has(id), defect=sub(onBoundary?'1':'2',angle_sum);
      return {id,angle_sum,defect,boundary:onBoundary,flat:defect==='0',
        slit:onBoundary?null:cmp(defect,'0')>0?defect:'0',
        overlap:onBoundary?null:cmp(defect,'0')<0?neg(defect):'0'};
    });
    const defects=new Map(vertices.map(v => [v.id,v.defect]));
    const V=source.vertices.length,E=edges.size,F=faces.size,chi=V-E+F;
    const loops=source.loops.map(l => {
      const disk=l.kind==='dual_boundary', enclosed_vertices=disk?l.vertices:[];
      let route=l.faces;
      const rim=new Map();
      if(disk) {
        const selected=new Set(l.vertices);
        for(const [id,transitions] of neighbors) for(const t of transitions) {
          if(!selected.has(t.exit.a) && selected.has(t.exit.b)) rim.set(id,t);
        }
        const first=Array.from(rim.keys()).sort()[0]; route=[first];
        for(let k=0;k<rim.size;k++) route.push(rim.get(route.at(-1)).enter.f.id);
      }
      const crossings=[], prefix_turns=['0'];
      for(let k=1;k<route.length;k++) {
        const from=route[k-1],to=route[k];
        let t=rim.get(from);
        if(!disk) {
          const candidates=neighbors.get(from).filter(step=>step.enter.f.id===to);
          if(candidates.length!==1) throw Error('Strip step must select exactly one paired edge');
          t=candidates[0];
        }
        const {exit,enter}=t;
        const raw=sub(sum(directions.get(to)[enter.i],'1'),directions.get(from)[exit.i]);
        const turn=sub(mod2(sum(raw,'1')),'1');
        crossings.push({from,to,edge:[exit.a,exit.b],turn});
        prefix_turns.push(mod2(sum(prefix_turns.at(-1),turn)));
      }
      return {id:l.id,kind:l.kind,faces:route,crossings,prefix_turns,holonomy:prefix_turns.at(-1),
        enclosed_vertices,curvature_sum:disk?total(l.vertices.map(v=>defects.get(v))):null,disk,
        nonzero_homology:nonzeroHomology(source.vertices,edges,boundary,crossings)};
    });
    return {id:source.id,counts:{V,E,F,boundary_edges:boundaryEdges,boundary_vertices:boundary.size},chi,
      closed:boundaryEdges===0,vertices,gauss_bonnet:{sum:total(vertices.map(v=>v.defect)),target:String(2*chi)},loops,fans,faces};
  }
  const dot = (u,v) => total(u.map((x,i)=>mul(x,v[i])));
  const apply = (A,v) => A.map(row=>dot(row,v));
  const transpose = A => A[0].map((_,j)=>A.map(row=>row[j]));
  const product = (A,B) => A.map(row=>transpose(B).map(col=>dot(row,col)));
  const square = (n,entry) => Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>entry(i,j)));
  const identity = n => square(n,(i,j)=>i===j?'1':'0');
  const form = n => square(n,(i,j)=>i%2===0&&j===i+1?'1':j%2===0&&i===j+1?'-1':'0');
  const pull = (A,J) => product(transpose(A),product(J,A));
  const translate = (u,v) => u.map((x,i)=>sum(x,v[i]));
  const equalMatrix = (A,B) => A.every((row,i)=>row.every((x,j)=>x===B[i][j]));
  function determinant(A) {
    if(A.length===1) return A[0][0];
    return total(A[0].map((x,j) => {
      if(x==='0') return '0';
      const minor=A.slice(1).map(row=>row.filter((_,k)=>k!==j));
      return mul(j%2?neg(x):x,determinant(minor));
    }));
  }
  function slopes(step) {
    const k=step.knots;
    return [step.left_slope,...k.slice(1).map(([x,y],i)=>div(sub(y,k[i][1]),sub(x,k[i][0]))),step.right_slope];
  }
  function height(x,knots,rates) {
    let i=0;
    while(i<knots.length && cmp(knots[i][0],x)<=0) i++;
    const [a,b]=knots[Math.max(0,i-1)];
    return sum(b,mul(rates[i],sub(x,a)));
  }
  function mapPolygon(poly,step) {
    if(step.kind==='affine') return poly.map(v=>translate(apply(step.matrix,v),step.translation));
    const axis=step.kind==='shear_q'?1:0, rates=slopes(step), out=[];
    for(let i=0;i<poly.length;i++) {
      const u=poly[i], v=poly[(i+1)%poly.length], delta=sub(v[axis],u[axis]);
      const parameters=['0'];
      if(delta!=='0') for(const [x] of step.knots) {
        const t=div(sub(x,u[axis]),delta);
        if(cmp('0',t)<0 && cmp(t,'1')<0) parameters.push(t);
      }
      parameters.sort(cmp);
      for(const t of parameters) {
        const p=u.map((x,j)=>sum(x,mul(t,sub(v[j],x))));
        p[1-axis]=sum(p[1-axis],height(p[axis],step.knots,rates));
        out.push(p);
      }
    }
    return out;
  }
  const area = p => div(total(p.map(([x,y],i)=>{
    const [X,Y]=p[(i+1)%p.length]; return sub(mul(x,Y),mul(y,X));
  })),'2');
  function map(source) {
    const n=source.dimension,J=form(n),affine=source.steps.every(s=>s.kind==='affine');
    let M=identity(n), b=Array(n).fill('0');
    const steps=source.steps.map(s=>{
      if(s.kind!=='affine') return {kind:s.kind,determinant:'1',symplectic:true,slopes:slopes(s)};
      M=product(s.matrix,M); b=translate(apply(s.matrix,b),s.translation);
      const pullback=pull(s.matrix,J);
      return {kind:s.kind,determinant:determinant(s.matrix),symplectic:equalMatrix(pullback,J),pullback};
    });
    const det=steps.reduce((d,s)=>mul(d,s.determinant),'1');
    const pullback=affine?pull(M,J):null;
    const polygons=n===2?[source.polygon]:[];
    if(n===2) for(let i=0;i<source.iterations;i++) polygons.push(source.steps.reduce(mapPolygon,polygons.at(-1)));
    const areas=polygons.map(area), targetArea=source.target?area(source.target):null;
    return {id:source.id,dimension:n,steps,matrix:affine?M:null,translation:affine?b:null,determinant:det,pullback,
      symplectic:affine?equalMatrix(pullback,J):det==='1',volume_preserving:det==='1',polygons,areas,
      packing:source.target?{source_area:areas[0],target_area:targetArea,symplectic_embedding_obstructed:cmp(areas[0],targetArea)>0}:null,
      pairings:source.pairs.map(({u,v})=>({u,v,before:dot(u,apply(J,v)),after:dot(apply(M,u),apply(J,apply(M,v)))}))};
  }
  globalThis.Q84=Object.freeze({mesh,map,area,mapPolygon,form,determinant,mod2});

  // All Number-valued geometry below is used only to position marks on screen.
  const byId = id => document.getElementById(id);
  const set = (id,value) => { byId(id).textContent=value; };
  const show = (id,visible) => { byId(id).hidden=!visible; };
  const bind = (id,event,fn) => byId(id).addEventListener(event,fn);
  const index = id => Number(byId(id).value);
  function options(id,labels) {
    const select=byId(id); select.replaceChildren();
    labels.forEach((label,i)=>{
      const o=document.createElement('option'); o.value=String(i); o.textContent=label; select.appendChild(o);
    });
    select.disabled=labels.length===0;
    if(labels.length) select.value='0';
  }
  const NS='http://www.w3.org/2000/svg';
  function draw(parent,tag,attrs={},label) {
    const node=document.createElementNS(NS,tag);
    for(const [k,v] of Object.entries(attrs)) node.setAttribute(k,v);
    if(label!==undefined) node.textContent=label;
    parent.appendChild(node);
    return node;
  }
  function displayNumber(x) {
    const [n,d]=frac(x), a=(n<0n?-n:n).toString(),b=d.toString();
    const head=s=>Number(s.slice(0,16))/10**(Math.min(s.length,16)-1);
    return (n<0n?-1:1)*head(a)/head(b)*10**(a.length-b.length);
  }
  const rad = x => Math.PI*displayNumber(x);
  const unit = t => [Math.cos(t),Math.sin(t)];
  const stretch = (u,t) => [u[0]*t,u[1]*t];
  const plus = (u,v) => [u[0]+v[0],u[1]+v[1]];
  function bounds(points) {
    const box=[Infinity,Infinity,-Infinity,-Infinity];
    for(const [x,y] of points) {
      box[0]=Math.min(box[0],x); box[1]=Math.min(box[1],y);
      box[2]=Math.max(box[2],x); box[3]=Math.max(box[3],y);
    }
    return box;
  }
  function project(points,w,h,margin) {
    const [x,y,X,Y]=bounds(points), ratio=Math.min((w-2*margin)/(X-x||1),(h-2*margin)/(Y-y||1));
    return ([a,b])=>[w/2+(a-(x+X)/2)*ratio,h/2-(b-(y+Y)/2)*ratio];
  }
  const pointList = points => points.map(p=>p.join(',')).join(' ');
  function line(svg,a,b,color,width=1,extra={}) {
    return draw(svg,'line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:color,'stroke-width':width,...extra});
  }
  const teal='#00665c', warm='#aa4c2b', grey='#62797b';
  const palette=['#83bcb0','#aacccb','#95c4b6','#b4d4b3','#88b8aa'];
  const yes = b => b?'Yes':'No';
  function starDrawing(fan,v,count) {
    const svg=byId('fan'); svg.replaceChildren();
    let start=0,length=1;
    const pieces=[];
    for(const {f,i} of fan) {
      const n=f.vertices.length, aperture=rad(f.angles[i]), next=start+aperture;
      const nextLength=n===4?length:length*Math.sin(rad(f.angles[(i+1)%3]))/Math.sin(rad(f.angles[(i+2)%3]));
      const u=stretch(unit(start),length),w=stretch(unit(next),nextLength);
      pieces.push(n===4?[[0,0],u,plus(u,w),w]:[[0,0],u,w]);
      start=next; length=nextLength;
    }
    const pos=project(pieces.flat(),360,218,36), center=pos([0,0]);
    pieces.slice(0,count).forEach((p,i)=>{
      const sector=draw(svg,'polygon',{points:pointList(p.map(pos)),fill:palette[i%palette.length],'fill-opacity':.72,stroke:teal,'stroke-width':1.3});
      draw(sector,'title',{},fan[i].f.id+' · '+fan[i].f.angles[fan[i].i]+'π');
    });
    if(count===fan.length&&!v.boundary&&v.defect!=='0') {
      const slit=cmp(v.defect,'0')>0, extent=slit?rad(v.defect):rad(v.overlap);
      const initial=slit?start:0;
      // Extra full turns retrace the same directions. Draw one revolution;
      // the exact readout retains their full multiplicity.
      const sweep=Math.min(2*Math.PI,extent);
      const arc=[];
      for(let i=0;i<=64;i++) {
        const direction=unit(initial+sweep*i/64);
        arc.push([center[0]+24*direction[0],center[1]-24*direction[1]]);
      }
      draw(svg,'polyline',{points:pointList(arc),fill:'none',stroke:warm,'stroke-width':6,opacity:.83});
      for(const a of [initial,initial+sweep]) {
        const r=unit(a); line(svg,center,[center[0]+30*r[0],center[1]-30*r[1]],warm,1.4);
      }
    }
    draw(svg,'circle',{cx:center[0],cy:center[1],r:3.4,fill:teal});
  }
  function faceDrawing(f,angle,nextEdge) {
    const svg=byId('transport'); svg.replaceChildren();
    let points;
    if(f.vertices.length===4) points=[[0,0],[1,0],[1,1],[0,1]];
    else {
      const direction=unit(rad(f.angles[0]));
      points=[[0,0],[1,0],stretch(direction,Math.sin(rad(f.angles[1]))/Math.sin(rad(f.angles[2])))];
    }
    const pos=project(points,360,218,30), p=points.map(pos);
    draw(svg,'polygon',{points:pointList(p),fill:'#c9ded2',stroke:grey,'stroke-width':1.3});
    if(nextEdge) {
      const a=f.vertices.indexOf(nextEdge[0]),b=(a+1)%p.length;
      line(svg,p[a],p[b],warm,2.6);
    }
    const center=p.reduce(plus,[0,0]).map(x=>x/p.length), [cx,cy]=center;
    line(svg,[cx-34,cy],[cx+56,cy],grey,1.5,{'stroke-dasharray':'4 4'});
    const t=rad(angle), dx=Math.cos(t),dy=-Math.sin(t);
    const tip=[cx+42*dx,cy+42*dy],base=[tip[0]-9*dx,tip[1]-9*dy];
    line(svg,center,tip,teal,3);
    draw(svg,'polygon',{points:pointList([tip,[base[0]-4*dy,base[1]+4*dx],[base[0]+4*dy,base[1]-4*dx]]),fill:teal});
    draw(svg,'circle',{cx,cy,r:3.2,fill:teal});
    draw(svg,'text',{x:10,y:17},'Face '+f.id);
  }
  function polygonDrawing(initial,current,target) {
    const svg=byId('phase'); svg.replaceChildren();
    const polys=[initial,current,...(target?[target]:[])], joined=polys.flat(), dims=[0,1];
    const low=dims.map(i=>joined.reduce((s,p)=>cmp(p[i],s)<0?p[i]:s,joined[0][i]));
    const high=dims.map(i=>joined.reduce((s,p)=>cmp(p[i],s)>0?p[i]:s,joined[0][i]));
    const center=low.map((x,i)=>div(sum(x,high[i]),'2'));
    const size=low.map((x,i)=>sub(high[i],x));
    const span=cmp(size[0],size[1])>=0?size[0]:size[1];
    const norm=p=>p.map((x,i)=>displayNumber(div(sub(x,center[i]),span)));
    const pos=project(joined.map(norm),480,290,30), screen=p=>pos(norm(p));
    // Only draw a coordinate axis when its exact value lies in the viewport.
    if(cmp(low[1],'0')<=0&&cmp(high[1],'0')>=0) {
      const y=screen([center[0],'0'])[1]; line(svg,[12,y],[465,y],'#b6c8bf'); draw(svg,'text',{x:465,y:Math.max(16,y-4)},'q');
    }
    if(cmp(low[0],'0')<=0&&cmp(high[0],'0')>=0) {
      const x=screen(['0',center[1]])[0]; line(svg,[x,12],[x,278],'#b6c8bf'); draw(svg,'text',{x:Math.min(466,x+5),y:15},'p');
    }
    if(target) draw(svg,'polygon',{points:pointList(target.map(screen)),fill:'#dfbb88','fill-opacity':.3,stroke:warm,'stroke-width':1.5});
    draw(svg,'polygon',{points:pointList(current.map(screen)),fill:'#81bcab','fill-opacity':.58,stroke:teal,'stroke-width':2.4});
    draw(svg,'polygon',{points:pointList(initial.map(screen)),fill:'none',stroke:grey,'stroke-dasharray':'5 4','stroke-width':1.6});
  }

  const datasets=JSON.parse(byId('source-data').textContent);
  const cacheMesh=new WeakMap(),cacheMap=new WeakMap();
  function getOrCompute(cache,fn,source) {
    if(!cache.has(source)) cache.set(source,fn(source));
    return cache.get(source);
  }
  let source,m2=[],m4=[],currentMesh,phaseMap,formMap,position=0,iteration=0;
  let active='metric';
  const views=['metric','phase','form'];
  function view(name) {
    active=name;
    for(const v of views) {
      show('view-'+v,v===name);
      byId('tab-'+v).setAttribute('aria-pressed',String(v===name));
    }
  }
  function fanView() {
    const v=currentMesh.vertices[index('vertex')],fan=currentMesh.fans.get(v.id),count=index('unfold');
    set('angle',v.angle_sum); set('defect',v.defect); set('slit',v.slit??'—'); set('overlap',v.overlap??'—');
    set('fan-count',count); set('fan-total',fan.length);
    set('fan-note',v.boundary?'Boundary vertex. The defect measures turning relative to a half-plane.':
        v.flat?'The complete fan closes after one full turn.':
        cmp(v.defect,'0')>0?'The developed fan leaves an angular slit between its two cut rays.':
        'The developed fan passes its initial ray and covers directions more than once.');
    starDrawing(fan,v,count);
  }
  function vertexChanged() {
    const v=currentMesh.vertices[index('vertex')],size=currentMesh.fans.get(v.id).length;
    byId('unfold').max=String(size); byId('unfold').value=String(size); fanView();
  }
  function transportView() {
    const l=currentMesh.loops[index('loop')]; if(!l) return;
    const end=l.crossings.length, face=l.faces[position],prefix=l.prefix_turns[position],last=l.crossings[position-1];
    set('current-face',face); set('prefix',prefix); set('holonomy',l.holonomy); set('crossing-count',position+' / '+end);
    set('crossing-note',last?'Last crossing '+last.from+' → '+last.to+' across '+last.edge.join('–')+' changed the chart angle by '+last.turn+'π.':'Start in face '+face+' with angle 0. The highlighted edge is the next crossing.');
    set('disk-note',l.disk?'Disk encloses '+l.enclosed_vertices.join(', ')+'. Total defect '+l.curvature_sum+'π; return angle '+l.holonomy+'π modulo 2π.':
        l.nonzero_homology?'This strip has a nonzero rational homology class.':'This strip has zero rational homology class. No enclosed disk is asserted.');
    byId('prev-crossing').disabled=byId('reset-crossing').disabled=position===0;
    byId('next-crossing').disabled=position===end;
    faceDrawing(currentMesh.faces.get(face),prefix,l.crossings[position]?.edge);
  }
  function loopChanged() { position=0; transportView(); }
  function meshChanged() {
    const m=source.meshes[index('mesh')]; if(!m) return;
    currentMesh=getOrCompute(cacheMesh,mesh,m);
    const c=currentMesh.counts, g=currentMesh.gauss_bonnet;
    set('gb','V '+c.V+' · E '+c.E+' · F '+c.F+'  |  χ = '+currentMesh.chi+'  |  Σ defects / π = '+g.sum+' = 2χ');
    options('vertex',m.vertices); options('loop',m.loops.map(x=>x.id));
    show('empty-loop',m.loops.length===0); show('loop-tools',m.loops.length>0);
    vertexChanged(); loopChanged();
  }
  function phaseView() {
    const s=m2[index('map2')],m=phaseMap;
    set('iteration',iteration); set('iteration-total',s.iterations); set('area',m.areas[iteration]); set('initial-area',m.areas[0]);
    set('map2-det',m.determinant); set('map2-symp',yes(m.symplectic)); set('polygon-size',m.polygons[iteration].length);
    const p=m.packing;
    set('target-area',p?p.target_area:'—'); show('target-key',!!p);
    set('packing',!p?'No target region was specified.':p.symplectic_embedding_obstructed?
        'Source area exceeds target area. An injective area-preserving embedding into this target is impossible.':
        'The area comparison gives no packing obstruction. It does not exhibit an embedding.');
    byId('prev-iterate').disabled=byId('reset-iterate').disabled=iteration===0;
    byId('next-iterate').disabled=iteration===s.iterations;
    polygonDrawing(s.polygon,m.polygons[iteration],s.target);
  }
  function phaseChanged() {
    const s=m2[index('map2')]; if(!s) return;
    phaseMap=getOrCompute(cacheMap,map,s); iteration=0; phaseView();
  }
  function table(id,A) {
    const body=byId(id); body.replaceChildren();
    for(const row of A) {
      const tr=document.createElement('tr');
      for(const value of row) { const td=document.createElement('td'); td.textContent=value; tr.appendChild(td); }
      body.appendChild(tr);
    }
  }
  function pairChanged() {
    const p=formMap.pairings[index('pair')];
    set('u','('+p.u.join(', ')+')'); set('v','('+p.v.join(', ')+')');
    set('before',p.before); set('after',p.after);
    set('pair-note',p.before===p.after?'This vector pair keeps its symplectic pairing.':
        'The pairing changes on this vector pair, witnessing failure to preserve ω.');
  }
  function formChanged() {
    const s=m4[index('map4')]; if(!s) return;
    formMap=getOrCompute(cacheMap,map,s); table('matrix',formMap.matrix); table('pullback',formMap.pullback);
    set('map4-det',formMap.determinant); set('map4-volume',yes(formMap.volume_preserving)); set('map4-symp',yes(formMap.symplectic));
    options('pair',s.pairs.map((_,i)=>String(i+1))); pairChanged();
  }
  function datasetChanged() {
    source=datasets[index('dataset')].source; m2=source.maps.filter(m=>m.dimension===2); m4=source.maps.filter(m=>m.dimension===4);
    options('mesh',source.meshes.map(m=>m.title)); options('map2',m2.map(m=>m.title)); options('map4',m4.map(m=>m.title));
    const available={metric:source.meshes.length>0,phase:m2.length>0,form:m4.length>0};
    for(const v of views) {show('empty-'+v,!available[v]);show('content-'+v,available[v]);}
    meshChanged(); phaseChanged(); formChanged(); view(available[active]?active:views.find(v=>available[v]));
  }
  for(const v of views) bind('tab-'+v,'click',()=>view(v));
  for(const [id,fn] of [['dataset',datasetChanged],['mesh',meshChanged],['vertex',vertexChanged],['loop',loopChanged],
      ['map2',phaseChanged],['map4',formChanged],['pair',pairChanged]]) bind(id,'change',fn);
  bind('unfold','input',fanView);
  for(const [id,delta] of [['prev-crossing',-1],['next-crossing',1],['reset-crossing',0]]) {
    bind(id,'click',()=>{position=delta?position+delta:0;transportView();});
  }
  for(const [id,delta] of [['prev-iterate',-1],['next-iterate',1],['reset-iterate',0]]) {
    bind(id,'click',()=>{iteration=delta?iteration+delta:0;phaseView();});
  }
  options('dataset',datasets.map((c,i)=>'Dataset '+(i+1)+' · '+c.source.meshes.length+' meshes, '+c.source.maps.length+' maps'));
  datasetChanged();
})();
