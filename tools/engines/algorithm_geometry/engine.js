/* Exact interpreter for the Q76 finite expression and edit languages. */
"use strict";
(function (host) {
  const own = (obj, name) => Object.prototype.hasOwnProperty.call(obj, name);
  const record = value => value !== null && typeof value === "object" && !Array.isArray(value);
  const dict = entries => Object.fromEntries(entries);
  const name = key => typeof key === "string" && key.length > 0;
  function hasKeys(value, required, optional = []) {
    return record(value) && required.every(k=>own(value,k)) &&
      Object.keys(value).every(k=>required.includes(k) || optional.includes(k));
  }
  class Rejected extends Error {
    constructor(code, id) {
      super(code + " / " + id);
      this.witness = {code, id};
    }
  }
  function insist(ok, code = "expression", id = "evaluation") {
    if (!ok) throw new Rejected(code, id);
  }
  const schema = ok => insist(ok, "schema", "format");
  function int(x) { insist(typeof x === "bigint"); return x; }
  function bool(x) { insist(typeof x === "boolean"); return x; }
  function str(x) { insist(typeof x === "string"); return x; }
  function list(x) { insist(Array.isArray(x)); return x; }
  function rec(x) { insist(record(x)); return x; }

  function decode(x) {
    if (typeof x === "number") {
      schema(Number.isSafeInteger(x));
      return BigInt(x);
    }
    if (Array.isArray(x)) return x.map(decode);
    if (record(x)) {
      if (own(x, "$z")) {
        schema(Object.keys(x).length === 1 && typeof x.$z === "string" && /^(?:0|-?[1-9][0-9]*)$/.test(x.$z));
        return BigInt(x.$z);
      }
      return dict(Object.entries(x).map(([k,v]) => [k, decode(v)]));
    }
    schema(x === null || ["string","boolean","bigint"].includes(typeof x));
    return x;
  }
  // Preserve numeric lexemes and reject duplicate decoded keys before constructing records.
  function parse(raw) {
    const token = /[ \t\r\n]*("(?:[^"\\\u0000-\u001f]|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*"|true|false|null|-?(?:0|[1-9][0-9]*)|[\[\]{},:])/y;
    let start=0, look;
    function advance() {
      token.lastIndex=start;
      const match=token.exec(raw);
      if(match) {start=token.lastIndex; look=match[1];}
      else {schema(/^[ \t\r\n]*$/.test(raw.slice(start))); look=undefined;}
    }
    function take(t) {schema(look===t); advance();}
    function value() {
      const t=look; schema(typeof t==="string"); advance();
      if(t==="[") {
        const xs=[];
        if(look!=="]") {xs.push(value()); while(look===",") {advance(); xs.push(value());}}
        take("]"); return xs;
      }
      if(t==="{") {
        const kv=[], seen=new Set();
        if(look!=="}") {
          while(true) {
            schema(typeof look==="string" && look.startsWith('"'));
            const key=JSON.parse(look); schema(!seen.has(key)); seen.add(key); advance(); take(":");
            kv.push([key,value()]);
            if(look!==",") break;
            advance();
          }
        }
        take("}"); return dict(kv);
      }
      if(t.startsWith('"')) return JSON.parse(t);
      if(t==="true") return true;
      if(t==="false") return false;
      if(t==="null") return null;
      schema(/^-?[0-9]+$/.test(t)); const n=BigInt(t);
      schema(n>=-9007199254740991n && n<=9007199254740991n); return n;
    }
    advance(); const result=value(); schema(look===undefined); return decode(result);
  }
  function encode(x) {
    if (typeof x === "bigint") return {$z:x.toString()};
    if (Array.isArray(x)) return x.map(encode);
    if (record(x)) return dict(Object.entries(x).map(([k,v]) => [k, encode(v)]));
    schema(x === null || ["string","boolean"].includes(typeof x));
    return x;
  }
  function equal(x, y) {
    if (x === y) return true;
    if (Array.isArray(x)) return Array.isArray(y) && x.length === y.length && x.every((v,i) => equal(v,y[i]));
    if (record(x) && record(y)) {
      const keys = Object.keys(x);
      return keys.length === Object.keys(y).length && keys.every(k => own(y,k) && equal(x[k],y[k]));
    }
    return false;
  }
  function index(xs, j) {
    insist(int(j) >= 0n && j < BigInt(xs.length));
    return Number(j);
  }
  function get(xs, k) {
    if (Array.isArray(xs)) return xs[index(xs,k)];
    insist(record(xs) && typeof k === "string" && own(xs,k)); return xs[k];
  }
  function copy(x) {
    if (Array.isArray(x)) return x.map(copy);
    if (record(x)) return dict(Object.entries(x).map(([k,v]) => [k,copy(v)]));
    return x;
  }
  const arities = {
    var:1, get:2, let:2, sub:2, neg:1, abs:1, div:2, mod:2,
    eq:2, ne:2, lt:2, le:2, gt:2, ge:2, not:1, if:3, len:1,
    append:2, map:3, filter:3, all:3, any:3, fold:5, sum:1,
    min:1, max:1, sort:1, unique:1, in:2, setat:3, merge:2, str:1, join:2, lit:1
  };
  const variadic = new Set(["list","add","mul","and","or","concat"]);
  const binders = new Set(["map","filter","any","all"]);
  function syntax(e, vars, check) {
    if (record(e)) {Object.values(e).forEach(x => syntax(x,vars,check)); return;}
    if (!Array.isArray(e)) {
      check(e === null || ["bigint","string","boolean"].includes(typeof e)); return;
    }
    const [op,...args] = e;
    check(typeof op === "string" && (own(arities,op) ? args.length === arities[op] :
      op === "range" ? [1,2].includes(args.length) : variadic.has(op)));
    const inspect = x => syntax(x,vars,check);
    const introduce = (names,body) => {
      names.forEach(n => check(name(n)));
      syntax(body,vars ? new Set([...vars,...names]) : null,check);
    };
    if (op === "lit") return;
    if (op === "var") {check(name(args[0]) && (!vars || vars.has(args[0]))); return;}
    if (op === "let") {
      check(Array.isArray(args[0]));
      const bound = vars ? new Set(vars) : null;
      for (const pair of args[0]) {
        check(Array.isArray(pair) && pair.length === 2 && name(pair[0]));
        syntax(pair[1],bound,check); if (bound) bound.add(pair[0]);
      }
      syntax(args[1],bound,check); return;
    }
    if (binders.has(op)) {inspect(args[1]); introduce([args[0]],args[2]); return;}
    if (op === "fold") {check(args[0]!==args[1]); inspect(args[2]); inspect(args[3]); introduce(args.slice(0,2),args[4]); return;}
    args.forEach(inspect);
  }
  function floorDiv(x, y) {
    int(x); insist(int(y) !== 0n);
    const q=x/y, r=x%y;
    return r !== 0n && ((x < 0n) !== (y < 0n)) ? q-1n : q;
  }
  function runExpr(e, env) {
    const ev = x => runExpr(x,env);
    if (record(e)) return dict(Object.entries(e).map(([k,v]) => [k,ev(v)]));
    if (!Array.isArray(e)) return e;
    const [op,...args]=e;
    const at = i => ev(args[i]);
    const a = () => at(0), b = () => at(1);
    switch (op) {
      case "var": return get(env,args[0]);
      case "lit": return args[0];
      case "list": return args.map(ev);
      case "get": return get(a(),b());
      case "let": {
        let scope=env;
        for (const [name,x] of args[0]) scope={...scope,[name]:runExpr(x,scope)};
        return runExpr(args[1],scope);
      }
      case "add": return args.reduce((n,x)=>n+int(ev(x)),0n);
      case "mul": return args.reduce((n,x)=>n*int(ev(x)),1n);
      case "sub": return int(a())-int(b());
      case "neg": return -int(a());
      case "abs": {const x=int(a()); return x<0n ? -x : x;}
      case "div": return floorDiv(a(),b());
      case "mod": {const x=a(),y=b(); return x-y*floorDiv(x,y);}
      case "eq": return equal(a(),b());
      case "ne": return !equal(a(),b());
      case "lt": return int(a())<int(b());
      case "le": return int(a())<=int(b());
      case "gt": return int(a())>int(b());
      case "ge": return int(a())>=int(b());
      case "and": return args.every(x=>bool(ev(x)));
      case "or": return args.some(x=>bool(ev(x)));
      case "not": return !bool(a());
      case "if": return bool(a()) ? at(1) : at(2);
      case "len": {
        const x=a();
        if (Array.isArray(x)) return BigInt(x.length);
        if (typeof x === "string") return BigInt([...x].length);
        return BigInt(Object.keys(rec(x)).length);
      }
      case "range": {
        const lo=args.length===1 ? 0n : int(a()), hi=int(at(args.length-1)), result=[];
        for (let i=lo;i<hi;i++) result.push(i);
        return result;
      }
      case "concat": return args.flatMap(x=>list(ev(x)));
      case "append": return [...list(a()),b()];
      case "map": case "filter": case "all": case "any": {
        const xs=list(b()), f=x=>runExpr(args[2],{...env,[args[0]]:x});
        if (op==="map") return xs.map(f);
        const p=x=>bool(f(x));
        if (op==="filter") return xs.filter(p);
        return op==="all" ? xs.every(p) : xs.some(p);
      }
      case "fold": return list(at(2)).reduce((n,x)=>runExpr(args[4],{...env,[args[0]]:n,[args[1]]:x}),at(3));
      case "sum": return list(a()).reduce((n,x)=>n+int(x),0n);
      case "min": case "max": {
        const xs=list(a()); insist(xs.length>0); xs.forEach(int);
        return xs.reduce((best,x)=>(op==="min" ? x<best : x>best) ? x : best);
      }
      case "sort": return list(a()).map(int).sort((x,y)=>x<y ? -1 : x>y ? 1 : 0);
      case "unique": {
        const ys=[]; for (const x of list(a())) if (!ys.some(z=>equal(z,x))) ys.push(x);
        return ys;
      }
      case "in": {const x=a(); return list(b()).some(y=>equal(x,y));}
      case "setat": {const xs=list(a()).slice(); xs[index(xs,b())]=at(2); return xs;}
      case "merge": return {...rec(a()),...rec(b())};
      case "str": {const x=a(); insist(x === null || ["boolean","string","bigint"].includes(typeof x)); return String(x);}
      case "join": {const sep=str(a()); return list(b()).map(str).join(sep);}
      default: insist(false);
    }
  }
  function evaluate(e, env) {syntax(e,null,insist); return runExpr(e,env);}

  const required = ["format","id","title","pre","initial","derived","choices","guards","ops","invariants","potential","terminal","certificate","post","work","scene","illegal","examples"];
  const invariantKeys = new Map([
    ["predicate",["id","kind","expr"]], ["permutation",["id","kind","field","reference"]],
    ["lattice",["id","kind","field","basis","reference"]],
    ["boundary",["id","kind","field","edges","n","source","sink"]]
  ]);
  const editKeys = new Map([
    ["assign",["op","values"]], ["swap",["op","field","i","j"]],
    ["unimodular",["op","field","basis","matrix"]], ["chain_add",["op","field","edges","source","sink","path","amount"]]
  ]);
  const policies = new Set(["first","last","min_work","max_work"]);
  function validate(sp) {
    schema(hasKeys(sp,required) && sp.format==="q76-spec-v1");
    schema(name(sp.id) && name(sp.title) && Array.isArray(sp.derived) && Array.isArray(sp.invariants) && Array.isArray(sp.examples));
    for(const ex of sp.examples) schema(hasKeys(ex,["name","input","policy"]) && name(ex.name) && policies.has(ex.policy));
    const input=new Set(["i"]), state=new Set(["i","s"]), fields=new Map(), ids=new Set();
    const check = (expr,scope)=>syntax(expr,scope,schema);
    const assertions = (xs,scope)=>{
      schema(Array.isArray(xs)); const group=new Set();
      for(const x of xs) {
        schema(hasKeys(x,["id","expr"]) && name(x.id) && !group.has(x.id));
        group.add(x.id); check(x.expr,scope);
      }
    };
    assertions(sp.pre,input); check(sp.initial,input);
    for(const pair of sp.derived) {
      schema(Array.isArray(pair) && pair.length===2 && name(pair[0]) && !state.has(pair[0]) && !["a","c"].includes(pair[0]));
      check(pair[1],state); state.add(pair[0]);
    }
    const action=new Set([...state,"a"]);
    assertions(sp.guards,action); assertions(sp.post,new Set([...state,"c"]));
    for(const key of ["choices","potential","terminal","scene","illegal","certificate"]) check(sp[key],state);
    for(const key of ["ops","work"]) check(sp[key],action);
    for(const inv of sp.invariants) {
      schema(record(inv) && invariantKeys.has(inv.kind) && hasKeys(inv,invariantKeys.get(inv.kind)) && name(inv.id) && !ids.has(inv.id)); ids.add(inv.id);
      if(inv.kind==="predicate") {check(inv.expr,state); continue;}
      for(const field of inv.kind==="lattice" ? [inv.field,inv.basis] : [inv.field]) {
        schema(name(field) && !fields.has(field)); fields.set(field,inv);
      }
      for(const key of inv.kind==="boundary" ? ["edges","n","source","sink"] : ["reference"]) check(inv[key],input);
    }
    return fields;
  }
  function environment(sp,i,s) {
    let env={i,s};
    for (const [name,x] of sp.derived) env={...env,[name]:runExpr(x,env)};
    return env;
  }
  function claims(xs,env,code) {
    for (const x of xs) insist(bool(runExpr(x.expr,env)),code,x.id);
  }
  function pair(v) {list(v); insist(v.length===2); v.forEach(int); return v;}
  function matrix(m) {list(m); insist(m.length===2); m.forEach(pair); return m;}
  const det = m => m[0][0]*m[1][1]-m[0][1]*m[1][0];
  const unitDet = m => det(m)===1n || det(m)===-1n;
  const mv = (m,v)=>m.map(row=>row[0]*v[0]+row[1]*v[1]);
  function indexedEdges(es) {
    list(es); for(const e of es) {list(e); insist(e.length===3); e.forEach(int); insist(e[0]>=0n && e[1]>=0n);}
    return es;
  }
  function invariant(inv,env) {
    if(inv.kind==="predicate") return bool(runExpr(inv.expr,env));
    const iEnv={i:env.i};
    const value=get(env.s,inv.field);
    if(inv.kind==="permutation") {
      const remaining=list(runExpr(inv.reference,iEnv)).slice();
      for(const x of list(value)) {
        const j=remaining.findIndex(y=>equal(x,y));
        if(j===-1) return false;
        remaining.splice(j,1);
      }
      return remaining.length===0;
    }
    if(inv.kind==="lattice") {
      const m=matrix(get(env.s,inv.basis)), ref=pair(runExpr(inv.reference,iEnv));
      return unitDet(m) && equal(pair(value),mv(m,ref));
    }
    const edges=indexedEdges(runExpr(inv.edges,iEnv)), n=int(runExpr(inv.n,iEnv));
    const src=int(runExpr(inv.source,iEnv)), dst=int(runExpr(inv.sink,iEnv));
    const valid=v=>v>=0n && v<n;
    if(!valid(src) || !valid(dst) || src===dst || list(value).length!==edges.length) return false;
    const balance=new Map();
    for(const [j,[u,v]] of edges.entries()) {
      if(!valid(u) || !valid(v)) return false;
      const f=int(value[j]);
      balance.set(u,(balance.get(u)||0n)-f);
      balance.set(v,(balance.get(v)||0n)+f);
    }
    for(const [v,b] of balance) if(v!==src && v!==dst && b!==0n) return false;
    return true;
  }

  const tags = new Set(["rect","line","circle","text","polyline","polygon","path","g"]);
  const attributes = new Set("x y width height x1 y1 x2 y2 cx cy r rx ry fill stroke stroke-width opacity font-size font-family font-weight text-anchor dominant-baseline points d transform stroke-dasharray class id viewBox".split(" "));
  const coordinates = new Set("x y width height x1 y1 x2 y2 cx cy r rx ry stroke-width font-size".split(" "));
  function sceneCheck(scene) {
    schema(hasKeys(scene,["width","height","nodes"]) && typeof scene.width==="bigint" && scene.width>0n && typeof scene.height==="bigint" && scene.height>0n && Array.isArray(scene.nodes));
    function node(n) {
      schema(hasKeys(n,["tag","attrs"],["text","children"]) && tags.has(n.tag) && record(n.attrs));
      for(const [key,v] of Object.entries(n.attrs)) {
        schema(attributes.has(key) && ["string","bigint"].includes(typeof v));
        if(coordinates.has(key)) schema(typeof v==="bigint");
        if(typeof v==="string") schema(!/[<>&\\]|url\s*\(|(?:javascript|https?|data)\s*:|on[a-z]+\s*=/i.test(v));
      }
      if(own(n,"text")) schema(typeof n.text==="string");
      if(own(n,"children")) {schema(n.tag==="g" && Array.isArray(n.children)); n.children.forEach(node);}
    }
    scene.nodes.forEach(node);
  }
  function inspect(sp,i,s) {
    schema(record(s));
    const env=environment(sp,i,s);
    const ledger=sp.invariants.map(inv=>{
      try {insist(invariant(inv,env),"invariant",inv.id);}
      catch(err) {
        if(err instanceof Rejected) throw new Rejected("invariant",inv.id);
        throw err;
      }
      return {id:inv.id,tier:inv.kind==="predicate"?"E":"A",holds:true};
    });
    const potential=runExpr(sp.potential,env), choices=list(runExpr(sp.choices,env));
    insist(typeof potential==="bigint" && potential>=0n,"potential","rank");
    schema(choices.every((x,j)=>!choices.slice(0,j).some(v=>equal(x,v))));
    const terminal=bool(runExpr(sp.terminal,env));
    insist(terminal===(choices.length===0),"stuck","terminal_choices");
    const scene=runExpr(sp.scene,env); sceneCheck(scene);
    return {env,snap:{state:s,potential,ledger,choices,terminal,scene}};
  }
  function start(sp,i) {
    claims(sp.pre,{i},"precondition");
    return inspect(sp,i,runExpr(sp.initial,{i}));
  }
  function initial(sp,i) {validate(sp); return start(sp,i).snap.state;}
  function snapshot(sp,i,s) {validate(sp); return inspect(sp,i,s).snap;}
  function applyOperations(ops,s,fields,i) {
    const next=copy(s);
    const protect=(key,kind,extra=()=>true)=>{
      insist(name(key) && own(next,key));
      const inv=fields.get(key); insist(!inv || (inv.kind===kind && extra(inv)));
    };
    try {
      for(const op of list(ops)) {
        insist(record(op) && editKeys.has(op.op) && hasKeys(op,editKeys.get(op.op)));
        switch(op.op) {
          case "assign":
            for(const [k,v] of Object.entries(rec(op.values))) {
              protect(k,null); Object.defineProperty(next,k,{value:copy(v),enumerable:true,writable:true,configurable:true});
            }
            break;
          case "swap": {
            protect(op.field,"permutation");
            const xs=list(next[op.field]), j=index(xs,op.i), k=index(xs,op.j);
            [xs[j],xs[k]]=[xs[k],xs[j]];
            break;
          }
          case "unimodular": {
            insist(op.field!==op.basis);
            const matches=inv=>inv.field===op.field && inv.basis===op.basis;
            protect(op.field,"lattice",matches); protect(op.basis,"lattice",matches);
            const m=matrix(op.matrix); insist(unitDet(m));
            const v=pair(next[op.field]), basis=matrix(next[op.basis]);
            next[op.field]=mv(m,v);
            next[op.basis]=m.map(([a,b])=>[a*basis[0][0]+b*basis[1][0],a*basis[0][1]+b*basis[1][1]]);
            break;
          }
          case "chain_add": {
            protect(op.field,"boundary",inv=>["source","sink","edges"].every(k=>equal(runExpr(inv[k],{i}),op[k])));
            const es=indexedEdges(op.edges), f=list(next[op.field]), amount=int(op.amount);
            const src=int(op.source), dst=int(op.sink); let u=src;
            insist(src>=0n && dst>=0n && src!==dst && f.length===es.length); f.forEach(int);
            const seen=new Set([u]);
            for(const mark of list(op.path)) {
              insist(int(mark)!==0n);
              const j=index(es,(mark>0n?mark:-mark)-1n), [tail,head]=es[j];
              const v=mark>0n ? head : tail;
              insist(u===(mark>0n ? tail : head) && !seen.has(v));
              f[j]+=mark>0n ? amount : -amount; seen.add(v); u=v;
            }
            insist(u===dst);
            break;
          }
          default: insist(false);
        }
      }
    } catch(err) {
      if(err instanceof Rejected) throw new Rejected("native","operation");
      throw err;
    }
    return next;
  }
  function transition(sp,fields,source,a) {
    const {env,snap}=source, scope={...env,a};
    claims(sp.guards,scope,"guard");
    insist(snap.choices.some(x=>equal(a,x)),"not_offered","membership");
    const next=applyOperations(runExpr(sp.ops,scope),env.s,fields,env.i);
    const target=inspect(sp,env.i,next);
    insist(target.snap.potential<snap.potential,"potential","rank");
    return target;
  }
  function step(sp,i,s,a) {const fields=validate(sp); return transition(sp,fields,inspect(sp,i,s),a).snap.state;}
  function trial(f) {
    try {return {accepted:true,state:f()};}
    catch(err) {if(err instanceof Rejected) return {accepted:false,witness:err.witness}; throw err;}
  }
  function attempt(sp,i,s,a) {return trial(()=>step(sp,i,s,a));}
  function work(sp,env,a) {
    const w=runExpr(sp.work,{...env,a}); schema(typeof w==="bigint" && w>=0n); return w;
  }
  function select(sp,source,policy) {
    const xs=source.snap.choices;
    if(policy==="first") return xs[0];
    if(policy==="last") return xs[xs.length-1];
    let best=xs[0], bestCost=work(sp,source.env,best);
    for(let j=1;j<xs.length;j++) {
      const cost=work(sp,source.env,xs[j]);
      if(policy==="min_work" ? cost<bestCost : cost>bestCost) {best=xs[j]; bestCost=cost;}
    }
    return best;
  }
  function certificate(sp,source) {
    insist(source.snap.terminal,"stuck","terminal_choices");
    const c=runExpr(sp.certificate,source.env);
    claims(sp.post,{...source.env,c},"postcondition"); return c;
  }
  function execute(sp,input,policy="first",actions=null) {
    const fields=validate(sp);
    schema(policies.has(policy) && (actions===null || Array.isArray(actions)));
    let state=start(sp,input), total=0n;
    const snapshots=[], used=[], attempts=[];
    while(true) {
      snapshots.push(state.snap);
      for(const a of list(runExpr(sp.illegal,state.env))) {
        const result=trial(()=>transition(sp,fields,state,a).snap.state);
        schema(!result.accepted);
        attempts.push({at:BigInt(used.length),action:a,result});
      }
      if(state.snap.terminal) break;
      if(actions) insist(used.length<actions.length,"stuck","terminal_choices");
      const a=actions ? actions[used.length] : select(sp,state,policy);
      const next=transition(sp,fields,state,a);
      total+=work(sp,state.env,a); used.push(a); state=next;
    }
    if(actions) insist(used.length===actions.length,"stuck","terminal_choices");
    return {format:"q76-run-v1",input,actions:used,snapshots,certificate:certificate(sp,state),attempts,
      summary:{steps:BigInt(used.length),work:total,initial_potential:snapshots[0].potential,final_potential:state.snap.potential}};
  }
  // The UI uses the same prepared old state for its choice list, cost, and replay.
  function describe(sp,i,s) {
    validate(sp); const src=inspect(sp,i,s);
    return {snapshot:src.snap,illegal:list(runExpr(sp.illegal,src.env)),costs:src.snap.choices.map(a=>work(sp,src.env,a)),
      certificate:src.snap.terminal ? certificate(sp,src) : null};
  }
  const api={evaluate,decode,parse,encode,initial,snapshot,step,attempt,execute,describe};
  if(typeof module!=="undefined" && module.exports) module.exports=api;
  else host.Q76=api;
})(globalThis);
