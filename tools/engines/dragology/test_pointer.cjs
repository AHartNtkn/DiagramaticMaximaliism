#!/usr/bin/env node
'use strict';
// These tests exercise the exported handlers bound by the offline SVG app.
// The finite oracle is the isolated Python checker, never a duplicate JS oracle.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const cp = require('node:child_process');
const base = __dirname;
const runtimePath = path.join(base, 'runtime.js');
const Q = fs.existsSync(runtimePath) ? require(runtimePath) : {};
assert.equal(typeof Q.createController, 'function', 'the real SVG gesture controller must exist');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'q69-pointer-'));
let oracleCalls = 0, eventCount = 0, queryCount = 0;
const unitsOnly = process.argv.includes('--unit');
if(process.argv.includes('--compiler')){try{compilerRegressions();}finally{fs.rmSync(tmp,{recursive:true,force:true});}process.exit(0);}

function test(name, f) {
  f();
  process.stdout.write('PASS ' + name + '\n');
}
function fixture() {
  const states = ['A', 'B', 'C', 'D'];
  const make = anchors => Object.fromEntries(states.map((s, i) => [s, {
    h: {kind:'point', x:anchors[i][0], y:anchors[i][1], w:'1', h:'1', text:s},
    k: {kind:'rect', x:String(20 + i * 3), y:'-2', w:'2', h:'2', text:'k:' + s},
    label: {kind:'text', x:'0', y:'-4', text:'state ' + s}
  }]));
  return {
    version:1, kind:'finite', id:'pointer-adversary', world:'test',
    states, initial:'A', handles:['h','k'],
    models:Object.fromEntries(states.map((s,i)=>[s,{index:i}])),
    views:[{id:'identity',values:Object.fromEntries(states.map(s=>[s,s]))},
      {id:'coarse',values:{A:'left',B:'left',C:'right',D:'right'}}],
    transitions:[...['A','B','C'].map(target=>({source:'A',handle:'h',target})),
      {source:'A',handle:'h',target:'B'},
      ...['B','D'].map(target=>({source:'B',handle:'h',target})),
      ...['A','C'].map(target=>({source:'C',handle:'h',target})),
      {source:'D',handle:'h',target:'D'},
      ...['A','D'].map(target=>({source:'A',handle:'k',target}))],
    layouts:[
      {id:'alias',renders:make([['-2','0'],['2','0'],['2','0'],['0','8']])},
      {id:'separated',renders:make([['-2','0'],['2','0'],['0','4'],['0','8']])}
    ]
  };
}
function save(name, value) {
  const file = path.join(tmp, name + '.json');
  fs.writeFileSync(file, JSON.stringify(value));
  return file;
}
function oracle(file, layout, source, handle, point) {
  const r = cp.spawnSync('python3', ['-I', path.join(base,'checker.py'), '--pointer', file, layout, source, handle, ...point], {encoding:'utf8'});
  assert.equal(r.status, 0, 'independent pointer checker: ' + r.stderr + r.stdout);
  oracleCalls++;
  return JSON.parse(r.stdout);
}
function eventHarness(c, file) {
  const captured = new Set();
  const target = {
    setPointerCapture(id) { captured.add(id); },
    hasPointerCapture(id) { return captured.has(id); },
    releasePointerCapture(id) { captured.delete(id); }
  };
  const handlers = Q.createPointerHandlers(c, {pointFromEvent:e=>e.point,handleFromEvent:e=>e.handle});
  function emit(type, point, handle='h', pointerId=17) {
    const before = c.gesture && {source:c.gesture.source,layout:c.gesture.layoutId,handle:c.gesture.handle};
    const source = before ? before.source : c.committed;
    const layout = before ? before.layout : c.layoutId;
    const h = before ? before.handle : handle;
    handlers[type]({point,handle,pointerId,button:0,currentTarget:target,preventDefault(){}});
    eventCount++;
    if (point && ['pointerdown','pointermove','pointerup'].includes(type) && (before || type==='pointerdown') && (!before || pointerId===17)) {
      if (!unitsOnly) {
        const truth = oracle(file,layout,source,h,point);
        assert.deepEqual(c.lastDecision.nearest,truth.nearest, type + ' nearest states');
        assert.equal(c.lastDecision.winner,truth.winner,type + ' tie winner');
        assert.equal(c.lastDecision.distance2,truth.distance2,type + ' exact squared distance');
        assert.equal(c.state,truth.winner,type + ' preview/commit state');
      }
      const shot = c.snapshot();
      for (const p of shot.panes) {
        assert.deepEqual(p.records,c.system.layouts.find(l=>l.id===p.id).renders[c.state], 'all rendered panes follow preview state');
      }
      for (const v of shot.views) {
        assert.deepEqual(v.value,c.system.views.find(w=>w.id===v.id).values[c.state], 'all semantic views follow preview state');
      }
      assert.deepEqual(shot.model,c.system.models?.[c.state], 'domain model follows preview');
    }
    return c.snapshot();
  }
  return {emit,captured,handlers};
}

