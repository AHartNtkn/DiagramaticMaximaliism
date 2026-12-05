'use strict';

// This is an exact event-handler check with a small DOM test double.
// It is not a browser renderer, layout engine, pointer device, or usability test.
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');

function loadFigure(filename = path.join(__dirname, 'figure.html')) {
  const html = fs.readFileSync(filename, 'utf8');
  const registry = new Map();
  class Element {
    constructor(tag) {
      this.tag = tag; this.attributes = {}; this.children = [];
      this.listeners = {}; this.style = {}; this.dataset = {};
      this.value = ''; this.checked = false; this.disabled = false;
      this.classList = {toggle: (name, on) => {
        const parts = new Set((this.attributes.class || '').split(/\s+/).filter(Boolean));
        if (on) parts.add(name); else parts.delete(name);
        this.attributes.class = [...parts].join(' ');
      }};
    }
    setAttribute(k, v) {
      this.attributes[k] = String(v);
      if (k === 'id') registry.set(String(v), this);
      if (k.startsWith('data-')) this.dataset[k.slice(5).replace(/-([a-z])/g, (_, c) => c.toUpperCase())] = String(v);
    }
    getAttribute(k) { return this.attributes[k] ?? null; }
    append(...values) { this.children.push(...values); }
    replaceChildren(...values) { this.children = [...values]; }
    addEventListener(type, fn) { (this.listeners[type] ??= []).push(fn); }
    fire(type, fields = {}) {
      const event = {pointerId: 1, clientX: 0, clientY: 0, preventDefault() {}, ...fields};
      for (const fn of this.listeners[type] || []) fn(event);
    }
    setPointerCapture() {}
    releasePointerCapture() {}
    getScreenCTM() { return {inverse: () => ({})}; }
    createSVGPoint() { return {x: 0, y: 0, matrixTransform() { return {x: this.x, y: this.y}; }}; }
    focus() { this.fire('focus'); }
    set textContent(value) { this.children = [String(value)]; }
    get textContent() { return this.children.map(c => typeof c === 'string' ? c : c.textContent).join(''); }
    set className(value) { this.attributes.class = value; }
    get className() { return this.attributes.class || ''; }
    set innerHTML(value) {
      this.children = [String(value)];
      // The application builds restriction checkboxes as HTML strings.
      // Parse only those input tags so their actual click callbacks can run.
      for (const match of String(value).matchAll(/<input\b([^>]+)>/g)) {
        const child = new Element('input');
        for (const attr of match[1].matchAll(/([\w-]+)="([^"]*)"/g)) child.setAttribute(attr[1], attr[2]);
        child.checked = /\bchecked\b/.test(match[1]);
        this.children.push(child);
      }
    }
    get innerHTML() { return this.textContent; }
    querySelectorAll(selector) {
      const found = [];
      const match = node => {
        if (selector === 'button') return node.tag === 'button';
        const q = selector.match(/^\[([^=\]]+)(?:="([^"]*)")?\](:checked)?$/);
        return q && Object.hasOwn(node.attributes, q[1]) && (q[2] === undefined || node.attributes[q[1]] === q[2]) && (!q[3] || node.checked);
      };
      const visit = node => {for (const child of node.children) if (child instanceof Element) {if (match(child)) found.push(child);visit(child);}};
      visit(this); return found;
    }
    querySelector(selector) { return this.querySelectorAll(selector)[0] || null; }
  }
  const initial = html.split('<script>')[0];
  for (const match of initial.matchAll(/<([a-z][a-z0-9-]*)[^>]*\bid="([^"]+)"[^>]*>/gi)) {
    const node = new Element(match[1]); node.setAttribute('id', match[2]);
  }
  const document = {
    getElementById: id => registry.get(id) || null,
    createElementNS: (_ns, name) => new Element(name),
    createElement: name => new Element(name),
    createTextNode: value => String(value),
    querySelectorAll: selector => [...registry.values()].flatMap(node => node.querySelectorAll(selector))
  };
  const context = {document, window: {}, console}; vm.createContext(context);
  const source = html.match(/<script>([\s\S]*?)<\/script>/)[1];
  vm.runInContext(source, context, {filename});
  return {api: context.window.Q188, document, registry};
}

