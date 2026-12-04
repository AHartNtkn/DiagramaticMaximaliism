/* Q157 exact finite demonstration engine. No dependencies. MIT-0. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Q157 = api;
}(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  const bit = i => 1 << i;
  const popcount = x => { let n = 0; for (; x; x &= x - 1) n++; return n; };
  const indices = (mask, n) => Array.from({length:n}, (_,i)=>i).filter(i=>mask & bit(i));
  const isSubset = (a,b) => (a & b) === a;
  const mod = (x,p) => ((x % p) + p) % p;
  const prime = p => { if (!Number.isInteger(p) || p < 2 || p > 997) return false; for(let d=2;d*d<=p;d++) if(p%d===0) return false; return true; };
  const inverse = (a,p) => { a=mod(a,p); if(!a) throw Error('Zero has no field inverse.'); let v=1,b=a,e=p-2; while(e){if(e&1) v=mod(v*b,p); b=mod(b*b,p); e=Math.floor(e/2);} return v; };
  function normalize(source) {
    if(!source || typeof source !== 'object' || Array.isArray(source)) throw Error('The source must be a JSON object.');
    let model;
    const kind=source.type || source.kind;
    if(kind==='graph') {
      if(!Array.isArray(source.edges)) throw Error('A graph needs an edges array.');
      const edges=source.edges.map((e,i)=>{
        if(Array.isArray(e)) {
          if(e.length!==2&&e.length!==3)throw Error('An edge array must have two endpoints, optionally preceded by an ID.');
          return {id:String(e.length===3?e[0]:i),u:String(e[e.length-2]),v:String(e[e.length-1])};
        }
        if(!e||typeof e!=='object'||!('id' in e)||!('u' in e)||!('v' in e))throw Error('Every edge must specify id, u, and v.');
        return {id:String(e.id),u:String(e.u),v:String(e.v)};
      });
      if(source.vertices!==undefined&&!Array.isArray(source.vertices))throw Error('vertices must be an array of distinct names.');
      const vertices=source.vertices ? source.vertices.map(String) : [...new Set(edges.flatMap(e=>[e.u,e.v]))];
      if(new Set(vertices).size!==vertices.length) throw Error('Vertex names must be distinct.');
      if(vertices.length>30) throw Error('This browser demonstration permits at most 30 graph vertices.');
      const pairs=new Set();
      for(const e of edges) {
        if(!vertices.includes(e.u)||!vertices.includes(e.v)) throw Error('Every endpoint must name a listed vertex.');
        if(e.u===e.v) throw Error('This graph input class is simple: loops are excluded.');
        const key=JSON.stringify([e.u,e.v].sort()); if(pairs.has(key)) throw Error('Parallel edges are excluded from this simple-graph input class.'); pairs.add(key);
      }
      model={type:'graph',edges,vertices,ids:edges.map(e=>e.id)};
    } else if(kind==='vectors') {
      const p=source.p;
      if(!prime(p)) throw Error('p must be a prime integer between 2 and 997 in this browser demonstration.');
      if(!Array.isArray(source.vectors)) throw Error('A vector source needs a vectors array.');
      const vectors=source.vectors.map((v,i)=>{
        if(Array.isArray(v))return {id:String(i),coords:v};
        if(!v||typeof v!=='object'||!('id' in v))throw Error('Every indexed vector must specify an ID and coordinates.');
        return {id:String(v.id),coords:v.coords || v.vector};
      });
      const dim=vectors[0]?.coords?.length;
      if(!Number.isInteger(dim)||dim<1||dim>12) throw Error('Vector dimension must be between 1 and 12.');
      for(const v of vectors) if(!Array.isArray(v.coords)||v.coords.length!==dim||v.coords.some(x=>!Number.isSafeInteger(x))) throw Error('Coordinates must be safe integers in a common dimension.');
      model={type:'vectors',p,dim,vectors:vectors.map(v=>({id:v.id,coords:v.coords.map(x=>mod(x,p))})),ids:vectors.map(v=>v.id)};
    } else throw Error('type must be graph or vectors.');
    model.n=model.ids.length;
    if(model.n<1||model.n>7) throw Error('This browser demonstration accepts 1 through 7 edges or indexed vectors.');
    if(new Set(model.ids).size!==model.n||model.ids.some(x=>!x.length||x.length>48)) throw Error('Element IDs must be distinct nonempty strings of at most 48 characters.');
    model.full=(1<<model.n)-1;
    return model;
  }
  function graphReach(model, mask, start) {
    const visited=new Set([start]), queue=[start];
    for(let i=0;i<queue.length;i++) for(let j=0;j<model.n;j++) if(mask&bit(j)) {
      const {u,v}=model.edges[j]; const next=u===queue[i]?v:v===queue[i]?u:null;
      if(next!==null&&!visited.has(next)){visited.add(next);queue.push(next);}
    }
    return visited;
  }
  function solveLinear(matrix,rhs,p) {
    const rows=matrix.length, cols=rows?matrix[0].length:0;
    const a=matrix.map((row,i)=>[...row.map(x=>mod(x,p)),mod(rhs[i],p)]), pivots=[];
    let r=0;
    for(let c=0;c<cols&&r<rows;c++) {
      let s=r; while(s<rows&&a[s][c]===0)s++; if(s===rows)continue;
      [a[r],a[s]]=[a[s],a[r]]; const inv=inverse(a[r][c],p);
      for(let j=c;j<=cols;j++) a[r][j]=mod(a[r][j]*inv,p);
      for(let i=0;i<rows;i++) if(i!==r&&a[i][c]) {const q=a[i][c];for(let j=c;j<=cols;j++)a[i][j]=mod(a[i][j]-q*a[r][j],p);}
      pivots.push(c);r++;
    }
    for(let i=r;i<rows;i++) if(a[i].slice(0,cols).every(x=>x===0)&&a[i][cols]!==0)return null;
    const x=Array(cols).fill(0);pivots.forEach((c,i)=>x[c]=a[i][cols]);return x;
  }
  function coefficients(model,mask,e) {
    const js=indices(mask,model.n);
    return solveLinear(Array.from({length:model.dim},(_,r)=>js.map(j=>model.vectors[j].coords[r])),model.vectors[e].coords,model.p);
  }
  function closure(model,mask) {
    if(model.type==='graph') { let answer=mask; for(let e=0;e<model.n;e++) {const edge=model.edges[e]; if(graphReach(model,mask,edge.u).has(edge.v))answer|=bit(e);}return answer; }
    let answer=mask;for(let e=0;e<model.n;e++)if(coefficients(model,mask,e)!==null)answer|=bit(e);return answer;
  }
  function minimalMasks(universe,predicate) {
    const candidates=[]; for(let mask=0;mask<=universe;mask++) if(isSubset(mask,universe)&&predicate(mask))candidates.push(mask);
    candidates.sort((a,b)=>popcount(a)-popcount(b)||a-b);
    const out=[];for(const mask of candidates)if(!out.some(s=>isSubset(s,mask)))out.push(mask);return out;
  }
  function supports(model,e,cache) {const u=model.full^bit(e);return minimalMasks(u,m=>((cache?cache[m]:closure(model,m))&bit(e))!==0);}
  function blockers(model,e,cache) {const u=model.full^bit(e);return minimalMasks(u,m=>((cache?cache[u^m]:closure(model,u^m))&bit(e))===0);}
  function runCount(mask,order) {let r=0,on=false;for(const i of order){const now=Boolean(mask&bit(i));if(now&&!on)r++;on=now;}return r;}
  function *permutations(xs) { if(!xs.length){yield [];return;}for(let i=0;i<xs.length;i++)for(const tail of permutations([...xs.slice(0,i),...xs.slice(i+1)]))yield [xs[i],...tail]; }
  function analyze(source,k=1) {
    if(!Number.isInteger(k)||k<1||k>7)throw Error('The run budget must be an integer from 1 to 7.');
    const model=normalize(source), cache=Array.from({length:1<<model.n},(_,m)=>closure(model,m)), capabilities=[], statuses=[];
    for(let e=0;e<model.n;e++) {
      const h=supports(model,e,cache), b=blockers(model,e,cache);
      for(const [kind,sets] of [['W',h],['B',b]]) {
        const id=kind+':'+model.ids[e];
        if(!sets.length)statuses.push({id,kind,target:e,status:'unavailable',message:kind==='W'?'No support from the other elements.':'No deletion of other elements can block this target.'});
        else if(sets.includes(0))statuses.push({id,kind,target:e,status:'empty',message:kind==='W'?'The empty set already supports this target; no nonempty selection is needed.':'The target is already unsupported by all other elements; the empty deletion suffices.'});
        else {capabilities.push({id,kind,target:e,sets,label:(kind==='W'?'Witness ':'Block ')+model.ids[e]});statuses.push({id,kind,target:e,status:'generated',message:sets.length+' minimal '+(kind==='W'?'supports':'blockers')});}
      }
    }
    const profiles=new Map(), signatures=capabilities.map(()=>''), feasibleCounts=capabilities.map(()=>0);
    let orderCount=0;
    for(const order of permutations(Array.from({length:model.n},(_,i)=>i))) {
      let profile=0;
      capabilities.forEach((c,i)=>{const yes=c.sets.every(m=>runCount(m,order)<=k);signatures[i]+=yes?'1':'0';if(yes){profile|=bit(i);feasibleCounts[i]++;}});
      if(!profiles.has(profile))profiles.set(profile,{mask:profile,order,count:0});profiles.get(profile).count++;orderCount++;
    }
    const exact=new Uint8Array(1<<capabilities.length);for(const m of profiles.keys())exact[m]=1;
    const upward=exact.slice();for(let i=0;i<capabilities.length;i++)for(let m=0;m<upward.length;m++)if(!(m&bit(i))&&upward[m|bit(i)])upward[m]=1;
    const maximal=[...profiles.values()].filter(p=>!capabilities.some((_,i)=>!(p.mask&bit(i))&&upward[p.mask|bit(i)])).sort((a,b)=>popcount(b.mask)-popcount(a.mask)||a.mask-b.mask);
    const groups=new Map();signatures.forEach((sig,i)=>{if(!groups.has(sig))groups.set(sig,[]);groups.get(sig).push(i);});
    return {model,k,capabilities,statuses,profiles:maximal.map(p=>({...p,capabilityIndices:indices(p.mask,capabilities.length)})),profileCount:profiles.size,orderCount,feasibleCounts,displayEquivalence:[...groups.values()],allProfileMasks:[...profiles.keys()]};
  }
  function nativeWitness(model,e,mask,kind) {
    if(mask & bit(e)) return {valid:false,message:'The target itself is excluded from supporting or deleted sets.'};
    const rest=model.full^bit(e), selected=indices(mask,model.n), kept=rest^mask;
    if(kind==='W') {
      if(model.type==='vectors') {const coeff=coefficients(model,mask,e);return coeff===null?{valid:false,message:'These vectors do not span the target.'}:{valid:true,kind:'linear-combination',terms:selected.map((i,j)=>({id:model.ids[i],coefficient:coeff[j]})),target:model.ids[e],p:model.p};}
      const target=model.edges[e], queue=[target.u], seen=new Set(queue), previous=new Map();
      for(let i=0;i<queue.length;i++)for(const j of selected){const a=model.edges[j];const next=a.u===queue[i]?a.v:a.v===queue[i]?a.u:null;if(next!==null&&!seen.has(next)){seen.add(next);queue.push(next);previous.set(next,{vertex:queue[i],edge:j});}}
      if(!seen.has(target.v))return{valid:false,message:'The selected edges do not join the target endpoints.'};
      const pathEdges=[],pathVertices=[target.v];let v=target.v;while(v!==target.u){const q=previous.get(v);pathEdges.push(model.ids[q.edge]);pathVertices.push(q.vertex);v=q.vertex;}
      return{valid:true,kind:'path',vertices:pathVertices.reverse(),edges:pathEdges.reverse(),target:model.ids[e]};
    }
    if(mask&bit(e))return{valid:false,message:'The target itself cannot be deleted.'};
    if(model.type==='graph') {const target=model.edges[e], reach=graphReach(model,kept,target.u);return {valid:!reach.has(target.v),kind:'cut',left:model.vertices.filter(v=>reach.has(v)),right:model.vertices.filter(v=>!reach.has(v)),target:model.ids[e],removed:selected.map(i=>model.ids[i])};}
    const keptIndices=indices(kept,model.n), equations=keptIndices.map(i=>model.vectors[i].coords), rhs=keptIndices.map(()=>0);equations.push(model.vectors[e].coords);rhs.push(1);
    const functional=solveLinear(equations,rhs,model.p);return functional===null?{valid:false,message:'The remaining vectors still span the target.'}:{valid:true,kind:'annihilator',functional,p:model.p,kept:keptIndices.map(i=>model.ids[i]),target:model.ids[e],removed:selected.map(i=>model.ids[i])};
  }
  function selectionEvidence(model,e,mask,kind) {
    if(mask & bit(e)) return {correct:false,minimal:false,message:'The target itself must not be selected.'};
    const rest=model.full^bit(e), tested=kind==='W'?mask:rest^mask;
    const spans=Boolean(closure(model,tested)&bit(e)), correct=kind==='W'?spans:!spans;
    if(!correct) return {correct:false,minimal:false,counterexample:kind==='W'?nativeWitness(model,e,rest^mask,'B'):nativeWitness(model,e,rest^mask,'W')};
    const checks=indices(mask,model.n).map(i=>{
      const changed=kind==='W'?(mask^bit(i)):(tested|bit(i));
      const now=Boolean(closure(model,changed)&bit(e));
      return {id:model.ids[i],essential:kind==='W'?!now:now,witness:now?nativeWitness(model,e,changed,'W'):nativeWitness(model,e,rest^changed,'B')};
    });
    return {correct:true,minimal:checks.every(c=>c.essential),witness:nativeWitness(model,e,mask,kind),checks};
  }
  return {normalize,analyze,closure,supports,blockers,runCount,nativeWitness,selectionEvidence,solveLinear,indices,popcount,isSubset,permutations};
}));
