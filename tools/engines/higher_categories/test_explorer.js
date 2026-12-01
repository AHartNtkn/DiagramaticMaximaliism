'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const cp = require('node:child_process');
const vm = require('node:vm');
const root = __dirname;
assert.ok(fs.existsSync(path.join(root, 'explorer.js')), 'the shared browser/Node explorer engine must exist');
const E = require('./explorer.js');
let checks = 0;
function test(name, action) { action(); checks += 1; }
const targets = [{move:'m0',target:'a',anchor:[0,0]},{move:'m1',target:'b',anchor:[2,0]}];
test('exact rational nearest target',()=>assert.deepEqual(E.nearest(targets,['1/3','1/7']),{move:'m0',target:'a',distance2:'58/441'}));
test('bisector tie rejects',()=>assert.equal(E.nearest(targets,[1,0]),null));
test('singleton and empty target sets',()=>{assert.equal(E.nearest([],['0','0']),null);assert.deepEqual(E.nearest(targets.slice(0,1),[3,4]),{move:'m0',target:'a',distance2:'25'});});
test('exact large integer decision',()=>{const ts=[{move:'l',target:'l',anchor:['9007199254740992',0]},{move:'r',target:'r',anchor:['9007199254740994',0]}];assert.equal(E.nearest(ts,['9007199254740993',0]),null);assert.equal(E.nearest(ts,['18014398509481987/2',0]).move,'r');});
test('invalid rational rejects',()=>assert.throws(()=>E.nearest(targets,['1/0','0'])));
test('decimal parsing is exact',()=>assert.equal(E.rationalString(E.rational('0.125')),'1/8'));

const sample={schema:'q79.certificate.v1',request:{id:'sample',title:'Sample',jobs:[{id:'sample',kind:'rewrite'}]},jobs:[{id:'sample',kind:'rewrite',states:[{id:'s0',label:'a',data:{word:['a']}},{id:'s1',label:'b',data:{word:['b']}},{id:'s2',label:'c',data:{word:['c']}}],moves:[{id:'m0',source:'s0',target:'s1',rule:'x',witness:{}},{id:'m1',source:'s1',target:'s2',rule:'y',witness:{}},{id:'m2',source:'s0',target:'s2',rule:'z',witness:{}}],faces:[{id:'f0',paths:[['m0','m1'],['m2']]}],claims:{},d2:[{source:'s0',targets:[{move:'m0',target:'s1',anchor:[80,360]},{move:'m2',target:'s2',anchor:[140,360]}],delta2:3600,radius2:900},{source:'s1',targets:[{move:'m1',target:'s2',anchor:[80,360]}],delta2:null,radius2:null}]}]};
test('movie boundaries are exact',()=>assert.deepEqual(E.pathStates(sample.jobs[0],['m0','m1']),['s0','s1','s2']));
test('noncomposable shortcut rejects',()=>assert.throws(()=>E.pathStates(sample.jobs[0],['m1','m0'])));
test('missing move rejects',()=>assert.throws(()=>E.pathStates(sample.jobs[0],['fake'])));
test('history and alternate path',()=>{const s=E.createSession([sample]);E.selectFace(s,0,0);assert.deepEqual(s.movie,['s0','s1','s2']);E.scrub(s,1);assert.equal(E.currentState(s).id,'s1');E.advance(s,'m1');assert.equal(E.currentState(s).id,'s2');E.selectFace(s,0,1);assert.deepEqual(s.movie,['s0','s2']);});
test('declared coherence is labeled as an axiom',()=>{const c=JSON.parse(JSON.stringify(sample));c.jobs[0].faces[0].basis='E3_generator';const s=E.createSession([c]);E.selectFace(s,0,0);assert.match(s.message,/Declared E3 coherence generator/);assert.match(s.message,/equality is a declared axiom/);});
test('rank-three cell is labeled as a declared E3',()=>{const c=JSON.parse(JSON.stringify(sample));c.jobs[0].geometry={rank3_cell:{basis:'E3_generator',disks:[['f0'],['f1']],boundary:['s0','s1','s2']}};const s=E.createSession([c]);assert.match(s.message,/Declared rank-3 E3 generator/);assert.match(s.message,/two 1-face disks/);});
test('tie does not mutate movie',()=>{const s=E.createSession([sample]);E.reset(s);const before=JSON.stringify(s.movie);assert.equal(E.drop(s,[110,360]),null);assert.equal(JSON.stringify(s.movie),before);});
test('pointer move agrees with graph',()=>{const s=E.createSession([sample]);E.reset(s);assert.equal(E.drop(s,[80,360]).move,'m0');assert.equal(E.currentState(s).id,'s1');});
test('ambient toggle loads matched semantics',()=>{const copies=[2,3,4].map(mode=>{const c=JSON.parse(JSON.stringify(sample));c.request.id='mode'+mode;c.request.jobs[0]={id:'sample',kind:'braid',mode,strands:['A','A'],start:[1,1],goal:[]};c.jobs[0].kind='braid';return c;});const s=E.createSession(copies);assert.equal(E.setMode(s,4),true);assert.equal(s.world,2);assert.equal(E.sourceJob(s).mode,4);assert.equal(E.setMode(s,3),true);assert.equal(s.world,1);});
test('unavailable ambient mode is explicit',()=>{const s=E.createSession([sample]);assert.equal(E.setMode(s,4),false);assert.equal(s.world,0);assert.match(s.message,/No certified 4D/);});

