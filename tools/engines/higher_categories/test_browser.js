#!/usr/bin/env node
'use strict';
// Optional real-rendering gate: Node standard APIs, an isolated Chromium
// profile, local CDP, and a local HTML file. No user profile is opened.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const fsp=require('node:fs/promises');
const os=require('node:os');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {spawn}=require('node:child_process');
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function until(fn,milliseconds=5000){const end=Date.now()+milliseconds;let last;do{try{const value=await fn();if(value)return value;}catch(e){last=e;}await sleep(40);}while(Date.now()<end);throw last||new Error('browser readiness timed out');}

class CDP{
  constructor(ws){this.ws=ws;this.next=1;this.waiting=new Map();this.events=[];ws.addEventListener('message',ev=>{const msg=JSON.parse(String(ev.data));if(msg.id){const p=this.waiting.get(msg.id);if(p){this.waiting.delete(msg.id);clearTimeout(p.timer);msg.error?p.reject(new Error(JSON.stringify(msg.error))):p.resolve(msg.result);}}else this.events.push(msg);});}
  static async open(url){const ws=new WebSocket(url);await new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});});return new CDP(ws);}
  send(method,params={}){return new Promise((resolve,reject)=>{const id=this.next++,timer=setTimeout(()=>{this.waiting.delete(id);reject(new Error('CDP timeout: '+method));},5000);this.waiting.set(id,{resolve,reject,timer});this.ws.send(JSON.stringify({id,method,params}));});}
  async evaluate(expression){const result=await this.send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(result.exceptionDetails)throw new Error(result.exceptionDetails.text+' '+JSON.stringify(result.exceptionDetails.exception));return result.result.value;}
  call(fn,arg){return this.evaluate('('+fn.toString()+')('+JSON.stringify(arg)+')');}
  close(){this.ws.close();for(const p of this.waiting.values()){clearTimeout(p.timer);p.reject(new Error('CDP closed'));}this.waiting.clear();}
}

