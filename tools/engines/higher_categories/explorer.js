(function (root, factory) {
  'use strict';
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Q79 = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  function gcd(a,b){a=a<0n?-a:a;b=b<0n?-b:b;while(b){const c=a%b;a=b;b=c;}return a;}
  function norm(n,d){if(d===0n)throw new Error('zero rational denominator');if(d<0n){n=-n;d=-d;}const g=gcd(n,d);return [n/g,d/g];}
  function rational(x){
    if(Array.isArray(x)&&x.length===2&&typeof x[0]==='bigint'&&typeof x[1]==='bigint')return norm(x[0],x[1]);
    if(typeof x==='number'&&!Number.isSafeInteger(x))throw new Error('use an exact rational string, not a floating point number');
    if(typeof x!=='string'&&typeof x!=='number'&&typeof x!=='bigint')throw new Error('invalid rational');
    const s=String(x);
    if(/^[+-]?\d+\/[+-]?\d+$/.test(s)){const a=s.split('/');return norm(BigInt(a[0]),BigInt(a[1]));}
    if(/^[+-]?\d+$/.test(s))return [BigInt(s),1n];
    if(/^[+-]?\d+\.\d+$/.test(s)){const a=s.split('.'),d=10n**BigInt(a[1].length),negative=a[0].startsWith('-');return norm(BigInt(a[0])*d+(negative?-1n:1n)*BigInt(a[1]),d);}
    throw new Error('invalid rational: '+s);
  }
  function rationalString(a){a=rational(a);return a[1]===1n?String(a[0]):String(a[0])+'/'+String(a[1]);}
  function add(a,b){return norm(a[0]*b[1]+b[0]*a[1],a[1]*b[1]);}
  function subtract(a,b){return norm(a[0]*b[1]-b[0]*a[1],a[1]*b[1]);}
  function multiply(a,b){return norm(a[0]*b[0],a[1]*b[1]);}
  function divide(a,b){return norm(a[0]*b[1],a[1]*b[0]);}
  function compare(a,b){const n=a[0]*b[1]-b[0]*a[1];return n<0n?-1:n>0n?1:0;}
  function number(x){const a=rational(x);return Number(a[0])/Number(a[1]);}
  function squaredDistance(a,b){if(a.length!==2||b.length!==2)throw new Error('two pointer coordinates required');let s=[0n,1n];for(let i=0;i<2;i++){const d=subtract(rational(a[i]),rational(b[i]));s=add(s,multiply(d,d));}return s;}
  function nearest(targets,point){
    if(!Array.isArray(point)||point.length!==2)throw new Error('two pointer coordinates required');point.forEach(rational);
    let best=null,distance=null,tied=false;
    for(const t of targets){const d=squaredDistance(t.anchor,point);const c=distance===null?-1:compare(d,distance);if(c<0){best=t;distance=d;tied=false;}else if(c===0)tied=true;}
    return best&&!tied?{move:best.move,target:best.target,distance2:rationalString(distance)}:null;
  }

  function indexJob(job){
    if(!job||!Array.isArray(job.states)||!job.states.length||!Array.isArray(job.moves)||!Array.isArray(job.faces))throw new Error('invalid finite movie graph');
    const states=new Map(),moves=new Map(),outgoing=new Map();
    for(const s of job.states){if(states.has(s.id))throw new Error('duplicate state id');states.set(s.id,s);outgoing.set(s.id,[]);}
    for(const m of job.moves){if(moves.has(m.id)||!states.has(m.source)||!states.has(m.target))throw new Error('invalid move boundary');moves.set(m.id,m);outgoing.get(m.source).push(m);}
    return {states,moves,outgoing};
  }
  function pathStates(job,path,start){
    const ix=indexJob(job);if(!Array.isArray(path))throw new Error('movie path must be a list');
    if(!path.length){const id=start===undefined?job.states[0].id:start;if(!ix.states.has(id))throw new Error('invalid empty movie boundary');return [id];}
    const first=ix.moves.get(path[0]);if(!first)throw new Error('unknown move');
    let current=start===undefined?first.source:start;const states=[current];
    for(const id of path){const m=ix.moves.get(id);if(!m||m.source!==current)throw new Error('noncomposable movie step '+id);current=m.target;states.push(current);}
    return states;
  }
  function currentJob(s){return s.certificates[s.world].jobs[s.job];}
  function sourceJob(s){const c=s.certificates[s.world];return c.request.jobs.find(j=>j.id===currentJob(s).id)||{};}
  function currentState(s){const state=currentJob(s).states.find(t=>t.id===s.movie[s.cursor]);if(!state)throw new Error('unknown current state');return state;}
  function createSession(certificates){if(!Array.isArray(certificates)||!certificates.length)throw new Error('no certificates');const s={certificates,world:0,job:0,movie:[],path:[],cursor:0,face:null,route:0,rotation:25,message:''};selectJob(s,0,0);return s;}
  function setPath(s,path,start){const movie=pathStates(currentJob(s),path,start);s.path=path.slice();s.movie=movie;s.cursor=0;return s;}
  function defaultPath(job){
    const ix=indexJob(job),start=job.states[0].id;
    const queue=[start],seen=new Set(queue),paths=new Map([[start,[]]]);let far=start;
    for(let k=0;k<queue.length;k++){const at=queue[k];far=at;for(const m of ix.outgoing.get(at)){if(!seen.has(m.target)){seen.add(m.target);queue.push(m.target);paths.set(m.target,paths.get(at).concat(m.id));}}}
    return paths.get(far);
  }
  function selectJob(s,world,job){
    if(!Number.isInteger(world)||!Number.isInteger(job)||!s.certificates[world]||!s.certificates[world].jobs[job])throw new Error('unknown calculus');
    s.world=world;s.job=job;s.face=null;s.route=0;s.message='';indexJob(currentJob(s));setPath(s,defaultPath(currentJob(s)));const cell=currentJob(s).geometry&&currentJob(s).geometry.rank3_cell;if(cell&&cell.basis==='E3_generator')s.message='Declared rank-3 E3 generator: two '+cell.disks[0].length+'-face disks with common rim '+cell.boundary.join(' → ')+'. Facet lists appear with the claims.';return s;
  }
  function reset(s){s.face=null;s.route=0;setPath(s,defaultPath(currentJob(s)));s.message='Movie reset.';return s;}
  function inspectState(s,id){if(!indexJob(currentJob(s)).states.has(id))throw new Error('unknown state');s.face=null;setPath(s,[],id);s.message='Inspecting '+id+'. Select an outgoing move to extend a movie.';return s;}
  function advance(s,id){
    const m=indexJob(currentJob(s)).moves.get(id);if(!m||m.source!==currentState(s).id)throw new Error('move is not legal at the current frame');
    s.movie=s.movie.slice(0,s.cursor+1).concat(m.target);s.path=s.path.slice(0,s.cursor).concat(id);s.cursor+=1;s.message=m.rule+' · '+m.source+' → '+m.target;return s;
  }
  function scrub(s,index){if(!Number.isInteger(index)||index<0||index>=s.movie.length)throw new Error('movie frame outside range');s.cursor=index;return s;}
  function selectFace(s,index,route){
    const face=currentJob(s).faces[index];if(!face||![0,1].includes(route))throw new Error('unknown coherence path');
    const paths=face.paths.map(p=>pathStates(currentJob(s),p,face.source));if(paths[0][0]!==paths[1][0]||paths[0].at(-1)!==paths[1].at(-1))throw new Error('face paths are not parallel');
    s.face=index;s.route=route;setPath(s,face.paths[route],face.source);s.message=(face.basis==='E3_generator'?'Declared E3 coherence generator ':'Face ')+face.id+', path '+(route+1)+'. '+(face.coherent===false?'This boundary has a certified defect.':face.basis==='E3_generator'?'The parallel boundary paths are checked; their equality is a declared axiom.':'Parallel endpoints are retained.');return s;
  }
  function context(s){return (currentJob(s).d2||[]).find(c=>c.source===currentState(s).id)||{source:currentState(s).id,targets:[],delta2:null,radius2:null};}
  function drop(s,point){const result=nearest(context(s).targets,point);if(result){advance(s,result.move);s.message+=' · exact d²='+result.distance2;}else s.message=context(s).targets.length?'No move: equal nearest distances.':'No outgoing move at this frame.';return result;}
  function setMode(s,mode){
    if(![2,3,4].includes(mode))throw new Error('invalid ambient dimension');
    const before=sourceJob(s);const candidates=[];
    for(let w=0;w<s.certificates.length;w++)for(let j=0;j<s.certificates[w].jobs.length;j++){const job=s.certificates[w].jobs[j],src=s.certificates[w].request.jobs.find(x=>x.id===job.id);if(job.kind==='braid'&&src&&src.mode===mode)candidates.push({w,j,src});}
    const same=candidates.find(c=>JSON.stringify(c.src.start)===JSON.stringify(before.start)&&JSON.stringify(c.src.goal)===JSON.stringify(before.goal)&&JSON.stringify(c.src.strands)===JSON.stringify(before.strands));
    const chosen=same||candidates[0];if(!chosen){s.message='No certified '+mode+'D comparison is supplied in this package.';return false;}
    selectJob(s,chosen.w,chosen.j);s.message='Loaded the checked '+mode+'D calculus'+(same?' for the same boundary words.':'.');return true;
  }

  function esc(x){return String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
  function fmt(x){return Number(x).toFixed(3).replace(/\.000$/,'');}
  function tag(name,attrs,body=''){return '<'+name+' '+Object.entries(attrs).map(([k,v])=>k+'="'+esc(v)+'"').join(' ')+'>'+body+'</'+name+'>';}
  function line(a,b,attrs={}){return tag('line',{x1:fmt(a[0]),y1:fmt(a[1]),x2:fmt(b[0]),y2:fmt(b[1]),...attrs});}
  function text(x,y,t,attrs={}){return tag('text',{x:fmt(x),y:fmt(y),...attrs},esc(t));}
  function polyline(points,attrs={}){return tag('polyline',{points:points.map(p=>fmt(p[0])+','+fmt(p[1])).join(' '),fill:'none',...attrs});}
  const colors=['#245d73','#986023','#6b5797','#39755c','#9b4953','#526783'];
  function fit(points,width,height,padding=25){
    if(!points.length)return p=>p;
    const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);const minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys);const scale=Math.min((width-2*padding)/Math.max(maxX-minX,1),(height-2*padding)/Math.max(maxY-minY,1));
    return p=>[(width-(maxX-minX)*scale)/2+(p[0]-minX)*scale,(height-(maxY-minY)*scale)/2+(p[1]-minY)*scale];
  }
  function treeLeaves(t){return Array.isArray(t)?treeLeaves(t[0]).concat(treeLeaves(t[1])):[t];}
  function treeLabel(t){return Array.isArray(t)?'('+treeLabel(t[0])+' '+treeLabel(t[1])+')':String(t);}
  function treeScene(tree,width=360,height=250){
    const leaves=treeLeaves(tree);let leaf=0;const nodes=[],edges=[];
    function visit(t,depth){if(!Array.isArray(t)){const n={x:35+(width-70)*(leaf++)/Math.max(1,leaves.length-1),y:height-35,label:t,leaf:true};nodes.push(n);return n;}const left=visit(t[0],depth+1),right=visit(t[1],depth+1);const n={x:(left.x+right.x)/2,y:30+depth*38,label:'⊗',leaf:false};nodes.push(n);edges.push([n,left],[n,right]);return n;}
    visit(tree,0);return edges.map(([a,b])=>line([a.x,a.y],[b.x,b.y],{stroke:'#a6b7ba','stroke-width':1.6})).join('')+nodes.map(n=>n.leaf?text(n.x,n.y+5,n.label,{'text-anchor':'middle','font-size':15,fill:'#172f38'}):tag('circle',{cx:n.x,cy:n.y,r:7,fill:'#27697a'})+text(n.x,n.y+4,'⊗',{'text-anchor':'middle','font-size':12,fill:'#fff'})).join('');
  }
  function graphScene(s){
    const job=currentJob(s),angle=s.rotation*Math.PI/180;
    const raw=job.states.map(st=>{const c=(st.data.coords||[0,0,0]).map(number);const x=(c[0]||0)-(c[1]||0),y=(c[0]||0)+(c[1]||0)-2*(c[2]||0),z=c.length>3?(c[0]||0)+(c[1]||0)+(c[2]||0)-3*(c[3]||0):0;return [x*Math.cos(angle)+z*Math.sin(angle),y*.65+(z*Math.cos(angle)-x*Math.sin(angle))*.45];});
    const project=fit(raw,760,300,38),positions=new Map(job.states.map((st,i)=>[st.id,project(raw[i])]));let result='';
    const face=s.face===null?null:job.faces[s.face];const highlighted=new Set();
    if(face){const a=pathStates(job,face.paths[0],face.source),b=pathStates(job,face.paths[1],face.source);const cycle=a.concat(b.slice(1,-1).reverse());result+=tag('polygon',{points:cycle.map(id=>positions.get(id).map(fmt).join(',')).join(' '),fill:'#cce8e3',stroke:'#77afa5','stroke-width':1,'fill-opacity':.7});for(const id of face.paths[s.route])highlighted.add(id);}
    const seen=new Set();for(const m of job.moves){const key=[m.source,m.target].sort().join('|');if(seen.has(key))continue;seen.add(key);result+=line(positions.get(m.source),positions.get(m.target),{stroke:'#a5b7bd','stroke-width':1.5});}
    if(face)for(const id of highlighted){const m=job.moves.find(m=>m.id===id);result+=line(positions.get(m.source),positions.get(m.target),{stroke:'#168173','stroke-width':4});}
    for(const st of job.states){const p=positions.get(st.id),isCurrent=st.id===currentState(s).id;result+=tag('g',{'data-state':st.id,class:'vertex',tabindex:0,role:'button','aria-label':'Inspect '+st.label},tag('circle',{cx:fmt(p[0]),cy:fmt(p[1]),r:isCurrent?9:6,fill:isCurrent?'#bc682d':'#fff',stroke:isCurrent?'#8c4718':'#356f7c','stroke-width':2})+tag('title',{},st.label+' · ['+(st.data.coords||[]).join(', ')+']')+text(p[0]+12,p[1]-7,st.id,{'font-size':10,fill:'#44616a'}));}
    return result+text(18,318,'Projection of the certified rational vertices. Rotate to inspect depth.',{'font-size':11,fill:'#526f77'});
  }
  function planarScene(state){
    const d=state.data,boxes=d.boxes||[],wires=d.wires||[],points=[];for(const w of wires)for(const p of w.points||[])points.push(p.map(number));for(const b of boxes){points.push([number(b.rect[0]),number(b.rect[1])],[number(b.rect[2]),number(b.rect[3])]);}
    const project=fit(points,760,310,24);let result='';
    for(const w of wires){const ps=(w.points||[]).map(p=>project(p.map(number)));result+=polyline(ps,{stroke:colors[(w.lane||0)%colors.length],'stroke-width':2.2})+tag('title',{},w.source===undefined?w.type:String(w.source)+' → '+String(w.target)+': '+w.type);if(ps.length)result+=text(ps[0][0]+9,ps[0][1]+11,w.type,{'font-size':10,fill:'#53717b'});}
    for(const b of boxes){const r=b.rect.map(number),a=project([r[0],r[1]]),z=project([r[2],r[3]]);const label=b.gen||b.event||b.symbol||b.label||'';result+=tag('g',{'data-drag':b.event||label,tabindex:0,role:'button',class:'draggable','aria-label':'Drag '+label},tag('rect',{x:fmt(a[0]),y:fmt(a[1]),width:fmt(z[0]-a[0]),height:fmt(z[1]-a[1]),rx:5,fill:'#edf5f3',stroke:'#3b7780','stroke-width':1.6})+text((a[0]+z[0])/2,(a[1]+z[1])/2+4,label,{'font-size':13,'text-anchor':'middle',fill:'#183e47'}));}
    return result;
  }
  function scalarScene(state){return (state.data.disks||[]).map((d,i)=>tag('g',{'data-drag':d.label,class:'draggable',tabindex:0,role:'button','aria-label':'Drag scalar '+d.label},tag('circle',{cx:100+number(d.center[0])*1.8,cy:15+number(d.center[1])*1.2,r:20,fill:'#edf5f3',stroke:colors[i%colors.length],'stroke-width':2})+text(100+number(d.center[0])*1.8,20+number(d.center[1])*1.2,d.label,{'text-anchor':'middle','font-size':14,fill:'#183e47'}))).join('');}
  function braidScene(state){
    const d=state.data;if(d.ambient_dimension===2&&(d.word||[]).length)return text(380,145,'No crossing embedding in the planar strand substrate.',{'text-anchor':'middle','font-size':17,fill:'#884a32'});
    const strands=d.strands||[];const ps=strands.flatMap(s=>s.points||[]).map(p=>p.map(number));const project=fit(ps,760,300,30);let result='';
    const segments=[];for(const st of strands){const points=(st.points||[]).map(p=>p.map(number));for(let i=1;i<points.length;i++)segments.push({a:points[i-1],b:points[i],label:st.label,type:st.type,z:((points[i-1][2]||0)+(points[i][2]||0))/2});if(points.length){const a=project(points[0]);result+=text(a[0],a[1]-10,st.type,{'text-anchor':'middle','font-size':12,fill:'#31545f'});}}
    segments.sort((a,b)=>a.z-b.z);for(const seg of segments){const a=project(seg.a),b=project(seg.b);if(seg.z>0)result+=line(a,b,{stroke:'#fff','stroke-width':7});result+=line(a,b,{stroke:colors[(Number(seg.label)||0)%colors.length],'stroke-width':2.4,'stroke-linecap':'round'});}
    return result+text(20,318,'Signed word: '+((d.word||[]).join(' ')||'identity'),{'font-size':12,fill:'#526f77'});
  }
  function rewriteScene(state){if(state.data.boxes&&state.data.boxes.length)return planarScene(state);const word=state.data.word||[];if(!word.length)return line([380,35],[380,265],{stroke:'#3b7780','stroke-width':2.2})+text(400,150,'identity',{'font-size':14});const space=Math.min(70,650/word.length),start=(760-space*(word.length-1))/2;let result=line([start-40,150],[start+space*(word.length-1)+40,150],{stroke:'#3b7780','stroke-width':2.2});word.forEach((v,i)=>{const x=start+i*space;result+=tag('rect',{x:x-19,y:130,width:38,height:40,rx:5,fill:'#edf5f3',stroke:'#3b7780'})+text(x,155,v,{'text-anchor':'middle','font-size':15});});return result;}
  function ribbonScene(state){const ps=(state.data.points||[]).map(p=>p.map(number));const project=fit(ps,760,290,35);const loop=ps.length?ps.concat([ps[0]]):ps;let result=polyline(loop.map(project),{stroke:'#47788c','stroke-width':2.5});for(const crossing of state.data.crossings||[]){const i=crossing.over;if(!Number.isInteger(i)||i<0||i>=ps.length)continue;result+=line(project(loop[i]),project(loop[i+1]),{stroke:'#fff','stroke-width':7})+line(project(loop[i]),project(loop[i+1]),{stroke:'#47788c','stroke-width':2.5});}return result+text(20,315,'writhe '+state.data.writhe+' + explicit twist '+state.data.twist+' = self-linking '+state.data.self_linking,{'font-size':13,fill:'#526f77'});}
  function viewportWidth(s){return Math.max(760,...context(s).targets.map(t=>number(t.anchor[0])+60));}
  function anchorScene(s){const c=context(s);let result=line([20,334],[viewportWidth(s)-20,334],{stroke:'#d7e2e1','stroke-width':1});if(!c.targets.length)return result+text(30,370,'No outgoing move from this state.',{'font-size':13,fill:'#617983'});
    for(let k=0;k<c.targets.length;k++){const t=c.targets[k],x=number(t.anchor[0]),y=number(t.anchor[1]),m=currentJob(s).moves.find(m=>m.id===t.move);result+=tag('g',{'data-move':t.move,class:'move-anchor',tabindex:0,role:'button','aria-label':'Apply '+t.move+' '+m.rule},tag('circle',{cx:x,cy:y,r:13,fill:'#fff',stroke:'#3c7e77','stroke-width':2})+text(x,y+4,String(k+1),{'text-anchor':'middle','font-size':12,fill:'#245b56'})+text(x,y+30,t.move,{'text-anchor':'middle','font-size':10,fill:'#587178'})+tag('title',{},m.rule+' → '+t.target));}
    return result+text(20,421,'Drag a labeled generator to a target, or select a numbered target. Equal-distance ties reject.',{'font-size':11,fill:'#617983'});
  }
  function scene(s){const st=currentState(s),kind=currentJob(s).kind;let body='';if(kind==='associahedron'||kind==='permutohedron'||kind==='cochain')body=graphScene(s);else if(kind==='planar')body=planarScene(st);else if(kind==='scalars')body=scalarScene(st);else if(kind==='braid')body=braidScene(st);else if(kind==='rewrite')body=rewriteScene(st);else if(kind==='ribbon')body=ribbonScene(st);else body=text(25,60,st.label,{'font-size':17});return body+anchorScene(s);}
  function detailsScene(s){const st=currentState(s);if(st.data.tree)return treeScene(st.data.tree);if(st.data.permutation){const p=st.data.permutation;return p.map((v,i)=>{const x=35+i*290/Math.max(1,p.length-1),y=210-(v+1)*140/p.length;return line([x,220],[x,y],{stroke:colors[i%colors.length],'stroke-width':8})+text(x,240,String(i+1),{'text-anchor':'middle','font-size':12})+text(x,y-10,String(v),{'text-anchor':'middle','font-size':14});}).join('');}if(st.data.disks)return text(180,100,'I → I',{'text-anchor':'middle','font-size':26,fill:'#27697a'})+text(180,140,'Two independent scalar generators',{'text-anchor':'middle','font-size':13,fill:'#526f77'});return text(22,45,'State '+st.id,{'font-size':20,fill:'#27697a'})+text(22,80,st.label.length>40?st.label.slice(0,38)+'…':st.label,{'font-size':13,fill:'#526f77'});}

  function mount(document,certificates){
    const s=createSession(certificates),ids=['world','job','mode2','mode3','mode4','face','route0','route1','previous','next','play','reset','scrub','state','scene','detail','status','claims','movie-label','target-list','rotation','details','mode-status','copy-state'],el=Object.fromEntries(ids.map(id=>[id,document.getElementById(id)]));let timer=null,drag=null,destroyed=false;
    function on(id,event,fn){if(el[id])el[id].addEventListener(event,e=>{if(!destroyed)fn(e);});}
    function setOptions(element,items,value){element.innerHTML=items.map(([v,l])=>'<option value="'+esc(v)+'">'+esc(l)+'</option>').join('');element.value=String(value);}
    function render(){
      const job=currentJob(s),st=currentState(s),source=sourceJob(s);
      setOptions(el.world,certificates.map((c,i)=>[i,c.request.title||c.request.id]),s.world);
      setOptions(el.job,certificates[s.world].jobs.map((j,i)=>[i,j.id+' · '+j.kind]),s.job);
      setOptions(el.face,[['','Select a coherence face'],...job.faces.map((f,i)=>[i,f.id+' · '+(f.basis==='E3_generator'?'declared E3 · ':'')+(f.paths[0].length+f.paths[1].length)+' edges'])],s.face===null?'':s.face);
      setOptions(el.state,job.states.map(t=>[t.id,t.id+' · '+t.label]),st.id);
      el.scrub.max=String(s.movie.length-1);el.scrub.value=String(s.cursor);el.scrub.disabled=s.movie.length<2;
      el.previous.disabled=s.cursor===0;el.next.disabled=s.cursor===s.movie.length-1;el.route0.disabled=el.route1.disabled=s.face===null;
      el['movie-label'].textContent='Frame '+s.cursor+' / '+(s.movie.length-1)+' · '+st.id;
      el.scene.setAttribute('viewBox','0 0 '+viewportWidth(s)+' 470');el.scene.innerHTML=scene(s);el.detail.innerHTML=detailsScene(s);
      el.status.textContent=s.message||'Choose a move, inspect a state, or select a coherence face.';
      const rank3=job.geometry&&job.geometry.rank3_cell;el.claims.textContent=JSON.stringify(rank3?{...job.claims,rank3_cell:{...rank3,interpretation:'Declared E3 generator between the two facet disks.'}}:job.claims,null,2);
      el.details.textContent=JSON.stringify(st.data,null,2);
      el.rotation.value=String(s.rotation);el.rotation.disabled=!['associahedron','permutohedron','cochain'].includes(job.kind);
      el['target-list'].innerHTML=context(s).targets.map((t,i)=>{const m=job.moves.find(m=>m.id===t.move);return '<button data-move="'+esc(t.move)+'" type="button">'+(i+1)+'. '+esc(m.rule)+' <span>'+esc(m.source+' → '+m.target)+'</span></button>';}).join('');
      el['mode-status'].textContent=job.kind==='braid'?source.mode+'D · '+(source.mode===2?'ordered planar strands':source.mode===3?'braided strands':'symmetric strand quotient'):'Ambient mode controls load a certified braid comparison.';
      for(const d of [2,3,4])el['mode'+d].setAttribute('aria-pressed',job.kind==='braid'&&source.mode===d?'true':'false');
    }
    function stop(){if(timer!==null){clearInterval(timer);timer=null;}el.play.textContent='Play';}
    function pointer(e){const box=el.scene.getBoundingClientRect();const point=[(e.clientX-box.left)*viewportWidth(s)/box.width,(e.clientY-box.top)*470/box.height];return point.map(x=>String(Math.round(x*1000))+'/1000');}
    function error(e){s.message='Rejected: '+e.message;render();}
    on('world','change',()=>{stop();selectJob(s,Number(el.world.value),0);render();});
    on('job','change',()=>{stop();selectJob(s,s.world,Number(el.job.value));render();});
    for(const d of [2,3,4])on('mode'+d,'click',()=>{stop();setMode(s,d);render();});
    on('face','change',()=>{stop();if(el.face.value!=='')selectFace(s,Number(el.face.value),0);else s.face=null;render();});
    for(const r of [0,1])on('route'+r,'click',()=>{stop();if(s.face!==null)selectFace(s,s.face,r);render();});
    on('previous','click',()=>{stop();if(s.cursor>0)scrub(s,s.cursor-1);render();});
    on('next','click',()=>{stop();if(s.cursor<s.movie.length-1)scrub(s,s.cursor+1);render();});
    on('scrub','input',()=>{stop();scrub(s,Number(el.scrub.value));render();});
    on('state','change',()=>{stop();inspectState(s,el.state.value);render();});
    on('reset','click',()=>{stop();reset(s);render();});
    on('rotation','input',()=>{s.rotation=Number(el.rotation.value);render();});
    on('play','click',()=>{if(timer!==null){stop();return;}if(s.cursor===s.movie.length-1)scrub(s,0);el.play.textContent='Pause';timer=setInterval(()=>{if(s.cursor<s.movie.length-1){scrub(s,s.cursor+1);render();}else stop();},700);render();});
    function clickMove(e){const t=e.target.closest&&e.target.closest('[data-move]');if(t){stop();try{advance(s,t.dataset.move);render();}catch(err){error(err);}}}
    on('target-list','click',clickMove);
    on('scene','click',e=>{const target=e.target.closest&&e.target.closest('[data-state]');if(target){stop();inspectState(s,target.dataset.state);render();}else clickMove(e);});
    on('scene','keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();const t=e.target.closest&&e.target.closest('[data-state]');if(t){inspectState(s,t.dataset.state);render();}else clickMove(e);}});
    on('scene','pointerdown',e=>{const mark=e.target.closest&&e.target.closest('[data-drag]');if(!mark)return;stop();drag={mark,start:pointer(e),moved:false};e.preventDefault();if(el.scene.setPointerCapture)el.scene.setPointerCapture(e.pointerId);});
    on('scene','pointermove',e=>{if(!drag)return;const p=pointer(e);drag.moved=drag.moved||compare(squaredDistance(p,drag.start),rational(9))>0;const nearestMove=nearest(context(s).targets,p);s.message=nearestMove?'Nearest legal move '+nearestMove.move+' · exact d²='+nearestMove.distance2:'Nearest target is tied or unavailable.';el.status.textContent=s.message;const dx=number(subtract(rational(p[0]),rational(drag.start[0]))),dy=number(subtract(rational(p[1]),rational(drag.start[1])));drag.mark.setAttribute('transform','translate('+fmt(dx)+' '+fmt(dy)+')');});
    on('scene','pointerup',e=>{if(!drag)return;const moved=drag.moved;drag=null;if(el.scene.releasePointerCapture)try{el.scene.releasePointerCapture(e.pointerId);}catch(_){}if(moved){try{drop(s,pointer(e));}catch(err){s.message='Rejected: '+err.message;}}render();});
    on('scene','pointercancel',()=>{drag=null;render();});
    render();return {session:s,render,destroy(){stop();destroyed=true;}};
  }
  return {rational,rationalString,add,subtract,multiply,divide,compare,nearest,indexJob,pathStates,createSession,currentJob,currentState,sourceJob,selectJob,setPath,reset,inspectState,advance,scrub,selectFace,context,drop,setMode,mount,scene,detailsScene};
});