const certDir=process.argv[2] || path.join(root,'certificates');
let certificates=[];
if(fs.existsSync(certDir)) certificates=fs.readdirSync(certDir).filter(n=>n.endsWith('.json')).sort().map(n=>JSON.parse(fs.readFileSync(path.join(certDir,n),'utf8'))).filter(c=>c.schema==='q79.certificate.v1');
if(process.argv[2])test('explicit certificate directory is populated',()=>assert.ok(certificates.length>0));
const queries=[];
let jobs=0,moves=0,faces=0,states=0;
for(const cert of certificates) for(const job of cert.jobs){
  jobs+=1;states+=job.states.length;
  test(`${job.id} graph indices`,()=>E.indexJob(job));
  for(const move of job.moves){
    moves+=1;
    test(`${job.id} ${move.id} transition`,()=>{const s=E.createSession([cert]);E.selectJob(s,0,cert.jobs.indexOf(job));E.inspectState(s,move.source);E.advance(s,move.id);assert.equal(E.currentState(s).id,move.target);assert.deepEqual(E.currentState(s).data,job.states.find(x=>x.id===move.target).data);});
  }
  for(let f=0;f<job.faces.length;f++){
    faces+=1;
    test(`${job.id} face ${f}`,()=>{const p=job.faces[f].paths.map(p=>E.pathStates(job,p,job.faces[f].source));assert.equal(p[0][0],p[1][0]);assert.equal(p[0].at(-1),p[1].at(-1));const s=E.createSession([cert]);E.selectJob(s,0,cert.jobs.indexOf(job));E.selectFace(s,f,0);for(let k=0;k<s.movie.length;k++){E.scrub(s,k);assert.equal(E.currentState(s).id,p[0][k]);}});
  }
  for(const ctx of job.d2){
    for(const t of ctx.targets){queries.push({targets:ctx.targets,point:t.anchor});test(`${job.id} anchor ${t.move}`,()=>assert.equal(E.nearest(ctx.targets,t.anchor).move,t.move));}
    for(let k=1;k<ctx.targets.length;k++){const a=ctx.targets[k-1].anchor,b=ctx.targets[k].anchor;const point=a.map((x,j)=>E.rationalString(E.divide(E.add(E.rational(x),E.rational(b[j])),E.rational(2))));queries.push({targets:ctx.targets,point});test(`${job.id} adjacent bisector`,()=>assert.equal(E.nearest(ctx.targets,point),null));}
    for(const p of [[0,0],[113,359],['101/3','1069/3']])queries.push({targets:ctx.targets,point:p});
  }
}
if(fs.existsSync(path.join(root,'checker.py'))&&queries.length){
  const result=cp.spawnSync('python3',['-I',path.join(root,'checker.py'),'--pointer'],{input:JSON.stringify({queries}),encoding:'utf8',maxBuffer:64*1024*1024});
  test('independent Python pointer oracle exits',()=>assert.equal(result.status,0,result.stderr||result.stdout));
  const oracle=JSON.parse(result.stdout);
  test('all pointer decisions match independent checker',()=>assert.deepEqual(queries.map(q=>E.nearest(q.targets,q.point)),oracle.answers));
}

