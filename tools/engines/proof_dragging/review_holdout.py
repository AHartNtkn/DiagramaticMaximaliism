#!/usr/bin/env python3
"""Reproduce the independent post-freeze W4 review using stdlib and Node.

Run from the Q71 directory: python3 review_holdout.py
Writes only reports/holdout-review.json. No frozen or author file is changed.
"""

import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import subprocess
import time


ROOT = Path(__file__).resolve().parent
EXPECTED_MANIFEST = "fbb6c00806600c0f47a9342723d3c2161427b4efbdc5059a0df3a5932075ea64"


def canonical(value):
    # Review terms contain ASCII tags and integer literals only.
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def clause(literals):
    return ["clause", *sorted(literals, key=canonical)]


def state(clauses):
    return ["cnf", ["clauses", *sorted((clause(c) for c in clauses), key=canonical)]]


def clause_set(term):
    return frozenset(frozenset(c[1:]) for c in term[1][1:])


def models(clauses, variables):
    return frozenset(
        bits
        for bits in itertools.product((False, True), repeat=len(variables))
        if all(
            any(dict(zip(variables, bits))[abs(literal)] == (literal > 0)
                for literal in c)
            for c in clauses
        )
    )


def reference_candidates(clauses):
    """Independent set-theoretic resolution; does not evaluate the source DSL."""
    result = []
    for first in clauses:
        for second in clauses:
            if first == second:
                continue
            for pivot in first:
                if pivot <= 0 or -pivot not in second:
                    continue
                resolvent = (first - {pivot}) | (second - {-pivot})
                if resolvent in clauses or any(-literal in resolvent for literal in resolvent):
                    continue
                parameters = {
                    "?C": clause(first), "?D": clause(second),
                    "?pivot": pivot, "?R": clause(resolvent),
                }
                successor = state(clauses | {resolvent})
                result.append({
                    "id": canonical(["resolve", [], parameters]),
                    "rule": "resolve", "path": [], "handle": [],
                    "params": parameters, "before": state(clauses),
                    "after": successor, "state": successor,
                    "semantic": "equivalence", "search": "forward",
                    "bidirectional": False,
                    "evidence": ["resolution", pivot, clause(first),
                                 clause(second), clause(resolvent)],
                })
    return sorted(result, key=lambda target: target["id"])


ENUMERATE_JS = r"""
const E = require('./engine.js'), fs = require('fs');
const spec = require('./worlds/w4.json');
const states = JSON.parse(fs.readFileSync(0, 'utf8'));
console.log(JSON.stringify(states.map(state => ({
  targets: E.candidates(spec, spec.problems[0], state),
  goal: E.isGoal(spec, spec.problems[0], state)
}))));
"""


CERTIFICATES_JS = r"""
const E = require('./engine.js'), A = require('./analyzer.js');
const spec = require('./worlds/w4.json');
function sequence(problem, selectors) {
  let state = problem.initial, steps = [];
  for (const selector of selectors) {
    const candidates = E.candidates(spec, problem, state);
    const target = candidates.find(target => target.rule === selector.rule &&
      (!selector.params || Object.entries(selector.params).every(([key, value]) =>
        E.same(target.params[key], value))));
    if (!target) throw new Error('selector has no legal target');
    const matching = candidates.filter(other => E.same(other.handle, target.handle));
    const page = Math.floor(matching.findIndex(other => other.id === target.id) / 4);
    steps.push({handle: target.handle, page, target: target.id});
    state = target.state;
  }
  return {
    history: E.makeHistory(spec, problem, steps),
    canonical: E.makeCanonical(spec, problem, steps)
  };
}
const paging = spec.problems.find(problem => problem.id === 'multipage-refutation');
const targets = E.candidates(spec, paging, paging.initial);
const sameResult = targets.filter(target => E.same(target.params['?R'], ['clause', 2]));
if (sameResult.length !== 2) throw new Error('expected two distinct parent witnesses');
const witnesses = sameResult.map(target => sequence(paging, [{rule: 'resolve', params: target.params}]));
const diamond = spec.problems.find(problem => problem.id === 'diamond-refutation');
const orders = [sequence(diamond, diamond.replay),
  sequence(diamond, [diamond.replay[1], diamond.replay[0], diamond.replay[2]])];
const moving = spec.problems.find(problem => problem.id === 'satisfiable-moving');
console.log(JSON.stringify({
  witnesses, orders,
  packets: [E.compile(spec, paging, paging.initial, [], 0),
            E.compile(spec, paging, paging.initial, [], 1)],
  moving_analysis: A.analyze(spec, moving, moving.initial, 100)
}));
"""


