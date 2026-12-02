#!/usr/bin/env python3
"""Write the chosen holdout sources once, without executing either solver."""

import hashlib
import itertools
import json
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EXPECTED_FREEZE = "51c4968da81f3b628a93a0d12d13fc2f7bf270f794c6d559fbabaa329eb95bc0"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def write_new(path, data):
    with path.open("xb") as stream:
        stream.write(data)


def var(index):
    return {"var": index}


def call(symbol, *arguments):
    return {"op": symbol, "args": list(arguments)}


def equation(identifier, variables, left, right):
    return {"id": identifier, "variables": variables, "left": left, "right": right}


def operation(symbol, arity, states, function):
    inverse = {state: index for index, state in enumerate(states)}
    return {
        "symbol": symbol,
        "arity": arity,
        "table": [inverse[function(*arguments)] for arguments in itertools.product(states, repeat=arity)],
    }


def positive():
    states = [(1, 0), (0, 1), (1, 1), (0, 0)]
    x, y, z = var(0), var(1), var(2)

    def m(*arguments):
        return call("nu8", *arguments)

    def t(argument):
        return call("qe3", argument)

    return {
        "schema": "q97.spec/1",
        "elements": ["vx9", "kp2", "sz7", "bd4"],
        "operations": [
            operation("nu8", 2, states, lambda a, b: (a[0], b[1])),
            operation("qe3", 1, states, lambda a: (1 - a[0], a[1])),
        ],
        "relations": [],
        "equations": [
            equation("e6k", 1, m(x, x), x),
            equation("r2p", 3, m(m(x, y), z), m(x, z)),
            equation("v9c", 3, m(x, m(y, z)), m(x, z)),
            equation("g4m", 1, t(t(x)), x),
            equation("b7q", 2, t(m(x, y)), m(t(x), t(y))),
        ],
    }


def negative():
    states = [(0, 1), (1, 1), (0, 0), (1, 0)]
    x, y, z = var(0), var(1), var(2)

    def q(*arguments):
        return call("du5", *arguments)

    def c(argument):
        return call("za7", argument)

    def majority(a, b, d):
        return tuple(int(a[index] + b[index] + d[index] >= 2) for index in range(2))

    return {
        "schema": "q97.spec/1",
        "elements": ["hx6", "mr1", "ct8", "wf3"],
        "operations": [
            operation("du5", 3, states, majority),
            operation("za7", 1, states, lambda a: (1 - a[0], 1 - a[1])),
        ],
        "relations": [],
        "equations": [
            equation("p8a", 2, q(x, x, y), x),
            equation("n3z", 2, q(x, y, x), x),
            equation("s6d", 2, q(y, x, x), x),
            equation("k1v", 1, c(c(x)), x),
            equation("f9r", 3, c(q(x, y, z)), q(c(x), c(y), c(z))),
            equation("u4h", 2, q(x, c(x), y), y),
        ],
    }


def main():
    outputs = [HERE / "h37.spec.json", HERE / "h82.spec.json", HERE / "pre-execution.json"]
    guards = outputs + [HERE / "attempt-1.started.json", HERE / "attempt-1.receipt.json"]
    existing = [str(path) for path in guards if path.exists()]
    if existing:
        raise SystemExit("Refusing to overwrite an existing holdout artifact: " + ", ".join(existing))
    freeze_bytes = (ROOT / "FREEZE.json").read_bytes()
    if sha256(freeze_bytes) != EXPECTED_FREEZE:
        raise SystemExit("Frozen manifest digest differs from the independently supplied digest")
    frozen = json.loads(freeze_bytes)
    for relative, expected in frozen["files"].items():
        if sha256((ROOT / relative).read_bytes()) != expected:
            raise SystemExit("Frozen file digest differs: " + relative)
    records = []
    for name, spec in [("h37", positive()), ("h82", negative())]:
        source_bytes = encode(spec)
        write_new(HERE / (name + ".spec.json"), source_bytes)
        records.append({"name": name, "spec_file_sha256": sha256(source_bytes)})
    pre_execution = {
        "schema": "q97.holdout-pre-execution/1",
        "recorded_utc": datetime.now(timezone.utc).isoformat(),
        "freeze_sha256": EXPECTED_FREEZE,
        "frozen_sha256": {name: frozen["files"][name] for name in ["engine.py", "checker.py"]},
        "construction_note_sha256": sha256((HERE / "CONSTRUCTION.md").read_bytes()),
        "source_writer_sha256": sha256(Path(__file__).read_bytes()),
        "attempt_runner_sha256": sha256((HERE / "run_attempt.py").read_bytes()),
        "cases": records,
    }
    write_new(HERE / "pre-execution.json", encode(pre_execution))
    print(json.dumps(pre_execution, indent=2))


if __name__ == "__main__":
    main()
