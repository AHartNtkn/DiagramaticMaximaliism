'use strict';
// Run from any directory: node tests/node_agreement.js [bundles...] [--expected oracle.json]...
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const cp = require('node:child_process');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const enginePath = path.join(root, 'explorer.js');
assert.ok(fs.existsSync(enginePath), 'the exact browser engine has not been implemented');
const bundles = [], oracles = [];
let htmlPath = null;
for (let i = 2; i < process.argv.length; i++) {
  if (process.argv[i] === '--expected') {
    assert.ok(process.argv[i + 1], '--expected requires a checker JSON file');
    oracles.push(path.resolve(process.argv[++i]));
  } else if (process.argv[i] === '--html') {
    assert.ok(process.argv[i + 1], '--html requires a compiled explorer file');
    htmlPath = path.resolve(process.argv[++i]);
  } else bundles.push(path.resolve(process.argv[i]));
}
if (!bundles.length) bundles.push(path.join(root, 'data/worlds.json'), path.join(root, 'data/interactive.json'));
function runAgreement(E, engineName) {
const all = new Map();
let comparisons = 0;
for (let i = 0; i < bundles.length; i++) {
  const bundle = JSON.parse(fs.readFileSync(bundles[i], 'utf8'));
  const expected = oracles[i]
    ? JSON.parse(fs.readFileSync(oracles[i], 'utf8'))
    : JSON.parse(cp.execFileSync('python3', ['-I', path.join(root, 'checker.py'), bundles[i]], {encoding: 'utf8'}));
  assert.equal(expected.ok, true, 'the independent Python checker must accept the bundle');
  const actual = bundle.cases.map(c => E.analyzeCase(c));
  assert.deepEqual(actual, expected.cases, 'independent JavaScript computations must match the isolated checker');
  bundle.cases.forEach(c => all.set(c.id, c));
  comparisons += actual.length;
}

// The same state reducer is used by the browser controls.
let actions = 0;
const square = all.get('square');
if (square) {
  for (let k = 1; k <= 8; k++) {
    const fixture = all.get('flex_' + k);
    if (!fixture) continue;
    const state = E.applyAction(square, {type: 'square', t: k + '/4'});
    state.id = fixture.id;
    assert.deepEqual(E.analyzeCase(state), E.analyzeCase(fixture));
    assert.deepEqual(E.edgeLengths(state.input.points, state.input.edges), ['1', '1', '1', '1']);
    assert.deepEqual(state.input.points.map(row => row.map(E.canonical)),
      fixture.input.points.map(row => row.map(E.canonical)));
    actions++;
  }
  const braced = JSON.parse(JSON.stringify(square));
  braced.input.edges.push([0, 2]);
  delete braced.certificate;
  for (let k = 0; k < 3; k++) {
    const fixture = all.get('poke_' + k);
    if (!fixture) continue;
    const coords = [['3/4', '1'], ['1', '1'], ['4/3', '1']][k];
    const state = E.applyAction(braced, {type: 'poke', vertex: 2, coords});
    state.id = fixture.id;
    assert.deepEqual(E.analyzeCase(state), E.analyzeCase(fixture));
    actions++;
  }
}
const xy = [['0', '0'], ['1/2', '1/2'], ['3/5', '4/5'], ['1', '0'], ['1', '1'], ['2', '0']];
for (let k = 0; k < xy.length; k++) {
  const fixture = all.get('correlation_' + k);
  if (!fixture) continue;
  const state = E.elliptopeCase(xy[k][0], xy[k][1], fixture.id);
  assert.deepEqual(E.analyzeCase(state), E.analyzeCase(fixture));
  const point = E.elliptopePoint(xy[k][0], xy[k][1]);
  assert.equal(point.inertia[1] > 0, k >= 4);
  actions++;
}
if (all.has('two_triangles')) {
  const original = all.get('two_triangles');
  const alternate = E.applyAction(original, {type: 'alternate'});
  assert.deepEqual(E.edgeLengths(alternate.input.points, original.input.edges),
    E.edgeLengths(original.input.points, original.input.edges));
  assert.notDeepEqual(E.distances(alternate.input.points), E.distances(original.input.points));
  actions++;
}
if (all.has('singular_k33')) {
  const original = all.get('singular_k33');
  const perturbed = E.applyAction(original, {type: 'infinitesimal', scale: '1/100'});
  assert.notDeepEqual(E.edgeLengths(original.input.points, original.input.edges),
    E.edgeLengths(perturbed.input.points, original.input.edges),
    'an infinitesimal displacement must not be presented as an exact finite flex');
  actions++;
}

// Arithmetic and logic boundaries that could otherwise agree accidentally.
assert.equal(E.canonical('0.125'), '1/8');
assert.equal(E.canonical('12e-3'), '3/250');
assert.throws(() => E.canonical(0.5), /rational|integer/i);
assert.throws(() => E.canonical(true), /rational|integer/i);
assert.throws(() => E.canonical('1/0'), /zero/i);
assert.deepEqual(E.inertia([['0', '3'], ['3', '0']]), [1, 1, 0]);
assert.deepEqual(E.inertia([['0', '0'], ['0', '0']]), [0, 0, 2]);
assert.throws(() => E.evaluateCurve({
  id: 'unsafe_exponent_sum', kind: 'lmi',
  input: {A: [[[0]], [[1]]], curve: {
    x: [{'9007199254740991': '9/256', '9007199254740990': '81/4096'}],
    factor: [[{'4503599627370498': '1', '4503599627370497': '-1/2',
      '4503599627370496': '-1/8', '4503599627370495': '-9/64'}]]
  }}
}, '1'), /exponent|residual/i, 'Laurent exponent addition must never round or alias');
if (all.has('claw')) {
  const details = E.inspectCase(all.get('claw'));
  assert.ok(E.compare(details.negative_value, '0') < 0);
  assert.equal(details.negative_vector.reduce((a, b) => E.add(a, b), '0'), '0');
}
if (all.has('missing_conic_condition')) {
  const s = E.analyzeCase(all.get('missing_conic_condition'));
  assert.deepEqual(s.stress_inertia, [2, 0, 3]);
  assert.equal(s.conic_rank, 2);
  assert.equal(s.universal, false);
}
if (all.has('k4')) {
  const forged = JSON.parse(JSON.stringify(all.get('k4')));
  forged.certificate.rank = 0;
  forged.certificate.stress.universal = false;
  assert.deepEqual(E.analyzeCase(forged), E.analyzeCase(all.get('k4')),
    'displayed rank and universal rigidity must be recomputed, never copied');
  assert.throws(() => E.applyAction(all.get('k4'), {type: 'square', t: '1/2'}), /four-bar|cycle/i,
    'a four-bar action must not claim to preserve the diagonals of K4');
}
if (all.has('weak2')) {
  const original = all.get('weak2');
  const dimensions = E.inspectCase(original).summary.face_dimensions;
  for (let stage = 0; stage < dimensions.length; stage++) {
    const selected = E.faceState(original, stage);
    assert.equal(selected.dimension, dimensions[stage]);
    actions++;
  }
  const forged = JSON.parse(JSON.stringify(original));
  forged.certificate.final.y = forged.certificate.final.y.map(() => '0');
  assert.throws(() => E.analyzeCase(forged), /terminal|separat|strict|combination/i);
  if (original.certificate.curve) {
    const curve = E.evaluateCurve(original, '4');
    assert.equal(curve.verified, true);
    assert.ok(E.compare(curve.residual_squared_norm, '0') > 0);
    actions++;
  }
}
const template = fs.readFileSync(path.join(root, 'explorer-template.html'), 'utf8');
assert.ok(template.includes('@@Q86_DATA@@') && template.includes('@@Q86_SCRIPT@@'));
const code = fs.readFileSync(enginePath, 'utf8');
assert.equal((template + code).replaceAll('http://www.w3.org/2000/svg', '').match(/https?:\/\//g), null,
  'the explorer sources must not reference external URLs');

// Event simulation uses only Node builtins. This checks the actual mount and
// control handlers; it does not claim browser layout or pointer-rendering coverage.
class Element {
  constructor(id, attrs = '') {
    this.id = id; this.listeners = {}; this.hidden = /\shidden(?:\s|>|$)/.test(attrs);
    this.value = (/\bvalue="([^"]*)"/.exec(attrs) || [null, ''])[1];
    this.textContent = ''; this._html = ''; this.dataset = {}; this.className = '';
  }
  get innerHTML() { return this._html; }
  set innerHTML(value) {
    this._html = value;
    if (this.id.endsWith('select')) {
      const options = [...value.matchAll(/<option value="([^"]*)"/g)].map(m => m[1]);
      if (!options.includes(String(this.value))) this.value = options[0] || '';
    }
  }
  addEventListener(name, callback) { (this.listeners[name] ||= []).push(callback); }
  fire(type, target = this) {
    for (const callback of this.listeners[type] || []) callback({type, target, preventDefault() {}});
  }
}
const nodes = new Map([...template.matchAll(/<[^>]+\bid="([^"]+)"[^>]*>/g)].map(m => [m[1], new Element(m[1], m[0])]));
const domCases = [...all.values()];
domCases.push({id: 'correlation_other', kind: 'lmi', input: {A: [[[1, 2, 0], [2, 5, 0], [0, 0, 1]]]}});
domCases.push({id: 'mixed_parameter_pencil', kind: 'lmi', input: {
  A: [[[1, 0, 0], [0, 1, 0], [0, 0, 1]],
    [[0, 2, 1], [2, 0, 0], [1, 0, 0]],
    [[0, 1, -1], [1, 0, 0], [-1, 0, 0]]],
  point: ['1/4', '1/8']
}});
if (square) {
  const regression = JSON.parse(JSON.stringify(square));
  regression.id = 'flexible_flip_regression'; delete regression.certificate;
  regression.input.alternate = E.applyAction(square, {type: 'square', t: '1/2'}).input.points;
  domCases.push(regression);
  const misleading = JSON.parse(JSON.stringify(square));
  misleading.id = 'flex_misleading'; delete misleading.certificate;
  misleading.input.points = [[0, 0], [2, 0], [2, 1], [0, 1]];
  domCases.push(misleading);
}
nodes.get('q86-data').textContent = JSON.stringify({schema: 'q86-v1', cases: domCases});
const document = {getElementById: id => nodes.get(id), body: new Element('body')};
E.mount(document);
let domEvents = 0;
const state = () => JSON.parse(nodes.get('state-json').textContent);
const event = (id, type) => {
  nodes.get(id).fire(type); domEvents++;
  assert.equal(nodes.get('error').hidden, true, 'DOM handler error: ' + nodes.get('error').textContent);
};
const select = id => { nodes.get('case-select').value = id; event('case-select', 'change'); };
assert.deepEqual(state(), E.analyzeCase(domCases[0]), 'mount must calculate the initial state');
assert.ok(nodes.get('canvas').innerHTML.includes('<svg'), 'mount must generate the SVG view');
if (square) {
  select('square'); nodes.get('square-slider').value = '8'; event('square-slider', 'input');
  assert.deepEqual(state(), E.analyzeCase(E.applyAction(square, {type: 'square', t: '1/2'})));
  assert.ok(nodes.get('motion-note').textContent.includes('[0, 0, 0, 0]'));
  event('reset-button', 'click');
  assert.equal(String(nodes.get('square-slider').value), '16', 'reset must restore the parameter of the base square');
  assert.equal(nodes.get('square-t').textContent, 't = 1');
}
if (all.has('two_triangles')) {
  select('two_triangles'); event('alternate-button', 'click');
  assert.deepEqual(state(), E.analyzeCase(E.applyAction(all.get('two_triangles'), {type: 'alternate'})));
}
if (all.has('k4')) {
  select('k4'); nodes.get('vertex-select').value = '2'; event('vertex-select', 'change');
  nodes.get('poke-x').value = '4/3'; nodes.get('poke-y').value = '1'; event('poke-button', 'click');
  assert.deepEqual(state(), E.analyzeCase(E.applyAction(all.get('k4'), {type: 'poke', vertex: 2, coords: ['4/3', '1']})));
  const validState = state(), validSVG = nodes.get('canvas').innerHTML;
  nodes.get('canvas').innerHTML = '<svg>temporary drag preview</svg>';
  nodes.get('poke-x').value = '0'; nodes.get('poke-y').value = '0';
  nodes.get('poke-button').fire('click'); domEvents++;
  assert.equal(nodes.get('error').hidden, false, 'a coincident-vertex edit must report its rejected input');
  assert.deepEqual(state(), validState, 'a rejected edit must preserve the exact state');
  assert.equal(nodes.get('canvas').innerHTML, validSVG, 'a rejected edit must restore the last valid geometry');
}
if (all.has('singular_k33')) {
  select('singular_k33'); nodes.get('infinitesimal-scale').value = '1/100'; event('infinitesimal-button', 'click');
  assert.deepEqual(state(), E.analyzeCase(E.applyAction(all.get('singular_k33'), {type: 'infinitesimal', scale: '1/100'})));
  assert.ok(nodes.get('motion-note').textContent.includes('not asserted to be a finite flex'));
}
if (all.has('weak2')) {
  select('weak2'); nodes.get('face-slider').value = '1'; event('face-slider', 'input');
  assert.equal(nodes.get('face-label').textContent, 'Strict separation');
  nodes.get('curve-t').value = '8'; event('curve-t', 'input');
  assert.ok(nodes.get('proof-details').innerHTML.includes(E.evaluateCurve(all.get('weak2'), '8').residual_squared_norm));
}
if (all.has('elliptope')) {
  select('elliptope'); nodes.get('corr-x').value = '1'; nodes.get('corr-y').value = '1'; event('correlation-button', 'click');
  assert.deepEqual(state(), E.analyzeCase(E.elliptopeCase('1', '1', 'elliptope')));
  assert.ok(nodes.get('verdict').textContent.includes('correlation family still has feasible points'));
  event('reset-button', 'click'); assert.deepEqual(state(), E.analyzeCase(all.get('elliptope')));
}
if (square) {
  select('flexible_flip_regression');
  assert.equal(state().flex_dimension, 1);
  assert.ok(nodes.get('verdict').textContent.includes('Infinitesimally flexible'),
    'an alternate realization does not certify infinitesimal rigidity');
  assert.ok(!nodes.get('verdict').textContent.includes('Infinitesimally rigid'));
  select('flex_misleading');
  assert.equal(nodes.get('square-control').hidden, true, 'opaque IDs must not enable an inapplicable unit four-bar action');
}
select('correlation_other');
assert.equal(state().status, 'strict');
assert.equal(nodes.get('correlation-controls').hidden, true, 'opaque IDs must not identify a correlation pencil');
assert.ok(!nodes.get('canvas').innerHTML.includes('PSD exactly when x² + y²'));
select('mixed_parameter_pencil');
assert.equal(state().status, 'strict');
assert.equal(nodes.get('correlation-controls').hidden, false);
assert.equal(nodes.get('corr-x').value, '5/8',
  'correlation disk x must be the matrix entry, not the first pencil parameter');
assert.equal(nodes.get('corr-y').value, '1/8',
  'correlation disk y must be the matrix entry, not the second pencil parameter');
assert.ok(nodes.get('canvas').innerHTML.includes('cx="440" cy="194"'),
  'the disk marker must plot the actual entries (5/8, 1/8)');
return {engine: engineName, comparisons, state_actions: actions, dom_events: domEvents,
  arithmetic_and_logic_tests: true, browser_rendering_tested: false};
}
const reports = [runAgreement(require(enginePath), 'source')];
if (htmlPath) {
  const html = fs.readFileSync(htmlPath, 'utf8');
  const inline = [...html.matchAll(/<script>([\s\S]*?)<\/script>/gi)];
  assert.equal(inline.length, 1, 'the compiled explorer must embed exactly one executable engine');
  const dataTag = /<script id="q86-data" type="application\/json">([\s\S]*?)<\/script>/.exec(html);
  assert.ok(dataTag, 'the compiled explorer must embed its certificate data');
  const embedded = JSON.parse(dataTag[1]);
  const expectedIds = bundles.flatMap(file => JSON.parse(fs.readFileSync(file, 'utf8')).cases.map(c => c.id)).sort();
  assert.deepEqual(embedded.cases.map(c => c.id).sort(), expectedIds, 'compiled HTML must carry every selected case');
  const exported = {exports: {}};
  vm.runInThisContext('(function(module,exports){\n' + inline[0][1] + '\n})', {filename: htmlPath})(exported, exported.exports);
  reports.push(runAgreement(exported.exports, 'compiled-html'));
  const embeddedSummary = embedded.cases.map(c => exported.exports.analyzeCase(c));
  const sourceSummary = embedded.cases.map(c => require(enginePath).analyzeCase(c));
  assert.deepEqual(embeddedSummary, sourceSummary, 'embedded cases must agree under both exact engines');
  assert.equal(html.replaceAll('http://www.w3.org/2000/svg', '').match(/https?:\/\//g), null);
}
console.log(JSON.stringify({ok: true, engines: reports, compiled_html: !!htmlPath}));
