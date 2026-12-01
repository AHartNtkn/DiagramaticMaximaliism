#!/usr/bin/env node
'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const vm = require('node:vm');
const {execFileSync} = require('node:child_process');
const testCases = [];
const test = (name, fn) => testCases.push([name, fn]);
let Q;
try { Q = require('./explorer.js'); } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; }

test('exact explorer implementation is exported for offline execution', () => {
  assert.ok(Q && typeof Q.solve === 'function', 'Q66.solve must be available');
});

test('decimal slider values retain their exact rational value', () => {
  assert.equal(Q.str(Q.rat('0.125')), '1/8');
  assert.equal(Q.str(Q.rat('-1.250')), '-5/4');
  assert.equal(Q.str(Q.rat('1e-3')), '1/1000');
  assert.equal(Q.str(Q.rat('9007199254740993')), '9007199254740993');
  assert.throws(() => Q.rat('1/0'));
  assert.throws(() => Q.rat('NaN'));
});

test('matching pennies has one exact mixed Nash and one CE vertex', () => {
  const result = Q.solve({A:[['1','-1'],['-1','1']],B:[['-1','1'],['1','-1']]});
  assert.equal(result.nash.cardinality, 1);
  assert.deepEqual(result.nash.pure, []);
  assert.deepEqual(result.nash.isolated[0].x, ['1/2','1/2']);
  assert.deepEqual(result.nash.isolated[0].y, ['1/2','1/2']);
  assert.deepEqual(result.ce.vertices, [['1/4','1/4','1/4','1/4']]);
});

test('a segment of Nash equilibria is retained as a positive-dimensional cell', () => {
  const result = Q.solve({A:[['1','0'],['1','0']],B:[['1','0'],['1','0']]});
  assert.equal(result.nash.cardinality, 'continuum');
  assert.deepEqual(result.nash.isolated, []);
  assert.ok(result.nash.cells.some(c => c.dimension === 1 && c.I.length === 2 && c.J.length === 1));
  assert.deepEqual(result.ce.vertices, [['0','0','1','0'],['1','0','0','0']]);
});

test('mixed-only strict domination returns an exact positive margin', () => {
  const result = Q.solve({A:[['3','0'],['0','3'],['1','1']],B:[['1','0'],['0','1'],['0','0']]});
  const witness = result.domination.find(d => d.player === 0 && d.strategy === 2);
  assert.ok(witness);
  assert.deepEqual(witness.weights, ['1/2','1/2','0']);
  assert.equal(witness.margin, '1/2');
  assert.deepEqual(result.envelopes.row[2].vertices, []);
});

test('piecewise polynomial input is evaluated at the exact slider string', () => {
  const family = {kind:'family',id:'test-path',players:['a','b'],strategies:[['r0','r1'],['c0','c1']],segments:[
    {lo:'0',hi:'1',A:[[['0','1'],['1']],[['1'],['0','0','1']]],B:[[['0'],['1']],[['1'],['0']]]},
    {lo:'1',hi:'2',A:[[['1'],['1']],[['1'],['2','-1']]],B:[[['0'],['1']],[['1'],['0']]]}
  ]};
  assert.deepEqual(Q.evaluateFamily(family,'0.125').A,[['1/8','1'],['1','1/64']]);
  assert.deepEqual(Q.evaluateFamily(family,'3/2').A,[['1','1'],['1','1/2']]);
  assert.throws(()=>Q.evaluateFamily(family,'-1/100'));
});

test('the selected exact joint law, not its projection, decides CE membership', () => {
  const game={A:[['1','-1'],['-1','1']],B:[['-1','1'],['1','-1']]};
  const solution=Q.solve(game);
  const yes=Q.inspectJoint(game,solution,['1/4','1/4','1/4','1/4']);
  const no=Q.inspectJoint(game,solution,['1/2','0','0','1/2']);
  assert.equal(yes.isCE,true); assert.equal(yes.independent,true);
  assert.equal(no.isCE,false); assert.equal(no.independent,false);
  assert.deepEqual(no.x,['1/2','1/2']); assert.deepEqual(no.y,['1/2','1/2']);
  assert.ok(no.slacks.some(q=>Q.rat(q).cmp(0)<0));
});

test('projected convex hull uses exact orientation and discards interior points', () => {
  assert.deepEqual(Q.convexHull([['0','0'],['1','0'],['0','1'],['1/3','1/3']]),[['0','0'],['1','0'],['0','1']]);
  assert.deepEqual(Q.convexHull([['0','0'],['1/2','1/2'],['1','1']]),[['0','0'],['1','1']]);
});

