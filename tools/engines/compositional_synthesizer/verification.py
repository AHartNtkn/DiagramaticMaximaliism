"""Executable end-to-end evidence for the Q59 finite synthesis experiment.

This driver generates fresh certificates and passes them to the separately
assembled checker. It does not choose a blind input or alter a source freeze.
Run ``python3 verification.py --output verification_results`` from any cwd.
"""

import argparse
from collections import Counter
from copy import deepcopy
from fractions import Fraction
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import time


ROOT = Path(__file__).resolve().parent
SEEDS = (13, 37, 97)
PINNED = ("z6", "z4", "circle", "loop5", "c5", "transfer_05", "transfer_06")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def exact(first, second, message):
    require(canonical(first) == canonical(second), message)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def load_checker():
    # engine intentionally prepends baseline/ to sys.path. A normal import of
    # checker would therefore execute the old verifier instead of this one.
    path = ROOT / "checker.py"
    spec = importlib.util.spec_from_file_location("q59_standalone_verification_target", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    require(callable(getattr(module, "check_q59", None)), "assembled Q59 checker is missing")
    return module


class ValidationContext:
    def __init__(self, include_existing_blind=True):
        import controls
        import engine
        self.controls = controls
        self.engine = engine
        self.raw = controls.all_controls()
        self.control_names = sorted(self.raw)
        require(len(self.control_names) == 24, "the disclosed control roster changed")
        self.names = list(self.control_names)
        self.blind_path = ROOT / "blind" / "input.json"
        if include_existing_blind and self.blind_path.is_file():
            self.raw["blind_transfer"] = json.loads(self.blind_path.read_text(encoding="utf-8"))
            self.names.append("blind_transfer")
        self.checker = load_checker()
        self.bundles = {}
        self.checked = {}
        self.reports = {}

    def bundle(self, name):
        if name not in self.bundles:
            self.bundles[name] = self.engine.synthesize(self.raw[name])
        return self.bundles[name]

    def check(self, name):
        if name not in self.checked:
            self.checked[name] = self.checker.check_q59(self.raw[name], self.bundle(name))
        return self.checked[name]

    def pinned_extra(self, name):
        if name not in self.raw:
            self.raw[name] = json.loads((ROOT / "baseline" / "inputs" / (name + ".json")).read_text())
        return self.bundle(name)


def verify_controls(context):
    results = {name: context.check(name) for name in context.names}
    require(all(result["accepted"] for result in results.values()), "a complete control certificate failed")
    return {"control_count": len(context.control_names), "total_input_count": len(context.names),
            "existing_blind_included": "blind_transfer" in context.names,
            "native_scenes": sum(result["native_composed_scenes"] for result in results.values()),
            "expanded_scenes": sum(result["expanded_compatibility_scenes"] for result in results.values()),
            "results": results}


def verify_every_external_law(context):
    counts = Counter()
    schemas = Counter()
    missing = []
    for name in context.names:
        context.check(name)
        bundle = context.bundle(name)
        for kind, ledgers in (("native", [scene["ledger"] for scene in bundle["scenes"]]),
                              ("expanded", bundle["expansion_ledgers"])):
            for position, ledger in enumerate(ledgers):
                require(ledger["L"] == [], "the declared fragment has no labelled-equation enforcement")
                for entry in ledger["entries"]:
                    counts[kind + "_" + entry["status"]] += 1
                    schemas[(kind, entry["law"], entry["status"])] += 1
                    if entry["status"] == "E":
                        if "countercode" not in entry:
                            missing.append([name, kind, position, entry["law"]])
                        counts[kind + "_E_true" if entry["holds"] else kind + "_E_false"] += 1
                    elif entry["status"] == "A":
                        require(entry["holds"] is True, "a false input law was declared absorbed")
                    else:
                        raise AssertionError("undeclared ledger status")
    require(not missing, "at least one E entry lacks a verified countercode")
    return {**dict(counts), "missing": missing, "verification": "check_q59 independently decodes every countercode",
            "law_counts": [{"kind": kind, "law": law, "status": status, "count": count}
                           for (kind, law, status), count in sorted(schemas.items())]}


def native_law_sets(bundle):
    return [sorted(entry["law"] for entry in scene["ledger"]["entries"] if entry["status"] == "A")
            for scene in bundle["scenes"]]


def verify_sensitivity(context):
    tetra = context.bundle("transfer_06")
    tetra_laws = native_law_sets(tetra)
    require(len(tetra["scenes"]) == 15, "tetrahedral composition roster changed")
    maximum = max(map(len, tetra_laws))
    require(maximum == 5, "tetrahedral maximal simultaneous absorption is not five")
    all_five = sorted(("row_bijective", "column_bijective", "idempotent",
                       "left_self_distributive", "right_self_distributive"))
    require(all_five in tetra_laws, "no composed scene absorbs both cancellation and both distributive laws with idempotence")
    expected_scenes = {"transfer_05": 3, "category_identity_edit": 1, "category_associativity_edit": 2,
                       "category_domain_add": 0, "category_domain_remove": 0, "category_endpoint_edit": 0,
                       "category_source_edit": 0, "tetra_idempotence_edit": 0, "tetra_sd_edit": 0,
                       "tetra_cancellation_edit": 0, "tetra_row_swap": 2,
                       "rack4_left_minimal": 1, "rack4_right_minimal": 1, "latin5_non_sd": 8,
                       "loop5_cancellation_edit": 0, "category3_parallel": 3,
                       "category3_switched": 3, "category3_thin": 3}
    for name, count in expected_scenes.items():
        context.check(name)
        require(len(context.bundle(name)["scenes"]) == count, name + " has an unexpected native roster")
    identity_sets = native_law_sets(context.bundle("category_identity_edit"))
    associativity_sets = native_law_sets(context.bundle("category_associativity_edit"))
    require(all("identities" not in laws and "associative" not in laws for laws in identity_sets),
            "unit edit retained a unit or closure absorption")
    require(any("identities" in laws for laws in associativity_sets) and
            all("associative" not in laws for laws in associativity_sets),
            "associativity edit failed to separate the two obligations")
    left = native_law_sets(context.bundle("rack4_left_minimal"))[0]
    right = native_law_sets(context.bundle("rack4_right_minimal"))[0]
    require(left == ["row_bijective"] and right == ["column_bijective"],
            "one-sided rack controls were treated as pointed or conjugation terms")
    require(all("left_self_distributive" not in laws and "right_self_distributive" not in laws
                for laws in native_law_sets(context.bundle("latin5_non_sd"))),
            "the size-five non-distributive control was assigned a conjugation proof")
    return {"tetra_native_scenes": len(tetra["scenes"]), "tetra_maximum_simultaneous_A": maximum,
            "tetra_maximal_A": all_five, "category_identity_edit_scenes": len(identity_sets),
            "category_associativity_edit_scenes": len(associativity_sets),
            "scene_counts": expected_scenes,
            "native_A_sets": {name: native_law_sets(context.bundle(name)) for name in expected_scenes}}


def verify_minimum_edits(context):
    summary = context.controls.self_test()
    report = context.controls.report()
    expected = json.loads((ROOT / "inputs" / "evidence" / "control_report.json").read_text())
    exact(report, expected, "stored minimum-edit evidence differs from recomputation")
    for name, record in report["single_entry_mutations"].items():
        require(len(record["edits"]) == 1, name + " is not a single-entry mutation")
    return {**summary, "evidence_sha256": digest(report),
            "exhaustive_counts": report["rack_minimality"]["counts"],
            "minimum_left": report["rack_minimality"]["left"],
            "minimum_right": report["rack_minimality"]["right"],
            "single_entry_profiles": report["all_single_entry_quandle_edits"]["profiles"],
            "single_entry_mutations": report["single_entry_mutations"],
            "latin5_enumerated": report["latin5_countercode"]["enumeration_count"],
            "latin5_left_self_distributive": report["latin5_countercode"]["left_self_distributive_count"]}


def verify_regressions(context):
    controls = {}
    for name in PINNED:
        bundle = context.bundle(name)
        reference = json.loads((ROOT / "baseline" / "replay" / name / "bundle.json").read_text())
        exact(bundle["legacy"], reference, name + " differs from the pinned Q55 replay")
        by_scene = {quality["scene"]: quality for quality in bundle["quality"]}
        for quality in reference["quality"]:
            exact(by_scene[quality["scene"]], quality, name + " changed an expanded legacy quality point")
        for comparison in reference["comparisons"]:
            now = bundle["comparisons"][comparison["task"]]
            for mode in ("sequential", "joint"):
                present = {vector["scene"]: vector for vector in now[mode]["vectors"]}
                for vector in comparison[mode]["vectors"]:
                    exact(present[vector["scene"]], vector, name + " changed an original comparison vector")
        controls[name] = {"exact_legacy_bundle": True, "legacy_bundle_sha256": digest(reference),
                          "expanded_scene_count": len(reference["scenes"]),
                          "task_count": len(reference["tasks"]),
                          "original_structural_fronts": [
                              {"task": c["task"], "sequential": c["sequential"]["structural_frontier"],
                               "joint": c["joint"]["structural_frontier"]} for c in reference["comparisons"]]}
    return {"pinned_regression_count": len(controls), "controls": controls}


def _permuted(values, rng):
    values = list(values)
    answer = list(values)
    rng.shuffle(answer)
    if len(answer) > 1 and answer == values:
        answer = answer[1:] + answer[:1]
    return answer


def relabel(raw, seed):
    """Independently rename typed references and reorder all table records."""
    rng = random.Random(seed)
    counter = 0

    def fresh():
        nonlocal counter
        counter += 1
        return "x%08x_%04x" % (rng.randrange(1 << 32), counter)

    sorts = {sort["id"]: fresh() for sort in raw["sorts"]}
    elements = {sort["id"]: {element: fresh() for element in sort["elements"]} for sort in raw["sorts"]}
    operations = {operation["id"]: fresh() for operation in raw["operations"]}
    relations = {relation["id"]: fresh() for relation in raw["relations"]}

    def expression(term):
        tag, payload = next(iter(term.items()))
        if tag == "var":
            return deepcopy(term)
        if tag == "const":
            return {tag: {"sort": sorts[payload["sort"]],
                          "element": elements[payload["sort"]][payload["element"]]}}
        if tag in ("op", "rel", "distance", "row_leq", "adherence"):
            symbols = operations if tag == "op" else relations
            return {tag: {"symbol": symbols[payload["symbol"]],
                          "args": [expression(arg) for arg in payload["args"]]}}
        if tag in ("eq", "leq", "and", "or"):
            return {tag: [expression(arg) for arg in payload]}
        if tag == "not":
            return {tag: expression(payload)}
        if tag in ("exists", "forall"):
            return {tag: {"var": payload["var"], "sort": sorts[payload["sort"]],
                          "body": expression(payload["body"])}}
        raise AssertionError("unknown task constructor " + tag)

    return {
        "sorts": _permuted([{"id": sorts[s["id"]],
                             "elements": _permuted([elements[s["id"]][e] for e in s["elements"]], rng)}
                            for s in raw["sorts"]], rng),
        "relations": _permuted([{"id": relations[r["id"]], "sorts": [sorts[s] for s in r["sorts"]],
                                  "tuples": _permuted([[elements[s][e] for s, e in zip(r["sorts"], row)]
                                                        for row in r["tuples"]], rng)}
                                 for r in raw["relations"]], rng),
        "operations": _permuted([{"id": operations[o["id"]], "inputs": [sorts[s] for s in o["inputs"]],
                                   "output": sorts[o["output"]], "table": _permuted([
                                       {"args": [elements[s][e] for s, e in zip(o["inputs"], row["args"])],
                                        "value": elements[o["output"]][row["value"]]} for row in o["table"]], rng)}
                                  for o in raw["operations"]], rng),
        "tasks": [{"id": task["id"], "variables": [
            {"id": variable["id"], key: sorts[variable[key]]}
            for variable in task["variables"] for key in ("sort" if "sort" in variable else "subsets",)],
            "expression": expression(task["expression"])} for task in raw["tasks"]],
    }


def alpha_rename(raw):
    result = deepcopy(raw)
    counter = 0

    def fresh():
        nonlocal counter
        counter += 1
        return "a%06x" % counter

    def walk(term, environment):
        tag, payload = next(iter(term.items()))
        if tag == "var":
            return {tag: environment[payload]}
        if tag == "const":
            return deepcopy(term)
        if tag in ("op", "rel", "distance", "row_leq", "adherence"):
            return {tag: {"symbol": payload["symbol"], "args": [walk(arg, environment) for arg in payload["args"]]}}
        if tag in ("eq", "leq", "and", "or"):
            return {tag: [walk(arg, environment) for arg in payload]}
        if tag == "not":
            return {tag: walk(payload, environment)}
        if tag in ("exists", "forall"):
            variable = fresh()
            inner = {**environment, payload["var"]: variable}
            return {tag: {"var": variable, "sort": payload["sort"], "body": walk(payload["body"], inner)}}
        raise AssertionError("unknown task constructor " + tag)

    for task in result["tasks"]:
        environment = {}
        task["id"] = fresh()
        for variable in task["variables"]:
            old = variable["id"]
            variable["id"] = fresh()
            environment[old] = variable["id"]
        task["expression"] = walk(task["expression"], environment)
    return result


def _invariant_view(bundle):
    legacy = bundle["legacy"]
    return {"legacy": {field: legacy[field] for field in ("normalized", "structural", "scenes", "quality", "comparisons")},
            **{field: bundle[field] for field in ("expansions", "expansion_ledgers", "compatibility_active",
                                                   "scenes", "search", "quality", "comparisons", "selection")}}


def typed_binary_fixture(second_size=2):
    first, second = ["a0", "a1"], ["b" + str(i) for i in range(second_size)]
    return {"sorts": [{"id": "u", "elements": first}, {"id": "v", "elements": second}],
            "relations": [{"id": "r", "sorts": ["v", "u"], "tuples": [[second[0], first[1]]]}],
            "operations": [{"id": "p", "inputs": ["u", "v"], "output": "v", "table": [
                {"args": [a, b], "value": second[(i + j) % second_size]}
                for i, a in enumerate(first) for j, b in enumerate(second)]}],
            "tasks": [{"id": "t", "variables": [{"id": "x", "sort": "u"}, {"id": "y", "sort": "v"}],
                       "expression": {"op": {"symbol": "p", "args": [{"var": "x"}, {"var": "y"}]}}},
                      {"id": "s", "variables": [{"id": "y", "sort": "v"}, {"id": "x", "sort": "u"}],
                       "expression": {"rel": {"symbol": "r", "args": [{"var": "y"}, {"var": "x"}]}}}]}


def isolated_vertex_fixture():
    return {"sorts": [{"id": "q", "elements": ["v0", "v1"]}, {"id": "m", "elements": ["f"]}],
            "relations": [], "operations": [
                {"id": "s", "inputs": ["m"], "output": "q", "table": [{"args": ["f"], "value": "v0"}]},
                {"id": "t", "inputs": ["m"], "output": "q", "table": [{"args": ["f"], "value": "v0"}]},
                {"id": "c", "inputs": ["m", "m"], "output": "m",
                 "table": [{"args": ["f", "f"], "value": "f"}]}],
            "tasks": [{"id": "t0", "variables": [{"id": "x", "sort": "m"}],
                       "expression": {"op": {"symbol": "s", "args": [{"var": "x"}]}}}]}


def verify_typed_edge_cases(context):
    isolated = isolated_vertex_fixture()
    isolated_bundle = context.engine.synthesize(isolated)
    context.checker.check_q59(isolated, isolated_bundle)
    category_scenes = [s for s in isolated_bundle["scenes"] if s["binding"]["mode"] == "category"]
    require(len(category_scenes) == 2, "both distinct source/target role assignments must be enumerated")
    for scene in category_scenes:
        require(scene["ledger"]["schema"] == "endpoint_choices_unmarked", "isolated vertex received a spurious unit or closure")
        require(context.checker.x_decode(scene["term"])["vertices"] == 2, "isolated vertex disappeared")
        require(scene["binding"]["source"] != scene["binding"]["target"], "distinct role symbols were aliased")
    rectangular = typed_binary_fixture(3)
    rectangle_bundle = context.engine.synthesize(rectangular)
    context.checker.check_q59(rectangular, rectangle_bundle)
    require(bool(rectangle_bundle["scenes"]), "rectangular typed family was not constructed")
    for scene in rectangle_bundle["scenes"]:
        require(set(e["law"] for e in scene["ledger"]["entries"]) <= {"row_bijective", "column_bijective"},
                "an untyped diagonal law was imposed on heterogeneous sorts")
        value = context.checker.x_decode(scene["term"])
        require(value["inputs"] == [2, 3] and value["output"] == 3, "rectangular cardinalities changed")
    return {"isolated_vertex_preserved": True, "heterogeneous_roles_distinct": True,
            "isolated_vertex_endpoint_assignments": len(category_scenes),
            "rectangular_scenes": len(rectangle_bundle["scenes"])}


def verify_invariance(context):
    records = []
    for name in context.control_names:
        original = _invariant_view(context.bundle(name))
        for seed in SEEDS:
            renamed = relabel(context.raw[name], seed)
            bundle = context.engine.synthesize(renamed)
            context.checker.check_q59(renamed, bundle)
            exact(_invariant_view(bundle), original, name + " changed under opaque renaming seed " + str(seed))
            records.append({"input": name, "seed": seed, "invariant_sha256": digest(original)})
        renamed = alpha_rename(context.raw[name])
        bundle = context.engine.synthesize(renamed)
        context.checker.check_q59(renamed, bundle)
        exact(_invariant_view(bundle), original, name + " changed under alpha renaming of task identifiers")
    fixture = typed_binary_fixture()
    base = context.engine.synthesize(fixture)
    context.checker.check_q59(fixture, base)
    require(base["legacy"]["normalized"]["sizes"] == [2, 2], "equal-sized sort fixture is malformed")
    for seed in SEEDS:
        renamed = relabel(fixture, seed)
        bundle = context.engine.synthesize(renamed)
        context.checker.check_q59(renamed, bundle)
        exact(_invariant_view(bundle), _invariant_view(base), "equal-sized sort permutation changed the result")
    return {"control_relabel_cases": len(records), "equal_size_sort_cases": len(SEEDS),
            "alpha_cases": len(context.control_names), "seeds": list(SEEDS), "cases": records,
            "invariant_fields": ["normalized mathematical data", "structural analysis", "scene ASTs", "geometry",
                                 "A/L/E ledgers and countercodes", "search productions", "quality vectors", "Pareto fronts"]}


def _isolated_check(raw, bundle, expected_accepted=True):
    """Execute the public checker with exactly its three disclosed files."""
    with tempfile.TemporaryDirectory(prefix="q59_isolation_") as directory:
        path = Path(directory)
        shutil.copyfile(ROOT / "checker.py", path / "checker.py")
        (path / "input.json").write_text(canonical(raw), encoding="utf-8")
        (path / "bundle.json").write_text(canonical(bundle), encoding="utf-8")
        copied = sorted(p.name for p in path.iterdir())
        exact(copied, ["bundle.json", "checker.py", "input.json"], "isolation copied an undeclared file")
        process = subprocess.run([sys.executable, "-I", "checker.py", "input.json", "bundle.json"],
                                 cwd=path, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=240)
        expected_code = 0 if expected_accepted else 1
        require(process.returncode == expected_code,
                "isolated checker returned an unexpected exit status: " + process.stdout + process.stderr)
        answer = json.loads(process.stdout)
        require(answer.get("accepted") is expected_accepted,
                "isolated checker returned an unexpected acceptance decision")
        return {"returncode": process.returncode, "accepted": answer["accepted"],
                "copied_files": copied, "stdout": process.stdout.strip(), "stderr": process.stderr}


def verify_isolation(context):
    results = {}
    checker_bytes = (ROOT / "checker.py").read_bytes()
    for name in context.names:
        result = _isolated_check(context.raw[name], context.bundle(name))
        exact(json.loads(result["stdout"]), context.check(name), "isolated and in-process checker disagree")
        results[name] = result
    return {"accepted_count": len(results), "only_checker_input_bundle_copied": True,
            "command": "python3 -I checker.py input.json bundle.json",
            "checker_sha256": hashlib.sha256(checker_bytes).hexdigest(), "results": results}


def _first_native_entry(bundle, status, holds=None):
    for scene in bundle["scenes"]:
        for entry in scene["ledger"]["entries"]:
            if entry["status"] == status and (holds is None or entry["holds"] is holds):
                return scene, entry
    raise AssertionError("tampering fixture lacks required ledger entry")


def _first_expanded_entry(bundle, status):
    for ledger in bundle["expansion_ledgers"]:
        for entry in ledger["entries"]:
            if entry["status"] == status:
                return entry
    raise AssertionError("tampering fixture lacks required expanded entry")


def _first_term(value):
    if isinstance(value, dict):
        if "op" in value:
            return value
        for child in value.values():
            found = _first_term(child)
            if found is not None:
                return found
    if isinstance(value, list):
        for child in value:
            found = _first_term(child)
            if found is not None:
                return found
    return None


def verify_tampering(context):
    def flip_status(bundle):
        _, entry = _first_native_entry(bundle, "E")
        entry["status"] = "A"

    def drop_external(bundle):
        scene, entry = _first_native_entry(bundle, "E")
        scene["ledger"]["entries"].remove(entry)

    def false_counter(bundle):
        scene, entry = _first_native_entry(bundle, "E", True)
        entry["countercode"] = deepcopy(scene["term"])

    def fake_counter_type(bundle):
        _, entry = _first_native_entry(bundle, "E")
        entry["countercode"] = {"op": "matching", "digits": [0]}

    def changed_hold(bundle):
        _, entry = _first_native_entry(bundle, "A")
        entry["holds"] = False

    def forged_rule(bundle):
        _, entry = _first_native_entry(bundle, "A")
        entry["rule"] = "input_table_passed_the_test"

    def drop_counter(bundle):
        _, entry = _first_native_entry(bundle, "E")
        del entry["countercode"]

    def coordinated_roster_deletion(bundle):
        scene = bundle["scenes"].pop()
        bundle["quality"] = [q for q in bundle["quality"] if q["scene"] != scene["id"]]
        bundle["comparisons"] = context.engine.compare_quality(bundle["quality"], len(bundle["legacy"]["tasks"]))

    def wrong_probe(bundle):
        task = next(t for q in reversed(bundle["quality"]) for t in q["tasks"] if not t["unsupported"])
        task["costs"][0] += 1
        task["total"] += 1
        task["worst"] = max(task["costs"])

    def wrong_answer(bundle):
        task = next(t for q in reversed(bundle["quality"]) for t in q["tasks"] if not t["unsupported"])
        task["answers"][0] = {"forged": True}

    def alias_roles(bundle):
        scene = next(s for s in bundle["scenes"] if s["binding"]["mode"] == "category")
        scene["binding"]["source"] = scene["binding"]["target"]

    def wrong_expanded_counter(bundle):
        entry = _first_expanded_entry(bundle, "E")
        _first_term(entry["countercode"]["expansion"])["op"] = "unproved_constructor"

    mutations = [
        ("native_E_promoted_to_A", "transfer_06", flip_status),
        ("native_E_deleted", "transfer_06", drop_external),
        ("native_A_hold_falsified", "transfer_06", changed_hold),
        ("native_A_rule_forged", "transfer_06", forged_rule),
        ("native_E_countercode_deleted", "transfer_06", drop_counter),
        ("native_E_nonrefuting_same_type_countercode", "transfer_06", false_counter),
        ("native_E_wrong_type_countercode", "transfer_06", fake_counter_type),
        ("native_L_added", "transfer_06", lambda b: b["scenes"][0]["ledger"]["L"].append("forged_equation")),
        ("native_geometry_coordinate", "transfer_06", lambda b: b["scenes"][0]["geometry"]["nodes"][0].__setitem__("x", -999)),
        ("native_geometry_edge_deleted", "transfer_06", lambda b: b["scenes"][0]["geometry"]["edges"].pop()),
        ("native_focus_changed", "transfer_06", lambda b: b["scenes"][0]["focus"]["operations"].clear()),
        ("native_binding_boolean_index", "transfer_06", lambda b: b["scenes"][0]["binding"].__setitem__("symbol", False)),
        ("native_category_role_alias", "transfer_05", alias_roles),
        ("native_roster_and_quality_coordinated_deletion", "transfer_06", coordinated_roster_deletion),
        ("native_scene_added", "transfer_06", lambda b: b["scenes"].append(deepcopy(b["scenes"][0]))),
        ("search_production_count", "transfer_06", lambda b: b["search"]["productions"][0].__setitem__("constructed", -1)),
        ("search_unknown_disabled_primitive", "transfer_06", lambda b: b["search"]["disabled"].append("not_disclosed")),
        ("quality_probe_cost", "transfer_06", wrong_probe),
        ("quality_task_answer", "transfer_06", wrong_answer),
        ("quality_marks", "transfer_06", lambda b: b["quality"][-1].__setitem__("marks", -1)),
        ("task_definition", "transfer_06", lambda b: b["legacy"]["tasks"][0].__setitem__("expression", {"const": {"sort": 0, "element": 0}})),
        ("Pareto_front", "transfer_06", lambda b: b["comparisons"][0]["joint"].__setitem__("frontier", [])),
        ("selection_absorption_spatial_front", "transfer_06", lambda b: b["selection"]["tasks"][0].__setitem__("absorption_spatial_frontier", [])),
        ("selection_law_front", "transfer_06", lambda b: b["selection"]["tasks"][0].__setitem__("law_frontier", [])),
        ("selection_unproved_feature", "transfer_06", lambda b: b["selection"]["tasks"][0]["features"][0]["absorbed"].append({"law": "associative", "scope": {"operation": 0}})),
        ("selection_selected_ids", "transfer_06", lambda b: b["selection"].__setitem__("selected_scene_ids", [])),
        ("expansion_constructor", "z6", lambda b: _first_term(b["expansions"]).__setitem__("op", "whole_old_scene")),
        ("expansion_deleted", "z6", lambda b: b["expansions"].pop()),
        ("expansion_A_rule", "z6", lambda b: _first_expanded_entry(b, "A").__setitem__("rule", "input_law_test")),
        ("expansion_E_counter_deleted", "z6", lambda b: _first_expanded_entry(b, "E").pop("countercode")),
        ("expansion_E_counter_expansion", "z6", wrong_expanded_counter),
        ("compatibility_active_deleted", "z6", lambda b: b["compatibility_active"].pop()),
    ]
    results = []
    accepted = []
    for label, name, mutate in mutations:
        original = context.bundle(name)
        forged = json.loads(canonical(original))
        mutate(forged)
        require(canonical(forged) != canonical(original), label + " did not change the certificate")
        try:
            context.checker.check_q59(context.raw[name], forged)
        except (ValueError, KeyError, IndexError, TypeError, StopIteration, OverflowError) as error:
            isolated = _isolated_check(context.raw[name], forged, expected_accepted=False)
            results.append({"mutation": label, "control": name, "rejected": True,
                            "exception": type(error).__name__, "reason": str(error), "isolated": isolated})
        else:
            accepted.append(label)
    require(not accepted, "forged certificates accepted: " + ", ".join(accepted))
    report = {"rejected_count": len(results), "isolated_rejected_count": len(results),
              "only_checker_input_bundle_copied": True, "accepted_forgeries": accepted, "results": results}
    context.reports["tampering"] = report
    return report


def verify_invalid_inputs(context):
    results = []
    for name, raw in context.controls.invalid_controls().items():
        try:
            context.engine.synthesize(raw)
        except (ValueError, KeyError, IndexError, TypeError) as error:
            results.append({"input": name, "exception": type(error).__name__, "reason": str(error)})
        else:
            raise AssertionError(name + " was synthesized despite its wrong-sort result")
    return {"rejected_count": len(results), "results": results}


ABLATION_TARGETS = {
    "matching": "rack4_left_minimal", "family": "rack4_left_minimal", "fix": "tetra_row_swap",
    "transpose": "rack4_right_minimal", "saturate": "transfer_06", "conjugate": "transfer_06",
    "overlay": "transfer_06", "quiver": "transfer_05", "pullback": "transfer_05",
    "mark_units": "transfer_05", "erase_units": "transfer_05", "choose": "transfer_05",
    "functions": "transfer_05", "closure": "transfer_05", "reindex": "transfer_05",
    "cells": "z6", "unordered": "z6", "tensor": "z6", "transport": "z6",
    "partition": "z4", "fibre": "z4", "ranked_edges": "circle", "reach": "circle",
    "distinct_masks": "circle", "inclusion": "circle", "upper": "circle", "preimage": "circle",
    "mirror": "k23", "bit_injection": "square4", "hamming": "square4",
    "equal_value": "square4", "diagnostic": "transfer_05",
}


def _absorbed_entries(ledger, binding=None):
    entries = []
    for entry in ledger["entries"]:
        if entry["status"] != "A":
            continue
        if binding is None:
            scope = entry["scope"]
        elif binding["mode"] == "operation":
            scope = {"operation": binding["symbol"]}
        else:
            scope = {"composition": binding["composition"], "source": binding["source"],
                     "target": binding["target"], "identity": binding["identity"]}
        entries.append(canonical({"law": entry["law"], "scope": scope}))
    return set(entries)


def _active_points(bundle):
    quality = {q["scene"]: q for q in bundle["quality"]}
    result = []
    for index in bundle["compatibility_active"]:
        result.append({"identity": "expanded:" + str(index), "scene": index,
                       "A": _absorbed_entries(bundle["expansion_ledgers"][index]), "quality": quality[index]})
    for scene in bundle["scenes"]:
        result.append({"identity": canonical({"term": scene["term"], "binding": scene["binding"]}),
                       "scene": scene["id"], "A": _absorbed_entries(scene["ledger"], scene["binding"]),
                       "quality": quality[scene["id"]]})
    return result


def _no_worse(vector, budget, benefit_axes):
    if not all(left <= right for left, right in zip(vector["costs"], budget["costs"])):
        return False
    for axis, left, right in zip(benefit_axes, vector["benefits"], budget["benefits"]):
        if axis == "compactness_sum":
            left, right = Fraction(*left), Fraction(*right)
        if left < right:
            return False
    return True


def _ablation_effect(before, after):
    old, new = _active_points(before), _active_points(after)
    old_union = set().union(*(point["A"] for point in old))
    new_union = set().union(*(point["A"] for point in new))
    lost = sorted(old_union - new_union)
    if lost:
        return {"kind": "absorbed_law_lost", "laws": [json.loads(item) for item in lost]}
    for point in old:
        if point["A"] and not any(point["A"] <= other["A"] for other in new):
            return {"kind": "simultaneous_absorption_lost", "before_scene": point["scene"],
                    "required_A": [json.loads(item) for item in sorted(point["A"])]}
    for task_index, comparison in enumerate(before["comparisons"]):
        old_vectors = {v["scene"]: v for v in comparison["joint"]["vectors"]}
        new_vectors = {v["scene"]: v for v in after["comparisons"][task_index]["joint"]["vectors"]}
        benefit_axes = comparison["joint"]["benefit_axes"]
        for point in old:
            if not point["quality"]["qualifies"] or point["quality"]["tasks"][task_index]["unsupported"]:
                continue
            budget = old_vectors[point["scene"]]
            alternatives = [other for other in new if other["quality"]["qualifies"]
                            and not other["quality"]["tasks"][task_index]["unsupported"]
                            and point["A"] <= other["A"]]
            if not any(_no_worse(new_vectors[other["scene"]], budget, benefit_axes) for other in alternatives):
                return {"kind": "feasible_structural_budget_lost", "task": task_index,
                        "before_scene": point["scene"], "cost_axes": comparison["joint"]["cost_axes"],
                        "costs": budget["costs"], "benefit_axes": benefit_axes, "benefits": budget["benefits"],
                        "required_A": [json.loads(item) for item in sorted(point["A"])],
                        "remaining_law_qualified_alternatives": [other["scene"] for other in alternatives]}
    return {"kind": "no_structural_effect"}


def verify_ablations(context):
    exact(sorted(ABLATION_TARGETS), sorted(context.engine.COMBINATORS), "ablation target roster differs from declared primitives")
    results = {}
    unexercised, unexplained = [], []
    for primitive in context.engine.COMBINATORS:
        name = ABLATION_TARGETS[primitive]
        before = context.bundle(name) if name in context.raw else context.pinned_extra(name)
        used = set().union(*(context.engine.operators(tree) for tree in before["expansions"]),
                           *(context.engine.used_operators(scene["term"]) for scene in before["scenes"]))
        if primitive not in used:
            unexercised.append(primitive)
        after = context.engine.synthesize(context.raw[name], disabled=[primitive])
        checked = context.checker.check_q59(context.raw[name], after)
        isolated = _isolated_check(context.raw[name], after)
        exact(json.loads(isolated["stdout"]), checked, "isolated and in-process ablation checks disagree")
        exact(after["legacy"], before["legacy"], "ablation changed the frozen baseline reference")
        exact(after["expansions"], before["expansions"], "ablation changed an expansion certificate")
        suppressed = [i for i, tree in enumerate(before["expansions"]) if primitive in context.engine.operators(tree)]
        exact(after["compatibility_active"], [i for i in before["compatibility_active"] if i not in suppressed],
              "ablation left a compiled term using its disabled primitive active")
        effect = _ablation_effect(before, after)
        if primitive == "diagnostic":
            require(effect["kind"] == "no_structural_effect", "diagnostic ablation unexpectedly changed structural capability")
        elif effect["kind"] == "no_structural_effect":
            unexplained.append(primitive)
        results[primitive] = {"control": name, "checker_accepted": checked["accepted"], "isolated": isolated,
                              "native_before": len(before["scenes"]), "native_after": len(after["scenes"]),
                              "compiled_scenes_suppressed": suppressed,
                              "active_before": len(before["quality"]), "active_after": len(after["quality"]),
                              "effect": effect}
    require(not unexercised, "unused ablation targets: " + ", ".join(unexercised))
    require(not unexplained, "ablations with no measured structural effect: " + ", ".join(unexplained))
    report = {"primitives": results, "isolated_accepted_count": len(results), "only_checker_input_bundle_copied": True,
              "unexercised": unexercised, "unexplained_no_effect": unexplained,
              "diagnostic_negative_control": "removes its nonqualifying diagnostic term; structural budgets are unchanged",
              "ablation_only_pinned_controls": ["k23", "square4"]}
    context.reports["ablations"] = report
    return report


def run(destination, include_existing_blind=True):
    """Write compact evidence reports; verify an existing blind file if present."""
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    context = ValidationContext(include_existing_blind=include_existing_blind)
    steps = (("controls", verify_controls), ("external_laws", verify_every_external_law),
             ("sensitivity", verify_sensitivity), ("minimum_edits", verify_minimum_edits),
             ("regressions", verify_regressions), ("typed_edge_cases", verify_typed_edge_cases),
             ("tampering", verify_tampering), ("invalid_inputs", verify_invalid_inputs),
             ("invariance", verify_invariance), ("isolation", verify_isolation), ("ablations", verify_ablations))
    summary = {"accepted": False, "blind_transfer_selected_by_verifier": False, "steps": {}}
    for label, verify in steps:
        step_started = time.perf_counter()
        try:
            report = verify(context)
        except Exception as error:
            summary["failed_step"] = label
            summary["error"] = type(error).__name__ + ": " + str(error)
            (destination / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
            raise
        path = destination / (label + ".json")
        path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        summary["steps"][label] = {"accepted": True, "report": path.name,
                                    "report_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                                    "seconds": round(time.perf_counter() - step_started, 3)}
        print(label + ": accepted", flush=True)
    for name in context.names:
        control_directory = destination / name
        control_directory.mkdir(parents=True, exist_ok=True)
        (control_directory / "bundle.json").write_text(
            json.dumps(context.bundle(name), indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (control_directory / "verification.json").write_text(
            json.dumps(context.check(name), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summary.update({"accepted": True, "control_count": len(context.control_names),
                    "total_input_count": len(context.names), "existing_blind_included": "blind_transfer" in context.names,
                    "checker_sha256": hashlib.sha256((ROOT / "checker.py").read_bytes()).hexdigest(),
                    "native_scenes": sum(len(context.bundle(name)["scenes"]) for name in context.names),
                    "seconds": round(time.perf_counter() - started, 3)})
    (destination / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (destination / "validation.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "verification_results")
    parser.add_argument("--exclude-existing-blind", action="store_true")
    arguments = parser.parse_args(argv)
    result = run(arguments.output, include_existing_blind=not arguments.exclude_existing_blind)
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
