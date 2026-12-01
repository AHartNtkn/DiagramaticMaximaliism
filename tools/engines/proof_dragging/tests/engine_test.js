'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const enginePath = path.join(__dirname, '..', 'engine.js');
assert.ok(fs.existsSync(enginePath), 'missing generic guarded move compiler');
const E = require(enginePath);
const spec = {
 format:'q71-calculus-v1',id:'kernel-test',name:'Kernel fixture',root_sort:'T',
 signature:{pair:{result:'T',args:['T','T']},a:{result:'T',args:[]},b:{result:'T',args:[]}},
 rules:[
 {id:'a-b',lhs:['a'],rhs:['b'],params:[],guards:[],handle:[],semantic:'equivalence',search:'invertible',inverse:'b-a'},
 {id:'b-a',lhs:['b'],rhs:['a'],params:[],guards:[],handle:[],semantic:'equivalence',search:'invertible',inverse:'a-b'}],
 problems:[{id:'main',name:'Main',initial:['pair',['a'],['a']],goal:['pair',['b'],['b']],facts:[],palette:[],config:[]}]
};
const p=spec.problems[0];
let tests=0;
function test(name,f){f(); tests++; console.log('ok '+name);}
test('sha256 canonical bytes',()=>{for(const v of [spec,{z:2,a:'𝄞'},[], 'abc']) assert.equal(E.digest(v),crypto.createHash('sha256').update(E.stable(v)).digest('hex'));});
test('exact guarded rational operations',()=>{assert.deepEqual(E.evaluate({op:'qdiv',args:[['q','2','3'],['q','-4','5']]},{}),['q','-5','6']);assert.throws(()=>E.evaluate({op:'qdiv',args:[['q','2','3'],['q','0','1']]},{}));});
test('partial operations reject and booleans are lazy',()=>{assert.equal(E.evaluate({op:'and',args:[false,{op:'get',args:[[],9]}]},{}),false);assert.throws(()=>E.evaluate({op:'get',args:[[],9]},{}));});
test('two subterms have independent legal handles',()=>{const a=E.candidates(spec,p,p.initial);assert.equal(a.length,2);assert.deepEqual(a.map(t=>t.handle),[[1],[2]]);assert(a.every(t=>t.bidirectional));});
test('packet geometry has exact rational anchors',()=>{const a=E.compile(spec,p,p.initial,[1],0);assert.equal(a.total,1);assert.deepEqual(a.targets[0].point,[140,490]);assert.equal(a.radius,36);assert.equal(a.targets[0].state[1][0],'b');});
function steps(order){let s=p.initial;return order.map(h=>{const t=E.compile(spec,p,s,[h],0).targets[0];s=t.state;return {handle:[h],page:0,target:t.id};});}
test('opposite independent order has identical canonical derivation',()=>{const x=E.makeHistory(spec,p,steps([1,2]));const y=E.makeHistory(spec,p,steps([2,1]));assert.equal(x.derivation_key,y.derivation_key);assert.equal(x.goal_reached,true);});
test('reversible back-and-forth normalizes to the identity',()=>{const x=E.makeHistory(spec,p,steps([1,1]));assert.deepEqual(x.canonical,[]);assert.deepEqual(x.final,p.initial);});
test('forged step selector rejects',()=>{assert.throws(()=>E.makeHistory(spec,p,[{handle:[1],page:0,target:'forged'}]));});
test('grammar rejects unknown constructor and malformed rationals',()=>{assert.throws(()=>E.validateTerm(spec,['unknown']));const q={...spec,root_sort:'Q',signature:{q:{result:'Q',args:['$z','$z']}}};assert.throws(()=>E.validateTerm(q,['q','2','4']));});
test('fifth target has a second page and no invisible inference',()=>{const s=JSON.parse(JSON.stringify(spec));s.rules=Array.from({length:5},(_,i)=>({...s.rules[0],id:'r'+i,inverse:null}));const a=E.compile(s,p,p.initial,[1],0),b=E.compile(s,p,p.initial,[1],1);assert.equal(a.targets.length,4);assert.equal(b.targets.length,1);assert.equal(a.total,5);assert.equal(a.navigation.next,true);assert.equal(b.navigation.previous,true);assert.throws(()=>E.compile(s,p,p.initial,[1],2));});
test('canonical-only certificates are identical across independent drag orders',()=>{const a=E.makeCanonical(spec,p,steps([1,2])),b=E.makeCanonical(spec,p,steps([2,1]));assert.equal(a.format,'q71-canonical-v1');assert(!Object.hasOwn(a,'steps'));assert.equal(E.stable(a),E.stable(b));assert.equal(a.goal_reached,true);});
console.log(JSON.stringify({status:'ok' ,suite:'engine',tests}));
