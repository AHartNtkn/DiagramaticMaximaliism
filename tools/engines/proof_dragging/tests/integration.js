'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process');
const E=require('../engine.js'),A=require('../analyzer.js'),ROOT=path.join(__dirname,'..'),OUT=path.join(ROOT,'reports');
fs.mkdirSync(OUT,{recursive:true});
let checks=0,mutations=0,packets=0,histories=0,canonicalCertificates=0,stepsTotal=0;
const summaries=[];
function runCheck(file,problem,kind,data,expect=true,requireGoal=false){
 const tmp=path.join(OUT,'current-'+kind+'.json');fs.writeFileSync(tmp,JSON.stringify(data));
 const args=['-I',path.join(ROOT,'checker.py'),'--spec',file,'--problem',problem,'--'+kind,tmp];if(requireGoal)args.push('--require-goal');
 const r=cp.spawnSync('python3',args,{encoding:'utf8'});checks++;
 if(expect){assert.equal(r.status,0,kind+' checker rejected: '+r.stdout+r.stderr);const result=JSON.parse(r.stdout);assert.equal(result.status,'ok');}
 else{assert.notEqual(r.status,0,'checker accepted forged '+kind);mutations++;}
 return r;
}
function selectSteps(spec,p,selectors=p.replay||[]){
 let state=p.initial,steps=[];const states=[state];
 for(const selector of selectors){
  const cs=E.candidates(spec,p,state),matches=cs.filter(t=>t.rule===selector.rule&&(!selector.path||E.same(selector.path,t.path))&&(!selector.handle||E.same(selector.handle,t.handle))&&(!selector.params||Object.entries(selector.params).every(([k,v])=>Object.hasOwn(t.params,k)&&E.same(v,t.params[k]))));
  assert(matches.length,'missing declared replay step '+spec.id+'/'+p.id+': '+JSON.stringify(selector));
  const t=matches[0],group=cs.filter(x=>E.same(x.handle,t.handle)),i=group.findIndex(x=>x.id===t.id);
  steps.push({handle:t.handle,page:Math.floor(i/E.PAGE_SIZE),target:t.id});state=t.state;states.push(state);
 }
 return {steps,states};
}
for(const filename of fs.readdirSync(path.join(ROOT,'worlds')).filter(n=>n.endsWith('.json')).sort()){
 const file=path.join(ROOT,'worlds',filename),spec=JSON.parse(fs.readFileSync(file,'utf8'));E.validateSpec(spec);
 let worldSteps=0,worldPackets=0,maxBranch=0,solved=0,partial=0;
 for(const p of spec.problems){
  const {steps,states}=selectSteps(spec,p),cert=E.makeHistory(spec,p,steps);
  fs.writeFileSync(path.join(OUT,spec.id+'-'+p.id+'.history.json'),JSON.stringify(cert,null,2)+'\n');
  runCheck(file,p.id,'history',cert,true,cert.goal_reached);histories++;const canonical=E.makeCanonical(spec,p,steps);fs.writeFileSync(path.join(OUT,spec.id+'-'+p.id+'.canonical.json'),JSON.stringify(canonical,null,2)+'\n');runCheck(file,p.id,'canonical',canonical,true,canonical.goal_reached);canonicalCertificates++;const forgedCanonical=structuredClone(canonical);forgedCanonical.final=['forged'];runCheck(file,p.id,'canonical',forgedCanonical,false);stepsTotal+=steps.length;worldSteps+=steps.length;cert.goal_reached?solved++:partial++;
  // All initial constructor handles, including those with no legal inference.
  for(const [handle] of E.addresses(p.initial)){
   const first=E.compile(spec,p,p.initial,handle,0);maxBranch=Math.max(maxBranch,first.total);
   for(let page=0;page<first.pages;page++){const packet=page?E.compile(spec,p,p.initial,handle,page):first;runCheck(file,p.id,'targets',packet);packets++;worldPackets++;}
  }
  // Each actually chosen drag packet is independently checked in its own state.
  for(let i=0;i<steps.length;i++){
   const packet=E.compile(spec,p,states[i],steps[i].handle,steps[i].page);runCheck(file,p.id,'targets',packet);packets++;worldPackets++;maxBranch=Math.max(maxBranch,packet.total);
  }
  // Reject changed initial state, claimed goal bit, untrusted digest, chosen rule and canonical digest.
  for(const mutate of [c=>c.spec_digest='0'.repeat(64),c=>c.goal_reached=!c.goal_reached,c=>c.derivation_key='f'.repeat(64),c=>c.initial=['forged'],c=>c.final=['forged']]){const c=structuredClone(cert);mutate(c);runCheck(file,p.id,'history',c,false);}
  if(steps.length){const c=structuredClone(cert);c.steps[0].target='not-a-legal-target';runCheck(file,p.id,'history',c,false);}
  const cs=E.candidates(spec,p,p.initial);
  if(cs.length){const first=E.compile(spec,p,p.initial,cs[0].handle,0);
   for(const mutate of [t=>t.targets.pop(),t=>t.targets[0].point=[141,490],t=>t.targets[0].state=['forged'],t=>t.targets[0].semantic='consequence',t=>t.targets.push({...t.targets[0],id:'illegal-injection'}),t=>t.total++]){const t=structuredClone(first);mutate(t);runCheck(file,p.id,'targets',t,false);}
  }
 }
 summaries.push({world:spec.id,problems:spec.problems.length,solved,partial,steps:worldSteps,packets:worldPackets,max_observed_handle_branching:maxBranch});
 console.log(JSON.stringify(summaries.at(-1)));
}
// Specific source-side guard exclusions (absence, not post-drop rejection).
const s1=JSON.parse(fs.readFileSync(path.join(ROOT,'worlds','w1.json')));
for(const id of ['unknown-sign','zero-divisor','linear-fractional-unknown']){
 const p=s1.problems.find(p=>p.id===id),cs=E.candidates(s1,p,p.initial);
 assert(!cs.some(t=>t.rule.includes('-divide-')||t.rule.includes('-clear-denominator-')),'unguarded transport leaked into targets');
 const handle=id==='linear-fractional-unknown'?[1,2]:[1,1],packet=E.compile(s1,p,p.initial,handle,0);
 const forged=structuredClone(packet);forged.targets.push({id:'unguarded-cancellation',point:[140,490]});
 runCheck(path.join(ROOT,'worlds','w1.json'),id,'targets',forged,false);
}
// Same goal, different derivations: injections into p or p.
const s2=JSON.parse(fs.readFileSync(path.join(ROOT,'worlds','w2.json'))),p2=s2.problems.find(p=>p.id==='distinct-proofs');
const left=selectSteps(s2,p2).steps,alternative={...p2,replay:p2.replay.map(x=>x.rule==='or-right-left'?{...x,rule:'or-right-right'}:x)};
const right=selectSteps(s2,p2,alternative.replay).steps,hL=E.makeHistory(s2,p2,left),hR=E.makeHistory(s2,p2,right);
assert.equal(hL.goal_key,hR.goal_key);assert.notEqual(hL.derivation_key,hR.derivation_key);
const choice=s2.problems.find(p=>p.id==='choose-disjunct'),bad=E.candidates(s2,choice,choice.initial).find(t=>t.rule==='or-right-right');
for(const [name,state,budget] of [['completion',choice.initial,100],['dead-choice',bad.state,100],['bounded-unknown',choice.initial,1]]){
 const report=A.analyze(s2,choice,state,budget);fs.writeFileSync(path.join(OUT,name+'.analysis.json'),JSON.stringify(report,null,2)+'\n');runCheck(path.join(ROOT,'worlds','w2.json'),choice.id,'analysis',report);
 const forged=structuredClone(report);forged.status=report.status==='dead'?'reachable':'dead';runCheck(path.join(ROOT,'worlds','w2.json'),choice.id,'analysis',forged,false);
}
// Geometry cannot overlap another tile or leave the finite board.
const s3=JSON.parse(fs.readFileSync(path.join(ROOT,'worlds','w3.json'))),p3=s3.problems.find(p=>p.id==='blocked-overlap');
const g=E.candidates(s3,p3,p3.initial),Aterm=p3.initial[1][1];
assert(!g.some(t=>t.rule==='translate'&&E.same(t.params['?T'],Aterm)&&E.same(t.params['?d'],[1,0])));
assert(!g.some(t=>t.rule==='translate'&&E.same(t.params['?T'],Aterm)&&E.same(t.params['?d'],[-1,0])));
assert(!g.some(t=>t.rule==='cut-vertical'&&t.params['?k']===0));
const report={status:'ok',suite:'integration',checker_invocations:checks,verified_histories:histories,verified_canonical_certificates:canonicalCertificates,verified_target_packets:packets,proof_steps:stepsTotal,rejected_mutations:mutations,worlds:summaries};
fs.writeFileSync(path.join(OUT,'integration-summary.json'),JSON.stringify(report,null,2)+'\n');
for(const k of ['targets','history','canonical','analysis'])fs.rmSync(path.join(OUT,'current-'+k+'.json'),{force:true});
console.log(JSON.stringify(report));
