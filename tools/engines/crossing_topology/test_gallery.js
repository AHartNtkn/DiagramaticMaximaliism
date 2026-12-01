#!/usr/bin/env node
'use strict';
/**
 * Reproduce the Q63 gallery's 185 DOM/exact-data checks with Node alone.
 *
 *   node test_gallery.js
 *   node test_gallery.js --html gallery.html --svg-dir gallery-svg-qa
 *
 * The default input is gallery.html beside this script. No files are written
 * unless --svg-dir is supplied. This purpose-built DOM executes the gallery's
 * actual inline JavaScript. It does not implement a browser layout engine,
 * CSS geometry, native keyboard dispatch, or browser accessibility behavior.
 */
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');

let htmlPath = path.join(__dirname, 'gallery.html');
let svgDirectory = null;
for (let i = 2; i < process.argv.length; i++) {
  const arg = process.argv[i];
  if (arg === '--help' || arg === '-h') {
    console.log('Usage: node test_gallery.js [--html FILE] [--svg-dir DIRECTORY]');
    process.exit(0);
  }
  if (arg !== '--html' && arg !== '--svg-dir') throw new Error('Unknown argument: ' + arg);
  if (i + 1 >= process.argv.length) throw new Error('Missing value for ' + arg);
  const value = path.resolve(process.argv[++i]);
  if (arg === '--html') htmlPath = value;
  else svgDirectory = value;
}

const inputHTML = fs.readFileSync(htmlPath, 'utf8');
const ids = new Map();
const escapeXML = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const namedEntities = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: '\u00a0' };
function decodeEntities(value) {
  return value.replace(/&(#x[0-9a-f]+|#\d+|amp|lt|gt|quot|apos|nbsp);/gi, (_, entity) => {
    if (entity[0] === '#') return String.fromCodePoint(entity[1].toLowerCase() === 'x' ? parseInt(entity.slice(2), 16) : parseInt(entity.slice(1), 10));
    return namedEntities[entity.toLowerCase()];
  });
}

class Element {
  constructor(tag, attributes = {}, text = '') {
    this.tag = tag;
    this.attrs = { ...attributes };
    this.children = [];
    this.listeners = {};
    this._text = text;
    this._html = null;
    this._value = null;
    this.checked = 'checked' in attributes;
    this.disabled = 'disabled' in attributes;
    this.hidden = 'hidden' in attributes;
    this.dataset = Object.fromEntries(Object.entries(attributes).filter(([key]) => key.startsWith('data-')).map(([key, value]) => [key.slice(5), value]));
    if (attributes.id) ids.set(attributes.id, this);
    this.classList = { add: value => { this.attrs.class = (this.attrs.class ? this.attrs.class + ' ' : '') + value; } };
  }
  setAttribute(key, value) { this.attrs[key] = String(value); if (key === 'id') ids.set(String(value), this); }
  appendChild(child) { this.children.push(child); return child; }
  replaceChildren(...children) { this.children = children; this._text = ''; this._html = null; }
  addEventListener(kind, callback) { (this.listeners[kind] ||= []).push(callback); }
  fire(kind) { for (const callback of this.listeners[kind] || []) callback({ target: this, key: '', preventDefault() {} }); }
  set className(value) { this.attrs.class = value; }
  get className() { return this.attrs.class || ''; }
  set value(value) { this._value = String(value); }
  get value() {
    if (this._value !== null) return this._value;
    if (this.tag === 'select') return this.children.find(child => 'selected' in child.attrs)?.value ?? this.children[0]?.value ?? '';
    return this.attrs.value || '';
  }
  set textContent(value) { this._text = String(value); this.children = []; this._html = null; }
  get textContent() { return this._text + this.children.map(child => child.textContent).join(''); }
  set innerHTML(value) { this._html = value; this.children = []; this._text = ''; }
  get innerHTML() { return this._html ?? this.children.map(child => child.xml()).join(''); }
  focus() {}
  click() { this.fire('click'); }
  xml() {
    return '<' + this.tag + Object.entries(this.attrs).map(([key, value]) => ' ' + key + '="' + escapeXML(value) + '"').join('') + '>' + escapeXML(this._text) + (this._html ?? this.children.map(child => child.xml()).join('')) + '</' + this.tag + '>';
  }
}

