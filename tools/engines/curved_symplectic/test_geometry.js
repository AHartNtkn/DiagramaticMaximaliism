#!/usr/bin/env node
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

// A small event-capable DOM for exercising the same embedded script as a browser.
class Element {
  constructor(tag, id = '') {
    this.tagName = tag;
    this.id = id;
    this.children = [];
    this.listeners = new Map();
    this.attributes = {};
    this.value = '';
    this.content = '';
    this.disabled = false;
    this.hidden = false;
  }
  set textContent(value) { this.children = []; this.content = String(value); }
  get textContent() { return this.content + this.children.map(n => n.textContent).join(''); }
  setAttribute(key, value) { this.attributes[key] = String(value); }
  getAttribute(key) { return this.attributes[key]; }
  appendChild(node) {
    this.children.push(node);
    if (this.tagName === 'select' && this.children.length === 1) this.value = node.value;
    return node;
  }
  replaceChildren(...nodes) { this.textContent = ''; nodes.forEach(n => this.appendChild(n)); }
  addEventListener(name, fn) {
    if (!this.listeners.has(name)) this.listeners.set(name, []);
    this.listeners.get(name).push(fn);
  }
  fire(name) {
    if (this.disabled && name === 'click') return;
    for (const fn of this.listeners.get(name) || []) fn({target:this, type:name});
  }
}
const html = fs.readFileSync(process.argv[2] || 'explorer.html', 'utf8');
const nodes = new Map();
for (const match of html.matchAll(/<([a-z][a-z0-9]*)\b[^>]*?\bid="([^"]+)"[^>]*>/gi)) {
  assert.ok(!nodes.has(match[2]), 'duplicate HTML id ' + match[2]);
  nodes.set(match[2], new Element(match[1], match[2]));
}
const get = id => { assert.ok(nodes.has(id), 'missing #' + id); return nodes.get(id); };
const document = {
  getElementById: get,
  createElement: tag => new Element(tag),
  createElementNS: (_, tag) => new Element(tag)
};
const sandbox = vm.createContext({document, console});
const data = html.match(/<script type="application\/json" id="source-data">([\s\S]*?)<\/script>/);
assert.ok(data, 'embedded certificates');
get('source-data').textContent = data[1];
const certs = JSON.parse(data[1]);
const withoutData=html.replace(data[1],'');
assert.doesNotMatch(withoutData.replaceAll('http://www.w3.org/2000/svg',''),/https?:\/\//i,'offline URLs');
const program = html.match(/<script id="explorer-code">([\s\S]*?)<\/script>/);
assert.ok(program, 'embedded program');
vm.runInContext(program[1], sandbox, {filename:'explorer.inline.js'});
const Q = sandbox.Q84;
assert.ok(Q && typeof Q.mesh === 'function' && typeof Q.map === 'function');
const same = (got, want, message) => assert.deepEqual(JSON.parse(JSON.stringify(got)), want, message);
const choose = (id, value) => { get(id).value = String(value); get(id).fire('change'); };
const click = id => get(id).fire('click');
const shown = (id, exact) => assert.equal(get(id).textContent, String(exact), id);
const drawing = (id, tag) => {
  const visit = n => n.tagName === tag || n.children.some(visit);
  assert.ok(visit(get(id)), id + ' has ' + tag);
};
const children = (id,tag) => get(id).children.filter(n=>n.tagName===tag);
function tab(id) {
  click('tab-'+id);
  for(const name of ['metric','phase','form']) {
    assert.equal(get('view-'+name).hidden,name!==id);
    assert.equal(get('tab-'+name).getAttribute('aria-pressed'),String(name===id));
  }
}
function checkArrow(prefix) {
  const [n,d='1']=prefix.split('/');
  const theta=Math.PI*Number(n)/Number(d);
  const tip=children('transport','polygon').at(-1).getAttribute('points').split(' ')[0].split(',').map(Number);
  const center=children('transport','circle')[0];
  const x=tip[0]-Number(center.getAttribute('cx')), y=Number(center.getAttribute('cy'))-tip[1];
  const norm=Math.hypot(x,y);
  assert.ok(Math.abs(x/norm-Math.cos(theta))<1e-10 && Math.abs(y/norm-Math.sin(theta))<1e-10,
    'arrow direction agrees with exact prefix '+prefix);
}
const tally = {datasets:0, meshes:0, stars:0, crossings:0, loops:0, maps2:0, polygons:0, maps4:0, pairs:0};
for (const [ci, cert] of certs.entries()) {
  choose('dataset', ci);
  tally.datasets++;
  for (const [mi, source] of cert.source.meshes.entries()) {
    tab('metric');
    choose('mesh', mi);
    const result = Q.mesh(source), witness = cert.meshes[mi];
    for (const key of ['counts','chi','closed','vertices','gauss_bonnet']) same(result[key], witness[key], source.id+' '+key);
    for (const [vi, v] of witness.vertices.entries()) {
      choose('vertex', vi);
      shown('angle', v.angle_sum); shown('defect',v.defect);
      shown('slit', v.slit ?? '—'); shown('overlap',v.overlap ?? '—');
      const range = get('unfold');
      range.value = '1'; range.fire('input'); shown('fan-count',1); assert.equal(children('fan','polygon').length,1);
      range.value = String(range.max); range.fire('input'); shown('fan-count',range.max);
      drawing('fan','polygon');
      assert.equal(children('fan','polygon').length,Number(range.max));
      assert.equal(children('fan','polyline').length,Number(!v.boundary&&!v.flat));
      
      const records = new Map(source.faces.map(f=>[f.id,f]));
      let previous=null, counter=0, first=null;
      for (const node of children('fan','polygon')) {
        const fid=node.children[0].textContent.split(' · ')[0], f=records.get(fid), i=f.vertices.indexOf(v.id);
        assert.ok(i>=0);
        const pts=node.getAttribute('points').split(' ').map(word=>word.split(',').map(Number));
        assert.equal(pts.length,f.vertices.length);
        const [O,A]=pts,B=pts.at(-1), ax=A[0]-O[0],ay=O[1]-A[1],bx=B[0]-O[0],by=O[1]-B[1];
        if(previous) assert.ok(Math.hypot(previous[0]-A[0],previous[1]-A[1])<1e-7);
        previous=B; first ||= A;
        const r = t=>{const [n,d='1']=t.split('/');return Math.PI*Number(n)/Number(d)};
        const alpha = Math.atan2(ax*by-ay*bx,ax*bx+ay*by);
        assert.ok(Math.abs(alpha-r(f.angles[i]))<1e-8);
        const ratio = Math.hypot(bx,by)/Math.hypot(ax,ay);
        const expected=f.vertices.length===4 ? 1 : Math.sin(r(f.angles[(i+1)%3]))/Math.sin(r(f.angles[(i+2)%3]));
        assert.ok(Math.abs(ratio/expected-1)<1e-8);
        if(f.vertices.length===4)assert.ok(Math.hypot(pts[2][0]-(A[0]+B[0]-O[0]),pts[2][1]-(A[1]+B[1]-O[1]))<1e-8);
        counter++;
      }
      if(v.flat && !v.boundary)assert.ok(Math.hypot(first[0]-previous[0],first[1]-previous[1])<1e-7);
      assert.equal(counter,source.faces.filter(f=>f.vertices.includes(v.id)).length);
      tally.stars++;
    }
    tally.meshes++;
    for (const [li, loop] of witness.loops.entries()) {
      choose('loop', li);
      const actual = result.loops[li];
      for (const key of ['faces','crossings','prefix_turns','holonomy','enclosed_vertices','curvature_sum','disk','nonzero_homology']) same(actual[key],loop[key],source.id+' '+loop.id+' '+key);
      shown('holonomy', loop.holonomy);
      for (let i=0;i<loop.faces.length;i++) {
        if(i) click('next-crossing');
        shown('current-face', loop.faces[i]); shown('prefix',loop.prefix_turns[i]);
        drawing('transport','line'); checkArrow(loop.prefix_turns[i]);
      }
      assert.ok(get('next-crossing').disabled);
      click('prev-crossing'); shown('prefix', loop.prefix_turns.at(-2));
      click('reset-crossing'); shown('prefix','0');
      tally.crossings += loop.crossings.length; tally.loops++;
    }
  }
  for (const [mi, source] of cert.source.maps.entries()) {
    const witness = cert.maps[mi], result = Q.map(source);
    same(result, witness,source.id);
    const peers = cert.source.maps.filter(m => m.dimension === source.dimension);
    if(source.dimension === 2) {
      tab('phase'); choose('map2', peers.indexOf(source));
      for (const [i, area] of witness.areas.entries()) {
        if(i) click('next-iterate');
        shown('iteration',i); shown('area',area); shown('map2-det',witness.determinant);
        drawing('phase','polygon');
        const displayed=children('phase','polygon');
        assert.equal(displayed.length,source.target?3:2);
        const points=displayed.at(-2).getAttribute('points').split(' ');
        assert.equal(points.length,witness.polygons[i].length);
        assert.ok(points.every(pair=>pair.split(',').every(num=>Number.isFinite(Number(num)))));
        shown('polygon-size',witness.polygons[i].length);
        shown('map2-symp',witness.symplectic?'Yes':'No');
        tally.polygons++;
      }
      assert.ok(get('next-iterate').disabled);
      if(source.iterations) { click('prev-iterate'); shown('area',witness.areas.at(-2)); }
      click('reset-iterate'); shown('area',witness.areas[0]);
      if(witness.packing) {
        shown('target-area',witness.packing.target_area);
        const phrase=witness.packing.symplectic_embedding_obstructed?'is impossible':'no packing obstruction';
        assert.ok(get('packing').textContent.includes(phrase));
      } else { shown('target-area','—'); }
      tally.maps2++;
    } else {
      tab('form'); choose('map4',peers.indexOf(source)); shown('map4-det',witness.determinant);
      shown('map4-volume',witness.volume_preserving?'Yes':'No');
      shown('map4-symp',witness.symplectic?'Yes':'No');
      for (const [pi,pair] of witness.pairings.entries()) {
        choose('pair',pi); shown('before',pair.before); shown('after',pair.after);
        tally.pairs++;
      }
      for (const [panel, matrix] of [['matrix',witness.matrix],['pullback',witness.pullback]]) {
        same(get(panel).children.map(row => row.children.map(cell => cell.textContent)),matrix,panel);
      }
      tally.maps4++;
    }
  }
}
console.log('Explorer exact replay and DOM event checks passed. '+ JSON.stringify(tally));
