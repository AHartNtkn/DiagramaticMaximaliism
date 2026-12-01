#!/usr/bin/env python3
"""Reproduce Q65 tests, isolated replay, rendering and Node state agreement."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import freeze
import build_checker

ROOT = Path(__file__).resolve().parent


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def bind_subjects(specification, evidence):
    expected = [{k: item[k] for k in ("name", "kind", "input")} for item in specification["inputs"]]
    actual = [{k: item[k] for k in ("name", "kind", "input")} for item in evidence["records"]]
    if (evidence.get("schema") != "q65-v1" or canonical(actual) != canonical(expected)
            or canonical(evidence.get("comparisons", [])) != canonical(specification.get("comparisons", []))):
        raise ValueError("synthesized evidence does not certify the submitted input subjects")
    return {"ok": True, "records": len(expected),
            "subjects_sha256": freeze.digest(canonical(expected).encode("utf-8"))}


def run(inputs, output, expected_hashes=None):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    records, comparisons, names, snapshots = [], [], set(), []
    for source in inputs:
        path = Path(source).resolve()
        contents = path.read_bytes()
        hashed = freeze.digest(contents)
        if expected_hashes is not None and str(path) in expected_hashes and hashed != expected_hashes[str(path)]:
            raise ValueError("input bytes differ from the authored receipt: " + str(path))
        snapshots.append({"path": str(path), "sha256": hashed})
        value = json.loads(contents.decode("utf-8"))
        if value.get("schema") != "q65-input-v1":
            raise ValueError("wrong input schema")
        for entry in value["inputs"]:
            if entry["name"] in names:
                raise ValueError("duplicate input name")
            names.add(entry["name"])
            records.append(entry)
        comparisons.extend(value.get("comparisons", []))
    specification = {"schema": "q65-input-v1", "inputs": records, "comparisons": comparisons}
    specification_file = output / "evaluated-inputs.json"
    write_json(specification_file, specification)
    report = {"schema": "q65-verification-v1", "ok": False,
              "started_utc": datetime.now(timezone.utc).isoformat(),
              "inputs": snapshots,
              "python": sys.version.split()[0], "checks": {},
              "browser_layout": {"verified": False,
                  "reason": "The required Node tests use a DOM/event model, not a browser CSS engine."}}
    frozen = (ROOT / "freeze-manifest.json").exists()
    report["freeze_before"] = freeze.verify(ROOT) if frozen else {"status": "not_yet_created"}
    if (ROOT / "checker.py").read_bytes() != build_checker.assembled_text().encode("utf-8"):
        raise ValueError("standalone checker differs from the independent verifier fragments")
    report["checker_assembly"] = {"ok": True}
    report_file = output / "verification.json"

    def command(label, arguments, cwd=ROOT, timeout=300, parse_json=True):
        proc = subprocess.run(arguments, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        log = "$ " + " ".join(map(str, arguments)) + "\n" + proc.stdout + proc.stderr
        (output / (label + ".log")).write_text(log, encoding="utf-8")
        result = {"exit_code": proc.returncode, "log": label + ".log"}
        if parse_json and proc.returncode == 0:
            result["result"] = json.loads(proc.stdout)
        if label == "unit-tests":
            match = re.search(r"Ran (\d+) tests? in", proc.stderr)
            if match:
                result["tests"] = int(match[1])
        report["checks"][label] = result
        write_json(report_file, report)
        if proc.returncode != 0:
            raise RuntimeError(label + " failed; see " + str(output / (label + ".log")))
        return proc

    command("unit-tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], parse_json=False)
    evidence = output / "evidence.json"
    command("synthesis", [sys.executable, str(ROOT / "engine.py"), "--input", str(specification_file),
                           "--output", str(evidence)], parse_json=False)
    evidence_bytes = evidence.read_bytes()
    report["subject_binding"] = bind_subjects(specification, json.loads(evidence_bytes))
    with tempfile.TemporaryDirectory(prefix="q65-standalone-") as directory:
        checker = Path(directory) / "checker.py"
        shutil.copyfile(ROOT / "checker.py", checker)
        command("isolated-checker", [sys.executable, "-I", str(checker), str(evidence)], cwd=directory)
    html = output / "inspector.html"
    command("render", [sys.executable, str(ROOT / "render.py"), str(evidence), str(html)])
    command("state-agreement", ["node", str(ROOT / "state_agreement.js"), str(evidence), str(html)])
    for width in (1280, 480):
        command("dom-agreement-" + str(width), ["node", str(ROOT / "dom_agreement.js"), str(html), str(width)])
    command("port-boundary", [sys.executable, str(ROOT / "port_boundary.py")])
    # A second render must be byte-identical: this also binds the delivered HTML
    # to the same checked evidence and frozen JS/template, without a browser.
    with tempfile.TemporaryDirectory(prefix="q65-render-replay-") as directory:
        second = Path(directory) / "inspector.html"
        command("render-replay", [sys.executable, str(ROOT / "render.py"), str(evidence), str(second)])
        if second.read_bytes() != html.read_bytes():
            raise ValueError("renderer is not byte reproducible on the checked evidence")
    if evidence.read_bytes() != evidence_bytes:
        raise ValueError("evidence bytes changed during replay")
    report["artifacts"] = {p.name: {"bytes": p.stat().st_size, "sha256": freeze.digest(p.read_bytes())}
                           for p in (specification_file, evidence, html)}
    report["freeze_after"] = freeze.verify(ROOT) if frozen else {"status": "not_yet_created"}
    report["node"] = subprocess.run(["node", "--version"], check=True, capture_output=True, text=True).stdout.strip()
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    report["ok"] = True
    write_json(report_file, report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, action="append", help="repeat to combine fresh and training inputs")
    parser.add_argument("--out", type=Path, default=ROOT / "reports" / "training")
    args = parser.parse_args()
    result = run(args.inputs or [ROOT / "examples" / "inputs.json"], args.out)
    print(json.dumps({"ok": result["ok"], "report": str(args.out.resolve() / "verification.json"),
                      "tests": result["checks"]["unit-tests"]["tests"],
                      "state_agreement": result["checks"]["state-agreement"]["result"]}, sort_keys=True))


if __name__ == "__main__":
    main()
