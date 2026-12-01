/* Q71: one offline renderer and pointer interpreter for every declared calculus. */
(function () {
  "use strict";
  const Q = globalThis.Q71;
  const A = globalThis.Q71Analysis;
  const specs = JSON.parse(document.getElementById("q71-worlds").textContent);
  const NS = "http://www.w3.org/2000/svg";
  const $ = id => document.getElementById(id);
  const copy = value => JSON.parse(JSON.stringify(value));
  const same = (a, b) => Q.stable(a) === Q.stable(b);
  const svg = $("proof-canvas");
  let spec, problem, state, steps = [], selected = [], page = 0, packet;
  let drag = null, hovered = null, notice = "", audit = [];
  let history = null, renderCount = 0;
  let completionReport = null, targetReports = new Map(), analysisCache = new Map();
  let treeOverride = false;

  function element(tag, attributes, text) {
    const node = document.createElementNS(NS, tag);
    for (const [name, value] of Object.entries(attributes || {})) node.setAttribute(name, String(value));
    if (text !== undefined) node.textContent = String(text);
    return node;
  }
  function put(parent, tag, attributes, text) {
    const node = element(tag, attributes, text);
    parent.appendChild(node);
    return node;
  }
  function option(value, text) {
    const node = document.createElement("option");
    node.value = value;
    node.textContent = text;
    return node;
  }
  function short(value, limit) {
    const text = String(value);
    return text.length <= limit ? text : text.slice(0, Math.max(0, limit - 1)) + "…";
  }
  function termText(term) {
    if (!Array.isArray(term)) return String(term);
    return String(term[0]) + (term.length > 1 ? "(" + term.slice(1).map(termText).join(", ") + ")" : "");
  }
  function termAt(term, path) {
    for (const index of path) {
      if (!Array.isArray(term) || index < 1 || index >= term.length) return null;
      term = term[index];
    }
    return Array.isArray(term) ? term : null;
  }
  function address(path) { return path.length ? "[" + path.join(", ") + "]" : "root"; }
  function nodeLabel(term) {
    const expression = spec.view && spec.view.labels && spec.view.labels[term[0]];
    if (expression !== undefined) return String(Q.evaluate(expression, { "?term": term, "?config": problem.config || [], "?facts": problem.facts || [], "?palette": problem.palette || [] }));
    const scalars = term.slice(1).filter(value => !Array.isArray(value));
    return String(term[0]) + (scalars.length ? " · " + scalars.map(String).join(" · ") : "");
  }
  function auditEvent(event, point) {
    audit.push({ type: event.type, trusted: event.isTrusted, point: point && point.map(n => Math.round(n * 1000) / 1000) });
    if (audit.length > 4000) audit.splice(0, audit.length - 4000);
  }
  function pointOf(event) {
    const point = svg.createSVGPoint();
    point.x = event.clientX;
    point.y = event.clientY;
    const local = point.matrixTransform(svg.getScreenCTM().inverse());
    return [local.x, local.y];
  }
  function targetAt(point) {
    if (!packet) return null;
    return packet.targets.find(target => {
      const dx = point[0] - target.point[0], dy = point[1] - target.point[1];
      return dx * dx + dy * dy <= packet.radius * packet.radius;
    }) || null;
  }
  function modifierAt(point) {
    if (point[1] < 365 || point[1] > 405) return null;
    if (point[0] >= 20 && point[0] <= 132 && packet.navigation.previous) return "previous";
    if (point[0] >= 948 && point[0] <= 1060 && packet.navigation.next) return "next";
    return null;
  }
  function compileSelected() {
    if (!termAt(state, selected)) selected = [];
    packet = Q.compile(spec, problem, state, selected, page);
    targetReports = new Map(packet.targets.filter(target => target.search === "choice").map(target => [target.id, analyzeState(target.state)]));
  }
  function analyzeState(term) {
    const key = Q.stable(term);
    if (!analysisCache.has(key)) analysisCache.set(key, A.analyze(spec, problem, term, spec.analysis && spec.analysis.mode === "obligations" ? 256 : 1));
    return analysisCache.get(key);
  }
  function completionText(report) {
    if (report.status === "reachable") return "Completion certified";
    if (report.status === "dead") return "Certified dead end — undo needed";
    return "Completion unknown at budget " + report.budget;
  }
  function inverseRule(target) {
    const rule = spec.rules.find(rule => rule.id === target.rule);
    return rule && rule.inverse;
  }
  function semanticText(target) {
    return ({ equivalence: "≡  Semantic equivalence", consequence: "⇒  Logical consequence", refinement: "→  Semantic refinement" })[target.semantic];
  }
  function searchText(target) {
    return ({ invertible: "Search: invertible", choice: "Search: choice", forward: "Search: forward" })[target.search];
  }
  function reverseText(target) {
    return target.bidirectional ? "↔  Exact reverse available now" : "↶  No exact reverse; undo available";
  }

  function drawTree(parent, term, box, interactive) {
    let leafCount = 0, maxDepth = 0;
    const nodes = [], edges = [];
    function visit(value, path, depth) {
      if (!Array.isArray(value)) return null;
      maxDepth = Math.max(maxDepth, depth);
      const node = { term: value, path, depth, children: [], leaf: 0 };
      nodes.push(node);
      for (let i = 1; i < value.length; ++i) {
        if (Array.isArray(value[i])) {
          const child = visit(value[i], path.concat(i), depth + 1);
          node.children.push(child);
          edges.push([node, child, i]);
        }
      }
      node.leaf = node.children.length ? node.children.reduce((sum, child) => sum + child.leaf, 0) / node.children.length : leafCount++;
      return node;
    }
    visit(term, [], 0);
    const spacing = interactive ? 132 : 90;
    const depthSpacing = interactive ? 50 : 43;
    const naturalW = Math.max(spacing, leafCount * spacing), naturalH = (maxDepth + 1) * depthSpacing;
    const scale = Math.min(box.w / naturalW, box.h / naturalH, interactive ? 1.15 : 0.75);
    const group = put(parent, "g", { transform: "translate(" + (box.x + box.w / 2 - naturalW * scale / 2) + "," + (box.y + box.h / 2 - naturalH * scale / 2) + ") scale(" + scale + ")" });
    const x = node => (node.leaf + 0.5) * spacing;
    const y = node => node.depth * depthSpacing + depthSpacing / 2;
    for (const [from, to, index] of edges) {
      put(group, "path", { d: "M " + x(from) + " " + (y(from) + 17) + " L " + x(to) + " " + (y(to) - 17), class: "tree-edge" });
      if (interactive && scale >= 0.65) put(group, "text", { x: (x(from) + x(to)) / 2 + 5, y: (y(from) + y(to)) / 2, class: "edge-index" }, index);
    }
    for (const node of nodes) {
      const label = nodeLabel(node.term);
      const width = Math.max(52, Math.min(spacing - 12, label.length * 6.4 + 18));
      const attrs = { class: "tree-node" + (interactive ? " term-handle" : "") + (interactive && same(selected, node.path) ? " selected" : "") };
      if (interactive) Object.assign(attrs, { "data-handle": Q.stable(node.path), tabindex: 0, role: "button", "aria-label": "Grab " + address(node.path) + ": " + termText(node.term) });
      const item = put(group, "g", attrs);
      put(item, "title", {}, address(node.path) + ": " + termText(node.term));
      put(item, "rect", { x: x(node) - width / 2, y: y(node) - 17, width, height: 34, rx: 9 });
      put(item, "text", { x: x(node), y: y(node) + 4, "text-anchor": "middle", class: "node-text" }, short(label, Math.floor((width - 12) / 6.4)));
      if (interactive) put(item, "circle", { cx: x(node) + width / 2 - 4, cy: y(node) - 13, r: 3.2, class: "grip-dot" });
    }
  }

  function rectangleItems(term) {
    const value = Q.evaluate(spec.view.items, { "?state": term, "?config": problem.config || {}, "?facts": problem.facts || [], "?palette": problem.palette || [] });
    if (!Array.isArray(value)) throw new Error("The rectangle view must evaluate to an array.");
    return value.map((item, index) => {
      if (!Array.isArray(item) || item.length !== 6 || !item.slice(0, 4).every(Number.isSafeInteger) || item[2] < 0 || item[3] < 0 || !Array.isArray(item[5]) || !termAt(term, item[5])) throw new Error("Invalid declarative rectangle at index " + index + ".");
      return item;
    });
  }
  function drawRectangles(parent, term, box, interactive) {
    const items = rectangleItems(term);
    const minX = Math.min(0, ...items.map(item => item[0]));
    const minY = Math.min(0, ...items.map(item => item[1]));
    const maxX = Math.max(spec.view.width || 1, ...items.map(item => item[0] + item[2]));
    const maxY = Math.max(spec.view.height || 1, ...items.map(item => item[1] + item[3]));
    const scale = Math.min(box.w / (maxX - minX), box.h / (maxY - minY));
    const originX = box.x + (box.w - (maxX - minX) * scale) / 2 - minX * scale;
    const originY = box.y + (box.h - (maxY - minY) * scale) / 2 - minY * scale;
    const group = put(parent, "g", {});
    put(group, "rect", { x: originX + minX * scale, y: originY + minY * scale, width: (maxX - minX) * scale, height: (maxY - minY) * scale, class: "geometry-boundary", rx: 3 });
    for (const region of problem.goal_regions || []) {
      if (!Array.isArray(region) || region.length !== 4 || !region.every(Number.isSafeInteger) || region[2] <= 0 || region[3] <= 0) throw new Error("A goal region must be [x, y, positive width, positive height].");
      const [x, y, w, h] = region;
      const goal = put(group, "g", { class: "goal-region", "pointer-events": "none", "data-goal-region": Q.stable(region) });
      put(goal, "rect", { x: originX + x * scale, y: originY + y * scale, width: w * scale, height: h * scale });
      put(goal, "title", {}, "Declared goal region: [" + x + ", " + (x + w) + ") × [" + y + ", " + (y + h) + ")");
      if (interactive) put(goal, "text", { x: originX + x * scale + 5, y: originY + y * scale + 15, class: "goal-region-label" }, "goal · " + w + " × " + h);
    }
    items.forEach((item, index) => {
      const [x, y, w, h, rawLabel, path] = item;
      const label = termText(rawLabel);
      const attrs = { class: "rectangle-tile" + (interactive ? " term-handle" : "") + (interactive && same(selected, path) ? " selected" : "") };
      if (interactive) Object.assign(attrs, { "data-handle": Q.stable(path), role: "button", tabindex: 0, "aria-label": "Grab " + address(path) + ": " + String(label) });
      const tile = put(group, "g", attrs);
      put(tile, "title", {}, String(label) + " · " + w + " × " + h + " · handle " + address(path));
      put(tile, "rect", { x: originX + x * scale, y: originY + y * scale, width: w * scale, height: h * scale, fill: ["#dce8fb", "#dcefe7", "#fde9c8", "#eee0f7", "#f8dce1", "#d6eef0"][index % 6], rx: interactive ? 4 : 1 });
      if (w * scale > 19 && h * scale > 14) put(tile, "text", { x: originX + (x + w / 2) * scale, y: originY + (y + h / 2) * scale + 4, "text-anchor": "middle", class: "tile-label", "font-size": interactive ? 13 : 8 }, short(label, Math.max(2, Math.floor(w * scale / (interactive ? 7.5 : 4.5)))));
      if (interactive && w * scale > 35 && h * scale > 36) put(tile, "text", { x: originX + (x + w / 2) * scale, y: originY + (y + h / 2) * scale + 21, "text-anchor": "middle", class: "tile-measure" }, w + " × " + h);
    });
  }
  function drawTerm(parent, term, box, interactive) {
    if (spec.view && spec.view.kind === "rectangles" && !treeOverride) drawRectangles(parent, term, box, interactive);
    else drawTree(parent, term, box, interactive);
  }
  function drawRootHandle() {
    const node = put(svg, "g", { class: "root-handle term-handle" + (!selected.length ? " selected" : ""), "data-handle": "[]", tabindex: 0, role: "button", "aria-label": "Grab complete state" });
    put(node, "rect", { x: 890, y: 16, width: 163, height: 30, rx: 8 });
    put(node, "text", { x: 971.5, y: 36, "text-anchor": "middle" }, "⠿  Complete state");
    put(node, "title", {}, "A retained root handle is available in every view.");
  }
  function drawModifier(kind, enabled, x) {
    const node = put(svg, "g", { class: "page-modifier " + (enabled ? "enabled" : "disabled"), "data-modifier": kind, role: "button", "aria-disabled": !enabled });
    put(node, "rect", { x, y: 365, width: 112, height: 40, rx: 10 });
    put(node, "text", { x: x + 56, y: 389, "text-anchor": "middle" }, kind === "previous" ? "◀  Previous" : "Next  ▶");
    put(node, "title", {}, "Auxiliary page modifier: changes the visible targets without making an inference. While dragging, enter this region once per page.");
  }
  function drawTarget(target) {
    const x = 20 + target.slot * 270;
    const node = put(svg, "g", { class: "target-card" + (target.search === "choice" ? " search-choice" : "") + (hovered === target.id ? " hovered" : ""), "data-target-id": target.id });
    put(node, "rect", { x, y: 416, width: 240, height: 316, rx: 14, class: "target-panel" });
    const rule = spec.rules.find(rule => rule.id === target.rule);
    put(node, "text", { x: x + 12, y: 438, class: "target-title" }, short(rule.label || rule.id, 29));
    put(node, "text", { x: x + 220, y: 438, "text-anchor": "middle", class: "target-slot-number" }, target.slot + 1);
    const drop = put(node, "g", { class: "drop-disc", "data-drop-slot": target.slot });
    put(drop, "circle", { cx: target.point[0], cy: target.point[1], r: packet.radius });
    put(drop, "text", { x: target.point[0], y: target.point[1] - 3, "text-anchor": "middle", class: "proxy-label" }, short(nodeLabel(termAt(state, selected)), 9));
    put(drop, "text", { x: target.point[0], y: target.point[1] + 14, "text-anchor": "middle", class: "proxy-caption" }, "handle proxy");
    put(drop, "title", {}, "Drop the grabbed handle here. This fixed proxy is retained even if the rewritten term has a different tree shape.");
    put(node, "text", { x: x + 12, y: 548, class: "target-semantic" }, semanticText(target));
    put(node, "text", { x: x + 12, y: 568, class: target.search === "choice" ? "target-warning" : "target-meta" }, searchText(target));
    put(node, "text", { x: x + 12, y: 588, class: target.bidirectional ? "target-meta" : "target-warning" }, reverseText(target));
    const analysis = targetReports.get(target.id);
    if (analysis) put(node, "text", { x: x + 12, y: 607, class: "target-completion completion-" + analysis.status }, completionText(analysis));
    const preview = put(node, "g", { class: "successor-preview", "aria-label": "Successor preview" });
    drawTerm(preview, target.state, { x: x + 12, y: analysis ? 619 : 604, w: 216, h: analysis ? 79 : 94 }, false);
    put(node, "text", { x: x + 120, y: 719, "text-anchor": "middle", class: "preview-caption" }, "Successor · " + address(target.path));
    put(node, "title", {}, (rule.label || rule.id) + "\n" + semanticText(target) + "\n" + searchText(target) + "\n" + reverseText(target) + (analysis ? "\n" + completionText(analysis) : "") + "\nInverse declaration: " + (inverseRule(target) || "none") + "\n" + termText(target.state));
  }
  function renderSvg() {
    svg.replaceChildren();
    put(svg, "title", {}, "Proof by dragging: current mathematical state and at most four legal successor targets");
    put(svg, "rect", { x: 1, y: 1, width: 1078, height: 351, rx: 16, class: "state-panel" });
    put(svg, "text", { x: 24, y: 36, class: "section-title" }, "CURRENT STATE");
    put(svg, "text", { x: 24, y: 56, class: "canvas-caption" }, "Grab a term node or tile. Release only on a numbered legal proxy disc.");
    const diagram = put(svg, "g", { class: "current-diagram" });
    drawTerm(diagram, state, { x: 28, y: 77, w: 1024, h: 248 }, true);
    drawRootHandle();
    drawModifier("previous", packet.navigation.previous, 20);
    drawModifier("next", packet.navigation.next, 948);
    put(svg, "text", { x: 540, y: 382, "text-anchor": "middle", class: "page-label" }, packet.total + " legal move" + (packet.total === 1 ? "" : "s") + " · page " + (page + 1) + " / " + packet.pages);
    put(svg, "text", { x: 540, y: 401, "text-anchor": "middle", class: "canvas-caption" }, "Selected handle: " + address(selected) + " · paging makes no inference");
    for (let slot = 0; slot < 4; ++slot) {
      const target = packet.targets.find(target => target.slot === slot);
      if (target) drawTarget(target);
      else {
        const x = 20 + slot * 270;
        put(svg, "rect", { x, y: 416, width: 240, height: 316, rx: 14, class: "empty-slot" });
        put(svg, "text", { x: x + 120, y: 490, "text-anchor": "middle", class: "empty-caption" }, "No legal target");
      }
    }
    const ghost = put(svg, "g", { id: "drag-proxy", class: "drag-proxy", visibility: drag ? "visible" : "hidden", "pointer-events": "none" });
    put(ghost, "circle", { r: 24 });
    put(ghost, "text", { y: 4, "text-anchor": "middle" }, "⠿");
    if (drag) ghost.setAttribute("transform", "translate(" + drag.point.join(",") + ")");
    ++renderCount;
  }
  function renderHistory() {
    history = Q.makeHistory(spec, problem, steps);
    $("goal-state").textContent = history.goal_reached ? "Goal reached" : "Proof in progress";
    $("goal-state").className = history.goal_reached ? "goal reached" : "goal";
    $("step-count").textContent = steps.length + " inference" + (steps.length === 1 ? "" : "s");
    $("goal-key").textContent = history.goal_key;
    $("derivation-key").textContent = history.derivation_key;
    $("undo-button").disabled = steps.length === 0;
    $("certificate-json").textContent = JSON.stringify(history, null, 2);
    $("current-term").textContent = termText(state);
    $("goal-term").textContent = problem.goal !== undefined ? termText(problem.goal) : problem.goal_description || JSON.stringify(problem.goal_test, null, 2);
    $("goal-description").textContent = problem.goal_description || (problem.goal !== undefined ? "Goal: " + termText(problem.goal) : "Satisfy the declared goal predicate.");
    const list = $("proof-history");
    list.replaceChildren();
    if (!steps.length) {
      const item = document.createElement("li");
      item.className = "history-empty";
      item.textContent = "The initial state has no inference steps.";
      list.appendChild(item);
    } else {
      steps.forEach((step, index) => {
        const parsed = JSON.parse(step.target);
        const item = document.createElement("li");
        item.textContent = (index + 1) + ". " + parsed[0] + " · rewrite " + address(parsed[1]) + " · handle " + address(step.handle);
        list.appendChild(item);
      });
    }
  }
  function renderStatus() {
    $("previous-page").disabled = !packet.navigation.previous;
    $("next-page").disabled = !packet.navigation.next;
    $("page-summary").textContent = "Page " + (page + 1) + " / " + packet.pages;
    $("selected-term").textContent = "Handle " + address(selected) + ": " + termText(termAt(state, selected));
    if (!hovered) $("hover-detail").textContent = "Move over a proxy disc to inspect that successor.";
    $("completion-state").textContent = completionText(completionReport);
    $("completion-state").className = "completion-state completion-" + completionReport.status;
    $("completion-explanation").textContent = completionReport.status === "unknown" ? "The bounded analysis is incomplete. This is not a claim of reachability or impossibility." : completionReport.status === "dead" ? "The finite analysis certifies that no sequence of declared rules reaches this problem's goal, even if moves remain available." : "The finite analysis certifies a sequence of declared rules that reaches this problem's goal.";
    $("analysis-json").textContent = JSON.stringify(completionReport, null, 2);
    if (notice) $("status-message").textContent = notice;
    else if (!packet.total) $("status-message").textContent = "This handle has no legal move. Select another term or undo a previous inference.";
    else $("status-message").textContent = "Drag the selected mathematical handle to a legal proxy disc. Every preview is the complete successor state.";
  }
  function render(all) {
    compileSelected();
    renderSvg();
    renderStatus();
    if (all) renderHistory();
  }
  function selectHandle(handle) {
    if (!termAt(state, handle)) throw new Error("The selected handle does not address a constructor term.");
    selected = handle.slice(); page = 0; hovered = null; notice = "";
    render(false);
  }
  function navigate(direction) {
    const next = page + (direction === "next" ? 1 : -1);
    if (next < 0 || next >= packet.pages) return;
    page = next; hovered = null;
    notice = "Target page changed. The mathematical state and proof history are unchanged.";
    render(false);
  }
  function commit(target) {
    const fresh = Q.compile(spec, problem, state, selected, page);
    const legal = fresh.targets.find(candidate => candidate.id === target.id);
    if (!legal) throw new Error("The selected inference is not in the freshly compiled target packet.");
    steps.push({ handle: selected.slice(), page, target: legal.id });
    state = copy(legal.state);
    completionReport = analyzeState(state);
    if (!termAt(state, selected)) selected = [];
    page = 0; hovered = null;
    notice = semanticText(legal) + ". " + searchText(legal) + ". " + reverseText(legal) + ".";
    if (Q.isGoal(spec, problem, state)) notice += " The declared goal is satisfied.";
    else notice += " " + completionText(completionReport) + ".";
    render(true);
  }
  function cancelDrag(message) {
    drag = null; hovered = null;
    notice = message || "Drag canceled. The mathematical state and proof history are unchanged.";
    render(false);
  }
  function load(worldId, problemId) {
    spec = specs.find(item => item.id === worldId) || specs[0];
    if (!spec) throw new Error("No calculus specifications were embedded.");
    problem = spec.problems.find(item => item.id === problemId) || spec.problems[0];
    if (!problem) throw new Error("The selected calculus declares no problems.");
    Q.validateTerm(spec, problem.initial);
    state = copy(problem.initial); steps = []; selected = []; page = 0; drag = null; hovered = null; notice = ""; audit = []; analysisCache = new Map(); treeOverride = false;
    completionReport = analyzeState(state);
    $("world-select").value = spec.id;
    $("tree-view-toggle").checked = false;
    $("tree-view-control").hidden = !spec.view || spec.view.kind !== "rectangles";
    $("problem-select").replaceChildren(...spec.problems.map(item => option(item.id, item.name || item.id)));
    $("problem-select").value = problem.id;
    $("world-name").textContent = spec.name || spec.id;
    $("problem-description").textContent = problem.description || problem.goal_description || "A declared initial term, finite guarded rule instances, and a checked goal.";
    $("world-notes").textContent = Array.isArray(spec.notes) ? spec.notes.join("\n") : String(spec.notes || "");
    render(true);
  }
  function undo() {
    if (!steps.length) return;
    steps.pop();
    state = copy(Q.replay(spec, problem, steps).state);
    completionReport = analyzeState(state);
    selected = []; page = 0; drag = null; hovered = null;
    notice = "Undid one inference. Undo edits the recorded path; it is not a mathematical inverse rule.";
    render(true);
  }
  function exportProof() { return copy(Q.makeHistory(spec, problem, steps)); }
  function exportCanonical() { return copy(Q.makeCanonical(spec, problem, steps)); }
  function downloadCertificate(certificate, suffix) {
    const blob = new Blob([JSON.stringify(certificate, null, 2) + "\n"], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = (spec.id + "-" + problem.id + "-" + suffix + ".json").replace(/[^A-Za-z0-9._-]/g, "_");
    document.body.appendChild(link); link.click(); link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function downloadProof() {
    downloadCertificate(exportProof(), "proof");
    notice = "Exported the complete checked-step history, final-state fingerprint, and canonical derivation fingerprint.";
    renderStatus();
  }
  function downloadCanonical() {
    downloadCertificate(exportCanonical(), "canonical");
    notice = "Exported the canonical proof without drag-step records.";
    renderStatus();
  }

  svg.addEventListener("pointerdown", event => {
    if (event.button !== 0 || drag) return;
    const handleNode = event.target.closest("[data-handle]");
    if (!handleNode) return;
    const point = pointOf(event);
    auditEvent(event, point);
    event.preventDefault();
    selected = JSON.parse(handleNode.getAttribute("data-handle")); page = 0;
    drag = { id: event.pointerId, point, modifier: null };
    notice = "Dragging " + address(selected) + ". Preview a legal successor, then release within its proxy disc.";
    hovered = null;
    svg.setPointerCapture(event.pointerId);
    render(false);
  });
  svg.addEventListener("pointermove", event => {
    if (!drag || event.pointerId !== drag.id) return;
    const point = pointOf(event);
    auditEvent(event, point);
    drag.point = point;
    const modifier = modifierAt(point);
    if (modifier && modifier !== drag.modifier) {
      drag.modifier = modifier;
      navigate(modifier);
    } else if (!modifier) drag.modifier = null;
    const target = targetAt(point);
    const nextHovered = target ? target.id : null;
    if (hovered !== nextHovered) {
      hovered = nextHovered;
      for (const node of svg.querySelectorAll("[data-target-id]")) node.classList.toggle("hovered", node.getAttribute("data-target-id") === hovered);
      $("hover-detail").textContent = target ? target.rule + (targetReports.has(target.id) ? " · " + completionText(targetReports.get(target.id)) : "") + " → " + termText(target.state) : "Move over a proxy disc to inspect that successor.";
    }
    const ghost = $("drag-proxy");
    ghost.setAttribute("transform", "translate(" + point.join(",") + ")");
  });
  svg.addEventListener("pointerup", event => {
    if (!drag || event.pointerId !== drag.id) return;
    const point = pointOf(event);
    auditEvent(event, point);
    const target = targetAt(point);
    drag = null;
    if (svg.hasPointerCapture(event.pointerId)) svg.releasePointerCapture(event.pointerId);
    if (target) commit(target);
    else cancelDrag("No inference was made: the release point was outside every legal proxy disc.");
  });
  svg.addEventListener("pointercancel", event => { if (drag && event.pointerId === drag.id) { auditEvent(event, pointOf(event)); cancelDrag(); } });
  svg.addEventListener("lostpointercapture", () => { if (drag) cancelDrag(); });
  svg.addEventListener("click", event => {
    const modifier = event.target.closest("[data-modifier]");
    if (modifier && !drag) navigate(modifier.getAttribute("data-modifier"));
  });
  svg.addEventListener("keydown", event => {
    if (event.key === "Escape" && drag) { cancelDrag(); event.preventDefault(); }
    const node = event.target.closest("[data-handle]");
    if (node && (event.key === "Enter" || event.key === " ")) { selectHandle(JSON.parse(node.getAttribute("data-handle"))); event.preventDefault(); }
    if (event.key === "[") { navigate("previous"); event.preventDefault(); }
    if (event.key === "]") { navigate("next"); event.preventDefault(); }
  });
  $("world-select").append(...specs.map(item => option(item.id, item.name || item.id)));
  $("world-select").addEventListener("change", event => load(event.target.value));
  $("problem-select").addEventListener("change", event => load(spec.id, event.target.value));
  $("previous-page").addEventListener("click", () => navigate("previous"));
  $("next-page").addEventListener("click", () => navigate("next"));
  $("undo-button").addEventListener("click", undo);
  $("reset-button").addEventListener("click", () => load(spec.id, problem.id));
  $("export-button").addEventListener("click", downloadProof);
  $("export-canonical-button").addEventListener("click", downloadCanonical);
  $("tree-view-toggle").addEventListener("change", event => {
    treeOverride = event.target.checked;
    notice = "Changed the mathematical view. The state and recorded derivation are unchanged.";
    render(false);
  });

  globalThis.Workbench = Object.freeze({
    snapshot: () => copy({ spec, problem, state, steps, selected, page, packet, analysis: completionReport, target_analyses: Object.fromEntries(targetReports), rendered_view: treeOverride ? "tree" : (spec.view && spec.view.kind || "tree"), dragging: !!drag, hovered, notice, renderCount }),
    exportProof,
    exportCanonical,
    audit: () => copy(audit),
    handles: () => Array.from(svg.querySelectorAll("[data-handle]")).map(node => {
      const rect = node.getBoundingClientRect();
      return { path: JSON.parse(node.getAttribute("data-handle")), center: [rect.x + rect.width / 2, rect.y + rect.height / 2], label: node.getAttribute("aria-label") };
    }),
    load
  });
  load(specs[0] && specs[0].id);
})();