try {
  test('BigInt fractions distinguish negative midpoint epsilon and decimal exponent coordinates',()=>{
    const F=Q.Fraction;
    assert.equal(new F('-6/8').toString(),'-3/4');
    assert.equal(new F('999999999999999999999999999999/3').toString(),'333333333333333333333333333333');
    assert.equal(F.decimal('-1.25e-20').toString(),'-1/80000000000000000000');
    assert.equal(new F('-1/100000000000000000000').compare(new F('0')),-1);
    const enormous=10n**400n,ratio=new F(enormous,enormous+1n);
    assert(Number.isFinite(ratio.toNumber()),'bounded large rational converts to a finite drawing coordinate');
    assert(Math.abs(ratio.toNumber()-1)<1e-15);
    const circle=Q.projectApprox({type:'circle',center:['0','0'],radius:'1',cover:2},[ratio.toString(),'1']);
    assert(circle.point.every(Number.isFinite));
    assert(Math.abs(circle.point[0]-Math.SQRT1_2)<1e-14);
    assert.throws(()=>new F('1/0'));
    assert.throws(()=>new F('NaN'));
  });
  test('Unicode tie order agrees with Python code-point order, including supplementary characters',()=>{
    const a='\ue000',b='\u{10000}',d={version:1,kind:'finite',id:'unicode-tie',world:'test',states:[a,b],initial:a,handles:['h'],
      transitions:[{source:a,handle:'h',target:a},{source:a,handle:'h',target:b}],
      layouts:[{id:'same',renders:{[a]:{h:{kind:'point',x:'0',y:'0'}},[b]:{h:{kind:'point',x:'0',y:'0'}}}}]};
    const c=Q.createController(d,'same');Q.pointerDown(c,{handle:'h',point:['0','0'],pointerId:1});
    assert.deepEqual(c.lastDecision.nearest,[a,b]);
    if(!unitsOnly){const result=oracle(save('unicode-tie',d),'same',a,'h',['0','0']);assert.deepEqual(c.lastDecision.nearest,result.nearest);assert.equal(c.state,result.winner);}
  });
  const data=fixture(), file=save('adversary',data);
  test('coarse view queries expose zero/multiple lifts and apply only a unique lift',()=>{
    const c=Q.createController(data,'separated');
    assert.equal(typeof c.lift,'function','finite controllers must resolve declarative view fibres');
    assert.deepEqual(c.lift('coarse','absent',true).states,[]);
    assert.equal(c.committed,'A');
    assert.deepEqual(c.lift('coarse','left',true).states,['A','B']);
    assert.equal(c.committed,'A');
    assert.deepEqual(c.lift('identity','C',true).states,['C']);
    assert.equal(c.committed,'C');
    assert(c.rewind());assert.equal(c.committed,'A');
  });
  test('frozen source and handle survive preview changes; return cancels; all panes synchronize',()=>{
    const c=Q.createController(data,'separated'), h=eventHarness(c,file);
    h.emit('pointerdown',['-2','0']);
    assert(h.captured.has(17),'the initiating SVG retains the active pointer');
    h.emit('pointermove',['2','0']);
    assert.equal(c.gesture.source,'A');
    assert.equal(c.gesture.handle,'h');
    assert.deepEqual(c.gesture.targets.map(t=>t.id),['A','B','C'],'targets are deduplicated and frozen');
    h.emit('pointermove',['0','4'],'k');
    assert.equal(c.state,'C','changing preview does not recompute Next from B');
    h.emit('pointermove',['-2','0']);
    h.emit('pointerup',['-2','0']);
    assert.equal(c.committed,'A');
    assert.equal(c.history.length,0,'no-op gesture makes no undo entry');
    assert.equal(h.captured.size,0);
  });
  test('alias ties, exact midpoint epsilon, commit, asymmetric reverse and rewind',()=>{
    const c=Q.createController(data,'alias'),h=eventHarness(c,file);
    h.emit('pointerdown',['-2','0']);
    for(const point of [['0','0'],['-1/1000000000000000000000000000000','0'],['1/1000000000000000000000000000000','0'],['2','0']]) h.emit('pointermove',point);
    assert.deepEqual(c.lastDecision.nearest,['B','C'],'coincident site states remain disclosed');
    h.emit('pointerup',['2','0']);
    assert.equal(c.committed,'B');
    assert.equal(c.history.length,1);
    h.emit('pointerdown',['2','0']);
    h.emit('pointermove',['-2','0']);
    h.emit('pointerup',['-2','0']);
    assert.equal(c.committed,'B','asymmetric reverse target set cannot restore A');
    assert(c.rewind());
    assert.equal(c.committed,'A');
    assert(!c.rewind());
  });
  test('pointercancel and lost capture restore committed state; foreign pointers have no effect',()=>{
    const c=Q.createController(data,'separated'),h=eventHarness(c,file);
    h.emit('pointerdown',['-2','0']);
    h.emit('pointermove',['0','4']);
    h.handlers.pointermove({point:['2','0'],pointerId:99});
    assert.equal(c.state,'C');
    h.emit('pointercancel');
    assert.equal(c.state,'A');
    assert.equal(c.history.length,0);
    assert.equal(h.captured.size,0);
    h.emit('pointerdown',['-2','0']);
    h.emit('pointermove',['2','0']);
    h.emit('lostpointercapture');
    assert.equal(c.state,'A');
    assert.equal(c.gesture,null);
  });
  test('exact clipped cells include closed ties and identify coincident-site aliases',()=>{
    const c=Q.createController(data,'alias');
    Q.pointerDown(c,{handle:'h',point:['-2','0'],pointerId:1});
    const cells=Q.clipVoronoi(c.gesture.targets,['-4','-3','4','3']);
    const a=cells.find(x=>x.id==='A'), b=cells.find(x=>x.id==='B');
    assert(a.polygon.some(p=>p[0]==='0'));
    assert(a.polygon.every(p=>new Q.Fraction(p[0]).compare(0)<=0));
    assert(b.polygon.every(p=>new Q.Fraction(p[0]).compare(0)>=0));
    assert.deepEqual(b.aliases,['B','C']);
    Q.pointerCancel(c,{pointerId:1});
  });
  test('continuous exact decisions expose medial sets and preserve covering sheet memory',()=>{
    const checks=[
      [{type:'segment',a:['0','0'],b:['2','0']},['3','1'],1,['2','0']],
      [{type:'polygon',vertices:[['0','0'],['2','0'],['2','2'],['0','2']]},['1','1'],1,['1','1']],
      [{type:'v'},['2','2'],2,['0','2']],
      [{type:'v'},['-2','-3'],1,['0','0']],
      [{type:'parallel_lines',gap:'2'},['-3','0'],2,['-3','-1']],
      [{type:'parabola'},['0','1/2'],1,['0','0']],
      [{type:'parabola'},['0','1'],2,null],
      [{type:'circle',center:['0','0'],radius:'2',cover:2},['0','0'],'infinity',null]
    ];
    for(const [g,u,m,p] of checks){
      const r=Q.projectApprox(g,u);
      assert.equal(r.exact.multiplicity,m);
      if(p)assert.deepEqual(r.exact.nearest[0].point,p);
    }
    const g={type:'circle',center:['0','0'],radius:'1',cover:2};
    let memory={phase:0,rawAngle:0,memory:true};
    for(const p of [['1','0'],['0','1'],['-1','0'],['0','-1'],['1','0']]) memory=Q.projectApprox(g,p,memory);
    assert(Math.abs(memory.phase-2*Math.PI)<1e-12);
    assert.equal(memory.sheet,1);
    for(const p of [['0','1'],['-1','0'],['0','-1'],['1','0']]) memory=Q.projectApprox(g,p,memory);
    assert.equal(memory.sheet,0,'two loops restore the sheet of a double cover');
    assert.equal(memory.turns,'2','winding counter is an exact integer string');
    const start=Q.projectApprox(g,['1','0']);
    const antipodal=Q.projectApprox(g,['-1','0'],start);
    assert.equal(antipodal.ambiguousStep,true);
    assert.equal(antipodal.liftStatus,'undersampled');
    const almostAntipodal=Q.projectApprox(g,['-1','1/10000000000000000000000000000000000000000'],start);
    assert.equal(almostAntipodal.ambiguousStep,false,'a nonzero rational cross product is not an antipodal step');
    const center=Q.projectApprox(g,['0','0'],memory);
    assert.deepEqual(center.vector,memory.vector,'the singular origin does not update the previous branch vector');
    assert.equal(center.turns,memory.turns);
    const noMemory=Q.projectApprox(g,['1','0'],{...memory,memory:false});
    assert.equal(noMemory.sheet,0);
    const near=Q.projectApprox({type:'parabola'},['1/1000000','1']);
    assert.equal(near.exact.multiplicity,1);
    assert(near.point[0]>0);
  });

  if(!unitsOnly){
    const dirs=process.argv.filter(x=>!x.startsWith('--')).slice(2);
    const inputs=dirs.length?dirs:[path.join(base,'data')];
    const files=inputs.flatMap(p=>fs.statSync(p).isDirectory()?fs.readdirSync(p).filter(n=>n.endsWith('.json')).map(n=>path.join(p,n)):[p]);
    for(const input of files.sort()){
      const d=JSON.parse(fs.readFileSync(input,'utf8'));
      if(d.kind==='finite') for(const layout of d.layouts){
        test('checker trajectories '+d.id+' / '+layout.id,()=>{
          const groups=new Map();
          for(const e of d.transitions){const k=JSON.stringify([e.source,e.handle]);if(!groups.has(k))groups.set(k,[]);groups.get(k).push(e.target);}
          const [key,targets]=[...groups].sort((a,b)=>new Set(b[1]).size-new Set(a[1]).size)[0];
          const [source,handle]=JSON.parse(key),c=Q.createController(d,layout.id);
          c.setState(source);
          const h=eventHarness(c,input),r=layout.renders[source][handle];
          h.emit('pointerdown',[String(r.x),String(r.y)],handle);
          for(const s of [...new Set(targets)].sort()){
            const p=layout.renders[s][handle];
            h.emit('pointermove',[String(p.x),String(p.y)],handle);
          }
          const ts=[...new Set(targets)].sort();
          if(ts.length>1){
            const a=layout.renders[ts[0]][handle],b=layout.renders[ts[1]][handle];
            const x=new Q.Fraction(a.x).add(b.x).div(2),y=new Q.Fraction(a.y).add(b.y).div(2);
            for(const ep of ['0','1/100000000000000000000000','-1/100000000000000000000000'])h.emit('pointermove',[x.add(ep).toString(),y.toString()],handle);
          }
          h.emit('pointerup',[String(r.x),String(r.y)],handle);
        });
      }
      if(d.kind==='continuous')for(const candidate of d.candidates)for(const u of (d.queries||[['0','0'],['1','1'],['-1','1']])){
        const point=Array.isArray(u)?u:u.point;
        if(!point)continue;
        const result=cp.spawnSync('python3',['-I',path.join(base,'checker.py'),'--project',input,candidate.id,...point.map(String)],{encoding:'utf8'});
        assert.equal(result.status,0,result.stderr+result.stdout);
        const exact=JSON.parse(result.stdout),draw=Q.projectApprox(candidate.geometry,point.map(String));
        assert.equal(draw.exact.multiplicity,exact.multiplicity,'continuous multiplicity '+d.id+' '+candidate.id+' '+point);
        assert.equal(draw.exact.parameter_fibre,exact.parameter_fibre,'cover degree');
        if(Array.isArray(exact.nearest)){
          for(let axis=0;axis<2;axis++){
            const exactValues=exact.nearest.map(n=>evalExact(n.point[axis],n.parameter));
            if(exactValues.every(Number.isFinite))assert(exactValues.some(v=>Math.abs(v-draw.point[axis])<1e-7),'approximate drawing follows independently certified projection');
          }
        }
        queryCount++;
      }
    }
    test('compiler embeds all inputs and needs no external resources',()=>{
      const out=path.join(tmp,'demo.html');
      const r=cp.spawnSync('python3',[path.join(base,'compile_demo.py'),file,'--output',out],{encoding:'utf8'});
      assert.equal(r.status,0,r.stderr+r.stdout);
      const html=fs.readFileSync(out,'utf8');
      assert(html.includes('pointer-adversary'));
      assert(!/<script[^>]+src=|<link[^>]+href=/i.test(html),'offline document does not load scripts or styles');
    });
    compilerRegressions();
  }
  process.stdout.write(JSON.stringify({ok:true,scope:unitsOnly?'runtime unit tests':'real runtime handler functions with synthetic PointerEvent-shaped inputs; independent Python decision oracle',events:eventCount,independent_pointer_calls:oracleCalls,continuous_query_calls:queryCount})+'\n');
} finally {fs.rmSync(tmp,{recursive:true,force:true});}