function check() {
  const {api, document} = loadFigure();
  const get = id => document.getElementById(id);
  const point = node => { const parts = node.getAttribute('transform').match(/translate\(([-.0-9]+) ([-.0-9]+)\)/); return {clientX: Number(parts[1]), clientY: Number(parts[2])}; };
  assert.equal(api.getState().mask, 15);
  assert.equal(api.enumerate().length, 45);
  assert.deepEqual([...api.getChart().eligibleRemovals].sort(), ['AB','BC','CD','DE']);
  const target = get('cycle-svg').querySelector('[data-slot="BC"]');
  target.fire('mouseenter');
  assert.match(get('preview').textContent, /add AE, remove BC/);
  const gap = get('gap-handle');
  gap.fire('pointerdown', point(gap));
  get('cycle-svg').fire('pointermove', point(target));
  assert.equal(api.getState().mask, 15, 'Pointer movement must not mutate the native state.');
  get('cycle-svg').fire('pointerup', point(target));
  assert.equal(api.getState().mask, 141);
  assert.equal(get('state-readback').textContent, 'T = {AB, CD, DE, AE}');
  assert.equal(api.getChart(), null);
  assert.equal(api.getState().valid, true);
  get('undo').fire('click');
  assert.equal(api.getState().mask, 15);
  get('reset').fire('click');
  get('gap-handle').fire('pointerdown', point(get('gap-handle')));
  get('cycle-svg').fire('pointermove', {clientX: 0, clientY: 0});
  get('cycle-svg').fire('pointerup', {clientX: 0, clientY: 0});
  assert.equal(api.getState().mask, 15, 'An off-target drop must cancel.');
  assert.match(get('status').textContent, /Drop cancelled/);
  get('choice-list').querySelector('[data-remove="AB"]').fire('keydown', {key:'Enter'});
  assert.equal(api.getState().mask, 15, 'HTML buttons rely on browser activation; the DOM double does not synthesize clicks.');
  get('choice-list').querySelector('[data-remove="AB"]').fire('click');
  assert.equal(api.getState().mask, 142);
  api.reset();
  get('cycle-svg').querySelector('[data-slot="DE"]').fire('keydown', {key: 'Enter'});
  assert.equal(api.getState().mask, 135, 'Explicit SVG keyboard handler must commit.');
  api.reset();
  const oldVersion = api.getState().version;
  assert.equal(api.setConstraints(['AB'], []).ok, true);
  assert.equal(api.commitRemoval('BC', oldVersion).ok, false);
  assert.equal(api.commitRemoval('AB').ok, false);
  assert.equal(api.getState().mask, 15);
  const badInputs = [true, -1, 0.5, 256, ['AB','AB','CD','DE'], ['AB','BC','CD','ZZ']];
  for (const input of badInputs) assert.equal(api.setState(input).ok, false);
  assert.equal(api.setConstraints(['AB','AB'], []).ok, false);
  assert.equal(api.setConstraints(['AB'], ['AB']).ok, false);
  assert.equal(api.setConstraints([], ['AB']).ok, false);
  assert.equal(api.getState().mask, 15);
  console.log(JSON.stringify({status:'passed',kind:'DOM test double; not a browser test',checks:['initial rendering callbacks','preview before commit','drag preserves native state until drop','eligible drop','off-target cancellation','native readback','undo','click activation','SVG keyboard activation','stale version rejection','restriction guard','malformed input rejection'],nativeTrees:api.enumerate().length},null,2));
}

if (require.main === module) check();
module.exports = {loadFigure};
