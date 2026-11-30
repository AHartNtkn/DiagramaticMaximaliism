"""End-to-end certificate, invariance, and independent-checker tests.

Run ``python -m unittest -v test_pipeline.py`` for individual test categories,
or ``python test_pipeline.py --json results/pipeline-tests.json`` for the full
machine-readable evidence log.  ``reproduce.py`` reuses these checks and avoids
synthesizing the baseline inputs twice.
"""

import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent
INVARIANT_FIELDS = ("normalized", "structural", "quality", "comparisons")


def _require(condition, message):
    if not condition:
        raise AssertionError(message)


def _json_copy(value):
    # Serialized certificates do not preserve Python reference aliases.
    return json.loads(json.dumps(value))


def _histogram(values):
    counts = Counter(json.dumps(value, sort_keys=True, separators=(",", ":")) for value in values)
    return [{"value": json.loads(value), "count": counts[value]} for value in sorted(counts)]


def _permuted(values, rng):
    result = list(values)
    rng.shuffle(result)
    if len(result) > 1 and result == list(values):
        result = result[1:] + result[:1]
    return result


def relabel_and_permute(raw, seed):
    """Rename every structural identifier and permute declaration/table arrays.

    Task IDs, variable IDs, quantifier binder IDs, relation argument positions,
    operation argument positions, and task declaration order retain their
    meanings.  Constants and every bound/free sort reference are translated.
    """
    rng = random.Random(seed)
    counter = 0

    def fresh():
        nonlocal counter
        counter += 1
        return f"u{seed:03d}_{counter:04d}_{rng.randrange(1 << 32):08x}"

    sort_ids = {sort["id"]: fresh() for sort in raw["sorts"]}
    element_ids = {
        sort["id"]: {element: fresh() for element in sort["elements"]}
        for sort in raw["sorts"]
    }
    relation_ids = {relation["id"]: fresh() for relation in raw["relations"]}
    operation_ids = {operation["id"]: fresh() for operation in raw["operations"]}

    def expression(term):
        _require(len(term) == 1, "Task expression does not have one constructor.")
        constructor, payload = next(iter(term.items()))
        if constructor == "var":
            return deepcopy(term)
        if constructor == "const":
            return {"const": {"sort": sort_ids[payload["sort"]], "element": element_ids[payload["sort"]][payload["element"]]}}
        if constructor in ("op", "rel", "distance", "row_leq", "adherence"):
            symbols = operation_ids if constructor == "op" else relation_ids
            return {constructor: {"symbol": symbols[payload["symbol"]], "args": [expression(arg) for arg in payload["args"]]}}
        if constructor in ("eq", "leq", "and", "or"):
            return {constructor: [expression(arg) for arg in payload]}
        if constructor == "not":
            return {constructor: expression(payload)}
        if constructor in ("exists", "forall"):
            return {constructor: {"var": payload["var"], "sort": sort_ids[payload["sort"]], "body": expression(payload["body"])}}
        raise AssertionError(f"Unknown task expression constructor: {constructor}")

    renamed = deepcopy(raw)
    renamed["sorts"] = _permuted([
        {"id": sort_ids[sort["id"]], "elements": _permuted([element_ids[sort["id"]][element] for element in sort["elements"]], rng)}
        for sort in raw["sorts"]
    ], rng)
    renamed["relations"] = _permuted([
        {
            "id": relation_ids[relation["id"]],
            "sorts": [sort_ids[sort] for sort in relation["sorts"]],
            "tuples": _permuted([[element_ids[sort][element] for sort, element in zip(relation["sorts"], row)] for row in relation["tuples"]], rng),
        }
        for relation in raw["relations"]
    ], rng)
    renamed["operations"] = _permuted([
        {
            "id": operation_ids[operation["id"]],
            "inputs": [sort_ids[sort] for sort in operation["inputs"]],
            "output": sort_ids[operation["output"]],
            "table": _permuted([
                {"args": [element_ids[sort][element] for sort, element in zip(operation["inputs"], row["args"])], "value": element_ids[operation["output"]][row["value"]]}
                for row in operation["table"]
            ], rng),
        }
        for operation in raw["operations"]
    ], rng)
    renamed["tasks"] = [
        {
            "id": task["id"],
            "variables": [
                {"id": variable["id"], **({"sort": sort_ids[variable["sort"]]} if "sort" in variable else {"subsets": sort_ids[variable["subsets"]]})}
                for variable in task["variables"]
            ],
            "expression": expression(task["expression"]),
        }
        for task in raw["tasks"]
    ]
    return renamed


