#!/usr/bin/env python3
"""Independent semantic/oracle checks for the post-freeze resolution holdout.

Only Python's standard library is imported. The frozen JavaScript compiler is
invoked in a Node subprocess; the independent checker is always a separate
``python3 -I checker.py`` process, never a Python import.
"""
from __future__ import annotations

import copy
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import subprocess
import sys
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "reports" / "holdout"
SPEC = ROOT / "worlds" / "w4.json"
SUMMARY = ROOT / "reports" / "holdout-verification.json"
FROZEN_SHA = "fbb6c00806600c0f47a9342723d3c2161427b4efbdc5059a0df3a5932075ea64"
SAFE = 9007199254740991


def canonical(value):
    # The holdout uses ASCII constructor tags, numeric literals and ASCII keys;
    # Unicode collation differences therefore do not enter this independent code.
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def ordered(values):
    by_bytes = {canonical(value): value for value in values}
    return [by_bytes[key] for key in sorted(by_bytes)]


def clause(literals):
    return ["clause", *ordered(literals)]


def cnf(clauses):
    return ["cnf", ["clauses", *ordered(clause(c) for c in clauses)]]


def raw_cnf(clauses):
    return ["cnf", ["clauses", *clauses]]


def source_domain(state):
    if not (isinstance(state, list) and len(state) == 2 and state[0] == "cnf"):
        return False
    rows = state[1]
    if not (isinstance(rows, list) and rows and rows[0] == "clauses"):
        return False
    clauses = rows[1:]
    if ordered(clauses) != clauses:
        return False
    for c in clauses:
        if not (isinstance(c, list) and c and c[0] == "clause"):
            return False
        literals = c[1:]
        if any(type(x) is not int or x == 0 or abs(x) > SAFE for x in literals):
            return False
        if ordered(literals) != literals or any(-x in literals for x in literals):
            return False
    return True


def independent_instances(state):
    """Set-theoretic resolution; does not read or interpret JSON rule expressions."""
    if not source_domain(state):
        return []
    rows = state[1][1:]
    existing = {frozenset(c[1:]) for c in rows}
    answer = []
    for positive in rows:
        for negative in rows:
            if positive == negative:
                continue
            for pivot in positive[1:]:
                if pivot < 0 or -pivot not in negative[1:]:
                    continue
                literals = (set(positive[1:]) - {pivot}) | (set(negative[1:]) - {-pivot})
                if any(-lit in literals for lit in literals) or frozenset(literals) in existing:
                    continue
                resolvent = clause(literals)
                successor = ["cnf", ["clauses", *ordered([*rows, resolvent])]]
                params = {"?C": positive, "?D": negative, "?pivot": pivot, "?R": resolvent}
                answer.append({
                    "id": canonical(["resolve", [], params]), "rule": "resolve",
                    "path": [], "handle": [], "params": params,
                    "before": state, "after": successor, "state": successor,
                    "semantic": "equivalence", "search": "forward", "bidirectional": False,
                    "evidence": ["resolution", pivot, positive, negative, resolvent],
                })
    return sorted(answer, key=lambda item: item["id"])


def models(state, variables=None):
    if variables is None:
        variables = sorted({abs(x) for c in state[1][1:] for x in c[1:]})
    result = []
    for values in itertools.product((False, True), repeat=len(variables)):
        valuation = dict(zip(variables, values))
        if all(any(valuation[abs(x)] == (x > 0) for x in c[1:]) for c in state[1][1:]):
            result.append(values)
    return result


def closure_by_sets(state):
    """Independent simultaneous resolution closure, without compiler ordering."""
    clauses = {frozenset(c[1:]) for c in state[1][1:]}
    while True:
        added = set()
        for a, b in itertools.combinations(clauses, 2):
            for literal in a:
                if -literal in b:
                    resolvent = (a - {literal}) | (b - {-literal})
                    if not any(-x in resolvent for x in resolvent):
                        added.add(resolvent)
        expanded = clauses | added
        if expanded == clauses:
            return cnf(clauses)
        clauses = expanded


