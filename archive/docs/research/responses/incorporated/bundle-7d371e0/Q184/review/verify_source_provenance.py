#!/usr/bin/env python3
"""Offline audit of source commitments, construction data and reported costs.

This program does not import or run the constructor, native evaluator, or
transport validator. It writes only review/source-provenance-results.json.
"""

from collections import Counter
from datetime import datetime
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHECKS = Counter()


def check(condition, message, category):
    if not condition:
        raise AssertionError(message)
    CHECKS[category] += 1


def data(path):
    return (ROOT / path).read_bytes()


def read(path):
    return json.loads(data(path))


def rows(path):
    return [json.loads(line) for line in data(path).splitlines() if line.strip()]


def digest(value):
    return sha256(value).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def timestamp(value):
    return datetime.fromisoformat(value)


def main():
    commitments = read("sources/COMMITMENTS.json")
    for path, entry in commitments["files"].items():
        value = data(path)
        check(digest(value) == entry["sha256"] and len(value) == entry["bytes"], f"Committed bytes differ: {path}", "hashes")
    manifest_hash = digest(data("sources/COMMITMENTS.json"))
    check(manifest_hash == data("sources/COMMITMENTS.sha256").decode().split()[0], "Manifest anchor differs", "hashes")
    prefreeze = read("evidence/pre-source-freeze.json")
    for path, expected in prefreeze["sha256"].items():
        check(digest(data(path)) == expected, f"Pre-source freeze differs: {path}", "hashes")
    ready = read("sources/READY.json")
    cost = read("custodian/costs-and-completion.json")
    for key, path in [
        ("completion_cost_report_sha256", "custodian/costs-and-completion.json"),
        ("construction_events_at_completion_sha256", "custodian/construction-events.jsonl"),
        ("transport_validation_report_sha256", "custodian/transport-validation/report.json"),
        ("query_code_sha256", "sources/query.py"),
    ]:
        check(ready[key] == digest(data(path)), f"READY hash differs: {path}", "hashes")
    check(ready["manifest_sha256"] == manifest_hash, "READY manifest differs", "hashes")

    selection = rows("custodian/selection-chronology.jsonl")
    events = rows("custodian/construction-events.jsonl")
    initial_events = data("custodian/construction-events.initial.jsonl")
    check(data("custodian/construction-events.jsonl").startswith(initial_events), "Committed initial event snapshot is not a prefix", "chronology")
    counts = Counter(event["event"] for event in events)
    check(counts["native_generation_started"] == counts["native_generation_completed"] == 1, "Generation multiplicity differs", "chronology")
    generated = next(event for event in events if event["event"] == "native_generation_completed")
    generation_start = next(event for event in events if event["event"] == "native_generation_started")
    check(selection[0]["native_tables_instantiated"] == 0 if "native_tables_instantiated" in selection[0] else selection[0]["construction_costs_so_far"]["native_tables_instantiated"] == 0, "Pre-generation table count differs", "chronology")
    check(selection[1]["native_tables_instantiated"] == 0, "Pre-generation planning count differs", "chronology")
    chronology = [prefreeze["frozen_utc"], selection[0]["timestamp_utc"], selection[1]["timestamp_utc"], generation_start["timestamp_utc"], generated["timestamp_utc"], commitments["committed_utc"], ready["completed_utc"]]
    check(all(timestamp(x) < timestamp(y) for x, y in zip(chronology, chronology[1:])), "Source chronology order differs", "chronology")
    check(all(timestamp(a["timestamp_utc"]) <= timestamp(b["timestamp_utc"]) for a, b in zip(events, events[1:])), "Construction chronology decreases", "chronology")
    check(selection[0]["contract_sha256"] == digest(data("SOURCE-CONTRACT.md")), "Source contract differs", "hashes")

    native_a, native_b = read("custodian/native-A.json"), read("custodian/native-B.json")
    mappings = read("custodian/mappings.json")
    check(native_a["elements"] == [f"a{i}" for i in range(9)], "A enumeration differs", "construction")
    check(native_b["elements"] == [f"b{i}" for i in range(10)], "B enumeration differs", "construction")
    for i in range(9):
        check(mappings["A"]["elements"][f"a{i}"] == {"constant_coefficient": i % 3, "t_coefficient": i // 3}, "A label map differs", "construction")
    check(mappings["B"]["elements"]["b0"] == {"zero": True}, "B zero label differs", "construction")
    for i in range(1, 10):
        check(mappings["B"]["elements"][f"b{i}"] == {"row": (i - 1) // 3 + 1, "column": (i - 1) % 3 + 1}, "B label map differs", "construction")
    independently_rebuilt = {"A.sum": [], "A.product": [], "B.compose": []}
    for operation in ("sum", "product"):
        rebuilt = []
        for left in range(9):
            a, b = left % 3, left // 3
            row = []
            for right in range(9):
                c, d = right % 3, right // 3
                first, second = ((a + c) % 3, (b + d) % 3) if operation == "sum" else ((a * c + 2 * b * d) % 3, (a * d + b * c) % 3)
                value = f"a{first + 3 * second}"
                check(native_a["operations"][operation]["table"][left][right] == value, "A formula differs", "construction")
                row.append(value)
            rebuilt.append(row)
        independently_rebuilt[f"A.{operation}"] = rebuilt
    for left in range(10):
        row = []
        for right in range(10):
            if not left or not right:
                value = "b0"
            else:
                i, j = divmod(left - 1, 3)
                k, ell = divmod(right - 1, 3)
                value = f"b{1 + 3 * i + ell}" if j == k else "b0"
            check(native_b["operations"]["compose"]["table"][left][right] == value, "B formula differs", "construction")
            row.append(value)
        independently_rebuilt["B.compose"].append(row)
    check(generated["total_native_operation_cells_generated"] == 262, "Generated count differs", "costs")
    check(generated["native_operation_cells_generated"] == {"A.sum": 81, "A.product": 81, "B.compose": 100}, "Per-operation count differs", "costs")
    check(cost["native_generation"] == generated, "Cost generation copy differs", "costs")
    for output in generated["outputs"]:
        check(len(data(output["path"])) == output["bytes"] and digest(data(output["path"])) == output["sha256"], "Generation output differs", "hashes")
    for path, record in cost["committed_source_code_costs"].items():
        value = data(path)
        check(len(value) == record["bytes"] and len(value.splitlines()) == record["lines"] and digest(value) == record["sha256"], "Code-cost metadata differs", "costs")
    elapsed = (timestamp(cost["completed_utc"]) - timestamp(selection[0]["timestamp_utc"])).total_seconds()
    check(abs(elapsed - cost["elapsed_seconds_from_first_persisted_pre_generation_record"]) < 0.000001, "Completion interval differs", "costs")

    role = "custodian-transport-validation"
    ledger_path = f"custodian/ledgers/{digest(role.encode())}.jsonl"
    ledger = rows(ledger_path)
    previous = "0" * 64
    for number, entry in enumerate(ledger, 1):
        payload = {key: value for key, value in entry.items() if key != "entry_sha256"}
        check(digest(canonical(payload)) == entry["entry_sha256"] and entry["previous_sha256"] == previous, "Transport ledger hash chain differs", "transport")
        check(entry["attempt"] == number and entry["charged"] == (number <= 256) and entry["role"] == role, "Transport accounting differs", "transport")
        previous = entry["entry_sha256"]
    transport = read("custodian/transport-validation/report.json")
    statuses = Counter(entry["status"] for entry in ledger)
    successful_cells = {(entry["source"], entry["request"]["operation"], tuple(entry["request"]["args"])) for entry in ledger if entry["status"] == "ok"}
    check(len(ledger) == transport["total_attempts"] == 258, "Transport attempt count differs", "transport")
    check(sum(entry["charged"] for entry in ledger) == transport["charged_submissions"] == 256, "Transport charge count differs", "transport")
    check(statuses["ok"] == transport["successful_literal_records"] == 3 and len(successful_cells) == transport["distinct_successful_cells"] == 2, "Transport success count differs", "transport")
    check(statuses["budget_exhausted"] == transport["denied_attempts"] == 2, "Transport denial count differs", "transport")
    check(previous == transport["ledger_last_sha256"], "Transport final hash differs", "transport")
    invocations = [entry for entry in rows("custodian/interface-events.jsonl") if entry.get("role") == role]
    check(len(invocations) == cost["interface_invocation_count"] == 5, "Transport invocation count differs", "transport")
    check(sum(entry["wall_elapsed_ns"] for entry in invocations) == cost["interface_invocation_wall_elapsed_ns"], "Transport invocation time sum differs", "costs")
    check(cost["interface_validation"] == transport, "Transport cost report differs", "costs")
    first_investigative = {}
    for path in sorted((ROOT / "custodian/ledgers").glob("*.jsonl")):
        entries = [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]
        if entries and entries[0]["role"] != role:
            first_investigative[entries[0]["role"]] = entries[0]["timestamp_utc"]
            check(timestamp(ready["completed_utc"]) < timestamp(entries[0]["timestamp_utc"]), "Investigation preceded source completion", "chronology")
    check(set(first_investigative) == {"reader_a", "reader_b", "comparison_a", "comparison_b"}, "Unexpected investigative role", "chronology")

    affine_functions = {tuple((a * x + b) % 3 for x in range(3)) for a, b in product(range(3), repeat=2)}
    affine_bijections = {mapping for mapping in affine_functions if len(set(mapping)) == 3}
    check(len(affine_functions) == 9 and len(affine_bijections) == 6, "Affine candidate diagnosis differs", "candidate_diagnosis")
    # Native enumeration effects on the authors' frozen default choices.
    initial_a = read("instrument-a/initial-requests.json")
    initial_b = read("instrument-b/session/initial-requests.json")
    check({request["args"][0] for request in initial_a} == {"a0", "a4"}, "A default anchors differ", "enumeration_effects")
    check({tuple(request["args"]) for request in initial_b} == {(x, y) for x, y in product(native_b["elements"], repeat=2) if x in {"b0", "b1"} or y in {"b0", "b1"}}, "B default allocation differs", "enumeration_effects")
    multiplication = native_a["operations"]["product"]["table"]
    powers, value = [], "a1"
    for exponent in range(8):
        powers.append(value)
        value = multiplication[4][int(value[1:])]
    check(value == "a1" and len(set(powers)) == 8, "A middle-anchor orbit differs", "enumeration_effects")
    report = {
        "status": "PASS for preserved source commitments, reconstructed formulas, chronology consistency and reported measurable costs; one candidate-rationale error retained",
        "program": "review/verify_source_provenance.py", "native_evaluator_calls": 0,
        "constructor_or_transport_validator_executions": 0, "historical_files_modified": False,
        "checks_by_category": dict(CHECKS), "committed_files_checked": len(commitments["files"]),
        "source_chronology_utc": chronology, "first_investigative_requests_utc": first_investigative,
        "generation_events": counts["native_generation_completed"], "retained_sources": generated["retained_sources"],
        "independently_reconstructed_native_cells": 262,
        "native_label_enumeration": {"A": "Coefficient order a_(3b+a) = a + b*t; no permutation", "B": "Zero first, then row-major E_ij; no permutation"},
        "A_middle_anchor_a4_nonzero_orbit": powers,
        "B_first_two_anchors": {"b0": "absorbing zero", "b1": "E_11 diagonal idempotent"},
        "recorded_anticipation": selection[0]["anticipated_mathematics_before_tables"],
        "costs": {"generated_cells": 262, "generation_wall_elapsed_ns": generated["wall_elapsed_ns"], "generation_cpu_elapsed_ns": generated["process_cpu_elapsed_ns"], "generation_tracemalloc_peak_bytes": generated["tracemalloc_peak_bytes"], "source_preparation_recorded_interval_seconds": elapsed, "transport_ledger_path": ledger_path, "transport_invocations": len(invocations), "transport_attempts": len(ledger), "transport_charged": sum(entry["charged"] for entry in ledger), "transport_successful_records": statuses["ok"], "transport_distinct_successful_cells": len(successful_cells), "transport_status_counts": dict(statuses)},
        "candidate_error": {"recorded_phrase": "affine transformation monoid of the three-element field ... six elements", "all_affine_maps_count": len(affine_functions), "bijective_affine_maps_count": len(affine_bijections), "all_affine_maps": sorted(affine_functions), "effect": "Recorded rejected-candidate rationale is inaccurate unless interpreted as the affine group; no table for this candidate was instantiated."},
        "limitations": ["Hashes and self-authored timestamps verify the retained record, not the absence of unlogged actions or reads.", "No random source sampling, random native-label permutation, or blindness to source-family mathematics occurred.", "Source-family anticipation is disclosed and is compatible with the source contract; it is not proof of mathematical hint transfer to investigators.", "Generation process timing excludes prior model reasoning, model tokens/inference compute and tool-transport overhead; it is not total effort or runtime."]
    }
    target = ROOT / "review/source-provenance-results.json"
    target.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"status": report["status"], "output": str(target), "committed_files_checked": len(commitments["files"]), "native_cells_reconstructed": 262, "affine_maps": len(affine_functions), "affine_bijections": len(affine_bijections), "native_evaluator_calls": 0}, indent=2))


if __name__ == "__main__":
    main()
