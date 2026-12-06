'use strict';
/* Standalone runtime. COMPILED is generated from native input by finite_native.py.
   No network, eval, question menu, selected completion, or imported library. */
(function () {
const clone = value => JSON.parse(JSON.stringify(value));
const canonical = value => value === null || typeof value !== 'object' ? JSON.stringify(value) : Array.isArray(value) ? '[' + value.map(canonical).join(',') + ']' : '{' + Object.keys(value).sort().map(k => JSON.stringify(k) + ':' + canonical(value[k])).join(',') + '}';
const equal = (a,b) => canonical(a) === canonical(b);
const requireNative = (ok,message) => { if (!ok) throw new Error(message); };
const source = clone(COMPILED.source), domain = source.domain, variables = source.tuple_variables;
const constants = source.constants, relationNames = Object.keys(source.relations).sort();
const relationSets = Object.fromEntries(relationNames.map(name => [name,new Set(source.relations[name].tuples.map(canonical))]));
const reserved = new Set(['true','false','not','and','or','implies','exists','forall']);
const identifier = (name,context) => { requireNative(typeof name === 'string' && /^[A-Za-z_][A-Za-z0-9_]*$/.test(name) && !reserved.has(name),context + ' must be an identifier and cannot be a formula keyword'); return name; };
const exactKeys = (value,expected,context) => requireNative(value && typeof value === 'object' && !Array.isArray(value) && equal(Object.keys(value).sort(),expected.slice().sort()),context + ' requires exactly ' + expected.join(', '));
const and = args => !args.length ? {op:'true'} : args.length === 1 ? args[0] : {op:'and',args};
const or = args => !args.length ? {op:'false'} : args.length === 1 ? args[0] : {op:'or',args};
function validateFormula(formula,scope=new Set(variables)) {
 requireNative(formula && typeof formula === 'object' && !Array.isArray(formula) && typeof formula.op === 'string','A formula AST requires a string op');
 const term = value => {
  requireNative(value && typeof value === 'object' && !Array.isArray(value) && Object.keys(value).length === 1,'A term must be {var: name} or {const: nativeName}');
  if (Object.hasOwn(value,'var')) requireNative(typeof value.var === 'string' && scope.has(value.var),'Unbound variable ' + JSON.stringify(value.var));
  else if (Object.hasOwn(value,'const')) requireNative(typeof value.const === 'string' && Object.hasOwn(constants,value.const),'Invented constant ' + JSON.stringify(value.const) + '; only genuine source.constants are permitted');
  else throw new Error('A term must use var or const; domain record IDs are not constant terms');
 };
 const op=formula.op;
 if(op==='true'||op==='false') exactKeys(formula,['op'],op);
 else if(op==='rel') {
  exactKeys(formula,['op','name','args'],'Relation formula');
  requireNative(typeof formula.name==='string' && Object.hasOwn(source.relations,formula.name),'Unknown native relation '+JSON.stringify(formula.name));
  requireNative(Array.isArray(formula.args) && formula.args.length===source.relations[formula.name].arity,'Wrong arity for relation '+formula.name);
  formula.args.forEach(term);
 } else if(op==='eq'||op==='neq') { exactKeys(formula,['op','left','right'],op); term(formula.left); term(formula.right); }
 else if(op==='not') {exactKeys(formula,['op','arg'],op);validateFormula(formula.arg,scope);}
 else if(op==='and'||op==='or') {exactKeys(formula,['op','args'],op);requireNative(Array.isArray(formula.args),op+' args must be a list');formula.args.forEach(arg=>validateFormula(arg,scope));}
 else if(op==='implies') {exactKeys(formula,['op','left','right'],op);validateFormula(formula.left,scope);validateFormula(formula.right,scope);}
 else if(op==='exists'||op==='forall') {exactKeys(formula,['op','var','body'],op);identifier(formula.var,'A bound variable');requireNative(!Object.hasOwn(constants,formula.var),'Bound variable '+JSON.stringify(formula.var)+' conflicts with a native constant');validateFormula(formula.body,new Set([...scope,formula.var]));}
 else throw new Error('Unknown formula operator '+JSON.stringify(op));
 return clone(formula);
}
function parseFormula(input) {
 if(typeof input==='boolean')return {op:input?'true':'false'};
 if(typeof input!=='string')return validateFormula(input);
 if(input.trimStart().startsWith('{')) {let ast;try{ast=JSON.parse(input);}catch(error){throw new Error('Invalid formula JSON: '+error.message);}return validateFormula(ast);}
 const tokens=[],pattern=/\s+|!=|->|[A-Za-z_][A-Za-z0-9_]*|[=(),.]|[¬∧∨→≠∃∀]/gy;
 const symbols={'¬':'not','∧':'and','∨':'or','→':'implies','->':'implies','≠':'!=','∃':'exists','∀':'forall'};
 let end=0,match;
 while(end<input.length) {pattern.lastIndex=end;match=pattern.exec(input);requireNative(Boolean(match),'Unexpected formula character at offset '+end+': '+JSON.stringify(input.slice(end,end+20)));end=pattern.lastIndex;if(!/^\s+$/.test(match[0]))tokens.push(Object.hasOwn(symbols,match[0])?symbols[match[0]]:match[0]);}
 requireNative(tokens.length,'The formula is empty');let pos=0;
 const peek=()=>tokens[pos];
 const take=token=>{const found=peek();requireNative(found!==undefined,'Expected '+(token||'a token')+', reached end of formula');requireNative(token===undefined||found===token,'Expected '+JSON.stringify(token)+', found '+JSON.stringify(found)+' at token '+pos);pos++;return found;};
 const term=(name,scope)=>{if(scope.has(name))return {var:name};if(Object.hasOwn(constants,name))return {const:name};throw new Error('Unknown term '+JSON.stringify(name)+'. Only tuple/bound variables and genuine source.constants are allowed; domain record IDs are not formula constants.');};
 const implication=scope=>{const left=disjunction(scope);if(peek()==='implies'){take();return {op:'implies',left,right:implication(scope)};}return left;};
 const disjunction=scope=>{const args=[conjunction(scope)];while(peek()==='or'){take();args.push(conjunction(scope));}return or(args);};
 const conjunction=scope=>{const args=[unary(scope)];while(peek()==='and'){take();args.push(unary(scope));}return and(args);};
 const unary=scope=>{
  const token=peek();
  if(token==='not'){take();return {op:'not',arg:unary(scope)};}
  if(token==='exists'||token==='forall') {const op=take(),names=[];while(true){const name=identifier(take(),'A bound variable');requireNative(!Object.hasOwn(constants,name),'Bound variable '+JSON.stringify(name)+' conflicts with a native constant');requireNative(!names.includes(name),'Repeated variable '+name+' in one quantifier list');names.push(name);if(peek()!==',')break;take();}take('.');let body=implication(new Set([...scope,...names]));for(let i=names.length-1;i>=0;i--)body={op,var:names[i],body};return body;}
  if(token==='('){take();const result=implication(scope);take(')');return result;}
  if(token==='true'||token==='false')return {op:take()};
  const name=take();
  if(peek()==='('){take();const args=[];if(peek()!==')'){while(true){args.push(term(take(),scope));if(peek()!==',')break;take();}}take(')');return {op:'rel',name,args};}
  const left=term(name,scope),symbol=take();requireNative(symbol==='='||symbol==='!=','Expected = or != after term '+JSON.stringify(name)+', found '+JSON.stringify(symbol));return {op:symbol==='='?'eq':'neq',left,right:term(take(),scope)};
 };
 const result=implication(new Set(variables));requireNative(pos===tokens.length,'Unexpected token '+JSON.stringify(peek())+' after the formula');return validateFormula(result);
}
function formulaText(f) {
 const t=value=>Object.hasOwn(value,'var')?value.var:value.const;
 if(f.op==='true'||f.op==='false')return f.op;
 if(f.op==='rel')return f.name+'('+f.args.map(t).join(', ')+')';
 if(f.op==='eq'||f.op==='neq')return t(f.left)+(f.op==='eq'?' = ':' != ')+t(f.right);
 if(f.op==='not')return 'not ('+formulaText(f.arg)+')';
 if(f.op==='and'||f.op==='or')return !f.args.length?(f.op==='and'?'true':'false'):'('+f.args.map(formulaText).join(' '+f.op+' ')+')';
 if(f.op==='implies')return '('+formulaText(f.left)+' implies '+formulaText(f.right)+')';
 return '('+f.op+' '+f.var+'. '+formulaText(f.body)+')';
}
function evaluateAst(f,env,trace=false) {
 const op=f.op,t=value=>Object.hasOwn(value,'var')?env[value.var]:constants[value.const];let truth,record={op};
 if(op==='true'||op==='false')truth=op==='true';
 else if(op==='rel'){const args=f.args.map(t);truth=relationSets[f.name].has(canonical(args));record.name=f.name;record.arguments=args;}
 else if(op==='eq'||op==='neq'){const left=t(f.left),right=t(f.right);truth=(left===right)===(op==='eq');record.left=left;record.right=right;}
 else if(op==='exists'||op==='forall') {
  if(trace){const instances=domain.map(value=>({value,evaluation:evaluateAst(f.body,{...env,[f.var]:value},true)}));truth=op==='exists'?instances.some(row=>row.evaluation.truth):instances.every(row=>row.evaluation.truth);record.variable=f.var;record.instances=instances;}
  else truth=op==='exists'?domain.some(value=>evaluateAst(f.body,{...env,[f.var]:value})):domain.every(value=>evaluateAst(f.body,{...env,[f.var]:value}));
 }else {
  const operands=op==='not'?[f.arg]:op==='implies'?[f.left,f.right]:f.args;
  if(!trace){if(op==='and')return operands.every(arg=>evaluateAst(arg,env));if(op==='or')return operands.some(arg=>evaluateAst(arg,env));if(op==='implies')return !evaluateAst(f.left,env)||evaluateAst(f.right,env);return !evaluateAst(f.arg,env);}
  const evaluations=operands.map(arg=>evaluateAst(arg,env,true)),results=evaluations.map(row=>row.truth);record.operands=evaluations;truth=op==='not'?!results[0]:op==='implies'?!results[0]||results[1]:op==='and'?results.every(Boolean):results.some(Boolean);
 }
 return trace?{...record,truth:Boolean(truth)}:Boolean(truth);
}
const environment=values=>Object.fromEntries(variables.map((name,index)=>[name,values[index]]));
function evaluateFormula(input,values,trace=false) {requireNative(Array.isArray(values)&&values.length===variables.length&&values.every(value=>domain.includes(value)),'Evaluation needs one domain value for each tuple variable');return evaluateAst(parseFormula(input),environment(values),trace);}
function* tuples(arity,prefix=[]) {if(!arity){yield prefix;return;}for(const value of domain)yield*tuples(arity-1,[...prefix,value]);}
function unionFormula(mask) {mask=BigInt(mask);requireNative(mask>=0n&&mask<(1n<<BigInt(COMPILED.orbits.length)),'Union mask is outside the generated orbit family');return or(COMPILED.orbits.filter(orbit=>mask&(1n<<BigInt(orbit.index))).map(orbit=>clone(orbit.formula)));}
function* allNativeTests() {for(let mask=0n;mask<(1n<<BigInt(COMPILED.orbits.length));mask++){const formula=unionFormula(mask);yield {mask:String(mask),formula,text:formulaText(formula),tuple_ids:COMPILED.legal_tuples.filter(row=>mask&(1n<<BigInt(row.orbit.slice(1)))).map(row=>row.id)};}}
function forcedReport(retained) {
 const active=[...new Set(retained.map(row=>Number(row.orbit.slice(1))))].sort((a,b)=>a-b),k=COMPILED.orbits.length;
 const liveMask=active.reduce((mask,index)=>mask|(1n<<BigInt(index)),0n),count=1n<<BigInt(k-active.length),total=1n<<BigInt(k);
 return {compatible_count:retained.length,incompatible:!retained.length,vacuous_consequence:!retained.length,live_orbits:active.map(i=>'o'+i),live_mask:String(liveMask),basis:COMPILED.orbits.map(orbit=>({orbit:orbit.id,forced_true:retained.every(row=>row.orbit===orbit.id),forced_false:retained.every(row=>row.orbit!==orbit.id)})),all_generated_predicates:{encoding:'Every integer mask in [0, 2^orbit_count) denotes the disjunction of its selected full-diagram orbit formulas.',orbit_count:k,total:String(total),forced_true:{mask_condition:'(mask & live_mask) == live_mask',count:String(count)},forced_false:{mask_condition:'(mask & live_mask) == 0',count:String(count)},both_true_and_false:{count:String(!retained.length?total:0n)},undetermined:{count:String(!retained.length?0n:total-2n*count)}}};
}
function createSession() {
 let retained=clone(COMPILED.legal_tuples),assertions=[],revision=0,events=[],pending=null;
 const state=()=>clone({revision,C:retained,assertions,forced:forcedReport(retained),preview:pending});
 const event=value=>{const result={event_index:events.length,source:clone(source),...clone(value)};events.push(result);return clone(result);};
 const candidate=input=>{const ast=parseFormula(input);return {input:clone(input),ast,text:formulaText(ast)};};
 const evaluateCandidate=value=>{
  const truth=COMPILED.legal_tuples.map(row=>({tuple:clone(row),truth:evaluateAst(value.ast,environment(row.values))}));
  const trueIds=new Set(truth.filter(row=>row.truth).map(row=>row.tuple.id)),beforeIds=new Set(retained.map(row=>row.id));
  const after=retained.filter(row=>trueIds.has(row.id)).map(clone);
  const evidence=after.length?null:{kind:'exhaustive-finite-incompatibility',claim:'No legal native tuple satisfies every retained assertion together with the candidate.',legal_tuple_count:COMPILED.legal_tuples.length,rows:truth.map(row=>({tuple:clone(row.tuple),retained_assertion_truths:assertions.map(assertion=>evaluateAst(assertion.ast,environment(row.tuple.values))),candidate_truth:row.truth,compatible_before:beforeIds.has(row.tuple.id),compatible_after:false}))};
  return {candidate:value,before:clone(retained),after,truth_evaluation:truth,forced_before:forcedReport(retained),forced_after:forcedReport(after),incompatibility_witness:evidence,candidate_consequence_before:{forced_true:truth.filter(row=>beforeIds.has(row.tuple.id)).every(row=>row.truth),forced_false:truth.filter(row=>beforeIds.has(row.tuple.id)).every(row=>!row.truth)}};
 };
 const preview=(input,expectedRevision=null)=>{
  requireNative(expectedRevision===null||Number.isSafeInteger(expectedRevision)&&expectedRevision>=0,'expected_revision must be null or a nonnegative safe integer');
  if(expectedRevision!==null&&expectedRevision!==revision)return event({kind:'refused',reason:'stale-revision',action:'preview',input,expected_revision:expectedRevision,revision,before:retained,after:retained,ok:false});
  const evaluation=evaluateCandidate(candidate(input));pending={preview_event_index:events.length,revision,...evaluation};
  return event({kind:'preview',ok:true,expected_revision:expectedRevision,revision,asserted_before:assertions,...evaluation});
 };
 const commit=(expectedRevision=null)=>{
  requireNative(expectedRevision===null||Number.isSafeInteger(expectedRevision)&&expectedRevision>=0,'expected_revision must be null or a nonnegative safe integer');
  if(expectedRevision!==null&&expectedRevision!==revision)return event({kind:'refused',reason:'stale-revision',action:'commit',expected_revision:expectedRevision,revision,before:retained,after:retained,ok:false});
  if(!pending)return event({kind:'refused',reason:'no-preview',action:'commit',expected_revision:expectedRevision,revision,before:retained,after:retained,ok:false});
  requireNative(pending.revision===revision&&equal(pending.before,retained),'The preview is not bound to the actual current family');
  const evaluation=evaluateCandidate(pending.candidate),comparison=clone(pending);delete comparison.preview_event_index;delete comparison.revision;
  requireNative(equal(evaluation,comparison),'Candidate truth changed between preview and commit');
  const assertedBefore=clone(assertions),revisionBefore=revision,previewEvent=pending.preview_event_index;
  assertions.push(clone(pending.candidate));retained=clone(evaluation.after);revision++;pending=null;
  return event({kind:'commit',ok:true,expected_revision:expectedRevision,revision_before:revisionBefore,revision_after:revision,preview_event_index:previewEvent,asserted_before:assertedBefore,asserted_after:assertions,...evaluation});
 };
 const cancel=()=>{const previous=pending?pending.preview_event_index:null;pending=null;return event({kind:'cancel-preview',revision,cancelled_preview_event_index:previous,before:retained,after:retained,ok:true});};
 const exportWitness=()=>({format:COMPILED.format+'-witness',source:clone(source),source_sha256:COMPILED.source_sha256,compiled:clone(COMPILED),initial_C:clone(COMPILED.legal_tuples),events:clone(events),current:state()});
 return {state,preview,commit,cancel,exportWitness,evaluateCandidate};
}
const session=createSession();
function replayWitness(witness) {
 requireNative(witness.format===COMPILED.format+'-witness','Unsupported witness format');requireNative(equal(witness.source,source)&&witness.source_sha256===COMPILED.source_sha256&&equal(witness.compiled,COMPILED),'Witness belongs to a different native source or derivation');requireNative(equal(witness.initial_C,COMPILED.legal_tuples),'Initial family discards or invents a legal tuple');
 const replay=createSession();
 witness.events.forEach((expected,index)=>{requireNative(equal(expected.source,source),'Event '+index+' changes the native source');let actual;if(expected.kind==='preview')actual=replay.preview(expected.candidate.input,expected.expected_revision);else if(expected.kind==='commit')actual=replay.commit(expected.expected_revision);else if(expected.kind==='cancel-preview')actual=replay.cancel();else if(expected.kind==='refused'&&expected.action==='preview')actual=replay.preview(expected.input,expected.expected_revision);else if(expected.kind==='refused'&&expected.action==='commit')actual=replay.commit(expected.expected_revision);else throw new Error('Unknown witness event at '+index);requireNative(equal(actual,expected),'Witness event '+index+' differs from exact replay');});
 requireNative(equal(replay.state(),witness.current),'Exported final state differs from native replay');return {status:'PASS',source_sha256:COMPILED.source_sha256,events:witness.events.length,commits:replay.state().revision,compatible_count:replay.state().C.length,incompatible:!replay.state().C.length};
}
const $=id=>document.getElementById(id),element=(tag,text,attrs={})=>{const node=document.createElement(tag);if(text!==undefined)node.textContent=text;for(const[name,value]of Object.entries(attrs))node.setAttribute(name,String(value));return node;};
const svgElement=(tag,attrs={},text)=>{const node=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const[name,value]of Object.entries(attrs))node.setAttribute(name,String(value));if(text!==undefined)node.textContent=text;return node;};
const label=id=>Object.hasOwn(source.display_labels,id)?source.display_labels[id]:id;
const tupleLabel=row=>'('+row.values.map(label).join(', ')+')';
let inspected=null,message='Enter a native formula. No assertion or completion has been selected.',selectedOrbits=new Set();
function drawNative() {
 $('nativeName').textContent=source.name;$('nativeDescription').textContent=source.description;
 $('nativeLaw').textContent=formulaText(source.legality);$('nativeLaw').setAttribute('data-legality',JSON.stringify(source.legality));$('nativeLaw').setAttribute('data-tuple-variables',JSON.stringify(variables));
 $('nativeSignature').textContent='Variables: '+(variables.join(', ')||'(empty tuple)')+' · Constants: '+(Object.entries(constants).map(([name,value])=>name+' = '+label(value)).join(', ')||'none')+' · Relations: '+(relationNames.map(name=>name+'/'+source.relations[name].arity).join(', ')||'none');
 const graph=$('nativeGraph');graph.replaceChildren();graph.setAttribute('viewBox','0 0 760 410');
 const defs=svgElement('defs'),marker=svgElement('marker',{id:'nativeArrow',viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:5,markerHeight:5,orient:'auto-start-reverse'});marker.append(svgElement('path',{d:'M 0 0 L 10 5 L 0 10 z',fill:'#64748b'}));defs.append(marker);graph.append(defs);
 const locations=Object.fromEntries(domain.map((id,index)=>{const angle=-Math.PI/2+index*2*Math.PI/Math.max(1,domain.length);return[id,{x:380+155*Math.cos(angle),y:205+150*Math.sin(angle)}];}));
 const palette=['#5572a0','#9d5687','#a57031','#527d65','#7063a4'];
 relationNames.forEach((name,relationIndex)=>{const relation=source.relations[name];if(relation.arity!==2)return;relation.tuples.forEach(fact=>{const [a,b]=fact,A=locations[a],B=locations[b],color=palette[relationIndex%palette.length];if(a===b){graph.append(svgElement('path',{d:`M ${A.x-12} ${A.y-22} C ${A.x-65} ${A.y-85}, ${A.x+65} ${A.y-85}, ${A.x+12} ${A.y-22}`,stroke:color,'stroke-width':2,fill:'none','marker-end':'url(#nativeArrow)'}));return;}const dx=B.x-A.x,dy=B.y-A.y,length=Math.hypot(dx,dy),nx=-dy/length,ny=dx/length,offset=source.relations[name].tuples.some(row=>row[0]===b&&row[1]===a)?6:0,x1=A.x+dx/length*27+nx*offset,y1=A.y+dy/length*27+ny*offset,x2=B.x-dx/length*30+nx*offset,y2=B.y-dy/length*30+ny*offset;graph.append(svgElement('line',{x1,y1,x2,y2,stroke:color,'stroke-width':2,'marker-end':'url(#nativeArrow)'}));if(!source.relations[name].tuples.some(row=>row[0]===b&&row[1]===a)||domain.indexOf(a)<domain.indexOf(b))graph.append(svgElement('text',{x:(A.x+B.x)/2+nx*14,y:(A.y+B.y)/2+ny*14,'text-anchor':'middle','font-size':12,fill:color},name));});});
 domain.forEach((id,index)=>{const at=locations[id],names=Object.entries(constants).filter(([,value])=>value===id).map(([name])=>name),node=svgElement('g',{'data-native-record':id,'data-domain-index':index,'data-constants':JSON.stringify(names),'data-label-defined':Object.hasOwn(source.display_labels,id)?'true':'false','data-display-label':label(id)});node.append(svgElement('circle',{cx:at.x,cy:at.y,r:26,fill:names.length?'#dfecfd':'#ffffff',stroke:names.length?'#294c8a':'#8292a7','stroke-width':names.length?3:1.5}));node.append(svgElement('text',{x:at.x,y:at.y+5,'text-anchor':'middle','font-size':15,'font-weight':700,fill:'#21334d'},label(id)));if(names.length)node.append(svgElement('text',{x:at.x,y:at.y+44,'text-anchor':'middle','font-size':13,fill:'#294c8a'},names.join(', ')));graph.append(node);});
 if(!domain.length)graph.append(svgElement('text',{x:380,y:205,'text-anchor':'middle'},'The native domain is empty.'));
 const facts=$('nativeFacts');facts.replaceChildren();
 relationNames.forEach(name=>{const relation=source.relations[name],group=element('section',undefined,{'data-native-relation':name,'data-arity':relation.arity,class:'relationFacts'});group.append(element('h4',name+' / arity '+relation.arity+' / '+relation.tuples.length+' positive facts'));const list=element('div',undefined,{class:'factList'});relation.tuples.forEach(fact=>list.append(element('code',name+'('+fact.map(label).join(', ')+')',{'data-fact':JSON.stringify(fact)})));if(!relation.tuples.length)list.append(element('span','No positive facts.'));group.append(list);facts.append(group);});
 $('nativeDiagramNote').textContent='Each native domain record is drawn once. Arrows draw every positive binary fact; the exact fact list below also displays every other relation arity. All unlisted relation tuples are false. Drawn positions and domain record labels introduce no native order, orientation, or constants.';
 $('sourceJSON').textContent=JSON.stringify(source,null,2);
 $('derivationCounts').textContent=COMPILED.legal_tuples.length+' legal tuples · '+COMPILED.automorphisms.length+' automorphisms fixing all constants · '+COMPILED.orbits.length+' tuple orbits · '+COMPILED.native_test_family.number_of_distinct_truth_sets+' definable truth sets';
 $('automorphismJSON').textContent=JSON.stringify(COMPILED.automorphisms.map(a=>({id:a.id,mapping:Object.fromEntries(domain.map((value,index)=>[value,a.images[index]]))})),null,2);
}
function readNativeFromDiagram() {
 const nodes=Array.from($('nativeGraph').querySelectorAll('[data-native-record]')).sort((a,b)=>Number(a.getAttribute('data-domain-index'))-Number(b.getAttribute('data-domain-index'))),readDomain=nodes.map(node=>node.getAttribute('data-native-record')),readConstants=Object.create(null),displayLabels=Object.create(null);
 nodes.forEach(node=>{const id=node.getAttribute('data-native-record');JSON.parse(node.getAttribute('data-constants')).forEach(name=>readConstants[name]=id);if(node.getAttribute('data-label-defined')==='true')displayLabels[id]=node.getAttribute('data-display-label');});
 const relations=Object.create(null);Array.from($('nativeFacts').querySelectorAll('[data-native-relation]')).forEach(group=>{relations[group.getAttribute('data-native-relation')]={arity:Number(group.getAttribute('data-arity')),tuples:Array.from(group.querySelectorAll('[data-fact]')).map(node=>JSON.parse(node.getAttribute('data-fact')))};});
 return {name:$('nativeName').textContent,description:$('nativeDescription').textContent,domain:readDomain,relations,constants:readConstants,tuple_variables:JSON.parse($('nativeLaw').getAttribute('data-tuple-variables')),legality:JSON.parse($('nativeLaw').getAttribute('data-legality')),display_labels:displayLabels};
}
function nativeReadback() {
 return {source:readNativeFromDiagram(),revision:Number($('nativeState').getAttribute('data-revision')),C:Array.from($('tupleGrid').querySelectorAll('[data-status="retained"]')).map(node=>JSON.parse(node.getAttribute('data-native-tuple'))),assertions:Array.from($('assertedList').querySelectorAll('[data-native-assertion]')).map(node=>JSON.parse(node.getAttribute('data-native-assertion')))};
}
function render() {
 const state=session.state(),beforeIds=new Set(state.C.map(row=>row.id)),afterIds=state.preview?new Set(state.preview.after.map(row=>row.id)):null;
 $('nativeState').setAttribute('data-revision',state.revision);$('revision').textContent='Revision '+state.revision;
 $('compatibleCount').textContent=String(state.C.length);$('legalCount').textContent=String(COMPILED.legal_tuples.length);$('assertionCount').textContent=String(state.assertions.length);
 $('compatibilityLabel').textContent=state.C.length?'compatible native tuples':'no lawful realization';
 $('emptyNotice').textContent=state.C.length?'Every currently compatible tuple remains available.':'This retained assertion context is incompatible. It is not a native realization. Universal consequence is vacuous: every formula and its negation follow.';
 $('emptyNotice').className=state.C.length?'notice':'notice incompatible';
 $('message').textContent=message;
 $('commitAssertion').disabled=!state.preview;$('cancelPreview').disabled=!state.preview;
 $('commitAssertion').textContent=state.preview&&!state.preview.after.length?'Commit incompatible assertions':'Commit assertion';
 $('previewSummary').textContent=state.preview?state.preview.before.length+' → '+state.preview.after.length+' compatible tuples on commit. '+(!state.preview.after.length?'The candidate leaves no lawful realization; committing retains this incompatibility as information.':'Every surviving tuple will be retained.'):'Preview has no effect on the retained assertions or compatible family.';
 const grid=$('tupleGrid');grid.replaceChildren();
 COMPILED.legal_tuples.forEach(row=>{const retained=beforeIds.has(row.id),removing=Boolean(state.preview)&&retained&&!afterIds.has(row.id),status=retained?'retained':'excluded';const card=element('button',undefined,{type:'button',class:'tuple '+status+(removing?' proposed-exclusion':''), 'data-tuple-id':row.id,'data-native-tuple':JSON.stringify(row),'data-status':status,'data-preview-status':state.preview?(afterIds.has(row.id)?'retained':'excluded'):'none','aria-label':'Inspect '+tupleLabel(row)+'; '+status});card.append(element('span',tupleLabel(row),{class:'tupleValues'}),element('span',variables.map((name,index)=>name+' = '+label(row.values[index])).join(' · '),{class:'tupleRoles'}),element('span',row.id+' · '+row.orbit+' · '+(removing?'excluded by preview':status),{class:'tupleStatus'}));card.addEventListener('click',()=>inspectTuple(row.id));grid.append(card);});
 if(!COMPILED.legal_tuples.length)grid.append(element('p','The legality formula has no native tuple.'));
 const asserted=$('assertedList');asserted.replaceChildren();state.assertions.forEach((assertion,index)=>asserted.append(element('li',(index+1)+'. '+assertion.text,{'data-native-assertion':JSON.stringify(assertion)})));if(!state.assertions.length)asserted.append(element('li','No retained assertions; C is the entire lawful family.'));
 const basis=$('orbitBasis');basis.replaceChildren();
 COMPILED.orbits.forEach(orbit=>{const status=state.forced.basis[orbit.index],card=element('section',undefined,{class:'orbitCard','data-orbit':orbit.id});const heading=element('div',undefined,{class:'orbitHeading'});const select=element('input',undefined,{type:'checkbox','aria-label':'Include '+orbit.id+' in generated union','data-union-orbit':orbit.id});select.checked=selectedOrbits.has(orbit.index);select.addEventListener('change',()=>{if(select.checked)selectedOrbits.add(orbit.index);else selectedOrbits.delete(orbit.index);$('unionSummary').textContent=selectedOrbits.size+' orbits selected; preview asserts their native disjunction.';});heading.append(select,element('strong',orbit.id+' · '+orbit.tuple_ids.length+' distinct tuple'+(orbit.tuple_ids.length===1?'':'s')));card.append(heading,element('p',status.forced_true&&status.forced_false?'Both true and false are forced (vacuously).':status.forced_true?'Forced true.':status.forced_false?'Forced false.':'Undetermined.',{class:'orbitStatus'}),element('p',orbit.tuple_ids.map(id=>tupleLabel(COMPILED.legal_tuples.find(row=>row.id===id))).join('  '),{class:'orbitMembers'}));const ask=element('button','Preview this native orbit',{type:'button','data-preview-orbit':orbit.id,class:'secondary'});ask.addEventListener('click',()=>{$('formulaInput').value=orbit.text;previewFormula(orbit.text);});const details=element('details'),summary=element('summary','Full native first-order definition');details.append(summary,element('pre',orbit.text));card.append(ask,details);basis.append(card);});
 const family=state.forced.all_generated_predicates;
 $('forcedSummary').textContent=family.forced_true.count+' generated predicates forced true; '+family.forced_false.count+' forced false; '+family.both_true_and_false.count+' both; '+family.undetermined.count+' undetermined. Every generated predicate is a union of the displayed native orbits.';
 $('forcedJSON').textContent=JSON.stringify(state.forced,null,2);
 const truth=$('truthRows');truth.replaceChildren();if(state.preview){state.preview.truth_evaluation.forEach(result=>{const row=element('tr');[result.tuple.id,tupleLabel(result.tuple),result.truth?'true':'false',beforeIds.has(result.tuple.id)?'retained':'excluded',afterIds.has(result.tuple.id)?'retained':'excluded'].forEach(text=>row.append(element('td',text)));truth.append(row);});$('candidateConsequence').textContent='Before commit: candidate is '+(state.preview.candidate_consequence_before.forced_true?'forced true':'not forced true')+' and '+(state.preview.candidate_consequence_before.forced_false?'forced false':'not forced false')+'.';$('incompatibilityJSON').textContent=state.preview.incompatibility_witness?JSON.stringify(state.preview.incompatibility_witness,null,2):'The preview has a nonempty compatible family.';}else{$('candidateConsequence').textContent='No active candidate.';$('incompatibilityJSON').textContent='Preview an assertion to see its finite incompatibility witness, if any.';}
 if(inspected){const row=COMPILED.legal_tuples.find(item=>item.id===inspected);$('inspection').textContent=JSON.stringify({tuple:row,status:beforeIds.has(row.id)?'retained':'excluded',legality:evaluateFormula(source.legality,row.values),assertion_truths:state.assertions.map(assertion=>({formula:assertion.text,truth:evaluateAst(assertion.ast,environment(row.values))})),candidate:state.preview?{formula:state.preview.candidate.text,truth:evaluateAst(state.preview.candidate.ast,environment(row.values))}:null},null,2);}
 $('historyJSON').textContent=JSON.stringify(session.exportWitness().events,null,2);
 $('nativeReadback').textContent=JSON.stringify(nativeReadback(),null,2);
}
function guarded(action) {try{return action();}catch(error){message=error.message;$('message').textContent=message;return {ok:false,reason:'invalid-formula-or-state',message};}}
function previewFormula(input=$('formulaInput').value,expectedRevision=null) {return guarded(()=>{const result=session.preview(input,expectedRevision);message=result.ok?'Preview evaluated on every legal native tuple. The retained context has not changed.':'Preview refused: '+result.reason;render();return result;});}
function commitPreview(expectedRevision=null) {return guarded(()=>{const result=session.commit(expectedRevision);message=result.ok?'Assertion retained at revision '+result.revision_after+'. '+result.after.length+' compatible native tuples remain.':'Commit refused: '+result.reason;render();return result;});}
function cancelPreview() {const result=session.cancel();message='Preview cancelled. The retained assertions and compatible tuples are unchanged.';render();return result;}
function inspectTuple(id) {requireNative(COMPILED.legal_tuples.some(row=>row.id===id),'Unknown native tuple record');inspected=id;render();return clone(COMPILED.legal_tuples.find(row=>row.id===id));}
function exportWitness() {const witness=session.exportWitness(),readback=nativeReadback();requireNative(equal(readback,{source,revision:witness.current.revision,C:witness.current.C,assertions:witness.current.assertions}),'Native figure readback differs from its current state');return witness;}
function exportDownload() {const witness=exportWitness(),content=JSON.stringify(witness,null,2)+'\n';$('exportJSON').textContent=content;const url=URL.createObjectURL(new Blob([content],{type:'application/json'}));const anchor=element('a',undefined,{href:url,download:'native-assertion-witness.json'});anchor.click();setTimeout(()=>URL.revokeObjectURL(url),0);message='Exported the native source, exact compatible families, retained assertions, and replayable events.';$('message').textContent=message;return witness;}
function verifyNativeDerivation() {
 const legal=[...tuples(variables.length)].filter(values=>evaluateAst(source.legality,environment(values)));
 requireNative(equal(legal,COMPILED.legal_tuples.map(row=>row.values)),'Compiled legal family differs from native legality');
 const validPermutations=[];
 const permute=function*(rest,prefix=[]){if(!rest.length){yield prefix;return;}for(let i=0;i<rest.length;i++)yield*permute([...rest.slice(0,i),...rest.slice(i+1)],[...prefix,rest[i]]);};
 for(const images of permute(domain)){const map=Object.fromEntries(domain.map((value,index)=>[value,images[index]]));if(!Object.values(constants).every(value=>map[value]===value))continue;if(relationNames.every(name=>source.relations[name].tuples.every(fact=>relationSets[name].has(canonical(fact.map(value=>map[value]))))))validPermutations.push(images);}
 requireNative(equal(validPermutations,COMPILED.automorphisms.map(row=>row.images)),'Compiled automorphisms differ from exhaustive native bijections');
 COMPILED.orbits.forEach(orbit=>{const nativeImages=new Set(validPermutations.map(images=>canonical(orbit.representative.map(value=>images[domain.indexOf(value)]))));const ids=COMPILED.legal_tuples.filter(row=>nativeImages.has(canonical(row.values))).map(row=>row.id);requireNative(equal(ids,orbit.tuple_ids),'Tuple orbit differs from native automorphism action');requireNative(equal(parseFormula(orbit.text),orbit.formula),'Orbit formula does not round-trip');});
 requireNative(equal(readNativeFromDiagram(),source),'Native relation diagram inverse differs from the source');
 return {status:'PASS',legal_tuples:legal.length,automorphisms:validPermutations.length,orbits:COMPILED.orbits.length,formula_truth_verification:'Use finite_native.py verify to evaluate all full-diagram formulas and all unions.'};
}
drawNative();
$('previewFormula').addEventListener('click',()=>previewFormula());
$('commitAssertion').addEventListener('click',()=>commitPreview());
$('cancelPreview').addEventListener('click',cancelPreview);
$('formulaInput').addEventListener('input',()=>{if(session.state().preview)cancelPreview();});
$('previewUnion').addEventListener('click',()=>{let mask=0n;selectedOrbits.forEach(index=>mask|=1n<<BigInt(index));const formula=unionFormula(mask);$('formulaInput').value=formulaText(formula);previewFormula(formula);});
$('exportWitness').addEventListener('click',()=>guarded(exportDownload));
$('verifyReplay').addEventListener('click',()=>guarded(()=>{const result=replayWitness(exportWitness());message='Exact native replay passed for '+result.events+' events and '+result.commits+' commits.';$('message').textContent=message;return result;}));
$('verifyDiagram').addEventListener('click',()=>guarded(()=>{const result=verifyNativeDerivation();message='Native inverse, all legal tuples, all automorphisms, and all orbit memberships verified.';$('message').textContent=message;return result;}));
$('unionSummary').textContent='0 orbits selected; the empty generated union is false.';
render();
const api={source:clone(source),compiled:clone(COMPILED),parseFormula,formulaText,evaluateFormula,unionFormula,allNativeTests,forcedReport,getState:()=>session.state(),previewFormula,commitPreview,cancelPreview,inspectTuple,exportWitness,replayWitness,nativeReadback,readNativeFromDiagram,verifyNativeDerivation,render};
window.Q188=api;window.Q188Native=api;
})();
