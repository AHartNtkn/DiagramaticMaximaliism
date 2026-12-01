"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const Q = require("../engine.js");
const ev = (expr, env = {}) => Q.evaluate(Q.decode(expr), Q.decode(env));
const failure = (fn, code, id) => assert.throws(fn, err => err.witness?.code === code && err.witness?.id === id);
const variable = name => ["var", name];
const read = (name, key) => ["get", variable(name), key];
const count = read("s", "count");
const unit = {
  format: "q76-spec-v1", id: "fixture", title: "Test counter",
  pre: [{id:"nonnegative",expr:["ge", variable("i"),0]}],
  initial: {count:variable("i")}, derived: [],
  choices: ["filter","d",["list",1,2],["le",variable("d"),count]],
  guards: [{id:"positive",expr:["gt",variable("a"),0]}],
  ops: ["list",{op:"assign",values:{count:["sub",count,variable("a")]}}],
  invariants: [{id:"bounded",kind:"predicate",expr:["ge",count,0]}],
  potential: count, terminal:["eq",count,0],
  certificate: {remaining:count}, post:[{id:"empty",expr:["eq",read("c","remaining"),0]}],
  work: variable("a"), illegal:["list",0,3],
  scene: {width:300,height:120,nodes:["list",{tag:"text",attrs:{x:8,y:20},text:["str",count]}]},
  examples:[{name:"three",input:3,policy:"first"}]
};
function spec(overrides = {}) {return Q.decode({...unit,...overrides});}
const one = (overrides, input = 3n, act = 1n) => {
  const sp = spec(overrides);
  return Q.step(sp,input,Q.initial(sp,input),act);
};
test("exact integer codec, true differs from 1, dangerous keys are data", () => {
  const huge = {"$z":"123456789012345678901234567890"};
  assert.deepEqual(Q.encode(Q.decode([huge,0,true])),[huge,{"$z":"0"},true]);
  for(const v of [1.2, 9007199254740992, {"$z":"-0"},{"$z":"1e6"},{"$z":"01"}]) assert.throws(()=>Q.decode(v));
  assert.equal(ev(["eq",true,1]),false);
  assert.deepEqual(ev(["get",["lit", JSON.parse('{"__proto__":5}')],"__proto__"]),5n);
  failure(()=>ev(["get",{},"toString"]),"expression","evaluation");
});
test("signed Euclidean division, arity, lazy branches, typed conditions", () => {
  for(const [x,y,q,r] of [[-7,3,-3,2],[7,-3,-3,-2],[-7,-3,2,-1],[7,3,2,1]]) {
    assert.equal(ev(["div",x,y]),BigInt(q)); assert.equal(ev(["mod",x,y]),BigInt(r));
  }
  assert.equal(ev(["if",false,["div",3,0],["mul"]]),1n);
  assert.equal(ev(["or",true,["var","absent"]]),true);
  assert.equal(ev(["and"]),true);
  for(const expr of [["add",true,1],["and",1],["div",1,0],["not",true,false],["get",["list",1],-1]]) failure(()=>ev(expr),"expression","evaluation");
});
test("lexical evaluation, collections, stable structural equality, updates", () => {
  assert.deepEqual(ev(["let",[["x",4],["z",["add",variable("x"),2]]],
    ["map","x",["range",2,variable("z")],["mul",variable("x"),2]]]),[4n,6n,8n,10n]);
  assert.equal(ev(["fold","n","x",["range",5],0,["add",variable("x"),variable("n")]]),10n);
  assert.deepEqual(ev(["unique",["list",1,true,1,{a:2},{a:2}]]),[1n,true,{a:2n}]);
  assert.deepEqual(ev(["setat",["list",1,2],1,4]),[1n,4n]);
  assert.equal(ev(["join","/",["map","x",["range",3],["str",variable("x")]]]),"0/1/2");
  assert.deepEqual(ev(["sort",["list",{"$z":"9007199254740993"},-1,5]]),[-1n,5n,9007199254740993n]);
});
test("policy runs, replay, snapshot ledger, illegal membership, input immutability", () => {
  const sp=spec(); const run=Q.execute(sp,3n,"first");
  assert.deepEqual(run.actions,[1n,1n,1n]);
  assert.deepEqual(run.summary,{steps:3n,work:3n,initial_potential:3n,final_potential:0n});
  assert.deepEqual(run.snapshots[0].ledger,[{id:"bounded",tier:"E",holds:true}]);
  assert.equal(run.attempts.length,8);
  assert.deepEqual(run.attempts[0].result,{accepted:false,witness:{code:"guard",id:"positive"}});
  assert.deepEqual(run.attempts[1].result,{accepted:false,witness:{code:"not_offered",id:"membership"}});
  assert.deepEqual(Q.execute(sp,3n,"last",run.actions),run);
  for(const policy of ["last","max_work"]) assert.deepEqual(Q.execute(sp,3n,policy).actions,[2n,1n]);
  assert.deepEqual(Q.execute(sp,3n,"min_work").actions,run.actions);
  assert.equal(Q.execute(sp,0n).snapshots.length,1);
  assert.throws(()=>Q.execute(sp,3n,"first",[1n]));
  const old=Q.initial(sp,3n); Q.step(sp,3n,old,2n); assert.equal(old.count,3n);
});
test("rejects altered rank, stuckness, false predicates, terminal proof and schema", () => {
  failure(()=>one({potential:0}),"potential","rank");
  failure(()=>Q.initial(spec({terminal:true}),3n),"stuck","terminal_choices");
  failure(()=>one({invariants:[{id:"hold",kind:"predicate",expr:["ge",count,3]}]}),"invariant","hold");
  failure(()=>Q.execute(spec({post:[{id:"false",expr:false}]}),0n),"postcondition","false");
  failure(()=>Q.initial(spec(),-1n),"precondition","nonnegative");
  failure(()=>Q.initial(spec({invariants:[{id:"x",kind:"unknown"}]}),3n),"schema","format");
});
function nativeFixture(initial, invariants, ops) {
  return spec({initial:{count:1,...initial},choices:["if",["gt",count,0],["list",1],["list"]],
    invariants,ops:["list",...ops,{op:"assign",values:{count:0}}]});
}
function edit(sp) {return Q.step(sp,3n,Q.initial(sp,3n),1n);}
test("native structural bindings and old-state operation compilation", () => {
  const perm = {id:"multiset",kind:"permutation",field:"v",reference:["list",1,2]};
  const sp = nativeFixture({v:["list",2,1]},[perm],[{op:"swap",field:"v",i:1,j:0}]);
  assert.deepEqual(edit(sp).v,[1n,2n]);
  assert.deepEqual(Q.snapshot(sp,3n,Q.initial(sp,3n)).ledger,[{id:"multiset",tier:"A",holds:true}]);
  failure(()=>edit(nativeFixture({v:["list",2,1]},[perm],[{op:"assign",values:{v:["list",1,2]}}])),"native","operation");
  failure(()=>edit(nativeFixture({v:["list",2,1]},[{...perm,reference:read("s","v")}],[])),"schema","format");
  failure(()=>edit(nativeFixture({v:["list",2,1]},[perm,{...perm,id:"second"}],[])),"schema","format");
  const lat={kind:"lattice",id:"ideal",field:"v",basis:"u",reference:["list",6,4]};
  const I=["lit",[[1,0],[0,1]]], init={v:["list",6,4],u:I};
  assert.deepEqual(edit(nativeFixture(init,[lat],[{op:"unimodular",field:"v",basis:"u",matrix:["lit",[[0,1],[1,-1]]]}])).v,[4n,2n]);
  failure(()=>edit(nativeFixture(init,[lat],[{op:"unimodular",field:"v",basis:"u",matrix:["lit",[[2,0],[0,1]]]}])),"native","operation");
  const edges=["lit",[[0,1,1],[2,1,1]]], boundary={kind:"boundary",id:"kirchhoff",field:"f",edges,n:3,source:0,sink:2};
  const chain={op:"chain_add",field:"f",edges,source:0,sink:2,path:["list",1,-2],amount:5};
  const data={f:["list",0,0]};
  assert.deepEqual(edit(nativeFixture(data,[boundary],[chain])).f,[5n,-5n]);
  for(const change of [{sink:1,path:["list",1]},{path:["list",1,-1,1,-2]},{path:["list",1,2]}]) {
    failure(()=>edit(nativeFixture(data,[boundary],[{...chain,...change}])),"native","operation");
  }
});
function mountCatalogue(raw) {
  const fs=require("node:fs"), path=require("node:path"), vm=require("node:vm");
  const folder=path.resolve(__dirname,"..");
  const source=fs.readFileSync(path.join(folder,"workbench-template.html"),"utf8");
  class El {
    constructor(tag) {this.tag=tag; this.children=[]; this.attrs={}; this.events={}; this.style={}; this.value=""; this.textContent=""; this.disabled=false;}
    append(...nodes) {this.children.push(...nodes);}
    replaceChildren(...nodes) {this.children=[...nodes];}
    setAttribute(n,v) {this.attrs[n]=v;}
    addEventListener(event,handler) {this.events[event]=handler;}
    trigger(event="click") {assert.ok(this.events[event]); this.events[event]();}
  }
  const ids=new Map([...source.matchAll(/\bid="([^"]+)"/g)].map(m=>[m[1],new El("div")]));
  const element=id=>{assert.ok(ids.has(id),"missing "+id); return ids.get(id);};
  const document={getElementById:element,createElement:t=>new El(t),createElementNS:(ns,t)=>new El(t)};
  element("catalogue-data").textContent=raw;
  const context=vm.createContext({document,console});
  vm.runInContext(fs.readFileSync(path.join(folder,"engine.js"),"utf8"),context);
  const match=source.match(/<script id="controller">([\s\S]+?)<\/script>/);
  assert.ok(match); vm.runInContext(match[1],context);
  return element;
}
test("offline controller handles choice, rejection, undo, input perturbation, certificate, and comparison",()=>{
  const element=mountCatalogue(JSON.stringify([{spec:unit,spec_sha256:"a".repeat(64),examples:unit.examples}]));
  assert.equal(element("potential-now").textContent,"3");
  assert.equal(element("scene").children[0].tag,"svg");
  element("choice").value="1"; element("advance").trigger(); assert.equal(element("potential-now").textContent,"1");
  element("try-action").trigger(); assert.match(element("attempt-result").textContent,/positive/);
  assert.equal(element("potential-now").textContent,"1");
  element("undo").trigger(); assert.equal(element("potential-now").textContent,"3");
  element("compare").trigger(); assert.equal(element("compare-rows").children.length,4);
  element("input-json").value="1"; element("restart").trigger();
  element("advance").trigger(); assert.equal(element("potential-now").textContent,"0");
  assert.match(element("certificate").textContent,/remaining/); assert.ok(element("advance").disabled);
  element("rewind").trigger(); assert.equal(element("potential-now").textContent,"1");
  element("action-json").value="1"; element("try-action").trigger();
  assert.match(element("attempt-result").textContent,/legal/i); assert.equal(element("potential-now").textContent,"1");
  element("input-json").value="-1"; element("restart").trigger();
  assert.match(element("input-message").textContent,/nonnegative/); assert.equal(element("potential-now").textContent,"1");
});
test("exact JSON input parsing rejects duplicate keys, fractional lexemes, and untagged large integers",()=>{
  assert.deepEqual(Q.parse(' {"a":[3,true,null], "b":{"$z":"9999999999999999999"}} '),{a:[3n,true,null],b:9999999999999999999n});
  for(const raw of ['{"x":1,"x":2}','{"x":1,"\\u0078":2}','1.0','1e3','9007199254740992','[1,]', '{"a":0}{}'])
    assert.throws(()=>Q.parse(raw));
});
test("a native edit through an unprotected field cannot mutate an aliased protected list",()=>{
  const inv={kind:"permutation",id:"keep",field:"protected",reference:variable("i")};
  const chain={op:"chain_add",field:"scratch",source:0,sink:1,edges:["lit",[[0,1,1]]],path:["list",1],amount:1};
  const sp=nativeFixture({protected:variable("i"),scratch:variable("i")},[inv],[chain]);
  sp.pre=[];
  const input=[0n], next=Q.step(sp,input,Q.initial(sp,input),1n);
  assert.deepEqual(next.protected,[0n]); assert.deepEqual(next.scratch,[1n]); assert.deepEqual(input,[0n]);
});
test("packager produces offline HTML; replay matches full transcript and rejects a forged scene",()=>{
  const fs=require("node:fs"), os=require("node:os"), path=require("node:path"), {spawnSync}=require("node:child_process");
  const cwd=path.resolve(__dirname,".."), tmp=fs.mkdtempSync(path.join(os.tmpdir(),"q76-js-"));
  try {
    const folder=path.join(tmp,"runs"), cat=path.join(tmp,"catalogue.json"), html=path.join(tmp,"bench.html");
    fs.mkdirSync(folder);
    const unsafeTitle={...unit,title:"A </script><script>throw 1</script> B"};
    const trusted=JSON.stringify(unsafeTitle,null,2)+"\n";
    fs.mkdirSync(path.join(tmp,"specs")); fs.writeFileSync(path.join(tmp,"specs","fixture.json"),trusted);
    const digest=require("node:crypto").createHash("sha256").update(trusted).digest("hex");
    fs.writeFileSync(cat,JSON.stringify([{spec:unsafeTitle,spec_sha256:digest,examples:unit.examples}]));
    fs.writeFileSync(cat,JSON.stringify(Q.encode(Q.parse(fs.readFileSync(cat,"utf8")))));
    const build=spawnSync("python3",["build_html.py",cat,html],{cwd,encoding:"utf8"});
    assert.equal(build.status,0,build.stderr);
    const markup=fs.readFileSync(html,"utf8");
    assert.ok(!markup.includes(unsafeTitle.title)); assert.ok(!markup.includes("__Q76_")); assert.ok(markup.includes('id="controller"'));
    const run={...Q.execute(spec(),3n),spec_sha256:digest}, file=path.join(folder,"record.json");
    fs.writeFileSync(file,JSON.stringify(Q.encode(run)));
    const replay=()=>spawnSync(process.execPath,["tests/replay.js",cat,folder],{cwd,encoding:"utf8"});
    const result=replay(); assert.equal(result.status,0,result.stderr); assert.match(result.stdout,/record.json/);
    run.snapshots[0].scene.nodes[0].text="changed"; fs.writeFileSync(file,JSON.stringify(Q.encode(run)));
    const forged=replay(); assert.notEqual(forged.status,0); assert.match(forged.stderr,/scene/);
    run.snapshots[0].scene.nodes[0].text="3"; fs.writeFileSync(file,JSON.stringify(Q.encode(run)));
    for(const mutated of [
      {spec:{...unsafeTitle,title:"Replaced source"},spec_sha256:digest,examples:unit.examples},
      {spec:unsafeTitle,spec_sha256:digest,examples:[{name:"Different",input:3,policy:"last"}]},
      {spec:unsafeTitle,spec_sha256:"b".repeat(64),examples:unit.examples},
      {spec:{...unsafeTitle,choices:["filter","d",["list",true,2],["le",variable("d"),count]]},spec_sha256:digest,examples:unit.examples}
    ]) {
      fs.writeFileSync(cat,JSON.stringify([mutated]));
      assert.notEqual(spawnSync("python3",["build_html.py",cat,html],{cwd,encoding:"utf8"}).status,0);
      assert.notEqual(replay().status,0);
    }
    // A submitted invalid UTF-8 byte must never be silently decoded as U+FFFD.
    const oddTitle={...unsafeTitle,title:"Replacement �"};
    const badBytes=Buffer.from(JSON.stringify(oddTitle).replace("�","\x7f"));
    badBytes[badBytes.indexOf(127)]=255;
    fs.writeFileSync(path.join(tmp,"specs","fixture.json"),badBytes);
    const badDigest=require("node:crypto").createHash("sha256").update(badBytes).digest("hex");
    fs.writeFileSync(cat,JSON.stringify([{spec:oddTitle,spec_sha256:badDigest,examples:unit.examples}]));
    run.spec_sha256=badDigest; fs.writeFileSync(file,JSON.stringify(Q.encode(run)));
    assert.notEqual(replay().status,0);
  } finally {fs.rmSync(tmp,{recursive:true,force:true});}
});
test("duplicate choices reject, work is instrumentation, authored tier labels reject, SVG remains inert",()=>{
  failure(()=>Q.initial(spec({choices:["list",1,1]}),3n),"schema","format");
  assert.deepEqual(one({work:-1}),{count:2n});
  failure(()=>Q.execute(spec({work:-1}),1n),"schema","format");
  failure(()=>Q.execute(spec({work:true}),1n),"schema","format");
  failure(()=>Q.initial(spec({invariants:[{kind:"predicate",id:"x",expr:true,tier:"A"}]}),1n),"schema","format");
  for(const node of [
    {tag:"script",attrs:{}},{tag:"rect",attrs:{onload:"alert(1)"}},{tag:"rect",attrs:{fill:"url(https://x)"}},
    {tag:"g",attrs:{},children:["list",{tag:"use",attrs:{href:"x"}}]}])
    failure(()=>Q.initial(spec({scene:{width:2,height:2,nodes:["list",node]}}),1n),"schema","format");
});
test("rank and invariant witnesses identify ill-typed values",()=>{
  for(const potential of [true,-1]) failure(()=>Q.initial(spec({potential}),1n),"potential","rank");
  for(const inv of [{id:"a",kind:"predicate",expr:1},{id:"a",kind:"permutation",field:"absent",reference:["list"]}])
    failure(()=>Q.initial(spec({invariants:[inv]}),1n),"invariant","a");
});

test("all catalogue examples step through the offline controller to their policy certificates",()=>{
  const fs=require("node:fs"), path=require("node:path");
  const raw=fs.readFileSync(path.resolve(__dirname,"../catalogue.json"),"utf8");
  const element=mountCatalogue(raw), catalogue=Q.parse(raw);
  for(const [j,entry] of catalogue.entries()) {
    element("world").value=String(j); element("world").trigger("change");
    for(const [k,example] of entry.examples.entries()) {
      const expected=Q.execute(entry.spec,example.input,example.policy);
      element("example").value=String(k); element("example").trigger("change");
      for(const [t,snap] of expected.snapshots.entries()) {
        assert.equal(element("potential-now").textContent,String(snap.potential),example.name);
        assert.equal(element("scene").children[0].children.length,snap.scene.nodes.length);
        if(element("illegal").children.length) {
          element("try-action").trigger();
          assert.match(element("attempt-result").textContent,/Rejected/);
          assert.equal(element("step-count").textContent,String(t));
        }
        if(!snap.terminal) element("advance").trigger();
      }
      assert.ok(element("advance").disabled);
      assert.equal(element("work-now").textContent,String(expected.summary.work));
      assert.deepEqual(Q.parse(element("certificate").textContent),expected.certificate);
      element("compare").trigger(); assert.equal(element("compare-rows").children.length,4);
      element("rewind").trigger(); assert.equal(element("potential-now").textContent,String(expected.summary.initial_potential));
    }
  }
});
test("closed schemas reject additional keys and malformed examples",()=>{
  const badExamples=[
    [42], [{name:"x",policy:"first"}], [{input:0,name:false,policy:"first"}],
    [{name:"x",input:0,policy:"random"}], [{name:"x",input:0,policy:"last",extra:1}]];
  for(const overrides of [
    {extra:true}, {pre:[{id:"check",expr:true,extra:1}]},
    {invariants:[{id:"x",kind:"predicate",expr:true,extra:0}]},
    {invariants:[{id:"v",kind:"permutation",field:"v",reference:["list"],extra:1}]},
    {scene:{...unit.scene,extra:1}},
    {scene:{width:30,height:4,nodes:["list",{tag:"text",attrs:{},extra:"x"}]}},
    ...badExamples.map(examples=>({examples})),
    {work:["fold","same","same",["list"],0,0]}, {initial:1}
  ]) failure(()=>Q.initial(spec(overrides),1n),"schema","format");
  failure(()=>Q.step(spec({ops:["list",{op:"assign",values:{count:0},extra:true}]}),1n,{count:1n},1n),"native","operation");
});
test("all chain vertices have nonnegative indices including endpoints of unused edges",()=>{
  const plain={op:"chain_add",field:"f",source:0,sink:1,edges:["lit",[[0,1,4]]],path:["list",1],amount:1};
  for(const [overrides,flow] of [[{source:-1,edges:["lit",[[-1,1,4]]]},[0]],
    [{sink:-1,edges:["lit",[[0,-1,4]]]},[0]],[{edges:["lit",[[0,1,4],[-1,-2,5]]]},[0,0]]]) {
    const sp=nativeFixture({f:["lit",flow]},[],[{...plain,...overrides}]);
    failure(()=>edit(sp),"native","operation");
  }
});
test("prototype names are literal own record keys and legal lexical bindings",()=>{
  const raw='{"__proto__":7,"constructor":8,"toString":9}';
  const i=Q.parse(raw);
  assert.deepEqual(Object.keys(i),["__proto__","constructor","toString"]);
  for(const [k,v] of Object.entries(i)) {
    assert.equal(ev(["let",[[k,1]],["var",k]]),1n);
    assert.equal(ev(["get",["lit",JSON.parse(raw)],k]),v);
    failure(()=>ev(["var",k]),"expression","evaluation");
    failure(()=>ev([k,1]),"expression","evaluation");
  }
  const sp=spec({initial:["merge",["lit",JSON.parse(raw)],{count:1}],ops:["list",
    {op:"assign",values:JSON.parse('{"__proto__":42,"constructor":11,"toString":13,"count":0}')} ]});
  const end=Q.step(sp,1n,Q.initial(sp,1n),1n);
  assert.equal(end.__proto__,42n); assert.equal(end.constructor,11n); assert.equal(end.toString,13n);
  assert.equal(Object.getPrototypeOf(end),Object.prototype);
  assert.equal(Object.prototype.count,undefined);
});
test("identifiers, coordinate types and inert strings follow the shared schema",()=>{
  for(const overrides of [{id:""},{title:""},{guards:[{id:"",expr:true}]},{invariants:[{kind:"predicate",id:"",expr:true}]},
    {invariants:[{kind:"permutation",id:"x",field:"",reference:["list"]}]},{examples:[{name:"",input:1,policy:"first"}]},
    {derived:[["",1]]},{work:["map","",["list"],0]},{work:["let",[["",0]],0]},{work:["fold","x","",["list"],0,0]}])
    failure(()=>Q.initial(spec(overrides),1n),"schema","format");
  for(const attrs of [{"font-size":"18"},{"stroke-width":"1"},{fill:"HTTP://host"},{id:"onload=x"},{class:"a&b"},{stroke:"javascript : x"}])
    failure(()=>Q.initial(spec({scene:{width:2,height:2,nodes:["list",{tag:"rect",attrs}]}}),1n),"schema","format");
  failure(()=>Q.initial(spec({scene:{width:2,height:2,nodes:["list",{tag:["list","rect"],attrs:{}}]}}),1n),"schema","format");
});
