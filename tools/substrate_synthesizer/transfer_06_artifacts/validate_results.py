#!/usr/bin/env python3
"""Compare frozen output with precommitted answers without frozen imports."""

from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent


def write(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + "\n")


def partitions(n):
    def extend(prefix):
        if len(prefix) == n:
            yield tuple(prefix)
            return
        for label in range(max(prefix, default=-1) + 2):
            yield from extend(prefix + [label])
    yield from extend([])


def decode_rows(code):
    n = code["n"]
    assert len(code["lehmer"]) == n
    rows = []
    for digits in code["lehmer"]:
        available = list(range(n))
        row = []
        assert len(digits) == n
        for digit in digits:
            assert type(digit) is int and 0 <= digit < len(available)
            row.append(available.pop(digit))
        rows.append(row)
    return rows


def properties(table):
    n = len(table)
    q = lambda a, b: table[a][b]
    failures = []
    for a, b, c in product(range(n), repeat=3):
        left, right = q(q(a, b), c), q(q(a, c), q(b, c))
        if left != right:
            failures.append({"a": a, "b": b, "c": c, "left": left, "right": right})
    return {
        "row_bijective": all(len(set(row)) == n for row in table),
        "column_bijective": all(len({row[col] for row in table}) == n for col in range(n)),
        "idempotent": all(table[a][a] == a for a in range(n)),
        "right_self_distributive": not failures,
        "self_distributivity_failure_count": len(failures),
        "first_self_distributivity_failure": failures[0] if failures else None,
    }


def main():
    commitment = json.loads((OUT / "precommit.json").read_text())
    for name, digest in commitment["files"].items():
        assert sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    expected = json.loads((OUT / "expected_answers.json").read_text())
    bundle = json.loads((ROOT / "results/transfer_06/bundle.json").read_text())
    execution = json.loads((OUT / "execution.json").read_text())
    assert len(execution) == 3 and all(run["returncode"] == 0 for run in execution)
    checked = json.loads(execution[1]["stdout"])
    assert checked["accepted"] is True
    assert checked["quality"] == bundle["quality"]
    assert checked["comparisons"] == bundle["comparisons"]
    write("checker_result.json", checked)

    expected_by_id = {t["id"]: t for t in expected["tasks"]}
    assert len(expected_by_id) == len(bundle["tasks"]) == 12
    validations = []
    total_matches = 0
    for scene, quality in zip(bundle["scenes"], bundle["quality"]):
        checked_tasks = []
        for task, actual in zip(bundle["tasks"], quality["tasks"]):
            item = expected_by_id[task["id"]]
            names = item["variables"]
            by_assignment = {tuple(row["assignment"][name] for name in names): row["value"] for row in item["rows"]}
            expected_values = []
            domains = [bundle["maps"]["elements"][decl["sort"]] for decl in task["variables"]]
            for labels in product(*domains):
                value = by_assignment[labels]
                if isinstance(value, str):
                    value = bundle["maps"]["elements"][0].index(value)
                expected_values.append(value)
            assert actual["cases"] == len(expected_values)
            if actual["unsupported"]:
                assert all(actual[key] is None for key in ("answers", "costs", "total", "worst"))
                checked_tasks.append({"id": task["id"], "cases": len(expected_values), "status": "unsupported"})
            else:
                assert actual["answers"] == expected_values, (scene["id"], task["id"])
                total_matches += len(expected_values)
                checked_tasks.append({"id": task["id"], "cases": len(expected_values), "status": "exact_match"})
        validations.append({"scene": scene["id"], "substrate": scene["substrate"], "tasks": checked_tasks})
    assert total_matches == 3 * 549 == 1647

    operation = bundle["normalized"]["operations"][0]
    q = {tuple(row["args"]): row["value"] for row in operation["table"]}
    all_partitions = list(partitions(4))
    assert len(all_partitions) == 15
    congruences = [p for p in all_partitions if all(
        p[q[a, c]] == p[q[b, d]]
        for a, b, c, d in product(range(4), repeat=4)
        if p[a] == p[b] and p[c] == p[d]
    )]
    discovered = [tuple(c["map"]) for c in bundle["structural"]["algebras"][0]["congruences"]]
    assert congruences == discovered == [(0, 0, 0, 0), (0, 1, 2, 3)]
    assert bundle["structural"]["algebras"][0]["products"] == []

    mutations = []
    for scene in bundle["scenes"]:
        if scene["substrate"] in {"latin_table", "translation_matching"}:
            admitted = scene["ledger"]["illegal_states"]["admitted"]
            candidate = next(item["code"] for item in admitted if item["law"] == "idempotent")
            table = decode_rows(candidate)
            facts = properties(table)
            assert facts["row_bijective"]
            assert not facts["column_bijective"] and not facts["idempotent"]
            assert not facts["right_self_distributive"]
            mutations.append({"scene": scene["id"], "code": candidate, "decoded_table": table, "properties": facts})
    write("admitted_nonquandle_states.json", mutations)

    all_ledgers = [{"scene": s["id"], "substrate": s["substrate"], "ledger": s["ledger"]} for s in bundle["scenes"]]
    write("law_ledgers.json", all_ledgers)
    fronts = [{"task": bundle["tasks"][c["task"]]["id"], **{
        mode: {key: val for key, val in c[mode].items() if key != "vectors"}
        for mode in ("sequential", "joint")
    }} for c in bundle["comparisons"]]
    write("all_fronts.json", fronts)
    result = {
        "validated_at": datetime.now(timezone.utc).isoformat(),
        "status": "all_supported_answers_match_precommit",
        "precommitted_assignments": 549,
        "matched_scene_answers": total_matches,
        "supported_scenes": [0, 1, 2],
        "unsupported_scenes": [3],
        "unsupported_tasks_in_scene_3": list(expected_by_id),
        "checker_accepted": True,
        "freeze_after_run": json.loads(execution[2]["stdout"]),
        "independent_congruence_validation": {"partitions": len(all_partitions), "congruences": congruences, "products": []},
        "scenes": validations,
        "attempts": 1,
        "failed_trials": [],
    }
    write("validation_results.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "scenes"}, indent=2))
    print(json.dumps({"admitted_nonquandle_states": mutations}, indent=2))


if __name__ == "__main__":
    main()
