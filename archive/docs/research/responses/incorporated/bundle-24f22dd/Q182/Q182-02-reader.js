'use strict';

/* Reader-only rendering and cursor execution. Native marks are immutable.
   Cursor targets come only from the supplied affine matrix. No target verdict,
   native-composite answer table, or producer proof is consulted. */

const INK = '#1d303a';
const MUTED = '#526874';
const RULE = '#c8d5dc';
const PROBE = '#a35a00';
const PAPER = '#ffffff';
const esc = value => String(value).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[ch]));
const num = value => Number(Number(value).toFixed(4));
const sid = value => String(value);
const svgText = (x,y,value,size=16,fill=INK,anchor='start',weight='normal') => `<text x="${num(x)}" y="${num(y)}" font-family="Arial, sans-serif" font-size="${size}" fill="${fill}" text-anchor="${anchor}" font-weight="${weight}">${esc(value)}</text>`;
const svgLine = (x1,y1,x2,y2,color=RULE,width=1,dash='') => `<line x1="${num(x1)}" y1="${num(y1)}" x2="${num(x2)}" y2="${num(y2)}" stroke="${color}" stroke-width="${width}"${dash?` stroke-dasharray="${dash}"`:''}/>`;
function wrapSvg(w,h,body,title) { return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(title)}"><rect width="${w}" height="${h}" fill="${PAPER}"/>${body}</svg>`; }
function close(a,b) { return Math.abs(a-b) < 1e-9; }
function affine(scene,point) {
  const m=scene.matrix;
  return {x:m[0][0]*point.x+m[0][1]*point.y+m[0][2],y:m[1][0]*point.x+m[1][1]*point.y+m[1][2]};
}
function lookupPoint(scene,id) {
  const found=scene.points.find(point=>sid(point.id)===sid(id));
  if(!found) throw Error(`Unknown native state ${id}.`);
  return found;
}
function identify(scene,position) {
  const matches=scene.points.filter(point=>close(point.x,position.x)&&close(point.y,position.y));
  if(matches.length!==1) throw Error('The affine cursor did not finish at exactly one displayed native mark.');
  return matches[0].id;
}
function trajectory(scene,id,count) {
  if(!Number.isInteger(count)||count<0||count>100) throw Error('Use an integer number of cursor applications from 0 to 100.');
  const p=lookupPoint(scene,id), result=[{x:p.x,y:p.y,id:p.id}];
  for(let j=0;j<count;j++) {
    const next=affine(scene,result[result.length-1]);
    result.push({...next,id:identify(scene,next)});
  }
  return result;
}
function interpolateTrace(trace,progress) {
  const cap=trace.length-1, at=Math.min(cap,Math.max(0,progress));
  const step=Math.floor(at), fraction=at-step;
  if(step===cap) return {position:trace[cap],completed:cap};
  const t=fraction*fraction*(3-2*fraction), p=trace[step],q=trace[step+1];
  return {position:{x:p.x+(q.x-p.x)*t,y:p.y+(q.y-p.y)*t},completed:step};
}
function isSplit(scene) { return Array.isArray(scene.columns)&&scene.columns.length>0; }
function isComposite(scene) {
  const n=scene.native||{};
  return (Array.isArray(n.f_word)&&n.f_word.length>1)||(Array.isArray(n.g_word)&&n.g_word.length>1);
}
function isOpen(scene) { return scene.census&&scene.census.finite===false; }
function titleFor(scene) {
  if(scene.title) return scene.title;
  if(isOpen(scene)) return 'Natural numbers: an open continuation';
  if(isComposite(scene)) return scene.census.state_count===scene.census.index_count?'Composite input: equal finite census':'Composite input: one additional state';
  if(isSplit(scene)) return scene.census.state_count===scene.census.index_count?'Six states: equal finite census':'Five states: unequal finite census';
  const s=scene.native||{};
  if(s.fixed_point_constraint&&s.fixed_point_constraint.relation==='eq') return 'Three values; no fixed value';
  if(/swap|involution|changed|transposition/.test(scene.id)) return 'Three values; at most one fixed value';
  return 'Three values; no fixed value';
}
function censusFor(scene) {
  if(isOpen(scene)) return 'No finite census. The displayed columns continue to the right.';
  const c=scene.census||{};
  if(isSplit(scene)) return `A: ${c.index_count} labels. B: ${c.state_count} states. Both finite enumerations are complete.`;
  return `${c.state_count||scene.points.length} named states. The enumeration is complete.`;
}
function fName(scene) { return isComposite(scene)?'q ∘ r':'f'; }
function gName(scene) { return isComposite(scene)?'s ∘ t':'g'; }
function selectionMark(x,y,label,selected,prefix='b') {
  const shown=prefix?`${prefix} = ${label}`:sid(label);
  return `<g data-state="${esc(label)}" tabindex="0" role="button" aria-label="Start the probe at ${esc(shown)}" style="cursor:pointer">`+
    `<circle cx="${num(x)}" cy="${num(y)}" r="7" fill="${PAPER}" stroke="${INK}" stroke-width="2.2"/>`+
    svgText(x,y+29,(selected?'★  ':'')+shown,16,INK,'middle',selected?'bold':'normal')+'</g>';
}
function drawProbe(map,position,scale=1) {
  const [x,y]=map(position);
  return `<circle cx="${num(x)}" cy="${num(y)}" r="${12*scale}" fill="none" stroke="${PROBE}" stroke-width="${2.6*scale}"/><circle cx="${num(x)}" cy="${num(y)}" r="${3.2*scale}" fill="${PROBE}"/>`;
}
function drawTrail(map,trace,progress,arrowId) {
  let b=''; const done=Math.min(trace.length-1,Math.floor(progress));
  for(let j=0;j<done;j++) {
    const [x1,y1]=map(trace[j]),[x2,y2]=map(trace[j+1]);
    if(Math.hypot(x2-x1,y2-y1)>1) b+=`<path d="M ${num(x1)} ${num(y1)} L ${num(x2)} ${num(y2)}" fill="none" stroke="${PROBE}" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#${arrowId})"/>`;
  }
  const at=interpolateTrace(trace,progress);
  if(done<trace.length-1&&progress>done) {
    const [x1,y1]=map(trace[done]),[x2,y2]=map(at.position);
    b+=svgLine(x1,y1,x2,y2,PROBE,2,'5 4');
  }
  return b;
}
function arrowDefinition(id) { return `<defs><marker id="${id}" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto" markerUnits="userSpaceOnUse"><path d="M 1 1 L 7 4 L 1 7" fill="none" stroke="${PROBE}" stroke-width="1.5"/></marker></defs>`; }

