#!/usr/bin/env node
'use strict';
// Optional rendering check for the designated training controls. Chromium is external.
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');
const {pathToFileURL} = require('node:url');

async function main() {
  const file=path.resolve(process.argv[2] || 'explorer.html');
  const screenshots=process.argv[3] && path.resolve(process.argv[3]);
  const reportFile=process.argv[4];
  const profile=await fs.mkdtemp(path.join(os.tmpdir(),'q84-chromium-'));
  if(screenshots) await fs.mkdir(screenshots,{recursive:true});
  const browser=spawn(process.env.CHROMIUM || 'chromium',[
    '--headless','--no-sandbox','--disable-gpu','--disable-background-networking',
    '--disable-component-update','--no-first-run','--remote-debugging-pipe',
    '--user-data-dir='+profile,'about:blank'
  ],{stdio:['ignore','ignore','ignore','pipe','pipe']});
  const closed=new Promise(resolve=>browser.once('close',resolve));
  const pending=new Map(), errors=[], resources=new Set();
  let seq=0, remainder='';
  const rejectAll=error=>{for(const p of pending.values()) p.reject(error);pending.clear();};
  browser.once('error',rejectAll);
  browser.once('exit',(code,signal)=>rejectAll(new Error('Chromium exited '+code+' '+signal)));
  browser.stdio[3].on('error',rejectAll); browser.stdio[4].on('error',rejectAll);
  browser.stdio[4].setEncoding('utf8');
  browser.stdio[4].on('data',chunk=>{
    remainder+=chunk;
    let end;
    while((end=remainder.indexOf('\0'))!==-1) {
      const msg=JSON.parse(remainder.slice(0,end)); remainder=remainder.slice(end+1);
      if(msg.id) {
        const p=pending.get(msg.id);
        if(!p) continue;
        pending.delete(msg.id);
        if(msg.error) p.reject(new Error(msg.error.message)); else p.resolve(msg.result);
      } else if(msg.method==='Runtime.exceptionThrown') {
        const d=msg.params.exceptionDetails; errors.push(d.exception?.description || d.text);
      } else if(msg.method==='Network.requestWillBeSent') resources.add(msg.params.request.url);
    }
  });
  function call(method,params={},sessionId) {
    const id=++seq;
    return new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>{pending.delete(id);reject(new Error('CDP timeout '+method));},15000);
      pending.set(id,{resolve:x=>{clearTimeout(timer);resolve(x);},reject:e=>{clearTimeout(timer);reject(e);}});
      browser.stdio[3].write(JSON.stringify({id,method,params,sessionId})+'\0');
    });
  }
  try {
    const version=await call('Browser.getVersion');
    const {targetId}=await call('Target.createTarget',{url:'about:blank'});
    const {sessionId}=await call('Target.attachToTarget',{targetId,flatten:true});
    const c=(method,params)=>call(method,params,sessionId);
    async function evaluate(expression) {
      const r=await c('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
      if(r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
      return r.result.value;
    }
    await c('Page.enable'); await c('Runtime.enable'); await c('Network.enable');
    const report={browser:version.product, document:path.basename(file),views:[], uncaught_errors:errors};
    const url=pathToFileURL(file).href;
    for(const [device,width,height] of [['desktop',1440,960],['mobile',390,844]]) {
      await c('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:device==='mobile'});
      const nav=await c('Page.navigate',{url}); assert.ok(!nav.errorText,nav.errorText);
      let ready=false;
      for(let attempt=0;attempt<100&&!ready;attempt++) {
        ready=await evaluate("document.readyState==='complete' && typeof Q84==='object'");
        if(!ready) await new Promise(r=>setTimeout(r,30));
      }
      assert.ok(ready,'page initialization');
      const rows=await evaluate(`(()=>{
        const d=id=>document.getElementById(id),text=id=>d(id).textContent;
        const cases=JSON.parse(d('source-data').textContent);
        const ci=cases.findIndex(c=>c.source.meshes.some(m=>m.id==='saddle_fan'));
        if(ci<0) throw Error('training fixture missing');
        const cert=cases[ci];
        const choose=(id,i)=>{d(id).value=String(i);d(id).dispatchEvent(new Event('change',{bubbles:true}));};
        const click=id=>d(id).click();
        const mesh=id=>{let i=cert.source.meshes.findIndex(m=>m.id===id);choose('mesh',i);return cert.meshes[i];};
        const map=(id,n)=>{let a=cert.maps.filter(m=>m.dimension===n),i=a.findIndex(m=>m.id===id);choose('map'+n,i);return a[i];};
        const check=(a,b)=>{if(String(a)!==String(b)) throw Error('expected '+b+' got '+a);};
        choose('dataset',ci);
        const actions={
          saddle(){
            click('tab-metric');const m=mesh('saddle_fan');choose('vertex',m.vertices.findIndex(v=>v.id==='apex'));
            d('unfold').value='3';d('unfold').dispatchEvent(new Event('input'));check(d('fan').querySelectorAll('polygon').length,3);
            d('unfold').value=d('unfold').max;d('unfold').dispatchEvent(new Event('input'));
            for(const _ of m.loops[0].crossings) click('next-crossing');
            check(text('defect'),'-1/3');check(text('overlap'),'1/3');check(text('prefix'),m.loops[0].holonomy);
            return {defect:text('defect'),overlap:text('overlap'),prefix:text('prefix')};
          },
          cancellation(){
            click('tab-metric');const m=mesh('flipped_torus');const li=m.loops.findIndex(l=>l.id==='cancellation'),l=m.loops[li];
            choose('vertex',m.vertices.findIndex(v=>v.id===l.enclosed_vertices[0]));choose('loop',li);
            for(const _ of l.crossings) click('next-crossing');
            const k=l.enclosed_vertices.map(id=>m.vertices.find(v=>v.id===id).defect);
            check(l.curvature_sum,'0');check(text('prefix'),'0');check(text('holonomy'),'0');
            return {enclosed_defects:k,holonomy:text('holonomy'),prefix:text('prefix')};
          },
          dissipation(){
            click('tab-phase');const m=map('dissipative',2);
            for(let i=0;i<3;i++) click('next-iterate');
            check(text('iteration'),'3');check(text('area'),m.areas[3]);
            return {iteration:text('iteration'),initial_area:text('initial-area'),area:text('area'),determinant:text('map2-det')};
          },
          volume(){
            click('tab-form');const m=map('volume_only_4d',4),i=m.pairings.findIndex(p=>p.before!==p.after);choose('pair',i);
            check(text('before'),m.pairings[i].before);check(text('after'),m.pairings[i].after);
            check(text('map4-symp'),'No');check(text('map4-volume'),'Yes');
            return {determinant:text('map4-det'),symplectic:text('map4-symp'),before:text('before'),after:text('after')};
          }
        };
        globalThis.smokeSelect=(name)=>actions[name]();
        return Object.keys(actions);
      })()`);
      for(const name of rows) {
        const values=await evaluate('smokeSelect('+JSON.stringify(name)+')');
        const layout=await evaluate(`(()=>{
          const w=document.documentElement.clientWidth;
          const overflow=[...document.querySelectorAll('article, select, button, svg, td, dd, .matrix-wrap')].filter(el=>{
            const r=el.getBoundingClientRect();return r.width>0&&(r.right>w+1||r.left< -1);
          }).map(el=>el.id || el.tagName);
          const svgs=[...document.querySelectorAll('svg')].filter(s=>s.getBoundingClientRect().width>0);
          const marksOutside=[];
          for(const svg of svgs) {
            const v=svg.viewBox.baseVal;
            for(const el of svg.children) {
              const b=el.getBBox();
              if(b.x<v.x-.6||b.y<v.y-.6||b.x+b.width>v.x+v.width+.6||b.y+b.height>v.y+v.height+.6)
                marksOutside.push(svg.id+'/'+el.tagName);
            }
          }
          return {viewport:window.innerWidth,client_width:w,document_width:document.documentElement.scrollWidth,overflow,marks_outside_svg:marksOutside};
        })()`);
        assert.equal(layout.viewport,width,'viewport width'); assert.equal(layout.document_width,layout.client_width,'horizontal scroll');
        assert.deepEqual(layout.overflow,[],device+' '+name+' overflowing elements');
        assert.deepEqual(layout.marks_outside_svg,[],device+' '+name+' out-of-view SVG marks');
        report.views.push({device,viewport:[width,height],view:name,values,layout});
        if(screenshots) {
          const metrics=await c('Page.getLayoutMetrics');
          const {width:w,height:h}=metrics.cssContentSize;
          const image=await c('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:0,y:0,width:w,height:h,scale:1}});
          await fs.writeFile(path.join(screenshots,device+'-'+name+'.png'),Buffer.from(image.data,'base64'));
        }
      }
    }
    assert.deepEqual(errors,[],'uncaught browser errors');
    assert.deepEqual([...resources],[url],'page requested an external or auxiliary resource');
    report.document_requests=['local HTML'];
    if(reportFile) await fs.writeFile(reportFile,JSON.stringify(report,null,2)+'\n');
    console.log('Chromium checked '+report.views.length+' desktop/mobile states with no script errors, external requests or clipping.');
  } finally {
    browser.kill(); await closed; await fs.rm(profile,{recursive:true,force:true,maxRetries:3});
  }
}
main().catch(error=>{console.error(error);process.exitCode=1;});
