#!/usr/bin/env python3
"""Replay every completion gate against an unchanged prospective source freeze."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent


def local(name):
    spec = importlib.util.spec_from_file_location("q59_replay_" + name, ROOT / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def command(args, destination, label, cwd=ROOT, input_text=None):
    completed = subprocess.run([sys.executable, *args], cwd=cwd, input=input_text, text=True,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (destination / (label + ".log")).write_text(completed.stdout)
    if completed.returncode:
        raise RuntimeError(label + " failed; see " + str(destination / (label + ".log")))
    print(label + ": passed", flush=True)
    return {"passed": True, "exit_code": completed.returncode, "log": label + ".log"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=ROOT / "reproduced")
    args = parser.parse_args()
    destination = args.results.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    freezer = local("freeze")
    report = {"source_before": freezer.verify(ROOT / "freeze.json"), "checks": {}}
    report["checks"]["checker_assembly"] = command(["build_checker.py", "--verify"], destination, "checker-assembly")
    report["checks"]["vocabulary"] = command(["make_vocabulary.py", "--verify"], destination, "vocabulary")
    report["checks"]["baseline_freeze"] = command(["freeze.py", "verify", "freeze.json"], destination, "baseline-freeze", ROOT / "baseline")
    report["checks"]["baseline_tests"] = command(["-m", "unittest", "discover", "-v"], destination, "baseline-tests", ROOT / "baseline")
    report["checks"]["q59_tests"] = command(["-m", "unittest", "discover", "-s", "tests", "-v"], destination, "q59-tests")
    report["checks"]["overlay_proof"] = command(["-I", "research/overlay_witness.py"], destination, "overlay-proof")
    report["checks"]["horn_proof"] = command(["-I", "horn.py", "--pointed"], destination, "horn-proof",
        input_text=json.dumps({"premises": [[["a", "b"], "a"]], "conclusion": ["b", "a"]}))
    report["checks"]["conjugation_proof"] = command(["-I", "conjugation_equations.py"], destination, "conjugation-proof",
        input_text=json.dumps([["a", ["b", "c"]], [["a", "b"], ["a", "c"]]]))
    report["verification"] = local("verification").run(destination, include_existing_blind=True)
    if (ROOT / "blind" / "input.json").exists():
        report["blind_commitment"] = local("blind_check").verify()
    else:
        raise RuntimeError("completion replay requires the prospectively committed blind input")
    report["gallery"] = local("build_gallery").build(destination, destination / "Q59-gallery.html")
    report["source_after"] = freezer.verify(ROOT / "freeze.json")
    report["passed"] = True
    report["seconds"] = round(time.perf_counter() - started, 3)
    (destination / "replay.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
