#!/usr/bin/env python3
"""Replay the pinned Q191 baseline in an expendable copy; preserve pinned bytes."""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import zipfile


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "Q191-complete" / "Q191"
COPY = ROOT / "replay" / "Q191"


def manifest_check():
    records = []
    for line in (SOURCE / "MANIFEST.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        path = SOURCE / name
        actual = sha256(path.read_bytes()).hexdigest()
        if actual != digest:
            raise AssertionError("Pinned Q191 manifest mismatch: " + name)
        records.append({"path": name, "sha256": actual})
    return records


def main():
    if not SOURCE.is_dir():
        with zipfile.ZipFile(ROOT / "Q191-complete.zip") as archive:
            archive.extractall(ROOT / "Q191-complete")
    report = {"schema": "q128-04.pinned-baseline-replay/1",
              "started_utc": datetime.now(timezone.utc).isoformat(),
              "status": "running", "python": sys.version,
              "sympy": importlib.metadata.version("sympy"),
              "pinned_archive_sha256": sha256((ROOT / "Q191-complete.zip").read_bytes()).hexdigest(),
              "manifest_before": manifest_check(), "checks": []}
    target = ROOT / "baseline-replay-results.json"

    def save():
        target.write_text(json.dumps(report, indent=2) + "\n")

    shutil.copytree(SOURCE, COPY, dirs_exist_ok=True)
    node = os.environ.get("CODEX_PRIMARY_RUNTIME_NODE") or shutil.which("node")
    commands = [
        ("unit_tests", [sys.executable, "-B", "-m", "unittest", "discover", "-p", "test_*.py", "-v"]),
        ("independent_group_audit", [sys.executable, "-B", "q191_group_independent_audit.py"]),
        ("holdout_group_certificate", [sys.executable, "-B", "q191_verify.py", "models/holdout_group.json", "--source", "sources/holdout_group.json"]),
        ("holdout_map_certificate", [sys.executable, "-B", "q191_verify.py", "models/holdout_map.json", "--source", "sources/holdout_map.json"]),
        ("extended_refinement_certificate", [sys.executable, "-B", "q191_verify_exact_refinement.py", "models/holdout_map_extended.json"]),
        ("native_truth_audit", [sys.executable, "-B", "q191_truth_audit.py"]),
    ]
    if node:
        commands.extend([("compact_javascript_reader", [node, "test_reader.js"]),
                         ("extended_javascript_reader", [node, "test_reader.js", "--extended"])])
    else:
        report["checks"].append({"name": "javascript_readers", "status": "not_run", "reason": "Node unavailable"})
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    save()
    for name, argv in commands:
        print("RUN " + name, flush=True)
        record = {"name": name, "argv": argv, "cwd": str(COPY), "status": "running"}
        report["checks"].append(record)
        save()
        started = time.monotonic()
        try:
            result = subprocess.run(argv, cwd=COPY, env=env, capture_output=True, text=True, timeout=120, check=False)
            record.update(returncode=result.returncode, stdout=result.stdout, stderr=result.stderr,
                          status="passed" if result.returncode == 0 else "failed")
        except subprocess.TimeoutExpired as error:
            record.update(status="failed", reason="120-second timeout",
                          stdout=error.stdout.decode(errors="replace") if isinstance(error.stdout, bytes) else error.stdout,
                          stderr=error.stderr.decode(errors="replace") if isinstance(error.stderr, bytes) else error.stderr)
        record["elapsed_seconds"] = round(time.monotonic() - started, 6)
        print(record["status"].upper() + " " + name, flush=True)
        save()
    report["manifest_after"] = manifest_check()
    report["status"] = "all_requested_checks_passed" if all(x["status"] == "passed" for x in report["checks"]) else "incomplete_or_failed"
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    save()
    print(json.dumps({"status": report["status"], "checks": len(report["checks"]),
                      "pinned_manifest_files": len(report["manifest_after"]), "report": str(target)}, indent=2))
    return 0 if report["status"] == "all_requested_checks_passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