function splitSvg(scene,options={}) {
  const w=options.width||1040,h=options.height||360,open=isOpen(scene),cols=scene.columns;
  const left=60,right=w-(open?145:60),top=72,base=h-(options.showRecord?105:80);
  const xs=cols.map(c=>Number(c.x)),minX=Math.min(...xs),maxX=Math.max(...xs);
  const step=cols.length>1?(right-left)/(maxX-minX):0;
  const maxY=Math.max(1,...scene.points.map(p=>p.y));
  const scaleY=(base-top-44)/maxY;
  const map=p=>[cols.length>1?left+(p.x-minX)*step:w/2,base-p.y*scaleY];
  const arrowId='probe_'+scene.id.replace(/[^a-zA-Z0-9]/g,'_');
  let b=arrowDefinition(arrowId);
  b+=svgText(18,25,options.heading||titleFor(scene),20,INK,'start','bold');
  b+=svgText(18,48,`Column headers are A-labels: ${isComposite(scene)?'q(r(b))':'f(b)'}. Points are B-states.`,14,MUTED);
  const frameLeft=left-28,frameRight=right+28,frameTop=61,frameBottom=base+45;
  if(open) {
    b+=svgLine(frameLeft,frameTop,frameLeft,frameBottom,RULE,1.4)+svgLine(frameLeft,frameTop,frameRight,frameTop,RULE,1.4)+svgLine(frameLeft,frameBottom,frameRight,frameBottom,RULE,1.4);
    b+=svgLine(frameRight,frameTop,w-24,frameTop,RULE,1.4,'5 4')+svgLine(frameRight,frameBottom,w-24,frameBottom,RULE,1.4,'5 4');
    b+=svgText(w-106,base-20,'continues',14,MUTED,'middle');
    b+=svgText(w-106,base+3,'a ≥ '+(maxX+1),15,MUTED,'middle');
  } else b+=`<rect x="${frameLeft}" y="${frameTop}" width="${frameRight-frameLeft}" height="${frameBottom-frameTop}" rx="6" fill="none" stroke="${RULE}" stroke-width="1.4"/>`;
  b+=svgLine(frameLeft+5,base,frameRight-5,base,RULE,1,'4 4');
  for(const c of cols) {
    const [x]=map({x:c.x,y:0});
    b+=svgLine(x,top+24,x,base-12,'#e1e8ec',1.2);
    b+=svgText(x,top+13,`a = ${c.id}`,16,INK,'middle','bold');
  }
  if(options.trace) b+=drawTrail(map,options.trace,options.progress||0,arrowId);
  for(const point of scene.points) {
    const [x,y]=map(point);
    b+=selectionMark(x,y,point.id,Boolean(point.selected),'b');
  }
  if(options.trace) b+=drawProbe(map,interpolateTrace(options.trace,options.progress||0).position);
  if(options.showRecord&&options.trace) b+=svgText(18,h-36,'Probe labels: '+traceText(options.trace,Math.min(options.trace.length-1,Math.floor(options.progress||0))),15,INK);
  b+=svgText(18,h-12,open?'Open continuation; no finite capacity is asserted.':`Complete finite census: ${scene.census.index_count} A-labels and ${scene.census.state_count} B-states.`,14,MUTED);
  return wrapSvg(w,h,b,'Native fibre marks and a separate movable probe');
}