def run_node(source, value=None):
    completed = subprocess.run(
        ["node", "-e", source], cwd=ROOT,
        input=None if value is None else json.dumps(value),
        text=True, capture_output=True, check=True,
    )
    return json.loads(completed.stdout)


def main():
    started = time.time()
    module = importlib.util.spec_from_file_location("q71_checker_review", ROOT / "checker.py")
    checker = importlib.util.module_from_spec(module)
    module.loader.exec_module(checker)
    spec = json.loads((ROOT / "worlds/w4.json").read_text())
    problem = spec["problems"][0]

    clauses = sorted((
        frozenset((index + 1) * sign for index, sign in enumerate(signs) if sign)
        for signs in itertools.product((-1, 0, 1), repeat=2)
    ), key=lambda c: canonical(clause(c)))
    states = [
        state(frozenset(c for index, c in enumerate(clauses) if mask >> index & 1))
        for mask in range(1 << len(clauses))
    ]
    javascript = run_node(ENUMERATE_JS, states)
    checker.validate_spec(spec)
    transitions = comparisons = satisfiable = unsatisfiable = maximum_branching = 0
    graph, truth_tables = [], []
    positions = {canonical(term): index for index, term in enumerate(states)}
    for index, term in enumerate(states):
        current = clause_set(term)
        expected = reference_candidates(current)
        assert checker.candidates(spec, problem, term) == expected, (index, "Python target mismatch")
        assert javascript[index]["targets"] == expected, (index, "JavaScript target mismatch")
        assert javascript[index]["goal"] == (frozenset() in current)
        truth = models(current, [1, 2])
        truth_tables.append(truth)
        satisfiable += bool(truth)
        unsatisfiable += not bool(truth)
        assert len(expected) <= math.comb(len(current), 2)
        maximum_branching = max(maximum_branching, len(expected))
        transitions += len(expected)
        graph.append([positions[canonical(target["state"])] for target in expected])
        for target in expected:
            assert models(clause_set(target["state"]), [1, 2]) == truth
            comparisons += 4

    winning = [frozenset() in clause_set(term) for term in states]
    for index in sorted(range(len(states)), key=lambda i: len(clause_set(states[i])), reverse=True):
        winning[index] = winning[index] or any(winning[child] for child in graph[index])
        assert winning[index] == (not truth_tables[index]), (index, "reachability/truth-table mismatch")

    # Each malformed source has potential complementary parents. Empty target
    # sets therefore exercise source-domain rejection, not missing pivots.
    invalid = [
        ["cnf", ["clauses", ["clause", -1], ["clause", 0], ["clause", 1]]],
        ["cnf", ["clauses", ["clause", -1], ["clause", 1, 1]]],
        ["cnf", ["clauses", ["clause", -1], ["clause", 1], ["clause", 1]]],
        ["cnf", ["clauses", ["clause", -1], ["clause", 2, 1]]],
        ["cnf", ["clauses", ["clause", 1], ["clause", -1]]],
        ["cnf", ["clauses", ["clause", -1, 1], ["clause", -1], ["clause", 1]]],
    ]
    for term in invalid:
        assert checker.candidates(spec, problem, term) == []
    boundaries = [
        state({frozenset({9007199254740991}), frozenset({-9007199254740991})}),
        state({frozenset({10}), frozenset({-10, 2})}),
    ]
    for term in boundaries:
        expected = reference_candidates(clause_set(term))
        assert checker.candidates(spec, problem, term) == expected
        assert len(expected) == 1
    extra_javascript = run_node(ENUMERATE_JS, invalid + boundaries)
    assert all(item["targets"] == [] for item in extra_javascript[:len(invalid)])
    for term, result in zip(boundaries, extra_javascript[len(invalid):]):
        assert result["targets"] == reference_candidates(clause_set(term))

    certificates = run_node(CERTIFICATES_JS)
    for item in certificates["witnesses"]:
        assert checker.check_history(spec, "multipage-refutation", item["history"])["status"] == "ok"
        assert checker.check_canonical(spec, "multipage-refutation", item["canonical"])["status"] == "ok"
    first, second = certificates["witnesses"]
    assert first["canonical"] == second["canonical"]
    assert first["history"]["steps"] != second["history"]["steps"]
    for item in certificates["orders"]:
        assert checker.check_history(spec, "diamond-refutation", item["history"], True)["status"] == "ok"
        assert checker.check_canonical(spec, "diamond-refutation", item["canonical"], True)["status"] == "ok"
    first, second = certificates["orders"]
    assert first["history"]["final"] == second["history"]["final"]
    assert first["canonical"]["canonical"] != second["canonical"]["canonical"]
    for packet in certificates["packets"]:
        assert checker.check_targets(spec, "multipage-refutation", packet)["status"] == "ok"
    visible_counts = [len(packet["targets"]) for packet in certificates["packets"]]
    assert visible_counts == [4, 1]
    assert certificates["packets"][1]["targets"][0]["params"]["?R"] == ["clause", 1]
    assert checker.check_analysis(spec, "satisfiable-moving", certificates["moving_analysis"])["status"] == "ok"
    assert certificates["moving_analysis"]["status"] == "dead"

    manifest_bytes = (ROOT / "freeze-manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    manifest_digest = hashlib.sha256(manifest_bytes).hexdigest()
    assert manifest_digest == EXPECTED_MANIFEST
    assert all(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest() == entry["sha256"]
               for entry in manifest["files"])
    report = {
        "status": "ok", "kind": "independent-holdout-review", "calculus": "w4",
        "review_basis": "Independent set-theoretic resolution, exhaustive Boolean truth tables, both frozen interpreters, and complete transition graph over all two-variable normalized CNFs",
        "reproduce_command": "python3 review_holdout.py",
        "reproduce_working_directory": "Q71",
        "review_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "w4_sha256": hashlib.sha256((ROOT / "worlds/w4.json").read_bytes()).hexdigest(),
        "normalized_clauses": len(clauses), "exhaustive_cnfs": len(states),
        "satisfiable_cnfs": satisfiable, "unsatisfiable_cnfs": unsatisfiable,
        "legal_resolution_instances": transitions,
        "valuation_comparisons_across_instances": comparisons,
        "maximum_observed_branching": maximum_branching,
        "all_branch_counts_within_choose_m_2": True,
        "complete_graph_reachability_equals_unsatisfiability": True,
        "js_python_reference_candidate_sets_identical": True,
        "invalid_source_guard_cases": len(invalid),
        "integer_boundary_and_lexical_order_cases": len(boundaries),
        "freeze_manifest_sha256": manifest_digest,
        "frozen_files_unchanged": len(manifest["files"]),
        "canonical_parent_witness_projection_confirmed": True,
        "full_histories_retain_distinct_parent_witnesses": True,
        "same_final_different_addition_orders_have_distinct_canonical_proofs": True,
        "additional_history_checks": 4, "additional_canonical_checks": 4,
        "additional_paging_packet_checks": 2,
        "multipage_visible_counts": visible_counts,
        "satisfiable_state_with_legal_move_certified_dead": True,
        "additional_analysis_checks": 1,
        "elapsed_seconds": round(time.time() - started, 3),
    }
    (ROOT / "reports/holdout-review.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
