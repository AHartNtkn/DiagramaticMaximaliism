/* Exact ordered simple real extensions of degree 1..6. Coefficients ascend. */
"use strict";
const Q93Field = (() => {
  function gcd(a,b) {
    while (b !== 0n) [a,b] = [b,a%b];
    return a < 0n ? -a : a;
  }
  function q(n,d=1n) {
    if (d===0n) throw Error("zero denominator");
    const g = gcd(n,d) * (d<0n ? -1n : 1n);
    return [n/g,d/g];
  }
  const zero=q(0n), one=q(1n);
  function read(s) {
    if (typeof s !== "string" || !/^-?\d+(?:\/\d+)?$/.test(s))
      throw Error("use an integer or a rational n/d with integer coefficients");
    const [n,d="1"]=s.split("/"); return q(BigInt(n),BigInt(d));
  }
  const fmt = ([n,d]) => d===1n ? String(n) : n+"/"+d;
  const neg = ([x,d]) => [-x,d];
  const add = ([x,d],[y,e]) => q(x*e+y*d,d*e);
  const sub = (a,b) => add(a,neg(b));
  const mul = ([x,d],[y,e]) => q(x*y,d*e);
  const div = ([x,d],[y,e]) => q(x*e,d*y);
  const signQ = ([x]) => x===0n ? 0 : x<0n ? -1 : 1;
  function trim(a) {
    let i=a.length; while(i && a[i-1][0]===0n) i--;
    return a.slice(0,i);
  }
  function plus(a,b) {
    return trim(Array.from({length:Math.max(a.length,b.length)},(_,i) => add(a[i]||zero,b[i]||zero)));
  }
  const minus=(a,b) => plus(a,b.map(neg));
  const scale=(a,c) => trim(a.map(x=>mul(x,c)));
  function times(a,b) {
    if(!a.length || !b.length) return [];
    const r=Array(a.length+b.length-1).fill(zero);
    for(let i=0;i<a.length;i++) for(let j=0;j<b.length;j++) r[i+j]=add(r[i+j],mul(a[i],b[j]));
    return trim(r);
  }
  function quotrem(a,b) {
    if(!b.length) throw Error("polynomial division by zero");
    let r=trim(a); const s=Array(Math.max(0,r.length-b.length+1)).fill(zero);
    while(r.length>=b.length) {
      const k=r.length-b.length, c=div(r.at(-1),b.at(-1)); s[k]=c;
      const v=r.slice(); for(let j=0;j<b.length;j++) v[k+j]=sub(v[k+j],mul(c,b[j]));
      r=trim(v);
    }
    return [trim(s),r];
  }
  function pgcd(a,b) {
    while(b.length) [a,b]=[b,quotrem(a,b)[1]];
    return a.length ? scale(a,div(one,a.at(-1))) : [];
  }
  function bezout(a,b) {
    let s=[one],t=[];
    while(b.length) {
      const [d,r]=quotrem(a,b);
      [a,b]=[b,r]; [s,t]=[t,minus(s,times(d,t))];
    }
    if(a.length!==1) throw Error("element has no multiplicative inverse");
    return scale(s,div(one,a[0]));
  }
  function at(p,x) {
    let acc=zero;for(let i=p.length-1;i>=0;i--) acc=add(mul(acc,x),p[i]);
    return acc;
  }
  function sturm(p) {
    let a=trim(p), b=trim(a.slice(1).map((c,i)=>mul(c,q(BigInt(i+1)))));
    const seq=a.length ? [a] : [];
    while(b.length) { seq.push(b); [a,b]=[b,quotrem(a,b)[1].map(neg)]; }
    return seq;
  }
  function variations(seq,x) {
    let last=0,count=0;
    for(const p of seq) {
      const s=signQ(at(p,x)); if(!s) continue;
      if(last&&s!==last) count++; last=s;
    }
    return count;
  }
  function divisors(n) {
    n=n<0n ? -n:n;
    const values=[];
    for(let k=1n;k*k<=n;k++) if(n%k===0n) {
      values.push(k,-k); if(k*k!==n) values.push(n/k,-n/k);
    }
    return values;
  }
  function integralForm(p) {
    let lcm=1n;for(const [,d] of p) lcm=(lcm/gcd(lcm,d))*d;
    const v=p.map(([n,d])=>n*(lcm/d));
    const content=v.reduce(gcd,0n);return v.map(x=>q(x/content));
  }
  // If a primitive polynomial has a rational factor, Gauss gives an integral
  // factor of degree at most floor(d/2). Its values divide the sampled values.
  function irreducible(p) {
    const degree=p.length-1;if(degree===1) return true;
    const h=integralForm(p);
    for(const prime of [2n,3n,5n,7n,11n,13n,17n,19n,23n,29n,31n]) {
      if(h.at(-1)[0]%prime && h[0][0]%(prime*prime) && h.slice(0,-1).every(([v])=>v%prime===0n)) return true;
    }
    const xs=[], ds=[];
    for(let j=0;xs.length<=Math.floor(degree/2);j++) {
      const n=j%2===0 ? -BigInt(j/2) : BigInt((j+1)/2);
      const value=at(h,q(n))[0]; if(value===0n) return false;
      xs.push(q(n));ds.push(divisors(value));
    }
    for(let k=1;k<=Math.floor(degree/2);k++) {
      const bases=[];
      for(let i=0;i<=k;i++) {
        let basis=[one];
        for(let j=0;j<=k;j++) if(i!==j) {
          basis=scale(times(basis,[neg(xs[j]),one]),div(one,sub(xs[i],xs[j])));
        }
        bases.push(basis);
      }
      function hasFactor(i,partial) {
        if(i===k+1) return partial.length===k+1 && partial.every(c=>c[1]===1n) && !quotrem(h,partial)[1].length;
        return ds[i].some(v=>(i>0 || v>0n) && hasFactor(i+1,plus(partial,scale(bases[i],q(v)))));
      }
      if(hasFactor(0,[])) return false;
    }
    return true;
  }
  class Field {
    constructor(polynomial,interval) {
      this.p=trim(polynomial.map(read));
      if(this.p.length!==polynomial.length || this.p.length<2 || this.p.length>7 || fmt(this.p.at(-1))!=="1")
        throw Error("expected a monic polynomial of degree 1 through 6");
      this.seq=sturm(this.p);
      if(this.seq.at(-1).length!==1 || !irreducible(this.p)) throw Error("polynomial is reducible or not squarefree");
      if(interval.length!==2) throw Error("expected two rational endpoints");
      [this.lo,this.hi]=interval.map(read);
      if(signQ(sub(this.hi,this.lo))!==1 || signQ(at(this.p,this.lo))*signQ(at(this.p,this.hi))!==-1 ||
          variations(this.seq,this.lo)-variations(this.seq,this.hi)!==1) throw Error("interval does not isolate one simple root");
    }
    bracket(){return [fmt(this.lo),fmt(this.hi)];}
    counts(){return [variations(this.seq,this.lo),variations(this.seq,this.hi)];}
    refine(){
      if(!signQ(sub(this.hi,this.lo))) return;
      const mid=mul(add(this.lo,this.hi),q(1n,2n)), s=signQ(at(this.p,mid));
      if(!s) {this.lo=mid;this.hi=mid;return;}
      if(variations(this.seq,this.lo)-variations(this.seq,mid)===1) this.hi=mid;
      else this.lo=mid;
    }
    reduce(a){return quotrem(a,this.p)[1];}
    el(coeff){return this.reduce(coeff.map(read));}
    out(a){return a.length ? a.map(fmt) : ["0"];}
    add(a,b){return plus(a,b);}
    sub(a,b){return minus(a,b);}
    mul(a,b){return this.reduce(times(a,b));}
    inv(a){return this.reduce(bezout(a,this.p));}
    sign(a){
      if(!a.length) return 0;
      if(pgcd(a,this.p).length!==1) throw Error("element is not reduced in an irreducible extension");
      const seq=sturm(a);
      for(;;) {
        const s=signQ(at(a,this.lo));
        if(s && signQ(at(a,this.hi)) && variations(seq,this.lo)===variations(seq,this.hi)) return s;
        this.refine();
      }
    }
  }
  return {Field};
})();
if(typeof module!=="undefined" && module.exports) module.exports=Q93Field;
