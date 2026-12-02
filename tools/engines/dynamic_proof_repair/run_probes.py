#!/usr/bin/env python3
"""Run every shipped symbolic probe and independently check each certificate."""
import argparse
import json
from pathlib import Path
import sys
import engine
import checker


def main():
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=root / "results")
    target = parser.parse_args().output
    target.mkdir(parents=True, exist_ok=True)
    summary = []
    for path in sorted((root / "probes").glob("*.json")):
        spec = json.loads(path.read_text(encoding="utf8"))
        result = engine.solve(spec)
        checked = checker.check(spec, result)
        (target / path.name).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf8")
        entry = {"probe": path.stem, "status": result["status"], "checker": checked,
                 "frontier_size": len(result.get("frontier", [])),
                 "families": sorted({r["family"] for r in result.get("frontier", [])}),
                 "obstruction": result.get("obstruction"),
                 "drag_kinds": sorted({r["kind"] for r in result.get("drags", [])})}
        summary.append(entry)
        print(path.stem, result["status"], "CHECKED" if checked["valid"] else "REJECTED", entry["families"], entry["drag_kinds"])
        if not checked["valid"]:
            print(checked)
    (target / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf8")
    return 0 if summary and all(r["status"] == "CERTIFIED" and r["checker"]["valid"] for r in summary) else 1


if __name__ == "__main__":
    sys.exit(main())
