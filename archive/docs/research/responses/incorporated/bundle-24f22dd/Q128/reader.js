/* A reader of the displayed binary incidence tables. No saved solution list,
 * decoded witness key, or native membership oracle is accepted by this API. */
(function (host) {
  "use strict";
  const key = row => JSON.stringify(row);
  const same = (a, b) => key(a) === key(b);
  const clearChildren = node => { while (node.firstChild) node.removeChild(node.firstChild); };

  function cartesian(domains) {
    return domains.reduce((rows, values) => rows.flatMap(row => values.map(v => [...row, v])), [[]]);
  }

  function readDisplay(model, pins = {}) {
    const names = model.variables.map(v => v.name);
    const checks = Object.entries(pins).map(([name, value]) => {
      const i = names.indexOf(name);
      if (i < 0 || !model.variables[i].values.includes(value)) throw Error("Unknown native pin");
      return [i, value];
    });
    const fits = row => checks.every(([i, value]) => row[i] === value);
    let rows = [], bindings = [], sites = 0;
    if (model.kind === "witness") {
      const byVariable = new Map();
      for (const incidence of model.incidences) {
        if (incidence.tuples.length !== incidence.marks.length) throw Error("Bad incidence bitmap");
        const values = new Map();
        incidence.tuples.forEach(([w, value], j) => {
          const bit = incidence.marks[j];
          if (bit !== 0 && bit !== 1) throw Error("Nonbinary site");
          sites++;
          if (bit) {
            if (values.has(w)) throw Error("Witness has two values for one coordinate");
            values.set(w, value);
          }
        });
        byVariable.set(incidence.variable, values);
      }
      for (const w of model.witnessIds) {
        const row = names.map(name => {
          const values = byVariable.get(name);
          if (!values || !values.has(w)) throw Error("Witness misses one coordinate value");
          return values.get(w);
        });
        if (fits(row)) { rows.push(row); bindings.push({witnessId: w, row}); }
      }
    } else if (model.kind === "native") {
      const tables = model.charts.map(chart => {
        if (chart.tuples.length !== chart.marks.length) throw Error("Bad chart bitmap");
        const allowed = new Set();
        chart.tuples.forEach((tuple, j) => {
          const bit = chart.marks[j];
          if (bit !== 0 && bit !== 1) throw Error("Nonbinary site");
          sites++;
          if (bit) allowed.add(key(tuple));
        });
        return {indices: chart.scope.map(name => names.indexOf(name)), allowed};
      });
      rows = cartesian(model.variables.map(v => v.values)).filter(row => fits(row) &&
        tables.every(t => t.allowed.has(key(t.indices.map(i => row[i])))));
    } else throw Error("Unknown displayed relation family");
    return {rows, bindings, siteInspections: sites};
  }

  function retainSelection(previous, rows) {
    return previous && rows.some(row => same(row, previous)) ? [...previous] : null;
  }

  function selectionSites(model, selected, decodedRead = null) {
    if (!selected) return [];
    const names = model.variables.map(v => v.name);
    if (model.kind === "native") return model.charts.map(chart => ({
      tableId: chart.id, tuple: chart.scope.map(name => selected[names.indexOf(name)])
    }));
    const read = decodedRead || readDisplay(model);
    const binding = read.bindings.find(b => same(b.row, selected));
    if (!binding) throw Error("Selection does not decode from a displayed witness row");
    return names.map((name, i) => ({tableId: "common-witness", tuple: [binding.witnessId, name, selected[i]]}));
  }

  function attachGallery(models) {
    const app = document.getElementById("reader");
    if (!app) return;
    const mode = app.querySelector("[data-mode]");
    const pinsBox = app.querySelector("[data-pins]");
    const choice = app.querySelector("[data-choice]");
    const status = app.querySelector("[data-status]");
    const bindingText = app.querySelector("[data-binding]");
    const state = {modelIndex: 0, pins: {}, selected: [...models[0].focusRow], latestRead: null};
    const modelNow = () => models[state.modelIndex];
    models.forEach((m, i) => {
      const option = document.createElement("option");
      option.value = String(i); option.textContent = m.label; mode.appendChild(option);
    });

    function makePins() {
      clearChildren(pinsBox);
      for (const variable of modelNow().variables) {
        const label = document.createElement("label");
        label.textContent = variable.name + " ";
        const control = document.createElement("select");
        control.setAttribute("aria-label", "Pin " + variable.name);
        const empty = document.createElement("option");
        empty.value = ""; empty.textContent = "unfixed"; control.appendChild(empty);
        for (const value of variable.values) {
          const option = document.createElement("option");
          option.value = value; option.textContent = value; control.appendChild(option);
        }
        control.value = state.pins[variable.name] || "";
        control.addEventListener("change", () => {
          if (control.value === "") delete state.pins[variable.name];
          else state.pins[variable.name] = control.value;
          refresh();
        });
        label.appendChild(control); pinsBox.appendChild(label);
      }
    }

    function refresh() {
      const model = modelNow();
      const read = readDisplay(model, state.pins);
      state.latestRead = read;
      const previous = state.selected;
      state.selected = retainSelection(previous, read.rows);
      clearChildren(choice);
      const empty = document.createElement("option");
      empty.value = ""; empty.textContent = "Choose one decoded distance function";
      choice.appendChild(empty);
      for (const row of read.rows) {
        const option = document.createElement("option");
        option.value = key(row);
        const w = read.bindings.find(b => same(b.row, row));
        option.textContent = (w ? w.witnessId + "  " : "") + "(" + row.join(", ") + ")";
        choice.appendChild(option);
      }
      choice.value = state.selected ? key(state.selected) : "";
      choice.disabled = !read.rows.length;
      const excluded = previous && !state.selected;
      status.textContent = read.rows.length + " compatible distance function" + (read.rows.length === 1 ? "" : "s") +
        "; endpoint scan: " + read.siteInspections + " binary sites." +
        (excluded ? " The preceding selection is excluded by these pins; choose another." : "");
      bindingText.textContent = state.selected ? "One retained assignment: " +
        model.variables.map((v, i) => v.name + "=" + state.selected[i]).join("; ") : "No distance function is selected.";
      app.querySelectorAll("[data-reader-board]").forEach(board => {
        board.hidden = Number(board.dataset.readerBoard) !== state.modelIndex;
        board.querySelectorAll(".selection-marker").forEach(marker => { marker.style.display = "none"; });
      });
      const active = app.querySelector('[data-reader-board="' + state.modelIndex + '"]');
      const sites = selectionSites(model, state.selected, read);
      active.querySelectorAll("g.incidence-site").forEach(site => {
        const chosen = sites.some(s => s.tableId === site.dataset.tableId && same(s.tuple, JSON.parse(site.dataset.tuple)));
        if (chosen) site.querySelector(".selection-marker").style.display = "inline";
      });
      app.dataset.selectedAssignment = state.selected ? key(state.selected) : "";
      app.dataset.compatibleCount = String(read.rows.length);
      const routeBox = app.querySelector("[data-route-evidence]");
      const routeNote = app.querySelector("[data-route-note]");
      const route = model.routeEvidence && state.selected ?
        model.routeEvidence.paths.find(p => same(p.target, state.selected)) : null;
      routeBox.hidden = !route;
      app.querySelectorAll("[data-route-target]").forEach(board => {
        board.hidden = !route || Number(board.dataset.routeModel) !== state.modelIndex ||
          !same(JSON.parse(board.dataset.routeTarget), route.target);
      });
      if (route) routeNote.textContent = route.stepIndices.length ?
        "Endpoint membership was read from the marks above. This separately supplied route uses native_step_edges[" +
        route.stepIndices.join("], [") + "] (zero-based indices). Follow the same complete native values at each stage." :
        "The selected endpoint is the distinguished focus. Its route has zero steps.";
    }

    mode.addEventListener("change", () => {
      state.modelIndex = Number(mode.value);
      const model = modelNow();
      state.pins = Object.fromEntries(Object.entries(state.pins).filter(([name, value]) =>
        model.variables.some(v => v.name === name && v.values.includes(value))));
      makePins(); refresh();
    });
    choice.addEventListener("change", () => { state.selected = choice.value ? JSON.parse(choice.value) : null; refresh(); });
    app.querySelector("[data-clear]").addEventListener("click", () => { state.pins = {}; makePins(); refresh(); });
    app.querySelector("[data-focus]").addEventListener("click", () => {
      state.pins = {}; state.selected = [...modelNow().focusRow]; makePins(); refresh();
    });
    app.querySelectorAll("g.incidence-site").forEach(site => site.addEventListener("click", () => {
      if (site.dataset.mark !== "1") return;
      const model = modelNow(), tuple = JSON.parse(site.dataset.tuple);
      if (model.kind === "witness") {
        const match = state.latestRead.bindings.find(b => b.witnessId === tuple[0]);
        if (match) state.selected = [...match.row];
      } else {
        const chart = model.charts.find(c => c.id === site.dataset.tableId);
        if (!chart) return;
        chart.scope.forEach((name, i) => { state.pins[name] = tuple[i]; });
        makePins();
      }
      refresh();
    }));
    makePins(); refresh();
  }

  const api = {key, same, cartesian, readDisplay, retainSelection, selectionSites, attachGallery};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else host.IncidenceReader = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
