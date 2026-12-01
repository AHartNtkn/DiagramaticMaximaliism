/* Exact finite completion certificates. No calculus-ID dispatch. */
(function(root){
'use strict';
const E=typeof module!=='undefined'&&module.exports?require('./engine.js'):root.Q71;
function flatten(state,config){
 if(E.same(state,config.closed))return [];
 if(Array.isArray(state)&&state[0]===config.and_tag&&state.length===3)return [...flatten(state[1],config),...flatten(state[2],config)];
 if(Array.isArray(state)&&state[0]===config.atom_tag)return [state];
 throw new Error('state is not an atomic or conjunctive obligation');
}
function validateObligations(spec){
 const c=spec.analysis,S=spec.root_sort;
 const need=(v,m)=>{if(!v)throw new Error('unsupported obligation structure: '+m);};
 need(c&&c.mode==='obligations','mode must be obligations');
 need(typeof c.atom_tag==='string'&&typeof c.and_tag==='string'&&Array.isArray(c.closed)&&c.closed.length===1&&typeof c.closed[0]==='string','declared atom, conjunction and nullary closed term required');
 const allowed=[c.atom_tag,c.and_tag,c.closed[0]];need(new Set(allowed).size===3,'three distinct constructors required');
 for(const [tag,d] of Object.entries(spec.signature)){
  if(d.result===S)need(allowed.includes(tag),'unexpected state constructor');
  need(!(d.args||[d.variadic]).includes('$any'),'untyped arguments may conceal state terms');
  if((d.args||[d.variadic]).includes(S))need(tag===c.and_tag&&E.same(d.args,[S,S]),'only conjunction may accept states');
 }
 need(allowed.every(t=>spec.signature[t]&&spec.signature[t].result===S),'state constructors must have root sort');
 need(E.same(spec.signature[c.and_tag].args,[S,S])&&E.same(spec.signature[c.closed[0]].args,[]),'conjunction/closed signatures');
 let closure=false;
 for(const r of spec.rules){
  if(Array.isArray(r.lhs)&&r.lhs[0]===c.atom_tag)continue;
  const unguarded=E.same(r.params,[])&&E.same(r.guards,[])&&E.same(r.handle,[])&&r.search==='invertible'&&(!Object.hasOwn(r,'evidence')||E.same(r.evidence,[]));
  if(unguarded&&E.same(r.lhs,[c.and_tag,c.closed,c.closed])&&E.same(r.rhs,c.closed)&&r.semantic==='refinement'&&r.inverse===null){closure=true;continue;}
  const p=r.lhs;
  if(unguarded&&Array.isArray(p)&&p.length===3&&p[0]===c.and_tag&&typeof p[1]==='string'&&p[1].startsWith('?')&&p[1].length>1&&typeof p[2]==='string'&&p[2].startsWith('?')&&p[2].length>1&&p[1]!==p[2]&&E.same(r.rhs,[c.and_tag,p[2],p[1]])&&r.semantic==='equivalence'&&r.inverse===r.id)continue;
  need(false,'rule '+r.id+' is neither atomic nor a justified structural rule');
 }
 need(closure,'declared unguarded close-pair rule is required');
 return true;
}
function analyze(spec,problem,state=null,budget=1000,method=null){
 E.validateSpec(spec);problem=E.resolveProblem(spec,problem);state=state===null?problem.initial:state;E.validateTerm(spec,state);
 if(!Number.isSafeInteger(budget)||budget<1)throw new Error('positive safe node budget required');
 method=method||(spec.analysis&&spec.analysis.mode==='obligations'?'obligations':'graph');
 if(!['graph','obligations'].includes(method))throw new Error('unknown analysis method');
 const cfg=spec.analysis;if(method==='obligations')validateObligations(spec);
 if(method==='obligations'&&(!cfg||cfg.mode!=='obligations'||!E.same(problem.goal,cfg.closed)))throw new Error('trusted obligation analysis/closed goal required');
 const pending=method==='graph'?[state]:flatten(state,cfg),nodes=[],index=new Map(),cache=[];
 function admit(s){const k=E.stable(s);if(index.has(k))return index.get(k);if(nodes.length>=budget)return -1;const i=nodes.length;nodes.push(s);index.set(k,i);return i;}
 const roots=pending.map(admit);if(roots.includes(-1))throw new Error('budget smaller than initial distinct obligations');
 for(let i=0;i<nodes.length;i++){
  const cs=E.candidates(spec,problem,nodes[i]);
  if(method==='obligations'&&cs.some(t=>t.path.length!==0))throw new Error('nonroot atom rewrite unsupported by obligation analysis');
  cache[i]=cs.map(t=>({target:t.id,states:method==='graph'?[t.state]:flatten(t.state,cfg)}));
  for(const edge of cache[i])for(const s of edge.states)admit(s);
 }
 let truncated=false;
 const edges=cache.map(row=>row.map(e=>{
  const children=e.states.map(s=>index.has(E.stable(s))?index.get(E.stable(s)):-1),missing=e.states.filter((s,j)=>children[j]===-1),out={target:e.target,children};
  if(missing.length){truncated=true;out.boundary=method==='graph'?missing[0]:missing;}return out;
 }));
 const winning=nodes.map(n=>method==='graph'&&E.isGoal(spec,problem,n)?0:-1);
 for(let rank=1;;rank++){
  const mark=[];
  for(let i=0;i<nodes.length;i++)if(winning[i]===-1&&edges[i].some(e=>e.children.every(j=>j>=0&&winning[j]>=0&&winning[j]<rank)))mark.push(i);
  if(!mark.length)break;for(const i of mark)winning[i]=rank;
 }
 const status=roots.every(i=>winning[i]>=0)?'reachable':truncated?'unknown':'dead';
 return {format:'q71-analysis-v1',spec_digest:E.digest(spec),problem:problem.id,state,method,budget,status,nodes,edges,roots,winning,truncated};
}
const API={analyze,flatten,validateObligations};root.Q71Analysis=API;
if(typeof module!=='undefined'&&module.exports){module.exports=API;if(require.main===module){
 const fs=require('node:fs'),args=process.argv.slice(2),opts={};
 try{for(let i=0;i<args.length;i+=2){if(!args[i].startsWith('--')||i+1>=args.length)throw new Error('expected --key value');opts[args[i].slice(2)]=args[i+1];}
  if(!opts.spec||!opts.problem||!opts.output)throw new Error('usage: node analyzer.js --spec FILE --problem ID --output FILE [--state FILE] [--budget N]');
  const spec=JSON.parse(fs.readFileSync(opts.spec,'utf8')),state=opts.state?JSON.parse(fs.readFileSync(opts.state,'utf8')):null,report=analyze(spec,opts.problem,state,opts.budget?Number(opts.budget):1000,opts.method||null);fs.writeFileSync(opts.output,JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify({status:'ok',analysis:report.status,method:report.method,nodes:report.nodes.length,output:opts.output}));
 }catch(e){console.error(JSON.stringify({status:'error',error:e.message}));process.exitCode=1;}
}}
})(typeof globalThis!=='undefined'?globalThis:this);
