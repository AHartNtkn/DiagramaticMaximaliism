#!/usr/bin/env python3
"""Regenerate Q55 controls, certificates, diagrams, and verification evidence.

All declared controls are regenerated.  Any inputs/transfer*.json files are
then processed by the same frozen pipeline without special routing.  A
freeze.json file, when present, must have a ``files`` mapping from relative
paths to SHA-256 hashes.  Every listed file and the manifest bytes are checked
before and after reproduction, including when a validation step fails.
"""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def _sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _freeze_snapshot():
    path = ROOT / "freeze.json"
    if not path.exists():
        return {"present": False}
    manifest = json.loads(path.read_text(encoding="utf-8"))
    files = manifest.get("files")
    if not isinstance(files, dict) or not files:
        raise ValueError("freeze.json must have a nonempty files mapping of relative paths to SHA-256 hashes.")
    verified = {}
    for relative, expected in sorted(files.items()):
        candidate = (ROOT / relative).resolve()
        if Path(relative).is_absolute() or not candidate.is_relative_to(ROOT):
            raise ValueError(f"Frozen path is outside the project: {relative}")
        if not isinstance(expected, str) or len(expected) != 64:
            raise ValueError(f"Invalid frozen SHA-256 for {relative}")
        actual = _sha256(candidate)
        if actual != expected:
            raise ValueError(f"Frozen file changed: {relative}; expected {expected}, found {actual}")
        verified[relative] = actual
    return {"present": True, "manifest_sha256": _sha256(path), "files": verified, "before_verified": True}


def _verify_freeze_after(snapshot):
    if not snapshot["present"]:
        if (ROOT / "freeze.json").exists():
            raise ValueError("A freeze manifest appeared during reproduction.")
        return {"present": False}
    if _sha256(ROOT / "freeze.json") != snapshot["manifest_sha256"]:
        raise ValueError("freeze.json changed during reproduction.")
    for relative, expected in snapshot["files"].items():
        actual = _sha256(ROOT / relative)
        if actual != expected:
            raise ValueError(f"Frozen file changed during reproduction: {relative}")
    return {**snapshot, "after_verified": True}


def _summary(name, raw, bundle):
    comparisons = {comparison["task"]: comparison for comparison in bundle["comparisons"]}
    scenes = []
    rows = []
    for scene, quality in zip(bundle["scenes"], bundle["quality"]):
        tasks = []
        for index, task in enumerate(quality["tasks"]):
            supported = not task["unsupported"]
            total = sum(task["costs"]) if supported else None
            task_summary = {
                "task": raw["tasks"][index]["id"],
                "cases": task["cases"],
                "supported": supported,
                "total_probes": total,
                "pareto_frontier": scene["id"] in comparisons[index]["frontier"],
            }
            tasks.append(task_summary)
            rows.append({
                "input": name,
                "scene": scene["id"],
                "substrate": scene["substrate"],
                **task_summary,
                "marks": quality["marks"],
                "cells": quality["cells"],
                "crossings": quality["crossings"],
                "node_edge_incidents": quality["node_edge_incidents"],
                "coincidences": quality["coincidences"],
                "collapsed_pairs": quality["loss"]["collapsed_pairs"],
                "omitted_entries": quality["loss"]["omitted_entries"],
                "layout_minimum": quality["layout_minimum"],
            })
        scenes.append({
            "scene": scene["id"],
            "substrate": scene["substrate"],
            "loss": quality["loss"],
            **{key: quality[key] for key in ("marks", "cells", "crossings", "node_edge_incidents", "coincidences", "layout_minimum")},
            "tasks": tasks,
        })
    structural = bundle["structural"]
    structure_summary = {
        "algebras": [{"sort": algebra["sort"], "partitions_examined": algebra["partitions_examined"], "congruences": len(algebra["congruences"]), "products": len(algebra["products"])} for algebra in structural["algebras"]],
        "incidences": [{"relation": incidence["relation"], "concepts": len(incidence["concepts"]), "point_classes": len(incidence["point_classes"]), "topology": incidence["topology"], "topology_obstruction": incidence["topology_obstruction"]} for incidence in structural["incidences"]],
        "graphs": [{"relation": graph["relation"], "cut_dimensions": len(graph["cuts"]), "obstruction": graph["obstruction"]} for graph in structural["graphs"]],
    }
    return {"input": name, "structural": structure_summary, "scenes": scenes, "comparisons": bundle["comparisons"]}, rows


