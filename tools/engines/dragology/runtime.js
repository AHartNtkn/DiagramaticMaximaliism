/* Q69 offline runtime. Finite decisions and analytic branch tests use BigInt
 * rational arithmetic. Floating point is restricted to display coordinates,
 * square/cubic root drawing, SVG transforms, and sampled circle phase lifting. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  root.Q69 = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  function lex(a,b) {const x=Array.from(a,c=>c.codePointAt(0)),y=Array.from(b,c=>c.codePointAt(0));for(let i=0;i<Math.min(x.length,y.length);i++)if(x[i]!==y[i])return x[i]<y[i]?-1:1;return x.length-y.length;}
  const clone = x => x === undefined ? undefined : JSON.parse(JSON.stringify(x));
  function gcd(a,b) { a=a<0n?-a:a; b=b<0n?-b:b; while(b){const t=a%b;a=b;b=t;} return a; }
  class Fraction {
    constructor(a, b) {
      if (a instanceof Fraction && b===undefined) {this.n=a.n;this.d=a.d;return;}
      if (b===undefined) {
        if(typeof a==='number' && !Number.isSafeInteger(a))throw new TypeError('Use Fraction.decimal for display-coordinate conversion');
        const s=String(a);
        if(!/^[+-]?\d+(?:\/\d+)?$/.test(s))throw new TypeError('Invalid rational: '+s);
        const p=s.split('/');a=BigInt(p[0]);b=p.length===2?BigInt(p[1]):1n;
      } else {a=BigInt(a);b=BigInt(b);}
      if(b===0n)throw new RangeError('Zero denominator');
      if(b<0n){a=-a;b=-b;}const g=gcd(a,b);this.n=a/g;this.d=b/g;
    }
    static decimal(value) {
      const s=String(value),m=s.match(/^([+-]?)(\d+)(?:\.(\d*))?(?:e([+-]?\d+))?$/i);
      if(!m)throw new TypeError('Nonfinite or invalid decimal coordinate');
      const frac=m[3]||'', exp=Number(m[4]||0)-frac.length;
      if(!Number.isSafeInteger(exp)||Math.abs(exp)>10000)throw new RangeError('Decimal exponent out of range');
      let n=BigInt((m[1]==='-'?'-':'')+m[2]+frac),d=1n;
      if(exp>=0)n*=10n**BigInt(exp);else d=10n**BigInt(-exp);
      return new Fraction(n,d);
    }
    add(x){x=new Fraction(x);return new Fraction(this.n*x.d+x.n*this.d,this.d*x.d);}
    sub(x){x=new Fraction(x);return new Fraction(this.n*x.d-x.n*this.d,this.d*x.d);}
    mul(x){x=new Fraction(x);return new Fraction(this.n*x.n,this.d*x.d);}
    div(x){x=new Fraction(x);if(x.n===0n)throw new RangeError('Division by zero');return new Fraction(this.n*x.d,this.d*x.n);}
    neg(){return new Fraction(-this.n,this.d);}
    sq(){return this.mul(this);}
    compare(x){x=new Fraction(x);const z=this.n*x.d-x.n*this.d;return z<0n?-1:z>0n?1:0;}
    toString(){return this.d===1n?String(this.n):this.n+'/'+this.d;}
    toNumber(){if(this.n===0n)return 0;const sign=this.n<0n?-1:1,a=(this.n<0n?-this.n:this.n).toString(),b=this.d.toString(),ap=a.slice(0,17),bp=b.slice(0,17);let mantissa=(Number(ap)/10**(ap.length-1))/(Number(bp)/10**(bp.length-1)),exponent=a.length-b.length;if(mantissa<1){mantissa*=10;exponent--;}if(exponent>308)return sign*Infinity;if(exponent< -324)return sign*0;if(exponent< -308)return sign*(mantissa*1e-308)*10**(exponent+308);return sign*mantissa*10**exponent;}
    toJSON(){return this.toString();}
  }
  const F=x=>new Fraction(x),zero=F(0),one=F(1),half=F('1/2');
  const pointF=p=>p.map(F),strings=p=>p.map(x=>F(x).toString()),numbers=p=>p.map(x=>F(x).toNumber());
  const sub=(a,b)=>[a[0].sub(b[0]),a[1].sub(b[1])];
  const dot=(a,b)=>a[0].mul(b[0]).add(a[1].mul(b[1]));
  const dist=(a,b)=>dot(sub(a,b),sub(a,b));
  const pointKey=p=>strings(p).join(',');
  function nearest(targets, point) {
    const u=pointF(point);let best=null,ids=[];
    for(const t of targets){const d=dist(t.anchor,u),cmp=best===null?-1:d.compare(best);if(cmp<0){best=d;ids=[t.id];}else if(cmp===0)ids.push(t.id);}
    if(best===null)throw new Error('The frozen legal target set is empty');
    ids.sort(lex);return {nearest:ids,winner:ids[0],distance2:best.toString(),pointer:strings(u)};
  }
  function createController(system,layoutId,options={}) {
    if(system.kind!=='finite')return createContinuousController(system,layoutId,options);
    const c={system,layoutId:layoutId||system.layouts[0].id,committed:system.initial,preview:null,gesture:null,history:[],lastDecision:null,onChange:options.onChange||(()=>{})};
    Object.defineProperty(c,'state',{get(){return this.preview===null?this.committed:this.preview;}});
    c.snapshot=function(){
      const s=this.state;
      return {state:s,committed:this.committed,preview:this.gesture!==null,layoutId:this.layoutId,
        gesture:this.gesture?{source:this.gesture.source,handle:this.gesture.handle,targets:this.gesture.targets.map(t=>t.id)}:null,
        panes:this.system.layouts.map(l=>({id:l.id,records:clone(l.renders[s])})),
        views:(this.system.views||[]).map(v=>({id:v.id,value:clone(v.values[s])})),
        model:clone(this.system.models?.[s]),decision:clone(this.lastDecision),history:clone(this.history)};
    };
    c.setState=function(s){if(!this.system.states.includes(s))throw new Error('Unknown state '+s);pointerCancel(this);this.committed=s;this.preview=null;this.lastDecision=null;this.onChange(this.snapshot());};
    c.setLayout=function(id){if(!this.system.layouts.some(l=>l.id===id))throw new Error('Unknown layout '+id);pointerCancel(this);this.layoutId=id;this.lastDecision=null;this.onChange(this.snapshot());};
    c.rewind=function(){pointerCancel(this);const h=this.history.pop();if(!h)return false;this.committed=h.source;this.preview=null;this.lastDecision=null;this.onChange(this.snapshot());return true;};
    c.reset=function(){pointerCancel(this);this.committed=this.system.initial;this.preview=null;this.history=[];this.lastDecision=null;this.onChange(this.snapshot());};
    c.lift=function(viewId,value,apply=false){const v=this.system.views?.find(w=>w.id===viewId);if(!v)throw new Error('Unknown view '+viewId);const states=this.system.states.filter(s=>stable(v.values[s])===stable(value)).sort(lex),result={view:viewId,value:clone(value),states,unique:states.length===1,applied:false};if(apply&&result.unique){pointerCancel(this);const source=this.committed;this.committed=states[0];this.preview=null;this.lastDecision=null;if(source!==this.committed)this.history.push({source,target:this.committed,handle:'view:'+viewId,layout:this.layoutId});result.applied=true;this.onChange(this.snapshot());}return result;};
    return c;
  }
  function capture(c,e){if(e.currentTarget?.setPointerCapture){try{e.currentTarget.setPointerCapture(e.pointerId);c.gesture.captureTarget=e.currentTarget;}catch(_){/* A synthetic event need not have native capture. */}}}
  function release(g){if(g?.captureTarget?.releasePointerCapture){try{if(!g.captureTarget.hasPointerCapture||g.captureTarget.hasPointerCapture(g.pointerId))g.captureTarget.releasePointerCapture(g.pointerId);}catch(_){}}}
  function pointerDown(c,e) {
    if(c.gesture||e.button!==undefined&&e.button!==0)return false;
    if(c.system.kind==='continuous')return continuousDown(c,e);
    if(!c.system.handles.includes(e.handle))return false;
    const source=c.committed,layout=c.system.layouts.find(l=>l.id===c.layoutId);
    const ids=[...new Set(c.system.transitions.filter(t=>t.source===source&&t.handle===e.handle).map(t=>t.target))].sort(lex);
    if(!ids.length)return false;
    const targets=ids.map(id=>{const render=clone(layout.renders[id]),r=render[e.handle];if(!r)throw new Error('Same handle missing in target '+id);return {id,render,anchor:[F(r.x),F(r.y)]};});
    c.gesture={source,handle:e.handle,layoutId:c.layoutId,targets,pointerId:e.pointerId};
    capture(c,e);e.preventDefault?.();return pointerMove(c,e);
  }
  function pointerMove(c,e) {
    const g=c.gesture;if(!g||e.pointerId!==undefined&&e.pointerId!==g.pointerId)return false;
    if(c.system.kind==='continuous')return continuousMove(c,e);
    const d=nearest(g.targets,e.point);c.preview=d.winner;c.lastDecision=d;e.preventDefault?.();c.onChange(c.snapshot());return true;
  }
  function pointerUp(c,e) {
    const g=c.gesture;if(!g||e.pointerId!==undefined&&e.pointerId!==g.pointerId)return false;
    if(e.point)pointerMove(c,e);
    if(c.system.kind==='continuous') {
      if(JSON.stringify(c.current)!==JSON.stringify(g.saved))c.history.push(g.saved);
    } else {
      c.committed=c.state;
      if(c.committed!==g.source)c.history.push({source:g.source,target:c.committed,handle:g.handle,layout:g.layoutId});
      c.preview=null;
    }
    c.gesture=null;release(g);c.onChange(c.snapshot());return true;
  }
  function pointerCancel(c,e={}) {
    const g=c.gesture;if(!g||e.pointerId!==undefined&&e.pointerId!==g.pointerId)return false;
    c.gesture=null;
    if(c.system.kind==='continuous')c.current=g.saved;else {c.committed=g.source;c.preview=null;c.lastDecision=null;}
    release(g);c.onChange(c.snapshot());return true;
  }
  function createPointerHandlers(c,environment={}) {
    const p=environment.pointFromEvent||((e)=>e.point),h=environment.handleFromEvent||((e)=>e.handle);
    const adapt=(e,withPoint)=>({pointerId:e.pointerId,button:e.button,currentTarget:e.currentTarget,point:withPoint?p(e):undefined,handle:h(e),preventDefault:()=>e.preventDefault?.()});
    return {pointerdown:e=>pointerDown(c,adapt(e,true)),pointermove:e=>{if(c.gesture)return pointerMove(c,adapt(e,true));},
      pointerup:e=>{if(c.gesture)return pointerUp(c,adapt(e,true));},pointercancel:e=>pointerCancel(c,adapt(e,false)),lostpointercapture:e=>pointerCancel(c,adapt(e,false))};
  }
  function clipVoronoi(targets,bounds) {
    const [xmin,ymin,xmax,ymax]=bounds.map(F),initial=[[xmin,ymin],[xmax,ymin],[xmax,ymax],[xmin,ymax]];
    return targets.map(t=>{
      let poly=initial.map(p=>p.slice());
      for(const q of targets){if(q.id===t.id)continue;
        const a=q.anchor[0].sub(t.anchor[0]).mul(2),b=q.anchor[1].sub(t.anchor[1]).mul(2),v=dot(q.anchor,q.anchor).sub(dot(t.anchor,t.anchor));
        const value=p=>a.mul(p[0]).add(b.mul(p[1])).sub(v),next=[];
        for(let i=0;i<poly.length;i++){const start=poly[i],end=poly[(i+1)%poly.length],vs=value(start),ve=value(end),ins=vs.compare(0)<=0,ine=ve.compare(0)<=0;
          if(ins)next.push(start);
          if(ins!==ine){const u=vs.div(vs.sub(ve));next.push([start[0].add(end[0].sub(start[0]).mul(u)),start[1].add(end[1].sub(start[1]).mul(u))]);}
        }poly=next;if(!poly.length)break;
      }
      return {id:t.id,polygon:poly.map(strings),aliases:targets.filter(q=>pointKey(q.anchor)===pointKey(t.anchor)).map(q=>q.id).sort(lex)};
    });
  }
  function segmentProjection(a,b,u){a=pointF(a);b=pointF(b);const v=sub(b,a),n=dot(v,v);if(n.compare(0)===0)throw new Error('Degenerate segment');let t=dot(sub(u,a),v).div(n);if(t.compare(0)<0)t=zero;if(t.compare(1)>0)t=one;const p=[a[0].add(v[0].mul(t)),a[1].add(v[1].mul(t))];return {parameter:t.toString(),point:strings(p),distance2:dist(u,p).toString()};}
  function exactBest(projections){let best=null,rows=[];for(const r of projections){const d=F(r.distance2),cmp=best===null?-1:d.compare(best);if(cmp<0){best=d;rows=[r];}else if(cmp===0&&!rows.some(p=>pointKey(p.point)===pointKey(r.point)))rows.push(r);}rows.sort((a,b)=>F(a.point[0]).compare(b.point[0])||F(a.point[1]).compare(b.point[1]));return rows;}
  function radical(a,b,c){if(F(b).compare(0)===0)return F(a).toString();return {rational:F(a).toString(),coefficient:F(b).toString(),radicand:F(c).toString()};}
  function evalValue(v){if(typeof v==='string')return F(v).toNumber();return F(v.rational).toNumber()+F(v.coefficient).toNumber()*Math.sqrt(F(v.radicand).toNumber());}
  function angleOrder(a,b){const halfplane=v=>v[1].compare(0)>0||v[1].compare(0)===0&&v[0].compare(0)>=0?0:1,ha=halfplane(a),hb=halfplane(b);if(ha!==hb)return ha-hb;return -a[0].mul(b[1]).sub(a[1].mul(b[0])).compare(0);}
  function projectApprox(geometry,pointer,previous={}) {
    const g=geometry,u=pointF(pointer),[x,y]=u,exact={type:g.type,pointer:strings(u),nearest:[],multiplicity:1,parameter_fibre:g.cover||1};
    let point,phase=previous.phase||0,rawAngle=previous.rawAngle||0,sheet=0,ambiguousStep=false,turns=BigInt(previous.turns||'0'),vector=previous.vector,liftStatus=previous.liftStatus||'conditional';
    if(g.type==='segment')exact.nearest=[segmentProjection(g.a,g.b,u)];
    else if(g.type==='polygon') {
      const vs=g.vertices.map(pointF),inside=vs.every((a,i)=>{const b=vs[(i+1)%vs.length];return b[0].sub(a[0]).mul(y.sub(a[1])).sub(b[1].sub(a[1]).mul(x.sub(a[0]))).compare(0)>=0;});
      exact.nearest=inside?[{point:strings(u),distance2:'0'}]:exactBest(vs.map((a,i)=>segmentProjection(strings(a),strings(vs[(i+1)%vs.length]),u)));
    } else if(g.type==='v') {
      const a=[x.compare(0)>0?x:zero,zero],b=[zero,y.compare(0)>0?y:zero];
      exact.nearest=exactBest([a,b].map(p=>({point:strings(p),distance2:dist(u,p).toString()})));
    } else if(g.type==='parallel_lines') {
      const v=F(g.gap).div(2);exact.nearest=exactBest([v.neg(),v].map(z=>({point:[x.toString(),z.toString()],distance2:y.sub(z).sq().toString()})));
    } else if(g.type==='circle') {
      const center=pointF(g.center),d=sub(u,center),d2=dot(d,d),r=F(g.radius);
      if(d2.compare(0)===0){exact.nearest='entire_circle';exact.multiplicity='infinity';exact.distance2=r.sq().toString();point=previous.point||[center[0].add(r).toNumber(),center[1].toNumber()];liftStatus='singular';}
      else {
        exact.nearest=[{point:[radical(center[0],r.mul(d[0]).div(d2),d2),radical(center[1],r.mul(d[1]).div(d2),d2)],distance2:radical(d2.add(r.sq()),r.mul(-2),d2)}];
        point=exact.nearest[0].point.map(evalValue);rawAngle=Math.atan2(d[1].toNumber(),d[0].toNumber());
        if(previous.memory===false){turns=0n;liftStatus='memoryless';}
        else if(previous.vector){const old=pointF(previous.vector),cross=old[0].mul(d[1]).sub(old[1].mul(d[0])).compare(0),product=dot(old,d).compare(0),order=angleOrder(old,d);ambiguousStep=cross===0&&product<0;
          if(cross>0&&order>0||ambiguousStep&&order>0)turns+=1n;
          if(cross<0&&order<0)turns-=1n;
          if(ambiguousStep)liftStatus='undersampled';else if(liftStatus==='memoryless')liftStatus='conditional';
        }
        vector=strings(d);phase=(rawAngle<0?rawAngle+2*Math.PI:rawAngle)+Number(turns)*2*Math.PI;
      }
      const cover=BigInt(g.cover||1);sheet=Number((turns%cover+cover)%cover);
    } else if(g.type==='parabola') {
      if(x.compare(0)===0){
        if(y.compare(half)<=0)exact.nearest=[{parameter:'0',point:['0','0'],distance2:y.sq().toString()}];
        else {const z=y.sub(half);exact.nearest=[-1,1].map(sign=>({parameter:radical(0,sign,z),point:[radical(0,sign,z),z.toString()],distance2:y.sub('1/4').toString()}));}
      } else {
        const sign=x.compare(0),ax=sign<0?x.neg():x,linear=one.sub(y.mul(2));
        const poly=t=>t.sq().mul(t).mul(2).add(linear.mul(t)).sub(ax);
        let lo=zero,hi=one;while(poly(hi).compare(0)<0)hi=hi.mul(2);
        for(let i=0;i<64;i++){const mid=lo.add(hi).div(2),v=poly(mid).compare(0);if(v===0){lo=mid;hi=mid;break;}if(v<0)lo=mid;else hi=mid;}
        const interval=sign>0?[lo,hi]:[hi.neg(),lo.neg()];
        const parameter={polynomial:[x.neg().toString(),linear.toString(),'0','2'],interval:interval.map(t=>t.toString())};
        exact.nearest=[{parameter,point:['t','t^2'],distance2:{polynomial:[x.sq().add(y.sq()).toString(),x.mul('-3/2').toString(),half.sub(y).toString()],variable:'t'}}];
        const t=interval[0].add(interval[1]).div(2).toNumber();point=[t,t*t];
      }
    } else throw new Error('Unsupported geometry '+g.type);
    if(Array.isArray(exact.nearest)){exact.multiplicity=exact.nearest.length;if(!point)point=exact.nearest[0].point.map(evalValue);}
    return {point,exact,phase,rawAngle,sheet,memory:previous.memory!==false,ambiguousStep,turns:turns.toString(),vector,liftStatus};
  }
  function initialPoint(g){if(g.type==='segment')return g.a;if(g.type==='polygon')return g.vertices[0];if(g.type==='circle')return [F(g.center[0]).add(g.radius).toString(),String(g.center[1])];if(g.type==='parallel_lines')return ['0',F(g.gap).div(2).toString()];return ['0','0'];}
  function createContinuousController(system,id,options={}) {
    const c={system,layoutId:id||system.candidates[0].id,gesture:null,history:[],onChange:options.onChange||(()=>{}),memory:true};
    c.geometry=()=>system.candidates.find(k=>k.id===c.layoutId).geometry;
    c.current=projectApprox(c.geometry(),initialPoint(c.geometry()),{memory:true});
    c.snapshot=()=>({kind:'continuous',layoutId:c.layoutId,current:clone(c.current),preview:!!c.gesture,history:clone(c.history)});
    c.setLayout=function(id){if(!system.candidates.some(k=>k.id===id))throw new Error('Unknown candidate');pointerCancel(c);c.layoutId=id;c.reset();};
    c.reset=function(){pointerCancel(c);c.current=projectApprox(c.geometry(),initialPoint(c.geometry()),{memory:c.memory});c.history=[];c.onChange(c.snapshot());};
    c.rewind=function(){pointerCancel(c);if(!c.history.length)return false;c.current=c.history.pop();c.onChange(c.snapshot());return true;};
    c.setMemory=function(flag){c.memory=!!flag;c.current=projectApprox(c.geometry(),c.current.exact.pointer,{...c.current,memory:c.memory,liftStatus:c.memory?'conditional':'memoryless'});c.onChange(c.snapshot());};
    c.query=function(point){c.history.push(clone(c.current));c.current=projectApprox(c.geometry(),point,{...c.current,memory:c.memory});c.onChange(c.snapshot());};
    return c;
  }
  function continuousDown(c,e){if(e.handle!=='continuous')return false;c.gesture={pointerId:e.pointerId,saved:clone(c.current),handle:'continuous'};capture(c,e);return continuousMove(c,e);}
  function continuousMove(c,e){c.current=projectApprox(c.geometry(),e.point,{...c.current,memory:c.memory});e.preventDefault?.();c.onChange(c.snapshot());return true;}

  const NS='http://www.w3.org/2000/svg';
  function svgEl(name,attrs={},text){const n=document.createElementNS(NS,name);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,String(v));if(text!==undefined)n.textContent=text;return n;}
  function htmlEl(name,cls,text){const n=document.createElement(name);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;}
  const pretty=x=>typeof x==='string'?x:JSON.stringify(x);
  function stable(x){if(Array.isArray(x))return '['+x.map(stable).join(',')+']';if(x&&typeof x==='object')return '{'+Object.keys(x).sort(lex).map(k=>JSON.stringify(k)+':'+stable(x[k])).join(',')+'}';return JSON.stringify(x);}
  function color(id){let code=0;for(const letter of String(id))code=(code*31+letter.charCodeAt(0))>>>0;const h=((code*137.508)%360)/60,c=.455,x=c*(1-Math.abs(h%2-1)),m=.4225;const rgb=h<1?[c,x,0]:h<2?[x,c,0]:h<3?[0,c,x]:h<4?[0,x,c]:h<5?[x,0,c]:[c,0,x];return '#'+rgb.map(v=>Math.round((v+m)*255).toString(16).padStart(2,'0')).join('');}
  function finiteBounds(layout){
    const pts=[];
    for(const records of Object.values(layout.renders))for(const r of Object.values(records)){
      const x=F(r.x),y=F(r.y),w=F(r.w||0).div(2),h=F(r.h||0).div(2);
      pts.push([x.sub(w),y.sub(h)],[x.add(w),y.add(h)]);
      if(r.kind==='line')pts.push([F(r.x2).sub(w),F(r.y2).sub(h)],[F(r.x2).add(w),F(r.y2).add(h)]);
    }
    return paddedBounds(pts,'1/8');
  }
  function paddedBounds(pts,padding){
    if(!pts.length)return ['-1','-1','1','1'];
    let xmin=pts[0][0],xmax=xmin,ymin=pts[0][1],ymax=ymin;
    for(const [x,y] of pts){if(x.compare(xmin)<0)xmin=x;if(x.compare(xmax)>0)xmax=x;if(y.compare(ymin)<0)ymin=y;if(y.compare(ymax)>0)ymax=y;}
    const sx=xmax.sub(xmin),sy=ymax.sub(ymin),span=sx.compare(sy)>0?sx:sy,pad=span.compare(0)===0?one:span.mul(padding);
    return strings([xmin.sub(pad),ymin.sub(pad),xmax.add(pad),ymax.add(pad)]);
  }
  function continuousBounds(g){
    if(g.type==='segment')return paddedBounds([g.a,g.b].map(pointF),'1/3');
    if(g.type==='polygon')return paddedBounds(g.vertices.map(pointF),'1/4');
    if(g.type==='circle'){const [x,y]=pointF(g.center),r=F(g.radius).mul('17/10');return strings([x.sub(r),y.sub(r),x.add(r),y.add(r)]);}
    if(g.type==='parabola')return ['-3','-1','3','5'];
    if(g.type==='v')return ['-1','-1','4','4'];
    const gap=F(g.gap);return strings([gap.mul(-2),gap.mul(-2),gap.mul(2),gap.mul(2)]);
  }
  function setViewBox(svg,bounds,flip){const [x0,y0,x1,y1]=bounds.map(x=>F(x).toNumber());svg.setAttribute('viewBox',[x0,flip?-y1:y0,x1-x0,y1-y0].join(' '));return Math.max(x1-x0,y1-y0);}
  function worldPoint(svg,event,flip){const p=svg.createSVGPoint();p.x=event.clientX;p.y=event.clientY;const m=svg.getScreenCTM();if(!m)throw new Error('SVG has no screen transform');const v=p.matrixTransform(m.inverse());return [Fraction.decimal(v.x).toString(),Fraction.decimal(flip?-v.y:v.y).toString()];}
  function recordsLayer(records,handles,scale,interactive,state){
    const layer=svgEl('g',{'data-state':state||''});
    for(const id of Object.keys(records).sort(lex)){
      const r=records[id],x=F(r.x).toNumber(),y=F(r.y).toNumber(),w=F(r.w||0).toNumber(),h=F(r.h||0).toNumber(),handle=handles.includes(id),g=svgEl('g',{'data-record':id});
      if(handle&&interactive){g.setAttribute('data-handle',id);g.classList.add('handle');}
      g.append(svgEl('title',{},id+(r.text?' · '+r.text:'')));
      const paint=color(id),sw=scale/450;
      if(r.kind==='line')g.append(svgEl('line',{x1:x,y1:y,x2:F(r.x2).toNumber(),y2:F(r.y2).toNumber(),stroke:paint,'stroke-width':Math.max(sw,Math.min(w,h)/3||sw),'stroke-linecap':'round'}));
      else if(r.kind==='rect')g.append(svgEl('rect',{x:x-w/2,y:y-h/2,width:w||scale/35,height:h||scale/35,rx:Math.min(w,h)/7,fill:paint,'fill-opacity':.13,stroke:paint,'stroke-width':sw}));
      else if(r.kind!=='text')g.append(svgEl('circle',{cx:x,cy:y,r:Math.max(scale/180,Math.min(w,h)/2||0),fill:paint,'fill-opacity':.8}));
      if(handle){g.append(svgEl('circle',{cx:x,cy:y,r:Math.max(scale/72,Math.min(w,h)/2||0),fill:'none',stroke:'#9cebd5','stroke-width':scale/400,'stroke-dasharray':interactive?'none':scale/200}));
        if(interactive)g.append(svgEl('circle',{cx:x,cy:y,r:Math.max(scale/42,Math.min(w,h)/2||0),fill:'#000000','fill-opacity':0,stroke:'none'}));}
      if(r.text)g.append(svgEl('text',{x,y:y+(r.kind==='point'?scale/32:0),fill:'#e7edf6','font-size':scale/(r.kind==='text'?48:58),'text-anchor':'middle','dominant-baseline':'central','pointer-events':'none'},r.text));
      layer.append(g);
    }
    return layer;
  }
  function idleTargets(c,handle){
    const l=c.system.layouts.find(k=>k.id===c.layoutId),ids=[...new Set(c.system.transitions.filter(t=>t.source===c.committed&&t.handle===handle).map(t=>t.target))].sort(lex);
    return ids.map(id=>({id,anchor:[F(l.renders[id][handle].x),F(l.renders[id][handle].y)],render:l.renders[id]}));
  }
  function drawFinite(svg,c,handle,overlays,ghosts){
    const layout=c.system.layouts.find(l=>l.id===c.layoutId),bounds=finiteBounds(layout),scale=setViewBox(svg,bounds,false),targets=c.gesture?.targets||idleTargets(c,handle);
    const frag=document.createDocumentFragment();
    if(overlays&&targets.length){const used=new Set();for(const cell of clipVoronoi(targets,bounds)){const key=cell.aliases.join('\u0000');if(used.has(key))continue;used.add(key);frag.append(svgEl('polygon',{points:cell.polygon.map(p=>numbers(p).join(',')).join(' '),fill:color(cell.id),'fill-opacity':.07,stroke:color(cell.id),'stroke-opacity':.4,'stroke-width':scale/550,'data-cell':cell.id}));}}
    frag.append(recordsLayer(layout.renders[c.state],c.system.handles,scale,true,c.state));
    if(ghosts){const groups=new Map();for(const t of targets){const k=pointKey(t.anchor);if(!groups.has(k))groups.set(k,[]);groups.get(k).push(t);}
      for(const ts of groups.values()){const [x,y]=numbers(ts[0].anchor),ambiguous=ts.length>1;const g=svgEl('g',{'pointer-events':'none','data-candidate-site':ts.map(t=>t.id).join('|')});g.append(svgEl('circle',{cx:x,cy:y,r:scale/48,fill:'none',stroke:ambiguous?'#ffbd7b':color(ts[0].id),'stroke-width':scale/350,'stroke-dasharray':`${scale/130} ${scale/180}`}));g.append(svgEl('text',{x:x+scale/43,y:y-scale/45,fill:ambiguous?'#ffbd7b':'#b9c7da','font-size':scale/70,'paint-order':'stroke',stroke:'#101827','stroke-width':scale/300},ts.map(t=>t.id).join(' / ')));frag.append(g);}}
    svg.replaceChildren(frag);svg.dataset.state=c.state;return targets;
  }
  function drawContinuous(svg,c,overlay){
    const geom=c.geometry(),bounds=continuousBounds(geom),scale=setViewBox(svg,bounds,true),[xmin,ymin,xmax,ymax]=bounds.map(x=>F(x).toNumber()),g=svgEl('g',{transform:'scale(1,-1)'}),sw=scale/300;
    const line=(x1,y1,x2,y2,attrs={})=>svgEl('line',{x1,y1,x2,y2,stroke:'#344157','stroke-width':sw/2,...attrs});
    g.append(line(xmin,0,xmax,0),line(0,ymin,0,ymax));
    const shape={stroke:'#7fbcff','stroke-width':sw*1.6,fill:'none','stroke-linejoin':'round'};
    if(geom.type==='segment'){const [a,b]=[geom.a,geom.b].map(numbers);g.append(line(...a,...b,shape));}
    else if(geom.type==='polygon')g.append(svgEl('polygon',{points:geom.vertices.map(p=>numbers(p).join(',')).join(' '),...shape,fill:'#2c5578','fill-opacity':.22}));
    else if(geom.type==='circle'){const [x,y]=numbers(geom.center);g.append(svgEl('circle',{cx:x,cy:y,r:F(geom.radius).toNumber(),...shape}));g.append(line(x,y,...c.current.point,{stroke:'#7fbcff','stroke-opacity':.35,'stroke-dasharray':`${sw*2} ${sw*3}`}));}
    else if(geom.type==='parabola'){const t=Math.sqrt(Math.max(0,ymax)),pts=[];for(let i=0;i<=150;i++){const x=-t+2*t*i/150;pts.push(`${i?'L':'M'}${x},${x*x}`);}g.append(svgEl('path',{d:pts.join(' '),...shape}));}
    else if(geom.type==='v'){g.append(line(0,0,xmax,0,shape),line(0,0,0,ymax,shape));}
    else {const gap=F(geom.gap).toNumber()/2;g.append(line(xmin,-gap,xmax,-gap,shape),line(xmin,gap,xmax,gap,shape));}
    if(overlay){const medial={stroke:'#ff8c9c','stroke-width':sw,'stroke-dasharray':`${sw*3} ${sw*3}`};
      if(geom.type==='circle'){const [x,y]=numbers(geom.center);g.append(svgEl('circle',{cx:x,cy:y,r:scale/80,fill:'#ff8c9c'}));}
      if(geom.type==='parabola'){g.append(line(0,.5,0,ymax,medial));g.append(svgEl('circle',{cx:0,cy:.5,r:scale/100,fill:'#101827',stroke:'#ff8c9c','stroke-width':sw}));}
      if(geom.type==='v'){g.append(line(0,0,Math.min(xmax,ymax),Math.min(xmax,ymax),medial));g.append(svgEl('circle',{cx:0,cy:0,r:scale/100,fill:'#101827',stroke:'#ff8c9c','stroke-width':sw}));}
      if(geom.type==='parallel_lines')g.append(line(xmin,0,xmax,0,medial));
    }
    const u=numbers(c.current.exact.pointer),p=c.current.point;
    g.append(line(...u,...p,{stroke:'#8a9cb5','stroke-dasharray':`${sw*3} ${sw*2}`}));
    g.append(svgEl('circle',{cx:u[0],cy:u[1],r:scale/150,fill:'#a5b1c3'}));
    if(Array.isArray(c.current.exact.nearest)&&c.current.exact.nearest.length>1)for(const n of c.current.exact.nearest){const q=n.point.map(evalValue);g.append(svgEl('circle',{cx:q[0],cy:q[1],r:scale/45,fill:'none',stroke:'#ffbd7b','stroke-width':sw}));}
    const handle=svgEl('g',{'data-handle':'continuous','data-record':'continuous',class:'handle'});handle.append(svgEl('circle',{cx:p[0],cy:p[1],r:scale/45,fill:'#9cebd5','fill-opacity':.18,stroke:'#9cebd5','stroke-width':sw*1.5}),svgEl('circle',{cx:p[0],cy:p[1],r:scale/28,fill:'#000000','fill-opacity':0}));g.append(handle);svg.replaceChildren(g);svg.dataset.state='continuous';
  }
  function mount(entries){
    if(typeof document==='undefined')throw new Error('mount requires a DOM');
    const byId=id=>document.getElementById(id),select=byId('system'),layoutSelect=byId('layout'),handleSelect=byId('handle'),secondarySelect=byId('secondary-layout'),stage=byId('stage');
    const data=entries.map(e=>e.system||e),meta=entries.map(e=>e.system?e:{system:e,certified_queries:[]});let controller=null,entryIndex=0,activeHandle=null,handlers=null;
    const opts=(s,rows)=>{s.replaceChildren(...rows.map(([v,t])=>{const o=document.createElement('option');o.value=v;o.textContent=t;return o;}));};
    opts(select,data.map((d,i)=>[String(i),`${d.world} · ${d.id}`]));
    function setText(id,text){byId(id).textContent=text;}
    function setRows(rows){const dl=byId('decision');dl.replaceChildren(...rows.flatMap(([k,v])=>[htmlEl('dt','',k),htmlEl('dd','',String(v))]));}
    function showViews(c){const area=byId('views');area.replaceChildren();for(const v of c.system.views||[]){const val=v.values[c.state],fibre=c.system.states.filter(s=>stable(v.values[s])===stable(val));const row=htmlEl('div','view-row');row.dataset.state=c.state;row.append(htmlEl('div','view-name',v.id),htmlEl('code','view-value',pretty(val)),htmlEl('div','view-fibre',`${fibre.length} lift${fibre.length===1?'':'s'}: ${fibre.join(', ')}`));area.append(row);}if(!area.children.length)area.append(htmlEl('p','muted','No additional semantic view table is declared.'));}
    function render(){
      const c=controller;if(!c)return;const continuous=c.system.kind==='continuous';
      byId('continuous-memory').hidden=!continuous||c.geometry().type!=='circle';
      byId('finite-handle').hidden=continuous;byId('secondary-card').hidden=continuous;byId('views-card').hidden=continuous;byId('thumbnails-card').hidden=continuous;byId('lift-card').hidden=continuous||!(c.system.lift_queries||[]).length;
      byId('query-card').hidden=!continuous;byId('ghost-label').hidden=continuous;
      byId('rewind').disabled=c.history.length===0&&!c.gesture;
      setText('stage-title',continuous?c.geometry().type.replaceAll('_',' '):c.layoutId);
      setText('stage-kicker',continuous?'CONTINUOUS PROJECTION':'SPECULATIVE RENDERING');
      if(!continuous){
        const available=c.system.handles.filter(h=>c.system.transitions.some(t=>t.source===c.committed&&t.handle===h));
        if(!available.includes(activeHandle))activeHandle=available[0]||c.system.handles[0];
        if(c.gesture)activeHandle=c.gesture.handle;
        opts(handleSelect,available.map(h=>[h,h]));handleSelect.value=activeHandle;
        const targets=drawFinite(stage,c,activeHandle,byId('overlay').checked,byId('ghosts').checked),current=c.system.labels?.[c.state]||c.state;
        setText('state-pill',`${c.gesture?'preview':'state'} · ${current}`);
        setText('gesture',c.gesture?`Frozen: source ${c.gesture.source} · handle ${c.gesture.handle} · ${targets.length} legal target states`:'Drag a ringed record. Legal targets and handle identity freeze at pointerdown.');
        const aliases=[];for(let i=0;i<targets.length;i++)for(let j=i+1;j<targets.length;j++)if(pointKey(targets[i].anchor)===pointKey(targets[j].anchor))aliases.push(`${targets[i].id} = ${targets[j].id}`);
        const d=c.lastDecision;
        setRows([['Committed',c.committed],['Preview',c.state],['Frozen source',c.gesture?.source||'—'],['Handle',c.gesture?.handle||activeHandle],['Legal targets',targets.map(t=>t.id).join(', ')||'none'],['Nearest states',d?d.nearest.join(', '):'grab a handle'],['Exact distance²',d?.distance2||'—'],['History',c.history.length+' commits']]);
        const warn=byId('warning');warn.hidden=!aliases.length&&!(d?.nearest.length>1);warn.textContent=d?.nearest.length>1?`Pointer tie: ${d.nearest.join(', ')}. The lexical state-ID rule selects ${d.winner}.`:aliases.length?`Coincident sites: ${aliases.join('; ')}. These distinct legal targets cannot all be selected by this fixed tie rule.`:'';
        const secondary=c.system.layouts.find(l=>l.id===secondarySelect.value)||c.system.layouts[0],ss=byId('secondary');const scale=setViewBox(ss,finiteBounds(secondary),false);ss.replaceChildren(recordsLayer(secondary.renders[c.state],c.system.handles,scale,false,c.state));ss.dataset.state=c.state;
        setText('secondary-state','Synchronized state · '+c.state);showViews(c);
        const thumbArea=byId('thumbnails');thumbArea.replaceChildren();for(const l of c.system.layouts){const card=htmlEl('button','thumbnail');card.type='button';card.title='Use '+l.id+' as the draggable rendering';const title=htmlEl('span','thumbnail-title',l.id),sv=svgEl('svg',{'aria-label':l.id+' synchronized preview','data-layout':l.id,'data-state':c.state});const sz=setViewBox(sv,finiteBounds(l),false);sv.append(recordsLayer(l.renders[c.state],c.system.handles,sz,false,c.state));card.append(title,sv);card.addEventListener('click',()=>{layoutSelect.value=l.id;c.setLayout(l.id);});thumbArea.append(card);}
        setText('model',c.system.models?.[c.state]!==undefined?JSON.stringify(c.system.models[c.state],null,2):JSON.stringify({state:c.state},null,2));
        setText('footer-note','Finite inversion and clipped halfplanes use exact rational arithmetic. Browser pixels approximate those coordinates.');
      }else{
        drawContinuous(stage,c,byId('overlay').checked);const g=c.geometry(),e=c.current.exact;
        const reach=g.type==='segment'||g.type==='polygon'?'∞':g.type==='circle'?g.radius:g.type==='parabola'?'1/2':g.type==='v'?'0':F(g.gap).div(2).toString();
        setText('state-pill',`projection · ${e.multiplicity==='infinity'?'infinitely many':e.multiplicity} nearest`);
        setText('gesture','Drag the mint handle. Gray = pointer; pink = multivalued locus. Open endpoints are excluded.');
        const rows=[['Geometry',g.type],['Exact reach',reach],['Nearest points',String(e.multiplicity)],['Parameter fibre',e.parameter_fibre],['Pointer',e.pointer.join(', ')],['Drawn point',c.current.point.map(n=>n.toFixed(6)).join(', ')]];
        if(g.type==='circle'){rows.push(['Phase / 2π',(c.current.phase/(2*Math.PI)).toFixed(6)],['Exact turns',c.current.turns],['Sheet',`${c.current.sheet} of ${g.cover||1}`],['Lift mode',c.memory?'sampled phase continuation':'memoryless negative control'],['Lift status',c.current.liftStatus]);}
        setRows(rows);const warn=byId('warning'),invalidLift=g.type==='circle'&&['undersampled','singular'].includes(c.current.liftStatus);warn.hidden=e.multiplicity===1&&!invalidLift;
        warn.textContent=e.multiplicity!==1?'The nearest image point is not unique here. The displayed branch is a deterministic drawing choice.':c.current.ambiguousStep?'This sampled step is exactly antipodal. Its winding direction is undetermined; the displayed continuation is not certified.':invalidLift?'An earlier sample was singular or antipodal. Reset to start a new conditional phase lift.':'';
        setText('model',JSON.stringify(e,null,2));
        setText('footer-note',g.type==='circle'?'Branch crossings and turns use exact rational signs. Phase lift is conditional on a nonsingular pointer path with angular increments strictly below π between samples; endpoints cannot reveal extra loops. Angles are drawing values.':'Branch and multiplicity decisions use exact rational tests. Root coordinates are numerical drawing values; arbitrary pointer paths need not project monotonically.');
        const cert=(meta[entryIndex].certified_queries||[]).find(q=>q.candidate===c.layoutId&&q.pointer[0]===e.pointer[0]&&q.pointer[1]===e.pointer[1]);
        setText('query-proof',cert?JSON.stringify(cert.certificate,null,2):'Choose a listed rational query to inspect its embedded isolated-checker certificate.');
      }
      const history=byId('history');history.replaceChildren();if(c.system.kind==='finite')for(const h of c.history.slice(-12))history.append(htmlEl('span','history-chip',`${h.source} → ${h.target} [${h.handle}]`));else if(c.history.length)history.append(htmlEl('span','history-chip',`${c.history.length} saved projection${c.history.length===1?'':'s'}`));
      if(!history.children.length)history.append(htmlEl('span','muted','No committed gesture yet.'));
      stage.setAttribute('aria-label',continuous?`Draggable ${c.geometry().type} projection`:`${c.layoutId} rendering of state ${c.state}`);
    }
    function chooseSystem(){
      if(controller)pointerCancel(controller);entryIndex=Number(select.value)||0;const d=data[entryIndex],choices=d.kind==='finite'?d.layouts:d.candidates;
      opts(layoutSelect,choices.map(l=>[l.id,l.id]));opts(secondarySelect,d.kind==='finite'?d.layouts.map(l=>[l.id,l.id]):[]);if(d.kind==='finite'&&d.layouts.length>1)secondarySelect.value=d.layouts[1].id;
      controller=createController(d,choices[0].id,{onChange:render});activeHandle=d.handles?.[0]||null;
      handlers=createPointerHandlers(controller,{pointFromEvent:e=>worldPoint(stage,e,d.kind==='continuous'),handleFromEvent:e=>e.target?.closest?.('[data-handle]')?.getAttribute('data-handle')});
      const queryArea=byId('queries');queryArea.replaceChildren();if(d.kind==='continuous')for(const p of d.queries||[]){const u=Array.isArray(p)?p:p.point;if(!u)continue;const b=htmlEl('button','query-button',u.join(', '));b.type='button';b.onclick=()=>controller.query(u.map(String));queryArea.append(b);}
      const liftArea=byId('lift-queries');liftArea.replaceChildren();setText('lift-result','Select a query. A state change is applied only when its fibre has exactly one state.');if(d.kind==='finite')for(const q of d.lift_queries||[]){const b=htmlEl('button','query-button',q.view+' ← '+pretty(q.value));b.type='button';b.onclick=()=>{const r=controller.lift(q.view,q.value,true);setText('lift-result',`${r.states.length} lift${r.states.length===1?'':'s'}: ${r.states.join(', ')||'∅'}. ${r.applied?'Unique lift applied.':'State preserved.'}`);};liftArea.append(b);}
      render();
    }
    for(const type of ['pointerdown','pointermove','pointerup','pointercancel','lostpointercapture'])stage.addEventListener(type,e=>handlers?.[type](e));
    select.addEventListener('change',chooseSystem);layoutSelect.addEventListener('change',()=>controller.setLayout(layoutSelect.value));handleSelect.addEventListener('change',()=>{activeHandle=handleSelect.value;render();});secondarySelect.addEventListener('change',render);
    for(const id of ['overlay','ghosts'])byId(id).addEventListener('change',render);
    byId('memory').addEventListener('change',()=>controller.setMemory(byId('memory').checked));byId('rewind').addEventListener('click',()=>controller.rewind());byId('reset').addEventListener('click',()=>controller.reset());
    document.addEventListener('keydown',e=>{if(e.key==='Escape')pointerCancel(controller);});
    chooseSystem();const app={get controller(){return controller;},get entries(){return entries;},render,selectSystem(id){const i=data.findIndex(d=>d.id===id);if(i<0)throw new Error('Unknown system');select.value=String(i);chooseSystem();}};
    return app;
  }

  return {Fraction,createController,createPointerHandlers,pointerDown,pointerMove,pointerUp,pointerCancel,nearest,clipVoronoi,projectApprox,finiteBounds,continuousBounds,worldPoint,mount};
});
