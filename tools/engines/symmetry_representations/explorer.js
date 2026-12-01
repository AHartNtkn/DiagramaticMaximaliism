'use strict';
/* Semantic arithmetic is rational. Only SVG layout and pointer quantization use Number. */
(function(global){
  const gcd=(a,b)=>{a=a<0n?-a:a;b=b<0n?-b:b;while(b){const t=a%b;a=b;b=t;}return a;};
  class R {
    constructor(n,d=1n){n=BigInt(n);d=BigInt(d);if(d===0n)throw new RangeError('Zero denominator');if(d<0n){n=-n;d=-d;}const g=gcd(n,d);this.n=n/g;this.d=d/g;}
    static of(x){
      if(x instanceof R)return x;if(typeof x==='bigint')return new R(x);
      const s=String(x).trim();if(/^[+-]?\d+$/.test(s))return new R(BigInt(s));if(/^[+-]?\d+\/[+-]?\d+$/.test(s)){const a=s.split('/');return new R(BigInt(a[0]),BigInt(a[1]));}
      const m=s.match(/^([+-]?)(\d*)(?:\.(\d*))?(?:e([+-]?\d+))?$/i);
      if(!m||!(m[2]||m[3]))throw new Error('Enter an integer, decimal or p/q');
      const digits=(m[2]||'0')+(m[3]||'');const e=Number(m[4]||0)-(m[3]||'').length;
      if(Math.abs(e)>2000||digits.length>2000)throw new Error('Coordinate is too large');
      let n=BigInt(digits)*(m[1]==='-'?-1n:1n),d=1n;if(e>=0)n*=10n**BigInt(e);else d=10n**BigInt(-e);return new R(n,d);
    }
    add(y){y=R.of(y);return new R(this.n*y.d+y.n*this.d,this.d*y.d);}
    sub(y){y=R.of(y);return new R(this.n*y.d-y.n*this.d,this.d*y.d);}
    mul(y){y=R.of(y);return new R(this.n*y.n,this.d*y.d);}
    div(y){y=R.of(y);return new R(this.n*y.d,this.d*y.n);}
    neg(){return new R(-this.n,this.d);}
    pow(k){if(!Number.isInteger(k)||k<0)throw new Error('Invalid power');return new R(this.n**BigInt(k),this.d**BigInt(k));}
    cmp(y){y=R.of(y);const v=this.n*y.d-y.n*this.d;return v<0n?-1:v>0n?1:0;}
    toString(){return this.d===1n?String(this.n):this.n+'/'+this.d;}
    toJSON(){return this.toString();}
    number(){return Number(this.n)/Number(this.d);}
  }
  const vstr=v=>Array.from(v,x=>R.of(x).toString());
  const dot=(a,b)=>a.reduce((s,x,i)=>s.add(R.of(x).mul(b[i])),R.of(0));
  const matVec=(a,v)=>a.map(row=>dot(row,v));
  const eqV=(a,b)=>a.length===b.length&&a.every((x,i)=>R.of(x).cmp(b[i])===0);
  function reflect(root,i,point){const p=point.map(R.of);return p.map((x,k)=>x.sub(p[i].mul(root.cartan[k][i])));}
  function fold(root,point){let p=point.map(R.of),steps=[];for(let k=0;k<=root.group.length;k++){const i=p.findIndex(x=>x.cmp(0)<0);if(i<0)return {point:p,word:steps.reverse()};p=reflect(root,i,p);steps.push(i);}throw new Error('Folding did not terminate');}
  function describePoint(root,point){const signs=root.positive_roots.map(a=>dot(a.wall,point).cmp(0)),g=signs.every(x=>x!==0)?root.group.find(w=>w.signs.every((x,i)=>x===signs[i])):null;return {point:vstr(point),signs,separating:signs.filter(x=>x<0).length,walls:signs.reduce((a,x,i)=>x===0?a.concat([i]):a,[]),chamber:g?(g.word.join(' ')||'e'):'wall',folded:vstr(fold(root,point).point)};}
  function countSum(rows){const total=rows.reduce((s,x)=>s+BigInt(x.mult),0n);return total<=9007199254740991n?Number(total):String(total);}
  function weightState(w){return {dimension:countSum(w.character),extremal:w.orbit,character:w.character};}
  function weightAt(w,p){const row=w.character.find(e=>eqV(e.weight,p));return row?row.mult:0;}
  function tensorState(t,step){step=Math.max(0,Math.min(t.peel.length,Math.trunc(step)));const character=step===0?t.character:t.peel[step-1].remaining;return {step,character,remainingDimension:countSum(character),removed:t.peel.slice(0,step).map(x=>({highest:x.highest,multiplicity:x.multiplicity}))};}
  function polynomial(poly,point){return poly.terms.reduce((s,t)=>s.add(t.e.reduce((p,e,i)=>p.mul(R.of(point[i]).pow(e)),R.of(t.c))),R.of(0));}
  function invariantState(inv,point){const values=inv.input.polynomials.map(p=>polynomial(p,point));return {point:vstr(point),values:vstr(values),relations:inv.input.relations.map(p=>polynomial(p,values).toString())};}
  const NS='http://www.w3.org/2000/svg';
  function mount(data,doc){
    const by=id=>{const e=doc.getElementById(id);if(!e)throw new Error('Missing interface element '+id);return e;};
    const node=(tag,attrs={},text)=>{const e=doc.createElement(tag);Object.entries(attrs).forEach(([k,v])=>{if(k==='value')e.value=String(v);else e.setAttribute(k,v);});if(text!==undefined)e.textContent=text;return e;};
    const svg=(tag,attrs={},text)=>{const e=doc.createElementNS(NS,tag);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,v));if(text!==undefined)e.textContent=text;return e;};
    const setOptions=(id,rows,label)=>{const e=by(id);e.replaceChildren(...rows.map((r,i)=>node('option',{value:i},label(r))));e.value='0';e.disabled=!rows.length;};
    let rootIndex=0,weightIndex=0,tensorIndex=0,quotientIndex=0,peel=0,point=[],drag=false,lastProjection=null,dragProjection=null;
    const root=()=>data.roots[rootIndex];const inv=()=>data.invariants[quotientIndex];
    const safe=f=>()=>{try{by('error-message').textContent='';f();}catch(e){by('error-message').textContent=e.message;}};
    const color={line:'#d5dddc',wall:'#9bacad',ink:'#163c42',green:'#198270',orange:'#d46b36',violet:'#7d5aa7'};
    function cholesky(g){const n=g.length,l=Array.from({length:n},()=>Array(n).fill(0));for(let i=0;i<n;i++)for(let j=0;j<=i;j++){let v=R.of(g[i][j]).number();for(let k=0;k<j;k++)v-=l[i][k]*l[j][k];l[i][j]=i===j?Math.sqrt(Math.max(v,0)):v/l[j][j];}return l;}
    function projector(r,rows){const l=cholesky(r.gram),n=l.length;
      // Orthographic projection of metric coordinates. Higher coordinates remain distinct in exact readouts.
      let u=Array.from({length:n},(_,i)=>i===0?1:i===2?.38:0),v=Array.from({length:n},(_,i)=>i===1?1:i===2?.25:0);
      const un=Math.hypot(...u);u=u.map(x=>x/un);const uv=u.reduce((s,x,i)=>s+x*v[i],0);v=v.map((x,i)=>x-uv*u[i]);const vn=Math.hypot(...v);v=v.map(x=>vn?x/vn:0);
      const a=l.map(row=>row.reduce((s,x,i)=>s+x*u[i],0));
      const b=l.map(row=>row.reduce((s,x,i)=>s+x*v[i],0));
      const raw=p=>[p.reduce((s,x,i)=>s+R.of(x).number()*a[i],0),p.reduce((s,x,i)=>s+R.of(x).number()*b[i],0)];
      let extent=3.2;for(const p of rows){const v=raw(p);extent=Math.max(extent,Math.abs(v[0])*1.2,Math.abs(v[1])*1.2);}
      const scale=200/extent;return {a,b,scale,raw,xy:p=>{const q=raw(p);return [320+scale*q[0],240-scale*q[1]];}};
    }
    function title(e,s){e.appendChild(svg('title',{},s));return e;}
    function frame(e){e.replaceChildren();e.appendChild(svg('rect',{x:0,y:0,width:640,height:480,fill:'#f8fbfa'}));e.appendChild(svg('line',{x1:0,y1:240,x2:640,y2:240,stroke:color.line}));e.appendChild(svg('line',{x1:320,y1:0,x2:320,y2:480,stroke:color.line}));}
    function hull(points){const ps=points.map(p=>p.slice()).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const unique=ps.filter((p,i)=>!i||p[0]!==ps[i-1][0]||p[1]!==ps[i-1][1]);if(unique.length<3)return unique;const cross=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]);const lo=[],hi=[];for(const p of unique){while(lo.length>=2&&cross(lo[lo.length-2],lo[lo.length-1],p)<=0)lo.pop();lo.push(p);}for(const p of unique.slice().reverse()){while(hi.length>=2&&cross(hi[hi.length-2],hi[hi.length-1],p)<=0)hi.pop();hi.push(p);}lo.pop();hi.pop();return lo.concat(hi);}
    function drawChambers(){if(!root())return;const r=root(),e=by('chamber-svg'),folded=fold(r,point).point,p=drag&&dragProjection?dragProjection:projector(r,[point,folded]);lastProjection=p;frame(e);
      const fixed=point.map(R.of);fixed[0]=R.of(0);if(fixed.length>1)fixed[1]=R.of(0);
      for(const [i,alpha] of r.positive_roots.entries()){const wall=alpha.wall.map(x=>R.of(x).number()),a=wall[0],b=wall[1]||0,c=wall.reduce((s,x,j)=>j>=2?s+x*fixed[j].number():s,0);if(Math.abs(a)+Math.abs(b)<1e-14)continue;if(r.cartan.length===1){e.appendChild(svg('line',{x1:320,y1:226,x2:320,y2:254,stroke:color.wall,'stroke-width':3}));continue;}let u=[0,0],d=[-b,a];if(Math.abs(b)>Math.abs(a))u=[0,-c/b];else u=[-c/a,0];const ends=[-30,30].map(t=>{const q=fixed.map(x=>x.number());q[0]=u[0]+t*d[0];if(q.length>1)q[1]=u[1]+t*d[1];return p.xy(q);});e.appendChild(title(svg('line',{x1:ends[0][0],y1:ends[0][1],x2:ends[1][0],y2:ends[1][1],stroke:color.wall,'stroke-width':1.4}),'Mirror '+i+': '+alpha.wall.join(', ')+' · v = 0'));}
      if(r.cartan.length<=2)for(const g of r.group){const q=matVec(g.matrix,r.cartan.map(()=>R.of('2/3'))),xy=p.xy(q);e.appendChild(title(svg('circle',{cx:xy[0],cy:xy[1],r:2.5,fill:'#9bacad',opacity:.6}),'Chamber '+(g.word.map(i=>'s'+(i+1)).join(' ')||'e')));}
      const f=p.xy(folded),q=p.xy(point);e.appendChild(svg('line',{x1:q[0],y1:q[1],x2:f[0],y2:f[1],stroke:color.green,'stroke-dasharray':'5 5'}));
      e.appendChild(title(svg('circle',{cx:f[0],cy:f[1],r:10,fill:'none',stroke:color.green,'stroke-width':3}),'Folded '+vstr(folded).join(', ')));
      e.appendChild(title(svg('circle',{cx:q[0],cy:q[1],r:7,fill:color.orange,stroke:'white','stroke-width':2}),'Point '+vstr(point).join(', ')));
      const s=describePoint(r,point);by('point-readout').textContent='v = ('+s.point.join(', ')+')   →   π(v) = ('+s.folded.join(', ')+')';
      by('chamber-readout').textContent=(s.walls.length?'On mirror indices '+s.walls.join(', '):'Chamber word: '+(s.chamber==='e'?'e':s.chamber.split(' ').map(i=>'s'+(Number(i)+1)).join(' '))+' · separating mirrors: '+s.separating)+'\nSigns: '+s.signs.map(x=>x>0?'+':x<0?'−':'0').join(' ');
      by('system-details').textContent='Rank '+r.cartan.length+' · '+r.group.length+' Weyl elements / open chambers · '+r.positive_roots.length+' root hyperplanes · '+r.root_orbits.length+' root orbits';
      by('projection-note').textContent=r.cartan.length>2?'Orthographic view of '+r.cartan.length+' dimensions. Mirror lines are intersections with the slice fixed by ω₃ and higher coordinates. The green ring projects the folded full vector, which can leave that slice. Projected coincidence is not weight equality.':'Metric drawing from the exact Gram matrix. Pixel lengths are approximate; all displayed coordinates and wall signs are exact.';
      const labels=by('coordinate-inputs').children;Array.from(labels).forEach((label,i)=>{const input=Array.from(label.children).find(c=>c.tagName==='INPUT');if(input)input.value=R.of(point[i]).toString();});
    }
    function drawWeights(){if(!root())return;const r=root(),w=r.weights[weightIndex],t=r.tensors[tensorIndex],e=by('weight-svg');frame(e);by('weight-table').replaceChildren();
      by('peel-step').disabled=!t;by('peel-next').disabled=!t;by('peel-step').max=String(t?t.peel.length:0);by('peel-step').value=String(t?peel:0);
      if(!w){by('weight-readout').textContent='This fixture certifies chambers only.';by('tensor-readout').textContent='No tensor input in this fixture.';return;}
      const mode=by('weight-mode').value||'irrep',ts=t?tensorState(t,peel):null,rows=mode==='tensor'&&ts?ts.character:w.character;
      const all=t&&mode==='tensor'?t.character:w.character,p=projector(r,all.map(x=>x.weight)),vertices=mode==='tensor'&&ts?rows.map(x=>x.weight):w.orbit,poly=hull(vertices.map(p.xy));
      if(poly.length>=3)e.appendChild(svg('polygon',{points:poly.map(q=>q.join(',')).join(' '),fill:'#19827016',stroke:color.green,'stroke-width':1.5}));
      for(const row of rows){const q=p.xy(row.weight),isExtreme=mode!=='tensor'&&w.orbit.some(v=>eqV(v,row.weight));const circle=svg('circle',{cx:q[0],cy:q[1],r:Math.min(17,5+3*Math.sqrt(row.mult)),fill:isExtreme?color.orange:color.violet,stroke:'white','stroke-width':1.5});e.appendChild(title(circle,'('+row.weight.join(', ')+'), multiplicity '+row.mult));e.appendChild(svg('text',{x:q[0],y:q[1]+3.5,'text-anchor':'middle','font-size':10,fill:'white','pointer-events':'none'},String(row.mult)));const tr=node('tr');tr.append(node('td',{},'('+row.weight.join(', ')+')'),node('td',{},String(row.mult)),node('td',{},isExtreme?'extremal':'weight'));by('weight-table').appendChild(tr);}
      by('weight-readout').textContent=mode==='tensor'&&ts?'Tensor residual after '+peel+' steps · dimension '+ts.remainingDimension+' · '+rows.length+' distinct weights':'Highest weight ('+w.highest.join(', ')+') · dimension '+w.dimension+' · '+w.character.length+' distinct weights · '+w.shells.length+' squared-norm levels';
      by('peel-step').max=String(t?t.peel.length:0);by('peel-step').value=String(peel);by('peel-step').disabled=!t;
      if(t){by('tensor-readout').textContent=t.left+' ⊗ '+t.right+' = '+t.summands.map(s=>(s.multiplicity===1?'':s.multiplicity+' × ')+'V('+s.highest.join(',')+') ['+s.dimension+']').join(' ⊕ ')+'\nPeel '+peel+'/'+t.peel.length+' · remaining dimension '+ts.remainingDimension;}
      else by('tensor-readout').textContent='No tensor product in this fixture.';
    }
    function numericPoly(p,v){return p.terms.reduce((s,t)=>s+R.of(t.c).number()*t.e.reduce((a,k,i)=>a*v[i]**k,1),0);}
    function drawQuotient(){const e=by('quotient-svg');frame(e);if(!inv())return;const a=inv(),n=a.input.generators[0].length,pt=Array(n).fill(0);pt[0]=R.of(by('quotient-x').value||'0');if(n>1)pt[1]=R.of(by('quotient-y').value||'0');const state=invariantState(a,pt),curves=[];let mx=1;
      // Sample the polynomial image; surfaces are drawing aids, not an algebraic certificate.
      for(let j=1;j<=10;j++){const line=[];for(let k=0;k<=64;k++){const theta=2*Math.PI*k/64,v=Array(n).fill(0);v[0]=j/5*Math.cos(theta);if(n>1)v[1]=j/5*Math.sin(theta);const f=a.input.polynomials.map(poly=>numericPoly(poly,v)),q=[f[0]+.45*(f[2]||0),(f[1]||0)+.25*(f[2]||0)];line.push(q);mx=Math.max(mx,Math.abs(q[0]),Math.abs(q[1]));}curves.push(line);}
      const f=state.values.map(x=>R.of(x).number()),q=[f[0]+.45*(f[2]||0),(f[1]||0)+.25*(f[2]||0)];mx=Math.max(mx,Math.abs(q[0]),Math.abs(q[1]));const scale=190/mx,draw=p=>[110+scale*p[0],410-scale*p[1]];
      const drawable=Number.isFinite(mx)&&q.every(Number.isFinite)&&curves.every(line=>line.every(p=>p.every(Number.isFinite)));
      if(drawable){for(const line of curves)e.appendChild(svg('polyline',{points:line.map(draw).map(p=>p.join(',')).join(' '),fill:'none',stroke:a.free?color.green:color.violet,'stroke-width':1,opacity:.6}));
        const origin=draw([0,0]);e.appendChild(title(svg('circle',{cx:origin[0],cy:origin[1],r:5,fill:a.free?color.green:color.orange}),a.free?'Regular quotient origin':'Singular algebraic quotient origin for the supplied rotation examples'));
        const loc=draw(q);e.appendChild(svg('circle',{cx:loc[0],cy:loc[1],r:7,fill:color.orange,stroke:'white','stroke-width':2}));
      }else e.appendChild(svg('text',{x:320,y:240,'text-anchor':'middle',fill:color.ink},'Mesh exceeds numeric drawing range. Exact values remain below.'));
      by('quotient-readout').textContent='Source ('+state.point.join(', ')+') → '+a.input.polynomials.map((p,i)=>p.name+' = '+state.values[i]).join(' · ')+'\nRelation evaluations: '+(state.relations.length?state.relations.join(', '):'none');
      by('quotient-details').textContent='Order '+a.group.length+' · '+a.reflection_count+' reflections · generator degrees '+a.degrees.join(', ')+'\n'+(a.free?'Free polynomial invariant algebra. Its real image can still obey inequalities.':'One verified relation; a singular invariant algebra in these rotation examples. Real separating maps may still have two unconstrained coordinates.')+'\nImage of source circles shown in '+(a.input.polynomials.length>2?'a 2D projection of invariant coordinates.':'invariant coordinates.')+(n>2?' Remaining source coordinates are zero.':'');
      by('hilbert-readout').textContent='Exact H(t) = ('+a.hilbert.numerator.join(', ')+') / ('+a.hilbert.denominator.join(', ')+') [coefficients in ascending powers]';
    }
    function coordinates(){const r=root();if(!r)return;by('coordinate-inputs').replaceChildren(...r.cartan.map((_,i)=>{const label=node('label',{},'ω'+(i+1)+' '),input=node('input',{type:'text',value:point[i],'aria-label':'Fundamental weight coordinate '+(i+1)});input.addEventListener('change',safe(()=>{const next=R.of(input.value);point[i]=next;drawChambers();}));label.appendChild(input);return label;}));by('reflect-controls').replaceChildren(...r.cartan.map((_,i)=>{const b=node('button',{type:'button'},'Reflect s'+(i+1));b.addEventListener('click',safe(()=>{point=reflect(r,i,point);drawChambers();}));return b;}));}
    function selectRoot(){rootIndex=Number(by('system-select').value);weightIndex=0;tensorIndex=0;peel=0;point=root().cartan.map((_,i)=>R.of(i===0?'-3/2':1));coordinates();setOptions('weight-select',root().weights,w=>w.id+' · λ=('+w.highest.join(',')+')');setOptions('tensor-select',root().tensors,t=>t.id);drawChambers();drawWeights();}
    setOptions('system-select',data.roots,r=>r.id);setOptions('quotient-select',data.invariants,q=>q.id);by('weight-mode').value='irrep';by('quotient-x').value='1';by('quotient-y').value='1/2';
    by('system-select').addEventListener('change',safe(selectRoot));
    by('weight-select').addEventListener('change',safe(()=>{weightIndex=Number(by('weight-select').value);by('weight-mode').value='irrep';drawWeights();}));
    by('weight-mode').addEventListener('change',safe(drawWeights));
    by('tensor-select').addEventListener('change',safe(()=>{tensorIndex=Number(by('tensor-select').value);peel=0;by('weight-mode').value='tensor';drawWeights();}));
    by('peel-step').addEventListener('input',safe(()=>{peel=Number(by('peel-step').value);by('weight-mode').value='tensor';drawWeights();}));
    by('peel-next').addEventListener('click',safe(()=>{const t=root().tensors[tensorIndex];if(t)peel=Math.min(t.peel.length,peel+1);by('weight-mode').value='tensor';drawWeights();}));
    by('fold-button').addEventListener('click',safe(()=>{point=fold(root(),point).point;drawChambers();}));
    by('reset-button').addEventListener('click',safe(selectRoot));
    by('quotient-select').addEventListener('change',safe(()=>{quotientIndex=Number(by('quotient-select').value);drawQuotient();}));
    by('quotient-x').addEventListener('change',safe(drawQuotient));by('quotient-y').addEventListener('change',safe(drawQuotient));
    function pointer(event){if(!lastProjection||!root())return;const e=by('chamber-svg'),rect=e.getBoundingClientRect(),sx=(event.clientX-rect.left)*640/rect.width,sy=(event.clientY-rect.top)*480/rect.height,p=dragProjection||lastProjection;let x=(sx-320)/p.scale,y=(240-sy)/p.scale;for(let j=2;j<point.length;j++){x-=p.a[j]*point[j].number();y-=p.b[j]*point[j].number();}if(point.length===1){point[0]=new R(BigInt(Math.round(x/p.a[0]*24)),24n);drawChambers();return;}const det=p.a[0]*(p.b[1]||0)-(p.a[1]||0)*p.b[0];if(Math.abs(det)<1e-12)throw new Error('This projection cannot drag two independent coordinates');const u=(x*p.b[1]-y*p.a[1])/det,v=(y*p.a[0]-x*p.b[0])/det;point[0]=new R(BigInt(Math.round(u*24)),24n);point[1]=new R(BigInt(Math.round(v*24)),24n);drawChambers();}
    by('chamber-svg').addEventListener('pointerdown',event=>{drag=true;dragProjection=lastProjection;by('chamber-svg').setPointerCapture(event.pointerId);event.preventDefault();safe(()=>pointer(event))();});
    by('chamber-svg').addEventListener('pointermove',event=>{if(drag)safe(()=>pointer(event))();});
    by('chamber-svg').addEventListener('pointerup',event=>{drag=false;dragProjection=null;by('chamber-svg').releasePointerCapture(event.pointerId);safe(drawChambers)();});
    by('chamber-svg').addEventListener('pointercancel',()=>{drag=false;dragProjection=null;safe(drawChambers)();});
    if(data.roots.length)selectRoot();drawQuotient();
    return {snapshot(){const r=root(),t=r&&r.tensors[tensorIndex];let invariant=null;if(inv()){const p=Array(inv().input.generators[0].length).fill(0);p[0]=by('quotient-x').value||0;if(p.length>1)p[1]=by('quotient-y').value||0;invariant=invariantState(inv(),p);}return {rootId:r?r.id:null,point:vstr(point),folded:r?vstr(fold(r,point).point):[],remainingDimension:t?tensorState(t,peel).remainingDimension:0,invariant};}};
  }
  const api={R,dot,matVec,reflect,fold,describePoint,weightState,weightAt,tensorState,polynomial,invariantState,mount};global.Q85=api;
  if(typeof document!=='undefined'){const el=document.getElementById('q85-data');if(el)api.app=mount(JSON.parse(el.textContent),document);}
})(globalThis);