def _binder_signature(raw):
    result = []

    def visit(term):
        constructor, payload = next(iter(term.items()))
        if constructor == "var":
            result.append(("var", payload))
        elif constructor in ("exists", "forall"):
            result.append((constructor, payload["var"]))
            visit(payload["body"])
        elif constructor in ("op", "rel", "distance", "row_leq", "adherence"):
            for argument in payload["args"]:
                visit(argument)
        elif constructor in ("eq", "leq", "and", "or"):
            for argument in payload:
                visit(argument)
        elif constructor == "not":
            visit(payload)

    for task in raw["tasks"]:
        result.append(("task", task["id"]))
        result.extend(("free", variable["id"]) for variable in task["variables"])
        visit(task["expression"])
    return result


class ValidationContext:
    def __init__(self, raw_inputs=None, bundles=None):
        self.manifest = json.loads((ROOT / "test_inputs.json").read_text(encoding="utf-8"))
        self.expected = {Path(entry["input"]).stem: entry["tasks"] for entry in self.manifest["fixtures"]}
        self.names = list(self.expected)
        self.raw = {} if raw_inputs is None else dict(raw_inputs)
        for entry in self.manifest["fixtures"]:
            name = Path(entry["input"]).stem
            if name not in self.raw:
                self.raw[name] = json.loads((ROOT / entry["input"]).read_text(encoding="utf-8"))
        self.bundles = {} if bundles is None else dict(bundles)
        self.observations = json.loads((ROOT / "observations.json").read_text(encoding="utf-8"))

    def bundle(self, name):
        if name not in self.bundles:
            from synth import synthesize
            self.bundles[name] = synthesize(self.raw[name])
        return self.bundles[name]

    def check(self, name, bundle=None, observations=None):
        from checker import check
        return check(self.raw[name], self.bundle(name) if bundle is None else bundle,
                     self.observations if observations is None else observations)


def _expected_answers(raw, bundle, task, answers):
    """Translate normalized element-valued task results to raw identifiers."""
    constructor, payload = next(iter(task["expression"].items()))
    if constructor != "op":
        return answers
    operation = next(operation for operation in raw["operations"] if operation["id"] == payload["symbol"])
    sort = bundle["maps"]["sorts"].index(operation["output"])
    identifiers = bundle["maps"]["elements"][sort]
    return [None if answer is None else identifiers[answer] for answer in answers]


def verify_controls(context):
    results = []
    for name in context.names:
        raw, bundle = context.raw[name], context.bundle(name)
        accepted = context.check(name)
        _require(accepted.get("accepted") is True, f"{name}: independent checker did not accept.")
        substrates = sorted({scene["substrate"] for scene in bundle["scenes"]})
        _require(len(substrates) >= 2, f"{name}: fewer than two distinct substrates.")
        task_results = []
        for expectation in context.expected[name]:
            task_index = next(index for index, task in enumerate(raw["tasks"]) if task["id"] == expectation["task"])
            task = raw["tasks"][task_index]
            supported = 0
            for quality in bundle["quality"]:
                answer = quality["tasks"][task_index]
                _require(answer["cases"] == expectation["cases"], f"{name}:{task['id']}: wrong case count.")
                if answer["unsupported"]:
                    continue
                supported += 1
                values = _expected_answers(raw, bundle, task, answer["answers"])
                _require(_histogram(values) == expectation["answer_counts"], f"{name}:{task['id']}: wrong answer histogram.")
            _require(supported > 0, f"{name}:{task['id']}: no supported view.")
            task_results.append({"task": task["id"], "cases": expectation["cases"], "supported_scenes": supported, "answer_counts": expectation["answer_counts"]})
        results.append({"input": name, "accepted": True, "scenes": len(bundle["scenes"]), "substrates": substrates, "tasks": task_results})
    return results


def verify_invariance(context):
    from checker import check
    from synth import synthesize
    results = []
    for name in ("z6", "circle", "square4"):
        baseline = context.bundle(name)
        for seed in (13, 37):
            renamed = relabel_and_permute(context.raw[name], seed)
            _require(_binder_signature(renamed) == _binder_signature(context.raw[name]), f"{name}: task binders changed.")
            candidate = synthesize(renamed)
            _require(check(renamed, candidate, context.observations).get("accepted") is True, f"{name}:{seed}: relabelled certificate rejected.")
            for field in INVARIANT_FIELDS:
                _require(candidate[field] == baseline[field], f"{name}:{seed}: {field} changed under relabelling/permutation.")
            _require(candidate["tasks"] == baseline["tasks"], f"{name}:{seed}: normalized tasks changed.")
            results.append({"input": name, "seed": seed, "binders_preserved": True, "equal_fields": list(INVARIANT_FIELDS), "normalized_tasks_equal": True, "accepted": True})
    return results


