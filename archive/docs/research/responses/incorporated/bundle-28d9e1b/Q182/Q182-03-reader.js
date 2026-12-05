'use strict';

/* The reader consumes native data and complete semantic certificates.
   It does not evaluate a global verdict or replay a producer search trace. */
const INK='#1e313b', MUTED='#536b78', LINE='#c5d2da', LIGHT='#edf2f5', PAPER='#ffffff';
const esc=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[c]));
const nn=v=>Number(Number(v).toFixed(4));
const text=(x,y,value,size=16,fill=INK,anchor='start',weight='normal')=>`<text x="${nn(x)}" y="${nn(y)}" font-family="Arial, sans-serif" font-size="${size}" fill="${fill}" text-anchor="${anchor}" font-weight="${weight}">${esc(value)}</text>`;
const line=(x1,y1,x2,y2,stroke=LINE,width=1,dash='')=>`<line x1="${nn(x1)}" y1="${nn(y1)}" x2="${nn(x2)}" y2="${nn(y2)}" stroke="${stroke}" stroke-width="${width}"${dash?` stroke-dasharray="${dash}"`:''}/>`;
const rect=(x,y,w,h,fill=PAPER,stroke=LINE,width=1)=>`<rect x="${nn(x)}" y="${nn(y)}" width="${nn(w)}" height="${nn(h)}" fill="${fill}" stroke="${stroke}" stroke-width="${width}"/>`;
const sid=x=>String(x);
function wrapSvg(width,height,body,title) {return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" role="img" aria-label="${esc(title)}"><rect width="${width}" height="${height}" fill="${PAPER}"/>${body}</svg>`;}
function superscript(n) {const chars={'0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹','-':'⁻'};return String(n).split('').map(c=>chars[c]||c).join('');}
function formulaText(f,variable='x') {
  if(!f)throw Error('A reader witness predicate is required.');
  if(f.kind==='returns')return `p${superscript(f.exponent)}(${variable}) = ${variable}`;
  if(f.kind==='not')return 'not ('+formulaText(f.arg||f.args[0],variable)+')';
  if(f.kind==='and'||f.kind==='or')return f.args.map(a=>'('+formulaText(a,variable)+')').join(f.kind==='and'?' and ':' or ');
  if(f.kind==='true'||f.kind==='false')return f.kind;
  throw Error('Unsupported witness predicate in reader.');
}
function scenes(data) {return data.scenes||data.scenarios;}
function formula(scene) {return scene.witness_formula||scene.predicate||scene.scope.target.witness;}
function laws(scene) {return scene.scope.power_laws;}
function lawText(scene) {return laws(scene).map(k=>'p'+superscript(k)+' = identity').join(' and ');}
function badLengths(scene) {return scene.palette.filter(p=>!p.good).map(p=>p.length).sort((a,b)=>a-b);}
function goodLengths(scene) {return scene.palette.filter(p=>p.good).map(p=>p.length).sort((a,b)=>a-b);}
function allLengths(scene) {return scene.palette.map(p=>p.length).sort((a,b)=>a-b);}
function witnessLabels(scene) {return scene.specimen.witnesses;}
function caseById(data,id) {const found=scenes(data).find(s=>s.id===id);if(!found)throw Error('Missing reader scene '+id);return found;}
function mainScenes(data) {return ['return_two','return_two_one_law','return_two_alternative_law'].map(id=>caseById(data,id));}

function unitStrip(x,y,count,options={}) {
  if(!Number.isInteger(count)||count<0)throw Error('A segment length must be a nonnegative integer.');
  const unit=options.unit||26,h=options.height||25,cut=options.cut||0,labels=options.labels||null,witness=new Set((options.witnesses||[]).map(sid));
  let b=`<g data-unit-strip="${count}" data-unit-pixels="${unit}" data-strip-width="${count*unit}"${options.role?` data-strip-role="${esc(options.role)}"`:''}>`;
  for(let j=0;j<count;j++) {
    const fill=j<cut?LIGHT:(options.fill||PAPER);
    b+=rect(x+j*unit,y,unit,h,fill,LINE,1);
    if(labels)b+=text(x+(j+.5)*unit,y+h*.71,labels[j],Math.min(14,unit*.57),INK,'middle');
    if(labels&&witness.has(sid(labels[j])))b+=text(x+(j+.5)*unit,y-6,'★',14,INK,'middle');
  }
  if(count>0)b+=rect(x,y,count*unit,h,'none',INK,1.2);
  if(cut>0&&cut<count)b+=line(x+cut*unit,y-1,x+cut*unit,y+h+1,INK,2.1);
  if(options.group&&count)for(let k=options.group;k<count;k+=options.group)b+=line(x+k*unit,y-2,x+k*unit,y+h+2,INK,2.1);
  if(count===0)b+=line(x,y-3,x,y+h+3,INK,1.5);
  return b+'</g>';
}

function specimenBlock(scene,x,y,width,options={}) {
  const unit=options.unit||30,h=26,gap=32,spec=options.specimen||scene.specimen;
  let b=text(x,y,options.title||'The same native specimen is used in all three scope panels.',21,INK,'start','bold');
  b+=text(x,y+28,options.caption||`${scene.n} native state labels; the enumeration is complete. Read each segment rightward, then last-to-first.`,15,MUTED);
  let at=x,top=y+83;
  for(const cycle of spec.cycles) {
    const labels=cycle.labels,d=cycle.length;
    if(at+d*unit>x+width){at=x;top+=100;}
    b+=text(at+d*unit/2,top-27,'length '+d,14,MUTED,'middle');
    b+=unitStrip(at,top,d,{unit,height:h,labels,witnesses:spec.witnesses||[],role:'native-specimen'});
    b+=text(at+d*unit/2,top+h+22,`${labels[d-1]} → ${labels[0]}`,13,MUTED,'middle');
    at+=d*unit+gap;
  }
  b+=text(x,top+h+54,'★ marks every supplied state satisfying '+formulaText(formula(scene))+'.',15,MUTED);
  return {svg:b,height:top-y+h+72};
}

function paletteBlock(scene,x,y,width,unit=26) {
  let b=text(x,y,'Complete lawful length palette',18,INK,'start','bold');
  b+=text(x,y+25,`Test all lengths 1 through ${scene.n}; retain divisors of every power law.`,13,MUTED);
  const used=new Set(scene.specimen.cycles.map(c=>c.length));
  let row=y+47;
  for(const item of [...scene.palette].sort((a,b)=>a.length-b.length)) {
    b+=text(x,row+18,item.good?'★':'○',18,INK);
    b+=text(x+28,row+18,String(item.length),15,INK,'end','bold');
    b+=unitStrip(x+42,row,item.length,{unit,height:24,role:'palette'});
    if(!used.has(item.length))b+=text(x+42+item.length*unit+10,row+17,'absent above',12,MUTED);
    row+=35;
  }
  b+=text(x,row+9,'★ satisfies the state predicate.  ○ does not.',13,MUTED);
  b+=text(x,row+31,'Use only ○ lengths in the witness-free packing below.',13,MUTED);
  return {svg:b,height:row-y+52};
}

function residualRows(scene) {
  const nodes=scene.residual.nodes.map(n=>typeof n==='number'?n:n.remainder).sort((a,b)=>b-a);
  return nodes.map(remainder=>({remainder,edges:scene.residual.edges.filter(e=>e.from===remainder).sort((a,b)=>a.length-b.length)}));
}
function residualBlock(scene,x,y,width,unit=26,options={}) {
  let b=text(x,y,'All remaining choices',18,INK,'start','bold');
  b+=text(x,y+25,`Start at R${scene.n}. Gray prefix = next segment; white suffix = remainder.`,13,MUTED);
  b+=text(x,y+46,'Each arrow names the row to read next. Every fitting ○ length is shown.',13,MUTED);
  let row=y+68;
  const barX=x+53,targetX=x+53+scene.n*unit+14;
  for(const node of residualRows(scene)) {
    const count=Math.max(1,node.edges.length),groupHeight=count*51+12;
    b+=`<g data-residual="${node.remainder}">`;
    if(options.active===node.remainder)b+=rect(x-8,row-6,width+12,groupHeight,'#f5f8fa',LINE,1.2);
    b+=text(x,row+34,'R'+node.remainder,16,INK,'start','bold');
    if(node.edges.length) {
      if(node.edges.length>1) {
        b+=line(x+43,row+18,x+43,row+(node.edges.length-1)*51+43,LINE,1.2);
        b+=line(x+43,row+18,barX-4,row+18,LINE,1.2);
        b+=line(x+43,row+(node.edges.length-1)*51+43,barX-4,row+(node.edges.length-1)*51+43,LINE,1.2);
      }
      for(let j=0;j<node.edges.length;j++) {
        const edge=node.edges[j],yy=row+j*51;
        b+=`<g data-residual-edge="${edge.from},${edge.to},${edge.length}">`;
        b+=text(barX+edge.length*unit/2,yy+12,'take '+edge.length,12,MUTED,'middle');
        if(edge.to)b+=text(barX+(edge.length+edge.to/2)*unit,yy+12,String(edge.to)+' left',12,MUTED,'middle');
        b+=unitStrip(barX,yy+19,node.remainder,{unit,height:24,cut:edge.length,role:'residual-cut'});
        b+=text(targetX,yy+37,'→ R'+edge.to,15,INK);
        b+='</g>';
      }
    } else {
      b+=unitStrip(barX,row+19,node.remainder,{unit,height:24,role:'terminal-remainder'});
      b+=text(barX+node.remainder*unit+12,row+36,node.remainder===0?'0 units remain':'no ○ length fits',13,MUTED);
    }
    b+='</g>';row+=groupHeight;
  }
  return {svg:b,height:row-y+10};
}

function modularBlock(scene,x,y,width,unit=26) {
  const m=scene.selected_certificate.modulus;
  let b=text(x,y,'Group the exact unit lengths',18,INK,'start','bold');
  b+=text(x,y+26,'Heavy divisions mark groups of '+m+' units.',14,MUTED);
  let row=y+48;
  for(const d of badLengths(scene)) {
    b+=text(x,row+18,'○ '+d,15,INK);
    b+=unitStrip(x+48,row,d,{unit,height:25,group:m,role:'modular-permitted'});row+=44;
  }
  b+=text(x,row+10,'The required population:',14,MUTED);row+=27;
  b+=unitStrip(x+48,row,scene.n,{unit,height:25,group:m,role:'modular-total'});
  const residue=scene.selected_certificate.total_residue;
  if(residue)b+=text(x+48+(scene.n-residue/2)*unit,row+49,residue+' unit'+(residue===1?'':'s'),13,INK,'middle');
  b+=text(x,row+77,'Compare every ○ row with the full population strip.',14,MUTED);
  return {svg:b,height:row-y+103};
}

function packingBlock(scene,assembly,x,y,width,unit=26,options={}) {
  let b=text(x,y,options.title||'An additional operation allowed by this scope',18,INK,'start','bold');
  b+=text(x,y+27,'Each segment closes last-to-first; adjacent segments remain distinct.',13,MUTED);
  const cycles=assembly.cycles,labels=cycles.flatMap(c=>c.labels),counts=cycles.map(c=>c.length);
  b+=unitStrip(x,y+74,scene.n,{unit,height:28,labels,role:'complete-native-assembly'});
  let start=0;
  for(const cycle of cycles) {
    const mid=x+(start+cycle.length/2)*unit;
    b+=text(mid,y+58,'length '+cycle.length,13,INK,'middle');
    if(start)b+=line(x+start*unit,y+72,x+start*unit,y+104,INK,3);
    b+=text(mid,y+127,`${cycle.labels[cycle.length-1]} → ${cycle.labels[0]}`,12,MUTED,'middle');
    start+=cycle.length;
  }
  b+=text(x,y+165,counts.join(' + ')+' = '+scene.n+' units, with no gap or overlap.',15,INK);
  b+=text(x,y+194,'Read each segment against the palette and the original two power laws.',13,MUTED);
  return {svg:b,height:228};
}

function certificateBlock(scene,x,y,width,unit=26,options={}) {
  if(options.useAdditional&&scene.additional_model)return packingBlock(scene,scene.additional_model,x,y,width,unit);
  if(scene.selected_certificate.kind==='modular')return modularBlock(scene,x,y,width,unit);
  return residualBlock(scene,x,y,width,unit,options);
}

function scopePanel(scene,index,x,y,width,options={}) {
  const unit=options.unit||26;
  let b=text(x,y,'Scope '+String.fromCharCode(65+index),22,INK,'start','bold');
  b+=text(x,y+30,lawText(scene),18,INK);
  b+=text(x,y+56,'Required state: '+formulaText(formula(scene)),14,MUTED);
  const palette=paletteBlock(scene,x,y+93,width,unit);b+=palette.svg;
  const top=y+93+palette.height+19;
  const certificate=certificateBlock(scene,x,top,width,unit,{useAdditional:options.useAdditional,active:options.active});b+=certificate.svg;
  return {svg:b,height:top-y+certificate.height};
}

function mainFigure(data) {
  const items=mainScenes(data),W=1810,panelW=550,step=590,unit=26;
  const source=items[0].specimen;
  for(const s of items)if(JSON.stringify(s.specimen.successor)!==JSON.stringify(source.successor))throw Error('The three controlled scopes must retain the same native specimen.');
  let b=text(30,42,'Q182 · What makes a required state unavoidable?',28,INK,'start','bold');
  b+=text(30,75,`Question: in every lawful operation on ${items[0].n} states, must some x satisfy ${formulaText(formula(items[0]))}?`,19,INK);
  const sample=specimenBlock(items[0],30,120,W-60,{unit:30});b+=sample.svg;
  const top=120+sample.height+26;
  b+=line(28,top-28,W-28,top-28,LINE,1.3);
  let maxH=0;
  items.forEach((s,i)=>{const panel=scopePanel(s,i,30+i*step,top,panelW,{unit,useAdditional:i===1});b+=panel.svg;maxH=Math.max(maxH,panel.height);});
  const footer=top+maxH+25;
  for(let i=1;i<3;i++)b+=line(10+i*step,top-5,10+i*step,footer-30,LINE,1.1);
  b+=text(30,footer,'Reading convention: one unit denotes one distinct state. A d-unit segment closes after d applications of p.',16,MUTED);
  b+=text(30,footer+28,`Every lawful operation uses lengths from its complete palette and has exactly ${items[0].n} units. Multiplicities and native labels may vary.`,16,MUTED);
  b+=text(30,footer+56,'An operation avoiding the required state uses only ○ lengths. Whole-segment display order and the chosen first label add no law.',16,MUTED);
  b+=text(30,footer+84,'Unlabelled units count states in a possible operation; this assembly does not change the specimen printed above.',16,MUTED);
  return wrapSvg(W,footer+112,b,'One fixed native specimen, three complete native length palettes, and exact witness-free assembly readings');
}

function coreFigure(data) {
  const scene=caseById(data,'return_two'),W=740;
  let b=text(24,37,'Q182 · Complete base-scope reading',25,INK,'start','bold');
  b+=text(24,69,`For every p in Scope A on ${scene.n} states, must some x satisfy ${formulaText(formula(scene))}?`,16,INK);
  const sample=specimenBlock(scene,24,109,W-48,{unit:27,title:'Supplied operation',caption:`${scene.n} distinct labels, all shown. Read rightward, then last-to-first.`});
  b+=sample.svg;
  const top=109+sample.height+24;
  b+=line(24,top-18,W-24,top-18,LINE,1.2);
  const panel=scopePanel(scene,0,24,top,W-48,{unit:27,useAdditional:false});b+=panel.svg;
  const footer=top+panel.height+24;
  b+=text(24,footer,'One unit denotes one distinct state. Every lawful operation uses',14,MUTED);
  b+=text(24,footer+24,`only lengths from its complete palette and has exactly ${scene.n} units.`,14,MUTED);
  b+=text(24,footer+48,'An operation avoiding the required state uses only ○ lengths.',14,MUTED);
  b+=text(24,footer+72,'Unlabelled units describe a possible operation; the specimen is unchanged.',14,MUTED);
  return wrapSvg(W,footer+100,b,'The complete original-scope argument with the supplied native operation, full length palette and every residual cut');
}

function witnessFigure(data) {
  const base=caseById(data,'return_two'),fresh=caseById(data,'return_two_fresh_case');
  const r7=caseById(data,'two_separate_witnesses__witness_2'),joint=caseById(data,'one_joint_witness');
  const W=1550;
  let b=text(30,42,'Q182 · The witness may change; two witnesses need not be one',27,INK,'start','bold');
  b+=text(30,75,'All specimens here have 13 states and obey p⁸⁴ = identity and p¹⁴⁰ = identity.',18,MUTED);
  const old=specimenBlock(base,30,120,W-60,{unit:32,title:'Original supplied operation · requested return after two applications'});b+=old.svg;
  const nextTop=120+old.height+22;
  b+=line(30,nextTop-23,W-30,nextTop-23,LINE,1.2);
  const next=specimenBlock(fresh,30,nextTop,W-60,{unit:32,title:'Fresh supplied operation · the same requested return'});b+=next.svg;
  const tableTop=nextTop+next.height+24;
  b+=line(30,tableTop-24,W-30,tableTop-24,LINE,1.2);
  b+=text(30,tableTop,'Return tests on the complete original specimen',21,INK,'start','bold');
  const rows=[['p²(x) = x',witnessLabels(base)],['p⁷(x) = x',witnessLabels(r7)],['p²(x) = x and p⁷(x) = x',witnessLabels(joint)]];
  rows.forEach(([predicate,labels],i)=>{
    const yy=tableTop+50+i*54;
    b+=text(30,yy,predicate,17,INK);
    b+=text(435,yy,'Native labels: '+(labels.length?labels.join(', '):'∅'),17,INK);
  });
  b+=text(30,tableTop+222,'Read “there exists x … and there exists y …” using two rows; read a common-witness claim using their intersection.',16,MUTED);
  b+=text(30,tableTop+251,'The stars mark the entire native witness set. A preferred state label is not supplied by the scope laws.',16,MUTED);
  const modTop=tableTop+303;
  const mod=modularBlock(r7,30,modTop,W-60,30);b+=mod.svg;
  b+=text(650,modTop+1,'Witness-free lengths for the return-seven question',18,INK,'start','bold');
  b+=text(650,modTop+30,'Compare the two permitted strips with the odd total.',15,MUTED);
  b+=text(650,modTop+59,'This asks for a separate state; it does not pick a return-two state.',15,MUTED);
  b+=text(650,modTop+92,'Complete lawful lengths: '+allLengths(r7).join(', ')+'.',15,MUTED);
  b+=text(650,modTop+121,'The return-seven predicate holds on lengths '+goodLengths(r7).join(', ')+'.',15,MUTED);
  return wrapSvg(W,modTop+mod.height+25,b,'Two lawful native operations with different witness sets and distinct separate and common witness readings');
}

function sourceText(scene) {
  return 'Exhaustive native labels: '+scene.specimen.labels.join(', ')+'.\n'+
    'Power laws: '+lawText(scene)+'.\nRequired state predicate: '+formulaText(formula(scene))+'.\n'+
    'Supplied operation p: '+Object.entries(scene.specimen.source_table).map(([a,z])=>a+' → '+z).join('; ')+'.';
}

function packingState(scene,chosen) {
  const bad=badLengths(scene),allowed=new Set(bad);
  let remaining=scene.n;
  for(const d of chosen){if(!allowed.has(d)||d>remaining)throw Error('The chosen segment is not a fitting witness-free length.');remaining-=d;}
  return {remaining,chosen:[...chosen],available:bad.filter(d=>d<=remaining)};
}
function packingSvg(scene,chosen,width=1050) {
  const state=packingState(scene,chosen),unit=Math.min(48,(width-70)/scene.n),h=180;
  let b=text(25,29,'Your assembly · each chosen segment must use a ○ length',19,INK,'start','bold');
  b+=unitStrip(25,75,scene.n,{unit,height:29,cut:scene.n-state.remaining,role:'interactive-population'});
  let taken=0;
  for(const d of chosen){b+=text(25+(taken+d/2)*unit,62,String(d),15,INK,'middle');taken+=d;b+=line(25+taken*unit,73,25+taken*unit,106,INK,2.2);}
  if(state.remaining)b+=text(25+(taken+state.remaining/2)*unit,126,state.remaining+' unfilled unit'+(state.remaining===1?'':'s'),15,MUTED,'middle');
  b+=text(25,159,`${chosen.length?chosen.join(' + '):'No segment chosen'}; remainder R${state.remaining}.`,16,INK);
  return wrapSvg(width,h,b,'An exact segment assembly selected by the reader');
}

function initialize(data) {
  const items=mainScenes(data);const el=id=>document.getElementById(id);
  let scene=items[0],chosen=[];
  el('scope').innerHTML=items.map((s,i)=>`<option value="${i}">Scope ${String.fromCharCode(65+i)} · ${esc(lawText(s))}</option>`).join('');
  function render() {
    const state=packingState(scene,chosen);
    el('packing').innerHTML=packingSvg(scene,chosen);
    el('choices').innerHTML=badLengths(scene).map(d=>`<button type="button" data-length="${d}"${d>state.remaining?' disabled':''}>Take ${d} units</button>`).join('');
    el('remaining').textContent='Remainder: '+state.remaining+' units. Available lengths: '+(state.available.length?state.available.join(', '):'none fit')+'.';
    el('undo').disabled=chosen.length===0;
    const panel=scopePanel(scene,items.indexOf(scene),25,32,1000,{unit:37,useAdditional:false,active:state.remaining});
    el('certificate').innerHTML=wrapSvg(1050,panel.height+65,panel.svg,'All residual choices for the selected native scope');
    el('native').textContent=sourceText(scene);
  }
  el('scope').addEventListener('change',()=>{scene=items[Number(el('scope').value)||0];chosen=[];render();});
  el('choices').addEventListener('click',event=>{const button=event.target.closest('[data-length]');if(!button||button.disabled)return;const d=Number(button.getAttribute('data-length'));if(packingState(scene,chosen).available.includes(d)){chosen.push(d);render();}});
  el('undo').addEventListener('click',()=>{chosen.pop();render();});
  el('reset').addEventListener('click',()=>{chosen=[];render();});
  const sample=specimenBlock(items[0],25,32,1000,{unit:37});
  el('specimen').innerHTML=wrapSvg(1050,sample.height+65,sample.svg,'The unchanged exhaustive supplied native operation');
  render();
}

if(typeof module!=='undefined')module.exports={formulaText,formula,scenes,mainScenes,badLengths,goodLengths,allLengths,unitStrip,specimenBlock,paletteBlock,residualRows,residualBlock,modularBlock,packingBlock,scopePanel,mainFigure,coreFigure,witnessFigure,sourceText,packingState,packingSvg,initialize};
if(typeof window!=='undefined'&&window.Q182_READER_DATA&&typeof document!=='undefined')initialize(window.Q182_READER_DATA);