function cycleSvg(scene,options={}) {
  const w=options.width||620,h=options.height||430,margin=95,top=90,bottom=h-60;
  const minX=Math.min(...scene.points.map(p=>p.x)),maxX=Math.max(...scene.points.map(p=>p.x));
  const minY=Math.min(...scene.points.map(p=>p.y)),maxY=Math.max(...scene.points.map(p=>p.y));
  const map=p=>[margin+(p.x-minX)*(w-2*margin)/(maxX-minX||1),bottom-(p.y-minY)*(bottom-top)/(maxY-minY||1)];
  const arrowId='probe_'+scene.id.replace(/[^a-zA-Z0-9]/g,'_');
  let b=arrowDefinition(arrowId)+svgText(20,28,options.heading||titleFor(scene),20,INK,'start','bold');
  b+=svgText(20,53,'Native marks stay fixed. The outlined probe moves.',14,MUTED);
  if(scene.points.length===3) {
    const ps=scene.points.map(map);
    b+=`<path d="M ${ps.map(p=>p.map(num).join(' ')).join(' L ')} Z" fill="none" stroke="#d8e1e6" stroke-width="1.3"/>`;
  }
  if(options.trace) b+=drawTrail(map,options.trace,options.progress||0,arrowId);
  for(const point of scene.points) {
    const [x,y]=map(point);
    b+=selectionMark(x,y,point.id,false,'');
  }
  if(options.trace) b+=drawProbe(map,interpolateTrace(options.trace,options.progress||0).position);
  return wrapSvg(w,h,b,'Three fixed native values and a cursor driven by the supplied affine action');
}

