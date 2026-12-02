#!/usr/bin/env python3
"""Replay the complete delivered package without third-party dependencies."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    steps = [("verify_freeze.py", []), ("test_suite.py", []),
             ("checker_algorithms_test.py", []), ("run_holdout.py", ["--replay"]), ("verify_freeze.py", [])]
    result = {"schema": "q100.replay/1", "status": "started", "steps": []}
    for script, args in steps:
        p = subprocess.run([sys.executable, "-I", str(ROOT/script)]+args, cwd=ROOT, capture_output=True, text=True)
        result["steps"].append({"script": script, "arguments": args, "returncode": p.returncode,
                                "stdout": p.stdout, "stderr": p.stderr})
        print(script + ": " + ("passed" if p.returncode == 0 else "failed"), flush=True)
        if p.returncode:
            result["status"] = "failed"
            (ROOT/"reports"/"REPLAY.json").write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
            sys.stderr.write(p.stderr+p.stdout)
            return 1
    result["status"] = "passed"
    result["core_sha256"] = {f: hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ("engine.py", "checker.py", "PROOFS.md", "SCHEMA.md")}
    (ROOT/"reports"/"REPLAY.json").write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
    print(json.dumps({"status": "passed", "steps": len(steps)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
