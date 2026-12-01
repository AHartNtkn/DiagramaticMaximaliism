'use strict';
// Runnable offline: node test_explorer.js
// All values asserted below are rational identities or exact inequalities.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const assert = require('assert/strict');
const file = path.join(__dirname, 'explorer.html');
assert.ok(fs.existsSync(file), 'The self-contained explorer must exist.');
const html = fs.readFileSync(file, 'utf8');
const source = html.match(/<script id="core">([\s\S]*?)<\/script>/);
assert.ok(source, 'The HTML must expose its actual core script to Node tests.');
const context = {module: {exports: {}}, console};
vm.runInNewContext(source[1], context, {filename: 'explorer-core.js', timeout: 5000});
const E = context.module.exports;
const plain = value => JSON.parse(JSON.stringify(value));
let count = 0;
function test(name, action) {
  action(); count += 1;
  process.stdout.write(`ok ${count} - ${name}\n`);
}
test('fraction arithmetic reduces exact decimals and large integers', () => {
  assert.equal(E.rational('3.10'), '31/10');
  assert.equal(E.rational('-2/-6'), '1/3');
  assert.equal(E.add('9007199254740993', '1/3'), '27021597764222980/3');
  assert.equal(E.mul('11/13', '26/33'), '2/3');
  assert.throws(() => E.rational('1/0'), /zero/);
  assert.throws(() => E.rational('0.1e4'), /rational/);
});
test('Motzkin barycenter is solved from exact exponent equations', () => {
  assert.deepEqual(plain(E.barycentric([[0,0],[4,2],[2,4]],[2,2])), ['1/3','1/3','1/3']);
  assert.deepEqual(plain(E.barycentric([[0,0,0],[4,2,0],[2,4,0]],[2,2,0])), ['1/3','1/3','1/3']);
  assert.throws(() => E.barycentric([[0,0],[2,2],[4,4]],[1,1]), /independent/);
  assert.throws(() => E.barycentric([[0,0],[2,0]],[1,1]), /affine/);
});
test('sharp Motzkin circuit checks product 27 = 27 with D = 3', () => {
  const s = E.state({mode:'motzkin',tail:'3'});
  assert.equal(s.analysis.status, 'proved_sonc');
  assert.equal(s.analysis.reconstruction, true);
  assert.equal(s.analysis.circuits[0].D, '3');
  assert.equal(s.analysis.circuits[0].left, '27');
  assert.equal(s.analysis.circuits[0].right, '27');
  assert.equal(s.analysis.circuits[0].relation, '=');
  assert.equal(s.locus.complete, true);
  assert.deepEqual(plain(s.locus.points).sort(), [['-1','-1'],['-1','1'],['1','-1'],['1','1']].sort());
});
test('Motzkin coefficient 2 certifies strict positivity and empty zero locus', () => {
  const s = E.state({mode:'motzkin',tail:'2'});
  assert.equal(s.analysis.status, 'proved_sonc');
  assert.equal(s.locus.kind, 'empty');
  assert.equal(s.locus.complete, true);
  assert.equal(s.analysis.circuits[0].left, '8');
  assert.equal(E.evaluate(s.document.problem, ['1','1']), '1');
});
test('coefficient 31/10 has an exact negative witness at (1,1)', () => {
  const s = E.state({mode:'motzkin',tail:'31/10'});
  assert.equal(s.analysis.status, 'counterexample');
  assert.equal(s.analysis.circuits[0].valid, false);
  assert.equal(s.analysis.circuits[0].left, '29791/1000');
  assert.equal(s.analysis.circuits[0].right, '27');
  assert.equal(s.analysis.witness.value, '-1/10');
  assert.equal(E.evaluate(s.document.problem, ['1','1']), '-1/10');
});
test('every Motzkin slider state agrees with the exact sharp threshold', () => {
  for (let t = 0; t <= 40; t++) {
    const s = E.state({mode:'motzkin',tail:`${t}/10`});
    assert.equal(E.evaluate(s.document.problem, ['1','1']), E.add('3',`-${t}/10`));
    assert.equal(s.analysis.status, t <= 30 ? 'proved_sonc' : 'counterexample');
    assert.equal(s.analysis.reconstruction, true);
  }
  const zero = E.state({mode:'motzkin',tail:'0'});
  assert.equal(zero.document.certificate.circuits.length, 0);
  assert.equal(zero.document.problem.terms.length, 3);
  assert.equal(zero.document.certificate.remainder.length, 3);
});
test('two triangles reconstruct every shared-edge coefficient allocation', () => {
  for (let t = 1; t <= 19; t++) {
    const s = E.state({mode:'split',split:`${t}/10`});
    assert.equal(s.analysis.reconstruction, true);
    assert.equal(E.add(s.document.certificate.circuits[0].outer[1].coeff,
                       s.document.certificate.circuits[1].outer[0].coeff), '2');
    assert.equal(E.add(s.document.certificate.circuits[0].outer[2].coeff,
                       s.document.certificate.circuits[1].outer[2].coeff), '2');
    assert.equal(E.evaluate(s.document.problem, ['1','1']), '0');
    assert.equal(s.analysis.status, t === 10 ? 'proved_sonc' : 'unknown');
    assert.equal(s.analysis.circuits.filter(c => c.valid).length, t === 10 ? 2 : 1);
  }
});
test('independent split sliders preserve the polynomial while exposing failed bounds', () => {
  const s = E.state({mode:'split',split:'1/2',splitC:'3/2'});
  assert.equal(s.analysis.reconstruction, true);
  assert.equal(s.analysis.circuits.filter(c => c.valid).length, 0);
  assert.equal(E.evaluate(s.document.problem, ['1','1']), '0');
  assert.equal(s.analysis.status, 'unknown');
});
test('all 361 pairs of split-slider states preserve the fixed polynomial exactly', () => {
  for (let b = 1; b <= 19; b++) for (let c = 1; c <= 19; c++) {
    const s = E.state({mode:'split',split:`${b}/10`,splitC:`${c}/10`});
    assert.equal(s.analysis.reconstruction, true);
    assert.equal(s.analysis.status, b === 10 && c === 10 ? 'proved_sonc' : 'unknown');
    assert.equal(s.analysis.circuits[0].right, E.rational(`${27*b*c}/100`));
    assert.equal(s.analysis.circuits[1].right, E.rational(`${27*(20-b)*(20-c)}/100`));
    assert.equal(E.evaluate(s.document.problem, ['2','3']), '43597');
    assert.ok(E.audit(s.document).every(row => row.equal));
  }
});
test('Choi–Lam circuit gives exact product 256 = 256 and parity locus', () => {
  const s = E.state({mode:'choi'});
  assert.equal(s.analysis.status, 'proved_sonc');
  assert.equal(s.analysis.circuits[0].D, '4');
  assert.equal(s.analysis.circuits[0].left, '256');
  assert.equal(s.analysis.circuits[0].right, '256');
  assert.equal(E.evaluate(s.document.problem, ['1','1','1']), '0');
  assert.equal(E.evaluate(s.document.problem, ['-1','1','1']), '8');
  assert.deepEqual(plain(s.locus.points).sort(), [['-1','-1'],['1','1']].sort());
});
test('wrong barycenter, wrong weights, parity, and reconstruction are rejected', () => {
  const base = E.state({mode:'motzkin'}).document;
  const edit = f => { const d = plain(base); f(d); return E.analyze(d); };
  assert.equal(edit(d => d.certificate.circuits[0].inner.exp = [1,1]).status, 'unknown');
  assert.equal(edit(d => d.certificate.circuits[0].outer[0].weight = '1/2').circuits[0].valid, false);
  assert.equal(edit(d => d.certificate.circuits[0].outer[1].exp = [3,2]).circuits[0].valid, false);
  assert.equal(edit(d => d.certificate.circuits[0].outer[0].coeff = '2').reconstruction, false);
  assert.equal(edit(d => d.certificate.remainder = [[[0,0],'-1']]).status, 'unknown');
});
test('raw polynomial import discovers an exact single circuit without name tags', () => {
  const p = {nvars:2,domain:'R',terms:[[[0,0],'1'],[[4,2],'1'],[[2,4],'1'],[[2,2],'-3']]};
  const s = E.importState(JSON.stringify(p));
  assert.equal(s.analysis.status, 'proved_sonc');
  assert.equal(s.document.certificate.circuits.length, 1);
  assert.equal(E.evaluate(s.document.problem, ['2','3']), '361');
});
test('import validates exponent dimensions and denominator syntax', () => {
  assert.throws(() => E.importState('{'), /JSON/);
  assert.throws(() => E.importState(JSON.stringify({nvars:2,domain:'R',terms:[[[0],'1']]})), /dimension/);
  assert.throws(() => E.importState(JSON.stringify({nvars:2,domain:'R',terms:[[[0,-1],'1']]})), /exponent/);
  assert.throws(() => E.importState(JSON.stringify({nvars:2,domain:'R',terms:[[[0,0],'1/0']]})), /zero/);
  const d = plain(E.state().document);
  d.certificate.circuits[0].inner.exp = [2];
  assert.throws(() => E.importState(JSON.stringify(d)), /dimension/);
});
test('q70.v1 circuit shape rejects zero and benign positive inner terms', () => {
  const d = plain(E.state().document);
  d.certificate.circuits[0].inner.coeff = '0';
  assert.equal(E.analyze(d).circuits[0].valid, false);
  d.certificate.circuits[0].inner.coeff = '3';
  assert.equal(E.analyze(d).circuits[0].valid, false);
});
test('nonnegative-domain circuit permits odd outer exponents', () => {
  const p = {nvars:1,domain:'nonnegative',terms:[[[1],'1'],[[3],'1'],[[2],'-2']]};
  const s = E.importState(JSON.stringify(p));
  assert.equal(s.analysis.status, 'proved_sonc');
  assert.equal(E.evaluate(s.document.problem, ['2']), '2');
});
test('counterexample imports are checked against exact polynomial and domain', () => {
  const d = {schema:'q70.v1',problem:{nvars:1,domain:'nonnegative',terms:[[[1],'1']]},status:'counterexample',certificate:{point:['-1'],value:'-1'}};
  assert.equal(E.analyze(d).status, 'unknown');
  d.problem.domain = 'R';
  assert.equal(E.analyze(d).status, 'counterexample');
});
test('unsupported positive statuses never acquire a SONC proof label', () => {
  const d = {schema:'q70.v1',problem:{nvars:1,domain:'R',terms:[[[2],'1']]},status:'proved_sos',certificate:{squares:[]}};
  assert.equal(E.analyze(d).status, 'unknown');
});
test('exports use the isolated checker schema for proofs, counterexamples, and unknowns', () => {
  const failedAllocation = E.exportDocument(E.state({mode:'split',split:'1/2',splitC:'3/2'}));
  assert.equal(failedAllocation.status, 'unknown');
  assert.equal(typeof failedAllocation.certificate.reason, 'string');
  assert.equal(typeof failedAllocation.certificate.limits, 'object');
  assert.equal(failedAllocation.certificate.circuits, undefined);
  const negative = E.exportDocument(E.state({mode:'motzkin',tail:'31/10'}));
  assert.deepEqual(plain(negative.certificate), {point:['1','1'],value:'-1/10'});
  const sharp = E.exportDocument(E.state({mode:'motzkin',tail:'3'}));
  assert.equal(sharp.status, 'proved_sonc');
  assert.equal(E.analyze(sharp).status, 'proved_sonc');
});
test('export canonicalizes all SONC records instead of copying unexpected keys', () => {
  const d = plain(E.state().document);
  d.unexpected = 1; d.problem.unexpected = 1; d.certificate.unexpected = 1;
  d.certificate.circuits[0].unexpected = 1;
  d.certificate.circuits[0].outer[0].unexpected = 1;
  d.certificate.circuits[0].inner.unexpected = 1;
  const out = E.exportDocument(E.importState(JSON.stringify(d)));
  assert.equal(out.status, 'proved_sonc');
  assert.deepEqual(Object.keys(out).sort(), ['certificate','problem','schema','status']);
  assert.deepEqual(Object.keys(out.problem).sort(), ['domain','nvars','terms']);
  assert.deepEqual(Object.keys(out.certificate).sort(), ['circuits','remainder']);
  assert.deepEqual(Object.keys(out.certificate.circuits[0]).sort(), ['inner','outer']);
  assert.deepEqual(Object.keys(out.certificate.circuits[0].outer[0]).sort(), ['coeff','exp','weight']);
  assert.deepEqual(Object.keys(out.certificate.circuits[0].inner).sort(), ['coeff','exp']);
});
test('browser enforces the checker total-degree limit before issuing a status', () => {
  const p = {nvars:6,domain:'R',terms:[[[100,100,100,100,100,100],'1']]};
  assert.throws(() => E.importState(JSON.stringify(p)), /total degree.*512/);
});
function repeatedCircuits(n) {
  const d = plain(E.state().document);
  const c = d.certificate.circuits[0];
  d.certificate.circuits = Array.from({length:n}, () => plain(c));
  d.problem.terms = d.problem.terms.map(([e,a]) => [e,E.mul(a,String(n))]);
  return d;
}
test('256 circuits are accepted and 257 circuits are rejected before export', () => {
  assert.equal(E.importState(JSON.stringify(repeatedCircuits(256))).analysis.status, 'proved_sonc');
  assert.throws(() => E.importState(JSON.stringify(repeatedCircuits(257))), /circuits.*256/);
  assert.equal(E.exportDocument({document:repeatedCircuits(257)}).status, 'unknown');
});
test('rational text, input bits, normalized input bits, and power bits are bounded', () => {
  assert.throws(() => E.rational('1'.repeat(2049)), /rational.*text/);
  assert.throws(() => E.rational(String(1n<<4096n)), /rational.*bit/);
  assert.throws(() => E.rational('1/'+String(1n<<4096n)), /rational.*bit/);
  const a = (1n<<4095n)-1n, b = (1n<<4095n)-3n;
  const p = {nvars:1,domain:'R',terms:[[[0],'1/'+a],[[0],'1/'+b]]};
  assert.throws(() => E.importState(JSON.stringify(p)), /rational.*(?:bit|text)/);
  assert.throws(() => E.evaluate({nvars:1,domain:'R',terms:[[[100],'1']]}, [String(1n<<700n)]), /power.*bit/);
});
test('oversized counterexample values cannot become checker-incompatible exports', () => {
  const x = 1n<<3000n;
  const d = {schema:'q70.v1',problem:{nvars:1,domain:'R',terms:[[[2],'-1'],[[1],'2']]},status:'counterexample',certificate:{point:[String(x)],value:String(-x*x+2n*x)}};
  const s = E.importState(JSON.stringify(d));
  assert.equal(s.analysis.status, 'unknown');
  assert.equal(E.exportDocument(s).status, 'unknown');
});
test('circuit-power resource rejection produces an honest unknown export', () => {
  const coefficient = '1'+'0'.repeat(1000);
  const s = E.importState(JSON.stringify({nvars:1,domain:'R',terms:[[[0],coefficient],[[100],coefficient],[[1],'-1']]}));
  assert.equal(s.analysis.status, 'unknown');
  assert.equal(s.analysis.circuits[0].valid, false);
  assert.match(s.analysis.circuits[0].errors.join(' '), /power.*bit/);
  assert.equal(E.exportDocument(s).status, 'unknown');
});
test('imports enforce the standalone checker file-size envelope', () => {
  assert.throws(() => E.importState(' '.repeat(4*1024*1024)+JSON.stringify(E.state().document)), /file.*size/);
});
test('canonical browser exports independently replay in the isolated Python checker', () => {
  const cp = require('child_process'), os = require('os');
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'q70-browser-export-'));
  try {
    const altered = plain(E.state().document);
    altered.certificate.unexpected = 1;
    altered.certificate.circuits[0].outer[0].unexpected = 1;
    const inputs = [E.importState(JSON.stringify(altered)), E.importState(JSON.stringify(repeatedCircuits(256))),
      E.state({tail:'0'}), E.state({tail:'2'}), E.state({tail:'31/10'}), E.state({mode:'split',split:'1/2',splitC:'3/2'})];
    for (let i=0; i<inputs.length; i++) {
      const out = E.exportDocument(inputs[i]), file = path.join(dir,`export-${i}.json`);
      fs.writeFileSync(file, JSON.stringify(out,null,2)+'\n');
      const replay = cp.spawnSync('python3',['-I',path.join(__dirname,'checker.py'),file],{encoding:'utf8'});
      assert.equal(replay.status, out.status === 'unknown' ? 2 : 0, replay.stdout+'\n'+replay.stderr);
      assert.equal(JSON.parse(replay.stdout).status, out.status);
    }
  } finally { fs.rmSync(dir,{recursive:true,force:true}); }
});
test('offline HTML uses local code only and identifies rendering limits', () => {
  assert.ok(!/<script[^>]+src\s*=/i.test(html));
  assert.ok(!/<link[^>]+href\s*=\s*["']https?:/i.test(html));
  assert.ok(!/\bfetch\s*\(/.test(html));
  assert.ok(html.includes('Pixels do not certify'));
  assert.ok(html.includes('id="exponent-plot"'));
  assert.ok(html.includes('id="locus-plot"'));
  assert.ok(html.includes('id="coefficient-table"'));
  for (const script of html.matchAll(/<script(?: id="core")?>([\s\S]*?)<\/script>/g)) new vm.Script(script[1]);
});
const fixtures = path.join(__dirname, 'explorer_state_cases.json');
if (fs.existsSync(fixtures)) {
  for (const fixture of JSON.parse(fs.readFileSync(fixtures,'utf8')).cases) {
    test(`Python agreement: ${fixture.name}`, () => {
      const p = fixture.problem || fixture.document.problem;
      for (const example of fixture.points) assert.equal(E.evaluate(p, example.point), example.value);
      if (fixture.document && ['proved_sonc','counterexample'].includes(fixture.document.status)) {
        assert.equal(E.analyze(fixture.document).status, fixture.document.status);
      }
    });
  }
} else process.stdout.write('note: Python-generated fixture file not present yet.\n');
process.stdout.write(`${count} exact explorer checks passed.\n`);
