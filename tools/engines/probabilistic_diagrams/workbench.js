/* Q78. No dependencies, network requests, or floating-point certificate math. */
(function (global, factory) {
  'use strict';
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (global) global.Q78 = api;
})(typeof globalThis === 'object' ? globalThis : this, function () {
  'use strict';

  function fail(message) { throw new Error(message); }
  function gcd(a, b) { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) { const t = a % b; a = b; b = t; } return a; }
  class Rational {
    constructor(n, d) {
      if (n instanceof Rational && d === undefined) { this.n = n.n; this.d = n.d; return; }
      if (typeof n === 'string' && d === undefined) {
        if (!/^-?(0|[1-9][0-9]*)(\/[1-9][0-9]*)?$/.test(n)) fail('Expected an exact rational string');
        const parts = n.split('/'); n = BigInt(parts[0]); d = parts.length === 2 ? BigInt(parts[1]) : 1n;
      }
      if (typeof n !== 'bigint') fail('Exact arithmetic requires integer strings or BigInt');
      if (d === undefined) d = 1n;
      if (typeof d !== 'bigint' || d === 0n) fail('Invalid rational denominator');
      if (d < 0n) { n = -n; d = -d; }
      const g = gcd(n, d); this.n = n / g; this.d = d / g;
    }
    add(b) { b = R(b); return new Rational(this.n * b.d + b.n * this.d, this.d * b.d); }
    sub(b) { b = R(b); return new Rational(this.n * b.d - b.n * this.d, this.d * b.d); }
    mul(b) { b = R(b); return new Rational(this.n * b.n, this.d * b.d); }
    div(b) { b = R(b); if (b.n === 0n) fail('Division by zero'); return new Rational(this.n * b.d, this.d * b.n); }
    cmp(b) { b = R(b); const v = this.n * b.d - b.n * this.d; return v < 0n ? -1 : v > 0n ? 1 : 0; }
    eq(b) { return this.cmp(b) === 0; }
    toString() { return this.d === 1n ? String(this.n) : String(this.n) + '/' + String(this.d); }
  }
  const R = q => q instanceof Rational ? q : new Rational(q);
  const ZERO = R('0'), ONE = R('1');
  const sum = a => a.reduce((v, x) => v.add(x), ZERO);
  const min = (a, b) => a.cmp(b) <= 0 ? a : b;
  const max = (a, b) => a.cmp(b) >= 0 ? a : b;
  const strings = a => a.map(x => Array.isArray(x) ? strings(x) : x.toString());
  const matrix = a => a.map(row => row.map(R));
  const zeros = (m, n) => Array.from({ length: m }, () => Array.from({ length: n }, () => ZERO));
  const clone = x => JSON.parse(JSON.stringify(x));
  function compareIds(a, b) {
    const x = Array.from(a, c => c.codePointAt(0)), y = Array.from(b, c => c.codePointAt(0));
    for (let i = 0; i < Math.min(x.length, y.length); i++) if (x[i] !== y[i]) return x[i] - y[i];
    return x.length - y.length;
  }
  function count(value, name, maximum = 10000) { if (!Number.isSafeInteger(value) || value < 0 || value > maximum) fail(name + ' must be a nonnegative safe integer at most ' + maximum); return value; }
  function canonical(value) { const rational = R(value); if (typeof value !== 'string' || rational.toString() !== value) fail('Expected a canonical reduced rational string'); return rational; }
  function queryKeys(q, required, optional = []) {
    const allowed = new Set(['kind', 'system', ...required, ...optional]);
    for (const key of required) if (!Object.prototype.hasOwnProperty.call(q, key)) fail('Missing query field: ' + key);
    for (const key of Object.keys(q)) if (!allowed.has(key)) fail('Unexpected query field: ' + key);
  }
  function rows(a) { return a.map(sum); }
  function cols(a) { return a[0].map((_, j) => sum(a.map(row => row[j]))); }
  function minors(a) {
    const out = [];
    for (let i = 0; i < a.length; i++) for (let k = i + 1; k < a.length; k++)
      for (let j = 0; j < a[0].length; j++) for (let l = j + 1; l < a[0].length; l++)
        out.push(a[i][j].mul(a[k][l]).sub(a[i][l].mul(a[k][j])));
    return out;
  }
  function systemOf(document, query) {
    if (!document || !document.source || !Array.isArray(document.source.systems)) fail('A Q78 certificate with a source is required');
    if (!query || typeof query !== 'object' || Array.isArray(query)) fail('A state query is required');
    if (typeof query.kind !== 'string' || typeof query.system !== 'string') fail('Query kind and system must be strings');
    const s = document.source.systems.find(x => x.id === query.system);
    if (!s) fail('Unknown system: ' + query.system);
    if (s.kind !== query.kind) fail('Query kind does not match the selected system');
    return s;
  }
  function resultOf(document, system) { return (document.results || []).find(r => r.id === system.id && r.kind === system.kind) || null; }

  function tableState(s, q) {
    queryKeys(q, ['orientation'], ['z']);
    const z = q.z === undefined ? null : q.z, orientation = q.orientation === undefined ? 'xy' : q.orientation;
    if (orientation !== 'xy' && orientation !== 'yx') fail('Orientation must be xy or yx');
    if (z !== null && (!Number.isInteger(z) || z < 0 || z >= s.joint[0][0].length)) fail('Invalid conditioning index');
    let a = s.joint.map(row => row.map(v => z === null ? sum(v.map(R)) : R(v[z])));
    const mass = sum(rows(a));
    if (mass.cmp(ZERO) > 0) a = a.map(row => row.map(x => x.div(mass)));
    if (orientation === 'yx') a = a[0].map((_, j) => a.map(row => row[j]));
    const rs = rows(a), cs = cols(a), undefinedEvent = mass.eq(ZERO), ms = undefinedEvent ? [] : minors(a), rectangles = [];
    let x = ZERO;
    if (!undefinedEvent) for (let i = 0; i < a.length; i++) {
      const width = rs[i]; let y = ZERO;
      if (width.cmp(ZERO) > 0) for (let j = 0; j < a[0].length; j++) {
        const height = a[i][j].div(width);
        rectangles.push({ row: i, col: j, x: x.toString(), y: y.toString(), width: width.toString(), height: height.toString(), area: a[i][j].toString() });
        y = y.add(height);
      }
      x = x.add(width);
    }
    return { matrix: strings(a), mass: mass.toString(), row_sums: strings(rs), col_sums: strings(cs), independent: undefinedEvent ? null : ms.every(x => x.eq(ZERO)), minors: strings(ms), rectangles, null: undefinedEvent };
  }
  function crossings(a) {
    const out = [];
    for (let i = 0; i < a.length; i++) for (let k = i + 1; k < a.length; k++)
      for (let j = 0; j < a[0].length; j++) for (let l = j + 1; l < a[0].length; l++)
        if (a[i][l].cmp(ZERO) > 0 && a[k][j].cmp(ZERO) > 0) out.push({ i, k, j, l });
    return out;
  }
  function monotone(s) {
    const mu = s.mu.map(R), nu = s.nu.map(R), a = zeros(mu.length, nu.length);
    let startX = ZERO;
    for (let i = 0; i < mu.length; i++) { let startY = ZERO;
      for (let j = 0; j < nu.length; j++) {
        a[i][j] = max(ZERO, min(startX.add(mu[i]), startY.add(nu[j])).sub(max(startX, startY)));
        startY = startY.add(nu[j]);
      }
      startX = startX.add(mu[i]);
    }
    return a;
  }
  function costOf(a, c) { return sum(a.flatMap((row, i) => row.map((v, j) => v.mul(c[i][j])))); }
  function firstUncrossing(a, c) {
    for (const cross of crossings(a)) {
      const { i, k, j, l } = cross, delta = c[i][l].add(c[k][j]).sub(c[i][j]).sub(c[k][l]);
      if (delta.cmp(ZERO) > 0) return { ...cross, epsilon: min(a[i][l], a[k][j]), delta };
    }
    return null;
  }
  function transportState(document, s, q) {
    queryKeys(q, ['plan', 'steps']);
    const r = resultOf(document, s); if (!r) fail('Transport certificate is missing');
    const name = q.plan === undefined ? 'optimal' : q.plan, steps = count(q.steps === undefined ? 0 : q.steps, 'steps');
    if (!['optimal', 'candidate', 'monotone'].includes(name)) fail('Unknown transport plan');
    if (name === 'candidate' && !s.candidate) fail('No candidate plan was supplied');
    let a = name === 'monotone' ? monotone(s) : matrix(name === 'optimal' ? r.plan : s.candidate);
    const c = matrix(s.cost), improvements = [];
    for (let n = 0; n < steps; n++) {
      const u = firstUncrossing(a, c); if (!u) break;
      const { i, k, j, l, epsilon: e, delta } = u;
      a[i][l] = a[i][l].sub(e); a[k][j] = a[k][j].sub(e); a[i][j] = a[i][j].add(e); a[k][l] = a[k][l].add(e);
      improvements.push(e.mul(delta).toString());
    }
    const cost = costOf(a, c);
    return { plan: strings(a), cost: cost.toString(), row_sums: strings(rows(a)), col_sums: strings(cols(a)), crossings: crossings(a), dual_gap: cost.sub(R(r.dual)).toString(), improvements };
  }
  function markovState(s, q) {
    queryKeys(q, ['steps'], ['distribution']);
    let steps = count(q.steps, 'steps', Number.MAX_SAFE_INTEGER);
    if (q.distribution !== undefined && (!Array.isArray(q.distribution) || q.distribution.length !== s.stationary.length)) fail('Distribution has the wrong dimension');
    let a = (q.distribution === undefined ? s.stationary : q.distribution).map(canonical);
    if (a.some(v => v.cmp(ZERO) < 0) || !sum(a).eq(ONE)) fail('Distribution must be a probability vector');
    if (a.every((x, i) => x.eq(R(s.stationary[i])))) return { distribution: strings(a), mass: '1', stationary: true };
    let p = matrix(s.transition);
    const multiply = (v, m) => v.map((_, j) => sum(v.map((x, i) => x.mul(m[i][j]))));
    while (steps) {
      if (steps % 2 === 1) a = multiply(a, p);
      steps = Math.floor(steps / 2);
      if (steps) p = p.map(row => multiply(row, p));
    }
    return { distribution: strings(a), mass: sum(a).toString(), stationary: a.every((x, i) => x.eq(R(s.stationary[i]))) };
  }
  function treeOf(s) {
    const nodes = new Map();
    for (const n of s.nodes) { if (nodes.has(n.id)) fail('Duplicate tree node'); nodes.set(n.id, { ...n, children: [], prob: R(n.prob), value: R(n.value) }); }
    const roots = Array.from(nodes.values()).filter(n => n.parent === null);
    if (roots.length !== 1) fail('Tree requires one root');
    for (const n of nodes.values()) if (n.parent !== null) { if (!nodes.has(n.parent)) fail('Missing tree parent'); nodes.get(n.parent).children.push(n.id); }
    for (const n of nodes.values()) n.children.sort(compareIds);
    const visited = new Set();
    function visit(id, mass, depth) { if (visited.has(id)) fail('Tree cycle'); visited.add(id); const n = nodes.get(id); n.mass = mass; n.depth = depth; for (const child of n.children) visit(child, mass.mul(nodes.get(child).prob), depth + 1); }
    visit(roots[0].id, ONE, 0); if (visited.size !== nodes.size) fail('Disconnected tree');
    return { nodes, root: roots[0] };
  }
  function martingaleState(s, q) {
    queryKeys(q, ['stops']);
    const tree = treeOf(s), values = q.stops === undefined ? [] : q.stops;
    if (!Array.isArray(values)) fail('stops must be an array');
    const stops = new Set();
    for (const id of values) { const n = tree.nodes.get(id); if (!n || n.children.length === 0 || stops.has(id)) fail('Stops must be distinct internal node ids'); stops.add(id); }
    const cut = [];
    function visit(id) { const n = tree.nodes.get(id); if (stops.has(id) || !n.children.length) cut.push({ id, mass: n.mass.toString(), value: n.value.toString(), moment: n.mass.mul(n.value).toString() }); else n.children.forEach(visit); }
    visit(tree.root.id); cut.sort((a, b) => compareIds(a.id, b.id));
    const mass = sum(cut.map(n => R(n.mass))), mean = sum(cut.map(n => R(n.moment)));
    return { cut, mass: mass.toString(), mean: mean.toString(), initial: tree.root.value.toString(), balanced: mass.eq(ONE) && mean.eq(tree.root.value) };
  }
  function state(document, query) {
    const s = systemOf(document, query);
    if (s.kind === 'table') return tableState(s, query);
    if (s.kind === 'transport') return transportState(document, s, query);
    if (s.kind === 'markov') return markovState(s, query);
    if (s.kind === 'martingale') return martingaleState(s, query);
    fail('Unsupported system kind');
  }

  // Floating point enters only at this display boundary. All exact fractions
  // remain attached to SVG elements and in the live state JSON.
  function pixel(q) {
    const r = R(q), negative = r.n < 0n, n = negative ? -r.n : r.n;
    if (n === 0n) return 0;
    const ns = n.toString(), ds = r.d.toString();
    return (negative ? -1 : 1) * (Number(ns.slice(0, 16)) / Number(ds.slice(0, 16))) * Math.pow(10, Math.max(0, ns.length - 16) - Math.max(0, ds.length - 16));
  }
  const palette = ['#176b74', '#e5a443', '#6174ad', '#a5648e', '#5d8a59', '#be6851', '#58677c', '#69aeb2'];
  function mount(document, rootElement) {
    const dom = rootElement.ownerDocument;
    if (!dom || !document.source || !document.source.systems.length) fail('Cannot mount an empty workbench');
    let active = document.source.systems[0], current = defaults(active), exact, selectedEdge = null;
    function el(tag, attrs = {}, children = []) {
      const node = dom.createElement(tag);
      for (const [key, value] of Object.entries(attrs)) {
        if (key === 'text') node.textContent = value;
        else if (key.startsWith('on')) node.addEventListener(key.slice(2), value);
        else node.setAttribute(key, value);
      }
      for (const child of Array.isArray(children) ? children : [children]) if (child !== null && child !== undefined) node.appendChild(typeof child === 'string' ? dom.createTextNode(child) : child);
      return node;
    }
    function svg(tag, attrs = {}, children = []) {
      const node = dom.createElementNS('http://www.w3.org/2000/svg', tag);
      for (const [key, value] of Object.entries(attrs)) { if (key === 'text') node.textContent = value; else if (key.startsWith('on')) node.addEventListener(key.slice(2), value); else node.setAttribute(key, value); }
      for (const child of children) node.appendChild(child); return node;
    }
    function defaults(s) {
      const base = { kind: s.kind, system: s.id };
      if (s.kind === 'table') return { ...base, z: null, orientation: 'xy' };
      if (s.kind === 'transport') return { ...base, plan: 'optimal', steps: 0 };
      if (s.kind === 'markov') return { ...base, steps: 0 };
      return { ...base, stops: [] };
    }
    function update(patch) { current = { ...current, ...patch }; render(); }
    function select(label, control, options, value, action) {
      const input = el('select', { 'data-control': control, 'aria-label': label, onchange: event => action(event.target.value) });
      for (const [v, title] of options) { const option = el('option', { value: v, text: title }); if (String(v) === String(value)) option.setAttribute('selected', 'selected'); input.appendChild(option); }
      input.value = String(value);
      return el('label', { class: 'control' }, [el('span', { text: label }), input]);
    }
    function button(label, action, attrs = {}) { return el('button', { type: 'button', onclick: action, ...attrs, text: label }); }
    function badge(text, tone = '') { return el('span', { class: 'badge ' + tone, text }); }
    function metric(label, value, note) { return el('div', { class: 'metric' }, [el('span', { class: 'metric-label', text: label }), el('strong', { text: value }), note ? el('small', { text: note }) : null]); }
    function panel(title, content, subtitle) { return el('section', { class: 'panel' }, [el('div', { class: 'panel-heading' }, [el('h2', { text: title }), subtitle ? el('p', { text: subtitle }) : null]), ...content]); }
    function notice(text, type = '') { return el('p', { class: 'notice ' + type, text }); }
    function exactTable(headers, values, attrs = {}) {
      return el('div', { class: 'table-scroll' }, [el('table', attrs, [el('thead', {}, [el('tr', {}, headers.map(h => el('th', { scope: 'col', text: h })))]), el('tbody', {}, values.map(row => el('tr', {}, row.map(x => el('td', { text: String(x) })))))])]);
    }
    function matrixTable(a, rowSums, colSums, rowName, colName, onCell) {
      const headers = [rowName + ' / ' + colName, ...a[0].map((_, j) => colName + j), 'Row mass'];
      const body = a.map((row, i) => el('tr', {}, [el('th', { scope: 'row', text: rowName + i }), ...row.map((v, j) => el('td', {}, onCell ? [button(v, () => onCell(i, j), { class: 'cell-button', 'aria-label': 'Inspect edge ' + i + ', ' + j })] : [v])), el('td', { class: 'sum', text: rowSums[i] })]));
      body.push(el('tr', { class: 'total-row' }, [el('th', { scope: 'row', text: 'Column mass' }), ...colSums.map(v => el('td', { text: v })), el('td', { text: sum(rowSums.map(R)).toString() })]));
      return el('div', { class: 'table-scroll' }, [el('table', {}, [el('thead', {}, [el('tr', {}, headers.map(h => el('th', { scope: 'col', text: h })))]), el('tbody', {}, body)])]);
    }
    function drawing(title, description, width = 680, height = 390) {
      return svg('svg', { viewBox: `0 0 ${width} ${height}`, role: 'img', 'aria-label': title, class: 'diagram' }, [svg('title', { text: title }), svg('desc', { text: description })]);
    }
    function tableView() {
      const result = resultOf(document, active), orient = current.orientation || 'xy', rowName = orient === 'xy' ? 'X' : 'Y', colName = orient === 'xy' ? 'Y' : 'X';
      const controls = el('div', { class: 'controls' }, [
        select('Conditioning event', 'slice', [['all', 'Marginalize Z'], ...active.joint[0][0].map((_, i) => [String(i), 'Condition on Z = ' + i])], current.z === null || current.z === undefined ? 'all' : String(current.z), value => update({ z: value === 'all' ? null : Number(value) })),
        select('Area factorization', 'orientation', [['xy', 'X widths · Y conditional heights'], ['yx', 'Y widths · X conditional heights']], orient, value => update({ orientation: value }))
      ]);
      const plot = drawing('Exact probability mosaic', 'Rectangle area is joint probability. Aligned conditional boundaries characterize independence when the conditioning event has positive mass.', 680, 410);
      const left = 60, top = 35, width = 550, height = 310;
      plot.appendChild(svg('rect', { x: left, y: top, width, height, fill: '#f3f5f6', stroke: '#bcc9ce' }));
      if (exact.null) plot.appendChild(svg('text', { x: 335, y: 185, 'text-anchor': 'middle', class: 'svg-message', text: 'Null event: no conditional distribution' }));
      for (const r of exact.rectangles) {
        const x = left + width * pixel(r.x), y = top + height * pixel(r.y), w = width * pixel(r.width), h = height * pixel(r.height);
        const group = svg('g', { 'data-cell': r.row + ',' + r.col, 'data-area': r.area, 'data-x': r.x, 'data-y': r.y, 'data-width': r.width, 'data-height': r.height, tabindex: '0', 'aria-label': `${rowName}${r.row}, ${colName}${r.col}: area ${r.area}; width ${r.width}; conditional height ${r.height}` }, [svg('title', { text: `P(${rowName}=${r.row}, ${colName}=${r.col} | selected event) = ${r.area}\nwidth = ${r.width}; height = ${r.height}` }), svg('rect', { x, y, width: w, height: h, fill: palette[r.col % palette.length], stroke: 'white', 'stroke-width': '2' })]);
        if (w > 75 && h > 40) { group.appendChild(svg('text', { x: x + w / 2, y: y + h / 2 - 4, 'text-anchor': 'middle', class: 'mosaic-label', text: `${rowName}${r.row} · ${colName}${r.col}` })); group.appendChild(svg('text', { x: x + w / 2, y: y + h / 2 + 18, 'text-anchor': 'middle', class: 'mosaic-fraction', text: r.area })); }
        plot.appendChild(group);
      }
      let cursor = ZERO;
      exact.row_sums.forEach((q, i) => { const x = left + width * pixel(cursor.add(R(q).div(R('2')))); if (!R(q).eq(ZERO)) plot.appendChild(svg('text', { x, y: 370, 'text-anchor': 'middle', class: 'svg-label', text: rowName + i + ' · ' + q })); cursor = cursor.add(R(q)); });
      plot.appendChild(svg('text', { x: 20, y: 190, transform: 'rotate(-90 20 190)', 'text-anchor': 'middle', class: 'svg-label', text: `P(${colName} | ${rowName}, selected event)` }));
      const status = exact.null ? badge('Conditional law undefined', 'warning') : badge(exact.independent ? 'Independent: all minors = 0' : 'Dependent: a minor is nonzero', exact.independent ? 'success' : 'warning');
      const body = [controls, el('div', { class: 'metrics' }, [metric('Selected event mass', exact.mass), metric('Rows × columns', exact.matrix.length + ' × ' + exact.matrix[0].length), metric('Independence', exact.null ? 'Undefined' : exact.independent ? 'Yes' : 'No')]), el('div', { class: 'two-column' }, [panel('Area is probability', [plot, status, notice('Widths and heights are exact rational values. SVG pixel coordinates approximate those values; the fraction attributes and JSON retain exact geometry.')]), panel('Exact selected distribution', [matrixTable(exact.matrix, exact.row_sums, exact.col_sums, rowName, colName), el('h3', { text: 'All 2 × 2 minors' }), el('p', { class: 'fraction-list', text: exact.null ? 'Undefined on a null event.' : exact.minors.length ? exact.minors.join(', ') : 'No 2 × 2 minors in this dimension; independence is automatic.' }), notice('The orientation switch refactors the same normalized joint law. Conditioning selects a Z slice and divides by its event mass.')])])];
      if (active.dag || result && result.dag) {
        const dag = active.dag || [], dagResult = result && result.dag;
        body.push(panel('DAG and statistical assertions', [el('p', { class: 'graph-line', text: dag.length ? dag.map(e => e[0] + ' → ' + e[1]).join('   ·   ') : 'Three isolated variables' }), ...(dagResult ? [badge(dagResult.factorizes ? 'Joint law factorizes over this DAG' : 'Joint law does not factorize', dagResult.factorizes ? 'success' : 'warning'), exactTable(['Pair', 'Given', 'd-separated', 'Independent in this law'], dagResult.d_separation.map(d => [d.a + ', ' + d.b, d.given.length ? d.given.join(', ') : '∅', d.separated ? 'Yes' : 'No', d.independent ? 'Yes' : 'No']))] : []), notice('A DAG does not prove causality. A d-connection permits dependence; it does not certify it. D-separation warrants independence only for distributions that factorize over the graph.') ]));
      }
      if (result && result.simpson && result.simpson.defined) body.push(panel('Odds-ratio reversal', [el('div', { class: 'metrics' }, [metric('Marginal odds ratio', result.simpson.marginal_odds_ratio), metric('Conditional odds ratios', result.simpson.conditional_odds_ratios.join(' · ')), metric('Strict reversal', result.simpson.reversal ? 'Yes' : 'No')]), notice('Odds ratios use the fixed X,Y indexing. A reversal compares every positive-mass Z stratum with the marginal table.')]));
      return body;
    }
    function transportView() {
      const result = resultOf(document, active), a = matrix(exact.plan), c = matrix(active.cost), beneficial = firstUncrossing(a, c);
      const controls = el('div', { class: 'controls' }, [select('Starting coupling', 'plan', [['optimal', 'Certified optimum'], ['monotone', 'Quantile / noncrossing coupling'], ...(active.candidate ? [['candidate', 'Supplied candidate']] : [])], current.plan || 'optimal', value => { selectedEdge = null; update({ plan: value, steps: 0 }); }), button('Apply one beneficial uncrossing', () => update({ steps: (current.steps || 0) + 1 }), { 'data-action': 'uncross', class: 'primary', ...(beneficial ? {} : { disabled: 'disabled' }) }), button('Reset steps', () => update({ steps: 0 }), { class: 'secondary' })]);
      const height = Math.max(350, Math.max(active.x.length, active.y.length) * 70 + 70), plot = drawing('Ordered bipartite transport', 'Source and target indices increase downward. An inversion with positive masses is a crossing pair.', 680, height), yAt = (i, length) => length === 1 ? height / 2 : 60 + i * (height - 120) / (length - 1);
      const crossingEdges = new Set(); exact.crossings.forEach(t => { crossingEdges.add(t.i + ',' + t.l); crossingEdges.add(t.k + ',' + t.j); });
      for (let i = 0; i < a.length; i++) for (let j = 0; j < a[0].length; j++) if (a[i][j].cmp(ZERO) > 0) {
        const key = i + ',' + j, selected = selectedEdge && selectedEdge[0] === i && selectedEdge[1] === j;
        const edge = svg('g', { 'data-transport-edge': key, 'data-mass': exact.plan[i][j], tabindex: '0', role: 'button', 'aria-label': `Inspect transport ${i} to ${j}, mass ${exact.plan[i][j]}`, onclick: () => { selectedEdge = [i, j]; render(); }, onkeydown: event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); selectedEdge = [i, j]; render(); } } }, [svg('title', { text: `γ[${i},${j}] = ${exact.plan[i][j]}; cost = ${active.cost[i][j]}` }), svg('line', { x1: 150, y1: yAt(i, a.length), x2: 530, y2: yAt(j, a[0].length), stroke: selected ? '#0e3345' : crossingEdges.has(key) ? '#b26831' : '#176b74', 'stroke-width': 28 * pixel(a[i][j]), 'stroke-opacity': selected ? '1' : '0.7' }), svg('line', { x1: 150, y1: yAt(i, a.length), x2: 530, y2: yAt(j, a[0].length), stroke: 'transparent', 'stroke-width': Math.max(18, 28 * pixel(a[i][j])) })]);
        plot.appendChild(edge);
      }
      active.x.forEach((x, i) => { plot.appendChild(svg('circle', { cx: 150, cy: yAt(i, a.length), r: 8, fill: '#153e4c' })); plot.appendChild(svg('text', { x: 132, y: yAt(i, a.length) - 4, 'text-anchor': 'end', class: 'svg-label', text: `x${i} = ${x}` })); plot.appendChild(svg('text', { x: 132, y: yAt(i, a.length) + 15, 'text-anchor': 'end', class: 'svg-small', text: `μ = ${active.mu[i]}` })); });
      active.y.forEach((y, j) => { plot.appendChild(svg('circle', { cx: 530, cy: yAt(j, a[0].length), r: 8, fill: '#153e4c' })); plot.appendChild(svg('text', { x: 548, y: yAt(j, a[0].length) - 4, class: 'svg-label', text: `y${j} = ${y}` })); plot.appendChild(svg('text', { x: 548, y: yAt(j, a[0].length) + 15, class: 'svg-small', text: `ν = ${active.nu[j]}` })); });
      plot.appendChild(svg('text', { x: 150, y: 22, 'text-anchor': 'middle', class: 'svg-label', text: 'Source order' })); plot.appendChild(svg('text', { x: 530, y: 22, 'text-anchor': 'middle', class: 'svg-label', text: 'Target order' }));
      if (!selectedEdge) selectedEdge = [0, 0];
      const [i, j] = selectedEdge, phi = R(result.phi[i]), psi = R(result.psi[j]), slack = c[i][j].sub(phi).sub(psi), inspect = el('div', { 'data-inspection': 'true', class: 'inspection' }, [el('h3', { text: `Selected edge: x${i} → y${j}` }), exactTable(['Quantity', 'Exact value'], [['Mass γ', exact.plan[i][j]], ['Cost c', active.cost[i][j]], ['Source potential φ', phi.toString()], ['Target potential ψ', psi.toString()], ['φ + ψ', phi.add(psi).toString()], ['slack = c − φ − ψ', slack.toString()], ['γ × slack', a[i][j].mul(slack).toString()]])]);
      const witness = beneficial ? `Next crossing: (${beneficial.i},${beneficial.l}) and (${beneficial.k},${beneficial.j}); ε = ${beneficial.epsilon}; Δ = ${beneficial.delta}; exact cost decrease = ${beneficial.epsilon.mul(beneficial.delta)}.` : 'No crossing with a positive Monge improvement remains. For a general cost this alone does not certify optimality; the dual gap does.';
      const theorem = result.strict_monge ? 'Strict Monge cost: optimality is equivalent to no crossing pair for feasible couplings in these fixed orders.' : result.weak_monge ? 'Weak Monge cost: a noncrossing optimum exists, but crossing optima may also exist. Weak Monge alone does not imply the converse.' : 'This cost is not Monge. An optimum may require crossings; compare the exact dual gaps of the optimum and the quantile coupling.';
      return [controls, el('div', { class: 'metrics' }, [metric('Current transport cost', exact.cost), metric('Certified dual bound', result.dual), metric('Dual gap', exact.dual_gap, exact.dual_gap === '0' ? 'Optimality certified' : 'Positive gap: suboptimal'), metric('Crossing pairs', String(exact.crossings.length))]), notice(theorem, 'theorem'), el('div', { class: 'two-column' }, [panel('Mass travels between ordered supports', [plot, notice('Line widths scale with mass. Pixel geometry is approximate; ordered index inversions determine crossing counts exactly.'), notice(witness), el('p', { class: 'fraction-list', text: 'Applied improvements: ' + (exact.improvements.length ? exact.improvements.join(', ') : 'none') })]), panel('Coupling and exact dual inspection', [matrixTable(exact.plan, exact.row_sums, exact.col_sums, 'x', 'y', (i, j) => { selectedEdge = [i, j]; render(); }), inspect])]), panel('Optimality certificate', [el('div', { class: 'metrics' }, [metric('Strict Monge', result.strict_monge ? 'Yes' : 'No'), metric('Weak Monge', result.weak_monge ? 'Yes' : 'No'), metric('Uniqueness certified', result.unique === true ? 'Yes' : 'Unproved', result.uniqueness_basis || 'No uniqueness conclusion')]), notice('The exact nonnegative slack inequalities give a lower bound on every feasible plan. Equality on every positive-mass edge gives primal = dual and certifies optimality. All states preserve both supplied marginals.')])];
    }
    function markovView() {
      const result = resultOf(document, active), p = matrix(active.transition), pi = active.stationary.map(R), flux = p.map((row, i) => row.map(x => x.mul(pi[i]))), currents = flux.map((row, i) => row.map((x, j) => x.sub(flux[j][i]))), reversible = currents.every(row => row.every(x => x.eq(ZERO)));
      let starting = 'stationary'; if (current.distribution) { const index = current.distribution.findIndex(x => x === '1'); starting = index >= 0 && current.distribution.every((x, j) => j === index || x === '0') ? String(index) : 'custom'; }
      const controls = el('div', { class: 'controls' }, [select('Initial distribution', 'distribution', [['stationary', 'Supplied stationary vector'], ...active.stationary.map((_, i) => [String(i), 'Concentrate at state ' + i]), ...(starting === 'custom' ? [['custom', 'Custom exact distribution']] : [])], starting, value => { if (value === 'stationary') { const next = { ...current, steps: 0 }; delete next.distribution; current = next; render(); } else if (value !== 'custom') update({ steps: 0, distribution: active.stationary.map((_, i) => i === Number(value) ? '1' : '0') }); }), button('Advance one transition', () => update({ steps: (current.steps || 0) + 1 }), { 'data-action': 'advance', class: 'primary' }), button('Reset time', () => update({ steps: 0 }), { class: 'secondary' })]);
      const plot = drawing('Current probability distribution', 'Bar height is the current state probability after the selected number of transitions.', 680, 330), step = 560 / exact.distribution.length;
      plot.appendChild(svg('line', { x1: 60, y1: 270, x2: 620, y2: 270, stroke: '#90a5ae' }));
      exact.distribution.forEach((q, i) => { const h = 210 * pixel(q), x = 60 + step * i + step * 0.16; plot.appendChild(svg('rect', { x, y: 270 - h, width: step * 0.68, height: h, fill: palette[i % palette.length], 'data-distribution-state': i, 'data-mass': q })); plot.appendChild(svg('text', { x: x + step * 0.34, y: 253 - h, 'text-anchor': 'middle', class: 'svg-label', text: q })); plot.appendChild(svg('text', { x: x + step * 0.34, y: 296, 'text-anchor': 'middle', class: 'svg-label', text: 'State ' + i })); });
      const edges = []; for (let i = 0; i < pi.length; i++) for (let j = i + 1; j < pi.length; j++) edges.push([`${i} ↔ ${j}`, flux[i][j].toString(), flux[j][i].toString(), currents[i][j].toString()]);
      return [controls, el('div', { class: 'metrics' }, [metric('Transition count', String(current.steps || 0)), metric('Total probability', exact.mass), metric('Equals supplied stationary vector', exact.stationary ? 'Yes' : 'No'), metric('Detailed balance', reversible ? 'Yes' : 'No')]), el('div', { class: 'two-column' }, [panel('Exact finite dynamics', [plot, exactTable(['State', 'Current probability', 'Supplied stationary probability'], exact.distribution.map((v, i) => [i, v, active.stationary[i]])), notice('Every row of the transition matrix sums to 1. The displayed distribution is the exact row-vector product qPⁿ; chart pixels approximate it.')]), panel('Stationary flux and currents', [matrixTable(strings(flux), strings(rows(flux)), strings(cols(flux)), 'i', 'j'), exactTable(['Pair', 'Flux i → j', 'Flux j → i', 'Net current'], edges), badge(reversible ? 'Every stationary current vanishes' : 'Stationarity with circulating current', reversible ? 'success' : 'warning'), notice('Flux Fᵢⱼ = πᵢPᵢⱼ. Stationarity balances total incoming and outgoing mass at each state. Detailed balance requires every pairwise current to vanish.')])]), panel('Transition matrix', [matrixTable(active.transition, strings(rows(p)), strings(cols(p)), 'i', 'j'), result && result.witness ? notice(`Nonreversibility witness: current ${result.witness.i} → ${result.witness.j} = ${result.witness.current}.`) : notice('The supplied stationary vector is checked separately from reversibility.')])];
    }
    function martingaleView() {
      const tree = treeOf(active), result = resultOf(document, active), stopSet = new Set(current.stops || []), cutIds = new Set(exact.cut.map(n => n.id)), nodes = Array.from(tree.nodes.values()), maxDepth = Math.max(...nodes.map(n => n.depth));
      function dormant(n) { let parent = n.parent; while (parent !== null) { if (stopSet.has(parent)) return true; parent = tree.nodes.get(parent).parent; } return false; }
      function toggle(id) { const next = new Set(current.stops || []); if (next.has(id)) next.delete(id); else next.add(id); update({ stops: Array.from(next).sort(compareIds) }); }
      const controls = el('div', { class: 'controls' }, [button('Stop at root', () => update({ stops: tree.root.children.length ? [tree.root.id] : [] }), { class: 'secondary', 'data-action': 'stop-root' }), button('Continue to all leaves', () => update({ stops: [] }), { class: 'secondary' }), select('Replace choices with a time cut', 'cut-depth', [['custom', 'Current stop choices'], ...Array.from({ length: maxDepth + 1 }, (_, n) => [String(n), 'Stop by depth ' + n])], 'custom', value => { if (value !== 'custom') update({ stops: nodes.filter(n => n.children.length && n.depth >= Number(value)).map(n => n.id).sort(compareIds) }); })]);
      let lo = nodes[0].value, hi = nodes[0].value; for (const n of nodes) { lo = min(lo, n.value); hi = max(hi, n.value); }
      const span = hi.sub(lo), xAt = value => span.eq(ZERO) ? 340 : 55 + 570 * pixel(value.sub(lo).div(span));
      const byDepth = Array.from({ length: maxDepth + 1 }, () => []); nodes.forEach(n => byDepth[n.depth].push(n));
      const sameCoordinates = new Map();
      for (const level of byDepth) { const groups = new Map(); for (const n of level) { const key = n.value.toString(); if (!groups.has(key)) groups.set(key, []); groups.get(key).push(n); } for (const group of groups.values()) { group.sort((a, b) => compareIds(a.id, b.id)); group.forEach((n, i) => sameCoordinates.set(n.id, (i - (group.length - 1) / 2) * 18)); } }
      const levelHeights = byDepth.map(level => Math.max(96, 76 + Math.max(0, ...level.map(n => Math.abs(sameCoordinates.get(n.id)))) * 2));
      const bases = []; let totalHeight = 42; levelHeights.forEach(h => { bases.push(totalHeight + h / 2); totalHeight += h; }); totalHeight += 40;
      const yAt = n => bases[n.depth] + sameCoordinates.get(n.id), plot = drawing('Martingale value and stopping cut', 'Horizontal position is the martingale value. Nodes with equal value at a level are separated vertically for selection; vertical offsets have no probabilistic meaning. Line width scales with unconditional probability mass.', 680, totalHeight);
      for (let d = 0; d <= maxDepth; d++) { plot.appendChild(svg('line', { x1: 35, y1: bases[d], x2: 645, y2: bases[d], stroke: '#e7edef', 'stroke-dasharray': '3 6' })); plot.appendChild(svg('text', { x: 10, y: bases[d] + 4, class: 'svg-small', text: String(d) })); }
      for (const n of nodes) if (n.parent !== null) { const parent = tree.nodes.get(n.parent), inactive = dormant(n); plot.appendChild(svg('line', { x1: xAt(parent.value), y1: yAt(parent), x2: xAt(n.value), y2: yAt(n), stroke: inactive ? '#d5dfe2' : '#73a4a7', 'stroke-width': 12 * pixel(n.mass), 'data-branch': n.id, 'data-mass': n.mass.toString() })); }
      for (const n of nodes.sort((a, b) => b.depth - a.depth || compareIds(a.id, b.id))) {
        const internal = n.children.length > 0, inactive = dormant(n), selected = stopSet.has(n.id), inCut = cutIds.has(n.id), attrs = { 'data-node': n.id, 'data-value': n.value.toString(), 'data-mass': n.mass.toString(), 'data-cut': String(inCut), 'data-dormant': String(inactive), 'aria-label': `${n.id}: value ${n.value}; mass ${n.mass}${inactive ? '; dormant below an earlier stop' : ''}${internal ? '; click to ' + (selected ? 'continue' : 'stop') : '; terminal node'}` };
        if (internal) Object.assign(attrs, { 'data-stop': n.id, role: 'button', tabindex: '0', 'aria-pressed': String(selected), onclick: () => toggle(n.id), onkeydown: event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); toggle(n.id); } } });
        const group = svg('g', attrs, [svg('title', { text: `${n.id}\nvalue = ${n.value}; unconditional mass = ${n.mass}\nmass × value = ${n.mass.mul(n.value)}${inactive ? '\nDormant: an ancestor is selected.' : ''}` }), svg('circle', { cx: xAt(n.value), cy: yAt(n), r: internal ? 10 : 6, fill: selected ? '#d8922f' : inCut ? '#176b74' : '#ffffff', stroke: inactive ? '#b5c3c9' : '#176b74', 'stroke-width': inCut ? 3 : 1.5, opacity: inactive ? 0.55 : 1 })]);
        if (internal || byDepth[n.depth].length < 12) group.appendChild(svg('text', { x: xAt(n.value), y: yAt(n) - 15, 'text-anchor': 'middle', class: 'svg-tiny', text: n.value.toString() }));
        plot.appendChild(group);
      }
      plot.appendChild(svg('text', { x: 340, y: totalHeight - 10, 'text-anchor': 'middle', class: 'svg-label', text: 'Horizontal coordinate = martingale value' }));
      const toggles = nodes.filter(n => n.children.length).sort((a, b) => a.depth - b.depth || compareIds(a.id, b.id)).map(n => button((stopSet.has(n.id) ? '■ ' : '○ ') + n.id, () => toggle(n.id), { class: 'stop-toggle' + (stopSet.has(n.id) ? ' chosen' : '') + (dormant(n) ? ' dormant' : ''), 'data-toggle': n.id, 'aria-pressed': String(stopSet.has(n.id)), title: 'Value ' + n.value + '; mass ' + n.mass + (dormant(n) ? '; dormant until its selected ancestor is continued' : '') }));
      const body = [controls, el('div', { class: 'metrics' }, [metric('Cut probability mass', exact.mass), metric('Stopped mean', exact.mean), metric('Initial value', exact.initial), metric('Distinct available cuts', result && result.cut_count || cutCount(tree, tree.root.id).toString())]), notice('Select an internal node to stop all paths reaching it. Descendant choices remain stored and dormant until that earlier stop is removed. Leaves terminate paths automatically.'), el('div', { class: 'two-column tree-columns' }, [panel('A complete stopping cut', [plot, notice('Horizontal value is exact before pixel conversion. Equal-value nodes are separated vertically for selection; that vertical offset has no probabilistic meaning. Gold nodes are selected stops; teal cut nodes are reached leaves.')]), panel('Exact mass and barycenter', [badge(exact.balanced ? 'Mass and mean preserved' : 'Balance failure', exact.balanced ? 'success' : 'warning'), exactTable(['Cut node', 'Mass p', 'Value M', 'Moment pM'], exact.cut.map(n => [n.id, n.mass, n.value, n.moment])), el('h3', { text: 'All internal stop choices' }), el('div', { class: 'stop-toggles' }, toggles), notice('Every root-to-leaf path meets the effective cut exactly once. No choice of these bounded stops changes the total mean.')])])];
      if (active.tail) body.push(tailView(active.tail));
      return body;
    }
    function cutCount(tree, id) { const node = tree.nodes.get(id); return node.children.length ? 1n + node.children.reduce((n, child) => n * cutCount(tree, child), 1n) : 1n; }
    function tailView(tail) {
      const r = R(tail.survival), initial = R(tail.initial), values = []; let survival = ONE;
      for (let n = 0; n <= tail.horizon; n++) { values.push({ n, mass: survival.toString(), value: initial.div(survival).toString(), moment: initial.toString(), stopped: ONE.sub(survival).toString() }); survival = survival.mul(r); }
      const plot = drawing('Tail probability and persistent tail moment', 'Tail probability tends to zero while its first-moment contribution stays equal to the initial value. Both curves are normalized for a common display scale.', 680, 310), x = n => 65 + 545 * n / tail.horizon, y = v => 250 - 190 * pixel(v);
      plot.appendChild(svg('line', { x1: 65, y1: 250, x2: 610, y2: 250, stroke: '#acbec5' }));
      plot.appendChild(svg('polyline', { points: values.map(v => x(v.n) + ',' + y(v.mass)).join(' '), fill: 'none', stroke: '#176b74', 'stroke-width': 3, 'data-tail-series': 'probability' }));
      plot.appendChild(svg('line', { x1: 65, y1: 60, x2: 610, y2: 60, stroke: '#c2802a', 'stroke-width': 3, 'data-tail-series': 'moment', 'data-tail-moment': initial.toString() }));
      for (const v of values) { plot.appendChild(svg('circle', { cx: x(v.n), cy: y(v.mass), r: 3, fill: '#176b74', 'data-tail-n': v.n, 'data-tail-mass': v.mass, 'data-tail-value': v.value, 'data-tail-moment': v.moment }, [svg('title', { text: `n=${v.n}; tail mass=${v.mass}; tail value=${v.value}; tail moment=${v.moment}` })])); if (tail.horizon <= 20 || v.n % Math.ceil(tail.horizon / 10) === 0) plot.appendChild(svg('text', { x: x(v.n), y: 275, 'text-anchor': 'middle', class: 'svg-small', text: String(v.n) })); }
      plot.appendChild(svg('text', { x: 75, y: 43, class: 'svg-label', text: 'Tail moment / initial = 1' })); plot.appendChild(svg('text', { x: 420, y: 220, class: 'svg-label', text: 'Tail probability = rⁿ' }));
      return panel('The unbounded stopping boundary', [el('div', { class: 'two-column' }, [el('div', {}, [plot, notice('This is a persistent first-moment defect, not probability leakage. Probability mass remains 1; the escaping tail has probability rⁿ → 0 and value a/rⁿ → ∞, so its moment remains a.', 'theorem')]), el('div', {}, [exactTable(['n', 'Tail mass rⁿ', 'Tail value a/rⁿ', 'Tail moment', 'Stopped mass'], values.map(v => [v.n, v.mass, v.value, v.moment, v.stopped])), notice(`Every truncated mean is ${tail.initial}. The almost-sure limit is 0 and has mean 0. The family is not uniformly integrable; the moment defect is ${tail.initial}.`)])])]);
    }
    function render() {
      exact = state(document, current); active = systemOf(document, current);
      const kindLabels = { table: 'Conditioning', transport: 'Optimal transport', markov: 'Markov dynamics', martingale: 'Martingale stopping' };
      rootElement.replaceChildren(); rootElement.setAttribute('class', 'q78-workbench'); rootElement.setAttribute('data-kind', active.kind);
      const header = el('header', { class: 'masthead' }, [el('div', {}, [el('p', { class: 'eyebrow', text: 'Q78 / EXACT PROBABILITY LAB' }), el('h1', { text: 'Conservation, made visible.' }), el('p', { class: 'intro', text: 'Condition a law. Move mass. Stop a process. Every displayed claim has an exact rational state.' })]), el('div', { class: 'header-meta' }, [badge('OFFLINE · BIGINT RATIONALS', 'outline'), el('span', { text: document.source.systems.length + ' systems · one evaluator' })])]);
      const systemControl = select('Probabilistic system', 'system', document.source.systems.map(s => [s.id, (s.title || s.id) + ' · ' + kindLabels[s.kind]]), active.id, id => { active = document.source.systems.find(s => s.id === id); current = defaults(active); selectedEdge = null; render(); });
      const navigation = el('div', { class: 'system-bar' }, [systemControl, el('div', { class: 'system-heading' }, [el('span', { class: 'eyebrow', text: kindLabels[active.kind] }), el('h2', { text: active.title || active.id })])]);
      const view = active.kind === 'table' ? tableView() : active.kind === 'transport' ? transportView() : active.kind === 'markov' ? markovView() : martingaleView();
      const data = el('details', { class: 'exact-state' }, [el('summary', { text: 'Inspect the exact live state and query' }), el('div', { class: 'two-column' }, [el('div', {}, [el('h3', { text: 'Query' }), el('pre', { text: JSON.stringify(current, null, 2), 'data-query': 'true' })]), el('div', {}, [el('h3', { text: 'Exact state' }), el('pre', { text: JSON.stringify(exact, null, 2), 'data-exact-state': 'true' })])])]);
      const footer = el('footer', { class: 'footer' }, [el('p', { text: 'Exact arithmetic: normalized BigInt fractions. Rendering: approximate SVG pixel coordinates. The embedded certificate is verified during compilation; replay checker.py independently to verify this file’s source certificate.' }), el('p', { class: 'hash', text: 'Source SHA-256 · ' + (document.source_sha256 || 'not supplied') })]);
      rootElement.append(header, navigation, el('div', { class: 'workspace', 'aria-live': 'polite' }, view), data, footer);
    }
    render();
    return { getQuery: () => clone(current), getState: () => clone(exact), setQuery: query => { state(document, query); current = clone(query); active = systemOf(document, current); selectedEdge = null; render(); } };
  }
  return { state, mount, Rational };
});
