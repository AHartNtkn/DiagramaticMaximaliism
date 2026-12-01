/* Q65 pure state semantics. No network, browser globals, or external modules. */
(function (global) {
  'use strict';
  const copy = value => JSON.parse(JSON.stringify(value));
  const sorted = value => Array.isArray(value) ? value.map(sorted) :
    value && typeof value === 'object' ? Object.fromEntries(Object.keys(value).sort().map(k => [k, sorted(value[k])])) : value;
  const same = (a, b) => JSON.stringify(sorted(a)) === JSON.stringify(sorted(b));
  const requireThat = (test, message) => { if (!test) throw new Error(message); };
  function stateIndex(value, size) {
    const i = value === undefined ? 0 : value;
    requireThat(Number.isInteger(i) && i >= 0 && i < size, 'state index out of bounds');
    return i;
  }
  function diagnostic(nodes, edges) {
    const adjacency = new Map(nodes.map(n => [n, []]));
    for (const e of edges) { adjacency.get(e.u).push(e.v); adjacency.get(e.v).push(e.u); }
    const visited = new Set(), components = [];
    for (const root of nodes) {
      if (visited.has(root)) continue;
      const group = [], pending = [root]; visited.add(root);
      while (pending.length) {
        const node = pending.pop(); group.push(node);
        for (const target of adjacency.get(node)) if (!visited.has(target)) {
          visited.add(target); pending.push(target);
        }
      }
      components.push(group.sort());
    }
    return { connected: components.length === 1,
      acyclic: edges.length === nodes.length - components.length, components };
  }
  function mllView(record, controls) {
    const cert = record.certificate, step = stateIndex(controls.step, cert.states.length), s = cert.states[step];
    const nodes = Object.keys(s.nodes).sort(), pars = nodes.filter(id => s.nodes[id].op === 'par');
    const supplied = controls.switching === undefined ? {} : controls.switching;
    requireThat(supplied && typeof supplied === 'object' && !Array.isArray(supplied), 'bad switching');
    requireThat(Object.keys(supplied).every(id => pars.includes(id) && ['L', 'R'].includes(supplied[id])), 'bad par ID/side');
    const switching = Object.fromEntries(pars.map(id => [id, Object.hasOwn(supplied, id) ? supplied[id] : 'L']));
    const edges = [];
    for (const id of nodes) {
      const node = s.nodes[id];
      if (node.op === 'tensor' || node.op === 'par') for (const [side, key] of [['L', 'left'], ['R', 'right']]) {
        if (node.op === 'tensor' || switching[id] === side) edges.push({id: 'prem:' + id + ':' + side, u: id, v: node[key]});
      }
    }
    for (const [kind, label] of [['axioms', 'ax:'], ['cuts', 'cut:']]) {
      for (const id of Object.keys(s[kind])) edges.push({id: label + id, u: s[kind][id][0], v: s[kind][id][1]});
    }
    edges.sort((a, b) => a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
    const w = cert.witness;
    return {step, switching, nodes, edges, diagnostic: diagnostic(nodes, edges),
      highlight: step === 0 && w && same(w.switching, switching) ? w : null};
  }
  function unfold(graph) {
    let visits = 0;
    function walk(id, binders, path) {
      requireThat(++visits <= 200000, 'unfolding display limit');
      requireThat(!path.has(id), 'cyclic structural graph');
      const n = graph.nodes[id], next = new Set(path); next.add(id);
      requireThat(n !== undefined, 'dangling structural reference');
      if (n.op === 'ctor') return ['ctor', n.name, n.ports.map(p => walk(p, binders, next))];
      if (n.op === 'app') return ['app', ...n.ports.map(p => walk(p, binders, next))];
      if (n.op === 'lam') return ['lam', n.param, walk(n.ports[0], binders.concat(id), next)];
      requireThat(n.op === 'var', 'unknown lambda constructor');
      const index = binders.lastIndexOf(n.binder);
      requireThat(index >= 0, 'variable binder does not dominate use');
      return ['var', binders.length - 1 - index];
    }
    return walk(graph.root, [], new Set());
  }
  function sharingView(record, controls) {
    const c = record.certificate, step = stateIndex(controls.step, c.states.length), s = c.states[step];
    const tree = unfold(s.graph);
    requireThat(same(tree, s.tree), 'stored tree differs from graph unfolding');
    return {step, root: s.graph.root, nodes: s.graph.nodes, tree, next: step < c.steps.length ? c.steps[step] : null};
  }
  function rewriteView(record, controls) {
    const c = record.certificate, peaks = c.peaks;
    const requestedPeak = controls.peak === undefined ? 0 : controls.peak;
    const requestedStep = controls.step === undefined ? 0 : controls.step;
    requireThat(Number.isSafeInteger(requestedPeak) && Number.isSafeInteger(requestedStep), 'rewrite controls must be safe integers');
    if (!peaks.length) return {status: c.status, count: 0, peak: -1, step: 0,
      source: null, left: null, right: null, left_step: null, right_step: null, outcome: null};
    const peak = Math.max(0, Math.min(requestedPeak, peaks.length - 1)), p = peaks[peak];
    const step = Math.max(0, Math.min(requestedStep, Math.max(p.left_steps.length, p.right_steps.length)));
    requireThat(Number.isInteger(peak) && Number.isInteger(step), 'noninteger rewrite control');
    const a = [p.left, ...p.left_steps][Math.min(step, p.left_steps.length)];
    const b = [p.right, ...p.right_steps][Math.min(step, p.right_steps.length)];
    return {status: c.status, count: peaks.length, peak, step, source: p.source,
      left: a.after, right: b.after, left_step: a, right_step: b, outcome: p.outcome};
  }
  function view(record, controls = {}) {
    const f = {mll: mllView, sharing: sharingView, rewrite: rewriteView}[record.kind];
    requireThat(typeof f === 'function', 'unknown world');
    return f(record, controls);
  }
  function shift(t, amount, cutoff = 0) {
    if (t[0] === 'var') return ['var', t[1] >= cutoff ? t[1] + amount : t[1]];
    if (t[0] === 'lam') return ['lam', t[1], shift(t[2], amount, cutoff + 1)];
    if (t[0] === 'app') return ['app', shift(t[1], amount, cutoff), shift(t[2], amount, cutoff)];
    return ['ctor', t[1], t[2].map(x => shift(x, amount, cutoff))];
  }
  function substitute(t, index, value, depth = 0) {
    if (t[0] === 'var') return t[1] === index + depth ? shift(value, depth) : t;
    if (t[0] === 'lam') return ['lam', t[1], substitute(t[2], index, value, depth + 1)];
    if (t[0] === 'app') return ['app', substitute(t[1], index, value, depth), substitute(t[2], index, value, depth)];
    return ['ctor', t[1], t[2].map(x => substitute(x, index, value, depth))];
  }
  function beta(t) {
    requireThat(t[0] === 'app' && t[1][0] === 'lam', 'not a beta redex');
    return shift(substitute(t[1][2], 0, shift(t[2], 1)), -1);
  }
  function parallelBeta(graph, at, tree) {
    function replace(id, t) {
      if (id === at) return beta(t);
      const n = graph.nodes[id];
      if (n.op === 'var') return t;
      if (n.op === 'lam') return ['lam', t[1], replace(n.ports[0], t[2])];
      if (n.op === 'app') return ['app', replace(n.ports[0], t[1]), replace(n.ports[1], t[2])];
      return ['ctor', t[1], n.ports.map((p, i) => replace(p, t[2][i]))];
    }
    return replace(graph.root, tree);
  }
  function ruleStep(input, step) {
    const rule = input.rules.find(r => r.id === step.rule);
    requireThat(rule !== undefined, 'unknown rewrite rule');
    if (input.domain !== 'term') {
      const word = Array.from(step.before), lhs = Array.from(rule.lhs), rhs = Array.from(rule.rhs), pos = step.position;
      requireThat(Number.isInteger(pos) && pos >= 0 && pos + lhs.length <= word.length &&
        same(word.slice(pos, pos + lhs.length), lhs), 'invalid string redex');
      return word.slice(0, pos).concat(rhs, word.slice(pos + lhs.length)).join('');
    }
    const env = new Map();
    function match(pattern, term) {
      if (Object.hasOwn(pattern, 'var')) {
        if (env.has(pattern.var)) return same(env.get(pattern.var), term);
        env.set(pattern.var, term); return true;
      }
      return Object.hasOwn(term, 'fun') && pattern.fun === term.fun && pattern.args.length === term.args.length &&
        pattern.args.every((p, i) => match(p, term.args[i]));
    }
    function instantiate(t) {
      if (Object.hasOwn(t, 'var')) { requireThat(env.has(t.var), 'unbound rule variable'); return env.get(t.var); }
      return {fun: t.fun, args: t.args.map(instantiate)};
    }
    function replace(t, position) {
      if (!position.length) { requireThat(match(rule.lhs, t), 'term rule does not match'); return instantiate(rule.rhs); }
      const [first, ...rest] = position;
      requireThat(t.args && Number.isInteger(first) && first >= 0 && first < t.args.length, 'bad term position');
      return {fun: t.fun, args: t.args.map((a, i) => i === first ? replace(a, rest) : a)};
    }
    return replace(step.before, step.position);
  }
  function verifyTransitions(record) {
    let checked = 0;
    if (record.kind === 'sharing') {
      const c = record.certificate;
      for (let i = 0; i < c.steps.length; i++) {
        const move = c.steps[i].move, before = c.states[i], after = c.states[i + 1];
        const t = unfold(before.graph), target = unfold(after.graph);
        const expected = move.op === 'beta' ? parallelBeta(before.graph, move.at, t) : t;
        requireThat(same(expected, target), 'JavaScript rejects sharing transition'); checked++;
      }
    } else if (record.kind === 'rewrite') {
      for (const p of record.certificate.peaks) for (const step of [p.left, p.right, ...p.left_steps, ...p.right_steps]) {
        requireThat(same(ruleStep(record.input, step), step.after), 'JavaScript rejects rewrite transition'); checked++;
      }
    }
    return checked;
  }
  function requests(document) {
    const out = [];
    for (const r of document.records) {
      if (r.kind === 'mll') for (let i = 0; i < r.certificate.states.length; i++) {
        const s = r.certificate.states[i], pars = Object.keys(s.nodes).filter(k => s.nodes[k].op === 'par').sort();
        requireThat(pars.length <= 16, 'agreement test switching budget');
        for (let mask = 0; mask < 2 ** pars.length; mask++) out.push({record: r.name,
          controls: {step: i, switching: Object.fromEntries(pars.map((p, j) => [p, mask & (1 << j) ? 'R' : 'L']))}});
      } else if (r.kind === 'sharing') {
        for (let i = 0; i < r.certificate.states.length; i++) out.push({record: r.name, controls: {step: i}});
      } else {
        const peaks = r.certificate.peaks;
        if (!peaks.length) out.push({record: r.name, controls: {}});
        for (let i = 0; i < peaks.length; i++) for (let j = 0; j <= Math.max(peaks[i].left_steps.length, peaks[i].right_steps.length); j++) {
          out.push({record: r.name, controls: {peak: i, step: j}});
        }
      }
    }
    return out;
  }
  const api = {view, unfold, same, beta, parallelBeta, ruleStep, verifyTransitions, requests, copy, diagnostic};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else global.Q65 = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