def verify_sensitivity(context):
    """Verify the structural and Pareto changes caused by one incidence bit."""
    original_raw = deepcopy(context.raw["circle"])
    original_raw["relations"][0]["tuples"].remove(["aa12", "ab06"])
    _require(original_raw == context.raw["circle_flip"], "Circle sensitivity input changes more than the declared incidence.")
    original, edited = context.bundle("circle"), context.bundle("circle_flip")
    original_incidence = original["structural"]["incidences"][0]
    edited_incidence = edited["structural"]["incidences"][0]
    _require(original_incidence["topology"] is True and edited_incidence["topology"] is False,
             "The one-incidence edit did not destroy the topology condition.")
    _require(edited_incidence["topology_obstruction"] == {"type": "missing_full", "required": [0, 1, 2, 3]},
             "The edited incidence has the wrong topology witness.")
    _require((len(original_incidence["concepts"]), len(edited_incidence["concepts"])) == (7, 10),
             "The incidence edit has the wrong concept counts.")
    _require((len(original_incidence["covers"]), len(edited_incidence["covers"])) == (8, 15),
             "The incidence edit has the wrong concept-cover counts.")
    original_concept = _scene(original, "concept_hasse")["id"]
    edited_concept = _scene(edited, "concept_hasse")["id"]
    edited_matrix = _scene(edited, "incidence_matrix")["id"]
    marks = (original["quality"][original_concept]["marks"], edited["quality"][edited_concept]["marks"])
    _require(marks == (26, 36), "The incidence edit has the wrong concept-view mark counts.")
    ranking_changes = []
    for before, after in zip(original["comparisons"], edited["comparisons"]):
        _require(original_concept in before["frontier"] and edited_concept not in after["frontier"],
                 "The literal incidence edit failed to change the concept view's Pareto status.")
        _require([edited_matrix, edited_concept] in after["dominance"],
                 "The matrix does not dominate the edited concept view.")
        ranking_changes.append({"task": before["task"], "before_frontier": before["frontier"],
                                "after_frontier": after["frontier"], "new_dominance": [edited_matrix, edited_concept]})
    return {
        "original": "circle", "edited": "circle_flip", "removed_tuple": ["aa12", "ab06"],
        "changed_incidence_cells": 1, "concept_counts": [7, 10], "cover_counts": [8, 15],
        "concept_marks": list(marks), "topology_obstruction": edited_incidence["topology_obstruction"],
        "ranking_changes": ranking_changes,
    }


def _scene(bundle, substrate):
    return next(scene for scene in bundle["scenes"] if scene["substrate"] == substrate)


def verify_tamper_rejection(context):
    from synth import compare
    results = []

    def rejection(name, label, mutation, external_observations=None):
        bundle = _json_copy(context.bundle(name))
        mutation(bundle)
        try:
            context.check(name, bundle, external_observations)
        except Exception as error:
            results.append({"case": label, "input": name, "rejected": True, "exception": type(error).__name__, "reason": str(error)[:500]})
        else:
            raise AssertionError(f"Independent checker accepted tampering: {label}")

    def wrong_cell(bundle):
        scene = _scene(bundle, "operation_table")
        target = scene["geometry"]["cells"][0]
        target["value"] = (target["value"] + 1) % bundle["normalized"]["sizes"][scene["data"]["sort"]]

    def dropped_mark(bundle):
        _scene(bundle, "incidence_matrix")["geometry"]["cells"].pop()

    def wrong_quotient_map(bundle):
        algebra = bundle["structural"]["algebras"][0]
        congruence = next(q for q in algebra["congruences"] if 1 < len(q["blocks"]) < len(q["map"]))
        congruence["map"][0] = (congruence["map"][0] + 1) % len(congruence["blocks"])

    def wrong_product_coordinates(bundle):
        scene = _scene(bundle, "product_grid")
        count = len(scene["data"]["factors"][0]["blocks"])
        scene["data"]["coordinates"][0][0] = (scene["data"]["coordinates"][0][0] + 1) % count

    def missing_congruence(bundle):
        bundle["structural"]["algebras"][0]["congruences"].pop()

    def wrong_obstruction(bundle):
        bundle["structural"]["graphs"][0]["obstruction"]["distances"][0] += 1

    def wrong_metric(bundle):
        bundle["quality"][0]["marks"] += 1

    def wrong_task_cost(bundle):
        bundle["quality"][0]["tasks"][0]["costs"][0] += 1

    def wrong_declared_model(bundle):
        bundle["observations"]["model"] = "unknown-model"

    def omitted_view(bundle):
        bundle["scenes"].pop()
        bundle["quality"].pop()
        bundle["comparisons"] = compare(bundle["quality"], len(bundle["tasks"]))

    for name, label, mutation in (
        ("z6", "changed-cell-value", wrong_cell),
        ("circle", "dropped-semantic-mark", dropped_mark),
        ("z6", "changed-congruence-map", wrong_quotient_map),
        ("z6", "changed-product-coordinates", wrong_product_coordinates),
        ("z6", "omitted-congruence", missing_congruence),
        ("diagonal4", "changed-obstruction-distance", wrong_obstruction),
        ("square4", "changed-quality-metric", wrong_metric),
        ("square4", "changed-task-probe-cost", wrong_task_cost),
        ("square4", "unknown-declared-observation-model", wrong_declared_model),
        ("square4", "omitted-required-view-with-updated-comparisons", omitted_view),
    ):
        rejection(name, label, mutation)
    observations = deepcopy(context.observations)
    observations["model"] = "unknown-model"
    rejection("square4", "unknown-external-observation-model", lambda bundle: None, observations)
    return results


