#!/usr/bin/env python3
"""Bounded exhaustive native algebra, query and return checks for round 04.

All 256 ordered pairs of Boolean binary laws, all eight assignments to three
distinct records, and a two-stage circuit are tested. Repeated-reference
controls add all 16 laws and four assignments to two records. No large model
collection is stored: this script regenerates it and writes aggregate evidence.
"""
from __future__ import annotations

from itertools import product
import json
from pathlib import Path
import time

import context_synthesis as producer
from reference_model import eligible_scopes, native_model, target_sets
from test_reference import boolean_circuit
from verify_model import verify_atlas, verify_commit, verify_model, verify_query


ROOT = Path(__file__).resolve().parent


def sources():
    for first, second in product(range(16), repeat=2):
        for values in product(("0", "1"), repeat=3):
            yield "composed", boolean_circuit(first, second, values)
    for law in range(16):
        for values in product(("0", "1"), repeat=2):
            yield "repeated_reference", boolean_circuit(law, values=values, repeated=True)


def run():
    started = time.monotonic()
    counts = {"models": 0, "composed_models": 0, "repeated_reference_models": 0,
              "polynomial_function_certificates": 0, "initial_scope_profiles": 0,
              "native_profile_values": 0, "achievement_queries": 0,
              "achievement_realizations": 0, "substitution_queries": 0,
              "native_commits": 0, "dynamic_atlas_checks": 0,
              "dynamic_scope_profiles": 0, "stale_atlas_rejections": 0}
    for family, source in sources():
        native = native_model(source)
        model = producer.compile_source(source)
        checked = verify_model(source, model)
        state = producer.initial_state(model)
        atlas = producer.derive_profiles(model, state)
        verify_atlas(source, model, state, atlas)
        counts["models"] += 1
        counts[f"{family}_models"] += 1
        counts["polynomial_function_certificates"] += checked["polynomial_functions"]
        counts["initial_scope_profiles"] += checked["scope_profiles"]
        counts["native_profile_values"] += checked["native_substitution_values"]
        for selected, record in native["inputs"].items():
            if not record["editable"]:
                continue
            for targets in target_sets(native):
                for require_change in (False, True):
                    specification = {"p": selected, "kind": "achievement", "scope_mode": "discover",
                                     "targets": list(targets), "require_change": require_change}
                    result = producer.query(model, state, atlas=atlas, **specification)
                    checked_query = verify_query(source, model, state, specification, result)
                    counts["achievement_queries"] += 1
                    counts["achievement_realizations"] += checked_query["realizations"]
        # These are all generator actions on every native assignment, including
        # genuine updates and permitted no-op assignments. Returning through the
        # public reader API must update the exact native record set.
        for scope in eligible_scopes(native):
            selected = scope[0]
            sort = native["inputs"][selected]["sort"]
            for value in native["sorts"][sort]:
                specification = {"p": selected, "kind": "substitution", "scope_mode": "chosen",
                                 "scope": list(scope), "value": value, "require_change": False}
                result = producer.query(model, state, atlas=atlas, **specification)
                verify_query(source, model, state, specification, result)
                returned = producer.commit(model, state, result)
                verify_commit(source, model, state, specification, result, returned)
                counts["substitution_queries"] += 1
                counts["native_commits"] += 1
                resumed = producer.derive_profiles(model, returned["state"])
                checked_atlas = verify_atlas(source, model, returned["state"], resumed)
                counts["dynamic_atlas_checks"] += 1
                counts["dynamic_scope_profiles"] += checked_atlas["scope_profiles"]
                try:
                    producer.query(model, returned["state"], atlas=atlas, **specification)
                except ValueError:
                    counts["stale_atlas_rejections"] += 1
                else:
                    raise AssertionError("An old assignment-version atlas was silently reused after native return")
        if counts["models"] % 256 == 0:
            print(json.dumps({"progress_models": counts["models"], "queries": counts["achievement_queries"],
                              "commits": counts["native_commits"]}), flush=True)
    if counts["models"] != 2112 or counts["native_commits"] != counts["stale_atlas_rejections"]:
        raise AssertionError("The declared exhaustive matrix was not completed")
    result = {"schema": "q128-04.exhaustive-verification/1", "status": "all_exhaustive_checks_passed", **counts,
              "elapsed_seconds": round(time.monotonic() - started, 6),
              "scope": "All Boolean binary laws in the stated circuit forms, every typed native assignment, every eligible scope/value generator, all output target sets and change flags for every selected native input. Dynamic profiles and stale-version rejection are checked after every generator return. General finite-domain and all-finite-interaction claims rely on THEORY.md."}
    (ROOT / "exhaustive-results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)
    return result


if __name__ == "__main__":
    run()
