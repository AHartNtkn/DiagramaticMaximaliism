#!/usr/bin/env python3
"""Replay certificates in a temporary package copy, with separate -I processes.

python3 -I run_all.py [--output DIR] [--holdout FILE]
python3 -I run_all.py --world FILE --output DIR

Output directories must be empty. Every request, solver packet, checker result,
and subprocess stream is retained. A verified unknown is never a certificate.
No case identifier chooses an algorithm. Only the worker modifies copied data.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
MANIFEST = "freeze-manifest.json"


def require(value, message):
    if not value:
        raise ValueError(message)


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(encode(value), encoding="utf-8", newline="\n")


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def forbidden_number(value):
    raise ValueError("floating-point and nonfinite JSON values are forbidden")


def parse(text):
    return json.loads(text, object_pairs_hook=unique_pairs,
                      parse_float=forbidden_number, parse_constant=forbidden_number)


def prepared_output(path, root):
    output = path.resolve()
    require(output != root and output not in root.parents, "output must not replace the package or its ancestor")
    if root in output.parents:
        relative = output.relative_to(root)
        require(relative.parts[0] in ("replay", "receipts"), "output within the package must be in replay/ or receipts/")
    require(not output.exists() or (output.is_dir() and not any(output.iterdir())),
            "output directory is not empty; choose a fresh directory to preserve prior evidence")
    output.mkdir(parents=True, exist_ok=True)
    return output


def process(root, argv, directory, timeout, stdin=None):
    """Record raw subprocess evidence; summary hashes remove only elapsed timing and root paths."""
    directory.mkdir(parents=True, exist_ok=True)
    actual = [sys.executable if argv[0] == "python3" else argv[0]] + argv[1:]
    error = None
    try:
        result = subprocess.run(actual, cwd=root, input=stdin, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=timeout, check=False)
        code, stdout, stderr = result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired as exc:
        code, stdout, stderr = None, exc.stdout or b"", exc.stderr or b""
        error = "timeout"
    except OSError as exc:
        code, stdout, stderr = None, b"", str(exc).encode("utf-8")
        error = "process_start_failed"
    (directory / "stdout.txt").write_bytes(stdout)
    (directory / "stderr.txt").write_bytes(stderr)
    raw = {"argv": argv, "exit_code": code, "execution_error": error,
           "stdout_sha256": digest(stdout), "stderr_sha256": digest(stderr)}
    save(directory / "process.json", raw)
    normalized = []
    for data in (stdout, stderr):
        text = data.decode("utf-8", errors="replace").replace(str(root), "<package>")
        text = re.sub(r"Ran ([0-9]+) tests? in [0-9.]+s", r"Ran \1 tests (elapsed omitted)", text)
        normalized.append(text)
    summary = {"argv": argv, "exit_code": code, "execution_error": error,
               "evidence_sha256": digest(canonical(normalized).encode("utf-8")),
               "passed": code == 0 and error is None}
    count = re.search(r"Ran ([0-9]+) tests?", normalized[1])
    if count:
        summary["unit_test_count"] = int(count.group(1))
    return summary, stdout, stderr


def integrity(root, directory, timeout):
    path = root / MANIFEST
    if not path.exists():
        result = {"status": "not_frozen", "passed": True, "manifest_sha256": None}
        save(directory / "result.json", result)
        return result
    check, stdout, unused = process(root, ["python3", "-I", "freeze.py", "verify"], directory, timeout)
    try:
        result = parse(stdout)
        require(type(result) is dict, "freeze verifier did not return a record")
        require(check["passed"] and result.get("passed") is True
                and result.get("status") == "verified", "freeze verification failed")
        require(result.get("manifest_sha256") == digest(path.read_bytes()), "freeze verifier returned the wrong manifest digest")
    except (ValueError, TypeError, OSError) as exc:
        result = {"status": "failed", "passed": False, "manifest_sha256": digest(path.read_bytes()),
                  "error": str(exc), "verifier": check}
    save(directory / "result.json", result)
    return result


def strict_world(value):
    require(type(value) is dict and set(value) == {"schema", "cases"}, "invalid world envelope fields")
    require(value["schema"] == "q92.world/1", "unsupported world schema")
    require(type(value["cases"]) is list and value["cases"], "world cases must be a nonempty list")
    for case in value["cases"]:
        require(type(case) is dict and set(case) == {"id", "description", "request", "expected"}, "invalid case fields")
        require(type(case["id"]) is str and type(case["description"]) is str, "case metadata must be text")
        require(case["expected"] in ("realizable", "impossible", "unknown"), "invalid expected status")
        require(type(case["request"]) is dict, "case request must be a record")
    return value["cases"]


def run_case(case, directory, root, timeout, index):
    request = case["request"]
    request_bytes = encode(request).encode("utf-8")
    save(directory / "request.json", request)
    solver, packet_bytes, unused = process(root, ["python3", "-I", "engine.py"], directory / "solver", timeout, request_bytes)
    checker, checked_bytes, unused = process(root, ["python3", "-I", "checker.py"], directory / "checker", timeout, packet_bytes)
    errors, packet, checked = [], None, None
    try:
        packet = parse(packet_bytes)
        require(type(packet) is dict, "solver output must be a record")
        save(directory / "solver-packet.json", packet)
    except (ValueError, TypeError) as exc:
        errors.append("solver output: " + str(exc))
    try:
        checked = parse(checked_bytes)
        require(type(checked) is dict, "checker output must be a record")
        save(directory / "checker-result.json", checked)
    except (ValueError, TypeError) as exc:
        errors.append("checker output: " + str(exc))
    actual, certified = "error", False
    if not solver["passed"]:
        errors.append("solver process did not succeed")
    if packet is not None and checked is not None and solver["passed"]:
        if packet.get("schema") == "q92.certificate/1":
            binding = ("instance" in request and "target" in request
                       and canonical(packet.get("instance")) == canonical(request["instance"])
                       and canonical(packet.get("target")) == canonical(request["target"]))
            if not binding:
                errors.append("certificate changes the requested instance or target")
            if (checker["passed"] and checked.get("accepted") is True
                    and checked.get("status") in ("realizable", "impossible") and binding):
                actual, certified = checked["status"], True
            else:
                errors.append("certificate was not independently accepted")
        elif packet.get("schema") == "q92.result/1" and packet.get("status") == "unknown":
            binding = (set(packet) == {"schema", "status", "reason", "request"}
                       and type(packet["reason"]) is str and canonical(packet["request"]) == canonical(request))
            rejection = checker["exit_code"] == 1 and checker["execution_error"] is None and checked.get("accepted") is False
            if not binding:
                errors.append("unknown result does not identify the exact original request")
            if not rejection:
                errors.append("checker failed to reject an uncertified unknown result")
            if binding and rejection:
                actual = "unknown"
        else:
            errors.append("solver did not return a certificate or a supported unknown result")
    if actual != case["expected"]:
        errors.append("expected " + case["expected"] + ", observed " + actual)
    passed = not errors
    summary = {"index": index, "id": case["id"], "description": case["description"],
               "expected": case["expected"], "actual": actual, "passed": passed, "certified": certified,
               "request_sha256": digest(request_bytes), "solver_output_sha256": digest(packet_bytes),
               "checker_output_sha256": digest(checked_bytes), "solver_exit_code": solver["exit_code"],
               "checker_exit_code": checker["exit_code"], "errors": errors}
    if certified:
        summary["verification"] = checked
    save(directory / "case-result.json", summary)
    return summary


def run_world(path, label, directory, root, timeout, index):
    result = {"index": index, "label": label, "passed": False, "cases": [], "errors": []}
    try:
        raw = path.read_bytes()
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "input.json").write_bytes(raw)
        result["input_sha256"] = digest(raw)
        cases = strict_world(parse(raw))
        for case_index, case in enumerate(cases, 1):
            result["cases"].append(run_case(case, directory / ("case-%04d" % case_index), root, timeout, case_index))
        result["passed"] = all(case["passed"] for case in result["cases"])
    except (OSError, ValueError, TypeError, KeyError) as exc:
        result["errors"].append(str(exc))
    result["case_count"] = len(result["cases"])
    save(directory / "world-result.json", result)
    return result


def summarize(checks, worlds, before, after, mode):
    cases = [case for world in worlds for case in world["cases"]]
    counts = {"worlds": len(worlds), "cases": len(cases), "cases_passed": sum(case["passed"] for case in cases),
              "cases_failed": sum(not case["passed"] for case in cases),
              "certified_realizable": sum(case["certified"] and case["actual"] == "realizable" for case in cases),
              "certified_impossible": sum(case["certified"] and case["actual"] == "impossible" for case in cases),
              "uncertified_unknown": sum(case["actual"] == "unknown" for case in cases),
              "case_errors": sum(case["actual"] == "error" for case in cases),
              "checks": len(checks), "checks_passed": sum(check["passed"] for check in checks)}
    source_unchanged = before["passed"] and after["passed"] and before.get("manifest_sha256") == after.get("manifest_sha256")
    passed = bool(worlds) and source_unchanged and all(check["passed"] for check in checks) and all(world["passed"] for world in worlds)
    payload = {"checks": checks, "worlds": worlds, "source_before": before, "source_after": after}
    return {"schema": "q92.replay/1", "status": "passed" if passed else "failed", "passed": passed,
            "mode": mode, "source_manifest_sha256": before.get("manifest_sha256"), "counts": counts,
            "verification_sha256": digest(canonical(payload).encode("utf-8")), **payload,
            "determinism": "Summary excludes elapsed durations and temporary root paths. Raw subprocess streams and their byte hashes remain in process.json files.",
            "scope": "Accepted unknown expectations are recorded without mathematical certification."}


def worker(args, root, output):
    before = integrity(root, output / "integrity-before", args.timeout)
    checks, worlds = [], []
    if before["passed"]:
        if args.world is None:
            commands = [("regenerate_known_data", ["python3", "-I", "make_examples.py"]),
                        ("unit_tests", ["python3", "-I", "tests.py"]),
                        ("forgery_rejections", ["python3", "-I", "forgeries.py"]),
                        ("incidence_identities", ["python3", "-I", "incidence_audit.py", "incidence_data.json"]),
                        ("exact_node_agreement", ["node", "node_agreement.js", "data/node_vectors.json"]),
                        ("interface_smoke", ["node", "ui_smoke.js"]),
                        ("source_audit", ["python3", "-I", "audit_sources.py"])]
            for index, (name, argv) in enumerate(commands, 1):
                result, unused, unused_stderr = process(root, argv, output / "checks" / ("check-%03d" % index), args.timeout)
                checks.append({"name": name, **result})
            paths = [(root / "data" / ("world%d.json" % n), "known-%d" % n) for n in range(1, 4)]
            holdout = args.holdout or (root / "holdout" / "world4.json")
            if args.holdout is not None or holdout.is_file():
                paths.append((holdout, "holdout"))
        else:
            paths = [(args.world, "supplied-world")]
        for index, (path, label) in enumerate(paths, 1):
            worlds.append(run_world(path, label, output / "worlds" / ("world-%03d" % index), root, args.timeout, index))
    after = integrity(root, output / "integrity-after", args.timeout)
    summary = summarize(checks, worlds, before, after, "single-world" if args.world else "full-suite")
    save(output / "summary.json", summary)
    return summary


def launcher(args, root, output):
    before = integrity(root, output / "original-integrity-before", args.timeout)
    if not before["passed"]:
        summary = summarize([], [], before, before, "single-world" if args.world else "full-suite")
        summary["launcher_error"] = "original package failed verification before clean-room copying"
        save(output / "summary.json", summary)
        return summary
    with tempfile.TemporaryDirectory(prefix="q92-replay-") as temporary:
        temporary_root = Path(temporary)
        copied = temporary_root / "package"
        for path in root.rglob("*"):
            relative = path.relative_to(root)
            if not any(part in ("replay", "__pycache__") for part in relative.parts[:-1]):
                require(not path.is_symlink(), "clean-room source has a symbolic link: " + relative.as_posix())
        shutil.copytree(root, copied, ignore=shutil.ignore_patterns("replay", "__pycache__"), symlinks=True)
        command = ["python3", "-I", "run_all.py", "--worker", "--output", "replay", "--timeout", str(args.timeout)]
        for option, path in (("--world", args.world), ("--holdout", args.holdout)):
            if path is not None:
                inputs = temporary_root / "inputs"
                inputs.mkdir(exist_ok=True)
                destination = inputs / ("world.json" if option == "--world" else "holdout.json")
                shutil.copyfile(path, destination)
                command.extend((option, "../inputs/" + destination.name))
        # Per-command limits belong to the worker; do not impose a shorter limit on the complete suite.
        invocation, unused, unused_stderr = process(copied, command, output / "launcher", None)
        generated = copied / "replay"
        if generated.is_dir():
            shutil.copytree(generated, output, dirs_exist_ok=True)
        after = integrity(root, output / "original-integrity-after", args.timeout)
        try:
            summary = parse((output / "summary.json").read_bytes())
            require(type(summary) is dict and summary.get("schema") == "q92.replay/1", "worker produced no replay report")
        except (OSError, ValueError, TypeError) as exc:
            summary = summarize([], [], before, after, "single-world" if args.world else "full-suite")
            summary["launcher_error"] = str(exc)
        unchanged = before["passed"] and after["passed"] and before.get("manifest_sha256") == after.get("manifest_sha256")
        copied_same_manifest = summary.get("source_manifest_sha256") == before.get("manifest_sha256")
        summary["cleanroom"] = {"worker_exit_code": invocation["exit_code"],
                                "original_source_before": before, "original_source_after": after,
                                "original_source_unchanged": unchanged,
                                "copied_manifest_matches_original": copied_same_manifest}
        summary["passed"] = summary["passed"] and invocation["passed"] and unchanged and copied_same_manifest
        summary["status"] = "passed" if summary["passed"] else "failed"
        save(output / "summary.json", summary)
        return summary


def main():
    sys.set_int_max_str_digits(0)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--output", type=Path, default=ROOT / "replay")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--world", type=Path, help="run only this q92.world/1 file")
    group.add_argument("--holdout", type=Path, help="run the known suite plus this q92.world/1 file")
    parser.add_argument("--timeout", type=int, default=300, help="positive per-process timeout in seconds")
    args = parser.parse_args()
    output = None
    try:
        require(args.timeout > 0, "timeout must be positive")
        for name in ("world", "holdout"):
            path = getattr(args, name)
            if path is not None:
                setattr(args, name, path.resolve(strict=True))
        output = prepared_output(args.output, ROOT)
        summary = worker(args, ROOT, output) if args.worker else launcher(args, ROOT, output)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        summary = {"schema": "q92.replay/1", "status": "failed", "passed": False, "error": str(exc)}
        if output is not None:
            save(output / "summary.json", summary)
    receipt = {"status": summary["status"], "passed": summary["passed"], "counts": summary.get("counts", {}),
               "source_manifest_sha256": summary.get("source_manifest_sha256")}
    if output is not None and (output / "summary.json").exists():
        receipt["summary_sha256"] = digest((output / "summary.json").read_bytes())
    if "error" in summary:
        receipt["error"] = summary["error"]
    print(encode(receipt), end="")
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
