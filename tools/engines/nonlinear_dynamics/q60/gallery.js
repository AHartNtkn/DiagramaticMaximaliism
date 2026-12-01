'use strict';
// All arithmetic below is for display. Exact claims come from the checked payload.
const C={teal:'#007d77',blue:'#355cb7',amber:'#b67b29',rose:'#bb5473',ink:'#304c58',gray:'#b7c6c7'};
const escapeHTML=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function calc(a,v){
  if(!a)return NaN;
  const op=a[0];
  if(op==='number')return Number(a[1])/Number(a[2]);
  if(op==='symbol')return v[a[1]];
  if(op==='constant')return {pi:Math.PI,e:Math.E,infinity:Infinity,negative_infinity:-Infinity}[a[1]];
  const b=a.slice(1).map(x=>calc(x,v));
  if(op==='add')return b.reduce((x,y)=>x+y,0);
  if(op==='mul')return b.reduce((x,y)=>x*y,1);
  if(op==='pow')return Math.pow(b[0],b[1]);
  if(op==='max')return Math.max(...b);
  if(op==='min')return Math.min(...b);
  return {sin:Math.sin,cos:Math.cos,exp:Math.exp,log:Math.log,abs:Math.abs}[op](b[0]);
}
function num(s){if(typeof s==='number')return s;const a=String(s).split('/');return Number(a[0])/(a.length>1?Number(a[1]):1);}
function fmt(x,n=4){return Number.isFinite(x)?x.toFixed(n).replace(/\.?0+$/,''):'outside finite branch';}
function label(x,y,text,color=C.ink,size=11){return `<text x="${x}" y="${y}" fill="${color}" font-size="${size}" font-family="system-ui,sans-serif">${escapeHTML(text)}</text>`;}
function line(x1,y1,x2,y2,color=C.gray,width=1,dash=''){return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="${width}" ${dash?`stroke-dasharray="${dash}"`:''}/>`;}
function frame(xmin,xmax,ymin,ymax,equalAspect=false){
  const scale=equalAspect?Math.min(530/(xmax-xmin),260/(ymax-ymin)):null;
  const sx=equalAspect?scale:530/(xmax-xmin),sy=equalAspect?scale:260/(ymax-ymin);
  const left=42+(530-sx*(xmax-xmin))/2,bottom=290-(260-sy*(ymax-ymin))/2;
  const X=x=>left+(x-xmin)*sx,Y=y=>bottom-(y-ymin)*sy;
  let svg='';
  for(let i=0;i<=4;i++){let x=xmin+(xmax-xmin)*i/4,y=ymin+(ymax-ymin)*i/4;svg+=line(X(x),Y(ymax),X(x),Y(ymin),'#e9efea')+line(X(xmin),Y(y),X(xmax),Y(y),'#e9efea')+label(X(x)-10,Y(ymin)+19,fmt(x,2),'#71858b',9)+label(X(xmin)-36,Y(y)+3,fmt(y,2),'#71858b',9);}
  if(xmin<=0&&xmax>=0)svg+=line(X(0),Y(ymax),X(0),Y(ymin),'#9aafb0');
  if(ymin<=0&&ymax>=0)svg+=line(X(xmin),Y(0),X(xmax),Y(0),'#9aafb0');
  return {X,Y,svg,xmin,xmax,ymin,ymax};
}
function path(points,f,color=C.teal,width=2,dash=''){
  let d='',open=false;
  for(const [x,y] of points){if(!Number.isFinite(x)||!Number.isFinite(y)||Math.abs(f.X(x))>20000||Math.abs(f.Y(y))>20000){open=false;continue;}d+=(open?'L':'M')+f.X(x).toFixed(3)+','+f.Y(y).toFixed(3);open=true;}
  return `<path d="${d}" fill="none" stroke="${color}" stroke-width="${width}" ${dash?`stroke-dasharray="${dash}"`:''}/>`;
}
function arrow(x,y,dx,dy,color){const length=Math.hypot(dx,dy);if(!length||!Number.isFinite(length))return '';dx*=10/length;dy*=10/length;return line(x-dx*.4,y-dy*.4,x+dx*.6,y+dy*.6,color,.8)+line(x+dx*.6,y+dy*.6,x+dx*.2-dy*.25,y+dy*.2+dx*.25,color,.8)+line(x+dx*.6,y+dy*.6,x+dx*.2+dy*.25,y+dy*.2-dx*.25,color,.8);}
function contour(fun,level,f,color){let result='';const n=52;
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    const x=f.xmin+(f.xmax-f.xmin)*i/n,y=f.ymin+(f.ymax-f.ymin)*j/n,dx=(f.xmax-f.xmin)/n,dy=(f.ymax-f.ymin)/n;
    const pts=[[x,y],[x+dx,y],[x+dx,y+dy],[x,y+dy]],vals=pts.map(p=>fun(...p)-level),cross=[];
    for(let k=0;k<4;k++){let l=(k+1)%4;if(Number.isFinite(vals[k])&&Number.isFinite(vals[l])&&(vals[k]<=0)!==(vals[l]<=0)){let t=vals[k]/(vals[k]-vals[l]);cross.push([pts[k][0]+t*(pts[l][0]-pts[k][0]),pts[k][1]+t*(pts[l][1]-pts[k][1])]);}}
    if(cross.length===2)result+=path(cross,f,color,1.5);
  }return result;
}
function flowPlot(scene,v){const spec=scene.spec,p=scene.plot,c=p.checked,state=spec.state||[],eq=p.raw.equations||[];
  if(state.length===1){let f=frame(-3,3,-4,4),points=[];for(let i=0;i<=300;i++){let x=-3+6*i/300;points.push([x,calc(eq[0],{...v,[state[0]]:x})]);}return {svg:f.svg+path(points,f,C.teal)+label(45,19,'Scalar vector field · sampled'),readout:'Numerical graph of the supplied equation; inspect the certificate status for supported claims.'};}
  if(state.length!==2)return {svg:label(35,80,'No planar display rule for this specification.'),readout:'Uncertified diagnostic'};
  let positive=(spec.domain||[]).length>0, equilibrium=c.equilibrium?c.equilibrium.map(x=>calc(x,v)):[0,0];
  let xr=positive?Math.max(2,3*equilibrium[0]):2.5,yr=positive?Math.max(2,3*equilibrium[1]):2.5;
  const f=frame(positive?.02:-xr,xr,positive?.02:-yr,yr,true),at=(x,y)=>({...v,[state[0]]:x,[state[1]]:y});let svg=f.svg;
  const vector=(x,y)=>eq.map(e=>calc(e,at(x,y)));
  if(c.quadratic&&c.annulus){let lo=calc(c.annulus.lower_level,v),hi=calc(c.annulus.upper_level,v);if(lo>0&&hi>lo){for(const [level,color] of [[lo,C.amber],[hi,C.amber]]){let pts=[];for(let j=0;j<=240;j++){let t=2*Math.PI*j/240,x=Math.cos(t),y=Math.sin(t),q=calc(c.quadratic,at(x,y)),r=Math.sqrt(level/q);pts.push([r*x,r*y]);}svg+=path(pts,f,color,2,'6 3');}}}
  if(c.circle&&Math.abs(calc(c.circle.condition,v))<1e-12&&calc(c.circle.level,v)>0){const r=Math.sqrt(calc(c.circle.level,v)),points=[];for(let j=0;j<=240;j++){const t=2*Math.PI*j/240;points.push([r*Math.cos(t),r*Math.sin(t)]);}svg+=path(points,f,C.rose,2.5);}
  if(c.centered_potential){const H=(x,y)=>calc(c.centered_potential,at(x,y));for(const level of [.15,.45,.9,1.5])svg+=contour(H,level,f,C.blue);}
  for(let i=0;i<17;i++)for(let j=0;j<12;j++){const x=f.xmin+(i+.5)*(f.xmax-f.xmin)/17,y=f.ymin+(j+.5)*(f.ymax-f.ymin)/12,[dx,dy]=vector(x,y);svg+=arrow(f.X(x),f.Y(y),f.X(x+dx)-f.X(x),f.Y(y+dy)-f.Y(y),'#96b2b3');}
  const seeds=spec.view?.initial_points|| (positive?[[equilibrium[0]*.5,equilibrium[1]*.7],[equilibrium[0]*1.5,equilibrium[1]*1.3]]:[[.3,.2],[1.8,.2],[-1.6,-.8]]);
  for(const seed of seeds){let x=num(seed[0]),y=num(seed[1]),pts=[[x,y]],dt=.025;
    for(let j=0;j<650;j++){const a=vector(x,y),b=vector(x+dt*a[0]/2,y+dt*a[1]/2),c1=vector(x+dt*b[0]/2,y+dt*b[1]/2),d=vector(x+dt*c1[0],y+dt*c1[1]);x+=dt*(a[0]+2*b[0]+2*c1[0]+d[0])/6;y+=dt*(a[1]+2*b[1]+2*c1[1]+d[1])/6;if(!Number.isFinite(x+y)||x<f.xmin||x>f.xmax||y<f.ymin||y>f.ymax)break;pts.push([x,y]);}svg+=path(pts,f,C.teal,1.7);}
  svg+=`<circle cx="${f.X(equilibrium[0])}" cy="${f.Y(equilibrium[1])}" r="4" fill="${C.rose}"/>`+label(45,19,'Vector field / trajectories · numerical sampling');
  return {svg,readout:positive?'Blue: potential level sets. Teal: RK4 diagnostic trajectories. Rose: checked positive equilibrium.':'Amber: certified trapping level formulas, when applicable. Teal: RK4 diagnostic trajectories. Rose: equilibrium.'};
}
function convexPlot(scene,v){let s=scene.spec,p=scene.plot,c=p.checked,xname=s.variable,yname=s.dual_variable,y=v[yname],f=frame(s.domain?.[0]==='0'?0:-2.2,2.5,-2,5.5),graph=[],dual=NaN;
  if(c.dual_branches){let branches=c.dual_branches;if(branches[0]?.condition)dual=calc(branches.find(b=>(b.condition==='nonpositive')===(y<=0))?.ast,v);else{const domain=c.dual_domain?.map(a=>calc(a,v));if(domain&&y>=domain[0]-1e-12&&y<=domain[1]+1e-12)dual=Math.max(...branches.map(b=>calc(b.ast,v)));}}
  for(let j=0;j<=300;j++){let x=f.xmin+(f.xmax-f.xmin)*j/300;graph.push([x,calc(p.raw.expression,{...v,[xname]:x})]);}
  let svg=f.svg+path(graph,f,C.blue,2.5);
  if(Number.isFinite(dual))svg+=path([[f.xmin,y*f.xmin-dual],[f.xmax,y*f.xmax-dual]],f,C.amber,2);
  const x=v[xname],fx=calc(p.raw.expression,v),support=y*x-dual;
  if(Number.isFinite(support))svg+=line(f.X(x),f.Y(fx),f.X(x),f.Y(support),C.teal,4);
  svg+=`<circle cx="${f.X(x)}" cy="${f.Y(fx)}" r="4" fill="${C.blue}"/>`+label(45,19,'Function (blue), supporting line (amber), Fenchel gap (teal)');
  return {svg,readout:Number.isFinite(dual)?`Approximate f*(y) = ${fmt(dual,6)}; f(x)+f*(y)−xy = ${fmt(fx+dual-x*y,6)}. Exact equality is stated in the checked witness.`:'The conjugate is +∞ outside the finite dual domain. No finite supporting line is asserted here.'};
}
function curvePlot(scene,v){let s=scene.spec,p=scene.plot,c=p.checked,tname=s.parameter,control=p.controls.find(c=>c.name===tname),lo=control?.min??0,hi=control?.max??2*Math.PI;
  const evaluate=(expressions,t)=>expressions.map(e=>calc(e,{...v,[tname]:t}));let curve=[],center=[];
  for(let j=0;j<=400;j++){let t=lo+(hi-lo)*j/400;curve.push(evaluate(p.raw.curve,t));if(c.center)center.push(evaluate(c.center,t));}
  const finite=[...curve,...center].filter(pt=>pt.every(Number.isFinite)),radius=Math.max(1,...finite.flat().map(Math.abs))*1.15,f=frame(-radius,radius,-radius,radius,true);
  let svg=f.svg+path(curve,f,C.blue,2.3)+path(center,f,C.teal,2.5);
  for(const singularity of c.singularities||[]){const point=singularity.point.map(e=>calc(e,v));svg+=`<circle cx="${f.X(point[0])}" cy="${f.Y(point[1])}" r="4" fill="${C.rose}"/>`;}
  const point=evaluate(p.raw.curve,v[tname]),focus=c.center?evaluate(c.center,v[tname]):null;
  if(focus){svg+=path([point,focus],f,C.amber,1.6,'5 3')+`<circle cx="${f.X(focus[0])}" cy="${f.Y(focus[1])}" r="4" fill="${C.teal}"/>`;}
  svg+=`<circle cx="${f.X(point[0])}" cy="${f.Y(point[1])}" r="4" fill="${C.blue}"/>`+label(45,19,'Curve (blue), normal envelope (teal), selected normal (amber)');
  return {svg,readout:c.curvature?`Approximate curvature κ = ${fmt(calc(c.curvature,v),6)}. Cusp counts and degeneracies are exact certificate conclusions.`:'Curvature or singularity certification is unsupported for this input.'};
}
function entropy(p){return p.reduce((sum,x)=>x>0?sum-x*Math.log2(x):sum,0);}
function marginal(p,axes){const out=Array(1<<axes.length).fill(0);for(let i=0;i<8;i++){let key=0;for(const a of axes)key=key*2+((i>>(2-a))&1);out[key]+=p[i];}return out;}
function distributionPlot(scene,v){let s=scene.spec,p=scene.plot.raw.p.map(e=>calc(e,v)),H=entropy(p),one=[0,1,2].map(i=>entropy(marginal(p,[i]))),two=[[0,1],[0,2],[1,2]].map(a=>entropy(marginal(p,a))),I=one.reduce((a,b)=>a+b,0)-two.reduce((a,b)=>a+b,0)+H,U=one[0]+one[1]-two[0],V=U-I,svg=label(25,22,'Eight joint masses · all bars nonnegative',C.ink,12);
  for(let i=0;i<8;i++){let height=Math.max(0,p[i])*420,x=28+i*69;svg+=`<rect x="${x}" y="${153-height}" width="43" height="${height}" rx="2" fill="${i%2?C.teal:C.blue}" opacity=".86"/>`+label(x+8,170,i.toString(2).padStart(3,'0'),'#617b81',9)+label(x+2,143-height,fmt(p[i],3),'#617b81',9);}
  svg+=line(20,153,580,153)+label(25,194,'Pairwise marginals: unchanged along the fiber coordinate',C.ink,11);
  const pairs=[[0,1],[0,2],[1,2]];for(let j=0;j<3;j++){let masses=marginal(p,pairs[j]);svg+=label(28+j*190,215,['XY','XZ','YZ'][j],C.blue,11);for(let k=0;k<4;k++){let x=55+j*190+k*31,h=Math.max(0,masses[k])*75;svg+=`<rect x="${x}" y="${265-h}" width="22" height="${h}" fill="${C.gray}"/>`+label(x-1,280,fmt(masses[k],2),'#617b81',8);}}
  svg+=label(25,307,`Nonnegative linked coordinates: I(X;Y) = ${fmt(Math.max(0,U),5)}; I(X;Y|Z) = ${fmt(Math.max(0,V),5)}`,C.teal,10);
  return {svg,readout:`Approximate H(X,Y,Z) = ${fmt(H,7)} bits; interaction information = ${fmt(I,7)} bits. Exact rational bounds are in the checked witness.`};
}
function scoped(scene,v){
  if(!Object.values(v).every(Number.isFinite))return false;
  const predicates={real:Number.isFinite,positive:x=>x>0,nonnegative:x=>x>=0,negative:x=>x<0,nonzero:x=>x!==0,integer:Number.isInteger};
  for(const [name,attributes] of Object.entries(scene.spec.symbols||{}))if(name in v){
    for(const [assumption,expected] of Object.entries(attributes))if(predicates[assumption]&&predicates[assumption](v[name])!==expected)return false;
  }
  for(const [name,bounds] of Object.entries(scene.spec.parameter_bounds||{})){
    if(!(name in v)||v[name]<num(bounds[0])||v[name]>num(bounds[1]))return false;
  }
  const domain=scene.spec.kind==='convex'?scene.spec.domain:null,name=scene.spec.variable;
  if(domain&&name in v&&((domain[0]!==null&&v[name]<num(domain[0]))||(domain[1]!==null&&v[name]>num(domain[1]))))return false;
  return (scene.plot.positive||[]).every(e=>{const value=calc(e,v);return Number.isFinite(value)&&value>0;});
}
function draw(scene,card,v){let result;try{result=({flow:flowPlot,convex:convexPlot,curve:curvePlot,distribution:distributionPlot}[scene.spec.kind]||(()=>({svg:label(30,80,'No display rule.'),readout:'Uncertified diagnostic'})))(scene,v);}catch(error){result={svg:label(30,80,'Display unavailable at these values.'),readout:error.message};}
  card.querySelector('svg').innerHTML=result.svg;
  card.querySelector('.readout').textContent=result.readout;
  card.querySelector('.scopewarning').textContent=scoped(scene,v)?'':'Current controls are outside the certified parameter scope; this display is diagnostic.';
  card.dataset.inScope=String(scoped(scene,v));
}
function cardFor(scene){const element=document.createElement('section');element.className='card';element.dataset.kind=scene.spec.kind;element.dataset.scene=scene.id;
  const certified=scene.verdict.status==='Certified',title=scene.spec.title||scene.spec.id||scene.id,claims=scene.verdict.claims||[scene.plot.diagnostic||scene.verdict.error||'The frozen inference vocabulary did not produce an accepted certificate.'];
  element.innerHTML=`<div class="cardhead"><div><div class="kind">${escapeHTML(scene.spec.kind)} · ${escapeHTML(scene.id)}</div><h2>${escapeHTML(title)}</h2></div><span class="badge ${certified?'':'diagnostic'}">${certified?'Certified':'Uncertified diagnostic'}</span></div><div class="cardbody"><div class="visual"><svg viewBox="0 0 600 330" role="img" aria-label="${escapeHTML(title)} interactive mathematical view"></svg><div class="controls"></div><div class="readout"></div><div class="scopewarning caption"></div><div class="caption">Display geometry is sampled; certificate badges apply to the exact statements and parameter scopes.</div></div><aside class="certinfo"><h3>${certified?'Independently checked scope':'Recorded inference boundary'}</h3><ul class="claims">${claims.map(x=>`<li>${escapeHTML(typeof x==='string'?x:JSON.stringify(x))}</li>`).join('')}</ul><div class="digest">Certificate SHA-256<br>${scene.certificate_sha256}</div></aside></div><details><summary>Inspect raw symbolic input and isolated checker output</summary><pre>${escapeHTML(JSON.stringify({input:scene.spec,checker:scene.verdict},null,2))}</pre></details>`;
  if(Object.keys(scene.plot.formulas||{}).length){const formulas=document.createElement('div');formulas.className='formula';formulas.textContent=Object.entries(scene.plot.formulas).map(([name,value])=>name+' = '+(Array.isArray(value)?value.join(', '):value)).join('\n');element.querySelector('.certinfo').insertBefore(formulas,element.querySelector('.digest'));}
  const values={},controls=element.querySelector('.controls');
  for(const c of scene.plot.controls){values[c.name]=c.value;let labelEl=document.createElement('label');labelEl.className='control';labelEl.innerHTML=`<span class="controltop"><strong>${escapeHTML(c.name)}</strong><output>${fmt(c.value,5)}</output></span><input type="range" aria-label="${escapeHTML(c.name)}" min="${c.min}" max="${c.max}" value="${c.value}" step="${c.step}">`;const range=labelEl.querySelector('input');range.addEventListener('input',()=>{values[c.name]=Number(range.value);labelEl.querySelector('output').textContent=fmt(values[c.name],5);draw(scene,element,values);});controls.append(labelEl);}
  draw(scene,element,values);return element;
}
// SHA-256 fallback supports file:// viewers without WebCrypto; no remote library.
function sha256(text){const bytes=new TextEncoder().encode(text),length=bytes.length,total=Math.ceil((length+9)/64)*64,data=new Uint8Array(total);data.set(bytes);data[length]=128;const view=new DataView(data.buffer);view.setUint32(total-8,Math.floor(length*8/4294967296));view.setUint32(total-4,length*8>>>0);
  const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2],H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],rotate=(x,n)=>(x>>>n)|(x<<(32-n));
  for(let offset=0;offset<total;offset+=64){const w=new Uint32Array(64);for(let i=0;i<16;i++)w[i]=view.getUint32(offset+4*i);for(let i=16;i<64;i++){let a=w[i-15],b=w[i-2];w[i]=(w[i-16]+(rotate(a,7)^rotate(a,18)^(a>>>3))+w[i-7]+(rotate(b,17)^rotate(b,19)^(b>>>10)))>>>0;}let [a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(rotate(e,6)^rotate(e,11)^rotate(e,25))+((e&f)^(~e&g))+K[i]+w[i])>>>0,t2=((rotate(a,2)^rotate(a,13)^rotate(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}[a,b,c,d,e,f,g,h].forEach((x,i)=>H[i]=(H[i]+x)>>>0);}
  return H.map(x=>x.toString(16).padStart(8,'0')).join('');
}
function start(){const payloadElement=document.getElementById('payload'),raw=payloadElement.textContent,integrity=document.getElementById('integrity');try{if(sha256(raw)!==payloadElement.dataset.sha256)throw Error('Payload digest mismatch');const payload=JSON.parse(raw);for(const entry of payload.scenes)if(sha256(entry.encoded)!==entry.sha256)throw Error('View digest mismatch');const scenes=payload.scenes.map(x=>JSON.parse(x.encoded));for(const scene of scenes)document.getElementById('gallery').append(cardFor(scene));integrity.textContent=`SHA-256 verified · ${scenes.length} views · ${scenes.filter(x=>x.verdict.status==='Certified').length} accepted certificates`;integrity.className='integrity';document.documentElement.dataset.integrity='verified';window.Q60={scenes,calc,sha256,entropy,marginal};}catch(error){integrity.textContent='Integrity verification failed: '+error.message;integrity.className='integrity failed';document.documentElement.dataset.integrity='failed';}}
for(const button of document.querySelectorAll('nav button'))button.addEventListener('click',()=>{document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('selected',b===button));document.querySelectorAll('.card').forEach(c=>c.classList.toggle('hidden',button.dataset.filter!=='all'&&c.dataset.kind!==button.dataset.filter));});
start();
