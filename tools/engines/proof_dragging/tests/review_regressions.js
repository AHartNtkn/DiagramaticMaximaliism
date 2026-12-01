'use strict';
const assert=require('node:assert/strict'),E=require('../engine.js');
let count=0;
for(const expression of [
 {op:'map',args:[[1]],bind:'?facts',body:'?facts'},
 {op:'len',args:[[]],extra:1},
 {op:'map',args:[[1]],bind:'?',body:'?'}
]) {assert.throws(()=>E.evaluate(expression,{}),'malformed/immutable expression must reject');count++;}
assert.throws(()=>E.evaluate({op:'range',args:[10001]},{}),E.ResourceLimit);count++;
const geometry=require('../worlds/w3.json'),p=geometry.problems.find(p=>p.id==='square-transposition');
const t=E.candidates(geometry,p,p.initial).find(t=>t.rule==='transpose-tile');
assert(t,'square transposition must remain an available distinct proof step');
assert.equal(t.bidirectional,true);assert.equal(t.after[1][1][6],1);assert.equal(E.isGoal(geometry,p,t.state),true);count++;
const malformed=structuredClone(require('../worlds/w2.json'));malformed.rules[0].inverse='missing';
assert.throws(()=>E.makeHistory(malformed,malformed.problems[0],[]),'empty histories must still validate their trusted calculus');count++;
assert.equal(E.evaluate({op:'min',args:Array(200000).fill(1)},{}),1);count++;
const zspec=structuredClone(require('../worlds/w1.json'));const zp=zspec.problems.find(p=>p.id==='zero-divisor');zp.facts=[['pos',['q','0','1']],['nz',['q','0','1']]];
assert(!E.candidates(zspec,zp,zp.initial).some(t=>t.rule==='eq-divide-nz'),'a literal zero must not acquire a transport target from a contradictory numeric fact');count++;
console.log(JSON.stringify({status:'ok',suite:'review-regressions',tests:count}));
