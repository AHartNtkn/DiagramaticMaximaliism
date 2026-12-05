#!/usr/bin/env python3
"""Audit the already sealed late readings against original native path semantics.

This is deliberately a second phase. It requires the choice and reading seals
to exist before it opens fresh source data. It never imports the producer.
"""
from __future__ import annotations

from datetime import datetime
from itertools import product
import hashlib
import json
from pathlib import Path

from reference_model import all_assignments, evaluate, native_model
from verify_model import verify_commit, verify_model, verify_query, verify_rebase, verify_state


ROOT = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def native_paths(network):
    outgoing = {vertex: [] for vertex in network["vertices"]}
    for edge in network["edges"]:
        outgoing[edge["from"]].append((edge["id"], edge["to"]))
    paths = []

    def visit(vertex, records, vertices):
        if vertex == network["destination"]:
            paths.append(tuple(records))
            return
        for record, target in outgoing[vertex]:
            require(target not in vertices, "The native network is not acyclic")
            visit(target, records + [record], vertices | {target})

    visit(network["source"], [], {network["source"]})
    require(paths, "The native network has no complete path")
    return tuple(paths)


def path_score(paths, values, law, high_representative=2):
    decode = {"0": 0, "1": 1, "2+": high_representative}
    scored = [(path, sum(decode[values[edge]] for edge in path) if law == "sum"
               else max(decode[values[edge]] for edge in path)) for path in paths]
    best = min(value for _, value in scored)
    category = "0" if best == 0 else "1" if best == 1 else "2+"
    return category, {"law": law, "category": category,
                      "representative_for_2_plus": high_representative,
                      "route_scores": [{"records": list(path), "representative_score": value} for path, value in scored],
                      "best_representative_routes": [list(path) for path, value in scored if value == best],
                      "qualification": "The score category is native and exact. Scores above one shown here use an explicit integer representative; the 2+ category does not reveal an uncapped exact cost."}


