"use strict";
/* Run: node test_workbench.js [agreement-vectors.json]
   Tests execute the exact same embedded numerical kernel as the offline UI. */
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const html = fs.readFileSync(path.join(__dirname, "workbench.html"), "utf8");
const match = html.match(/<script id="q91-kernel">([\s\S]*?)<\/script>/);
assert.ok(match, "The workbench must expose its embedded exact kernel");
const sandbox = { console };
vm.createContext(sandbox);
vm.runInContext(match[1], sandbox, { filename: "workbench-kernel.js" });
const Q = sandbox.Q91;
const plain = x => JSON.parse(JSON.stringify(x));
let passed = 0;
function test(name, f) { f(); passed++; console.log("PASS " + name); }
function eq(actual, expected) { assert.deepEqual(plain(actual), plain(expected)); }
const triangle = { A: [["-1","0"],["0","-1"],["1","1"]], b: ["0","0","2"], point: ["2","2"] };
const a1 = {id:"a1",laws:["L1","L2"],costs:["1"],margin:"1",interface:"red"};
const a2 = {id:"a2",laws:["L1"],costs:["2"],margin:"1",interface:"blue"};
const b1 = {id:"b1",laws:[],costs:["100"],margin:"1",interface:"red"};
const b2 = {id:"b2",laws:[],costs:["0"],margin:"1",interface:"blue"};
// Catches unsafe Number arithmetic and failure to normalize exact fractions.
test("rational arithmetic remains exact beyond IEEE integer precision", () => {
  assert.equal(Q.rat("9007199254740993/6"), "3002399751580331/2");
  assert.equal(Q.add("1/3", "1/6"), "1/2");
  assert.equal(Q.mul("-7/8", "4/21"), "-1/6");
  assert.throws(() => Q.rat(0.1));
  assert.throws(() => Q.rat("1/0"));
});
// Catches use of independently clamped coordinates for a coupled legal set.
test("coupled halfspace repair is exact", () => {
  eq(Q.project(triangle), {point:["1","1"],cost:"2"});
  eq(Q.project({...triangle,point:["-3","4"]}),{point:["0","2"],cost:"13"});
  eq(Q.project({...triangle,point:["1/3","2/3"]}),{point:["1/3","2/3"],cost:"0"});
});
// Catches dropping the metric weights, dependent active constraints, or extra dimensions.
test("generic active-set repair respects weights, rank, and dimension", () => {
  eq(Q.project({A:[["1","1"],["-1","-1"]],b:["1","-1"],point:["0","0"],weights:["1","4"]}),{point:["4/5","1/5"],cost:"4/5"});
  eq(Q.project({A:[["1","1","1"],["2","2","2"]],b:["1","2"],point:["1","1","1"]}),{point:["1/3","1/3","1/3"],cost:"4/3"});
  eq(Q.project({A:[],b:[],point:["4/7"],weights:["3"]}),{point:["4/7"],cost:"0"});
  assert.throws(()=>Q.project({A:[["1"],["-1"]],b:["0","-1"],point:["0"]}));
  assert.throws(()=>Q.project({...triangle,weights:["1","0"]}));
});
// Catches reporting multipliers for half the documented squared-distance objective.
test("detailed projection multipliers satisfy the documented KKT stationarity", () => {
  const result=Q.projectionDetailed({A:[["1"]],b:["1"],point:["2"],weights:["1"]});
  eq(result,{point:["1"],cost:"1",active:[0],multipliers:["2"]});
  assert.equal(Q.add(Q.mul("2",Q.sub(result.point[0],"2")),result.multipliers[0]),"0");
});
// Catches erasing the mathematical difference between two stage orders.
test("repair projection square reports both commuting and defective paths", () => {
  eq(Q.square({ambient:triangle,projection:[["1","0"]],projected:{A:[["-1"],["1"]],b:["0","2"]}}),{ambient_repaired:["1","1"],project_then_repair:["2"],repair_then_project:["1"],defect:["-1"],defect_squared:"1",commutes:false});
  const product={A:[["-1","0"],["1","0"],["0","-1"],["0","1"]],b:["0","2","0","2"],point:["3","4"]};
  assert.equal(Q.square({ambient:product,projection:[["1","0"]],projected:{A:[["-1"],["1"]],b:["0","2"]}}).commutes,true);
});
// Catches assuming set-preserving actions are isometries for every metric.
test("weighted metric breaks swap equivariance", () => {
  const base={A:[["1","1"],["-1","-1"]],b:["1","-1"],point:["0","0"]};
  eq(Q.equivariance({repair:{...base,weights:["1","4"]},action:[["0","1"],["1","0"]]}),{repair_then_action:["1/5","4/5"],action_then_repair:["4/5","1/5"],defect:["-3/5","3/5"],defect_squared:"18/25",commutes:false});
  assert.equal(Q.equivariance({repair:base,action:[["0","1"],["1","0"]]}).commutes,true);
});
// Catches raw law counts replacing the required set inclusion order.
test("law dominance uses inclusion and requires at least one strict improvement", () => {
  assert.equal(Q.dominates(a1,a2),true);
  assert.equal(Q.dominates({...a1,laws:["L1","L2"]},{...a2,laws:["L3"]}),false);
  assert.equal(Q.dominates(a1,a1),false);
  eq(Q.frontier([a1,a2]).map(x=>x.id),["a1"]);
});
// Catches joining mismatched interfaces and pruning a globally useful candidate.
test("safe interface grouped pruning preserves the full frontier", () => {
  assert.equal(Q.join(a1,b2),null);
  eq(Q.join(a2,b2),{id:"a2+b2",laws:["L1"],costs:["2"],margin:"1",interface:"blue"});
  eq(Q.compositions([a1,a2],[b1,b2],"exact").map(x=>x.id),["a1+b1","a2+b2"]);
  eq(Q.compositions([a1,a2],[b1,b2],"greedy").map(x=>x.id),["a1+b1"]);
  eq(Q.compositions([a1,a2],[b1,b2],"safe").map(x=>x.id),["a1+b1","a2+b2"]);
});
// Catches rounded decimal values and ambiguous duplicate-key imports.
test("canonical JSON and strict JSON import are deterministic", () => {
  assert.equal(Q.canonical({z:["1/2",true],a:2}),'{"a":2,"z":["1/2",true]}');
  eq(Q.parseJSON('{"a":[1,"2/3",null]}'),{a:[1,"2/3",null]});
  assert.throws(()=>Q.parseJSON('{"a":1,"a":2}'));
  assert.throws(()=>Q.parseJSON('{"a":0.25}'));
  assert.throws(()=>Q.parseJSON('{"a":1e0}'));
  assert.throws(()=>Q.parseJSON('{"__proto__":1}'));
  assert.throws(()=>Q.canonical({a:0.25}));
});
// Catches UTF-16 key sorting, which disagrees with Python's Unicode ordering.
test("canonical JSON follows Unicode scalar ordering across engines", () => {
  assert.equal(Q.canonical({"\u{10000}":2,"\uE000":1}),'{"\uE000":1,"\u{10000}":2}');
});
// Catches discarding valid objective vectors with no numerical cost coordinates.
test("empty cost vectors retain law and margin dominance", () => {
  assert.equal(Q.dominates({...a1,costs:[]},{...a2,costs:[]}),true);
  eq(Q.join({...a1,costs:[]},{...b1,costs:[]}),{id:"a1+b1",laws:["L1","L2"],costs:[],margin:"1",interface:"red"});
});
// Catches noncanonical law-set serialization on valid Unicode law identifiers.
test("law unions use the Python canonical Unicode ordering", () => {
  eq(Q.join({...a1,laws:["\u{10000}"]},{...b1,laws:["\uE000"]}).laws,["\uE000","\u{10000}"]);
});
// Catches treating pairwise satisfiability as a joint pullback witness.
test("finite pullback distinguishes all pairwise checks from the joint check", () => {
  const domains={a:[0,1],b:[0,1],c:[0,1]};
  const seams=[{left:"a",right:"b",relation:"eq"},{left:"b",right:"c",relation:"eq"},{left:"c",right:"a",relation:"neq"}];
  eq(Q.finitePullback({domains,seams}),[]);
  for(let i=0;i<3;i++)assert.equal(Q.finitePullback({domains,seams:seams.filter((_,j)=>i!==j)}).length,2);
  assert.throws(()=>Q.finitePullback({domains,seams:[{left:"a",right:"z",relation:"eq"}]}));
});
// Catches false-positive UI seams and the six explicitly demonstrated forgeries.
test("typed endpoints and six receipt guard predicates reject invalid claims", () => {
  assert.equal(Q.typedConnection({id:"a",output_type:"T"},{id:"b",input_type:"U"}).ok,false);
  assert.equal(Q.typedConnection({id:"a",output_type:"T"},{id:"b",input_type:"T"}).ok,true);
  assert.equal(Q.guard("law_inclusion",{a:{...a1,laws:["L1","L2"]},b:{...a2,laws:["L3"]}}).ok,false);
  assert.equal(Q.guard("tier",{absorbed_laws:["E1"],warranted_absorbed_laws:[]}).ok,false);
  assert.equal(Q.guard("norm",{left:{norm_tag:"L2",scale_denominator:"1"},right:{norm_tag:"L_inf",scale_denominator:"1"}}).ok,false);
  assert.equal(Q.guard("scope",{scope:["a","b"],parent_scopes:[["a"]]}).ok,false);
  assert.equal(Q.guard("hash",{expected:"abc",actual:"abd"}).ok,false);
  assert.equal(Q.guard("cue",{sound:true,parent_sound:[true,false]}).ok,false);
});
function agreement(file) {
  const vectors = Q.parseJSON(fs.readFileSync(file,"utf8"));
  for (const [i,v] of (vectors.projection||[]).entries()) test("Python projection agreement "+i,()=>eq(Q.project(v.input),v.expected));
  for (const [i,v] of (vectors.dominance||[]).entries()) test("Python dominance agreement "+i,()=>assert.equal(Q.dominates(v.a,v.b),v.expected));
  for (const [i,v] of (vectors.frontier||[]).entries()) test("Python frontier agreement "+i,()=>eq(Q.frontier(v.input).map(x=>x.id).sort(),[...v.expected_ids].sort()));
  for (const [i,v] of (vectors.joins||[]).entries()) test("Python join agreement "+i,()=>eq(Q.join(v.a,v.b),v.expected));
  for (const [i,v] of (vectors.canonical||[]).entries()) test("Python canonical agreement "+i,()=>assert.equal(Q.canonical(v.input),v.expected));
}
const agreementPath=process.argv[2]||path.join(__dirname,"agreement-vectors.json");
if(fs.existsSync(agreementPath)) agreement(agreementPath);
else if(process.argv[2]) throw new Error("Missing agreement vectors: "+agreementPath);
console.log("Workbench: "+passed+" checks passed.");
