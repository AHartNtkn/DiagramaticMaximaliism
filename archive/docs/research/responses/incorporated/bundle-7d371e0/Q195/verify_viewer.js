#!/usr/bin/env node
/* Exercise the generated offline viewer without browser layout or network access.
   SVG geometry is checked separately by verify.py. This checks exact branches,
   state binding, mode switches, controls, and explicit input errors. */
'use strict';
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const directory=process.argv[2]||path.join(__dirname,'figures');
let checks=0;
function check(test,message){checks++;assert.ok(test,message);}
class Element {
  constructor(id=''){this.id=id;this.value='';this.textContent='';this.innerHTML='';this.hidden=false;this.checked=false;this.listeners={};this.children=[];this.attributes={};}
  addEventListener(type,fn){(this.listeners[type]??=[]).push(fn);}
  appendChild(child){this.children.push(child);if(!this.value)this.value=child.value;}
  setAttribute(name,value){this.attributes[name]=value;}
  fire(type,event={}){for(const fn of this.listeners[type]||[])fn(event);}
}
function load(name){
  const html=fs.readFileSync(path.join(directory,name+'.html'),'utf8');
  const payload=html.match(/<script type="application\/json" id="joint-data">([\s\S]*?)<\/script>/)[1];
  const code=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
  const elements=new Map();for(const match of html.matchAll(/\bid="([^"]+)"/g))elements.set(match[1],new Element(match[1]));
  elements.get('joint-data').textContent=payload;
  const document={getElementById(id){if(!elements.has(id))throw Error('Unknown DOM ID '+id);return elements.get(id);},createElement(){return new Element();}};
  vm.runInNewContext(code,{document,console},{filename:name+'.html',timeout:3000});
  const get=id=>elements.get(id);
  const valid=()=>{check(get('error').hidden,name+': '+get('error').textContent);check(!/\bNaN\b|\bInfinity\b|undefined/.test(get('scene').innerHTML),name+': finite defined SVG geometry');};
  valid();return{get,valid,mode:m=>{get(m+'-button').fire('click');valid();},apply:(a,b)=>{get('first-value').value=a;get('second-value').value=b;get('apply').fire('click');valid();}};
}

const main=load('joint-main');
check(main.get('witness').innerHTML.includes('x=(7, -3)'),'main native source selection');
check(main.get('joint-verdict').innerHTML.includes('Both requirements hold'),'main exact simultaneous pass');
for(const m of ['native','linked','derived'])main.mode(m);
main.get('pin').value='B';main.get('pin').fire('change');main.valid();
check(main.get('witness').innerHTML.includes('x=(5, -1)'),'same readings retain different native source identity');
main.apply('11','30');check(main.get('joint-verdict').innerHTML.includes('fails'),'changed threshold is applied');
main.apply('0','0');
main.get('first-value').value='sqrt(2)';main.get('apply').fire('click');check(!main.get('error').hidden,'non-rational UI input is rejected explicitly');

for(const name of ['joint-blend','joint-blend-detail']){
  const blend=load(name);
  for(const mode of ['derived','native','linked']){
    blend.mode(mode);
    check(blend.get('witness').innerHTML.includes('x=(2, -1)'),name+': actual blend remains the selected native vector in '+mode);
    check(blend.get('joint-verdict').innerHTML.includes('fails'),name+': actual blend fails first threshold in '+mode);
    const scene=blend.get('scene').innerHTML;
    check((scene.match(/r="7" fill="#733c93"/g)||[]).length===(mode==='linked'?2:1),name+': actual blend pin in '+mode);
    check((scene.match(/width="12" height="12" fill="white" stroke="#733c93"/g)||[]).length===(mode==='linked'?2:1),name+': distinct counterfactual pin in '+mode);
  }
  blend.get('blend-parameter').value='0';blend.get('blend-parameter').fire('change');blend.valid();
  check(blend.get('witness').innerHTML.includes('x=(3, -1)'),name+': native blend endpoint');
}

const fresh=load('joint-fresh');
check(fresh.get('witness').innerHTML.includes('<strong>two</strong>'),'fresh anonymous values retain two candidates');
for(const m of ['native','linked','derived'])fresh.mode(m);
fresh.apply('0','14');check(fresh.get('witness').innerHTML.includes('<strong>one</strong>'),'zero-radius tangent gives one native candidate');
fresh.apply('-1','1');check(fresh.get('witness').innerHTML.includes('<strong>empty</strong>'),'below-minimum reading has no candidate');
fresh.apply('17','1');check(fresh.get('witness').innerHTML.includes('<strong>empty</strong>'),'source-domain overflow has no candidate');
fresh.apply('1','1');check(fresh.get('witness').innerHTML.includes('<strong>empty</strong>'),'disjoint circles have no common native candidate');

const refined=load('joint-fresh-refined');
for(const m of ['derived','native','linked']){
  refined.mode(m);
  check(refined.get('witness').innerHTML.includes('excluded by added native observation'),'explicit observation filters a two-reading candidate in '+m);
  check(refined.get('scene').innerHTML.includes('stroke-dasharray="2 4"'),'added native boundary is shown in '+m);
}
refined.get('side-toggle').checked=false;refined.get('side-toggle').fire('change');refined.valid();
check(!refined.get('witness').innerHTML.includes('excluded by added'),'removing the extra observation restores the full two-reading set');
const empty=load('joint-fresh-empty');
for(const m of ['derived','native','linked'])empty.mode(m);
check(empty.get('witness').innerHTML.includes('<strong>empty</strong>'),'saved empty query remains empty');

for(const name of ['smoke-compatible-thresholds','smoke-overlay-thresholds','smoke-omitted-defaults']){
  const smoke=load(name);for(const m of ['derived','native','linked'])smoke.mode(m);
  check(smoke.get('witness').innerHTML.includes('Native source selection'),'fallback threshold mode retains a native selected probe');
}
const affineBlend=load('smoke-compatible-blend');
for(const mode of ['derived','native','linked']){
  affineBlend.mode(mode);
  check(affineBlend.get('witness').innerHTML.includes('x=(1/2, -1)'),'affine branch retains the actual native blend in '+mode);
  check(affineBlend.get('local-warning').innerHTML.includes('interpolation rules agree'),'affine chart blend agrees with native interpolation in '+mode);
  check(!affineBlend.get('blend-controls').hidden,'affine native-blend controls are available in '+mode);
}
const third=load('independent-third');
for(const mode of ['derived','native','linked']){
  third.mode(mode);
  check(third.get('witness').innerHTML.includes('x=(-1, 0)'), 'third case retains its exact isolated native selection in '+mode);
  check(third.get('joint-verdict').innerHTML.includes('Both requirements hold'), 'third case certifies both exact closed inequalities in '+mode);
}
for(const [parameter,native,passes] of [['1/6','x=(-2, 0)',false],['1/2','x=(0, 0)',false],['5/6','x=(2, 0)',true]]){
  third.get('blend-parameter').value=parameter;
  third.get('blend-parameter').fire('change');third.valid();
  check(third.get('witness').innerHTML.includes(native),'third case evaluates the specified source parameter '+parameter);
  check(third.get('joint-verdict').innerHTML.includes(passes?'Both requirements hold':'fails'),'third case exact joint verdict at '+parameter);
}
console.log(JSON.stringify({checks,passed:true,scope:'Offline JavaScript logic and generated SVG markup; not browser layout or human performance.'},null,2));
