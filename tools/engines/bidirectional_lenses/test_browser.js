/* Real offline Chromium DOM/pointer tests. Node standard library only. */
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process');
const file=path.resolve(process.argv[2]||'workbench.html'),qa=path.resolve(process.argv[3]||'qa');
fs.mkdirSync(qa,{recursive:true});
let checks=0,cdp,browser,profile;
const delay=ms=>new Promise(r=>setTimeout(r,ms));
class CDP{
  constructor(ws){this.ws=ws;this.next=0;this.pending=new Map();this.errors=[];ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id){const p=this.pending.get(m.id);if(!p)return;this.pending.delete(m.id);m.error?p.reject(Error(JSON.stringify(m.error))):p.resolve(m.result);}else if(m.method==='Runtime.exceptionThrown')this.errors.push(m.params.exceptionDetails);});}
  call(method,params={},sessionId){return new Promise((resolve,reject)=>{const id=++this.next;this.pending.set(id,{resolve,reject});this.ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));});}
}
async function main(){
  let url=process.env.Q73_CDP_PAGE_URL;
  if(!url){
  profile=fs.mkdtempSync(path.join(os.tmpdir(),'q73-chromium-'));
  const executable=process.env.CHROMIUM||'/usr/bin/chromium';
  browser=spawn(executable,['--headless','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{stdio:['ignore','ignore','pipe']});
  url=await new Promise((resolve,reject)=>{let text='';const timer=setTimeout(()=>reject(Error('Chromium startup timeout')),15000);browser.on('error',e=>{clearTimeout(timer);reject(e);});browser.stderr.on('data',d=>{text+=d;const m=text.match(/DevTools listening on (ws:\/\/\S+)/);if(m){clearTimeout(timer);resolve(m[1]);}});browser.on('exit',code=>{clearTimeout(timer);reject(Error('Chromium exited '+code+': '+text));});});
  }
  const ws=new WebSocket(url);await new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});});cdp=new CDP(ws);
  let sessionId;
  if(!process.env.Q73_CDP_PAGE_URL){const {targetId}=await cdp.call('Target.createTarget',{url:'file://'+file});
    sessionId=(await cdp.call('Target.attachToTarget',{targetId,flatten:true})).sessionId;}
  else await cdp.call('Page.navigate',{url:'file://'+file});
  await cdp.call('Page.enable',{},sessionId);await cdp.call('Runtime.enable',{},sessionId);
  await cdp.call('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false},sessionId);
  const evaluate=async expression=>{const r=await cdp.call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true},sessionId);if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
  let ready=false;for(let n=0;n<100;n++){ready=await evaluate('typeof Q73UI!=="undefined"');if(ready)break;await delay(100);}assert(ready,'workbench did not initialize');checks++;
  const run=async code=>{const result=await evaluate(`(()=>{${code}})()`);assert.equal(result,true,code);checks++;};
  await run('return document.querySelectorAll(".pane").length>=2;');
  await run('Q73UI.selectWorld("permutation_s3"); const before=Q73UI.state().finiteState; document.querySelector("[data-matrix-row=\\"0\\"][data-matrix-col=\\"1\\"]").dispatchEvent(new MouseEvent("click",{bubbles:true}));return Q73UI.state().finiteState!==before;');
  await run('const before=Q73UI.state().finiteState;const s=document.querySelector("[data-target-pane=\\"1\\"]");s.value="0";s.dispatchEvent(new Event("change",{bubbles:true}));return Q73UI.state().finiteState==="p0_1_2"&&before!=="p0_1_2";');
  await run('document.getElementById("hover-mode").value="strict";const m=document.querySelector("[data-mark=\\"cell:0:0\\"]");m.dispatchEvent(new PointerEvent("pointerover",{bubbles:true}));return JSON.parse(document.getElementById("provenance-json").textContent).vacuous===true;');
  await run('document.getElementById("hover-mode").value="anchored";document.querySelector("[data-mark=\\"cell:0:0\\"]").dispatchEvent(new PointerEvent("pointerover",{bubbles:true}));const d=JSON.parse(document.getElementById("provenance-json").textContent);return !d.vacuous&&document.querySelectorAll(".dependent").length>0;');
  await run('Q73UI.selectWorld("history_s3");const w=Q73_SOURCE.worlds.find(w=>w.id==="history_s3"),t=w.panes[1].targets.findIndex(v=>v.permutation.join()==="2,1,0");const s=document.querySelector("[data-target-pane=\\"1\\"]");s.value=String(t);s.dispatchEvent(new Event("change",{bubbles:true}));return Q73UI.state().finiteState==="empty"&&Q73UI.state().pending.classification==="ambiguous_multi_lift";');
  await run('document.getElementById("fiber-picker").value="w1_2_1";document.getElementById("choose-fiber").click();return Q73UI.state().finiteState==="w1_2_1"&&Q73UI.state().pending===null;');
  await run('const s=document.querySelector("[data-target-pane=\\"1\\"]");s.dispatchEvent(new Event("change",{bubbles:true}));return Q73UI.state().finiteState==="w1_2_1";');
  await run('Q73UI.selectWorld("plane_graph_minors");const w=Q73_SOURCE.worlds.find(w=>w.id==="plane_graph_minors"),st=w.states.find(s=>s.id==="delete_a"),t=w.panes[1].targets.findIndex(v=>Q73.key(v)===Q73.key(st.views[1]));const s=document.querySelector("[data-target-pane=\\"1\\"]");s.value=String(t);s.dispatchEvent(new Event("change",{bubbles:true}));return Q73UI.state().finiteState==="delete_a";');
  for(const id of ['planarity_k5_boundary','planarity_k33_boundary'])await run(`Q73UI.selectWorld(${JSON.stringify(id)});const before=Q73UI.state().finiteState,s=document.querySelector('[data-target-pane="0"]');s.value="1";s.dispatchEvent(new Event("change",{bubbles:true}));return Q73UI.state().finiteState===before&&Q73UI.state().last.classification==="coupled_infeasible";`);
  await run('Q73UI.selectWorld("lp/rectangle_unique");const inp=document.querySelector("[data-lp-pane=\\"1\\"][data-lp-index=\\"0\\"]");inp.value="7/2";inp.dispatchEvent(new Event("change",{bubbles:true}));return Q73UI.state().lpModel.b[0]==="7/2"&&Q73UI.state().lpWitness.x[0]==="7/2";');
  await run('const inp=document.querySelector("[data-lp-pane=\\"0\\"][data-lp-index=\\"0\\"]");inp.value="-1";inp.dispatchEvent(new Event("change",{bubbles:true}));return Q73UI.state().lpModel.b[0]==="7/2"&&Q73UI.state().last.lp_rejected===true&&Q73UI.state().last.attempt.dual.status==="unbounded";');
  await run('Q73UI.selectWorld("lp/rectangle_optimal_edge");document.getElementById("lp-x").value="3, 1";document.getElementById("lp-y").value="1,0,0,0";document.getElementById("lp-choose").click();return Q73UI.state().lpWitness.x.join()==="3,1";');
  await run('const inp=document.querySelector("[data-lp-pane=\\"1\\"][data-lp-index=\\"0\\"]");inp.value="4";inp.dispatchEvent(new Event("change",{bubbles:true}));return Q73UI.state().lpModel.b[0]==="3"&&Q73UI.state().lpPending.model.b[0]==="4";');
  await run('document.getElementById("lp-x").value="4, 1/3";document.getElementById("lp-y").value="1,0,0,0";document.getElementById("lp-choose").click();return Q73UI.state().lpModel.b[0]==="4"&&Q73UI.state().lpWitness.x[1]==="1/3"&&Q73UI.state().lpPending===null;');
  await run('document.querySelector("[data-mark=\\"objective:0\\"]").dispatchEvent(new PointerEvent("pointerover",{bubbles:true}));const d=JSON.parse(document.getElementById("provenance-json").textContent);return d.scope==="all_rational_fixed_complement_optimal_pairs"&&d.base_witness.x[1]==="1/3"&&d.perturbations_exist;');
  await run('Q73UI.selectWorld("lp/rectangle_unique");return Q73UI.state().lpWitness!==null;');
  const coords=await evaluate('(()=>{const e=document.querySelector("[data-lp-drag=\\"0\\"]"),r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2};})()');
  await cdp.call('Input.dispatchMouseEvent',{type:'mousePressed',x:coords.x,y:coords.y,button:'left',clickCount:1},sessionId);
  await cdp.call('Input.dispatchMouseEvent',{type:'mouseMoved',x:coords.x+15,y:coords.y,button:'left',buttons:1},sessionId);
  await cdp.call('Input.dispatchMouseEvent',{type:'mouseReleased',x:coords.x+15,y:coords.y,button:'left',clickCount:1},sessionId);
  await run('return Q73UI.state().lpModel.b[0]!=="3"&&Q73UI.state().lpWitness!==null;');
  await run('Q73UI.selectWorld("permutation_s4");return document.querySelectorAll("[data-matrix-row]").length===16;');
  const shot=await cdp.call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false},sessionId);fs.writeFileSync(path.join(qa,'workbench-desktop.png'),Buffer.from(shot.data,'base64'));
  await cdp.call('Emulation.setDeviceMetricsOverride',{width:420,height:900,deviceScaleFactor:1,mobile:true},sessionId);
  await run('return document.documentElement.scrollWidth<=425;');
  const mobile=await cdp.call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false},sessionId);fs.writeFileSync(path.join(qa,'workbench-mobile.png'),Buffer.from(mobile.data,'base64'));
  assert.deepEqual(cdp.errors,[]);checks++;
  console.log(JSON.stringify({status:'passed',browser:'Chromium',checks,real_pointer_drag:true,console_exceptions:cdp.errors.length,offline_html:file}));
  if(!process.env.Q73_CDP_PAGE_URL)await cdp.call('Browser.close');
}
main().catch(e=>{console.error(e.stack||e);process.exitCode=1;}).finally(()=>{if(cdp?.ws)cdp.ws.close();if(browser)browser.kill('SIGTERM');if(profile)fs.rmSync(profile,{recursive:true,force:true,maxRetries:3,retryDelay:100});});