def run():
    choice_path, reading_path = ROOT / "late-query-commit.json", ROOT / "late-readings.json"
    choice = json.loads(choice_path.read_text())
    readings = json.loads(reading_path.read_text())
    seal = json.loads((ROOT / "late-readings-commit.json").read_text())
    start = json.loads((ROOT / "late-native-audit-start.json").read_text())
    freeze = json.loads((ROOT / "fresh" / "model-freeze.json").read_text())
    times = [datetime.fromisoformat(record[field]) for record, field in
             ((freeze, "committed_utc"), (choice, "committed_utc"), (seal, "committed_utc"), (start, "started_utc"))]
    require(times == sorted(times) and len(set(times)) == len(times), "Fresh query, reading and native-audit chronology is not strict")
    require(seal["query_commit_sha256"] == sha(choice_path) and seal["reading_sha256"] == sha(reading_path)
            and readings["query_commit_sha256"] == sha(choice_path), "A committed query or reading was changed before native audit")
    require(not choice["fresh_native_source_or_spec_inspected"] and not readings["fresh_source_or_spec_consulted"], "The late-choice discovery boundary was not preserved")
    require(readings["status"] == "all_precommitted_mark_readings_completed", "The sealed reading did not complete")
    sources, models, natives = {}, {}, {}
    model_checks = {}
    for alias, item in readings["model_info"].items():
        require(sha(ROOT / item["path"]) == item["sha256"], "A frozen model changed")
        models[alias] = json.loads((ROOT / item["path"]).read_text())
        sources[alias] = json.loads((ROOT / "fresh" / f"capped-paths-{alias}.json").read_text())
        natives[alias] = native_model(sources[alias])
        model_checks[alias] = verify_model(sources[alias], models[alias])
    network = json.loads((ROOT / "fresh" / "native-network.json").read_text())
    paths = native_paths(network)
    require({edge["id"] for edge in network["edges"]} == set(natives["base"]["inputs"]), "Native graph and algebra input records are not the same records")
    complete_native_checks = 0
    representative_checks = 0
    for values in all_assignments(natives["base"]):
        summed, _ = path_score(paths, values, "sum")
        bottleneck, _ = path_score(paths, values, "maximum")
        require(evaluate(natives["base"], values) == summed == evaluate(natives["expanded"], values), "Circuit presentation disagrees with complete native routes")
        require(evaluate(natives["minimax"], values) == bottleneck, "Changed law disagrees with native minimax routes")
        complete_native_checks += 3
        for law, expected in (("sum", summed), ("maximum", bottleneck)):
            require(path_score(paths, values, law, high_representative=7)[0] == expected, "An unreported exact high edge cost changes the claimed native category")
            representative_checks += 1
    queries = {}
    query_checks = []
    for event in readings["queries"]:
        alias = event["model"]
        queries[(alias, event["id"])] = event
        checked = verify_query(sources[alias], models[alias], event["state"], event["specification"], event["result"])
        native_answers = []
        for answer in event["result"]["realizations"]:
            actual, explanation = path_score(paths, answer["assignment"], "maximum" if alias == "minimax" else "sum")
            require(actual == answer["whole"], "A late returned realization fails the original native path question")
            native_answers.append({"scope": answer["scope"], "value": answer["value"], "whole": actual,
                                   "assignment": answer["assignment"], "native_route_evidence": explanation})
        query_checks.append({"id": event["id"], "model": alias, **checked,
                             "minimal_successful_scopes": event["result"]["minimal_successful_scopes"],
                             "native_answers": native_answers})
    return_checks = []
    for event in readings["returns"]:
        alias = event["model"]
        query = queries[(alias, event["query_id"])]
        checked = verify_commit(sources[alias], models[alias], event["before_state"], query["specification"],
                                query["result"], event["result"], event["choice_index"])
        actual, explanation = path_score(paths, event["result"]["state"]["assignment"], "sum")
        require(actual == event["result"]["whole"], "Native return fails complete route scoring")
        return_checks.append({"model": alias, "state_name": event["state_name"], **checked,
                              "native_route_evidence": explanation})
    rebase_checks = []
    for event in readings["rebases"]:
        old, new = event["from_model"], event["to_model"]
        checked = verify_rebase(sources[old], models[old], event["old_record"], sources[new], models[new],
                                readings["states"][new][event["new_state_name"]], event["result"],
                                preserve=event["preserve"], scope_policy=event["scope_policy"])
        rebase_checks.append({"id": event["id"], "from_model": old, "to_model": new, **checked})
    for alias, states in readings["states"].items():
        for state in states.values():
            verify_state(natives[alias], models[alias], state)
    for name in ("q01_singleton_zero", "q02_discover_zero", "q03_retained_scope_one", "q04_discover_one"):
        left, right = queries[("base", name)], queries[("expanded", name)]
        def answers(event):
            return {(tuple(a["scope"]), a["value"], a["whole"], tuple(sorted(a["assignment"].items())))
                    for a in event["result"]["realizations"]}
        require(answers(left) == answers(right), "Presentation rewrite changed a late native commitment or answer")
    require(all(item["rejected"] for item in readings["stale_context_checks"]), "A stale context was accepted")
    result = {"schema": "q128-04.late-native-audit/1", "status": "all_late_native_checks_passed",
              "query_commit_sha256": sha(choice_path), "reading_sha256": sha(reading_path),
              "strict_model_choice_reading_audit_chronology": True, "compiler_imported": False,
              "original_native_paths": [list(path) for path in paths], "model_checks": model_checks,
              "complete_native_assignment_law_checks": complete_native_checks,
              "high_category_representative_checks": representative_checks,
              "query_executions_checked": len(query_checks), "native_returns_checked": len(return_checks),
              "qualified_rebases_checked": len(rebase_checks), "presentation_query_pairs_checked": 4,
              "queries": query_checks, "returns": return_checks, "rebases": rebase_checks,
              "interpretation_limits": ["Minimal scopes are minimal among successful scopes containing the selected record; a mandatory selected record can be outside the route whose score is zero.",
                                        "The native output is a capped score, not an assertion of a unique best route or an exact unbounded cost.",
                                        "Keeping category 2+ under the changed law means requesting that category of the newly named minimax score; it does not equate the underlying sum-cost and maximum-cost predicates."]}
    (ROOT / "late-native-audit.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("queries", "returns", "rebases", "model_checks")}, indent=2, sort_keys=True))
    return result


if __name__ == "__main__":
    run()