function sourceText(scene) {
  const n=scene.native||{}, lines=[];
  if(isSplit(scene)) {
    if(isOpen(scene)) {
      lines.push('A = B = natural numbers.','g(n) = n + 1.','f(n) = max(n − 1, 0).','Premise: f(g(a)) = a for every natural number a.','Shown columns are a = '+scene.columns.map(c=>c.id).join(', ')+'; every later column is still present in the native source.');
    } else {
      if(n.f_word) lines.push(`Column operation: ${Array.isArray(n.f_word)?n.f_word.join(' ∘ '):n.f_word}.`);
      if(n.g_word) lines.push(`Selected-point operation: ${Array.isArray(n.g_word)?n.g_word.join(' ∘ '):n.g_word}.`);
      if(n.f_table) lines.push('Source values of the column operation: '+JSON.stringify(n.f_table));
      if(n.g_table) lines.push('Source values of the selected-point operation: '+JSON.stringify(n.g_table));
      if(isComposite(scene)) {
        lines.push('Native set enumerations: '+JSON.stringify(n.source_sets));
        for(const [name,map] of Object.entries(n.source_maps||{})) lines.push(`${name}: ${map.domain} → ${map.codomain}; values ${JSON.stringify(map.values)}`);
        lines.push('Native premise: q(r(s(t(a)))) = a.');
      }
      lines.push(censusFor(scene));
    }
  } else {
    lines.push('Named native values: '+scene.points.map(p=>p.id).join(', ')+'.');
    const source=n.source_table||n.specimen;
    if(source) lines.push('Supplied native operation ρ: '+Object.entries(source).map(([a,z])=>`${a} → ${z}`).join('; ')+'.');
    const constraint=n.constraints&&n.constraints.fixed_point_count;
    if(constraint) lines.push('Native premise: ρ is a permutation with '+(constraint.relation==='eq'?'exactly ':'at most ')+constraint.value+' fixed native value'+(constraint.value===1?'':'s')+'.');
  }
  if(Array.isArray(scene.premises)) lines.push(...scene.premises.filter(p=>!p.startsWith('Native fixed-point condition:')&&!(isComposite(scene)&&p.includes('applying g and then f'))));
  return [...new Set(lines)].join('\n');
}
function traceText(trace,completed) { return trace.slice(0,completed+1).map((p,i)=>`${i}: ${p.id}`).join('  →  '); }
function sceneGroups(data) {
  const list=data.scenarios;
  return {split:list.filter(s=>isSplit(s)&&!isComposite(s)),composite:list.filter(s=>isSplit(s)&&isComposite(s)),cycle:list.filter(s=>!isSplit(s))};
}
function defaultStart(scene) {
  if(isComposite(scene)) {
    const extra=scene.points.find(p=>!p.selected);
    if(extra) return extra.id;
  }
  if(scene.points.some(p=>sid(p.id)==='cedar')) return 'cedar';
  if(scene.points.some(p=>sid(p.id)==='0')) return 0;
  return scene.points[0].id;
}
function stripSvg(svg) { return svg.replace(/^<svg[^>]*>/,'').replace(/<\/svg>$/,''); }

function mainFigure(data) {
  const scenes=sceneGroups(data).split;
  const equal=scenes.find(s=>!isOpen(s)&&s.census.state_count===s.census.index_count);
  const unequal=scenes.find(s=>!isOpen(s)&&s.census.state_count!==s.census.index_count);
  const infinite=scenes.find(isOpen);
  if(!equal||!unequal||!infinite) throw Error('The three native split scenarios are required.');
  const W=1480,H=1190;
  let b=svgText(34,43,'Q182 · Read the native marks; move a separate probe',28,INK,'start','bold');
  b+=svgText(34,75,'★ identifies g(a). Every point in a column has f-value a. The premise is f(g(a)) = a.',18,MUTED);
  b+=svgText(34,105,'Read f first, then select g in that column. Compare the starting and finishing native labels.',18,MUTED);
  let tr=trajectory(equal,defaultStart(equal),1);
  b+=`<g transform="translate(20,125)">${stripSvg(splitSvg(equal,{width:1440,height:330,trace:tr,progress:1,showRecord:true,heading:'1 · Closed finite census'}))}</g>`;
  b+=svgLine(30,480,1450,480,RULE,1.3);
  tr=trajectory(unequal,defaultStart(unequal),1);
  b+=`<g transform="translate(20,500)">${stripSvg(splitSvg(unequal,{width:700,height:425,trace:tr,progress:1,showRecord:true,heading:'2 · Unequal finite census'}))}</g>`;
  tr=trajectory(infinite,defaultStart(infinite),1);
  b+=`<g transform="translate(760,500)">${stripSvg(splitSvg(infinite,{width:700,height:425,trace:tr,progress:1,showRecord:true,heading:'3 · Natural-number continuation'}))}</g>`;
  b+=svgText(38,966,'Left source: A = {0,1,2}; B = {0,1,2,3,4}.',16,MUTED);
  b+=svgText(38,993,'Right source: g(n) = n + 1; f(n) = max(n − 1,0).',16,MUTED);
  b+=svgText(38,1033,'For each picture: compare the two census roles, inspect any unstarred marks, and read the probe result.',18,INK);
  b+=svgText(38,1063,'For a second question, repeat the same probe operation and compare its first and second destinations.',18,INK);
  b+=svgText(38,1110,'The outlined circle is the probe. Native point labels and starred selections do not move.',16,MUTED);
  b+=svgText(38,1140,'The right-hand continuation is open: the displayed prefix is not an exhaustive list of natural numbers.',16,MUTED);
  return wrapSvg(W,H,b,'Finite and infinite native fibre evidence without a producer verdict');
}

