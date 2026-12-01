/* Pure state functions are exported for the Node agreement tests. */
(function(){
"use strict";
const num=s=>String(s).split("/").map(Number).reduce((a,b)=>a/b);
function gcd(a,b){return b?gcd(b,a%b):(a<0n?-a:a);}
function rat(a,b=1n){const d=gcd(a,b)*(b<0n?-1n:1n);return [a/d,b/d];}
const Q={read(s){const [a,b="1"]=String(s).split("/");return rat(BigInt(a),BigInt(b));},
 add:(a,b)=>rat(a[0]*b[1]+b[0]*a[1],a[1]*b[1]),mul:(a,b)=>rat(a[0]*b[0],a[1]*b[1]),
 neg:a=>[-a[0],a[1]],out:a=>a[1]===1n?String(a[0]):a.join("/")};
const R={read:num,add:(a,b)=>a+b,mul:(a,b)=>a*b,neg:a=>-a,out:a=>a};
function complex(r){
  const zero=[r.read(0),r.read(0)],one=[r.read(1),r.read(0)];
  const add=(a,b)=>a.map((x,i)=>r.add(x,b[i]));
  const sub=(a,b)=>add(a,b.map(r.neg));
  const mul=(a,b)=>[r.add(r.mul(a[0],b[0]),r.neg(r.mul(a[1],b[1]))),r.add(r.mul(a[0],b[1]),r.mul(a[1],b[0]))];
  function pow(a,n){let x=one;for(let i=0;i<n;i++)x=mul(x,a);return x;}
  function evalEntry(p,uv){return p.reduce((t,[i,j,a,b])=>add(t,mul([r.read(a),r.read(b)],mul(pow([r.read(uv[0]),zero[1]],i),pow([r.read(uv[1]),zero[1]],j)))),zero);}
  function sample(m,uv){
    const [[a,b],[c,d]]=m.map(row=>row.map(p=>evalEntry(p,uv)));
    const trace=add(a,d), det=sub(mul(a,d),mul(b,c)), discriminant=add(mul(sub(a,d),sub(a,d)),mul([r.read(4),zero[1]],mul(b,c)));
    return {trace:trace.map(r.out),det:det.map(r.out),discriminant:discriminant.map(r.out)};
  }
  return {zero,one,add,sub,mul,sample,evalEntry};
}
const C=complex(R),exactSample=complex(Q).sample;
const abs=z=>Math.hypot(...z), scale=(z,k)=>z.map(x=>x*k);
function roots(trace,disc){const theta=Math.atan2(disc[1],disc[0])/2, m=Math.sqrt(abs(disc));
  const d=[m*Math.cos(theta),m*Math.sin(theta)];return [scale(C.add(trace,d),.5),scale(C.sub(trace,d),.5)];}
function dragStart(m,uv){const s=C.sample(m,uv);return {uv,roots:roots(s.trace,s.discriminant),disc:s.discriminant,reset:false};}
function convolve(a,b){const p=Array.from({length:a.length+b.length-1},()=>[0,0]);
 a.forEach((x,i)=>b.forEach((y,j)=>p[i+j]=C.add(p[i+j],C.mul(x,y))));return p;}
function polyAdd(a,b,sign=1){return Array.from({length:Math.max(a.length,b.length)},(_,i)=>C.add(a[i]||C.zero,scale(b[i]||C.zero,sign)));}
function legPolynomial(m,from,to){
  function entry(terms){let sum=[C.zero];for(const [i,j,a,b] of terms){
    let p=[[num(a),num(b)]];
    for(const [axis,n] of [[0,i],[1,j]])for(let k=0;k<n;k++)p=convolve(p,[[from[axis],0],[to[axis]-from[axis],0]]);
    sum=polyAdd(sum,p);
  }return sum;}
  const [[a,b],[c,d]]=m.map(row=>row.map(entry)),e=polyAdd(a,d,-1);
  return polyAdd(convolve(e,e),convolve(b,c).map(z=>scale(z,4)));
}
function dragStep(m,state,to){
  // Subdivide until the entire discriminant arc lies in a disk excluding zero.
  // Transport the square root of the discriminant, independent of trace drift.
  function step(st,end,depth){
    const p=legPolynomial(m,st.uv,end),radius=p.slice(1).reduce((s,z)=>s+abs(z),0);
    if(!(abs(p[0])>radius*(1+1e-12))){if(depth>=22||!abs(p[0]))return null;
      const mid=st.uv.map((x,i)=>(x+end[i])/2),left=step(st,mid,depth+1);return left&&step(left,end,depth+1);}
    const next=dragStart(m,end),oldGap=C.sub(...st.roots),newGap=C.sub(...next.roots);
    if(oldGap[0]*newGap[0]+oldGap[1]*newGap[1]<0)next.roots.reverse();return next;
  }
  return step(state,to,0)||{...dragStart(m,to),reset:true};
}
function matchesRestrictions(f){
 const m=f.input.matrix;
 if(!Array.isArray(m)||m.length!==2)return false;
 const degree=2*Math.max(0,...m.flat().flatMap(terms=>terms.map(t=>t[0]+t[1])));
 function scalar(p,t){return Q.out(p.slice().reverse().reduce((v,c)=>Q.add(Q.mul(v,t),Q.read(c)),Q.read(0)));}
 for(const [i,seg] of f.segments.entries()){
   if(!Array.isArray(seg.real)||!Array.isArray(seg.imag)||Math.max(seg.real.length,seg.imag.length)>degree+1)return false;
   const a=f.input.vertices[i].map(Q.read),b=f.input.vertices[i+1].map(Q.read);
   for(let j=0;j<=degree;j++){
     const t=rat(BigInt(j),BigInt(Math.max(1,degree))),uv=a.map((x,k)=>Q.out(Q.add(x,Q.mul(t,Q.add(b[k],Q.neg(x))))));
     const d=exactSample(m,uv).discriminant;
     if(scalar(seg.real,t)!==d[0]||scalar(seg.imag,t)!==d[1])return false;
   }
 }
 return true;
}
function playable(f){
  const v=f.input?.vertices, seg=f.segments;
  if(f.valid!==true||!Number.isInteger(f.winding)||f.swap!==Boolean(Math.abs(f.winding)%2)||!Array.isArray(v)||v.length<2||JSON.stringify(v[0])!==JSON.stringify(v[v.length-1])||seg?.length!==v.length-1||f.vertex_zeros?.length)return false;
  let winding=0;
  const cmp=(a,b)=>{const n=a[0]*b[1]-b[0]*a[1];return n<0n?-1:n>0n?1:0;};
  const rational=s=>typeof s==="string"&&/^-?(?:0|[1-9][0-9]*)(?:\/[1-9][0-9]*)?$/.test(s);
  for(const s of seg){if(!Array.isArray(s.zero_intervals)||s.zero_intervals.length||!Array.isArray(s.crossings))return false;
    let previous=Q.read(0);
    for(const c of s.crossings){
      if(![-1,0,1].includes(c.direction)||![-1,1].includes(c.real_sign)||!Array.isArray(c.interval)||c.interval.length!==2||!c.interval.every(rational))return false;
      const [lo,hi]=c.interval.map(Q.read);
      if(cmp(lo,previous)<0||cmp(lo,hi)>=0||cmp(hi,Q.read(1))>0)return false;
      previous=hi;if(c.real_sign>0)winding+=c.direction;
    }}
  return winding===f.winding&&matchesRestrictions(f);
}
function loopFrames(f){
  if(!playable(f))return [];const m=f.input.matrix,vertices=f.input.vertices.map(v=>v.map(num)),states=[dragStart(m,vertices[0])];
  for(let i=1;i<vertices.length;i++)for(let j=1;j<=40;j++){
    const uv=vertices[i].map((x,k)=>vertices[i-1][k]+(x-vertices[i-1][k])*j/40);
    states.push(dragStep(m,states[states.length-1],uv));
  }return states;
}
const apply=(A,v)=>A.map(row=>row.reduce((sum,x,i)=>sum+x*v[i],0));
const ellipse=e=>({center:num(e.center),major:Math.sqrt(num(e.major2))/2,minor:Math.sqrt(num(e.minor2))/2,vertical:e.axis==="imag"});
function matrixRoots(r){
 const p=r.charpoly.map(num);
 if(p.length===3)return roots([-p[1],0],[p[1]**2-4*p[0],0]);
 if(r.flags.reduce((s,f)=>s+f.algebraic,0)===3)return r.flags.flatMap(f=>Array.from({length:f.algebraic},()=>[num(f.lambda),0]));
 const [c,b,a]=p, h=b-a*a/3,k=2*a**3/27-a*b/3+c, d=(k/2)**2+(h/3)**3;
 if(d>=0){const x=Math.cbrt(-k/2+Math.sqrt(d)),y=Math.cbrt(-k/2-Math.sqrt(d));return [[x+y-a/3,0],[-(x+y)/2-a/3,Math.sqrt(3)*(x-y)/2],[-(x+y)/2-a/3,-Math.sqrt(3)*(x-y)/2]];}
 const angle=Math.acos(Math.max(-1,Math.min(1,-k/(2*Math.sqrt(-((h/3)**3))))))/3;
 return [0,1,2].map(j=>[2*Math.sqrt(-h/3)*Math.cos(angle-2*Math.PI*j/3)-a/3,0]);
}
const rings=(f,n=120)=>Array.from({length:n+1},(_,i)=>f(2*Math.PI*i/n));
function familyImage(A){
 const norm2=z=>z[0]**2+z[1]**2;
 const u=A[0].reduce((a,z)=>a+norm2(z),0),v=A[1].reduce((a,z)=>a+norm2(z),0);
 const c=A[0].reduce((a,z,i)=>a+z[0]*A[1][i][0]+z[1]*A[1][i][1],0);
 const gap=Math.hypot(u-v,2*c),theta=Math.atan2(2*c,u-v)/2;
 const a=Math.sqrt(Math.max(0,(u+v+gap)/2)),b=Math.sqrt(Math.max(0,(u+v-gap)/2));
 return rings(t=>[a*Math.cos(t)*Math.cos(theta)-b*Math.sin(t)*Math.sin(theta),a*Math.cos(t)*Math.sin(theta)+b*Math.sin(t)*Math.cos(theta)]);
}
function eigenbasisCondition(A,values){
 const [[a,b],[c,d]]=A;
 if(!abs(C.sub(...values))){
   if(!abs(b)&&!abs(c)&&!abs(C.sub(a,d)))return {condition:1,basis:"orthonormal choice at scalar matrix"};
   const diff=C.sub(a,d),disc=C.add(C.mul(diff,diff),scale(C.mul(b,c),4));
   return {condition:null,basis:abs(disc)?"unresolved at drawing precision":"no eigenbasis at defective repeated root"};
 }
 // Each candidate is perpendicular in the bilinear sense to one row of A-λI.
 const vectors=values.map(z=>{
   const first=[b,C.sub(z,a)],second=[C.sub(z,d),c];
   const norm=v=>Math.hypot(...v.flat()),v=norm(first)>=norm(second)?first:second;
   return v.map(x=>scale(x,1/norm(v)));
 });
 const [x,y]=vectors,inner=x.reduce((s,z,i)=>C.add(s,C.mul([z[0],-z[1]],y[i])),C.zero);
 const area=abs(C.sub(C.mul(x[0],y[1]),C.mul(x[1],y[0])));
 return {condition:area?(1+Math.min(1,abs(inner)))/area:Infinity,basis:"simple eigenvalues"};
}
function liveGeometry(m,uv,eigenvalues=dragStart(m,uv).roots){
 const A=m.map(row=>row.map(p=>C.evalEntry(p,uv))),gap=C.sub(...eigenvalues),center=scale(C.add(...eigenvalues),.5),angle=Math.atan2(gap[1],gap[0]);
 const frob=A.flat().reduce((s,z)=>s+abs(z)**2,0),minor=Math.sqrt(Math.max(0,frob-eigenvalues.reduce((s,z)=>s+abs(z)**2,0)))/2,major=Math.hypot(minor,abs(gap)/2);
 const range=rings(t=>C.add(center,C.mul([major*Math.cos(t),minor*Math.sin(t)],[Math.cos(angle),Math.sin(angle)])));
 const image=familyImage(A),orbit=[[[0,0],[1,0]]];for(let k=0;k<2;k++)orbit.push(A.map(row=>row.reduce((t,z,i)=>C.add(t,C.mul(z,orbit[orbit.length-1][i])),C.zero)));
 const trace=C.add(A[0][0],A[1][1]),det=C.sub(C.mul(A[0][0],A[1][1]),C.mul(A[0][1],A[1][0]));
 const largest=(frob+Math.sqrt(Math.max(0,(frob-2*abs(det))*(frob+2*abs(det)))))/2;
 const singular2=[largest,largest?abs(det)**2/largest:0];return {A,trace,det,range,image,orbit,major,minor,singular2,...eigenbasisCondition(A,eigenvalues)};
}
const api={liveGeometry,num,apply,ellipse,matrixRoots,dragStart,dragStep,exactSample,playable,loopFrames};
if(typeof module!=="undefined")module.exports=api;
if(typeof document==="undefined")return;
const doc=JSON.parse(document.getElementById("certificate").textContent), el=id=>document.getElementById(id);
const NS="http://www.w3.org/2000/svg",palette={teal:"#087c73",pink:"#b34862",blue:"#284f91",ink:"#153955"};
function node(tag,attrs={},content){const e=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);if(content!==undefined)e.textContent=content;return e;}
function option(select,label,value){const op=document.createElement("option");op.value=value;op.textContent=label;select.append(op);}
function menu(id,list){const s=el(id),groups=new Map();list.forEach((r,i)=>{const w=r.input.world;
 if(!groups.has(w)){const g=document.createElement("optgroup");g.label="World "+w;s.append(g);groups.set(w,g);}
 option(groups.get(w),r.input.label,i);});}
const compact=z=>Math.abs(z)<1e-10?"0":String(Number(z.toPrecision(4)));
function chart(id,extent,labels){
 const svg=el(id);svg.textContent="";const s=123/(extent||1);
 const xy=([x,y])=>[200+x*s,150-y*s],back=([x,y])=>[(x-200)/s,(150-y)/s];
 function add(tag,attrs,content){const n=node(tag,attrs,content);svg.append(n);return n;}
 function line(a,b,stroke,width=1,dash){const [x1,y1]=xy(a),[x2,y2]=xy(b);return add("line",{x1,y1,x2,y2,stroke,"stroke-width":width,...(dash?{"stroke-dasharray":dash}:{})});}
 function path(p,color,width=1.5,fill="none",close=false){return add("path",{d:p.map((v,i)=>(i?"L":"M")+xy(v).join(",")).join(" ")+(close?" Z":""),stroke:color,"stroke-width":width,fill,"stroke-linejoin":"round"});}
 function dot(p,r,color){const [cx,cy]=xy(p);return add("circle",{cx,cy,r,fill:color,stroke:"#fff","stroke-width":1});}
 function axes(){add("line",{x1:10,y1:150,x2:390,y2:150,class:"axis"});add("line",{x1:200,y1:8,x2:200,y2:292,class:"axis"});
 add("text",{x:384,y:142,"text-anchor":"end"},labels[0]);add("text",{x:207,y:17},labels[1]);add("text",{x:205,y:164},"0");
 const k=Math.pow(10,Math.floor(Math.log10((extent||1)*.95))),t=k*Math.max(1,Math.floor(extent/k*.8));
 for(const sign of [-1,1]){const x=200+sign*s*t,y=150-sign*s*t;add("line",{x1:x,y1:147,x2:x,y2:153,class:"axis"});add("text",{x:x+2,y:164},compact(sign*t));add("line",{x1:197,y1:y,x2:203,y2:y,class:"axis"});add("text",{x:205,y:y+4},compact(sign*t));}}
 return {svg,xy,back,s,add,line,path,dot,axes};
}

let record, family,state,frames,timer,phaseChart,trail=[],familyScale=1,liveScale=1,resetLatch=false;
function action(){
 const A=record.input.A.map(r=>r.map(num)),n=A.length,ang=num(el("yaw").value)*Math.PI/180;
 function project(v){if(n===2)return v;const x=v[0]*Math.cos(ang)-v[1]*Math.sin(ang),y=v[0]*Math.sin(ang)+v[1]*Math.cos(ang);return [x,y*.45+v[2]*Math.sqrt(1-.45**2)];}
 let curves=[];if(n===2)curves.push(rings(t=>[Math.cos(t),Math.sin(t)]));else{
 for(let j=-2;j<=2;j++){const phi=j*Math.PI/6;curves.push(rings(t=>[Math.cos(t)*Math.cos(phi),Math.sin(t)*Math.cos(phi),Math.sin(phi)]));}
 for(let j=0;j<6;j++){const phi=j*Math.PI/6;curves.push(rings(t=>[Math.cos(t)*Math.cos(phi),Math.cos(t)*Math.sin(phi),Math.sin(t)]));}}
 const vectors=record.orbit.vectors.map(v=>project(v.map(num))),images=curves.map(r=>r.map(v=>project(apply(A,v))));
 const extent=Math.max(1,...images.flat().flat().map(Math.abs),...vectors.flat().map(Math.abs));
 const view=chart("action",extent,n===2?["x","y"]:["projected x","projected y"]);view.axes();for(const r of curves)view.path(r.map(project),"#b0bdb2",.9);
 for(const r of images)view.path(r,palette.teal,n===2?2.5:1.2);
 if(n===3){
   // Draw the unit disk in each distinct two-dimensional kernel, after projection.
   const planes=new Set();
   for(const f of record.flags)for(const basis of f.bases){if(basis.length!==2)continue;const key=JSON.stringify(basis);if(planes.has(key))continue;planes.add(key);
     const a=basis[0].map(num),b=basis[1].map(num),u=scale(a,1/Math.hypot(...a)),inner=b.reduce((s,x,i)=>s+x*u[i],0);
     const w=b.map((x,i)=>x-inner*u[i]),z=scale(w,1/Math.hypot(...w));
     view.path(rings(t=>project(u.map((x,i)=>x*Math.cos(t)+z[i]*Math.sin(t)))),"#8990b1",1,"#8885ab20",true);
   }
 }
 const shown=new Set();for(const f of record.flags)for(const [level,basis] of f.bases.entries())for(const col of basis){const v=col.map(num),norm=Math.hypot(...v),p=scale(project(v),1/norm);
 const key=JSON.stringify(col);if(shown.has(key))continue;shown.add(key);
 const l=view.line([0,0],p,["#4f5a9b","#8980b1","#9a939f"][level],2,level?"4 3":null);l.append(node("title",{},'λ '+f.lambda+', ker power '+(level+1)+', direction '+col.join(", ")));}
 const it=Number(el("iter").value);view.path(vectors.slice(0,it+1),palette.pink,2);view.line([0,0],vectors[it],palette.pink,1,"4 4");view.dot(vectors[it],5,palette.pink);
 el("orbit").textContent="k = "+it+"    Aᵏv₀ = ("+record.orbit.vectors[it].join(", ")+")    ‖Aᵏv₀‖² = "+record.orbit.norm2[it]+"\nFirst peak at k = "+record.orbit.peak_index+"    peak ‖Aᵏv₀‖² = "+record.orbit.norm2[record.orbit.peak_index];
 el("yawlabel").hidden=n!==3;el("yawlabel").style.display=n===3?"":"none";
 el("projection").textContent=n===3?"Orthographic projection of the unit sphere and its image. Flag arrows show projected basis directions.":"Unit circle, its image under A, and the orbit from v₀. Coordinates are drawing approximations.";
}
function clip(p,c,s,h){const result=[];for(let i=0;i<p.length;i++){const a=p[i],b=p[(i+1)%p.length],x=c*a[0]+s*a[1]-h,y=c*b[0]+s*b[1]-h;
 if(x<=0)result.push(a);if((x<=0)!==(y<=0)){const t=x/(x-y);result.push(a.map((z,j)=>z+t*(b[j]-z)));}}return result;}
function inspect(w,prefix=""){return prefix+"z = "+JSON.stringify(w.z)+"    ε = "+w.epsilon+"\n‖E‖₂² = "+w.norm2+" ≤ ("+w.epsilon+")²\nx = "+JSON.stringify(w.x)+"\nE  [real, imaginary] per entry\n"+w.E.map(row=>JSON.stringify(row)).join("\n");}
function selectProbe(){
 const key=el("probe").value;
 if(key.startsWith("p"))el("inspector").textContent=inspect(record.perturbations[Number(key.slice(1))]);
 else if(key.startsWith("c")){const i=Number(key.slice(1)),g=record.grid,c=g.cells[i],prefix="Cell ("+(i%g.nx)+", "+Math.floor(i/g.nx)+") · "+c.status+"\n";
 el("inspector").textContent=c.witness?inspect(c.witness,prefix+"Center witness at reduced ε. Cell radius bound "+g.radius+"\n"):prefix+(c.status==="outside"?"σmin at center > ε + "+g.radius+"; the whole cell is outside.":"Membership unresolved at this resolution.");}
 else el("inspector").textContent="No stored perturbation probes or grid cells.";
}
function spectrum(){
 const nr=record.numerical_range,g=record.grid,eig=matrixRoots(record);let outline;
 if(nr.ellipse){const e=ellipse(nr.ellipse);outline=rings(t=>[e.center+(e.vertical?e.minor:e.major)*Math.cos(t),(e.vertical?e.major:e.minor)*Math.sin(t)]);}
 else{const h=Math.sqrt(num(record.gram.trace));outline=[[-h,-h],[h,-h],[h,h],[-h,h]];for(const s of nr.supports)outline=clip(outline,...s.normal.map(num),num(s.interval[1]));}
 const points=[...outline,...eig,...record.perturbations.map(w=>w.z.map(num))];
 if(g)points.push([num(g.xmin),num(g.ymin)],[num(g.xmax),num(g.ymax)]);
 const v=chart("spectrum",Math.max(1,...points.flat().map(Math.abs)),["Re","Im"]);
 const sel=el("probe");sel.textContent="";record.perturbations.forEach((w,i)=>option(sel,"z = ("+w.z.join(", ")+")","p"+i));
 if(g){const xmin=num(g.xmin),ymin=num(g.ymin),w=(num(g.xmax)-xmin)/g.nx,h=(num(g.ymax)-ymin)/g.ny;
 g.cells.forEach((c,i)=>{const j=i%g.nx,k=Math.floor(i/g.nx),[x,y]=v.xy([xmin+j*w,ymin+(k+1)*h]);
 const rect=v.add("rect",{x,y,width:w*v.s,height:h*v.s,fill:{inside:"#97d6ae",outside:"#dfe4df",boundary:"#ecd397"}[c.status],class:"gridcell"});
 rect.append(node("title",{},'Cell ('+j+', '+k+') · '+c.status));rect.onclick=()=>{sel.value="c"+i;selectProbe();};option(sel,"Cell ("+j+", "+k+") · "+c.status,"c"+i);});}
 v.axes();v.path(rings(t=>[Math.cos(t),Math.sin(t)]),"#87958f",1).setAttribute("stroke-dasharray","4 4");
 v.path(outline,palette.teal,2.5,"none",true).style.pointerEvents="none";
 for(const p of eig)v.dot(p,4.5,palette.ink).append(node("title",{},"Eigenvalue "+p.map(compact).join(", ")));
 record.perturbations.forEach((w,i)=>{const p=w.z.map(num),[cx,cy]=v.xy(p),d=v.add("circle",{cx,cy,r:7,fill:"transparent",stroke:palette.pink,"stroke-width":2});d.onclick=()=>{sel.value="p"+i;selectProbe();};});
 el("wnote").textContent=(nr.ellipse?"Exact ellipse parameters; approximate drawing.":"Finite support half-planes give an outer enclosure of W(A); polygon edges use interval upper bounds.")+" Dashed circle: |z| = 1.  ε = "+record.input.epsilon;
 selectProbe();
}
function showMatrix(){
 record=doc.records[Number(el("matrix").value)];const i=el("iter");i.max=record.orbit.vectors.length-1;i.value=record.orbit.peak_index;
 el("metrics").textContent="";for(const t of ["rank "+record.rank,"orientation "+record.orientation,"normal defect² "+record.normal_defect2,"stable "+record.stable,"contractive "+record.contractive,"diagonalizable over ℂ "+record.diagonalizable]){
 const s=document.createElement("span");s.textContent=t;el("metrics").append(s);}
 el("exact").textContent=JSON.stringify({A:record.input.A,kernel:record.kernel,charpoly:record.charpoly,minpoly:record.minpoly,invariant_factors:record.invariant_factors,gram:record.gram,flags:record.flags,numerical_range:record.numerical_range},null,2);
 action();spectrum();
}
function halt(){clearInterval(timer);timer=null;}
function moveTo(next){state=next;if(next.reset){trail=[];resetLatch=true;}trail.push(next);if(trail.length>700)trail.shift();drawLive();}
function drawLive(){
 const uv=state.uv,[cx,cy]=phaseChart.xy(uv),p=el("cursor");p.setAttribute("cx",cx);p.setAttribute("cy",cy);
 const {A,range,image,orbit,trace,det,singular2,major,minor,condition,basis}=liveGeometry(family.input.matrix,uv,state.roots);
 const v=chart("moving",Math.max(liveScale,...range.flat().map(Math.abs),...trail.flatMap(s=>s.roots.flat().map(Math.abs))),["Re λ","Im λ"]);v.axes();v.path(range,palette.teal,1.8,"none",true);
 const projected=orbit.map(col=>col.map(z=>z[0])),av=chart("familyAction",Math.max(1,...image.flat().map(Math.abs),...projected.flat().map(Math.abs)),["Re y₁","Re y₂"]);av.axes();av.path(rings(t=>[Math.cos(t),Math.sin(t)]),"#9aaea1");av.path(image,palette.teal,2.5);av.path(projected,palette.pink,2);
 projected.forEach((p,i)=>{av.dot(p,4,palette.pink);const [x,y]=av.xy(p);av.add("text",{x:x+6,y:y-6},"k="+i);});
 const fmt=z=>z[1]===0?compact(z[0]):compact(z[0])+(z[1]<0?" − ":" + ")+compact(Math.abs(z[1]))+"i";
 el("familyValues").textContent="A(u, v)  ·  numerical preview\n"+A.map(row=>"[ "+row.map(fmt).join(",  ")+" ]").join("\n")+"\n\nΔ = "+fmt(state.disc)+"\ntr(A) = "+fmt(trace)+"\ndet(A) = "+fmt(det)+"\nσ₁², σ₂² = "+singular2.map(compact).join(", ")+"\nW(A) semiaxes = "+[major,minor].map(compact).join(", ")+"\nUnit-column eigenbasis κ₂ = "+(condition===null?basis:compact(condition)+" ("+basis+")")+"\n\n‖Aᵏe₂‖² for k = 0, 1, 2\n"+orbit.map(col=>compact(col.reduce((s,z)=>s+abs(z)**2,0))).join(", ");
 for(const [i,color] of [palette.blue,palette.pink].entries()){
   v.path(trail.map(st=>st.roots[i]),color,1.6);
   const p=state.roots[i];v.dot(p,i?4:6,color);const [x,y]=v.xy(p);v.add("text",{x:x+8,y:y+(i?13:-7)},i?"β":"α");
 }
 el("live").textContent="(u, v) = ("+uv.map(compact).join(", ")+")   Δ = ("+state.disc.map(compact).join(", ")+")   α, β = "+state.roots.map(z=>"("+z.map(compact).join(", ")+")").join(", ")+(resetLatch?" · Labels restarted after a collision or unresolved continuation.":"");
}
function showFamily(){halt();family=doc.families[Number(el("family").value)];
 const verts=family.input.vertices.map(v=>v.map(num)),m=family.input.matrix;
 familyScale=Math.max(.01,...verts.flat().map(Math.abs),...family.samples.flatMap(s=>s.uv.map(num).map(Math.abs)))*1.12;
 const v=phaseChart=chart("phase",familyScale,["u","v"]);const d=9;
 // Phase shading uses the argument of the polynomial discriminant; it is a sampled preview.
 for(let y=0;y<300;y+=d)for(let x=0;x<400;x+=d){
   const uv=v.back([x+d/2,y+d/2]),z=C.sample(m,uv).discriminant,theta=Math.atan2(z[1],z[0]),k=abs(z);
   v.add("rect",{x,y,width:d,height:d,fill:k===0?"#856e59":'hsl('+Math.round(145+theta*40)+' 29% '+(91+4*k/(k+1))+'%)'});
 }
 v.axes();v.path(verts,palette.teal,2.1);for(const p of verts.slice(0,-1))v.dot(p,3,palette.teal);
 for(const [i,s] of family.segments.entries()){if(!Array.isArray(s.zero_intervals))continue;for(const q of s.zero_intervals){
 const t=(num(q[0])+num(q[1]))/2,pt=verts[i].map((x,j)=>x+(verts[i+1][j]-x)*t);v.dot(pt,5,palette.pink).append(node("title",{},"Discriminant zero on this segment (approximate location)"));}}
 v.add("circle",{id:"cursor",r:6,fill:palette.ink,stroke:"white","stroke-width":2});
 liveScale=Math.max(.1,...verts.flatMap(p=>dragStart(m,p).roots.flat().map(Math.abs)))*1.15;
 state=dragStart(m,verts[0]);trail=[state];resetLatch=false;drawLive();frames=null;
 el("play").disabled=!playable(family);el("verdict").textContent="Shading samples arg Δ. Teal polygon: stored path. "+(family.valid?"Certified winding "+family.winding+" · branches "+(family.swap?"swap.":"return to their original labels."):"The stored path intersects Δ = 0. Continuous branch permutation is undefined.");
 el("familyExact").textContent=JSON.stringify(family,null,2);
}
menu("matrix",doc.records);menu("family",doc.families);
el("matrix").onchange=showMatrix;el("iter").oninput=action;el("yaw").oninput=action;el("probe").onchange=selectProbe;el("family").onchange=showFamily;
el("reset").onclick=showFamily;el("play").onclick=()=>{halt();if(!playable(family))return;frames=frames||loopFrames(family);
 const last=frames[frames.length-1],expected=frames[0].roots[Number(family.swap)];
 if(frames.some(s=>s.reset)||abs(C.sub(last.roots[0],expected))>1e-7*(1+abs(expected))){el("live").textContent="Numerical path could not reproduce the certified branch permutation.";return;}
 resetLatch=false;trail=[];let i=0;moveTo(frames[i]);timer=setInterval(()=>{moveTo(frames[++i]);if(i===frames.length-1)halt();},33);};
function pointer(e){if(!family)return;halt();const svg=el("phase"),pt=svg.createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;
 const q=pt.matrixTransform(svg.getScreenCTM().inverse()),uv=phaseChart.back([Math.max(0,Math.min(400,q.x)),Math.max(0,Math.min(300,q.y))]);moveTo(dragStep(family.input.matrix,state,uv));}
el("phase").onpointerdown=e=>{el("phase").setPointerCapture(e.pointerId);pointer(e);};
el("phase").onpointermove=e=>{if(el("phase").hasPointerCapture(e.pointerId))pointer(e);};
el("phase").onkeydown=e=>{const d={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[e.key];if(!d||!family)return;
 e.preventDefault();halt();const p=state.uv.map((x,j)=>x+d[j]*familyScale/32);moveTo(dragStep(family.input.matrix,state,p));};
function setMode(mode){halt();el("matrixMode").hidden=mode!=="matrix";el("familyMode").hidden=mode!=="family";
 for(const k of ["matrix","family"])el(k+"Tab").setAttribute("aria-pressed",String(k===mode));
 if(mode==="matrix")showMatrix();else showFamily();}
el("matrixTab").disabled=!doc.records.length;el("familyTab").disabled=!doc.families.length;
el("matrixTab").onclick=()=>setMode("matrix");el("familyTab").onclick=()=>setMode("family");
if(doc.records.length||doc.families.length)setMode(doc.records.length?"matrix":"family");
})();
