#!/usr/bin/env python3
"""Read-only handoff audit; never reads the custodian's private native files."""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_json(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def digest(path):
    resolved = path.resolve()
    relative = resolved.relative_to(ROOT)
    if relative.parts[0] == "custodian":
        raise AssertionError(f"Private custodian access prohibited: {relative}")
    return hashlib.sha256(resolved.read_bytes()).hexdigest()


def run():
    checks = []
    hashed_paths = set()

    def require(name, condition):
        checks.append({"check": name, "passed": bool(condition)})
        if not condition:
            raise AssertionError(name)

    def check_manifest(relative, base_relative, field="sha256"):
        manifest = read_json(relative)
        entries = manifest[field]
        if isinstance(entries, list):
            entries = {item["path"]: item["sha256"] for item in entries}
        for target, expected in entries.items():
            path = (ROOT / base_relative / target).resolve()
            require(f"hash {relative} -> {target}", digest(path) == expected)
            hashed_paths.add(str(path.relative_to(ROOT)))

    manifest_specs = [
        ("evidence/pre-source-freeze.json", ".", "sha256"),
        ("evidence/a-handoff.json", ".", "sha256"),
        ("evidence/b-handoff.json", ".", "sha256"),
        ("evidence/a-comparison-handoff.json", ".", "sha256"),
        ("evidence/a-encounters-sealed.json", ".", "files"),
        ("evidence/b-encounters-sealed.json", ".", "files"),
        ("instrument-a/PREQUERY-FREEZE.json", "instrument-a", "sha256"),
        ("instrument-a/DELIVERY-SEAL.json", "instrument-a", "sha256"),
        ("instrument-b/session/designer-freeze.json", "instrument-b/session", "sha256"),
        ("instrument-b/session/initial-artifact-seal.json", "instrument-b/session", "sha256"),
        ("comparison-b/artifact-manifest.json", "comparison-b", "files"),
    ]
    for spec in manifest_specs:
        check_manifest(*spec)

    checkpoint = read_json("evidence/coordinator-access-checkpoint.json")
    require("coordinator checkpoint hash", digest(ROOT / checkpoint["path"]) == checkpoint["sha256"])
    contract = read_json("evidence/comparison-freeze.json")
    require("comparison contract freeze", digest(ROOT / "COMPARISON-CONTRACT.md") == contract["comparison_contract_sha256"])

    for source, author_requests, author_records, author_schema in [
        ("a", "instrument-a/initial-requests.json", "instrument-a/initial-records.jsonl", "instrument-a/reader-schema.json"),
        ("b", "instrument-b/session/initial-requests.json", "instrument-b/session/acquisitions/result-0001.jsonl", "instrument-b/session/native-schema.json"),
    ]:
        require(f"{source.upper()} comparison initial request bytes equal", digest(ROOT / author_requests) == digest(ROOT / f"comparison-{source}/initial-requests.json"))
        require(f"{source.upper()} comparison initial response bytes equal", digest(ROOT / author_records) == digest(ROOT / f"comparison-{source}/initial-records.jsonl"))
        if source == "a":
            comparator_schema = read_json("comparison-a/native-schema.json")["sources"]["A"]
        else:
            comparator_schema = read_json("sources/schema.json")["sources"]["B"]
        require(f"{source.upper()} public native signature and laws equal", read_json(author_schema)["sources"][source.upper()] == comparator_schema)

    for directory in sorted((ROOT / "reader-a/work/states").iterdir()):
        if directory.is_dir():
            relative = str(directory.relative_to(ROOT))
            check_manifest(relative + "/manifest.json", relative)

    a = read_json("reader-a/work/state.json")["events"]
    require("A event indices consecutive", [event["sequence"] for event in a] == list(range(len(a))))
    require("A event times strictly increasing", all(x["utc"] < y["utc"] for x, y in zip(a, a[1:])))
    atimes = {
        "method_freeze": read_json("evidence/pre-source-freeze.json")["frozen_utc"],
        "designer_freeze": read_json("instrument-a/PREQUERY-FREEZE.json")["frozen_utc"],
        "initial_delivery": a[0]["utc"],
        "artifact_seal": read_json("instrument-a/DELIVERY-SEAL.json")["sealed_utc"],
        "reader_handoff": read_json("evidence/a-handoff.json")["delivered_utc"],
        "observation_and_recognition": a[1]["utc"],
        "question_and_prediction": a[2]["utc"],
        "initial_record_traces_complete": a[13]["utc"],
        "derivation_acknowledged": a[14]["utc"],
        "exact_query_predictions": a[15]["utc"],
        "first_new_native_record": a[20]["utc"],
        "last_new_native_record": a[22]["utc"],
        "offline_prediction": a[24]["utc"],
        "first_offline_run": read_json("reader-a/offline-result.json")["verified_utc"],
        "completion_annotation": a[26]["utc"],
        "encounter_seal": read_json("evidence/a-encounters-sealed.json")["sealed_utc"],
    }
    require("A freeze/delivery/question/prediction/test order", list(atimes.values()) == sorted(atimes.values()))
    for sequence in (20, 21, 22):
        before = read_json(f"reader-a/work/acquisitions/{sequence:03d}/before-query.json")
        require(f"A acquisition {sequence} prediction retained", bool(before.get("prediction")))

    b = [json.loads(line) for line in (ROOT / "instrument-b/session/actions.jsonl").read_text().splitlines()]
    by_sequence = {event["sequence"]: event for event in b}
    require("B event indices consecutive", [event["sequence"] for event in b] == list(range(1, len(b) + 1)))
    require("B event times strictly increasing", all(x["time"] < y["time"] for x, y in zip(b, b[1:])))
    btimes = {
        "method_freeze": read_json("evidence/pre-source-freeze.json")["frozen_utc"],
        "designer_freeze": read_json("instrument-b/session/designer-freeze.json")["time"],
        "initial_observation": by_sequence[4]["time"],
        "initial_artifact_seal": read_json("instrument-b/session/initial-artifact-seal.json")["time"],
        "reader_handoff": read_json("evidence/b-handoff.json")["delivered_utc"],
        "reader_observation": by_sequence[7]["time"],
        "recognition": by_sequence[9]["time"],
        "question": by_sequence[11]["time"],
        "first_prediction": by_sequence[13]["time"],
        "first_follow_trace": by_sequence[19]["time"],
        "first_new_native": by_sequence[22]["time"],
        "seven_cell_prediction": by_sequence[33]["time"],
        "seven_cell_observation": by_sequence[50]["time"],
        "proof_check_prediction": by_sequence[55]["time"],
        "completion_annotation": by_sequence[58]["time"],
        "encounter_seal": read_json("evidence/b-encounters-sealed.json")["sealed_utc"],
    }
    require("B freeze/delivery/question/prediction/test order", list(btimes.values()) == sorted(btimes.values()))
    require("B exported copies retain unchanged mathematical state", by_sequence[57]["action"] == "export-copies" and by_sequence[57]["evidence_sha256"] == by_sequence[56]["evidence_sha256"])

    return {
        "status": "PASS",
        "audited_utc": datetime.now(timezone.utc).isoformat(),
        "program": "review/verify_handoff_integrity.py",
        "checked_hash_references_and_conditions": len(checks),
        "distinct_files_hashed": len(hashed_paths),
        "private_custodian_files_read": 0,
        "native_evaluator_requests": 0,
        "historical_files_modified": 0,
        "a_timeline": atimes,
        "b_timeline": btimes,
        "limits": [
            "Local timestamps and matching hashes establish retained consistency, not a trusted external clock or an operating-system access audit.",
            "Native mathematics, source construction and custodian request-ledger verification belong to the separate native audit.",
            "This program does not prove that no earlier unrecorded file read or discarded attempt occurred.",
            "Long narrative files are not treated as individually sealed pre-test sections.",
        ],
        "checks": checks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Optional new report file; historical files are never overwritten.")
    args = parser.parse_args()
    result = run()
    if args.output is not None:
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
    print(json.dumps({key: value for key, value in result.items() if key != "checks"}, indent=2))


if __name__ == "__main__":
    main()
