/* Generic map-driven interaction for the Q54 scene grammar. No family dispatch. */
(function (root) {
  "use strict";

  function makeModel(bundle) {
    const data = bundle.interaction;
    if (!data || !Array.isArray(data.operations) || !data.operations.length) {
      throw new Error("Interaction needs at least one operation");
    }
    const views = new Map(bundle.views.map(view => [view.id, view]));
    const sourceNodes = new Map(views.get(data.source_view).nodes.map(node => [node.id, node]));
    const targetNodes = new Map(views.get(data.target_view).nodes.map(node => [node.id, node]));
    let source = data.initial_source;
    let target = data.initial_target;
    let operation = 0;
    let witness = null;
    let chosenOutcome = null;
    if (!sourceNodes.has(source) || !targetNodes.has(target)) throw new Error("Unknown initial node");
    function selectedOperation() { return data.operations[operation]; }
    function stepAt(node) {
      const steps = selectedOperation().steps;
      return Object.prototype.hasOwnProperty.call(steps, node) ? steps[node] : null;
    }
    function snapshot() {
      const preview = stepAt(source);
      return {
        source, target, operation, witness, chosenOutcome,
        operationName: selectedOperation().name,
        projected: data.projection[source], preview,
        previewTarget: preview === null ? "bottom" : data.projection[preview],
        outcomes: (selectedOperation().outcomes[target] || []).map(outcome => ({...outcome})),
        steps: {...selectedOperation().steps}
      };
    }
    return {
      snapshot,
      sourceLabel: id => sourceNodes.has(id) ? String(sourceNodes.get(id).label) : String(id),
      targetLabel: id => targetNodes.has(id) ? String(targetNodes.get(id).label) : String(id),
      selectSource(id) {
        if (!sourceNodes.has(id)) throw new Error("Unknown source node");
        source = id; target = data.projection[id]; witness = null; chosenOutcome = null;
      },
      selectTarget(id) {
        if (!targetNodes.has(id)) throw new Error("Unknown related node");
        target = id; witness = null; chosenOutcome = null;
      },
      selectOperation(index) {
        if (!Number.isInteger(index) || index < 0 || index >= data.operations.length) throw new Error("Unknown operation");
        operation = index; witness = null; chosenOutcome = null;
      },
      selectOutcome(index) {
        const outcomes = selectedOperation().outcomes[target] || [];
        if (!Number.isInteger(index) || index < 0 || index >= outcomes.length) throw new Error("Unknown outcome");
        const outcome = outcomes[index];
        if (!sourceNodes.has(outcome.witness)) throw new Error("Unknown witness source");
        source = outcome.witness; witness = source; chosenOutcome = index;
      },
      apply() {
        if (data.projection[source] !== target) return false;
        const next = stepAt(source);
        if (next === null) return false;
        if (!sourceNodes.has(next)) throw new Error("Edit destination is not a source node");
        source = next; target = data.projection[source]; witness = null; chosenOutcome = null;
        return true;
      },
      reset() {
        source = data.initial_source; target = data.initial_target; operation = 0;
        witness = null; chosenOutcome = null;
      }
    };
  }

  function mount(bundle, doc) {
    if (!bundle.interaction) return null;
    const data = bundle.interaction;
    const model = makeModel(bundle);
    const svgs = new Map(Array.from(doc.querySelectorAll("svg[data-view-id]")).map(svg => [svg.dataset.viewId, svg]));
    const sourceSVG = svgs.get(data.source_view), targetSVG = svgs.get(data.target_view);
    const sourceEls = new Map(Array.from(sourceSVG.querySelectorAll(".node")).map(node => [node.dataset.nodeId, node]));
    const targetEls = new Map(Array.from(targetSVG.querySelectorAll(".node")).map(node => [node.dataset.nodeId, node]));
    const select = doc.getElementById("operation-select");
    const apply = doc.getElementById("apply-edit");
    const status = doc.getElementById("step-status");
    const outcomeStatus = doc.getElementById("outcome-status");
    const outcomeButtons = doc.getElementById("outcome-buttons");
    const NS = "http://www.w3.org/2000/svg";
    const ids = new Map([[sourceSVG,"q54-source-arrow"],[targetSVG,"q54-target-arrow"]]);

    function svgElement(name, attrs, text) {
      const element = doc.createElementNS(NS, name);
      Object.entries(attrs || {}).forEach(([key, value]) => element.setAttribute(key, String(value)));
      if (text !== undefined) element.textContent = String(text);
      return element;
    }
    function attachMarkers(svg, color) {
      const defs = svgElement("defs");
      const marker = svgElement("marker",{id:ids.get(svg),viewBox:"0 0 10 10",refX:9,refY:5,markerWidth:7,markerHeight:7,orient:"auto-start-reverse"});
      marker.append(svgElement("path",{d:"M 0 0 L 10 5 L 0 10 z",fill:color}));
      defs.append(marker); svg.prepend(defs);
    }
    attachMarkers(sourceSVG,"#087e72"); attachMarkers(targetSVG,"#ba6500");
    function bounds(element) {
      return {x:Number(element.dataset.x),y:Number(element.dataset.y),w:Number(element.dataset.width),h:Number(element.dataset.height)};
    }
    function route(from, to, ordinal) {
      const a = bounds(from), b = bounds(to);
      if (from === to) {
        const cx = a.x+a.w/2;
        return {d:`M ${cx-20} ${a.y} C ${cx-65} ${a.y-43}, ${cx+65} ${a.y-43}, ${cx+20} ${a.y}`,
                x:cx,y:a.y-32};
      }
      if (Math.abs(a.y-b.y)<10) {
        const sy=a.y, ty=b.y, ax=a.x+a.w/2, bx=b.x+b.w/2;
        const apex = Math.min(sy,ty)-34-7*(ordinal%2);
        return {d:`M ${ax} ${sy} C ${ax} ${apex}, ${bx} ${apex}, ${bx} ${ty}`,x:(ax+bx)/2,y:apex+3};
      }
      const side=Math.max(a.x+a.w,b.x+b.w)+18+6*(ordinal%3);
      const ay=a.y+a.h/2, by=b.y+b.h/2;
      return {d:`M ${a.x+a.w} ${ay} C ${side} ${ay}, ${side} ${by}, ${b.x+b.w} ${by}`,x:side-4,y:(ay+by)/2};
    }
    function activate(element, action) {
      element.setAttribute("role","button"); element.setAttribute("tabindex","0");
      element.addEventListener("click",action);
      element.addEventListener("keydown",event => {
        if (event.key === "Enter" || event.key === " ") { event.preventDefault(); action(); }
      });
    }
    function clearClasses() {
      for (const element of [...sourceEls.values(),...targetEls.values()]) {
        element.classList.remove("selected","projected","preview","ambiguous","outcome","witness","pulse");
        element.setAttribute("aria-pressed","false");
      }
    }
    function flag(map,id,cls) {
      const node=map.get(id); if(node) node.classList.add(cls);
    }
    function reason(index) {
      model.selectOutcome(index); redraw();
      const node=sourceEls.get(model.snapshot().source);
      node.classList.add("pulse");
      node.scrollIntoView({block:"nearest",inline:"nearest",behavior:"smooth"});
    }
    function drawSource(state) {
      const layer=sourceSVG.querySelector(".dynamic-edges"); layer.replaceChildren();
      let ordinal=0;
      for (const [from,to] of Object.entries(state.steps)) {
        if(to===null) continue;
        const a=sourceEls.get(from), b=sourceEls.get(to); if(!a || !b) continue;
        const points=route(a,b,ordinal++);
        const path=svgElement("path",{d:points.d,class:"operation-path"+(from===state.source && state.projected===state.target?" active":""),
          "data-edge-id":`step-${from}`,"data-from":from,"data-to":to,"marker-end":`url(#${ids.get(sourceSVG)})`});
        path.append(svgElement("title",{},`${state.operationName}: ${model.sourceLabel(from)} → ${model.sourceLabel(to)}`));
        layer.append(path);
      }
    }
    function drawOutcomes(state) {
      const layer=targetSVG.querySelector(".dynamic-edges");
      const overlays=targetSVG.querySelector(".dynamic-overlays");
      layer.replaceChildren(); overlays.replaceChildren(); outcomeButtons.replaceChildren();
      state.outcomes.forEach((outcome,index) => {
        const from=targetEls.get(state.target),to=targetEls.get(outcome.node);
        if(!from || !to) throw new Error("An outcome does not name a supplied target node");
        flag(targetEls,outcome.node,"outcome");
        const geometry=route(from,to,index);
        const title=`Outcome ${index+1}: ${model.targetLabel(outcome.node)}. Reveal witness ${model.sourceLabel(outcome.witness)}.`;
        const attributes={d:geometry.d,"data-from":state.target,"data-to":outcome.node,"data-witness":outcome.witness,
          "data-outcome-index":index,"aria-label":title};
        const hit=svgElement("path",{...attributes,class:"outcome-hit"});
        hit.addEventListener("click",()=>reason(index)); layer.append(hit);
        const path=svgElement("path",{...attributes,class:"outcome-path","data-edge-id":`outcome-${index}`,
          "marker-end":`url(#${ids.get(targetSVG)})`});
        path.append(svgElement("title",{},title)); activate(path,()=>reason(index)); layer.append(path);
        overlays.append(svgElement("circle",{cx:geometry.x,cy:geometry.y,r:10,class:"edge-number"}));
        overlays.append(svgElement("text",{x:geometry.x,y:geometry.y+4,class:"edge-number-text"},index+1));
        const button=doc.createElement("button"); button.type="button";
        button.dataset.outcomeIndex=String(index); button.dataset.targetId=outcome.node; button.dataset.witness=outcome.witness;
        button.textContent=`${index+1}. ${model.targetLabel(outcome.node)} · reveal witness`;
        button.setAttribute("aria-label",title);
        if(state.chosenOutcome===index) button.classList.add("active");
        button.addEventListener("click",()=>reason(index)); outcomeButtons.append(button);
      });
    }
    function redraw() {
      const state=model.snapshot(); clearClasses(); select.value=String(state.operation);
      const hasSource = state.projected === state.target;
      flag(targetEls,state.target,"ambiguous");
      if (hasSource) {
        flag(sourceEls,state.source,"selected");
        flag(targetEls,state.projected,"projected");
        if(state.preview!==null) flag(sourceEls,state.preview,"preview");
        flag(targetEls,state.previewTarget,"preview");
        if(state.witness!==null) flag(sourceEls,state.witness,"witness");
        sourceEls.get(state.source).setAttribute("aria-pressed","true");
      }
      if(targetEls.has(state.target)) targetEls.get(state.target).setAttribute("aria-pressed","true");
      apply.disabled=!hasSource || state.preview===null;
      if (hasSource) {
        apply.textContent=state.preview===null?"Edit disabled":"Apply edit";
        const exact=state.preview===null
          ? `The edit is disabled at ${model.sourceLabel(state.source)}.`
          : `${state.operationName}: ${model.sourceLabel(state.source)} → ${model.sourceLabel(state.preview)}; image ${model.targetLabel(state.projected)} → ${model.targetLabel(state.previewTarget)}.`;
        const witnessText=state.witness===null?"":` Witness revealed: ${model.sourceLabel(state.witness)}.`;
        status.textContent=`Selected source: ${model.sourceLabel(state.source)}; related node: ${model.targetLabel(state.projected)}. ${exact}${witnessText}`;
      } else {
        apply.textContent="Choose a source";
        status.textContent=state.outcomes.length
          ? "Select an outcome below to inspect a source witness and preview its edit."
          : "This disabled-outcome marker has no source state to edit.";
      }
      outcomeStatus.textContent=`Selected related node: ${model.targetLabel(state.target)}. ${state.outcomes.length} possible outcome${state.outcomes.length===1?"":"s"}${state.outcomes.length?"; each arrow ends at its actual outcome node.":"; this tagged node has no source fiber."}`;
      drawSource(state); drawOutcomes(state);
      return state;
    }
    data.operations.forEach((operation,index)=>{
      const option=doc.createElement("option"); option.value=String(index); option.textContent=operation.name; select.append(option);
    });
    for(const [id,node] of sourceEls) activate(node,()=>{model.selectSource(id);redraw();});
    for(const [id,node] of targetEls) activate(node,()=>{model.selectTarget(id);redraw();});
    select.addEventListener("change",()=>{model.selectOperation(Number(select.value));redraw();});
    apply.addEventListener("click",()=>{
      if(model.apply()) {const state=redraw();flag(sourceEls,state.source,"pulse");flag(targetEls,state.projected,"pulse");}
    });
    doc.getElementById("reset-view").addEventListener("click",()=>{model.reset();redraw();});
    redraw();
    return {model,redraw};
  }

  const api={makeModel,mount};
  if(typeof module!=="undefined" && module.exports) module.exports=api;
  root.Q54Viewer=api;
  if(typeof document!=="undefined") {
    const element=document.getElementById("bundle-data");
    if(element) {
      try { root.q54Viewer=mount(JSON.parse(element.textContent),document); }
      catch(error) {
        const status=document.getElementById("step-status");
        if(status) status.textContent="The interaction data is invalid: "+error.message;
        throw error;
      }
    }
  }
})(typeof globalThis!=="undefined"?globalThis:this);