async function main(){
  const filename=path.resolve(process.argv[2]||path.join(__dirname,'explorer.html'));
  assert.ok(fs.existsSync(filename),'compiled explorer.html must exist');
  const executable=process.env.Q79_CHROMIUM||'/usr/bin/chromium';
  assert.ok(fs.existsSync(executable),'Chromium unavailable; omit the optional --browser gate');
  const started=Date.now(),directory=await fsp.mkdtemp(path.join(os.tmpdir(),'q79-browser-'));
  let processHandle=null,browser=null,cdp=null,stderr='';
  try{
    processHandle=spawn(executable,['--headless=new','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--disable-background-networking','--disable-component-update','--disable-default-apps','--disable-domain-reliability','--disable-sync','--metrics-recording-only','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+directory,'about:blank'],{stdio:['ignore','ignore','pipe'],detached:true});
    processHandle.stderr.on('data',d=>{stderr=(stderr+String(d)).slice(-20000);});
    processHandle.on('error',e=>{stderr+=String(e);});
    const portFile=path.join(directory,'DevToolsActivePort');
    const portText=await until(async()=>fs.existsSync(portFile)?fsp.readFile(portFile,'utf8'):false,7000);
    const [port,endpoint]=portText.trim().split('\n');
    browser=await CDP.open('ws://127.0.0.1:'+port+endpoint);
    const created=await browser.send('Target.createTarget',{url:'about:blank'});
    const target=await until(async()=>{const list=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();return list.find(t=>t.id===created.targetId);});
    cdp=await CDP.open(target.webSocketDebuggerUrl);
    await cdp.send('Page.enable');await cdp.send('Runtime.enable');await cdp.send('Network.enable');
    await cdp.send('Emulation.setDeviceMetricsOverride',{width:1400,height:1100,deviceScaleFactor:1,mobile:false});
    await cdp.send('Page.navigate',{url:pathToFileURL(filename).href});
    await until(()=>cdp.call(()=>document.readyState==='complete'&&typeof Q79==='object'&&document.getElementById('scene').children.length>0));
    const result=await cdp.call(()=>{
      const assert=(condition,message)=>{if(!condition)throw new Error(message);};
      const certs=JSON.parse(document.getElementById('certificate-data').textContent);
      const select=(id,value,event='change')=>{const el=document.getElementById(id);el.value=String(value);el.dispatchEvent(new Event(event,{bubbles:true}));};
      const read=()=>JSON.parse(document.getElementById('details').textContent);
      const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
      const output={worlds:certs.length,jobs:0,frames:0,moves:0,faces:0,mode_switches:0};
      for(let w=0;w<certs.length;w++){
        select('world',w);
        for(let j=0;j<certs[w].jobs.length;j++){
          const job=certs[w].jobs[j];select('job',j);output.jobs++;
          const svg=document.getElementById('scene');
          assert(svg.getBoundingClientRect().width>0&&svg.getBoundingClientRect().height>0,'SVG has no actual layout');
          assert(svg.getBBox().width>0&&svg.getBBox().height>0,'SVG content has no rendered bounds');
          assert(!/NaN|undefined/.test(svg.innerHTML),'invalid rendered SVG coordinates');
          for(const state of job.states){select('state',state.id);assert(same(read(),state.data),'state selector mismatch '+job.id+'/'+state.id);output.frames++;}
          if(job.moves.length){const move=job.moves[0];select('state',move.source);const button=[...document.querySelectorAll('#target-list button')].find(b=>b.dataset.move===move.id);assert(button,'move button missing');button.click();assert(document.getElementById('state').value===move.target,'registered click selected wrong state');output.moves++;}
          if(job.faces.length){const face=job.faces[0];select('face',0);document.getElementById('route1').click();select('scrub',face.paths[1].length,'input');const final=job.moves.find(m=>m.id===face.paths[1].at(-1)).target;assert(document.getElementById('state').value===final,'face/scrub boundary mismatch');output.faces++;}
          if(job.geometry&&job.geometry.rank3_cell)assert(document.getElementById('claims').textContent.includes('Declared E3 generator'),'rank-three declaration not displayed');
        }
      }
      for(const mode of [2,3,4]){document.getElementById('mode'+mode).click();assert(document.getElementById('mode-status').textContent.startsWith(mode+'D'),'ambient mode control did not load matching calculus');output.mode_switches++;}
      window.q79BrowserTest={certs,select,output};return output;
    });

    async function drag(tied){
      const info=await cdp.call(tied=>{
        const {certs,select}=window.q79BrowserTest;
        for(let w=0;w<certs.length;w++)for(let j=0;j<certs[w].jobs.length;j++){
          const job=certs[w].jobs[j];if(job.kind!=='planar'&&job.kind!=='scalars')continue;
          const ctx=job.d2.find(c=>c.targets.length>=(tied?2:1));if(!ctx)continue;
          select('world',w);select('job',j);select('state',ctx.source);
          const scene=document.getElementById('scene');scene.scrollIntoView({block:'center'});
          const mark=scene.querySelector('[data-drag]');if(!mark)continue;
          const a=mark.getBoundingClientRect(),r=scene.getBoundingClientRect(),view=scene.viewBox.baseVal;
          const anchor=tied?ctx.targets[0].anchor.map((x,i)=>(x+ctx.targets[1].anchor[i])/2):ctx.targets[0].anchor;
          return {from:[a.x+a.width/2,a.y+a.height/2],to:[r.x+anchor[0]*r.width/view.width,r.y+anchor[1]*r.height/view.height],source:ctx.source,target:tied?ctx.source:ctx.targets[0].target};
        }throw new Error('no supplied drag case');
      },tied);
      await cdp.send('Input.dispatchMouseEvent',{type:'mouseMoved',x:info.from[0],y:info.from[1]});
      await cdp.send('Input.dispatchMouseEvent',{type:'mousePressed',x:info.from[0],y:info.from[1],button:'left',buttons:1,clickCount:1});
      await cdp.send('Input.dispatchMouseEvent',{type:'mouseMoved',x:info.to[0],y:info.to[1],button:'left',buttons:1});
      await cdp.send('Input.dispatchMouseEvent',{type:'mouseReleased',x:info.to[0],y:info.to[1],button:'left',buttons:0,clickCount:1});
      const after=await cdp.call(()=>({state:document.getElementById('state').value,status:document.getElementById('status').textContent}));
      assert.equal(after.state,info.target,(tied?'tie':'drag')+' failed: '+JSON.stringify(after));
      if(tied)assert.match(after.status,/equal nearest distances/i);
    }
    await drag(false);await drag(true);
    const errors=cdp.events.filter(e=>e.method==='Runtime.exceptionThrown');
    assert.equal(errors.length,0,JSON.stringify(errors));
    const external=cdp.events.filter(e=>e.method==='Network.requestWillBeSent').map(e=>e.params.request.url).filter(u=>!u.startsWith('file:')&&!u.startsWith('data:')&&!u.startsWith('about:'));
    assert.deepEqual(external,[],'offline page attempted an external request');
    console.log(JSON.stringify({status:'ok',...result,pointer_drags:2,js_errors:errors.length,external_requests:external.length,browser:'isolated Chromium',milliseconds:Date.now()-started}));
  }catch(error){console.error(JSON.stringify({status:'failed',reason:error.stack||String(error),chromium_stderr:stderr.slice(-2000)}));process.exitCode=1;}
  finally{
    if(cdp)cdp.close();
    if(browser){try{await browser.send('Browser.close');}catch(_){}browser.close();}
    if(processHandle&&processHandle.exitCode===null){try{process.kill(-processHandle.pid,'SIGTERM');}catch(_){}await sleep(150);if(processHandle.exitCode===null)try{process.kill(-processHandle.pid,'SIGKILL');}catch(_){}}
    await fsp.rm(directory,{recursive:true,force:true,maxRetries:5,retryDelay:60});
  }
}
main().catch(error=>{console.error(JSON.stringify({status:'failed',reason:error.stack||String(error)}));process.exitCode=1;});
