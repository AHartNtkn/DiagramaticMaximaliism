#!/usr/bin/env node
"use strict";
// Replay a directory of transcripts without reading any Python executable source.
const fs=require("node:fs"), path=require("node:path");
const {createHash}=require("node:crypto");
const Q=require("../engine.js");
const utf8=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true});
function read(file) {return Q.parse(utf8.decode(fs.readFileSync(file)));}
function compare(actual,submitted,where) {
  if(actual===submitted) return;
  if(Array.isArray(actual) && Array.isArray(submitted) && actual.length===submitted.length) {
    actual.forEach((x,j)=>compare(x,submitted[j],where+"["+j+"]")); return;
  }
  if(actual && typeof actual==="object" && !Array.isArray(actual) &&
      submitted && typeof submitted==="object" && !Array.isArray(submitted)) {
    const keys=Object.keys(actual), given=Object.keys(submitted);
    if(keys.length===given.length && keys.every(k=>Object.hasOwn(submitted,k))) {
      keys.forEach(k=>compare(actual[k],submitted[k],where+"."+k)); return;
    }
  }
  const show=x=>JSON.stringify(Q.encode(x)).slice(0,180);
  throw Error("mismatch at "+where+"; computed "+show(actual)+"; submitted "+show(submitted));
}
function replay(catalogue,folder) {
  const sourceDir=path.join(path.dirname(catalogue),"specs"), trusted=new Map();
  for(const entry of fs.readdirSync(sourceDir,{withFileTypes:true})) {
    if(!entry.isFile() || !entry.name.endsWith(".json")) continue;
    const bytes=fs.readFileSync(path.join(sourceDir,entry.name));
    trusted.set(createHash("sha256").update(bytes).digest("hex"),Q.parse(utf8.decode(bytes)));
  }
  const byDigest=new Map(), entries=read(catalogue);
  if(!Array.isArray(entries) || !entries.length) throw Error("a nonempty catalogue is required");
  for(const entry of entries) {
    const {spec,spec_sha256,examples}=entry;
    compare({spec,spec_sha256,examples},entry,"catalogue");
    if(!trusted.has(spec_sha256)) throw Error("specification digest absent from trusted specs/");
    const source=trusted.get(spec_sha256);
    compare(source,spec,"catalogue.spec"); compare(source.examples,examples,"catalogue.examples");
    if(!/^[0-9a-f]{64}$/.test(spec_sha256) || byDigest.has(spec_sha256)) throw Error("invalid or duplicate catalogue digest");
    byDigest.set(spec_sha256,spec);
  }
  const files=fs.readdirSync(folder,{withFileTypes:true}).filter(e=>e.isFile() && e.name.endsWith(".json")).map(e=>e.name).sort();
  if(!files.length) throw Error("no run JSON files: "+folder);
  const totals={runs:0,snapshots:0,steps:0,attempts:0};
  for(const file of files) {
    const run=read(path.join(folder,file)), spec=byDigest.get(run.spec_sha256);
    if(!spec) throw Error(file+": unknown specification digest");
    try {
      const computed=Q.execute(spec,run.input,"first",run.actions);
      compare({...computed,spec_sha256:run.spec_sha256},run,"run");
      const counts={snapshots:computed.snapshots.length,steps:computed.actions.length,attempts:computed.attempts.length};
      console.log(JSON.stringify({file,spec:spec.id,...counts,work:String(computed.summary.work),status:"verified"}));
      totals.runs++; for(const [k,n] of Object.entries(counts)) totals[k]+=n;
    } catch(err) {throw Error(file+": "+err.message);}
  }
  console.log(JSON.stringify({...totals,status:"verified"}));
}
const args=process.argv.slice(2);
if(args.includes("--help") || args.length!==2) {
  console.log("Usage: node tests/replay.js CATALOGUE.json RUN_DIRECTORY\nBind each catalogue entry to the exact source bytes in the sibling specs/ directory, then regenerate and compare every semantic field of each .json run in the directory, including all snapshots, scenes, ledgers, illegal attempts, summary and terminal certificate.");
  process.exitCode=args.includes("--help") ? 0 : 2;
} else {
  try {replay(...args);} catch(err) {console.error(err.message); process.exitCode=1;}
}
