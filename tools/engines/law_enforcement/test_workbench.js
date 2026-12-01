'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const enginePath = path.join(__dirname, 'workbench.js');
assert.ok(fs.existsSync(enginePath), 'Exact workbench engine must exist before its behavioral contract can pass');
const Q = require(enginePath);
let assertions = 0;
function eq(actual, expected, label) {
  assert.deepEqual(JSON.parse(JSON.stringify(actual)), JSON.parse(JSON.stringify(expected)), label); assertions++;
}
function check(condition, label) { assert.ok(condition, label); assertions++; }
function poly(bounds, inequalities = []) { return {bounds, inequalities}; }
function region(pieces) { return {id:'fixture', pieces, queries:[]}; }
function expectRepair(api, input, x, metric, value, points) {
  const got = api.repair(input, x, metric);
  eq(got.value, value, `${metric}: exact minimum`);
  eq(got.points, points, `${metric}: all distinct optimal projected vertices`);
  eq(got.selected, points[0], `${metric}: numeric lexicographic selection`);
  eq(got.unique, points.length === 1, `${metric}: uniqueness follows exact optimizer set`);
  return got;
}
function unitTests(api) {
  check(typeof api.parseExactJSON==='function','exact JSON reader must preserve integers before IEEE-754 parsing');
  const literal='quoted "9007199254740993" and backslash \\9007199254740993';
  const decoded=api.parseExactJSON('{"positive":9007199254740993,"negative":-9007199254740993,"safe":9007199254740991,"literal":'+JSON.stringify(literal)+'}');
  eq(decoded,{positive:'9007199254740993',negative:'-9007199254740993',safe:9007199254740991,literal},'unsafe numeric integer tokens become exact strings while quoted text is unchanged');
  assert.throws(()=>api.parseExactJSON('{"x":09007199254740993}'),/JSON|position|number|token|character/i,'invalid leading-zero JSON must remain invalid');assertions++;
  assert.throws(()=>api.parseExactJSON('{9007199254740993:1}'),/JSON|position|number|token|character|property/i,'unsafe numeric tokens cannot become valid object keys');assertions++;
  const numericRegion=api.parseExactJSON('{"id":"large","pieces":[{"bounds":[[9007199254740993,9007199254740993]],"inequalities":[]}],"queries":[]}');
  expectRepair(api,numericRegion,api.parseExactJSON('[9007199254740992]'),'l2sq','1',[['9007199254740993']]);
  const astronomical='1'+'0'.repeat(400),previous=(BigInt(astronomical)-1n).toString();
  const astronomicalRegion=api.parseExactJSON('{"id":"astronomical","pieces":[{"bounds":[['+astronomical+','+astronomical+']],"inequalities":[]}],"queries":[]}');
  expectRepair(api,astronomicalRegion,[previous],'l2sq','1',[[astronomical]]);
  const fraction=astronomical+'/'+(BigInt(astronomical)+1n).toString();
  expectRepair(api,region([poly([[fraction,fraction]])]),[0],'l1',fraction,[[fraction]]);
  const unicode=api.rewrite({alphabet:['😀','a'],basis:[{lhs:'😀😀',rhs:'😀'}]},'a😀😀');
  eq(unicode.path,[{rule:0,position:1}],'rewrite positions count Unicode code points');
  eq(unicode.nf,'a😀','astral alphabet symbols normalize without UTF-16 splitting');
  const square = region([poly([[-1,1],[-1,1]])]);
  expectRepair(api,square,[2,'1/3'],'l2sq','1',[['1','1/3']]);
  const triangle = region([poly([[0,2],[0,2]],[{a:[1,1],b:1,law:'sum'}])]);
  expectRepair(api,triangle,[2,2],'l2sq','9/2',[['1/2','1/2']]);
  expectRepair(api,triangle,[2,2],'l1','3',[['0','1'],['1','0']]);
  expectRepair(api,triangle,[2,2],'linf','3/2',[['1/2','1/2']]);
  const diagonal = region([poly([[0,1],[0,1]],[{a:[1,1],b:1,law:'sum-upper'},{a:[-1,-1],b:-1,law:'sum-lower'}])]);
  expectRepair(api,diagonal,[0,0],'l1','1',[['0','1'],['1','0']]);
  const vertical = region([poly([[0,0],[-2,2]])]);
  expectRepair(api,vertical,[1,0],'linf','1',[['0','-1'],['0','1']]);
  const split = region([poly([[-2,-1],[-1,1]]),poly([[1,2],[-1,1]])]);
  expectRepair(api,split,[0,0],'l2sq','1',[['-1','0'],['1','0']]);
  expectRepair(api,split,['-1/10',0],'l2sq','81/100',[['-1','0']]);
  expectRepair(api,split,['1/10',0],'l2sq','81/100',[['1','0']]);
  const duplicated = region([square.pieces[0],square.pieces[0]]);
  expectRepair(api,duplicated,[2,0],'l2sq','1',[['1','0']]);
  const singleton = region([poly([[1,1],[2,2],[-1,-1]])]);
  for (const [m,v] of [['l2sq','6'],['l1','4'],['linf','2']]) expectRepair(api,singleton,[0,0,0],m,v,[['1','2','-1']]);
  expectRepair(api,region([poly([['9007199254740993','9007199254740993']])]),['9007199254740992'],'l2sq','1',[['9007199254740993']]);
  eq(api.guard(square,[2,0]),{legal:false,violations:[[0]]},'guard uses exact bound row indices');
  eq(api.guard(split,['3/2',0]),{legal:true,violations:[[0],[]]},'guard accepts membership in any union branch');
  eq(api.polytopeVertices(triangle.pieces[0]),[['0','0'],['0','1'],['1','0']],'plot vertices respect arbitrary inequalities');
  const initialRejected=api.createState(square,{x:[2,0],mode:'guard',metric:'l2sq'});
  eq(initialRejected.accepted,false,'initial guard state labels an illegal raw point as rejected');
  eq(initialRejected.committed,['1','0'],'initial guard state starts from an exact legal point');
  let state = api.createState(square,{x:[0,0],mode:'guard',metric:'l2sq'});
  state = api.edit(state,square,[2,0]);
  eq(state.committed,['0','0'],'rejected guard edit preserves committed point');
  eq(state.raw,['2','0'],'rejected guard edit still records the attempted point');
  eq(state.accepted,false,'guard rejected state is observable');
  state = api.edit(state,square,['1/2','-1/2']);
  eq(state.committed,['1/2','-1/2'],'legal guard edit commits exactly');
  state = api.updateState(state,square,{mode:'repair',raw:[2,0]});
  eq(state.committed,['1','0'],'repair mode commits an exact nearest point');
  eq(state.accepted,true,'repair is an accepted transition');
  state = api.createState(split,{x:[0,0],mode:'repair',metric:'l2sq'});
  eq(state.result.unique,false,'UI state preserves medial-axis ambiguity');
  eq(state.committed,['-1','0'],'UI uses stated deterministic tie choice');
  const system = {alphabet:['a','b'],basis:[{lhs:'aa',rhs:'a'},{lhs:'bb',rhs:'b'},{lhs:'ba',rhs:'ab'}],selected:[0,1,2]};
  const reduction = api.rewrite(system,'baba');
  eq(reduction.nf,'ab','rewrite normal form');
  eq(reduction.path,[{rule:2,position:0},{rule:1,position:1},{rule:2,position:1},{rule:0,position:0}],'leftmost original-rule ordering');
  eq(reduction.states,['baba','abba','aba','aab','ab'],'step display replays actual reductions');
  let rs = api.createRewriteState(system,'baba');
  rs = api.stepRewriteState(rs,1); eq(rs.current,'abba','next reduction changes displayed word');
  rs = api.stepRewriteState(rs,20); eq(rs.current,'ab','jump to normal form clamps cursor');
  rs = api.stepRewriteState(rs,-20); eq(rs.current,'baba','rewind restores source word');
  assert.throws(()=>api.rewrite({alphabet:['a'],basis:[{lhs:'a',rhs:'aa'}]},'a'),/shortlex|termination/i,'nondecreasing rewrite cannot be executed as a terminating normalization'); assertions++;
  const pareto={id:'p',designs:[{id:'A',coverage:['u'],cost:[4,0,0,2]},{id:'L',coverage:['u'],cost:[2,1,0,1]},{id:'E',coverage:['u'],cost:[2,0,1,1]},{id:'D',coverage:['u'],cost:[4,1,2,0]}]};
  eq(api.pareto(pareto),{id:'p',frontier:['A','E','L'],dominance:[{better:'A',worse:'D'},{better:'E',worse:'D'},{better:'L',worse:'D'}]},'all four directions determine frontier');
  eq(api.pareto({id:'c',designs:[{id:'a',coverage:['u','v'],cost:[1,0,0,1]},{id:'b',coverage:['u'],cost:[1,0,0,1]}]}).frontier,['a'],'strict law coverage is a dominance advantage');
  const discrete={id:'d',states:[{id:'a',coordinates:[0]},{id:'b',coordinates:[1]},{id:'c',coordinates:[2]},{id:'z',coordinates:[3]}],edges:[['a','b'],['b','c']],legal:['a','c'],metric:'graph'};
  eq(api.discreteRepair(discrete,'b'),{id:'b',legal:false,distance:1,nearest:['a','c'],unique:false,path:['b','a']},'finite graph tie and selected shortest path');
  eq(api.discreteRepair(discrete,'z'),{id:'z',legal:false,distance:null,nearest:[],unique:false,path:null},'disconnected edit state has no reachable repair');
  eq(api.discreteRepair({...discrete,legal:[]},'b'),{id:'b',legal:false,distance:null,nearest:[],unique:false,path:null},'empty discrete legal set is unavailable');
  const ledger={id:'l',states:[{id:'n',values:[1]},{id:'l',values:[0]},{id:'e',values:[-1]}],laws:[{id:'A',a:[1],b:2},{id:'L',a:[1],b:0},{id:'E',a:[1],b:-1},{id:'U',a:[1],b:-2}],native:['n'],local:[{from:'n',to:'l'}],external:[{from:'n',to:'e'}]};
  eq(api.ledger(ledger).laws.map(x=>x.tier),['A','L','E','U'],'finite predicate evaluations classify four distinct tiers');
}
function agreement(api, source, cert) {
  eq(cert.schema,'q87.certificate/1','certificate schema');
  for (let ri=0;ri<(source.regions||[]).length;ri++) {
    const r=source.regions[ri], cr=cert.regions[ri]; eq(cr.id,r.id,'region order');
    for (let qi=0;qi<r.queries.length;qi++) {
      const q=r.queries[qi], c=cr.queries[qi], got=api.repair(r,q.x,q.metric);
      for (const key of ['legal','violations','value','points','unique','selected']) eq(got[key],c[key],`${r.id}/${q.id}/${key}`);
      eq(api.guard(r,q.x),{legal:c.legal,violations:c.violations},`${r.id}/${q.id}/guard`);
      for (let bi=0;bi<c.branches.length;bi++) {
        eq(got.branches[bi].value,c.branches[bi].value,`${r.id}/${q.id}/branch minimum`);
        if(q.metric==='l2sq') eq(got.branches[bi].point,c.branches[bi].point,`${r.id}/${q.id}/branch projection`);
        else eq(got.branches[bi].points,c.branches[bi].points,`${r.id}/${q.id}/branch optimal vertices`);
      }
      let st=api.createState(r,{x:c.selected,mode:'guard',metric:q.metric});
      const before=st.committed.slice(); st=api.edit(st,r,q.x);
      eq(st.committed,c.legal?q.x.map(api.rational):before,`${r.id}/${q.id}/guard transition`);
      st=api.updateState(st,r,{mode:'repair'}); eq(st.committed,c.selected,`${r.id}/${q.id}/repair transition`);
    }
  }
  for(let ri=0;ri<(source.rewrites||[]).length;ri++) {
    const r=source.rewrites[ri], c=cert.rewrites[ri];
    for(const candidate of c.candidates) {
      if(!candidate.terminating) continue;
      const system={...r,selected:candidate.indices};
      for(const peak of candidate.critical_pairs) {
        for(const side of ['left','right']) {
          const got=api.rewrite(system,peak[side]);
          eq(got.nf,peak[`${side}_nf`],`${r.id}/critical peak normal form`);
          eq(got.path,peak[`${side}_path`],`${r.id}/critical peak deterministic path`);
        }
      }
      for(const cl of candidate.closure||[]) {
        const got=api.rewrite(system,cl.start);
        eq(got.nf,cl.nf,`${r.id}/closure normal form`); eq(got.path,cl.path,`${r.id}/closure path`);
      }
    }
  }
  for(let i=0;i<(source.discrete||[]).length;i++) for(let j=0;j<source.discrete[i].queries.length;j++) eq(api.discreteRepair(source.discrete[i],source.discrete[i].queries[j]),cert.discrete[i].queries[j],`${source.discrete[i].id}/finite repair`);
  for(let i=0;i<(source.ledgers||[]).length;i++) eq(api.ledger(source.ledgers[i]),cert.ledgers[i],`${source.ledgers[i].id}/four-tier ledger`);
  for(let i=0;i<(source.pareto||[]).length;i++) eq(api.pareto(source.pareto[i]),cert.pareto[i],`${source.pareto[i].id}/Pareto frontier`);
}
// This adapter exercises the real mount and its registered handlers against a
// minimal DOM contract. Chromium behavior is tested separately by browser_smoke.
function mountTests(api) {
  class Element {
    constructor(tag){this.tagName=tag.toLowerCase();this.attributes={};this.children=[];this.listeners={};this._text='';this._value='';this.hidden=false;}
    setAttribute(key,value){this.attributes[key]=String(value);if(key==='value')this._value=String(value);if(key==='hidden')this.hidden=true;}
    get firstChild(){return this.children[0]||null;}
    appendChild(node){this.children.push(node);return node;}
    removeChild(node){this.children.splice(this.children.indexOf(node),1);if(!this.children.length)this._value='';return node;}
    get textContent(){return this._text+this.children.map(x=>x.textContent).join('');}
    set textContent(value){this._text=String(value);this.children=[];}
    get value(){return this._value||(this.tagName==='select'&&this.children.length?this.children[0].value:'');}
    set value(value){this._value=String(value);}
    addEventListener(type,handler){(this.listeners[type]||(this.listeners[type]=[])).push(handler);}
    emit(type,extra={}){for(const fn of this.listeners[type]||[])fn({preventDefault(){},...extra});}
    setPointerCapture(){}
    getBoundingClientRect(){return {left:0,top:0,width:600,height:432};}
  }
  function dom(){const nodes=new Map();for(const match of fs.readFileSync(path.join(__dirname,'workbench-shell.html'),'utf8').matchAll(/<([a-z][\w-]*)\b[^>]*\bid="([^"]+)"/gi))nodes.set(match[2],new Element(match[1]));nodes.get('mode-select').value='repair';return {nodes,getElementById:id=>nodes.get(id),createElement:tag=>new Element(tag),createElementNS:(_,tag)=>new Element(tag),defaultView:{requestAnimationFrame:fn=>{fn();return 1;}}};}
  const blank={schema:'q87.enforcement/1',id:'mount',regions:[],rewrites:[],discrete:[],ledgers:[],pareto:[]};
  const cert={schema:'q87.certificate/1',source_sha256:'test',regions:[],rewrites:[],discrete:[],ledgers:[],pareto:[]};
  let doc=dom();api.mount(doc,{...blank,pareto:[{id:'empty',designs:[]}]},cert);
  check(doc.nodes.get('comparison-status').textContent.includes('No declared designs'),'empty Pareto list renders an explicit empty state');
  const astronomical='1'+'0'.repeat(400),previous=(BigInt(astronomical)-1n).toString();
  for(const coordinate of ['9007199254740993',astronomical,astronomical+'/'+(BigInt(astronomical)+1n).toString(),'1/'+astronomical]){
    const r={id:'plot',pieces:[poly([[coordinate,coordinate]])],queries:[{id:'q',x:[coordinate===astronomical?previous:'0'],metric:'l2sq'}]};
    doc=dom();const mounted=api.mount(doc,{...blank,regions:[r]},cert);
    eq(mounted.getState().committed,[coordinate],'mounted geometry preserves every exact coordinate');
    const walk=n=>[n,...n.children.flatMap(walk)];
    check(walk(doc.nodes.get('geometry-svg')).every(n=>Object.values(n.attributes).every(v=>!/(?:NaN|Infinity)/.test(v))),'large-coordinate SVG has only finite attributes');
    const plotted=walk(doc.nodes.get('geometry-svg')),rawMark=plotted.find(n=>n.attributes.class==='raw-point'),committedMark=plotted.find(n=>n.attributes.class==='committed-point');
    check(rawMark&&committedMark&&Math.abs(Number(rawMark.attributes.cx)-Number(committedMark.attributes.cx))>1,'large exact translations preserve distinct plotted positions');
    doc.nodes.get('mode-select').value='guard';doc.nodes.get('mode-select').emit('change');const before=mounted.getState().committed;
    doc.nodes.get('raw-input').value='-1';doc.nodes.get('point-form').emit('submit');eq(mounted.getState().committed,before,'registered form handler preserves the point on guard rejection');
    eq(mounted.getState().accepted,false,'registered form handler reports a rejected edit');
    check(doc.nodes.get('error').hidden,'registered handlers render safely after an extreme edit');
    check(walk(doc.nodes.get('geometry-svg')).every(n=>Object.values(n.attributes).every(v=>!/(?:NaN|Infinity)/.test(v))),'out-of-range typed edits produce no nonfinite SVG attributes');
  }
  const giantCosts={id:'huge-costs',designs:[{id:'A',coverage:['law'],cost:[astronomical,0,0,'1/2']},{id:'E',coverage:['law'],cost:[1,0,astronomical,'1/4']}]};
  doc=dom();api.mount(doc,{...blank,pareto:[giantCosts]},cert);
  const walk=n=>[n,...n.children.flatMap(walk)];check(walk(doc.nodes.get('pareto-svg')).every(n=>Object.values(n.attributes).every(v=>!/(?:NaN|Infinity)/.test(v))),'large-cost Pareto SVG has only finite attributes');
  eq(doc.nodes.get('frontier-value').textContent,'A, E','large-cost Pareto comparisons remain exact');
}
unitTests(Q);
mountTests(Q);
const [sourceFile,certFile,htmlFile]=process.argv.slice(2);
if(Boolean(sourceFile)!==Boolean(certFile)) throw new Error('Usage: node test_workbench.js [SOURCE.json CERT.json [WORKBENCH.html]]');
if(sourceFile) {
  const source=Q.parseExactJSON(fs.readFileSync(sourceFile,'utf8')), cert=Q.parseExactJSON(fs.readFileSync(certFile,'utf8'));
  agreement(Q,source,cert);
  if(htmlFile) {
    const html=fs.readFileSync(htmlFile,'utf8');
    function embedded(id) { const m=html.match(new RegExp('<script\\b[^>]*\\bid="'+id+'"[^>]*>([\\s\\S]*?)<\\/script>','i')); assert.ok(m,`HTML must embed ${id}`); return m[1]; }
    eq(Q.parseExactJSON(embedded('q87-source')),source,'HTML embeds exact source');
    eq(Q.parseExactJSON(embedded('q87-certificate')),cert,'HTML embeds exact certificate');
    check(!/<(?:script|link|img|iframe)\b[^>]*(?:src|href)\s*=\s*["'](?:https?:|\/\/)/i.test(html),'offline HTML has no external resource references');
    check(!/url\(\s*["']?(?:https?:|\/\/)/i.test(html),'offline CSS has no external resources');
    const context=vm.createContext({module:{exports:{}},console});
    vm.runInContext(embedded('q87-engine'),context,{filename:'embedded-workbench.js'});
    const embeddedAPI=context.module.exports;
    unitTests(embeddedAPI); mountTests(embeddedAPI); agreement(embeddedAPI,source,cert);
    check(typeof embeddedAPI.mount==='function','compiled HTML embeds the real browser interface');
  }
}
console.log(`PASS workbench: ${assertions} exact behavioral assertions${sourceFile?' including '+path.basename(sourceFile):''}${htmlFile?' and embedded HTML execution':''}`);
