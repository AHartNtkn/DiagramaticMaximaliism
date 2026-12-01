/* Q87 exact offline engine. The identical source runs in Node and in the compiled HTML. */
(function (root, factory) {
  'use strict';
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  root.Q87Workbench = api;
})(typeof globalThis === 'object' ? globalThis : this, function () {
  'use strict';
  // JSON.parse rounds numeric tokens before a reviver sees them. Scan the
  // original JSON text so every integer beyond Number's exact range survives.
  function parseExactJSON(text){
    if(typeof text!=='string')throw new Error('Exact JSON input must be text');
    JSON.parse(text); // Validate original JSON grammar; discard its rounded numeric values.
    const chunks=[],number=/-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/y,limit=9007199254740991n;
    for(let i=0;i<text.length;){
      if(text[i]==='"'){
        const start=i++;while(i<text.length){if(text[i]==='\\'){i+=2;continue;}if(text[i++]==='"')break;}chunks.push(text.slice(start,i));continue;
      }
      if(text[i]==='-'||(text[i]>='0'&&text[i]<='9')){
        number.lastIndex=i;const match=number.exec(text);
        if(match){const token=match[0];if(/[.eE]/.test(token))throw new Error('Q87 JSON numbers must be integers; use rational strings');const n=BigInt(token);chunks.push(n>limit||n< -limit?JSON.stringify(n.toString()):token);i=number.lastIndex;continue;}
      }
      chunks.push(text[i++]);
    }
    return JSON.parse(chunks.join(''));
  }
  function gcd(a,b) { a=a<0n?-a:a; b=b<0n?-b:b; while(b){const t=a%b;a=b;b=t;} return a; }
  class Rat {
    constructor(n,d=1n) {
      if(!d) throw new Error('Zero rational denominator');
      if(d<0n){n=-n;d=-d;} const g=gcd(n,d); this.n=n/g;this.d=d/g;
    }
    add(q){q=rat(q);return new Rat(this.n*q.d+q.n*this.d,this.d*q.d);}
    sub(q){q=rat(q);return new Rat(this.n*q.d-q.n*this.d,this.d*q.d);}
    mul(q){q=rat(q);return new Rat(this.n*q.n,this.d*q.d);}
    div(q){q=rat(q);return new Rat(this.n*q.d,this.d*q.n);}
    neg(){return new Rat(-this.n,this.d);}
    cmp(q){q=rat(q);const d=this.n*q.d-q.n*this.d;return d<0n?-1:d>0n?1:0;}
    toString(){return this.d===1n?String(this.n):String(this.n)+'/'+String(this.d);}
  }
  function rat(x) {
    if(x instanceof Rat)return x;
    if(typeof x==='bigint')return new Rat(x);
    if(typeof x==='number'){if(!Number.isSafeInteger(x))throw new Error('Rational numbers must be exact integers or fraction strings');return new Rat(BigInt(x));}
    if(typeof x!=='string'||!/^[-+]?\d+(?:\/\d+)?$/.test(x))throw new Error('Invalid exact rational: '+String(x));
    const p=x.split('/');return new Rat(BigInt(p[0]),p.length===1?1n:BigInt(p[1]));
  }
  const Z=new Rat(0n),O=new Rat(1n),T=new Rat(2n);
  function rational(x){return rat(x).toString();}
  function vec(x){return x.map(rat);}
  function out(x){return x.map(v=>v.toString());}
  function dot(a,b){let s=Z;for(let i=0;i<a.length;i++)s=s.add(a[i].mul(b[i]));return s;}
  function zeros(n){return Array(n).fill(Z);}
  function cmpVec(a,b){for(let i=0;i<a.length;i++){const c=rat(a[i]).cmp(b[i]);if(c)return c;}return 0;}
  function cmpText(a,b){const x=Array.from(a),y=Array.from(b);for(let i=0;i<Math.min(x.length,y.length);i++){const d=x[i].codePointAt(0)-y[i].codePointAt(0);if(d)return d;}return x.length-y.length;}
  function uniquePoints(points){const m=new Map();for(const p of points)m.set(out(p).join(','),p);return Array.from(m.values()).sort(cmpVec);}
  function* combinations(n,k,start=0,prefix=[]){if(!k){yield prefix;return;}for(let i=start;i<=n-k;i++)yield* combinations(n,k-1,i+1,prefix.concat(i));}
  function inverse(matrix){
    const n=matrix.length;if(!n)return [];
    const a=matrix.map((r,i)=>r.concat(Array.from({length:n},(_,j)=>i===j?O:Z)));
    for(let col=0;col<n;col++){
      let pivot=col;while(pivot<n&&!a[pivot][col].n)pivot++;if(pivot===n)return null;
      [a[col],a[pivot]]=[a[pivot],a[col]];
      const q=a[col][col];a[col]=a[col].map(v=>v.div(q));
      for(let r=0;r<n;r++)if(r!==col&&a[r][col].n){const f=a[r][col];a[r]=a[r].map((v,j)=>v.sub(f.mul(a[col][j])));}
    }
    return a.map(r=>r.slice(n));
  }
  function multiply(a,b){return a.map(r=>dot(r,b));}
  const cache=new WeakMap();
  function constraints(piece){
    if(cache.has(piece))return cache.get(piece);
    if(!Array.isArray(piece.bounds)||!piece.bounds.length)throw new Error('A polytope needs a positive dimension');
    const d=piece.bounds.length;
    const rows=(piece.inequalities||[]).map(r=>{
      if(r.a.length!==d)throw new Error('Constraint dimension mismatch');return {a:vec(r.a),b:rat(r.b),law:r.law};
    });
    for(let i=0;i<d;i++){
      const lo=rat(piece.bounds[i][0]),hi=rat(piece.bounds[i][1]);if(lo.cmp(hi)>0)throw new Error('Reversed coordinate bounds');
      const a=zeros(d);a[i]=O;rows.push({a,b:hi,law:'coordinate '+(i+1)+' upper bound'});
      const b=zeros(d);b[i]=O.neg();rows.push({a:b,b:lo.neg(),law:'coordinate '+(i+1)+' lower bound'});
    }
    const data={d,rows};cache.set(piece,data);return data;
  }
  function vectorFor(region,x){
    if(!region.pieces||!region.pieces.length)throw new Error('Legal region has no pieces');
    const d=constraints(region.pieces[0]).d;
    if(x.length!==d||region.pieces.some(p=>constraints(p).d!==d))throw new Error('Point dimension mismatch');
    return vec(x);
  }
  function feasible(rows,p){return rows.every(r=>dot(r.a,p).cmp(r.b)<=0);}
  function guard(region,x){const p=vectorFor(region,x),violations=region.pieces.map(piece=>constraints(piece).rows.flatMap((r,i)=>dot(r.a,p).cmp(r.b)>0?[i]:[]));return {legal:violations.some(v=>!v.length),violations};}
  function l2Branch(piece,x){
    const data=constraints(piece),{d,rows}=data;
    if(feasible(rows,x))return {point:out(x),value:'0',multipliers:out(zeros(rows.length))};
    if(!data.l2){
      data.l2=[];
      for(let k=1;k<=d;k++)for(const ids of combinations(rows.length,k)){
        const a=ids.map(i=>rows[i].a),g=a.map(u=>a.map(v=>dot(u,v))),inv=inverse(g);
        if(inv)data.l2.push({ids,a,inv});
      }
    }
    for(const basis of data.l2){
      const residual=basis.ids.map(i=>dot(rows[i].a,x).sub(rows[i].b));
      const lambda=multiply(basis.inv,residual).map(v=>v.mul(T));if(lambda.some(v=>v.n<0n))continue;
      const p=x.map((v,i)=>v.sub(dot(basis.a.map(r=>r[i]),lambda).div(T)));
      if(!feasible(rows,p))continue;
      const delta=p.map((v,i)=>v.sub(x[i])),multipliers=zeros(rows.length);basis.ids.forEach((id,i)=>multipliers[id]=lambda[i]);
      return {point:out(p),value:dot(delta,delta).toString(),multipliers:out(multipliers)};
    }
    throw new Error('Empty polytope: no exact L2 projection exists');
  }
  function lpData(piece,metric){
    const data=constraints(piece);if(data[metric])return data[metric];
    const {d,rows}=data,t=metric==='l1'?d:1,n=d+t;
    const a=rows.map(r=>r.a.concat(zeros(t)));
    for(let i=0;i<d;i++){
      const up=zeros(n),down=zeros(n);up[i]=O;down[i]=O.neg();up[d+(metric==='l1'?i:0)]=O.neg();down[d+(metric==='l1'?i:0)]=O.neg();a.push(up,down);
    }
    for(let i=0;i<t;i++){const row=zeros(n);row[d+i]=O.neg();a.push(row);}
    const c=zeros(d).concat(Array(t).fill(O)),bases=[];
    for(const ids of combinations(a.length,n)){
      const inv=inverse(ids.map(i=>a[i]));if(!inv)continue;
      const lambda=Array.from({length:n},(_,i)=>dot(inv.map(r=>r[i]),c).neg());
      // Every optimal LP vertex has a full-rank active basis with nonnegative
      // dual coefficients (extend an independent active normal-cone basis).
      // Filtering bases by this x-independent condition preserves every optimum.
      if(lambda.some(v=>v.n<0n))continue;
      bases.push({ids,inv,lambda});
    }
    return data[metric]={d,t,n,a,c,bases};
  }
  function lpBranch(piece,x,metric){
    const data=constraints(piece),lp=lpData(piece,metric),b=data.rows.map(r=>r.b);
    for(const q of x)b.push(q,q.neg());for(let i=0;i<lp.t;i++)b.push(Z);
    const optimal=[];let best=null;
    for(const basis of lp.bases){
      const p=multiply(basis.inv,basis.ids.map(i=>b[i]));
      if(lp.a.some((r,i)=>dot(r,p).cmp(b[i])>0))continue;
      const value=dot(lp.c,p);
      if(best===null||value.cmp(best)<0){best=value;optimal.length=0;}
      if(value.cmp(best)===0)optimal.push({p,basis});
    }
    if(best===null)throw new Error('Empty polytope: no exact LP repair exists');
    const points=uniquePoints(optimal.map(o=>o.p.slice(0,lp.d))),first=points[0];
    const witness=optimal.find(o=>cmpVec(o.p.slice(0,lp.d),first)===0),multipliers=zeros(lp.a.length);
    witness.basis.ids.forEach((id,i)=>multipliers[id]=witness.basis.lambda[i]);
    return {point:out(first),value:best.toString(),points:points.map(out),lp_point:out(witness.p),multipliers:out(multipliers)};
  }
  function repair(region,x,metric='l2sq'){
    if(!['l2sq','l1','linf'].includes(metric))throw new Error('Unknown repair metric: '+metric);
    const p=vectorFor(region,x),g=guard(region,p),branches=region.pieces.map(piece=>metric==='l2sq'?l2Branch(piece,p):lpBranch(piece,p,metric));
    let value=rat(branches[0].value);for(const b of branches)if(rat(b.value).cmp(value)<0)value=rat(b.value);
    const points=uniquePoints(branches.filter(b=>rat(b.value).cmp(value)===0).flatMap(b=>(b.points||[b.point]).map(vec))).map(out);
    return {metric,x:out(p),legal:g.legal,violations:g.violations,branches,value:value.toString(),points,unique:points.length===1,selected:points[0]};
  }
  function polytopeVertices(piece){
    const data=constraints(piece);if(data.vertices)return data.vertices.map(p=>p.slice());
    const points=[];
    for(const ids of combinations(data.rows.length,data.d)){
      const inv=inverse(ids.map(i=>data.rows[i].a));if(!inv)continue;
      const p=multiply(inv,ids.map(i=>data.rows[i].b));if(feasible(data.rows,p))points.push(p);
    }
    data.vertices=uniquePoints(points).map(out);return data.vertices.map(p=>p.slice());
  }
  function selectedRules(system){
    const basis=system.basis||system.rules||[],ids=Array.isArray(system.selected)?system.selected:basis.map((_,i)=>i);
    const alphabet=system.alphabet||[],ranks=new Map(alphabet.map((c,i)=>[c,i]));
    const order=(a,b)=>{if(a.length!==b.length)return a.length-b.length;for(let i=0;i<a.length;i++){const q=ranks.get(a[i])-ranks.get(b[i]);if(q)return q;}return 0;};
    const rules=ids.map(i=>{if(!Number.isInteger(i)||!basis[i])throw new Error('Unknown selected rewrite rule');const r=basis[i],lhs=Array.from(r.lhs),rhs=Array.from(r.rhs);if(!lhs.length||lhs.concat(rhs).some(c=>!ranks.has(c)))throw new Error('Invalid rewrite alphabet or empty left side');if(order(lhs,rhs)<=0)throw new Error('Selected rule fails strict shortlex termination');return {i,lhs,rhs};}).sort((a,b)=>a.i-b.i);
    return {rules,ranks};
  }
  function rewrite(system,word){
    const {rules,ranks}=selectedRules(system);let letters=Array.from(word);
    if(letters.some(c=>!ranks.has(c)))throw new Error('Word uses a letter outside the declared alphabet');
    const path=[],states=[word];
    while(true){let applied=false;
      outer:for(let position=0;position<letters.length;position++)for(const rule of rules){
        if(position+rule.lhs.length>letters.length||rule.lhs.some((c,i)=>letters[position+i]!==c))continue;
        letters=letters.slice(0,position).concat(rule.rhs,letters.slice(position+rule.lhs.length));path.push({rule:rule.i,position});states.push(letters.join(''));applied=true;break outer;
      }
      if(!applied)break;
    }
    return {word,nf:letters.join(''),path,states};
  }
  function pareto(problem){
    const designs=problem.designs,dominance=[];
    for(const a of designs)for(const b of designs){
      if(a.id===b.id)continue;const ca=new Set(a.coverage),cb=new Set(b.coverage);if(Array.from(cb).some(v=>!ca.has(v)))continue;
      const comparison=a.cost.map((v,i)=>rat(v).cmp(b.cost[i])*(i===3?-1:1));
      if(comparison.every(v=>v<=0)&&(ca.size>cb.size||comparison.some(v=>v<0)))dominance.push({better:a.id,worse:b.id});
    }
    dominance.sort((a,b)=>cmpText(a.better,b.better)||cmpText(a.worse,b.worse));
    const dominated=new Set(dominance.map(x=>x.worse));return {id:problem.id,frontier:designs.map(d=>d.id).filter(id=>!dominated.has(id)).sort(cmpText),dominance};
  }
  function discreteRepair(problem,id){
    const states=new Map(problem.states.map(s=>[s.id,s]));if(!states.has(id))throw new Error('Unknown discrete state: '+id);
    const legal=new Set(problem.legal),dist=new Map(),previous=new Map();
    if(problem.metric==='hamming'){
      const x=states.get(id).coordinates;for(const s of problem.states)dist.set(s.id,s.coordinates.reduce((n,q,i)=>n+(rat(q).cmp(x[i])!==0?1:0),0));
    } else if(problem.metric==='graph'){
      const adjacency=new Map(problem.states.map(s=>[s.id,[]]));for(const [a,b] of problem.edges){adjacency.get(a).push(b);adjacency.get(b).push(a);}for(const row of adjacency.values())row.sort(cmpText);
      const queue=[id];dist.set(id,0);for(let i=0;i<queue.length;i++)for(const v of adjacency.get(queue[i]))if(!dist.has(v)){dist.set(v,dist.get(queue[i])+1);previous.set(v,queue[i]);queue.push(v);}
    } else throw new Error('Unknown discrete metric');
    let distance=null;for(const s of legal)if(dist.has(s)&&(distance===null||dist.get(s)<distance))distance=dist.get(s);
    const nearest=distance===null?[]:Array.from(legal).filter(s=>dist.get(s)===distance).sort(cmpText);let path=null;
    if(problem.metric==='graph'&&nearest.length){path=[nearest[0]];while(path[path.length-1]!==id)path.push(previous.get(path[path.length-1]));path.reverse();}
    return {id,legal:legal.has(id),distance,nearest,unique:nearest.length===1,path};
  }
  function ledger(problem){
    const states=new Map(problem.states.map(s=>[s.id,vec(s.values)]));
    const ranges=[problem.native,problem.local.map(m=>m.to),problem.external.map(m=>m.to)].map(ids=>Array.from(new Set(ids)).sort(cmpText));
    return {id:problem.id,laws:problem.laws.map(l=>{
      const failures=ranges.map(ids=>ids.filter(id=>dot(vec(l.a),states.get(id)).cmp(l.b)>0));const tier=failures[0].length===0?'A':failures[1].length===0?'L':failures[2].length===0?'E':'U';
      return {id:l.id,tier,native_failures:failures[0],local_failures:failures[1],external_failures:failures[2]};
    })};
  }
  function createState(region,options={}){
    const metric=options.metric||'l2sq',raw=(options.x||(region.queries&&region.queries.length?region.queries[0].x:region.pieces[0].bounds.map(b=>b[0]))).map(rational),result=repair(region,raw,metric);
    return {regionId:region.id,mode:options.mode||'repair',metric,raw,committed:result.selected.slice(),accepted:options.mode!=='guard'||result.legal,result,revision:0};
  }
  function edit(state,region,x){
    if(!['guard','repair'].includes(state.mode))throw new Error('Unknown interaction mode');
    const raw=x.map(rational),result=repair(region,raw,state.metric),accepted=state.mode==='repair'||result.legal;
    return {...state,raw,result,accepted,committed:accepted?(state.mode==='guard'?raw.slice():result.selected.slice()):state.committed.slice(),revision:state.revision+1};
  }
  function updateState(state,region,changes){const next={...state,...changes};return edit(next,region,changes.raw||state.raw);}
  function createRewriteState(system,word){const trace=rewrite(system,word);return {trace,cursor:0,current:trace.states[0]};}
  function stepRewriteState(state,delta){const cursor=Math.max(0,Math.min(state.trace.states.length-1,state.cursor+delta));return {...state,cursor,current:state.trace.states[cursor]};}

  /* DOM integration uses only the exact functions above. Floating-point values
     are restricted to SVG layout and pointer sampling; samples are rationalized
     to a 1/1000 coordinate grid before any predicate or optimizer is evaluated. */
  function mount(doc,source,certificate){
    const $=id=>doc.getElementById(id),svgNS='http://www.w3.org/2000/svg';
    const el=(tag,attrs={},text)=>{const n=doc.createElement(tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,String(v));if(text!==undefined)n.textContent=text;return n;};
    const sv=(tag,attrs={},text)=>{const n=doc.createElementNS(svgNS,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,String(v));if(text!==undefined)n.textContent=text;return n;};
    const clear=n=>{while(n.firstChild)n.removeChild(n.firstChild);};
    const fillSelect=(id,items)=>{const n=$(id);clear(n);for(const [value,label] of items)n.appendChild(el('option',{value},label));};
    const fmt=p=>'('+p.join(', ')+')',word=w=>w===''?'ε':w;
    function scientific(q){const r=rat(q);if(!r.n)return {m:0,e:0};const n=(r.n<0n?-r.n:r.n).toString(),d=r.d.toString(),np=n.slice(0,16),dp=d.slice(0,16),v=Number(np)/Number(dp),shift=Math.floor(Math.log10(v));return {m:(r.n<0n?-1:1)*v/Math.pow(10,shift),e:n.length-np.length-d.length+dp.length+shift};}
    function num(q){const s=scientific(q);return s.m*Math.pow(10,s.e);}
    function tick(q){const value=num(q);if(!rat(q).n)return '0';if(Number.isFinite(value)&&Math.abs(value)>=0.001&&Math.abs(value)<1e8)return Number(value.toFixed(2)).toString();const s=scientific(q);return '≈'+s.m.toPrecision(3)+'e'+s.e;}
    const minQ=values=>values.map(rat).reduce((a,b)=>a.cmp(b)<=0?a:b),maxQ=values=>values.map(rat).reduce((a,b)=>a.cmp(b)>=0?a:b);
    const ratio=(x,lo,hi)=>num(rat(x).sub(lo).div(hi.sub(lo)));
    function sample(q){const r=rat(q),scaled=r.n*1000n,magnitude=((scaled<0n?-scaled:scaled)*2n+r.d)/(2n*r.d);return new Rat(scaled<0n?-magnitude:magnitude,1000n).toString();}

    const safe=fn=>{try{$('error').hidden=true;fn();}catch(error){$('error').hidden=false;$('error').textContent=error.message;}};
    $('world-id').textContent=source.id;
    $('source-hash').textContent=certificate.source_sha256||certificate.source_hash||'embedded';
    let rIndex=0,currentRegion,state,view,dragging=false,pending=null,frame=null;
    const regions=source.regions||[];
    fillSelect('region-select',regions.map((r,i)=>[i,r.id+' · '+r.pieces.length+' convex '+(r.pieces.length===1?'piece':'pieces')]));
    function sceneBounds(r){
      const points=r.pieces.flatMap(p=>[p.bounds.map(b=>rat(b[0])),p.bounds.map(b=>rat(b[1]))]).concat((r.queries||[]).map(q=>vec(q.x))).map(p=>[p[0],p[1]===undefined?Z:p[1]]);
      const lo=[0,1].map(i=>minQ(points.map(p=>p[i]))),hi=[0,1].map(i=>maxQ(points.map(p=>p[i])));
      const extent=maxQ([hi[0].sub(lo[0]).mul('28/43'),hi[1].sub(lo[1])]),height=(extent.n?extent:O).mul('7/5'),width=height.mul('43/28'),center=lo.map((v,i)=>v.add(hi[i]).div(T)),span=[width,height];
      const relative=center.map((v,i)=>(v.n<0n?v.neg():v).cmp(span[i].mul(10000))>0);
      return {lo:center.map((v,i)=>v.sub(span[i].div(T))),hi:center.map((v,i)=>v.add(span[i].div(T))),center,relative};
    }
    function sx(x){return 42+ratio(x,view.lo[0],view.hi[0])*516;}
    function sy(y){return 378-ratio(y,view.lo[1],view.hi[1])*336;}
    function axisTick(q,i){return tick(view.relative[i]?q.sub(view.center[i]):q);}
    function hull(points){
      const a=points.map(vec).sort(cmpVec);if(a.length<3)return a.map(out);
      const cross=(o,a,b)=>a[0].sub(o[0]).mul(b[1].sub(o[1])).sub(a[1].sub(o[1]).mul(b[0].sub(o[0])));
      const lower=[],upper=[];for(const p of a){while(lower.length>1&&cross(lower[lower.length-2],lower[lower.length-1],p).n<=0n)lower.pop();lower.push(p);}for(const p of a.slice().reverse()){while(upper.length>1&&cross(upper[upper.length-2],upper[upper.length-1],p).n<=0n)upper.pop();upper.push(p);}lower.pop();upper.pop();return lower.concat(upper).map(out);
    }
    function renderGeometry(){
      const svg=$('geometry-svg');clear(svg);
      svg.setAttribute('viewBox',state.raw.length===1?'0 0 600 220':'0 0 600 432');
      if(state.raw.length<=2){
        if(view.relative.some(Boolean))svg.appendChild(sv('title',{},'Relative axis midpoint: '+out(view.center.slice(0,state.raw.length)).join(', ')));
        const positions=[state.raw,state.committed,...state.result.points].flatMap(p=>state.raw.length===1?[sx(p[0])]:[sx(p[0]),sy(p[1])]);
        if(positions.some(v=>!Number.isFinite(v)||Math.abs(v)>1e7)){svg.appendChild(sv('text',{x:300,y:110,'text-anchor':'middle',class:'plot-label'},'Point outside SVG range; exact coordinate controls remain active.'));return;}
      }
      if(state.raw.length===1){
        for(let i=0;i<=6;i++){const px=42+i*86,x=view.lo[0].add(view.hi[0].sub(view.lo[0]).mul(new Rat(BigInt(i),6n)));svg.appendChild(sv('line',{x1:px,y1:65,x2:px,y2:130,class:'grid-line'}));svg.appendChild(sv('text',{x:px,y:153,'text-anchor':'middle',class:'axis-label'},axisTick(x,0)));}
        svg.appendChild(sv('line',{x1:42,y1:100,x2:558,y2:100,class:'grid-line'}));
        currentRegion.pieces.forEach(piece=>{const points=polytopeVertices(piece);if(points.length===1)svg.appendChild(sv('circle',{cx:sx(points[0][0]),cy:100,r:9,class:'legal-region'}));else if(points.length)svg.appendChild(sv('line',{x1:sx(points[0][0]),y1:100,x2:sx(points[points.length-1][0]),y2:100,class:'legal-region','stroke-width':12}));});
        svg.appendChild(sv('line',{x1:sx(state.raw[0]),y1:100,x2:sx(state.committed[0]),y2:100,class:'repair-line'}));
        state.result.points.forEach(p=>svg.appendChild(sv('circle',{cx:sx(p[0]),cy:100,r:5,class:'optimal-point'})));
        svg.appendChild(sv('circle',{cx:sx(state.committed[0]),cy:100,r:8,class:'committed-point'}));svg.appendChild(sv('circle',{cx:sx(state.raw[0]),cy:100,r:11,class:'raw-point'}));
        svg.appendChild(sv('path',{d:'M '+(sx(state.raw[0])-5)+' 100 h 10 M '+sx(state.raw[0])+' 95 v 10',class:'raw-cross'}));
        svg.appendChild(sv('text',{x:300,y:188,'text-anchor':'middle',class:'axis-label'},view.relative[0]?'x₁ minus axis midpoint · exact midpoint in plot title':'One-dimensional legal union · drag horizontally'));
        return;
      }
      if(state.raw.length!==2){svg.appendChild(sv('text',{x:300,y:180,'text-anchor':'middle',class:'plot-label'},'The SVG view requires two coordinates.'));return;}
      for(let i=0;i<=6;i++){
        const px=42+i*86,py=42+i*56,t=new Rat(BigInt(i),6n),x=view.lo[0].add(view.hi[0].sub(view.lo[0]).mul(t)),y=view.hi[1].sub(view.hi[1].sub(view.lo[1]).mul(t));
        svg.appendChild(sv('line',{x1:px,y1:42,x2:px,y2:378,class:'grid-line'}));svg.appendChild(sv('line',{x1:42,y1:py,x2:558,y2:py,class:'grid-line'}));
        svg.appendChild(sv('text',{x:px,y:399,'text-anchor':'middle',class:'axis-label'},axisTick(x,0)));svg.appendChild(sv('text',{x:33,y:py+4,'text-anchor':'end',class:'axis-label'},axisTick(y,1)));
      }
      currentRegion.pieces.forEach((piece,i)=>{
        const vertices=hull(polytopeVertices(piece)),ps=vertices.map(p=>sx(p[0])+','+sy(p[1])).join(' ');
        if(vertices.length===1)svg.appendChild(sv('circle',{cx:sx(vertices[0][0]),cy:sy(vertices[0][1]),r:5,class:'legal-region'}));
        else svg.appendChild(sv(vertices.length===2?'polyline':'polygon',{points:ps,class:'legal-region','data-piece':i}));
      });
      const raw=state.raw,committed=state.committed;
      svg.appendChild(sv('line',{x1:sx(raw[0]),y1:sy(raw[1]),x2:sx(committed[0]),y2:sy(committed[1]),class:'repair-line'}));
      state.result.branches.forEach(b=>{if(b.value!==state.result.value)return;const pts=hull(b.points||[b.point]);if(pts.length>1)svg.appendChild(sv('polyline',{points:pts.map(p=>sx(p[0])+','+sy(p[1])).join(' '),class:'optimizer-face'}));});
      state.result.points.forEach(p=>svg.appendChild(sv('circle',{cx:sx(p[0]),cy:sy(p[1]),r:5,class:'optimal-point'})));
      svg.appendChild(sv('circle',{cx:sx(committed[0]),cy:sy(committed[1]),r:8,class:'committed-point'}));
      svg.appendChild(sv('circle',{cx:sx(raw[0]),cy:sy(raw[1]),r:11,class:'raw-point'}));
      svg.appendChild(sv('path',{d:'M '+(sx(raw[0])-5)+' '+sy(raw[1])+' h 10 M '+sx(raw[0])+' '+(sy(raw[1])-5)+' v 10',class:'raw-cross'}));
      svg.appendChild(sv('text',{x:558,y:419,'text-anchor':'end',class:'axis-label'},view.relative[0]?'x₁ − midpoint':'x₁'));svg.appendChild(sv('text',{x:12,y:25,class:'axis-label'},view.relative[1]?'x₂ − midpoint':'x₂'));
    }
    function renderState(){
      $('raw-input').value=state.raw.join(', ');$('metric-select').value=state.metric;$('mode-select').value=state.mode;
      $('attempt-status').textContent=state.mode==='guard'?(state.accepted?'GUARD ACCEPTED':'GUARD REJECTED'):'REPAIR COMMITTED';$('attempt-status').className='badge '+(state.accepted?'good':'bad');
      $('optimizer-status').textContent=state.result.unique?'UNIQUE MINIMIZER':state.result.points.length+' OPTIMAL VERTICES · TIE';$('optimizer-status').className='badge '+(state.result.unique?'neutral':'tie');
      $('raw-value').textContent=fmt(state.raw);$('committed-value').textContent=fmt(state.committed);$('objective-value').textContent=state.result.value;
      $('legal-value').textContent=state.result.legal?'yes':'no';$('optimal-values').textContent=state.result.points.map(fmt).join(' ; ');
      $('state-note').textContent=state.mode==='guard'&&!state.accepted?'The attempted edit was rejected. The committed point is unchanged.':state.result.unique?'The selected point is the unique exact minimizer.':'Every displayed vertex is optimal. Each branch contributes the convex hull of its optimal vertices. The selected point is lexicographically first.';
      clear($('violations'));currentRegion.pieces.forEach((piece,i)=>{const failed=state.result.violations[i],labels=constraints(piece).rows;const text=failed.length?failed.map(j=>'['+j+'] '+labels[j].law).join('; '):'all inequalities satisfied';$('violations').appendChild(el('li',{},'Piece '+(i+1)+': '+text));});
      renderGeometry();
    }
    function chooseRegion(){
      rIndex=Number($('region-select').value||0);currentRegion=regions[rIndex];if(!currentRegion)return;
      const q=currentRegion.queries[0];state=createState(currentRegion,{x:q.x,metric:q.metric,mode:$('mode-select').value||'repair'});
      view=state.raw.length<=2?sceneBounds(currentRegion):null;
      fillSelect('query-select',currentRegion.queries.map((q,i)=>[i,q.id+' · '+q.metric+' · '+fmt(q.x)]));$('query-select').value='0';renderState();
    }
    if(regions.length){chooseRegion();$('region-select').addEventListener('change',()=>safe(chooseRegion));
      $('query-select').addEventListener('change',()=>safe(()=>{const q=currentRegion.queries[Number($('query-select').value)];state=updateState(state,currentRegion,{raw:q.x,metric:q.metric});renderState();}));
      $('metric-select').addEventListener('change',()=>safe(()=>{state=updateState(state,currentRegion,{metric:$('metric-select').value});renderState();}));
      $('mode-select').addEventListener('change',()=>safe(()=>{state=updateState(state,currentRegion,{mode:$('mode-select').value});renderState();}));
      $('point-form').addEventListener('submit',event=>{event.preventDefault();safe(()=>{const x=$('raw-input').value.trim().split(/[\s,]+/);state=edit(state,currentRegion,x);renderState();});});
      function pointer(event){if(state.raw.length>2)return;const rect=$('geometry-svg').getBoundingClientRect();const px=(event.clientX-rect.left)/rect.width*600,py=(event.clientY-rect.top)/rect.height*432,tx=new Rat(BigInt(Math.round((px-42)/516*1000000)),1000000n),ty=new Rat(BigInt(Math.round((378-py)/336*1000000)),1000000n);const x=view.lo[0].add(view.hi[0].sub(view.lo[0]).mul(tx)),y=view.lo[1].add(view.hi[1].sub(view.lo[1]).mul(ty));pending=[sample(x)];if(state.raw.length===2)pending.push(sample(y));}
      function flush(){frame=null;if(pending){const p=pending;pending=null;safe(()=>{state=edit(state,currentRegion,p);renderState();});}}
      $('geometry-svg').addEventListener('pointerdown',event=>{dragging=true;$('geometry-svg').setPointerCapture(event.pointerId);pointer(event);flush();});
      $('geometry-svg').addEventListener('pointermove',event=>{if(!dragging)return;pointer(event);if(frame===null)frame=doc.defaultView.requestAnimationFrame(flush);});
      $('geometry-svg').addEventListener('pointerup',event=>{if(!dragging)return;pointer(event);dragging=false;flush();});
      $('geometry-svg').addEventListener('pointercancel',()=>{dragging=false;pending=null;});
    } else {$('geometry-content').hidden=true;$('geometry-empty').hidden=false;}

    const systems=source.rewrites||[];let rewriteIndex=0,candidate,system,reduction;
    fillSelect('rewrite-select',systems.map((r,i)=>[i,r.id]));
    function renderReduction(){
      if(!reduction)return;const {trace,cursor}=reduction;$('rewrite-current').textContent=word(reduction.current);$('rewrite-counter').textContent='State '+cursor+' / '+(trace.states.length-1);
      $('rewrite-prev').disabled=cursor===0;$('rewrite-next').disabled=cursor===trace.states.length-1;
      const step=cursor?trace.path[cursor-1]:null;$('rewrite-step-note').textContent=step?'Rule '+step.rule+' at position '+step.position+': '+word(system.basis[step.rule].lhs)+' → '+word(system.basis[step.rule].rhs):'Input word';
      clear($('rewrite-trace'));trace.states.forEach((w,i)=>{$('rewrite-trace').appendChild(el('li',{class:i===cursor?'current-step':''},word(w)));});
    }
    function normalizeInput(){reduction=createRewriteState(system,$('rewrite-word').value);renderReduction();}
    function renderPeak(){
      const svg=$('peak-svg');clear(svg);clear($('peak-left-path'));clear($('peak-right-path'));
      const peak=candidate.critical_pairs[Number($('peak-select').value||0)];if(!peak){$('peak-status').textContent='No critical overlaps for this candidate.';return;}
      const left=rewrite(system,peak.left),right=rewrite(system,peak.right),joined=left.nf===right.nf;
      $('peak-status').textContent=joined?'JOINED: both deterministic paths reach '+word(left.nf):'OBSTRUCTION: distinct irreducible words '+word(left.nf)+' and '+word(right.nf);
      $('peak-status').className=joined?'small good-text':'small bad-text';
      for(const [x1,y1,x2,y2] of [[280,32,138,94],[280,32,422,94],[138,115,138,180],[422,115,422,180]])svg.appendChild(sv('line',{x1,y1,x2,y2,class:'diamond-line'}));
      if(joined)svg.appendChild(sv('line',{x1:138,y1:195,x2:422,y2:195,class:'joined-line'}));
      for(const [x,y,w] of [[280,25,peak.word],[138,110,peak.left],[422,110,peak.right],[138,198,left.nf],[422,198,right.nf]])svg.appendChild(sv('text',{x,y,'text-anchor':'middle',class:'diamond-word'},word(w)));
      svg.appendChild(sv('text',{x:145,y:50,'text-anchor':'middle',class:'axis-label'},'rule '+peak.i));svg.appendChild(sv('text',{x:420,y:50,'text-anchor':'middle',class:'axis-label'},'rule '+peak.j));
      for(const [id,trace] of [['peak-left-path',left],['peak-right-path',right]])trace.states.forEach((w,i)=>$(id).appendChild(el('li',{},word(w)+(i?' · r'+trace.path[i-1].rule+' @ '+trace.path[i-1].position:''))));
    }
    function chooseCandidate(){
      candidate=certificate.rewrites[rewriteIndex].candidates[Number($('candidate-select').value||0)];system={...systems[rewriteIndex],selected:candidate.indices};
      clear($('rewrite-rules'));candidate.indices.forEach(i=>$('rewrite-rules').appendChild(el('li',{},'r'+i+': '+word(system.basis[i].lhs)+' → '+word(system.basis[i].rhs))));
      $('candidate-status').textContent=candidate.accepted?'Accepted candidate':!candidate.terminating?'Strict shortlex measure failed':candidate.confluent===false?'Nonconfluent candidate':'Candidate incomplete for the declared monoid';
      $('candidate-status').className='badge '+(candidate.accepted?'good':'bad');
      $('rewrite-controls').hidden=!candidate.terminating;$('peak-panel').hidden=!candidate.terminating;
      if(!candidate.terminating)return;
      const peak=candidate.critical_pairs.find(p=>p.left_nf!==p.right_nf)||candidate.critical_pairs[0];
      $('rewrite-word').value=peak?peak.word:(candidate.indices.length?system.basis[candidate.indices[0]].lhs:'');
      fillSelect('peak-select',candidate.critical_pairs.map((p,i)=>[i,'r'+p.i+' / r'+p.j+' · offset '+p.offset+' · '+word(p.word)+(p.left_nf===p.right_nf?' · joined':' · obstruction')]));
      if(peak)$('peak-select').value=String(candidate.critical_pairs.indexOf(peak));normalizeInput();renderPeak();
    }
    function chooseRewrite(){
      rewriteIndex=Number($('rewrite-select').value||0);const candidates=certificate.rewrites[rewriteIndex].candidates;
      fillSelect('candidate-select',candidates.map((c,i)=>[i,'#'+i+' ['+c.indices.join(', ')+'] · '+(c.accepted?'accepted':!c.terminating?'measure failed':c.confluent===false?'nonconfluent':'incomplete')]));
      const accepted=candidates.findIndex(c=>c.accepted);$('candidate-select').value=String(accepted>=0?accepted:candidates.length-1);chooseCandidate();
    }
    if(systems.length){chooseRewrite();$('rewrite-select').addEventListener('change',()=>safe(chooseRewrite));$('candidate-select').addEventListener('change',()=>safe(chooseCandidate));$('rewrite-form').addEventListener('submit',event=>{event.preventDefault();safe(normalizeInput);});$('peak-select').addEventListener('change',()=>safe(renderPeak));
      for(const [id,delta] of [['rewrite-prev',-1],['rewrite-next',1],['rewrite-start',-Infinity],['rewrite-end',Infinity]])$(id).addEventListener('click',()=>safe(()=>{reduction=stepRewriteState(reduction,delta);renderReduction();}));
    } else {$('rewrite-content').hidden=true;$('rewrite-empty').hidden=false;}

    const discreteProblems=source.discrete||[];fillSelect('discrete-select',discreteProblems.map((p,i)=>[i,p.id+' · '+p.metric]));
    function chooseDiscrete(){const p=discreteProblems[Number($('discrete-select').value||0)];fillSelect('discrete-state',p.states.map(s=>[s.id,s.id+' '+fmt(s.coordinates)]));renderDiscrete();}
    function renderDiscrete(){const p=discreteProblems[Number($('discrete-select').value||0)],r=discreteRepair(p,$('discrete-state').value);$('discrete-result').textContent=(r.legal?'Legal state. ':'Illegal state. ')+(r.distance===null?'No reachable legal repair.':'Minimum distance '+r.distance+'. '+(r.unique?'Unique repair: ':'Tied repairs: ')+r.nearest.join(', ')+'.'+(r.path?' Selected path: '+r.path.join(' → '):''));}
    if(discreteProblems.length){chooseDiscrete();$('discrete-select').addEventListener('change',()=>safe(chooseDiscrete));$('discrete-state').addEventListener('change',()=>safe(renderDiscrete));}else $('discrete-panel').hidden=true;

    const problems=source.pareto||[];fillSelect('pareto-select',problems.map((p,i)=>[i,p.id]));
    function renderComparison(){const p=problems[Number($('pareto-select').value||0)],a=p.designs[Number($('compare-left').value||0)],b=p.designs[Number($('compare-right').value||0)],result=pareto(p);clear($('comparison-body'));
      if(!p.designs.length){$('compare-left-name').textContent='—';$('compare-right-name').textContent='—';$('comparison-status').textContent='No declared designs to compare.';return;}
      $('compare-left-name').textContent=a.id;$('compare-right-name').textContent=b.id;
      const labels=['Ambient dimension ↓','Rewrite cost ↓','Guard / repair cost ↓','D2 margin ↑'];labels.forEach((label,i)=>{const row=el('tr');row.appendChild(el('th',{},label));row.appendChild(el('td',{},rational(a.cost[i])));row.appendChild(el('td',{},rational(b.cost[i])));$('comparison-body').appendChild(row);});const row=el('tr');for(const [tag,text] of [['th','Law coverage'],['td',a.coverage.join(', ')],['td',b.coverage.join(', ')]])row.appendChild(el(tag,{},text));$('comparison-body').appendChild(row);
      const ab=result.dominance.some(d=>d.better===a.id&&d.worse===b.id),ba=result.dominance.some(d=>d.better===b.id&&d.worse===a.id);$('comparison-status').textContent=a.id===b.id?'Same declared design.':ab?a.id+' dominates '+b.id:ba?b.id+' dominates '+a.id:'Neither selected design dominates the other.';
    }
    function renderPareto(){
      const p=problems[Number($('pareto-select').value||0)],result=pareto(p);$('frontier-value').textContent=result.frontier.join(', ')||'none';clear($('pareto-body'));
      p.designs.forEach(d=>{const row=el('tr',{class:result.frontier.includes(d.id)?'frontier-row':''});row.appendChild(el('th',{},d.id));for(const v of d.cost)row.appendChild(el('td',{},rational(v)));row.appendChild(el('td',{},d.coverage.join(', ')));row.appendChild(el('td',{},result.frontier.includes(d.id)?'frontier':'dominated'));$('pareto-body').appendChild(row);});
      $('dominance-value').textContent=result.dominance.length?result.dominance.map(d=>d.better+' ≻ '+d.worse).join(' ; '):'No declared design dominates another.';
      fillSelect('compare-left',p.designs.map((d,i)=>[i,d.id]));fillSelect('compare-right',p.designs.map((d,i)=>[i,d.id]));$('compare-left').disabled=!p.designs.length;$('compare-right').disabled=!p.designs.length;$('compare-right').value=String(Math.min(1,p.designs.length-1));renderComparison();
      const svg=$('pareto-svg');clear(svg);if(!p.designs.length){svg.appendChild(sv('text',{x:265,y:135,'text-anchor':'middle',class:'plot-label'},'No declared designs'));return;}const xs=p.designs.map(d=>rat(d.cost[0])),ys=p.designs.map(d=>rat(d.cost[2])),loX=minQ([Z,...xs]),hiX=maxQ([...xs,loX.add(O)]),loY=minQ([Z,...ys]),hiY=maxQ([...ys,loY.add(O)]);const px=x=>50+ratio(x,loX,hiX)*430,py=y=>205-ratio(y,loY,hiY)*150;
      for(let i=0;i<=4;i++){const t=new Rat(BigInt(i),4n),x=loX.add(hiX.sub(loX).mul(t)),y=loY.add(hiY.sub(loY).mul(t));svg.appendChild(sv('line',{x1:px(x),y1:40,x2:px(x),y2:205,class:'grid-line'}));svg.appendChild(sv('line',{x1:50,y1:py(y),x2:490,y2:py(y),class:'grid-line'}));svg.appendChild(sv('text',{x:px(x),y:226,'text-anchor':'middle',class:'axis-label'},tick(x)));svg.appendChild(sv('text',{x:39,y:py(y)+4,'text-anchor':'end',class:'axis-label'},tick(y)));}
      p.designs.forEach((d,i)=>{const x=px(d.cost[0]),y=py(d.cost[2]);svg.appendChild(sv('circle',{cx:x,cy:y,r:result.frontier.includes(d.id)?7:5,class:result.frontier.includes(d.id)?'frontier-point':'dominated-point'}));svg.appendChild(sv('text',{x:x+11,y:y-9+(i%2)*22,class:'plot-label'},d.id));});
      svg.appendChild(sv('text',{x:270,y:251,'text-anchor':'middle',class:'axis-label'},'Ambient dimension →'));svg.appendChild(sv('text',{x:50,y:22,class:'axis-label'},'Guard / repair cost ↑'));
    }
    if(problems.length){renderPareto();$('pareto-select').addEventListener('change',()=>safe(renderPareto));$('compare-left').addEventListener('change',()=>safe(renderComparison));$('compare-right').addEventListener('change',()=>safe(renderComparison));}else {$('pareto-content').hidden=true;$('pareto-empty').hidden=false;$('pareto-select').hidden=true;}
    clear($('ledger-body'));for(const input of source.ledgers||[]){const result=ledger(input);for(const law of result.laws){const row=el('tr');row.appendChild(el('th',{},input.id+' / '+law.id));row.appendChild(el('td',{class:'tier tier-'+law.tier},law.tier));for(const key of ['native_failures','local_failures','external_failures'])row.appendChild(el('td',{},law[key].join(', ')||'none'));$('ledger-body').appendChild(row);}}if(!(source.ledgers||[]).length)$('ledger-panel').hidden=true;
    return {getState:()=>state,edit:x=>{state=edit(state,currentRegion,x);renderState();return state;},getRewriteState:()=>reduction};
  }
  return {parseExactJSON,rational,repair,guard,polytopeVertices,rewrite,pareto,discreteRepair,ledger,createState,edit,updateState,createRewriteState,stepRewriteState,mount};
});
