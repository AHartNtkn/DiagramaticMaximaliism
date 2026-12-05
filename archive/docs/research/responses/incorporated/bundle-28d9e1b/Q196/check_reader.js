#!/usr/bin/env node
"use strict";
// Exercise the self-contained reader's actual script in a minimal DOM harness.
// This certifies interaction logic, not browser layout or human performance.
const fs=require("fs"), vm=require("vm"), assert=require("assert");
const source=fs.readFileSync(process.argv[2],"utf8");
const dataText=source.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const script=source.match(/<\/script><script>([\s\S]*?)<\/script>/)[1];
const data=JSON.parse(dataText);
const elements=new Map();
class Element {
  constructor(id){this.id=id;this.value="";this.textContent="";this.hidden=false;this.disabled=false;this.events={};this.html="";}
  set innerHTML(value){this.html=value;if(["case","bridge","frame"].includes(this.id)){this.value=(value.match(/value="([^"]*)"/)||["",""])[1];}}
  get innerHTML(){return this.html;}
  addEventListener(type,handler){this.events[type]=handler;}
  fire(type){assert(this.events[type],`missing ${type} handler on ${this.id}`);this.events[type]();}
}
for(const match of source.matchAll(/\bid="([^"]+)"/g))elements.set(match[1],new Element(match[1]));
elements.get("data").textContent=dataText;
const document={getElementById(id){assert(elements.has(id),`missing DOM element ${id}`);return elements.get(id);}};
vm.runInNewContext(script,{document,console},{timeout:5000});
let frames=0, predictions=0;
for(let ci=0;ci<data.length;ci++){
 const caseElement=elements.get("case");caseElement.value=String(ci);caseElement.fire("change");
 for(let bi=0;bi<data[ci].bridges.length;bi++){
  const bridgeElement=elements.get("bridge");bridgeElement.value=String(bi);bridgeElement.fire("change");
  for(let fi=0;fi<data[ci].bridges[bi].frames.length;fi++){
   const frame=data[ci].bridges[bi].frames[fi];
   const frameElement=elements.get("frame");frameElement.value=String(fi);frameElement.fire("change");
   assert(elements.get("diagram").innerHTML===frame.svg);
   assert(elements.get("native-check").hidden);
   assert(elements.get("check").disabled);
   if(frame.left){
    for(const [id,key] of [["prediction-a","left"],["prediction-b","right"]]){
     const element=elements.get(id);element.value=frame[key].status;element.fire("change");
    }
    assert(!elements.get("check").disabled);
    elements.get("check").fire("click");
    assert(!elements.get("native-check").hidden);
    assert(elements.get("verdict").textContent==="Both predictions match the exact native checks.");
    predictions++;
   } else assert(elements.get("prediction-panel").hidden);
   frames++;
  }
 }
}
console.log(JSON.stringify({valid:true,cases:data.length,frames,prediction_checks:predictions,
 scope:"Actual reader script exercised in a minimal DOM harness; not browser layout or human timing."}));
