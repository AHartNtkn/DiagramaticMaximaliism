"""Check the derived display, all charged observations, and their source meanings."""
import argparse
import json
from pathlib import Path

from input_spec import validate
from verify import check_case, check_public, equal, fraction, record, require


def check(spec, report):
    validate(spec)
    record(report, ("public", "scene", "runs", "reuses"), "report")
    public = report["public"]
    offsets = check_public(public)
    wanted = sorted({fraction(t, "threshold") for t in [0, *spec.get("thresholds", [])]})
    require(offsets == wanted, "threshold set differs from the source specification")
    equal(len(spec["source"]), public["n"], "number of names")
    equal(spec["device"], public["device"], "declared observer")
    if public["status"] != "ready":
        equal(report["scene"], None, "unavailable scene")
        equal(report["runs"], [], "unavailable acquisitions")
        equal(report["reuses"], [], "unavailable reuses")
        return {"verified": True, "status": public["status"]}
    trials = spec.get("trials", [])
    equal(len(trials), len(report["runs"]), "requested run count")
    reuses = []
    for index, (trial, run) in enumerate(zip(trials, report["runs"])):
        equal(trial["query"], run["query"], "requested query")
        options = trial.get("options", {})
        expected = {"read_budget": options.get("read_budget", public["slots"]),
                    "view_budget": options.get("view_budget", max(1, public["slots"])),
                    "full_witness": options.get("full_witness", False)}
        equal(expected, run["options"], "requested budget")
        noise = options.get("noise", 0)
        cycle = noise if isinstance(noise, list) else [noise]
        for k, obs in enumerate(run["observations"]):
            slot = obs["slot"]
            require(type(slot) is int and 0 <= slot < public["slots"], "invalid observed address")
            equal(report["scene"]["sites"][slot] + cycle[k % len(cycle)], obs["value"],
                  "requested simulated noise")
        reuses.extend((index, q) for q in trial.get("reuse", []))
    equal(reuses, [(r["from_run"], r["query"]) for r in report["reuses"]], "requested evidence reuse")
    return {"verified": True, **check_case({**report, "source": spec["source"]})}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        result = check(json.loads(args.input.read_text()), json.loads(args.report.read_text()))
        print(json.dumps(result))
    except (ValueError, KeyError, TypeError, IndexError, ZeroDivisionError) as exc:
        parser.error(str(exc))
