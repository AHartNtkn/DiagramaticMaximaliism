#!/usr/bin/env python3
"""Query one literal native-table cell per JSON request, with an audited budget."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time


ROOT = Path(__file__).resolve().parent.parent
LIMIT = 128


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


class LedgerLock:
    """A portable mkdir lock; no platform-specific locking dependency."""
    def __init__(self, path: Path):
        self.path = path

    def __enter__(self):
        deadline = time.monotonic() + 15
        while True:
            try:
                self.path.mkdir()
                return self
            except FileExistsError:
                if time.monotonic() >= deadline:
                    raise RuntimeError("ledger_locked")
                time.sleep(0.01)

    def __exit__(self, exc_type, exc_value, traceback):
        self.path.rmdir()


def read_input(argument: str) -> list:
    content = Path(argument[1:]).read_text(encoding="utf-8") if argument.startswith("@") else argument
    decoded = json.loads(content)
    return decoded if isinstance(decoded, list) else [decoded]


def literal_record(source: str, request: object, table: dict) -> dict:
    if not isinstance(request, dict) or set(request) != {"operation", "args"}:
        return {"source": source, "request": request, "error": "request_requires_exactly_operation_and_args"}
    operation = request["operation"]
    arguments = request["args"]
    if not isinstance(operation, str) or operation not in table["operations"]:
        return {"source": source, "request": request, "error": "unknown_operation"}
    definition = table["operations"][operation]
    if not isinstance(arguments, list) or len(arguments) != definition["arity"]:
        return {"source": source, "request": request, "error": "wrong_arity"}
    index = {native: i for i, native in enumerate(table["elements"])}
    if any(not isinstance(native, str) or native not in index for native in arguments):
        return {"source": source, "request": request, "error": "unknown_native_identifier"}
    value = definition["table"]
    for native in arguments:
        value = value[index[native]]
    return {"source": source, "operation": operation, "args": arguments, "value": value}


def query(role: str, source: str, requests: list) -> list:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", role):
        raise ValueError("invalid_role_identifier")
    manifest = json.loads((ROOT / "sources/commitments.json").read_text(encoding="utf-8"))
    schema = json.loads((ROOT / "sources/schema.json").read_text(encoding="utf-8"))
    if source not in schema["sources"]:
        raise ValueError("unknown_source")
    table_path = ROOT / "custodian/private" / f"{source}.table.json"
    raw_table = table_path.read_bytes()
    if hashlib.sha256(raw_table).hexdigest() != manifest["native_table_sha256"][source]:
        raise ValueError("source_commitment_mismatch")
    table = json.loads(raw_table)
    ledger_directory = ROOT / "custodian/ledgers"
    ledger_directory.mkdir(parents=True, exist_ok=True)
    ledger_path = ledger_directory / f"{role}--{source}.jsonl"
    records = []
    with LedgerLock(ledger_directory / f"{role}--{source}.lock"):
        history = ledger_path.read_text(encoding="utf-8").splitlines() if ledger_path.exists() else []
        ordinal = len(history)
        with ledger_path.open("a", encoding="utf-8") as ledger:
            for request in requests:
                ordinal += 1
                started = time.perf_counter()
                if ordinal > LIMIT:
                    record = {"source": source, "request": request, "error": "cell_budget_exhausted"}
                else:
                    record = literal_record(source, request, table)
                event = {"timestamp_utc": utc_now(), "role": role, "source": source,
                         "request_number": ordinal, "cell_budget": LIMIT,
                         "request": request, "record": record,
                         "evaluation_wall_seconds": time.perf_counter() - started}
                ledger.write(json.dumps(event, sort_keys=True, separators=(",", ":")) + "\n")
                ledger.flush()
                os.fsync(ledger.fileno())
                records.append(record)
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", help="Stable investigation role; distinct roles have independent budgets")
    parser.add_argument("source", choices=["A", "B"])
    parser.add_argument("requests", help="One request object, an array of requests, or @path to a JSON file")
    parser.add_argument("--out", type=Path, help="Write literal JSONL here; stdout reports metadata only")
    args = parser.parse_args()
    try:
        requests = read_input(args.requests)
        records = query(args.role, args.source, requests)
        rendered = "".join(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n" for record in records)
        if args.out is None:
            sys.stdout.write(rendered)
        else:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(rendered, encoding="utf-8")
            print(json.dumps({"role": args.role, "source": args.source,
                              "records_written": len(records), "out": str(args.out.resolve()),
                              "values_printed": False}, sort_keys=True))
    except (ValueError, OSError, RuntimeError) as error:
        print(json.dumps({"error": str(error)}, sort_keys=True), file=sys.stderr)
        raise SystemExit(2)


if __name__ == "__main__":
    main()
