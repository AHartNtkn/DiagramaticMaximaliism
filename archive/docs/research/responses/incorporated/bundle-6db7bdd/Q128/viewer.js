/* Ordinary DOM controls for the generic context reader and exact native return. */
(function () {
  "use strict";
  const data = window.CONTEXT_MODELS;
  if (!data || !window.ContextReader) return;
  const escape = text => String(text).replace(/&/g, "&amp;").replace(/</g, "&lt;")
    .replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  const label = value => typeof value === "string" && /^[A-Za-z0-9_.:/+-]+$/.test(value) ?
    value : JSON.stringify(value).replace(/[\u007f-\uffff]/g, c => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0")).replace(/ /g, "\\u0020");
  const same = ContextReader.equal;
  const node = id => document.getElementById(id);
  const readers = data.map(ContextReader.createReader);
  const states = readers.map(reader => reader.inputState());
  let modelIndex = 0, result = null, chosenIndex = null, lastRecord = null, phase = "overview";
  const history = [];
  const currentReader = () => readers[modelIndex];
  const currentState = () => states[modelIndex];
  const model = () => data[modelIndex];
  const aliases = data.map(m => new Map(m.polynomial_banks.flatMap(bank => bank.functions.map(f => f.id))
    .map((id, i) => [id, "f" + String(i).padStart(3, "0")])));
  const functionAlias = id => aliases[modelIndex].get(id) || id;
  const option = (text, value) => {
    const element = document.createElement("option");
    element.textContent = text; element.value = value;
    return element;
  };

  function calculationSVG() {
    const m = model(), s = currentState(), reading = currentReader().evaluate(s);
    const inputs = new Map(m.inputs.map(p => [p.id, p]));
    const nodes = new Map(m.nodes.map(p => [p.id, p]));
    const depths = new Map();
    function depth(id) {
      if (depths.has(id)) return depths.get(id);
      const n = nodes.get(id);
      const d = 1 + Math.max(0, ...n.arguments.map(r => r.node === undefined ? 0 : depth(r.node)));
      depths.set(id, d); return d;
    }
    m.nodes.forEach(n => depth(n.id));
    const layers = new Map();
    function addLayer(d, record) { if (!layers.has(d)) layers.set(d, []); layers.get(d).push(record); }
    m.inputs.forEach(p => addLayer(0, {kind: "input", id: p.id}));
    m.nodes.forEach(n => addLayer(depth(n.id), {kind: "node", id: n.id}));
    const maxDepth = Math.max(0, ...layers.keys());
    const width = Math.max(880, 210 * (maxDepth + 1));
    const recordHeight = Math.max(58, 17 * Math.max(0, ...m.nodes.map(n => n.arguments.length)) + 20);
    const longEdges = [];
    m.nodes.forEach(n => n.arguments.forEach((ref, i) => {
      if (ref.constant === undefined && depth(n.id) - (ref.input !== undefined ? 0 : depth(ref.node)) > 1)
        longEdges.push(JSON.stringify([n.id, i]));
    }));
    const routingHeight = 18 * longEdges.length;
    const margin = recordHeight / 2 + 26;
    const height = routingHeight + Math.max(330, 2 * margin + (recordHeight + 40) * Math.max(0, ...[...layers.values()].map(x => x.length - 1)));
    const positions = new Map();
    for (const [d, records] of layers) records.forEach((record, i) => positions.set(
      record.kind + ":" + record.id, [100 + d * (width - 200) / Math.max(1, maxDepth), routingHeight + margin + i * (height - routingHeight - 2 * margin) / Math.max(1, records.length - 1)]
    ));
    const selected = node("selected-input").value === "" ? null : JSON.parse(node("selected-input").value);
    const realization = result && chosenIndex !== null ? result.realizations[chosenIndex] : null;
    const scope = realization ? realization.scope : selected === null ? [] : [selected];
    let text = '<svg role="img" aria-label="Native calculation" viewBox="0 0 ' + width + " " + height +
      '"><defs><marker id="viewer-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#526a7a"/></marker></defs>';
    for (const n of m.nodes) {
      const [tx, ty] = positions.get("node:" + n.id);
      n.arguments.forEach((ref, i) => {
        const yy = ty + (i - (n.arguments.length - 1) / 2) * 17;
        if (ref.constant !== undefined) {
          text += '<text x="' + (tx - 112) + '" y="' + (yy + 4) + '" text-anchor="end" class="key">' + escape(label(ref.constant.value)) + "</text>";
        } else {
          const k = ref.input !== undefined ? "input:" + ref.input : "node:" + ref.node;
          const [sx, sy] = positions.get(k), mid = (sx + tx) / 2;
          const rank = longEdges.indexOf(JSON.stringify([n.id, i]));
          if (rank >= 0) {
            const laneY = 14 + 18 * rank;
            const gap = (width - 200) / Math.max(1, maxDepth) - 152;
            const offset = gap * (0.2 + 0.3 * (rank + 1) / (longEdges.length + 1));
            text += '<path d="M' + (sx + 76) + ' ' + sy + ' H' + (sx + 76 + offset) + ' V' + laneY +
              ' H' + (tx - 76 - offset) + ' V' + yy + ' H' + (tx - 76) +
              '" class="reference" marker-end="url(#viewer-arrow)"/>';
          } else {
            text += '<path d="M' + (sx + 76) + " " + sy + " C" + mid + " " + sy + "," + mid + " " + yy + "," + (tx - 76) + " " + yy +
              '" class="reference" marker-end="url(#viewer-arrow)"/>';
          }
        }
        text += '<text x="' + (tx - 83) + '" y="' + (yy + 4) + '" text-anchor="end" class="port">' + (i + 1) + "</text>";
      });
    }
    for (const [identity, [x, y]] of positions) {
      const isInput = identity.startsWith("input:"), id = identity.slice(identity.indexOf(":") + 1);
      const record = isInput ? inputs.get(id) : nodes.get(id);
      const framed = isInput && scope.includes(id);
      text += '<g data-native-kind="' + (isInput ? "input" : "node") + '" data-native-id-json="' + escape(JSON.stringify(id)) + '">';
      text += '<rect x="' + (x - 76) + '" y="' + (y - recordHeight / 2) + '" width="152" height="' + recordHeight + '" rx="7" class="native-record' + (framed ? " selected-scope" : "") + '"/>';
      text += '<text x="' + x + '" y="' + (y - 6) + '" text-anchor="middle" class="key">' +
        escape(label(isInput ? id : record.operation)) + "</text>";
      text += '<text x="' + x + '" y="' + (y + 17) + '" text-anchor="middle" class="native-value">' +
        escape(isInput ? label(s.assignment[id]) : label(id) + " = " + label(reading.nodes[id])) + "</text></g>";
    }
    text += "</svg>";
    return {svg: text, reading};
  }

  function profileSVG(profile, chosenValue, targets) {
    const d = profile.diagram, rowHeight = 44, cellWidth = Math.max(52, ...d.columns.map(v => label(v).length * 9 + 14));
    const left = Math.max(95, ...d.rows.map(v => label(v[0]).length * 10 + 22));
    const width = left + cellWidth * d.columns.length + 25, height = 95 + d.rows.length * rowHeight;
    let text = '<svg role="img" aria-label="Derived response incidence" data-profile-id="' + escape(profile.function_id) +
      '" viewBox="0 0 ' + width + " " + height + '">';
    text += '<text x="12" y="24" class="key">replacement → whole output</text>';
    d.columns.forEach((value, j) => {
      const x = left + (j + 0.5) * cellWidth;
      text += '<text x="' + x + '" y="55" text-anchor="middle" class="key">' + escape(label(value)) + "</text>";
      if (targets.includes(value)) text += '<line x1="' + (x - 17) + '" x2="' + (x + 17) + '" y1="62" y2="62" class="target-line"/>';
    });
    d.rows.forEach((row, i) => {
      const y = 73 + i * rowHeight;
      text += '<text x="' + (left - 12) + '" y="' + (y + 27) + '" text-anchor="end" class="key">' + escape(label(row[0])) + "</text>";
      d.columns.forEach((value, j) => {
        const x = left + j * cellWidth, bit = d.marks[i][j];
        text += '<g class="response-site" data-row="' + i + '" data-column="' + j + '" data-bit="' + bit + '">';
        text += '<rect x="' + x + '" y="' + y + '" width="' + cellWidth + '" height="' + rowHeight + '" class="site"/>';
        if (bit) text += '<circle cx="' + (x + cellWidth / 2) + '" cy="' + (y + rowHeight / 2) + '" r="5" class="membership"/>';
        if (bit && row[0] === profile.current_value) text += '<rect x="' + (x + 4) + '" y="' + (y + 4) + '" width="' + (cellWidth - 8) + '" height="' + (rowHeight - 8) + '" class="current-frame"/>';
        if (bit && row[0] === chosenValue) text += '<circle cx="' + (x + cellWidth / 2) + '" cy="' + (y + rowHeight / 2) + '" r="15" class="choice-ring"/>';
        text += "</g>";
      });
    });
    return text + "</svg>";
  }

  function readSpecification() {
    const p = JSON.parse(node("selected-input").value), kind = node("intention").value;
    const scopeMode = node("scope-mode").value;
    return {
      selected: p, kind, scope_mode: scopeMode,
      scope: [...node("scope-records").querySelectorAll("input:checked")].map(box => JSON.parse(box.value)),
      value: node("replacement").value === "" ? null : JSON.parse(node("replacement").value),
      targets: [...node("targets").querySelectorAll("input:checked")].map(box => JSON.parse(box.value)),
      require_change: node("require-change").checked
    };
  }

  function populateInputs() {
    node("selected-input").textContent = "";
    model().inputs.filter(p => p.editable).forEach(p => node("selected-input").appendChild(option(label(p.id), JSON.stringify(p.id))));
    const hasInput = !!node("selected-input").options.length;
    node("find").disabled = !hasInput;
    if (hasInput) populateSelection();
    else {
      node("replacement").textContent = "";
      node("targets").textContent = "";
      node("scope-records").textContent = "";
    }
  }

  function populateSelection() {
    const p = JSON.parse(node("selected-input").value), record = model().inputs.find(x => x.id === p);
    const domain = model().sorts.find(x => x.id === record.sort).values;
    node("replacement").textContent = "";
    domain.forEach(v => node("replacement").appendChild(option(label(v), JSON.stringify(v))));
    const next = domain.find(v => v !== currentState().assignment[p]);
    node("replacement").value = JSON.stringify(next === undefined ? domain[0] : next);
    node("scope-records").textContent = "";
    model().inputs.filter(q => q.editable && q.sort === record.sort &&
      currentState().assignment[q.id] === currentState().assignment[p]).forEach(q => {
      const labelElement = document.createElement("label"), box = document.createElement("input");
      box.type = "checkbox"; box.value = JSON.stringify(q.id); box.checked = q.id === p; box.disabled = q.id === p;
      labelElement.appendChild(box); labelElement.appendChild(document.createTextNode(" " + label(q.id)));
      node("scope-records").appendChild(labelElement);
    });
    node("targets").textContent = "";
    model().sorts.find(x => x.id === model().output_sort).values.forEach(v => {
      const labelElement = document.createElement("label"), box = document.createElement("input");
      box.type = "checkbox"; box.value = JSON.stringify(v);
      labelElement.appendChild(box); labelElement.appendChild(document.createTextNode(" " + label(v)));
      node("targets").appendChild(labelElement);
    });
    result = null; chosenIndex = null; phase = "overview";
    redraw();
  }

  function redraw() {
    document.querySelectorAll("[data-library-model]").forEach(section => {
      section.hidden = Number(section.dataset.libraryModel) !== modelIndex;
    });
    const picture = calculationSVG();
    node("native-picture").innerHTML = picture.svg;
    node("native-state").textContent = model().inputs.map(p => label(p.id) + "=" + label(currentState().assignment[p.id])).join("; ");
    node("native-output").textContent = label(picture.reading.whole);
    node("version").textContent = String(currentState().version);
    node("overview-panel").hidden = phase !== "overview";
    node("response-panel").hidden = phase !== "response";
    node("scope-records").hidden = node("scope-mode").value !== "chosen";
    node("replacement-field").hidden = node("intention").value !== "substitution";
    node("target-field").hidden = node("intention").value !== "achievement";
    node("realization").textContent = "";
    node("realization").appendChild(option("Choose an exact native realization", ""));
    if (result) result.realizations.forEach((r, i) => {
      const minimal = result.minimal_successful_scopes.some(k => same(k, r.scope));
      node("realization").appendChild(option(
        "K={" + r.scope.map(label).join(", ") + "}; set " + label(r.value) + "; whole " + label(r.whole) +
        (minimal ? "; minimal scope" : ""), String(i)));
    });
    node("realization").value = chosenIndex === null ? "" : String(chosenIndex);
    node("enter").disabled = chosenIndex === null;
    node("commit").disabled = chosenIndex === null;
    node("apply-overview").disabled = chosenIndex === null;
    const profiles = result ? result.profiles : [];
    node("scope-summary").textContent = result ?
      result.realizations.length + " exact native realizations; " + result.minimal_successful_scopes.length +
      " inclusion-minimal successful scopes. No ambiguous result is committed automatically." : "No operation has been requested.";
    node("context-groups").textContent = "";
    if (result) {
      const groups = new Map();
      profiles.forEach(p => {
        if (!groups.has(p.function_id)) groups.set(p.function_id, []);
        groups.get(p.function_id).push(p.scope);
      });
      for (const [id, scopes] of groups) {
        const line = document.createElement("p");
        line.textContent = functionAlias(id) + ": " + scopes.map(k => "{" + k.map(label).join(", ") + "}").join(" ; ");
        line.title = id;
        node("context-groups").appendChild(line);
      }
      node("work").textContent = JSON.stringify({
        compilation_decoded_marks: currentReader().constructionWork,
        current_context_reused: result.context_reused,
        context_derivation: result.context_work,
        query: result.work
      }, null, 2);
    }
    if (result && chosenIndex !== null) {
      const choice = result.realizations[chosenIndex], profile = result.profiles.find(p => same(p.scope, choice.scope));
      node("response-picture").innerHTML = profileSVG(profile, choice.value, result.record.targets);
      node("commitment").textContent = "Response " + functionAlias(profile.function_id) + "; selected record " + label(result.record.selected) + "; native scope K={" +
        choice.scope.map(label).join(", ") + "}; intention " + result.record.kind + "; assignment version " +
        result.record.version + "; replacement " + label(choice.value) + "; resulting whole " + label(choice.whole) + ".";
      node("derivation").textContent = JSON.stringify(profile.derivation, null, 2);
    } else {
      node("response-picture").textContent = "";
      node("commitment").textContent = "Select a native realization before entering its response view.";
      node("derivation").textContent = "";
    }
    node("history").textContent = history.map((h, i) => (i + 1) + ". " + h).join("\n");
    node("app").dataset.phase = phase;
    node("app").dataset.nativeState = JSON.stringify(currentState().assignment);
    node("app").dataset.nativeOutput = JSON.stringify(picture.reading.whole);
    node("app").dataset.realizationCount = String(result ? result.realizations.length : 0);
  }

  data.forEach((m, i) => node("model").appendChild(option(m.name || "Native model " + i, String(i))));
  node("model").addEventListener("change", () => {
    modelIndex = Number(node("model").value); result = null; chosenIndex = null; phase = "overview";
    populateInputs(); redraw();
  });
  node("selected-input").addEventListener("change", populateSelection);
  ["intention", "scope-mode"].forEach(id => node(id).addEventListener("change", () => {
    result = null; chosenIndex = null; phase = "overview"; redraw();
  }));
  ["replacement", "targets", "scope-records", "require-change"].forEach(id => node(id).addEventListener("change", () => {
    result = null; chosenIndex = null; phase = "overview"; node("error").textContent = ""; redraw();
  }));
  node("find").addEventListener("click", () => {
    try {
      result = currentReader().query(currentState(), readSpecification()); chosenIndex = null; phase = "overview";
      node("error").textContent = "";
      history.push("Queried " + result.record.kind + " at " + label(result.record.selected) +
        " with " + result.record.scope_mode + " scope; " + result.realizations.length + " realizations.");
      redraw();
    } catch (e) { node("error").textContent = e.message; }
  });
  node("realization").addEventListener("change", () => {
    chosenIndex = node("realization").value === "" ? null : Number(node("realization").value);
    phase = "overview"; redraw();
  });
  node("enter").addEventListener("click", () => { phase = "response"; history.push("Entered the response map with the exact native scope retained."); redraw(); });
  node("back").addEventListener("click", () => { phase = "overview"; history.push("Returned to the native overview without editing."); redraw(); });
  function applyChoice() {
    try {
      const change = currentReader().commit(currentState(), result, chosenIndex);
      if (change.status !== "committed") throw Error("Choose one exact realization.");
      lastRecord = change.record; states[modelIndex] = change.state;
      history.push("Set exactly {" + change.choice.scope.map(label).join(", ") + "} to " + label(change.choice.value) +
        "; native whole " + label(change.whole) + "; new version " + change.state.version + ".");
      result = null; chosenIndex = null; phase = "overview"; populateSelection(); redraw();
    } catch (e) { node("error").textContent = e.message; }
  }
  node("commit").addEventListener("click", applyChoice);
  node("apply-overview").addEventListener("click", applyChoice);
  node("resume-scope").addEventListener("click", () => {
    if (!lastRecord || !lastRecord.chosen) { node("error").textContent = "No previously committed native scope."; return; }
    try {
      node("selected-input").value = JSON.stringify(lastRecord.selected);
      populateSelection();
      const eligible = currentReader().eligibleScopes(currentState(), lastRecord.selected);
      if (!eligible.some(k => same(k, lastRecord.chosen.scope))) throw Error("The retained scope no longer has one current value; choose a qualified new scope.");
      node("scope-mode").value = "chosen";
      node("scope-records").querySelectorAll("input").forEach(box => { box.checked = lastRecord.chosen.scope.includes(JSON.parse(box.value)); });
      history.push("Re-entered the SAME retained scope {" + lastRecord.chosen.scope.map(label).join(", ") + "}; no regrouping was inferred.");
      redraw();
    } catch (e) { node("error").textContent = e.message; }
  });
  ["command", "effect"].forEach(preserve => node("rebase-" + preserve).addEventListener("click", () => {
    if (!lastRecord) { node("error").textContent = "Commit a native operation before comparing its continuation."; return; }
    try {
    const rebased = currentReader().rebase(currentState(), lastRecord, {
      preserve, scope_policy: node("rediscover").checked ? "rediscover" : "retain", allow_law_change: true
    });
    if (rebased.status !== "rebased") { node("error").textContent = rebased.reason; return; }
    node("selected-input").value = JSON.stringify(rebased.result.record.selected);
    populateSelection();
    result = rebased.result; chosenIndex = null; phase = "overview";
    node("intention").value = result.record.kind;
    node("scope-mode").value = result.record.scope_mode;
    node("require-change").checked = result.record.require_change;
    if (result.record.kind === "substitution") node("replacement").value = JSON.stringify(result.record.value);
    node("targets").querySelectorAll("input").forEach(box => { box.checked = result.record.targets.includes(JSON.parse(box.value)); });
    node("scope-records").querySelectorAll("input").forEach(box => {
      box.checked = (result.record.scope || [result.record.selected]).includes(JSON.parse(box.value));
    });
    node("error").textContent = "";
    history.push("Explicit rebase preserving " + preserve + ": " + result.realizations.length + " realizations.");
    redraw();
    } catch (e) { node("error").textContent = e.message; }
  }));
  node("reset").addEventListener("click", () => {
    states[modelIndex] = currentReader().inputState(); result = null; chosenIndex = null; phase = "overview";
    history.push("Reset this native model to its supplied initial assignment."); populateInputs(); redraw();
  });
  window.ContextWorkbench = {
    readers, states, get modelIndex() { return modelIndex; }, get result() { return result; },
    get lastRecord() { return lastRecord; }, readSpecification, redraw
  };
  populateInputs(); redraw();
})();
