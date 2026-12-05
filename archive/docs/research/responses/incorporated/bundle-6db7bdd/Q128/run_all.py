#!/usr/bin/env python3
"""Replay the complete round-04 evidence in a temporary copy, preserving seals."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
MODEL_NAMES = ["capped-paths-base", "capped-paths-expanded", "capped-paths-minimax",
               "word", "word-single", "mask", "mask-law", "multisort-dag", "nullary"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", action="store_true", help="Also exercise the actual installed QtWebEngine browser")
    parser.add_argument("--render", action="store_true", help="Regenerate PNG/SVG figures with installed Inkscape")
    parser.add_argument("--prior", action="store_true", help="Also replay the preserved Q191 archive with installed SymPy and Node")
    parser.add_argument("--skip-exhaustive", action="store_true", help="Run all other gates without the 2,112-model exhaustive sweep")
    parser.add_argument("--report", type=Path, help="Write a standalone replay report at this explicit path")
    args = parser.parse_args()
    node = os.environ.get("CODEX_PRIMARY_RUNTIME_NODE") or shutil.which("node")
    if not node:
        parser.error("An installed Node runtime is required for the separate JavaScript reader")
    directory = Path(tempfile.mkdtemp(prefix="q128-04-replay-"))
    work = directory / "evidence"
    shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "replay", "Q191-complete", "Q128-03-evidence"))
    python = sys.executable
    commands = [
        ("provenance_and_chronology", [python, "verify_provenance.py"]),
        ("independent_unit_and_mutation_checks", [python, "-m", "unittest", "discover", "-p", "test_*.py", "-v"]),
        ("disclosed_compiler_controls", [python, "check_compiler_controls.py"]),
    ]
    for name in MODEL_NAMES[:3]:
        commands.append(("unchanged_compile_" + name, [python, "context_synthesis.py", "fresh/" + name + ".json", "models/" + name + ".json"]))
    commands.extend([
        ("all_compiled_models", [python, "verify_all_models.py"]),
        ("original_native_path_definitions", [python, "fresh/verify_native.py"]),
        ("native_response_role_interpretation", [python, "fresh/audit_interpretation.py"]),
        ("original_late_mark_readings_replay", [python, "run_late_queries.py"]),
        ("independent_late_native_audit", [python, "audit_late_queries.py"]),
        ("javascript_control_expectations", [python, "build_reader_cases.py"]),
        ("javascript_late_native_expectations", [python, "build_late_reader_cases.py"]),
        ("independent_javascript_reader", [node, "verify_reader.js"]),
        ("strong_baseline_protocols", [python, "baseline_costs.py"]),
        ("independent_baseline_arithmetic_and_copy_audit", [python, "verify_baseline_costs.py"]),
    ])
    if not args.skip_exhaustive:
        commands.append(("exhaustive_native_and_dynamic_matrix", [python, "exhaustive_controls.py"]))
    if args.render:
        commands.append(("rebuild_figures", [python, "render_figures.py"]))
    commands.extend([
        ("exported_geometry_and_keys", [python, "verify_geometry.py"]),
        ("independent_original_law_figure_readback", [python, "fresh/verify_figure_marks.py"]),
        ("rebuild_standalone_workbench", [python, "build_viewer.py"] + ["models/" + name + ".json" for name in MODEL_NAMES]),
        ("presentation_resource_ledger", [python, "presentation_costs.py"]),
    ])
    if args.browser:
        commands.append(("actual_browser_geometry_and_interactions", [python, "verify_workbench.py"]))
    if args.prior:
        commands.append(("preserved_Q191_replay", [python, "prior/replay_baselines.py"]))
    commands.append(("seals_preserved_after_replay", [python, "verify_provenance.py"]))
    report = {"schema": "q128-04.reproduction/1", "started_utc": datetime.now(timezone.utc).isoformat(),
              "original_evidence_directory": str(ROOT), "replay_directory": str(work),
              "python": sys.version, "node": str(node), "options": {k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()},
              "checks": [], "status": "running"}
    report_path = args.report.resolve() if args.report else directory / "reproduction-results.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for name, argv in commands:
        print("RUN " + name, flush=True)
        started = time.monotonic()
        result = subprocess.run(argv, cwd=work, env=env, capture_output=True, text=True, check=False)
        item = {"name": name, "argv": argv, "returncode": result.returncode,
                "status": "passed" if result.returncode == 0 else "failed",
                "elapsed_seconds": round(time.monotonic() - started, 4), "stdout": result.stdout, "stderr": result.stderr}
        report["checks"].append(item)
        print(item["status"].upper() + " " + name, flush=True)
        if result.returncode:
            print(result.stdout + result.stderr, flush=True)
            report["status"] = "failed"
            report_path.write_text(json.dumps(report, indent=2) + "\n")
            return 1
        report_path.write_text(json.dumps(report, indent=2) + "\n")
    report["status"] = "all_requested_gates_passed"
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "passed_gates": len(report["checks"]), "report": str(report_path)}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
