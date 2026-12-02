#!/usr/bin/env node
'use strict';
// Real computations are loaded from the exact script used by the browser.
// These literal expectations are independent arithmetic examples.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const own = [
  {name:'rational cancellation beyond binary64 precision',field:'Q',operation:'scalar',x:['9007199254740993','1/3'],y:['-9007199254740992','2/3'],parameters:{alpha:1,beta:1,c:[0,0]},expected:['1','1']},
  {name:'rational scalar midpoint',field:'Q',operation:'scalar',x:['1/3','-2/7'],y:['2/3','9/7'],parameters:{alpha:'1/2',beta:'1/2',c:[0,0]},expected:['1/2','1/2']},
  {name:'prime-field negative normalization',field:5,operation:'scalar',x:[-1,2],y:[3,4],parameters:{alpha:2,beta:3,c:[1,2]},expected:['3','3']},
  {name:'noncommuting matrix action',field:2,operation:'matrix',x:[1,1],y:[0,1],parameters:{A:[[0,1],[0,0]],B:[[0,0],[1,0]],c:[0,1]},expected:['1','1']},
  {name:'rational matrix with translation',field:'Q',operation:'matrix',x:['1/2',3],y:[4,'1/3'],parameters:{A:[[1,2],[-1,0]],B:[[0,3],[2,0]],c:[1,'-1/2']},expected:['17/2','7']},
  {name:'rational point reflection',field:'Q',operation:'point_reflection',x:['1/3',-2],y:['-1/3',5],parameters:{},expected:['1','-9']},
  {name:'modular point reflection',field:7,operation:'point_reflection',x:[1,6],y:[4,2],parameters:{},expected:['5','3']},
  {name:'hyperplane reflection returns canonical normal line',field:'Q',operation:'hyperplane_reflection',x:[1,-1,0],y:[0,1,-1],parameters:{},expected:['1','0','-1']},
  {name:'rational min compares by cross multiplication',field:'Q',operation:'min',x:['9007199254740993','2/3'],y:['9007199254740992','3/4'],parameters:{},expected:['9007199254740992','2/3']},
  {name:'rational max compares by cross multiplication',field:'Q',operation:'max',x:['-1/7','2/3'],y:['-1/8','3/4'],parameters:{},expected:['-1/8','3/4']},
  {name:'rational determinant nonzero',field:'Q',operation:'determinant',x:[1,1,0],y:[1,0,1],z:[0,1,1],parameters:{},expected:'-2'},
  {name:'characteristic two determinant zero',field:2,operation:'determinant',x:[1,1,0],y:[1,0,1],z:[0,1,1],parameters:{},expected:'0'}
];
function fail(message) { process.stderr.write(`FAIL: ${message}\n`); process.exit(1); }
const htmlPath = path.join(__dirname,'explorer.html');
if (!fs.existsSync(htmlPath)) fail('the explorer exact evaluator is not implemented');
const html = fs.readFileSync(htmlPath,'utf8');
const source = html.match(/<script id="exact-core">([\s\S]*?)<\/script>/);
if (!source) fail('the explorer does not expose script#exact-core');
const context = vm.createContext(Object.create(null));
vm.runInContext(source[1],context,{filename:'explorer.html#exact-core',timeout:10000});
if (!context.Q92Exact || typeof context.Q92Exact.vector !== 'function') fail('Q92Exact.vector is not implemented');
const requested = process.argv[2];
let supplied = [];
if (requested !== '--self-test') {
  const vectorPath = requested || path.join(__dirname,'data','node_vectors.json');
  if (!fs.existsSync(vectorPath)) fail(`independent vector file missing: ${vectorPath}`);
  supplied = JSON.parse(fs.readFileSync(vectorPath,'utf8'));
  if (!Array.isArray(supplied) || supplied.length === 0) fail('independent vector file must be a nonempty array');
}
let checked = 0;
for (const spec of [...own,...supplied]) {
  let got;
  try { got = context.Q92Exact.vector(spec); }
  catch (error) { fail(`${spec.name}: evaluator threw ${error.message}`); }
  if (JSON.stringify(got) !== JSON.stringify(spec.expected)) fail(`${spec.name}: expected ${JSON.stringify(spec.expected)}, got ${JSON.stringify(got)}`);
  checked++;
}
const invalid = [
  {name:'composite field',field:4,operation:'scalar',x:[1],y:[2],parameters:{alpha:1,beta:1,c:[0]}},
  {name:'zero rational denominator',field:'Q',operation:'scalar',x:['1/0'],y:[2],parameters:{alpha:1,beta:1,c:[0]}},
  {name:'hidden parameter table',field:'Q',operation:'scalar',x:[1],y:[2],parameters:{alpha:1,beta:1,c:[0],lookup:[[1]]}},
  {name:'isotropic reflection normal',field:5,operation:'hyperplane_reflection',x:[1,2],y:[2,1],parameters:{}},
  {name:'ordered finite field',field:3,operation:'min',x:[1],y:[2],parameters:{}},
  {name:'dimension mismatch',field:'Q',operation:'point_reflection',x:[1,2],y:[2],parameters:{}},
  {name:'unsafe numeric scalar',field:'Q',operation:'scalar',x:[9007199254740992],y:[1],parameters:{alpha:1,beta:1,c:[0]}},
  {name:'negative rational denominator syntax',field:'Q',operation:'point_reflection',x:['1/-2'],y:[1],parameters:{}},
  {name:'characteristic-two normal reflection',field:2,operation:'hyperplane_reflection',x:[1,0],y:[0,1],parameters:{}},
  {name:'string finite-field scalar',field:3,operation:'point_reflection',x:['1'],y:[2],parameters:{}}
];
for (const spec of invalid) {
  let rejected = false;
  try { context.Q92Exact.vector(spec); } catch (_) { rejected = true; }
  if (!rejected) fail(`accepted ${spec.name}`);
}
const demoMatch=html.match(/<script id="demo-data" type="application\/json">([\s\S]*?)<\/script>/);
if(!demoMatch)fail('built-in exact demonstrations are missing');
const demos=JSON.parse(demoMatch[1]);
const expectedDemos=[true,false,false,true,true,true,true,false,false,true,true,false,false,true,true,true,false,false];
if(demos.length!==expectedDemos.length)fail('demonstration expectation count differs');
for(const [index,demo]of demos.entries()){
  const result=context.Q92Exact.inspect(demo.packet);
  if(result.ok!==expectedDemos[index])fail(`${demo.name}: expected realization=${expectedDemos[index]}, got ${result.ok}`);
}
const clone=x=>JSON.parse(JSON.stringify(x));
const forgeryCases=[
  ['duplicate affine coordinates',0,p=>{p.certificate.coordinates[1]=p.certificate.coordinates[0];}],
  ['changed operation table',0,p=>{p.instance.op[0][0]=1;}],
  ['hidden parameter lookup table',0,p=>{p.certificate.parameters.lookup=[[0,1,2]];}],
  ['fixed coefficient mismatch',0,p=>{p.target.coefficients=[1,1];}],
  ['missing scalar grammar field',0,p=>{delete p.target.coefficients;}],
  ['extra target field',0,p=>{p.target.lookup=[];}],
  ['noncommuting matrices in commuting grammar',4,p=>{p.target.commuting=true;}],
  ['wrong commuting field type',4,p=>{p.target.commuting='false';}],
  ['equal projective normal lines',5,p=>{p.certificate.coordinates[1]=[2,0];}],
  ['zero projective vector',13,p=>{p.certificate.coordinates[0]=[0,0,0];}],
  ['missing incidence',13,p=>{p.instance.collinear.pop();}],
  ['unsorted incidence list',13,p=>{p.instance.collinear.reverse();}],
  ['added false incidence',13,p=>{p.instance.collinear.push([0,1,3]);p.instance.collinear.sort((a,b)=>a[0]-b[0]||a[1]-b[1]||a[2]-b[2]);}]
];
for(const [name,index,mutate]of forgeryCases){
  const packet=clone(demos[index].packet);mutate(packet);let rejected=false;
  try{rejected=!context.Q92Exact.inspect(packet).ok;}catch(_){rejected=true;}
  if(!rejected)fail(`accepted forged packet: ${name}`);
}
const medial=context.Q92Exact.laws(demos[2].packet.instance).find(x=>x.name==='Mediality');
if(!medial||medial.pass||medial.left===medial.right)fail('S3 mediality witness is absent');
const tetra=context.Q92Exact.laws(demos[7].packet.instance).find(x=>x.name==='Involutivity');
if(!tetra||tetra.pass||tetra.left===tetra.right)fail('tetrahedral involutivity witness is absent');
for(const [index,shape]of [[11,'M3'],[12,'N5']]){
  const witness=context.Q92Exact.latticeWitness(demos[index].packet.instance);
  if(!witness||witness.kind!==shape)fail(`missing ${shape} sublattice witness`);
}
for(const [index,kind,distance,newDistance,result]of [[1,'midpoint','1','1/4',['1/2']],[8,'reflection','4','16',['-2']]]){
  const witness=context.Q92Exact.reflectionEscape(demos[index].packet);
  if(!witness||witness.kind!==kind||witness.present||witness.distance!==distance||witness.newDistance!==newDistance||JSON.stringify(witness.result)!==JSON.stringify(result))fail(`incorrect ${kind} escape witness`);
}
if(!context.Q92Exact.fanoFrame(demos[15].packet.instance))fail('Fano incidence-frame recognition failed');
if(context.Q92Exact.fanoFrame(demos[13].packet.instance)!==null)fail('Pappus falsely recognized as Fano');
if(typeof context.Q92Exact.pappusViolation!=='function')fail('Pappus obstruction validation is missing');
if(!context.Q92Exact.pappusViolation(demos[17].packet.instance,[0,1,2,3,4,5,6,7,8]))fail('Non-Pappus premise checking failed');
if(context.Q92Exact.pappusViolation(demos[13].packet.instance,[0,1,2,3,4,5,6,7,8]))fail('Pappus falsely reported as an obstruction');
const malformedLattice=clone(demos[10].packet.instance);malformedLattice.meet[1][1]=0;let malformedRejected=false;
try{context.Q92Exact.laws(malformedLattice);}catch(_){malformedRejected=true;}
if(!malformedRejected)fail('a purported lattice was not checked for its defining axioms');
process.stdout.write(`PASS: ${checked} exact operation vectors (${supplied.length} independent Python vectors), ${invalid.length} invalid inputs rejected, ${demos.length} complete demonstration audits, ${forgeryCases.length} packet forgeries rejected, 10 obstruction checks, malformed-lattice rejection.\n`);
