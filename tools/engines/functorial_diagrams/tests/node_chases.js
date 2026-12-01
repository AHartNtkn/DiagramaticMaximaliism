#!/usr/bin/env node
'use strict';
/* Browser arithmetic and event-handler agreement with isolated-checker output.
 * Usage: node tests/node_chases.js explorer.html observation.json [...]
 * The DOM double supplies only browser storage/events; production arithmetic,
 * state transitions, SVG compilation, and displayed text execute unchanged.
 */
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const [htmlPath, ...observationPaths] = process.argv.slice(2);
assert.ok(htmlPath && observationPaths.length, 'Pass an HTML file and checker observations.');
const html = fs.readFileSync(htmlPath, 'utf8');
function script(id) {
  const found = html.match(new RegExp('<script\\b[^>]*\\bid="' + id + '"[^>]*>([\\s\\S]*?)<\\/script>', 'i'));
  assert.ok(found, 'Missing embedded script ' + id);
  return found[1];
}
const diagrams = JSON.parse(script('q77-data'));
assert.ok(Array.isArray(diagrams) && diagrams.length > 0, 'No embedded diagrams.');
assert.ok(!/<(?:script|link|img|iframe)\b[^>]*(?:src|href)\s*=\s*["'](?:https?:)?\/\//i.test(html), 'Explorer depends on a network resource.');

class Element {
  constructor(id) { this.id = id; this.value = ''; this.textContent = ''; this.innerHTML = ''; this.checked = false; this.disabled = false; this.hidden = false; this.listeners = {}; this.attributes = {}; this.dataset = {}; }
  addEventListener(type, fn) { (this.listeners[type] ||= []).push(fn); }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  removeAttribute(name) { delete this.attributes[name]; }
  dispatch(type = 'change') { for (const fn of this.listeners[type] || []) fn({target: this, preventDefault() {}}); }
}
const elements = new Map(Array.from(html.matchAll(/\bid="([^"]+)"/g), m => [m[1], new Element(m[1])]));
elements.get('q77-data').textContent = script('q77-data');
const document = {readyState: 'complete', getElementById(id) { assert.ok(elements.has(id), 'Runtime requested absent DOM element ' + id); return elements.get(id); }};
const context = vm.createContext({document, console});
vm.runInContext(script('q77-runtime'), context, {filename: 'embedded-explorer.js', timeout: 15000});
const Q = context.Q77;
assert.ok(Q && typeof Q.chase === 'function' && typeof Q.render === 'function', 'Runtime API unavailable.');
function plain(x) { return JSON.parse(JSON.stringify(x)); }
function exact(x) { return String(x); }
function vec(v) { return v.map(exact); }
function fmt(v) { return '[' + vec(v).join(', ') + ']'; }
function same(actual, expected, label) { assert.deepEqual(plain(actual), plain(expected), label); }
function control(id, value, type = 'change') { const el = elements.get(id); assert.ok(el, 'Missing control ' + id); el.value = String(value); el.dispatch(type); }
function xmlText(s) { return s.replace(/&(amp|lt|gt|quot|#39);/g, (_, v) => ({amp:'&',lt:'<',gt:'>',quot:'"','#39':"'"}[v])); }
function visibleArrowheads(svg, diagram) {
  const nodes = new Map(Array.from(svg.matchAll(/<rect x="([^"]+)" y="([^"]+)" width="130" height="35"[^>]*\/><text[^>]*>([^<]*)<\/text>/g), m => [xmlText(m[3]), [Number(m[1]), Number(m[2])]]));
  const paths = Array.from(svg.matchAll(/<path d="([^"]+)"[^>]*><title>([^<]*)<\/title><\/path>/g));
  assert.equal(paths.length, Object.keys(diagram.certificate.arrows).length, 'Every native arrow has a diagram path');
  for (const path of paths) {
    const title = xmlText(path[2]), id = Object.keys(diagram.certificate.arrows).find(k => title.startsWith(k + ': '));
    assert.ok(id, 'SVG arrow must identify its native map');
    const target = diagram.certificate.arrows[id].target, box = nodes.get(target), numbers = path[1].match(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/g).map(Number), x = numbers.at(-2), y = numbers.at(-1);
    assert.ok(box, 'SVG arrow target has a visible node');
    assert.ok(!(x > box[0] + 0.1 && x < box[0] + 129.9 && y > box[1] + 0.1 && y < box[1] + 34.9), 'Arrowhead is hidden beneath target label: ' + id);
  }
}
let pathCases = 0, mixtureCases = 0, fiberCases = 0, carryCases = 0, adjunctionCases = 0, eventCases = 0;

// Arithmetic failures caught here: floating-point rounding, truncated fractions,
// negative remainder, ignored source coordinates, and accepted invalid mixtures.
const modular = {spec: {objects: {a: {kind: 'abelian', labels: ['0','1','2','3','4'], zero: 0, moduli: [5]}}, arrows: {neg: {source: 'a', target: 'a'}, triple: {source: 'a', target: 'a'}}}, certificate: {objects: {a: {kind: 'abelian', dimension: 1, moduli: [5], points: [[0],[1],[2],[3],[4]]}}, arrows: {neg: {source: 'a', target: 'a', kind: 'modular', matrix: [[-1]], offset: [0]}, triple: {source: 'a', target: 'a', kind: 'modular', matrix: [[3]], offset: [0]}}}};
same(Q.chase(modular, 'a', ['triple'], 4), ['2'], 'Modular wraparound');
same(Q.chase(modular, 'a', ['neg'], {point: ['-6']}), ['1'], 'Negative modular coordinate');
same(Q.chase(modular, 'a', [], {point: ['-6']}), ['4'], 'Identity normalizes modular representative');
assert.throws(() => Q.chase(modular, 'a', ['neg'], {point: ['1/2']}), /integer|integral/i);
const affine = {spec: {objects: {a: {kind: 'polytope'}, b: {kind: 'polytope'}}, arrows: {f: {source: 'a', target: 'b'}}}, certificate: {objects: {a: {kind: 'polytope', dimension: 2, points: [[0,0],[1,0],[0,1]]}, b: {kind: 'polytope', dimension: 2, points: [[0,0],[1,0],[0,1]]}}, arrows: {f: {source: 'a', target: 'b', kind: 'affine', matrix: [['1/3','2/3'],['2/3','-1/3']], offset: ['1/7','2/7']}}}};
same(Q.chase(affine, 'a', ['f'], {weights: ['1/6','1/3','1/2']}), ['37/63','43/126'], 'Rational affine mixture');
same(Q.chase(affine, 'a', [], {point: ['9007199254740993/9007199254740992','-17/19']}), ['9007199254740993/9007199254740992','-17/19'], 'Exact integers beyond IEEE precision');
assert.throws(() => Q.chase(affine, 'a', [], {weights: ['1','1','0']}), /sum|one|1/i);
assert.throws(() => Q.chase(affine, 'a', [], {weights: ['-1','1','1']}), /nonnegative|negative/i);
assert.throws(() => Q.chase(affine, 'a', [], {weights: ['0.5','0','0.5']}), /rational|integer|fraction/i);
assert.throws(() => Q.chase(affine, 'b', ['f'], 0), /source|compos/i);
assert.throws(() => Q.chase(affine, 'a', ['missing'], 0), /arrow|unknown/i);

// An independent exact weighted sum turns checker-observed generating-point
// values into an affine-mixture oracle; no production fraction helper is used.
function gcd(a,b) { while (b) [a,b] = [b,a%b]; return a < 0n ? -a : a; }
function rat(s) { const p = String(s).split('/'); return [BigInt(p[0]), BigInt(p[1] || '1')]; }
function weighted(values, weights) {
  return values[0].map((_, j) => {
    let n = 0n, d = 1n;
    for (let i = 0; i < values.length; i++) { const [a,b] = rat(values[i][j]), [c,e] = rat(weights[i]); n = n*b*e + a*c*d; d *= b*e; const g = gcd(n,d); n /= g; d /= g; }
    return d === 1n ? String(n) : n + '/' + d;
  });
}
function parseObservationJson(source) {
  // Preserve JSON string tokens verbatim, and quote oversized integer tokens
  // before JSON.parse can round them. Checker observations contain no floats.
  return JSON.parse(source.replace(/"(?:\\.|[^"\\])*"|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/g, value => {
    if (value.startsWith('"') || /[.eE]/.test(value)) return value;
    const integer = BigInt(value);
    return integer < -9007199254740991n || integer > 9007199254740991n ? '"' + value + '"' : value;
  }));
}
same(parseObservationJson('{"big":9007199254740993,"negative":-9007199254740993,"text":"9007199254740993","small":7}'), {big:'9007199254740993', negative:'-9007199254740993', text:'9007199254740993', small:7}, 'Checker observation integers must retain their exact value');
const observations = observationPaths.flatMap(path => { const x = parseObservationJson(fs.readFileSync(path, 'utf8')); return Array.isArray(x) ? x : [x]; });
const byId = new Map(observations.map(x => [x.id, x]));
assert.equal(byId.size, observations.length, 'Duplicate observation identifiers.');
for (let di = 0; di < diagrams.length; di++) {
  const d = diagrams[di], s = d.spec, c = d.certificate, o = byId.get(s.id);
  assert.ok(o, 'No independent checker observation for ' + s.id);
  assert.equal(c.status, o.status, 'Displayed certificate status');
  control('diagram-select', di); eventCases++;
  assert.equal(elements.get('diagram-title').textContent, s.title);
  assert.ok(elements.get('diagram-status').textContent.includes(o.status));
  visibleArrowheads(elements.get('native-scene').innerHTML, d);
  for (const bound of c.dimensions || []) {
    const displayed = elements.get('additional-obligations').textContent.split('\n').find(line => line.startsWith(bound.id + ':'));
    assert.ok(displayed, 'Dimension claim must be displayed');
    if (bound.kind === 'affine_collision') assert.ok(displayed.includes('source dimension of ' + s.arrows[bound.arrow].source), 'Collision bound is a source-dimension bound');
    if (bound.kind === 'threshold_family') assert.ok(displayed.includes('joint dimension'), 'Threshold-family bound is a joint bound');
    if (c.status === 'obstructed') assert.ok(displayed.includes('underlying arrow diagram'), 'A bound on an obstructed input is about its underlying arrow diagram');
  }
  for (const object of Object.values(s.objects)) assert.ok(elements.get('native-scene').innerHTML.includes('data-kind="' + object.kind + '"'), 'Missing native world SVG');
  const equations = s.equations || [];
  assert.equal(o.paths.length, equations.length, 'Observation must cover every equation');
  for (let ei = 0; ei < equations.length; ei++) {
    const e = equations[ei], p = o.paths.find(v => v.id === e.id);
    assert.ok(p, 'Missing equation observation ' + e.id);
    assert.equal(p.results.length, c.objects[e.source].points.length);
    control('equation-select', ei); elements.get('mode-paths').dispatch('click'); eventCases += 2;
    for (const r of p.results) {
      same(Q.chase(d, e.source, e.left, r.index), vec(r.left), e.id + ' left point ' + r.index);
      same(Q.chase(d, e.source, e.right, r.index), vec(r.right), e.id + ' right point ' + r.index);
      control('source-index', r.index); eventCases++;
      assert.equal(elements.get('chase-left').textContent, fmt(r.left));
      assert.equal(elements.get('chase-right').textContent, fmt(r.right));
      assert.equal(Q.state.equal, r.equal, 'Event-driven chase equality');
      assert.ok(elements.get('chase-verdict').textContent.toLowerCase().includes(r.equal ? 'equal' : 'distinct'));
      pathCases++;
    }
    if (s.objects[e.source].kind === 'polytope') {
      const n = p.results.length, sum = n*(n+1)/2, weights = Array.from({length:n}, (_,i) => String(i+1) + '/' + sum);
      const wantLeft = weighted(p.results.map(r => r.left), weights), wantRight = weighted(p.results.map(r => r.right), weights);
      same(Q.chase(d, e.source, e.left, {weights}), wantLeft, 'Full-hull left chase');
      same(Q.chase(d, e.source, e.right, {weights}), wantRight, 'Full-hull right chase');
      elements.get('mixture-enable').checked = true; elements.get('mixture-enable').dispatch('change');
      control('mixture-weights', weights.join(', '), 'input'); eventCases += 2;
      assert.equal(elements.get('chase-left').textContent, fmt(wantLeft));
      assert.equal(elements.get('chase-right').textContent, fmt(wantRight));
      assert.ok(elements.get('native-scene').innerHTML.includes('data-highlight='), 'Mixture absent from SVG');
      control('mixture-weights', '-1, 1', 'input'); eventCases++;
      assert.ok(elements.get('chase-error').textContent.length > 0, 'Invalid mixture must report a visible error');
      elements.get('mixture-enable').checked = false; elements.get('mixture-enable').dispatch('change');
      mixtureCases++;
    }
  }
  for (let fi = 0; fi < (s.exact_sequences || []).length; fi++) {
    const e = s.exact_sequences[fi], ex = o.exact_sequences.find(v => v.id === e.id);
    assert.ok(ex, 'Missing exact-sequence observation');
    control('exact-select', fi); elements.get('mode-fibers').dispatch('click'); eventCases += 2;
    for (let q = 0; q < c.objects[e.quotient].points.length; q++) {
      const f = Q.fiber(d, e.id, q);
      same(f.indices, ex.fibers[q], 'Native fiber ' + e.id + ':' + q);
      same(f.kernel_indices, ex.kernel, 'Native zero fiber');
      same(f.image_indices, ex.image, 'Native inclusion image');
      assert.equal(f.split, ex.split, 'Native section existence');
      assert.equal(f.valid, ex.valid, 'Native exactness');
      control('quotient-select', q); eventCases++;
      same(Q.state.fiber.indices, ex.fibers[q], 'Selected fiber state');
      for (const i of ex.fibers[q]) assert.ok(elements.get('fiber-output').textContent.includes('index ' + i + ')  ' + fmt(c.objects[e.middle].points[i])), 'Displayed fiber point');
      if (!ex.fibers[q].length) assert.ok(elements.get('fiber-output').textContent.toLowerCase().includes('empty'));
      fiberCases++;
      if (ex.valid) for (let r = 0; r < c.objects[e.quotient].points.length; r++) {
        const carry = Q.twist(d, e.id, q, r);
        assert.equal(carry.kernel_index, ex.cocycle[q][r], 'Native transversal cocycle');
        control('carry-left', q); control('carry-right', r); eventCases += 2;
        assert.equal(Q.state.twist.kernel_index, ex.cocycle[q][r], 'Displayed cocycle state');
        assert.ok(elements.get('carry-output').textContent.includes(fmt(c.objects[e.kernel].points[ex.cocycle[q][r]])), 'Displayed cocycle vector');
        carryCases++;
      }
    }
    // The browser must recompute fibers even if an untrusted array is forged.
    const forged = plain(d); forged.certificate.exact_sequences.find(v => v.id === e.id).fibers = c.objects[e.quotient].points.map(() => []);
    same(Q.fiber(forged, e.id, 0).indices, ex.fibers[0], 'Fiber must not trust the certificate fiber array');
  }
  for (let ai = 0; ai < (s.adjunctions || []).length; ai++) {
    const a = s.adjunctions[ai], ao = o.adjunctions.find(v => v.id === a.id), l = s.arrows[a.left], r = s.arrows[a.right];
    assert.ok(ao, 'Missing adjunction observation');
    control('adj-select', ai); elements.get('mode-adjunctions').dispatch('click'); eventCases += 2;
    for (let x = 0; x < c.objects[l.source].points.length; x++) for (let y = 0; y < c.objects[l.target].points.length; y++) {
      const axy = Q.adjunction(d, a.id, x, y), ll = s.objects[l.target].leq[l.map[x]][y], rr = s.objects[l.source].leq[x][r.map[y]];
      assert.equal(axy.left_leq, ll); assert.equal(axy.right_leq, rr); assert.equal(axy.equivalent, ll === rr);
      assert.equal(axy.closure_index, ao.closure[x]); assert.equal(axy.interior_index, ao.interior[y]);
      same(axy.closure, vec(c.objects[l.source].points[ao.closure[x]]), 'Closure native coordinates');
      same(axy.interior, vec(c.objects[l.target].points[ao.interior[y]]), 'Interior native coordinates');
      same(axy.fixed_source, ao.fixed_source, 'Closure fixed points'); same(axy.fixed_target, ao.fixed_target, 'Interior fixed points');
      same(axy.image_right, ao.image_right, 'Right-adjoint image'); same(axy.image_left, ao.image_left, 'Left-adjoint image');
      control('adj-x', x); control('adj-y', y); eventCases += 2;
      assert.equal(elements.get('adj-left-truth').textContent, String(ll)); assert.equal(elements.get('adj-right-truth').textContent, String(rr));
      assert.equal(elements.get('closure-output').textContent, fmt(c.objects[l.source].points[ao.closure[x]]));
      assert.equal(elements.get('interior-output').textContent, fmt(c.objects[l.target].points[ao.interior[y]]));
      for (const i of ao.fixed_source) assert.ok(elements.get('fixed-source').textContent.includes('index ' + i + ')  ' + fmt(c.objects[l.source].points[i])));
      for (const i of ao.fixed_target) assert.ok(elements.get('fixed-target').textContent.includes('index ' + i + ')  ' + fmt(c.objects[l.target].points[i])));
      adjunctionCases++;
    }
  }
}
console.log(JSON.stringify({ok:true, diagrams:diagrams.length, path_cases:pathCases, mixture_cases:mixtureCases, fiber_cases:fiberCases, carry_cases:carryCases, adjunction_pairs:adjunctionCases, dom_events:eventCases, arithmetic_controls:12}));
