#!/usr/bin/env python3
"""First-run recording and unchanged replay of a post-freeze JSON holdout."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def frozen():
    manifest = json.loads((ROOT/"FREEZE.json").read_text())
    checked = []
    for filename, expected in sorted(manifest["files"].items()):
        actual = digest(ROOT/filename)
        need(actual == expected, "frozen file changed: " + filename)
        checked.append(filename)
    return checked


def lookup(report, check):
    if check["target"] == "@report":
        current = report
    else:
        choices = [a for a in report["audits"] if a["id"] == check["target"]]
        need(len(choices) == 1, "unknown expectation candidate")
        current = choices[0]
    for key in check["path"]:
        current = current[key]
    return current


def expectation_passes(actual, check):
    op = check["op"]
    if op == "equals":
        return canonical(actual) == canonical(check["value"])
    if op == "length":
        return type(check["value"]) is int and len(actual) == check["value"]
    if op == "nonempty":
        return len(actual) > 0
    if op == "empty":
        return len(actual) == 0
    if op == "contains":
        return any(canonical(v) == canonical(check["value"]) for v in actual)
    raise RuntimeError("unknown expectation operator")


def main():
    need(sys.argv[1:] in (["--first"], ["--replay"]), "usage: python3 -I run_holdout.py --first|--replay")
    first = sys.argv[1] == "--first"
    destination = ROOT/"holdout"
    first_receipt = destination/"FIRST_RUN.json"
    need(not first or not first_receipt.exists(), "first attempt already recorded; use --replay")
    need(first or first_receipt.exists(), "no first run to replay")
    frozen_files = frozen()
    candidate_path = destination/"candidate.json"
    expected_path = destination/"expected.json"
    commitment = json.loads((destination/"COMMITMENT.json").read_text())
    need(commitment["input_sha256"] == digest(candidate_path), "holdout input commitment differs")
    need(commitment["expected_sha256"] == digest(expected_path), "holdout expectation commitment differs")
    need(commitment["freeze_sha256"] == digest(ROOT/"FREEZE.json"), "holdout used another freeze")
    receipt = {"schema": "q100.holdout-run/1", "attempt": 1, "mode": "first" if first else "replay",
               "status": "started", "freeze_sha256": digest(ROOT/"FREEZE.json"),
               "input_sha256": digest(candidate_path), "expected_sha256": digest(expected_path),
               "frozen_files": frozen_files, "results": []}
    output_receipt = first_receipt if first else destination/"REPLAY.json"
    output_receipt.write_text(json.dumps(receipt, indent=2, sort_keys=True)+"\n")
    try:
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)/"audit.json"
            producer = subprocess.run([sys.executable, "-I", str(ROOT/"engine.py"), str(candidate_path), str(out)], cwd=temp, capture_output=True, text=True)
            need(producer.returncode == 0, "producer failed: " + producer.stderr)
            # No expectation is interpreted until the frozen producer has emitted its report.
            report_text = out.read_text()
            report = json.loads(report_text)
            expected = json.loads(expected_path.read_text())
            need(expected["schema"] == "q100.holdout-expectations/1", "bad expectation schema")
            need(type(expected["planted_defects"]) is list and len(expected["planted_defects"]) >= 3, "three planted defects required")
            checks = expected["checks"]
            need(len({c["name"] for c in checks}) == len(checks), "duplicate expectation names")
            for flags in (["-I"], ["-I", "-O"]):
                verify = subprocess.run([sys.executable]+flags+[str(ROOT/"checker.py"), str(candidate_path), str(out)], cwd=temp, capture_output=True, text=True)
                need(verify.returncode == 0, "verifier failed: " + verify.stderr)
            for check in checks:
                actual = lookup(report, check)
                passed = expectation_passes(actual, check)
                receipt["results"].append({"name": check["name"], "passed": passed,
                                            "target": check["target"], "path": check["path"], "actual": actual,
                                            "op": check["op"], "expected": check.get("value")})
            failed = [r["name"] for r in receipt["results"] if not r["passed"]]
            receipt["failed_checks"] = failed
            need(not failed, "holdout expectations failed: " + ", ".join(failed))
            frozen()
            if first:
                (destination/"audit.json").write_text(report_text)
            else:
                need((destination/"audit.json").read_text() == report_text, "replay report differs from first run")
            receipt.update({"status": "passed", "checks": len(checks), "planted_defects": expected["planted_defects"],
                            "report_sha256": digest(out), "core_unchanged": True,
                            "verifier_modes": [["-I"], ["-I", "-O"]]})
    except Exception as exc:
        receipt.update({"status": "failed", "reason": str(exc), "core_unchanged": all(digest(ROOT/f) == h for f, h in json.loads((ROOT/"FREEZE.json").read_text())["files"].items())})
        output_receipt.write_text(json.dumps(receipt, indent=2, sort_keys=True)+"\n")
        raise
    output_receipt.write_text(json.dumps(receipt, indent=2, sort_keys=True)+"\n")
    print(json.dumps({k: receipt[k] for k in ("status", "attempt", "mode", "checks", "core_unchanged")}, sort_keys=True))


if __name__ == "__main__":
    main()
