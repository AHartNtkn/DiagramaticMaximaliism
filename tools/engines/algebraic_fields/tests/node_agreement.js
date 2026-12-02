"use strict";
const strict = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const base = path.join(__dirname, "..");
const fieldSource = fs.readFileSync(path.join(base, "field.js"), "utf8");
const html = fs.readFileSync(path.join(base, "explorer.html"), "utf8");
const scripts = Array.from(html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi), m => m[1]);
strict.equal(scripts[0], "\n"+fieldSource, "UI arithmetic differs from tested arithmetic");
strict.doesNotMatch(html.replaceAll("http://www.w3.org/2000/svg",""), /https?:\/\/|\bfetch\s*\(/i);
const dom = new Map();
class Control {
  constructor() { this.value = ""; this.textContent = ""; this.innerHTML = ""; this.listeners = {}; this.className = ""; }
  addEventListener(name, fn) { (this.listeners[name] ??= []).push(fn); }
  fire(name) { strict.ok(this.listeners[name], "unbound event " + name); this.listeners[name].forEach(fn => fn({target:this})); }
}
for (const match of html.matchAll(/\bid="([^"]+)"/g)) dom.set(match[1], new Control());
const get = id => {strict.ok(dom.has(id), "unknown DOM id " + id); return dom.get(id);};
const sandbox = vm.createContext({document: {getElementById: get}, console});
for (const src of scripts) vm.runInContext(src, sandbox);
const standalone = require(path.join(base, "field.js"));
const fromPage = vm.runInContext("Q93Field", sandbox);
const plain = x => JSON.parse(JSON.stringify(x));
function check(api, row) {
  const f = new api.Field(row.field.polynomial, row.field.interval);
  const a = f.el(row.a), b = f.el(row.b), e = row.expected;
  for (const [name,value] of [["sum",f.add(a,b)],["difference",f.sub(a,b)],["product",f.mul(a,b)]]) {
    strict.deepEqual(plain(f.out(value)), e[name], name);
  }
  if (e.inverse === null) strict.throws(() => f.inv(a));
  else strict.deepEqual(plain(f.out(f.inv(a))), e.inverse, "inverse");
  strict.equal(f.sign(a),e.sign_a); strict.equal(f.sign(b),e.sign_b);
}
const s2 = {polynomial:["-2","0","1"],interval:["1","2"]};
const fixtures = [
  {field:s2,a:["1","1"],b:["-1","1"],expected:{sum:["0","2"],difference:["2"],product:["1"],inverse:["-1","1"],sign_a:1,sign_b:1}},
  {field:s2,a:["900719925474099312345678999"],b:["1"],expected:{sum:["900719925474099312345679000"],difference:["900719925474099312345678998"],product:["900719925474099312345678999"],inverse:["1/900719925474099312345678999"],sign_a:1,sign_b:1}},
  {field:s2,a:["-2","0","1"],b:["-1"],expected:{sum:["-1"],difference:["1"],product:["0"],inverse:null,sign_a:0,sign_b:-1}},
  {field:{polynomial:["0","1"],interval:["-1","1"]},a:["1","2"],b:["0","1"],expected:{sum:["1"],difference:["1"],product:["0"],inverse:["1"],sign_a:1,sign_b:0}},
  {field:{polynomial:["-1","-2","1","1"],interval:["1","2"]},a:["0","1"],b:["0","0","1"],expected:{sum:["0","1","1"],difference:["0","1","-1"],product:["1","2","-1"],inverse:["-2","1","1"],sign_a:1,sign_b:1}},
];
const agreementPath = process.argv[2] || path.join(base,"data","agreement.json");
const vectors = JSON.parse(fs.readFileSync(agreementPath,"utf8"));
strict.ok(Array.isArray(vectors) && vectors.length, "missing Python comparison vectors");
for (const api of [standalone,fromPage]) {
  for(const row of fixtures.concat(vectors)) check(api,row);
  const f = new api.Field(s2.polynomial,s2.interval);
  const initial = f.bracket(); for(let i=0; i<8; i++) f.refine();
  strict.deepEqual(plain(initial),["1","2"]);
  strict.deepEqual(plain(f.bracket()),["181/128","363/256"]);
  strict.equal(f.sign(f.el(["-665857","470832"])),-1);
  strict.equal(f.sign(f.el(["-1607521","1136689"])),1);
  const rational = new api.Field(["-1","1"],["0","2"]); rational.refine();
  strict.deepEqual(plain(rational.bracket()),["1","1"]);
  strict.throws(() => new api.Field(["0","-1","0","1"],["-2","2"]));
  strict.throws(() => new api.Field(["-2","0","-1","0","1"],["1","2"])); // reducible; no rational root
  strict.throws(() => new api.Field(["-1","-2","1","1"],["-2","2"])); // three simple roots
  strict.throws(() => new api.Field(["-2","0","1"],["2","3"]));
  const cubic=new api.Field(["-1","-2","1","1"],["1","2"]);
  strict.equal(cubic.sign(cubic.el(["39/25","-5/2","1"])),-1); // same sign at initial endpoints; two interior zeros
  const conjugate=new api.Field(["-2","0","1"],["-2","-1"]);
  strict.equal(conjugate.sign(conjugate.el(["0","1"])),-1);

  strict.throws(() => f.el(["1/0"])); strict.throws(() => f.el(["1.5"]));
}
function change(id,value) {get(id).value=value;get(id).fire("change");}
function click(id) {get(id).fire("click");}
function checkConicFigure() {
  const id=get("example-select").value, mode=get("mode-select").value, svg=get("figure").innerHTML;
  strict.doesNotMatch(svg,/NaN|undefined|Infinity/,"invalid SVG numeric attribute in "+id+" "+mode);
  const n=mode==="rational"&&id!=="rational" ? 0 : {q86:4,rational:2,cubic:6}[id];
  const cells=Array.from(svg.matchAll(/<rect\b[^>]*>/g),m=>m[0]);
  strict.equal(cells.length,n*n,"square matrix cell count for "+id+" "+mode);
  for(const cell of cells) {
    for(const name of ["x","y","width","height"]) {
      const match=cell.match(new RegExp(' '+name+'="([^"]+)"'));
      strict.ok(match && Number.isFinite(Number(match[1])) && Number(match[1])>=0,cell);
      if(name==="width" || name==="height") strict.ok(Number(match[1])>0,cell);
    }
  }
}
function includes(id,fragment) {strict.ok(get(id).textContent.includes(fragment),id + " missing " + fragment + " in " + get(id).textContent);}
change("field-select","sqrt2");
get("element-a").value="-665857,470832";get("element-b").value="0,1";click("calculate");
includes("arithmetic-output","sign(a) = −1"); const bracket0 = get("bracket").textContent; click("refine");
strict.notEqual(get("bracket").textContent,bracket0);
get("element-a").value="0";click("calculate");includes("arithmetic-output","undefined");
get("element-b").value="1/0";click("calculate");includes("arithmetic-output","denominator");
for(const fieldId of ["sqrt3","phi","hept","pentcart","heptcart","rational"]) {
  change("field-select",fieldId); includes("arithmetic-output","sign(a)");
}
change("world-select","conic");
for(const instance of ["q86","rational","cubic"]) for(const mode of ["algebraic","rational"]) {
  change("example-select",instance);change("mode-select",mode);checkConicFigure();
}
for(const [world,example,mode,fragment] of [
  ["conic","q86","algebraic","27"],["conic","q86","rational","irrational"],
  ["conic","cubic","algebraic","(4, 0, 2)"],["conic","rational","rational","degree 1"],
  ["metric","side2","rational","3"],["metric","side2","algebraic","√3"],
  ["metric","unit","rational","4"],["metric","right","rational","25"],
  ["metric","tetra","rational","2"],["incidence","perles","algebraic","72"],
  ["incidence","perles","rational","discriminant"],["incidence","heptagon","algebraic","degree 6"],
  ["incidence","pentagon","algebraic","degree 4"]
]) {
  change("world-select",world);change("example-select",example);change("mode-select",mode);
  includes("world-proof",fragment);
}
for (const example of ["pentagon","heptagon"]) {
  change("example-select",example);change("mode-select","algebraic");change("basis-select","cartesian");
  includes("world-proof","All vertices distinct.");includes("world-proof","sin");
  change("basis-select","oblique");change("mode-select","rational");includes("world-proof","irrational trace");
}
change("world-select","incidence");change("example-select","perles");change("mode-select","algebraic");
change("triple","1,2,3");includes("triple-result","collinear");
change("triple","1,2,5");includes("triple-result","nonzero");
strict.match(get("figure").innerHTML,/<circle/);
const worlds = JSON.parse(fs.readFileSync(path.join(base,"data","worlds.json"),"utf8")).cases;
const perles = worlds.find(c=>c.id==="w3_perles");
let position=0;
for(let i=1;i<=7;i++) for(let j=i+1;j<=8;j++) for(let k=j+1;k<=9;k++) {
  const key=[i,j,k].join(",");
  const coeff=perles.certificate.determinants[position++], c=BigInt(coeff[0]), a=BigInt(coeff[1]||"0");
  let expected=a===0n ? "" : a===1n ? "α" : a===-1n ? "−α" : a.toString().replace("-","−")+"α";
  if(c!==0n && expected) expected += c<0n ? " − "+String(-c) : " + "+c;
  else if(!expected) expected=c.toString().replace("-","−");
  change("triple",key);
  strict.equal(get("triple-result").textContent,"det("+key+") = "+expected+" · "+(a===0n && c===0n?"collinear":"nonzero"));
}
strict.equal(position,84);
console.log(`PASS: ${vectors.length} Python vectors + ${fixtures.length} regression fixtures in Node and inline HTML; rational/Sturm guards, world controls and all 84 Python/browser Perles determinants verified.`);
