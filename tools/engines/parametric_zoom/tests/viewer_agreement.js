#!/usr/bin/env node
'use strict';

// These tests catch incorrect quotient preimages, forgotten boundary edges,
// erased self-loops, false fiber closure, and unconnected UI event handlers.
// The external oracle is produced independently by Python, not this module.
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const root = path.resolve(__dirname, '..');
const modulePath = path.join(root, 'viewer.js');
assert(fs.existsSync(modulePath), 'Q68 viewer state evaluator has not been implemented');
const viewer = require(modulePath);

function plain(x) { return JSON.parse(JSON.stringify(x)); }
function equal(got, want, message) { assert.deepStrictEqual(plain(got), want, message); }
function ltsLevel(size, members, edges) {
  return {size, labels: members.map(xs => xs.join(',')), members, edges,
    observations: Array.from({length: size}, () => []), initial: [0]};
}
const lts = {
  id: 'boundary-cycle', kind: 'lts', ledger: [], metrics: {},
  levels: [
    ltsLevel(4, [[0], [1], [2], [3]],
      [[0, 'a', 1], [1, 'a', 0], [1, 'b', 2], [2, 'a', 3], [3, 'a', 2], [3, 'b', 0]]),
    ltsLevel(2, [[0, 1], [2, 3]],
      [[0, 'a', 0], [0, 'b', 1], [1, 'a', 1], [1, 'b', 0]]),
    ltsLevel(1, [[0, 1, 2, 3]], [[0, 'a', 0], [0, 'b', 0]])
  ], steps: [{kind: 'bisimulation', map: [0, 0, 1, 1]},
             {kind: 'bisimulation', map: [0, 0]}]
};
function groupLevel(size, members) {
  return {size, labels: Array.from({length: size}, (_, i) => String(i)), members,
    ops: {mul: {arity: 2, table: Array.from({length: size * size}, (_, k) =>
      (Math.floor(k / size) + k % size) % size)},
      inv: {arity: 1, table: Array.from({length: size}, (_, i) => (size - i) % size)},
      e: {arity: 0, table: [0]}}};
}
const group = {id: 'odd-coset', kind: 'group', ledger: [], metrics: {},
  levels: [groupLevel(4, [[0], [1], [2], [3]]),
           groupLevel(2, [[0, 2], [1, 3]]), groupLevel(1, [[0, 1, 2, 3]])],
  steps: [{kind: 'congruence', map: [0, 1, 0, 1]}, {kind: 'congruence', map: [0, 0]}]};
const poset = {id: 'chain', kind: 'poset', ledger: [], metrics: {},
  levels: [
    {size: 3, labels: ['a', 'b', 'c'], members: [[0], [1], [2]],
     leq: [[1, 1, 1], [0, 1, 1], [0, 0, 1]]},
    {size: 2, labels: ['ab', 'c'], members: [[0, 1], [2]], leq: [[1, 1], [0, 1]]},
    {size: 1, labels: ['abc'], members: [[0, 1, 2]], leq: [[1]]}],
  steps: [{kind: 'beat', map: [0, 0, 1], removed: 0, witness: 1},
          {kind: 'beat', map: [0, 0], removed: 0, witness: 1}]};
const miniature = {schema: 'q68-v1', schematics: [], hierarchies: [lts, group, poset], deceptions: []};
const unchanged = JSON.stringify(miniature);