function evalExact(value,parameter){
  if(typeof value==='number')return value;
  if(typeof value==='string'){
    if(value==='t')return evalExact(parameter);
    if(value==='t^2'){const x=evalExact(parameter);return x*x;}
    if(/^[-+]?\d+(\/\d+)?$/.test(value)){const [a,b='1']=value.split('/');return Number(a)/Number(b);}
    return NaN;
  }
  if(value&&value.interval)return (evalExact(value.interval[0])+evalExact(value.interval[1]))/2;
  if(value&&Object.hasOwn(value,'radicand'))return evalExact(value.rational)+evalExact(value.coefficient)*Math.sqrt(evalExact(value.radicand));
  return NaN;
}

function compilerRegressions(){
  const vm=require('node:vm');
  test('compiler preserves own __proto__ records and literal script-like text',()=>{
    const d={version:1,kind:'finite',id:'proto-keys',world:'test',states:['a','b'],initial:'a',handles:['__proto__'],
      transitions:[{source:'a',handle:'__proto__',target:'a'},{source:'a',handle:'__proto__',target:'b'}],
      layouts:[{id:'normal',renders:JSON.parse('{"a":{"__proto__":{"x":"0","y":"0","text":"</script><script>throw Error(1)</script>"}},"b":{"__proto__":{"x":"1","y":"0"}}}')} ]};
    const file=save('proto-keys',d),out=path.join(tmp,'proto.html');
    const r=cp.spawnSync('python3',[path.join(base,'compile_demo.py'),file,'--output',out],{encoding:'utf8'});assert.equal(r.status,0,r.stderr+r.stdout);
    const html=fs.readFileSync(out,'utf8'),scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
    const context={window:{},Q69:{mount:entries=>entries}};vm.runInNewContext(scripts.at(-1)[1],context);
    const embedded=context.window.Q69_DATA[0].system;
    assert(Object.hasOwn(embedded.layouts[0].renders.a,'__proto__'),'all valid JSON record IDs remain own properties after compilation');
    assert.equal(embedded.layouts[0].renders.a.__proto__.text,d.layouts[0].renders.a.__proto__.text);
    const c=Q.createController(embedded,'normal');Q.pointerDown(c,{handle:'__proto__',point:['1','0'],pointerId:1});assert.equal(c.state,'b');
  });
  test('compiler rejects duplicate keys, noncanonical rationals, missing handles and queryless invalid geometry',()=>{
    const original=fixture(),badCoordinate=structuredClone(original);badCoordinate.layouts[0].renders.A.h.x='0.5';
    const missingHandle=structuredClone(original);delete missingHandle.layouts[0].renders.B.h;
    const cases=[JSON.stringify(original).replace('"version":1','"version":1,"version":1'),JSON.stringify(badCoordinate),JSON.stringify(missingHandle),JSON.stringify({version:1,kind:'continuous',id:'bad-circle',world:'test',candidates:[{id:'invalid',geometry:{type:'circle',center:['0','0'],radius:'0',cover:1}}]})];
    for(let i=0;i<cases.length;i++){const file=path.join(tmp,'invalid-'+i+'.json'),out=path.join(tmp,'invalid-'+i+'.html');fs.writeFileSync(file,cases[i]);const r=cp.spawnSync('python3',[path.join(base,'compile_demo.py'),file,'--output',out],{encoding:'utf8'});assert.notEqual(r.status,0,'malformed dataset '+i+' must be rejected before HTML compilation');assert(!fs.existsSync(out));}
  });
}
