#!/usr/bin/env python3
"""One-shot construction-time transport validation, not algebraic investigation."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import sys
import time

BASE = Path(__file__).resolve().parent.parent
PRIVATE = BASE / "custodian"
ROLE = "custodian-transport-validation"
WORK = PRIVATE / "transport-validation"


def run_case(name, source, requests, expected_status, malformed=False):
    request_path = WORK / (name + "-requests.json")
    request_path.write_text("[" if malformed else json.dumps(requests), encoding="utf-8")
    output_path = WORK / (name + "-records.jsonl")
    result = subprocess.run([sys.executable, str(BASE / "sources/query.py"), ROLE, source, "@" + str(request_path), "--out", str(output_path)], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if result.returncode != expected_status:
        raise AssertionError("Unexpected interface exit status for " + name)
    metadata = json.loads(result.stdout)
    if metadata.get("kind") != "acquisition_metadata" or "value" in metadata:
        raise AssertionError("File-output stdout was not exclusively acquisition metadata")
    if result.stderr:
        raise AssertionError("Unexpected stderr in file-output mode")
    lines = [json.loads(line) for line in output_path.read_text(encoding="utf-8").splitlines()]
    if hashlib.sha256(output_path.read_bytes()).hexdigest() != metadata["records_sha256"]:
        raise AssertionError("Output commitment mismatch")
    (WORK / (name + "-metadata.json")).write_text(json.dumps(metadata, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return metadata, lines


def main():
    started = time.perf_counter_ns()
    if WORK.exists():
        raise RuntimeError("Refusing to rerun construction-time source queries")
    role_hash = hashlib.sha256(ROLE.encode("utf-8")).hexdigest()
    if (PRIVATE / "ledgers" / (role_hash + ".jsonl")).exists():
        raise RuntimeError("Validation role already has a ledger")
    WORK.mkdir()
    schema = json.loads((BASE / "sources/schema.json").read_text(encoding="utf-8"))
    a = schema["sources"]["A"]["elements"][0]
    b = schema["sources"]["B"]["elements"][0]
    first_operation = next(iter(schema["sources"]["A"]["operations"]))
    second_operation = next(iter(schema["sources"]["B"]["operations"]))
    request_a = {"operation": first_operation, "args": [a, a]}
    meta_a, rows_a = run_case("literal-repeat-and-invalid", "A", [request_a, request_a, {"operation": "undeclared", "args": []}], 2)
    assert meta_a["budget_used"] == 3 and meta_a["charged_this_call"] == 3
    assert len(rows_a) == 3 and rows_a[0] == rows_a[1]
    assert set(rows_a[0]) == {"source", "operation", "args", "value"}
    assert rows_a[2]["error"]["code"] == "unknown_operation"
    meta_b, rows_b = run_case("second-source", "B", [{"operation": second_operation, "args": [b, b]}], 0)
    assert meta_b["budget_used"] == 4 and meta_b["charged_this_call"] == 1
    assert rows_b[0]["value"] in schema["sources"]["B"]["elements"]
    meta_bad, rows_bad = run_case("malformed-batch", "A", None, 2, malformed=True)
    assert meta_bad["budget_used"] == 5 and meta_bad["charged_this_call"] == 1
    assert rows_bad[0]["error"]["code"] == "invalid_batch"
    meta_limit, rows_limit = run_case("invalid-items-to-limit", "A", [{"operation": "undeclared", "args": []}] * 251, 2)
    assert meta_limit["budget_used"] == 256 and meta_limit["charged_this_call"] == 251
    assert all(row["error"]["code"] == "unknown_operation" for row in rows_limit)
    meta_denied, rows_denied = run_case("after-limit", "A", [request_a, request_a], 2)
    assert meta_denied["budget_used"] == 256 and meta_denied["budget_remaining"] == 0
    assert meta_denied["total_attempts"] == 258 and meta_denied["charged_this_call"] == 0
    assert all(row["error"]["code"] == "budget_exhausted" and "value" not in row for row in rows_denied)
    previous = "0" * 64
    entries = []
    ledger = PRIVATE / "ledgers" / (role_hash + ".jsonl")
    for position, line in enumerate(ledger.read_text(encoding="utf-8").splitlines(), 1):
        entry = json.loads(line)
        stored = entry.pop("entry_sha256")
        exact = json.dumps(entry, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        assert stored == hashlib.sha256(exact).hexdigest()
        assert entry["attempt"] == position and entry["previous_sha256"] == previous
        previous = stored
        entries.append(entry)
    assert len(entries) == 258 and sum(entry["charged"] for entry in entries) == 256
    report = {
        "event": "construction_time_transport_validation_completed",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "role": ROLE, "total_attempts": 258, "charged_submissions": 256,
        "successful_literal_records": 3, "distinct_successful_cells": 2,
        "denied_attempts": 2, "native_values_printed": False,
        "checks": ["literal record shape", "repeat charged separately", "invalid operation charged", "malformed batch charged", "cross-source combined allowance", "quota denial", "metadata-only file-output stdout", "output hash", "append-only hash-chain accounting"],
        "algebraic_property_searches": 0, "drawings": 0,
        "wall_elapsed_ns": time.perf_counter_ns() - started,
        "ledger_last_sha256": previous,
        "scope": "These are construction-time interface checks under an author role, before any investigative encounter. They do not choose or reject either native source."
    }
    (WORK / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    with (PRIVATE / "construction-events.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(report, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ["event", "charged_submissions", "denied_attempts", "native_values_printed", "algebraic_property_searches", "drawings"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
