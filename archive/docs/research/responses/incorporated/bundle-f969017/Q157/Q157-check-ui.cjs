'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert');
class Element {
  constructor(tag='div'){this.tagName=tag.toUpperCase();this.children=[];this.dataset={};this.attributes={};this.handlers={};this._value='';this.textContent='';this.hidden=false;this.disabled=false;this.classes=new Set();this.classList={toggle:(c,v)=>{if(v)this.classes.add(c);else this.classes.delete(c);}};}
  get className(){return [...this.classes].join(' ');}set className(v){this.classes=new Set(v.split(' ').filter(Boolean));}
  get value(){return this._value;}set value(v){this._value=String(v);}
  append(...nodes){for(const n of nodes)if(n.tagName==='#FRAGMENT')this.children.push(...n.children);else this.children.push(n);}
  replaceChildren(...nodes){this.children=[];this.append(...nodes);if(this.tagName==='SELECT')this._value=this.children[0]?.value||'';}
  setAttribute(k,v){this.attributes[k]=String(v);if(k.startsWith('data-'))this.dataset[k.slice(5)]=String(v);}
  addEventListener(k,f){(this.handlers[k]??=[]).push(f);}
  dispatch(k,e={}){for(const f of this.handlers[k]||[])f(e);}
  querySelector(s){return descend(this).find(n=>matches(n,s));}
  setPointerCapture(){}
  getBoundingClientRect(){return {left:0,width:700};}
}
function descend(n){return n.children.flatMap(c=>[c,...descend(c)]);}
function matches(n,s){if(s.startsWith('.'))return n.classes.has(s.slice(1));if(s.startsWith('[data-'))return s.slice(6,-1) in n.dataset;return n.tagName===s.toUpperCase();}
const html=fs.readFileSync(require('path').join(__dirname,'Q157-demo.html'),'utf8'),nodes={};
for(const m of html.matchAll(/<([a-z]+)[^>]*\bid="([^"]+)"[^>]*>/g))nodes[m[2]]=new Element(m[1]);
nodes.budget.value='1';nodes.preset.value='joined';
const document={getElementById:id=>{assert(nodes[id],'Missing DOM id '+id);return nodes[id];},createElement:t=>new Element(t),createElementNS:(ns,t)=>new Element(t),createDocumentFragment:()=>new Element('#fragment'),querySelectorAll:s=>Object.values(nodes).flatMap(n=>[n,...descend(n)]).filter(n=>matches(n,s))};
const context={document,setTimeout:f=>f(),console};context.window=context;context.globalThis=context;vm.createContext(context);
const scripts=[...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m=>m[1]);assert.equal(scripts.length,2);for(const s of scripts)vm.runInContext(s,context);
let a=context.Q157Demo.getAnalysis();assert.equal(a.profiles.length,5);assert.equal(a.capabilities.length,10);assert.equal(nodes.error.textContent,'');
// Select an unavailable promise and inspect the generated failure while keeping it in the menu.
let capIndex=a.capabilities.findIndex(c=>c.id==='B:a');nodes['cap-select'].value=capIndex;nodes['cap-select'].dispatch('change');assert.equal(nodes['cap-select'].children.length,10);assert(nodes['trial-note'].textContent.includes('Block a'));
// Exercise pointer events on the actual generated line.
context.Q157Demo.chooseProfile(4);a=context.Q157Demo.getAnalysis();capIndex=a.capabilities.findIndex(c=>c.id==='W:a');nodes['cap-select'].value=capIndex;nodes['cap-select'].dispatch('change');
const p=a.profiles[4],c=a.capabilities[capIndex],mask=c.sets[0],pos=p.order.map((x,j)=>mask&(1<<x)?j:-1).filter(x=>x>=0),first=Math.min(...pos),last=Math.max(...pos),line=nodes.line;
line.dispatch('pointerdown',{clientX:(first+.5)*700/5,pointerId:1,button:0,preventDefault(){}});line.dispatch('pointermove',{clientX:(last+.5)*700/5,pointerId:1});line.dispatch('pointerup',{pointerId:1});assert.equal(context.Q157Demo.getSelection().selected,mask);assert.equal(context.Q157Demo.getSelection().drags,1);assert(descend(nodes.feedback).some(n=>n.textContent.includes('Exact requested minimal support')));
// Change device promise; all ten generated capabilities now fit.
nodes.budget.value='2';nodes.budget.dispatch('change');a=context.Q157Demo.getAnalysis();assert.equal(a.profiles.length,1);assert.equal(a.profiles[0].capabilityIndices.length,10);
// Change law.
nodes.preset.value='changed';nodes.preset.dispatch('change');a=context.Q157Demo.getAnalysis();assert.equal(a.capabilities.length,6);assert(a.statuses.some(s=>s.id==='W:e'&&s.status==='unavailable'));
// Genuinely fresh graph JSON, then keyboard interval on a derived promise.
nodes.budget.value='1';nodes.source.value=JSON.stringify({type:'graph',vertices:['r','s','t','u'],edges:[{id:'q',u:'r',v:'s'},{id:'w',u:'s',v:'t'},{id:'x',u:'t',v:'r'},{id:'y',u:'t',v:'u'}]});nodes.generate.dispatch('click');a=context.Q157Demo.getAnalysis();assert.equal(a.model.ids[0],'q');assert(a.statuses.some(s=>s.id==='W:y'&&s.status==='unavailable'));assert.equal(nodes.error.textContent,'');
const pp=a.profiles[0],ci=pp.capabilityIndices[0],cc=a.capabilities[ci],ss=cc.sets[0],poss=pp.order.map((x,j)=>ss&(1<<x)?j:-1).filter(x=>x>=0);nodes['cap-select'].value=ci;nodes['cap-select'].dispatch('change');nodes['start-select'].value=Math.min(...poss);nodes['end-select'].value=Math.max(...poss);nodes['keyboard-add'].dispatch('click');assert.equal(context.Q157Demo.getSelection().selected,ss);assert(descend(nodes.feedback).some(n=>n.textContent.includes('Exact requested minimal')));
// Invalid input hides the old results, then a zero/independent source reports trivial statuses.
nodes.source.value='{';nodes.generate.dispatch('click');assert(nodes.results.hidden);assert(nodes.error.textContent.length);nodes.source.value=JSON.stringify({type:'vectors',p:2,vectors:[{id:'zero',coords:[0,0]},{id:'independent',coords:[1,0]}]});nodes.generate.dispatch('click');a=context.Q157Demo.getAnalysis();assert.equal(a.capabilities.length,0);assert.equal(a.profiles.length,1);assert(!nodes.results.hidden);assert(nodes['cap-select'].disabled);
console.log('Q157 UI smoke: initialization, all five alternatives, unavailable capability access, pointer drag, exact native feedback, k mutation, law mutation, fresh JSON, keyboard interval, invalid source, and trivial statuses passed.');