def _write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def reproduce(destination):
    # Check code and specifications before running any generator or fixture code.
    snapshot = _freeze_snapshot()
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    validation = {"status": "running", "freeze": snapshot, "input_checks": []}
    error = None
    try:
        fixture_process = subprocess.run(
            [sys.executable, str(ROOT / "fixtures.py"), "--out", str(ROOT)],
            cwd=ROOT, capture_output=True, text=True, timeout=180,
        )
        if fixture_process.returncode != 0:
            raise RuntimeError(f"Fixture regeneration failed: {fixture_process.stdout}\n{fixture_process.stderr}")
        validation["fixture_generation"] = json.loads(fixture_process.stdout)
        fixture_manifest = json.loads((ROOT / "test_inputs.json").read_text(encoding="utf-8"))
        paths = [ROOT / entry["input"] for entry in fixture_manifest["fixtures"]]
        paths.extend(sorted((ROOT / "inputs").glob("transfer*.json")))
        if len({path.stem for path in paths}) != len(paths):
            raise ValueError("Input basenames must be distinct.")

        from checker import check
        from synth import synthesize, write_outputs
        from test_pipeline import run_validation

        observations = json.loads((ROOT / "observations.json").read_text(encoding="utf-8"))
        raw_inputs, bundles, summaries, rows = {}, {}, [], []
        for path in paths:
            name = path.stem
            raw = json.loads(path.read_text(encoding="utf-8"))
            bundle = synthesize(raw)
            checked = check(raw, bundle, observations)
            if checked.get("accepted") is not True:
                raise AssertionError(f"Independent checker did not accept {name}.")
            output = destination / name
            write_outputs(bundle, output)
            raw_inputs[name], bundles[name] = raw, bundle
            validation["input_checks"].append({
                "input": str(path.relative_to(ROOT)),
                "input_sha256": _sha256(path),
                "accepted": True,
                "scene_count": len(bundle["scenes"]),
                "certificate": str((output / "certificate.json").relative_to(destination)),
                "certificate_sha256": _sha256(output / "certificate.json"),
                "transfer_input": name.startswith("transfer"),
            })
            summary, task_rows = _summary(name, raw, bundle)
            summaries.append(summary)
            rows.extend(task_rows)

        _write_json(destination / "summary.json", {"inputs": summaries})
        fields = ["input", "scene", "substrate", "task", "cases", "supported", "total_probes", "pareto_frontier", "marks", "cells", "crossings", "node_edge_incidents", "coincidences", "collapsed_pairs", "omitted_entries", "layout_minimum"]
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(buffer, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
        (destination / "summary.csv").write_text(buffer.getvalue(), encoding="utf-8", newline="")
        validation["pipeline_tests"] = run_validation(raw_inputs, bundles)
        validation["status"] = "passed"
    except Exception as caught:
        error = caught
        validation["status"] = "failed"
        validation["exception"] = type(caught).__name__
        validation["error"] = str(caught)
    finally:
        try:
            validation["freeze"] = _verify_freeze_after(snapshot)
        except Exception as freeze_error:
            validation["status"] = "failed"
            validation["freeze_error"] = str(freeze_error)
            if error is None:
                error = freeze_error
        _write_json(destination / "validation.json", validation)
    if error is not None:
        raise error
    return validation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=ROOT / "results", help="Destination directory for generated diagrams and validation evidence.")
    arguments = parser.parse_args()
    try:
        validation = reproduce(arguments.results)
    except Exception as error:
        print(json.dumps({"status": "failed", "exception": type(error).__name__, "error": str(error)}, sort_keys=True))
        return 1
    print(json.dumps({
        "status": validation["status"],
        "inputs": len(validation["input_checks"]),
        "pipeline_tests": validation["pipeline_tests"]["counts"],
        "freeze_verified": validation["freeze"].get("after_verified", False),
        "results": str(arguments.results.resolve()),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
