#!/usr/bin/env python3
"""Run the frozen blind family once, or replay it without altering first-attempt evidence."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inspect():
    freeze_path = ROOT / "FREEZE.json"
    frozen = json.loads(freeze_path.read_text())
    require(set(frozen["files"]) == {"checker.py", "engine.py", "PROOFS.md", "SCHEMA.md"}, "wrong frozen file set")
    for name, expected in frozen["files"].items():
        require(digest(ROOT / name) == expected, "frozen core changed: " + name)
    manifest = json.loads((ROOT / "holdout" / "INPUT_MANIFEST.json").read_text())
    require(manifest["freeze_sha256"] == digest(freeze_path), "holdout was committed against a different freeze")
    expected = json.loads((ROOT / "holdout" / "EXPECTED.json").read_text())["cases"]
    names = [c["file"] for c in expected]
    require(len(names) == len(set(names)) and set(names) == set(manifest["inputs"]), "holdout expected/input manifest mismatch")
    require({"CERTIFIED_FREE_THEOREM", "REJECTED_POST_HOC_PLOT", "REJECTED_INCOMPLETE_STRATA"} <=
            {c["verdict"] for c in expected}, "holdout lacks a required contrasting category")
    for name in names:
        require(Path(name).name == name and name.endswith(".json"), "holdout filename is not a JSON basename")
        require(digest(ROOT / "holdout" / "inputs" / name) == manifest["inputs"][name], "committed input changed: " + name)
    return frozen, manifest, expected


def execute(command):
    try:
        p = subprocess.run(command, capture_output=True, text=True, timeout=60)
        return {"command": command, "exit_code": p.returncode, "stdout": p.stdout, "stderr": p.stderr}
    except subprocess.TimeoutExpired as exc:
        return {"command": command, "exit_code": None, "stdout": "", "stderr": str(exc), "timeout": True}


def run(replay):
    frozen, manifest, cases = inspect()
    report = {"protocol": "REPLAY" if replay else "FIRST_ATTEMPT",
              "attempt": 1 if not replay else None, "started_utc": utc(),
              "freeze_sha256": digest(ROOT / "FREEZE.json"),
              "input_manifest_sha256": digest(ROOT / "holdout" / "INPUT_MANIFEST.json"),
              "expected_sha256": digest(ROOT / "holdout" / "EXPECTED.json"),
              "core_before": dict(frozen["files"]), "results": [], "status": "RUNNING"}
    first_path = ROOT / "holdout" / "FIRST_ATTEMPT.json"
    handle = None
    temporary = None

    def checkpoint():
        if handle is not None:
            handle.seek(0)
            json.dump(report, handle, indent=2)
            handle.write("\n")
            handle.truncate()
            handle.flush()
            os.fsync(handle.fileno())

    try:
        if replay:
            temporary = tempfile.TemporaryDirectory()
            output = Path(temporary.name)
        else:
            handle = first_path.open("x")
            output = ROOT / "holdout" / "certificates"
            output.mkdir(exist_ok=True)
            require(not list(output.glob("*.json")), "first-attempt certificate directory is not empty")
        checkpoint()
        for case in cases:
            source = ROOT / "holdout" / "inputs" / case["file"]
            certificate = output / (source.stem + ".cert.json")
            generated = execute([sys.executable, "-I", str(ROOT / "engine.py"), str(source), "-o", str(certificate)])
            checked = None
            result = None
            if generated["exit_code"] == 0 and certificate.is_file():
                checked = execute([sys.executable, "-I", str(ROOT / "checker.py"),
                                   "--freeze", str(ROOT / "FREEZE.json"), str(certificate)])
                try:
                    result = json.loads(checked["stdout"])
                except (json.JSONDecodeError, TypeError):
                    result = None
            passed = checked is not None and checked["exit_code"] == 0 and type(result) is dict and \
                result.get("status") == "ACCEPTED_CERTIFICATE" and result.get("verdict") == case["verdict"]
            report["results"].append({"file": case["file"], "expected_verdict": case["verdict"],
                "input_sha256": digest(source), "generation": generated, "checking": checked,
                "result": result, "passed": passed,
                "certificate_sha256": digest(certificate) if certificate.is_file() else None})
            checkpoint()
        inspect()
        report["core_after"] = {name: digest(ROOT / name) for name in frozen["files"]}
        report["core_unchanged"] = report["core_before"] == report["core_after"]
        report["passed"] = sum(item["passed"] for item in report["results"])
        report["total"] = len(cases)
        report["status"] = "PASS" if report["passed"] == len(cases) and report["core_unchanged"] else "FAIL"
    except BaseException as exc:
        report["status"] = "ERROR"
        report["error"] = type(exc).__name__ + ": " + str(exc)
    finally:
        report["finished_utc"] = utc()
        checkpoint()
        if handle is not None:
            handle.close()
        if temporary is not None:
            temporary.cleanup()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="preserve the first-attempt record and use temporary output files")
    args = parser.parse_args()
    try:
        report = run(args.replay)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        report = {"status": "ERROR", "error": type(exc).__name__ + ": " + str(exc)}
    print(json.dumps(report, indent=2))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