def save(name, value):
    path = OUT / name
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def run(args, data=None, timeout=120):
    return subprocess.run(args, cwd=ROOT, input=data, text=True, capture_output=True, timeout=timeout)


def freeze_check():
    manifest = ROOT / "freeze-manifest.json"
    actual = hashlib.sha256(manifest.read_bytes()).hexdigest()
    assert actual == FROZEN_SHA, "The holdout freeze manifest changed"
    result = run([sys.executable, "-I", str(ROOT / "verify_freeze.py")])
    assert result.returncode == 0, result.stdout + result.stderr
    value = json.loads(result.stdout)
    assert value["status"] == "ok" and value["manifest_sha256"] == FROZEN_SHA
    return value


NODE_DRIVER = r'''
"use strict";
const fs = require("node:fs");
const Q = require("./engine.js"), A = require("./analyzer.js");
const spec = JSON.parse(fs.readFileSync("worlds/w4.json", "utf8"));
const request = JSON.parse(fs.readFileSync(0, "utf8"));
Q.validateSpec(spec);
function build(problem, selectors) {
  let state = problem.initial;
  const steps = [], transitions = [], packets = [];
  const first = Q.compile(spec, problem, state, [], 0);
  const initialPackets = Array.from({length:first.pages}, (_,i) => Q.compile(spec, problem, state, [], i));
  for (const selector of selectors) {
    const all = Q.candidates(spec, problem, state);
    const matches = all.filter(t => t.rule === selector.rule &&
      (!selector.path || Q.same(t.path, selector.path)) &&
      (!selector.handle || Q.same(t.handle, selector.handle)) &&
      (!selector.params || Object.entries(selector.params).every(([k,v]) => Q.same(t.params[k], v))));
    if (matches.length !== 1) throw Error("Replay selector is missing or ambiguous: " + JSON.stringify(selector));
    const target = matches[0], group = all.filter(t => Q.same(t.handle, target.handle));
    const page = Math.floor(group.findIndex(t => t.id === target.id) / Q.PAGE_SIZE);
    packets.push(Q.compile(spec, problem, state, target.handle, page));
    steps.push({handle:target.handle, page, target:target.id});
    transitions.push(target); state = target.state;
  }
  return {history:Q.makeHistory(spec,problem,steps), canonical:Q.makeCanonical(spec,problem,steps),
    initial_packets:initialPackets, packets, transitions};
}
let output;
if (request.operation === "candidates") {
  const problem = spec.problems[0];
  output = request.cases.map(item => {
    try { return {name:item.name, candidates:Q.candidates(spec,problem,item.state)}; }
    catch(error) { return {name:item.name,error:String(error.message)}; }
  });
} else if (request.operation === "artifacts") {
  const proofs = spec.problems.map(problem => ({name:problem.id, problem:problem.id, ...build(problem,problem.replay)}));
  for (const variant of request.variants) {
    const problem = spec.problems.find(p => p.id === variant.problem);
    proofs.push({name:variant.name,problem:problem.id,...build(problem,variant.selectors)});
  }
  const analyses = request.analyses.map(item => {
    const problem = spec.problems.find(p => p.id === item.problem);
    return {name:item.name,report:A.analyze(spec,problem,problem.initial,item.budget)};
  });
  output = {proofs, analyses};
} else throw Error("Unknown requested operation");
process.stdout.write(JSON.stringify(output));
'''


def node(request):
    result = run(["node", "-e", NODE_DRIVER], canonical(request))
    assert result.returncode == 0, result.stdout + result.stderr
    return json.loads(result.stdout)


