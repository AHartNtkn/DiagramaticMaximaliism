'use strict';
// Actual application handlers, executed with the documented DOM test double.
const {loadFigure} = require('./figure-event-check.js');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {api,document} = loadFigure();
const get = id => document.getElementById(id);
const point = node => {
  const xy=node.getAttribute('transform').match(/translate\(([-.0-9]+) ([-.0-9]+)\)/);
  return {clientX:Number(xy[1]),clientY:Number(xy[2])};
};
const plain=x=>JSON.parse(JSON.stringify(x));
function requirements(ids) {
  for (const id of ids) document.querySelectorAll(`[data-required="${id}"]`)[0].checked=true;
  get('apply-constraints').fire('click');
}
function drop(edge) {
  const target=get('cycle-svg').querySelector(`[data-slot="${edge}"]`);
  const gap=get('gap-handle');
  gap.fire('pointerdown',point(gap));
  get('cycle-svg').fire('pointermove',point(target));
  get('cycle-svg').fire('pointerup',point(target));
}
requirements(['AB','CD','DE']);
assert.deepEqual(plain(api.getChart().eligibleRemovals),['BC']);
get('cycle-svg').querySelector('[data-slot="AB"]').fire('click');
assert.equal(api.getState().mask,15);
drop('BC');
assert.equal(api.getState().mask,141);
assert.equal(api.getState().valid,true);
const unique=api.getState();

get('reset').fire('click');
requirements(['AB','BC','CD','DE']);
assert.equal(api.getChart().status,'blocked');
assert.equal(api.getChart().candidateMasks.length,0);
for(const edge of ['AB','BC','CD','DE'])
  get('cycle-svg').querySelector(`[data-slot="${edge}"]`).fire('click');
assert.equal(api.getState().mask,15);
const blocked=api.getChart();

get('reset').fire('click');
get('state-input').value='AC BC BD CE';
get('import-state').fire('click');
assert.equal(api.getState().mask,114);
get('native-svg').querySelector('[data-native-edge="AE"]').fire('click');
assert.deepEqual(plain(api.getChart().cycleVertices),['A','C','E']);
assert.deepEqual(plain(api.getChart().eligibleRemovals).sort(),['AC','CE']);
drop('AC');
assert.equal(api.getState().mask,226);
assert.deepEqual(plain(api.getState().degree),{A:1,B:2,C:2,D:1,E:2});
const triangle=api.getState();

get('native-svg').querySelector('[data-native-edge="AB"]').fire('click');
const secondChart=api.getChart();
const before=api.getState().mask;
get('gap-handle').fire('pointerdown',point(get('gap-handle')));
get('cycle-svg').fire('pointercancel');
assert.equal(api.getState().mask,before);
const nextRemoval=secondChart.eligibleRemovals[0];
drop(nextRemoval);
assert.equal(api.getState().valid,true);
assert.notEqual(api.getState().mask,before);
const report={status:'PASS',kind:'Actual handlers with DOM test double; not browser rendering',
  frozen_variant_1:{required:['AB','CD','DE'],only_removal:'BC',result:plain(unique.edges)},
  frozen_variant_2:{required:['AB','BC','CD','DE'],status:blocked.status,unchanged_mask:15},
  frozen_variant_3:{start:['AC','BC','BD','CE'],cycle:['A','C','E'],removals:['AC','CE'],chosen:'AC',result:plain(triangle.edges)},
  second_gesture_after_triangle:{added:'AB',removed:nextRemoval,result:plain(api.getState().edges)},
  cancellation_preserves_native_state:true};
fs.writeFileSync(path.join(__dirname,'variant-verification.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report,null,2));
