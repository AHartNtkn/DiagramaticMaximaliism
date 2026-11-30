#!/usr/bin/env python3
"""Independent task and result audit; imports no frozen implementation module."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "transfer_artifacts"


def read(relative):
    return json.loads((ROOT / relative).read_text())


commitment = read("transfer_artifacts/pre_synthesis_commitment.json")
for name, digest in commitment["files"].items():
    assert sha256((ROOT / name).read_bytes()).hexdigest() == digest, name

raw = read("inputs/transfer_05.json")
expected = read("transfer_artifacts/expected_tasks.json")
bundle = read("results/transfer_05/bundle.json")
checker = read("transfer_artifacts/checker_result.json")
definition = read("transfer_artifacts/independent_definition.json")
assert checker["accepted"] is True
assert checker["quality"] == bundle["quality"]
assert checker["comparisons"] == bundle["comparisons"]

raw_sorts = {sort["id"]: sort["elements"] for sort in raw["sorts"]}
raw_operations = {
    operation["id"]: {tuple(row["args"]): row["value"] for row in operation["table"]}
    for operation in raw["operations"]
}
canonical_sorts = {
    i: list(range(size)) for i, size in enumerate(bundle["normalized"]["sizes"])
}
canonical_operations = {
    i: {tuple(row["args"]): row["value"] for row in operation["table"]}
    for i, operation in enumerate(bundle["normalized"]["operations"])
}


def evaluate(expr, assignment, sorts, operations):
    """Interpret precisely the expression constructors used in the fixed trial."""
    assert len(expr) == 1
    key, value = next(iter(expr.items()))
    if key == "var":
        return assignment[value]
    if key == "op":
        args = tuple(evaluate(a, assignment, sorts, operations) for a in value["args"])
        if any(arg is None for arg in args):
            return None
        return operations[value["symbol"]].get(args)
    if key == "eq":
        left, right = [evaluate(a, assignment, sorts, operations) for a in value]
        return left == right
    if key == "not":
        result = evaluate(value, assignment, sorts, operations)
        assert type(result) is bool
        return not result
    if key in ("and", "or"):
        results = [evaluate(a, assignment, sorts, operations) for a in value]
        assert all(type(result) is bool for result in results)
        return all(results) if key == "and" else any(results)
    if key in ("exists", "forall"):
        results = [
            evaluate(value["body"], dict(assignment, **{value["var"]: element}), sorts, operations)
            for element in sorts[value["sort"]]
        ]
        assert all(type(result) is bool for result in results)
        return any(results) if key == "exists" else all(results)
    raise AssertionError(f"Unimplemented constructor in fixed trial: {key}")


raw_tasks = {task["id"]: task for task in raw["tasks"]}
canonical_tasks = {task["id"]: (i, task) for i, task in enumerate(bundle["tasks"])}
meanings = {task["task"]: task["meaning"] for task in definition["task_meanings_and_counts"]}
maps = bundle["maps"]
sort_index = {label: i for i, label in enumerate(maps["sorts"])}
element_index = {
    sort: {label: i for i, label in enumerate(maps["elements"][sort_index[sort]])}
    for sort in maps["sorts"]
}

# Check every raw operation entry against the normalized table independently.
for raw_op in raw["operations"]:
    index = maps["operations"].index(raw_op["id"])
    normalized = bundle["normalized"]["operations"][index]
    assert normalized["inputs"] == [sort_index[s] for s in raw_op["inputs"]]
    assert normalized["output"] == sort_index[raw_op["output"]]
    converted = {
        tuple(element_index[s][arg] for s, arg in zip(raw_op["inputs"], row["args"])):
        element_index[raw_op["output"]][row["value"]]
        for row in raw_op["table"]
    }
    assert converted == canonical_operations[index]

rows = []
for task_expected in expected["tasks"]:
    task_id = task_expected["task"]
    original = raw_tasks[task_id]
    canonical_id, normalized = canonical_tasks[task_id]
    variables = {v["id"]: v["sort"] for v in original["variables"]}
    domain_cases = {
        tuple(zip(variables, values))
        for values in product(*(raw_sorts[s] for s in variables.values()))
    }
    provided_cases = {
        tuple((v, case["assignment"][v]) for v in variables)
        for case in task_expected["cases"]
    }
    assert provided_cases == domain_cases
    assert len(provided_cases) == len(task_expected["cases"])
    for case in task_expected["cases"]:
        result = evaluate(original["expression"], case["assignment"], raw_sorts, raw_operations)
        assert type(result) is type(case["value"]) and result == case["value"], (task_id, case)
        canonical_assignment = {
            variable: element_index[variables[variable]][value]
            for variable, value in case["assignment"].items()
        }
        canonical_expected = case["value"]
        if task_expected["result_sort"] is not None and canonical_expected is not None:
            canonical_expected = element_index[task_expected["result_sort"]][canonical_expected]
        canonical_result = evaluate(
            normalized["expression"], canonical_assignment, canonical_sorts, canonical_operations
        )
        assert type(canonical_result) is type(canonical_expected)
        assert canonical_result == canonical_expected, (task_id, case)
    scene_results = []
    for scene_quality in checker["quality"]:
        quality = next(t for t in scene_quality["tasks"] if t["task"] == canonical_id)
        assert quality["cases"] == len(task_expected["cases"])
        # This fixed run yielded no answers; record that as a failure of task support.
        assert quality["unsupported"] is True
        assert quality["answers"] is None
        scene_results.append({
            "scene": scene_quality["scene"], "unsupported": True,
            "expected_case_count": quality["cases"], "returned_answers": 0,
        })
    rows.append({
        "task": task_id, "canonical_task": canonical_id, "meaning": meanings[task_id],
        "case_count": len(task_expected["cases"]),
        "raw_schema_matches": len(task_expected["cases"]),
        "normalized_schema_matches": len(task_expected["cases"]),
        "scene_results": scene_results,
    })

ledger = bundle["scenes"][0]["ledger"]
result = {
    "format": "prospective-transfer-audit-v1",
    "pre_synthesis_commitment_verified": True,
    "encoding_corrections": [],
    "independent_expected_cases": sum(row["case_count"] for row in rows),
    "raw_schema_matches": sum(row["raw_schema_matches"] for row in rows),
    "normalized_schema_matches": sum(row["normalized_schema_matches"] for row in rows),
    "checker_accepted_bundle": checker["accepted"],
    "generated_families": dict(Counter(scene["substrate"] for scene in bundle["scenes"])),
    "qualifying_scenes": sum(scene["ledger"]["qualifies"] for scene in bundle["scenes"]),
    "emitted_scene_supported_assignments": 0,
    "emitted_scene_unsupported_assignments": sum(row["case_count"] for row in rows),
    "scene_input_ledger": {
        "obligations": len(ledger["input_obligations"]),
        "enforcement_counts": dict(Counter(x["enforcement"] for x in ledger["input_obligations"])),
        "truth_counts": dict(Counter(str(x["holds"]).lower() for x in ledger["input_obligations"])),
        "absorbed": len(ledger["absorbed"]), "external": len(ledger["external"]),
        "illegal_excluded": len(ledger["illegal_states"]["excluded"]),
        "illegal_admitted": len(ledger["illegal_states"]["admitted"]),
    },
    "scene_loss": checker["quality"][0]["loss"],
    "structural_counts": checker["structural_counts"],
    "pareto": [{
        "task": bundle["tasks"][comparison["task"]]["id"],
        **{mode: {key: comparison[mode][key] for key in [
            "frontier", "feasible_frontier", "structural_frontier", "dominance", "all_strict"
        ]} for mode in ["sequential", "joint"]},
    } for comparison in checker["comparisons"]],
    "tasks": rows,
    "conclusion": "The finite input and its task semantics are valid, but the frozen synthesizer produced no qualifying scene and supported none of the expected task assignments.",
}
destination = ART / "expected_task_validation.json"
destination.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
print(json.dumps({k: result[k] for k in [
    "pre_synthesis_commitment_verified", "independent_expected_cases", "raw_schema_matches",
    "normalized_schema_matches", "checker_accepted_bundle", "generated_families",
    "qualifying_scenes", "emitted_scene_supported_assignments",
    "emitted_scene_unsupported_assignments", "scene_input_ledger", "scene_loss", "conclusion"
]}, sort_keys=True, indent=2))