def selector(positive, negative, pivot):
    return {"rule": "resolve", "path": [], "handle": [], "params": {
        "?C": clause(positive), "?D": clause(negative), "?pivot": pivot}}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frozen_before = freeze_check()
    selection = json.loads((ROOT / "holdout-selection.json").read_text(encoding="utf-8"))
    assert selection["freeze_manifest_sha256"] == FROZEN_SHA
    assert selection["freeze_verified_before_selection"] is True
    assert datetime.fromisoformat(selection["selected_utc"]) > datetime.fromisoformat(selection["freeze_created_utc"])
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    assert len(spec["rules"]) == 1 and spec["rules"][0]["inverse"] is None
    assert spec["rules"][0]["semantic"] == "equivalence"
    assert spec["rules"][0]["search"] == "forward"
    assert all(source_domain(p["initial"]) for p in spec["problems"])

    # Every finite CNF over two variables is a subset of these nine clauses.
    universe = ordered(clause(x for x in choice if x) for choice in itertools.product((0, 1, -1), (0, 2, -2)))
    assert len(universe) == 9
    cases = []
    for mask in range(1 << len(universe)):
        cases.append({"name": "two-variable-" + str(mask),
                      "state": raw_cnf([c for i, c in enumerate(universe) if mask & (1 << i)])})

    # Additional variable IDs prevent accidental numeric-order or contiguous-ID assumptions.
    rng = random.Random(71004)
    for variables, count in [([1, 2, 3], 40), ([2, 10, 17, SAFE], 24)]:
        space = list(itertools.product(*[(0, x, -x) for x in variables]))
        for index in range(count):
            selected = rng.sample(space, rng.randrange(0, min(11, len(space))))
            cases.append({"name": "sample-" + str(len(variables)) + "-" + str(index),
                          "state": cnf([[x for x in row if x] for row in selected])})
    cases.append({"name": "safe-integer-boundary", "state": cnf([[SAFE], [-SAFE]])})
    cases.append({"name": "lexical-integer-order", "state": cnf([[2, 10], [-2], [-10]])})

    valid_units = cnf([[1], [-1]])
    malformed = [
        ("zero-literal", raw_cnf(ordered([clause([0]), clause([1]), clause([-1])]))),
        ("duplicate-literal", raw_cnf(ordered([["clause", 1, 1], clause([-1])]))),
        ("duplicate-clause", raw_cnf(ordered([clause([1]), clause([-1])]) + [clause([1])])),
        ("unsorted-clause-literals", raw_cnf(ordered([["clause", 2, 10], clause([-2]), clause([-10])]))),
        ("unsorted-clause-set", raw_cnf(list(reversed(valid_units[1][1:])))),
        ("tautological-source", raw_cnf(ordered([clause([-1, 1]), clause([2]), clause([-2])]))),
    ]
    for name, state in malformed:
        assert not source_domain(state)
        cases.append({"name": name, "state": state})
    cases.extend([
        {"name": "unsafe-integer", "state": raw_cnf([["clause", SAFE + 1]])},
        {"name": "boolean-literal", "state": raw_cnf([["clause", True]])},
    ])
    results = node({"operation": "candidates", "cases": cases})
    assert len(results) == len(cases)
    compiled = {}
    local_instances = 0
    maximum_branching = 0
    instance_records = []
    for case, result in zip(cases, results):
        assert case["name"] == result["name"]
        if case["name"] in ("unsafe-integer", "boolean-literal"):
            assert "error" in result, "Grammar accepted " + case["name"]
            instance_records.append({"name": case["name"], "outcome": "grammar rejected", "error": result["error"]})
            continue
        expected = independent_instances(case["state"])
        assert result.get("candidates") == expected, "Candidate/oracle mismatch: " + case["name"]
        compiled[canonical(case["state"])] = result["candidates"]
        count = len(expected)
        local_instances += count
        maximum_branching = max(maximum_branching, count)
        if source_domain(case["state"]):
            variables = sorted({abs(x) for c in case["state"][1][1:] for x in c[1:]})
            before_models = models(case["state"], variables)
            assert count <= math.comb(len(case["state"][1]) - 1, 2)
            for target in expected:
                assert source_domain(target["state"])
                assert len(target["state"][1]) == len(case["state"][1]) + 1
                assert {abs(x) for c in target["state"][1][1:] for x in c[1:]} <= set(variables)
                assert models(target["state"], variables) == before_models
                assert target["bidirectional"] is False
        instance_records.append({"name": case["name"], "state": case["state"], "targets": count,
                                 "domain_valid": source_domain(case["state"]), "exact_oracle_agreement": True})
    save("local-rule-checks.json", {"status": "ok", "cases": instance_records, "verified_instances": local_instances})

    rows = []
    sat_count = 0
    for mask, case in enumerate(cases[:512]):
        state = case["state"]
        valuations = models(state, [1, 2])
        sat_count += bool(valuations)
        independent_closure = closure_by_sets(state)
        current, steps = state, 0
        while compiled[canonical(current)]:
            current = compiled[canonical(current)][0]["state"]
            steps += 1
            assert steps <= 9 - (len(state[1]) - 1)
        assert current == independent_closure
        empty = ["clause"] in current[1][1:]
        assert empty == (not valuations), "Resolution/truth-table disagreement at mask " + str(mask)
        closure_mask = sum(1 << i for i, c in enumerate(universe) if c in current[1][1:])
        all_values = list(itertools.product((False, True), repeat=2))
        model_mask = sum(1 << i for i, value in enumerate(all_values) if value in valuations)
        rows.append({"input_clause_mask": mask, "model_mask": model_mask, "satisfiable": bool(valuations),
                     "initial_targets": len(compiled[canonical(state)]), "saturation_steps": steps,
                     "closure_clause_mask": closure_mask, "empty_clause_derived": empty})
    save("exhaustive-two-variable.json", {"status": "ok", "clause_universe": universe,
        "valuation_order": [[False, False], [False, True], [True, False], [True, True]],
        "cnfs": 512, "satisfiable": sat_count, "unsatisfiable": 512 - sat_count, "results": rows})

    by_problem = {p["id"]: p for p in spec["problems"]}
    diamond = by_problem["diamond-refutation"]
    multipage = by_problem["multipage-refutation"]
    variants = [
        {"name": "diamond-reverse-order", "problem": diamond["id"],
         "selectors": [diamond["replay"][1], diamond["replay"][0], diamond["replay"][2]]},
        {"name": "same-resolvent-parents-a", "problem": multipage["id"],
         "selectors": [selector([1, 2], [-1], 1), *multipage["replay"]]},
        {"name": "same-resolvent-parents-b", "problem": multipage["id"],
         "selectors": [selector([1, 2], [-1, 2], 1), *multipage["replay"]]},
    ]
    analysis_requests = [
        {"name": "multipage-complete", "problem": "multipage-refutation", "budget": 32, "expected": "reachable"},
        {"name": "diamond-complete", "problem": "diamond-refutation", "budget": 64, "expected": "reachable"},
        {"name": "satisfiable-moving-complete", "problem": "satisfiable-moving", "budget": 2, "expected": "dead"},
        {"name": "satisfiable-moving-bounded", "problem": "satisfiable-moving", "budget": 1, "expected": "unknown"},
        {"name": "tautological-resolvents-dead", "problem": "tautological-resolvents", "budget": 1, "expected": "dead"},
        {"name": "chain-bounded", "problem": "chain-refutation", "budget": 1, "expected": "unknown"},
        {"name": "empty-conjunction-dead", "problem": "empty-conjunction", "budget": 1, "expected": "dead"},
        {"name": "empty-clause-goal", "problem": "empty-clause", "budget": 1, "expected": "reachable"},
    ]
    artifacts = node({"operation": "artifacts", "variants": variants, "analyses": analysis_requests})
    checker_records = []

    def checked(name, problem, kind, value, *, accepted=True, goal=False):
        path = save(name + "." + kind + ".json", value)
        command = [sys.executable, "-I", str(ROOT / "checker.py"), "--spec", str(SPEC),
                   "--problem", problem, "--" + kind, str(path)]
        if goal:
            command.append("--require-goal")
        result = run(command)
        assert (result.returncode == 0) == accepted, "Unexpected checker result for " + path.name + ": " + result.stdout + result.stderr
        output = json.loads(result.stdout)
        assert output["status"] == ("ok" if accepted else "error")
        checker_records.append({"artifact": str(path.relative_to(ROOT)), "accepted": accepted,
            "require_goal": goal, "checker_result": output})

    proof_map = {}
    for proof in artifacts["proofs"]:
        name, problem = proof["name"], proof["problem"]
        proof_map[name] = proof
        history = proof["history"]
        assert history["goal_reached"] == (["clause"] in history["final"][1][1:])
        assert history["goal_reached"] == (not models(history["final"]))
        checked(name, problem, "history", history, goal=history["goal_reached"])
        checked(name, problem, "canonical", proof["canonical"], goal=history["goal_reached"])
        if not history["goal_reached"]:
            checked(name + "-goal-rejected", problem, "history", history, accepted=False, goal=True)
        for index, packet in enumerate(proof["initial_packets"]):
            checked(name + "-initial-page-" + str(index), problem, "targets", packet)
        for index, packet in enumerate(proof["packets"]):
            checked(name + "-step-" + str(index + 1), problem, "targets", packet)
        for transition in proof["transitions"]:
            assert transition in independent_instances(transition["before"])

    page_proof = proof_map["multipage-refutation"]
    assert page_proof["initial_packets"][0]["total"] == 5
    assert [len(x["targets"]) for x in page_proof["initial_packets"]] == [4, 1]
    assert page_proof["history"]["steps"][0]["page"] == 1
    order_a, order_b = proof_map["diamond-refutation"], proof_map["diamond-reverse-order"]
    assert order_a["history"]["final"] == order_b["history"]["final"]
    assert order_a["canonical"]["canonical"] != order_b["canonical"]["canonical"]
    premise_a, premise_b = proof_map["same-resolvent-parents-a"], proof_map["same-resolvent-parents-b"]
    assert premise_a["history"]["steps"] != premise_b["history"]["steps"]
    assert premise_a["canonical"] == premise_b["canonical"]
    canonical_result = {
        "status": "ok", "all_paths_are_root": True, "declared_inverse": None,
        "strict_clause_count_increase_precludes_reverse": True,
        "different_addition_orders_same_final": True, "different_addition_orders_distinct_canonical": True,
        "different_parents_same_resolvent_distinct_raw_steps": True,
        "different_parents_same_resolvent_identical_canonical": True,
        "limitation": "Frozen nonbidirectional canonical letters omit parameter bindings; they retain state-transition identity, not all parent-selection provenance.",
    }
    save("canonical-identity.json", canonical_result)

    analysis_records = []
    for request, result in zip(analysis_requests, artifacts["analyses"]):
        report = result["report"]
        assert result["name"] == request["name"] and report["status"] == request["expected"]
        if report["status"] == "dead":
            assert report["truncated"] is False
            assert models(report["state"])
        if report["status"] == "reachable":
            assert not models(report["state"])
        if request["name"] == "satisfiable-moving-complete":
            assert len(report["nodes"]) == 2 and len(report["edges"][0]) == 1
        checked(result["name"], request["problem"], "analysis", report)
        analysis_records.append({"name": result["name"], "status": report["status"],
                                 "nodes": len(report["nodes"]), "truncated": report["truncated"]})

    # Forged packets use full protocol-shaped targets, rather than malformed stubs.
    for problem_id, positive, negative, pivot in [
        ("tautological-resolvents", [1, 2], [-1, -2], 1),
        ("no-complement", [1, 2], [1, 3], 1),
        ("already-known", [1, 2], [-1, 2], 1),
    ]:
        source = by_problem[problem_id]["initial"]
        r = clause((set(positive) - {pivot}) | (set(negative) - {-pivot}))
        successor = ["cnf", ["clauses", *ordered([*source[1][1:], r])]]
        c, d = clause(positive), clause(negative)
        params = {"?C": c, "?D": d, "?pivot": pivot, "?R": r}
        target = {"id": canonical(["resolve", [], params]), "rule": "resolve", "path": [], "handle": [],
            "params": params, "before": source, "after": successor, "state": successor,
            "semantic": "equivalence", "search": "forward", "bidirectional": False,
            "evidence": ["resolution", pivot, c, d, r], "slot": 0, "point": [140, 490]}
        forged = copy.deepcopy(proof_map[problem_id]["initial_packets"][0])
        forged["targets"] = [target]
        forged["total"] = 1
        checked("rejected-" + problem_id, problem_id, "targets", forged, accepted=False)
    forged_canonical = copy.deepcopy(order_a["canonical"])
    forged_canonical["canonical"][0], forged_canonical["canonical"][1] = forged_canonical["canonical"][1], forged_canonical["canonical"][0]
    forged_canonical["derivation_key"] = digest(forged_canonical["canonical"])
    checked("rejected-dependent-letter-swap", "diamond-refutation", "canonical", forged_canonical, accepted=False, goal=True)
    wrong_page = copy.deepcopy(page_proof["history"])
    wrong_page["steps"][0]["page"] = 0
    checked("rejected-wrong-target-page", "multipage-refutation", "history", wrong_page, accepted=False, goal=True)
    false_dead = copy.deepcopy(artifacts["analyses"][3]["report"])
    assert false_dead["status"] == "unknown" and false_dead["truncated"]
    false_dead["status"] = "dead"
    checked("rejected-budget-as-dead", "satisfiable-moving", "analysis", false_dead, accepted=False)

    frozen_after = freeze_check()
    save("checker-results.json", {"status": "ok", "invocations": checker_records})
    summary = {
        "status": "ok", "suite": "post-freeze-holdout", "verified_utc": datetime.now(timezone.utc).isoformat(),
        "calculus": spec["name"], "spec_file_sha256": hashlib.sha256(SPEC.read_bytes()).hexdigest(),
        "spec_digest": digest(spec), "freeze_manifest_sha256": FROZEN_SHA,
        "freeze_before": frozen_before, "freeze_after": frozen_after, "selection": selection,
        "independence": "Set-theoretic Python resolver and Boolean truth tables do not interpret rule expressions. Compiler uses Node; checker uses isolated Python subprocesses and is never imported.",
        "exhaustive_cnfs": 512, "satisfiable_cnfs": sat_count, "unsatisfiable_cnfs": 512 - sat_count,
        "additional_valid_cases": 66, "source_guard_rejections": len(malformed), "grammar_rejections": 2,
        "exact_candidate_cases": len(cases) - 2, "verified_rule_instances": local_instances,
        "max_observed_root_branching": maximum_branching, "public_problems": len(spec["problems"]),
        "saved_proof_variants": len(artifacts["proofs"]), "analysis_cases": analysis_records,
        "canonical_identity": canonical_result,
        "checker_invocations": len(checker_records),
        "accepted_artifacts": sum(r["accepted"] for r in checker_records),
        "rejected_artifacts": sum(not r["accepted"] for r in checker_records),
        "evidence_directory": "reports/holdout", "reproduce": "python3 -I verify_holdout.py",
    }
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, separators=(",", ":")))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        SUMMARY.parent.mkdir(parents=True, exist_ok=True)
        SUMMARY.write_text(json.dumps({"status": "error", "suite": "post-freeze-holdout", "error": str(error)}, indent=2) + "\n")
        raise
