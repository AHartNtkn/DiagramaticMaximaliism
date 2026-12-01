/* Q66 offline exact geometry. No network, dependencies, floating-point decisions,
 * or game-name dispatch. Floating-point conversion occurs only in SVG drawing. */
(function (host, factory) {
  'use strict';
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (host) host.Q66 = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  function gcd(a, b) { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) [a, b] = [b, a % b]; return a; }
  class Rational {
    constructor(n, d = 1n) {
      if (d === 0n) throw new Error('Zero rational denominator');
      if (d < 0n) { n = -n; d = -d; }
      const g = gcd(n, d); this.n = n / g; this.d = d / g;
    }
    add(q) { q = rat(q); return new Rational(this.n*q.d + q.n*this.d, this.d*q.d); }
    sub(q) { q = rat(q); return new Rational(this.n*q.d - q.n*this.d, this.d*q.d); }
    mul(q) { q = rat(q); return new Rational(this.n*q.n, this.d*q.d); }
    div(q) { q = rat(q); return new Rational(this.n*q.d, this.d*q.n); }
    neg() { return new Rational(-this.n, this.d); }
    cmp(q) { q = rat(q); const n = this.n*q.d - q.n*this.d; return n < 0n ? -1 : n > 0n ? 1 : 0; }
    toString() { return this.d === 1n ? String(this.n) : `${this.n}/${this.d}`; }
    toJSON() { return this.toString(); }
  }
  function rat(value) {
    if (value instanceof Rational) return value;
    if (typeof value === 'bigint') return new Rational(value);
    if (typeof value === 'number') {
      if (!Number.isSafeInteger(value)) throw new Error('Exact arithmetic accepts only safe integer numbers; use a string');
      return new Rational(BigInt(value));
    }
    if (typeof value !== 'string') throw new Error('A rational must be an integer, fraction, or decimal string');
    const s = value.trim();
    if (/^[+-]?\d+\/[+-]?\d+$/.test(s)) { const [n,d] = s.split('/'); return new Rational(BigInt(n),BigInt(d)); }
    const match = /^([+-]?)(\d*)(?:\.(\d*))?(?:[eE]([+-]?\d+))?$/.exec(s);
    if (!match || !(match[2] || match[3])) throw new Error(`Invalid rational ${s}`);
    const exponent = BigInt(match[4] || '0') - BigInt((match[3] || '').length);
    if (exponent > 10000n || exponent < -10000n) throw new Error('Rational exponent exceeds finite input bound');
    let n = BigInt((match[2] || '0') + (match[3] || '')); if (match[1] === '-') n = -n;
    return exponent >= 0n ? new Rational(n * 10n**exponent) : new Rational(n, 10n**(-exponent));
  }
  const Z = rat(0), O = rat(1);
  const str = q => rat(q).toString();
  const zeros = n => Array.from({length:n}, () => Z);
  const unit = (n,i) => Array.from({length:n}, (_,j) => i === j ? O : Z);
  const dot = (a,b) => a.reduce((s,q,i) => s.add(rat(q).mul(b[i])), Z);
  const sum = a => a.reduce((s,q) => s.add(q), Z);
  const compareVector = (a,b) => { for (let i=0;i<a.length;i++) { const c=rat(a[i]).cmp(b[i]); if (c) return c; } return 0; };
  const vectorKey = a => a.map(str).join(',');
  const uniqueVectors = a => [...new Map(a.map(v => [vectorKey(v),v])).values()].sort(compareVector);
  const strings = a => a.map(v => Array.isArray(v) ? strings(v) : str(v));
  function* combinations(n,k,start=0,chosen=[]) {
    if (k === 0) { yield chosen; return; }
    for (let i=start;i<=n-k;i++) yield* combinations(n,k-1,i+1,chosen.concat(i));
  }
  function subsets(n) { const out=[]; for (let k=1;k<=n;k++) out.push(...combinations(n,k)); return out; }

  function rref(rows, columns) {
    const a=rows.map(r=>r.map(rat)); let p=0; const pivots=[];
    for(let j=0;j<columns && p<a.length;j++) {
      let r=p; while(r<a.length && a[r][j].n===0n) r++;
      if(r===a.length) continue;
      [a[p],a[r]]=[a[r],a[p]];
      const v=a[p][j]; a[p]=a[p].map(q=>q.div(v));
      for(let i=0;i<a.length;i++) if(i!==p && a[i][j].n!==0n) {
        const f=a[i][j]; a[i]=a[i].map((q,k)=>q.sub(f.mul(a[p][k])));
      }
      pivots.push(j); p++;
    }
    return {rows:a,rank:p,pivots};
  }
  function rank(rows,columns) { return rows.length ? rref(rows,columns === undefined ? rows[0].length : columns).rank : 0; }
  function linearUnique(rows, rhs, n) {
    const result=rref(rows.map((r,i)=>r.concat([rhs[i]])),n);
    for(const r of result.rows) if(r.slice(0,n).every(q=>q.n===0n) && r[n].n!==0n) return null;
    if(result.rank<n) return null;
    const x=zeros(n); result.pivots.forEach((p,i)=>x[p]=result.rows[i][n]); return x;
  }
  function affineDimension(vertices) {
    if (!vertices.length) return -1;
    return rank(vertices.slice(1).map(v=>v.map((q,i)=>q.sub(vertices[0][i]))),vertices[0].length);
  }
  function generalVertices(n, equalities, inequalities) {
    const erows=equalities.map(e=>e.a), eb=equalities.map(e=>e.b), r=rank(erows,n), out=[];
    for (const selected of combinations(inequalities.length,n-r)) {
      const active=selected.map(i=>inequalities[i]);
      const v=linearUnique(erows.concat(active.map(e=>e.a)),eb.concat(active.map(e=>e.b)),n);
      if(v && inequalities.every(e=>dot(e.a,v).cmp(e.b)>=0) && equalities.every(e=>dot(e.a,v).cmp(e.b)===0)) out.push(v);
    }
    return uniqueVectors(out);
  }

  /* Incremental clipping of a simplex. A crossing pair defines an edge exactly
   * when its common active rows, together with sum(x)=1, have rank n-1. This
   * remains valid when earlier halfspaces lower the affine dimension. */
  function simplexVertices(n, extra) {
    let vertices=Array.from({length:n},(_,i)=>unit(n,i));
    const rows=Array.from({length:n},(_,i)=>unit(n,i));
    const one=Array.from({length:n},()=>O);
    for(const raw of extra) {
      const h=raw.map(rat); if(h.every(q=>q.n===0n)) continue;
      const signed=vertices.map(v=>({v,f:dot(h,v)}));
      const pos=signed.filter(v=>v.f.n>0n), neg=signed.filter(v=>v.f.n<0n);
      const keep=signed.filter(v=>v.f.n>=0n).map(v=>v.v);
      if(pos.length && neg.length) {
        const active=v=>rows.filter(a=>dot(a,v).n===0n);
        const posActive=pos.map(p=>active(p.v));
        for(let pi=0;pi<pos.length;pi++) for(const m of neg) {
          const p=pos[pi], common=posActive[pi].filter(a=>dot(a,m.v).n===0n);
          if(common.length+1<n-1 || rank([one].concat(common),n)!==n-1) continue;
          const denominator=p.f.sub(m.f);
          keep.push(p.v.map((q,i)=>p.f.mul(m.v[i]).sub(m.f.mul(q)).div(denominator)));
        }
      }
      vertices=uniqueVectors(keep); rows.push(h);
      if(!vertices.length) break;
    }
    return uniqueVectors(vertices);
  }
  function barycenter(vertices) {
    if(!vertices.length) throw new Error('Empty polytope has no barycenter');
    return vertices[0].map((_,i)=>sum(vertices.map(v=>v[i])).div(vertices.length));
  }
  function normalizeGame(game) {
    if(!game || !Array.isArray(game.A) || !Array.isArray(game.B) || !game.A.length || !game.A[0].length) throw new Error('Expected nonempty bimatrix A,B');
    const m=game.A.length,n=game.A[0].length;
    if(game.B.length!==m || game.A.some(r=>r.length!==n) || game.B.some(r=>r.length!==n)) throw new Error('Bimatrix dimensions disagree');
    return {players:game.players || ['Player 1','Player 2'],strategies:game.strategies || [Array.from({length:m},(_,i)=>`r${i}`),Array.from({length:n},(_,i)=>`c${i}`)],A:game.A.map(r=>r.map(rat)),B:game.B.map(r=>r.map(rat))};
  }
  function product(x,y) { return x.flatMap(p=>y.map(q=>rat(p).mul(q))); }
  function expected(game,x,y) { const joint=product(x,y); return [dot(game.A.flat(),joint),dot(game.B.flat(),joint)]; }
  function supportVertices(payoffs, supportedActions, possibleOwn, player) {
    const k=possibleOwn.length, reference=supportedActions[0], count=player===0 ? payoffs[0].length : payoffs.length;
    const difference=(j,l)=>possibleOwn.map(i=>player===0 ? payoffs[i][j].sub(payoffs[i][l]) : payoffs[j][i].sub(payoffs[l][i]));
    const rows=[];
    for(let j=0;j<count;j++) if(j!==reference) {
      const h=difference(reference,j); rows.push(h);
      if(supportedActions.includes(j)) rows.push(h.map(q=>q.neg()));
    }
    return simplexVertices(k,rows);
  }
  function expand(v,indices,n) { const out=zeros(n); indices.forEach((j,i)=>out[j]=v[i]); return out; }
  function isPointInCell(game,x,y,cell) {
    if(x.some((q,i)=>q.n!==0n && !cell.I.includes(i)) || y.some((q,j)=>q.n!==0n && !cell.J.includes(j))) return false;
    const u=game.A.map(row=>dot(row,y));
    const v=game.B[0].map((_,j)=>dot(game.B.map(row=>row[j]),x));
    return cell.I.every(i=>u[i].cmp(u[cell.I[0]])===0) && cell.J.every(j=>v[j].cmp(v[cell.J[0]])===0);
  }
  function solveNash(game) {
    const m=game.A.length,n=game.A[0].length,cells=[];
    for(const I of subsets(m)) for(const J of subsets(n)) {
      const xv=supportVertices(game.B,J,I,0),yv=supportVertices(game.A,I,J,1);
      if(!xv.length || !yv.length || barycenter(xv).some(q=>q.n<=0n) || barycenter(yv).some(q=>q.n<=0n)) continue;
      const xs=xv.map(v=>expand(v,I,m)),ys=yv.map(v=>expand(v,J,n));
      cells.push({I,J,x_vertices:xs,y_vertices:ys,dimension:affineDimension(xs)+affineDimension(ys)});
    }
    const positive=cells.filter(c=>c.dimension>0),unique=new Map();
    for(const c of cells.filter(c=>c.dimension===0)) {
      const x=c.x_vertices[0],y=c.y_vertices[0];
      if(positive.some(d=>isPointInCell(game,x,y,d))) continue;
      unique.set(`${vectorKey(x)}|${vectorKey(y)}`,{x,y,payoffs:expected(game,x,y),joint:product(x,y)});
    }
    const isolated=[...unique.values()].sort((a,b)=>compareVector(a.x.concat(a.y),b.x.concat(b.y)));
    const pure=[];
    for(let i=0;i<m;i++) for(let j=0;j<n;j++) if(game.A.every(r=>r[j].cmp(game.A[i][j])<=0) && game.B[i].every(q=>q.cmp(game.B[i][j])<=0)) pure.push([i,j]);
    return {cells,isolated,pure,cardinality:positive.length ? 'continuum' : isolated.length,support_pairs:cells.map(c=>[c.I,c.J])};
  }
  function solveCE(game) {
    const m=game.A.length,n=game.A[0].length,d=m*n, inequalities=Array.from({length:d},(_,i)=>unit(d,i));
    for(let i=0;i<m;i++) for(let k=0;k<m;k++) if(i!==k) {
      const h=zeros(d); for(let j=0;j<n;j++) h[i*n+j]=game.A[i][j].sub(game.A[k][j]); inequalities.push(h);
    }
    for(let j=0;j<n;j++) for(let k=0;k<n;k++) if(j!==k) {
      const h=zeros(d); for(let i=0;i<m;i++) h[i*n+j]=game.B[i][j].sub(game.B[i][k]); inequalities.push(h);
    }
    const vertices=simplexVertices(d,inequalities.slice(d));
    return {inequalities,vertices,dimension:affineDimension(vertices)};
  }
  function solveEnvelopes(game) {
    const m=game.A.length,n=game.A[0].length;
    const row=Array.from({length:m},(_,i)=>({strategy:i,vertices:simplexVertices(n,game.A.filter((_,k)=>k!==i).map(r=>game.A[i].map((q,j)=>q.sub(r[j]))))}));
    const column=Array.from({length:n},(_,j)=>({strategy:j,vertices:simplexVertices(m,Array.from({length:n},(_,k)=>k).filter(k=>k!==j).map(k=>game.B.map(r=>r[j].sub(r[k]))))}));
    return {row,column};
  }
  function solveDomination(game) {
    const result=[];
    for(let player=0;player<2;player++) {
      const payoffs=player===0 ? game.A : game.B[0].map((_,j)=>game.B.map(row=>row[j]));
      const m=payoffs.length,n=payoffs[0].length;
      for(let target=0;target<m;target++) {
        const eq=[{a:Array.from({length:m+1},(_,i)=>i<m ? O : Z),b:O}];
        const ineq=Array.from({length:m},(_,i)=>({a:unit(m+1,i),b:Z}));
        for(let j=0;j<n;j++) ineq.push({a:payoffs.map(r=>r[j]).concat([rat(-1)]),b:payoffs[target][j]});
        const vertices=generalVertices(m+1,eq,ineq);
        let best=null;
        for(const v of vertices) if(!best || v[m].cmp(best[m])>0 || (v[m].cmp(best[m])===0 && compareVector(v,best)<0)) best=v;
        if(best && best[m].n>0n) result.push({player,strategy:target,weights:best.slice(0,m),margin:best[m]});
      }
    }
    return result;
  }
  function solve(gameInput) {
    const game=normalizeGame(gameInput),nash=solveNash(game),ce=solveCE(game),envelopes=solveEnvelopes(game),domination=solveDomination(game);
    const welfare=game.A.flat().map((q,i)=>q.add(game.B.flat()[i]));
    let nm=null,cm=null,witness=null;
    for(const c of nash.cells) for(const x of c.x_vertices) for(const y of c.y_vertices) { const w=dot(welfare,product(x,y)); if(nm===null || w.cmp(nm)>0) nm=w; }
    for(const v of ce.vertices) { const w=dot(welfare,v); if(cm===null || w.cmp(cm)>0) {cm=w;witness=v;} }
    if(nm===null || cm===null) throw new Error('Finite bimatrix game unexpectedly has no equilibrium');
    const gap=cm.sub(nm);
    return JSON.parse(JSON.stringify({nash,ce,envelopes,domination,welfare:{nash_max:nm,ce_max:cm,witness:gap.n>0n?witness:null,gap}}));
  }

  function evaluateFamily(family,value) {
    const t=rat(value);
    const segment=family.segments.find(s=>t.cmp(s.lo)>=0 && t.cmp(s.hi)<=0);
    if(!segment) throw new Error(`Parameter ${t} lies outside the declared domain`);
    const evaluate=matrix=>matrix.map(row=>row.map(coefficients=>coefficients.reduceRight((q,c)=>q.mul(t).add(c),Z).toString()));
    return {kind:'normal',id:`${family.id}@${t}`,title:family.title,players:family.players,strategies:family.strategies,A:evaluate(segment.A),B:evaluate(segment.B)};
  }
  function inspectJoint(gameInput,solution,jointInput,reduction) {
    const game=normalizeGame(gameInput),m=game.A.length,n=game.A[0].length;
    if(jointInput.length!==m*n) throw new Error('Joint probability vector has the wrong dimension');
    const joint=jointInput.map(rat),x=zeros(m),y=zeros(n);
    joint.forEach((q,k)=>{x[Math.floor(k/n)]=x[Math.floor(k/n)].add(q);y[k%n]=y[k%n].add(q);});
    const slacks=solution.ce.inequalities.map(h=>dot(h,joint));
    const validProbability=sum(joint).cmp(O)===0 && joint.every(q=>q.n>=0n);
    const independent=product(x,y).every((q,k)=>q.cmp(joint[k])===0);
    let terminalProbabilities=null;
    if(reduction) {
      terminalProbabilities=reduction.terminals.map((_,k)=>dot(joint,reduction.terminal_distributions.flatMap(row=>row.map(law=>rat(law[k])))));
    }
    const rowValues=game.A.map(row=>dot(row,y));
    const columnValues=game.B[0].map((_,j)=>dot(game.B.map(row=>row[j]),x));
    return JSON.parse(JSON.stringify({joint,x,y,slacks,isCE:validProbability&&slacks.every(q=>q.n>=0n),validProbability,independent,payoffs:[dot(game.A.flat(),joint),dot(game.B.flat(),joint)],rowValues,columnValues,terminalProbabilities}));
  }
  function convexHull(points) {
    const sorted=uniqueVectors(points.map(v=>v.map(rat)));
    if(sorted.length<3) return strings(sorted);
    const cross=(o,a,b)=>a[0].sub(o[0]).mul(b[1].sub(o[1])).sub(a[1].sub(o[1]).mul(b[0].sub(o[0])));
    const half=pts=>{const out=[];for(const p of pts){while(out.length>=2 && cross(out[out.length-2],out[out.length-1],p).n<=0n)out.pop();out.push(p);}return out;};
    const lower=half(sorted),upper=half([...sorted].reverse());lower.pop();upper.pop();return strings(lower.concat(upper));
  }

  const PALETTE=['#117a78','#c16c22','#7552a0','#be4062','#456fb2','#6a792c','#696969'];
  const color=i=>PALETTE[i%PALETTE.length];
  const escape=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const vector=v=>`(${v.map(escape).join(', ')})`;
  /* This conversion is used only for pixel positions, SVG dimensions, and the
   * browser's approximate slider handle. No predicate or solver consumes it. */
  const pixel=q=>{q=rat(q);return Number(q.n)/Number(q.d);};
  const svg=(body,w=560,h=300,title='Exact geometry, approximate drawing coordinates')=>`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${escape(title)}"><title>${escape(title)}</title>${body}</svg>`;
  const txt=(x,y,s,extra='')=>`<text x="${x}" y="${y}" ${extra}>${escape(s)}</text>`;
  const circ=(x,y,r,extra='')=>`<circle cx="${x}" cy="${y}" r="${r}" ${extra}/>`;
  const line=(x1,y1,x2,y2,extra='')=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" ${extra}/>`;
  const extrema=values=>values.reduce((a,q)=>[rat(q).cmp(a[0])<0?rat(q):a[0],rat(q).cmp(a[1])>0?rat(q):a[1]],[rat(values[0]),rat(values[0])]);
  const plotPoint=(q,w=430,h=210,ox=65,oy=250)=>[ox+w*pixel(q[0]),oy-h*pixel(q[1])];
  const pointString=(points,plot)=>points.map(p=>plot(p).join(',')).join(' ');
  function hullShape(points,plot,extra) {
    const hull=convexHull(points);
    if(hull.length===0)return '';
    if(hull.length===1){const [x,y]=plot(hull[0]);return circ(x,y,5,extra);}
    if(hull.length===2){const p=plot(hull[0]),q=plot(hull[1]);return line(...p,...q,extra);}
    return `<polygon points="${pointString(hull,plot)}" ${extra}/>`;
  }
  function matrixHTML(state) {
    const {game,inspection}=state,m=game.A.length,n=game.A[0].length;
    const head=game.strategies[1].map((s,j)=>`<th scope="col">${escape(s)}<small>y${j} = ${inspection.y[j]}</small></th>`).join('');
    const rows=game.A.map((row,i)=>`<tr><th scope="row">${escape(game.strategies[0][i])}<small>x${i} = ${inspection.x[i]}</small></th>${row.map((a,j)=>{
      const p=inspection.joint[i*n+j],active=rat(p).n>0n;
      return `<td class="${active?'active-cell':''}"><button data-cell="${i},${j}" title="Inspect the pure joint law at this cell"><strong>(${escape(a)}, ${escape(game.B[i][j])})</strong><small>μ${i}${j} = ${p}</small></button></td>`;
    }).join('')}</tr>`).join('');
    return `<p class="eyebrow">Rows: ${escape(game.players[0])} · columns: ${escape(game.players[1])}</p><div class="table-scroll"><table class="payoffs"><thead><tr><th>Payoff pair</th>${head}</tr></thead><tbody>${rows}</tbody></table></div><p class="note">A cell click selects that pure joint law. Highlighted cells have positive probability in the selected full joint vector.</p><p>Expected payoff pair: <strong>${vector(inspection.payoffs)}</strong>.</p>`;
  }
  function declaredTree(game) {
    const nodes=[{id:'sim-root',player:0,info:'sim-row',edges:game.strategies[0].map((s,i)=>({action:s,to:`sim-${i}`}))}];
    for(let i=0;i<game.A.length;i++) {
      nodes.push({id:`sim-${i}`,player:1,info:'sim-column',edges:game.strategies[1].map((s,j)=>({action:s,to:`sim-${i}-${j}`}))});
      for(let j=0;j<game.A[0].length;j++)nodes.push({id:`sim-${i}-${j}`,payoffs:[game.A[i][j],game.B[i][j]],jointIndex:i*game.A[0].length+j});
    }
    return {root:'sim-root',nodes};
  }
  function treeHTML(state) {
    const original=state.entry.spec.kind==='tree',spec=original?state.entry.spec:declaredTree(state.game);
    const map=new Map(spec.nodes.map(n=>[n.id,n])),positions=new Map(),leaves=[];
    let maxDepth=0;
    const place=(id,depth)=>{
      const node=map.get(id);maxDepth=Math.max(maxDepth,depth);
      if(node.payoffs!==undefined){const index=leaves.length;leaves.push(node);positions.set(id,{index,depth});return index;}
      const indices=(node.edges||node.chance).map(e=>place(e.to,depth+1));const index=(indices[0]+indices[indices.length-1])/2;positions.set(id,{index,depth});return index;
    };
    place(spec.root,0);
    const w=Math.max(600,leaves.length*92),h=110+maxDepth*106;
    for(const p of positions.values()){p.x=50+p.index*(w-100)/Math.max(1,leaves.length-1);p.y=44+p.depth*106;}
    const terminalP=new Map();
    leaves.forEach(node=>{
      let q='0';
      if(original){const index=state.entry.certificate.reduction.terminals.indexOf(node.id);q=state.inspection.terminalProbabilities[index];}
      else q=state.inspection.joint[node.jointIndex];
      terminalP.set(node.id,rat(q));
    });
    const masses=new Map();
    const mass=id=>{if(masses.has(id))return masses.get(id);const node=map.get(id);const q=terminalP.has(id)?terminalP.get(id):sum((node.edges||node.chance).map(e=>mass(e.to)));masses.set(id,q);return q;};
    mass(spec.root);
    let body='';const infos=new Map();
    for(const node of spec.nodes)if(node.info!==undefined){const ids=infos.get(node.info)||[];ids.push(node.id);infos.set(node.info,ids);}
    for(const [info,ids] of infos)if(ids.length>1){
      const ps=ids.map(id=>positions.get(id));
      for(let k=1;k<ps.length;k++){
        const a=ps[k-1],b=ps[k],cy=Math.min(a.y,b.y)-45;
        body+=`<path d="M${a.x},${a.y} Q${(a.x+b.x)/2},${cy} ${b.x},${b.y}" stroke="#7552a0" fill="none" stroke-width="2.4" stroke-dasharray="4 5"><title>Information set ${escape(info)}: the player cannot distinguish these decision nodes.</title></path>`;
      }
      body+=txt((ps[0].x+ps[ps.length-1].x)/2,Math.min(...ps.map(p=>p.y))-24,`information set ${info}`,'text-anchor="middle" class="info-label"');
    }
    for(const node of spec.nodes)for(const edge of node.edges||node.chance||[]){
      const a=positions.get(node.id),b=positions.get(edge.to),q=masses.get(edge.to);
      body+=line(a.x,a.y+8,b.x,b.y-11,`stroke="${q.n>0n?'#247b78':'#c6cccd'}" stroke-width="${q.n>0n?2.6:1.3}"`);
      if(node.chance){
        body+=txt((a.x+b.x)/2,(a.y+b.y)/2-10,`chance ${edge.prob}`,'text-anchor="middle" class="edge-label"');
        body+=txt((a.x+b.x)/2,(a.y+b.y)/2+6,`reach ${q}`,'text-anchor="middle" class="edge-label"');
      }else{
        body+=txt((a.x+b.x)/2,(a.y+b.y)/2-5,`${edge.action} · reach ${q}`,'text-anchor="middle" class="edge-label"');
      }
    }
    for(const node of spec.nodes){
      const p=positions.get(node.id),terminal=terminalP.has(node.id);
      if(terminal){
        body+=`<rect x="${p.x-38}" y="${p.y-13}" width="76" height="25" rx="5" fill="${terminalP.get(node.id).n>0n?'#deeeea':'#f1f3f2'}" stroke="#849491"/>`;
        body+=txt(p.x,p.y+4,`(${node.payoffs.join(', ')})`,'text-anchor="middle" class="terminal-payoff"');
        body+=txt(p.x,p.y+30,`P = ${terminalP.get(node.id)}`,'text-anchor="middle" class="terminal-prob"');
        body+=txt(p.x,p.y+47,node.id,'text-anchor="middle" class="node-id"');
      }else{
        const label=node.player===0?state.game.players[0]:node.player===1?state.game.players[1]:'chance';
        body+=circ(p.x,p.y,12,`fill="${node.player===0?'#117a78':node.player===1?'#c16c22':'#696969'}"`);
        body+=txt(p.x,p.y-19,label,'text-anchor="middle" class="player-label"');
        if(!infos.get(node.info) || infos.get(node.info).length===1)body+=txt(p.x+16,p.y+4,node.info===undefined?node.id:node.info,'class="node-id"');
      }
    }
    let note=original?'Input extensive tree. Dotted arcs connect decision nodes in one information set.':'Declared simultaneous realization of this matrix: the column player cannot observe the row action. This constructed tree does not assert an input history.';
    note+=' Edge labels give unconditional reach probabilities under the selected joint law over reduced plans.';
    let extra='';
    if(original && state.entry.certificate.spe){const s=state.entry.certificate.spe;extra=`<p>Perfect information: <strong>${s.perfect_information?'yes':'no'}</strong>. Pure subgame-perfect full-plan profiles: <strong>${s.pure_full.length}</strong>; reduced profiles: <strong>${s.pure_reduced.length}</strong>.</p><details><summary>Reduction and subgame provenance</summary><pre>${escape(JSON.stringify({classes:state.entry.certificate.reduction.classes,subgame_roots:state.entry.certificate.reduction.subgame_roots,spe:s},null,2))}</pre></details>`;}
    return `<p class="note">${escape(note)}</p><div class="svg-scroll">${svg(body,w,h,'Synchronized extensive tree and exact terminal probabilities')}</div>${extra}`;
  }
  function envelopeLines(payoffs,labels,probe,cells) {
    const endpoints=payoffs.flat().map(rat);let [lo,hi]=extrema(endpoints);if(lo.cmp(hi)===0){lo=lo.sub(1);hi=hi.add(1);}
    const plot=(p,u)=>[58+410*pixel(p),220-170*pixel(rat(u).sub(lo).div(hi.sub(lo)))];
    let body=line(58,232,468,232,'stroke="#80918e"')+line(58,45,58,232,'stroke="#80918e"');
    body+=txt(52,251,'0','text-anchor="middle"')+txt(468,251,'1','text-anchor="middle"')+txt(260,273,'opponent probability q₀','text-anchor="middle"');
    body+=txt(50,224,str(lo),'text-anchor="end"')+txt(50,51,str(hi),'text-anchor="end"');
    const value=(i,p)=>rat(payoffs[i][0]).mul(p).add(rat(payoffs[i][1]).mul(O.sub(p)));
    const breaks=[Z,O];
    for(let i=0;i<payoffs.length;i++)for(let k=i+1;k<payoffs.length;k++){
      const intercept=rat(payoffs[i][1]).sub(payoffs[k][1]);
      const slope=rat(payoffs[i][0]).sub(payoffs[i][1]).sub(rat(payoffs[k][0]).sub(payoffs[k][1]));
      if(slope.n){const p=intercept.neg().div(slope);if(p.cmp(Z)>=0&&p.cmp(O)<=0)breaks.push(p);}
    }
    const partition=uniqueVectors(breaks.map(q=>[q])).map(v=>v[0]);
    for(let i=0;i<payoffs.length;i++)body+=line(...plot(Z,payoffs[i][1]),...plot(O,payoffs[i][0]),`stroke="${color(i)}" stroke-width="1.7" opacity=".62"`);
    for(let k=0;k+1<partition.length;k++){
      const a=partition[k],b=partition[k+1],mid=a.add(b).div(2),vals=payoffs.map((_,i)=>value(i,mid)),max=extrema(vals)[1];
      vals.forEach((v,i)=>{if(v.cmp(max)===0)body+=line(...plot(a,value(i,a)),...plot(b,value(i,b)),`stroke="${color(i)}" stroke-width="5"`);});
    }
    const p=rat(probe[0]),xp=plot(p,lo)[0];body+=line(xp,38,xp,232,'stroke="#293b37" stroke-dasharray="4 4"');
    payoffs.forEach((_,i)=>{const [x,y]=plot(p,value(i,p));body+=circ(x,y,4,`fill="${color(i)}" stroke="white" stroke-width="1.2"`);});
    let legend=payoffs.map((_,i)=>`<span><i style="background:${color(i)}"></i>${escape(labels[i])}: u = ${value(i,p)}</span>`).join('');
    const regions=cells.map(c=>`<li>${escape(labels[c.strategy])}: ${c.vertices.length?`conv ${c.vertices.map(vector).join(', ')}`:'empty best-response region'}</li>`).join('');
    return svg(body,520,285,'Payoff lines and exact best-response upper envelope')+`<div class="legend">${legend}</div><details><summary>Exact best-response regions</summary><ul>${regions}</ul></details>`;
  }
  function envelopeSubdivision(payoffs,labels,opponentLabels,probe,cells) {
    const d=opponentLabels.length;
    if(d===1){return `<p>Opponent simplex is a point. Payoffs: ${payoffs.map((p,i)=>`${escape(labels[i])} = ${escape(p[0])}`).join('; ')}.</p>`;}
    const projection=v=>d===3?[rat(v[1]).add(rat(v[2]).div(2)),rat(v[2])]:[rat(v[0]),rat(v[1])];
    const plot=q=>plotPoint(q,370,185,70,235);
    const simplex=Array.from({length:d},(_,i)=>projection(unit(d,i)));let body=hullShape(simplex,plot,'fill="#f2f5f3" stroke="#9ba9a5" stroke-width="1.4"');
    cells.forEach(c=>{const pts=c.vertices.map(projection);body+=hullShape(pts,plot,`fill="${color(c.strategy)}" fill-opacity=".17" stroke="${color(c.strategy)}" stroke-width="2"`);});
    const p=plot(projection(probe));body+=circ(...p,6,'fill="#182b26" stroke="white" stroke-width="2"');
    if(d===3){const a=plot(simplex[0]),b=plot(simplex[1]),c=plot(simplex[2]);body+=txt(a[0],a[1]+24,opponentLabels[0],'text-anchor="middle"')+txt(b[0],b[1]+24,opponentLabels[1],'text-anchor="middle"')+txt(c[0],c[1]-12,opponentLabels[2],'text-anchor="middle"');}
    else{body+=txt(245,270,`projection (q₀, q₁) of Δ${d-1}`,'text-anchor="middle"');}
    const vals=payoffs.map(row=>dot(row,probe));
    const legend=labels.map((s,i)=>`<span><i style="background:${color(i)}"></i>${escape(s)}: u = ${vals[i]}${cells[i].vertices.length?'':' · empty region'}</span>`).join('');
    return svg(body,520,285,'Best-response subdivision of the opponent simplex')+`<div class="legend">${legend}</div>${d>3?'<p class="note">This is a two-coordinate projection. Projected overlaps do not certify a common best-response probability vector.</p>':''}<details><summary>Exact subdivision vertices</summary><pre>${escape(JSON.stringify(cells,null,2))}</pre></details>`;
  }
  function envelopeHTML(state) {
    const {game,solution,inspection}=state;
    const row=game.A,column=game.B[0].map((_,j)=>game.B.map(r=>r[j]));
    const parts=[{p:0,payoffs:row,probe:inspection.y,cells:solution.envelopes.row},{p:1,payoffs:column,probe:inspection.x,cells:solution.envelopes.column}].map(d=>{
      const opponents=game.strategies[1-d.p];
      const graphic=opponents.length===2?envelopeLines(d.payoffs,game.strategies[d.p],d.probe,d.cells):envelopeSubdivision(d.payoffs,game.strategies[d.p],opponents,d.probe,d.cells);
      return `<section class="subpane"><h3>${escape(game.players[d.p])}: ${opponents.length===2?'upper envelope':'best-response subdivision'}</h3>${graphic}</section>`;
    }).join('');
    const domination=solution.domination.length?`<ul>${solution.domination.map(d=>`<li><strong>${escape(game.strategies[d.player][d.strategy])}</strong> (${escape(game.players[d.player])}) is strictly dominated by weights ${vector(d.weights)}; maximal uniform margin <strong>${d.margin}</strong>.</li>`).join('')}</ul>`:'<p>No strictly dominated pure strategy.</p>';
    return `<p class="note">The marker probes the selected law’s opponent marginal. For correlated laws, these marginal best responses differ from conditional recommendation incentives.</p><div class="envelope-grid">${parts}</div>${domination}`;
  }
  function allNashJoints(solution) {
    return uniqueVectors(solution.nash.cells.flatMap(c=>c.x_vertices.flatMap(x=>c.y_vertices.map(y=>product(x,y)))));
  }
  function nashHTML(state) {
    const {solution,game,selection}=state;let body='';
    const plot=q=>plotPoint(q,370,185,70,230);
    body+=hullShape([[Z,Z],[O,Z],[O,O],[Z,O]],plot,'fill="#f5f6f3" stroke="#9ba9a5"');
    solution.nash.cells.forEach((c,i)=>{
      const pts=c.x_vertices.flatMap(x=>c.y_vertices.map(y=>[x[0],y[0]]));
      body+=hullShape(pts,plot,`fill="${color(i)}" fill-opacity=".22" stroke="${color(i)}" stroke-width="3"`);
    });
    const point=plot([state.inspection.x[0],state.inspection.y[0]]);body+=circ(...point,6,'fill="#182b26" stroke="white" stroke-width="2"');
    body+=txt(260,266,`x₀: probability of ${game.strategies[0][0]}`,'text-anchor="middle"')+txt(72,30,`y₀: probability of ${game.strategies[1][0]}`);
    body+=txt(68,248,'0','text-anchor="middle"')+txt(440,248,'1','text-anchor="middle"');
    const active=selection.kind==='nash'?selection.cell:state.nashCell;
    const options=(selection.kind==='nash'?'':'<option value="" disabled selected>Choose a Nash support cell</option>')+solution.nash.cells.map((c,i)=>`<option value="${i}" ${selection.kind==='nash'&&i===active?'selected':''}>Cell ${i+1}: I={${c.I.join(',')}} J={${c.J.join(',')}} · dimension ${c.dimension}</option>`).join('');
    const c=solution.nash.cells[active],profiles=['<option value="-1">Barycenter of each factor</option>'];
    if(c)c.x_vertices.forEach((x,xi)=>c.y_vertices.forEach((y,yi)=>{const index=xi*c.y_vertices.length+yi;profiles.push(`<option value="${index}" ${selection.kind==='nash'&&selection.vertex===index?'selected':''}>Vertex pair ${xi+1}, ${yi+1}: x=${vector(x)}; y=${vector(y)}</option>`);}));
    return `<p><strong>${solution.nash.cardinality==='continuum'?'A continuum':solution.nash.cardinality} Nash equilibria</strong>; ${solution.nash.pure.length} pure profiles; ${solution.nash.cells.length} closed support cells. A cell denotes conv(X) × conv(Y); its boundary can also belong to another cell.</p><label>Choose a support cell<select data-nash-cell="1">${options}</select></label><label>Choose a profile in that cell<select data-nash-profile="1">${profiles.join('')}</select></label>${svg(body,520,285,'Projection of the complete union of Nash support cells')}${game.A.length+game.A[0].length>4?'<p class="note">This plot projects the full profile to (x₀,y₀). Hidden probabilities remain in the exact cell data; a projected overlap does not establish equal profiles.</p>':''}<details><summary>Complete exact support cells and isolated profiles</summary><pre>${escape(JSON.stringify(solution.nash,null,2))}</pre></details>`;
  }
  function ceHTML(state) {
    const {solution,inspection,axes}=state,d=inspection.joint.length;
    const project=v=>[v[axes[0]],v[axes[1]]],plot=q=>plotPoint(q,370,185,70,230);
    let body=hullShape(solution.ce.vertices.map(project),plot,'fill="#c5e2d9" stroke="#117a78" stroke-width="2.2"');
    body+=hullShape(allNashJoints(solution).map(project),plot,'fill="#edbc87" fill-opacity=".26" stroke="#b46726" stroke-width="2" stroke-dasharray="6 4"');
    solution.ce.vertices.forEach((v,i)=>{const p=plot(project(v));body+=`<g data-ce-index="${i}" tabindex="0" role="button" aria-label="Select CE vertex ${i+1}">${circ(...p,5,`data-ce-index="${i}" fill="#117a78" stroke="white" stroke-width="1.1"`)}<title>Vertex ${i+1}: ${escape(vector(v))}</title></g>`;});
    const p=plot(project(inspection.joint));body+=circ(...p,7,'fill="#922f47" stroke="white" stroke-width="2"');
    body+=line(65,235,455,235,'stroke="#899a94"')+line(65,235,65,38,'stroke="#899a94"');
    body+=txt(260,265,`μ[${axes[0]}]`,'text-anchor="middle"')+txt(65,26,`μ[${axes[1]}]`)+txt(57,249,'0')+txt(440,249,'1');
    const axisOptions=a=>Array.from({length:d},(_,k)=>`<option value="${k}" ${a===k?'selected':''}>μ[${k}]</option>`).join('');
    const options=(state.selection.kind==='ce'?'':'<option value="" disabled selected>Choose a full CE vertex</option>')+solution.ce.vertices.map((v,i)=>`<option value="${i}" ${state.selection.kind==='ce'&&state.selection.index===i?'selected':''}>Vertex ${i+1}: ${vector(v)}</option>`).join('');
    const w=solution.welfare;
    const welfare=`<p>Maximum welfare: Nash <strong>${w.nash_max}</strong>; CE <strong>${w.ce_max}</strong>; gap <strong>${w.gap}</strong>.${rat(w.gap).n>0n?' The certified positive gap proves that the welfare-maximizing CE lies outside the convex hull of all Nash product laws.':''}</p>`;
    const treeNote=state.entry.spec.kind==='tree'?'<p class="note">CE recommends reduced complete plans before play; this is strategic-form CE.</p>':'';
    return `<p>CE affine dimension <strong>${solution.ce.dimension}</strong> in ${d} joint coordinates; ${solution.ce.vertices.length} vertices. The simplex equation is Σμ = 1.</p>${treeNote}<div class="axis-controls"><label>Horizontal projection<select data-ce-axis="0">${axisOptions(axes[0])}</select></label><label>Vertical projection<select data-ce-axis="1">${axisOptions(axes[1])}</select></label></div>${svg(body,520,285,'Two-coordinate projection of correlated equilibrium and Nash joint-law hulls')}<div class="legend"><span><i style="background:#117a78"></i>Projected CE</span><span><i style="background:#b46726"></i>Projected conv(Nash product laws)</span><span><i style="background:#922f47"></i>Selected full law</span></div><p class="note"><strong>Projection only.</strong> Different full laws can have the same plotted point. Polygon membership does not decide CE membership; the full vector and every exact inequality are checked below. Overlapping plotted vertices remain separately selectable.</p><label>Choose a full CE vertex<select data-ce-select="1">${options}</select></label>${welfare}${w.witness?`<button data-welfare="1">Select exact separating CE witness</button>`:''}<details><summary>Complete exact CE vertices</summary><pre>${escape(JSON.stringify(solution.ce.vertices,null,2))}</pre></details>`;
  }
  function selectionHTML(state) {
    const {inspection,solution}=state,negative=inspection.slacks.filter(q=>rat(q).n<0n).length;
    const rows=solution.ce.inequalities.map((h,i)=>`<tr><th scope="row">h${i}</th><td class="mono">${vector(h)}</td><td class="mono ${rat(inspection.slacks[i]).n<0n?'bad':'good'}">${inspection.slacks[i]} ${rat(inspection.slacks[i]).n<0n?'&lt;':'≥'} 0</td></tr>`).join('');
    const label=state.selection.kind==='nash'?'Nash support-cell profile':state.selection.kind==='ce'?'CE vertex':'Selected pure joint law';
    return `<p class="eyebrow">${label}</p><p class="mono exact-vector">μ = ${vector(inspection.joint)}</p><p>x = ${vector(inspection.x)}; y = ${vector(inspection.y)}.</p><p><strong class="${inspection.isCE?'good':'bad'}">${inspection.isCE?'Passes':'Fails'} every CE condition${negative?` (${negative} violated inequalities)`:''}.</strong> Σμ = ${sum(inspection.joint)}. Product independence μᵢⱼ = xᵢyⱼ: <strong>${inspection.independent?'yes':'no'}</strong>.</p><details ${negative?'open':''}><summary>Exact halfspace evaluation for the selected full vector</summary><p>Each row asserts h · μ ≥ 0. The first ${inspection.joint.length} rows assert nonnegativity; subsequent rows assert unilateral recommendation-deviation incentives.</p><div class="table-scroll"><table class="constraints"><thead><tr><th>Row</th><th>Coefficient vector h (row-major joint order)</th><th>Exact slack</th></tr></thead><tbody>${rows}</tbody></table></div></details>`;
  }
  function certificateHTML(state) {
    const ref=state.reference;
    return `<p>Every rational slider value is solved afresh with BigInt fractions. SVG coordinates and the slider handle are approximate display coordinates only.</p><p>${ref?'This parameter has an embedded Python certificate; the Node replay compares exact Nash cells, CE vertices, envelopes, domination and welfare.':'This parameter is an exact live solve. The packaged test report identifies separately certified samples and boundary values.'}</p><details><summary>Current exact input and derived certificate</summary><pre>${escape(JSON.stringify({parameter:state.parameter,normal:state.game,...state.solution},null,2))}</pre></details>`;
  }
  function polynomialText(coefficients,variable='α') {
    const terms=[];
    coefficients.forEach((c,i)=>{
      const q=rat(c);if(!q.n)return;
      const magnitude=q.n<0n?q.neg():q;
      const power=i===0?'':i===1?variable:`${variable}^${i}`;
      const term=i===0?str(magnitude):magnitude.cmp(O)===0?power:`${magnitude}·${power}`;
      terms.push(`${q.n<0n?(terms.length?' − ':'−'):(terms.length?' + ':'')}${term}`);
    });
    return terms.join('')||'0';
  }
  const exactScalar=value=>value&&typeof value==='object'&&value.coefficients?polynomialText(value.coefficients):str(value);
  function thresholdHTML(state) {
    const report=state.entry.strata;if(!report)return '';
    const point=state.algebraicPoint;let out='';
    if(point){
      const field=point.t.field,normal=point.normal,solution=point.solution;
      const matrix=normal&&normal.A&&normal.B?`<div class="table-scroll"><table class="constraints"><tbody>${normal.A.map((row,i)=>`<tr>${row.map((q,j)=>`<td class="mono">(${escape(exactScalar(q))}, ${escape(exactScalar(normal.B[i][j]))})</td>`).join('')}</tr>`).join('')}</tbody></table></div>`:'';
      out=`<section class="algebraic-record"><h3>Exact algebraic boundary certificate</h3><p>Let α be the unique real root of <strong class="mono">${escape(polynomialText(field.polynomial))} = 0</strong> in <strong>${escape(vector(field.interval))}</strong>. The boundary is t = ${escape(polynomialText(point.t.coefficients))}.</p><p><strong>Live panes remain at rational t = ${escape(state.parameter)}.</strong> This separate certificate view does not substitute a rounded rational value for the algebraic boundary.</p>${matrix}<p>At the exact boundary: Nash cardinality <strong>${escape(point.signature.cardinality)}</strong>; cell dimensions ${escape(vector(point.signature.dimensions||[]))}; pure profiles ${escape(JSON.stringify(point.signature.pure||[]))}.${solution&&solution.ce?` CE affine dimension ${solution.ce.dimension}; ${solution.ce.vertices.length} exact vertices.`:''}</p><details open><summary>Exact point certificate in its ordered algebraic field</summary><pre>${escape(JSON.stringify(point,null,2))}</pre></details></section>`;
    }
    return out+`<details><summary>Certified parameter decomposition · genuine Σ and auxiliary projection points</summary><p class="note">Σ lists changes in the declared Nash signature. Additional decomposition points partition the parameter domain for the exact sign proof; they are not automatically bifurcations.</p><pre>${escape(JSON.stringify(report,null,2))}</pre></details>`;
  }
  function mount(document,bundle) {
    if(!bundle || !Array.isArray(bundle.controls) || !bundle.controls.length)throw new Error('No supported control inputs were bundled');
    const element=id=>document.getElementById(id);
    let state={entry:null,parameter:null,game:null,solution:null,inspection:null,selection:null,nashCell:0,axes:[0,1],reference:null,algebraicPoint:null,revision:0};
    const controls=bundle.controls.filter(e=>e.spec.kind==='family'||e.spec.kind==='normal'||e.spec.kind==='tree');
    if(!controls.length)throw new Error('No rational two-player controls available');
    function selectProfile(cell,vertex=-1) {
      const c=state.solution.nash.cells[cell];if(!c)throw new Error('Unknown Nash support cell');
      let x,y;
      if(vertex<0){x=barycenter(c.x_vertices.map(v=>v.map(rat)));y=barycenter(c.y_vertices.map(v=>v.map(rat)));}
      else{x=c.x_vertices[Math.floor(vertex/c.y_vertices.length)];y=c.y_vertices[vertex%c.y_vertices.length];if(!x||!y)throw new Error('Unknown support-cell vertex pair');}
      state.nashCell=cell;state.selection={kind:'nash',cell,vertex};state.inspection=inspectJoint(state.game,state.solution,product(x,y),state.entry.certificate&&state.entry.certificate.reduction);
    }
    function selectCE(index) {
      const v=state.solution.ce.vertices[index];if(!v)throw new Error('Unknown CE vertex');
      state.selection={kind:'ce',index};state.inspection=inspectJoint(state.game,state.solution,v,state.entry.certificate&&state.entry.certificate.reduction);render();
    }
    function refresh() {
      const {spec,certificate}=state.entry;
      state.game=spec.kind==='family'?evaluateFamily(spec,state.parameter):spec.kind==='tree'?(certificate&&certificate.normal):spec;
      if(!state.game)throw new Error('The extensive input needs its independently checkable reduction certificate');
      state.game={...state.game,...normalizeGame(state.game)};
      state.game=JSON.parse(JSON.stringify(state.game));
      state.solution=solve(state.game);
      state.reference=spec.kind==='family'?(state.entry.samples||[]).find(s=>rat(s.t).cmp(state.parameter)===0)?.certificate:certificate;
      let preferred=0;
      state.solution.nash.cells.forEach((c,i)=>{const old=state.solution.nash.cells[preferred];if(c.I.length+c.J.length>old.I.length+old.J.length)preferred=i;});
      state.axes=[0,Math.min(1,state.game.A.length*state.game.A[0].length-1)];
      selectProfile(preferred);render();
    }
    function selectControl(id) {
      const entry=controls.find(e=>e.spec.id===id);if(!entry)throw new Error('Unknown control');
      state.entry=entry;state.algebraicPoint=null;state.parameter=entry.spec.kind==='family'?str((entry.spec.samples||[])[0]||entry.spec.segments[0].lo):null;
      element('control-select').value=id;refresh();
    }
    function setParameter(value) {
      if(state.entry.spec.kind!=='family')throw new Error('This control has no parameter');
      const parameter=str(value);evaluateFamily(state.entry.spec,parameter);
      state.parameter=parameter;state.algebraicPoint=null;refresh();
    }
    function boundaryHTML() {
      const {spec}=state.entry;if(spec.kind!=='family')return '';
      const anchors=(spec.anchors||[]).map(a=>`<button data-parameter="${escape(a.t)}" class="anchor-button">${escape(a.label)} · ${escape(a.t)}</button>`).join('');
      const samples=(spec.samples||[]).map(t=>`<button data-parameter="${escape(t)}" ${rat(t).cmp(state.parameter)===0?'class="selected"':''}>${escape(t)}</button>`).join('');
      const report=state.entry.strata,algebraic=(report&&report.points||[]).filter(p=>typeof p.t==='object');
      const pointButton=t=>typeof t==='object'?`<button class="algebraic-button" data-algebraic="${algebraic.findIndex(p=>JSON.stringify(p.t)===JSON.stringify(t))}">α: ${escape(polynomialText(t.field.polynomial))} = 0</button>`:`<button class="boundary-button" data-parameter="${escape(t)}">${escape(t)}</button>`;
      const sigma=report?`<p class="small-heading">Certified Nash bifurcations Σ</p><div class="button-row">${report.sigma.length?report.sigma.map(pointButton).join(''):'None in the declared interval.'}</div>`:'';
      const decomposition=report?`<details><summary>All exact decomposition points and interval probes</summary><p class="small-heading">Point records (including auxiliary projection roots)</p><div class="button-row">${report.points.map(p=>pointButton(p.t)).join('')}</div><p class="small-heading">Open-interval rational samples</p><div class="button-row">${report.intervals.map(r=>`<button data-parameter="${escape(r.sample)}">${escape(r.sample)}</button>`).join('')}</div></details>`:'';
      return `${anchors?`<div class="button-row">${anchors}</div>`:''}${sigma}<p class="small-heading">Exact rational probes</p><div class="button-row">${samples}</div>${decomposition}`;
    }
    function render() {
      state.revision++;
      const spec=state.entry.spec,isFamily=spec.kind==='family';
      element('slider-wrap').hidden=!isFamily;
      if(isFamily){
        element('payoff-slider').min=pixel(spec.segments[0].lo);element('payoff-slider').max=pixel(spec.segments[spec.segments.length-1].hi);element('payoff-slider').step='0.001';element('payoff-slider').value=pixel(state.parameter);element('parameter-input').value=state.parameter;
      }
      element('boundary-buttons').innerHTML=boundaryHTML();
      element('threshold-note').innerHTML=thresholdHTML(state);
      element('status').innerHTML=`<span><strong>${escape(spec.title||spec.id)}</strong>${isFamily?` · t = <b>${state.parameter}</b>`:''}</span><span>${state.game.A.length} × ${state.game.A[0].length}</span><span>Nash: ${state.solution.nash.cardinality}</span><span>CE dimension: ${state.solution.ce.dimension}</span>`;
      const panes={'matrix-pane':matrixHTML,'tree-pane':treeHTML,'envelope-pane':envelopeHTML,'nash-pane':nashHTML,'ce-pane':ceHTML,'selection-pane':selectionHTML,'certificate-pane':certificateHTML};
      for(const [id,fn] of Object.entries(panes))element(id).innerHTML=`<div data-revision="${state.revision}">${fn(state)}</div>`;
      element('app-error').textContent='';
    }
    const safe=fn=>event=>{try{fn(event);}catch(e){element('app-error').textContent=e.message;}};
    element('control-select').innerHTML=controls.map(e=>`<option value="${escape(e.spec.id)}">${escape(e.spec.title||e.spec.id)}</option>`).join('');
    element('control-select').addEventListener('change',safe(e=>selectControl(e.target.value)));
    element('payoff-slider').addEventListener('input',safe(e=>setParameter(e.target.value)));
    element('parameter-apply').addEventListener('click',safe(()=>setParameter(element('parameter-input').value)));
    element('parameter-input').addEventListener('keydown',safe(e=>{if(e.key==='Enter')setParameter(e.target.value);}));
    element('boundary-buttons').addEventListener('click',safe(e=>{
      if(e.target.dataset.parameter!==undefined)setParameter(e.target.dataset.parameter);
      else if(e.target.dataset.algebraic!==undefined){
        const points=(state.entry.strata.points||[]).filter(p=>typeof p.t==='object');
        const point=points[Number(e.target.dataset.algebraic)];if(!point)throw new Error('Algebraic boundary record is unavailable');
        state.algebraicPoint=point;render();
      }
    }));
    element('matrix-pane').addEventListener('click',safe(e=>{
      const target=e.target.closest?e.target.closest('[data-cell]'):e.target;if(!target||target.dataset.cell===undefined)return;
      const [i,j]=target.dataset.cell.split(',').map(Number),n=state.game.A[0].length;
      if(!state.game.A[i]||j<0||j>=n)throw new Error('Unknown matrix cell');
      state.selection={kind:'matrix',row:i,column:j};state.inspection=inspectJoint(state.game,state.solution,unit(state.game.A.length*n,i*n+j),state.entry.certificate&&state.entry.certificate.reduction);render();
    }));
    element('nash-pane').addEventListener('change',safe(e=>{if(e.target.dataset.nashCell!==undefined){selectProfile(Number(e.target.value));render();}else if(e.target.dataset.nashProfile!==undefined){selectProfile(state.nashCell,Number(e.target.value));render();}}));
    element('ce-pane').addEventListener('change',safe(e=>{if(e.target.dataset.ceSelect!==undefined)selectCE(Number(e.target.value));else if(e.target.dataset.ceAxis!==undefined){state.axes[Number(e.target.dataset.ceAxis)]=Number(e.target.value);render();}}));
    element('ce-pane').addEventListener('click',safe(e=>{const data=e.target.dataset;if(data.ceIndex!==undefined)selectCE(Number(data.ceIndex));else if(data.welfare!==undefined){const key=vectorKey(state.solution.welfare.witness);selectCE(state.solution.ce.vertices.findIndex(v=>vectorKey(v)===key));}}));
    element('ce-pane').addEventListener('keydown',safe(e=>{if((e.key==='Enter'||e.key===' ')&&e.target.dataset.ceIndex!==undefined){e.preventDefault();selectCE(Number(e.target.dataset.ceIndex));}}));
    selectControl(controls.find(e=>e.spec.kind==='family')?.spec.id||controls[0].spec.id);
    return {getState:()=>state,selectControl,setParameter,selectCE,selectNash:(cell,vertex=-1)=>{selectProfile(cell,vertex);render();}};
  }

  return {Rational,rat,str,dot,rank,affineDimension,normalizeGame,product,expected,barycenter,simplexVertices,generalVertices,solve,evaluateFamily,inspectJoint,convexHull,mount};
});
