#!/usr/bin/env node
/* Check the offline instrument's data and state transitions; no browser claim. */
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const W = require("./workbench.js");
const root = __dirname;
const page = fs.readFileSync(path.join(root, "Q184-03-workbench.html"), "utf8");
const match = page.match(/<script id="native-data" type="application\/json">([\s\S]*?)<\/script>/);
assert.ok(match, "Embedded native data is present");
const data = JSON.parse(match[1]);
assert.ok(!/<(?:script|link|img)\b[^>]*(?:src|href)=["']https?:/i.test(page));
assert.ok(page.includes("[hidden]{display:none!important}"));
assert.ok(page.includes(fs.readFileSync(path.join(root, "workbench.js"), "utf8")));
const states = {};
const initial = {};
for (const [source, folder, filename, panels, unknowns] of [
  ["A", "designer-a", "records_initial.jsonl", 3, 12],
  ["B", "designer-b", "initial.records.jsonl", 2, 8]
]) {
  const table = JSON.parse(fs.readFileSync(path.join(root, "custodian/private", source + ".table.json"), "utf8"));
  const records = fs.readFileSync(path.join(root, folder, filename), "utf8").trim().split("\n").map(JSON.parse);
  assert.deepEqual(data.tables[source], table);
  assert.deepEqual(data.initial[source], records);
  const state = W.initialState(source, data);
  states[source] = state;
  assert.equal(state.calls, 24);
  assert.equal(state.records.length, 24);
  assert.equal(state.history.length, 0);
  assert.equal(W.groups(state, data.schema.sources[source]).length, panels);
  const before = JSON.stringify(state.records);
  const svg = W.drawSVG(state, data.schema.sources[source]);
  assert.equal((svg.match(/<line /g) || []).length, 24);
  assert.equal((svg.match(/>\?<\/text>/g) || []).length, unknowns);
  assert.ok(svg.includes(">input x</text>") && svg.includes(">result</text>"));
  state.order.reverse();
  assert.ok(W.validOrder(state.order, table.elements));
  assert.ok(!W.validOrder([...state.order.slice(1), state.order[1]], table.elements));
  const reversed = W.drawSVG(state, data.schema.sources[source]);
  assert.notEqual(reversed, svg);
  assert.equal(JSON.stringify(state.records), before, "Reordering and drawing do not alter native facts");
  assert.equal((reversed.match(/<line /g) || []).length, 24);
  initial[source] = {literal_records: 24, panels, visibly_uninspected_cells: unknowns,
    exact_archived_initial_records: true, order_preserves_record_identity: true};
}
let nativeLookups = 0;
const original = data.tables.A.operations.compose.table;
Object.defineProperty(data.tables.A.operations.compose, "table", {get() {
  nativeLookups++;
  const latest = states.A.history.at(-1);
  assert.ok(latest && latest.time && latest.prediction !== undefined);
  assert.ok(!Object.hasOwn(latest, "value"), "Prediction is stored before lookup");
  return original;
}});
const first = W.ask(states.A, data, "compose", ["a01", "a06"], "a09", "Complete this path");
assert.equal(first.ordinal, 25);
assert.equal(first.value, "a09");
assert.equal(first.known_before, false);
assert.equal(first.prediction_matches, true);
assert.equal(states.A.records.length, 25);
const repeated = W.ask(states.A, data, "compose", ["a01", "a06"], "undecided", "Check a retained record");
assert.equal(repeated.known_before, true);
assert.equal(repeated.prediction_matches, null);
assert.equal(states.A.records.length, 25);
assert.equal(states.A.calls, 26);
states.A.calls = 127;
W.ask(states.A, data, "compose", ["a01", "a06"], "a09", "Budget boundary check");
assert.equal(states.A.calls, 128);
assert.throws(() => W.ask(states.A, data, "compose", ["a01", "a06"], "a09", "Rejected request"), /128-cell budget/);
assert.equal(nativeLookups, 3);
const resultB = W.ask(states.B, data, "meet", ["b02", "b03"], "b02", "Test substitution in one context");
nativeLookups++;
assert.equal(resultB.value, "b00");
assert.equal(resultB.prediction_matches, false);
assert.equal(resultB.known_before, false);
assert.equal(states.B.calls, 25);
assert.equal(states.B.records.length, 25);
const checks = {
  status: "passed", initial, script_syntax: "Node parsed and executed the module",
  embedded_committed_tables_equal: true, no_external_page_assets: true,
  prediction_saved_before_lookup: true, repeat_charged_without_duplicate_record: true,
  budget_boundary_checked: "Request 128 allowed; request 129 rejected before lookup",
  native_oracle_requests: 0, local_embedded_table_lookups_this_check: nativeLookups,
  browser_rendering_or_pointer_events_tested: false,
  scope: "Exact offline data, pure rendering and state-transition checks; not a browser or human usability trial."
};
fs.writeFileSync(path.join(root, "review/WORKBENCH-CHECKS.json"), JSON.stringify(checks, null, 2) + "\n");
process.stdout.write(JSON.stringify(checks, null, 2) + "\n");