equal(viewer.state(miniature, [{type: 'hierarchy', id: lts.id}]), {
  mode: 'hierarchy', id: lts.id, kind: 'lts', level: 2, scope: [0], path: [],
  source_members: [0, 1, 2, 3], edges: [[0, 'a', 0], [0, 'b', 0]],
  boundary_edges: [], operations: {}
}, 'coarsest self-loops must remain explicit');
const cycleActions = [{type: 'hierarchy', id: lts.id}, {type: 'zoom', node: 0}, {type: 'zoom', node: 0}];
equal(viewer.state(miniature, cycleActions), {
  mode: 'hierarchy', id: lts.id, kind: 'lts', level: 0, scope: [0, 1],
  path: [{level: 2, node: 0}, {level: 1, node: 0}], source_members: [0, 1],
  edges: [[0, 'a', 1], [1, 'a', 0]],
  boundary_edges: [[1, 'b', 2], [3, 'b', 0]], operations: {}
}, 'zoom must select the exact fiber and retain crossing transitions');
equal(viewer.state(miniature, cycleActions.concat({type: 'out'})),
  plain(viewer.state(miniature, cycleActions.slice(0, -1))),
  'zoom-out must restore the prior scope, not all fine states');
equal(viewer.state(miniature, [{type: 'hierarchy', id: group.id},
  {type: 'zoom', node: 0}, {type: 'zoom', node: 1}]), {
  mode: 'hierarchy', id: group.id, kind: 'group', level: 0, scope: [1, 3],
  path: [{level: 2, node: 0}, {level: 1, node: 1}], source_members: [1, 3],
  edges: [], boundary_edges: [], operations: {
    mul: [[1, 1, 2], [1, 3, 0], [3, 1, 0], [3, 3, 2]], inv: [[1, 3], [3, 1]], e: [[0]]}
}, 'operation results outside an odd coset must not be suppressed or reduced');
equal(viewer.state(miniature, [{type: 'hierarchy', id: poset.id},
  {type: 'zoom', node: 0}, {type: 'zoom', node: 0}]).boundary_edges,
  [[1, '≤', 2]], 'Hasse edges are computed in the full level before restricting the view');
assert.throws(() => viewer.state(miniature, cycleActions.concat({type: 'zoom', node: 0})),
  /finest|level/i, 'zoom cannot fabricate a level below the exact structure');
assert.throws(() => viewer.state(miniature, [{type: 'hierarchy', id: lts.id}, {type: 'zoom', node: 9}]),
  /visible|scope|node/i, 'zoom cannot select an invisible quotient index');
assert.strictEqual(JSON.stringify(miniature), unchanged, 'state evaluation must not mutate the certificate bundle');

const schematicFixtures = [
  [{id: 'square', kind: 'rect_shell', n0: 1, parameters: {width: [1, 0], height: [1, 0]}},
   {width: 12, height: 12, cells: 144, next_shell: 25}],
  [{id: 'cycle', kind: 'cyclic', n0: 1, parameters: {modulus: [2, 0]}},
   {modulus: 24, vertices: 24, arcs: 24}],
  [{id: 'torus', kind: 'cyclic_product', n0: 1, parameters: {p: [1, 0], q: [0, 3]}},
   {p: 12, q: 3, vertices: 36, arcs: 72}],
  [{id: 'cube', kind: 'cube', n0: 1, parameters: {dimension: [1, 0]}},
   {dimension: 12, vertices: 4096, edges: 24576}],
  [{id: 'paths', kind: 'path_swaps', n0: 1, parameters: {east: [1, 0], north: [0, 2]}},
   {east: 12, north: 2, vertices: 91, edges: 156, dimension: 24}]
];
for (const [schematic, counts] of schematicFixtures) {
  const b = {...miniature, schematics: [schematic]};
  equal(viewer.state(b, [{type: 'n', n: 12}]),
    {mode: 'schematic', id: schematic.id, kind: schematic.kind, n: 12, counts},
    'n=12 must be derived from affine parameters rather than a sample lookup');
}
const cube12 = viewer.instantiate(schematicFixtures[3][0], 12, {maxNodes: 8192, maxEdges: 60000});
assert.strictEqual(cube12.nodes.length, 4096, 'full Q12 must decode every binary word');
assert.strictEqual(cube12.edges.length, 24576, 'full Q12 must decode every one-bit edge exactly once');
assert.strictEqual(new Set(cube12.nodes.map(x => x.id)).size, 4096, 'cube node identities must be unique');
for (const edge of cube12.edges) {
  const difference = Number(edge.source) ^ Number(edge.target);
  assert(difference !== 0 && (difference & (difference - 1)) === 0,
    'cube edges must change exactly one coordinate');
}
const tinyCycle = {id: 'unit-cycle', kind: 'cyclic', n0: 1, parameters: {modulus: [0, 1]}};
const loop = viewer.instantiate(tinyCycle, 1, {maxNodes: 8, maxEdges: 8});
assert.strictEqual(loop.edges.length, 1, 'C1 generator graph has one directed self-loop');
assert.strictEqual(loop.edges[0].source, loop.edges[0].target, 'C1 must not become a loop-free point');
const smallCube = viewer.instantiate(schematicFixtures[3][0], 12, {maxNodes: 32, maxEdges: 40});
assert(smallCube.truncated && smallCube.nodes.length <= 32 && smallCube.edges.length <= 40,
  'render caps must be explicit and must not change exact semantic counts');