// Only the static markup is parsed. Script/style bodies are raw text, so their
// operators and CSS selectors must not be interpreted as HTML start tags.
const rawBodies = [];
const staticHTML = inputHTML.replace(/<(script|style)\b([^>]*)>([\s\S]*?)<\/\1\s*>/gi, (_, tag, attributes, body) => {
  const index = rawBodies.push(body) - 1;
  return '<' + tag + attributes + '>Q63_RAW_' + index + '</' + tag + '>';
});
const root = new Element('document');
const stack = [root];
const voidTags = new Set(['area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr']);
const attributePattern = /([^\s=<>\/]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g;
for (const token of staticHTML.match(/<!--[\s\S]*?-->|<![^>]*>|<\/?[A-Za-z][^>]*>|[^<]+/g) || []) {
  if (token.startsWith('<!')) continue;
  if (token.startsWith('</')) {
    const tag = token.match(/^<\/\s*([^\s>]+)/)[1].toLowerCase();
    let position = stack.length - 1;
    while (position > 0 && stack[position].tag !== tag) position--;
    if (position > 0) stack.length = position;
  } else if (token[0] === '<') {
    const match = token.match(/^<([A-Za-z][^\s/>]*)([\s\S]*?)\/?\s*>$/);
    if (!match) throw new Error('Cannot parse static tag: ' + token);
    const tag = match[1].toLowerCase();
    const attributes = {};
    attributePattern.lastIndex = 0;
    for (let item; (item = attributePattern.exec(match[2]));) attributes[item[1]] = decodeEntities(item[2] ?? item[3] ?? item[4] ?? '');
    const element = new Element(tag, attributes);
    stack[stack.length - 1].appendChild(element);
    if (!voidTags.has(tag) && !token.endsWith('/>')) stack.push(element);
  } else {
    stack[stack.length - 1]._text += decodeEntities(token.replace(/Q63_RAW_(\d+)/g, (_, index) => rawBodies[Number(index)]));
  }
}

const document = {
  getElementById(id) { if (!ids.has(id)) throw new Error('Missing static element: ' + id); return ids.get(id); },
  createElement(tag) { return new Element(tag); },
  createElementNS(namespace, tag) { return new Element(tag); },
  querySelectorAll(selector) {
    assert.equal(selector, '[data-tab]', 'The minimal DOM must explicitly support every requested selector');
    return [...ids.values()].filter(element => 'tab' in element.dataset);
  },
};
const inlineScript = inputHTML.match(/<script>([\s\S]*?)<\/script>/);
assert(inlineScript, 'Missing executable inline gallery script');
const context = vm.createContext({ document, window: {}, setTimeout, URL, Blob, console });
vm.runInContext(inlineScript[1], context, { filename: path.basename(htmlPath) + ':inline', timeout: 10000 });
const gallery = context.window.Q63Gallery;
assert(gallery, 'The gallery must expose its tested functions');
const $ = id => document.getElementById(id);
const plain = value => JSON.parse(JSON.stringify(value));
const same = (left, right) => JSON.stringify(left) === JSON.stringify(right);
function select(id, value) { $(id).value = value; $(id).fire('change'); }
function checkBox(id, value) { $(id).checked = value; $(id).fire('change'); }
function svg(id) { const found = $(id).children.find(child => child.tag === 'svg'); assert(found, 'Missing rendered SVG in ' + id); return found; }
function exactBraid() { return JSON.parse($('braid-exact').textContent); }
function saveSVG(id, name) {
  const element = svg(id);
  if (!svgDirectory) return;
  fs.mkdirSync(svgDirectory, { recursive: true });
  element.attrs.xmlns = 'http://www.w3.org/2000/svg';
  const style = '<style>.svg-label{font-family:DejaVu Sans;fill:#162b3c;paint-order:stroke;stroke:white;stroke-width:3px;stroke-linejoin:round}.svg-small{font-size:11px}.svg-tiny{font-size:9px}.svg-muted{fill:#5c6c76}text{font-family:DejaVu Sans}</style>';
  fs.writeFileSync(path.join(svgDirectory, name + '.svg'), element.xml().replace('>', '>' + style));
}

let checks = 0;
function check(condition, message) { assert(condition, message); checks++; }

// 30 checks: exact stored actions, endpoint permutations, and shortest witnesses.
for (const braid of gallery.data.braids.examples) {
  check(same(gallery.artin(braid.n, braid.word), braid.artin_images), braid.id + ': stored Artin action');
  check(same(gallery.permutation(braid.n, braid.word), braid.permutation_bottom_labels), braid.id + ': stored permutation');
  check(same(gallery.artin(braid.n, braid.crossing_bounds.upper_witness), braid.artin_images), braid.id + ': shortest witness action');
}

// 75 checks: each edge has two polygon-side copies, plus five Euler identities.
for (const graph of gallery.data.graphs.certificates) {
  const faces = gallery.data.derived.faces[graph.id];
  const sides = new Map();
  for (const face of faces) for (const [u, v] of face) {
    const key = [u, v].sort((a, b) => a - b).join(',');
    sides.set(key, (sides.get(key) || 0) + 1);
  }
  for (const edge of graph.edges) check(sides.get(edge.join(',')) === 2, graph.id + ': paired sides for edge ' + edge.join(','));
  check(graph.n - graph.edges.length + faces.length === 2 - 2 * graph.surface.genus, graph.id + ': Euler characteristic');
}

// 12 checks: all four geometric layouts, point highlighting, block highlighting.
for (let i = 0; i < 4; i++) {
  select('incidence-layout', i);
  check(!!svg('incidence-drawing') && gallery.state.layout === i, 'Fano layout ' + i + ': rendered');
  saveSVG('incidence-drawing', 'fano_' + i);
  select('incidence-point', 'A');
  check(gallery.state.point === 'A' && gallery.state.block === '', 'Fano layout ' + i + ': point selection');
  select('incidence-block', 'DEF');
  check(gallery.state.block === 'DEF' && gallery.state.point === '', 'Fano layout ' + i + ': block selection');
  select('incidence-block', '');
}
select('incidence-layout', 2);
saveSVG('incidence-right', 'heawood_atlas');
select('incidence-edge', '0');
saveSVG('incidence-right', 'heawood_pair');
select('incidence-edge', '');

// Six checks: the other incidence subjects render both views.
for (let i = 1; i < 4; i++) {
  select('incidence-subject', i);
  check(!!svg('incidence-drawing') && gallery.state.incidence === i, 'Incidence subject ' + i + ': left view');
  check(!!svg('incidence-right') && $('incidence-right-title').textContent === 'Point × block incidence matrix', 'Incidence subject ' + i + ': matrix');
  saveSVG('incidence-drawing', 'incidence_' + i);
  saveSVG('incidence-right', 'matrix_' + i);
}
select('incidence-subject', 0);

// 15 checks: each graph renders both views and its pairing controls update state.
for (let i = 0; i < 5; i++) {
  select('graph-subject', i);
  check(!!svg('graph-plane') && gallery.state.graph === i, 'Graph ' + i + ': rational plane view');
  check(!!svg('graph-surface'), 'Graph ' + i + ': surface atlas');
  saveSVG('graph-plane', 'graph_' + i);
  saveSVG('graph-surface', 'surface_' + i);
  select('graph-edge', '0');
  select('graph-face', '0');
  const selected = gallery.state.gEdge === '0' && gallery.state.gFace === '0';
  $('graph-clear').click();
  check(selected && gallery.state.gEdge === '' && gallery.state.gFace === '' && gallery.state.gVertex === '', 'Graph ' + i + ': pair, face, and clear controls');
}
select('graph-subject', 0);
checkBox('graph-incidental', true);
saveSVG('graph-plane', 'k4_incidental');

// 47 checks: nine editable words × three edit states, ten shortest-word toggles.
for (let i = 0; i < 10; i++) {
  select('braid-subject', i);
  const braid = gallery.data.braids.examples[i];
  if (i) {
    select('braid-edit', 'flip');
    let record = exactBraid();
    check(!record.braid_unchanged && record.permutation_unchanged, braid.id + ': reverse one sign');
    select('braid-edit', 'delete');
    record = exactBraid();
    check(record.displayed_word.length === braid.word.length - 1 && !record.permutation_unchanged, braid.id + ': delete one letter');
    select('braid-edit', 'none');
    record = exactBraid();
    check(record.braid_unchanged && record.permutation_unchanged && same(record.displayed_word, braid.word), braid.id + ': restore original');
  }
  checkBox('braid-shortest', true);
  check(same(exactBraid().displayed_word, braid.crossing_bounds.upper_witness), braid.id + ': show shortest witness');
  checkBox('braid-shortest', false);
  check(same(exactBraid().displayed_word, braid.word), braid.id + ': show original witness');
}
select('braid-subject', 1);
saveSVG('braid-signed', 'braid_positive');
saveSVG('braid-permutation', 'permutation_positive');
select('braid-edit', 'flip');
saveSVG('braid-signed', 'braid_negative');
select('braid-subject', 6);
saveSVG('braid-signed', 'braid_commutator');
saveSVG('braid-permutation', 'permutation_commutator');

assert.equal(checks, 185, 'The documented check inventory must remain stable');
console.log(JSON.stringify({
  status: 'PASS',
  checks,
  html: path.resolve(htmlPath),
  svg_directory: svgDirectory,
  scope: 'Minimal DOM execution and exact integer/discrete checks; not browser layout verification',
}, null, 2));
