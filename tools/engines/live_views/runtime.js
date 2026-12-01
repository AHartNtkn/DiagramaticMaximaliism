/* Q61 exact state engine and offline linked-view renderer. No external dependencies. */
(function (global) {
  'use strict';
  const clone = x => JSON.parse(JSON.stringify(x));
  const canonical = x => Array.isArray(x)?`[${x.map(canonical).join(',')}]`:x&&typeof x==='object'?`{${Object.keys(x).sort().map(k=>`${JSON.stringify(k)}:${canonical(x[k])}`).join(',')}}`:JSON.stringify(x);
  const fail = m => { throw new Error(m); };
  const gcd = (a,b) => { a=a<0n?-a:a; b=b<0n?-b:b; while(b){const t=a%b;a=b;b=t;}return a; };
  class Rat {
    constructor(n,d=1n){n=BigInt(n);d=BigInt(d);if(!d)fail('Zero denominator');if(d<0n){n=-n;d=-d;}const g=gcd(n,d);this.n=n/g;this.d=d/g;}
    add(b){b=rat(b);return new Rat(this.n*b.d+b.n*this.d,this.d*b.d);}
    sub(b){b=rat(b);return new Rat(this.n*b.d-b.n*this.d,this.d*b.d);}
    mul(b){b=rat(b);return new Rat(this.n*b.n,this.d*b.d);}
    div(b){b=rat(b);return new Rat(this.n*b.d,this.d*b.n);}
    neg(){return new Rat(-this.n,this.d);}
    cmp(b){b=rat(b);const c=this.n*b.d-b.n*this.d;return c<0n?-1:c>0n?1:0;}
    eq(b){return this.cmp(b)===0;}
    num(){
      if(this.n===0n)return 0;
      const a=(this.n<0n?-this.n:this.n).toString(),b=this.d.toString(),ak=Math.min(16,a.length),bk=Math.min(16,b.length);
      const mantissa=(Number(a.slice(0,ak))/10**(ak-1))/(Number(b.slice(0,bk))/10**(bk-1));
      return (this.n<0n?-1:1)*mantissa*10**(a.length-b.length);
    }
    toString(){return this.d===1n?String(this.n):`${this.n}/${this.d}`;}
  }
  function rat(x){
    if(x instanceof Rat)return x;
    if(typeof x==='bigint')return new Rat(x);
    if(typeof x==='number'&&Number.isSafeInteger(x))return new Rat(BigInt(x));
    if(typeof x!=='string')fail('Expected an exact rational string');
    const s=x.trim();let m=s.match(/^([+-]?\d+)(?:\/(\d+))?$/);
    if(m)return new Rat(BigInt(m[1]),m[2]?BigInt(m[2]):1n);
    fail('Expected an integer or fraction');
  }
  const rs=x=>rat(x).toString();
  const integer=(x,n,label)=>{if(!Number.isInteger(x)||x<0||x>=n)fail(`Invalid ${label}`);return x;};
  const pairCmp=(a,b)=>a[0]-b[0]||a[1]-b[1];
  const inRange=(x,lo,hi,label)=>{x=rat(x);if(x.cmp(lo)<0||x.cmp(hi)>0)fail(`${label} is outside its declared interval`);return x.toString();};
  function keys(value,expected,name){
    if(!value||typeof value!=='object'||Array.isArray(value)||Object.keys(value).sort().join('\u0000')!==[...expected].sort().join('\u0000'))fail(`${name} has unknown or missing fields`);
  }
  function rationalInput(value,name='Value',canonicalState=false){
    if(typeof value!=='string'||!/^[-+]?\d+(?:\/[1-9]\d*)?$/.test(value.replace(/^[ \t\r\n\v\f]+|[ \t\r\n\v\f]+$/g,'')))fail(`${name} must be an exact integer/fraction string`);
    const parsed=rat(value);if(canonicalState&&parsed.toString()!==value)fail(`${name} must be canonical`);return parsed;
  }
  function pairs(value,n,name){
    if(!Array.isArray(value))fail(`${name} must be an array of pairs`);const seen=new Set();
    for(const p of value){if(!Array.isArray(p)||p.length!==2)fail(`${name} must be an array of pairs`);integer(p[0],n,name);integer(p[1],n,name);if(p[0]>=p[1])fail(`${name} must preserve the fixed linear extension`);const key=p.join(',');if(seen.has(key))fail(`${name} repeats a pair`);seen.add(key);}
  }
  function validateSpec(spec){
    const common=['id','title','kind','layout_enabled'];
    if(!spec||typeof spec.id!=='string'||!spec.id||typeof spec.title!=='string'||!spec.title||typeof spec.layout_enabled!=='boolean')fail('Source requires nonempty id and title strings and a Boolean layout flag');
    if(spec.kind==='algebra'){
      keys(spec,[...common,'tables'],'Algebra source');if(!spec.id||!spec.title)fail('Finite source labels must be nonempty');
      if(!Array.isArray(spec.tables)||spec.tables.length<2)fail('At least two base operations are required');let n=null;
      for(const t of spec.tables){keys(t,['name','cells'],'Base operation');if(typeof t.name!=='string'||!t.name||!Array.isArray(t.cells))fail('Invalid base operation');if(n===null)n=t.cells.length;if(n<3||n>8||t.cells.length!==n)fail('Algebra size is 3 through 8');
        for(const row of t.cells){if(!Array.isArray(row)||row.length!==n)fail('Operation tables must be square');for(const v of row)integer(v,n,'table entry');}}
    }else if(spec.kind==='order'){
      keys(spec,[...common,'n','relations','editable_pairs'],'Order source');if(!spec.id||!spec.title)fail('Finite source labels must be nonempty');
      if(!Number.isInteger(spec.n)||spec.n<3||spec.n>8)fail('Order size is 3 through 8');pairs(spec.relations,spec.n,'Relations');pairs(spec.editable_pairs,spec.n,'Editable pairs');
    }else if(spec.kind==='probability')keys(spec,common,'Probability source');
    else if(spec.kind==='mechanical'){
      keys(spec,[...common,'a','b'],'Mechanical source');if(rationalInput(spec.a,'a').cmp(0)<=0||rationalInput(spec.b,'b').cmp(0)<=0)fail('a and b must be positive');
    }else if(spec.kind==='polynomial_path'){
      keys(spec,[...common,'domain','initial','points','predicates','task'],'Polynomial source');if(spec.layout_enabled)fail('Polynomial paths have no layout gesture');
      if(!Array.isArray(spec.domain)||spec.domain.length!==2)fail('Domain requires two rational endpoints');spec.domain.forEach(x=>rationalInput(x,'Domain endpoint'));rationalInput(spec.initial,'Initial parameter');inRange(spec.initial,spec.domain[0],spec.domain[1],'Initial parameter');
      if(!Array.isArray(spec.points)||spec.points.length<1||spec.points.length>16||!Array.isArray(spec.predicates)||spec.predicates.length<1||spec.predicates.length>12)fail('Polynomial resource bounds exceeded');
      const ids=new Set();for(const point of spec.points){keys(point,['id','x','y'],'Point');if(typeof point.id!=='string'||!point.id||ids.has(point.id))fail('Point IDs must be unique nonempty strings');ids.add(point.id);
        for(const c of ['x','y']){if(!Array.isArray(point[c])||point[c].length<1||point[c].length>7)fail('Coordinate polynomials have degree at most six');point[c].forEach(x=>rationalInput(x,'Coefficient'));}}
      const predicates=new Set();for(const p of spec.predicates){if(!p||typeof p.id!=='string'||!p.id||predicates.has(p.id))fail('Predicate IDs must be unique nonempty strings');predicates.add(p.id);let selected;
        if(p.type==='collinear'||p.type==='orientation'){keys(p,['id','type','points',...(p.type==='orientation'?['relation']:[])],'Predicate');if(!Array.isArray(p.points)||p.points.length!==3)fail('Three point selectors required');selected=p.points;if(p.type==='orientation'&&!['positive','negative','zero'].includes(p.relation))fail('Unknown orientation relation');}
        else if(p.type==='coincident'){keys(p,['id','type','points'],'Predicate');if(!Array.isArray(p.points)||p.points.length!==2)fail('Two point selectors required');selected=p.points;}
        else if(p.type==='parallel'){keys(p,['id','type','segments'],'Predicate');if(!Array.isArray(p.segments)||p.segments.length!==2||p.segments.some(x=>!Array.isArray(x)||x.length!==2))fail('Two segment selectors required');selected=p.segments.flat();}
        else if(p.type==='reflection'){keys(p,['id','type','pairs','axis'],'Predicate');if(p.axis!=='vertical'||!Array.isArray(p.pairs)||p.pairs.some(x=>!Array.isArray(x)||x.length!==2))fail('Specified vertical reflection pairs required');selected=p.pairs.flat();const used=p.pairs.flatMap(([a,b])=>a===b?[a]:[a,b]);if(canonical([...used].sort())!==canonical([...ids].sort()))fail('Reflection pairs must be an involution on all points');}
        else fail('Unsupported polynomial predicate');if(selected.some(x=>!ids.has(x)))fail('Unknown point selector');
      }
      keys(spec.task,['predicate'],'Task');if(!predicates.has(spec.task.predicate))fail('Task must name a declared predicate');
    }else fail('Unsupported mathematical language');
  }
  function validateState(spec,state){
    const layout=()=>{rationalInput(state.layout,'Layout',true);inRange(state.layout,-1,1,'Layout');};
    if(spec.kind==='algebra'){
      keys(state,['base','edit','order','layout'],'Algebra state');const n=spec.tables[0].cells.length;integer(state.base,spec.tables.length,'base');
      if(!Array.isArray(state.order)||state.order.length!==n||state.order.some(x=>!Number.isInteger(x))||canonical([...state.order].sort((a,b)=>a-b))!==canonical(Array.from({length:n},(_,i)=>i)))fail('Display order must be a permutation');
      if(state.edit!==null){if(!Array.isArray(state.edit)||state.edit.length!==3)fail('Invalid diagnostic edit');state.edit.forEach(x=>integer(x,n,'edit'));const [r,c,v]=state.edit;if(spec.tables[state.base].cells[r][c]===v)fail('An unchanged edit must be normalized to null');}layout();
    }else if(spec.kind==='order'){
      keys(state,['active','edges','layout'],'Order state');if(!Array.isArray(state.active)||!state.active.length)fail('Active order must be nonempty');state.active.forEach(x=>integer(x,spec.n,'active point'));
      if(state.active.some((x,i)=>i&&x<=state.active[i-1]))fail('Active points must be sorted and distinct');pairs(state.edges,spec.n,'Generators');
      if(canonical(state.edges)!==canonical([...state.edges].sort(pairCmp))||state.edges.some(([a,b])=>!state.active.includes(a)||!state.active.includes(b)))fail('Generators must be sorted with active endpoints');layout();
    }else if(spec.kind==='probability'){
      keys(state,['arm','u','layout'],'Probability state');if(!['fiber','copy'].includes(state.arm))fail('Unknown probability arm');rationalInput(state.u,'Probability parameter',true);inRange(state.u,state.arm==='fiber'?-1:0,1,'Probability parameter');layout();
    }else if(spec.kind==='mechanical'){
      keys(state,['energy','gamma','q','sheet','layout'],'Mechanical state');for(const k of ['energy','gamma','q'])rationalInput(state[k],k,true);if(rat(state.gamma).cmp(0)<0)fail('Damping is nonnegative');if(state.sheet!==1&&state.sheet!==-1)fail('Sheet is +1 or -1');layout();
    }else{keys(state,['t'],'Polynomial state');rationalInput(state.t,'Parameter',true);inRange(state.t,spec.domain[0],spec.domain[1],'Parameter');}
  }
  function validateAction(spec,action){
    if(!action||typeof action.type!=='string')fail('Missing gesture type');let fields;
    if(action.type==='reset')fields=[];
    else if(action.type==='layout')fields=['value'];
    else{
      const schemas={algebra:{choose:['index'],edit:['row','col','value'],swap:['a','b']},order:{toggle:['a','b'],collapse:['point']},probability:{fiber:['value'],copy:['value']},mechanical:{energy:['value'],damping:['value'],phase:['q','sheet']},polynomial_path:{parameter:['value']}};
      fields=schemas[spec.kind][action.type];if(!fields)fail('Unsupported gesture');
    }
    keys(action,['type',...fields],'Gesture');
    if(action.type==='layout'||['fiber','copy','energy','damping','parameter'].includes(action.type))rationalInput(action.value);
    if(action.type==='phase')rationalInput(action.q,'q');
  }
  function initial(spec){
    validateSpec(spec);
    switch(spec.kind){
      case 'algebra':return {base:0,edit:null,order:spec.tables[0].cells.map((_,i)=>i),layout:'0'};
      case 'order':return {active:Array.from({length:spec.n},(_,i)=>i),edges:clone(spec.relations).sort(pairCmp),layout:'0'};
      case 'probability':return {arm:'fiber',u:'1',layout:'0'};
      case 'mechanical':{const a=rat(spec.a),b=rat(spec.b);if(a.cmp(0)<=0||b.cmp(0)<=0)fail('a and b must be positive');return {energy:b.div(4).sub(a.div(2)).add(a.mul(a).div(b.mul(8))).toString(),gamma:'0',q:'1',sheet:1,layout:'0'};}
      case 'polynomial_path':return {t:inRange(spec.initial,spec.domain[0],spec.domain[1],'Initial parameter')};
      default:fail('Unsupported mathematical language');
    }
  }
  function step(spec,state,action){
    validateSpec(spec);validateState(spec,state);validateAction(spec,action);
    const s=clone(state),t=action.type;
    if(t==='reset')return initial(spec);
    if(t==='layout'){
      if(!spec.layout_enabled||spec.kind==='polynomial_path')fail('The layout gesture is absent from this catalogue');
      s.layout=inRange(action.value,-1,1,'Layout');return s;
    }
    switch(spec.kind){
      case 'algebra':{
        const n=spec.tables[0].cells.length;
        if(t==='choose'){s.base=integer(action.index,spec.tables.length,'table index');s.edit=null;}
        else if(t==='edit'){
          const r=integer(action.row,n,'row'),c=integer(action.col,n,'column'),v=integer(action.value,n,'entry');
          s.edit=spec.tables[s.base].cells[r][c]===v?null:[r,c,v];
        }else if(t==='swap'){
          const a=integer(action.a,n,'display row'),b=integer(action.b,n,'display row');
          [s.order[a],s.order[b]]=[s.order[b],s.order[a]];
        }else fail('Unsupported algebra gesture');
        return s;
      }
      case 'order':{
        if(t==='toggle'){
          const a=action.a,b=action.b;
          if(!spec.editable_pairs.some(e=>e[0]===a&&e[1]===b)||!s.active.includes(a)||!s.active.includes(b))fail('Relation is not an active editable generator');
          const i=s.edges.findIndex(e=>e[0]===a&&e[1]===b);
          if(i<0)s.edges.push([a,b]);else s.edges.splice(i,1);
          s.edges.sort(pairCmp);
        }else if(t==='collapse'){
          const o=orderObserve(spec,s),b=o.beats.find(b=>b.point===action.point);
          if(!b)fail('Collapse refused: the selected point is not a beat point');
          s.active=s.active.filter(x=>x!==action.point);
          if(!s.active.length)fail('Empty active order is not admitted');
          const rel=o.closure.filter(([a,b])=>a!==action.point&&b!==action.point);
          s.edges=orderCovers(s.active,new Set(rel.map(e=>e.join(','))));
        }else fail('Unsupported order gesture');
        return s;
      }
      case 'probability':
        if(t!=='fiber'&&t!=='copy')fail('Unsupported probability gesture');
        s.arm=t;s.u=inRange(action.value,t==='fiber'?-1:0,1,'Probability parameter');return s;
      case 'mechanical':{
        if(t==='energy')s.energy=rs(action.value);
        else if(t==='damping'){s.gamma=rs(action.value);if(rat(s.gamma).cmp(0)<0)fail('Damping must be nonnegative');}
        else if(t==='phase'){
          const q=rat(action.q),oldq=rat(s.q),E=rat(s.energy),ps=E.sub(potential(spec,q)).mul(2),oldps=E.sub(potential(spec,oldq)).mul(2);
          if(action.sheet!==1&&action.sheet!==-1)fail('The phase sheet is +1 or -1');
          if(oldps.cmp(0)<0)fail('Phase lift refused: the current marker is outside this energy level');
          if(ps.cmp(0)<0)fail('Phase lift refused: the proposed q lies in a forbidden interval');
          if(E.cmp(0)<0&&oldq.cmp(0)*q.cmp(0)<0)fail('Phase lift refused: the path crosses the forbidden gap between wells');
          if(action.sheet!==s.sheet&&!oldps.eq(0))fail('Phase lift refused: a sheet change must begin at a turning point');
          s.q=q.toString();s.sheet=action.sheet;
        }else fail('Unsupported mechanical gesture');
        return s;
      }
      case 'polynomial_path':
        if(t!=='parameter')fail('Unsupported polynomial gesture');
        s.t=inRange(action.value,spec.domain[0],spec.domain[1],'Parameter');return s;
      default:fail('Unsupported mathematical language');
    }
  }
  function algebraObserve(spec,s){
    const table=clone(spec.tables[s.base].cells),n=table.length;
    if(s.edit){const [r,c,v]=s.edit;table[r][c]=v;}
    let identity=null,left_collision=null,right_collision=null,assoc_witness=null;
    for(let a=0;a<n;a++)if(table[a].every((v,b)=>v===b)&&table.every((row,b)=>row[a]===b)){identity=a;break;}
    for(let a=0;a<n;a++)for(let b=0;b<n;b++)for(let c=b+1;c<n;c++){
      if(left_collision===null&&table[a][b]===table[a][c])left_collision=[a,b,c,table[a][b]];
      if(right_collision===null&&table[b][a]===table[c][a])right_collision=[a,b,c,table[b][a]];
    }
    for(let a=0;a<n;a++)for(let b=0;b<n;b++)for(let c=0;c<n;c++){
      const left=table[table[a][b]][c],right=table[a][table[b][c]];
      if(assoc_witness===null&&left!==right)assoc_witness=[a,b,c,left,right];
    }
    return {table,identity,left_cancel:left_collision===null,right_cancel:right_collision===null,associative:assoc_witness===null,
      assoc_witness,left_collision,right_collision,translations:clone(table),order:clone(s.order),layout:s.layout};
  }
  function orderRelation(active,edges){
    const rel=new Set(active.map(x=>`${x},${x}`));edges.forEach(e=>rel.add(e.join(',')));
    for(const k of active)for(const i of active)if(rel.has(`${i},${k}`))for(const j of active)if(rel.has(`${k},${j}`))rel.add(`${i},${j}`);
    return rel;
  }
  function orderCovers(active,rel){
    const out=[];for(const a of active)for(const b of active)if(a!==b&&rel.has(`${a},${b}`)&&!active.some(c=>c!==a&&c!==b&&rel.has(`${a},${c}`)&&rel.has(`${c},${b}`)))out.push([a,b]);
    return out.sort(pairCmp);
  }
  function rank(matrix){
    if(!matrix.length)return 0;
    const a=matrix.map(row=>row.map(rat));let r=0;
    for(let c=0;c<a[0].length&&r<a.length;c++){
      let p=r;while(p<a.length&&a[p][c].eq(0))p++;if(p===a.length)continue;
      [a[p],a[r]]=[a[r],a[p]];const pivot=a[r][c];for(let j=c;j<a[0].length;j++)a[r][j]=a[r][j].div(pivot);
      for(let i=r+1;i<a.length;i++)if(!a[i][c].eq(0)){const m=a[i][c];for(let j=c;j<a[0].length;j++)a[i][j]=a[i][j].sub(m.mul(a[r][j]));}
      r++;
    }return r;
  }
  function betti(active,rel){
    const chains=[];
    function extend(prefix){
      if(prefix.length){const d=prefix.length-1;(chains[d]||(chains[d]=[])).push(prefix);}
      for(const x of active)if(!prefix.length||(x!==prefix[prefix.length-1]&&rel.has(`${prefix[prefix.length-1]},${x}`)))extend([...prefix,x]);
    }
    extend([]);if(!chains.length)return [0];
    const ranks=[0];
    for(let k=1;k<chains.length;k++){
      const prev=new Map(chains[k-1].map((c,i)=>[c.join(','),i]));
      const mat=chains[k-1].map(()=>chains[k].map(()=>0));
      chains[k].forEach((c,j)=>c.forEach((_,i)=>{mat[prev.get(c.filter((_,h)=>h!==i).join(','))][j]=i%2?-1:1;}));
      ranks[k]=rank(mat);
    }
    const b=chains.map((c,i)=>c.length-ranks[i]-(ranks[i+1]||0));
    while(b.length>1&&b[b.length-1]===0)b.pop();return b;
  }
  function orderObserve(spec,s){
    const active=clone(s.active).sort((a,b)=>a-b),rel=orderRelation(active,s.edges),closure=[];
    for(const a of active)for(const b of active)if(rel.has(`${a},${b}`))closure.push([a,b]);
    const opens=[];
    // Mask uses original labels, not their current display or active indices.
    for(let mask=0;mask<2**spec.n;mask++){
      const subset=Array.from({length:spec.n},(_,i)=>i).filter(i=>Math.floor(mask/2**i)%2===1);
      if(subset.some(x=>!active.includes(x)))continue;
      if(subset.every(x=>active.every(y=>!rel.has(`${y},${x}`)||subset.includes(y))))opens.push(subset);
    }
    const beats=[];
    for(const point of active){
      const up=active.filter(y=>y!==point&&rel.has(`${point},${y}`));
      const down=active.filter(y=>y!==point&&rel.has(`${y},${point}`));
      const upper=up.find(y=>up.every(z=>rel.has(`${y},${z}`)));
      const lower=down.find(y=>down.every(z=>rel.has(`${z},${y}`)));
      if(upper!==undefined)beats.push({point,kind:'up',target:upper});
      if(lower!==undefined)beats.push({point,kind:'down',target:lower});
    }
    return {active,closure,covers:orderCovers(active,rel),opens,beats,betti:betti(active,rel),layout:s.layout};
  }
  function probabilityObserve(spec,s){
    const u=rat(s.u),p=[];
    for(let i=0;i<8;i++){
      const parity=((i>>2)&1)+((i>>1)&1)+(i&1);
      p.push(s.arm==='fiber'?rat(1).add(u.mul(parity%2?-1:1)).div(8):rat(1).add(u.mul(i===0||i===7?3:-1)).div(8));
    }
    const singleton=[0,1,2].map(()=>[rat(0),rat(0)]),pairs=[[0,1],[0,2],[1,2]].map(()=>Array.from({length:4},()=>rat(0)));
    for(let i=0;i<8;i++){
      const bits=[(i>>2)&1,(i>>1)&1,i&1];
      bits.forEach((bit,j)=>{singleton[j][bit]=singleton[j][bit].add(p[i]);});
      [[0,1],[0,2],[1,2]].forEach(([a,b],j)=>{const k=bits[a]*2+bits[b];pairs[j][k]=pairs[j][k].add(p[i]);});
    }
    let markov=true;
    for(let x=0;x<2;x++)for(let y=0;y<2;y++)for(let z=0;z<2;z++)if(!p[x*4+y*2+z].mul(singleton[2][z]).eq(pairs[1][x*2+z].mul(pairs[2][y*2+z])))markov=false;
    return {probabilities:p.map(String),pairs:pairs.map(row=>row.map(String)),singletons:singleton.map(row=>row.map(String)),
      joint_equal_reference:s.arm==='fiber'&&u.eq(1),interaction_sign:u.eq(0)?0:s.arm==='fiber'?-1:1,markov,arm:s.arm,u:s.u,layout:s.layout};
  }
  function potential(spec,q){const x=rat(q),x2=x.mul(x);return rat(spec.b).mul(x2).mul(x2).div(4).sub(rat(spec.a).mul(x2).div(2));}
  function mechanicalObserve(spec,s){
    const E=rat(s.energy),g=rat(s.gamma),a=rat(spec.a),b=rat(spec.b),min=a.mul(a).div(b.mul(-4)),ps=E.sub(potential(spec,s.q)).mul(2),valid=ps.cmp(0)>=0;
    const level=E.cmp(min)<0?'empty':E.eq(min)?'two_points':E.cmp(0)<0?'two_loops':E.eq(0)?'figure_eight':'one_loop';
    const disc=g.mul(g).sub(a.mul(8));
    return {energy:s.energy,gamma:s.gamma,q:s.q,sheet:s.sheet,p_squared:ps.toString(),marker_valid:valid,level_type:level,
      well_type:g.eq(0)?'center':disc.cmp(0)<0?'focus':disc.eq(0)?'critical_node':'node',flow_conserves:g.eq(0),
      energy_derivative:valid?g.neg().mul(ps).toString():null,layout:s.layout};
  }
  function evalPoly(coeffs,t){let v=rat(0);for(let i=coeffs.length-1;i>=0;i--)v=v.mul(t).add(coeffs[i]);return v;}
  function polynomialObserve(spec,s){
    const t=rat(s.t),coords=new Map(),points=spec.points.map(p=>{const x=evalPoly(p.x,t),y=evalPoly(p.y,t);coords.set(p.id,{x,y});return {id:p.id,x:x.toString(),y:y.toString()};});
    const point=id=>{if(!coords.has(id))fail('Unknown point identifier');return coords.get(id);};
    const vec=ids=>{const a=point(ids[0]),b=point(ids[1]);return {x:b.x.sub(a.x),y:b.y.sub(a.y)};};
    const cross=(u,v)=>u.x.mul(v.y).sub(u.y.mul(v.x));
    const predicates=Object.create(null);
    for(const p of spec.predicates){
      switch(p.type){
        case 'collinear':{const [a,b,c]=p.points;predicates[p.id]=cross(vec([a,b]),vec([a,c])).eq(0);break;}
        case 'parallel':{const u=vec(p.segments[0]),v=vec(p.segments[1]);predicates[p.id]=(!u.x.eq(0)||!u.y.eq(0))&&(!v.x.eq(0)||!v.y.eq(0))&&cross(u,v).eq(0);break;}
        case 'orientation':{const [a,b,c]=p.points,crossing=cross(vec([a,b]),vec([a,c])).cmp(0);predicates[p.id]=crossing==={positive:1,negative:-1,zero:0}[p.relation];break;}
        case 'coincident':{const a=point(p.points[0]),b=point(p.points[1]);predicates[p.id]=a.x.eq(b.x)&&a.y.eq(b.y);break;}
        case 'reflection':if(p.axis!=='vertical')fail('Only vertical reflection is admitted');predicates[p.id]=p.pairs.every(([x,y])=>{const a=point(x),b=point(y);return a.x.add(b.x).eq(0)&&a.y.eq(b.y);});break;
        default:fail('Unsupported polynomial predicate');
      }
    }
    if(!(spec.task.predicate in predicates))fail('The declared task predicate does not exist');
    return {t:s.t,points,predicates:clone(predicates),task:predicates[spec.task.predicate]};
  }
  function observe(spec,state){
    validateSpec(spec);validateState(spec,state);
    switch(spec.kind){case 'algebra':return algebraObserve(spec,state);case 'order':return orderObserve(spec,state);
      case 'probability':return probabilityObserve(spec,state);case 'mechanical':return mechanicalObserve(spec,state);
      case 'polynomial_path':return polynomialObserve(spec,state);default:fail('Unsupported mathematical language');}
  }

  const esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const pretty=x=>JSON.stringify(x,null,2);
  const num=x=>rat(x).num();
  const f=x=>Number.isFinite(x)?Number(x.toFixed(3)):0;
  const badge=(text,ok=true)=>`<span class="badge ${ok?'good':'warn'}">${esc(text)}</span>`;
  const svg=(id,body,w=600,h=300)=>`<svg id="${id}" viewBox="0 0 ${w} ${h}" role="img">${body}</svg>`;
  const line=(x1,y1,x2,y2,cls='axis')=>`<line class="${cls}" x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}"/>`;
  const label=(x,y,text,cls='plot-label')=>`<text x="${f(x)}" y="${f(y)}" class="${cls}">${esc(text)}</text>`;
  const circle=(x,y,r,cls='',extra='')=>`<circle cx="${f(x)}" cy="${f(y)}" r="${r}" class="${cls}" ${extra}/>`;
  const pane=(title,subtitle,body,wide=false)=>`<section class="pane${wide?' wide':''}"><header><h2>${esc(title)}</h2><p>${esc(subtitle)}</p></header>${body}</section>`;
  function exactControl(id,title,value,min,max,action,extra=''){
    const range=min===null?'':`<input id="q61-${id}-range" type="range" min="${min}" max="${max}" step="1" value="${Math.round(num(value)*100)}" data-action="${action}" aria-label="${esc(title)} (hundredth steps)">`;
    return `<div class="control"><label for="q61-${id}-input">${esc(title)}</label><div class="control-row"><input id="q61-${id}-input" class="exact-input" value="${esc(value)}" inputmode="text" data-exact="${action}" aria-label="${esc(title)} exact rational">${range}</div>${extra?`<small>${extra}</small>`:''}</div>`;
  }
  function anchors(s){
    const v=num(s.layout||'0'),x=90+v*65;
    return `<div class="layout-box"><div><strong>Declared incidental cue</strong><p>Anchors A, B, C are collinear exactly when layout = 0. Drag C horizontally.</p></div>${svg('q61-layout-svg',line(90,20,90,126,'guide')+circle(90,25,5,'anchor')+label(105,29,'A')+circle(90,73,5,'anchor')+label(105,77,'B')+circle(x,121,8,'handle','id="q61-layout-handle" data-drag="layout" tabindex="0" aria-label="Drag layout anchor C"')+label(x+14,125,'C'),240,146)}</div>`;
  }
  function algebraPanes(spec,s,o){
    const n=o.table.length;
    const table=`<div class="table-scroll"><table class="operation"><thead><tr><th>·</th>${Array.from({length:n},(_,i)=>`<th>${i}</th>`).join('')}</tr></thead><tbody>${s.order.map((a,i)=>{const x=90+(i===2?num(s.layout)*65:0),handle=i===2&&spec.layout_enabled;return `<tr><th data-row="${i}" draggable="true">${svg(`q61-row-label-${i}`,circle(x,40,handle?24:14,handle?'handle':'anchor',handle?'id="q61-layout-handle" data-drag="layout" tabindex="0" aria-label="Drag third row label horizontally"':'')+label(x+35,54,a),240,80)}</th>${o.table[a].map((v,b)=>`<td><input id="q61-cell-${a}-${b}" type="number" min="0" max="${n-1}" value="${v}" data-cell="${a},${b}" aria-label="Product ${a} times ${b}"></td>`).join('')}</tr>`;}).join('')}</tbody></table></div>`;
    const rowHeight=70,h=Math.max(170,n*rowHeight+20),w=610,left=90,right=475,spacing=Math.min(55,330/Math.max(1,n-1));
    let matching='';
    o.translations.forEach((tr,a)=>{const y=35+a*rowHeight;matching+=label(14,y+4,`L${a}`);tr.forEach((b,i)=>{const x0=left+i*spacing,x1=left+b*spacing;matching+=line(x0,y,x1,y+32,'matching')+circle(x0,y,3,'dot')+circle(x1,y+32,3,'dot')+label(x0-4,y-8,i)+label(x1-4,y+49,b);});matching+=label(right,y+19,new Set(tr).size===n?'bijection':'collision',new Set(tr).size===n?'green-text':'red-text');});
    const diag=`<div class="badges">${badge(o.identity===null?'No identity':`Identity ${o.identity}`,o.identity!==null)}${badge('Left cancellation',o.left_cancel)}${badge('Right cancellation',o.right_cancel)}${badge('Associativity',o.associative)}</div><div class="diagnostics">${o.assoc_witness?`<p>Associativity witness [a,b,c,left,right]: <code>${esc(JSON.stringify(o.assoc_witness))}</code></p>`:'<p>All triples satisfy associativity.</p>'}${o.left_collision?`<p>Left collision [a,b,c,value]: <code>${JSON.stringify(o.left_collision)}</code></p>`:''}${o.right_collision?`<p>Right collision [a,b,c,value]: <code>${JSON.stringify(o.right_collision)}</code></p>`:''}</div>`;
    return pane('Operation table','Edit one entry relative to the selected base. Each diagnostic edit replaces the previous edit.',table+diag)+pane('Translation matchings','Each strand sends b to Lₐ(b) = a · b. Display row swaps preserve every product.',svg('q61-translation-svg',matching,w,h));
  }
  function orderPanes(spec,s,o){
    const rel=new Set(o.closure.map(e=>e.join(','))),ranks=new Map();
    for(const x of o.active)ranks.set(x,o.active.filter(y=>y!==x&&rel.has(`${y},${x}`)).length);
    const levels=[...new Set(ranks.values())].sort((a,b)=>a-b),pos=new Map();
    levels.forEach((v,li)=>{const members=o.active.filter(x=>ranks.get(x)===v);members.forEach((x,i)=>pos.set(x,{x:80+(i+1)*440/(members.length+1),y:260-li*210/Math.max(1,levels.length-1)}));});
    let picture=o.covers.map(([a,b])=>line(pos.get(a).x,pos.get(a).y,pos.get(b).x,pos.get(b).y,'order-edge')).join('');
    for(const x of o.active){const p=pos.get(x);picture+=circle(p.x,p.y,20,'order-node')+label(p.x-4,p.y+5,x);}
    const beatButtons=o.beats.length?o.beats.map(b=>`<button class="secondary" id="q61-collapse-${b.point}-${b.kind}" data-collapse="${b.point}">Collapse ${b.point}: ${b.kind} → ${b.target}</button>`).join(''):'<p class="subtle">No beat point: no collapse lift is available.</p>';
    const toggle=spec.editable_pairs.map(([a,b])=>`<button id="q61-toggle-${a}-${b}" class="secondary ${s.edges.some(e=>e[0]===a&&e[1]===b)?'selected':''}" data-toggle="${a},${b}" ${!s.active.includes(a)||!s.active.includes(b)?'disabled':''}>${a} &lt; ${b}</button>`).join('');
    const incidence=`<div class="table-scroll max-height"><table><thead><tr><th>Open downset</th>${o.active.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${o.opens.map(open=>`<tr><th>{${open.join(', ')}}</th>${o.active.map(x=>`<td class="incidence ${open.includes(x)?'on':''}">${open.includes(x)?'●':'·'}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
    return pane('Hasse diagram','Edges are covers of the reflexive transitive closure; switches edit the generating DAG.',svg('q61-order-svg',picture)+`<h3>Editable generators</h3><div class="button-row">${toggle}</div><h3>Beat-point lifts</h3><div class="button-row">${beatButtons}</div>`)+pane('Open-set incidence','Declared convention: downsets are open. Homology uses exact rational boundary-matrix ranks.',`<div class="badges">${badge(`Betti [${o.betti.join(', ')}]`)}${badge(`${o.opens.length} opens`)}${badge(`${o.active.length} active points`)}</div>${incidence}`);
  }
  const entropy=ps=>ps.reduce((h,x)=>{const p=typeof x==='number'?x:num(x);return p>0?h-p*Math.log2(p):h;},0);
  function information(o){const H=entropy(o.probabilities),h=o.singletons.map(entropy),hp=o.pairs.map(entropy);return {mi:Math.max(0,h[0]+h[1]-hp[0]),cmi:Math.max(0,hp[1]+hp[2]-h[2]-H),h};}
  function probabilityPanes(spec,s,o){
    let bars=line(35,140,570,140,'reflection-axis')+label(35,22,'XOR reference: rectangles above the axis')+label(35,294,'Live joint: rectangles below the axis');
    o.probabilities.forEach((p,i)=>{const x=45+i*65,h=num(p)*220,parity=((i>>2)&1)+((i>>1)&1)+(i&1),reference=parity%2?0:55;
      bars+=`<rect class="reference-bar" x="${x}" y="${140-reference}" width="38" height="${reference}"/><rect class="bar ${i%2?'alternate':''}" x="${x}" y="140" width="38" height="${f(h)}"/>`+label(x,70,i.toString(2).padStart(3,'0'))+label(x,Math.max(170,155+h),p);});
    const x=s.arm==='fiber'?300+num(s.u)*190:300,y=s.arm==='copy'?130-num(s.u)*90:130;
    let fiber=line(110,130,490,130,'fiber-line')+line(300,130,300,40,'copy-line')+label(82,157,'XNOR (−1)')+label(246,158,'Uniform (0)')+label(464,157,'XOR (+1)')+label(274,25,'Copy')+circle(x,y,8,'handle','id="q61-probability-handle" data-drag="probability" tabindex="0" aria-label="Drag along probability fiber or Copy arm"');
    const table=`<table class="marginals"><thead><tr><th>Pair</th><th>00</th><th>01</th><th>10</th><th>11</th></tr></thead><tbody>${o.pairs.map((p,i)=>`<tr><th>${['XY','XZ','YZ'][i]}</th>${p.map(x=>`<td>${esc(x)}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
    const info=information(o),ix=70+info.mi*420,iy=270-info.cmi*210;
    let plane=`<rect x="70" y="60" width="420" height="210" class="information-square"/>`+line(70,270,540,270)+line(70,270,70,35)+line(70,270,490,60,'guide')+label(275,307,'I(X;Y), bits (approximate)')+label(8,20,'I(X;Y | Z), bits (approximate)')+label(58,291,'0')+label(482,291,'1')+label(43,64,'1')+circle(70,270,4,'anchor')+circle(70,60,4,'anchor')+circle(ix,iy,8,'marker')+label(Math.min(ix+13,430),Math.max(iy-12,30),`(${info.mi.toFixed(5)}, ${info.cmi.toFixed(5)})`);
    return pane('Joint distribution on Δ₇','Exact masses label the live bars. The upper XOR bars and lower live bars are specified reflections exactly when the joint equals the reference.',svg('q61-joint-svg',bars,600,310)+svg('q61-probability-svg',fiber,600,180))+pane('Marginal projections','The three pairwise distributions remain exactly uniform on the fiber. The Copy arm changes them.',table+`<div class="badges">${badge('Equals initial joint',o.joint_equal_reference)}${badge('X ⫫ Y | Z',o.markov)}</div><p class="subtle">A gesture between arms travels through the uniform distribution. The event log records both segments.</p>`)+pane('Nonnegative information plane','Entropy coordinates use floating-point logarithms for display. Exact interaction sign is certified separately.',`<p id="q61-information-mode" class="subtle"><strong>Read-only projection.</strong> Fiber parameters u and −u have the same information coordinates. The canonical state retains the arm and signed u; this pane has no unique inverse drag. Use the parameter or joint-family handles.</p>`+svg('q61-information-svg',plane,600,325)+`<div class="badges">${badge(`Exact interaction sign: ${o.interaction_sign>0?'+':o.interaction_sign<0?'−':'0'}`)}</div><p class="subtle">The enclosing square is [0, 1]². Its two left corner anchors and the live marker are collinear exactly on the pairwise-independence axis. Along XOR → uniform → XNOR, interaction information touches zero and returns negative; positive values belong to the Copy arm.</p>`,true);
  }
  function mechanicalBounds(spec,s){const a=num(spec.a),b=num(spec.b),E=num(s.energy),scale=Math.max(2*Math.sqrt(a/b),Math.abs(num(s.q))*1.2,Math.pow(Math.abs(E)*8/b+1,0.25));return {limit:scale,energy:E,a,b};}
  function mechanicalPanes(spec,s,o){
    const b=mechanicalBounds(spec,s),left=55,right=570,W=right-left,limit=b.limit,X=q=>left+(q+limit)/(2*limit)*W;
    const v=q=>b.b*q*q*q*q/4-b.a*q*q/2,min=-b.a*b.a/(4*b.b),ymin=Math.min(min*1.6,b.energy-0.2),ymax=Math.max(-min,b.energy+0.4),Y=y=>220-(y-ymin)/(ymax-ymin)*190;
    let potentialPath='';for(let i=0;i<=300;i++){const q=-limit+2*limit*i/300,y=Y(v(q));potentialPath+=`${i?'L':'M'}${f(X(q))},${f(Math.max(-500,Math.min(800,y)))} `;}
    let pot=line(left,Y(0),right,Y(0))+`<path d="${potentialPath}" class="potential-curve"/>`+line(left,Y(b.energy),right,Y(b.energy),'energy-line')+label(left+8,Y(b.energy)-8,`E = ${s.energy}`)+label(555,245,'q')+label(8,24,'V(q)');
    const pmax=Math.max(1,Math.sqrt(Math.max(0,2*(b.energy-min)))*1.2),P=p=>150-p/pmax*115;
    let phase=line(left,150,right,150)+line(X(0),25,X(0),275)+label(555,172,'q')+label(X(0)+10,25,'p');
    for(const sign of [1,-1]){
      let d='',drawing=false;
      for(let i=0;i<=600;i++){const q=-limit+2*limit*i/600,p2=2*(b.energy-v(q));if(p2>=0){d+=`${drawing?'L':'M'}${f(X(q))},${f(P(sign*Math.sqrt(p2)))} `;drawing=true;}else drawing=false;}
      phase+=`<path d="${d}" class="phase-curve ${sign===s.sheet?'chosen-sheet':''}"/>`;
    }
    if(o.level_type==='two_points'){
      const well=Math.sqrt(b.a/b.b);
      phase+=circle(X(-well),P(0),6,'marker','id="q61-level-point-left"')+circle(X(well),P(0),6,'marker','id="q61-level-point-right"');
    }
    // The arrows illustrate the actual vector field, including damping; they are not integrated trajectories.
    for(let ix=1;ix<12;ix++)for(let iy=-2;iy<=2;iy++){
      const q=-limit+2*limit*ix/12,p=iy*pmax/3,dx=p,dy=b.a*q-b.b*q*q*q-num(s.gamma)*p,norm=Math.hypot(dx,dy);if(!norm)continue;
      const x=X(q),y=P(p),ex=x+dx/norm*10,ey=y-dy/norm*10;
      phase+=line(x,y,ex,ey,'vector')+circle(ex,ey,1.4,'vector-tip');
    }
    if(o.marker_valid){const x=X(num(s.q)),p=s.sheet*Math.sqrt(Math.max(0,num(o.p_squared))),y=P(p);phase+=line(x,15,x,285,'guide')+circle(x,y,8,'handle','id="q61-phase-handle" data-drag="phase" tabindex="0" aria-label="Drag phase marker on its fixed sheet"');pot+=line(x,15,x,235,'guide')+circle(x,Y(v(num(s.q))),5,'marker');}
    return pane('Potential and phase, vertically aligned','Both plots use the same q coordinate. The selected sheet is retained by phase drags.',`<div class="aligned-plots">${svg('q61-potential-svg',pot,600,255)}${svg('q61-phase-svg',phase,600,300)}</div><p class="subtle">Contours and arrows are approximate geometry. Feasibility, sheet changes, and gap refusals use exact rational inequalities.</p>`,true)+pane('Exact phase diagnostics','An energy gesture changes the family parameter; it does not transport the marked solution.',`<div class="badges">${badge(o.level_type.replaceAll('_',' '))}${badge(o.well_type.replaceAll('_',' '))}${badge('Flow conserves energy',o.flow_conserves)}${badge('Marker valid',o.marker_valid)}</div><dl><dt>p² = 2(E − V(q))</dt><dd>${esc(o.p_squared)}</dd><dt>dE/dt = −γp²</dt><dd>${o.energy_derivative===null?'Undefined for this invalid marker':esc(o.energy_derivative)}</dd><dt>Current sheet</dt><dd>${s.sheet===1?'+√p²':'−√p²'}</dd></dl><p class="subtle">For E &lt; 0, a drag cannot pass through the forbidden interval between wells. A sheet change must begin at p² = 0.</p>`)+pane('Exact level and linearization boundaries','The minimum level and the focus/node discriminant are derived from a and b.',`<dl><dt>Minimum energy</dt><dd>−a²/(4b) = ${rat(spec.a).mul(spec.a).div(rat(spec.b).mul(-4))}</dd><dt>Separatrix energy</dt><dd>0</dd><dt>Focus/node boundary</dt><dd>γ² = 8a = ${rat(spec.a).mul(8)}</dd></dl><p class="subtle">For γ &gt; 0 and p ≠ 0, dH/dt = −γp² &lt; 0. At a turning point p = 0, the instantaneous derivative is zero; this does not establish invariance of its level contour. The arrows depict the damped vector field.</p>`);
  }
  function polynomialPanes(spec,s,o){
    const xs=o.points.map(p=>num(p.x)),ys=o.points.map(p=>num(p.y)),loX=Math.min(...xs)-1,hiX=Math.max(...xs)+1,loY=Math.min(...ys)-1,hiY=Math.max(...ys)+1;
    const X=x=>50+(x-loX)/(hiX-loX)*500,Y=y=>260-(y-loY)/(hiY-loY)*230;
    let drawing=line(X(0),20,X(0),280,'guide')+line(30,Y(0),580,Y(0),'guide');
    const seen=new Set();for(const pred of spec.predicates){let segments=[];if(pred.points?.length===3)segments=[[pred.points[0],pred.points[1]],[pred.points[1],pred.points[2]]];else if(pred.segments)segments=pred.segments;else if(pred.pairs)segments=pred.pairs;
      for(const [a,b]of segments){const key=[a,b].sort().join('|');if(seen.has(key))continue;seen.add(key);const A=o.points.find(p=>p.id===a),B=o.points.find(p=>p.id===b);drawing+=line(X(num(A.x)),Y(num(A.y)),X(num(B.x)),Y(num(B.y)),'geometry-edge');}}
    for(const p of o.points)drawing+=circle(X(num(p.x)),Y(num(p.y)),6,'marker')+label(X(num(p.x))+10,Y(num(p.y))-10,p.id);
    const lo=num(spec.domain[0]),hi=num(spec.domain[1]),handle=60+(num(s.t)-lo)/(hi-lo||1)*480;
    const pathPic=line(60,42,540,42,'fiber-line')+label(45,75,spec.domain[0])+label(515,75,spec.domain[1])+circle(handle,42,8,'handle','id="q61-parameter-handle" data-drag="parameter" tabindex="0" aria-label="Drag exact polynomial parameter"');
    return pane('Polynomial point geometry','Coordinates are exact polynomial evaluations; screen positions are approximate.',svg('q61-polynomial-svg',drawing)+`<table><thead><tr><th>Point</th><th>x</th><th>y</th></tr></thead><tbody>${o.points.map(p=>`<tr><th>${esc(p.id)}</th><td>${esc(p.x)}</td><td>${esc(p.y)}</td></tr>`).join('')}</tbody></table>`)+pane('Parameter path and predicates','Drag changes t on the declared closed interval. Truth is evaluated using exact rational arithmetic.',svg('q61-parameter-svg',pathPic,600,95)+`<div class="predicate-list">${spec.predicates.map(p=>`<div><span><strong>${esc(p.id)}</strong> <small>${esc(p.type)}</small></span>${badge(o.predicates[p.id]?'true':'false',o.predicates[p.id])}</div>`).join('')}</div><p class="task-result">Task ${esc(spec.task.predicate)}: <strong>${o.task?'true':'false'}</strong></p>`);
  }
  function controls(spec,s,analysis){
    let out='<button id="q61-reset" class="secondary">Reset all</button>';
    if(spec.kind==='algebra'){
      const n=spec.tables[0].cells.length;
      out+=`<div class="control"><label for="q61-table-base">Base operation</label><select id="q61-table-base">${spec.tables.map((t,i)=>`<option value="${i}" ${s.base===i?'selected':''}>${esc(t.name)}</option>`).join('')}</select></div><div class="control"><label>Swap display row positions</label><div class="control-row"><select id="q61-swap-a">${Array.from({length:n},(_,i)=>`<option>${i}</option>`).join('')}</select><select id="q61-swap-b">${Array.from({length:n},(_,i)=>`<option ${i===Math.min(1,n-1)?'selected':''}>${i}</option>`).join('')}</select><button id="q61-swap" class="secondary">Swap</button></div><small>Dragging a row label also swaps display positions.</small></div>`;
    }
    if(spec.kind==='probability')out+=exactControl('fiber','Fiber u ∈ [−1, 1]',s.arm==='fiber'?s.u:'0',-100,100,'fiber')+exactControl('copy','Copy arm u ∈ [0, 1]',s.arm==='copy'?s.u:'0',0,100,'copy');
    if(spec.kind==='mechanical'){
      const min=num(rat(spec.a).mul(spec.a).div(rat(spec.b).mul(-4)));
      out+=exactControl('energy','Energy E',s.energy,Math.floor(Math.min(min*1.8,num(s.energy))*100),Math.ceil(Math.max(1,num(s.energy))*100),'energy')+exactControl('damping','Damping γ ≥ 0',s.gamma,0,Math.ceil(Math.max(5,num(s.gamma),Math.sqrt(8*num(spec.a))*1.5)*100),'damping');
      out+=`<div class="control"><label for="q61-q-input">Phase lift: exact q and sheet</label><div class="control-row"><input id="q61-q-input" class="exact-input" value="${esc(s.q)}"><select id="q61-sheet"><option value="1" ${s.sheet===1?'selected':''}>+√p²</option><option value="-1" ${s.sheet===-1?'selected':''}>−√p²</option></select><button id="q61-phase-apply" class="secondary">Lift</button></div></div>`;
    }
    if(spec.kind==='polynomial_path')out+=exactControl('parameter','Parameter t',s.t,Math.ceil(num(spec.domain[0])*100),Math.floor(num(spec.domain[1])*100),'parameter');
    if(spec.layout_enabled)out+=exactControl('layout','Layout ∈ [−1, 1]',s.layout,-100,100,'layout')+(spec.kind==='algebra'?'<p class="subtle">Drag the third table-row label horizontally. The first three row-label anchors are collinear exactly at layout = 0.</p>':anchors(s));
    const catalogue=analysis?.exposure?.catalogue||[];
    const witnesses=catalogue.map((cue,i)=>{const actions=Array.isArray(cue.witness)?cue.witness:cue.witness?.actions;return Array.isArray(actions)&&actions.length?`<button id="q61-witness-${i}" class="secondary" data-witness="${i}">Replay ${esc(cue.id)}</button>`:'';}).join('');
    if(witnesses)out+=`<div class="witness-controls"><h3>Exposure witnesses</h3><p class="subtle">Each replay starts from reset. Algebraic events may be passed between rational snapshots.</p><div class="button-row">${witnesses}</div></div>`;
    return out;
  }
  function mount(root,certificate){
    if(!root||!root.ownerDocument)fail('A DOM root element is required');
    if(!certificate||certificate.schema!=='q61/1')fail('Unsupported certificate schema');
    const spec=clone(certificate.source);let state=initial(spec),observation=observe(spec,state),drag=null,rowDrag=null,history=[],message='Ready. Every pane is derived from the same exact state.',accepted=true;
    if(canonical(state)!==canonical(certificate.initial_state))fail('Certificate initial state disagrees with the exact runtime');
    const get=id=>root.querySelector(`#${id}`);
    function draw(){
      observation=observe(spec,state);
      let panes;if(spec.kind==='algebra')panes=algebraPanes(spec,state,observation);else if(spec.kind==='order')panes=orderPanes(spec,state,observation);else if(spec.kind==='probability')panes=probabilityPanes(spec,state,observation);else if(spec.kind==='mechanical')panes=mechanicalPanes(spec,state,observation);else panes=polynomialPanes(spec,state,observation);
      root.innerHTML=`<div class="app-shell"><header class="app-header"><div class="eyebrow">Q61 · CERTIFIED INTERACTIVE FAMILY</div><h1>${esc(spec.title||spec.id)}</h1><p>Exact state. Linked projections. Explicit gesture lifts.</p><span class="kind-pill">${esc(spec.kind.replaceAll('_',' '))}</span></header><div class="workspace"><aside class="controls"><h2>Gestures</h2>${controls(spec,state,certificate.analysis)}</aside><main><div id="q61-status" class="status ${accepted?'accepted':'refused'}" role="status">${esc(message)}</div><div id="q61-panes" class="panes">${panes}</div><section class="audit"><details><summary>Exact state and pane observation</summary><div class="audit-columns"><div><h3>Canonical state</h3><pre id="q61-state-json">${esc(pretty(state))}</pre></div><div><h3>Derived observation</h3><pre id="q61-observation-json">${esc(pretty(observation))}</pre></div></div></details><details><summary>Gesture log (${history.length})</summary><ol id="q61-event-log">${history.slice(-60).map(x=>`<li class="${x.ok?'':'failed'}"><code>${esc(JSON.stringify(x.action))}</code> — ${esc(x.message)}</li>`).join('')}</ol></details><details><summary>Certificate analysis and declared scope</summary><pre>${esc(pretty(certificate.analysis))}</pre></details></section></main></div><footer>Rational arithmetic decides state and predicates. SVG coordinates and entropy labels are approximate. Certificate source: ${esc(spec.id)}.</footer></div>`;
    }
    function describeEvent(at,predicateIds,polynomial){
      const derived=certificate.analysis?.derived||{},cell=(derived.cells||[]).find(c=>c.kind==='point'&&canonical(c.location)===canonical(at));
      const truth=predicateIds.map(id=>{const i=spec.predicates.findIndex(p=>p.id===id);return `${id}=${cell&&Array.isArray(cell.truth)?cell.truth[i]:'certified boundary'}`;}).join(', ');
      const location=at.rational!==null?`t = ${at.rational}`:`the unique root in (${at.interval[0]}, ${at.interval[1]}) of the polynomial with ascending coefficients [${(polynomial||derived.polynomial||[]).join(', ')}]`;
      return `Visited certified event at ${location}; ${truth}. Endpoint snapshots remain rational.`;
    }
    function passedEvents(before,after){
      if(spec.kind!=='polynomial_path'||rat(before).eq(after))return [];
      const derived=certificate.analysis?.derived||{},jumps=certificate.analysis?.strata?.jumps||[];
      function variations(x){
        if(!Array.isArray(derived.sturm))fail('Certified root comparison requires its Sturm sequence');
        const signs=derived.sturm.map(p=>evalPoly(p,rat(x)).cmp(0)).filter(s=>s!==0);
        return signs.reduce((count,s,i)=>count+(i>0&&s!==signs[i-1]?1:0),0);
      }
      function rootPosition(at,x){
        x=rat(x);if(at.rational!==null)return x.cmp(at.rational);
        const lo=rat(at.interval[0]),hi=rat(at.interval[1]);
        if(x.cmp(lo)<=0)return -1;if(x.cmp(hi)>=0)return 1;
        if(evalPoly(derived.polynomial,x).eq(0))return 0;
        const count=variations(lo)-variations(x);
        if(count!==0&&count!==1)fail('Certified isolator does not identify a unique root');
        return count===0?-1:1;
      }
      return jumps.filter(jump=>{const a=rootPosition(jump.parameter,before),b=rootPosition(jump.parameter,after);return a===0||b===0||a!==b;})
        .map(jump=>describeEvent(jump.parameter,jump.predicates));
    }
    function dispatch(action){
      try{
        const before=state,next=step(spec,state,action);
        const switched=spec.kind==='probability'&&(action.type==='fiber'||action.type==='copy')&&before.arm!==next.arm;
        state=next;accepted=true;
        message=switched?`Accepted continuous lift: ${before.arm}(${before.u}) → uniform (0) → ${next.arm}(${next.u}).`:`Accepted ${action.type} gesture; all panes recomputed from one state.`;
        if(spec.kind==='mechanical'&&action.type==='damping'){
          const beforeSign=rat(before.gamma).mul(before.gamma).sub(rat(spec.a).mul(8)).cmp(0),afterSign=rat(next.gamma).mul(next.gamma).sub(rat(spec.a).mul(8)).cmp(0);
          if(beforeSign*afterSign<0)message+=' The continuous damping path crosses γ² = 8a (the focus/node boundary).';
        }
        if(spec.kind==='mechanical'&&!observe(spec,state).marker_valid)message+=' The marker is invalid for this energy; phase lifts are refused until the energy restores feasibility.';
        const events=action.type==='parameter'?passedEvents(before.t,next.t):[];
        if(events.length)message+=' '+events.join(' ');
        history.push({action:clone(action),ok:true,message,events,segments:switched?[{arm:before.arm,from:before.u,to:'0'},{arm:next.arm,from:'0',to:next.u}]:undefined});
        draw();return {ok:true,state:clone(state),observation:clone(observation),events};
      }catch(e){accepted=false;message=`Refused: ${e.message}`;history.push({action:clone(action),ok:false,message});draw();return {ok:false,error:e.message};}
    }
    function fromExact(target){
      if(target.dataset.exact)dispatch({type:target.dataset.exact,value:target.value});
      else if(target.dataset.cell){const [row,col]=target.dataset.cell.split(',').map(Number);dispatch({type:'edit',row,col,value:Number(target.value)});}
      else if(target.id==='q61-q-input')phaseApply();
    }
    function phaseApply(){dispatch({type:'phase',q:get('q61-q-input').value,sheet:Number(get('q61-sheet').value)});}
    function replayWitness(index){
      const cue=certificate.analysis?.exposure?.catalogue?.[index],actions=Array.isArray(cue?.witness)?cue.witness:cue?.witness?.actions;
      if(!Array.isArray(actions)||!actions.length)return;
      if(!dispatch({type:'reset'}).ok)return;
      const events=[];for(const action of actions){const result=dispatch(action);if(!result.ok)return;events.push(...result.events);}
      const at=cue.witness?.at;
      if(at&&at.root){const event=describeEvent(at.root,[cue.id],at.polynomial);if(!events.includes(event))events.push(event);}
      message=`Exposure witness replayed for ${cue.id}. `+(events.length?events.join(' '):message);draw();
    }
    root.addEventListener('click',e=>{
      const el=e.target.closest('button');if(!el||!root.contains(el))return;
      if(el.id==='q61-reset')dispatch({type:'reset'});
      else if(el.id==='q61-swap')dispatch({type:'swap',a:Number(get('q61-swap-a').value),b:Number(get('q61-swap-b').value)});
      else if(el.id==='q61-phase-apply')phaseApply();
      else if(el.dataset.toggle){const [a,b]=el.dataset.toggle.split(',').map(Number);dispatch({type:'toggle',a,b});}
      else if(el.dataset.collapse!==undefined)dispatch({type:'collapse',point:Number(el.dataset.collapse)});
      else if(el.dataset.witness!==undefined)replayWitness(Number(el.dataset.witness));
    });
    root.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();fromExact(e.target);}});
    root.addEventListener('change',e=>{if(e.target.id==='q61-table-base')dispatch({type:'choose',index:Number(e.target.value)});else if(e.target.matches('input[data-exact],input[data-cell]'))fromExact(e.target);});
    root.addEventListener('input',e=>{if(e.target.type==='range'&&e.target.dataset.action)dispatch({type:e.target.dataset.action,value:new Rat(BigInt(e.target.value),100n).toString()});});
    root.addEventListener('dragstart',e=>{const row=e.target.closest('[data-row]');if(row){rowDrag=Number(row.dataset.row);if(e.dataTransfer)e.dataTransfer.setData('text/plain',String(rowDrag));}});
    root.addEventListener('dragover',e=>{if(rowDrag!==null)e.preventDefault();});
    root.addEventListener('drop',e=>{const row=e.target.closest('[data-row]');if(row&&rowDrag!==null){e.preventDefault();const a=rowDrag;rowDrag=null;dispatch({type:'swap',a,b:Number(row.dataset.row)});}});
    root.addEventListener('dragend',()=>{rowDrag=null;});
    root.addEventListener('pointerdown',e=>{
      const range=e.target.closest('input[type="range"][data-action]');
      if(range){
        e.preventDefault();
        drag={type:'range',rect:range.getBoundingClientRect(),min:Number(range.getAttribute('min')),max:Number(range.getAttribute('max')),action:range.dataset.action,pointer:e.pointerId};
        if(root.setPointerCapture)root.setPointerCapture(e.pointerId);
        movePointer(e);return;
      }
      const handle=e.target.closest('[data-drag]');if(!handle)return;e.preventDefault();
      const drawing=handle.closest('svg'),rect=drawing.getBoundingClientRect(),view=drawing.viewBox.baseVal;
      drag={type:handle.dataset.drag,rect,view:{width:view.width,height:view.height},sheet:state.sheet,bounds:spec.kind==='mechanical'?mechanicalBounds(spec,state):null,pointer:e.pointerId};
      if(root.setPointerCapture)root.setPointerCapture(e.pointerId);
    });
    function movePointer(e){
      if(!drag||e.pointerId!==drag.pointer)return;e.preventDefault();
      if(drag.type==='range'){
        const fraction=Math.max(0,Math.min(1,(e.clientX-drag.rect.left)/drag.rect.width));
        const tick=Math.round(drag.min+(drag.max-drag.min)*fraction);
        dispatch({type:drag.action,value:new Rat(BigInt(tick),100n).toString()});return;
      }
      const x=(e.clientX-drag.rect.left)/drag.rect.width*drag.view.width,y=(e.clientY-drag.rect.top)/drag.rect.height*drag.view.height;
      const quant=(v,den=1000)=>new Rat(BigInt(Math.round(v*den)),BigInt(den)).toString();
      if(drag.type==='layout')dispatch({type:'layout',value:quant(Math.max(-1,Math.min(1,(x-90)/65)))});
      else if(drag.type==='phase')dispatch({type:'phase',q:quant((x-55)/515*2*drag.bounds.limit-drag.bounds.limit),sheet:drag.sheet});
      else if(drag.type==='probability'){
        const arm=y<117&&Math.abs(x-300)<50?'copy':'fiber';
        dispatch({type:arm,value:quant(arm==='copy'?Math.max(0,Math.min(1,(130-y)/90)):Math.max(-1,Math.min(1,(x-300)/190)))});
      }else if(drag.type==='parameter'){
        const proportion=new Rat(BigInt(Math.round(Math.max(0,Math.min(1,(x-60)/480))*1000)),1000n);
        dispatch({type:'parameter',value:rat(spec.domain[0]).add(rat(spec.domain[1]).sub(spec.domain[0]).mul(proportion)).toString()});
      }
    }
    root.ownerDocument.addEventListener('pointermove',movePointer);
    const endDrag=()=>{drag=null;};root.ownerDocument.addEventListener('pointerup',endDrag);root.ownerDocument.addEventListener('pointercancel',endDrag);
    draw();return {getState:()=>clone(state),dispatch,getObservation:()=>clone(observation)};
  }
  const api={initial,step,observe,mount};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  global.Q61=api;
})(typeof globalThis!=='undefined'?globalThis:this);
