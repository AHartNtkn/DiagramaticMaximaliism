#!/usr/bin/env python3
"""Translate the sealed later queries into independent JS/browser expectations."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

from build_reader_cases import native_expectation
from reference_model import native_model, eligible_scopes, response
from fresh.verify_native import native_whole

ROOT = Path(__file__).resolve().parent


def canonical_realizations(rows):
    return sorted(json.dumps({"scope": sorted(r["scope"]), "value": r["value"],
                              "whole": r["whole"], "assignment": r["assignment"]}, sort_keys=True) for r in rows)


def specification(spec):
    result = dict(spec)
    result["selected"] = result.pop("p")
    return result


def main():
    readings = json.loads((ROOT / "late-readings.json").read_text())
    choices = json.loads((ROOT / "late-query-commit.json").read_text())
    read_commit = json.loads((ROOT / "late-readings-commit.json").read_text())
    assert read_commit["reading_sha256"] == sha256((ROOT / "late-readings.json").read_bytes()).hexdigest()
    assert read_commit["query_commit_sha256"] == sha256((ROOT / "late-query-commit.json").read_bytes()).hexdigest()
    assert readings["fresh_source_or_spec_consulted"] is False
    groups, route_checks = [], 0
    for alias, info in readings["model_info"].items():
        model_path = ROOT / info["path"]
        assert sha256(model_path.read_bytes()).hexdigest() == info["sha256"]
        native = native_model(json.loads((ROOT / "fresh" / model_path.name).read_text()))
        names = ["initial"] + sorted(n for n in readings["states"][alias] if n != "initial")
        states = []
        for name in names:
            state = readings["states"][alias][name]
            profiles = [{"scope": sorted(k), "values": list(response(native, k, state["assignment"]))}
                        for k in eligible_scopes(native, state["assignment"])]
            states.append({"name": name, "state": state, "profiles": profiles})
        cases = []
        for q in readings["queries"]:
            if q["model"] != alias:
                continue
            spec = specification(q["specification"])
            expected = native_expectation(native, q["state"]["assignment"], spec)
            assert canonical_realizations(expected["realizations"]) == canonical_realizations(q["result"]["realizations"])
            assert sorted(map(sorted, expected["minimal_successful_scopes"])) == sorted(map(sorted, q["result"]["minimal_successful_scopes"]))
            for row in expected["realizations"]:
                assert native_whole(row["assignment"], law="maximum" if alias == "minimax" else "sum") == row["whole"]
                route_checks += 1
            preferred = next(({"scope": c["scope"], "value": c["value"]} for c in choices["planned_choices"]
                              if c["after_query"] == q["id"] and alias in c["models"]), None)
            setup = []
            if q["state_name"] == "after_collective_zero":
                previous = next(x for x in choices["queries"] if x["id"] == "q02_discover_zero")
                selected = next(x for x in choices["planned_choices"] if x["state_name"] == "after_collective_zero")
                setup.append({"specification": specification(previous["specification"]),
                              "choice": {"scope": selected["scope"], "value": selected["value"]}})
            cases.append({"id": q["id"], "state_index": names.index(q["state_name"]),
                          "starting_version": q["state"]["version"], "specification": spec,
                          "preferred_choice": preferred, "setup_steps": setup, "expected": expected})
        groups.append({"model_path": info["path"], "model_id": info["model_id"], "model_sha256": info["sha256"],
                       "states": states, "cases": cases})
    report = {"schema": "q128-04.independent-reader-cases/1", "models": groups,
              "late_readings_sha256": sha256((ROOT / "late-readings.json").read_bytes()).hexdigest(),
              "late_query_commit_sha256": sha256((ROOT / "late-query-commit.json").read_bytes()).hexdigest(),
              "native_route_readback_checks": route_checks,
              "provenance": "Native expectations were generated after the independent mark readings were sealed. Both recursive native table semantics and original directed-path enumeration check every returned assignment."}
    (ROOT / "late-reader-cases.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"models": len(groups), "queries": sum(len(g["cases"]) for g in groups), "native_route_readback_checks": route_checks}))


if __name__ == "__main__":
    main()
