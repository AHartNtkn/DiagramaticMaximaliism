'use strict';
// Standard-library-only DOM contract harness. This checks registered UI event
// handlers and mathematical state transitions; it does not claim pixel QA.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const base = __dirname;
const decode = text => String(text).replace(/&(amp|lt|gt|quot|#39);/g,
  (_, key) => ({amp:'&',lt:'<',gt:'>',quot:'"','#39':"'"})[key]);
const plain = value => JSON.parse(JSON.stringify(value));

class TextNode {
  constructor(text, parent) { this.nodeType=3;this.textContent=decode(text);this.parentElement=parent;this.children=[]; }
}
class Element {
  constructor(tag, attrs={}, document=null) {
    this.nodeType=1;this.tagName=tag.toUpperCase();this.attributes={...attrs};this.ownerDocument=document;
    this.children=[];this.parentElement=null;this.listeners=new Map();this._value=attrs.value||'';
    this.hidden=Object.hasOwn(attrs,'hidden');this.disabled=Object.hasOwn(attrs,'disabled');
    this.classList={add:(...names)=>this._classes(names,[]),remove:(...names)=>this._classes([],names),
      contains:name=>(this.attributes.class||'').split(/\s+/).includes(name)};
  }
  _classes(add,remove) { const classes=new Set((this.attributes.class||'').split(/\s+/).filter(Boolean));for(const x of add)classes.add(x);for(const x of remove)classes.delete(x);this.attributes.class=[...classes].join(' '); }
  get id(){return this.attributes.id||'';} set id(v){this.attributes.id=String(v);}
  get className(){return this.attributes.class||'';} set className(v){this.attributes.class=String(v);}
  get dataset(){return Object.fromEntries(Object.entries(this.attributes).filter(([k])=>k.startsWith('data-')).map(([k,v])=>[k.slice(5).replace(/-([a-z])/g,(_,c)=>c.toUpperCase()),v]));}
  get value(){return this._value;} set value(value){this._value=String(value);}
  get innerHTML(){return this._html||'';} set innerHTML(html){this._html=String(html);this.children=parseHTML(this._html,this.ownerDocument,this);initializeSelects(this);}
  get textContent(){return this.children.map(child=>child.textContent).join('');}
  set textContent(text){this._html='';this.children=[new TextNode(String(text),this)];}
  hasAttribute(key){return Object.hasOwn(this.attributes,key);}
  getAttribute(key){return this.hasAttribute(key)?this.attributes[key]:null;}
  setAttribute(key,value){this.attributes[key]=String(value);if(key==='value')this.value=value;}
  addEventListener(type,handler){if(!this.listeners.has(type))this.listeners.set(type,[]);this.listeners.get(type).push(handler);}
  matches(selector){
    return selector.split(',').some(part=>{
      part=part.trim();const tag=/^[\w-]+/.exec(part);if(tag&&this.tagName!==tag[0].toUpperCase())return false;
      const id=/#([\w-]+)/.exec(part);if(id&&this.id!==id[1])return false;
      for(const cls of part.matchAll(/\.([\w-]+)/g))if(!this.classList.contains(cls[1]))return false;
      for(const condition of part.matchAll(/\[([^\s=\]]+)(?:\s*=\s*["']([^"']*)["'])?\]/g)){
        if(!this.hasAttribute(condition[1]))return false;
        if(condition[2]!==undefined&&this.getAttribute(condition[1])!==condition[2])return false;
      }
      return true;
    });
  }
  closest(selector){for(let node=this;node;node=node.parentElement)if(node.nodeType===1&&node.matches(selector))return node;return null;}
  querySelectorAll(selector){return descendants(this).filter(node=>node.matches(selector));}
  querySelector(selector){return this.querySelectorAll(selector)[0]||null;}
  getBoundingClientRect(){return {left:0,top:0,width:360,height:295,right:360,bottom:295};}
}
const voidTags=new Set(['AREA','BASE','BR','COL','EMBED','HR','IMG','INPUT','LINK','META','PARAM','SOURCE','TRACK','WBR']);
function descendants(root){const result=[];for(const child of root.children){if(child.nodeType===1){result.push(child);result.push(...descendants(child));}}return result;}
function parseHTML(html,document,parent){
  const holder={children:[],parentElement:parent},stack=[holder];let end=0;
  for(const match of html.matchAll(/<\/?([A-Za-z][\w:-]*)\b([^>]*?)>/g)){
    if(match.index>end)stack[stack.length-1].children.push(new TextNode(html.slice(end,match.index),stack[stack.length-1]));
    end=match.index+match[0].length;const tag=match[1].toUpperCase();
    if(match[0][1]==='/'){
      for(let i=stack.length-1;i>0;i--)if(stack[i].tagName===tag){stack.length=i;break;}
      continue;
    }
    const attrs={};for(const attr of match[2].matchAll(/([^\s=/>]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g))attrs[attr[1]]=decode(attr[2]??attr[3]??attr[4]??'');
    const element=new Element(tag,attrs,document),top=stack[stack.length-1];element.parentElement=top===holder?parent:top;top.children.push(element);
    if(!voidTags.has(tag)&&!match[0].endsWith('/>'))stack.push(element);
  }
  if(end<html.length)stack[stack.length-1].children.push(new TextNode(html.slice(end),stack[stack.length-1]));
  return holder.children;
}
function initializeSelects(root){for(const node of [root,...descendants(root)])if(node.tagName==='SELECT'){const options=descendants(node).filter(e=>e.tagName==='OPTION'),selected=options.find(e=>e.hasAttribute('selected'))||options[0];node.value=selected?(selected.getAttribute('value')??selected.textContent):'';}}
class Document {
  constructor(html){this.listeners=new Map();this.root=new Element('document',{},this);this.root.innerHTML=html;}
  getElementById(id){return descendants(this.root).find(node=>node.id===id)||null;}
  querySelectorAll(selector){return this.root.querySelectorAll(selector);}
  querySelector(selector){return this.querySelectorAll(selector)[0]||null;}
  addEventListener(type,handler){if(!this.listeners.has(type))this.listeners.set(type,[]);this.listeners.get(type).push(handler);}
  elementFromPoint(){return this.pointTarget||null;}
  dispatch(type,target,extra={}){
    assert(target,`Missing event target for ${type}`);const event={type,target,preventDefault(){},...extra};
    for(let node=target;node;node=node.parentElement)for(const listener of node.listeners?.get(type)||[])listener(event);
    for(const listener of this.listeners.get(type)||[])listener(event);
    return event;
  }
}

const source=JSON.parse(fs.readFileSync(process.argv[2]||path.join(base,'fixtures','controls.json'),'utf8'));
// A numeric-edge-case variation of the existing LP rectangle, not a new world.
const rectangle=(source.lp_models||[]).find(item=>item.id==='rectangle_unique');
if(rectangle){
  const tiny=JSON.parse(JSON.stringify(rectangle));tiny.id='tiny_positive_ui_probe';tiny.model.c=['1/'+('1'+'0'.repeat(400)),'1'];source.lp_models.push(tiny);
  const scaled=JSON.parse(JSON.stringify(rectangle));scaled.id='tiny_scaled_row_ui_probe';scaled.model.A[0]=['1e-400',0];scaled.model.b[0]='3e-400';source.lp_models.push(scaled);
  source.lp_models.push({id:'tiny_projected_ray_ui_probe',model:{A:[['1e400',0],[-1,0],[0,1]],b:[1,1,1],c:[0,0]}});
  source.lp_models.push({id:'tiny_normal_ui_probe',model:{A:[[1,'1e-400'],[-1,0],[0,1],[0,-1]],b:[0,0,1,1],c:[0,0]}});
}
const template=fs.readFileSync(path.join(base,'workbench.template.html'),'utf8').split('<script>')[0];
const document=new Document(template),context={document,Q73_SOURCE:source,console};
vm.createContext(context);
for(const file of ['runtime.js','lp_runtime.js','ui.js'])vm.runInContext(fs.readFileSync(path.join(base,file),'utf8'),context,{filename:file});
const UI=context.Q73UI,Q=context.Q73,LP=context.Q73LP;
const element=selector=>{const node=document.querySelector(selector);assert(node,`Element absent: ${selector}`);return node;};
const byId=id=>{const node=document.getElementById(id);assert(node,`Element absent: #${id}`);return node;};
const click=selector=>document.dispatch('click',element(selector));
function selectWorld(id){const target=byId('world-select');target.value=String(UI.worlds.indexOf(id));assert.notEqual(target.value,'-1');document.dispatch('change',target);assert.equal(UI.state().worldId,id);}
function selectState(id){const target=byId('state-select');target.value=id;document.dispatch('change',target);}
function finiteEdit(pane,targetIndex){const target=element(`[data-target-pane="${pane}"]`);target.value=String(targetIndex);document.dispatch('change',target);}
function coefficient(pane,index,value){const target=element(`[data-lp-pane="${pane}"][data-lp-index="${index}"]`);target.value=value;document.dispatch('change',target);}
function choosePair(x,y){byId('lp-x').value=x.join(', ');byId('lp-y').value=y.join(', ');click('#lp-choose');}
function policy(value){const target=byId('lp-policy');target.value=value;document.dispatch('change',target);}
let passed=0,skipped=0,genericEdits=0,genericHovers=0;const failures=[];
function test(name,body){try{body();passed++;}catch(error){failures.push({name,message:error.message,stack:error.stack});}}
function specific(worldId,name,body){if(!UI.worlds.includes(worldId)){skipped++;return;}test(name,body);}

specific('permutation_s3','initial S3 matrix click and reverse endpoint edit',()=>{
  selectWorld('permutation_s3');const original=UI.state().finiteState;
  click('[data-matrix-row="0"][data-matrix-col="1"]');assert.notEqual(UI.state().finiteState,original);
  const w=source.worlds.find(w=>w.id==='permutation_s3');
  const initial=w.states.find(state=>state.id===original);
  const target=w.panes[1].targets.findIndex(view=>Q.key(view)===Q.key(initial.views[1]));
  finiteEdit(1,target);assert.equal(UI.state().finiteState,original);
});
specific('permutation_s3','hover event invokes exact anchored provenance',()=>{
  selectWorld('permutation_s3');const mark=element('[data-pane="0"][data-mark="cell:0:0"]');
  document.dispatch('pointerover',mark);
  const actual=JSON.parse(byId('provenance-json').textContent),w=source.worlds.find(w=>w.id==='permutation_s3');
  assert.deepEqual(actual,plain(Q.dependency(w,UI.state().finiteState,0,'cell:0:0','anchored')));
});
specific('history_s3','history endpoint ambiguity waits for a real picker click',()=>{
  selectWorld('history_s3');const w=source.worlds.find(w=>w.id==='history_s3');
  const empty=w.states.find(state=>state.views[0].word.length===0);selectState(empty.id);
  const target=w.panes[1].targets.findIndex(view=>Q.key(view.permutation)==='[2,1,0]');finiteEdit(1,target);
  assert.equal(UI.state().finiteState,empty.id);assert.equal(UI.state().pending.classification,'ambiguous_multi_lift');
  const chosen=UI.state().pending.fiber[1];byId('fiber-picker').value=chosen;click('#choose-fiber');
  assert.equal(UI.state().finiteState,chosen);assert.equal(UI.state().pending,null);
});
specific('lp/rectangle_optimal_edge','LP explicit pair selection, no-op identity, and selected witness preservation',()=>{
  selectWorld('lp/rectangle_optimal_edge');assert.equal(UI.state().lpWitness,null);
  choosePair(['3','1'],['1','0','0','0']);assert.deepEqual(plain(UI.state().lpWitness),{x:['3','1'],y:['1','0','0','0']});
  const before=JSON.stringify(UI.state().lpWitness);coefficient(0,0,'3');
  assert.equal(JSON.stringify(UI.state().lpWitness),before);
  assert(['getput','identity_update'].includes(UI.state().last.classification),'No-op must not claim an unproved canonical equivariant lift');
});
specific('lp/rectangle_unique','LP infeasible coefficient edit preserves accepted model and pair',()=>{
  selectWorld('lp/rectangle_unique');const before=plain(UI.state());coefficient(1,0,'-1');
  assert.deepEqual(plain(UI.state().lpModel),before.lpModel);assert.deepEqual(plain(UI.state().lpWitness),before.lpWitness);
  assert.equal(UI.state().last.lp_rejected,true);assert.equal(UI.state().last.attempt.primal.status,'infeasible');
});
specific('lp/rectangle_optimal_edge','LP ambiguous edit is uncommitted until explicit checked pair choice',()=>{
  selectWorld('lp/rectangle_optimal_edge');choosePair(['3','1'],['1','0','0','0']);
  coefficient(0,0,'4');assert.equal(UI.state().lpModel.b[0],'3');assert.equal(UI.state().lpPending.model.b[0],'4');
  assert.deepEqual(plain(UI.state().lpWitness),{x:['3','1'],y:['1','0','0','0']});
  choosePair(['4','1'],['1','0','0','0']);assert.equal(UI.state().lpModel.b[0],'4');assert.equal(UI.state().lpPending,null);
  assert.equal(LP.membership(UI.state().lpModel,UI.state().lpWitness.x,UI.state().lpWitness.y).valid,true);
});
specific('lp/rectangle_optimal_edge','invalid manually entered pair cannot commit a pending edit',()=>{
  selectWorld('lp/rectangle_optimal_edge');choosePair(['3','1'],['1','0','0','0']);coefficient(0,0,'4');
  choosePair(['99','99'],['0','0','0','0']);assert.equal(UI.state().lpModel.b[0],'3');assert.equal(UI.state().lpPending.model.b[0],'4');
  assert(byId('status').textContent.includes('not a valid optimal lift'));
});
specific('lp/rectangle_optimal_edge','successive pending coefficient edits compose the displayed preview',()=>{
  selectWorld('lp/rectangle_optimal_edge');choosePair(['3','1'],['1','0','0','0']);
  coefficient(0,0,'4');coefficient(1,2,'5');
  assert.deepEqual(plain(UI.state().lpPending.model.b),['4','0','5','0']);
  assert.deepEqual(plain(UI.state().lpModel.b),['3','0','2','0']);
});
specific('lp/tiny_positive_ui_probe','positive multiplier label uses exact arithmetic below floating underflow',()=>{
  selectWorld('lp/tiny_positive_ui_probe');assert.equal(Q.cmp(Q.rat(UI.state().lpWitness.y[0]),Q.rat(0)),1);
  const text=element('span[data-pane="1"][data-mark="positive:0"]').textContent;
  assert(text.endsWith('= true'),'Expected exact positive label, got '+text);
});
specific('lp/rectangle_optimal_edge','explicit Euclidean policy selects the exact nearest pair and exposes its KKT certificate',()=>{
  selectWorld('lp/rectangle_optimal_edge');policy('manual');choosePair(['3','1'],['1','0','0','0']);
  const before=plain(UI.state().lpWitness),target=LP.edit(UI.state().lpModel,'primal',0,'4');
  const expected=plain(LP.lift(target,before,{metric:'euclidean'}));policy('euclidean');coefficient(0,0,'4');
  assert.equal(UI.state().lpPending,null);assert.deepEqual(plain(UI.state().lpWitness),{x:['4','1'],y:['1','0','0','0']});
  assert.deepEqual(plain(UI.state().last.lift),expected);assert.equal(UI.state().last.lift.distance_squared,'1');
  policy('manual');
});
specific('lp/rectangle_optimal_edge','cancel button discards a pending preview and preserves the accepted pair',()=>{
  selectWorld('lp/rectangle_optimal_edge');policy('manual');choosePair(['3','1'],['1','0','0','0']);
  const model=plain(UI.state().lpModel),pair=plain(UI.state().lpWitness);coefficient(0,0,'4');click('#lp-cancel');
  assert.equal(UI.state().lpPending,null);assert.deepEqual(plain(UI.state().lpModel),model);assert.deepEqual(plain(UI.state().lpWitness),pair);
});
specific('plane_graph_minors','graph deletion and reverse dual deletion update the correct coupled minors',()=>{
  selectWorld('plane_graph_minors');selectState('base');const w=source.worlds.find(w=>w.id==='plane_graph_minors');
  const deletion=w.panes[0].targets.findIndex(v=>v.minor.deleted.length===1&&v.minor.deleted[0]==='a');finiteEdit(0,deletion);
  assert.equal(UI.state().finiteState,'delete_a');const selected=w.states.find(s=>s.id===UI.state().finiteState);
  assert.deepEqual(selected.views[1].minor,{contracted:['a'],deleted:[]});
  const dualDeletion=w.panes[1].targets.findIndex(v=>v.minor.deleted.length===1&&v.minor.deleted[0]==='b');finiteEdit(1,dualDeletion);
  assert.equal(UI.state().finiteState,'contract_b');
});
specific('planarity_k5_boundary','nonplanar graph target is rejected with the accepted state preserved',()=>{
  selectWorld('planarity_k5_boundary');const original=UI.state().finiteState,w=source.worlds.find(w=>w.id==='planarity_k5_boundary');
  finiteEdit(0,w.panes[0].targets.findIndex(v=>v.edges.length===10));
  assert.equal(UI.state().finiteState,original);assert.equal(UI.state().last.classification,'coupled_infeasible');
  assert.equal(UI.state().last.infeasibility.domain_diagnostic.law,'planarity_for_geometric_dual');
});
specific('lp/rectangle_unique','LP coefficient hover matches the independently checked global certificate',()=>{
  selectWorld('lp/rectangle_unique');const target=element('span[data-pane="0"][data-mark="b:0"]');
  document.dispatch('pointerover',target);
  const actual=JSON.parse(byId('provenance-json').textContent);
  const certificate=JSON.parse(fs.readFileSync(path.join(base,'certificates','controls.cert.json'),'utf8'));
  const expected=certificate.lp_models.find(item=>item.id==='rectangle_unique').dependencies[0];
  assert.deepEqual(actual,expected);
});
specific('permutation_s3','wire pointer handlers perform an image swap',()=>{
  selectWorld('permutation_s3');const wire=element('[data-pane="1"][data-wire-source="0"]');
  document.pointTarget=element('[data-pane="1"][data-wire-out="1"]');
  document.dispatch('pointerdown',wire,{clientX:58,clientY:35});document.dispatch('pointerup',wire,{clientX:302,clientY:85});
  const w=source.worlds.find(w=>w.id==='permutation_s3'),state=w.states.find(s=>s.id===UI.state().finiteState);
  assert.deepEqual(state.views[1].permutation,[1,0,2]);document.pointTarget=null;
});
specific('lp/rectangle_unique','constraint pointer handlers map SVG coordinates to an exact rational bound',()=>{
  selectWorld('lp/rectangle_unique');policy('manual');const upper=element('[data-lp-drag="0"]'),lower=element('[data-lp-drag="1"]');
  const upperX=Number(upper.getAttribute('x1')),lowerX=Number(lower.getAttribute('x1'));
  const unit=(upperX-lowerX)/3,y=(Number(upper.getAttribute('y1'))+Number(upper.getAttribute('y2')))/2;
  document.dispatch('pointerdown',upper,{clientX:upperX,clientY:y});
  document.dispatch('pointerup',upper,{clientX:upperX+unit,clientY:y});
  assert.equal(UI.state().lpModel.b[0],'4');assert.equal(LP.membership(UI.state().lpModel,UI.state().lpWitness.x,UI.state().lpWitness.y).valid,true);
});
specific('lp/rectangle_unique','dual pane renders its feasible coordinate projection with an explicit scope label',()=>{
  selectWorld('lp/rectangle_unique');const region=document.querySelector('.dual-region');
  assert(region,'The dual pane must render a feasible-region projection');
  assert(byId('panes').textContent.toLowerCase().includes('coordinate projection'),'Dual projection scope must be explicit');
});
specific('lp/tiny_scaled_row_ui_probe','positive rational row rescaling retains the constraint line and finite SVG attributes',()=>{
  selectWorld('lp/tiny_scaled_row_ui_probe');
  assert(document.querySelector('[data-lp-drag="0"]'),'Exact positive rescaling must not erase a nonzero constraint line');
  assert(!/NaN|Infinity/.test(byId('panes').innerHTML),'SVG attributes must not contain non-finite coordinates');
});
specific('lp/tiny_projected_ray_ui_probe','dual recession direction survives exact normalization after coordinate projection',()=>{
  selectWorld('lp/tiny_projected_ray_ui_probe');
  const ray=LP.analyze(UI.state().lpModel).dual.rays[0];
  assert.equal(Q.cmp(Q.rat(ray[0]),Q.rat(0)),1);
  assert.equal(LP.displayNumber(ray[0]),0,'This regression must exercise floating underflow');
  const region=element('.dual-region');
  assert.equal(region.tagName,'LINE','The exact projected half-line must not be drawn as a singleton');
  assert(Number(region.getAttribute('x1'))!==Number(region.getAttribute('x2')),'The projected ray needs nonzero horizontal extent');
  assert(!/NaN|Infinity/.test(byId('panes').innerHTML),'SVG attributes must remain finite');
});
specific('lp/tiny_normal_ui_probe','primal clipping preserves the sign of a subnormal rational coefficient',()=>{
  selectWorld('lp/tiny_normal_ui_probe');
  const projection=LP.analyze(UI.state().lpModel).primal;
  assert(projection.vertices.every(v=>Q.cmp(Q.rat(v[1]),Q.rat(0))<=0));
  const constraint=element('[data-lp-drag="0"]'),canvas=constraint.closest('svg');
  const upper=element('[data-lp-drag="2"]'),lower=element('[data-lp-drag="3"]');
  const zero=(Number(upper.getAttribute('y1'))+Number(lower.getAttribute('y1')))/2;
  const polygon=canvas.querySelector('polygon');assert(polygon,'The nonempty exact feasible triangle must be drawn');
  const ys=polygon.getAttribute('points').trim().split(/\s+/).map(p=>Number(p.split(',')[1]));
  assert(ys.every(y=>y>=zero-1e-9),'No feasible point can lie above the y=0 axis');
});
specific('lp/rectangle_optimal_edge','pending-preview incidence never reports the old accepted witness as the preview witness',()=>{
  selectWorld('lp/rectangle_optimal_edge');policy('manual');choosePair(['3','1'],['1','0','0','0']);coefficient(0,0,'4');
  document.dispatch('pointerover',element('span[data-pane="0"][data-mark="active:0"]'));
  assert.equal(JSON.parse(byId('provenance-json').textContent),null);
  const message=byId('provenance').textContent.toLowerCase();assert(message.includes('no selected')&&message.includes('preview'));
});
test('every declared finite world supports generic pane edits and hover events',()=>{
  for(const w of source.worlds||[]){
    selectWorld(w.id);const ix=new Q.Index(w);
    for(let pane=0;pane<w.panes.length;pane++){
      const before=UI.state().finiteState,current=ix.views[before][pane];
      const legal=w.panes[pane].targets.map((_,target)=>target).filter(target=>ix.legal(before,pane,target));
      const changed=legal.filter(target=>target!==current);
      const feasible=changed.find(target=>ix.update(before,pane,target).fiber.length>0);
      const target=feasible??changed[0]??legal[0];
      if(target!==undefined){
        const expected=ix.update(before,pane,target);finiteEdit(pane,target);genericEdits++;
        if(expected.classification==='ambiguous_multi_lift'){
          assert.equal(UI.state().finiteState,before);assert(UI.state().pending);
          const choice=expected.fiber[0];byId('fiber-picker').value=choice;click('#choose-fiber');
          assert.equal(UI.state().finiteState,choice);
        }else if(expected.classification==='coupled_infeasible')assert.equal(UI.state().finiteState,before);
        else assert.equal(UI.state().finiteState,expected.selected);
      }
      const mark=w.panes[pane].marks[0];
      if(mark!==undefined){
        const target=document.querySelectorAll('[data-pane][data-mark]').find(e=>Number(e.dataset.pane)===pane&&e.dataset.mark===mark);
        document.dispatch('pointerover',target);genericHovers++;
        assert.deepEqual(JSON.parse(byId('provenance-json').textContent),plain(Q.dependency(w,UI.state().finiteState,pane,mark,byId('hover-mode').value)));
      }
    }
  }
});
console.log(JSON.stringify({status:failures.length?'failed':'passed',passed,failed:failures.length,skipped,
  generic_worlds:(source.worlds||[]).length,generic_pane_edits:genericEdits,generic_hovers:genericHovers,
  harness:'Node stdlib VM with registered DOM event dispatch; no pixel rendering',failures},null,2));
process.exitCode=failures.length?1:0;
