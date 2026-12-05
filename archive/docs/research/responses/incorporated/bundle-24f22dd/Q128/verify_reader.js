#!/usr/bin/env node
"use strict";

const fs = require("fs"), path = require("path"), assert = require("assert").strict;
const reader = require("./reader.js");
const root = __dirname;
const metadata = JSON.parse(fs.readFileSync(path.join(root, "figure-data.json"), "utf8"));
const native = JSON.parse(fs.readFileSync(path.join(root, "fresh", "native-verification.json"), "utf8"));
const names = ["ultrametric-replacement.json", "ultrametric-steps.json"];
const sorted = rows => rows.map(reader.key).sort();
let contexts = 0, selections = 0, pinTransitions = 0, retainedChecks = 0, routeEdges = 0;

metadata.interactiveDisplays.forEach((model, modelIndex) => {
  const immutableBefore = JSON.stringify(model);
  const reference = native.sources[names[modelIndex]];
  assert.equal(reference.all_64_pin_contexts.length, 64);
  const all = reader.readDisplay(model).rows;
  for (const context of reference.all_64_pin_contexts) {
    const pins = Object.fromEntries(Object.entries(context.pins).map(([name, value]) => [name, String(value)]));
    const expected = context.completions.map(row => row.map(String));
    const current = reader.readDisplay(model, pins);
    assert.deepEqual(sorted(current.rows), sorted(expected));
    contexts++;
    for (const row of current.rows) {
      assert.deepEqual(reader.retainSelection(row, current.rows), row);
      const sites = reader.selectionSites(model, row, current);
      assert.deepEqual(sites, reader.selectionSites(model, row));
      if (model.kind === "native") {
        assert.equal(sites.length, model.charts.length);
        sites.forEach(site => {
          const chart = model.charts.find(c => c.id === site.tableId);
          const index = chart.tuples.findIndex(t => reader.same(t, site.tuple));
          assert.ok(index >= 0 && chart.marks[index] === 1);
          chart.scope.forEach((name, j) => assert.equal(site.tuple[j], row[model.variables.findIndex(v => v.name === name)]));
        });
      } else {
        assert.equal(new Set(sites.map(s => s.tuple[0])).size, 1);
        sites.forEach(site => {
          const [w, name, value] = site.tuple;
          const incidence = model.incidences.find(i => i.variable === name);
          const index = incidence.tuples.findIndex(t => reader.same(t, [w, value]));
          assert.ok(index >= 0 && incidence.marks[index] === 1);
          assert.equal(value, row[model.variables.findIndex(v => v.name === name)]);
        });
      }
      selections++;
    }
    for (const variable of model.variables) {
      if (Object.hasOwn(pins, variable.name)) {
        const removed = {...pins}; delete removed[variable.name];
        const after = reader.readDisplay(model, removed);
        for (const row of current.rows) {
          assert.deepEqual(reader.retainSelection(row, after.rows), row);
          retainedChecks++;
        }
        pinTransitions++;
      } else {
        for (const value of variable.values) {
          const added = {...pins, [variable.name]: value};
          const after = reader.readDisplay(model, added);
          for (const row of current.rows) {
            const i = model.variables.findIndex(v => v.name === variable.name);
            assert.deepEqual(reader.retainSelection(row, after.rows), row[i] === value ? row : null);
            retainedChecks++;
          }
          // Deleting the just-added pin must recover the exact earlier set.
          delete added[variable.name];
          assert.deepEqual(sorted(reader.readDisplay(model, added).rows), sorted(current.rows));
          pinTransitions++;
        }
      }
    }
  }
  if (model.routeEvidence) {
    for (const record of model.routeEvidence.paths) {
      assert.ok(all.some(row => reader.same(row, record.target)));
      assert.deepEqual(record.rows[0], model.focusRow);
      assert.deepEqual(record.rows.at(-1), record.target);
      assert.equal(record.stepIndices.length, record.rows.length - 1);
      record.stepIndices.forEach((edgeIndex, j) => {
        const edge = model.routeEvidence.edges[edgeIndex];
        assert.deepEqual(edge.from, record.rows[j]);
        assert.deepEqual(edge.to, record.rows[j + 1]);
        const original = native.routes_from_focus.find(r => reader.same(r.target.map(String), record.target));
        assert.ok(original);
        // The committed native verification checked that every supplied edge
        // changes exactly one distance between legal native ultrametrics.
        assert.equal(edge.from.filter((value, i) => value !== edge.to[i]).length, 1);
        routeEdges++;
      });
    }
  }
  assert.equal(JSON.stringify(model), immutableBefore);
});

const report = {
  verified: true,
  execution: "Actual reader.js functions executed by Node; no browser automation claim.",
  reference: "Independent native distance-matrix enumeration in fresh/native-verification.json",
  all_pin_contexts_checked: contexts,
  compatible_selection_contexts_checked: selections,
  single_pin_addition_and_removal_transitions: pinTransitions,
  retention_and_exclusion_checks: retainedChecks,
  displayed_route_edges_checked: routeEdges,
  endpoint_data_used: "Displayed chart tuples plus marks, or witness incidence tuples plus marks. No alternative_rows or decoded_key_audit.",
  route_data_used: "Separately charged variation_paths and explicit native_step_edges; these are not inferred from endpoint membership.",
  immutable_boards_unchanged: true,
  selection_marker_placement_reuses_current_decoded_read: true
};
fs.writeFileSync(path.join(root, "reader-ui-verification.json"), JSON.stringify(report, null, 2) + "\n");
process.stdout.write(JSON.stringify(report, null, 2) + "\n");
