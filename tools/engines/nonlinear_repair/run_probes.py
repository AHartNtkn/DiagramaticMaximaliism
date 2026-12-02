"""Run every supplied polynomial probe and independently verify its result."""
import argparse
import json
import sys
from pathlib import Path

if __package__:
    from . import checker, engine
else:
    import checker
    import engine


def main(argv=None):
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    parser = argparse.ArgumentParser(description=__doc__)
    root = Path(__file__).resolve().parent
    parser.add_argument("--inputs", type=Path, default=root / "probes")
    parser.add_argument("--output-dir", type=Path, default=root / "results")
    args = parser.parse_args(argv)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary = []
    paths = sorted(args.inputs.glob("*.json"))
    if not paths:
        parser.error("the input directory has no JSON probes")
    for path in paths:
        specification = json.loads(path.read_text(encoding="utf-8"))
        result = engine.solve(specification)
        verification = checker.check(specification, result)
        (args.output_dir / path.name).write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
        summary.append({"probe": path.name, "status": result["status"],
                        "decisions": {k: v["status"] for k, v in result["decisions"].items()},
                        "frontier_size": len(result["frontier"]), "verification": verification})
    encoded = json.dumps(summary, indent=2)+"\n"
    (args.output_dir / "verification.json").write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0 if all(entry["verification"]["ok"] for entry in summary) else 1


if __name__ == "__main__":
    raise SystemExit(main())
