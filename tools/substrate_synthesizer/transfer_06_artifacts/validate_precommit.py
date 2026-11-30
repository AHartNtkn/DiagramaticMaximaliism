#!/usr/bin/env python3
"""Validate committed task syntax against independent permutation answers.

This second evaluator reads the supplied finite table and interprets the task
AST. It does not import encode.py or any frozen implementation module.
"""

from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent


def main():
    commitment = json.loads((OUT / "precommit.json").read_text())
    for name, digest in commitment["files"].items():
        assert sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    raw = json.loads((ROOT / "inputs/transfer_06.json").read_text())
    expected = json.loads((OUT / "expected_answers.json").read_text())
    sorts = {s["id"]: s["elements"] for s in raw["sorts"]}
    tables = {o["id"]: {tuple(r["args"]): r["value"] for r in o["table"]} for o in raw["operations"]}
    assert set(raw) == {"sorts", "relations", "operations", "tasks"}
    assert len(sorts) == 1 and len(raw["operations"]) == 1 and raw["relations"] == []
    assert len(next(iter(sorts.values()))) == 4
    assert len(next(iter(tables.values()))) == 16

    def evaluate(expr, env):
        assert len(expr) == 1
        tag, body = next(iter(expr.items()))
        if tag == "var":
            return env[body]
        if tag == "op":
            return tables[body["symbol"]].get(tuple(evaluate(arg, env) for arg in body["args"]))
        if tag == "eq":
            return evaluate(body[0], env) == evaluate(body[1], env)
        if tag == "not":
            return not evaluate(body, env)
        if tag == "and":
            return all(evaluate(arg, env) for arg in body)
        if tag == "or":
            return any(evaluate(arg, env) for arg in body)
        if tag in {"exists", "forall"}:
            values = [evaluate(body["body"], {**env, body["var"]: element}) for element in sorts[body["sort"]]]
            return any(values) if tag == "exists" else all(values)
        raise ValueError(f"Unexpected constructor in this committed input: {tag}")

    expected_by_id = {t["id"]: t for t in expected["tasks"]}
    checks = []
    total = 0
    for task in raw["tasks"]:
        names = [v["id"] for v in task["variables"]]
        domains = [sorts[v["sort"]] for v in task["variables"]]
        rows = [
            {"assignment": dict(zip(names, args)), "value": evaluate(task["expression"], dict(zip(names, args)))}
            for args in product(*domains)
        ]
        assert rows == expected_by_id[task["id"]]["rows"], task["id"]
        total += len(rows)
        checks.append({"id": task["id"], "assignments": len(rows), "matched": True})
    result = {
        "validated_at": datetime.now(timezone.utc).isoformat(),
        "phase": "Before synthesizer execution; independently computed permutation answers versus raw AST evaluator",
        "precommit_sha256": sha256((OUT / "precommit.json").read_bytes()).hexdigest(),
        "status": "all_match",
        "total_assignments": total,
        "tasks": checks,
    }
    path = OUT / "precommit_validation.json"
    if not path.exists():
        path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
