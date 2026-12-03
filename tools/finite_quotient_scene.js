// Each class has one outcome for a given edit because the checked partition is stable.
function quotientScene(states, classes, commands, observations) {
  const byId = id => document.getElementById(id);
  const panel = byId("quotient-scene"), chooser = byId("quotient-class"), editMenu = byId("quotient-command");
  const byState = new Map(states.map((s, i) => [s, i]));
  const groupOf = new Map(classes.flatMap((b, i) => b.members.map(s => [s, i])));
  const classNames = classes.map(b => b.name);
  const moves = new Map(Array.from(commands, ([e, table]) => [e, classes.map(b => {
    const next = table[byState.get(b.members[0])];
    return next === null ? null : groupOf.get(states[next]);
  })]));
  const readings = classes.map(b => Array.from(observations, ([r, v]) => r + " = " + v[byState.get(b.members[0])]));
  const cycle = [];
  if (moves.size === 1 && classes.length <= 8) {
    const action = moves.values().next().value;
    let at = 0;
    while (at !== null && !cycle.includes(at)) { cycle.push(at); at = action[at]; }
    if (at !== cycle[0] || cycle.length !== classes.length) cycle.length = 0;
  }
  classNames.forEach((name, i) => chooser.add(new Option(name, i)));
  for (const edit of moves.keys()) editMenu.add(new Option(edit, edit));
  byId("quotient-command-label").hidden = !moves.size;
  let first, second, upcoming;

  function svg(parent, tag, attrs, text) {
    const elem = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [name, v] of Object.entries(attrs)) elem.setAttribute(name, v);
    if (text !== undefined) elem.textContent = text;
    parent.appendChild(elem);
    return elem;
  }

  function inspect(i) {
    chooser.value = String(i);
    const target = byId("target-choice");
    target.value = classNames[i];
    target.dispatchEvent(new Event("change"));
    draw();
  }

  function node(parent, i, x, y) {
    const selected = (i === first ? " first-state" : "") + (i === second ? " second-state" : "");
    const role = i === first && i === second ? "both" : i === first ? "first" : i === second ? "second" : "";
    const g = svg(parent, "g", {class:"class-node" + selected, transform:"translate("+x+" "+y+")", tabindex:0, role:"button",
      "aria-label":"Inspect " + classNames[i], "data-quotient-node":classNames[i]});
    svg(g,"title",{},classNames[i] + (role ? " · "+role+" current state" : "") + " · " + classes[i].members.join(", ") + " · " + readings[i].join(", "));
    svg(g,"rect",{x:-54,y:-25,width:108,height:50,rx:9});
    svg(g,"text",{class:"class-label",y:-3},classNames[i]);
    const details = readings[i].length === 1 ? readings[i][0].split(" = ").slice(1).join(" = ") : (role || classes[i].members.length + " sources");
    svg(g,"text",{class:"reading-label",y:15},details.length > 15 ? details.slice(0,13) + "…" : details);
    g.addEventListener("click", () => inspect(i));
    g.addEventListener("keydown", ev => { if (ev.key === "Enter" || ev.key === " ") {ev.preventDefault(); inspect(i);} });
  }

  function arrow(scene, i, command, path) {
    const next = command === upcoming && (i === first || i === second);
    svg(scene,"path",{d:path,class:"edge" + (next ? " next-edge" : ""), "data-quotient-edge":command,
      "marker-end":"url(#q-arrow-" + (next ? "next" : "base") + ")"});
  }

  function draw() {
    const focus = Number(chooser.value), command = editMenu.value;
    const visible = [...new Set([focus, first, second])];
    panel.dataset.layout = cycle.length ? "cycle" : "neighborhood";
    panel.replaceChildren();
    const scene = svg(panel,"svg",{viewBox:"0 0 660 " + (cycle.length ? 320 : visible.length * 92),
      role:"group","aria-label":cycle.length ? "Cycle of quotient classes under " + command : "Outgoing transitions for the selected classes"});
    const defs = svg(scene,"defs",{});
    for (const [name, color] of [["base","#6f8279"],["next","#a5440b"]]) {
      const marker = svg(defs,"marker",{id:"q-arrow-"+name,viewBox:"0 0 8 8",refX:7,refY:4,markerWidth:6,markerHeight:6,orient:"auto"});
      svg(marker,"path",{d:"M 0 0 L 8 4 L 0 8 z",fill:color});
    }
    if (cycle.length) {
      const points = cycle.map((_, j) => {
        if (cycle.length === 1) return [330,170];
        if (cycle.length === 2) return [j ? 480 : 180,160];
        const theta = 2*Math.PI*j/cycle.length-Math.PI/2;
        return [330+240*Math.cos(theta),160+112*Math.sin(theta)];
      });
      cycle.forEach((i, j) => {
        const [x,y] = points[j], [u,v] = points[(j+1)%points.length];
        let path;
        if (cycle.length===1) path="M 306 143 C 251 45 409 45 354 143";
        else if (cycle.length===2) {
          const side = j ? 1 : -1;
          path="M "+x+" "+(y+side*27)+" C "+x+" "+(y+side*110)+" "+u+" "+(v+side*110)+" "+u+" "+(v+side*27);
        } else {
          const dx=u-x, dy=v-y, t=Math.min(60/Math.abs(dx),31/Math.abs(dy));
          path="M "+(x+t*dx)+" "+(y+t*dy)+" L "+(u-t*dx)+" "+(v-t*dy);
        }
        arrow(scene,i,command,path);
      });
      cycle.forEach((i,j) => node(scene,i,...points[j]));
      svg(scene,"text",{x:330,y:cycle.length===1 ? 230 : 161,class:"edge-label"},command);
    } else {
      visible.forEach((i,j) => {
        const y=46+92*j;
        node(scene,i,125,y);
        if (!moves.size) {
          svg(scene,"text",{x:330,y:y+4,class:"edge-label"},"No commands");
          return;
        }
        arrow(scene,i,command,"M 187 "+y+" L 467 "+y);
        svg(scene,"text",{x:327,y:y-10,class:"edge-label"},command);
        const successor=moves.get(command)[i];
        if (successor === null) svg(scene,"text",{x:535,y:y+4,class:"class-label"},"Disabled");
        else node(scene,successor,535,y);
      });
    }
    const focusDetail = readings[focus].length ? " Readings: " + readings[focus].join(", ") + "." : "";
    byId("quotient-selection").textContent = classNames[focus] + " contains " + classes[focus].members.join(", ") + "." + focusDetail;
    byId("quotient-playing").textContent = "First state: " + classNames[first] + ". Second state: " +
      classNames[second] + "." + (upcoming ? " Next experiment command: " + upcoming + "." : "");
  }

  chooser.addEventListener("change", () => inspect(Number(chooser.value)));
  editMenu.addEventListener("change", draw);
  return {show(a,b,step) {
    first=groupOf.get(states[a]); second=groupOf.get(states[b]);
    upcoming=step && step.kind!=="reading" ? step.edit : null;
    if (upcoming !== null) editMenu.value=upcoming;
    draw();
  }};
}
