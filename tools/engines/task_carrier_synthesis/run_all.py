#!/usr/bin/env python3
"""Regenerate all exact probe results, independently verify them, and run tests."""
import json
from pathlib import Path
import sys
import unittest

from checker import verify
from engine import load_json, solve
import test_suite


def main():
    root = Path(__file__).resolve().parent
    target = root / "results"
    target.mkdir(exist_ok=True)
    summaries = []
    for source in sorted((root / "probes").glob("*.json")):
        spec = load_json(source)
        result = solve(spec)
        verdict = verify(spec, result)
        destination = target / (source.stem + ".result.json")
        destination.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                               encoding="utf-8")
        summaries.append({"probe": source.name, **verdict})
        print("VERIFIED", source.name, json.dumps(verdict, sort_keys=True), flush=True)
    suite = unittest.defaultTestLoader.loadTestsFromModule(test_suite)
    outcome = unittest.TextTestRunner(verbosity=2).run(suite)
    report = {"probes": summaries, "test_methods": outcome.testsRun,
              "failures": len(outcome.failures), "errors": len(outcome.errors),
              "successful": outcome.wasSuccessful()}
    (target / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0 if outcome.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
