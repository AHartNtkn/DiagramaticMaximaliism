#!/usr/bin/env node
// Run with: node q178_ui_verify.cjs. No packages or network are required.
// This checks DOM-event wiring with a minimal exact-purpose DOM harness; it is not a rendered-browser test.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'Q178-explorer.html'),'utf8');
const code=html.match(/<script id="q178-code">([\s\S]*?)<\/script>/)[1];
const registry=new Map();
const decode=s=>s.replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
class El{
 constructor(tag,attrs=''){this.tag=tag;this.attrs={};this.dataset={};this.children=[];this.value='';this.checked=false;this.disabled=false;this.textContent='';this._html='';this.classList={toggle(){}};
 for(const m of attrs.matchAll(/([\w-]+)(?:="([^"]*)")?/g)){const k=m[1],v=decode(m[2]||'');this.attrs[k]=v;if(k==='id'){this.id=v;registry.set(v,this)}else if(k==='value')this.value=v;else if(k==='checked')this.checked=true;else if(k==='disabled')this.disabled=true;else if(k.startsWith('data-'))this.dataset[k.slice(5).replace(/-([a-z])/g,(_,c)=>c.toUpperCase())]=v;}}
 set innerHTML(s){this._html=s;this.children=[];for(const m of s.matchAll(/<(button|input|option)\b([^>]*)>/g)){const e=new El(m[1],m[2]);const tail=s.slice(m.index+m[0].length);e.textContent=decode(tail.slice(0,tail.indexOf('</'+m[1]+'>')).replace(/<[^>]*>/g,''));this.children.push(e)}if(this.tag==='select'){const x=this.children.find(c=>'selected'in c.attrs)||this.children[0];this.value=x?x.value:'';}}
 get innerHTML(){return this._html}
 querySelectorAll(q){return this.children.filter(c=>q[0]==='[' ? q.slice(1,-1) in c.attrs : c.tag===q)}
 setAttribute(k,v){this.attrs[k]=v}
 get selectedOptions(){return this.children.filter(c=>c.value===this.value)}
}
for(const m of html.matchAll(/<(\w+)\b([^>]*\bid="[^"]+"[^>]*)>/g))new El(m[1],m[2]);
const doc={getElementById:id=>registry.get(id)||null};
vm.runInNewContext(code,{document:doc,console});
const $=id=>doc.getElementById(id),click=id=>{assert.equal(typeof $(id).onclick,'function',id);$(id).onclick()};
const buttons=(id,attr)=>$(id).querySelectorAll('['+attr+']');
const chooseGraph=()=>buttons('graph-features','data-graph-feature')[0].onclick();
const deleteEdge=(a,b)=>{const g=JSON.parse($('graph-state').textContent),i=g.edges.findIndex(e=>e.includes(a)&&e.includes(b));assert(i>=0);buttons('graph-edges','data-edge-delete')[i].onclick();};
chooseGraph();$('graph-anchor').value='u';click('graph-set-anchor');deleteEdge('u','v');assert($('graph-selection').innerHTML.includes('{u, w, z}'));
$('graph-preset').value='k4';$('graph-preset').children=[{value:'k4',textContent:'K4'}];click('graph-load-preset');chooseGraph();deleteEdge('u','v');click('graph-preview');assert($('graph-error').textContent.includes('requires one exact'));
click('graph-load-preset');chooseGraph();click('graph-preview');click('graph-execute');assert.equal(JSON.parse($('graph-state').textContent).edges.length,0);assert($('graph-error').textContent.includes('Executed'));
$('graph-preset').value='coherence';$('graph-preset').children=[{value:'coherence',textContent:'history'}];click('graph-load-preset');chooseGraph();deleteEdge('u','v');deleteEdge('u','x');deleteEdge('v','y');assert($('graph-selection').innerHTML.includes('Ended selection'));
click('equation-tab');buttons('equation-features','data-equation-feature')[0].onclick();click('equation-replace');assert($('equation-selection').innerHTML.includes('{a, b, c}'));assert($('equation-selection').innerHTML.includes('{a, b, d, e}'));click('equation-preview');assert.equal(buttons('equation-plans','data-execute-equation').length,2);buttons('equation-plans','data-execute-equation')[0].onclick();assert($('equation-error').textContent.includes('Executed'));assert.deepEqual(JSON.parse($('equation-state').textContent).rows.map(r=>r.id),['a','b','e']);assert($('equation-selection').innerHTML.includes('Resolved: source is satisfiable'));assert(!$('equation-selection').innerHTML.includes('Ended selection'));
click('equation-reset');buttons('equation-features','data-equation-feature')[0].onclick();click('equation-replace');$('equation-outside').checked=true;$('equation-outside').onchange();click('equation-preview');assert.equal(buttons('equation-plans','data-execute-equation').length,1);buttons('equation-plans','data-execute-equation')[0].onclick();assert($('equation-error').textContent.includes('Executed'));assert.deepEqual(JSON.parse($('equation-state').textContent).rows.map(r=>r.id),['a','b','d']);assert($('equation-selection').innerHTML.includes('Resolved: source is satisfiable'));click('equation-replace');assert($('equation-selection').innerHTML.includes('Resolved: source is satisfiable'));
console.log('PASS: DOM event harness exercised graph selection/anchor/deletion/ambiguous-action denial/frozen erasure/history termination and equation replacement/both repair alternatives/outside-use filtering/execution and verified Resolved status.');