function permutationFigure(data) {
  const scenes=sceneGroups(data).cycle;
  if(scenes.length<2) throw Error('Both independently specified permutation scenarios are required.');
  const W=1440,H=900;
  let b=svgText(34,43,'Independent input · nine applications on three named values',28,INK,'start','bold');
  b+=svgText(34,77,'S = {cedar, fern, moss}; these three labels exhaust S. In both panels, ρ: S → S is a bijection.',18,MUTED);
  b+=svgText(34,109,'Question: do nine applications return every named native value to its starting label?',18,INK);
  scenes.slice(0,2).forEach((scene,i)=>{
    const x=20+i*710,tr=trajectory(scene,defaultStart(scene),9);
    b+=`<g transform="translate(${x},135)">${stripSvg(cycleSvg(scene,{width:690,height:445,trace:tr,progress:9,heading:i===0?'Native premise: no fixed value':'Changed premise: at most one fixed value'}))}</g>`;
    b+=svgText(x+24,613,'Probe record, starting at cedar:',16,INK,'start','bold');
    for(let j=0;j<4;j++) {
      const start=j*3,end=Math.min(start+3,tr.length);
      if(start<tr.length) b+=svgText(x+24,642+j*28,tr.slice(start,end).map((p,k)=>`${start+k}: ${p.id}`).join('   →   '),16,MUTED);
    }
    const source=scene.native.source_table||scene.native.specimen;
    if(source) b+=svgText(x+24,786,'Native operation: '+(Array.isArray(source)?source.join(', '):Object.entries(source).map(([a,z])=>`${a} → ${z}`).join('; ')),14,MUTED);
  });
  b+=svgLine(720,150,720,807,RULE,1.2);
  b+=svgText(34,848,'Use the supplied native operation and the visible probe trace; no truth verdict is printed.',16,MUTED);
  return wrapSvg(W,H,b,'The same affine frame with two independently specified native operations and nine-step probe records');
}

function compositeFigure(data) {
  const scenes=sceneGroups(data).composite;
  if(scenes.length<2) return null;
  const W=1440,H=720;
  let b=svgText(34,43,'Independent composite input · read r, then q, then t, then s',27,INK,'start','bold');
  b+=svgText(34,77,'Source premise: q(r(s(t(a)))) = a. Column header: q(r(b)). Starred state: s(t(a)).',18,MUTED);
  b+=svgText(34,109,'Question: compare the starting and finishing B-state labels.',18,INK);
  scenes.slice(0,2).forEach((scene,i)=>{
    const tr=trajectory(scene,defaultStart(scene),1);
    b+=`<g transform="translate(${20+i*710},140)">${stripSvg(splitSvg(scene,{width:690,height:425,trace:tr,progress:1,heading:i===0?'Original finite census':'One B-state added'}))}</g>`;
    b+=svgText(44+i*710,610,'Probe record: '+traceText(tr,1),17,INK);
  });
  b+=svgText(34,674,'The source words determine the column and star roles; no elementary generator is assigned a geometric move.',16,MUTED);
  return wrapSvg(W,H,b,'A typed composite source and its changed finite census');
}

