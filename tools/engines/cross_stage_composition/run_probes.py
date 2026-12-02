"""Regenerate and independently check every supplied finite composition example."""

import argparse
import json
from pathlib import Path

import checker
import engine


def run(directory, destination):
    destination.mkdir(parents=True, exist_ok=True)
    summaries = []
    paths = sorted(directory.glob("*.json"))
    if not paths:
        raise ValueError("No JSON probes were found in " + str(directory))
    for path in paths:
        spec = engine.load_json(path)
        report = engine.synthesize(spec)
        checker.check(spec, report)
        target = destination / path.name
        target.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                          encoding="utf-8")
        summary = {
            "probe": path.stem,
            "name": spec["name"],
            "candidates": len(report["candidates"]),
            "ledger_entries": len(report["ledger"]),
            "greedy_final": report["greedy"]["stage3"],
            "greedy_feasible": report["greedy"]["feasible"],
            "joint_feasible": report["joint"]["feasible"],
            "frontier": report["joint"]["frontier"],
            "feasible_frontier": report["joint"]["feasible_frontier"],
            "local_feasibility": report["joint"]["local_feasibility"],
            "cores": [entry["requirements"] for entry in report["joint"]["cores"]],
            "systems": [
                {"id": row["id"], "medium": row["medium"], "choice": row["choice"],
                 "dimension": row["dimension"], "law_tiers": row["law_tiers"],
                 "C_P": row["reader"]["cost"],
                 "proofs": {name: {"supports": value["supports"],
                                    "min_size": value["min_size"], "min_depth": value["min_depth"]}
                            for name, value in row["proof"]["targets"].items()},
                 "interactive_defects": row["interaction"]["defects"],
                 "epistemic_classes": row["interaction"]["class_counts"],
                 "grid_margin": row["interaction"]["grid_margin"], "feasible": row["feasible"]}
                for row in report["candidates"]]}
        summaries.append(summary)
        print(path.stem + ": " + str(summary["candidates"]) + " candidates; feasible "
              + str(summary["joint_feasible"]) + "; frontier " + str(summary["frontier"]) + "; checked")
    (destination / "summary.json").write_text(
        json.dumps(summaries, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    return summaries


def main():
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probes", type=Path, default=root / "probes")
    parser.add_argument("--output", type=Path, default=root / "results")
    args = parser.parse_args()
    run(args.probes, args.output)


if __name__ == "__main__":
    main()
