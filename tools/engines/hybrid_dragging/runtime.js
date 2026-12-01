/* Q72: exact predicates and sampled memory; floating point is for SVG only. */
(function (root, factory) {
  'use strict';
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Q72 = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  function requireThat(ok, message) { if (!ok) throw new Error(message); }
  function gcd(a, b) { a = a < 0n ? -a : a; b = b < 0n ? -b : b;
    while (b) { const r = a % b; a = b; b = r; } return a; }
  class Rational {
    constructor(n, d = 1n) {
      requireThat(typeof n === 'bigint' && typeof d === 'bigint' && d !== 0n, 'Invalid rational');
      if (d < 0n) { n = -n; d = -d; }
      const g = gcd(n, d); this.n = n / g; this.d = d / g;
      Object.freeze(this);
    }
    static from(x) {
      if (x instanceof Rational) return x;
      if (typeof x === 'bigint') return new Rational(x);
      if (typeof x === 'number') {
        requireThat(Number.isSafeInteger(x), 'Exact numbers must be safe integers or rational strings');
        return new Rational(BigInt(x));
      }
      requireThat(typeof x === 'string' && /^[+-]?\d+(?:\/[+-]?\d+)?$/.test(x), 'Invalid rational: ' + String(x));
      const a = x.split('/'); return new Rational(BigInt(a[0]), a.length === 1 ? 1n : BigInt(a[1]));
    }
    add(y) { y = Rational.from(y); return new Rational(this.n*y.d + y.n*this.d, this.d*y.d); }
    sub(y) { return this.add(Rational.from(y).neg()); }
    mul(y) { y = Rational.from(y); return new Rational(this.n*y.n, this.d*y.d); }
    div(y) { y = Rational.from(y); return new Rational(this.n*y.d, this.d*y.n); }
    neg() { return new Rational(-this.n, this.d); }
    abs() { return this.n < 0n ? this.neg() : this; }
    pow(k) { requireThat(Number.isSafeInteger(k) && k >= 0, 'Invalid polynomial exponent');
      return new Rational(this.n ** BigInt(k), this.d ** BigInt(k)); }
    cmp(y) { y = Rational.from(y); const n = this.n*y.d - y.n*this.d; return n < 0n ? -1 : n > 0n ? 1 : 0; }
    sign() { return this.n < 0n ? -1 : this.n > 0n ? 1 : 0; }
    toString() { return this.d === 1n ? String(this.n) : this.n + '/' + this.d; }
    toNumber() {
      if(this.n===0n)return 0;
      const a=this.n<0n?-this.n:this.n;
      const an=Math.max(0,a.toString(2).length-54),dn=Math.max(0,this.d.toString(2).length-54);
      return (this.n<0n?-1:1)*(Number(a>>BigInt(an))/Number(this.d>>BigInt(dn)))*Math.pow(2,an-dn);
    }
    toJSON() { return this.toString(); }
  }
  const ZERO = Rational.from(0), ONE = Rational.from(1);
  const GRID = 4096;
  function parseJSON(source) {
    // Preserve integer tokens before JSON.parse can round them. Large polynomial
    // constants become equivalent rational strings; structural integers stay
    // ordinary safe integers. Decimal/exponent JSON numbers fail closed.
    requireThat(typeof source==='string','JSON source must be a string');
    let out='',i=0;
    while(i<source.length){const c=source[i];
      if(c==='"'){const start=i++;while(i<source.length){if(source[i]==='\\'){i+=2;continue;}if(source[i++]==='"')break;}out+=source.slice(start,i);continue;}
      if(c==='-'||(c>='0'&&c<='9')){
        const m=source.slice(i).match(/^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/);
        requireThat(m,'Invalid JSON number');const token=m[0];requireThat(!/[.eE]/.test(token),'Floating JSON numbers are forbidden');
        const n=BigInt(token),limit=BigInt(Number.MAX_SAFE_INTEGER);out+=(n>limit||n<-limit)?JSON.stringify(token):token;i+=token.length;
      }else{out+=c;i++;}
    }
    return JSON.parse(out);
  }
  function determinant(a) {
    const n = a.length;
    requireThat(n > 0 && a.every(r => Array.isArray(r) && r.length === n), 'Determinant must be nonempty and square');
    const b = a.map(r => r.slice()); let result = ONE;
    for (let k=0; k<n; k++) {
      let p = k; while (p<n && b[p][k].sign() === 0) p++;
      if (p === n) return ZERO;
      if (p !== k) { [b[p], b[k]] = [b[k], b[p]]; result = result.neg(); }
      const pivot = b[k][k]; result = result.mul(pivot);
      for (let i=k+1; i<n; i++) {
        const f = b[i][k].div(pivot);
        for (let j=k+1; j<n; j++) b[i][j] = b[i][j].sub(f.mul(b[k][j]));
        b[i][k] = ZERO;
      }
    }
    return result;
  }
  function evalExpr(e, env) {
    if (!Array.isArray(e)) {
      if (typeof e === 'string' && Object.prototype.hasOwnProperty.call(env, e)) return Rational.from(env[e]);
      return Rational.from(e);
    }
    const op = e[0];
    if (op === 'add') return e.slice(1).reduce((a,x) => a.add(evalExpr(x,env)), ZERO);
    if (op === 'mul') return e.slice(1).reduce((a,x) => a.mul(evalExpr(x,env)), ONE);
    if (op === 'sub') { requireThat(e.length === 3,'sub arity'); return evalExpr(e[1],env).sub(evalExpr(e[2],env)); }
    if (op === 'neg') { requireThat(e.length === 2,'neg arity'); return evalExpr(e[1],env).neg(); }
    if (op === 'pow') { requireThat(e.length === 3,'pow arity'); return evalExpr(e[1],env).pow(e[2]); }
    if (op === 'det') {
      requireThat(e.length === 2 && Array.isArray(e[1]),'det arity');
      return determinant(e[1].map(r => r.map(x => evalExpr(x,env))));
    }
    throw new Error('Unknown polynomial operator: ' + String(op));
  }
  // Sparse expansion also checks algebraic identity of each draggable coordinate.
  function polynomial(e, variables) {
    const dim = variables.length, key0 = Array(dim).fill(0).join(',');
    const constant = r => r.sign() ? new Map([[key0,r]]) : new Map();
    function add(a,b) { const c = new Map(a); for(const [k,v] of b) {
      const w = (c.get(k)||ZERO).add(v); if(w.sign()) c.set(k,w); else c.delete(k); } return c; }
    function mul(a,b) { const c = new Map(); for(const [ka,va] of a) for(const [kb,vb] of b) {
      const aa=ka.split(',').map(Number), bb=kb.split(',').map(Number);
      const k=aa.map((v,i)=>v+bb[i]).join(','); const w=(c.get(k)||ZERO).add(va.mul(vb));
      if(w.sign()) c.set(k,w); else c.delete(k); } return c; }
    function go(x) {
      if(!Array.isArray(x)) {
        const i=variables.indexOf(x); if(i>=0) {const v=Array(dim).fill(0); v[i]=1; return new Map([[v.join(','),ONE]]);}
        return constant(Rational.from(x));
      }
      const op=x[0];
      if(op==='add') return x.slice(1).reduce((a,t)=>add(a,go(t)),new Map());
      if(op==='mul') return x.slice(1).reduce((a,t)=>mul(a,go(t)),constant(ONE));
      if(op==='neg') { requireThat(x.length===2,'neg arity'); return mul(constant(ONE.neg()),go(x[1])); }
      if(op==='sub') { requireThat(x.length===3,'sub arity'); return add(go(x[1]),mul(constant(ONE.neg()),go(x[2]))); }
      if(op==='pow') { requireThat(x.length===3&&Number.isSafeInteger(x[2])&&x[2]>=0,'pow arity/exponent');
        let p=constant(ONE), b=go(x[1]), k=x[2]; while(k) { if(k%2)p=mul(p,b); k=Math.floor(k/2); if(k)b=mul(b,b); } return p; }
      if(op==='det') {
        requireThat(x.length===2&&Array.isArray(x[1])&&x[1].length>0,'det arity');
        const m=x[1], n=m.length;
        requireThat(m.every(r=>Array.isArray(r)&&r.length===n),'det square');
        const a=m.map(r=>r.map(go));
        function expansion(row,cols) { if(row===n)return constant(ONE); let out=new Map();
          for(let j=0;j<cols.length;j++) {const sign=constant(j%2?ONE.neg():ONE);
            out=add(out,mul(sign,mul(a[row][cols[j]],expansion(row+1,cols.filter((_,i)=>i!==j)))));}
          return out; }
        return expansion(0,Array.from({length:n},(_,i)=>i));
      }
      throw new Error('Unknown polynomial operator: '+String(op));
    }
    return go(e);
  }
  function samePolynomial(a,b,vars) {
    const x=polynomial(a,vars), y=polynomial(b,vars);
    return x.size===y.size&&Array.from(x).every(([k,v])=>y.has(k)&&v.cmp(y.get(k))===0);
  }
  // Exact univariate algebra for the affine segment between pointer samples.
  // All coefficient vectors are ascending powers; [] is the zero polynomial.
  function uTrim(a){a=a.slice();while(a.length&&!a[a.length-1].sign())a.pop();return a;}
  function uAdd(a,b){return uTrim(Array.from({length:Math.max(a.length,b.length)},(_,i)=>(a[i]||ZERO).add(b[i]||ZERO)));}
  function uNeg(a){return a.map(x=>x.neg());}
  function uMul(a,b){if(!a.length||!b.length)return [];const c=Array(a.length+b.length-1).fill(ZERO);a.forEach((x,i)=>b.forEach((y,j)=>c[i+j]=c[i+j].add(x.mul(y))));return uTrim(c);}
  function uScale(a,k){return uTrim(a.map(x=>x.mul(k)));}
  function uDiv(a,b){requireThat(b.length>0,'Polynomial division by zero');const r=a.slice(),q=Array(Math.max(0,a.length-b.length+1)).fill(ZERO);
    while(r.length>=b.length){const k=r.length-b.length,f=r[r.length-1].div(b[b.length-1]);q[k]=f;for(let i=0;i<b.length;i++)r[i+k]=r[i+k].sub(f.mul(b[i]));while(r.length&&!r[r.length-1].sign())r.pop();}return [uTrim(q),r];}
  function uMonic(a){return a.length?uScale(a,ONE.div(a[a.length-1])):[];}
  function uPrimitive(a){if(!a.length)return [];let d=1n;for(const x of a)d=d/gcd(d,x.d)*x.d;const ints=a.map(x=>x.n*(d/x.d));let g=0n;for(const x of ints)g=gcd(g,x);return ints.map(x=>new Rational(x/g));}
  function uGcd(a,b){a=uPrimitive(a);b=uPrimitive(b);while(b.length){const r=uPrimitive(uDiv(a,b)[1]);a=b;b=r;}return uMonic(a);}
  function uDerivative(a){return uTrim(a.slice(1).map((x,i)=>x.mul(i+1)));}
  function uEval(a,x){let y=ZERO;for(let i=a.length-1;i>=0;i--)y=y.mul(x).add(a[i]);return y;}
  function uSquareFree(a){if(a.length<2)return uMonic(a);return uMonic(uDiv(a,uGcd(a,uDerivative(a)))[0]);}
  function uSturm(a){if(!a.length)return [];const s=[uPrimitive(a)];if(a.length<2)return s;s.push(uPrimitive(uDerivative(a)));
    while(s[s.length-1].length){const r=uPrimitive(uNeg(uDiv(s[s.length-2],s[s.length-1])[1]));if(!r.length)break;s.push(r);}return s;}
  function variations(s,x){const signs=s.map(p=>uEval(p,x).sign()).filter(Boolean);let n=0;for(let i=1;i<signs.length;i++)if(signs[i]!==signs[i-1])n++;return n;}
  function openRootCount(sf,sturm,a,b){if(sf.length<2||a.cmp(b)>=0)return 0;return variations(sturm,a)-variations(sturm,b)-(uEval(sf,b).sign()===0?1:0);}
  function isolateRoots(poly){
    const sf=uSquareFree(poly),sturm=uSturm(sf),roots=[];
    if(sf.length<2)return roots;
    const exact=x=>({exact:x.toString(),interval:[x.toString(),x.toString()]});
    if(uEval(sf,ZERO).sign()===0)roots.push(exact(ZERO));
    const stack=[{a:ZERO,b:ONE}];
    while(stack.length){const task=stack.pop();if(task.root){roots.push(exact(task.root));continue;}
      const a=task.a,b=task.b,count=openRootCount(sf,sturm,a,b);if(!count)continue;const mid=a.add(b).div(2);
      if(uEval(sf,mid).sign()===0){stack.push({a:mid,b},{root:mid},{a,b:mid});continue;}
      if(count===1&&uEval(poly,a).sign()!==0&&uEval(poly,b).sign()!==0){roots.push({exact:null,interval:[a.toString(),b.toString()]});continue;}
      stack.push({a:mid,b},{a,b:mid});
    }
    if(uEval(sf,ONE).sign()===0)roots.push(exact(ONE));
    function rootOf(a,r){if(!a.length)return true;if(r.exact!==null)return uEval(a,Rational.from(r.exact)).sign()===0;
      const g=uGcd(sf,a);return openRootCount(g,uSturm(g),Rational.from(r.interval[0]),Rational.from(r.interval[1]))>0;}
    for(const r of roots){let p=poly,m=0;while(p.length&&rootOf(p,r)){m++;p=uDerivative(p);}r.multiplicity=m;r.event=r.exact==='0'||r.exact==='1'?'endpoint':m%2?'crossing':'tangency';}
    return roots;
  }
  function analyzePolynomial(coefficients){const p=uTrim(coefficients.map(Rational.from));
    if(!p.length)return {kind:'identically_zero',roots:[],signs:[0],endpoint_signs:[0,0]};
    const roots=isolateRoots(p),attained=new Set([uEval(p,ZERO).sign(),uEval(p,ONE).sign()]);
    if(roots.length)attained.add(0);let cursor=ZERO;
    for(const r of roots){const lo=Rational.from(r.interval[0]),hi=Rational.from(r.interval[1]);
      attained.add(uEval(p,lo).sign());attained.add(uEval(p,hi).sign());if(cursor.cmp(lo)<0)attained.add(uEval(p,cursor.add(lo).div(2)).sign());cursor=hi;}
    if(cursor.cmp(ONE)<0)attained.add(uEval(p,cursor.add(ONE).div(2)).sign());
    return {kind:'nonzero',roots,signs:Array.from(attained).sort((a,b)=>a-b),endpoint_signs:[uEval(p,ZERO).sign(),uEval(p,ONE).sign()]};
  }
  function restrictPolynomial(p,a,b){let result=[];for(const [key,value] of p){let term=[value];const powers=key.split(',').map(Number);
      for(let i=0;i<powers.length;i++){let power=powers[i],factor=[Rational.from(a[i]),Rational.from(b[i]).sub(a[i])];while(power){if(power%2)term=uMul(term,factor);power=Math.floor(power/2);if(power)factor=uMul(factor,factor);}}
      result=uAdd(result,term);}return result;}
  const wallPolynomialCache=new WeakMap();
  function segmentEvents(spec,a,b){
    prepare(spec);evaluate(spec,a);evaluate(spec,b);
    let polys=wallPolynomialCache.get(spec);if(!polys){polys=(spec.walls||[]).map(w=>polynomial(w.expr,spec.variables));wallPolynomialCache.set(spec,polys);}
    const restricted=polys.map(p=>restrictPolynomial(p,a,b)),squareFree=restricted.map(uSquareFree),sturm=squareFree.map(uSturm);
    let joint=[ONE],active=[ONE];squareFree.forEach((p,i)=>{if(p.length>1){joint=uMonic(uMul(uDiv(joint,uGcd(joint,p))[0],p));
      if(uEval(p,ZERO).sign()===0||uEval(p,ONE).sign()===0||openRootCount(p,sturm[i],ZERO,ONE)>0)active=uMonic(uMul(uDiv(active,uGcd(active,p))[0],p));}});
    // Factors with no root on [0,1] cannot change any root count, midpoint-root
    // decision, or endpoint-zero decision used by deterministic isolation.
    // Removing them before Sturm construction preserves every reported event.
    const roots=isolateRoots(active),events=[],walls=spec.walls||[];
    function signsAt(t){return restricted.map(p=>uEval(p,t).sign());}
    roots.forEach((root,i)=>{
      const lo=Rational.from(root.interval[0]),hi=Rational.from(root.interval[1]),mid=lo.add(hi).div(2);
      const participating=restricted.map((p,k)=>p.length>0&&(root.exact!==null?uEval(p,mid).sign()===0:openRootCount(squareFree[k],sturm[k],lo,hi)>0));
      let before=null,after=null;
      if(root.exact==='0')after=signsAt(hi.add(i+1<roots.length?roots[i+1].interval[0]:ONE).div(2));
      else if(root.exact==='1')before=signsAt(lo.add(i?roots[i-1].interval[1]:ZERO).div(2));
      else if(root.exact!==null){before=signsAt(lo.add(i?roots[i-1].interval[1]:ZERO).div(2));after=signsAt(hi.add(i+1<roots.length?roots[i+1].interval[0]:ONE).div(2));}
      else{before=signsAt(lo);after=signsAt(hi);}
      const at=signsAt(mid).map((s,k)=>participating[k]?0:s),ids=walls.filter((_,k)=>participating[k]).map(w=>w.id),matched=[];
      if(before&&after)for(const rule of spec.event_rules||[])if(ids.includes(rule.wall)&&guard(rule.before,signMap(spec,before))&&guard(rule.at,signMap(spec,at))&&guard(rule.after,signMap(spec,after)))matched.push(rule);
      const status=!matched.length?'none':new Set(matched.map(r=>r.wall)).size>1?'ambiguous_simultaneous':matched.length>1?'ambiguous_rules':'ordered';
      events.push({root,walls:ids,before_signs:before,at_signs:at,after_signs:after,before_state:before?stateFor(spec,before):null,at_state:stateFor(spec,at),after_state:after?stateFor(spec,after):null,actions:matched.map(r=>r.action),action_status:status});
    });
    return {polynomial:joint.map(String),events,wall_following:walls.filter((_,i)=>!restricted[i].length).map(w=>w.id)};
  }
  const invariantPolynomialCache=new WeakMap();
  function segmentInvariants(spec,a,b,invariants){return invariants.map(inv=>{
    let p=invariantPolynomialCache.get(inv);if(!p){p=polynomial(inv.expr,spec.variables);invariantPolynomialCache.set(inv,p);}
    const restriction=restrictPolynomial(p,a,b),analysis=analyzePolynomial(restriction),rel=inv.relation;
    requireThat(['>','>=','=','<=','<'].includes(rel),'Unknown invariant relation');
    const holds=analysis.signs.every(s=>rel==='>'?s>0:rel==='>='?s>=0:rel==='='?s===0:rel==='<='?s<=0:s<0);
    return {id:inv.id,polynomial:restriction.map(String),relation:rel,analysis,holds};
  });}
  function guard(g, signs) {
    if(g===undefined) return true;
    if(typeof g==='boolean') return g;
    requireThat(g&&typeof g==='object'&&!Array.isArray(g),'Invalid guard');
    const keys=Object.keys(g);
    if(keys.length===2&&keys.includes('wall')&&keys.includes('in')) {
      requireThat(Object.prototype.hasOwnProperty.call(signs,g.wall),'Unknown guard wall: '+g.wall);
      requireThat(Array.isArray(g.in)&&g.in.every(x=>Number.isInteger(x)&&x>=-1&&x<=1),'Invalid guard signs');
      return g.in.includes(signs[g.wall]);
    }
    if(keys.length===1&&keys[0]==='all') {requireThat(Array.isArray(g.all),'Invalid all guard');return g.all.map(t=>guard(t,signs)).every(Boolean);}
    if(keys.length===1&&keys[0]==='any') {requireThat(Array.isArray(g.any),'Invalid any guard');return g.any.map(t=>guard(t,signs)).some(Boolean);}
    if(keys.length===1&&keys[0]==='not') return !guard(g.not,signs);
    throw new Error('Unknown guard form');
  }
  function unique(records,label) {
    requireThat(Array.isArray(records),'Expected '+label+' list'); const ids=records.map(x=>x.id);
    requireThat(ids.every(x=>typeof x==='string'&&x.length>0)&&new Set(ids).size===ids.length,'Invalid/duplicate '+label+' IDs');
  }
  function validateSpec(spec) {
    requireThat(spec&&spec.schema==='q72-1','Unsupported Q72 schema');
    const v=spec.variables;
    requireThat(Array.isArray(v)&&v.length>0&&v.every(x=>typeof x==='string'&&x.length>0&&!/^[+-]?\d+(?:\/[+-]?\d+)?$/.test(x))&&new Set(v).size===v.length,'Invalid variables');
    requireThat(Array.isArray(spec.bounds)&&spec.bounds.length===v.length,'Bounds dimension');
    spec.bounds.forEach(b=>requireThat(Array.isArray(b)&&b.length===2&&Rational.from(b[0]).cmp(b[1])<0,'Invalid bounds'));
    requireThat(Rational.from(spec.eta).sign()>0,'eta must be positive');
    const walls=spec.walls||[], signs=Object.create(null), env=Object.create(null);
    v.forEach(x=>env[x]=ZERO); unique(walls,'wall');
    walls.forEach(w=>{requireThat(Rational.from(w.scale===undefined?1:w.scale).sign()>0,'wall scale must be positive'); polynomial(w.expr,v); signs[w.id]=0;});
    (spec.event_rules||[]).forEach(r=>{requireThat(Object.prototype.hasOwnProperty.call(signs,r.wall)&&typeof r.action==='string'&&r.action.length>0,'Invalid event rule');guard(r.before,signs);guard(r.at,signs);guard(r.after,signs);});
    unique(spec.facts||[],'fact'); (spec.facts||[]).forEach(f=>guard(f.guard,signs));
    const scene=spec.scene||{}, points=scene.points||[]; unique(points,'scene point');
    const pointMap=new Map(points.map(p=>[p.id,p]));
    points.forEach(p=>{requireThat(Array.isArray(p.xy)&&p.xy.length===2,'Point xy');p.xy.forEach(e=>polynomial(e,v));guard(p.guard,signs);});
    unique(scene.segments||[],'segment'); (scene.segments||[]).forEach(s=>{requireThat(pointMap.has(s.a)&&pointMap.has(s.b),'Unknown segment endpoint');guard(s.guard,signs);});
    unique(scene.polygons||[],'polygon'); (scene.polygons||[]).forEach(p=>{requireThat(Array.isArray(p.vertices)&&p.vertices.length>=3&&p.vertices.every(x=>pointMap.has(x)),'Unknown polygon vertex');guard(p.guard,signs);});
    (scene.handles||[]).forEach(h=>{
      requireThat(pointMap.has(h.point)&&Array.isArray(h.variables)&&h.variables.length===2,'Invalid handle');
      h.variables.forEach((k,axis)=>{
        requireThat(Number.isSafeInteger(k)&&k>=-1&&k<v.length,'Invalid handle variable');
        if(k>=0)requireThat(samePolynomial(pointMap.get(h.point).xy[axis],v[k],v),'Handle coordinate must equal its variable');
      });
      requireThat(h.variables[0]===-1||h.variables[0]!==h.variables[1],'Handle axes must refer to distinct variables');
    });
    if(Object.prototype.hasOwnProperty.call(scene,'view'))requireThat(Array.isArray(scene.view)&&scene.view.length===4&&Rational.from(scene.view[0]).cmp(scene.view[1])<0&&Rational.from(scene.view[2]).cmp(scene.view[3])<0,'Invalid scene view');
    return spec;
  }
  const checked=new WeakSet();
  function prepare(spec) {if(!checked.has(spec)){validateSpec(spec);checked.add(spec);}return spec;}
  function signMap(spec,signs) {const out=Object.create(null);(spec.walls||[]).forEach((w,i)=>out[w.id]=signs[i]);return out;}
  function stateFor(spec,signs) {const m=signMap(spec,signs);return (spec.facts||[]).filter(f=>guard(f.guard,m)).map(f=>f.id);}
  function evaluate(spec, point) {
    prepare(spec); requireThat(Array.isArray(point)&&point.length===spec.variables.length,'Point dimension');
    const p=point.map(Rational.from), env=Object.create(null);
    p.forEach((x,i)=>{requireThat(x.cmp(spec.bounds[i][0])>=0&&x.cmp(spec.bounds[i][1])<=0,'Point outside bounds');env[spec.variables[i]]=x;});
    const values=(spec.walls||[]).map(w=>evalExpr(w.expr,env));
    const normalized=values.map((x,i)=>x.div(spec.walls[i].scale===undefined?1:spec.walls[i].scale));
    const signs=values.map(x=>x.sign());
    return {point:p.map(String),values:values.map(String),normalized:normalized.map(String),signs,facts:stateFor(spec,signs)};
  }
  function step(spec,point,previous) {
    const now=evaluate(spec,point), actual=now.signs;
    let retained=previous?previous.retained_signs.slice():actual.slice();
    let updated=!previous;
    if(previous&&!actual.includes(0)) {
      const changes=actual.map((x,i)=>x===retained[i]?-1:i).filter(i=>i>=0);
      if(changes.length&&changes.every(i=>Rational.from(now.normalized[i]).abs().cmp(spec.eta)>=0)) {retained=actual.slice();updated=true;}
    }
    return {point:now.point,values:now.values,normalized:now.normalized,
      actual_signs:actual,retained_signs:retained,actual_state:now.facts,
      retained_state:stateFor(spec,retained),updated};
  }
  function replay(spec,points) {let prev=null;return points.map(p=>(prev=step(spec,p,prev)));}
  function interpolate(vertices, progress) {
    requireThat(Array.isArray(vertices)&&vertices.length>=2,'Path requires two vertices');
    const t=Rational.from(progress);requireThat(t.cmp(0)>=0&&t.cmp(1)<=0,'Progress outside [0,1]');
    const n=vertices.length-1, s=t.mul(n); let edge=Number(s.n/s.d); if(edge===n)edge=n-1;
    const u=s.sub(edge), a=vertices[edge], b=vertices[edge+1];
    requireThat(a.length===b.length,'Path vertex dimension');
    return a.map((x,i)=>Rational.from(x).mul(ONE.sub(u)).add(Rational.from(b[i]).mul(u)).toString());
  }
  function compareCertifiedRoot(value,root,coefficients) {
    // The isolated checker has established that the joint polynomial is square
    // free and this interval isolates one simple root. Its sign then determines
    // the side at every rational point within the isolator; no float is used.
    const t=Rational.from(value);
    if(root.exact!==null&&root.exact!==undefined)return t.cmp(root.exact);
    const lo=Rational.from(root.interval[0]),hi=Rational.from(root.interval[1]);
    requireThat(lo.cmp(hi)<0,'Invalid root isolator');
    if(t.cmp(lo)<=0)return -1;if(t.cmp(hi)>=0)return 1;
    function at(x){let out=ZERO;for(let i=coefficients.length-1;i>=0;i--)out=out.mul(x).add(coefficients[i]);return out.sign();}
    const left=at(lo),right=at(hi),s=at(t);
    requireThat(left!==0&&right===-left,'Expected a checked simple-root isolator');
    return s===0?0:s===left?-1:1;
  }
  function certifiedActionPrefix(edges,progress) {
    const position=Rational.from(progress).mul(edges.length),word=[];
    for(let i=0;i<edges.length;i++){
      const t=position.sub(i);if(t.cmp(0)<0)break;
      const joint=edges[i].joint;if(!joint)continue;
      for(const e of joint.events||[]){
        if(e.action_status!=='ordered')continue;
        if(t.cmp(1)>0||compareCertifiedRoot(t,e.root,joint.polynomial)>0)word.push(...e.actions);
      }
    }
    return word;
  }
  function quantize(bounds, fraction) {
    requireThat(Number.isFinite(fraction),'Invalid pointer coordinate');
    const k=Math.max(0,Math.min(GRID,Math.round(fraction*GRID)));
    return Rational.from(bounds[0]).add(Rational.from(bounds[1]).sub(bounds[0]).mul(new Rational(BigInt(k),BigInt(GRID)))).toString();
  }
  function reduceWord(word) {const out=[];for(const a of word){if(out.length&&out[out.length-1]===-a)out.pop();else out.push(a);}return out;}
  function substitute(word,action) {let out=[];for(const a of word){const b=action[Math.abs(a)-1];requireThat(b!==undefined,'Free group letter outside degree');out=reduceWord(out.concat(a>0?b:b.slice().reverse().map(x=>-x)));}return out;}
  function cornerActions(corner) {
    const n=corner.degree;requireThat(Number.isSafeInteger(n)&&n>0,'Invalid action degree');
    requireThat(corner.expect==='equal'||corner.expect==='different','Invalid corner expectation');
    const generators=corner.generators;
    requireThat(generators&&typeof generators==='object'&&!Array.isArray(generators),'Generators must map IDs to actions');
    const finite=corner.kind==='finite_action';
    requireThat(finite||corner.kind==='free_group_action','Unknown corner kind');
    for(const a of Object.values(generators)) {
      requireThat(Array.isArray(a)&&a.length===n,'Action degree mismatch');
      if(finite)requireThat(a.every(x=>Number.isInteger(x)&&x>=0&&x<n)&&new Set(a).size===n,'Invalid permutation');
      else requireThat(a.every(w=>Array.isArray(w)&&w.every(x=>Number.isInteger(x)&&x!==0&&Math.abs(x)<=n)&&JSON.stringify(w)===JSON.stringify(reduceWord(w))),'Invalid reduced free-group action');
    }
    const identity=Array.from({length:n},(_,i)=>finite?i:[i+1]);
    function action(word) {let a=identity.map(x=>Array.isArray(x)?x.slice():x);for(const id of word){requireThat(Object.prototype.hasOwnProperty.call(generators,id),'Unknown action generator');const g=generators[id];a=finite?a.map(x=>g[x]):a.map(w=>substitute(w,g));}return a;}
    for(const [a,b] of corner.inverses||[]) requireThat(JSON.stringify(action([a,b]))===JSON.stringify(identity)&&JSON.stringify(action([b,a]))===JSON.stringify(identity),'Invalid inverse pair');
    const lhs=action(corner.lhs),rhs=action(corner.rhs),equal=JSON.stringify(lhs)===JSON.stringify(rhs);
    return {lhs,rhs,equal,expect:corner.expect,passes:equal===(corner.expect==='equal'),identity,action};
  }

  // Rendering approximation. It never participates in a sign, fact, or latch decision.
  function floatExpr(e,env) {
    if(!Array.isArray(e))return typeof e==='string'&&Object.prototype.hasOwnProperty.call(env,e)?env[e]:Rational.from(e).toNumber();
    const op=e[0];
    if(op==='add')return e.slice(1).reduce((s,x)=>s+floatExpr(x,env),0);
    if(op==='mul')return e.slice(1).reduce((s,x)=>s*floatExpr(x,env),1);
    if(op==='sub')return floatExpr(e[1],env)-floatExpr(e[2],env);
    if(op==='neg')return -floatExpr(e[1],env);
    if(op==='pow')return Math.pow(floatExpr(e[1],env),e[2]);
    if(op==='det') {
      const a=e[1].map(r=>r.map(x=>floatExpr(x,env))), n=a.length;let det=1;
      for(let k=0;k<n;k++){let p=k;for(let i=k+1;i<n;i++)if(Math.abs(a[i][k])>Math.abs(a[p][k]))p=i;
        if(a[p][k]===0)return 0;if(p!==k){[a[p],a[k]]=[a[k],a[p]];det=-det;}const pivot=a[k][k];det*=pivot;
        for(let i=k+1;i<n;i++){const f=a[i][k]/pivot;for(let j=k+1;j<n;j++)a[i][j]-=f*a[k][j];}}
      return det;
    }
    throw new Error('Unknown float polynomial operator');
  }
  const COLORS=['#7dd3fc','#fda4af','#c4b5fd','#fde68a','#6ee7b7','#f9a8d4','#a5b4fc','#fdba74'];
  function mount(specs,certificates,doc) {
    requireThat(Array.isArray(specs)&&specs.length>0,'No specifications');specs.forEach(prepare);
    certificates=certificates||[];
    const win=doc.defaultView||globalThis;
    const host=doc.getElementById('q72-app')||doc.body;
    while(host.firstChild)host.removeChild(host.firstChild);
    function el(tag,parent,attrs,text) {const x=doc.createElement(tag);for(const [k,v] of Object.entries(attrs||{})){
      if(k==='class')x.className=v;else x.setAttribute(k,String(v));}if(text!==undefined)x.textContent=String(text);if(parent)parent.appendChild(x);return x;}
    function svgEl(tag,parent,attrs,text) {const x=doc.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs||{}))x.setAttribute(k,String(v));if(text!==undefined)x.textContent=String(text);if(parent)parent.appendChild(x);return x;}
    function clear(x){while(x.firstChild)x.removeChild(x.firstChild);}
    const top=el('header',host,{class:'app-header'});el('div',top,{class:'eyebrow'},'Q72 · HYBRID D2 LAB');
    el('h1',top,{},'Continuous geometry. Exact discrete state.');
    el('p',top,{class:'lede'},'Drag the parameter marker or a highlighted scene handle. Exact rational predicates classify every sampled point; delayed memory is reported separately.');
    const toolbar=el('div',host,{class:'toolbar'});
    const worldLabel=el('label',toolbar,{},'System '),worldSelect=el('select',worldLabel,{id:'q72-world','aria-label':'System'});
    specs.forEach((s,i)=>el('option',worldSelect,{value:i},s.title||s.id));
    const sampleLabel=el('label',toolbar,{},'Start '),sampleSelect=el('select',sampleLabel,{id:'q72-sample','aria-label':'Starting sample'});
    const resetButton=el('button',toolbar,{id:'q72-reset',type:'button'},'Reset memory');
    const message=el('p',host,{id:'q72-status',class:'status','aria-live':'polite'});
    const layout=el('div',host,{class:'plot-grid'}),parameterCard=el('section',layout,{class:'card'}),geometryCard=el('section',layout,{class:'card'});
    const parameterHeading=el('div',parameterCard,{class:'card-heading'});el('h2',parameterHeading,{},'Parameter slice');
    const axes=el('div',parameterHeading,{class:'axes'}),xLabel=el('label',axes,{},'x '),xSelect=el('select',xLabel,{id:'q72-axis-x','aria-label':'Horizontal parameter'});
    const yLabel=el('label',axes,{},'y '),ySelect=el('select',yLabel,{id:'q72-axis-y','aria-label':'Vertical parameter'});
    const parameterSvg=svgEl('svg',parameterCard,{id:'q72-parameter',viewBox:'0 0 640 480',role:'img','aria-label':'Parameter walls and draggable pointer',preserveAspectRatio:'none'});
    const legend=el('div',parameterCard,{class:'legend'});
    el('p',parameterCard,{class:'caption'},'Solid: sampled zero contours. Dashed: scalar levels ±η. Shading: |w/scale| ≤ η. The raster drawing is approximate; a contour may be missed at this resolution. Other parameters remain fixed.');
    el('h2',geometryCard,{},'Mathematical scene');
    const geometrySvg=svgEl('svg',geometryCard,{id:'q72-geometry',viewBox:'0 0 640 480',role:'img','aria-label':'Live mathematical geometry',preserveAspectRatio:'none'});
    el('p',geometryCard,{class:'caption'},'Geometry uses actual wall signs. Highlighted points are draggable. No crossfade or delayed polygon is presented as an intermediate mathematical state.');
    const controls=el('section',host,{class:'card controls'});el('h2',controls,{},'Coordinates');const sliderHost=el('div',controls,{class:'sliders'});
    el('p',controls,{class:'caption'},'Pointer and slider coordinates use 4096 equal rational steps per bound interval. Text fields accept exact integers or a/b. Playback uses exact rational affine interpolation before SVG conversion.');
    const states=el('div',host,{class:'state-grid'}),actualCard=el('section',states,{class:'card'}),retainedCard=el('section',states,{class:'card'});
    el('h2',actualCard,{},'Actual mathematical state');const actualPanel=el('pre',actualCard,{id:'q72-actual'});
    el('h2',retainedCard,{},'Retained sampled state');const retainedPanel=el('pre',retainedCard,{id:'q72-retained'});
    el('p',retainedCard,{class:'caption'},'The entire sign vector updates together. A zero sign prevents updating. Every changed wall must reach its scalar threshold. Delay can persist indefinitely; the latch has no global progress or spatial-lag bound.');
    const wallCard=el('section',host,{class:'card'});el('h2',wallCard,{},'Exact wall diagnostics');const wallTable=el('table',wallCard,{id:'q72-wall-table'});
    const eventDetails=el('details',wallCard,{});el('summary',eventDetails,{},'Latest exact pointer-segment events');const eventPanel=el('pre',eventDetails,{id:'q72-live-events'});
    el('p',wallCard,{class:'caption'},'Every affine segment between live samples is restricted exactly. Sturm isolation resolves crossings, tangencies, simultaneous events, and wall-following strata. Branch transport stops at an unresolved action order or failed bound-path invariant. This does not impose geometric invariants on arbitrary dragging.');
    const motionCard=el('section',host,{class:'card'});el('h2',motionCard,{},'Certified between paths');
    const motionToolbar=el('div',motionCard,{class:'toolbar'}),motionSelect=el('select',motionToolbar,{id:'q72-motion','aria-label':'Certified path'});
    const playButton=el('button',motionToolbar,{id:'q72-play',type:'button'},'Play path'),stopButton=el('button',motionToolbar,{id:'q72-stop',type:'button'},'Stop');
    const progress=el('input',motionToolbar,{id:'q72-progress',type:'range',min:0,max:GRID,step:1,value:0,'aria-label':'Path progress'});
    const motionPanel=el('pre',motionCard,{id:'q72-motion-report'});
    el('p',motionCard,{class:'caption'},'Playback follows the auto-selected certified catalogue path, including generated grid-waypoint candidates, or a certified bound corner path. Each affine edge preserves its checked invariants. Rejected candidates stay diagnostic only. Live drags receive exact wall-event analysis; only the explicitly listed invariants are checked for branch validity.');
    const cornerCard=el('section',host,{class:'card'});el('h2',cornerCard,{},'Corner action and branch diagnostics');const cornerPanel=el('div',cornerCard,{id:'q72-corners'});
    const notes=el('section',host,{class:'card notes'});el('h2',notes,{},'Scope');const notesBody=el('div',notes,{});

    let index=0,spec=specs[0],certificate=null,point=[],previous=null,history=[],axisX=0,axisY=spec.variables.length>1?1:-1;
    let sliderInputs=[],textInputs=[],selectedMotions=[],animation=null,drag=null,parameterBackground=null,bgKey='';
    let liveBranches=new Map(),cornerRenderers=new Map(),branchProblems=new Map(),segmentHistory=[];
    function currentCertificate() {return certificates.find(c=>c&&(c.world_id===spec.id||c.id===spec.id||c.spec_id===spec.id))||certificates[index]||null;}
    function defaultPoint(){return spec.samples&&spec.samples.length?spec.samples[0].point.slice():spec.bounds.map(b=>Rational.from(b[0]).add(b[1]).div(2).toString());}
    function setMessage(text,error=false){message.textContent=text;message.className=error?'status error':'status';}
    function stop(){if(animation!==null&&win.cancelAnimationFrame)win.cancelAnimationFrame(animation);animation=null;}
    function transport(a,b,joint){
      const problems=[];
      for(const c of spec.corners||[]){if(branchProblems.has(c.id))continue;let problem=null;
        const paths=(spec.paths||[]).filter(p=>p.id===c.lhs_path||p.id===c.rhs_path),invariants=paths.flatMap(p=>p.invariants||[]);
        const failed=segmentInvariants(spec,a,b,invariants).filter(i=>!i.holds);
        if(failed.length)problem='failed bound-path invariant: '+failed.map(i=>i.id).join(', ');
        const ambiguous=joint.events.find(e=>e.action_status==='ambiguous_rules'||e.action_status==='ambiguous_simultaneous');
        if(!problem&&ambiguous)problem=ambiguous.action_status+' on '+ambiguous.walls.join(', ');
        const endpoint=joint.events.find(e=>e.root.event==='endpoint'&&(spec.event_rules||[]).some(r=>e.walls.includes(r.wall)&&guard(r.at,signMap(spec,e.at_signs))));
        if(!problem&&endpoint)problem='endpoint action stratum: incoming/outgoing crossing is not determined by this segment';
        if(!problem&&(spec.event_rules||[]).some(r=>joint.wall_following.includes(r.wall)))problem='action wall-following stratum';
        const actions=joint.events.filter(e=>e.action_status==='ordered').flatMap(e=>e.actions);
        const unknown=actions.find(id=>!Object.prototype.hasOwnProperty.call(c.generators,id));
        if(!problem&&unknown)problem='action has no generator in this register: '+unknown;
        if(problem){branchProblems.set(c.id,problem);problems.push({corner:c.id,reason:problem});}
        else if(liveBranches.has(c.id))liveBranches.get(c.id).push(...actions);
        if(cornerRenderers.has(c.id))cornerRenderers.get(c.id)();
      }
      return problems;
    }
    function setPoint(p,options={}) {
      const next=step(spec,p,options.reset?null:previous);
      if(options.reset){history=[];segmentHistory=[];}
      else if(previous&&options.transport!==false&&previous.point.some((x,i)=>x!==next.point[i])){
        const joint=segmentEvents(spec,previous.point,next.point),record={a:previous.point.slice(),b:next.point.slice(),joint};
        record.branch_problems=transport(record.a,record.b,joint);segmentHistory.push(record);
      }
      point=next.point;previous=next;history.push(next);render();return next;
    }
    function reset(p){stop();branchProblems=new Map();for(const id of liveBranches.keys())liveBranches.set(id,[]);for(const show of cornerRenderers.values())show();const state=setPoint(p||defaultPoint(),{reset:true});
      if((spec.corners||[]).length)transport(point,point,segmentEvents(spec,point,point));return state;}
    function parameterBounds(){return [spec.bounds[axisX].map(x=>Rational.from(x).toNumber()),axisY>=0?spec.bounds[axisY].map(x=>Rational.from(x).toNumber()):[-1,1]];}
    function pointToPlot(p){const b=parameterBounds();return [40+(Rational.from(p[axisX]).toNumber()-b[0][0])/(b[0][1]-b[0][0])*560,axisY<0?240:440-(Rational.from(p[axisY]).toNumber()-b[1][0])/(b[1][1]-b[1][0])*400];}
    function pointerPoint(event,target,geometry=false,vars=null) {
      const rect=target.getBoundingClientRect();const sx=(event.clientX-rect.left)/rect.width*640,sy=(event.clientY-rect.top)/rect.height*480;
      const p=point.slice();
      if(!geometry){p[axisX]=quantize(spec.bounds[axisX],(sx-40)/560);if(axisY>=0)p[axisY]=quantize(spec.bounds[axisY],(440-sy)/400);}
      else {const view=sceneView();const coords=[view[0]+(sx-40)/560*(view[1]-view[0]),view[2]+(440-sy)/400*(view[3]-view[2])];
        vars.forEach((k,a)=>{if(k>=0){const b=spec.bounds[k].map(x=>Rational.from(x).toNumber());p[k]=quantize(spec.bounds[k],(coords[a]-b[0])/(b[1]-b[0]));}});}
      return p;
    }
    function pointerStart(event,geometry,vars) {stop();drag={geometry,vars};if(event.preventDefault)event.preventDefault();
      const target=geometry?geometrySvg:parameterSvg;if(target.setPointerCapture&&event.pointerId!==undefined)target.setPointerCapture(event.pointerId);
      setMessage('Live drag: exact affine wall events and atomic sampled memory. Branch validity uses the bound-path invariants.');setPoint(pointerPoint(event,target,geometry,vars));}
    parameterSvg.addEventListener('pointerdown',e=>pointerStart(e,false,null));
    function move(e,geometry){if(drag&&drag.geometry===geometry)setPoint(pointerPoint(e,geometry?geometrySvg:parameterSvg,geometry,drag.vars));}
    parameterSvg.addEventListener('pointermove',e=>move(e,false));geometrySvg.addEventListener('pointermove',e=>move(e,true));
    for(const target of [parameterSvg,geometrySvg])for(const type of ['pointerup','pointercancel','lostpointercapture'])target.addEventListener(type,()=>{drag=null;});

    function wallBackground(){
      const fixed=point.filter((_,i)=>i!==axisX&&i!==axisY);const key=JSON.stringify([index,axisX,axisY,fixed]);
      if(parameterBackground&&key===bgKey)return parameterBackground;
      bgKey=key;const group=svgEl('g',null,{'data-layer':'wall-map'});
      svgEl('rect',group,{x:40,y:40,width:560,height:400,fill:'#0c1729',stroke:'#30415b'});
      const bounds=parameterBounds(),nx=56,ny=40,env=Object.create(null);spec.variables.forEach((v,i)=>env[v]=Rational.from(point[i]).toNumber());
      const eta=Rational.from(spec.eta).toNumber();
      (spec.walls||[]).forEach((wall,wi)=>{
        const color=COLORS[wi%COLORS.length],scale=Rational.from(wall.scale===undefined?1:wall.scale).toNumber(),grid=[];
        for(let j=0;j<=ny;j++){const row=[];for(let i=0;i<=nx;i++){
          env[spec.variables[axisX]]=bounds[0][0]+(bounds[0][1]-bounds[0][0])*i/nx;
          if(axisY>=0)env[spec.variables[axisY]]=bounds[1][1]-(bounds[1][1]-bounds[1][0])*j/ny;
          row.push(floatExpr(wall.expr,env)/scale);}grid.push(row);}
        let band='';for(let j=0;j<ny;j++)for(let i=0;i<nx;i++) {
          const m=(grid[j][i]+grid[j][i+1]+grid[j+1][i]+grid[j+1][i+1])/4;
          if(Number.isFinite(m)&&Math.abs(m)<=eta)band+='M'+(40+i*10)+' '+(40+j*10)+'h10v10h-10z';
        }
        if(band)svgEl('path',group,{d:band,fill:color,opacity:0.09});
        for(const level of [-eta,0,eta]) {
          let d='';for(let j=0;j<ny;j++)for(let i=0;i<nx;i++) {
            const corners=[[i,j],[i+1,j],[i+1,j+1],[i,j+1]],hits=[];
            for(let k=0;k<4;k++){const a=corners[k],b=corners[(k+1)%4],va=grid[a[1]][a[0]]-level,vb=grid[b[1]][b[0]]-level;
              if(!Number.isFinite(va)||!Number.isFinite(vb))continue;
              if(va===0&&vb===0){d+='M'+(40+a[0]*10)+' '+(40+a[1]*10)+'L'+(40+b[0]*10)+' '+(40+b[1]*10);}
              else if((va<=0&&vb>0)||(vb<=0&&va>0)){const t=va/(va-vb);hits.push([40+(a[0]+(b[0]-a[0])*t)*10,40+(a[1]+(b[1]-a[1])*t)*10]);}}
            for(let k=0;k+1<hits.length;k+=2)d+='M'+hits[k][0]+' '+hits[k][1]+'L'+hits[k+1][0]+' '+hits[k+1][1];
          }
          if(d)svgEl('path',group,{d,fill:'none',stroke:color,'stroke-width':level===0?1.8:0.9,'stroke-dasharray':level===0?'none':'4 5',opacity:level===0?0.85:0.45});
        }
      });
      svgEl('text',group,{x:320,y:474,'text-anchor':'middle',fill:'#aabbcf','font-size':14},spec.variables[axisX]);
      svgEl('text',group,{x:12,y:240,'text-anchor':'middle',fill:'#aabbcf','font-size':14},axisY>=0?spec.variables[axisY]:'fixed');
      for(const x of [0,1])svgEl('text',group,{x:40+x*560,y:459,'text-anchor':x?'end':'start',fill:'#8497b2','font-size':11},bounds[0][x]);
      if(axisY>=0)for(const y of [0,1])svgEl('text',group,{x:38,y:y?43:440,'text-anchor':'end',fill:'#8497b2','font-size':11},bounds[1][y]);
      parameterBackground=group;return group;
    }
    function sceneView(){const s=spec.scene||{};return s.view?s.view.map(x=>Rational.from(x).toNumber()):[-3,3,-3,3];}
    function renderGeometry() {
      clear(geometrySvg);const scene=spec.scene||{},view=sceneView(),env=Object.create(null),sm=signMap(spec,previous.actual_signs),positions=new Map();
      spec.variables.forEach((v,i)=>env[v]=Rational.from(point[i]));
      function xy(p){return [40+(p[0]-view[0])/(view[1]-view[0])*560,440-(p[1]-view[2])/(view[3]-view[2])*400];}
      svgEl('rect',geometrySvg,{x:40,y:40,width:560,height:400,fill:'#0c1729',stroke:'#30415b'});
      (scene.points||[]).forEach(p=>{if(guard(p.guard,sm))positions.set(p.id,xy(p.xy.map(e=>evalExpr(e,env).toNumber())));});
      (scene.polygons||[]).forEach((p,i)=>{if(guard(p.guard,sm)&&p.vertices.every(id=>positions.has(id)))svgEl('polygon',geometrySvg,{points:p.vertices.map(id=>positions.get(id).join(',')).join(' '),fill:COLORS[i%COLORS.length],'fill-opacity':0.14,stroke:COLORS[i%COLORS.length],'stroke-width':1.5});});
      (scene.segments||[]).forEach((s,i)=>{if(guard(s.guard,sm)&&positions.has(s.a)&&positions.has(s.b)){const a=positions.get(s.a),b=positions.get(s.b);svgEl('line',geometrySvg,{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:COLORS[i%COLORS.length],'stroke-width':2});}});
      (scene.points||[]).forEach(p=>{if(!positions.has(p.id))return;const q=positions.get(p.id),handle=(scene.handles||[]).find(h=>h.point===p.id);
        if(handle)svgEl('circle',geometrySvg,{cx:q[0],cy:q[1],r:15,fill:'#67e8f9','fill-opacity':0.12});
        const c=svgEl('circle',geometrySvg,{cx:q[0],cy:q[1],r:handle?7:4,fill:handle?'#67e8f9':'#e2e8f0',stroke:'#0c1729','stroke-width':2,'data-handle':handle?p.id:'',class:handle?'drag-handle':''});
        if(handle)c.addEventListener('pointerdown',e=>{if(e.stopPropagation)e.stopPropagation();pointerStart(e,true,handle.variables);});
        if(p.label)svgEl('text',geometrySvg,{x:q[0]+10,y:q[1]-10,fill:'#dae6f5','font-size':13},p.label);
      });
      if(!(scene.points||[]).length)svgEl('text',geometrySvg,{x:320,y:240,'text-anchor':'middle',fill:'#aabbcf','font-size':14},'No scene primitives supplied; drag in parameter space.');
    }
    function render(){
      clear(parameterSvg);parameterSvg.appendChild(wallBackground());
      const last=history.slice(-200).map(r=>pointToPlot(r.point));if(last.length>1)svgEl('polyline',parameterSvg,{points:last.map(x=>x.join(',')).join(' '),fill:'none',stroke:'#dbeafe',opacity:0.45,'stroke-width':1.5});
      const q=pointToPlot(point);svgEl('circle',parameterSvg,{cx:q[0],cy:q[1],r:12,fill:'#ffffff',opacity:0.12});svgEl('circle',parameterSvg,{cx:q[0],cy:q[1],r:5,fill:'#ffffff',stroke:'#0f172a','stroke-width':2});
      renderGeometry();
      sliderInputs.forEach((s,i)=>{const b=spec.bounds[i],f=Rational.from(point[i]).sub(b[0]).div(Rational.from(b[1]).sub(b[0])).toNumber();s.value=String(Math.round(f*GRID));textInputs[i].value=point[i];});
      const zero=(spec.walls||[]).filter((_,i)=>previous.actual_signs[i]===0).map(w=>w.id);
      actualPanel.textContent='point: ['+point.join(', ')+']\nsigns: ['+previous.actual_signs.join(', ')+']\n'+(zero.length?'zero stratum: '+zero.join(', '):'open sign region; connectedness is not inferred')+'\nfacts: '+(previous.actual_state.join(', ')||'∅');
      const delayed=previous.actual_signs.some((x,i)=>x!==previous.retained_signs[i]);
      retainedPanel.textContent='signs: ['+previous.retained_signs.join(', ')+']\n'+(previous.retained_signs.includes(0)?'retained stratum label':'retained sampled sign vector')+'\nfacts: '+(previous.retained_state.join(', ')||'∅')+'\n'+(delayed?'DELAYED: differs from current mathematical state':'Agrees with current mathematical state')+'\nη = '+Rational.from(spec.eta)+' (normalized scalar)';
      clear(wallTable);const head=el('tr',el('thead',wallTable,{}),{});['Wall','w / scale','Actual','Retained','Band'].forEach(x=>el('th',head,{},x));const body=el('tbody',wallTable,{});
      (spec.walls||[]).forEach((w,i)=>{const row=el('tr',body,{});[w.id,previous.normalized[i],previous.actual_signs[i],previous.retained_signs[i],Rational.from(previous.normalized[i]).abs().cmp(spec.eta)<0?'inside':Rational.from(previous.normalized[i]).abs().cmp(spec.eta)===0?'threshold':'outside'].forEach(x=>el('td',row,{},x));});
      eventPanel.textContent=segmentHistory.length?JSON.stringify(segmentHistory[segmentHistory.length-1],null,2):'No live affine segment since the latest reset.';
    }
    function buildCoordinates(){clear(sliderHost);sliderInputs=[];textInputs=[];spec.variables.forEach((v,i)=>{
      const row=el('label',sliderHost,{class:'slider-row'});el('span',row,{},v);
      const s=el('input',row,{id:'q72-slider-'+i,type:'range',min:0,max:GRID,step:1,'aria-label':v+' slider'}),t=el('input',row,{id:'q72-input-'+i,type:'text','aria-label':v+' exact rational',spellcheck:'false'});
      sliderInputs.push(s);textInputs.push(t);
      s.addEventListener('input',()=>{stop();const p=point.slice();p[i]=quantize(spec.bounds[i],Number(s.value)/GRID);setPoint(p);setMessage('Slider input: exact rational sample.');});
      t.addEventListener('change',()=>{try{stop();const p=point.slice();p[i]=Rational.from(t.value.trim()).toString();setPoint(p);setMessage('Exact rational coordinate accepted.');}catch(e){setMessage(e.message,true);t.value=point[i];}});
    });}
    function buildMotions(){clear(motionSelect);selectedMotions=[];const reports=[];
      const decisions=certificate&&(certificate.homotopies||certificate.homotopy_results)||[];
      (spec.homotopies||[]).forEach(h=>{
        const d=decisions.find(x=>x.id===h.id);reports.push({id:h.id,certificate:d||'No certificate supplied; playback disabled'});
        if(!d)return;const selected=d.selected===undefined?d.selected_index:d.selected,chosen=Array.isArray(d.candidates)?d.candidates.find(c=>c.index===selected):null;
        const raw=h.candidates&&h.candidates[selected],vertices=chosen&&chosen.vertices||raw&&raw.vertices;
        if(Number.isInteger(selected)&&selected>=0&&d.status==='certified'&&chosen&&chosen.legal===true&&vertices)selectedMotions.push({id:h.id,vertices,invariants:(h.invariants||[]).concat(raw&&raw.invariants||[]),decision:d,edge_certificates:chosen.edges,type:'catalogue'});
      });
      const bound=new Set((spec.corners||[]).flatMap(c=>[c.lhs_path,c.rhs_path]).filter(Boolean));
      (spec.paths||[]).filter(p=>bound.has(p.id)).forEach(p=>{const d=certificate&&(certificate.paths||[]).find(x=>x.id===p.id);reports.push({id:p.id,kind:'bound corner path',certificate:d||'No certificate supplied; playback disabled'});
        if(d&&d.legal===true)selectedMotions.push({id:p.id,vertices:p.vertices,invariants:p.invariants||[],decision:d,edge_certificates:d.edges,type:'corner_path'});});
      selectedMotions.forEach((m,i)=>el('option',motionSelect,{value:i},m.id));
      if(!selectedMotions.length)el('option',motionSelect,{value:''},'No certified candidate available');
      playButton.disabled=!selectedMotions.length;progress.disabled=!selectedMotions.length;
      motionPanel.textContent=JSON.stringify(reports.length?reports:'No catalogue homotopies supplied.',null,2);
    }
    function playbackTransport(m,t){
      // An explicit scrub/playback starts all registers at identity, independently
      // of whether a displayed corner happened to name this path. Each register
      // enforces its own invariants and generator vocabulary along the prefix.
      branchProblems=new Map();for(const id of liveBranches.keys())liveBranches.set(id,[]);
      if(!(spec.corners||[]).length)return;
      const start=m.vertices[0];transport(start,start,segmentEvents(spec,start,start));
      const position=t.mul(m.vertices.length-1);
      for(let i=0;i<m.vertices.length-1;i++){
        const local=position.sub(i);if(local.cmp(0)<=0)break;
        const end=local.cmp(1)>=0?ONE:local,a=m.vertices[i],b=interpolate([a,m.vertices[i+1]],end);
        const edge=m.edge_certificates&&m.edge_certificates[i],joint=edge&&edge.joint||segmentEvents(spec,a,m.vertices[i+1]);
        const events=[];for(const e of joint.events){const side=compareCertifiedRoot(end,e.root,joint.polynomial);
          if(side>0)events.push(e);else if(side===0)events.push(e.action_status==='ordered'?{...e,actions:[]}:e);}
        transport(a,b,{...joint,events});
      }
      for(const show of cornerRenderers.values())show();
    }
    function playbackAt(k,resetMemory=false){const m=selectedMotions[Number(motionSelect.value||0)];requireThat(m,'No certified legal path selected');
      const t=new Rational(BigInt(Math.max(0,Math.min(GRID,Math.round(k)))),BigInt(GRID));
      progress.value=String(Math.round(k));const state=setPoint(interpolate(m.vertices,t),{reset:resetMemory,transport:false});
      playbackTransport(m,t);
      return state;}
    function play(){stop();if(!selectedMotions.length)return;playbackAt(0,true);setMessage('Playing the selected certified piecewise-affine path. Exact facts and delayed memory remain separate.');
      const request=win.requestAnimationFrame?win.requestAnimationFrame.bind(win):null;if(!request){playbackAt(GRID);return;}
      let start=null;function frame(time){if(start===null)start=time;const t=Math.min(1,(time-start)/4000);playbackAt(Math.round(t*GRID));if(t<1)animation=request(frame);else animation=null;}animation=request(frame);}
    playButton.addEventListener('click',play);stopButton.addEventListener('click',stop);
    progress.addEventListener('input',()=>{stop();try{playbackAt(Number(progress.value));}catch(e){setMessage(e.message,true);}});
    motionSelect.addEventListener('change',()=>{stop();if(selectedMotions.length)playbackAt(0,true);});
    function buildCorners(){clear(cornerPanel);liveBranches=new Map();cornerRenderers=new Map();branchProblems=new Map();
      if(!(spec.corners||[]).length){el('p',cornerPanel,{class:'caption'},'No corner action records supplied.');return;}
      (spec.corners||[]).forEach(c=>{const section=el('div',cornerPanel,{class:'corner'});el('h3',section,{},c.id);
        try{const a=cornerActions(c);liveBranches.set(c.id,[]);const pre=el('pre',section,{});
          function show(){const word=liveBranches.get(c.id),transport=a.action(word);pre.textContent='kind: '+c.kind+' · degree: '+c.degree+'\nLHS: '+JSON.stringify(c.lhs)+' → '+JSON.stringify(a.lhs)+'\nRHS: '+JSON.stringify(c.rhs)+' → '+JSON.stringify(a.rhs)+'\n'+(a.equal?'Actions equal':'Actions different')+' · expected '+c.expect+' · '+(a.passes?'PASS':'FAIL')+'\nselected branch word: '+JSON.stringify(word)+'\ntransport: '+JSON.stringify(transport)+'\n'+(branchProblems.has(c.id)?'UNRESOLVED: '+branchProblems.get(c.id)+'\nThe displayed register is its last resolved value.':JSON.stringify(transport)===JSON.stringify(a.identity)?'Identity transport':'Nonidentity transport: explicit history is retained.');}
          cornerRenderers.set(c.id,show);
          const bar=el('div',section,{class:'toolbar'});Object.keys(c.generators).forEach(id=>{const b=el('button',bar,{type:'button'},id);b.addEventListener('click',()=>{if(branchProblems.has(c.id)){setMessage('Reset this unresolved branch explicitly before applying another generator.',true);return;}liveBranches.get(c.id).push(id);show();});});
          const b=el('button',bar,{type:'button'},'Reset branch');b.addEventListener('click',()=>{liveBranches.set(c.id,[]);branchProblems.delete(c.id);transport(point,point,segmentEvents(spec,point,point));show();});show();
          const certifiedCorner=certificate&&(certificate.corners||[]).find(x=>x.id===c.id);
          if(certifiedCorner&&certifiedCorner.path_binding){el('h3',section,{},'Certified ordered path events');el('pre',section,{},JSON.stringify(certifiedCorner.path_binding,null,2));}
          if(c.explanation||c.geometry)el('p',section,{class:'caption'},typeof(c.explanation||c.geometry)==='string'?(c.explanation||c.geometry):JSON.stringify(c.explanation||c.geometry));
        }catch(e){el('pre',section,{class:'error'},e.message);}
      });
      el('p',cornerPanel,{class:'caption'},'Live pointer segments transport the exact ordered event-rule actions. For each register, all invariants attached to its two bound paths must hold on the whole segment. Ambiguous actions, relevant endpoint strata, wall-following, failed invariants, and missing generators leave it unresolved until an explicit reset or certified restart. Every certified-path scrub recomputes every displayed register from identity along that path prefix, with each register’s own validity checks.');
    }
    function selectWorld(i){stop();index=Number(i);requireThat(Number.isInteger(index)&&index>=0&&index<specs.length,'Unknown system');spec=specs[index];worldSelect.value=String(index);certificate=currentCertificate();axisX=0;axisY=spec.variables.length>1?1:-1;
      clear(xSelect);clear(ySelect);spec.variables.forEach((v,k)=>{el('option',xSelect,{value:k},v);el('option',ySelect,{value:k},v);});if(axisY<0)el('option',ySelect,{value:-1},'fixed');xSelect.value=String(axisX);ySelect.value=String(axisY);ySelect.disabled=spec.variables.length===1;
      clear(sampleSelect);(spec.samples||[]).forEach((s,k)=>el('option',sampleSelect,{value:k},s.id));if(!(spec.samples||[]).length)el('option',sampleSelect,{value:0},'Bound midpoint');sampleSelect.value='0';
      parameterBackground=null;bgKey='';buildCoordinates();buildMotions();buildCorners();clear(legend);(spec.walls||[]).forEach((w,k)=>{const x=el('span',legend,{},w.id);x.style.color=COLORS[k%COLORS.length];});
      clear(notesBody);(spec.notes||[]).forEach(n=>el('p',notesBody,{},typeof n==='string'?n:JSON.stringify(n)));el('p',notesBody,{class:'caption'},'Zero loci and fact guards define exact strata. A sign vector may label disconnected regions. Legal catalogue playback proves only its listed invariants and does not solve arbitrary motion planning. Offline runtime: no external assets or network calls.');
      reset();setMessage('Drag a point, choose a start sample, or play a certified path.');
    }
    worldSelect.addEventListener('change',()=>selectWorld(worldSelect.value));sampleSelect.addEventListener('change',()=>{const samples=spec.samples||[];reset(samples.length?samples[Number(sampleSelect.value)].point:defaultPoint());});resetButton.addEventListener('click',()=>reset(point));
    xSelect.addEventListener('change',()=>{const x=Number(xSelect.value);if(x===axisY){axisY=axisX;ySelect.value=String(axisY);}axisX=x;render();});
    ySelect.addEventListener('change',()=>{const y=Number(ySelect.value);if(y===axisX){axisX=axisY;xSelect.value=String(axisX);}axisY=y;render();});
    const controller={selectWorld,reset,setPoint,play,stop,playbackAt,
      get spec(){return spec;},get certificate(){return certificate;},get point(){return point.slice();},get history(){return history.slice();},get state(){return previous;},
      get axes(){return [axisX,axisY];},get motions(){return selectedMotions.slice();},get branchWords(){return Object.fromEntries(Array.from(liveBranches,([k,v])=>[k,v.slice()]));},get branchProblems(){return Object.fromEntries(branchProblems);},get segments(){return segmentHistory.slice();},parameterSvg,geometrySvg,doc,pointToPlot};
    selectWorld(0);return controller;
  }
  return {Rational,parseJSON,evalExpr,polynomial,samePolynomial,restrictPolynomial,analyzePolynomial,segmentEvents,segmentInvariants,validateSpec,evaluate,step,replay,interpolate,compareCertifiedRoot,certifiedActionPrefix,quantize,guard,cornerActions,mount,GRID};
});
