#!/usr/bin/env node
'use strict';
/** Execute the gallery's own JavaScript and check its native effects.
 * Uses Node's standard library and a minimal DOM adapter. This checks scripts,
 * data, and interaction state; it does not claim to test browser layout.
 * Run: node verify_gallery.cjs
 */
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const html = fs.readFileSync(path.join(__dirname, 'Q190-gallery.html'), 'utf8');
const scriptMatch = /<script>([\s\S]*?)<\/script>/.exec(html);
assert(scriptMatch, 'The gallery must have its embedded script.');

class Element {
  constructor(id, isSelect = false) {
    this.id = id;
    this.isSelect = isSelect;
    this.value = '';
    this._html = '';
    this.textContent = '';
    this.dataset = {};
    this.handlers = {};
  }
  set innerHTML(value) {
    this._html = String(value);
    if (this.isSelect) {
      const first = /<option(?:\s+value="([^"]*)")?[^>]*>([^<]*)<\/option>/.exec(this._html);
      this.value = first ? (first[1] === undefined ? first[2] : first[1]) : '';
    }
  }
  get innerHTML() { return this._html; }
  addEventListener(name, handler) { this.handlers[name] = handler; }
  querySelectorAll(selector) {
    if (selector !== 'button') throw new Error('Unexpected selector: ' + selector);
    return [...this._html.matchAll(/<button([^>]*)>/g)].map(match => {
      const button = new Element('generated-button');
      for (const attribute of match[1].matchAll(/data-([a-z]+)="([^"]*)"/g)) {
        button.dataset[attribute[1]] = attribute[2];
      }
      return button;
    });
  }
}

const elements = new Map();
for (const match of html.matchAll(/<select id="([^"]*)">([\s\S]*?)<\/select>/g)) {
  const element = new Element(match[1], true);
  element.innerHTML = match[2];
  elements.set(match[1], element);
}
for (const match of html.matchAll(/\bid="([^"]*)"/g)) {
  if (!elements.has(match[1])) elements.set(match[1], new Element(match[1]));
}
elements.get('prob').value = '0.5';
const context = vm.createContext({
  document: {getElementById: id => {
    assert(elements.has(id), 'Missing element: ' + id);
    return elements.get(id);
  }},
  console,
});
vm.runInContext(scriptMatch[1], context, {filename: 'Q190-gallery-inline.js'});

const results = vm.runInContext(`(() => {
  let checks=0;
  for (const c of DATA.cases) {
    for (const kind of ['task','audited']) {
      const d=c[kind];
      for(const seed of Object.keys(d.registration)) {
        for(const action of ['pigment','flood']) {
          const actual=selectedNames(d,seed,action);
          const expected=d.per_query[seed].returns[action];
          if(!same(actual,expected))throw new Error('Native return disagreement');
          const required=c.partition.find(block=>block.includes(seed));
          if(action===d.primary&&!same(actual,required))throw new Error('Primary failed');
          checks++;
        }
      }
    }
  }
  for(let i=0;i<DATA.cases.length;i++) {
    byId('source').value=String(i);refreshSeeds();
    const names=Object.keys(currentCase().task.registration);
    for(const seed of names) {
      byId('seed').value=seed;
      for(const kind of ['task','audited']) {
        for(const action of ['pigment','flood']) perform(kind,action);
      }
    }
  }
  for (const route of DATA.routes) {
    byId('routeStart').value=route.start;
    byId('routeBits').value=route.switches.join('');
    renderRoute();
    if(byId('routeSvg').innerHTML.includes('NaN'))throw new Error('Bad route coordinates');
    if(!byId('routeResult').innerHTML.includes(route.forbidden_terminal?'failed':'passed'))throw new Error('Route native status');
  }
  let seamChecks=0;
  for(const law of ['independent','locked'])for(const layout of ['joined','separated'])for(const seed of ['U','V'])for(const action of ['local','whole','both']) {
    byId('law').value=law;byId('separation').value=layout;byId('seamSeed').value=seed;seamAction=action;renderSeam();
    const selectedBoth=action==='both'||(action==='whole'&&layout==='joined');
    const correct=law==='locked'?selectedBoth:!selectedBoth;
    if(!byId('seamResult').innerHTML.includes(correct?'accepted':'rejected'))throw new Error('Edit native status');
    seamChecks++;
  }
  return {cases:DATA.cases.length,physicalReturnChecks:checks,routeChecks:DATA.routes.length,seamChecks,scriptAndInteractionState:'passed',browserLayoutTested:false};
})()`, context);
const result = JSON.parse(JSON.stringify(results));
fs.writeFileSync(path.join(__dirname, 'gallery-verification.json'), JSON.stringify(result, null, 2)+'\n');
console.log(JSON.stringify(result));
