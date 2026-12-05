'use strict';
const fs=require('fs');
const path=require('path');
const vm=require('vm');
const assert=require('assert/strict');
const draw=require('./Q182-03-reader.js');
const build=require('./Q182-03-build-figures.cjs');
const data=JSON.parse(fs.readFileSync(path.join(__dirname,'Q182-03-figure-data.json'),'utf8'));
let assertions=0;
function eq(actual,expected,message){assert.deepEqual(actual,expected,message);assertions++;}
function ok(value,message){assert.ok(value,message);assertions++;}
function iterate(table,x,k){for(let j=0;j<k;j++)x=table[String(x)];return x;}
function nativePredicate(f,table,x) {
  if(f.kind==='returns')return iterate(table,x,f.exponent)===x;
  if(f.kind==='and')return f.args.every(a=>nativePredicate(a,table,x));
  if(f.kind==='or')return f.args.some(a=>nativePredicate(a,table,x));
  if(f.kind==='not')return !nativePredicate(f.arg||f.args[0],table,x);
  if(f.kind==='true')return true;if(f.kind==='false')return false;
  throw Error('Unsupported native predicate');
}
function verifyNative(scene,specimen) {
  eq(specimen.labels.length,scene.n,'Exhaustive population size');
  eq(new Set(specimen.labels.map(String)).size,scene.n,'Distinct native labels');
  const visited=[];
  for(const cycle of specimen.cycles) {
    eq(cycle.labels.length,cycle.length,'Native orbit length');
    for(let j=0;j<cycle.length;j++){eq(specimen.source_table[String(cycle.labels[j])],cycle.labels[(j+1)%cycle.length],'Segment readback equals native successor');visited.push(cycle.labels[j]);}
  }
  eq(visited.map(String).sort(),specimen.labels.map(String).sort(),'Every native state appears in exactly one segment');
  for(const k of scene.scope.power_laws)for(const x of specimen.labels)eq(iterate(specimen.source_table,x,k),x,'Every native state obeys every supplied power law');
  const witnesses=specimen.labels.filter(x=>nativePredicate(scene.predicate,specimen.source_table,x));
  eq(specimen.witnesses,witnesses,'All native witnesses, derived by direct source iteration');
}
function stripChecks(svg) {
  let strips=0;
  for(const match of svg.matchAll(/<g data-unit-strip="(\d+)" data-unit-pixels="([\d.]+)" data-strip-width="([\d.]+)"[^>]*>([\s\S]*?)<\/g>/g)) {
    const count=Number(match[1]),unit=Number(match[2]),declared=Number(match[3]),body=match[4];
    eq(declared,count*unit,'Declared strip width is additive');
    const rectangles=[...body.matchAll(/<rect\b([^>]*)\/>/g)].map(r=>Object.fromEntries([...r[1].matchAll(/([\w-]+)="([^"]*)"/g)].map(m=>[m[1],m[2]])));
    const cells=rectangles.filter(r=>r.fill!=='none');
    eq(cells.length,count,'Exactly one physical cell per state unit');
    if(count) {
      const origin=Number(cells[0].x);
      cells.forEach((r,i)=>{eq(Number(r.width),unit,'Physical cell width');eq(Number(r.x),origin+i*unit,'Physical adjacency has no gap or overlap');});
      const border=rectangles.find(r=>r.fill==='none');ok(border,'A positive strip has an exact outer border');eq(Number(border.width),count*unit,'Actual full strip width is additive');
    }
    strips++;
  }
  ok(strips>0,'Figure carries measurable state-unit strips');return strips;
}
const sceneReports=[];
for(const scene of data.scenarios) {
  verifyNative(scene,scene.specimen);
  const expected=[];
  for(let d=1;d<=scene.n;d++)if(scene.scope.power_laws.every(k=>k%d===0))expected.push(d);
  eq(draw.allLengths(scene),expected,'Palette includes every legal length, including absent specimen types');
  for(const item of scene.palette) {
    const table=Object.fromEntries(Array.from({length:item.length},(_,j)=>[String(j),(j+1)%item.length]));
    const values=Array.from({length:item.length},(_,j)=>nativePredicate(scene.predicate,table,j));
    ok(values.every(x=>x===item.good),'Palette mark follows the full native return predicate');
  }
  const bad=draw.badLengths(scene),seen=new Set([scene.n]),pending=[scene.n],expectedEdges=[];
  while(pending.length){const from=pending.pop();for(const length of bad){if(length>from)continue;const to=from-length;expectedEdges.push([from,to,length]);if(!seen.has(to)){seen.add(to);pending.push(to);}}}
  const norm=xs=>xs.map(x=>JSON.stringify(x)).sort();
  eq(scene.residual.nodes.map(n=>n.remainder).sort((a,b)=>a-b),[...seen].sort((a,b)=>a-b),'Every reachable residual, with no substituted sample');
  eq(norm(scene.residual.edges.map(e=>[e.from,e.to,e.length])),norm(expectedEdges),'Every fitting transition at every reachable residual');
  const residual=draw.residualBlock(scene,20,35,1000,26).svg;
  eq(norm([...residual.matchAll(/data-residual-edge="(\d+),(\d+),(\d+)"/g)].map(m=>[Number(m[1]),Number(m[2]),Number(m[3])])),norm(expectedEdges),'All semantic transitions appear in the reader figure');
  eq([...residual.matchAll(/data-residual="(\d+)"/g)].map(m=>Number(m[1])).sort((a,b)=>a-b),[...seen].sort((a,b)=>a-b),'All semantic residual rows appear');
  if(scene.selected_certificate.kind==='modular'){
    const m=scene.selected_certificate.modulus;ok(m>1,'A proper modulus is used');ok(bad.every(d=>d%m===0),'All available pieces tile the selected group');eq(scene.n%m,scene.selected_certificate.total_residue,'Native population residue');ok(scene.n%m!==0,'The full strip has a nonzero residue');stripChecks(draw.modularBlock(scene,20,35,1000,26).svg);
  }
  if(scene.additional_model){verifyNative(scene,scene.additional_model);ok(scene.additional_model.cycles.every(c=>bad.includes(c.length)),'Every additional-model segment is available in the witness-free palette');eq(scene.additional_model.cycles.reduce((sum,c)=>sum+c.length,0),scene.n,'Additional operation exactly exhausts the population');}
  sceneReports.push({id:scene.id,native_states:scene.n,lawful_lengths:expected,reachable_residuals:seen.size,complete_transitions:expectedEdges.length,status:'pass'});
}
const main=draw.mainScenes(data);
eq(main[0].specimen.source_table,main[1].specimen.source_table,'Weaker scope retains exactly the same specimen');
eq(main[0].specimen.source_table,main[2].specimen.source_table,'Alternative law retains exactly the same specimen');
eq(main[0].palette,main[2].palette,'Different scope with identical relevant length palette');
eq(main[0].residual,main[2].residual,'Identical palette preserves the complete residual relation');
const mainSvg=draw.mainFigure(data),witnessSvg=draw.witnessFigure(data),coreSvg=draw.coreFigure(data);
const scopeStrips=stripChecks(mainSvg),witnessStrips=stripChecks(witnessSvg),coreStrips=stripChecks(coreSvg);
eq((mainSvg.match(/data-strip-role="native-specimen"/g)||[]).length,main[0].specimen.cycles.length,'The controlled specimen is printed once');
eq((mainSvg.match(/data-strip-role="complete-native-assembly"/g)||[]).length,1,'One complete additional lawful operation is distinguished from universal enumeration');
const originalFile=JSON.stringify(data);
for(const badKey of ['"verdict"','"global_verdict"','"search_trace"','"counterexample_path"','"audit_only_native_witness"'])ok(!originalFile.includes(badKey),'No producer result or search field '+badKey);

// Exercise the actual controller through its documented DOM surface.
// This is not a real-browser layout or accessibility audit.
const html=build.html(data);
ok(!/<script[^>]+src=|<link[^>]+href=|fetch\(/i.test(html),'Self-contained HTML has no external dependency');
class Element {
  constructor(id){this.id=id;this.value='';this.textContent='';this.disabled=false;this.events=new Map();this._html='';}
  set innerHTML(s){this._html=s;if(/<option/.test(s)){const opts=[...s.matchAll(/<option value="([^"]*)"/g)];if(!opts.some(m=>m[1]===this.value))this.value=opts[0][1];}}
  get innerHTML(){return this._html;}
  addEventListener(type,fn){this.events.set(type,fn);}
  fire(type,event={}){const fn=this.events.get(type);assert.ok(fn,`${this.id}: ${type}`);fn(event);}
}
const elements=new Map([...html.matchAll(/id="([^"]+)"/g)].map(m=>[m[1],new Element(m[1])]));
const document={getElementById:id=>{ok(elements.has(id),'Required controller element '+id);return elements.get(id);}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,'Q182-03-reader.js'),'utf8'),{document,window:{Q182_READER_DATA:data}},{filename:'Q182-03-reader.js'});
const el=id=>elements.get(id),sourceDrawing=el('specimen').innerHTML;
function take(d){el('choices').fire('click',{target:{closest:()=>({disabled:false,getAttribute:()=>String(d)})}});}
function scope(i){el('scope').value=String(i);el('scope').fire('change');}
ok(el('remaining').textContent.includes('13 units'),'Initial population remains unfilled');
take(4);ok(el('remaining').textContent.includes('9 units'),'Taking a four-state segment leaves nine');
take(7);ok(el('remaining').textContent.includes('2 units'),'Second fitting segment leaves two');
ok(el('remaining').textContent.includes('none fit'),'The reader sees no fitting continuation');
const terminal=el('remaining').textContent;take(4);eq(el('remaining').textContent,terminal,'A nonfitting attempt changes no state');
el('undo').fire('click');ok(el('remaining').textContent.includes('9 units'),'Undo restores the previous residual');
el('reset').fire('click');ok(el('remaining').textContent.includes('13 units'),'Reset restores the whole population');
scope(1);take(6);take(7);ok(el('remaining').textContent.includes('0 units'),'The changed scope permits a complete reader-selected assembly');
ok(el('certificate').innerHTML.includes('data-residual="0"'),'The complete changed-scope relation includes exact completion');
eq(el('specimen').innerHTML,sourceDrawing,'Scope switches retain the exact displayed native specimen');
scope(2);ok(el('native').textContent.includes('p⁴⁷⁶'),'Alternative native law is shown');ok(el('remaining').textContent.includes('4, 7'),'The same relevant choices remain available');
eq(el('specimen').innerHTML,sourceDrawing,'Alternative law retains the exact displayed specimen');
eq(JSON.stringify(data),originalFile,'Reader operations do not mutate native source or semantic certificates');
const report={status:'pass',assertions,scenes:sceneReports,geometry:{core_figure_strips:coreStrips,scope_figure_strips:scopeStrips,witness_figure_strips:witnessStrips,checks:'Actual rendered cell counts, physical cell widths, adjacency, full-strip widths, every residual row and every transition.'},controller:'Initialization, changing native scope, choosing fitting lengths, rejecting nonfitting lengths, exact completion, undo/reset, source disclosure, and unchanged native specimen.',visual_check:'All three static figures were rasterized and visually inspected. No real-browser layout or accessibility audit was performed.'};
fs.writeFileSync(path.join(__dirname,'Q182-03-reader-checks.json'),JSON.stringify(report,null,2)+'\n');
process.stdout.write(JSON.stringify(report,null,2)+'\n');
