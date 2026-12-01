/* Q75 exact offline explorer. Number conversion occurs only in SVG painting.
 * Public API: rat/str/cmp/add/sub/mul/div/snap, evaluate(scene,predicate),
 * decide(instance,candidate,epsilon,N), state, render.
 * Rationals are normalized {n: BigInt, d: BigInt}; N accepts an exact decimal
 * integer string or BigInt. Inputs used by decisions are never rounded. */
(function (global) {
  'use strict';
  const absInt = x => x < 0n ? -x : x;
  function gcd(a,b) { a=absInt(a);b=absInt(b);while(b){const c=a%b;a=b;b=c;}return a; }
  function fraction(n,d=1n) {
    if(d===0n)throw new Error('Rational denominator must be nonzero.');
    if(d<0n){n=-n;d=-d;}const g=gcd(n,d);return {n:n/g,d:d/g};
  }
  function rat(value) {
    if(typeof value==='number')throw new Error('Pass rational values as exact strings, not binary floating-point numbers.');
    if(value&&typeof value==='object'&&typeof value.n==='bigint'&&typeof value.d==='bigint')return fraction(value.n,value.d);
    if(typeof value==='bigint')return fraction(value);
    const s=String(value).trim();
    if(/^[+-]?\d+(?:\/\d+)?$/.test(s)){const p=s.split('/');return fraction(BigInt(p[0]),p.length===2?BigInt(p[1]):1n);}
    if(/^[+-]?\d+\.\d+$/.test(s)){const negative=s[0]==='-',u=s.replace(/^[+-]/,''),p=u.split('.'),d=10n**BigInt(p[1].length);return fraction((negative?-1n:1n)*BigInt(p[0]+p[1]),d);}
    throw new Error('Use an exact rational such as 1/64, an integer, or a finite decimal.');
  }
  const str=x=>{x=rat(x);return x.d===1n?String(x.n):String(x.n)+'/'+String(x.d);};
  function add(a,b){a=rat(a);b=rat(b);return fraction(a.n*b.d+b.n*a.d,a.d*b.d);}
  function sub(a,b){a=rat(a);b=rat(b);return fraction(a.n*b.d-b.n*a.d,a.d*b.d);}
  function mul(a,b){a=rat(a);b=rat(b);return fraction(a.n*b.n,a.d*b.d);}
  function div(a,b){a=rat(a);b=rat(b);return fraction(a.n*b.d,a.d*b.n);}
  function cmp(a,b){a=rat(a);b=rat(b);const n=a.n*b.d-b.n*a.d;return n<0n?-1:n>0n?1:0;}
  const neg=x=>{x=rat(x);return fraction(-x.n,x.d);};
  function floor(x){x=rat(x);const q=x.n/x.d;return x.n<0n&&x.n%x.d!==0n?q-1n:q;}
  function integerN(value){if(typeof value==='number')throw new Error('Pass grid resolution as an exact integer string or BigInt.');const s=String(value).trim();if(!/^\d+$/.test(s)||BigInt(s)<=0n)throw new Error('Display resolution N must be a positive integer.');return BigInt(s);}
  function snap(x,N){N=integerN(N);return fraction(floor(add(mul(x,N),'1/2')),N);}
  const pointEqual=(a,b)=>cmp(a[0],b[0])===0&&cmp(a[1],b[1])===0;
  const orient=(a,b,c)=>sub(mul(sub(b[0],a[0]),sub(c[1],a[1])),mul(sub(b[1],a[1]),sub(c[0],a[0])));
  const between=(x,a,b)=>cmp(x,cmp(a,b)<=0?a:b)>=0&&cmp(x,cmp(a,b)>=0?a:b)<=0;
  const onSegment=(p,a,b)=>cmp(orient(a,b,p),'0')===0&&between(p[0],a[0],b[0])&&between(p[1],a[1],b[1]);
  function segmentsMeet(a,b,c,d){
    const x=cmp(orient(a,b,c),'0'),y=cmp(orient(a,b,d),'0'),z=cmp(orient(c,d,a),'0'),w=cmp(orient(c,d,b),'0');
    return (x!==0&&y!==0&&x!==y&&z!==0&&w!==0&&z!==w)||(x===0&&onSegment(c,a,b))||(y===0&&onSegment(d,a,b))||(z===0&&onSegment(a,c,d))||(w===0&&onSegment(b,c,d));
  }
  function evaluate(scene,predicate){
    const points=new Map(scene.points.map(p=>[p.id,p.xy.map(rat)])),lines=new Map(scene.lines.map(l=>[l.id,l.abc.map(rat)]));
    function p(id){if(!points.has(id))throw new Error('Unknown point '+id);return points.get(id);}
    switch(predicate.kind){
      case 'line_side':{const q=p(predicate.point),l=lines.get(predicate.line);if(!l)throw new Error('Unknown line '+predicate.line);return cmp(mul(String(predicate.sign),add(add(mul(l[0],q[0]),mul(l[1],q[1])),l[2])),'0')>0;}
      case 'order':return cmp(p(predicate.left)[predicate.axis],p(predicate.right)[predicate.axis])<0;
      case 'orientation':return cmp(mul(String(predicate.sign),orient(...predicate.points.map(p))),'0')>0;
      case 'vertex_edge':return !onSegment(p(predicate.point),...predicate.edge.map(p));
      case 'edge_edge':return !segmentsMeet(...predicate.edges.flat().map(p));
      case 'd2':{const sites=predicate.sites.map(p);for(let i=0;i<sites.length;i++)for(let j=0;j<i;j++)if(pointEqual(sites[i],sites[j]))return false;return true;}
      default:throw new Error('Unknown predicate kind '+predicate.kind);
    }
  }
  function decide(instance,candidate,epsilon,N){
    if(!candidate.valid)throw new Error('The selected chart is not admitted.');
    epsilon=rat(epsilon);N=integerN(N);if(cmp(epsilon,'0')<0)throw new Error('Noise budget must be nonnegative.');
    const scene={points:candidate.points.map(p=>({id:p.id,xy:p.xy.map(x=>str(snap(x,N)))})),lines:candidate.lines};
    return {robust:cmp(epsilon,candidate.mu)<0,failed:instance.predicates.filter(p=>!evaluate(scene,p)).map(p=>p.id),gridCertified:cmp(fraction(1n,2n*N),candidate.mu)<0};
  }
  const api={rat,str,cmp,add,sub,mul,div,snap,evaluate,decide};global.Q75=api;
  if(!global.document)return;
  const $=id=>global.document.getElementById(id),payload=JSON.parse($('q75-data').textContent),systems=payload.systems;
  if(!systems.length)throw new Error('Explorer has no systems.');
  const escape=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const laws=['incidence','collinearity','convexity','face_lattice','affine_combination','segment_topology','order_x','orientation','euclidean_similarity','root_order','log_product'];
  const label=s=>String(s).replaceAll('_',' ');
  const state={system:systems[0].instance.id,chart:systems[0].report.best,N:'64',epsilon:'0',showNoise:true,showCells:true,showLabels:true,last:null};api.state=state;
  function current(){return systems.find(s=>s.instance.id===state.system);}
  function rawCandidate(s){
    const identity=s.instance.charts.find(c=>c.kind==='affine'&&cmp(c.matrix[0][0],'1')===0&&cmp(c.matrix[0][1],'0')===0&&cmp(c.matrix[1][0],'0')===0&&cmp(c.matrix[1][1],'1')===0&&c.offset.every(v=>cmp(v,'0')===0));
    return s.report.candidates.find(c=>c.valid&&identity&&c.id===identity.id)||s.report.candidates.find(c=>c.valid);
  }
  function selected(s){return s.report.candidates.find(c=>c.valid&&c.id===state.chart);}
  const option=(v,t,disabled=false)=>'<option value="'+escape(v)+'"'+(disabled?' disabled':'')+'>'+escape(t)+'</option>';
  function populateWorld(){const worlds=[...new Set(systems.map(s=>String(s.instance.world)))];$('world').innerHTML=worlds.map(w=>option(w,w)).join('');$('world').value=String(current().instance.world);}
  function populateSystems(world){const matches=systems.filter(s=>String(s.instance.world)===String(world));$('system').innerHTML=matches.map(s=>option(s.instance.id,s.instance.title)).join('');if(!matches.some(s=>s.instance.id===state.system))state.system=matches[0].instance.id;$('system').value=state.system;}
  function populateCharts(){const s=current();$('chart').innerHTML=s.report.candidates.map(c=>option(c.id,c.id+(c.id===s.report.best?' · maximum margin':'')+(!c.valid?' · rejected':''),!c.valid)).join('');if(!selected(s))state.chart=s.report.best;$('chart').value=state.chart;}
  function resetSystem(){const s=current();state.chart=s.report.best;const raw=rawCandidate(s),best=selected(s);state.epsilon=str(div(add(raw.mu,best.mu),'2'));$('epsilon').value=state.epsilon;populateCharts();render();}
  // Exact geometry used to construct SVG. Only sx/sy/paint convert to Number.
  const point=x=>x.map(rat),zero=rat('0'),one=rat('1');
  // Truncate only the painted coordinate to 1e-12 viewport units. Converting
  // numerator and denominator separately could produce Infinity / Infinity.
  // The paint-only cap also keeps arbitrarily large ambient squares finite.
  const paint=x=>{x=rat(x);const scaled=x.n*1000000000000n/x.d,cap=1000000000000000000n;return Number(scaled>cap?cap:scaled< -cap?-cap:scaled)/1000000000000;};
  const sx=x=>35+400*paint(x),sy=y=>435-400*paint(y);
  const fmt=x=>String(Math.round(x*1000)/1000);
  const svgPoint=p=>fmt(sx(p[0]))+','+fmt(sy(p[1]));
  function clip(poly,a,b){
    if(!poly.length)return poly;const result=[];
    const f=p=>sub(add(mul(a[0],p[0]),mul(a[1],p[1])),b);
    for(let i=0;i<poly.length;i++){const p=poly[i],q=poly[(i+1)%poly.length],fp=f(p),fq=f(q),pin=cmp(fp,zero)<=0,qin=cmp(fq,zero)<=0;if(pin)result.push(p);if(pin!==qin){const t=div(fp,sub(fp,fq));result.push([add(p[0],mul(t,sub(q[0],p[0]))),add(p[1],mul(t,sub(q[1],p[1])))]);}}
    return result;
  }
  function voronoi(sites){
    return sites.map(p=>{let poly=[point(['0','0']),point(['1','0']),point(['1','1']),point(['0','1'])];for(const q of sites){if(pointEqual(p,q))continue;const a=[sub(q[0],p[0]),sub(q[1],p[1])],b=div(sub(add(mul(q[0],q[0]),mul(q[1],q[1])),add(mul(p[0],p[0]),mul(p[1],p[1]))),'2');poly=clip(poly,a,b);}return poly;});
  }
  function lineSegment(abc){
    const [a,b,c]=abc.map(rat),result=[];function put(p){if(p.every(x=>cmp(x,zero)>=0&&cmp(x,one)<=0)&&!result.some(q=>pointEqual(p,q)))result.push(p);}
    if(cmp(b,zero)!==0){put([zero,div(neg(c),b)]);put([one,div(neg(add(a,c)),b)]);}
    if(cmp(a,zero)!==0){put([div(neg(c),a),zero]);put([div(neg(add(b,c)),a),one]);}
    return result.length>=2?result.slice(0,2):[];
  }
  function edgesOf(instance){
    const result=[],seen=new Set();function put(a,b){const k=[a,b].sort().join('\u0000');if(!seen.has(k)){seen.add(k);result.push([a,b]);}}
    for(const p of instance.predicates){if(p.kind==='vertex_edge')put(...p.edge);if(p.kind==='edge_edge')for(const e of p.edges)put(...e);if(p.kind==='orientation')for(let i=0;i<3;i++)put(p.points[i],p.points[(i+1)%3]);}
    for(const s of instance.structures){if(s.kind==='affine_chain')for(let i=1;i<s.points.length;i++)put(s.points[i-1],s.points[i]);if(s.kind==='boolean_hull')for(let i=0;i<s.points.length;i++)for(let j=0;j<i;j++)if(s.bits[i].filter((b,k)=>b!==s.bits[j][k]).length===1)put(s.points[i],s.points[j]);}
    return result;
  }
  function lineSVG(a,b,attributes){return '<line x1="'+fmt(sx(a[0]))+'" y1="'+fmt(sy(a[1]))+'" x2="'+fmt(sx(b[0]))+'" y2="'+fmt(sy(b[1]))+'" '+attributes+'/>';}
  function sceneSVG(instance,candidate,result){
    const points=new Map(candidate.points.map(p=>[p.id,point(p.xy)])),snapped=new Map(candidate.points.map(p=>[p.id,p.xy.map(x=>snap(x,state.N))])),N=integerN(state.N),epsilon=rat(state.epsilon),out=['<rect x="35" y="35" width="400" height="400" fill="#fff"/>'];
    if(state.showCells)for(const family of instance.predicates.filter(p=>p.kind==='d2')){const cells=voronoi(family.sites.map(id=>points.get(id)));cells.forEach((poly,i)=>{if(poly.length)out.push('<polygon points="'+poly.map(svgPoint).join(' ')+'" fill="'+['#d9ebe2','#dfebf1','#e9e9d8','#e2e7ed'][i%4]+'" fill-opacity=".5" stroke="#bad1c9" stroke-width=".65"><title>'+escape(family.id+': nearest site '+family.sites[i])+'</title></polygon>');});}
    // Thin exact grid lines at small N; a faithful grid is omitted at high N.
    if(N<=64n)for(let i=1n;i<N;i++){const t=fraction(i,N);out.push(lineSVG([t,zero],[t,one],'stroke="#dbe4e9" stroke-width=".5"'),lineSVG([zero,t],[one,t],'stroke="#dbe4e9" stroke-width=".5"'));}
    for(const line of candidate.lines){const seg=lineSegment(line.abc);if(seg.length)out.push(lineSVG(...seg,'stroke="#8da4b0" stroke-width="1.2" stroke-dasharray="5 4"'));}
    const edges=edgesOf(instance);for(const [a,b]of edges)out.push(lineSVG(points.get(a),points.get(b),'stroke="#166183" stroke-width="1.5"'));
    for(const [a,b]of edges)out.push(lineSVG(snapped.get(a),snapped.get(b),'stroke="#bc581d" stroke-width="1.3" stroke-opacity=".75" stroke-dasharray="3 3"'));
    const failedPoints=new Set();for(const p of instance.predicates.filter(p=>result.failed.includes(p.id))){for(const id of [p.point,p.left,p.right,...(p.points||[]),...(p.edge||[]),...(p.edges||[]).flat(),...(p.sites||[])])if(id!==undefined)failedPoints.add(id);}
    if(state.showNoise&&cmp(epsilon,zero)>0)for(const p of points.values()){const x=sx(sub(p[0],epsilon)),y=sy(add(p[1],epsilon)),size=800*paint(epsilon);out.push('<rect x="'+fmt(x)+'" y="'+fmt(y)+'" width="'+fmt(size)+'" height="'+fmt(size)+'" fill="#187597" fill-opacity=".045" stroke="#187597" stroke-opacity=".22" stroke-width=".7"/>');}
    out.push('<rect x="35" y="35" width="400" height="400" fill="none" stroke="#7b96a4" stroke-width="1"/>');
    for(const [id,p]of points){const q=snapped.get(id),color=failedPoints.has(id)?'#ac2f38':'#bc581d',x=sx(q[0]),y=sy(q[1]);if(!pointEqual(p,q))out.push(lineSVG(p,q,'stroke="#bc581d" stroke-width=".7" stroke-opacity=".6"'));out.push('<circle cx="'+fmt(sx(p[0]))+'" cy="'+fmt(sy(p[1]))+'" r="3.5" fill="white" stroke="#166183" stroke-width="1.7"><title>'+escape(id+' exact: '+p.map(str).join(', '))+'</title></circle>');out.push('<path d="M '+fmt(x-3)+' '+fmt(y-3)+' L '+fmt(x+3)+' '+fmt(y+3)+' M '+fmt(x-3)+' '+fmt(y+3)+' L '+fmt(x+3)+' '+fmt(y-3)+'" stroke="'+color+'" stroke-width="1.5"><title>'+escape(id+' snapped: '+q.map(str).join(', '))+'</title></path>');if(state.showLabels)out.push('<text class="point-label" x="'+fmt(sx(p[0])+6)+'" y="'+fmt(sy(p[1])-7)+'">'+escape(id)+'</text>');}
    out.push('<text x="35" y="451" text-anchor="middle" class="axis-label">0</text><text x="235" y="451" text-anchor="middle" class="axis-label">1/2</text><text x="435" y="451" text-anchor="middle" class="axis-label">1</text><text x="23" y="438" text-anchor="end" class="axis-label">0</text><text x="23" y="238" text-anchor="end" class="axis-label">1/2</text><text x="23" y="38" text-anchor="end" class="axis-label">1</text>');
    return out.join('');
  }
  function rootSVG(instance,candidate){
    const structure=instance.structures.find(s=>s.kind==='polynomial_roots');if(!structure)return '';
    const lookup=new Map(candidate.points.map(p=>[p.id,rat(p.xy[0])])),roots=structure.points.map(id=>lookup.get(id)),snapped=roots.map(x=>snap(x,state.N));
    const out=['<div class="fine">Transported root order and monic sign intervals</div><svg viewBox="0 0 430 105" role="img" aria-label="Exact and snapped root sign intervals">'];
    for(const [list,y,name]of [[roots,33,'exact'],[snapped,76,'snapped']]){const bounds=[zero,...list,one];out.push('<text x="0" y="'+(y+3)+'" fill="#596d77" font-size="9">'+name+'</text>');for(let i=0;i<bounds.length-1;i++){const x1=65+350*paint(bounds[i]),x2=65+350*paint(bounds[i+1]),positive=(roots.length-i)%2===0;if(x2>x1)out.push('<rect x="'+fmt(x1)+'" y="'+(y-8)+'" width="'+fmt(x2-x1)+'" height="16" fill="'+(positive?'#d9ece5':'#e8e4ef')+'"/><text x="'+fmt((x1+x2)/2)+'" y="'+(y+3)+'" text-anchor="middle" fill="#49626c" font-size="10">'+(x2-x1>16?(positive?'+':'−'):'')+'</text>');}list.forEach((x,i)=>{const px=65+350*paint(x),collapsed=i>0&&cmp(x,list[i-1])===0;out.push('<line x1="'+fmt(px)+'" y1="'+(y-11)+'" x2="'+fmt(px)+'" y2="'+(y+11)+'" stroke="'+(collapsed?'#ac2f38':'#166183')+'" stroke-width="1.4"/>');});}out.push('</svg>');return out.join('');
  }
  function statusHTML(result){return '<div class="status-row"><span>Ambient noise ε &lt; μ</span><strong class="status '+(result.robust?'ok':'no')+'">'+(result.robust?'Certified':'Not certified')+'</strong></div><div class="status-row"><span>Grid error 1/(2N) &lt; μ</span><strong class="status '+(result.gridCertified?'ok':'no')+'">'+(result.gridCertified?'Certified':'Not certified')+'</strong></div><div class="status-row"><span>This snapped drawing</span><strong class="status '+(result.failed.length?'bad':'ok')+'">'+(result.failed.length?result.failed.length+' predicate'+(result.failed.length===1?'':'s')+' failed':'All target predicates hold')+'</strong></div>';}
  function metric(id,value){$(id).textContent=value;$(id).className=String(value).length>13?'small-value':'';}
  function ratio(a,b){return cmp(b,'0')===0?(cmp(a,'0')===0?'undefined':'infinity'):str(div(a,b));}
  function updateSlider(){const c=selected(current());let relative=cmp(c.mu,'0')===0?0n:floor(mul(div(state.epsilon,c.mu),'1000'));if(relative<0n)relative=0n;if(relative>2000n)relative=2000n;$('noise-slider').value=String(relative);$('noise-relative').textContent=str(mul(div(state.epsilon,c.mu),'100'))+'% of selected μ';const N=integerN(state.N);let exponent=0n,power=1n;while(power*2n<=N&&exponent<20n){power*=2n;exponent++;}$('resolution-slider').value=String(exponent);}
  function render(){
    const s=current(),instance=s.instance,raw=rawCandidate(s),c=selected(s),epsilon=rat(state.epsilon),N=integerN(state.N);if(cmp(epsilon,'0')<0)throw new Error('Noise budget must be nonnegative.');
    const a=decide(instance,raw,epsilon,N),b=decide(instance,c,epsilon,N);state.last={raw:a,selected:b};$('input-error').textContent='';
    $('grid-budget').textContent='error ≤ '+str(fraction(1n,2n*N));updateSlider();
    $('raw-chart-name').textContent=raw.id;$('chart-title').textContent=c.id===s.report.best?'Maximum-margin chart':'Selected coordinate chart';const chart=instance.charts.find(x=>x.id===c.id);$('chart-kind').textContent=chart.kind+' · '+c.id;
    metric('raw-mu',raw.mu);metric('raw-kappa',raw.kappa);metric('raw-grid',raw.grid_safe_N===null?'none':String(raw.grid_safe_N));metric('chart-mu',c.mu);metric('chart-kappa',c.kappa);metric('chart-gain',ratio(c.mu,raw.mu)+'×');
    $('raw-status').innerHTML=statusHTML(a);$('chart-status').innerHTML=statusHTML(b);$('raw-svg').innerHTML=sceneSVG(instance,raw,a);$('chart-svg').innerHTML=sceneSVG(instance,c,b);
    const caption=(candidate,result)=>candidate.points.length+' points · '+candidate.lines.length+' fixed lines · '+(N<=64n?'grid lines shown':'grid too fine to draw at this viewport')+'. '+(result.failed.length?'Failed: '+result.failed.join(', ')+'.':'No deterministic snap failure at N = '+String(N)+'.');
    $('raw-caption').textContent=caption(raw,a);$('chart-caption').textContent=caption(c,b);$('raw-roots').innerHTML=rootSVG(instance,raw);$('chart-roots').innerHTML=rootSVG(instance,c);
    const rm=new Map(raw.margins.map(m=>[m.id,m.value])),cm=new Map(c.margins.map(m=>[m.id,m.value]));$('predicate-count').textContent=instance.predicates.length+' target predicates';
    const snapMark=(result,id)=>'<span class="'+(result.failed.includes(id)?'failure':'no-failure')+'">'+(result.failed.includes(id)?'failed':'holds')+'</span>';
    $('margin-table').innerHTML=instance.predicates.map(p=>'<tr><td>'+escape(p.id)+'<span class="predicate-kind">'+escape(label(p.kind))+'</span></td><td class="num">'+escape(rm.get(p.id))+'</td><td class="num">'+escape(cm.get(p.id))+'</td><td>'+snapMark(a,p.id)+' / '+snapMark(b,p.id)+'</td></tr>').join('');
    $('preserved-laws').innerHTML=c.ledger.map(l=>'<span class="chip preserved'+(instance.required_laws.includes(l)?' required':'')+'">'+escape(label(l))+'</span>').join('');$('altered-laws').innerHTML=laws.filter(l=>!c.ledger.includes(l)).map(l=>'<span class="chip">'+escape(label(l))+'</span>').join('')||'<span class="empty">None in the disclosed ledger.</span>';
    const best=s.report.candidates.find(x=>x.valid&&x.id===s.report.best);$('gain-banner').textContent='Declared candidate optimum: μ = '+best.mu+'; κ = '+best.kappa+'. Selected gain: '+ratio(c.mu,raw.mu)+'×.';
    $('chart-explanation').textContent=chart.kind==='log_x'?'The x chart sends exact base powers to normalized exponents. Multiplication is transported to addition; affine combinations and Euclidean distance are not preserved.':chart.kind==='projective'?'The homogeneous denominator is positive on the declared convex hull. Incidence, segments, convexity and face order survive; the chart does not certify affine combinations or Euclidean distance.':'This affine chart preserves the listed laws on the full displayed target domain. Similarity and coordinate order are certified only when the matrix meets their exact tests.';
    $('certificate-id').textContent='Instance SHA-256: '+s.report.instance_sha256;
    $('optima').innerHTML=s.report.optima.length?'<table><thead><tr><th>Declared problem</th><th class="num">Exact optimum</th></tr></thead><tbody>'+s.report.optima.map(o=>'<tr><td>'+escape(o.id)+'<p class="mono">primal: '+escape(o.primal.join(', '))+'<br>dual: '+escape(o.dual.join(', '))+'</p></td><td class="num">'+escape(o.value)+'</td></tr>').join('')+'</tbody></table><p>Each primal/dual pair proves attainment and the upper bound for its declared rational polyhedron.</p>':'<p>No continuous optimization problem is declared for this system.</p>';
    const rejected=s.report.candidates.filter(x=>!x.valid);$('rejections').innerHTML=rejected.length?rejected.map(x=>'<p><strong>'+escape(x.id)+':</strong> '+escape(x.reason)+'</p>').join(''):'<p>All declared chart candidates were admitted.</p>';
    $('structures').innerHTML=instance.structures.length?instance.structures.map(x=>'<p><strong>'+escape(label(x.kind))+'</strong><br><span class="mono">'+escape(JSON.stringify(x))+'</span></p>').join(''):'<p>The target is specified directly by the point, line and predicate records.</p>';
  }
  api.render=render;
  function attempt(action){try{action();render();}catch(error){$('input-error').textContent=error.message;}}
  $('world').addEventListener('change',()=>{populateSystems($('world').value);resetSystem();});
  $('system').addEventListener('change',()=>{state.system=$('system').value;resetSystem();});
  $('chart').addEventListener('change',()=>attempt(()=>{state.chart=$('chart').value;}));
  $('epsilon').addEventListener('input',()=>attempt(()=>{const e=rat($('epsilon').value);if(cmp(e,'0')<0)throw new Error('Noise budget must be nonnegative.');state.epsilon=str(e);}));
  $('resolution').addEventListener('input',()=>attempt(()=>{state.N=String(integerN($('resolution').value));}));
  $('noise-slider').addEventListener('input',()=>attempt(()=>{const t=BigInt($('noise-slider').value);if(t<0n||t>2000n)throw new Error('Noise slider is outside its domain.');state.epsilon=str(mul(selected(current()).mu,fraction(t,1000n)));$('epsilon').value=state.epsilon;}));
  $('resolution-slider').addEventListener('input',()=>attempt(()=>{const k=BigInt($('resolution-slider').value);if(k<0n||k>20n)throw new Error('Resolution slider is outside its domain.');state.N=String(2n**k);$('resolution').value=state.N;}));
  for(const [id,key]of [['show-noise','showNoise'],['show-cells','showCells'],['show-labels','showLabels']]){$(id).checked=true;$(id).addEventListener('change',()=>attempt(()=>{state[key]=$(id).checked;}));}
  $('resolution').value=state.N;populateWorld();populateSystems($('world').value);resetSystem();
})(typeof window!=='undefined'?window:globalThis);