test('a simplex cut only by zero inequalities retains canonical exact vertex order', () => {
  assert.deepEqual(Q.simplexVertices(2,[['0','0']]).map(v=>v.map(Q.str)),[['0','1'],['1','0']]);
});

class Element {
  constructor(id) { this.id=id; this.value=''; this.innerHTML=''; this.textContent=''; this.listeners={}; this.dataset={}; this.hidden=false; }
  addEventListener(type,fn) { (this.listeners[type] ||= []).push(fn); }
  setAttribute(name,value) { this[name]=String(value); }
  fire(type,target=this) { for(const fn of this.listeners[type] || []) fn({target,key:type==='keydown'?'Enter':undefined,preventDefault(){}}); }
}
class DocumentHarness {
  constructor() { this.elements=new Map(); }
  getElementById(id) { if(!this.elements.has(id)) this.elements.set(id,new Element(id)); return this.elements.get(id); }
}
test('chance nodes preserve declared probabilities and unconditional reach in linked trees', () => {
  const terminal=(id,payoffs)=>({id,payoffs});
  const cases=[
    {kind:'tree',id:'chance-half',players:['p','q'],root:'r',nodes:[
      {id:'r',chance:[{prob:'1/2',to:'a'},{prob:'1/2',to:'b'}]},terminal('a',['1','0']),terminal('b',['0','1'])]},
    {kind:'tree',id:'chance-zero',players:['p','q'],root:'r',nodes:[
      {id:'r',chance:[{prob:'0',to:'a'},{prob:'1',to:'b'}]},terminal('a',['1','0']),terminal('b',['0','1'])]},
    {kind:'tree',id:'decision-chance',players:['p','q'],root:'r',nodes:[
      {id:'r',player:0,info:'i',edges:[{action:'enter',to:'c'},{action:'stay',to:'z'}]},
      {id:'c',chance:[{prob:'1/3',to:'a'},{prob:'2/3',to:'b'}]},
      terminal('a',['1','0']),terminal('b',['0','1']),terminal('z',['0','0'])]}
  ];
  for(const spec of cases){
    const certificate=JSON.parse(execFileSync('python3',['-c',
      'import sys,json;from synth import synthesize;print(json.dumps(synthesize(json.load(sys.stdin))))'],
      {cwd:__dirname,input:JSON.stringify(spec),encoding:'utf8'}));
    const doc=new DocumentHarness(),ui=Q.mount(doc,{controls:[{spec,certificate,samples:[]}]});
    assert.equal(ui.getState().inspection.terminalProbabilities.reduce((a,v)=>a.add(Q.rat(v)),Q.rat(0)).toString(),'1');
    const html=doc.getElementById('tree-pane').innerHTML;
    assert.match(html,/chance/);assert.match(html,/reach/);assert.doesNotMatch(html,/undefined|NaN/);
    for(const node of spec.nodes)for(const edge of node.chance||[])assert.ok(html.includes(`chance ${edge.prob}`));
    if(spec.id==='decision-chance'){
      doc.getElementById('matrix-pane').fire('click',{dataset:{cell:'1,0'}});
      assert.match(doc.getElementById('tree-pane').innerHTML,/chance 1\/3/);
      assert.match(doc.getElementById('tree-pane').innerHTML,/reach 0/);
      assert.deepEqual(ui.getState().inspection.terminalProbabilities,['0','0','1']);
    }
  }
});
test('a real slider input rebuilds every linked pane from the exact new payoff', () => {
  const spec={kind:'family',id:'slider-test',title:'Test path',players:['p0','p1'],strategies:[['r0','r1'],['c0','c1']],segments:[
    {lo:'0',hi:'1',A:[[['1','1'],['-1']],[['-1'],['1']]],B:[[['-1'],['1']],[['1'],['-1']]]}
  ],samples:['0','1/2','1']};
  const doc=new DocumentHarness();
  const ui=Q.mount(doc,{controls:[{spec,samples:[]}]});
  const before={};
  for(const id of ['matrix-pane','tree-pane','envelope-pane','nash-pane','ce-pane','selection-pane']) before[id]=doc.getElementById(id).innerHTML;
  doc.getElementById('payoff-slider').value='0.125';
  doc.getElementById('payoff-slider').fire('input');
  const state=ui.getState();
  assert.equal(state.parameter,'1/8'); assert.equal(state.game.A[0][0],'9/8');
  assert.deepEqual(state.solution.nash.isolated[0].x,['1/2','1/2']);
  assert.deepEqual(state.solution.nash.isolated[0].y,['16/33','17/33']);
  for(const id of Object.keys(before)) assert.notEqual(doc.getElementById(id).innerHTML,before[id],`${id} must reflect the slider update`);
  assert.match(doc.getElementById('tree-pane').innerHTML,/16\/33|8\/33/);
  doc.getElementById('ce-pane').fire('change',{dataset:{ceSelect:'1'},value:'0'});
  assert.equal(ui.getState().selection.kind,'ce');
  doc.getElementById('matrix-pane').fire('click',{dataset:{cell:'0,0'}});
  assert.deepEqual(ui.getState().inspection.joint,['1','0','0','0']);
  assert.equal(ui.getState().inspection.isCE,false);
  doc.getElementById('boundary-buttons').fire('click',{dataset:{parameter:'1/2'}});
  assert.equal(ui.getState().parameter,'1/2');
  assert.deepEqual(ui.getState().solution.nash.isolated[0].y,['4/9','5/9']);
  doc.getElementById('parameter-input').value='2';
  doc.getElementById('parameter-input').fire('keydown');
  assert.equal(ui.getState().parameter,'1/2','Rejected inputs must preserve the current exact state');
  assert.match(doc.getElementById('app-error').textContent,/outside/);
});

