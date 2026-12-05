#!/usr/bin/env python3
"""Execute the sealed late choices using compiled model marks only.

This script never opens a fresh native source, a native specification, or the
independent native evaluator. The immutable query-choice file is the input.
Original reading commitments are preserved when the deterministic replay runs.
"""
from __future__ import annotations

import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import context_synthesis as reader


ROOT = Path(__file__).resolve().parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def run():
    choice_path = ROOT / "late-query-commit.json"
    commitment = json.loads(choice_path.read_text())
    models, model_info = {}, {}
    for item in commitment["models"]:
        raw = (ROOT / item["path"]).read_bytes()
        require(sha(raw) == item["sha256"], "A native model changed after the query-selection seal")
        model = json.loads(raw)
        require(model["model_id"] == item["model_id"] and model["compiler_sha256"] == commitment["compiler_sha256"]
                and model["method_sha256"] == commitment["method_sha256"], "Compiled model is outside the sealed method/compiler")
        alias = Path(item["path"]).stem.removeprefix("capped-paths-")
        models[alias] = reader.reader_projection(model)
        model_info[alias] = item
    states = {alias: {"initial": reader.initial_state(model)} for alias, model in models.items()}
    initial_atlases = {alias: reader.derive_profiles(model, states[alias]["initial"]) for alias, model in models.items()}
    results, returns = {}, {}
    output = {"schema": "q128-04.late-readings/1", "status": "in_progress",
              "query_commit_sha256": sha(choice_path.read_bytes()), "model_info": model_info,
              "fresh_source_or_spec_consulted": False, "reader": "context_synthesis public mark-reading APIs",
              "states": states, "queries": [], "returns": [], "stale_context_checks": [], "rebases": [], "errors": []}
    failure = None
    try:
        for chosen_query in commitment["queries"]:
            for alias in chosen_query["models"]:
                model = models[alias]
                state = states[alias][chosen_query["state"]]
                specification = chosen_query["specification"]
                result = reader.query(model, state, **specification)
                key = (alias, chosen_query["id"])
                results[key] = result
                output["queries"].append({"id": chosen_query["id"], "model": alias,
                                          "state_name": chosen_query["state"], "state": copy.deepcopy(state),
                                          "specification": specification, "result": result})
                plan = next((plan for plan in commitment["planned_choices"]
                             if plan["after_query"] == chosen_query["id"] and alias in plan["models"]), None)
                if plan is None:
                    continue
                matching = [i for i, candidate in enumerate(result["realizations"])
                            if set(candidate["scope"]) == set(plan["scope"]) and candidate["value"] == plan["value"]]
                require(len(matching) == 1, "A precommitted native realization is unavailable or ambiguous")
                returned = reader.commit(model, state, result, choice_index=matching[0])
                states[alias][plan["state_name"]] = returned["state"]
                returns[key] = returned
                output["returns"].append({"query_id": chosen_query["id"], "model": alias,
                                          "before_state": copy.deepcopy(state), "state_name": plan["state_name"],
                                          "choice_index": matching[0], "result": returned})
                if chosen_query["id"] == "q02_discover_zero":
                    try:
                        reader.query(model, returned["state"], atlas=initial_atlases[alias], **specification)
                    except ValueError as exc:
                        output["stale_context_checks"].append({"model": alias, "rejected": True, "reason": str(exc)})
                    else:
                        raise AssertionError("The initial atlas was reused after native return")
        for alias in ("base", "expanded"):
            original_return = returns[(alias, "q02_discover_zero")]
            result = reader.rebase(models[alias], states[alias]["after_singleton_one"], original_return["record"],
                                   preserve="command", scope_policy="retain")
            output["rebases"].append({"id": "original_collective_role_after_second_return", "from_model": alias,
                                      "to_model": alias, "new_state_name": "after_singleton_one",
                                      "old_record": original_return["record"], "preserve": "command",
                                      "scope_policy": "retain", "result": result})
        old_record = results[("base", "q05_law_origin_command")]["record"]
        for preserve, policy in (("command", "retain"), ("effect", "retain"), ("effect", "rediscover")):
            result = reader.rebase(models["minimax"], states["minimax"]["initial"], old_record,
                                   preserve=preserve, scope_policy=policy)
            output["rebases"].append({"id": f"law_{preserve}_{policy}", "from_model": "base", "to_model": "minimax",
                                      "new_state_name": "initial", "old_record": old_record,
                                      "preserve": preserve, "scope_policy": policy, "result": result})
        output["status"] = "all_precommitted_mark_readings_completed"
    except Exception as exc:
        output["status"] = "reading_failed"
        output["errors"].append({"type": type(exc).__name__, "message": str(exc)})
        failure = exc
    reading_path = ROOT / "late-readings.json"
    raw = (json.dumps(output, indent=2, sort_keys=True) + "\n").encode()
    seal_path = ROOT / "late-readings-commit.json"
    seal = {"schema": "q128-04.late-readings-commit/1", "committed_utc": datetime.now(timezone.utc).isoformat(),
            "query_commit_sha256": sha(choice_path.read_bytes()), "reading_sha256": sha(raw),
            "reading_status": output["status"], "fresh_native_source_or_spec_inspected_before_this_first_reading_commit": False,
            "queries_preserved": len(output["queries"]), "returns_preserved": len(output["returns"]),
            "rebase_results_preserved": len(output["rebases"]), "failures_preserved": output["errors"]}
    if seal_path.exists():
        previous = json.loads(seal_path.read_text())
        require(reading_path.exists() and sha(reading_path.read_bytes()) == previous["reading_sha256"],
                "The original sealed late reading is missing or changed; replay will not replace it")
        require(previous["query_commit_sha256"] == seal["query_commit_sha256"] and previous["reading_sha256"] == seal["reading_sha256"],
                "Replay differs from the original sealed late reading; do not overwrite its chronology")
    else:
        if reading_path.exists():
            require(reading_path.read_bytes() == raw,
                    "An unsealed first-reading artifact differs; do not replace the recorded result")
        else:
            reading_path.write_bytes(raw)
        seal_path.write_text(json.dumps(seal, indent=2, sort_keys=True) + "\n")
    summary = {"status": output["status"], "reading_sha256": sha(raw),
               "queries": [{"id": event["id"], "model": event["model"], "status": event["result"]["status"],
                            "realizations": len(event["result"]["realizations"]),
                            "minimal_scopes": event["result"]["minimal_successful_scopes"]} for event in output["queries"]],
               "returns": [{"model": event["model"], "state": event["state_name"], "assignment": event["result"]["state"]["assignment"],
                            "whole": event["result"]["whole"]} for event in output["returns"]],
               "rebases": [{"id": event["id"], "status": event["result"]["status"],
                            "branch_count": len(event["result"].get("queries", []))} for event in output["rebases"]]}
    print(json.dumps(summary, indent=2, sort_keys=True))
    if failure is not None:
        raise failure
    return output


if __name__ == "__main__":
    run()
