'use strict';
/* Independent cross-language check. Run: node verify-engine.cjs
 * Requires Node and Python 3, not a browser or third-party packages.
 * It compares the producer's actual pure JavaScript with a separately written
 * exhaustive Python oracle over every legal start / edge restriction / intent.
 */
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const vm = require('node:vm');
const cp = require('node:child_process');
const assert = require('node:assert/strict');
const root = __dirname;
const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'q188-oracle-'));
try {
  const casesPath = path.join(temp, 'cases.json');
  const oracle = cp.spawnSync(process.env.PYTHON || 'python3',
    [path.join(root, 'verify-native.py'), '--cases', casesPath], {encoding:'utf8'});
  if (oracle.status !== 0) throw new Error(oracle.stderr || oracle.stdout);
  const cases = JSON.parse(fs.readFileSync(casesPath, 'utf8'));
  const html = fs.readFileSync(path.join(root, 'figure.html'), 'utf8');
  const begin = html.indexOf('const baseline =');
  const end = html.indexOf('let model=copy(baseline)');
  assert(begin >= 0 && end > begin, 'Cannot locate producer pure functions');
  const context = {};
  vm.runInNewContext(html.slice(begin, end) +
    ';globalThis.Engine={baseline,validateModel,validateState,enumerate,minimalCompletions,deriveCycle};', context);
  const E = context.Engine;
  const names = mask => E.baseline.edges.filter((e,i) => mask & 2**i).map(e=>e.id);
  const plain = value => JSON.parse(JSON.stringify(value));
  assert.equal(E.enumerate().length, 45);
  let checked = 0, candidates = 0;
  for (const [start, required, forbidden, desired, expected] of cases) {
    const model = {...E.baseline, required:names(required), forbidden:names(forbidden)};
    const actual = E.minimalCompletions(start, desired, model).map(x=>x.mask).sort((a,b)=>a-b);
    assert.deepEqual(plain(actual), expected, JSON.stringify({start,required,forbidden,desired}));
    const cycle = E.deriveCycle(start, desired, model);
    assert.equal(cycle.vertices.length, cycle.edges.length);
    assert.equal(new Set(cycle.vertices).size, cycle.vertices.length);
    assert.equal(new Set(cycle.edges).size, cycle.edges.length);
    for (let i=0; i<cycle.edges.length; i++) {
      const edge = model.edges.find(e=>e.id===cycle.edges[i]);
      assert.deepEqual([...edge.ends].sort(),
        [cycle.vertices[i],cycle.vertices[(i+1)%cycle.vertices.length]].sort());
    }
    assert.equal(cycle.edges.at(-1), desired);
    for (const target of actual) assert.equal(E.validateState(target, model).valid, true);
    checked++;
    candidates += actual.length;
  }
  for (const invalid of [-1, 256, 1.5, true, NaN, Infinity])
    assert.equal(E.validateState(invalid).valid, false);
  const report = {
    status:'PASS',
    producer:'Actual pure functions extracted from figure.html',
    independent_oracle:'verify-native.py (standard-library exhaustive predicate search)',
    state_restriction_intent_cases:checked,
    returned_exact_outcomes:candidates,
    cycle_incidence_checked_in_every_case:true,
    browser_exercised:false,
    note:'This check verifies native semantics and derived incidence, not browser layout.'
  };
  fs.writeFileSync(path.join(root,'engine-verification.json'), JSON.stringify(report,null,2)+'\n');
  process.stdout.write(JSON.stringify(report,null,2)+'\n');
} finally {
  fs.rmSync(temp, {recursive:true, force:true});
}