test('algebraic boundary selection exposes its exact certificate without inventing a rational threshold', () => {
  const spec={kind:'family',id:'algebraic-ui-test',title:'Root record',players:['p0','p1'],strategies:[['r0','r1'],['c0','c1']],segments:[{lo:'1',hi:'2',A:[[['1'],['-1']],[['-1'],['1']]],B:[[['-1'],['1']],[['1'],['-1']]]}],samples:['1','2']};
  const t={field:{polynomial:['-2','0','1'],interval:['7/5','3/2']},coefficients:['0','1']};
  const point={t,signature:{cardinality:1,support_pairs:[[[0,1],[0,1]]],pure:[],dimensions:[0]},normal:{A:[[{field:t.field,coefficients:['0','1']}]]},solution:{nash:{cardinality:1}}};
  const doc=new DocumentHarness(),ui=Q.mount(doc,{controls:[{spec,samples:[],strata:{sigma:[t],points:[point],intervals:[]}}]});
  assert.match(doc.getElementById('boundary-buttons').innerHTML,/data-algebraic/);
  doc.getElementById('boundary-buttons').fire('click',{dataset:{algebraic:'0'}});
  assert.equal(ui.getState().parameter,'1');
  assert.equal(ui.getState().algebraicPoint,point);
  assert.match(doc.getElementById('threshold-note').innerHTML,/7\/5/);
  assert.match(doc.getElementById('threshold-note').innerHTML,/Live panes remain at rational t = 1/);
});

test('the packaged HTML executes offline and preserves the selected exact law', () => {
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'q66-explorer-'));
  try {
    fs.mkdirSync(path.join(root,'controls'));fs.mkdirSync(path.join(root,'certificates'));
    fs.copyFileSync(path.join(__dirname,'explorer.js'),path.join(root,'explorer.js'));
    const game={kind:'normal',id:'packaging-test',players:['left','right'],strategies:[['__JAVASCRIPT__','</script><script>throw Error(1)</script>'],['l','r']],A:[['1','-1'],['-1','1']],B:[['-1','1'],['1','-1']]};
    fs.writeFileSync(path.join(root,'controls','packaging-test.json'),JSON.stringify(game));
    fs.writeFileSync(path.join(root,'certificates','packaging-test.json'),JSON.stringify({schema:'q66/1',input:game,normal:game,reduction:null,spe:null,...Q.solve(game)}));
    execFileSync('python3',[path.join(__dirname,'build_explorer.py'),'--root',root],{encoding:'utf8'});
    const html=fs.readFileSync(path.join(root,'explorer.html'),'utf8');
    assert.doesNotMatch(html,/<(?:script|link)[^>]+(?:src|href)=["']https?:/i);
    const document=new DocumentHarness(),context={document};vm.createContext(context);
    const data=html.match(/<script id="q66-data" type="application\/json">([\s\S]*?)<\/script>/)[1];
    document.getElementById('q66-data').textContent=data;
    for(const match of html.matchAll(/<script>([\s\S]*?)<\/script>/g))vm.runInContext(match[1],context,{timeout:10000});
    assert.equal(context.Q66_APP.getState().solution.nash.cardinality,1);
    assert.equal(context.Q66_APP.getState().inspection.joint.join(','),'1/4,1/4,1/4,1/4');
    assert.match(document.getElementById('selection-pane').innerHTML,/Passes/);
  } finally { fs.rmSync(root,{recursive:true,force:true}); }
});

