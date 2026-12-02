#!/usr/bin/env python3
"""Execute the two frozen inputs once; never retry, tune, or inspect production.

The engine output streams are interpreted only after both engine invocations
have completed. All output bytes, commands, process statuses, and durations are
retained. Checker failures do not suppress later independent checker attempts.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time


DEST = Path(__file__).resolve().parent
PACKAGE = DEST.parent
TIMEOUT_SECONDS = 600


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def put(name, value):
    (DEST / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main():
    start_path = DEST / "ATTEMPT1_STARTED.json"
    if start_path.exists() or (DEST / "execution-records.json").exists():
        raise RuntimeError("Attempt 1 already started; reruns are forbidden")
    generation = json.loads((DEST / "GENERATION.json").read_text(encoding="utf-8"))
    manifest = json.loads((PACKAGE / "FREEZE.json").read_text(encoding="utf-8"))
    committed_before = {name: sha(DEST / name) for name in generation["committed_file_sha256"]}
    frozen_before = {name: sha(PACKAGE / name) for name in sorted(manifest["files"])}
    if committed_before != generation["committed_file_sha256"]:
        raise RuntimeError("An input or expectation changed after commitment")
    if frozen_before != generation["before_generation_frozen_hashes"] or frozen_before != manifest["files"]:
        raise RuntimeError("A frozen source changed after commitment")
    if sha(PACKAGE / "FREEZE.json") != generation["freeze_manifest_sha256"]:
        raise RuntimeError("The freeze manifest changed after commitment")
    command_plan = []
    for label in ["candidates", "claims"]:
        command_plan.append({"id": "engine-" + label,
                             "argv": ["python3", "-B", "-I", str(PACKAGE / "engine.py"),
                                      str(DEST / ("input-" + label + ".json"))]})
    for label in ["candidates", "claims"]:
        for optimized in [False, True]:
            argv = ["python3", "-B", "-I"] + (["-O"] if optimized else [])
            argv += [str(PACKAGE / "checker.py"), str(DEST / ("certificate-" + label + ".json"))]
            command_plan.append({"id": "checker-" + label + ("-optimized" if optimized else "-isolated"),
                                 "argv": argv})
    start = {"schema": "q102.first_attempt_start/1", "attempt": 1, "started_utc": now(),
             "generation_sha256": sha(DEST / "GENERATION.json"), "runner_sha256": sha(Path(__file__)),
             "committed_file_hashes_before": committed_before, "frozen_hashes_before": frozen_before,
             "freeze_manifest_sha256": sha(PACKAGE / "FREEZE.json"), "commands": command_plan,
             "timeout_seconds_per_process": TIMEOUT_SECONDS, "python_runtime": sys.version,
             "outputs_inspected_before_first_engine_executions": False}
    put("ATTEMPT1_STARTED.json", start)
    records = {"schema": "q102.execution_records/1", "attempt": 1, "started_utc": start["started_utc"],
               "commands": [], "outputs": {}, "committed_file_hashes_before": committed_before,
               "frozen_hashes_before": frozen_before, "freeze_manifest_sha256_before": sha(PACKAGE / "FREEZE.json")}

    def execute(command):
        identifier = command["id"]
        stdout_path = DEST / (identifier + ".stdout.txt")
        stderr_path = DEST / (identifier + ".stderr.txt")
        record = {"id": identifier, "argv": command["argv"], "cwd": str(DEST),
                  "started_utc": now(), "timeout_seconds": TIMEOUT_SECONDS}
        monotonic_start = time.monotonic_ns()
        with stdout_path.open("wb") as stdout, stderr_path.open("wb") as stderr:
            try:
                completed = subprocess.run(command["argv"], cwd=DEST, stdout=stdout, stderr=stderr,
                                           timeout=TIMEOUT_SECONDS, check=False)
                record.update({"exit_code": completed.returncode, "timed_out": False})
            except subprocess.TimeoutExpired:
                record.update({"exit_code": None, "timed_out": True,
                               "classification": "INCONCLUSIVE_EXTERNAL_TIMEOUT"})
            except OSError as exc:
                record.update({"exit_code": None, "timed_out": False, "launch_error": repr(exc)})
        record["duration_ns"] = time.monotonic_ns() - monotonic_start
        record["finished_utc"] = now()
        record["stdout"] = {"path": stdout_path.name, "sha256": sha(stdout_path), "bytes": stdout_path.stat().st_size}
        record["stderr"] = {"path": stderr_path.name, "sha256": sha(stderr_path), "bytes": stderr_path.stat().st_size}
        records["commands"].append(record)
        put("execution-records.json", records)

    total_start = time.monotonic_ns()
    for command in command_plan[:2]:
        execute(command)
    records["both_engine_first_executions_completed_utc"] = now()
    for label in ["candidates", "claims"]:
        output_path = DEST / ("engine-" + label + ".stdout.txt")
        try:
            value = json.loads(output_path.read_text(encoding="utf-8"))
            certificate_path = DEST / ("certificate-" + label + ".json")
            certificate_path.write_bytes(output_path.read_bytes())
            records["outputs"][label] = {"valid_json": True, "certificate": certificate_path.name,
                                         "sha256": sha(certificate_path), "schema": value.get("schema") if isinstance(value, dict) else None}
        except (ValueError, UnicodeError) as exc:
            records["outputs"][label] = {"valid_json": False, "error": repr(exc)}
    records["output_interpretation_started_after_both_engines"] = True
    put("execution-records.json", records)
    for command in command_plan[2:]:
        certificate_path = Path(command["argv"][-1])
        if certificate_path.exists():
            execute(command)
        else:
            records["commands"].append({"id": command["id"], "argv": command["argv"], "cwd": str(DEST),
                                         "skipped": True, "reason": "Engine did not emit valid JSON; no certificate exists"})
            put("execution-records.json", records)
    records["total_duration_ns"] = time.monotonic_ns() - total_start
    records["finished_utc"] = now()
    records["committed_file_hashes_after"] = {name: sha(DEST / name) for name in committed_before}
    records["frozen_hashes_after"] = {name: sha(PACKAGE / name) for name in sorted(frozen_before)}
    records["freeze_manifest_sha256_after"] = sha(PACKAGE / "FREEZE.json")
    records["changed_frozen_files"] = [name for name in frozen_before if frozen_before[name] != records["frozen_hashes_after"][name]]
    put("execution-records.json", records)
    print(json.dumps({"attempt": 1, "process_records": len(records["commands"]),
                      "exit_codes": {r["id"]: r.get("exit_code") for r in records["commands"]},
                      "timed_out": [r["id"] for r in records["commands"] if r.get("timed_out")],
                      "total_duration_ns": records["total_duration_ns"],
                      "changed_frozen_files": records["changed_frozen_files"]}, sort_keys=True))


if __name__ == "__main__":
    main()