// A minimal DOM drives the very same registered listeners as the compiled page.
class Element{
  constructor(id=''){this.id=id;this.value='';this.textContent='';this.innerHTML='';this.listeners={};this.attrs={};this.disabled=false;this.dataset={};this.style={};this.clientWidth=760;this.clientHeight=470;}
  addEventListener(type,fn){(this.listeners[type]??=[]).push(fn);}
  setAttribute(k,v){this.attrs[k]=String(v);}
  getAttribute(k){return this.attrs[k]??null;}
  dispatch(type,extra={}){const e={type,target:this,currentTarget:this,clientX:80,clientY:360,pointerId:1,preventDefault(){},...extra};for(const f of this.listeners[type]||[])f(e);}
  getBoundingClientRect(){return {left:0,top:0,width:760,height:470};}
  setPointerCapture(){}
  releasePointerCapture(){}
  closest(sel){if(sel==='[data-state]'&&this.dataset.state)return this;if(sel==='[data-drag]'&&this.dataset.drag)return this;if(sel==='[data-move]'&&this.dataset.move)return this;return null;}
}
const ids=['world','job','mode2','mode3','mode4','face','route0','route1','previous','next','play','reset','scrub','state','scene','detail','status','claims','movie-label','target-list','rotation','details','mode-status','copy-state'];
const els=Object.fromEntries(ids.map(id=>[id,new Element(id)]));
const document={getElementById:id=>els[id]||(els[id]=new Element(id)),querySelectorAll:()=>[]};
test('real DOM handlers route face and scrub',()=>{const app=E.mount(document,[sample]);els.face.value='0';els.face.dispatch('change');els.scrub.value='1';els.scrub.dispatch('input');assert.equal(E.currentState(app.session).id,'s1');els.route1.dispatch('click');assert.deepEqual(app.session.movie,['s0','s2']);els.next.dispatch('click');assert.equal(E.currentState(app.session).id,'s2');app.destroy();});
test('real pointer handler commits and rejects ties',()=>{const app=E.mount(document,[sample]);els.reset.dispatch('click');const mark=new Element();mark.dataset.drag='a';els.scene.dispatch('pointerdown',{target:mark,clientX:80,clientY:80});els.scene.dispatch('pointermove',{clientX:110,clientY:360});els.scene.dispatch('pointerup',{clientX:110,clientY:360});assert.equal(E.currentState(app.session).id,'s0');els.scene.dispatch('pointerdown',{target:mark,clientX:80,clientY:80});els.scene.dispatch('pointermove',{clientX:80,clientY:360});els.scene.dispatch('pointerup',{clientX:80,clientY:360});assert.equal(E.currentState(app.session).id,'s1');app.destroy();});
let renderedFrames=0,domMoves=0;
for(const cert of certificates){
  const app=E.mount(document,[cert]);
  for(let j=0;j<cert.jobs.length;j++){
    const job=cert.jobs[j];els.job.value=String(j);els.job.dispatch('change');
    test(`${job.id} dropdown selects exact job`,()=>assert.equal(E.currentJob(app.session).id,job.id));
    for(const state of job.states){
      els.state.value=state.id;els.state.dispatch('change');renderedFrames+=1;
      test(`${job.id} ${state.id} renders linked frame`,()=>{assert.equal(E.currentState(app.session).id,state.id);assert.deepEqual(JSON.parse(els.details.textContent),state.data);assert.ok(!/NaN|undefined/.test(els.scene.innerHTML),els.scene.innerHTML);assert.ok(els.scene.innerHTML.includes('<'));});
    }
    for(const move of job.moves){
      els.state.value=move.source;els.state.dispatch('change');const button=new Element();button.dataset.move=move.id;els['target-list'].dispatch('click',{target:button});domMoves+=1;
      test(`${job.id} ${move.id} routed click`,()=>assert.equal(E.currentState(app.session).id,move.target));
    }
    for(let f=0;f<job.faces.length;f++){
      els.face.value=String(f);els.face.dispatch('change');els.route1.dispatch('click');
      test(`${job.id} ${job.faces[f].id} routed second path`,()=>assert.deepEqual(app.session.path,job.faces[f].paths[1]));
    }
  }
  app.destroy();
}

if(certificates.length){
  const htmlPath=process.argv[3]||path.join(root,'explorer.html');
  if(fs.existsSync(htmlPath)){
    const html=fs.readFileSync(htmlPath,'utf8');
    test('offline HTML has no non-SVG URLs',()=>{const urls=html.match(/https?:\/\/[^\s"'<>]+/g)||[];assert.ok(urls.every(u=>u==='www.w3.org/2000/svg'||u==='http://www.w3.org/2000/svg'),urls.join('\n'));assert.ok(!/<(?:script|link|iframe|img)\b[^>]*(?:src|href)\s*=/i.test(html));});
    test('compiled script syntax',()=>{for(const m of html.matchAll(/<script(?![^>]*type="application\/json")[^>]*>([\s\S]*?)<\/script>/g))new vm.Script(m[1]);});
    test('embedded certificates equal supplied files',()=>{const m=html.match(/<script id="certificate-data" type="application\/json">([\s\S]*?)<\/script>/);assert.ok(m);assert.deepEqual(JSON.parse(m[1]),certificates);});
  }
}
console.log(JSON.stringify({status:'ok',checks,certificates:certificates.length,jobs,states,moves,faces,pointer_queries:queries.length,dom_routing:true,rendered_frames:renderedFrames,dom_moves:domMoves}));
