'use strict';
/* Decision arithmetic uses only BigInt. SVG coordinates are a separate renderer. */
const Exact = (() => {
  const gcd = (a,b) => { a=a<0n?-a:a; b=b<0n?-b:b; while(b){const t=a%b;a=b;b=t;}return a; };
  class Q {
    constructor(n,d=1n) { if(d===0n)throw Error('zero denominator'); if(d<0n){n=-n;d=-d;}const g=gcd(n,d);this.n=n/g;this.d=d/g; }
    static parse(s) { if(typeof s!=='string'||!(/^-?(0|[1-9][0-9]*)(\/[1-9][0-9]*)?$/.test(s)))throw Error('canonical rational required');const p=s.split('/');const q=new Q(BigInt(p[0]),p.length===2?BigInt(p[1]):1n);if(q.toString()!==s)throw Error('noncanonical rational');return q; }
    add(b){return new Q(this.n*b.d+b.n*this.d,this.d*b.d);}
    sub(b){return new Q(this.n*b.d-b.n*this.d,this.d*b.d);}
    mul(b){return new Q(this.n*b.n,this.d*b.d);}
    div(b){return new Q(this.n*b.d,this.d*b.n);}
    neg(){return new Q(-this.n,this.d);}
    sign(){return this.n>0n?1:this.n<0n?-1:0;}
    cmp(b){return this.sub(b).sign();}
    pow(k){return new Q(this.n**BigInt(k),this.d**BigInt(k));}
    toString(){return this.d===1n?String(this.n):`${this.n}/${this.d}`;}
  }
  const z=()=>new Q(0n), one=()=>new Q(1n), qi=(n)=>new Q(BigInt(n));
  const trim=p=>{const r=p.slice();while(r.length>1&&r[r.length-1].sign()===0)r.pop();return r.length?r:[z()];};
  const zero=p=>p.length===1&&p[0].sign()===0;
  const deriv=p=>p.length===1?[z()]:p.slice(1).map((a,i)=>a.mul(qi(i+1)));
  const divrem=(p,q)=>{p=trim(p);q=trim(q);if(zero(q))throw Error('zero divisor');const r=p.slice();const out=Array.from({length:Math.max(1,p.length-q.length+1)},z);while(!zero(trim(r))&&trim(r).length>=q.length){while(r.length>1&&r[r.length-1].sign()===0)r.pop();const k=r.length-q.length;const a=r[r.length-1].div(q[q.length-1]);out[k]=a;for(let j=0;j<q.length;j++)r[k+j]=r[k+j].sub(a.mul(q[j]));}return [trim(out),trim(r)];};
  const monic=p=>{p=trim(p);return zero(p)?p:p.map(a=>a.div(p[p.length-1]));};
  const pgcd=(a,b)=>{while(!zero(b)){const r=divrem(a,b)[1];a=b;b=r;}return monic(a);};
  const sqfree=p=>monic(divrem(p,pgcd(p,deriv(p)))[0]);
  const ev=(p,x)=>{let y=z();for(let j=p.length-1;j>=0;j--)y=y.mul(x).add(p[j]);return y;};
  function hermite(f,g){f=monic(f);g=trim(g);const n=f.length-1;if(n<1)throw Error('nonconstant polynomial required');const m=2*(n-1)+g.length-1;const s=[qi(n)];for(let k=1;k<=m;k++){let t=z();for(let j=1;j<=Math.min(k-1,n);j++)t=t.add(f[n-j].mul(s[k-j]));if(k<=n)t=t.add(qi(k).mul(f[n-k]));s.push(t.neg());}const h=Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>g.reduce((v,a,k)=>v.add(a.mul(s[i+j+k])),z())));return h;}
  function inertia(matrix){let a=matrix.map(r=>r.slice());const result=[0,0,0],blocks=[];while(a.length){const n=a.length;let p=-1;for(let i=0;i<n;i++)if(a[i][i].sign()){p=i;break;}if(p>=0){if(p){[a[0],a[p]]=[a[p],a[0]];for(const row of a)[row[0],row[p]]=[row[p],row[0]];}const d=a[0][0];result[d.sign()>0?0:1]++;blocks.push([[d.toString()]]);a=a.slice(1).map((r,i)=>r.slice(1).map((v,j)=>v.sub(a[i+1][0].mul(a[0][j+1]).div(d))));continue;}let pair=null;for(let i=0;i<n&&!pair;i++)for(let j=i+1;j<n;j++)if(a[i][j].sign()){pair=[i,j];break;}if(!pair){result[2]+=n;for(let i=0;i<n;i++)blocks.push([['0']]);break;}const order=[pair[0],pair[1],...Array.from({length:n},(_,i)=>i).filter(i=>i!==pair[0]&&i!==pair[1])];a=order.map(i=>order.map(j=>a[i][j]));const b=a[0][1];result[0]++;result[1]++;blocks.push([['0',b.toString()],[b.toString(),'0']]);a=a.slice(2).map((r,i)=>r.slice(2).map((v,j)=>v.sub(a[i+2][0].mul(a[1][j+2]).add(a[i+2][1].mul(a[0][j+2])).div(b))));}return {inertia:result,blocks,signature:result[0]-result[1],rank:result[0]+result[1]};}
  const variations=signs=>{const s=signs.filter(x=>x!==0);let n=0;for(let i=1;i<s.length;i++)if(s[i]!==s[i-1])n++;return n;};
  function sturm(f){const p=sqfree(f),chain=[p,deriv(p)];while(!zero(chain[chain.length-1])){const r=divrem(chain[chain.length-2],chain[chain.length-1])[1];if(zero(r))break;chain.push(r.map(x=>x.neg()));}const v=side=>variations(chain.map(p=>p[p.length-1].sign()*(side<0&&(p.length-1)%2?-1:1)));return {chain:chain.map(p=>p.map(x=>x.toString())),count:v(-1)-v(1)};}
  function univariate(fs,gs=['1']){const f=fs.map(Q.parse),g=gs.map(Q.parse);const h=hermite(f,g);return {matrix:h.map(r=>r.map(a=>a.toString())),...inertia(h),sturm:sturm(f)};}
  function quartic(a,b){a=Q.parse(a);b=Q.parse(b);const u=univariate([b.toString(),'0',a.toString(),'0','1']);const d=a.pow(2).sub(qi(4).mul(b));let label='open chamber';if(b.sign()===0)label=a.sign()===0?'quadruple real root':'real-root boundary';if(d.sign()===0&&b.sign()!==0)label=a.sign()>0?'complex-only collision':'real double-root collision';return {...u,a:a.toString(),b:b.toString(),discriminant:qi(16).mul(b).mul(d.pow(2)).toString(),label,exists:u.signature>0,nonnegative:b.sign()>=0&&(a.sign()>=0||qi(4).mul(b).cmp(a.pow(2))>=0)};}
  function cubicHalfLine(a,b){a=Q.parse(a);b=Q.parse(b);const disc=qi(27).mul(b.pow(2)).add(qi(4).mul(a.pow(3)));const feasible=b.sign()>=0&&(a.sign()>=0||disc.sign()>=0);let witness=null;if(!feasible){let x=z();if(b.sign()>=0){let lo=z(),hi=one();const r=a.neg().div(qi(3));while(hi.pow(2).cmp(r)<=0)hi=hi.mul(qi(2));for(;;){x=lo.add(hi).div(qi(2));const value=x.pow(3).add(a.mul(x)).add(b);if(value.sign()<0)break;if(x.pow(2).cmp(r)<0)lo=x;else hi=x;}}witness={x:x.toString(),value:x.pow(3).add(a.mul(x)).add(b).toString()};}return {feasible,condition:disc.toString(),witness};}
  return {Q,univariate,quartic,cubicHalfLine,hermite,inertia,sturm,ev};
})();
if(typeof module!=='undefined'&&module.exports)module.exports=Exact;
