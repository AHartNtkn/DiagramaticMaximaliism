#!/usr/bin/env python3
"""Complete entry point for the independent offline native/source audit.

Runs three separate audit implementations, none of which imports or executes
investigator code, a native evaluator, the constructor, or the transport test.
All generated results are written under review; historical files are read-only.
Use replay_b_selected_frames.py separately for the frozen B pixel replay check.
"""

from hashlib import sha256
import json
from pathlib import Path

import verify_a_independently
import verify_b_independently
import verify_source_provenance


ROOT = Path(__file__).resolve().parents[1]


def read(relative):
    return json.loads((ROOT / relative).read_text())


def main():
    verify_source_provenance.main()
    verify_a_independently.main()
    verify_b_independently.main()
    a = read("review/a-independent-results.json")
    b = read("review/b-independent-results.json")
    source = read("review/source-provenance-results.json")
    roles = {**a["ledger_results"], **b["ledgers"]}
    expected = {"reader_a": 39, "comparison_a": 36, "reader_b": 44, "comparison_b": 40}
    if {role: result["charged"] for role, result in roles.items()} != expected:
        raise AssertionError("Combined role accounting differs")
    ledger_index = read("evidence/ledger-index.json")["ledgers"]
    expected_entries = {**expected, "custodian-transport-validation": 258}
    if set(ledger_index) != set(expected_entries):
        raise AssertionError("Ledger correction index has unexpected roles")
    for role, entries in expected_entries.items():
        record = ledger_index[role]
        relative = "custodian/ledgers/" + sha256(role.encode()).hexdigest() + ".jsonl"
        payload = (ROOT / relative).read_bytes()
        if record != {"path": relative, "entries": entries, "sha256": sha256(payload).hexdigest()}:
            raise AssertionError("Ledger correction index differs for " + role)
    # Confirm all sealed history still agrees after every audit has completed.
    sealed_count = 0
    for name in ("a", "b"):
        seal = read(f"evidence/{name}-encounters-sealed.json")
        for relative, expected_hash in seal["files"].items():
            if sha256((ROOT / relative).read_bytes()).hexdigest() != expected_hash:
                raise AssertionError("Historical artifact changed: " + relative)
            sealed_count += 1
    result = {
        "status": "PASS_WITH_DOCUMENTARY_QUALIFICATIONS",
        "native_evaluator_calls": 0,
        "constructor_or_transport_validator_executions": 0,
        "historical_sealed_files_rechecked_after_audit": sealed_count,
        "historical_files_modified": False,
        "post_encounter_ledger_index_verified": "evidence/ledger-index.json",
        "native_cells_independently_rebuilt_from_source_definitions": source["independently_reconstructed_native_cells"],
        "A": {"native_cells": 162, "initial_cells_force_entire_labeled_arithmetic": 36,
              "symmetry_counts": {"sum": a["automorphisms"]["addition"], "product": a["automorphisms"]["multiplication"], "both": a["automorphisms"]["joint"]},
              "reader_three_new_cells_are_corroborations": True,
              "detail": "review/a-independent-results.json", "audit": "review/A-NATIVE-AUDIT.md"},
        "B": {"native_cells": 100, "initial_labeled_completions": b["initial_completion_family"]["checked_law_satisfying_distinct_tables"],
              "reader_survivor_counts": b["initial_completion_family"]["reader_sequential_survivor_counts"],
              "comparison_survivor_counts": b["initial_completion_family"]["comparison_sequential_survivor_counts"],
              "nonempty_ideals": len(b["native_result"]["two_sided_ideals"]), "congruences": len(b["native_result"]["congruences"]),
              "minimum_partial_bijection_states": b["native_result"]["minimum_partial_bijection_state_count"],
              "detail": "review/b-independent-results.json", "audit": "review/B-NATIVE-AUDIT.md"},
        "investigator_charged_requests": expected,
        "investigator_total_charged_requests": sum(expected.values()),
        "custodian_transport_charged_requests_separate": source["costs"]["transport_charged"],
        "source_provenance": {"detail": "review/source-provenance-results.json", "audit": "review/SOURCE-PROVENANCE-AUDIT.md"},
        "required_qualifications": [
            "A's three reader probes corroborate already derived consequences. Both A investigations independently finish a proof/computation inquiry from initially sufficient evidence.",
            "B's structure is already forced by its initial evidence. Its first fresh cell selects an inverse pairing among compatible labeled tables; later factor labels determine the coordinate bijection.",
            "B's release note guesses nonexistent plain-role ledger filenames; the actual SHA-256(role) ledger paths are supplied and verified in the audit.",
            "B export-copies logs and exports without rendering, despite the broad README promise; A historical card captions overflow. Any corrected instructions or renderer are later release versions.",
            "Comparison B disclosed reading source A's public schema section beyond its B-only instruction; its complete ledger contains no A request.",
            "The source custodian's affine-monoid rejection rationale has a 6-versus-9 count error; the uninstantiated rejected candidate does not affect either retained table.",
            "Source families were anticipated and native labels follow deterministic natural enumerations. No identifier-permutation robustness, zero total prior source requests, total-effort bound, speed advantage, or enforced information isolation is established."
        ],
    }
    destination = ROOT / "review" / "native-audit-results.json"
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "result": str(destination), "native_cells": 262,
                      "sealed_files": sealed_count, "investigator_charged_requests": expected,
                      "native_evaluator_calls": 0}, indent=2))


if __name__ == "__main__":
    main()
