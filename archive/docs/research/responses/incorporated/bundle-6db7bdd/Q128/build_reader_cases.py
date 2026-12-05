#!/usr/bin/env python3
"""Generate independent native expectations for the separate JavaScript reader."""
from __future__ import annotations

from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from reference_model import native_model, eligible_scopes, response, substitute, achievement

ROOT = Path(__file__).resolve().parent


def native_expectation(native, values, spec):
    p, mode = spec["selected"], spec["scope_mode"]
    if spec["kind"] == "achievement":
        answer = achievement(native, p, spec["targets"], values,
                             commitment=mode, scope=spec.get("scope") if mode == "chosen" else None,
                             genuine_change=spec["require_change"])
        rows, minima = answer["realizations"], answer["minimal_scopes"]
    else:
        scopes = eligible_scopes(native, values, p)
        if mode == "one":
            scopes = ((p,),)
        elif mode == "chosen":
            scopes = (tuple(spec["scope"]),)
        rows = [substitute(native, values, k, spec["value"], p) for k in scopes
                if not spec["require_change"] or spec["value"] != values[p]]
        successful = {tuple(row["scope"]) for row in rows}
        minima = [k for k in successful if not any(set(j) < set(k) for j in successful)]
    return {
        "realizations": [{"scope": sorted(r["scope"]), "value": r["value"],
                          "whole": r["output"], "assignment": r["assignment"]} for r in rows],
        "minimal_successful_scopes": sorted(map(sorted, minima)),
    }


def build_control_cases():
    groups = []
    for source_path in sorted((ROOT / "controls").glob("*.json")):
        model_path = ROOT / "models" / source_path.name
        source, model = json.loads(source_path.read_text()), json.loads(model_path.read_text())
        native = native_model(source)
        assignments = [native["initial_assignment"]]
        if source_path.stem == "word":
            assignments.append({p: "B" for p in native["inputs"]})
        if source_path.stem == "mask":
            assignments.append({"x": "1", "y": "0"})
        states, cases = [], []
        for state_index, values in enumerate(assignments):
            state = {"model_id": model["model_id"], "version": state_index, "assignment": values}
            profiles = [{"scope": sorted(k), "values": list(response(native, k, values))}
                        for k in eligible_scopes(native, values)]
            states.append({"state": state, "profiles": profiles})
            for p, record in native["inputs"].items():
                if not record["editable"]:
                    continue
                modes = [("one", None), ("discover", None)] + [
                    ("chosen", sorted(k)) for k in eligible_scopes(native, values, p)]
                targets = native["sorts"][native["output_sort"]]
                target_sets = [[], list(targets)] + [[v] for v in targets]
                for mode, scope in modes:
                    for change in (False, True):
                        specifications = [
                            {"selected": p, "scope_mode": mode, "scope": scope,
                             "kind": "achievement", "targets": ts, "require_change": change}
                            for ts in target_sets
                        ] + [
                            {"selected": p, "scope_mode": mode, "scope": scope,
                             "kind": "substitution", "value": value, "require_change": change}
                            for value in native["sorts"][record["sort"]]
                        ]
                        for spec in specifications:
                            cases.append({"state_index": state_index, "specification": spec,
                                          "expected": native_expectation(native, values, spec)})
        groups.append({"model_path": str(model_path.relative_to(ROOT)), "model_id": model["model_id"],
                       "model_sha256": sha256(model_path.read_bytes()).hexdigest(),
                       "source_sha256": sha256(source_path.read_bytes()).hexdigest(),
                       "states": states, "cases": cases})
    return {"schema": "q128-04.independent-reader-cases/1", "models": groups,
            "provenance": "Expected native results use reference_model.py only, without importing the compiler or JavaScript reader."}


def main():
    result = build_control_cases()
    (ROOT / "reader-cases.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"models": len(result["models"]), "queries": sum(len(g["cases"]) for g in result["models"])}))


if __name__ == "__main__":
    main()
