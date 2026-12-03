#!/usr/bin/env node
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.join(__dirname, 'explorer.html'), 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
if (scripts.length !== 1) throw new Error('Expected exactly one embedded explorer script');
const script = scripts[0][1];
new vm.Script(script, {filename: 'explorer.html'});
const boundary = 'const $=id=>document.getElementById(id);';
const position = script.indexOf(boundary);
if (position < 0) throw new Error('Cannot locate the DOM initialization boundary');
let state = 137;
const seededMath = Object.create(Math);
seededMath.random = () => {
  state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
  return state / 4294967296;
};
const context = {window: {}, Math: seededMath};
vm.runInNewContext(script.slice(0, position), context);
function testExplorer(){
  const samples=examples(), out=samples.map(x=>solve(x[1]));
  const assert=(condition,message)=>{if(!condition)throw Error(message);};
  const count=r=>r.witnesses.filter(w=>w.finest).length;
  const sig=r=>r.types.map(t=>[t.n,t.wids.length,t.maximal,t.wids.filter(i=>r.witnesses[i].finest).length].join('/')).sort().join('|');
  assert(out[0].witnesses.length===3&&count(out[0])===2,'six/four totals');
  const phases=out[0].witnesses.filter(w=>out[0].types[w.tid].n===2);
  assert(phases.some(w=>compatible(w,[[1,2]]))&&!phases.some(w=>compatible(w,[[0,0],[1,2]])),'six/four refusal');
  assert(phases.every(w=>w.p[0]!==w.q[0]||compatible(w,[[1,1],[1,3]])),'six/four consequences');
  assert(out[1].witnesses.length===8&&count(out[1])===5&&out[1].types.filter(t=>t.maximal).map(t=>t.n).sort().join(',')==='3,4','competing periods');
  assert(out[2].witnesses.length===15&&count(out[2])===11&&out[2].types.filter(t=>t.maximal).map(t=>t.n).join(',')==='3','split');
  assert(count(out[3])===2&&out[3].witnesses.length===4&&out[3].witnesses.some(w=>w.finest&&out[3].types[w.tid].n===2),'nonfactoring phase');
  assert(out[4].witnesses.length===1,'changed command');
  assert(count(out[5])===4&&out[5].types.filter(t=>t.maximal&&t.n===4&&t.wids.length===2).length===2,'affine alternatives');
  function normalized(part) {
    const names=new Map();return part.map(x=>{if(!names.has(x))names.set(x,names.size);return names.get(x);}).join(',');
  }
  for(let i=0;i<samples.length;i++){
    const orders={},r=solve(renamed(samples[i][1],orders));
    assert(sig(out[i])===sig(r),'renamed type summary '+i);
    const expected=out[i].witnesses.map(w=>normalized(orders.left.map(j=>w.p[j]).concat(orders.right.map(j=>w.q[j])))+'/'+w.finest).sort();
    const actual=r.witnesses.map(w=>normalized(w.p.concat(w.q))+'/'+w.finest).sort();
    assert(JSON.stringify(actual)===JSON.stringify(expected),'renamed simultaneous partitions '+i);
  }
  const side={states:['a','b','c'],commands:{}},quiet=solve({left:side,right:side}),ws=quiet.witnesses.filter(w=>quiet.types[w.tid].n===2);
  const core=conflict(ws,[[0,0],[0,1],[1,0]],[0,2]);
  assert(core.length===3&&!ws.some(w=>compatible(w,core))&&core.every((_,i)=>ws.some(w=>compatible(w,core.filter((_,j)=>i!==j)))),'minimal joint conflict');
  function testMarks(ws){
    const marks=comparisonMarks(ws),rows=[];
    for(let a=0;a<ws[0].p.length;a++){
      const token=encodeMark(marks.classForLeft[a],marks.width);
      assert(token.length===marks.width,'fixed-width transfers');
      const expected=ws[0].q.map((_,b)=>ws.some(w=>w.p[a]===w.q[b]));
      rows.push(expected.join(','));
      expected.forEach((value,b)=>assert(receiveMark(marks.accepts,marks.width,token,b)===value,'right-only mark test'));
    }
    assert(marks.classes.length===new Set(rows).size,'exact neighborhood count');
    return marks.width;
  }
  for(const r of out)for(const t of r.types){
    const ws=t.wids.map(i=>r.witnesses[i]);testMarks(ws);
    const a=0,b=ws[0].q.indexOf(ws[0].p[a]);testMarks(ws.filter(w=>w.p[a]===w.q[b]));
  }
  for(const t of out[5].types.filter(t=>t.maximal)){
    const ws=t.wids.map(i=>out[5].witnesses[i]),b=ws[0].q.indexOf(ws[0].p[0]);
    assert(testMarks(ws)===1&&testMarks(ws.filter(w=>w.p[0]===w.q[b]))===2,'affine mark widths before and after an anchor');
  }
  return 'Passed six fixtures, six exact renamings, a three-pair refusal, and all mark-board trials before and after one anchor in every fixture type.';
}

console.log(vm.runInNewContext('('+testExplorer.toString()+')()',context));
