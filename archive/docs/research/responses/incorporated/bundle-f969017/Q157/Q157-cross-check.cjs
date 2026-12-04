'use strict';
const fs = require('fs');
const path = require('path');
const cp = require('child_process');
const assert = require('assert');
const q = require('./Q157-engine.js');
let cases = 0;
for (const file of fs.readdirSync(path.join(__dirname, 'examples')).filter(x => x.endsWith('.json'))) {
  const input = path.join(__dirname, 'examples', file);
  const source = JSON.parse(fs.readFileSync(input));
  if (source.type === 'truth' || source.p === 0) continue;
  for (const k of [1, 2, 3]) {
    const python = JSON.parse(cp.execFileSync('python3', [
      path.join(__dirname, 'q157.py'), '--input', input,
      '--intervals', String(k), '--omit-certificates'
    ], {encoding: 'utf8'}));
    const js = q.analyze(source, k);
    const pyProfiles = python.display.maximal_profiles
      .map(x => x.capabilities.slice().sort().join('|')).sort();
    const jsProfiles = js.profiles
      .map(p => p.capabilityIndices.map(i => js.capabilities[i].id).sort().join('|')).sort();
    assert.deepStrictEqual(jsProfiles, pyProfiles, file + ' interval budget ' + k);
    const pyCaps = python.active_capabilities
      .map(c => [c.id, c.required_sets.map(s => s.slice().sort().join('|')).sort()]).sort();
    const jsCaps = js.capabilities
      .map(c => [c.id, c.sets.map(m => js.model.ids.filter((_, i) => m >> i & 1).sort().join('|')).sort()]).sort();
    assert.deepStrictEqual(jsCaps, pyCaps, file + ' generated certificates');
    cases++;
  }
}
console.log(JSON.stringify({crossLanguageCases: cases, status: 'passed'}));