function initialize(data) {
  const groups=sceneGroups(data), controllers=[];
  function mount(prefix,scenes,kind) {
    const el=id=>document.getElementById(prefix+'-'+id),section=document.getElementById(prefix+'-section');
    if(!scenes.length) { section.hidden=true; return; }
    el('scene').innerHTML=scenes.map((s,i)=>`<option value="${i}">${esc(titleFor(s))}</option>`).join('');
    let scene=scenes[0],selected=defaultStart(scene),trace=trajectory(scene,selected,0),progress=0,playing=false,startTime=null,frame=null;
    function stop() {playing=false;if(frame!==null)cancelAnimationFrame(frame);frame=null;startTime=null;el('run').textContent=kind==='cycle'?'Apply native operation':'Read column, then star';}
    function render() {
      const renderer=kind==='cycle'?cycleSvg:splitSvg;
      el('figure').innerHTML=renderer(scene,{trace,progress});
      el('record').textContent=traceText(trace,Math.min(trace.length-1,Math.floor(progress)));
      el('census').textContent=censusFor(scene);
      el('source').textContent=sourceText(scene);
      const count=Number(el('count').value);
      el('question').textContent=kind==='cycle'?`Apply ρ ${count} time${count===1?'':'s'} to the selected state; compare the first and last labels.`:
        count===1?`Read the selected B-state's ${fName(scene)}-value; then choose ${gName(scene)} at that A-label. Compare the first and last B-labels.`:
        `Perform the same ${fName(scene)}-then-${gName(scene)} reading twice. Compare the first and second destinations.`;
    }
    function reset() {stop();trace=trajectory(scene,selected,0);progress=0;render();}
    function selectState(id) { selected=lookupPoint(scene,id).id;el('state').value=sid(selected);reset(); }
    function selectScene() {
      scene=scenes[Number(el('scene').value)||0];selected=defaultStart(scene);
      el('state').innerHTML=scene.points.map(p=>`<option value="${esc(p.id)}">${esc(p.id)}</option>`).join('');
      el('state').value=sid(selected);reset();
    }
    function tick(now) {
      if(!playing)return;
      if(startTime===null)startTime=now;
      const total=trace.length-1;
      progress=Math.min(total,(now-startTime)/650);
      render();
      if(progress>=total){stop();render();}else frame=requestAnimationFrame(tick);
    }
    el('run').addEventListener('click',()=>{
      if(playing){stop();return;}
      trace=trajectory(scene,selected,Number(el('count').value));progress=0;playing=true;startTime=null;
      el('run').textContent='Pause probe';render();frame=requestAnimationFrame(tick);
    });
    el('reset').addEventListener('click',reset);
    el('state').addEventListener('change',()=>selectState(el('state').value));
    el('scene').addEventListener('change',selectScene);
    el('count').addEventListener('change',reset);
    el('figure').addEventListener('click',event=>{
      const mark=event.target.closest('[data-state]');if(mark)selectState(mark.getAttribute('data-state'));
    });
    el('figure').addEventListener('keydown',event=>{
      if(event.key==='Enter'||event.key===' ') {
        const mark=event.target.closest('[data-state]');
        if(mark){event.preventDefault();selectState(mark.getAttribute('data-state'));}
      }
    });
    selectScene(); controllers.push({stop});
  }
  mount('split',groups.split,'split');
  mount('composite',groups.composite,'split');
  mount('cycle',groups.cycle,'cycle');
  document.addEventListener('visibilitychange',()=>{if(document.hidden)controllers.forEach(c=>c.stop());});
}

if(typeof module!=='undefined') module.exports={affine,identify,trajectory,interpolateTrace,isSplit,isComposite,sceneGroups,defaultStart,splitSvg,cycleSvg,mainFigure,permutationFigure,compositeFigure,sourceText,traceText,initialize};
if(typeof window!=='undefined'&&window.Q182_READER_DATA&&typeof document!=='undefined') initialize(window.Q182_READER_DATA);
