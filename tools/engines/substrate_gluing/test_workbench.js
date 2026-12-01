/* Run from any directory, using Node's standard library.
   node test_workbench.js PAGE.html INPUT.json CERT.json [INPUT.json CERT.json ...]
   node test_workbench.js --unit   (exact arithmetic checks without generated worlds)
*/
'use strict';
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const {spawnSync} = require('node:child_process');
const assert = require('node:assert/strict');
const plain = value => JSON.parse(JSON.stringify(value));
const args = process.argv.slice(2);
const unitOnly = args[0] === '--unit';
if (!unitOnly && (args.length < 3 || args.length % 2 !== 1)) {
    throw Error('Expected PAGE.html followed by one or more INPUT.json CERT.json pairs');
}
const page = unitOnly ? null : fs.readFileSync(args[0], 'utf8');
const script = unitOnly ? fs.readFileSync(path.join(__dirname, 'workbench.js'), 'utf8')
    : page.match(/<script id="q81-script">([\s\S]*?)<\/script>/)[1];
const ctx = vm.createContext({});
vm.runInContext(script, ctx, {filename: 'emitted-workbench.js'});
const api = ctx.Q81;
assert.ok(api && typeof api.query === 'function', 'workbench exports the exact query');
const model = {candidates: [{id:'big',anchors:[
    ['9007199254740993','1/3'],['9007199254740994','1/3'],['9007199254740994','1/3']
]}, {id:'bad seam',anchors:null}], couplings:[]};
function ask(point, candidate='big') {
    return plain(api.query(model, {candidate,point}));
}
assert.deepEqual(ask(['18014398509481987/2','1/3']),{ties:[0,1,2],distance2:'1/4',selected:null});
assert.deepEqual(ask(['9007199254740994','1/3']), {ties:[1,2],distance2:'0',selected:null});
assert.deepEqual(ask(['9007199254740993','1/3']), {ties:[0],distance2:'0',selected:0});
assert.deepEqual(ask([0,0],'bad seam'), {ties:[],distance2:null,selected:null});
assert.throws(()=>ask([0,0],'absent'));
assert.throws(()=>ask([0,'1/0']));
for(const invalid of [' 1','1 ','1\n','1/-2','1/+2','１','1/0','1e2',null,true,[1],{},1.5,{n:1n,d:1n}]) {
    assert.throws(()=>ask([invalid,0]),'invalid rational '+String(invalid));
}
assert.deepEqual(ask(['+09007199254740993','+1/03']),{ties:[0],distance2:'0',selected:0});
const requiredModel={...model,couplings:[{lens:{put:[[0]]}}]};
for(const missing of [{state:0},{view:0},{state:0,view:0},{coupling:0},{coupling:0,view:0},{coupling:0,state:0}]) {
    assert.throws(()=>api.query(requiredModel,{candidate:'big',point:[0,0],...missing}));
}
const synthetic = {components:[{states:['s','u']},{states:['t','v']}],
    lenses:[{states:['s','u'],views:['A','B'],get:[0,1]},{states:['t','v'],views:['A','B'],get:[0,1]}],
    couplings:[{left:0,right:1,view_pairs:[[0,0],[1,1]]}]};
assert.deepEqual(plain(api.viewsForClass(synthetic,{pushout:{maps:[[0,1],[0,1]]}},0,1)),[1]);
assert.deepEqual(plain(api.viewsForClass(synthetic,{pushout:{maps:[[0,1],[1,0]]}},0,1)),[0,1]);
const triangle=[[0,0],[2,0],[1,3]];
assert.deepEqual(plain(api.barycentric(triangle,[1,1])),{weights:['1/3','1/3','1/3'],inside:true});
assert.deepEqual(plain(api.barycentric(triangle,[-1,0])),{weights:['3/2','-1/2','0'],inside:false});
assert.deepEqual(plain(api.barycentric([[3,0],[3,6]],[3,2])),{weights:['2/3','1/3'],inside:true});
assert.deepEqual(plain(api.barycentric([[3,0],[3,6]],[2,2])),{weights:null,inside:false});
assert.deepEqual(plain(api.barycentric([[2,5]],[2,5])),{weights:['1'],inside:true});
assert.equal(api.barycentric([[3,0],[3,0]],[3,0]),null);
const margins={rho:'1',radius2:'1'};
assert.deepEqual(plain(api.noise([0,0],['1/2','1/2'],margins)),{linf:'1/2',euclidean2:'1/2',linfSafe:true,euclideanSafe:true});
assert.deepEqual(plain(api.noise([0,0],['1','0'],margins)),{linf:'1',euclidean2:'1',linfSafe:false,euclideanSafe:false});
const frame=api.viewport([[-1,0],[1,0]]);
// A 700×320 SVG with side letterboxing in a 900×320 rect: 305 px per unit.
assert.deepEqual(plain(frame.eventPoint({left:7.5,top:1,width:900,height:320},{clientX:762.5,clientY:161})),['1','0']);
assert.deepEqual(plain(frame.eventPoint({left:7.5,top:1,width:900,height:320},{clientX:152.5,clientY:161})),['-1','0']);
// Vertical letterboxing on a half-size viewport, with noninteger CSS pixels.
assert.deepEqual(plain(frame.eventPoint({left:0.5,top:0.25,width:350,height:230},{clientX:175.5,clientY:39})),['0','1/2']);
if (unitOnly) { console.log('Workbench exact arithmetic and coupling interpretation passed'); process.exit(0); }

