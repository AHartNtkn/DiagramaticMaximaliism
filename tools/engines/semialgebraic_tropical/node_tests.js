'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const E=require('./exact.js');
const root=__dirname;
let checks=0;
function check(ok,message){checks++;if(!ok)throw Error(message);}
const data=JSON.parse(fs.readFileSync(path.join(root,'data','node_cases.json'),'utf8'));
for(let i=0;i<data.input.jobs.length;i++){
 const j=data.input.jobs[i],p=data.certificate.claims[i],r=E.univariate(j.f,j.g||['1']);
 check(JSON.stringify(r.matrix)===JSON.stringify(p.hermite.matrix),'matrix disagreement '+i);
 check(JSON.stringify(r.inertia)===JSON.stringify(p.hermite.inertia),'inertia disagreement '+i);
 check(r.signature===p.tarski_query,'Tarski disagreement '+i);
 check(r.sturm.count===p.real_root_count,'Sturm disagreement '+i);
}
for(const [a,b,n] of [['-3','1',4],['-2','1',2],['2','1',0],['0','0',1],['0','-1',2]]){
 const r=E.quartic(a,b);check(r.signature===n&&r.sturm.count===n,'quartic exact probe');
}
for(const [a,b,result] of [['-3','2',true],['-3','1',false],['1','0',true],['-1','0',false],['0','-1',false]]){
 const r=E.cubicHalfLine(a,b);check(r.feasible===result,'halfline QE decision');
 if(r.witness){check(E.Q.parse(r.witness.x).sign()>=0&&E.Q.parse(r.witness.value).sign()<0,'invalid negative witness');}
}
for(const s of ['0.5','01','-0','2/2','1/0','NaN']){let bad=false;try{E.Q.parse(s);}catch(e){bad=true;}check(bad,'accepted malformed rational '+s);}
const html=fs.readFileSync(path.join(root,'explorer.html'),'utf8');
check(!/(?:src|href)\s*=\s*["'](?:https?:)?\/\//i.test(html),'external resource');
check((html.match(/https?:\/\//g)||[]).length===(html.match(/http:\/\/www\.w3\.org\/2000\/svg/g)||[]).length,'external non-SVG URL');
const scripts=[...html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)];
for(const [unused,attributes,source] of scripts){if(attributes.includes('application/json'))JSON.parse(source);else new vm.Script(source);checks++;}
console.log(JSON.stringify({status:'passed',checks,agreement_cases:data.input.jobs.length}));
