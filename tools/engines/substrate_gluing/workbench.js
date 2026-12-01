'use strict';
(() => {
    const abs = a => a < 0n ? -a : a;
    function gcd(a,b) { a=abs(a); b=abs(b); while(b) [a,b]=[b,a%b]; return a; }
    function frac(n,d=1n) {
        if(d===0n) throw Error('Denominator must be nonzero.');
        if(d<0n) { n=-n; d=-d; }
        const g=gcd(n,d);
        return {n:n/g,d:d/g};
    }
    function r(value) {
        if(typeof value==='number') {
            if(!Number.isSafeInteger(value)) throw Error('Use an exact rational string.');
            return frac(BigInt(value));
        }
        if(typeof value!=='string') throw Error('Expected a rational string or integer.');
        const match=/^([+-]?[0-9]+)(?:\/([0-9]+))?$/.exec(value);
        if(!match || match[0]!==value) throw Error('Enter an integer or a fraction p/q.');
        return frac(BigInt(match[1]),BigInt(match[2] ?? '1'));
    }
    // Pointer event measurements arrive as JS numbers in CSS pixels. Their finite
    // decimal serializations are the input samples to the exact inverse viewport.
    function cssPixel(value) {
        if(!Number.isFinite(value)) throw Error('Invalid pointer measurement.');
        const [base,ex='0']=String(value).split('e');
        const [i,f='']=base.split('.');
        const power=Number(ex)-f.length, n=BigInt(i+f);
        return power>=0 ? frac(n*10n**BigInt(power)) : frac(n,10n**BigInt(-power));
    }
    const add=(a,b)=>frac(a.n*b.d+b.n*a.d,a.d*b.d);
    const sub=(a,b)=>frac(a.n*b.d-b.n*a.d,a.d*b.d);
    const mul=(a,b)=>frac(a.n*b.n,a.d*b.d);
    const div=(a,b)=>frac(a.n*b.d,a.d*b.n);
    const cmp=(a,b)=>{const diff=a.n*b.d-b.n*a.d; return diff<0n?-1:diff>0n?1:0;};
    const min=(a,b)=>cmp(a,b)<=0?a:b;
    const max=(a,b)=>cmp(a,b)>=0?a:b;
    const fmt=a=>a.d===1n?String(a.n):a.n+'/'+a.d;
    const mid=(a,b)=>div(add(a,b),r(2));
    const vector=p=>{ if(!Array.isArray(p)||p.length!==2) throw Error('Expected a rational 2-vector.');return p.map(r); };
    function index(xs,i,label) {
        if(!Number.isInteger(i)||i<0||i>=xs.length) throw Error('Unknown '+label+'.');
        return xs[i];
    }
    function query(analysis,q) {
        const candidate=analysis.candidates.find(c=>c.id===q.candidate);
        if(!candidate) throw Error('Unknown candidate.');
        const [x,y]=vector(q.point);
        let best=null, ties=[];
        (candidate.anchors||[]).forEach((anchor,i)=>{
            const [u,v]=vector(anchor), dx=sub(x,u), dy=sub(y,v);
            const d2=add(mul(dx,dx),mul(dy,dy)), order=best===null?-1:cmp(d2,best);
            if(order<0) {best=d2; ties=[i];}
            else if(order===0) ties.push(i);
        });
        const result={ties,distance2:best===null?null:fmt(best),selected:ties.length===1?ties[0]:null};
        const editFields=['coupling','state','view'].filter(key=>Object.hasOwn(q,key));
        if(editFields.length && editFields.length!==3) throw Error('Coupling edits require coupling, state and view.');
        if(editFields.length===3) {
            const lens=index(analysis.couplings,q.coupling,'coupling').lens;
            result.put=index(index(lens.put,q.state,'state'),q.view,'view');
        }
        return result;
    }
    function viewsForClass(spec,analysis,k,target) {
        const dec=spec.couplings[k], indices=new Set();
        [dec.left,dec.right].forEach((lensIndex,side)=>{
            const lens=spec.lenses[lensIndex];
            const viewNames=dec.view_pairs.map(pair=>lens.views[pair[side]]);
            spec.components[side].states.forEach((name,i)=>{
                if(analysis.pushout.maps[side][i]!==target) return;
                const s=lens.states.indexOf(name);
                const views=s<0?[name]:[lens.views[lens.get[s]]];
                for(const view of views) {
                    const v=viewNames.indexOf(view);
                    if(v>=0) indices.add(v);
                }
            });
        });
        return [...indices].sort((a,b)=>a-b);
    }
    function barycentric(vertices,point) {
        if(vertices.length<1 || vertices.length>3) return null;
        const [origin,...rest]=vertices.map(vector);
        const minusOrigin=p=>p.map((v,i)=>sub(v,origin[i]));
        const directions=rest.map(minusOrigin), v=minusOrigin(vector(point));
        const det=(a,b)=>sub(mul(a[0],b[1]),mul(a[1],b[0]));
        const outside={weights:null,inside:false};
        let coeff=[];
        if(!directions.length && v.some(x=>x.n!==0n)) return outside;
        if(directions.length===1) {
            const a=directions[0], axis=a.findIndex(x=>x.n!==0n);
            if(axis<0) return null;
            if(det(a,v).n!==0n) return outside;
            coeff=[div(v[axis],a[axis])];
        }
        if(directions.length===2) {
            const [a,b]=directions, area=det(a,b);
            if(area.n===0n) return null;
            coeff=[div(det(v,b),area),div(det(a,v),area)];
        }
        const weights=[coeff.reduce(sub,r(1)),...coeff];
        return {weights:weights.map(fmt),inside:weights.every(x=>x.n>=0n)};
    }
    function noise(origin,point,metrics) {
        const a=vector(origin), d=vector(point).map((v,i)=>sub(v,a[i]));
        const linf=max(...d.map(v=>frac(abs(v.n),v.d)));
        const euclidean2=add(mul(d[0],d[0]),mul(d[1],d[1]));
        return {linf:fmt(linf),euclidean2:fmt(euclidean2),
            linfSafe:metrics.rho===null||cmp(linf,r(metrics.rho))<0,
            euclideanSafe:metrics.radius2===null||cmp(euclidean2,r(metrics.radius2))<0};
    }
    const WIDTH=700, HEIGHT=320;
    function viewport(anchors,w=WIDTH,h=HEIGHT) {
        const points=anchors.length?anchors.map(vector):[[r(0),r(0)]];
        const lo=[...points[0]], hi=[...points[0]];
        for(const p of points) for(let i=0;i<2;i++) { lo[i]=min(lo[i],p[i]); hi[i]=max(hi[i],p[i]); }
        const center=lo.map((a,i)=>mid(a,hi[i]));
        const spans=lo.map((a,i)=>sub(hi[i],a));
        const scales=spans.flatMap((span,i)=>span.n===0n?[]:[div(r((i===0?w:h)-90),span)]);
        const scale=scales.length?scales.reduce(min):r(56);
        const tx=r(w/2), ty=r(h/2);
        function project(point) {
            const [x,y]=vector(point);
            return [add(tx,mul(scale,sub(x,center[0]))),sub(ty,mul(scale,sub(y,center[1])))];
        }
        function unproject(x,y) {return [add(center[0],div(sub(x,tx),scale)),add(center[1],div(sub(ty,y),scale))].map(fmt);}
        function eventPoint(rect,ev) {
            const sw=cssPixel(rect.width), sh=cssPixel(rect.height);
            const factor=min(div(sw,r(w)),div(sh,r(h)));
            const ox=mid(sub(sw,mul(r(w),factor)),r(0)), oy=mid(sub(sh,mul(r(h),factor)),r(0));
            const sx=sub(sub(cssPixel(ev.clientX),cssPixel(rect.left)),ox);
            const sy=sub(sub(cssPixel(ev.clientY),cssPixel(rect.top)),oy);
            return unproject(div(sx,factor),div(sy,factor));
        }
        return {project,eventPoint};
    }
    // Cosmetic positions are rounded only AFTER the rational-to-viewport map.
    function screen(a) {
        const z=a.n*1000000n/a.d;
        return Number(z>1000000000000n?1000000000000n:z< -1000000000000n?-1000000000000n:z)/1000000;
    }
    const pointString=p=>'('+p.join(', ')+')';
    const flag=x=>x?'yes':'no';
    const present=(x,empty='—')=>x===null||x===undefined?empty:String(x);
    function attach(doc,data) {
        const $=id=>doc.getElementById(id);
        const el=(tag,txt)=>{const n=doc.createElement(tag); if(txt!==undefined)n.textContent=String(txt);return n;};
        const sv=(tag,attrs={},txt)=>{const n=doc.createElementNS('http://www.w3.org/2000/svg',tag);
            for(const [k,v] of Object.entries(attrs)) n.setAttribute(k,String(v));
            if(txt!==undefined) n.textContent=String(txt);return n;};
        const note=(parent,txt)=>parent.append(el('p',txt));
        function options(id,labels,active) {
            const node=$(id); node.replaceChildren();
            labels.forEach((label,i)=>{const opt=el('option',label);opt.value=String(i);node.append(opt);});
            node.value=String(active);
        }
        function table(parent,heads,rows,identify) {
            const wrap=el('div'), output=el('table'), header=el('thead'), body=el('tbody'), tr=el('tr');
            wrap.setAttribute('class','scroll-table');
            heads.forEach(h=>{const th=el('th',h);th.setAttribute('scope','col');tr.append(th);});
            header.append(tr);output.append(header,body);
            rows.forEach((row,i)=>{
                const tr=el('tr'); if(identify) {const [key,value]=identify(i);tr.setAttribute(key,value);}
                for(const cell of row) {const td=el('td'); if(cell && typeof cell==='object')td.append(cell); else td.textContent=String(cell);tr.append(td);}
                body.append(tr);
            });
            wrap.append(output);parent.append(wrap);
        }
        function details(parent,label,value) {
            const d=el('details'); d.append(el('summary',label),el('pre',JSON.stringify(value,null,2)));parent.append(d);
        }
        function styleText(id,label,kind) { const n=$(id);n.textContent=label;n.setAttribute('class','status '+kind); }
        let world, bridge, coupling, pair, spec, analysis, candidate, frame;
        let point, nearest, edit, reference=0, dragging=null, lastDragTarget=null, route='';
        function currentCoupling() {return analysis.couplings[coupling];}
        function exactResult() {return query(analysis,{candidate:candidate.id,point});}
        function state() {return {world,candidate:candidate.id,coupling,pair,point:[...point],nearest,edit};}
        function tickPlot(svg,w,h) {
            for(let x=0;x<=w;x+=40) svg.append(sv('line',{x1:x,x2:x,y1:0,y2:h,class:'grid'}));
            for(let y=0;y<=h;y+=40) svg.append(sv('line',{x1:0,x2:w,y1:y,y2:y,class:'grid'}));
        }
        function visual(p,coords) {return coords.project(p).map(screen);}
        function shape(svg,comp,siteAt,coords,side) {
            const color=side?'right':'left';
            if(comp.simplex?.length>=3) {
                const pts=comp.simplex.map(siteAt);
                if(pts.every(Boolean)) svg.append(sv('polygon',{points:pts.map(p=>visual(p,coords).join(',')).join(' '),class:color+' hull'}));
            }
            const edges=[...(comp.draw_edges||[])];
            if(comp.simplex?.length===2) edges.push(comp.simplex);
            for(const [a,b] of edges) {
                const p=siteAt(a),q=siteAt(b);if(!p||!q) continue;
                const [x1,y1]=visual(p,coords),[x2,y2]=visual(q,coords);
                svg.append(sv('line',{x1,y1,x2,y2,class:color+' segment'}));
            }
        }
        function marker(svg,x,y,label,color,active,attrs={},drawLabel=true) {
            if(active) svg.append(sv('circle',{cx:x,cy:y,r:12,class:'halo'}));
            const circle=sv('circle',{cx:x,cy:y,r:5.5,class:color+' site',...attrs});
            circle.append(sv('title',label));svg.append(circle);
            if(drawLabel) {
                const available=Number(svg.getAttribute('data-width'));
                const alignRight=x>available*0.75;
                const name=label.length>32?label.slice(0,31)+'…':label;
                svg.append(sv('text',{x:x+(alignRight?-10:10),y:y-8,'text-anchor':alignRight?'end':'start',class:'site-label'},name));
            }
        }
        function drawComponents() {
            const cp=currentCoupling(), cdec=(spec.couplings||[])[coupling];
            spec.components.forEach((c,k)=>{
                const id=k?'right':'left', svg=$(id+'-plot'), rep=analysis.components[k];
                $(id+'-title').textContent=c.id;
                const family=c.family?c.family+' · ':'';
                $(id+'-desc').textContent=family+rep.classes.length+' quotient classes'+(rep.simplex?' · '+rep.simplex.dimension+'-simplex':'');
                svg.replaceChildren(); svg.setAttribute('data-width',500);tickPlot(svg,500,220);
                const coords=viewport(c.states.map(name=>c.anchors[name]),500,220);
                shape(svg,c,name=>c.anchors[name],coords,k);
                let pairedName;
                if(cp) {const l=spec.lenses[k?cdec.right:cdec.left]; pairedName=l.states[cdec.pairs[pair][k]];}
                for(const group of rep.classes) {
                    const name=group[0], [x,y]=visual(c.anchors[name],coords);
                    const global=analysis.pushout.maps[k][c.states.indexOf(name)];
                    marker(svg,x,y,group.join(' ≡ '),id,nearest.ties.includes(global)||group.includes(pairedName),{},rep.classes.length<=18);
                }
                const info=$(id+'-info'); info.replaceChildren();
                if(c.simplex) note(info,'Continuous hull of '+c.simplex.join(', ')+'. Every convex combination λᵢ ≥ 0, Σλᵢ = 1 denotes a point.');
                note(info,'Local δ² '+present(rep.metrics.delta2,'∞')+' · ρ '+present(rep.metrics.rho,'∞')+' · μ '+rep.metrics.mu);
            });
        }
        function drawComposite() {
            const svg=$('plot');svg.replaceChildren();svg.setAttribute('data-width',WIDTH);
            tickPlot(svg,WIDTH,HEIGHT);
            const anchors=candidate.anchors||[];
            if(!anchors.length) {svg.append(sv('text',{x:30,y:155,class:'unavailable'},'No consistent composite coordinates')); return;}
            spec.components.forEach((c,k)=>shape(svg,c,name=>anchors[analysis.pushout.maps[k][c.states.indexOf(name)]],frame,k));
            const seamIndices=new Set(spec.interface.map(row=>analysis.pushout.maps[0][spec.components[0].states.indexOf(row.left)]));
            anchors.forEach((site,i)=>{
                const [x,y]=visual(site,frame), names=analysis.pushout.classes[i];
                const color=seamIndices.has(i)?'seam':(names[0].startsWith('0:')?'left':'right');
                marker(svg,x,y,'#'+i+' '+names.join(' ≡ '),color,nearest.ties.includes(i),{'data-site':i},anchors.length<=16);
            });
            const cont=candidate.continuous;
            if(cont) {
                const hull=cont.hull_intersection;
                if(hull && !hull.allowed && hull.vertices.length) {
                    const pts=hull.vertices.map(p=>visual(p,frame));
                    const path=pts.length>1?sv(pts.length>2?'polygon':'polyline',{points:pts.map(p=>p.join(',')).join(' '),class:'bad-hull'}):
                        sv('circle',{cx:pts[0][0],cy:pts[0][1],r:9,class:'bad-hull'});
                    path.append(sv('title','Undeclared intersection of closed simplices'));svg.append(path);
                }
                for(const collision of cont.mark_collisions) {
                    const [x,y]=visual(collision.point,frame);
                    const ring=sv('circle',{cx:x,cy:y,r:9,class:'bad-hull'});
                    ring.append(sv('title',collision.state+' in the simplex on side '+collision.simplex_side));svg.append(ring);
                }
            }
            const [x,y]=visual(point,frame);
            svg.append(sv('path',{d:'M '+(x-10)+' '+y+' h 20 M '+x+' '+(y-10)+' v 20',class:'pointer'}));
        }
        function drawSelection() {
            $('px').value=point[0];$('py').value=point[1];
            const ties=nearest.ties;
            $('selection').textContent=ties.length===0?'Coordinates unavailable':ties.length>1?'Tie · '+ties.map(i=>'#'+i).join(', '):'Target #'+ties[0];
            $('site-names').textContent=ties.map(i=>analysis.pushout.classes[i].join(' ≡ ')).join('  /  ');
            $('distance').textContent=present(nearest.distance2);
            $('drag-route').textContent=route;
            const bary=$('barycentric');bary.replaceChildren();
            const anchors=candidate.anchors;
            if(anchors) spec.components.forEach((c,k)=>{
                if(!c.simplex) return;
                const verts=c.simplex.map(name=>anchors[analysis.pushout.maps[k][c.states.indexOf(name)]]);
                const status=barycentric(verts,point);
                const label=status===null?'Non-independent transformed vertices':
                    status.weights===null?'Outside the affine hull':
                    (status.inside?'In the closed simplex':'Outside the closed simplex')+' · λ = ('+status.weights.join(', ')+')';
                note(bary,c.id+' ('+c.simplex.join(', ')+') · '+label);
            });
            if(anchors) {
                const result=noise(anchors[reference],point,candidate.metrics);
                const guard=(safe)=>safe?'within open guarantee':'at or beyond threshold';
                $('noise').textContent='From #'+reference+' · ‖Δ‖∞ = '+result.linf+' ('+guard(result.linfSafe)+') · ‖Δ‖₂² = '+result.euclidean2+' ('+guard(result.euclideanSafe)+')';
            } else $('noise').textContent='Displacement unavailable.';
            drawComposite();drawComponents();drawPair();
        }
        function drawPair() {
            const cp=currentCoupling();$('coupling-controls').hidden=!cp;
            $('no-coupling').hidden=Boolean(cp);
            if(!cp) return;
            const dec=spec.couplings[coupling], [l,r]=dec.pairs[pair];
            const left=spec.lenses[dec.left], right=spec.lenses[dec.right];
            $('pair-state').value=String(pair);
            $('view').value=String(cp.lens.get[pair]);
            $('sync-left').textContent=left.states[l]+' → '+left.views[left.get[l]];
            $('sync-right').textContent=right.states[r]+' → '+right.views[right.get[r]];
            $('edit-result').textContent=edit?'put('+edit.state+', '+edit.view+') = '+present(edit.put,'undefined'):'';
        }
        function put(view) {
            const q={candidate:candidate.id,point,state:pair,coupling,view};
            const result=query(analysis,q);
            edit={state:pair,view,put:result.put};
            if(result.put!==null) pair=result.put;
            return result.put;
        }
        function move(p,asDrag) {
            point=vector(p).map(fmt); nearest=exactResult();
            const key=nearest.ties.join('/');
            if(!asDrag || key!==lastDragTarget) {
                const vs=currentCoupling() && nearest.selected!==null?viewsForClass(spec,analysis,coupling,nearest.selected):[];
                if(vs.length===1) {
                    const out=put(vs[0]);route=out===null?'No lift for this edit.':'Applied shared view '+currentCoupling().lens.views[vs[0]]+'.';
                } else {
                    edit=null;route=!currentCoupling()?'':nearest.ties.length>1?'Tied targets leave the pair unchanged.':
                        nearest.selected===null?'No target selected.':vs.length?'Target names imply different views.':'Target has no declared view-name match.';
                }
            }
            lastDragTarget=key; $('input-error').textContent='';drawSelection();
        }
        function chooseCoupling(k) {
            coupling=k;pair=0;edit=null;route='';lastDragTarget=null;
            if(currentCoupling()) {
                const lens=currentCoupling().lens;
                options('pair-state',lens.states,0);options('view',lens.views,lens.get[0]);
            }
            drawSelection();
        }
        function drawContinuous() {
            const root=$('continuous'), c=candidate.continuous;root.replaceChildren();
            if(!c) {note(root,'Continuous intersection verdict unavailable.');return;}
            const title=el('strong',c.faithful?'Faithful continuous placement':'Collision in continuous placement');
            title.setAttribute('class',c.faithful?'verdict safe':'verdict clash');root.append(title);
            const m=candidate.metrics;
            if(m) note(root,'Finite-target D2 margin · μ = '+m.mu+'. The continuous verdict checks every point of the declared closed simplices.');
            const side=k=>k===0?'Left':'Right';
            if(c.mark_collisions.length) table(root,['Marked state','Simplex','Point','Barycentric weights',''],c.mark_collisions.map((collision,i)=>{
                const inspect=el('button','Inspect point');inspect.setAttribute('type','button');
                inspect.setAttribute('data-inspect-collision',i);
                inspect.addEventListener('click',()=>move(collision.point,false));
                return [side(collision.side)+' · '+collision.state,side(collision.simplex_side),pointString(collision.point),
                    JSON.stringify(collision.barycentric),inspect];
            }));
            const h=c.hull_intersection;
            if(h) {
                note(root,'Closed-hull intersection · dimension '+h.dimension+' · allowed by the interface '+flag(h.allowed));
                note(root,'Intersection vertices · '+JSON.stringify(h.vertices));
            }
        }
        function stats() {
            drawContinuous();
            const m=candidate.metrics;
            const entries=[
                ['δ²','Minimum site distance²',m?present(m.delta2,'∞'):'—'],
                ['r²','Critical Euclidean radius²',m?present(m.radius2,'∞'):'—'],
                ['ρ','L∞ pointer radius',m?present(m.rho,'∞'):'—'],
                ['μ','Scale-normalized margin',m?m.mu:'—'],
                ['κ','Candidate sensitivity',m?present(m.sensitivity,'∞'):'—'],
                ['L','Viewport span',m?m.scale:'—']
            ];
            const root=$('metrics');root.replaceChildren();
            for(const [symbol,label,value] of entries) {const d=el('div');d.append(el('small',symbol+' · '+label),el('strong',value));root.append(d);}
            const gain=candidate.gain;
            $('gain').textContent=gain?'Margin relative to '+gain.baseline+' · '+(gain.from_zero?'positive from zero':present(gain.ratio,'undefined (zero baseline)')+(gain.ratio!==null?'×':'')):'Margin gain unavailable';
            $('candidate-id').textContent=candidate.id;
            $('contract').textContent=spec.bridges[bridge].kind+' bridge · '+spec.bridges[bridge].contract+' contract';
            styleText('admission',candidate.admitted?'Admitted':'Rejected',candidate.admitted?'good':'bad');
            $('reasons').textContent=candidate.reasons.join(' · ');
            const summary=$('checks');summary.replaceChildren();
            table(summary,['Law / check','Left','Right'],[
                ['Invertible',...candidate.checks.invertible.map(flag)],['Bridge contract',...candidate.checks.contract.map(flag)],
                ...Object.entries(candidate.retained||{}).map(([key,v])=>[key,...v.map(flag)]),
                ['Matrix cond∞',...candidate.condition_inf.map(x=>present(x))]
            ]);
            note(summary,'Interface coordinates agree · '+flag(candidate.checks.seam));
            details(summary,'Exact affine maps',candidate.maps);
            const ledger=$('ledger');ledger.replaceChildren();
            const resolve=(rows,id)=>{const row=rows.find(r=>r.id===id);return row?row.tier+' · '+present(row.protocol,'unavailable'):'—';};
            table(ledger,['Query','Left','Right','Composite'],spec.queries.map(q=>[q.id,
                ...analysis.components.map(c=>resolve(c.ledger,q.id)),resolve(candidate.ledger,q.id)]));
            const frontier=$('frontier');frontier.replaceChildren();
            table(frontier,['Bridge','Native','Depth','Crossings','μ','Pareto'],analysis.candidates.map(c=>[
                c.id,c.a_count,c.reader?present(c.reader.depth,'unsolved'):'—',present(c.spatial_crossings),c.metrics?c.metrics.mu:'—',
                analysis.pareto.includes(c.id)?'yes':c.eligible?'dominated':'ineligible']));
            note(frontier,'Optimal family sensitivity · '+present(analysis.intrinsic_condition,'∞'));
            if(candidate.reader) {
                note(frontier,'Selected bridge · spatial depth '+present(candidate.reader.depth,'unsolved')+
                    ' · coordinate-only depth '+present(candidate.reader.sequential_depth,'unsolved'));
                details(frontier,'Per-case probe outputs',candidate.reader);
            }
            const push=$('pushout');push.replaceChildren();
            note(push,'Faithful on both sides · '+flag(analysis.pushout.faithful)+'   /   interface quotient exact · '+flag(analysis.pushout.interface_exact));
            table(push,['Class','Tagged states','Anchor'],analysis.pushout.classes.map((c,i)=>['#'+i,c.join(' ≡ '),candidate.anchors?pointString(candidate.anchors[i]):'—']));
            const order=$('order-reflection');order.replaceChildren();
            const reflection=analysis.pushout.order_reflection;
            if(reflection) {
                note(order,'Reflects local order · '+reflection.map((v,k)=>(k?'Right':'Left')+' · '+flag(v)).join('  /  '));
                analysis.pushout.order_reflection_witnesses.forEach((w,k)=>{
                    if(w) note(order,(k?'Right':'Left')+' · '+w[0]+' ≤ '+w[1]+' in the glued order only.');
                });
            }
            details(push,'Kernels, equality bleed and affine rank',{pushout:analysis.pushout,affine:analysis.affine});
        }
        function drawAtlasGraph(parent,system,report) {
            // Coordinates in this incidence diagram are cosmetic. The algebraic
            // decisions and edge orientation use the certified chart indices.
            const svg=sv('svg',{viewBox:'0 0 560 214',role:'img',
                'aria-label':'Directed chart transitions, cycle defects, and cuts in the minimum flat partition'});
            const names=system.charts, positions=names.map((name,i)=>{
                const theta=2*Math.PI*i/names.length-Math.PI/2;
                return names.length===1?[280,107]:[280+174*Math.cos(theta),107+73*Math.sin(theta)];
            });
            const defs=sv('defs');
            for(const [id,color] of [['regular','#496d69'],['defect','#a84826']]) {
                const marker=sv('marker',{id:'arrow-'+id,viewBox:'0 0 10 10',refX:8,refY:5,
                    markerWidth:6,markerHeight:6,orient:'auto'});
                marker.append(sv('path',{d:'M0 0 L10 5 L0 10 Z',fill:color}));defs.append(marker);
            }
            svg.append(defs);
            const edgeTypes=new Map(report.defects.map(d=>[d.edge,d]));
            const multiplicities=new Map();
            for(const e of system.edges) {
                const u=names.indexOf(e.source),v=names.indexOf(e.target);
                const key=Math.min(u,v)+'/'+Math.max(u,v);
                const multiplicity=multiplicities.get(key)||0;
                multiplicities.set(key,multiplicity+1);
                const [x,y]=positions[u],[x2,y2]=positions[v];
                let path,lx,ly;
                if(u===v) {
                    const radius=23+10*multiplicity;
                    path='M '+(x+8)+' '+(y-3)+' C '+(x+radius*2)+' '+(y-radius)+' '+(x+radius*2)+' '+(y+radius)+' '+(x+8)+' '+(y+3);
                    lx=x+radius*1.65;ly=y-4;
                } else {
                    const dx=x2-x,dy=y2-y,length=Math.hypot(dx,dy);
                    const bend=multiplicity*(u<v?22:-22);
                    const cx=(x+x2)/2-dy/length*bend,cy=(y+y2)/2+dx/length*bend;
                    const d1=Math.hypot(cx-x,cy-y),d2=Math.hypot(cx-x2,cy-y2);
                    const sx=x+(cx-x)/d1*10,sy=y+(cy-y)/d1*10;
                    const ex=x2+(cx-x2)/d2*13,ey=y2+(cy-y2)/d2*13;
                    path='M '+sx+' '+sy+' Q '+cx+' '+cy+' '+ex+' '+ey;
                    lx=(x+x2+2*cx)/4;ly=(y+y2+2*cy)/4-5;
                }
                const defect=edgeTypes.get(e.id),cut=report.cut_edges.includes(e.id);
                const attr={d:path,fill:'none',stroke:defect?'#a84826':'#496d69','stroke-width':defect?2.6:1.5,
                    'marker-end':'url(#arrow-'+(defect?'defect':'regular')+')'};
                if(cut) {attr['data-cut']=e.id;attr['stroke-dasharray']='5 3';}
                if(defect) attr['data-defect']=e.id;
                const link=sv('path',attr);
                link.append(sv('title',e.id+' · '+e.source+' → '+e.target+' · '+JSON.stringify(e.matrix)+' + '+JSON.stringify(e.offset)));
                svg.append(link);
                if(system.edges.length<=12) svg.append(sv('text',{x:lx,y:ly,'text-anchor':'middle',class:'site-label'},e.id));
            }
            names.forEach((name,i)=>{
                const [x,y]=positions[i],index=report.minimum_blocks.findIndex(b=>b.includes(name));
                const node=sv('circle',{cx:x,cy:y,r:8,fill:index<0?'#617371':['#146b65','#a84826','#88620e','#585d91'][index%4],
                    stroke:'#fff','stroke-width':1.5,'data-chart':name});
                node.append(sv('title',name+(index<0?' · no flat block':' · block index '+index)));svg.append(node);
                if(names.length<=18) svg.append(sv('text',{x:x+12,y:y+12,class:'site-label'},name));
            });
            parent.append(svg);
            note(parent,'Arrows follow declared transition directions. Rust edges have nonidentity residuals. Dashed edges cross partition blocks.');
        }
        function drawAtlas() {
            const atlas=$('atlas'),a=analysis.atlas;atlas.replaceChildren();
            if(!a){note(atlas,'No chart atlas declared for this input.');return;}
            drawAtlasGraph(atlas,spec.atlas,a);
            note(atlas,'Flat · '+flag(a.flat)+'    /    Valid faces · '+flag(a.face_valid)+'    /    Admissible · '+flag(a.admissible));
            note(atlas,'Global affine frame · '+flag(a.global_affine)+'    /    Global Euclidean frame · '+flag(a.global_euclidean));
            const h=el('h3','Minimum connected induced flat blocks');atlas.append(h);
            const blocks=el('div');blocks.setAttribute('class','blocks');
            a.minimum_blocks.forEach(block=>blocks.append(el('span',block.join(' · '))));atlas.append(blocks);
            note(atlas,a.minimum_block_count===null?'No connected induced flat partition exists.':
                'Block count '+a.minimum_block_count+' · Cut edges '+(a.cut_edges.join(', ')||'none'));
            if(a.block_gauges?.length) {
                atlas.append(el('h3','Local chart to block-frame gauges'));
                table(atlas,['Chart','Block index','Matrix','Offset'],a.block_gauges.map(g=>[g.chart,g.block,JSON.stringify(g.matrix),JSON.stringify(g.offset)]),
                    i=>['data-block-gauge',a.block_gauges[i].chart]);
            }
            if(a.block_bridges?.length) {
                atlas.append(el('h3','Transitions between block frames'));
                table(atlas,['Edge','From block','To block','Matrix','Offset'],a.block_bridges.map(b=>[b.edge,b.source_block,b.target_block,JSON.stringify(b.matrix),JSON.stringify(b.offset)]),
                    i=>['data-block-bridge',a.block_bridges[i].edge]);
            }
            if(!a.admissible) note(atlas,'The declared atlas fails its contract. The partition and frame calculations describe the transition graph.');
            atlas.append(el('h3','Cycle defects'));
            if(a.defects.length) table(atlas,['Edge','Residual matrix','Residual offset'],a.defects.map(d=>[d.edge,JSON.stringify(d.matrix),JSON.stringify(d.offset)]));
            else note(atlas,'Every fundamental cycle has identity residual.');
            if(a.faces.length) table(atlas,['Declared face','Identity','Matrix','Offset'],a.faces.map(f=>[f.index,flag(f.identity),JSON.stringify(f.matrix),JSON.stringify(f.offset)]));
            details(atlas,'Chart transitions and forest gauges',{edges:spec.atlas.edges,gauges:a.gauges});
        }
        function drawLaws() {
            const parent=$('lens-laws');parent.replaceChildren();
            const rows=[...analysis.lenses.map(l=>['lens',l.id,l]),
                ...analysis.couplings.map(c=>['coupling',c.id,c.laws]),...analysis.sequential.map(s=>['sequential',s.id,s.laws])];
            if(!rows.length){note(parent,'No finite lens declared for this input.');return;}
            table(parent,['Kind','Lens','Total','GetPut','PutGet','PutPut'],rows.map(([kind,id,l])=>[kind,id,...['total','GetPut','PutGet','PutPut'].map(law=>flag(l[law]))]));
            if(analysis.couplings.length) table(parent,['Coupling','Closed','Closure witness','Synchronized','Sync witness'],analysis.couplings.map(c=>[
                c.id,flag(c.closed),present(c.closure_witness&&JSON.stringify(c.closure_witness)),flag(c.synchronized),present(c.sync_witness&&JSON.stringify(c.sync_witness))]));
            for(const [kind,id,l] of rows) {
                const failures=Object.entries(l.witnesses).filter(([,value])=>value!==null);
                if(failures.length) note(parent,id+' · '+failures.map(([law,w])=>law+' '+JSON.stringify(w)).join('  /  '));
                details(parent,kind+' '+id+' · fiber sizes and law witnesses',l);
            }
        }
        function chooseBridge(i) {
            bridge=i;candidate=analysis.candidates[i];frame=viewport(candidate.anchors||[]);
            const seam=spec.interface[0], idx=seam?analysis.pushout.maps[0][spec.components[0].states.indexOf(seam.left)]:0;
            reference=idx;options('reference',(candidate.anchors||[]).map((_,j)=>'#'+j+' '+analysis.pushout.classes[j].join(' ≡ ')),idx);
            point=vector(candidate.anchors?.[idx]||[0,0]).map(fmt);
            nearest=exactResult();edit=null;route='';lastDragTarget=null;dragging=null;
            $('input-error').textContent='';stats();drawSelection();
        }
        function chooseWorld(i) {
            world=i;spec=data.specs[i];analysis=data.certificates[i].analysis;
            const wide=data.wide_integers?.[i]||[];
            if(wide.length) {
                spec=JSON.parse(JSON.stringify(spec));
                for(const [path,text] of wide) {
                    const owner=path.slice(0,-1).reduce((current,key)=>current[key],spec);
                    owner[path[path.length-1]]=text;
                }
            }
            coupling=0;pair=0;
            options('bridge',analysis.candidates.map(x=>x.id),0);
            options('coupling',analysis.couplings.map(x=>x.id),0);
            $('world-title').textContent=spec.title || spec.id;
            $('world-id').textContent=spec.id;
            chooseBridge(0);chooseCoupling(0);drawAtlas();drawLaws();
        }
        function listen(id,type,fn) {$(id).addEventListener(type,fn);}
        listen('reference','change',e=>{reference=Number(e.target.value);drawSelection();});
        listen('world','change',e=>chooseWorld(Number(e.target.value)));
        listen('bridge','change',e=>chooseBridge(Number(e.target.value)));
        listen('coupling','change',e=>chooseCoupling(Number(e.target.value)));
        listen('pair-state','change',e=>{pair=Number(e.target.value);edit=null;route='';lastDragTarget=null;drawSelection();});
        listen('apply-view','click',()=>{put(Number($('view').value));route='';lastDragTarget=null;drawSelection();});
        const submit=()=>{try{move([$('px').value.trim(),$('py').value.trim()],false);}catch(err){$('input-error').textContent=err.message;}};
        listen('apply-point','click',submit);
        for(const field of ['px','py']) listen(field,'keydown',e=>{if(e.key==='Enter')submit();});
        const plot=$('plot'), drag=e=>move(frame.eventPoint(plot.getBoundingClientRect(),e),true);
        listen('plot','pointerdown',e=>{
            if(e.button!==0 || dragging!==null) return;
            e.preventDefault();dragging=e.pointerId;lastDragTarget=null;plot.setPointerCapture(dragging);drag(e);
        });
        listen('plot','pointermove',e=>{if(dragging===e.pointerId)drag(e);});
        function end(e,apply) {
            if(dragging!==e.pointerId)return;
            if(apply)drag(e);
            dragging=null;if(plot.hasPointerCapture(e.pointerId))plot.releasePointerCapture(e.pointerId);
        }
        listen('plot','pointerup',e=>end(e,true));
        listen('plot','pointercancel',e=>end(e,false));
        listen('plot','lostpointercapture',e=>{if(dragging===e.pointerId)dragging=null;});
        options('world',data.specs.map(s=>s.id+' · '+s.title),0);chooseWorld(0);
        return {state};
    }
    globalThis.Q81=Object.freeze({query,viewsForClass,viewport,barycentric,noise,attach});
    if(typeof document!=='undefined') attach(document,JSON.parse(document.getElementById('q81-data').textContent));
})();