assert.throws(() => viewer.state({...miniature, schematics: [tinyCycle]}, [{type: 'n', n: 13}]),
  /1.*12|range/i, 'the slider domain cannot silently extend past certified preview bounds');
for (const [a, b, n0] of [[9007199254740993, 32 - 12 * 9007199254740993, 12],
  [1000000000000001, -9007199254740990, 11]]) {
  const unsafe = {id: 'unsafe-affine', kind: 'cyclic', n0, parameters: {modulus: [a, b]}};
  assert.throws(() => viewer.state({...miniature, schematics: [unsafe]}), /safe|exact|integer range/i,
    'an unsafe affine intermediate cannot silently alter a checker-certified count');
}

assert.strictEqual(typeof viewer.warrantLayout, 'function',
  'cue classes require a concrete point/enclosure geometry');
const cueLayout = viewer.warrantLayout(group, 0, [1, 3]);
equal(cueLayout.points.map(({source, fiber}) => [source, fiber]),
  [[0, 0], [1, 1], [2, 0], [3, 1]], 'point enclosure membership must equal the certified quotient map');
assert.strictEqual(new Set(cueLayout.points.map(p => p.x + ',' + p.y)).size, 4,
  'distinct source indices must be drawn at distinct points');
for (const point of cueLayout.points) {
  const enclosing = cueLayout.rectangles.filter(r => point.x > r.x && point.x < r.x + r.width &&
    point.y > r.y && point.y < r.y + r.height).map(r => r.fiber);
  equal(enclosing, [point.fiber], 'each source point must lie strictly within exactly its quotient fiber rectangle');
}

const factored = {id: 'z6-factors', kind: 'group', levels: [groupLevel(6, [[0], [1], [2], [3], [4], [5]])],
  factorization: {kind: 'direct_product', factors: [groupLevel(2, [[0, 2, 4], [1, 3, 5]]),
    groupLevel(3, [[0, 3], [1, 4], [2, 5]])], map: [[0, 0], [1, 1], [0, 2], [1, 0], [0, 1], [1, 2]]}};
assert.strictEqual(typeof viewer.factorState, 'function', 'certified direct-product factors must be inspectable');
equal(viewer.factorState(factored, 0, 1), {factor: 0, value: 1, scope: [1, 3, 5],
  coordinates: [{source: 1, coordinates: [1, 1]}, {source: 3, coordinates: [1, 0]}, {source: 5, coordinates: [1, 2]}],
  operations: {mul: [[1, 1, 2], [1, 3, 4], [1, 5, 0], [3, 1, 4], [3, 3, 0], [3, 5, 2],
    [5, 1, 0], [5, 3, 2], [5, 5, 4]], inv: [[1, 5], [3, 3], [5, 1]], e: [[0]]}},
  'a factor coordinate must expose its exact original preimage, including outside-subset operation outputs');
assert.throws(() => viewer.factorState(factored, 2, 0), /factor/i, 'a factor index must exist');
assert.throws(() => viewer.factorState(factored, 0, 2), /coordinate|value/i, 'a coordinate value must belong to its factor');