const exactFields=['nash','ce','envelopes','domination','welfare'];
function agree(actual,expected,label) {
  for(const field of exactFields)assert.deepEqual(actual[field],expected[field],`${label}: exact ${field}`);
}
function loadBundle() {
  return JSON.parse(execFileSync('python3',[path.join(__dirname,'build_explorer.py'),'--bundle-only'],{encoding:'utf8',maxBuffer:128*1024*1024}));
}
function decimalString(value) {
  const q=Q.rat(value);let d=q.d,twos=0,fives=0;
  while(d%2n===0n){d/=2n;twos++;}while(d%5n===0n){d/=5n;fives++;}
  if(d!==1n)return null;
  const places=Math.max(twos,fives),scale=10n**BigInt(places),n=q.n*scale/q.d;
  if(!places)return String(n);
  const digits=String(n<0n?-n:n).padStart(places+1,'0');
  return `${n<0n?'-':''}${digits.slice(0,-places)}.${digits.slice(-places)}`;
}

if(!process.argv.includes('--unit-only')) {
  test('every packaged Python fixed-game certificate agrees with the independent BigInt solver',()=>{
    const directory=path.join(__dirname,'certificates');
    const files=fs.readdirSync(directory).filter(name=>name.endsWith('.json')).sort();
    assert.ok(files.length,'Fixed-game certificates are required for integration tests');
    for(const name of files){const certificate=JSON.parse(fs.readFileSync(path.join(directory,name),'utf8'));agree(Q.solve(certificate.normal),certificate,name);}
    process.stdout.write(`  compared ${files.length} fixed certificates, including any data-only holdout\n`);
  });

  test('actual parameter events agree at every rational stratum point and every certified open interval',()=>{
    const bundle=loadBundle(),doc=new DocumentHarness(),ui=Q.mount(doc,bundle);let fixed=0,points=0,intervals=0,algebraic=0;
    for(const entry of bundle.controls.filter(e=>e.spec.kind==='family')) {
      doc.getElementById('control-select').value=entry.spec.id;doc.getElementById('control-select').fire('change');
      const probes=[];
      for(const sample of entry.samples){probes.push({t:sample.t,expected:sample.certificate,normal:sample.certificate.normal,kind:'fixed'});fixed++;}
      assert.ok(entry.strata,`Missing complete parameter decomposition for ${entry.spec.id}`);
      for(const record of entry.strata.points)if(typeof record.t==='string'){probes.push({t:record.t,expected:record.solution,normal:record.normal,kind:'point'});points++;}
      for(const record of entry.strata.intervals){probes.push({t:record.sample,expected:record.solution,normal:record.normal,kind:'interval'});intervals++;}
      for(const probe of probes) {
        const decimal=decimalString(probe.t);
        if(decimal!==null){doc.getElementById('payoff-slider').value=decimal;doc.getElementById('payoff-slider').fire('input');}
        else doc.getElementById('boundary-buttons').fire('click',{dataset:{parameter:probe.t}});
        assert.equal(doc.getElementById('app-error').textContent,'',`${entry.spec.id}@${probe.t}`);
        assert.equal(ui.getState().parameter,Q.str(probe.t));
        assert.deepEqual(ui.getState().game.A,probe.normal.A);assert.deepEqual(ui.getState().game.B,probe.normal.B);
        agree(ui.getState().solution,probe.expected,`${entry.spec.id}@${probe.t} (${probe.kind})`);
      }
      const roots=entry.strata.points.filter(p=>typeof p.t==='object');
      roots.forEach((point,index)=>{
        const t=ui.getState().parameter;doc.getElementById('boundary-buttons').fire('click',{dataset:{algebraic:String(index)}});
        assert.equal(ui.getState().parameter,t);assert.deepEqual(ui.getState().algebraicPoint,point);assert.equal(doc.getElementById('app-error').textContent,'');algebraic++;
      });
    }
    process.stdout.write(`  replayed ${fixed} rational samples, ${points} rational point strata, ${intervals} interval samples, ${algebraic} exact algebraic proof views\n`);
  });

  test('each static control, including new holdouts, renders and links exact terminal laws',()=>{
    const bundle=loadBundle(),doc=new DocumentHarness(),ui=Q.mount(doc,bundle);let profiles=0;
    for(const entry of bundle.controls.filter(e=>e.spec.kind!=='family')) {
      doc.getElementById('control-select').value=entry.spec.id;doc.getElementById('control-select').fire('change');
      assert.equal(doc.getElementById('app-error').textContent,'');agree(ui.getState().solution,entry.certificate,entry.spec.id);
      for(let i=0;i<entry.certificate.normal.A.length;i++)for(let j=0;j<entry.certificate.normal.A[0].length;j++){
        doc.getElementById('matrix-pane').fire('click',{dataset:{cell:`${i},${j}`}});
        if(entry.certificate.reduction)assert.deepEqual(ui.getState().inspection.terminalProbabilities,entry.certificate.reduction.terminal_distributions[i][j]);
        assert.equal(doc.getElementById('app-error').textContent,'');profiles++;
      }
      doc.getElementById('ce-pane').fire('change',{dataset:{ceSelect:'1'},value:'0'});
      assert.deepEqual(ui.getState().inspection.joint,entry.certificate.ce.vertices[0]);
      assert.equal(ui.getState().inspection.isCE,true);
      assert.match(doc.getElementById('ce-pane').innerHTML,/Projection only/);
      if(entry.spec.kind==='tree')assert.match(doc.getElementById('tree-pane').innerHTML,/Input extensive tree/);
      else assert.match(doc.getElementById('tree-pane').innerHTML,/Declared simultaneous realization/);
    }
    process.stdout.write(`  traced ${profiles} pure joint laws through the linked views\n`);
  });

  test('uncatalogued decimal slider values and envelope probes agree with fresh Python rational synthesis',()=>{
    const bundle=loadBundle(),doc=new DocumentHarness(),ui=Q.mount(doc,bundle),requests=[];
    for(const entry of bundle.controls.filter(e=>e.spec.kind==='family')) {
      doc.getElementById('control-select').value=entry.spec.id;doc.getElementById('control-select').fire('change');
      for(const segment of entry.spec.segments){
        const t=Q.rat(segment.lo).mul(63).add(Q.rat(segment.hi).mul(37)).div(100),decimal=decimalString(t);
        assert.notEqual(decimal,null,'The packaged slider probe must have a finite decimal expansion');
        doc.getElementById('payoff-slider').value=decimal;doc.getElementById('payoff-slider').fire('input');
        assert.equal(doc.getElementById('app-error').textContent,'');
        requests.push({family:entry.spec,t:decimal,actual:ui.getState().solution,inspection:ui.getState().inspection});
      }
    }
    const script=`import json,sys\nfrom fractions import Fraction as F\nsys.path.insert(0,sys.argv[1])\nfrom synth import synthesize\nitems=json.load(sys.stdin); out=[]\nfor item in items:\n f=item['family'];t=F(item['t']);s=next(s for s in f['segments'] if F(s['lo'])<=t<=F(s['hi']))\n def matrix(rows):\n  return [[str(sum((F(c)*t**k for k,c in enumerate(cs)),F(0))) for cs in row] for row in rows]\n game={'kind':'normal','id':'decimal-probe','players':f['players'],'strategies':f['strategies'],'A':matrix(s['A']),'B':matrix(s['B'])}\n cert=synthesize(game);a=[[F(q) for q in row] for row in game['A']];b=[[F(q) for q in row] for row in game['B']];joint=list(map(F,item['inspection']['joint']));m=len(a);n=len(a[0]);x=[sum(joint[i*n:(i+1)*n]) for i in range(m)];y=[sum(joint[i*n+j] for i in range(m)) for j in range(n)]\n row_values=[str(sum(a[i][j]*y[j] for j in range(n))) for i in range(m)];column_values=[str(sum(b[i][j]*x[i] for i in range(m))) for j in range(n)]\n out.append({'certificate':cert,'rowValues':row_values,'columnValues':column_values})\nprint(json.dumps(out))\n`;
    const expected=JSON.parse(execFileSync('python3',['-I','-c',script,__dirname],{input:JSON.stringify(requests),encoding:'utf8',maxBuffer:128*1024*1024}));
    requests.forEach((request,i)=>{agree(request.actual,expected[i].certificate,`${request.family.id}@${request.t}`);assert.deepEqual(request.inspection.rowValues,expected[i].rowValues);assert.deepEqual(request.inspection.columnValues,expected[i].columnValues);});
    process.stdout.write(`  independently solved ${requests.length} uncatalogued decimal slider values\n`);
  });
}

async function main() {
  let failed = 0;
  for (const [name, fn] of testCases) {
    try { await fn(); process.stdout.write(`PASS ${name}\n`); }
    catch (e) { failed++; process.stderr.write(`FAIL ${name}: ${e.stack}\n`); }
  }
  process.stdout.write(`${testCases.length - failed}/${testCases.length} explorer tests passed\n`);
  if (failed) process.exitCode = 1;
}
main();
