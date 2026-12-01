/* Q71: one calculus-independent guarded rewrite compiler. No dependencies. */
(function(root){
'use strict';
const PAGE_SIZE=4, RADIUS=36, MAX_RANGE=10000;
class ResourceLimit extends Error {}
class EvaluationError extends Error {}
const OPS=new Set('get len slice concat append set removeAt indexOf range sort unique flatten contains eq ne and or not if add sub mul neg lt le gt ge min max sum strcat tag isq qadd qsub qmul qdiv qcmp walk map filter all any'.split(' '));
const ARITY={get:[2,2],len:[1,1],slice:[2,3],concat:[0,Infinity],append:[2,2],set:[3,3],removeAt:[2,2],indexOf:[2,2],range:[1,1],sort:[1,1],unique:[1,1],flatten:[1,1],contains:[2,2],eq:[2,2],ne:[2,2],and:[0,Infinity],or:[0,Infinity],not:[1,1],if:[3,3],add:[2,2],sub:[2,2],mul:[2,2],neg:[1,1],lt:[2,2],le:[2,2],gt:[2,2],ge:[2,2],min:[1,Infinity],max:[1,Infinity],sum:[1,1],strcat:[0,Infinity],tag:[1,1],isq:[1,1],qadd:[2,2],qsub:[2,2],qmul:[2,2],qdiv:[2,2],qcmp:[2,2],walk:[1,1],map:[1,1],filter:[1,1],all:[1,1],any:[1,1]};
function fail(m){throw new EvaluationError(m);}
function need(v,m){if(!v)fail(m);}
function textOK(s){need(typeof s==='string','expected string');for(const c of s){const n=c.codePointAt(0);need(n<0xd800||n>0xdfff,'lone surrogate');}return s;}
function stable(v){
 if(v===null)return 'null';
 if(typeof v==='string')return JSON.stringify(textOK(v));
 if(typeof v==='number'){need(Number.isSafeInteger(v),'only safe integer JSON numbers');return String(v===0?0:v);}
 if(typeof v==='boolean')return v?'true':'false';
 if(Array.isArray(v))return '['+v.map(stable).join(',')+']';
 need(typeof v==='object'&&v!==null,'non-JSON value');
 return '{'+Object.keys(v).sort().map(k=>JSON.stringify(textOK(k))+':'+stable(v[k])).join(',')+'}';
}
function compare(a,b){return a<b?-1:a>b?1:0;}
function same(a,b){return stable(a)===stable(b);}
function sha256(s){
 const bytes=new TextEncoder().encode(s), n=bytes.length, size=Math.ceil((n+9)/64)*64, data=new Uint8Array(size);data.set(bytes);data[n]=128;
 let bits=BigInt(n)*8n;for(let j=0;j<8;j++){data[size-1-j]=Number(bits&255n);bits>>=8n;}
 const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
 const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19], w=new Int32Array(64);
 const rr=(x,k)=>(x>>>k)|(x<<(32-k));
 for(let o=0;o<size;o+=64){
  for(let i=0;i<16;i++)w[i]=(data[o+4*i]<<24)|(data[o+4*i+1]<<16)|(data[o+4*i+2]<<8)|data[o+4*i+3];
  for(let i=16;i<64;i++){const a=w[i-15],b=w[i-2];w[i]=((rr(a,7)^rr(a,18)^(a>>>3))+w[i-16]+(rr(b,17)^rr(b,19)^(b>>>10))+w[i-7])|0;}
  let [a,b,c,d,e,f,g,h]=H;
  for(let i=0;i<64;i++){const t1=(h+(rr(e,6)^rr(e,11)^rr(e,25))+((e&f)^(~e&g))+K[i]+w[i])|0,t2=((rr(a,2)^rr(a,13)^rr(a,22))+((a&b)^(a&c)^(b&c)))|0;h=g;g=f;f=e;e=(d+t1)|0;d=c;c=b;b=a;a=(t1+t2)|0;}
  [a,b,c,d,e,f,g,h].forEach((x,i)=>H[i]=(H[i]+x)|0);
 }
 return H.map(x=>(x>>>0).toString(16).padStart(8,'0')).join('');
}
const digest=v=>sha256(stable(v));
function integer(v){need(typeof v==='number'&&Number.isSafeInteger(v),'expected safe integer');return v;}
function bool(v){need(typeof v==='boolean','expected Boolean');return v;}
function arr(v){need(Array.isArray(v),'expected array');return v;}
function idx(v,n,endpoint=false){integer(v);need(v>=0&&v<(endpoint?n+1:n),'array index out of range');return v;}
function gcd(a,b){a=a<0n?-a:a;b=b<0n?-b:b;while(b){const t=a%b;a=b;b=t;}return a;}
function z(s){need(typeof s==='string'&&/^(0|-[1-9][0-9]*|[1-9][0-9]*)$/.test(s),'noncanonical integer string');return BigInt(s);}
function rational(v){need(Array.isArray(v)&&v.length===3&&v[0]==='q','expected rational');const n=z(v[1]),d=z(v[2]);need(d>0n&&gcd(n,d)===1n,'noncanonical rational');return [n,d];}
function q(n,d){need(d!==0n,'division by zero');if(d<0n){n=-n;d=-d;}const g=gcd(n,d);return ['q',String(n/g),String(d/g)];}
function isq(v){try{rational(v);return true;}catch(_){return false;}}
function walk(v){if(!Array.isArray(v))return [];const own=v.length&&typeof v[0]==='string';return [...(own?[v]:[]),...(own?v.slice(1):v).flatMap(walk)];}
function operation(e){
 need(e&&typeof e==='object'&&!Array.isArray(e)&&OPS.has(e.op)&&Array.isArray(e.args),'invalid expression operator');
 const binding=['map','filter','all','any'].includes(e.op),expected=binding?['args','bind','body','op']:['args','op'];
 need(same(Object.keys(e).sort(),expected),'operation has missing or unexpected fields');
 const [lo,hi]=ARITY[e.op];need(e.args.length>=lo&&e.args.length<=hi,'operator arity');
 if(binding)need(typeof e.bind==='string'&&e.bind.length>1&&e.bind.startsWith('?')&&!['?facts','?palette','?config'].includes(e.bind),'invalid or immutable binder');
 return e.op;
}
function expressionOK(e){
 if(Array.isArray(e)){e.forEach(expressionOK);return;}
 if(e&&typeof e==='object'){
  operation(e);const binding=['map','filter','all','any'].includes(e.op);if(binding)expressionOK(e.body);e.args.forEach(expressionOK);return;
 }
 stable(e);
}
function evaluate(e,env){
 if(typeof e==='string'&&e.startsWith('?')){need(Object.hasOwn(env,e),'unbound variable '+e);return env[e];}
 if(Array.isArray(e))return e.map(x=>evaluate(x,env));
 if(e===null||typeof e!=='object'){stable(e);return e;}
 const op=operation(e),es=e.args;
 if(op==='and'){for(const x of es)if(!bool(evaluate(x,env)))return false;return true;}
 if(op==='or'){for(const x of es)if(bool(evaluate(x,env)))return true;return false;}
 if(op==='if')return evaluate(es[bool(evaluate(es[0],env))?1:2],env);
 if(['map','filter','all','any'].includes(op)){
  need(typeof e.bind==='string'&&e.bind.startsWith('?')&&Object.hasOwn(e,'body'),'invalid iterator');const xs=arr(evaluate(es[0],env));
  const f=x=>evaluate(e.body,{...env,[e.bind]:x});
  if(op==='map')return xs.map(f);if(op==='filter')return xs.filter(x=>bool(f(x)));if(op==='all')return xs.every(x=>bool(f(x)));return xs.some(x=>bool(f(x)));
 }
 const a=es.map(x=>evaluate(x,env)),x=a[0],y=a[1];
 switch(op){
  case 'get':return arr(x)[idx(y,x.length)];
  case 'len':return arr(x).length;
  case 'slice':{arr(x);const s=idx(y,x.length,true),t=a.length===3?idx(a[2],x.length,true):x.length;need(s<=t,'reversed slice');return x.slice(s,t);}
  case 'concat':return a.flatMap(v=>arr(v));
  case 'append':return [...arr(x),y];
  case 'set':{const r=arr(x).slice();r[idx(y,r.length)]=a[2];return r;}
  case 'removeAt':{const r=arr(x).slice();r.splice(idx(y,r.length),1);return r;}
  case 'indexOf':return arr(x).findIndex(v=>same(v,y));
  case 'range':integer(x);need(x>=0,'negative range');if(x>MAX_RANGE)throw new ResourceLimit('range resource limit: maximum 10000');return Array.from({length:x},(_,i)=>i);
  case 'sort':return arr(x).slice().sort((a,b)=>compare(stable(a),stable(b)));
  case 'unique':{const m=new Map(arr(x).map(v=>[stable(v),v]));return [...m.keys()].sort().map(k=>m.get(k));}
  case 'flatten':return arr(x).flatMap(v=>arr(v));
  case 'contains':return arr(x).some(v=>same(v,y));
  case 'eq':return same(x,y);
  case 'ne':return !same(x,y);
  case 'not':return !bool(x);
  case 'add':return integer(integer(x)+integer(y));
  case 'sub':return integer(integer(x)-integer(y));
  case 'mul':return integer(integer(x)*integer(y));
  case 'neg':return integer(-integer(x));
  case 'lt':return integer(x)<integer(y);
  case 'le':return integer(x)<=integer(y);
  case 'gt':return integer(x)>integer(y);
  case 'ge':return integer(x)>=integer(y);
  case 'min':return a.map(integer).reduce((m,n)=>n<m?n:m);
  case 'max':return a.map(integer).reduce((m,n)=>n>m?n:m);
  case 'sum':return arr(x).reduce((s,t)=>integer(s+integer(t)),0);
  case 'strcat':return a.map(textOK).join('');
  case 'tag':return Array.isArray(x)&&x.length?x[0]:'';
  case 'isq':return isq(x);
  case 'walk':return walk(x);
  case 'qadd':case 'qsub':case 'qmul':case 'qdiv':case 'qcmp':{
   const [n,d]=rational(x),[m,f]=rational(y);
   if(op==='qadd')return q(n*f+m*d,d*f);if(op==='qsub')return q(n*f-m*d,d*f);if(op==='qmul')return q(n*m,d*f);if(op==='qdiv')return q(n*f,d*m);return n*f<m*d?-1:n*f>m*d?1:0;
  }
  default:fail('unknown operator');
 }
}
function validateTerm(spec,t,sort=spec.root_sort){
 if(sort==='$int'){integer(t);return true;}
 if(sort==='$z'){z(t);return true;}
 if(sort==='$text'){textOK(t);need(!t.startsWith('?'),'reserved metavariable in data');return true;}
 if(sort==='$any'&&!Array.isArray(t)){if(typeof t==='string')validateTerm(spec,t,'$text');else integer(t);return true;}
 need(Array.isArray(t)&&t.length>0&&typeof t[0]==='string','expected constructor term');const d=spec.signature[t[0]];need(d&&typeof d==='object','unknown constructor '+t[0]);need(sort==='$any'||d.result===sort,'sort mismatch');
 if(Object.hasOwn(d,'variadic'))t.slice(1).forEach(v=>validateTerm(spec,v,d.variadic));
 else{need(Array.isArray(d.args)&&d.args.length===t.length-1,'constructor arity');d.args.forEach((s,i)=>validateTerm(spec,t[i+1],s));}
 if(t[0]==='q')rational(t);return true;
}
function vars(p,out=new Set()){
 if(typeof p==='string'&&p.startsWith('?')){need(p.length>1,'empty pattern variable');out.add(p);}
 else if(Array.isArray(p)){need(p.length>0&&typeof p[0]==='string','pattern must be a constructor');p.forEach(v=>vars(v,out));}
 else need(typeof p==='string'||(typeof p==='number'&&Number.isSafeInteger(p)),'pattern is not a term');return out;
}
function validateSpec(spec){
 stable(spec);need(spec.format==='q71-calculus-v1','wrong calculus format');need(typeof spec.id==='string'&&typeof spec.root_sort==='string','missing calculus identity');need(spec.signature&&typeof spec.signature==='object'&&!Array.isArray(spec.signature),'missing signature');need(Array.isArray(spec.rules)&&Array.isArray(spec.problems),'missing rules/problems');
 const sorts=new Set(Object.values(spec.signature).map(d=>d.result));
 for(const [tag,d] of Object.entries(spec.signature)){need(typeof tag==='string'&&!tag.startsWith('?')&&typeof d.result==='string','bad signature');need((Array.isArray(d.args))!==Object.hasOwn(d,'variadic'),'signature arity format');for(const s of d.args||[d.variadic])need(sorts.has(s)||['$text','$int','$z','$any'].includes(s),'unknown sort');}
 need(sorts.has(spec.root_sort),'unknown root sort');
 const ids=new Set();for(const r of spec.rules){need(typeof r.id==='string'&&!ids.has(r.id),'duplicate or invalid rule ID');ids.add(r.id);need(['equivalence','refinement','consequence'].includes(r.semantic),'bad semantic direction');need(['invertible','choice','forward'].includes(r.search),'bad search direction');need(Array.isArray(r.params)&&Array.isArray(r.guards),'rule parameters/guards missing');const vs=vars(r.lhs);need(!['?facts','?palette','?config'].some(x=>vs.has(x)),'reserved lhs variable');
  for(const p of r.params){need(typeof p.name==='string'&&p.name.length>1&&p.name.startsWith('?')&&!vs.has(p.name)&&!['?facts','?palette','?config'].includes(p.name),'parameter collision');vs.add(p.name);expressionOK(p.values);}
  [r.rhs,r.handle,...r.guards].forEach(expressionOK);if(Object.hasOwn(r,'evidence'))expressionOK(r.evidence);need(r.inverse===null||typeof r.inverse==='string','invalid inverse');
 }
 for(const r of spec.rules)if(r.inverse!==null){const inv=spec.rules.find(x=>x.id===r.inverse);need(inv&&inv.inverse===r.id&&r.semantic==='equivalence'&&inv.semantic==='equivalence','inverse declarations must be symmetric equivalences');}
 const ps=new Set();for(const p of spec.problems){need(typeof p.id==='string'&&!ps.has(p.id),'duplicate problem');ps.add(p.id);validateTerm(spec,p.initial);need(Object.hasOwn(p,'goal')!==Object.hasOwn(p,'goal_test'),'choose goal or goal_test');if(Object.hasOwn(p,'goal'))validateTerm(spec,p.goal);else expressionOK(p.goal_test);need(Array.isArray(p.facts)&&Array.isArray(p.palette)&&Object.hasOwn(p,'config'),'problem data missing');}
 return true;
}
function match(p,t,env){
 if(typeof p==='string'&&p.startsWith('?')){if(Object.hasOwn(env,p))return same(env[p],t);env[p]=t;return true;}
 if(Array.isArray(p))return Array.isArray(t)&&p.length===t.length&&p.every((v,i)=>match(v,t[i],env));return same(p,t);
}
function addresses(t,path=[]){if(!Array.isArray(t))return [];return [[path,t],...t.slice(1).flatMap((v,i)=>addresses(v,[...path,i+1]))];}
function at(t,path){let v=t;for(const i of path){need(Array.isArray(v),'path leaves term');v=v[idx(i,v.length)];}return v;}
function replace(t,path,v){if(!path.length)return v;const r=arr(t).slice(),i=idx(path[0],r.length);need(i>0,'cannot replace constructor tag');r[i]=replace(r[i],path.slice(1),v);return r;}
function environments(r,env,k=0,ps={}){
 if(k===r.params.length)return [[env,ps]];
 const p=r.params[k];let xs;try{xs=arr(evaluate(p.values,env));}catch(e){if(!(e instanceof EvaluationError))throw e;return [];}
 return xs.flatMap(x=>environments(r,{...env,[p.name]:x},k+1,{...ps,[p.name]:x}));
}
function rawCandidates(spec,problem,state,onlyPath=null,onlyRule=null){
 const output=[];
 const sites=onlyPath===null?addresses(state):[[onlyPath,at(state,onlyPath)]];
 for(const [path,t] of sites)for(const r of spec.rules){
  if(onlyRule!==null&&r.id!==onlyRule)continue;
  const env={'?facts':problem.facts,'?palette':problem.palette,'?config':problem.config};if(!match(r.lhs,t,env))continue;
  for(const [e,ps] of environments(r,env)){
   try{
    if(!r.guards.every(g=>bool(evaluate(g,e))))continue;
    const after=evaluate(r.rhs,e);if(same(t,after))continue;
    const next=replace(state,path,after);validateTerm(spec,next);
    const suffix=arr(evaluate(r.handle,e));suffix.forEach(integer);const handle=[...path,...suffix];need(Array.isArray(at(state,handle)),'handle is not a constructor');
    const evidence=Object.hasOwn(r,'evidence')?evaluate(r.evidence,e):[];stable(evidence);
    output.push({id:stable([r.id,path,ps]),rule:r.id,path,handle,params:ps,before:t,after,state:next,semantic:r.semantic,search:r.search,bidirectional:false,evidence});
   }catch(e){if(!(e instanceof EvaluationError))throw e;/* Undefined guards/templates are excluded, never drop targets. */}
  }
 }
 output.sort((a,b)=>compare(a.id,b.id));need(new Set(output.map(t=>t.id)).size===output.length,'duplicate candidate identity');return output;
}
function resolveProblem(spec,problem){const id=typeof problem==='string'?problem:problem&&problem.id;const trusted=spec.problems.find(p=>p.id===id);need(trusted,'unknown problem');need(typeof problem==='string'||same(problem,trusted),'problem differs from trusted spec');return trusted;}
function candidates(spec,problem,state){
 validateSpec(spec);problem=resolveProblem(spec,problem);validateTerm(spec,state);
 const cs=rawCandidates(spec,problem,state),rules=new Map(spec.rules.map(r=>[r.id,r]));
 for(const t of cs){const r=rules.get(t.rule);if(r.inverse!==null)t.bidirectional=rawCandidates(spec,problem,t.state,t.path,r.inverse).some(x=>same(x.state,state));}return cs;
}
function compile(spec,problem,state,handle,page=0){
 problem=resolveProblem(spec,problem);
 need(Array.isArray(handle),'handle path required');handle.forEach(integer);need(Array.isArray(at(state,handle)),'handle not a term');integer(page);
 const cs=candidates(spec,problem,state).filter(t=>same(t.handle,handle)),pages=Math.max(1,Math.ceil(cs.length/PAGE_SIZE));need(page>=0&&page<pages,'page out of range');
 return {format:'q71-targets-v1',spec_digest:digest(spec),problem:problem.id,state,handle,page,total:cs.length,pages,radius:RADIUS,targets:cs.slice(page*PAGE_SIZE,(page+1)*PAGE_SIZE).map((t,slot)=>({...t,slot,point:[140+270*slot,490]})),navigation:{previous:page>0,next:page+1<pages}};
}
function prefix(a,b){return a.length<=b.length&&a.every((x,i)=>x===b[i]);}
function independent(a,b){return !prefix(a,b)&&!prefix(b,a);}
function canonicalDerivation(spec,transitions){
 let letters=transitions.map(t=>{const rule=spec.rules.find(r=>r.id===t.rule);need(rule,'unknown transition rule');const bs=stable(t.before),as=stable(t.after);need(bs!==as,'identity transition');
  if(t.bidirectional){const ends=[t.before,t.after].sort((a,b)=>compare(stable(a),stable(b))),rs=bs<as?[t.rule,rule.inverse]:[rule.inverse,t.rule];return {key:stable([t.path,ends,rs]),sign:bs<as?1:-1,path:t.path};}
  return {key:stable([t.path,t.before,t.after,t.rule]),sign:0,path:t.path};
 });
 let removed=true;
 while(removed){removed=false;outer:for(let i=0;i<letters.length;i++)if(letters[i].sign){for(let j=i+1;j<letters.length;j++){
   const a=letters[i],b=letters[j];if(a.key===b.key&&a.sign===-b.sign){letters.splice(j,1);letters.splice(i,1);removed=true;break outer;}if(!independent(a.path,b.path))break;
  }}}
 const ordered=[],todo=letters.map((_,i)=>i);
 while(todo.length){const ready=todo.filter(j=>!todo.some(i=>i<j&&!independent(letters[i].path,letters[j].path)));ready.sort((i,j)=>compare(stable(letters[i]),stable(letters[j]))||i-j);need(ready.length,'cyclic trace');const k=ready[0];ordered.push(letters[k]);todo.splice(todo.indexOf(k),1);}return ordered;
}
function isGoal(spec,problem,state){problem=resolveProblem(spec,problem);validateTerm(spec,state);return Object.hasOwn(problem,'goal')?same(state,problem.goal):bool(evaluate(problem.goal_test,{'?state':state,'?facts':problem.facts,'?palette':problem.palette,'?config':problem.config}));}
function replay(spec,problem,steps){
 validateSpec(spec);
 problem=resolveProblem(spec,problem);need(Array.isArray(steps),'steps must be array');let state=problem.initial;const transitions=[];
 for(const step of steps){need(step&&typeof step==='object'&&same(Object.keys(step).sort(),['handle','page','target']),'bad step schema');const packet=compile(spec,problem,state,step.handle,step.page),t=packet.targets.find(t=>t.id===step.target);need(t,'selected target not reachable');transitions.push(t);state=t.state;}
 return {state,transitions};
}
function makeHistory(spec,problem,steps){
 problem=resolveProblem(spec,problem);
 const {state,transitions}=replay(spec,problem,steps),normal=canonicalDerivation(spec,transitions);
 return {format:'q71-history-v1',spec_digest:digest(spec),problem:problem.id,initial:problem.initial,steps,final:state,goal_reached:isGoal(spec,problem,state),goal_key:digest(state),canonical:normal,derivation_key:digest(normal)};
}
function makeCanonical(spec,problem,steps){const result=makeHistory(spec,problem,steps);delete result.steps;result.format='q71-canonical-v1';return result;}
const API={PAGE_SIZE,RADIUS,MAX_RANGE,ResourceLimit,stable,digest,sha256,evaluate,validateTerm,validateSpec,resolveProblem,candidates,compile,canonicalDerivation,makeHistory,makeCanonical,replay,isGoal,addresses,at,same,independent};
if(typeof module!=='undefined'&&module.exports)module.exports=API;root.Q71=API;
})(typeof globalThis!=='undefined'?globalThis:this);
