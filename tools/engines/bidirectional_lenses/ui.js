/* Browser interaction and SVG compilation. Shared by every finite input. */
(function(root){
'use strict';
if(typeof document==='undefined'||typeof Q73_SOURCE==='undefined')return;
const $=id=>document.getElementById(id),esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const json=x=>JSON.stringify(x,null,2),short=x=>{const s=typeof x==='string'?x:JSON.stringify(x);return s.length>95?s.slice(0,92)+'…':s;};
const source=Q73_SOURCE,Q=root.Q73,LP=root.Q73LP;
const worlds=source.worlds||[],models=source.lp_models||[];
const all=[...worlds.map((w,i)=>({id:w.id,title:w.title||w.id,mode:'finite',index:i})),...models.map((m,i)=>({id:'lp/'+m.id,title:'LP · '+(m.title||m.id),mode:'lp',index:i}))];
let active=0,sid=null,pending=null,last=null,lpModel=null,lpAnalysis=null,lpWitness=null,lpPending=null,drag=null,cycleSource=null;
const reports=new Map();
const current=()=>all[active],world=()=>worlds[current().index],index=()=>new Q.Index(world());
const attrs=(i,m)=>`data-pane="${i}" data-mark="${esc(m)}" tabindex="0"`;
const svg=(body,h=280)=>`<svg viewBox="0 0 360 ${h}" role="img"><defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="5" refY="3.5" orient="auto"><path d="M0,0 L6,3.5 L0,7" fill="#8aaec2"/></marker></defs>${body}</svg>`;
function sceneSVG(scene,i){const tags=new Set(['line','rect','circle','ellipse','path','text','polygon','polyline','g']);
  const allowed=new Set(['x','y','x1','x2','y1','y2','cx','cy','r','rx','ry','width','height','d','points','fill','stroke','stroke-width','stroke-dasharray','font-size','text-anchor','transform','opacity']);
  const nodes=scene.nodes.map(n=>{if(!tags.has(n.tag))throw Error('Unknown declarative SVG primitive');const at=Object.entries(n.attrs||{}).filter(([k])=>allowed.has(k)).map(([k,v])=>`${k}="${esc(v)}"`).join(' ');
    return`<${n.tag} ${at} ${n.mark?attrs(i,n.mark):''}>${esc(n.text||'')}</${n.tag}>`;}).join('');
  return`<svg viewBox="0 0 ${scene.width||360} ${scene.height||280}" role="img">${nodes}</svg>`;}
function permutationOf(view){if(Array.isArray(view.permutation))return [...view.permutation];if(Array.isArray(view.matrix))return view.matrix.map(row=>row.indexOf(1));if(Array.isArray(view.cycles)){let n=view.cycles.flat().length,p=Array(n);for(const c of view.cycles)c.forEach((v,k)=>p[v]=c[(k+1)%c.length]);return p;}return null;}
function drawFinite(w,st,i){const p=w.panes[i],v=st.views[i],ti=p.targets.findIndex(t=>Q.key(t)===Q.key(v));
  if(p.scenes?.[ti])return sceneSVG(p.scenes[ti],i);
  let body='';
  if(p.kind==='matrix'&&v.matrix){const n=v.matrix.length,size=Math.min(52,210/n),x0=(360-n*size)/2,y0=35;
    v.matrix.forEach((r,a)=>r.forEach((z,b)=>{body+=`<rect class="cell ${z?'filled':''}" x="${x0+b*size}" y="${y0+a*size}" width="${size-3}" height="${size-3}" rx="4" ${attrs(i,`cell:${a}:${b}`)} data-matrix-row="${a}" data-matrix-col="${b}"><title>Click to assign row ${a+1} to column ${b+1} by swapping images</title></rect>`;}));
    for(let a=0;a<n;a++)body+=`<text x="${x0-17}" y="${y0+a*size+size/2+3}">${a+1}</text><text x="${x0+a*size+size/2-4}" y="24">${a+1}</text>`;
    body+='<text x="180" y="265" text-anchor="middle">Click a cell · paired row swap</text>';return svg(body);
  }
  if(p.kind==='wiring'&&v.permutation){const n=v.permutation.length,dy=Math.min(50,210/Math.max(1,n-1));
    v.permutation.forEach((b,a)=>{const y=35+a*dy,z=35+b*dy;body+=`<path class="wire" d="M58 ${y} C140 ${y},220 ${z},302 ${z}" ${attrs(i,`wire:${a}`)} data-wire-source="${a}"/><circle class="node" cx="58" cy="${y}" r="8" data-pane="${i}" data-wire-source="${a}"/><text x="30" y="${y+4}">${a+1}</text>`;});
    for(let b=0;b<n;b++)body+=`<circle class="node" cx="302" cy="${35+b*dy}" r="10" data-pane="${i}" data-wire-out="${b}"/><text x="321" y="${39+b*dy}">${b+1}</text>`;
    body+='<text x="180" y="265" text-anchor="middle">Drag an input to an output · image swap</text>';return svg(body);
  }
  if(p.kind==='cycles'&&v.cycles){const cs=v.cycles,n=cs.length;
    cs.forEach((c,k)=>{const cx=180+(n>1?110*Math.cos(2*Math.PI*k/n):0),cy=n>1?135+72*Math.sin(2*Math.PI*k/n):130,r=c.length===1?19:Math.min(65,39+c.length*5);
      const pos=c.map((a,j)=>[cx+r*Math.cos(-Math.PI/2+2*Math.PI*j/c.length),cy+r*Math.sin(-Math.PI/2+2*Math.PI*j/c.length)]);
      c.forEach((a,j)=>{const [x,y]=pos[j],[xx,yy]=pos[(j+1)%c.length];body+=c.length===1?`<circle class="wire" cx="${x}" cy="${y-13}" r="16" ${attrs(i,`arc:${a}`)}/>`:`<path class="wire" d="M${x} ${y} Q${cx} ${cy-13} ${xx} ${yy}" marker-end="url(#arrow)" ${attrs(i,`arc:${a}`)}/>`;
        body+=`<circle class="node" cx="${x}" cy="${y}" r="12" data-cycle-node="${a}" data-pane="${i}"/><text x="${x}" y="${y+4}" text-anchor="middle" pointer-events="none">${a+1}</text>`;});});
    body+='<text x="180" y="267" text-anchor="middle">Click source, then desired image</text>';return svg(body);
  }
  if(p.kind==='history'&&v.word){const n=v.n,dy=Math.min(32,210/Math.max(1,v.word.length)),dx=220/Math.max(1,n-1),xs=Array.from({length:n},(_,j)=>70+j*dx);let tokens=Array.from({length:n},(_,j)=>j);
    for(let j=0;j<n;j++)body+=`<text x="${xs[j]}" y="20" text-anchor="middle">${j+1}</text>`;
    if(!v.word.length)for(let j=0;j<n;j++)body+=`<line class="wire" x1="${xs[j]}" x2="${xs[j]}" y1="30" y2="220"/>`;
    v.word.forEach((g,k)=>{for(let j=0;j<n;j++){const out=j===g-1?g:j===g?g-1:j;body+=`<line class="wire" x1="${xs[j]}" x2="${xs[out]}" y1="${30+k*dy}" y2="${30+(k+1)*dy}" ${attrs(i,`step:${k}`)}/>`;}[tokens[g-1],tokens[g]]=[tokens[g],tokens[g-1]];body+=`<text x="15" y="${45+k*dy}">s${g}</text>`;});
    body+=`<text x="180" y="265" text-anchor="middle">${v.word.length?v.word.map(g=>'s'+g).join(' · '):'empty word'}</text>`;return svg(body);
  }
  if(p.kind==='graph'&&v.edges){const vs=v.vertices,n=vs.length,pos=Object.fromEntries(vs.map((a,k)=>[a,[180+105*Math.cos(2*Math.PI*k/Math.max(n,1)-Math.PI/2),130+95*Math.sin(2*Math.PI*k/Math.max(n,1)-Math.PI/2)]])),counts={};
    for(const [e,a,b] of v.edges){const [x,y]=pos[a],[xx,yy]=pos[b],pair=[a,b].sort().join('/'),k=counts[pair]||0;counts[pair]=k+1;
      body+=a===b?`<circle class="wire" cx="${x+18+k*12}" cy="${y-18-k*8}" r="23" ${attrs(i,'edge:'+e)}/>`:`<path class="wire" d="M${x} ${y} Q${(x+xx)/2+(yy-y)*.12*k} ${(y+yy)/2-(xx-x)*.12*k} ${xx} ${yy}" ${attrs(i,'edge:'+e)}/>`;
      body+=`<text x="${(x+xx)/2+6}" y="${(y+yy)/2-7-k*10}" ${attrs(i,'edge:'+e)}>${esc(e)}</text>`;}
    for(const a of vs){const[x,y]=pos[a];body+=`<circle class="node" cx="${x}" cy="${y}" r="14"/><text x="${x}" y="${y+4}" text-anchor="middle">${esc(a)}</text>`;}
    body+='<text x="180" y="270" text-anchor="middle">Schematic layout · rotation certifies planarity</text>';return svg(body);
  }
  if(p.kind==='tree'&&v.forest){const es=[...new Set([...v.forest,...Object.values(v.cycles||{}).flat()])].sort();let row=0;
    for(const [kind,values]of [['cycle',v.cycles],['cut',v.cuts]])for(const [e,set]of Object.entries(values||{})){const y=40+row*24;body+=`<text x="8" y="${y+4}" ${attrs(i,kind+':'+e)}>${esc(kind+' '+e)}</text>`;es.forEach((f,k)=>{body+=`<circle cx="${150+k*24}" cy="${y}" r="${set.includes(f)?6:2}" fill="${set.includes(f)?'#83e6ca':'#405766'}" ${attrs(i,kind+':'+e)}/>`;});row++;}
    es.forEach((e,k)=>body+=`<text transform="translate(${150+k*24},20) rotate(-35)" font-size="9">${esc(e)}</text>`);return svg(body,Math.max(280,60+24*row));
  }
  const obs=st.features[i];let row=0;for(const m of p.marks){const val=Object.hasOwn(obs,m)?short(obs[m]):'absent';body+=`<g ${attrs(i,m)}><rect class="node" x="15" y="${15+row*31}" width="330" height="25" rx="4"/><text x="25" y="${32+row*31}">${esc(short(m+': '+val))}</text></g>`;row++;}return svg(body,Math.max(280,30+31*row));
}
function finiteTargetLabel(p,v,k){if(Array.isArray(v?.permutation))return v.permutation.map(x=>x+1).join(' ');if(Array.isArray(v?.matrix))return v.matrix.map(r=>r.indexOf(1)+1).join(' ');if(Array.isArray(v?.cycles))return v.cycles.map(c=>'('+c.map(x=>x+1).join(' ')+')').join('');if(Array.isArray(v?.word))return v.word.join(' ')||'empty word';if(v?.minor){const m=v.minor;if(m.deleted.length)return'delete '+m.deleted.join(', ');if(m.contracted.length)return'contract '+m.contracted.join(', ');return'base';}return short(v);}
function status(text,kind='ok',extra=''){$('status').className='status'+(kind==='ambiguous'?' ambiguous':kind==='infeasible'?' infeasible':'');$('status').innerHTML=`<strong>${esc(text)}</strong>${extra}`;}
function showFinite(){const w=world(),ix=index(),st=ix.byid[sid];$('state-label').hidden=false;$('lp-policy-label').hidden=true;$('hover-mode').disabled=false;$('domain').textContent=w.domain||'Exact finite relation.';
  $('state-select').innerHTML=ix.states.map(s=>`<option value="${esc(s.id)}" ${s.id===sid?'selected':''}>${esc(s.label||s.id)}</option>`).join('');
  $('panes').innerHTML=w.panes.map((p,i)=>{const curr=ix.views[sid][i];return`<article class="pane" data-card="${i}"><div class="pane-head"><div class="pane-index">PANE ${i+1} / ${esc(p.id)}</div><h2>${esc(p.label||p.id)}</h2></div><div class="canvas">${drawFinite(w,st,i)}</div><div class="marks">${p.marks.map(m=>`<span class="mark" ${attrs(i,m)} title="${esc(json(st.features[i][m]))}">${esc(m)} = ${esc(short(Object.hasOwn(st.features[i],m)?st.features[i][m]:'absent'))}</span>`).join('')}</div><div class="edit"><label>Edit this pane</label><select data-target-pane="${i}">${p.targets.map((v,k)=>`<option value="${k}" ${k===(pending?.pane===i?pending.target_index:curr)?'selected':''}>${esc(finiteTargetLabel(p,v,k))}</option>`).join('')}</select>${p.kind==='history'?`<label>Enter a complete reduced word (generator indices)</label><div class="actions"><input data-word-pane="${i}" value="${esc(st.views[i].word.join(' '))}" aria-label="Reduced word"/><button data-word-submit="${i}">Apply word</button></div>`:''}</div></article>`;}).join('');
  if(!reports.has(w.id))reports.set(w.id,Q.compileWorld(w));const r=reports.get(w.id);
  $('laws').innerHTML=r.lenses.map(l=>`<div class="small">${esc(w.panes[l.pane].label||w.panes[l.pane].id)}${l.total?'':' · partial automatic update'}</div><div class="badges">${['PutGet','GetPut','PutPut'].map(k=>`<span class="badge ${l[k]?'yes':'no'}">${k}: ${l[k]?'holds on defined comparisons':'fails'}</span>`).join('')}<span class="badge">fiber sizes ${[...new Set(l.fiber_sizes)].join(', ')}</span></div>`).join('<br>')+`<p class="small">Coupling is checked by an external exact relation guard (Tier E). Native laws and frozen-pane violations are reported separately in the supplied proofs and certificate.</p>`;
  $('laws').innerHTML+=r.lenses.filter(l=>!l.total||l.total_set_lens_exists===false).map(l=>`<p class="small">Pane ${l.pane+1}: ${l.putput_undefined} undefined PutPut comparisons.${l.total_set_lens_exists===false?' A total Set lens on the full target domain is impossible; see empty or unequal fibers.':''}</p>`).join('');
  $('laws').innerHTML+=`<table class="mini-table"><thead><tr><th>Law / raw edit</th>${w.panes.map((p,i)=>`<th>P${i+1}</th>`).join('')}<th>Coupled</th></tr></thead><tbody>${r.law_ledger.map(l=>`<tr><td title="${esc(l.description)}">${esc(l.id.split('_').join(' '))}</td>${l.panes.map(p=>`<td title="${p.violations} exact raw violations">${p.raw_tier}</td>`).join('')}<td>${l.coupled_tier}</td></tr>`).join('')}</tbody></table>`;
  if(pending){const u=pending;status('Ambiguous lift · choose the resulting full state','ambiguous',`<p class="small">${esc(u.reason)}. ${u.fiber_size} admissible states; ${u.minimizers.length} distance minimizers; ${u.fixed_minimizers.length} fixed by the edit stabilizer.</p><div class="picker"><select id="fiber-picker">${u.fiber.map(id=>`<option value="${esc(id)}">${esc(ix.byid[id].label||id)}${u.minimizers.includes(id)?' · minimum':''}</option>`).join('')}</select><button id="choose-fiber" class="primary">Choose this lift</button><button id="cancel-fiber">Cancel</button></div>`);}
  else if(last?.classification==='coupled_infeasible')status('Coupled infeasible · the accepted state is unchanged','infeasible',`<p>${esc(last.infeasibility?.domain_diagnostic?.law||last.reason)}</p><p class="small">Every admissible candidate was excluded. Inspect the exact witness below.</p>`);
  else status(`${last?last.classification.replaceAll('_',' '):'Ready'} · state ${st.label||sid}`,'ok',`<p class="small">${ix.states.length} coupled states · edit either pane · no hidden choice</p>`);
  $('certificate').textContent=json(last||{world:w.id,absorption:r.absorption});
}
function applyFinite(i,t,pick=null){const out=Q.put(world(),sid,i,t,pick);last=out.update;
  if(last.classification==='ambiguous_multi_lift'&&pick===null)pending=last;else{pending=null;sid=out.state;}
  showFinite();return out;}
function assignImage(i,a,b){const w=world(),ix=index(),p=permutationOf(ix.byid[sid].views[i]);if(!p)return;const other=p.indexOf(b);[p[a],p[other]]=[p[other],p[a]];
  const target=w.panes[i].targets.findIndex(v=>{const q=permutationOf(v);return q&&Q.key(q)===Q.key(p);});if(target>=0)applyFinite(i,target);}
function clearHighlight(){document.querySelectorAll('.source,.dependent,.incidence').forEach(e=>e.classList.remove('source','dependent','incidence'));}
function highlightMark(i,m,cls){document.querySelectorAll('[data-pane][data-mark]').forEach(e=>{if(Number(e.dataset.pane)===i&&e.dataset.mark===m)e.classList.add(cls);});}
function hoverFinite(i,m){clearHighlight();const d=Q.dependency(world(),sid,i,m,$('hover-mode').value);highlightMark(i,m,'source');for(const[j,ms]of Object.entries(d.targets))for(const n of ms)highlightMark(Number(j),n,'dependent');
  const count=Object.values(d.targets).reduce((n,a)=>n+a.length,0);$('provenance').textContent=d.vacuous?'No legal perturbation satisfies this intervention. The dependency set is empty by vacuity.':`${count} dependent target marks across ${d.perturbation_count} legal counterfactuals. Every unhighlighted target observation is invariant for this exact intervention relation. Transaction witnesses list all coedited source marks.`;$('provenance-json').textContent=json(d);return d;}
const num=x=>LP.displayNumber(x);
const mulQ=(a,b)=>Q.rat(`${a[0]*b[0]}/${a[1]*b[1]}`);
const ratioQ=(a,b)=>Q.rat(`${a[0]*b[1]}/${a[1]*b[0]}`);
function lpDisplayed(){return lpPending||{model:lpModel,analysis:lpAnalysis};}
const zeroQ=Q.rat(0),dotQ=(a,b)=>Q.add(mulQ(a[0],b[0]),mulQ(a[1],b[1]));
const uniquePointsQ=points=>[...new Map(points.map(p=>[p.map(Q.rstr).join(','),p])).values()];
function clipPolygonQ(poly,a,b){
  const out=[];
  for(let k=0;k<poly.length;k++){
    const p=poly[k],q=poly[(k+1)%poly.length],f=Q.sub(dotQ(a,p),b),g=Q.sub(dotQ(a,q),b);
    const fs=Q.cmp(f,zeroQ),gs=Q.cmp(g,zeroQ);
    if(fs<=0)out.push(p);
    if(fs*gs<0){const t=ratioQ(f,Q.sub(f,g));out.push(p.map((x,i)=>Q.add(x,mulQ(t,Q.sub(q[i],x)))));}
  }
  return uniquePointsQ(out);
}
function hullQ(points){
  const ps=uniquePointsQ(points).sort((a,b)=>Q.cmp(a[0],b[0])||Q.cmp(a[1],b[1]));
  if(ps.length<=2)return ps;
  const cross=(a,b,c)=>Q.sub(mulQ(Q.sub(b[0],a[0]),Q.sub(c[1],a[1])),mulQ(Q.sub(b[1],a[1]),Q.sub(c[0],a[0])));
  const lo=[],hi=[];
  for(const p of ps){while(lo.length>1&&Q.cmp(cross(lo[lo.length-2],lo[lo.length-1],p),zeroQ)<=0)lo.pop();lo.push(p);}
  for(const p of [...ps].reverse()){while(hi.length>1&&Q.cmp(cross(hi[hi.length-2],hi[hi.length-1],p),zeroQ)<=0)hi.pop();hi.push(p);}
  return lo.slice(0,-1).concat(hi.slice(0,-1));
}
const pixelPoints=points=>points.map(p=>p.map(x=>num(Q.rstr(x))));
let lpFrame={lo:-1,hi:5,scale:40};
function primalSVG(model,a){const A=model.A.map(row=>row.map(Q.rat)),b=model.b.map(Q.rat),pts=a.primal.vertices.map(p=>p.map(num));let bound=Math.max(4,...pts.flat().filter(Number.isFinite).map(Math.abs));bound=Math.min(100,Math.ceil(bound+1));const lo=-bound*.25,hi=bound,scale=235/(hi-lo);lpFrame={lo,hi,scale};const px=x=>48+(x-lo)*scale,py=y=>258-(y-lo)*scale,loQ=Q.rat(String(lo)),hiQ=Q.rat(hi),within=v=>Q.cmp(v,loQ)>=0&&Q.cmp(v,hiQ)<=0;
  let exactPoly=[[loQ,loQ],[hiQ,loQ],[hiQ,hiQ],[loQ,hiQ]];for(let i=0;i<A.length;i++)exactPoly=clipPolygonQ(exactPoly,A[i],b[i]);const poly=pixelPoints(exactPoly);let body=`<path d="M${px(lo)} ${py(0)}H${px(hi)} M${px(0)} ${py(lo)}V${py(hi)}" stroke="#425867" fill="none"/>`;
  if(poly.length)body+=`<polygon points="${poly.map(p=>px(p[0])+','+py(p[1])).join(' ')}" fill="#83e6ca22" stroke="#83e6ca55"/>`;
  for(let i=0;i<A.length;i++){const[a0,a1]=A[i],v=b[i],intersections=[];if(a1[0]!==0n)for(const x of [loQ,hiQ]){const y=ratioQ(Q.sub(v,mulQ(a0,x)),a1);if(within(y))intersections.push([x,y]);}if(a0[0]!==0n)for(const y of [loQ,hiQ]){const x=ratioQ(Q.sub(v,mulQ(a1,y)),a0);if(within(x))intersections.push([x,y]);}const ps=pixelPoints(uniquePointsQ(intersections));if(ps.length>=2){const u=ps[0],v=ps[ps.length-1];body+=`<line class="constraint" x1="${px(u[0])}" y1="${py(u[1])}" x2="${px(v[0])}" y2="${py(v[1])}" ${attrs(0,'b:'+i)} data-lp-drag="${i}"/><text x="${(px(u[0])+px(v[0]))/2+5}" y="${(py(u[1])+py(v[1]))/2-7}" ${attrs(0,'active:'+i)}>a${i+1}</text>`;}}
  const witness=!lpPending?lpWitness:null;if(witness){const p=witness.x.map(Q.rat);if(p.every(within)){const[x,y]=pixelPoints([p])[0];body+=`<circle class="point" cx="${px(x)}" cy="${py(y)}" r="6" ${attrs(0,'x:0')}/><circle cx="${px(x)}" cy="${py(y)}" r="10" fill="transparent" ${attrs(0,'x:1')}/>`;}else body+='<text x="180" y="33" text-anchor="middle">Selected point lies outside the viewport</text>';}
  if(!poly.length&&a.primal.status!=='infeasible')body+='<text x="180" y="140" text-anchor="middle">Feasible set lies outside this viewport</text>';
  body+='<text x="180" y="279" text-anchor="middle">Drag a constraint · pointer grid 1/20</text><text x="180" y="292" text-anchor="middle" font-size="9">Exact clipping · rounded pixel coordinates</text>';return svg(body,295);}
function dualProjectionSVG(model,a){const m=model.b.length;if(m<2)return'';const j=0,k=Math.min(2,m-1),vertices=a.dual.vertices.map(v=>[Q.rat(v[j]),Q.rat(v[k])]);
  let body='<text x="180" y="21" text-anchor="middle">Dual feasible set · coordinate projection</text>';
  if(!vertices.length)return svg(body+'<text x="180" y="140" text-anchor="middle">Dual feasible set is empty</text>');
  const B=Math.min(20,Math.max(3,Math.ceil(Math.max(...pixelPoints(vertices).flat())*1.3+1))),BQ=Q.rat(B),extent=Q.rat(2*B),rays=a.dual.rays.flatMap(r=>{const projected=[Q.rat(r[j]),Q.rat(r[k])],sum=Q.add(projected[0],projected[1]);return sum[0]===0n?[]:[projected.map(x=>ratioQ(x,sum))];});
  // Since projected coordinates are nonnegative, every point in [0,B]^2
  // has total nonnegative recession weight at most 2B after L1 normalization.
  let exactPoly=hullQ(vertices.flatMap(v=>[v,...rays.map(r=>v.map((x,i)=>Q.add(x,mulQ(extent,r[i]))))]));
  for(const[row,b]of [[[1,0],B],[[-1,0],0],[[0,1],B],[[0,-1],0]])exactPoly=clipPolygonQ(exactPoly,row.map(Q.rat),Q.rat(b));
  const poly=pixelPoints(exactPoly);
  const px=x=>55+225*x/B,py=y=>250-205*y/B;body+='<path d="M55 40V250H290" stroke="#6c8594" fill="none"/>';
  if(poly.length>=3)body+=`<polygon class="dual-region" points="${poly.map(p=>px(p[0])+','+py(p[1])).join(' ')}" fill="#83e6ca26" stroke="#83e6ca" stroke-width="1.5"/>`;
  else if(poly.length===2)body+=`<line class="dual-region" x1="${px(poly[0][0])}" y1="${py(poly[0][1])}" x2="${px(poly[1][0])}" y2="${py(poly[1][1])}" stroke="#83e6ca" stroke-width="3"/>`;
  else if(poly.length===1)body+=`<circle class="dual-region" cx="${px(poly[0][0])}" cy="${py(poly[0][1])}" r="5" fill="#83e6ca"/>`;
  else body+='<text x="180" y="140" text-anchor="middle">Feasible projection lies outside this viewport</text>';
  if(!lpPending&&lpWitness){const p=[Q.rat(lpWitness.y[j]),Q.rat(lpWitness.y[k])];if(p.every(x=>Q.cmp(x,zeroQ)>=0&&Q.cmp(x,BQ)<=0)){const v=pixelPoints([p])[0];body+=`<circle class="point" cx="${px(v[0])}" cy="${py(v[1])}" r="6" ${attrs(1,'y:'+j)}/>`;}}
  body+=`<text x="302" y="254">y${j+1}</text><text x="32" y="42">y${k+1}</text><text x="180" y="275" text-anchor="middle">Clipped at ${B} · omitted coordinates may vary</text><text x="180" y="291" text-anchor="middle" font-size="10">Exact projection and clipping · rounded pixels</text>`;return svg(body,305);}
function dualSVG(model,a){let body='',m=model.b.length,ys=(!lpPending&&lpWitness?lpWitness.y:null);let ymax=Q.rat(1);for(const y of ys||[])if(Q.cmp(Q.rat(y),ymax)>0)ymax=Q.rat(y);
  if(!m)body='<text x="180" y="140" text-anchor="middle">Unique empty dual vector</text>';
  for(let i=0;i<m;i++){const y=45+i*37,v=ys?num(Q.rstr(ratioQ(Q.rat(ys[i]),ymax))):0;body+=`<text x="12" y="${y+5}" ${attrs(1,'positive:'+i)}>y${i+1}</text><rect x="65" y="${y-10}" width="${Math.max(2,220*v)}" height="19" rx="3" fill="#83e6ca99" ${attrs(1,'y:'+i)}/><text x="${Math.max(82,78+220*v)}" y="${y+4}" ${attrs(1,'y:'+i)}>${ys?esc(ys[i]):'unselected'}</text>`;}
  body+=`<text x="180" y="${Math.max(265,65+37*m)}" text-anchor="middle">Aᵀy = c · y ≥ 0 · ${m} coordinates</text>`;return dualProjectionSVG(model,a)+svg(body,Math.max(285,90+37*m));}
function showLP(){const{model,analysis:a}=lpDisplayed();$('state-label').hidden=true;$('lp-policy-label').hidden=false;$('hover-mode').disabled=true;$('domain').textContent='Continuous rational LP: max c·x with Ax ≤ b; dual min b·y with Aᵀy = c, y ≥ 0. Coefficient edits work in both directions. The display may clip an unbounded feasible set.';
  const editor=(pane)=>model.b.map((b,i)=>`<div class="param-row" ${attrs(pane,pane===0?'b:'+i:'objective:'+i)}><label>${pane===0?'b':'obj.'}${i+1}</label><input data-lp-pane="${pane}" data-lp-index="${i}" value="${esc(b)}" aria-label="${pane===0?'Primal bound':'Dual objective coefficient'} ${i+1}"/><button data-lp-apply="${pane}:${i}">Apply</button></div>`).join('');
  const selected=lpPending?null:lpWitness;
  $('panes').innerHTML=`<article class="pane"><div class="pane-head"><div class="pane-index">PANE 1 / PRIMAL</div><h2>Feasible region and constraint lines</h2><p class="small">${esc(a.primal.status)}${a.primal.value!==null?' · exact optimum '+esc(a.primal.value):''}</p></div><div class="canvas">${primalSVG(model,a)}</div><div class="marks">${model.A.map((r,i)=>`<span class="mark" ${attrs(0,'b:'+i)}>a${i+1} = (${r.map(esc).join(', ')}), b${i+1} = ${esc(model.b[i])}</span><span class="mark" ${attrs(0,'active:'+i)}>active a${i+1}${selected?' = '+(LP.membership(model,selected.x,selected.y).slacks[i]==='0'):''}</span>`).join('')}<span class="mark" ${attrs(0,'x:0')}>x₁</span><span class="mark" ${attrs(0,'x:1')}>x₂</span></div><div class="edit">${editor(0)}</div></article>
  <article class="pane"><div class="pane-head"><div class="pane-index">PANE 2 / DUAL</div><h2>Dual coordinates and objective</h2><p class="small">${esc(a.dual.status)} · ${model.b.length} coordinates; a 2D primal does not imply a 2D dual</p></div><div class="canvas">${dualSVG(model,a)}</div><div class="marks">${model.b.map((b,i)=>`<span class="mark" ${attrs(1,'objective:'+i)}>objective coefficient ${i+1} = ${esc(b)}</span><span class="mark" ${attrs(1,'positive:'+i)}>y${i+1} &gt; 0${selected?' = '+(Q.cmp(Q.rat(selected.y[i]),Q.rat(0))>0):''}</span>`).join('')}</div><div class="edit">${editor(1)}</div></article>
  <article class="pane"><div class="pane-head"><div class="pane-index">OPTIMAL-PAIR FIBER</div><h2>${a.coupling.fiber_cardinality==='continuum'?'Infinitely many optimal lifts':a.coupling.fiber_cardinality==='one'?'One optimal lift':'No optimal lift'}</h2><p class="small">${esc(a.coupling.reason)}</p></div><div class="edit"><label>Explicit primal point x (comma-separated rationals)</label><input id="lp-x" value="${esc((selected?.x||a.primal.optimal_point||[]).join(', '))}"/><label>Explicit dual vector y (comma-separated rationals)</label><input id="lp-y" value="${esc((selected?.y||a.dual.optimal_point||[]).join(', '))}"/><button id="lp-choose" class="primary" ${a.coupling.status==='feasible'?'':'disabled'}>${selected?'Check and select this pair':'Choose this displayed example or enter another pair'}</button><p class="small">A computed example is never labeled canonical. Any entered pair must satisfy primal feasibility, dual feasibility, and zero duality gap.</p><details><summary>Complete optimal face generators and rays</summary><pre>${esc(json({primal:a.primal.optimal_face,dual:a.dual.optimal_face}))}</pre></details><details><summary>Full program and certificates</summary><pre>${esc(json(a))}</pre></details></div></article>`;
  $('laws').innerHTML='<p class="small">Program-data lens: b is exactly the primal right-hand side and the dual objective vector. PutGet, GetPut, and PutPut hold for these coefficient updates. Optimal-pair selection is a separate fiber: choose a witness explicitly, or explicitly select the Euclidean nearest policy. The nearest policy has PutGet and GetPut; it does not generally have PutPut.</p><p class="small">Positive dual coordinate ⇒ active primal inequality. The converse is not asserted. Hover an active/positive mark for the complementary-slackness incidence; hover a coefficient for exact counterfactual dependence over all admissible optimal lifts.</p>';
  if(lpPending)status('Ambiguous optimal lift · choose a pair to commit the coefficient edit','ambiguous','<p class="small">Further coefficient edits compose this preview. The accepted model is retained until a valid pair is chosen.</p><button id="lp-cancel" class="compact">Cancel pending edits</button>');
  else if(last?.lp_rejected)status('Coupled infeasible · coefficient edit rejected','infeasible',`<p class="small">Primal ${esc(last.attempt.primal.status)}; dual ${esc(last.attempt.dual.status)}. The accepted model and witness are unchanged.</p>`);
  else if(a.coupling.status!=='feasible')status(`Diagnostic model · primal ${a.primal.status}, dual ${a.dual.status}`,'infeasible');
  else if(!lpWitness)status('Optimal fiber available · explicitly select a witness','ambiguous');
  else if(last?.lift)status(`${last.lift.classification.replaceAll('_',' ')} · Euclidean squared distance ${last.lift.distance_squared}`,'ok','<p class="small">The exact KKT certificate proves the unique nearest pair. Equivariance is relative to symmetries preserving this metric.</p>');
  else status(`Selected optimal pair · exact value ${a.primal.value}`);
  $('certificate').textContent=json(last||a);
}
function chooseLP(x,y){const d=lpDisplayed(),result=LP.membership(d.model,x,y);if(!result.valid)throw Error('The supplied pair is not a valid optimal lift: '+json(result));
  lpModel=d.model;lpAnalysis=d.analysis;lpWitness={x:x.map(v=>LP.rational(v)),y:y.map(v=>LP.rational(v))};lpPending=null;last={explicit_optimal_pair:true,certificate:result};showLP();return result;}
function applyLP(pane,i,value){const baseline=lpPending?lpPending.model:lpModel,newModel=LP.edit(baseline,pane===1?'dual':'primal',i,value),a=LP.analyze(newModel);
  if(Q.key(a.model)===Q.key(lpAnalysis.model)){last={classification:'identity_update',reason:lpWitness?'GetPut preserves the selected witness':'The program coefficients are unchanged; no witness has been selected'};lpPending=null;showLP();return{accepted:true,classification:'getput'};}
  if(a.coupling.status!=='feasible'&&lpAnalysis.coupling.status==='feasible'){lpPending=null;last={lp_rejected:true,parameter:{pane,index:i,value},attempt:a};showLP();return{accepted:false,classification:'coupled_infeasible'};}
  if(a.coupling.status==='feasible'&&lpWitness&&$('lp-policy').value==='euclidean'){
    const lift=LP.lift(a.model,lpWitness,{metric:'euclidean'});lpModel=a.model;lpAnalysis=a;lpWitness=lift.witness;lpPending=null;last={classification:lift.classification,metric_policy:'euclidean',lift};showLP();return{accepted:true,classification:lift.classification};}
  if(a.coupling.status==='feasible'&&a.coupling.fiber_cardinality==='continuum'){lpPending={model:a.model,analysis:a};last={classification:'ambiguous_multi_lift',attempt:a};showLP();return{accepted:false,classification:'ambiguous_multi_lift'};}
  lpModel=a.model;lpAnalysis=a;lpPending=null;lpWitness=a.coupling.status==='feasible'?{x:a.primal.optimal_point,y:a.dual.optimal_point}:null;last={classification:a.coupling.classification,analysis:a};showLP();return{accepted:true,classification:a.coupling.classification};}
function hoverLP(i,m){clearHighlight();highlightMark(i,m,'source');const d=lpDisplayed();
  if(m.startsWith('b:')||m.startsWith('objective:')){const k=Number(m.split(':')[1]);if(lpPending||!lpWitness){$('provenance').textContent='Choose a baseline optimal pair before asking which witness observations can change.';$('provenance-json').textContent='';return null;}
    const dep=LP.dependencies(lpModel,k,lpWitness);for(const j of dep.dependent.dual_objective)highlightMark(1,'objective:'+j,'dependent');for(const j of dep.dependent.dual_coordinates)highlightMark(1,'y:'+j,'dependent');for(const j of dep.dependent.dual_positive)highlightMark(1,'positive:'+j,'dependent');for(const j of dep.dependent.primal_coordinates)highlightMark(0,'x:'+j,'dependent');for(const j of dep.dependent.primal_active)highlightMark(0,'active:'+j,'dependent');if(i===1&&dep.perturbations_exist)highlightMark(0,'b:'+k,'dependent');
    $('provenance').textContent=dep.perturbations_exist?'Exact existential sensitivity over every rational change of this one coefficient admitting an optimal pair. The sign arrangement covers the whole parameter line; nonhighlighted observations have invariance certificates.':'No distinct coefficient value admits an optimal pair; strict dependence is vacuous.';$('provenance-json').textContent=json(dep);return dep;
  }
  if(m.startsWith('active:')||m.startsWith('positive:')){const k=Number(m.split(':')[1]);highlightMark(0,'active:'+k,'incidence');highlightMark(1,'positive:'+k,'incidence');highlightMark(1,'y:'+k,'incidence');let pair=null;if(lpWitness&&!lpPending){const cert=LP.membership(lpModel,lpWitness.x,lpWitness.y);pair={index:k,slack:cert.slacks[k],dual:lpWitness.y[k],product:cert.products[k]};}$('provenance').textContent=lpPending?'Complementary-slackness incidence only: no selected witness belongs to this pending preview. Choose a pair before reading slack or multiplier values.':'Complementary-slackness incidence for this indexed inequality and multiplier. This incidence is distinct from counterfactual dependence; a zero multiplier may accompany an active constraint.';$('provenance-json').textContent=json(pair);return pair;}
  $('provenance').textContent='This mark is a witness observation. Hover a primal bound or dual objective coefficient to ask a precise fixed-complement counterfactual.';return null;
}
function selectWorld(which){active=typeof which==='number'?which:all.findIndex(x=>x.id===which);if(active<0||active>=all.length)throw Error('Unknown coupled system');$('world-select').value=String(active);pending=null;last=null;lpPending=null;cycleSource=null;clearHighlight();$('provenance').textContent='Hover a mark to compute exact cross-view dependencies.';$('provenance-json').textContent='';
  if(current().mode==='finite'){sid=index().states[0].id;showFinite();}else{const item=models[current().index];lpAnalysis=LP.analyze(item.model);lpModel=lpAnalysis.model;lpWitness=lpAnalysis.coupling.fiber_cardinality==='one'?{x:lpAnalysis.primal.optimal_point,y:lpAnalysis.dual.optimal_point}:null;showLP();}}
function error(e){status(e.message||String(e),'infeasible');}
$('world-select').innerHTML=all.map((w,i)=>`<option value="${i}">${esc(w.title)}</option>`).join('');
$('world-select').addEventListener('change',e=>{try{selectWorld(Number(e.target.value));}catch(e){error(e);}});
$('state-select').addEventListener('change',e=>{sid=e.target.value;pending=null;last=null;showFinite();});
$('reset').addEventListener('click',()=>selectWorld(active));
document.addEventListener('change',e=>{try{if(e.target.matches('[data-target-pane]'))applyFinite(Number(e.target.dataset.targetPane),Number(e.target.value));if(e.target.matches('[data-lp-pane]'))applyLP(Number(e.target.dataset.lpPane),Number(e.target.dataset.lpIndex),e.target.value);}catch(err){error(err);}});
document.addEventListener('click',e=>{const el=e.target.closest('button,[data-matrix-row],[data-cycle-node]');if(!el)return;try{
  if(el.id==='choose-fiber')applyFinite(pending.pane,pending.target_index,$('fiber-picker').value);
  else if(el.id==='cancel-fiber'){pending=null;last=null;showFinite();}
  else if(el.id==='lp-choose'){const parse=id=>$(id).value.trim()?$(id).value.split(',').map(s=>s.trim()):[];chooseLP(parse('lp-x'),parse('lp-y'));}
  else if(el.id==='lp-cancel'){lpPending=null;last={classification:'cancelled_preview'};showLP();}
  else if(el.hasAttribute('data-lp-apply')){const[p,i]=el.dataset.lpApply.split(':').map(Number),inp=document.querySelector(`[data-lp-pane="${p}"][data-lp-index="${i}"]`);applyLP(p,i,inp.value);}
  else if(el.hasAttribute('data-word-submit')){const i=Number(el.dataset.wordSubmit),input=document.querySelector(`[data-word-pane="${i}"]`).value.trim(),word=input?input.split(/[ ,]+/).map(Number):[],ti=world().panes[i].targets.findIndex(v=>Q.key(v.word)===Q.key(word));if(ti<0)throw Error('That word is not a reduced history in this exact domain');applyFinite(i,ti);}
  else if(el.hasAttribute('data-matrix-row'))assignImage(Number(el.dataset.pane),Number(el.dataset.matrixRow),Number(el.dataset.matrixCol));
  else if(el.hasAttribute('data-cycle-node')){const p=Number(el.dataset.pane),n=Number(el.dataset.cycleNode);if(cycleSource&&cycleSource.pane===p){assignImage(p,cycleSource.node,n);cycleSource=null;}else{cycleSource={pane:p,node:n};status('Cycle edit · now click the desired image label');}}
}catch(err){error(err);}});
document.addEventListener('pointerover',e=>{const el=e.target.closest('[data-mark][data-pane]');if(!el||drag)return;try{if(current().mode==='finite')hoverFinite(Number(el.dataset.pane),el.dataset.mark);else hoverLP(Number(el.dataset.pane),el.dataset.mark);}catch(err){error(err);}});
document.addEventListener('focusin',e=>{if(e.target.matches('[data-mark][data-pane]')){try{current().mode==='finite'?hoverFinite(Number(e.target.dataset.pane),e.target.dataset.mark):hoverLP(Number(e.target.dataset.pane),e.target.dataset.mark);}catch(err){error(err);}}});
document.addEventListener('pointerdown',e=>{const el=e.target.closest('[data-wire-source],[data-lp-drag]');if(!el)return;e.preventDefault();if(el.hasAttribute('data-wire-source'))drag={kind:'wire',pane:Number(el.dataset.pane),source:Number(el.dataset.wireSource)};else{const svgEl=el.closest('svg');drag={kind:'lp',index:Number(el.dataset.lpDrag),rect:svgEl.getBoundingClientRect(),matrix:svgEl.getScreenCTM?svgEl.getScreenCTM().inverse():null,frame:{...lpFrame}};}});
document.addEventListener('pointerup',e=>{if(!drag)return;const d=drag;drag=null;try{if(d.kind==='wire'){const el=document.elementFromPoint(e.clientX,e.clientY)?.closest('[data-wire-out]');if(el&&Number(el.dataset.pane)===d.pane)assignImage(d.pane,d.source,Number(el.dataset.wireOut));}else{const sx=d.matrix?d.matrix.a*e.clientX+d.matrix.c*e.clientY+d.matrix.e:(e.clientX-d.rect.left)*360/d.rect.width,sy=d.matrix?d.matrix.b*e.clientX+d.matrix.d*e.clientY+d.matrix.f:(e.clientY-d.rect.top)*295/d.rect.height,x=(sx-48)/d.frame.scale+d.frame.lo,y=(258-sy)/d.frame.scale+d.frame.lo;const row=lpDisplayed().model.A[d.index].map(Q.rat),xr=Q.rat(`${Math.round(x*20)}/20`),yr=Q.rat(`${Math.round(y*20)}/20`),value=Q.add(mulQ(row[0],xr),mulQ(row[1],yr));applyLP(0,d.index,Q.rstr(value));}}catch(err){error(err);}});
root.Q73UI={selectWorld,applyFinite,hoverFinite,applyLP,chooseLP,hoverLP,
  state:()=>({mode:current().mode,worldId:current().id,finiteState:sid,pending,
    lpModel,lpWitness,lpPending,last}),worlds:all.map(x=>x.id)};
if(all.length)selectWorld(0);else status('No mathematical systems were supplied','infeasible');
})(typeof globalThis!=='undefined'?globalThis:this);
