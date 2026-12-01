"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const api = require("../workbench.js");
const path = require("node:path");
const filepath = process.env.Q80_CERT || process.argv[2] || path.join(__dirname,"../results/base-certificate.json");
const term = (i,j,a,b="0") => [i,j,a,b];
const matrix = [[[],[term(0,0,"1")]],[[term(1,0,"1"),term(0,1,"0","1")],[]]];
test("exact complex evaluation and rational normalization",()=>{
  assert.deepEqual(api.exactSample(matrix,["-1/3","2/5"]),{
    trace:["0","0"],det:["1/3","-2/5"],discriminant:["-4/3","8/5"]});
});
test("continuous square root tracks a closed polygon and cancels opposite turns",()=>{
  const points=[[1,0],[0,1],[-1,0],[0,-1],[1,0]];
  let st=api.dragStart(matrix,points[0]);
  for(const p of points.slice(1))st=api.dragStep(matrix,st,p);
  assert.ok(Math.abs(st.roots[0][0]+1)<1e-9);
  for(const p of points.toReversed ? points.toReversed().slice(1) : [...points].reverse().slice(1))st=api.dragStep(matrix,st,p);
  assert.ok(Math.abs(st.roots[0][0]-1)<1e-9);
});
test("collision between pointer samples resets the tracked labels",()=>{
  const st=api.dragStep(matrix,api.dragStart(matrix,[1,0]),[-1,0]);
  assert.equal(st.reset,true);
});
test("missing, open and invalid loop certificates cannot be played",()=>{
  for(const f of [{},{valid:false},{valid:true,winding:1,swap:true,input:{vertices:[["1","0"],["0","1"]]}}])assert.equal(api.playable(f),false);
});
test("Python matrix records agree with production orbit and ellipse states",{skip:!filepath},()=>{
  const cert=JSON.parse(fs.readFileSync(filepath));
  assert.ok(cert.records.length);
  for(const r of cert.records){
    let v=r.input.v0.map(api.num);
    for(const expected of r.orbit.vectors){
      v.forEach((x,i)=>assert.ok(Math.abs(x-api.num(expected[i]))<1e-8*(1+Math.abs(x))));
      v=api.apply(r.input.A.map(row=>row.map(api.num)),v);
    }
    if(r.input.A.length===2){
      const ax=api.ellipse(r.numerical_range.ellipse), roots=api.matrixRoots(r);
      assert.ok(Math.abs(4*(ax.major**2-ax.minor**2)-((roots[0][0]-roots[1][0])**2+(roots[0][1]-roots[1][1])**2))<1e-7);
    }
  }
});
test("Python family samples and certified loop parity agree with production state",{skip:!filepath},()=>{
  const cert=JSON.parse(fs.readFileSync(filepath)); assert.ok(cert.families.length);
  for(const f of cert.families){
    for(const s of f.samples){const {uv,...expected}=s;assert.deepEqual(api.exactSample(f.input.matrix,uv),expected);}
    assert.equal(api.playable(f),f.valid);
    if(!f.valid)continue;
    const path=api.loopFrames(f), a=path[0], b=path.at(-1);
    assert.equal(path.some(s=>s.reset),false);
    assert.ok(Math.hypot(...a.roots[Number(f.swap)].map((x,i)=>x-b.roots[0][i]))<1e-7);
    assert.equal(Math.abs(f.winding)%2,Number(f.swap));
  }
});
test("live family action, singular axes, ellipse and eigenvalues use the same sampled matrix",()=>{
 const cert=JSON.parse(fs.readFileSync(filepath)), near=(x,y)=>assert.ok(Math.abs(x-y)<=1e-8*(1+Math.abs(y)),x+" vs "+y);
 for(const f of cert.families)for(const sample of f.samples){
   const geom=api.liveGeometry(f.input.matrix,sample.uv.map(api.num)), expected=api.exactSample(f.input.matrix,sample.uv);
   for(const field of ["trace","det"])geom[field].forEach((x,i)=>near(x,api.num(expected[field][i])));
   const frob=geom.A.flat(2).reduce((s,x)=>s+x*x,0),d2=geom.det.reduce((s,x)=>s+x*x,0);
   near(geom.singular2[0]+geom.singular2[1],frob);near(geom.singular2[0]*geom.singular2[1],d2);
   near(4*(geom.major**2-geom.minor**2),Math.hypot(...sample.discriminant.map(api.num)));
   const z=geom.orbit[1];assert.deepEqual(z,geom.A.map(row=>row[1]));
   const imageX=Math.max(...geom.image.map(p=>p[0]));
   // Grid comprises 120 angular points, with at most π/120 offset from the support direction.
   const supportX=Math.hypot(...geom.A[0].flat());assert.ok(imageX<=supportX+1e-10&&imageX+1e-10>=supportX*Math.cos(Math.PI/120));
 }
});
test("every displayed eigenvalue satisfies the stored characteristic polynomial",()=>{
 const cert=JSON.parse(fs.readFileSync(filepath));
 for(const r of cert.records){
   const roots=api.matrixRoots(r);assert.equal(roots.length,r.input.A.length);
   for(const [x,y] of roots){let a=0,b=0;for(const coeff of [...r.charpoly].reverse()){[a,b]=[a*x-b*y+api.num(coeff),a*y+b*x];}
   assert.ok(Math.hypot(a,b)<1e-8*(1+Math.hypot(x,y))**r.input.A.length);}
 }
});
test("production DOM events switch modes, inspect cells, drag parameters and play every certified loop",()=>{
 const vm=require("node:vm"), cert=JSON.parse(fs.readFileSync(filepath));
 const elements=new Map(),timers=new Map();let timerId=0;
 class Element{
   constructor(tag){this.tag=tag;this.children=[];this.style={};this.attributes={};this.value="";this.textContent="";}
   get textContent(){return this.text||"";}
   set textContent(s){this.replaceChildren();this.text=s;}
   setAttribute(k,v){this.attributes[k]=v;if(k==="id")elements.set(v,this);}
   append(child){this.children.push(child);if(this.tag==="select"&&this.value==="")this.value=child.value;}
   replaceChildren(){this.children=[];if(this.tag==="select")this.value="";}
   setPointerCapture(id){this.pointer=id;}
   hasPointerCapture(id){return this.pointer===id;}
   createSVGPoint(){return {matrixTransform(){return this;}};}
   getScreenCTM(){return {inverse(){return {};}};}
 }
 const source=fs.readFileSync(path.join(__dirname,"../workbench.html.in"),"utf8");
 for(const m of source.matchAll(/<([a-z]+)\b[^>]*\bid="([^"]+)"/g))elements.set(m[2],new Element(m[1]));
 for(const id of ["family","matrix","iter"])elements.get(id).value="0";elements.get("yaw").value="32";
 elements.get("certificate").textContent=JSON.stringify(cert);
 const document={getElementById:id=>elements.get(id),createElement:tag=>new Element(tag),createElementNS:(_,tag)=>new Element(tag)};
 const context={document,setInterval(fn){timers.set(++timerId,fn);return timerId;},clearInterval(id){timers.delete(id);}};
 vm.runInNewContext(fs.readFileSync(path.join(__dirname,"../workbench.js"),"utf8"),context);
 const get=id=>elements.get(id),choose=(id,i)=>{get(id).value=String(i);get(id).onchange();};
 assert.equal(get("familyMode").hidden,true);
 for(const [i,r] of cert.records.entries()){
   choose("matrix",i);assert.match(get("orbit").textContent,/peak/);assert.ok(get("action").children.some(n=>n.tag==="path"));
   if(r.grid){const index=r.grid.cells.findIndex(c=>c.status==="inside");if(index>=0){choose("probe","c"+index);assert.match(get("inspector").textContent,/Center witness/);}}
 }
 get("familyTab").onclick();assert.equal(get("matrixMode").hidden,true);
 for(const [i,f] of cert.families.entries()){
   choose("family",i);assert.equal(get("play").disabled,!f.valid);const before=get("familyValues").textContent;
   get("phase").onpointerdown({pointerId:1,clientX:150,clientY:130});get("phase").onpointermove({pointerId:1,clientX:233,clientY:169});
   assert.ok(get("moving").children.some(n=>n.tag==="path"));assert.ok(get("familyAction").children.some(n=>n.tag==="path"));assert.match(get("familyValues").textContent,/σ₁²/);
   get("reset").onclick();assert.equal(get("familyValues").textContent,before);
   if(f.valid){get("play").onclick();let n=0;while(timers.size&&n++<5000)for(const fn of [...timers.values()])fn();assert.equal(timers.size,0);assert.ok(n>25);assert.doesNotMatch(get("live").textContent,/could not|restarted/);}
 }
});
test("a valid path certificate copied onto different segment restrictions is refused",()=>{
 const cert=JSON.parse(fs.readFileSync(filepath));
 for(const f of cert.families.filter(f=>f.valid)){
   const forged=structuredClone(f);forged.segments[0].real[0]=String(api.num(forged.segments[0].real[0])+1);
   assert.equal(api.playable(forged),false);assert.deepEqual(api.loopFrames(forged),[]);
 }
});
test("unit-column eigenbasis conditioning distinguishes simple symmetric roots and EP approach",()=>{
 const symmetric=[[[term(1,0,"1")],[term(0,1,"1")]],[[term(0,1,"1")],[term(1,0,"-1")]]];
 assert.ok(Math.abs(api.liveGeometry(symmetric,[.17,-.63]).condition-1)<1e-12);
 assert.equal(api.liveGeometry(symmetric,[0,0]).condition,1);
 for(const uv of [[1/16,0],[0,1/16],[-1/16,0]])
   assert.ok(Math.abs(api.liveGeometry(matrix,uv).condition-4)<1e-12);
 const wall=[[[term(1,0,"1")],[term(0,0,"1")]],[[term(0,1,"1")],[term(1,0,"-1")]]];
 for(const k of [2,4,8,16])assert.ok(Math.abs(api.liveGeometry(wall,[0,1/k**2]).condition-k)<1e-10);
 assert.equal(api.liveGeometry(wall,[0,0]).condition,null);
});
test("duplicate crossing intervals cannot inflate the certified winding by two",()=>{
 const cert=JSON.parse(fs.readFileSync(filepath));
 for(const f of cert.families.filter(f=>f.valid)){
   for(const [i,s] of f.segments.entries())for(const c of s.crossings.filter(c=>c.real_sign===1&&c.direction!==0)){
     const x=structuredClone(f);x.segments[i].crossings.push(c,c);x.winding+=2*c.direction;
     assert.equal(api.playable(x),false);assert.deepEqual(api.loopFrames(x),[]);
   }
 }
});