def verify_isolated_checker(context):
    name = "z6"
    with tempfile.TemporaryDirectory(prefix="q55-isolated-checker-") as directory:
        temporary = Path(directory)
        shutil.copyfile(ROOT / "checker.py", temporary / "checker.py")
        (temporary / "input.json").write_text(json.dumps(context.raw[name]), encoding="utf-8")
        (temporary / "certificate.json").write_text(json.dumps(context.bundle(name)), encoding="utf-8")
        (temporary / "observations.json").write_text(json.dumps(context.observations), encoding="utf-8")
        files = sorted(path.name for path in temporary.iterdir())
        _require(files == ["certificate.json", "checker.py", "input.json", "observations.json"], "Isolation directory has unexpected files.")
        process = subprocess.run(
            [sys.executable, "-I", str(temporary / "checker.py"), str(temporary / "input.json"), str(temporary / "certificate.json"), str(temporary / "observations.json")],
            cwd=temporary, capture_output=True, text=True, timeout=180,
        )
        _require(process.returncode == 0, f"Isolated checker failed: {process.stdout}\n{process.stderr}")
        result = json.loads(process.stdout)
        _require(result.get("accepted") is True, "Isolated checker did not accept.")
    return {"input": name, "accepted": True, "python_isolated_mode": True, "files": files, "returncode": 0}


def run_validation(raw_inputs=None, bundles=None):
    context = ValidationContext(raw_inputs, bundles)
    controls = verify_controls(context)
    invariance = verify_invariance(context)
    sensitivity = verify_sensitivity(context)
    tamper = verify_tamper_rejection(context)
    isolation = verify_isolated_checker(context)
    return {
        "status": "passed",
        "counts": {"controls": len(controls), "relabelled_inputs": len(invariance), "single_incidence_edits": 1, "rejected_mutations": len(tamper), "isolated_checker_runs": 1},
        "controls": controls,
        "invariance": invariance,
        "sensitivity": sensitivity,
        "tamper_rejection": tamper,
        "isolated_checker": isolation,
    }


_TEST_CONTEXT = None


def _context():
    global _TEST_CONTEXT
    if _TEST_CONTEXT is None:
        _TEST_CONTEXT = ValidationContext()
    return _TEST_CONTEXT


class PipelineTests(unittest.TestCase):
    def test_controls_and_independent_answer_counts(self):
        self.assertEqual(len(verify_controls(_context())), 9)

    def test_independent_checker_rejects_tampering(self):
        self.assertEqual(len(verify_tamper_rejection(_context())), 11)

    def test_isolated_standalone_checker(self):
        self.assertTrue(verify_isolated_checker(_context())["accepted"])

    def test_relabelling_and_declaration_permutations(self):
        self.assertEqual(len(verify_invariance(_context())), 6)

    def test_single_incidence_edit_changes_pareto_ranking(self):
        self.assertEqual(verify_sensitivity(_context())["changed_incidence_cells"], 1)


def main():
    parser = argparse.ArgumentParser(description="Run all Q55 pipeline checks and optionally save the detailed JSON evidence.")
    parser.add_argument("--json", type=Path, help="Write the full validation log to this path.")
    arguments = parser.parse_args()
    try:
        result = run_validation()
        code = 0
    except Exception as error:
        result = {"status": "failed", "exception": type(error).__name__, "error": str(error)}
        code = 1
    if arguments.json:
        arguments.json.parent.mkdir(parents=True, exist_ok=True)
        arguments.json.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("status", "counts", "exception", "error") if key in result}, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
