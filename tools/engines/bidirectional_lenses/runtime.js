/* Exact finite browser/Node runtime. No mathematical-domain names occur in dispatch. */
(function(root){
'use strict';
const key=v=>v===null?'null':Array.isArray(v)?'['+v.map(key).join(',')+']':
  typeof v==='object'?'{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+key(v[k])).join(',')+'}':JSON.stringify(v);
const gcd=(a,b)=>{a=a<0n?-a:a;b=b<0n?-b:b;while(b){const r=a%b;a=b;b=r;}return a;};
const rat=v=>{
  if(typeof v==='number'&&!Number.isSafeInteger(v))throw Error('Numeric literals must be safe integers');
  if(!['number','string','bigint'].includes(typeof v))throw Error('Invalid rational parameter');
  if(typeof v==='string'&&/[^\x00-\x7f]/.test(v))throw Error('Rational strings must use ASCII');
  let s=String(v).trim(),n,d;
  const fraction=/^([+-]?[0-9]+)\s*\/\s*([+-]?[0-9]+)$/.exec(s);
  const decimal=/^([+-]?)(?:([0-9]+)(?:\.([0-9]*))?|\.([0-9]+))(?:[eE]([+-]?[0-9]+))?$/.exec(s);
  if(fraction){n=BigInt(fraction[1]);d=BigInt(fraction[2]);}
  else if(decimal){const frac=decimal[3]===undefined?(decimal[4]||''):decimal[3];n=BigInt((decimal[2]||'0')+frac)*(decimal[1]==='-'?-1n:1n);const exponent=BigInt(decimal[5]||'0')-BigInt(frac.length);d=1n;if(exponent>=0n)n*=10n**exponent;else d=10n**(-exponent);}
  else throw Error('Invalid rational parameter');
  if(!d)throw Error('Zero rational denominator');if(d<0n){n=-n;d=-d;}const g=gcd(n,d);return[n/g,d/g];
};
const add=(a,b)=>rat(`${a[0]*b[1]+b[0]*a[1]}/${a[1]*b[1]}`);
const sub=(a,b)=>add(a,[-b[0],b[1]]);
const cmp=(a,b)=>a[0]*b[1]<b[0]*a[1]?-1:a[0]*b[1]>b[0]*a[1]?1:0;
const abs=a=>[a[0]<0n?-a[0]:a[0],a[1]];
const rstr=a=>a[1]===1n?String(a[0]):`${a[0]}/${a[1]}`;
class Index {
  constructor(world){
    this.world=world;this.states=[...world.states].sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0);
    this.byid=Object.fromEntries(this.states.map(s=>[s.id,s]));this.panes=world.panes;
    this.keys=this.panes.map(p=>p.targets.map(key));
    this.views=Object.fromEntries(this.states.map(s=>[s.id,s.views.map((v,i)=>this.keys[i].indexOf(key(v)))]));
    this.fibers=this.panes.map((p,i)=>p.targets.map((v,t)=>this.states.filter(s=>this.views[s.id][i]===t).map(s=>s.id)));
    this.metricKind=world.distance?.kind||'discrete';this.metrics=Object.fromEntries(this.states.map(s=>[s.id,(s.metric||[]).map(rat)]));
    this.distances=new Map();for(const a of this.states)for(const b of this.states)this.distances.set(key([a.id,b.id]),this.distance(a.id,b.id));
    this.group=world.group?.length?world.group:[{id:'identity',stateAction:Object.fromEntries(this.states.map(s=>[s.id,s.id])),
      viewAction:this.panes.map(p=>p.targets.map(v=>[v,v])),markAction:this.panes.map(p=>Object.fromEntries(p.marks.map(m=>[m,m])))}];
    this.actions=this.group.map(g=>({g,maps:g.viewAction.map(ps=>Object.fromEntries(ps.map(([a,b])=>[key(a),key(b)])))}));
    this.allowed=world.edits?world.edits.map(es=>new Set(es.map(([a,b])=>key([key(a),key(b)])))):null;
    this.liftEdges=world.lift_transitions?world.lift_transitions.map(es=>new Set(es.map(key))):null;
    this.interventions=new Map();
    if(world.interventions){for(const e of world.interventions){let k=key([e.from,e.pane]);if(!this.interventions.has(k))this.interventions.set(k,new Set());this.interventions.get(k).add(e.to);}}
    else for(const s of this.states)for(let i=0;i<this.panes.length;i++)this.interventions.set(key([s.id,i]),new Set(this.states.filter(t=>
      this.views[s.id][i]!==this.views[t.id][i]&&this.legal(s.id,i,this.views[t.id][i])&&(!this.liftEdges||this.liftEdges[i].has(key([s.id,t.id])))).map(t=>t.id)));
    this.updates=new Map();
  }
  distance(a,b){
    if(this.metricKind==='discrete')return rat(a===b?0:1);
    if(this.metricKind==='hamming')return rat(this.metrics[a].filter((x,i)=>cmp(x,this.metrics[b][i])!==0).length);
    if(this.metricKind==='l1')return this.metrics[a].reduce((z,x,i)=>add(z,abs(sub(x,this.metrics[b][i]))),rat(0));
    throw Error('Unknown metric');
  }
  legal(s,i,t){return !this.allowed||this.allowed[i].has(key([this.keys[i][this.views[s][i]],this.keys[i][t]]));}
  changes(a,b,i){const f=this.byid[a].features[i],g=this.byid[b].features[i];return this.panes[i].marks.filter(m=>
    Object.hasOwn(f,m)!==Object.hasOwn(g,m)||(Object.hasOwn(f,m)&&key(f[m])!==key(g[m]))).sort();}
  update(s,i,t){
    const ck=key([s,i,t]);if(this.updates.has(ck))return this.updates.get(ck);
    if(!this.byid[s]||!this.keys[i]||t<0||t>=this.keys[i].length)throw Error('Unknown state or pane target');
    if(!this.legal(s,i,t))throw Error('Not a legal local edit');
    const raw=this.fibers[i][t],fiber=raw.filter(x=>!this.liftEdges||this.liftEdges[i].has(key([s,x])));
    const stab=this.actions.filter(({g,maps})=>g.stateAction[s]===s&&maps[i][this.keys[i][t]]===this.keys[i][t]);
    let minimum=null;for(const x of fiber){let d=this.distances.get(key([s,x]));if(minimum===null||cmp(d,minimum)<0)minimum=d;}
    const minimizers=fiber.filter(x=>cmp(this.distances.get(key([s,x])),minimum)===0);
    const fixed=fiber.filter(x=>stab.every(({g})=>g.stateAction[x]===x));const fixedMin=minimizers.filter(x=>fixed.includes(x));
    let classification,reason,selected=null;
    if(!fiber.length){classification='coupled_infeasible';reason='empty_admissible_fiber';}
    else if(fiber.length===1){classification='unique_sync';reason='singleton_fiber';selected=fiber[0];}
    else if(fixedMin.length===1){classification='canonical_equivariant_lift';reason='unique_fixed_minimizer';selected=fixedMin[0];}
    else{classification='ambiguous_multi_lift';reason=fixedMin.length?'multiple_fixed_minimizers':'no_fixed_minimizer';}
    const obstruction=fiber.length&&!fixedMin.length?minimizers.map(x=>{const {g}=stab.find(({g})=>g.stateAction[x]!==x);return{candidate:x,symmetry:g.id,image:g.stateAction[x]};}):[];
    let infeasibility=null;
    if(!fiber.length){infeasibility={law:'admissible_joint_state',raw_fiber_size:raw.length,excluded_states:this.states.map(x=>x.id)};
      const d=(this.world.diagnostics||[]).find(d=>d.pane===i&&key(d.target)===this.keys[i][t]);if(d)infeasibility.domain_diagnostic=d;}
    const out={source:s,pane:i,target_index:t,classification,reason,raw_fiber:raw,fiber,fiber_size:fiber.length,
      minimum_distance:minimum===null?null:rstr(minimum),minimizers,stabilizer:stab.map(({g})=>g.id),fixed_fiber:fixed,
      fixed_minimizers:fixedMin,selected,equivariant_minimum_obstructed:!!(fiber.length&&!fixedMin.length),
      equivariant_any_lift_obstructed:!!(fiber.length&&!fixed.length),obstruction,infeasibility};this.updates.set(ck,out);return out;
  }
  dependency(s,i,m,mode){
    if(!['strict','anchored'].includes(mode)||!this.panes[i].marks.includes(m))throw Error('Unknown dependency query');
    const ps=[...(this.interventions.get(key([s,i]))||[])].sort().map(t=>[t,this.changes(s,t,i)]).filter(([t,ds])=>
      mode==='strict'?ds.length===1&&ds[0]===m:ds.includes(m));
    const targets={},witnesses={};
    this.panes.forEach((p,j)=>{if(i===j)return;const ws={};for(const [t,support]of ps)for(const n of this.changes(s,t,j))if(!Object.hasOwn(ws,n))Object.defineProperty(ws,n,{value:{from:s,to:t,source_support:support},enumerable:true});
      targets[String(j)]=Object.keys(ws).sort();witnesses[String(j)]=ws;});
    return{source:s,pane:i,mark:m,mode,perturbation_count:ps.length,vacuous:!ps.length,targets,witnesses};
  }
}
const cache=new WeakMap();const index=w=>{if(!cache.has(w))cache.set(w,new Index(w));return cache.get(w);};
function classify(w,s,i,target){const ix=index(w),t=ix.keys[i].indexOf(key(target));return ix.update(s,i,t);}
function dependency(w,s,i,m,mode='strict'){return index(w).dependency(s,i,m,mode);}
function put(w,s,i,t,pick=null){const u=index(w).update(s,i,t);
  if(pick!==null){if(u.selected!==null)throw Error('An automatic update cannot be overridden by a fiber pick');
    if(!u.fiber.includes(pick))throw Error('Choice does not belong to the requested fiber');
    return{state:pick,update:u,explicit_choice:true};}
  return{state:u.selected===null?s:u.selected,update:u,explicit_choice:false};
}
function compileWorld(w){
  const x=index(w),updates=[];for(const s of x.states)for(let i=0;i<x.panes.length;i++)for(let t=0;t<x.keys[i].length;t++)if(x.legal(s.id,i,t))updates.push(x.update(s.id,i,t));
  const lenses=x.panes.map((p,i)=>{
    const table=new Map(updates.filter(u=>u.pane===i).map(u=>[key([u.source,u.target_index]),u.selected]));
    const get=(s,t)=>table.get(key([s,t]))??null;
    let checked=0,undefinedCount=0,failure=null;
    for(const s of x.states)for(let a=0;a<p.targets.length;a++)for(let b=0;b<p.targets.length;b++){
      const first=get(s.id,a),direct=get(s.id,b),sequential=first===null?null:get(first,b);
      if(first===null||direct===null||sequential===null){undefinedCount++;continue;}checked++;
      if(sequential!==direct&&failure===null)failure={source:s.id,first_target:a,last_target:b,first_result:first,sequential_result:sequential,direct_result:direct};
    }
    const sizes=x.fibers[i].map(f=>f.length),full=!x.allowed&&!x.liftEdges;
    let unequal=null;for(let a=0;a<sizes.length&&unequal===null;a++)for(let b=a+1;b<sizes.length;b++)if(sizes[a]!==sizes[b]){unequal=[a,b];break;}
    return{pane:i,total:[...table.values()].every(v=>v!==null),PutGet:updates.filter(u=>u.pane===i).every(u=>u.selected===null||x.views[u.selected][i]===u.target_index),
      GetPut:x.states.every(s=>get(s.id,x.views[s.id][i])===s.id),PutPut:failure===null,putput_checked:checked,
      putput_undefined:undefinedCount,putput_counterexample:failure,fiber_sizes:sizes,
      total_set_lens_exists:full?!!(sizes.length&&sizes.every(n=>n>0&&n===sizes[0])):null,
      unequal_fiber_witness:unequal,scope:full?'full Cartesian update domain':'partial edit domain'};
  });
  const relation=new Set(x.states.map(s=>key(s.views)));
  const panes=x.panes.map((p,i)=>{let legal=0,bad=[],missing=[];for(const s of x.states)for(let t=0;t<p.targets.length;t++){
    if(!x.legal(s.id,i,t))continue;legal++;const views=[...s.views];views[i]=p.targets[t];
    if(!relation.has(key(views)))bad.push({source:s.id,target_index:t});if(!x.update(s.id,i,t).fiber.length)missing.push({source:s.id,target_index:t});}
    return{pane:i,raw_coupling_tier:bad.length?'E':'A',legal_raw_edits:legal,raw_coupling_violations:bad.length,raw_counterexample:bad[0]||null,
      every_target_liftable:!missing.length,infeasible_edits:missing.length,infeasible_counterexample:missing[0]||null};});
  const dependencies=[];for(const s of x.states)for(let i=0;i<x.panes.length;i++)for(const m of [...x.panes[i].marks].sort())for(const mode of ['strict','anchored'])dependencies.push(x.dependency(s.id,i,m,mode));
  const classification_counts=Object.fromEntries(['unique_sync','canonical_equivariant_lift','ambiguous_multi_lift','coupled_infeasible'].map(k=>[k,updates.filter(u=>u.classification===k).length]));
  const laws=w.laws===undefined?[...x.panes.map((p,i)=>({id:'pane_grammar_'+i,kind:'pane_grammar',pane:i})),{id:'joint_coupling',kind:'projection_membership',panes:x.panes.map((p,i)=>i)}]:w.laws;
  const law_ledger=laws.map(l=>{const scope=l.kind==='pane_grammar'?[l.pane]:l.panes,allowed=new Set(x.states.map(s=>key(scope.map(j=>s.views[j]))));
    const ps=x.panes.map((p,i)=>{const bad=[];for(const s of x.states)for(let t=0;t<p.targets.length;t++){if(!x.legal(s.id,i,t))continue;const v=[...s.views];v[i]=p.targets[t];if(l.kind!=='pane_grammar'&&!allowed.has(key(scope.map(j=>v[j]))))bad.push({source:s.id,target_index:t});}
      return{pane:i,raw_tier:bad.length?'E':'A',violations:bad.length,counterexample:bad[0]||null};});
    return{id:l.id,kind:l.kind,description:Object.hasOwn(l,'description')?l.description:l.id,panes:ps,coupled_tier:l.kind==='pane_grammar'?'A':'E'};});
  return{id:w.id,states:x.states.length,classification_counts,updates,lenses,
    absorption:{law:'joint_view_tuple_membership',panes,certified_update_tier:'E',reason:'This implementation uses an external finite relation guard.'},dependencies,law_ledger};
}
const api={key,Index,classify,dependency,put,compileWorld,rat,add,sub,cmp,rstr};
root.Q73=api;if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof globalThis!=='undefined'?globalThis:this);
