#!/usr/bin/env node
/* Check the same JS embedded in the HTML against an isolated Python checker. */
'use strict';
const fs = require('node:fs'), path = require('node:path'), os = require('node:os');
const cp = require('node:child_process'), assert = require('node:assert/strict');
const V = require('./viewer.js');
const file = path.resolve(process.argv[2] || 'examples/evidence.json');
const html = process.argv[3] ? path.resolve(process.argv[3]) : null;
const document = JSON.parse(fs.readFileSync(file, 'utf8'));
const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'q65-agreement-'));
try {
  const actions = V.requests(document), requestFile = path.join(directory, 'requests.json');
  fs.copyFileSync(path.join(__dirname, 'checker.py'), path.join(directory, 'checker.py'));
  fs.writeFileSync(requestFile, JSON.stringify(actions));
  const result = cp.spawnSync('python3', ['-I', path.join(directory, 'checker.py'), file, '--views', requestFile],
    {cwd: directory, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024, timeout: 120000});
  assert.equal(result.status, 0, result.stderr || String(result.error));
  const expected = JSON.parse(result.stdout), byName = new Map(document.records.map(r => [r.name, r]));
  assert.equal(expected.length, actions.length);
  for (let i = 0; i < actions.length; i++) assert.deepStrictEqual(
    V.view(byName.get(actions[i].record), actions[i].controls), expected[i],
    'state mismatch at ' + JSON.stringify(actions[i]));
  let transitions = 0;
  for (const r of document.records) transitions += V.verifyTransitions(r);
  if (html) {
    const contents = fs.readFileSync(html, 'utf8');
    const source = fs.readFileSync(path.join(__dirname, 'viewer.js'), 'utf8').replaceAll('</script', '<\\/script');
    assert.ok(contents.includes('<script id="q65-viewer">\n' + source + '\n</script>'), 'HTML viewer differs from tested JS');
    const dataMatch = contents.match(/<script id="q65-data" type="application\/json">\n([\s\S]*?)\n<\/script>/);
    assert.ok(dataMatch, 'embedded evidence missing');
    assert.deepStrictEqual(JSON.parse(dataMatch[1]), document, 'HTML evidence differs from checked evidence');
  }
  console.log(JSON.stringify({ok: true, records: document.records.length, states: actions.length,
    transitions, checker_isolated: true, html_source_agrees: !!html}));
} finally {
  fs.rmSync(directory, {recursive: true, force: true});
}
