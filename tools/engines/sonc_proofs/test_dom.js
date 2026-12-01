'use strict';
// Dependency-free DOM harness. It executes the real inline UI script,
// dispatches its bound events, and serializes its actual generated SVG nodes.
// This is not a browser-layout test and does not measure CSS or hit-testing.
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),path=require('path');
// Run: node test_dom.js [optional scratch SVG output directory]
const html=fs.readFileSync(path.join(__dirname,'explorer.html'),'utf8');
const svgDir=process.argv[2]?path.resolve(process.argv[2]):null;
if(svgDir)fs.mkdirSync(svgDir,{recursive:true});
let eventCount=0;
const decode=s=>s.replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
const escape=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
class Element {
 constructor(tag,attrs={}){this.tagName=tag.toLowerCase();this.attrs={...attrs};this.children=[];this.parent=null;this._value=attrs.value;this.disabled=Object.hasOwn(attrs,'disabled');this.classList={toggle:(name,yes)=>{const s=new Set(this.className.split(/\s+/).filter(Boolean));yes?s.add(name):s.delete(name);this.className=[...s].join(' ');}};}
 setAttribute(k,v){this.attrs[k]=String(v);}
 append(...nodes){for(const node of nodes){this.children.push(node);if(node instanceof Element)node.parent=this;}}
 replaceChildren(...nodes){this.children=[];this.append(...nodes);}
 get id(){return this.attrs.id;}
 get className(){return this.attrs.class||'';}
 set className(v){this.attrs.class=v;}
 get dataset(){return Object.fromEntries(Object.entries(this.attrs).filter(([k])=>k.startsWith('data-')).map(([k,v])=>[k.slice(5),v]));}
 get value(){if(this._value!==undefined)return this._value;if(this.tagName==='select')return this.querySelector('option')?.value||'';if(this.tagName==='textarea')return this.textContent;return this.attrs.value||'';}
 set value(v){this._value=String(v);}
 get textContent(){return this.children.map(c=>c instanceof Element?c.textContent:c).join('');}
 set textContent(v){this.children=[String(v)];}
 get innerHTML(){return this.children.map(c=>c instanceof Element?c.outerHTML:escape(c)).join('');}
 set innerHTML(v){this.children=[];parse(v,this);}
 get outerHTML(){return '<'+this.tagName+Object.entries(this.attrs).map(([k,v])=>' '+k+'="'+escape(v)+'"').join('')+'>'+this.innerHTML+'</'+this.tagName+'>';}
 matches(sel){if(sel.startsWith('#'))return this.id===sel.slice(1);const attr=sel.match(/^\[([^=\]]+)(?:="([^"]*)")?\]$/);if(attr)return Object.hasOwn(this.attrs,attr[1])&&(attr[2]===undefined||this.attrs[attr[1]]===attr[2]);return this.tagName===sel;}
 querySelectorAll(sel){const out=[];for(const c of this.children)if(c instanceof Element){if(c.matches(sel))out.push(c);out.push(...c.querySelectorAll(sel));}return out;}
 querySelector(sel){return this.querySelectorAll(sel)[0]||null;}
 dispatchEvent(e){eventCount++;e.target=this;return this['on'+e.type]?.(e);}
 click(){return this.dispatchEvent({type:'click'});}
 getBoundingClientRect(){const [, ,width,height]=(this.attrs.viewBox||'0 0 620 410').split(' ').map(Number);return {left:0,top:0,width,height};}
}
function parse(markup,root){const stack=[root];for(const token of markup.match(/<!--[\s\S]*?-->|<[^>]+>|[^<]+/g)||[]){if(token.startsWith('<!--')||token.startsWith('<!'))continue;if(token.startsWith('</')){if(stack.length>1)stack.pop();continue;}if(token.startsWith('<')){const m=token.match(/^<([\w-]+)([\s\S]*?)\/?\s*>$/);if(!m)throw Error('Invalid harness tag '+token);const attrs={};for(const a of m[2].matchAll(/([\w:-]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g))attrs[a[1]]=decode(a[2]??a[3]??a[4]??'');const el=new Element(m[1],attrs);stack.at(-1).append(el);if(!['input','meta','link','br','hr','img'].includes(el.tagName)&&!token.endsWith('/>'))stack.push(el);}else stack.at(-1).append(decode(token));}}
const root=new Element('document');parse(html.replace(/<script[^>]*>[\s\S]*?<\/script>/g,'').replace(/<style>[\s\S]*?<\/style>/g,''),root);
const document={getElementById:id=>root.querySelector('#'+id),createElement:tag=>new Element(tag),createElementNS:(_ns,tag)=>new Element(tag),querySelectorAll:s=>root.querySelectorAll(s)};
const context={document,window:{},console,Blob,URL,setTimeout:f=>f()};vm.createContext(context);
for(const m of html.matchAll(/<script(?: id="core")?>([\s\S]*?)<\/script>/g))vm.runInContext(m[1],context,{filename:'actual-explorer-inline.js',timeout:10000});
const $=id=>document.getElementById(id);
function snapshot(name){if(!svgDir)return;for(const id of ['exponent-plot','locus-plot']){$(id).setAttribute('xmlns','http://www.w3.org/2000/svg');fs.writeFileSync(path.join(svgDir,name+'-'+id+'.svg'),$(id).outerHTML);}fs.writeFileSync(path.join(svgDir,name+'-labels.json'),JSON.stringify({status:$('status').textContent,polynomial:$('polynomial').textContent,cards:$('circuit-cards').textContent,budgets:[$('budget-b').textContent,$('budget-c').textContent],locus:$('locus-caption').textContent,table:$('coefficient-table').textContent},null,2));}
assert.equal($('status').textContent,'proved_sonc');assert.match($('circuit-cards').textContent,/27 = 27/);snapshot('motzkin');
$('tail').value='31';$('tail').dispatchEvent({type:'input'});assert.equal($('status').textContent,'counterexample');assert.equal($('probe-result').textContent,'f(1, 1) = -1/10');snapshot('negative');
root.querySelector('[data-tail="20"]').click();assert.equal($('status').textContent,'proved_sonc');assert.match($('locus-caption').textContent,/Empty real zero locus/);
$('example').value='split';$('example').dispatchEvent({type:'change'});assert.equal($('status').textContent,'proved_sonc');assert.equal($('circuit-cards').children.length,2);assert.match($('geometry-note').textContent,/Triangles ABC and BCD/);snapshot('split');
$('split-b').value='5';$('split-b').dispatchEvent({type:'input'});assert.match($('status').textContent,/allocation rejected/);assert.equal($('budget-b').textContent,'B: 1/2 + 3/2 = 2');assert.match($('reconstruction').textContent,/every row matches/);
$('split-c').value='15';$('split-c').dispatchEvent({type:'input'});assert.equal($('budget-c').textContent,'C: 3/2 + 1/2 = 2');assert.equal(($('circuit-cards').textContent.match(/rejected/g)||[]).length,2);
$('reset').click();assert.equal($('status').textContent,'proved_sonc');
$('example').value='choi';$('example').dispatchEvent({type:'change'});assert.equal($('status').textContent,'proved_sonc');assert.match($('circuit-cards').textContent,/256 = 256/);snapshot('choi');
$('probe-x').value='-1';$('probe-y').value='1';$('probe').click();assert.equal($('probe-result').textContent,'f(-1, 1, 1) = 8');
const unrelatedCircuits=[0,6].map(shift=>({outer:[[0,0],[4,2],[2,4]].map(([x,y])=>({exp:[x+shift,y],coeff:'1',weight:'1/3'})),inner:{exp:[2+shift,2],coeff:'-3'}}));
const unrelatedDocument={schema:'q70.v1',problem:{nvars:2,domain:'R',terms:unrelatedCircuits.flatMap(c=>c.outer.map(v=>[v.exp,v.coeff]).concat([[c.inner.exp,c.inner.coeff]]))},status:'proved_sonc',certificate:{circuits:unrelatedCircuits,remainder:[]}};
$('import-json').value=JSON.stringify(unrelatedDocument);$('import-button').click();assert.equal($('import-error').textContent,'');assert.equal($('status').textContent,'proved_sonc');assert.equal($('circuit-cards').children.length,2);assert.doesNotMatch($('geometry-note').textContent,/Triangles ABC and BCD|meet along the edge/);assert.match($('geometry-note').textContent,/exact barycentric coordinates/);
$('import-json').value=JSON.stringify({nvars:2,domain:'R',terms:[[[0,0],'1'],[[4,2],'1'],[[2,4],'1'],[[2,2],'-31/10']]});$('import-button').click();assert.equal($('import-error').textContent,'');assert.equal($('example').value,'import');assert.equal($('status').textContent,'counterexample');
$('import-json').value='{';$('import-button').click();assert.match($('import-error').textContent,/Invalid JSON/);
$('import-json').value=JSON.stringify({nvars:6,domain:'R',terms:[[[100,100,100,100,100,100],'1']]});$('import-button').click();assert.match($('import-error').textContent,/total degree.*512/);assert.equal($('status').textContent,'counterexample');
$('reset').click();assert.equal($('example').value,'motzkin');assert.equal($('status').textContent,'proved_sonc');
$('probe-x').value='2';$('probe-y').value='3';$('probe-y').dispatchEvent({type:'keydown',key:'Enter'});assert.equal($('probe-result').textContent,'f(2, 3) = 361');
$('locus-plot').dispatchEvent({type:'click',clientX:255,clientY:183});assert.equal($('probe-result').textContent,'f(0, 0) = 1');
console.log('DOM smoke: actual inline UI scripts loaded; '+eventCount+' click/input/change/keyboard transitions passed'+(svgDir?'; eight generated SVG plots saved.':'.'));
