#!/usr/bin/env python3
"""Replay the complete Q99 verification package without changing its frozen core."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def execute(name, arguments):
    p = subprocess.run([sys.executable, "-I"] + arguments, cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    return {"name": name, "exit_code": p.returncode, "stdout": p.stdout, "stderr": p.stderr}


def main():
    frozen = json.loads((ROOT / "FREEZE.json").read_text())
    for name, expected in frozen["files"].items():
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if actual != expected:
            print(json.dumps({"status": "FAIL", "reason": "frozen file changed", "file": name}))
            return 1
    reports = []
    reports.append(execute("semantic_and_kernel_tests", [str(ROOT / "test_suite.py")]))
    reports.append(execute("independent_forgery_tests", [str(ROOT / "forgery_suite.py")]))
    certificates = sorted((ROOT / "certificates").glob("*.cert.json"))
    reports.append(execute("public_certificate_replay", [str(ROOT / "checker.py"),
        "--freeze", str(ROOT / "FREEZE.json")] + [str(p) for p in certificates]))
    reports.append(execute("blind_holdout_replay", [str(ROOT / "run_holdout.py"), "--replay"]))
    passed = all(p["exit_code"] == 0 for p in reports)
    record = {"status": "PASS" if passed else "FAIL", "runs": reports,
              "frozen_files_unchanged": all(hashlib.sha256((ROOT / n).read_bytes()).hexdigest() == h
                                            for n, h in frozen["files"].items())}
    passed = passed and record["frozen_files_unchanged"]
    if not passed:
        record["status"] = "FAIL"
    (ROOT / "evidence" / "latest-replay.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({"status": record["status"], "runs": [
        {"name": p["name"], "exit_code": p["exit_code"]} for p in reports],
        "frozen_files_unchanged": record["frozen_files_unchanged"]}, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
