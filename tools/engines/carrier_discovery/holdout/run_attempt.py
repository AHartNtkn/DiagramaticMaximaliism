#!/usr/bin/env python3
"""Execute the recorded first attempt once; never replace an earlier attempt."""

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def write_new(path, data):
    with path.open("xb") as stream:
        stream.write(data)


def execute(argv):
    result = subprocess.run(argv, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    record = {
        "argv": argv,
        "returncode": result.returncode,
        "stdout": result.stdout.decode("utf-8"),
        "stderr": result.stderr.decode("utf-8"),
    }
    return result.stdout, record


def main():
    pre_path = HERE / "pre-execution.json"
    pre_bytes = pre_path.read_bytes()
    pre = json.loads(pre_bytes)
    protected = [HERE / "attempt-1.started.json", HERE / "attempt-1.receipt.json"]
    for case in pre["cases"]:
        for suffix in [".certificate.json", ".engine.receipt.json", ".checker.receipt.json"]:
            protected.append(HERE / (case["name"] + suffix))
    existing = [str(path) for path in protected if path.exists()]
    if existing:
        raise SystemExit("Refusing to repeat or overwrite attempt one: " + ", ".join(existing))
    freeze_bytes = (ROOT / "FREEZE.json").read_bytes()
    if sha256(freeze_bytes) != pre["freeze_sha256"]:
        raise SystemExit("Frozen manifest changed after pre-execution recording")
    frozen = json.loads(freeze_bytes)
    for relative, expected in frozen["files"].items():
        if sha256((ROOT / relative).read_bytes()) != expected:
            raise SystemExit("Frozen file changed: " + relative)
    for filename, expected in pre["frozen_sha256"].items():
        if sha256((ROOT / filename).read_bytes()) != expected:
            raise SystemExit("Recorded executable changed: " + filename)
    for filename, field in [
        ("CONSTRUCTION.md", "construction_note_sha256"),
        ("construct_sources.py", "source_writer_sha256"),
        ("run_attempt.py", "attempt_runner_sha256"),
    ]:
        if sha256((HERE / filename).read_bytes()) != pre[field]:
            raise SystemExit("Recorded holdout artifact changed: " + filename)
    for case in pre["cases"]:
        source = HERE / (case["name"] + ".spec.json")
        if sha256(source.read_bytes()) != case["spec_file_sha256"]:
            raise SystemExit("Recorded source changed: " + case["name"])
    write_new(HERE / "attempt-1.started.json", encode({
        "schema": "q97.holdout-start/1",
        "attempt": 1,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "pre_execution_sha256": sha256(pre_bytes),
    }))
    receipt = {
        "schema": "q97.holdout-receipt/1",
        "attempt": 1,
        "freeze_sha256": pre["freeze_sha256"],
        "frozen_sha256": pre["frozen_sha256"],
        "cases": [],
    }
    summaries = []
    for case in pre["cases"]:
        name = case["name"]
        source = HERE / (name + ".spec.json")
        certificate = HERE / (name + ".certificate.json")
        engine_argv = ["python3", "-I", str(ROOT / "engine.py"), str(source)]
        stdout, engine = execute(engine_argv)
        write_new(certificate, stdout)
        write_new(HERE / (name + ".engine.receipt.json"), encode(engine))
        checker_argv = ["python3", "-I", str(ROOT / "checker.py"), str(certificate), "--spec", str(source)]
        _, checker = execute(checker_argv)
        write_new(HERE / (name + ".checker.receipt.json"), encode(checker))
        entry = {
            "name": name,
            "spec_file_sha256": case["spec_file_sha256"],
            "certificate_file_sha256": sha256(stdout),
            "engine": engine,
            "checker": checker,
        }
        receipt["cases"].append(entry)
        summary = {"name": name, "engine_returncode": engine["returncode"], "checker_returncode": checker["returncode"]}
        if engine["returncode"] == 0:
            try:
                data = json.loads(stdout)
                summary["profile_statuses"] = {key: value["status"] for key, value in data["profiles"].items()}
                summary["combined"] = data["combined"]
                summary["observations"] = len(data["observations"])
                summary["pareto"] = data["pareto"]
            except (KeyError, TypeError, ValueError) as error:
                summary["summary_error"] = str(error)
        summaries.append(summary)
    write_new(HERE / "attempt-1.receipt.json", encode(receipt))
    print(json.dumps({"receipt_file_sha256": sha256((HERE / "attempt-1.receipt.json").read_bytes()), "cases": summaries}, indent=2))


if __name__ == "__main__":
    main()
