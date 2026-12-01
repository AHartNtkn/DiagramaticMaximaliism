'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const Q = require('./runtime.js');
let checks = 0;
function check(f) { f(); checks++; }
const product = {id:'product', panes:[
  {id:'base',marks:['v'],targets:[0,1]},
  {id:'full',marks:['v','r'],targets:[[0,0],[0,1],[1,0],[1,1]]}],
  states:[0,1].flatMap(v=>[0,1].map(r=>({id:`${v}${r}`,views:[v,[v,r]],
    features:[{v},{v,r}],metric:[v,r]}))),distance:{kind:'l1'}};
check(()=>assert.equal(Q.classify(product,'01',0,1).selected,'11'));
check(()=>assert.equal(Q.compileWorld(product).lenses[0].PutPut,true));
check(()=>assert.deepEqual(Q.dependency(product,'00',0,'v','strict').targets['1'],['r','v']));
check(()=>assert.equal(Q.put(product,'01',0,1).state,'11'));
const tie = structuredClone(product); tie.distance.kind='discrete';
check(()=>assert.equal(Q.put(tie,'00',0,1).state,'00'));
check(()=>assert.equal(Q.put(tie,'00',0,1,'11').state,'11'));
check(()=>assert.throws(()=>Q.put(tie,'00',0,1,'01'),/fiber/));
check(()=>assert.throws(()=>Q.put(tie,'00',0,0,'01'),/automatic/));
check(()=>assert.throws(()=>Q.rat('1/2/3'),/rational|Invalid/));
check(()=>assert.equal(Q.rstr(Q.rat('1e-3')),'1/1000'));
check(()=>assert.throws(()=>Q.rat(9007199254740992),/safe|rational|integer/));
for(const value of ['\u00851\u0085','1\u0085/2','\ufeff1\ufeff','\x1c1\x1c','1\x1c/2'])check(()=>assert.throws(()=>Q.rat(value),/rational|ASCII|Invalid/));
const emptyDescription=structuredClone(product);emptyDescription.laws=[{id:'L',kind:'pane_grammar',pane:0,description:''}];
check(()=>assert.equal(Q.compileWorld(emptyDescription).law_ledger[0].description,''));
const prototypeMark=structuredClone(product);prototypeMark.panes[1].marks.push('__proto__');
for(const s of prototypeMark.states)Object.defineProperty(s.features[1],'__proto__',{value:s.features[1].r,enumerable:true});
check(()=>assert(Q.dependency(prototypeMark,'00',0,'v','strict').targets['1'].includes('__proto__')));
const inputPath = process.argv[2];
const certPath = process.argv[3];
const summary = {finite_worlds:0, classifications:0, dependencies:0,
                 accepted_round_trips:0, explicit_picks:0, infeasible_preserved:0,
                 lp_models:0, lp_dependency_queries:0, lp_parameter_law_checks:0, nearest_lp_lifts:0};
if (inputPath && certPath) {
  const source = JSON.parse(fs.readFileSync(inputPath,'utf8'));
  const cert = JSON.parse(fs.readFileSync(certPath,'utf8'));
  for (let wi=0;wi<source.worlds.length;wi++) {
    const w=source.worlds[wi], expected=cert.worlds[wi], got=Q.compileWorld(w);
    for (const field of ['states','classification_counts','updates','lenses','absorption','dependencies','law_ledger'])
      check(()=>assert.deepEqual(got[field],expected[field],`${w.id}: ${field}`));
    summary.finite_worlds++;
    summary.classifications+=got.updates.length;
    summary.dependencies+=got.dependencies.length;
    const ix=new Q.Index(w);
    for(const u of got.updates) {
      const r=Q.put(w,u.source,u.pane,u.target_index);
      if(u.selected!==null) {
        check(()=>assert.equal(r.state,u.selected));
        check(()=>assert.equal(ix.views[r.state][u.pane],u.target_index));
        const back=Q.put(w,r.state,u.pane,ix.views[u.source][u.pane]);
        // Round-trip recovery is asserted only for injective projections.
        if(got.lenses[u.pane].fiber_sizes.every(n=>n===1))
          check(()=>assert.equal(back.state,u.source));
        summary.accepted_round_trips++;
      } else if(u.classification==='ambiguous_multi_lift') {
        for(const pick of u.fiber) {
          check(()=>assert.equal(Q.put(w,u.source,u.pane,u.target_index,pick).state,pick));
          summary.explicit_picks++;
        }
      } else {
        check(()=>assert.equal(r.state,u.source));
        summary.infeasible_preserved++;
      }
    }
  }
  if(source.lp_models?.length) {
    const LP=require('./lp_runtime.js');
    for(let k=0;k<source.lp_models.length;k++) {
      const item=source.lp_models[k];
      check(()=>assert.deepEqual(LP.analyze(item.model),cert.lp_models[k].analysis,`LP ${item.id}`));
      for(let j=0;j<(item.dependency_indices||[]).length;j++){
        const i=item.dependency_indices[j];
        check(()=>assert.deepEqual(LP.dependencies(item.model,i),cert.lp_models[k].dependencies[j],`LP provenance ${item.id}:${i}`));
        summary.lp_dependency_queries++;
        const first=LP.edit(item.model,'primal',i,'7/3');
        const sequential=LP.edit(first,'dual',i,'11/5');
        const direct=LP.edit(item.model,'dual',i,'11/5');
        check(()=>assert.deepEqual(sequential,direct));
        check(()=>assert.equal(sequential.b[i],'11/5'));
        const normalized=LP.analyze(item.model).model;
        check(()=>assert.deepEqual(LP.edit(item.model,'primal',i,item.model.b[i]),normalized));
        summary.lp_parameter_law_checks+=3;
      }
      summary.lp_models++;
      for(let j=0;j<(item.nearest_queries||[]).length;j++){
        check(()=>assert.deepEqual(LP.lift(item.model,item.nearest_queries[j],{metric:'euclidean'}),cert.lp_models[k].nearest[j],`LP nearest ${item.id}:${j}`));
        summary.nearest_lp_lifts++;
      }
    }
  }
}
console.log(JSON.stringify({status:'passed',checks,...summary}));
