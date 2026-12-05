#!/usr/bin/env python3
"""Rebuild and verify all Q186 evidence. No network access is used."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent


def main() -> None:
    node = shutil.which("node")
    if node is None:
        raise SystemExit("The complete reader verification requires Node.js on PATH.")
    commands = [
        ("native synthesis and reader replay", [sys.executable, "build_evidence.py"]),
        ("independent action and scalar checks", [sys.executable, "independent_verify.py", "--json", "independent_verification.json"]),
        ("failed-predicate context refinement", [sys.executable, "context_refinement.py"]),
        ("optimality scope and residual kernels", [sys.executable, "scope_checks.py", "--output", "scope-checks.json"]),
        ("independent synthesis and input audit", [sys.executable, "audit_synthesis.py"]),
        ("actual diagrams and interactive reader", [sys.executable, "renderer.py", "figure-input.json", "--out", "figures"]),
        ("actual inline JavaScript against native products", [node, "check-reader.js"]),
    ]
    records = []
    for title, command in commands:
        started = time.monotonic()
        completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
        elapsed = time.monotonic() - started
        record = {"phase": title, "command": command, "exit_code": completed.returncode,
                  "seconds": elapsed, "stdout": completed.stdout, "stderr": completed.stderr}
        records.append(record)
        print(json.dumps({"phase": title, "exit_code": completed.returncode, "seconds": round(elapsed, 3)}), flush=True)
        if completed.returncode:
            (ROOT / "verification-run.json").write_text(json.dumps({"status": "failed", "phases": records}, indent=2) + "\n")
            raise SystemExit(completed.stderr or completed.stdout or completed.returncode)
        if command[-1] == "check-reader.js":
            reader_record = json.loads(completed.stdout)
            (ROOT / "figures" / "reader-checks.json").write_text(json.dumps(reader_record, indent=2) + "\n")
    (ROOT / "verification-run.json").write_text(json.dumps({"status": "passed", "phases": records}, indent=2) + "\n")
    print("All Q186 synthesis, proof-certificate, diagram, and reader checks passed.")


if __name__ == "__main__":
    main()
