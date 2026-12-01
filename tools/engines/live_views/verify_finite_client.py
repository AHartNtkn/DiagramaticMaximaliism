#!/usr/bin/env python3
"""Compare every supplied finite semantic state and transition with runtime.js.

The independent checker constructs the expected graph. This verifier does not
import a synthesis backend. It checks every canonical semantic state and every
declared discrete action at those states. Display permutations and rational
layout coordinates remain subject to the separate gauge-independence proof;
this executable enumeration does not pretend that their full set is finite.

Run from any directory with Python 3 and Node.js installed:
    python3 verify_finite_client.py
    python3 -I verify_finite_client.py --node node specs/order.json
"""

import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent

NODE_CHECK = r"""
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const runtime = require(process.argv[1]);
const payload = JSON.parse(fs.readFileSync(0, 'utf8'));
const spec = payload.source;
assert.deepEqual(runtime.initial(spec), payload.states[0].state,
                 'initial canonical state differs');
for (let index = 0; index < payload.states.length; ++index) {
  const row = payload.states[index];
  assert.deepEqual(runtime.observe(spec, row.state), row.observation,
                   `observation differs at semantic state ${index}`);
}
for (let index = 0; index < payload.steps.length; ++index) {
  const row = payload.steps[index];
  assert.deepEqual(runtime.step(spec, payload.states[row.source].state, row.action),
                   row.expected,
                   `transition ${index} differs: ${JSON.stringify(row.action)}`);
}
process.stdout.write(JSON.stringify({
  status: 'ok',
  kind: spec.kind,
  id: spec.id,
  states: payload.states.length,
  transitions: payload.steps.length
}) + '\n');
"""


def load_checker():
    """Load only the independent file, including under Python isolated mode."""
    module_spec = importlib.util.spec_from_file_location(
        "q61_independent_finite_checker", ROOT / "checker.py")
    if module_spec is None or module_spec.loader is None:
        raise RuntimeError("cannot load independent checker.py")
    checker = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(checker)
    return checker


def verify(path, node, checker):
    source = checker.load_json(path)
    checker.validate(source)
    if source["kind"] not in ("algebra", "order"):
        raise ValueError("finite client verification requires algebra or order")
    states, transitions, _ = checker.finite_graph(source)
    payload = {
        "source": source,
        "states": [
            {"state": state, "observation": checker.observe(source, state)}
            for state in states
        ],
        "steps": [
            {"source": edge["source"], "action": edge["action"],
             "expected": checker.step(source, states[edge["source"]], edge["action"])}
            for edge in transitions
        ],
    }
    process = subprocess.run(
        [node, "-e", NODE_CHECK, str(ROOT / "runtime.js")],
        input=json.dumps(payload, ensure_ascii=True, separators=(",", ":"),
                         allow_nan=False),
        text=True, capture_output=True, check=False,
    )
    if process.returncode:
        detail = process.stderr.strip() or process.stdout.strip()
        raise RuntimeError("Node comparison failed: " + detail)
    report = json.loads(process.stdout)
    expected = {"status": "ok", "kind": source["kind"], "id": source["id"],
                "states": len(states), "transitions": len(transitions)}
    if report != expected:
        raise RuntimeError("Node did not report the expected complete coverage")
    return {**report, "specification": str(path),
            "reference": "independent checker.py",
            "scope": "canonical semantic states and every declared discrete action at each state"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specifications", nargs="*", type=Path,
                        help="finite specification JSON files; default supplied algebra and order controls")
    parser.add_argument("--node", default="node", help="Node.js executable")
    args = parser.parse_args(argv)
    paths = args.specifications or [ROOT / "specs/algebra.json", ROOT / "specs/order.json"]
    checker = load_checker()
    reports = []
    failed = False
    for path in paths:
        try:
            report = verify(path.resolve(), args.node, checker)
            reports.append(report)
        except (OSError, ValueError, TypeError, KeyError, IndexError, RuntimeError,
                ZeroDivisionError, RecursionError) as error:
            failed = True
            report = {"status": "failed", "specification": str(path), "error": str(error)}
        print(json.dumps(report, sort_keys=True, ensure_ascii=True), flush=True)
    summary = {"status": "failed" if failed else "ok",
               "specifications": len(reports),
               "states": sum(report["states"] for report in reports),
               "transitions": sum(report["transitions"] for report in reports)}
    print(json.dumps(summary, sort_keys=True), flush=True)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
