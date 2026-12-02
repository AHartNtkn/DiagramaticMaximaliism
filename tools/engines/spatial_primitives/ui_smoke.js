#!/usr/bin/env node
'use strict';
// Dependency-free interaction test for the real inline interface script.
// This deliberately small DOM adapter tests handlers and rendered text, not
// browser layout, accessibility engines, CSS, or screenshot appearance.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const html=fs.readFileSync(path.join(__dirname,'explorer.html'),'utf8');
const ids=new Map(),timers=new Map(),downloads=[],blobs=new Map();let nextTimer=0;
class Element{
 constructor(tag){this.tagName=tag.toLowerCase();this.children=[];this.attributes={};this.dataset={};this.listeners={};this.value='';this.className='';this.checked=false;this.hidden=false;this._text='';this.files=[];}
 set id(x){this.attributes.id=x;ids.set(x,this);}get id(){return this.attributes.id;}
 set value(x){this._value=String(x);}get value(){return this._value;}
 set textContent(x){this._text=String(x);this.children=[];}get textContent(){return this._text+this.children.map(x=>typeof x==='string'?x:x.textContent).join('');}
 get innerText(){return this.textContent;}
 get classList(){const self=this;return {add(x){const s=new Set(self.className.split(/\s+/).filter(Boolean));s.add(x);self.className=[...s].join(' ');},remove(x){self.className=self.className.split(/\s+/).filter(v=>v!==x).join(' ');},toggle(x,on){const has=self.className.split(/\s+/).includes(x),want=on===undefined?!has:on;if(want)this.add(x);else this.remove(x);return want;},contains(x){return self.className.split(/\s+/).includes(x);}};}
 append(...children){this.children.push(...children);}
 replaceChildren(...children){this._text='';this.children=[...children];}
 setAttribute(k,v){if(k==='id')this.id=v;else if(k==='class')this.className=v;else this.attributes[k]=String(v);}
 addEventListener(type,handler){(this.listeners[type]||=[]).push(handler);}
 async dispatch(type){for(const handler of this.listeners[type]||[])await handler({target:this,key:type==='keydown'?'Enter':undefined});flush();}
 click(){if(this.tagName==='a')downloads.push({name:this.download,body:blobs.get(this.href).parts.join('')});return this.dispatch('click');}
 focus(){document.activeElement=this;}select(){}
 querySelectorAll(selector){const out=[];function match(x){if(selector==='input'||selector==='button'||selector==='tr')return x.tagName===selector;if(selector==='td.pick')return x.tagName==='td'&&x.classList.contains('pick');const attr=selector.match(/^\[data-tuple="([^"]+)"\]$/);if(attr)return x.dataset.tuple===attr[1];throw Error('DOM adapter needs selector '+selector);}function visit(el){for(const child of el.children)if(child instanceof Element){if(match(child))out.push(child);visit(child);}}visit(this);return out;}
 querySelector(selector){return this.querySelectorAll(selector)[0]||null;}
}
const document={getElementById:id=>ids.get(id),createElement:tag=>new Element(tag),createElementNS:(_,tag)=>new Element(tag),activeElement:null};
for(const match of html.matchAll(/<([a-z][a-z0-9-]*)\b([^>]*\bid="([^"]+)"[^>]*)>/g)){
 const e=new Element(match[1]);e.id=match[3];const value=match[2].match(/\bvalue="([^"]*)"/);if(value)e.value=value[1];
}
const scripts=[...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/g)];
for(const [,attrs,body]of scripts){const id=attrs.match(/\bid="([^"]+)"/);if(id)ids.get(id[1]).textContent=body;}
function flush(){while(timers.size){const jobs=[...timers.entries()];timers.clear();for(const [,job]of jobs)job();}}
const context=vm.createContext({document,setTimeout:f=>{const id=++nextTimer;timers.set(id,f);return id;},clearTimeout:id=>timers.delete(id),Blob:class{constructor(parts){this.parts=parts;}},URL:{createObjectURL:blob=>{const key='blob:'+blobs.size;blobs.set(key,blob);return key;},revokeObjectURL:key=>blobs.delete(key)}});
for(const [,attrs,source]of scripts)if(!attrs.includes('application/json'))vm.runInContext(source,context,{filename:'explorer.html'+attrs,timeout:15000});
const get=id=>ids.get(id),check=(condition,message)=>{if(!condition)throw Error(message);};
async function choose(index){get('example').value=String(index);await get('example').dispatch('change');}
async function fill(id,value){get(id).value=value;await get(id).dispatch('input');}
async function clickText(id,text,last=false){const buttons=get(id).querySelectorAll('button').filter(x=>x.textContent===text);const button=last?buttons.at(-1):buttons[0];check(!!button,'Missing button '+text);await button.click();}
(async()=>{
 const expected=[true,false,false,true,true,true,true,false,false,true,true,false,false,true,true,true,false,false];
 for(let index=0;index<expected.length;index++){await choose(index);check(get('intrinsic-badge').textContent===(expected[index]?'Exact realization':'Candidate rejected'),'example '+index+': '+get('status').textContent);check(get('space').children.length>0,'example '+index+' did not produce SVG');}
 await choose(0);await fill('point-1','0');check(get('status').textContent.includes('equal affine'),'coordinate collision was not shown');await get('reset').click();check(get('intrinsic-badge').textContent==='Exact realization','reset did not restore the example');
 await choose(4);get('commuting').checked=true;await get('commuting').dispatch('change');check(get('status').textContent.includes('do not commute'),'commuting constraint was not checked');
 await choose(8);await fill('point-2','3');check(get('witness').textContent.includes('squared distance 9.'),'point-reflection escape did not recompute after a coordinate edit');
 await choose(1);await fill('point-1','1/2');check(get('witness').textContent.includes('squared distance 1/4.'),'midpoint escape did not recompute after a coordinate edit');
 await choose(11);await clickText('laws','Highlight',true);check(get('witness').textContent.includes('M3 sublattice'),'M3 sublattice button failed');
 await choose(12);await clickText('laws','Highlight',true);check(get('witness').textContent.includes('N5 sublattice'),'N5 sublattice button failed');
 await choose(10);const circles=get('space').children.filter(x=>x.tagName==='g').map(g=>g.children.find(x=>x.tagName==='circle')).filter(Boolean);check(new Set(circles.map(c=>c.attributes.cx+','+c.attributes.cy)).size===8,'B3 drawing collapses distinct labels');
 await choose(15);check(get('witness').textContent.includes('2 = 0.'),'Fano characteristic-two value was not shown');await fill('field','Q');check(get('witness').textContent.includes('2 = 2.'),'Fano characteristic-zero contradiction was not shown');
 await choose(13);await fill('point-0','0, 0, 0');check(get('intrinsic-badge').textContent==='Invalid input','zero projective point was accepted');
 await choose(8);await fill('point-2','1/0');check(get('witness').hidden,'invalid coordinate input left an obsolete numerical witness visible');
 await choose(17);const repaired=JSON.parse(get('instance').value);repaired.collinear.push([6,7,8]);get('instance').value=JSON.stringify(repaired);await get('apply-instance').click();check(!get('laws').textContent.includes('Pappus forced ninth incidence'),'repairing the Pappus incidence retained a stale obstruction button');
 await choose(0);await get('download').click();check(downloads.length===1,'export did not create a file');const exported=JSON.parse(downloads[0].body);check(context.Q92Exact.inspect(exported).ok,'exported realization was invalid');check(exported.target.coefficients===null,'export did not declare the editable scalar grammar');
 await choose(2);get('only-failures').checked=true;await get('only-failures').dispatch('change');check(get('audit-table').textContent.includes('≠'),'mismatch filter removed every mismatch');await get('first-failure').click();check(get('selection').textContent.includes('Selected:'),'audit tuple selection failed');
 process.stdout.write('PASS: 18 UI demonstrations, coordinate and field edits, live escape witnesses, reset, commuting constraint, M3/N5 highlights, invalid-input feedback, packet export, mismatch filtering and tuple selection. DOM-level test only; browser layout was not exercised.\n');
})().catch(error=>{process.stderr.write('FAIL: '+error.message+'\n');process.exit(1);});
