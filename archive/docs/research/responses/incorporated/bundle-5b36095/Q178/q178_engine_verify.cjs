#!/usr/bin/env node
// Run with: node q178_engine_verify.cjs. No packages or network are required.
// The implementation is read from the adjacent current HTML, never copied here.
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'Q178-explorer.html'),'utf8');
const match=html.match(/<script id="q178-code">([\s\S]*?)<\/script>/);
assert(match,'The HTML must supply its inline engine');
const context={};vm.createContext(context);vm.runInContext(match[1],context);
const E=context.Q178Engine;
const sk=xs=>JSON.stringify(xs.map(x=>[...x].sort()).sort());
let g=E.clone(E.presets.k4),fs0=E.graphSupports(g);
assert.equal(sk(fs0),sk([['u','v','w','z']]));
let s={original:['u','v','w','z'],family:fs0,anchor:null};
g.edges=g.edges.filter(e=>E.edgeKey(e)!==E.edgeKey(['u','v']));
assert.equal(sk(E.graphContinue(s,g).family),sk([['u','w','z'],['v','w','z']]));
assert.equal(sk(E.graphContinue({...s,anchor:'u'},g).family),sk([['u','w','z']]));
assert.equal(sk(E.graphContinue({...s,anchor:'w'},g).family),sk([['u','w','z'],['v','w','z']]));
let h=E.clone(E.presets.coherence),ss={original:['u','v','w'],family:[['u','v','w']],anchor:null};
for(const e of [['u','v'],['u','x'],['v','y']]){h.edges=h.edges.filter(x=>E.edgeKey(x)!==E.edgeKey(e));ss=E.graphContinue(ss,h);assert.equal(ss.family.length,0);}
assert.equal(sk(E.graphSupports(h).filter(t=>E.subset(t,['u','v','w']))),sk([['u','w'],['v','w']]));
assert.equal(sk(E.graphSupports(E.presets.unfamiliar)),sk([['1','2','3'],['2','3','4'],['4','5']]));
let eq=E.clone(E.defaultEquations);assert.equal(sk(E.equationSupports(eq)),sk([['a','b']]));
const es={original:['a','b'],family:[['a','b']],phase:'active'};
eq.rows.find(r=>r.id==='b').coefficients=[1,1,0];
assert.equal(sk(E.equationSupports(eq)),sk([['a','b','c'],['a','b','d','e']]));
assert.equal(sk(E.equationContinue(es,eq).family),sk([['a','b','c'],['a','b','d','e']]));
assert.equal(sk(E.repairPlans(eq,new Set(['c','d','e']),2,false).map(p=>p.deleted)),sk([['c','d'],['c','e']]));
assert.equal(sk(E.repairPlans(eq,new Set(['c','d','e']),2,true).map(p=>p.deleted)),sk([['c','e']]));
assert.equal(E.repairPlans(eq,new Set(['c','d','e']),1,false).length,0);
const repaired={variables:eq.variables,rows:eq.rows.filter(r=>r.id!=='c'&&r.id!=='e')};
assert.equal(E.assignments(repaired).length,1);
const accidentallyEnded=E.equationContinue(es,repaired);
assert.equal(accidentallyEnded.phase,'ended','An empty live family alone does not establish verified repair');
const resolved={original:['a','b'],family:[],phase:'resolved'};
const stillResolved=E.equationContinue(resolved,repaired);
assert.equal(stillResolved.phase,'resolved');assert.equal(stillResolved.family.length,0);
const expired=E.equationContinue(resolved,eq);
assert.equal(expired.phase,'ended');assert.equal(expired.family.length,0);
assert.equal(JSON.stringify(expired.original),JSON.stringify(['a','b']));
assert.equal(E.equationContinue(expired,repaired).phase,'ended','Ended history cannot resolve or revive itself');
const original=E.clone(E.presets.k4);
const p=E.erasurePlan(original,{family:[original.vertices]},new Set(original.edges.map(E.edgeKey)),6);
assert.equal(p.script.length,6);assert.equal(p.final.edges.length,0);
assert.throws(()=>E.erasurePlan(original,{family:[original.vertices]},new Set(),6));
assert.throws(()=>E.erasurePlan(original,{family:[original.vertices]},new Set(original.edges.map(E.edgeKey)),5));
assert.throws(()=>E.erasurePlan(g,{family:E.graphSupports(g)},new Set(g.edges.map(E.edgeKey)),6));
console.log('PASS: current HTML syntax and engine; exact supports, splits, anchors, history, unfamiliar input, equations, repair alternatives, outside-use frame, budgets, authority, and Resolved/Ended distinction.');