assert.strictEqual(typeof viewer.productRoute, 'function', 'product wrap edges require explicit safe routes');
function segmentDistance(point, a, b) {
  const dx = b.x - a.x, dy = b.y - a.y;
  const t = Math.max(0, Math.min(1, ((point.x - a.x) * dx + (point.y - a.y) * dy) / (dx * dx + dy * dy || 1)));
  return Math.hypot(point.x - a.x - t * dx, point.y - a.y - t * dy);
}
for (const [p, q] of [[2, 3], [4, 3], [1, 4], [4, 1], [1, 1]]) {
  const record = {id: 'route-test', kind: 'cyclic_product', n0: 1, parameters: {p: [0, p], q: [0, q]}};
  const graph = viewer.instantiate(record, 1), radius = viewer.glyphRadius(graph, record);
  for (const edge of graph.edges) {
    const points = viewer.productRoute(graph, edge, radius);
    for (const other of graph.nodes.filter(node => node.id !== edge.source && node.id !== edge.target))
      for (let k = 1; k < points.length; k++)
        assert(segmentDistance(other, points[k - 1], points[k]) > radius + 0.01,
          `route ${p}×${q} ${edge.source}→${edge.target} must avoid unrelated vertex ${other.id}`);
  }
}
const denseRadius = viewer.glyphRadius(cube12, schematicFixtures[3][0]);
assert(denseRadius * 2 < Math.hypot(cube12.nodes[1].x - cube12.nodes[0].x,
  cube12.nodes[1].y - cube12.nodes[0].y), 'full Q12 must use nonoverlapping vertex glyphs');
const tooLong = {id: 'long-words', kind: 'path_swaps', n0: 1, parameters: {east: [0, 9998], north: [0, 1]}};
assert.throws(() => viewer.instantiate(tooLong, 1), /word length/i,
  'long path words must be rejected explicitly rather than overflow the call stack');
const longAllowed = viewer.instantiate({id: 'bounded-words', kind: 'path_swaps', n0: 1,
  parameters: {east: [0, 4095], north: [0, 1]}}, 1, {maxNodes: 2, maxEdges: 2});
assert.strictEqual(longAllowed.nodes[0].label.length, 4096,
  'the documented word-length boundary must decode without recursion overflow');

class Element {
  constructor(id) {
    this.id = id; this.value = ''; this.innerHTML = ''; this.textContent = '';
    this.hidden = false; this.disabled = false; this.attributes = {}; this.handlers = {};
    this.dataset = {}; this.classList = {toggle() {}, add() {}, remove() {}};
  }
  addEventListener(name, fn) { (this.handlers[name] ||= []).push(fn); }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  getAttribute(name) { return this.attributes[name] ?? null; }
  fire(name, extra = {}) {
    const event = {target: this, key: '', preventDefault() {}, ...extra};
    for (const fn of this.handlers[name] || []) fn(event);
  }
}
function embeddedApp(html, override) {
  const elements = {};
  for (const match of html.matchAll(/\bid="([^"]+)"/g)) elements[match[1]] = new Element(match[1]);
  const scripts = [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)];
  const json = scripts.find(m => /id="q68-bundle"/.test(m[1]));
  assert(json, 'built HTML must embed its certificate bundle');
  const payload = override ? JSON.stringify(override) : json[2];
  elements['q68-bundle'].textContent = payload;
  const document = {getElementById(id) {
    assert(elements[id], `actual application requested absent DOM element ${id}`);
    return elements[id];
  }};
  const context = {document, console, setTimeout, clearTimeout};
  context.window = context; context.globalThis = context;
  vm.createContext(context);
  for (const script of scripts) if (!/application\/json/.test(script[1]))
    vm.runInContext(script[2], context, {filename: 'Q68-viewer.html:embedded-script'});
  assert(context.Q68_APP, 'the real embedded bootstrap must mount the application');
  return {app: context.Q68_APP, api: context.Q68Viewer, elements, bundle: JSON.parse(payload)};
}

