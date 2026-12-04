'use strict';
const assert=require('assert');
const E=require(require('path').join(__dirname,'Q157-engine.js'));
let sources=0, trials=0,certificates=0;
function span(m,S,e){
 if(m.type==='graph') {const parent=Object.fromEntries(m.vertices.map(v=>[v,v]));function find(v){while(parent[v]!==v)v=parent[v];return v;}for(let i=0;i<m.n;i++)if(S&(1<<i)){const a=m.edges[i];parent[find(a.u)]=find(a.v);}return find(m.edges[e].u)===find(m.edges[e].v);}
 const js=E.indices(S,m.n),target=m.vectors[e].coords,zero=Array(m.dim).fill(0);let sums=[zero];
 for(const j of js){const next=[];for(const sum of sums)for(let a=0;a<m.p;a++)next.push(sum.map((x,k)=>(x+a*m.vectors[j].coords[k])%m.p));sums=next;}
 return sums.some(v=>v.every((x,k)=>x===target[k]));
}
function checkCertificate(m,e,w){
 if(!w||!w.valid)return;certificates++;
 if(w.kind==='linear-combination'){const sum=Array(m.dim).fill(0);for(const t of w.terms){const j=m.ids.indexOf(t.id);assert(j>=0);m.vectors[j].coords.forEach((v,k)=>sum[k]=(sum[k]+v*t.coefficient)%m.p);}assert.deepEqual(sum,m.vectors[e].coords);}
 else if(w.kind==='annihilator'){const dot=v=>v.reduce((s,x,i)=>(s+x*w.functional[i])%m.p,0);assert.equal(dot(m.vectors[e].coords),1);w.kept.forEach(id=>assert.equal(dot(m.vectors[m.ids.indexOf(id)].coords),0));}
 else if(w.kind==='path'){assert.equal(w.vertices.length,w.edges.length+1);const target=m.edges[e];assert.equal(w.vertices[0],target.u);assert.equal(w.vertices.at(-1),target.v);w.edges.forEach((id,i)=>{const a=m.edges[m.ids.indexOf(id)],u=w.vertices[i],v=w.vertices[i+1];assert(a.u===u&&a.v===v||a.u===v&&a.v===u);assert.notEqual(id,m.ids[e]);});}
 else if(w.kind==='cut'){const left=new Set(w.left);assert.notEqual(left.has(m.edges[e].u),left.has(m.edges[e].v));for(let i=0;i<m.n;i++)if(i!==e&&!w.removed.includes(m.ids[i]))assert.equal(left.has(m.edges[i].u),left.has(m.edges[i].v));}
}
function check(source){const m=E.normalize(source);sources++;
 for(let e=0;e<m.n;e++)for(let S=0;S<=m.full;S++)if(!(S&(1<<e)))for(const kind of ['W','B']){trials++;const rest=m.full^(1<<e),kept=kind==='W'?S:rest^S;const truth=kind==='W'?span(m,kept,e):!span(m,kept,e);const ev=E.selectionEvidence(m,e,S,kind);assert.equal(ev.correct,truth);if(truth){const minimal=E.indices(S,m.n).every(i=>kind==='W'?!span(m,S^(1<<i),e):span(m,kept|(1<<i),e));assert.equal(ev.minimal,minimal);checkCertificate(m,e,ev.witness);ev.checks.forEach(c=>checkCertificate(m,e,c.witness));}else checkCertificate(m,e,ev.counterexample);}
}
const pairs=[[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]];
for(let mask=1;mask<64;mask++)check({type:'graph',vertices:['0','1','2','3'],edges:pairs.flatMap(([u,v],i)=>mask&(1<<i)?[{id:'e'+i,u:String(u),v:String(v)}]:[])});
let seed=157;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed;}
for(let t=0;t<100;t++){const n=1+(rand()>>>16)%6;check({type:'vectors',p:2,vectors:Array.from({length:n},(_,i)=>({id:'v'+i,coords:Array.from({length:3},()=>(rand()>>>16)%2)}))});}
check({type:'vectors',p:11,vectors:Array.from({length:5},(_,i)=>({id:'abcde'[i],coords:[1,i]}))});
console.log(JSON.stringify({sourceCases:sources,selectionTrials:trials,nativeCertificates:certificates,result:'passed independent connectivity/brute-span and certificate checks'}));
