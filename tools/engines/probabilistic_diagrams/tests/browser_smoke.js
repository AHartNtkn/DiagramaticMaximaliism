'use strict';
// Optional visual integration check. The shipped workbench and node_test.js
// require no packages. This evidence runner uses an available Playwright install.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
let playwright;
try { playwright=require(process.env.Q78_PLAYWRIGHT || 'playwright'); }
catch (error) { if(process.env.Q78_PLAYWRIGHT)throw error;playwright=require('/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'); }
const {chromium}=playwright;
const base=path.resolve(__dirname,'..');
const html=path.resolve(process.argv[2] || path.join(base,'workbench.html'));
const evidence=path.resolve(process.argv[3] || path.join(base,'evidence'));

(async()=>{
  fs.mkdirSync(evidence,{recursive:true});
  const browser=await chromium.launch({headless:true,...(process.env.Q78_BROWSER?{executablePath:process.env.Q78_BROWSER}:{}),args:['--no-sandbox']});
  const context=await browser.newContext({viewport:{width:1440,height:1000},deviceScaleFactor:1});
  const page=await context.newPage();
  const errors=[],requests=[];page.on('pageerror',error=>errors.push(String(error)));page.on('request',request=>requests.push(request.url()));
  await page.goto(pathToFileURL(html).href);
  await page.waitForSelector('svg');
  const selected=()=>page.evaluate(()=>Q78_WORKBENCH.getState());
  const current=()=>page.evaluate(()=>Q78_WORKBENCH.getQuery());
  const system=async id=>page.locator('[data-control="system"]').selectOption(id);
  const controls=[];
  await page.screenshot({path:path.join(evidence,'workbench-desktop.png'),fullPage:true});
  const systems=await page.evaluate(()=>JSON.parse(document.getElementById('q78-data').textContent).source.systems.map(s=>({id:s.id,kind:s.kind})));
  for(const s of systems){await system(s.id);assert.equal((await current()).system,s.id);assert.ok(await page.locator('svg').count());controls.push('switch '+s.id);}
  const ids=new Set(systems.map(s=>s.id));
  if(ids.has('chain')){
    await system('chain');assert.equal((await selected()).independent,false);
    await page.locator('[data-control="slice"]').selectOption('0');assert.equal((await selected()).independent,true);
    await page.locator('[data-control="orientation"]').selectOption('yx');assert.equal((await current()).orientation,'yx');
    await page.locator('[data-control="slice"]').selectOption('all');assert.equal((await selected()).independent,false);controls.push('conditioning/orientation');
  }
  if(ids.has('collider')){await system('collider');assert.equal((await selected()).independent,true);await page.locator('[data-control="slice"]').selectOption('0');assert.equal((await selected()).independent,false);controls.push('collider activation');}
  if(ids.has('quadratic')){
    await system('quadratic');await page.locator('[data-control="plan"]').selectOption('candidate');
    assert.notEqual((await selected()).dual_gap,'0');
    let steps=0;while(await page.locator('[data-action="uncross"]').isEnabled()){await page.locator('[data-action="uncross"]').click();assert.ok(++steps<100,'uncrossing must terminate on this fixture');}
    assert.equal((await selected()).dual_gap,'0');
    await page.locator('[data-transport-edge]').first().click();assert.ok((await page.locator('[data-inspection]').textContent()).includes('slack'));
    await page.screenshot({path:path.join(evidence,'workbench-transport.png'),fullPage:true});controls.push('uncrossing and dual edge inspection');
  }
  if(ids.has('crossing')){await system('crossing');assert.ok((await selected()).crossings.length>0);assert.equal((await selected()).dual_gap,'0');await page.locator('[data-control="plan"]').selectOption('monotone');assert.notEqual((await selected()).dual_gap,'0');controls.push('necessary optimal crossing');}
  if(ids.has('weak-tie')){await system('weak-tie');await page.locator('[data-control="plan"]').selectOption('candidate');assert.equal((await selected()).dual_gap,'0');assert.ok((await selected()).crossings.length>0);assert.ok((await page.locator('body').textContent()).includes('crossing optima may also exist'));controls.push('weak Monge tie');}
  if(ids.has('cyclic')){await system('cyclic');await page.locator('[data-control="distribution"]').selectOption('0');await page.locator('[data-action="advance"]').click();assert.equal((await current()).steps,1);assert.equal((await selected()).mass,'1');await page.screenshot({path:path.join(evidence,'workbench-markov.png'),fullPage:true});controls.push('Markov distribution and transition');}
  if(ids.has('fair-walk')){
    await system('fair-walk');
    const rootId=await page.evaluate(()=>JSON.parse(document.getElementById('q78-data').textContent).source.systems.find(s=>s.id==='fair-walk').nodes.find(n=>n.parent===null).id);
    const nonroot=await page.locator('[data-stop]').evaluateAll((nodes,rootId)=>nodes.find(n=>n.getAttribute('data-stop')!==rootId).getAttribute('data-stop'),rootId);
    await page.locator(`[data-stop="${nonroot}"]`).click();
    await page.locator(`[data-stop="${rootId}"]`).click();assert.equal((await selected()).cut.length,1);
    assert.equal(await page.locator(`[data-stop="${nonroot}"]`).getAttribute('data-dormant'),'true');
    await page.locator(`[data-stop="${rootId}"]`).press('Enter');assert.ok((await current()).stops.includes(nonroot));assert.ok((await selected()).cut.length>1);
    await page.locator('[data-control="cut-depth"]').selectOption('2');assert.equal((await selected()).mass,'1');assert.equal((await selected()).mean,'0');
    await page.screenshot({path:path.join(evidence,'workbench-martingale.png'),fullPage:true});controls.push('internal stop toggle, dormant descendants, keyboard toggle and depth cut');
  }
  if(ids.has('doubling')){await system('doubling');assert.ok(await page.locator('[data-tail-series="moment"]').count());const moments=await page.locator('[data-tail-n]').evaluateAll(nodes=>nodes.map(n=>n.getAttribute('data-tail-moment')));assert.equal(new Set(moments).size,1);await page.screenshot({path:path.join(evidence,'workbench-tail.png'),fullPage:true});controls.push('tail moment chart');}
  await page.setViewportSize({width:390,height:844});
  for(const s of systems){await system(s.id);const bounds=await page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth}));assert.ok(bounds.scroll<=bounds.width,`mobile horizontal overflow in ${s.id}: ${JSON.stringify(bounds)}`);}
  await system(ids.has('simpson')?'simpson':systems[0].id);await page.screenshot({path:path.join(evidence,'workbench-mobile.png'),fullPage:true});
  const semantic=await page.evaluate(()=>({buttons:[...document.querySelectorAll('button')].length,selects:[...document.querySelectorAll('select')].every(s=>Boolean(s.getAttribute('aria-label'))),svg:[...document.querySelectorAll('svg')].every(s=>Boolean(s.getAttribute('aria-label')))}));
  assert.equal(semantic.selects,true);assert.equal(semantic.svg,true);assert.deepEqual(errors,[]);assert.ok(requests.every(url=>url.startsWith('file:')),'the offline page must not make network requests');
  const report={ok:true,html:path.basename(html),systems:systems.length,controls,desktop:{width:1440,height:1000},mobile:{width:390,height:844,no_horizontal_overflow:true},page_errors:errors,requests,source_sha256:await page.evaluate(()=>JSON.parse(document.getElementById('q78-data').textContent).source_sha256)};
  fs.writeFileSync(path.join(evidence,'browser-report.json'),JSON.stringify(report,null,2)+'\n');
  await browser.close();console.log(JSON.stringify(report,null,2));
})().catch(error=>{console.error(error);process.exit(1);});