class Element {
    constructor(tag) {
        this.tagName = tag; this.children=[]; this.attributes={}; this.listeners={};
        this.value=''; this.ownText=''; this.hidden=false; this.style={}; this.captured=new Set();
    }
    get textContent() { return this.ownText + this.children.map(ch=>ch.textContent).join(' '); }
    set textContent(s) { this.ownText=String(s); this.children=[]; }
    replaceChildren(...nodes) { this.ownText=''; this.children=[...nodes]; }
    append(...nodes) { this.children.push(...nodes); }
    appendChild(node) { this.children.push(node); return node; }
    setAttribute(k,v) { this.attributes[k]=String(v); }
    getAttribute(k) { return this.attributes[k] ?? null; }
    addEventListener(k,fn) { (this.listeners[k] ||= []).push(fn); }
    fire(k,props={}) {
        assert.ok(this.listeners[k]?.length, 'missing handler for '+k);
        for (const f of this.listeners[k]) f({target:this,currentTarget:this,
            preventDefault(){}, pointerId:1, button:0, ...props});
    }
    setPointerCapture(id) { this.captured.add(id); }
    hasPointerCapture(id) { return this.captured.has(id); }
    releasePointerCapture(id) { this.captured.delete(id); }
    getBoundingClientRect() { return {left:10,top:20,width:700,height:320}; }
    find(test) { if(test(this)) return this; for(const child of this.children) { const hit=child.find(test); if(hit) return hit; } }
}
const tags = Object.fromEntries([...page.matchAll(/<(\w+)[^>]*?\bid="([^"]+)"/g)].map(m=>[m[2],new Element(m[1])]));
const doc={getElementById:id=>tags[id], createElement:tag=>new Element(tag), createElementNS:(_,tag)=>new Element(tag)};
const data=JSON.parse(page.match(/<script id="q81-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
assert.equal(data.specs.length,(args.length-1)/2);
const ui=api.attach(doc,data);
const change=(id,value)=>{tags[id].value=String(value);tags[id].fire('change');};
const report={worlds:0,candidates:0,checker_queries:0,pointer_events:0,coupling_edits:0,ambiguous_anchors:0,defects:0,block_bridges:0,continuous_collisions:0,positive_margin_continuous_failures:0};
for(let w=0;w<data.specs.length;w++) {
    const spec=data.specs[w], analysis=data.certificates[w].analysis;
    change('world',w);
    assert.equal(ui.state().world,w);
    assert.match(tags['left-title'].textContent, new RegExp(escapeRE(spec.components[0].id)));
    assert.match(tags['right-title'].textContent,new RegExp(escapeRE(spec.components[1].id)));
    if(analysis.atlas) {
        for(const chart of spec.atlas.charts) assert.ok(tags.atlas.find(e=>e.getAttribute('data-chart')===chart));
        for(const edge of analysis.atlas.cut_edges) assert.ok(tags.atlas.find(e=>e.getAttribute('data-cut')===edge));
        for(const defect of analysis.atlas.defects) {
            assert.ok(tags.atlas.find(e=>e.getAttribute('data-defect')===defect.edge));
            assert.ok(tags.atlas.textContent.includes(defect.edge));
            assert.ok(tags.atlas.textContent.includes(JSON.stringify(defect.matrix)));
            report.defects++;
        }
        for(const g of analysis.atlas.block_gauges||[]) {
            const cell=tags.atlas.find(e=>e.getAttribute('data-block-gauge')===g.chart);
            assert.ok(cell);assert.ok(cell.textContent.includes(JSON.stringify(g.matrix)));
            assert.ok(cell.textContent.includes(JSON.stringify(g.offset)));
        }
        for(const b of analysis.atlas.block_bridges||[]) {
            report.block_bridges++;
            const cell=tags.atlas.find(e=>e.getAttribute('data-block-bridge')===b.edge);
            assert.ok(cell);assert.ok(cell.textContent.includes(JSON.stringify(b.matrix)));
            assert.ok(cell.textContent.includes(JSON.stringify(b.offset)));
        }
        for(const block of analysis.atlas.minimum_blocks) assert.ok(tags.atlas.textContent.includes(block.join(' · ')));
    }
    const queries=[], outputs=[];
    function record(q,r) { queries.push(q); outputs.push(plain(r)); }
    for(let ci=0;ci<analysis.candidates.length;ci++) {
        const cand=analysis.candidates[ci], id=cand.id;
        change('bridge',ci);
        assert.equal(ui.state().candidate,id);
        assert.ok(tags['candidate-id'].textContent.includes(id));
        if(analysis.pushout.order_reflection) {
            assert.ok(tags['order-reflection'].textContent.includes('Reflects local order'));
            for(const [k,reflected] of analysis.pushout.order_reflection.entries()) {
                assert.ok(tags['order-reflection'].textContent.includes((k?'Right':'Left')+' · '+(reflected?'yes':'no')));
                const w=analysis.pushout.order_reflection_witnesses[k];
                if(w) assert.ok(tags['order-reflection'].textContent.includes(w[0]+' ≤ '+w[1]));
            }
        }
        if(cand.continuous) {
            assert.ok(tags.continuous.textContent.includes(cand.continuous.faithful?'Faithful':'Collision'));
            if(!cand.continuous.faithful && cand.metrics && cmp(cand.metrics.mu,0)>0) {
                assert.ok(tags.continuous.textContent.includes('μ = '+cand.metrics.mu));
                report.positive_margin_continuous_failures++;
            }
            for(const [i,col] of cand.continuous.mark_collisions.entries()) {
                report.continuous_collisions++;
                const button=tags.continuous.find(e=>e.getAttribute('data-inspect-collision')===String(i));
                assert.ok(button,'continuous mark collision has an exact inspection action');
                button.fire('click');
                assert.deepEqual(plain(ui.state().point),col.point);
                const q={candidate:id,point:col.point};record(q,ui.state().nearest);
                assert.ok(tags.continuous.textContent.includes(col.state));
                assert.ok(tags.continuous.textContent.includes(JSON.stringify(col.barycentric)));
            }
            const hull=cand.continuous.hull_intersection;
            if(hull) assert.ok(tags.continuous.textContent.includes(JSON.stringify(hull.vertices)));
        }
        for(const row of cand.ledger) assert.ok(tags.ledger.textContent.includes(row.id));
        const anchors=cand.anchors||[];
        for(const point of [...anchors,['-3/7','2/9'],['9007199254740993','-11/13']]) {
            let q={candidate:id,point};
            record(q,api.query(analysis,q));
        }
        for(let j=0;j<anchors.length;j++) {
            const a=anchors[j], b=anchors[(j+1)%anchors.length];
            const point=a.map((x,k)=>midpoint(x,b[k]));
            record({candidate:id,point},api.query(analysis,{candidate:id,point}));
        }
        // Bisectors and points displaced by less than a binary64 ulp.
        for(let i=0;i<anchors.length;i++) for(let j=i+1;j<Math.min(anchors.length,i+17);j++) {
            const m=anchors[i].map((x,k)=>midpoint(x,anchors[j][k]));
            for(const offset of [-1n,0n,1n]) {
                const point=m.map((x,k)=>perturb(x, k===0?offset:-offset));
                const q={candidate:id,point};record(q,api.query(analysis,q));
            }
        }
        for(let a=0;a<17;a++) {
            const point=[(31*a-213)+'/37',(a*a-133)+'/41'];
            let q={candidate:id,point};record(q,api.query(analysis,q));
        }
        // A true SVG pointerdown/move/up path using CSS-pixel coordinates.
        const plot=tags.plot;
        let pos=[360,180];
        for(const ev of ['pointerdown','pointermove','pointerup']) {
            plot.fire(ev,{clientX:pos[0],clientY:pos[1]});
            const uiState=ui.state();
            record({candidate:id,point:uiState.point},uiState.nearest);
            if(ev==='pointerdown' && anchors.length) {
                for(let k=0;k<2;k++) {
                    const lo=anchors.reduce((a,b)=>cmp(a[k],b[k])<0?a:b);
                    const hi=anchors.reduce((a,b)=>cmp(a[k],b[k])>0?a:b);
                    assert.equal(cmp(uiState.point[k],midpoint(lo[k],hi[k])),0,'SVG center maps to anchor bounds center');
                }
            }
            pos=[pos[0]+43.375,pos[1]-11.125]; report.pointer_events++;
        }
        for(const point of anchors) {
            const before=ui.state().pair;
            tags.px.value=point[0];tags.py.value=point[1]; tags['apply-point'].fire('click');
            const status=ui.state(), q={candidate:id,point};
            record(q,status.nearest);
            if(status.nearest.ties.length>1) {
                assert.equal(status.pair,before,'an ambiguous point cannot select a coupling view');
                assert.ok(tags.selection.textContent.includes('Tie'));
                report.ambiguous_anchors++;
            }
        }
        tags.px.value='1/0'; tags.py.value='0';tags['apply-point'].fire('click');
        assert.ok(tags['input-error'].textContent.length>0);
        for(let k=0;k<analysis.couplings.length;k++) {
            change('coupling',k);
            const cp=analysis.couplings[k], l=cp.lens;
            for(let s=0;s<l.states.length;s++) for(let v=0;v<l.views.length;v++) {
                change('pair-state',s);tags.view.value=String(v);tags['apply-view'].fire('click');
                const state=ui.state();
                assert.equal(state.pair, l.put[s][v] ?? s);
                assert.equal(state.edit.put,l.put[s][v]);
                assert.ok(tags['sync-left'].textContent.includes(spec.lenses[spec.couplings[k].left].states[spec.couplings[k].pairs[state.pair][0]]));
                assert.ok(tags['sync-right'].textContent.includes(spec.lenses[spec.couplings[k].right].states[spec.couplings[k].pairs[state.pair][1]]));
                const q={candidate:id,point:state.point,coupling:k,state:s,view:v};
                record(q,{...state.nearest,put:state.edit.put});
                report.coupling_edits++;
            }
            for(let t=0;t<anchors.length;t++) {
                const site=plot.find(e=>e.getAttribute('data-site')===String(t));
                if(!site) continue;
                change('pair-state',0);
                const event={clientX:10+Number(site.getAttribute('cx')),clientY:20+Number(site.getAttribute('cy'))};
                plot.fire('pointerdown',event);plot.fire('pointerup',event);
                const state=ui.state();
                if(state.nearest.selected===null) {assert.equal(state.pair,0);continue;}
                const vs=Array.from(api.viewsForClass(spec,analysis,k,state.nearest.selected));
                if(vs.length===1) {
                    const q={candidate:id,point:state.point,coupling:k,state:0,view:vs[0]};
                    assert.ok(state.edit,'drag must reach coupled put');
                    assert.equal(state.edit.state,0);
                    assert.equal(state.edit.view,vs[0]);
                    record(q,{...state.nearest,put:state.edit.put});
                    assert.equal(state.pair,l.put[0][vs[0]] ?? 0);
                    report.coupling_edits++;
                }
            }
        }
        report.candidates++;
    }
    const replay=spawnSync('python3',['-I',path.join(__dirname,'checker.py'),'--query',args[2*w+1],args[2*w+2]],
        {input:JSON.stringify(queries),encoding:'utf8',maxBuffer:256*1024*1024});
    assert.equal(replay.status,0,replay.stderr || replay.stdout);
    assert.deepEqual(outputs,JSON.parse(replay.stdout),'checker/UI disagreement in '+spec.id);
    report.checker_queries+=queries.length; report.worlds++;
}
console.log(JSON.stringify(report));
function escapeRE(s) { return s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'); }
function parts(x) {const [a,b='1']=String(x).split('/');return [BigInt(a),BigInt(b)];}
function midpoint(x,y) { const [a,b]=parts(x),[c,d]=parts(y);return String(a*d+b*c)+'/'+String(2n*b*d); }
function cmp(x,y) {const [a,b]=parts(x),[c,d]=parts(y);const t=a*d-c*b;return t<0n?-1:t>0n?1:0;}

function perturb(x,sign) {const [a,b]=parts(x),den=10n**28n; return String(a*den+sign*b)+'/'+String(b*den);}
