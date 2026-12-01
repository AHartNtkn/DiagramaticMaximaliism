#!/usr/bin/env python3
"""Verify prospective commitments and task answers without the synthesizer."""
from itertools import product
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent


def require(test, message):
    if not test:
        raise ValueError(message)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def evaluate(raw, expression, environment):
    """Direct interpretation in raw opaque identifiers; no canonicalizer."""
    sorts = {s["id"]: s["elements"] for s in raw["sorts"]}
    operations = {o["id"]: o for o in raw["operations"]}
    relations = {r["id"]: r for r in raw["relations"]}
    tag, data = next(iter(expression.items()))
    sub = lambda t, env=environment: evaluate(raw, t, env)
    if tag == "var":
        return environment[data]
    if tag == "const":
        return data["element"]
    if tag in {"forall", "exists"}:
        values = [sub(data["body"], {**environment, data["var"]: x}) for x in sorts[data["sort"]]]
        return all(values) if tag == "forall" else any(values)
    if tag == "not":
        return not sub(data)
    if tag in {"eq", "leq", "and", "or"}:
        values = list(map(sub, data))
        if tag == "eq":
            return canonical(values[0]) == canonical(values[1])
        if tag == "leq":
            return None not in values and values[0] <= values[1]
        return all(values) if tag == "and" else any(values)
    arguments = [sub(arg) for arg in data["args"]]
    if tag == "op":
        if None in arguments:
            return None
        entries = operations[data["symbol"]]["table"]
        return next((row["value"] for row in entries if row["args"] == arguments), None)
    if tag in {"rel", "row_leq", "adherence", "distance"}:
        if None in arguments:
            return None if tag == "distance" else False
        relation = relations[data["symbol"]]
        tuples = set(map(tuple, relation["tuples"]))
        if tag == "rel":
            return tuple(arguments) in tuples
        if tag in {"row_leq", "adherence"}:
            a, b = arguments
            columns = sorts[relation["sorts"][1]]
            if tag == "row_leq":
                return all((a, u) not in tuples or (b, u) in tuples for u in columns)
            return all((a, u) not in tuples or any((x, u) in tuples for x in b) for u in columns)
        a, b = arguments
        distances, pending = {a: 0}, [a]
        while pending:
            x = pending.pop(0)
            for u, v in tuples:
                if u == x and v not in distances:
                    distances[v] = distances[x] + 1
                    pending.append(v)
        return distances.get(b)
    raise ValueError("unsupported task constructor")


def expected_cases(raw, task):
    sorts = {s["id"]: s["elements"] for s in raw["sorts"]}
    domains = []
    for variable in task["variables"]:
        if "sort" in variable:
            domains.append(sorts[variable["sort"]])
        else:
            values = sorted(sorts[variable["subsets"]])
            domains.append([[v for i, v in enumerate(values) if mask & (1 << i)] for mask in range(1 << len(values))])
    result = []
    for values in product(*domains):
        assignment = {v["id"]: x for v, x in zip(task["variables"], values)}
        result.append({"assignment": assignment, "value": evaluate(raw, task["expression"], assignment)})
    return sorted(result, key=lambda x: canonical(x["assignment"]))


def verify(root=ROOT):
    folder = root / "blind"
    receipt = json.loads((folder / "commitment.json").read_text())
    require(receipt["phase"] == "answers_committed_before_input", "no prospective answer commitment")
    require(sha256(root / "freeze.json") == receipt["freeze_manifest_sha256"], "different source freeze")
    require(sha256(folder / "selection.md") == receipt["selection_sha256"], "prospective selection changed")
    require(sha256(folder / "answers.json") == receipt["answers_sha256"], "precommitted task answers changed")
    raw = json.loads((folder / "input.json").read_text())
    answers = json.loads((folder / "answers.json").read_text())
    require(set(answers) == {"format", "tasks"} and answers["format"] == "Q59-blind-answers-1", "answer file format")
    wanted = {t["id"]: t for t in raw["tasks"]}
    supplied = {t["id"]: t for t in answers["tasks"]}
    require(len(supplied) == len(answers["tasks"]) and set(supplied) == set(wanted), "task answer coverage")
    case_count = 0
    for name, task in wanted.items():
        require(set(supplied[name]) == {"id", "cases"}, "answer task fields")
        observed = sorted(supplied[name]["cases"], key=lambda x: canonical(x["assignment"]))
        expected = expected_cases(raw, task)
        require(canonical(observed) == canonical(expected), "precommitted answer disagrees: " + name)
        case_count += len(expected)
    return {"verified": True, "tasks": len(wanted), "assignments": case_count,
            "input_sha256": sha256(folder / "input.json"), "answers_sha256": receipt["answers_sha256"],
            "freeze_manifest_sha256": receipt["freeze_manifest_sha256"],
            "protocol_limit": "hashes plus the recorded prospective interaction establish this run's ordering; no external timestamp authority is claimed"}


def main():
    try:
        result = verify()
    except (ValueError, KeyError, OSError, TypeError) as error:
        print(json.dumps({"verified": False, "error": str(error)}))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
