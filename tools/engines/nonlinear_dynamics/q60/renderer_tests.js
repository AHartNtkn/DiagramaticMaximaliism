/* Real-browser tests. Evaluate this expression in the gallery's document.
 * No simulated DOM or replacement renderer is used.
 */
(() => {
  'use strict';
  const report={engine:navigator.userAgent,checks:[],failures:[],slider_events:0,scene_count:0};
  const check=(name,test)=>{try{const detail=test();report.checks.push({name,detail:detail===undefined?true:detail});}catch(error){report.failures.push({name,error:String(error.message||error)});}};
  const need=(condition,message)=>{if(!condition)throw Error(message);};
  const near=(actual,expected,tolerance=1e-10)=>need(Number.isFinite(actual)&&Math.abs(actual-expected)<=tolerance,`${actual} differs from ${expected}`);
  const json=value=>JSON.stringify(value);
  const scenes=window.Q60?.scenes||[];
  const cards=Array.from(document.querySelectorAll('.card'));
  const cardForId=id=>cards.find(card=>card.dataset.scene===id);
  const sceneForId=id=>scenes.find(scene=>scene.id===id);
  const valuesFor=scene=>Object.fromEntries(scene.plot.controls.map(control=>[control.name,control.value]));
  const finiteGeometry=card=>{
    const svg=card.querySelector('svg');need(svg,'card has no SVG');
    need(!/NaN|Infinity/.test(svg.innerHTML),'nonfinite value in SVG geometry');
    need(svg.querySelectorAll('path,line,rect,circle,text').length>0,'empty SVG');
  };
  check('payload and per-view digests accepted',()=>{
    need(document.documentElement.dataset.integrity==='verified','startup integrity verification failed');
    need(scenes.length>=12,'development controls are missing');need(cards.length===scenes.length,'not every view produced one card');
    report.scene_count=scenes.length;
    return {views:scenes.length,certified:scenes.filter(scene=>scene.verdict.status==='Certified').length};
  });
  check('certificate badges agree with checker verdicts',()=>{
    for(const scene of scenes){const card=cardForId(scene.id);need(card,'missing card '+scene.id);const badge=card.querySelector('.badge');need(badge,'missing badge');
      need(badge.textContent.trim()===(scene.verdict.status==='Certified'?'Certified':'Uncertified diagnostic'),'badge/verdict mismatch '+scene.id);finiteGeometry(card);}
  });
  report.sha256_vectors=['','abc','Exact certificates / Δ / 😀','a'.repeat(100000)].map(text=>({text,sha256:window.Q60.sha256(text)}));
  check('initial slider positions equal the displayed mathematical values',()=>{
    const mismatches=[];
    for(const scene of scenes){const sliders=Array.from(cardForId(scene.id).querySelectorAll('input[type=range]'));
      need(sliders.length===scene.plot.controls.length,'slider count mismatch '+scene.id);
      scene.plot.controls.forEach((control,index)=>{const actual=Number(sliders[index].value);if(Math.abs(actual-control.value)>1e-11)mismatches.push({scene:scene.id,parameter:control.name,requested:control.value,actual});});}
    report.initial_slider_mismatches=mismatches;need(mismatches.length===0,json(mismatches));
  });
  check('all slider endpoints and midpoints execute actual input handlers',()=>{
    for(const scene of scenes){const card=cardForId(scene.id),sliders=Array.from(card.querySelectorAll('input[type=range]'));
      for(const slider of sliders){const previous=slider.value;for(const value of [slider.min,slider.max,String((Number(slider.min)+Number(slider.max))/2)]){
          slider.value=value;slider.dispatchEvent(new Event('input',{bubbles:true}));report.slider_events++;finiteGeometry(card);
          need(card.querySelector('.readout').textContent.length>0,'input event produced no readout');
          need(slider.parentElement.querySelector('output').textContent===fmt(Number(slider.value),5),'slider output was not updated');
        }slider.value=previous;slider.dispatchEvent(new Event('input',{bubbles:true}));report.slider_events++;}
      draw(scene,card,valuesFor(scene));
    }return {events:report.slider_events};
  });
  check('all navigation filters affect actual CSS visibility',()=>{
    const results={};
    for(const button of document.querySelectorAll('nav button')){button.click();const filter=button.dataset.filter;
      const visible=cards.filter(card=>getComputedStyle(card).display!=='none');
      const expected=filter==='all'?cards.length:scenes.filter(scene=>scene.spec.kind===filter).length;
      need(visible.length===expected,'filter '+filter+' gave '+visible.length+' rather than '+expected);
      need(Array.from(document.querySelectorAll('nav button.selected')).length===1,'selected navigation state is ambiguous');results[filter]=visible.length;}
    document.querySelector('nav button[data-filter=all]').click();return results;
  });
  check('uniform fiber endpoints and every pairwise projection',()=>{
    const scene=sceneForId('distribution_uniform');need(scene,'uniform fiber control missing');
    const records=[];
    for(const t of [-1,0,1]){const p=scene.plot.raw.p.map(expression=>window.Q60.calc(expression,{t}));
      const H=window.Q60.entropy(p),pairs=[[0,1],[0,2],[1,2]].map(axes=>window.Q60.marginal(p,axes));
      near(p.reduce((a,b)=>a+b,0),1,0);need(p.every(x=>x>=0),'negative atom');near(H,t===0?3:2,0);
      need(pairs.every(row=>row.every(x=>x===0.25)),'pairwise projection changed');
      const one=[0,1,2].map(axis=>window.Q60.entropy(window.Q60.marginal(p,[axis])));
      const I=one.reduce((a,b)=>a+b,0)-pairs.reduce((sum,row)=>sum+window.Q60.entropy(row),0)+H;near(I,t===0?0:-1,0);
      records.push({t,p,H,I,pairs});}
    report.uniform_endpoints=records;return records.map(row=>({t:row.t,H:row.H,I:row.I}));
  });
  check('every probability slider box vertex has nonnegative linked masses',()=>{
    let vertices=0;
    for(const scene of scenes.filter(scene=>scene.spec.kind==='distribution')){const controls=scene.plot.controls;
      for(let mask=0;mask<(1<<controls.length);mask++){const values={};controls.forEach((control,index)=>values[control.name]=(mask&(1<<index))?control.max:control.min);
        const p=scene.plot.raw.p.map(expression=>window.Q60.calc(expression,values));need(p.every(x=>Number.isFinite(x)&&x>=-1e-14),'negative or nonfinite atom '+scene.id);near(p.reduce((a,b)=>a+b,0),1,1e-12);
        for(const axes of [[0,1],[0,2],[1,2]])need(window.Q60.marginal(p,axes).every(x=>x>=-1e-14),'negative pairwise mass');vertices++;}}
    return {vertices};
  });
  check('periodic circle exists only on the positive-growth display stratum',()=>{
    const scene=sceneForId('flow_radial'),card=cardForId('flow_radial');need(scene&&card,'radial control missing');
    const results=[];
    for(const mu of [-1,0,1]){draw(scene,card,{...valuesFor(scene),mu});const curves=card.querySelectorAll('path[stroke="#bb5473"]');
      need(curves.length===(mu>0?1:0),'periodic circle drawn on incorrect growth stratum');
      if(mu>0){const bounds=curves[0].getBBox();near(bounds.width/bounds.height,1,1e-4);}results.push({mu,periodic_curves:curves.length});}
    draw(scene,card,valuesFor(scene));return results;
  });
  check('circle and normal-envelope views preserve Euclidean aspect ratio',()=>{
    const scene=sceneForId('curve_circle'),card=cardForId('curve_circle');need(scene&&card,'circle control missing');draw(scene,card,valuesFor(scene));
    const shape=card.querySelector('path[stroke="#355cb7"]');need(shape,'source circle path missing');const bounds=shape.getBBox();near(bounds.width/bounds.height,1,1e-4);
    const center=scene.plot.checked.center.map(expression=>window.Q60.calc(expression,valuesFor(scene)));near(center[0],0,0);near(center[1],0,0);
    const ellipse=sceneForId('curve_ellipse');need(ellipse.plot.checked.singularities.length===4,'ellipse cusp count differs from certificate');
    need(scene.plot.checked.singularities.length===0,'collapsed circle evolute has a spurious ordinary cusp');
    return {circle_svg_width:bounds.width,circle_svg_height:bounds.height,ellipse_cusps:4};
  });
  check('power conjugate equality and nonpositive dual branch',()=>{
    const scene=sceneForId('convex_power');need(scene,'power control missing');
    const value={...valuesFor(scene),p:2,x:1.25,y:1.25};
    const primal=window.Q60.calc(scene.plot.raw.expression,value),positive=scene.plot.checked.dual_branches.find(branch=>branch.condition==='positive');
    near(primal+window.Q60.calc(positive.ast,value)-value.x*value.y,0,1e-12);
    const negative=scene.plot.checked.dual_branches.find(branch=>branch.condition==='nonpositive');near(window.Q60.calc(negative.ast,{...value,y:-1}),0,0);
    const absolute=sceneForId('convex_abs'),domain=absolute.plot.checked.dual_domain.map(expression=>window.Q60.calc(expression,{}));need(json(domain)===json([-1,1]),'absolute-value finite dual domain changed');
  });
  check('invalid parameter scopes produce visible diagnostic warnings',()=>{
    const examples=[['curve_ellipse',{a:1,b:1}],['flow_logistic',{k:-1}]];const results=[];
    for(const [id,changed] of examples){const scene=sceneForId(id),card=cardForId(id);need(scene&&card,'scope control missing '+id);draw(scene,card,{...valuesFor(scene),...changed});
      need(card.dataset.inScope==='false','invalid scope accepted '+id);need(card.querySelector('.scopewarning').textContent.includes('outside'),'scope warning is missing '+id);finiteGeometry(card);results.push(id);draw(scene,card,valuesFor(scene));}
    return results;
  });
  check('scope predicate enforces declared rational parameter bounds',()=>{
    const scene=sceneForId('distribution_biased');need(scene,'biased control missing');
    need(scoped(scene,{...valuesFor(scene),a:0.99})===false,'a=0.99 was accepted outside a in [1/4,1/3]');
  });
  check('scope predicate enforces finite, negative, and nonzero assumptions',()=>{
    const sample={spec:{symbols:{n:{negative:true},z:{nonzero:true}}},plot:{positive:[]}};
    need(scoped(sample,{n:-1,z:2})===true,'valid signed scope rejected');
    need(scoped(sample,{n:1,z:2})===false,'negative assumption ignored');
    need(scoped(sample,{n:-1,z:0})===false,'nonzero assumption ignored');
    need(scoped(sample,{n:-1,z:Infinity})===false,'nonfinite parameter accepted');
  });
  check('desktop viewport has no horizontal page overflow',()=>{
    need(document.documentElement.scrollWidth<=window.innerWidth+2,'desktop horizontal overflow');
    return {width:window.innerWidth,scroll_width:document.documentElement.scrollWidth};
  });
  report.resource_urls=performance.getEntriesByType('resource').map(entry=>entry.name);
  check('gallery runtime requested no remote resources',()=>need(!report.resource_urls.some(url=>/^(https?|wss?):/i.test(url)),'remote resource requested'));
  report.svg_exports=scenes.map(scene=>({id:scene.id,svg:cardForId(scene.id).querySelector('svg').outerHTML}));
  report.status=report.failures.length?'failed':'passed';
  return report;
})()
