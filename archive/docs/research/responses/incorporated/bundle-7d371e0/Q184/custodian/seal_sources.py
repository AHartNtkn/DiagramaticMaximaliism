#!/usr/bin/env python3
"""Create a one-shot public hash commitment before investigative access."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import os
import sys

BASE = Path(__file__).resolve().parent.parent
PRIVATE = BASE / "custodian"
PUBLIC = BASE / "sources"
IMMUTABLE_FILES = [
    "SOURCE-CONTRACT.md",
    "sources/schema.json", "sources/ACCESS.md", "sources/query.py",
    "custodian/native-A.json", "custodian/native-B.json",
    "custodian/mappings.json", "custodian/construction-notes.md",
    "custodian/selection-chronology.jsonl", "custodian/build_sources.py",
    "custodian/verify_interface.py", "custodian/seal_sources.py",
    "custodian/construction-events.initial.jsonl",
]


def now():
    return datetime.now(timezone.utc).isoformat()


def append_event(event):
    with (PRIVATE / "construction-events.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def write_new(path, data):
    with path.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    path.chmod(0o444)


def main():
    if sys.argv[1:] != ["--commit"]:
        print("Usage: python custodian/seal_sources.py --commit", file=sys.stderr)
        return 2
    manifest_path = PUBLIC / "COMMITMENTS.json"
    anchor_path = PUBLIC / "COMMITMENTS.sha256"
    snapshot = PRIVATE / "construction-events.initial.jsonl"
    if any(path.exists() for path in [manifest_path, anchor_path, snapshot]):
        raise RuntimeError("Refusing to replace an existing commitment or construction snapshot")
    created = now()
    append_event({"timestamp_utc": created, "event": "source_commitment_started", "native_source_replacements": 0, "property_searches": 0, "drawings": 0, "work": "Completed source generator, schema, literal interface, accounting rules, public instructions, private mappings, chronology, and one-shot transport verification. No investigator has received table values."})
    write_new(snapshot, (PRIVATE / "construction-events.jsonl").read_bytes())
    files = {}
    for relative in IMMUTABLE_FILES:
        path = BASE / relative
        data = path.read_bytes()
        files[relative] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
        if relative != "SOURCE-CONTRACT.md":
            path.chmod(0o444)
    manifest = {
        "commitment_version": 1, "algorithm": "SHA-256", "committed_utc": created,
        "scope": "The exact native tables, native construction code, mappings, pre-generation selection record, public schema, literal access code, instructions, and construction snapshot are fixed before investigative access. Dynamic request ledgers and later interface work are separate append-only records.",
        "first_two_sources_retained": True,
        "sources": {
            "A": {"native_table_path": "custodian/native-A.json", "schema_path": "sources/schema.json"},
            "B": {"native_table_path": "custodian/native-B.json", "schema_path": "sources/schema.json"},
        },
        "files": files,
    }
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    write_new(manifest_path, manifest_bytes)
    commitment = hashlib.sha256(manifest_bytes).hexdigest()
    write_new(anchor_path, (commitment + "  COMMITMENTS.json\n").encode("ascii"))
    append_event({"timestamp_utc": now(), "event": "source_commitment_completed", "manifest_sha256": commitment, "committed_files": len(files), "native_table_files": ["custodian/native-A.json", "custodian/native-B.json"]})
    print(json.dumps({"event": "source_commitment_completed", "manifest_sha256": commitment, "committed_files": len(files), "native_values_printed": False}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