let oracleCases = 0;
let embeddedEvents = 0;
let instanceCases = 0;
let factorCases = 0;
if (!process.argv.includes('--unit')) {
  const htmlPath = path.resolve(process.argv[2] || path.join(root, 'Q68-viewer.html'));
  const oraclePath = path.resolve(process.argv[3] || path.join(__dirname, 'viewer_oracle.json'));
  assert(fs.existsSync(htmlPath), 'build_viewer.py must produce the offline HTML before the agreement test');
  assert(fs.existsSync(oraclePath), 'independent Python viewer oracle must be available');
  const html = fs.readFileSync(htmlPath, 'utf8');
  assert(!/<(?:script|link)\b[^>]*(?:src|href)="https?:/i.test(html),
    'offline artifact cannot load network scripts or styles');
  const {app, api, elements, bundle} = embeddedApp(html);
  const ltsSource = bundle.hierarchies.find(h => h.kind === 'lts');
  if (ltsSource) {
    const h = plain(ltsSource);
    delete h.refinement;
    for (const level of h.levels) {
      level.observations = Array.from({length: level.size}, () => ['not_bad']);
      if (level.must_observations) level.must_observations = Array.from({length: level.size}, () => ['not_bad']);
    }
    h.metrics.level_table_entries = h.levels.map(level => 3 * level.edges.length + level.size + level.initial.length);
    h.metrics.source_table_entries = h.metrics.level_table_entries[0];
    const fixtureApp = embeddedApp(html, {schema: 'q68-v1', schematics: [], hierarchies: [h], deceptions: [], warrants: []});
    assert(!fixtureApp.elements.diagram.innerHTML.includes('fill="#f4c9bf"'),
      'the proposition not_bad must not be rendered as exact bad membership');
  }
  for (const record of bundle.warrants || []) {
    const h = bundle.hierarchies.find(item => item.id === record.hierarchy);
    const layout = api.warrantLayout(h, record.step, record.focus);
    equal(layout.points.map(({source, fiber}) => [source, fiber]),
      h.steps[record.step].map.map((fiber, source) => [source, fiber]),
      'embedded warrant geometry must use the exact certified map');
    assert.strictEqual(new Set(layout.points.map(p => p.x + ',' + p.y)).size, layout.points.length,
      'all source points in a displayed cue comparison must be distinct');
    for (const point of layout.points) {
      const enclosing = layout.rectangles.filter(r => point.x > r.x && point.x < r.x + r.width &&
        point.y > r.y && point.y < r.y + r.height).map(r => r.fiber);
      equal(enclosing, [point.fiber], 'the cue geometry must realize exact enclosure membership');
    }
  }
  assert.strictEqual((elements['warrant-list'].innerHTML.match(/data-warrant-diagram=/g) || []).length,
    (bundle.warrants || []).length, 'the actual app must render one geometric cue comparison per certificate');
  const oracle = JSON.parse(fs.readFileSync(oraclePath, 'utf8'));
  assert(Array.isArray(oracle.cases) && oracle.cases.length > 0, 'oracle must exercise real states');
  for (const fixture of oracle.cases) {
    equal(api.state(bundle, fixture.actions), fixture.expected, `embedded/Python disagreement: ${JSON.stringify(fixture.actions)}`);
    equal(viewer.state(bundle, fixture.actions), fixture.expected, `module/Python disagreement: ${JSON.stringify(fixture.actions)}`);
    oracleCases++;
  }
  assert(Array.isArray(oracle.instances) && oracle.instances.length > 0,
    'independent Python oracle must compare decoded incidence, not counts alone');
  const edgeOrder = (a, b) => a.source - b.source || a.target - b.target ||
    a.label.localeCompare(b.label) || Number(a.directed) - Number(b.directed);
  for (const fixture of oracle.instances) {
    const record = bundle.schematics.find(s => s.id === fixture.id);
    assert(record, 'instance oracle must identify a bundled schematic');
    const decoded = api.instantiate(record, fixture.n, {maxNodes: 8192, maxEdges: 60000});
    const actual = {nodes: decoded.nodes.map(({id, label}) => ({id, label})),
      edges: decoded.edges.slice().sort(edgeOrder), cells: decoded.cells};
    const expected = {...fixture.expected, edges: fixture.expected.edges.slice().sort(edgeOrder)};
    equal(actual, expected, `decoded incidence disagreement: ${fixture.id}, n=${fixture.n}`);
    assert(!decoded.truncated, 'development incidence agreement must compare complete graphs');
    instanceCases++;
  }
  assert(Array.isArray(oracle.factors) && oracle.factors.length > 0,
    'independent oracle must cover the certified factor-coordinate fibers');
  for (const fixture of oracle.factors) {
    const h = bundle.hierarchies.find(record => record.id === fixture.id);
    equal(api.factorState(h, fixture.factor, fixture.value), fixture.expected,
      'embedded factor evaluator must agree with independent Python preimages and operations');
    elements['hierarchy-select'].value = fixture.id;
    elements['hierarchy-select'].fire('change'); embeddedEvents++;
    const target = {closest(selector) {
      return selector === '[data-factor-index]' ? {getAttribute(name) {
        return String(name === 'data-factor-index' ? fixture.factor : fixture.value);
      }} : null;
    }};
    elements['factor-panel'].fire('click', {target}); embeddedEvents++;
    equal(app.getFactorState(), fixture.expected, 'actual factor-coordinate click must select the exact fine fiber');
    equal([...elements['factor-panel'].innerHTML.matchAll(/data-factor-source="(\d+)"/g)].map(m => Number(m[1])),
      fixture.expected.scope, 'actual factor panel must display every selected original index');
    const operationText = elements['factor-panel'].innerHTML.match(/<pre>([\s\S]*?)<\/pre>/);
    assert(operationText, 'factor selection must expose exact original-level operations');
    equal(JSON.parse(operationText[1].replaceAll('&quot;', '"')), fixture.expected.operations,
      'factor display cannot suppress operation results outside the selected preimage');
    if (fixture.value === 0 && h.factorization.hierarchy_ids) {
      const id = h.factorization.hierarchy_ids[fixture.factor];
      const linkTarget = {closest(selector) {
        return selector === '[data-factor-hierarchy]' ? {getAttribute() { return id; }} : null;
      }};
      elements['factor-panel'].fire('click', {target: linkTarget}); embeddedEvents++;
      assert.strictEqual(app.getState().id, id, 'factor tower link must open the independently certified factor hierarchy');
    }
    factorCases++;
  }
  for (const schematic of bundle.schematics) {
    elements['schematic-select'].value = schematic.id;
    elements['schematic-select'].fire('change'); embeddedEvents++;
    for (let n = Math.max(1, schematic.n0); n <= 12; n++) {
      elements['n-slider'].value = String(n);
      elements['n-slider'].fire('input'); embeddedEvents++;
      const fixture = oracle.cases.find(f => f.actions.length === 2 &&
        f.actions[0].type === 'schematic' && f.actions[0].id === schematic.id && f.actions[1].n === n);
      assert(fixture, `Python oracle lacks slider state ${schematic.id}, n=${n}`);
      equal(app.getState(), fixture.expected, 'actual slider handler must update semantic state');
      assert(elements['diagram'].innerHTML.includes('<svg'), 'slider must render the instantiated SVG');
      assert(elements['schematic-diagram'].innerHTML.includes('<svg'), 'finite symbolic template must remain displayed');
    }
  }
  const cubeRecord = bundle.schematics.find(s => s.kind === 'cube' &&
    s.parameters.dimension[0] === 1 && s.parameters.dimension[1] === 0);
  if (cubeRecord) {
    elements['schematic-select'].value = cubeRecord.id;
    elements['schematic-select'].fire('change'); embeddedEvents++;
    elements['n-slider'].value = '12';
    elements['n-slider'].fire('input'); embeddedEvents++;
    assert(elements['render-note'].innerHTML.includes('PARTIAL DRAWING'),
      'the default Q12 render must declare the omitted vertices and edges');
    elements['full-render'].checked = true;
    elements['full-render'].fire('change'); embeddedEvents++;
    assert.strictEqual((elements['diagram'].innerHTML.match(/data-instance-node=/g) || []).length, 4096,
      'actual full-render handler must draw all Q12 vertices');
    assert.strictEqual((elements['diagram'].innerHTML.match(/data-edge-source=/g) || []).length, 24576,
      'actual full-render handler must draw all Q12 edges');
    assert(elements['render-note'].innerHTML.includes('Complete instance drawing'),
      'the complete Q12 rendering must be distinguished from the capped rendering');
  }
  for (const hierarchy of bundle.hierarchies) {
    elements['hierarchy-select'].value = hierarchy.id;
    elements['hierarchy-select'].fire('change'); embeddedEvents++;
    let s = app.getState();
    assert.strictEqual(s.id, hierarchy.id, 'hierarchy selector must change the active hierarchy');
    if (hierarchy.refinement) {
      const ref = hierarchy.refinement;
      const lifted = ref.prefixes[ref.prefixes.length - 1];
      assert(elements['refinement-panel'].innerHTML.includes('data-lifted-endpoints="' + JSON.stringify(lifted) + '"'),
        'refinement must distinguish all concrete trace endpoints from target endpoints');
      assert(elements['refinement-panel'].innerHTML.includes('data-target-endpoints="' + JSON.stringify(ref.concrete_endpoints) + '"'),
        'spurious target reachability must use the checked target intersection');
    }
    while (s.level > 0) {
      const node = s.scope.reduce((best, item) =>
        hierarchy.levels[s.level].members[item].length > hierarchy.levels[s.level].members[best].length ? item : best, s.scope[0]);
      const target = {closest(selector) {
        return selector === '[data-zoom-node]' ? {getAttribute: () => String(node)} : null;
      }};
      const prior = plain(s);
      elements['diagram'].fire('click', {target}); embeddedEvents++;
      s = app.getState();
      assert.strictEqual(s.level, prior.level - 1, 'actual SVG click handler must descend one certified map');
      equal(s.scope, hierarchy.steps[s.level].map.flatMap((image, i) => image === node ? [i] : []),
        'clicked quotient index must display its exact preimage');
      if (hierarchy.kind === 'group' || hierarchy.kind === 'ring') {
        const actualCells = [...elements['diagram'].innerHTML.matchAll(/data-operation-cell="([\d,]+)"/g)]
          .map(m => m[1].split(',').map(Number));
        equal(actualCells, plain(s.operations.mul), 'the actual SVG must retain operation outputs outside a selected fiber');
      } else {
        const actualEndpoints = [...elements['diagram'].innerHTML.matchAll(/data-edge-source="(\d+)" data-edge-target="(\d+)"/g)]
          .map(m => [Number(m[1]), Number(m[2])]);
        equal(actualEndpoints, plain(s.edges.map(([a, , b]) => [a, b])),
          'the actual SVG must draw every internal relation edge, including every self-loop');
      }
    }
    while (app.getState().path.length) {
      const before = app.getState().level;
      elements['zoom-out'].fire('click'); embeddedEvents++;
      assert.strictEqual(app.getState().level, before + 1, 'actual zoom-out button must restore one parent scope');
    }
  }
  assert(!elements['app-error'].textContent, 'embedded application must not report a hidden runtime error');
}
console.log(JSON.stringify({ok: true, hand_checked_contracts: 'passed', oracle_cases: oracleCases,
  instance_cases: instanceCases, factor_cases: factorCases, embedded_events: embeddedEvents}));
