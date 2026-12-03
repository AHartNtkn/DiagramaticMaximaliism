/* Linked-witness semantic readers and interactions. Every transition is read from the
 * visible source atlas or local legend. No generator or hidden brief decoder
 * is used. The browser adapter and Node tests use these same pure functions. */
(function (root) {
  'use strict';
  const own = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
  const copy = x => JSON.parse(JSON.stringify(x));
  const equal = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const label = x => typeof x === 'string' ? x : JSON.stringify(x);
  function requireThat(test, message) { if (!test) throw new Error(message); }
  function sourceRow(m, w) {
    const row = m.sourceRows.find(x => x.w === w);
    requireThat(row, 'Unknown source row: ' + label(w)); return row;
  }
  function targetRow(m, v) {
    const row = m.targetRows.find(x => x.v === v);
    requireThat(row, 'Unknown target row: ' + label(v)); return row;
  }
  function localRow(m, a) {
    const row = m.legend.find(x => x.state === a);
    requireThat(row, 'Unknown local state: ' + label(a)); return row;
  }
  function mismatch(targets, requested) {
    if (requested === null || requested === undefined) return null;
    for (let i = 0; i < targets.length; i++)
      if (!equal(targets[i], requested[i]))
        return {step: i, expected: requested[i], actual: targets[i]};
    return null;
  }
  function executeFinite(m, origin, script, requested = null) {
    sourceRow(m, origin);
    requireThat(Array.isArray(script), 'The command sequence must be an array.');
    if (requested !== null)
      requireThat(Array.isArray(requested) && requested.length === script.length + 1,
        'A requested trace needs one target before the first command and after every command.');
    if (requested !== null) for (const v of requested) targetRow(m, v);
    for (const e of script) requireThat(m.editNames.includes(e), 'Unknown command: ' + label(e));
    const states = [origin]; let failure = null;
    for (let i = 0; i < script.length; i++) {
      const e = script[i], row = sourceRow(m, states[states.length - 1]);
      if (row.ports[e] === null || row.ports[e] === undefined) {
        failure = {step: i + 1, edit: e, state: row.w}; break;
      }
      states.push(row.ports[e]);
    }
    const targets = states.map(w => sourceRow(m, w).target);
    return {origin, states, targets, failure, mismatch: mismatch(targets, requested)};
  }
  function rejection(execution) {
    const f = execution.failure, d = execution.mismatch;
    if (d && (!f || d.step < f.step)) return Object.assign({kind: 'projection-mismatch'}, d);
    if (f) return Object.assign({kind: 'disabled'}, f);
    return d ? Object.assign({kind: 'projection-mismatch'}, d) : null;
  }
  function previewFinite(m, start, script, requested = null) {
    const origins = own(start, 'selected') ? [start.selected] : targetRow(m, start.target).fibre;
    const executions = origins.map(w => executeFinite(m, w, script, requested));
    const compatible = executions.filter(e => !e.failure && !e.mismatch).map(e => e.origin);
    return {executions, compatible, certificate: compatible.length ? null : {
      kind: 'incompatible-trace', reasons: executions.map(e => ({origin: e.origin, reason: rejection(e)}))}};
  }
  function initialState(m) {
    if (m.kind === 'finite') return {selected: null, retained: null, target: m.targetRows[0].v};
    const selected = m.selected ? m.selected.slice() : null;
    return {selected, retained: null, target: selected ? uniformHistogram(m, selected) : m.startHist.slice()};
  }
  function selectFinite(m, state, source) {
    const row = sourceRow(m, source);
    return Object.assign({}, state, {selected: source, target: row.target});
  }
  function pauseFinite(m, state) {
    requireThat(state.selected !== null, 'Select a source before pausing.');
    requireThat(state.retained === null, 'Resume or forget the existing retained source before pausing another.');
    const row = sourceRow(m, state.selected);
    const retained = m.keepSelection ? {kind: 'identity', source: state.selected, target: row.target}
      : {kind: 'discarded', target: row.target};
    return Object.assign({}, state, {selected: null, retained, target: row.target});
  }
  function resumeFinite(m, state) {
    requireThat(state.retained !== null, 'There is no paused source.');
    const r = state.retained;
    if (r.kind === 'identity') return {status: 'restored', candidates: [r.source],
      state: Object.assign({}, state, {selected: r.source, target: r.target, retained: null})};
    const candidates = targetRow(m, r.target).fibre.slice();
    if (candidates.length === 1) return {status: 'deduced', candidates,
      state: Object.assign({}, state, {selected: candidates[0], target: r.target, retained: null})};
    return {status: 'unretained-family', candidates, state: Object.assign({}, state, {target: r.target, selected: null})};
  }
  function liftFinite(m, source, lift, target, choice = null) {
    const old = sourceRow(m, source); targetRow(m, target);
    requireThat(own(m.lifts, lift), 'Unknown authorized-lift relation.');
    const eligible = m.sourceRows.filter(row => row.target === target &&
      m.lifts[lift].some(pair => pair[0] === source && pair[1] === row.w)).map(row => row.w);
    if (choice !== null) requireThat(eligible.includes(choice), 'The selected successor is not authorized.');
    const retained = m.tasks.retain || [];
    const retention = eligible.map(w => {
      const next = sourceRow(m, w);
      const preserved = retained.filter(r => old.readingText[r] === next.readingText[r]);
      return {w, preserved, lost: retained.filter(r => !preserved.includes(r))};
    });
    const forced_loss = eligible.length ? retained.filter(r => retention.every(x => x.lost.includes(r))) : [];
    const status = !eligible.length ? 'empty' : choice !== null ? 'chosen' : eligible.length === 1 ? 'unique' : 'ambiguous';
    return {eligible, status, selected: choice !== null ? choice : eligible.length === 1 ? eligible[0] : null,
      forced_loss, joint_preservable: retention.some(x => x.lost.length === 0), retention};
  }
  function previewTargetLift(m, sourceTarget, lift, target) {
    const origins = targetRow(m, sourceTarget).fibre;
    targetRow(m, target);
    const source_results = origins.map(source => ({source, result: liftFinite(m, source, lift, target)}));
    const pairs = source_results.flatMap(item => item.result.eligible.map(next => [item.source, next]));
    return {pairs, source_results};
  }
  function uniformHistogram(m, word) {
    requireThat(Array.isArray(word) && word.length === m.n, 'A source must assign every named position.');
    const h = m.bins.map(() => 0);
    for (const a of word) {
      const b = localRow(m, a).projected, j = m.bins.indexOf(b);
      requireThat(j >= 0, 'Unknown projected label.'); h[j]++;
    }
    return h;
  }
  function executeUniform(m, origin, script, requested = null) {
    uniformHistogram(m, origin);
    if (requested !== null)
      requireThat(Array.isArray(requested) && requested.length === script.length + 1, 'Wrong requested trace length.');
    if (requested !== null) requireThat(requested.every(h => Array.isArray(h) && h.length === m.bins.length &&
      h.every(x => Number.isInteger(x) && x >= 0) && h.reduce((x, y) => x + y, 0) === m.n), 'Invalid requested histogram.');
    for (const event of script) {
      requireThat(Array.isArray(event) && event.length === 2, 'An event is [position, command].');
      requireThat(Number.isInteger(event[0]) && event[0] >= 0 && event[0] < m.n, 'Position out of range.');
      requireThat(m.editNames.includes(event[1]), 'Unknown local command: ' + label(event[1]));
    }
    const states = [origin.slice()]; let failure = null;
    for (let i = 0; i < script.length; i++) {
      const [position, edit] = script[i], current = states[states.length - 1], row = localRow(m, current[position]);
      if (row.ports[edit] === null || row.ports[edit] === undefined) {
        failure = {step: i + 1, edit, state: row.state, position}; break;
      }
      const next = current.slice(); next[position] = row.ports[edit]; states.push(next);
    }
    const targets = states.map(w => uniformHistogram(m, w));
    return {origin: origin.slice(), states, targets, failure, mismatch: mismatch(targets, requested)};
  }
  function pauseUniform(m, state) {
    requireThat(state.selected !== null, 'Choose a source before pausing.');
    requireThat(state.retained === null, 'Resume or forget the existing retained source before pausing another.');
    return {selected: null, retained: {kind: 'word', word: state.selected.slice()},
      target: uniformHistogram(m, state.selected)};
  }
  function resumeUniform(m, state) {
    requireThat(state.retained && state.retained.kind === 'word', 'There is no retained word.');
    const word = state.retained.word.slice();
    return {status: 'restored', state: {selected: word, retained: null, target: uniformHistogram(m, word)}};
  }
  function quotaArcs(m, family, layer) {
    if (layer < 0 || layer >= m.n) return [];
    const left = family.layers[layer] || [], right = family.layers[layer + 1] || [];
    const arcs = [];
    for (const [quota] of left) for (const a of family.allowed[layer] || []) {
      const next = quota.slice(); next[m.bins.indexOf(localRow(m, a).projected)]++;
      if (right.some(([q]) => equal(q, next))) arcs.push({from: quota.slice(), to: next, state: a});
    }
    return arcs;
  }

  const API = {sourceRow, targetRow, localRow, executeFinite, previewFinite, initialState,
    selectFinite, pauseFinite, resumeFinite, liftFinite, previewTargetLift, uniformHistogram,
    executeUniform, pauseUniform, resumeUniform, quotaArcs};
  if (typeof module !== 'undefined' && module.exports) module.exports = API;
  root.LinkedWitnessViews = API;

  function mount() {
    const dataNode = document.getElementById('linked-witness-data'); if (!dataNode) return;
    const m = JSON.parse(dataNode.textContent); let state = initialState(m);
    const byId = id => document.getElementById(id);
    const clear = node => { while (node.firstChild) node.removeChild(node.firstChild); return node; };
    function el(tag, text, className) {
      const node = document.createElement(tag);
      if (text !== undefined && text !== null) node.textContent = String(text);
      if (className) node.className = className; return node;
    }
    function add(parent, ...nodes) { for (const node of nodes) if (node) parent.appendChild(node); return parent; }
    function button(text, action, disabled = false, className = '') {
      const b = el('button', text, className); b.type = 'button'; b.disabled = disabled;
      b.addEventListener('click', () => guarded(action)); return b;
    }
    function guarded(action) { try { action(); } catch (err) { message(err.message, true); } }
    function message(text, bad = false) {
      const box = byId('status'); box.textContent = text; box.className = bad ? 'status bad' : 'status';
    }
    function attrs(parent, readings) {
      const list = el('dl', null, 'readings');
      for (const [name, value] of Object.entries(readings || {})) add(list, el('dt', name), el('dd', label(value)));
      add(parent, list); return list;
    }
    function table(headers, rows) {
      const t = el('table'), head = el('tr'); headers.forEach(h => add(head, el('th', h)));
      add(t, add(el('thead'), head)); const body = el('tbody');
      for (const row of rows) {
        const tr = el('tr'); for (const value of row) {
          const cell = el('td'); if (value && typeof value === 'object' && value.nodeType) add(cell, value);
          else cell.textContent = value === null || value === undefined ? '—' : String(value); add(tr, cell);
        } add(body, tr);
      } add(t, body); return add(el('div', null, 'table-scroll'), t);
    }
    function readingsText(readings) { return Object.entries(readings || {}).map(([r, v]) => r + '=' + label(v)).join('; ') || 'No requested reading'; }
    function failureText(f) { return f ? 'Step ' + f.step + ': ' + f.edit + ' disabled at ' + label(f.state) +
      (own(f, 'position') ? ', position ' + f.position : '') : 'None'; }
    function mismatchText(d) { return d ? 'Step ' + d.step + ': requested ' + label(d.expected) + ', actual ' + label(d.actual) : 'None'; }
    function executionCard(ex, script, choose) {
      const card = el('div', null, 'execution');
      add(card, el('h4', 'Source execution from ' + label(ex.origin)));
      const rows = ex.states.map((w, i) => [i, i === 0 ? 'start' : label(script[i - 1]), label(w), label(ex.targets[i])]);
      add(card, table(['Step', 'Command', 'Actual source', 'Projected target'], rows),
        el('p', 'First disabled step: ' + failureText(ex.failure), ex.failure ? 'bad-text' : ''),
        el('p', 'Projection mismatch: ' + mismatchText(ex.mismatch), ex.mismatch ? 'bad-text' : ''));
      if (choose) add(card, button('Choose this example source', choose));
      return card;
    }
    function clearTransient() {
      ['trace-output', 'lift-output'].forEach(id => { if (byId(id)) clear(byId(id)); });
      if (byId('word-input')) byId('word-input').value = '[]';
    }
    function retentionControls() {
      const panel = clear(byId('retention-controls'));
      const finite = m.kind === 'finite';
      add(panel, button('Pause source → target-only display', () => {
        state = finite ? pauseFinite(m, state) : pauseUniform(m, state);
        clearTransient(); refresh();
        message(finite && !m.keepSelection ? 'The selected identity was discarded. Only a compatible family can be recovered.' :
          'The actual selected source is retained off screen. Target-only previews do not replace it.');
      }, state.selected === null || state.retained !== null));
      add(panel, button('Resume retained source', () => {
        const result = finite ? resumeFinite(m, state) : resumeUniform(m, state);
        state = result.state; clearTransient(); refresh();
        if (result.status === 'restored') message('Restored the actual retained source.');
        else if (result.status === 'deduced') message('The target has exactly one compatible source. Its identity follows from this fibre.');
        else {
          message('Exact identity was not retained. These are compatible examples, not recovered identity.');
          const out = byId('trace-output');
          result.candidates.forEach(w => add(out, button('Choose example ' + w, () => {
            state.retained = null; state = selectFinite(m, state, w); refresh();
            message('Chose a new compatible example; the earlier identity is unavailable.');
          })));
        }
      }, state.retained === null));
      add(panel, button('Forget retained source', () => {
        state.retained = null; refresh(); message('Discarded the retained source.');
      }, state.retained === null, 'quiet'));
      let text;
      if (finite) {
        text = m.keepSelection ? 'Retention convention: one source-row identity is kept for exact continuation. '
          : 'Retention convention: this count-only brief permits the identity to be discarded. ';
        if (state.retained && state.retained.kind === 'identity') {
          const size = targetRow(m, state.retained.target).fibre.length;
          text += 'Paused target ' + state.retained.target + '; its fibre has ' + size + ' sources. ' +
            'A compact selector would need ' + Math.ceil(Math.log2(size)) + ' bits; this reference UI stores a literal row identifier.';
        }
      } else {
        text = 'Retention convention: the complete selected word is stored, using ' + m.n +
          ' local-state names (' + m.n * Math.ceil(Math.log2(m.legend.length)) +
          ' bits in the fixed-width local-state encoding). This UI does not claim the sharp rank encoding.';
      }
      if (state.retained && state.selected !== null) text += ' A new selected example and the earlier paused source are both present; these are two source-dependent records.';
      add(panel, el('p', text, 'note'));
    }
    function finiteProjection() {
      const diagram = clear(byId('projection-diagram'));
      const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      const height = Math.max(m.sourceRows.length * 46 + 24, m.targetRows.length * 70 + 24);
      svg.setAttribute('viewBox', '0 0 850 ' + height); svg.setAttribute('role', 'img');
      svg.setAttribute('aria-label', 'Every source row connects to its projected target.');
      function shape(tag, attributes, text) {
        const e = document.createElementNS(svg.namespaceURI, tag);
        Object.entries(attributes).forEach(([k, v]) => e.setAttribute(k, v));
        if (text !== undefined) e.textContent = text; svg.appendChild(e); return e;
      }
      m.sourceRows.forEach((r, i) => {
        const j = m.targetRows.findIndex(t => t.v === r.target);
        shape('line', {x1: 360, y1: i * 46 + 35, x2: 565, y2: j * 70 + 40,
          stroke: state.selected === r.w ? '#b24c17' : '#a6b2b5', 'stroke-width': state.selected === r.w ? 3 : 1});
      });
      m.sourceRows.forEach((r, i) => {
        shape('rect', {x: 5, y: i * 46 + 14, width: 355, height: 38, rx: 5,
          fill: state.selected === r.w ? '#fff0df' : '#f3f7f7', stroke: '#9eb1b2'});
        shape('text', {x: 15, y: i * 46 + 38, 'font-size': 12}, r.w + ' · ' + readingsText(r.readingText));
      });
      m.targetRows.forEach((r, j) => {
        shape('rect', {x: 565, y: j * 70 + 14, width: 280, height: 52, rx: 7, fill: '#e5f1ed', stroke: '#6b988c'});
        shape('text', {x: 578, y: j * 70 + 35, 'font-size': 14}, r.v + ' · fibre size ' + r.fibre.length);
        shape('text', {x: 578, y: j * 70 + 54, 'font-size': 11}, readingsText(r.readingText));
      });
      add(diagram, svg);
    }
    function refreshFinite() {
      const panel = clear(byId('selected-pane'));
      if (state.selected === null) add(panel, el('p', 'No source is currently selected. Select an explicit source row below.', 'empty'));
      else {
        const row = sourceRow(m, state.selected);
        add(panel, el('h3', 'Selected source ' + row.w), el('p', 'Projected target: ' + row.target)); attrs(panel, row.readingText);
        const ports = el('div', null, 'ports');
        for (const edit of m.editNames) {
          const next = row.ports[edit];
          add(ports, button(edit + (next === null ? ' · disabled' : ' → ' + next), () => {
            const execution = executeFinite(m, state.selected, [edit]);
            if (!execution.failure) state = selectFinite(m, state, execution.states[1]);
            refresh(); clear(byId('trace-output')).appendChild(executionCard(execution, [edit], null));
            message(execution.failure ? failureText(execution.failure) : 'Executed ' + edit + ' from the actual selected source.');
          }, next === null));
        } add(panel, ports);
      }
      const target = targetRow(m, state.target), targetPanel = clear(byId('target-pane'));
      add(targetPanel, el('h3', 'Target ' + target.v), el('p', 'Compatible source family: {' + target.fibre.join(', ') + '}'));
      attrs(targetPanel, target.readingText);
      for (const [r, possible] of Object.entries(target.possible || {})) {
        const inference = target.inference[r];
        add(targetPanel, el('p', r + ': ' + (inference && inference.descends ? 'exact value ' : 'possible values ') +
          '{' + target.possibleText[r].join(', ') + '}'));
        if (inference && !inference.descends) {
          const pair = inference.counterexample || [];
          add(targetPanel, el('p', 'Refused exact inference: ' + pair.map(w =>
            w + ' gives ' + sourceRow(m, w).readingText[r]).join('; ') + '. Both project to ' + target.v + '.', 'certificate'));
        }
      }
      for (const [command, inference] of Object.entries(target.edit_inference || {})) {
        add(targetPanel, el('p', 'Projected command ' + command + ': ' +
          (inference.descends ? 'exact one-step result' : 'depends on source choice') + '.'));
        add(targetPanel, table(['Source', 'One-step outcome'], Object.entries(inference.outcomes).map(([w, outcome]) => [w, label(outcome)])));
        if (inference.counterexample) add(targetPanel, el('p', 'Refused exact edit inference: source pair ' + label(inference.counterexample) + '.', 'certificate'));
      }
      byId('target-choice').value = state.target;
      document.querySelectorAll('[data-source-index]').forEach(node => {
        const r = m.sourceRows[Number(node.dataset.sourceIndex)];
        node.classList.toggle('selected-row', state.selected === r.w);
      });
      finiteProjection(); retentionControls();
    }
    function showFinitePreview(result, script, heading) {
      const out = clear(byId('trace-output')); add(out, el('h3', heading));
      add(out, el('p', result.compatible.length + ' compatible original source(s). Each row follows one original source through the whole sequence.'));
      result.executions.forEach(ex => add(out, executionCard(ex, script,
        !ex.failure && !ex.mismatch ? () => {
          state = selectFinite(m, state, ex.origin); refresh();
          message('Selected a compatible example source. Any paused original remains separately retained.');
        } : null)));
      if (result.certificate) {
        add(out, el('h4', 'Incompatible-trace certificate'));
        add(out, table(['Original source', 'Earliest rejecting fact'], result.certificate.reasons.map(x =>
          [x.origin, x.reason.kind === 'disabled' ? failureText(x.reason) : mismatchText(x.reason)])));
      }
    }
    function showLift(result, source, lift, target) {
      const out = clear(byId('lift-output'));
      add(out, el('h3', 'Authorized successors of ' + source + ' at ' + target), el('p', 'Status: ' + result.status));
      if (!result.eligible.length) { add(out, el('p', 'No allowed pair reaches the requested target. The source is unchanged.', 'certificate')); return; }
      if (result.forced_loss.length) add(out, el('p', 'Unavoidable named loss: ' + result.forced_loss.join(', ') + '.', 'certificate'));
      if (!result.joint_preservable) add(out, el('p', 'No authorized lift preserves all required readings together.', 'certificate'));
      const rows = result.retention.map(item => [item.w, item.preserved.join(', ') || 'none', item.lost.join(', ') || 'none',
        button((result.eligible.length === 1 ? 'Apply unique lift ' : 'Choose lift ') + item.w, () => {
          requireThat(state.selected === source, 'The selected source changed. Inspect the authorized lifts again.');
          const checked = liftFinite(m, source, lift, target, item.w);
          state = selectFinite(m, state, checked.selected); refresh(); clear(byId('lift-output'));
          message('Applied the explicit authorized lift. Lost named readings: ' + (item.lost.join(', ') || 'none') + '.');
        })]);
      add(out, table(['Successor', 'Preserved', 'Lost', 'Explicit action'], rows));
    }
    function showTargetLift(result, sourceTarget, lift, target) {
      const out = clear(byId('lift-output'));
      add(out, el('h3', 'Target-only authorized lifts from ' + sourceTarget + ' to ' + target),
        el('p', 'Every original source in the inspected fibre is retained as a distinct row. This preview neither reads nor changes a selected or paused source. Select an explicit example source before applying a lift.'));
      const pairs = result.source_results.flatMap(item => item.result.retention.map(row =>
        [item.source, row.w, row.preserved.join(', ') || 'none', row.lost.join(', ') || 'none']));
      add(out, table(['Original source', 'Authorized successor', 'Preserved named readings', 'Lost named readings'], pairs));
      if (!pairs.length) add(out, el('p', 'No original source in this fibre has an authorized successor at the requested target.', 'certificate'));
      add(out, table(['Original source', 'Eligible successors', 'Unavoidable named loss', 'Joint preservation', 'Explicit source choice'],
        result.source_results.map(item => [item.source, label(item.result.eligible),
          item.result.eligible.length ? item.result.forced_loss.join(', ') || 'none' : 'No authorized change',
          item.result.eligible.length ? item.result.joint_preservable ? 'possible' : 'impossible' : 'No authorized change',
          button('Select example source ' + item.source, () => {
            state = selectFinite(m, state, item.source); refresh(); clear(byId('lift-output'));
            message('Selected an explicit example source. Inspect its authorized lifts before applying a change. Any paused original remains separately retained.');
          })])));
    }
    function initFinite() {
      const selector = byId('target-choice');
      m.targetRows.forEach(r => { const option = el('option', r.v); option.value = r.v; add(selector, option); });
      selector.addEventListener('change', () => { state.target = selector.value; refresh(); message('Inspecting target ' + state.target + '.'); });
      document.querySelectorAll('[data-select-source]').forEach(buttonNode => {
        buttonNode.addEventListener('click', () => guarded(() => {
          const row = m.sourceRows[Number(buttonNode.dataset.selectSource)];
          state = selectFinite(m, state, row.w); refresh(); message('Selected the explicitly named source ' + row.w + '.');
        }));
      });
      byId('preview-run').addEventListener('click', () => guarded(() => {
        const script = JSON.parse(byId('script-input').value), raw = byId('requested-input').value.trim();
        const requested = !raw || raw === 'null' ? null : JSON.parse(raw);
        const result = previewFinite(m, {target: state.target}, script, requested);
        showFinitePreview(result, script, 'Target-only preview from ' + state.target);
        message('Previewed the whole sequence from the target fibre. The selected and retained sources were not changed.');
      }));
      const relationSelect = byId('lift-name'), targetSelect = byId('lift-target');
      if (relationSelect) {
        Object.keys(m.lifts).forEach(name => { const o = el('option', name); o.value = name; add(relationSelect, o); });
        m.targetRows.forEach(r => { const o = el('option', r.v); o.value = r.v; add(targetSelect, o); });
        byId('lift-run').addEventListener('click', () => guarded(() => {
          requireThat(state.selected !== null, 'Select a source before requesting a target update.');
          showLift(liftFinite(m, state.selected, relationSelect.value, targetSelect.value), state.selected, relationSelect.value, targetSelect.value);
        }));
        byId('target-lift-run').addEventListener('click', () => guarded(() => {
          showTargetLift(previewTargetLift(m, state.target, relationSelect.value, targetSelect.value),
            state.target, relationSelect.value, targetSelect.value);
          message('Previewed authorized pairs for the entire inspected target fibre. No source or successor was selected.');
        }));
      }
      document.querySelectorAll('[data-preview-index]').forEach(node => node.addEventListener('click', () => {
        const p = m.previews[Number(node.dataset.previewIndex)];
        const result = previewFinite(m, p.start, p.script, p.requested);
        showFinitePreview(result, p.script, 'Supplied ' + (own(p.start, 'selected') ? 'selected-source' : 'target-only') + ' preview');
      }));
      document.querySelectorAll('[data-target-lift-index]').forEach(node => node.addEventListener('click', () => guarded(() => {
        const p = m.liftPreviews[Number(node.dataset.targetLiftIndex)];
        showTargetLift(previewTargetLift(m, p.start_target, p.lift, p.target), p.start_target, p.lift, p.target);
      })));
      refreshFinite();
    }
    function histogramDisplay(parent, histogram, word) {
      const bins = el('div', null, 'histogram');
      m.bins.forEach((b, j) => {
        const lane = el('div', null, 'bin-lane'); add(lane, el('strong', b + ': ' + histogram[j]));
        const bar = el('div', null, 'bar'); const fill = el('div', null, 'bar-fill');
        fill.style.width = 100 * histogram[j] / m.n + '%'; add(bar, fill); add(lane, bar);
        if (word) add(lane, el('small', 'Linked positions: ' + word.map((a, i) => localRow(m, a).projected === b ? i : null).filter(x => x !== null).join(', ')));
        else {
          const count = histogram[j];
          const assignment = count === 0 ? 'No positions project here.'
            : count === m.n ? 'All positions project here.'
            : 'The histogram leaves the identities of these positions undetermined.';
          add(lane, el('small', assignment));
        }
        add(bins, lane);
      }); add(parent, bins);
    }
    function uniformProjection(parent, word) {
      if (!word) return;
      const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      const cols = Math.min(8, m.n), rows = Math.ceil(m.n / cols), laneY = 70 * rows + 30;
      const height = laneY + m.bins.length * 40 + 12;
      svg.setAttribute('viewBox', '0 0 900 ' + height); svg.setAttribute('role', 'img');
      svg.setAttribute('aria-label', 'Named source positions linked to projected histogram lanes.');
      function shape(tag, attributes, text) {
        const e = document.createElementNS(svg.namespaceURI, tag); Object.entries(attributes).forEach(([k, v]) => e.setAttribute(k, v));
        if (text !== undefined) e.textContent = text; svg.appendChild(e); return e;
      }
      word.forEach((a, i) => {
        const x = 12 + (i % cols) * (880 / cols), y = 10 + Math.floor(i / cols) * 70;
        const j = m.bins.indexOf(localRow(m, a).projected);
        shape('line', {x1: x + 42, y1: y + 44, x2: 55 + (i + 0.5) * (790 / m.n), y2: laneY + j * 40,
          stroke: '#88aaa2', 'stroke-width': 1, opacity: .6});
      });
      m.bins.forEach((b, j) => {
        shape('rect', {x: 10, y: laneY + j * 40 - 12, width: 880, height: 26, rx: 3, fill: '#e3efeb', stroke: '#7ba08f'});
        shape('text', {x: 20, y: laneY + j * 40 + 5, 'font-size': 12}, 'Target lane ' + b);
      });
      word.forEach((a, i) => {
        const x = 12 + (i % cols) * (880 / cols), y = 10 + Math.floor(i / cols) * 70;
        shape('rect', {x, y, width: 93, height: 44, rx: 4, fill: '#fff5e8', stroke: '#c79963'});
        shape('text', {x: x + 6, y: y + 17, 'font-size': 12}, 'Position ' + i + ': ' + a);
        shape('text', {x: x + 6, y: y + 34, 'font-size': 11}, 'q(' + a + ') = ' + localRow(m, a).projected);
      }); add(parent, svg);
    }
    function refreshUniform() {
      const panel = clear(byId('selected-pane'));
      if (!state.selected) add(panel, el('p', 'No source word is selected. Choose a displayed compatible example or enter all position values.', 'empty'));
      else {
        const grid = el('div', null, 'position-grid');
        state.selected.forEach((a, i) => {
          const row = localRow(m, a), tile = el('div', null, 'position-tile');
          add(tile, el('h4', 'Position ' + i), el('strong', a), el('div', 'q(' + a + ') = ' + row.projected, 'projection-label'));
          attrs(tile, row.readingText); const ports = el('div', null, 'ports');
          m.editNames.forEach(edit => {
            const next = row.ports[edit];
            add(ports, button(edit + (next === null ? ' · disabled' : ' → ' + next), () => {
              const execution = executeUniform(m, state.selected, [[i, edit]]);
              if (!execution.failure) state.selected = execution.states[1].slice();
              state.target = uniformHistogram(m, state.selected); refresh();
              clear(byId('trace-output')).appendChild(executionCard(execution, [[i, edit]], null));
              message('Edited the actual selected position ' + i + '. The supplied target-only preview remains anchored to its stated start histogram.');
            }, next === null));
          }); add(tile, ports); add(grid, tile);
        }); add(panel, grid);
      }
      const target = clear(byId('target-pane'));
      add(target, el('h3', state.selected ? 'Current selected target' : 'Current target-only display'));
      histogramDisplay(target, state.target, state.selected);
      const diagram = clear(byId('projection-diagram'));
      uniformProjection(diagram, state.selected);
      if (!state.selected) {
        const anchor = equal(state.target, m.startHist)
          ? 'The quota diagrams below classify executions from this histogram for the supplied commands.'
          : 'The quota diagrams below refer to the supplied starting histogram ' + label(m.startHist) + '.';
        add(diagram, el('p', anchor));
      }
      retentionControls();
    }
    function showQuotaGraph(family, index, parent) {
      clear(parent);
      const left = family.layers[index] || [], right = family.layers[index + 1] || [], arcs = quotaArcs(m, family, index);
      add(parent, el('p', 'Prefix choices at position ' + index + '. Accept only paths ending at the final quota ' + label(m.startHist) + '. Dead partial branches may be present.'));
      const groups = new Map();
      for (const arc of arcs) {
        const key = label(arc.from) + '>' + label(arc.to);
        if (!groups.has(key)) groups.set(key, []); groups.get(key).push(arc);
      }
      const parallel = Math.max(1, ...Array.from(groups.values(), group => group.length));
      const padding = 20 + parallel * 12;
      const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      const height = padding * 2 + Math.max(left.length, right.length, 1) * 50;
      svg.setAttribute('viewBox', '0 0 850 ' + height); svg.setAttribute('role', 'img');
      svg.setAttribute('aria-label', 'Adjacent quota layers with local-state-labelled arcs.');
      function shape(tag, attrsMap, text) {
        const e = document.createElementNS(svg.namespaceURI, tag); Object.entries(attrsMap).forEach(([k, v]) => e.setAttribute(k, v));
        if (text !== undefined) e.textContent = text; svg.appendChild(e); return e;
      }
      for (const group of groups.values()) group.forEach((arc, branch) => {
        const i = left.findIndex(([q]) => equal(q, arc.from)), j = right.findIndex(([q]) => equal(q, arc.to));
        const start = padding + 17 + i * 50, end = padding + 17 + j * 50;
        const bend = (branch - (group.length - 1) / 2) * 36;
        const control = (start + end) / 2 + bend;
        shape('path', {d: 'M 280 ' + start + ' Q 425 ' + control + ' 570 ' + end, fill: 'none', stroke: '#91a7a0'});
        shape('text', {x: 395, y: (start + end) / 2 + bend / 2 - 4, 'font-size': 11}, arc.state);
      });
      [left, right].forEach((layer, side) => layer.forEach(([quota, count], i) => {
        const x = side ? 570 : 5;
        shape('rect', {x, y: padding + i * 50, width: 275, height: 34, rx: 4, fill: '#e8f1ee', stroke: '#a2b7ae'});
        shape('text', {x: x + 9, y: padding + 22 + i * 50, 'font-size': 12}, label(quota) + ' · prefix count ' + count);
      }));
      add(parent, svg, table(['Quota before', 'Local state at position ' + index, 'Quota after'], arcs.map(a => [label(a.from), a.state, label(a.to)])));
    }
    function initUniform() {
      byId('word-input').value = '[]';
      byId('word-choose').addEventListener('click', () => guarded(() => {
        const word = JSON.parse(byId('word-input').value); const hist = uniformHistogram(m, word);
        state.selected = word.slice(); state.target = hist; byId('word-input').value = '[]'; refresh();
        message('Selected the word explicitly entered for all named positions.');
      }));
      byId('selected-preview').addEventListener('click', () => guarded(() => {
        requireThat(state.selected !== null, 'Select a word first.');
        const ex = executeUniform(m, state.selected, m.script, m.requested);
        clear(byId('trace-output')).appendChild(executionCard(ex, m.script, null));
        message('Replayed the supplied commands from the actual current selection. The supplied target-only family was not changed.');
      }));
      const familyPanel = byId('family-panels');
      const families = [{title: 'Successful compatible sources', data: m.result.success}].concat(
        m.result.failures.map(f => ({title: 'First disabled command at step ' + f.step, data: f})));
      families.forEach((item, i) => {
        const family = item.data, section = el('section', null, 'family');
        add(section, el('h3', item.title + ' · ' + family.count + ' source(s)'));
        if (i === 0 && family.count === '0') add(section, el('p',
          'Incompatibility certificate: no path through these allowed initial local states reaches the final histogram quota. The complete quota layers below certify the zero accepted count.', 'certificate'));
        if (i > 0) add(section, el('p', 'This first-failure family is counted from the initial histogram, independently of any requested target-trace filter.'));
        if (family.sample) add(section, executionCard(family.sample, m.script, () => {
          state.selected = family.sample.origin.slice(); state.target = uniformHistogram(m, state.selected); refresh();
          message('Chose the displayed example source. A separately paused original has not been replaced.');
        }));
        else add(section, el('p', 'No example: this family is empty.'));
        const select = el('select'); for (let layer = 0; layer < m.n; layer++) {
          const option = el('option', 'Positions ' + layer + ' → ' + (layer + 1)); option.value = layer; add(select, option);
        }
        const graph = el('div', null, 'quota-graph');
        select.addEventListener('change', () => showQuotaGraph(family, Number(select.value), graph));
        add(section, el('h4', 'Quota decision diagram'), el('p', 'A local state labels each arc. The visible local legend gives its projected increment.'), select, graph);
        showQuotaGraph(family, 0, graph);
        const details = el('details'); add(details, el('summary', 'Complete allowed choices and quota layers'));
        add(details, table(['Named position', 'Allowed initial local states'], family.allowed.map((values, position) => [position, label(values)])));
        add(details, table(['Layer', 'Accumulated quota', 'Prefix count'], family.layers.flatMap((layer, index) =>
          layer.map(([quota, count]) => [index, label(quota), count]))));
        add(section, details); add(familyPanel, section);
      });
      refreshUniform();
    }
    function refresh() { if (m.kind === 'finite') refreshFinite(); else refreshUniform(); }
    if (m.kind === 'finite') initFinite(); else initUniform();
  }
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
  }
})(typeof globalThis !== 'undefined' ? globalThis : this);
