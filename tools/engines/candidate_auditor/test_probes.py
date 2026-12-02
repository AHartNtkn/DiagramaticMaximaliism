#!/usr/bin/env python3
"""Isolated regression checks against literal public-probe expectations.

No sibling module is imported. The expected facts are read from expected.json;
neither producer nor verifier outputs are used to generate expectations.
"""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
MODALITY_NAMES = {"raw": "observation", "snapped_geometry": "grid"}
COORDINATE_NAMES = {"A": "absorbed", "A+L": "local_supported", "A+L+E": "supported"}
MODES = (("-I",), ("-I", "-O"))
BOUNDARIES = ("E0_E1", "E1_E2", "E2_E3")


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest_bytes(value):
    return hashlib.sha256(value).hexdigest()


def digest_json(value):
    return digest_bytes(canonical(value).encode("utf-8"))


class Checks:
    def __init__(self):
        self.count = 0

    def equal(self, actual, expected, label):
        self.count += 1
        # Canonical JSON distinguishes true from 1, unlike Python equality.
        if canonical(actual) != canonical(expected):
            raise ValueError(label + "\nexpected: " + canonical(expected) + "\nactual:   " + canonical(actual))


def scalar_text(value):
    if value.denominator == 1:
        return str(value.numerator)
    return str(value.numerator) + "/" + str(value.denominator)


def expression(expr, state, view=(), target=()):
    """Independent exact evaluator used only for numerical witness checks."""
    if type(expr) is bool:
        return expr
    if isinstance(expr, str):
        return Fraction(expr)
    operation = expr[0]
    if operation in ("x", "v", "t"):
        coordinates = {"x": state, "v": view, "t": target}[operation]
        return coordinates[expr[1]]
    if operation == "if":
        branch = 2 if expression(expr[1], state, view, target) else 3
        return expression(expr[branch], state, view, target)
    if operation == "lookup":
        keys = [expression(part, state, view, target) for part in expr[1]]
        for row, result in expr[2]:
            if keys == [Fraction(part) for part in row]:
                return expression(result, state, view, target)
        return expression(expr[3], state, view, target)
    values = [expression(part, state, view, target) for part in expr[1:]]
    if operation == "+":
        return sum(values, Fraction(0))
    if operation == "*":
        result = Fraction(1)
        for value in values:
            result *= value
        return result
    if operation == "-":
        return -values[0] if len(values) == 1 else values[0] - values[1]
    if operation == "/":
        return values[0] / values[1]
    if operation == "abs":
        return abs(values[0])
    if operation == "min":
        return min(values)
    if operation == "max":
        return max(values)
    if operation == "eq":
        return values[0] == values[1]
    if operation == "lt":
        return values[0] < values[1]
    if operation == "le":
        return values[0] <= values[1]
    if operation == "and":
        return all(values)
    if operation == "or":
        return any(values)
    if operation == "not":
        return not values[0]
    raise ValueError("Unsupported expression in public witness check: " + str(operation))


def observation(candidate, ambient_state):
    state = [Fraction(part) for part in ambient_state]
    return [scalar_text(expression(part, state)) for part in candidate["observation"]]


def check_boundary(checks, candidate, audit, expected):
    boundary = expected["boundary"]
    actual = audit["epistemic"]["separators"][boundary]
    if actual is None:
        raise ValueError(audit["id"] + ": missing " + boundary + " witness")
    label = audit["id"] + ".boundary_witness"
    if boundary == "E0_E1":
        reachability = {row["state"]: row["targets"] for row in audit["epistemic"]["reachability"]}
        outputs = {
            tuple(observation(candidate, audit["states"]["ambient"][index]))
            for index in reachability[actual["other"]]
        }
        normalized = {
            "boundary": boundary,
            "pair": actual["pair"],
            "start": actual["path"]["start"],
            "other": actual["other"],
            "word": actual["path"]["word"],
            "states": actual["path"]["states"],
            "new_output": actual["observation"],
            "other_reachable_outputs": [list(value) for value in sorted(outputs)],
        }
        checks.equal(actual["side"], expected["start"], label + ".orientation")
    else:
        normalized = {
            "boundary": boundary,
            "pair": actual["pair"],
            "word": actual["word"],
            "left_states": actual["left"]["states"],
            "right_states": actual["right"]["states"],
            "left_records": [[row["status"], row["observation"]] for row in actual["left"]["records"]],
            "right_records": [[row["status"], row["observation"]] for row in actual["right"]["records"]],
        }
    checks.equal(normalized, expected, label)


def check_grid_witness(checks, candidate, audit, witness, expected_value, label):
    checks.equal(witness["state"] in audit["states"]["legal"], True, label + ".legal")
    state = [Fraction(part) for part in audit["states"]["ambient"][witness["state"]]]
    coordinate = expression(candidate["geometry"][witness["coordinate"]], state)
    step = Fraction(candidate["grid"])
    quotient = coordinate / step
    floor = quotient.numerator // quotient.denominator
    distance = abs(coordinate - (Fraction(floor) + Fraction(1, 2)) * step)
    checks.equal(scalar_text(distance), expected_value, label + ".margin")


def check_voronoi_witness(checks, audit, witness, expected_value, label):
    state_index = witness["ambient_index"] if "ambient_index" in witness else witness["state"]
    selected, competitor = witness["selected"], witness["competitor"]
    checks.equal(audit["repair"]["targets"][state_index], selected, label + ".selected")
    checks.equal(selected in audit["states"]["legal"] and competitor in audit["states"]["legal"] and selected != competitor, True, label + ".distinct_legal_sites")
    ambient = [[Fraction(part) for part in row] for row in audit["states"]["ambient"]]
    point, first, second = ambient[state_index], ambient[selected], ambient[competitor]
    first_squared = sum(((a - b) ** 2 for a, b in zip(point, first)), Fraction(0))
    second_squared = sum(((a - b) ** 2 for a, b in zip(point, second)), Fraction(0))
    denominator = 2 * sum((abs(a - b) for a, b in zip(first, second)), Fraction(0))
    checks.equal(scalar_text((second_squared - first_squared) / denominator), expected_value, label + ".margin")


def evidenced_step_targets(audit, command):
    """Read one-step edges from actual certificate paths and collision records."""
    edges = {}

    def add(source, target):
        if source in edges and edges[source] != target:
            raise ValueError("Inconsistent one-step evidence for " + audit["id"])
        edges[source] = target

    def add_path(word, states):
        if len(states) != len(word) + 1:
            raise ValueError("Malformed certificate path in " + audit["id"])
        for index, token in enumerate(word):
            if token == command:
                add(states[index], states[index + 1])

    epistemic = audit["epistemic"]
    for path in epistemic["base_returns"]:
        add_path(path["word"], path["states"])
    for cue in audit["cues"]:
        for path in cue["refutations"]:
            add_path(path["word"], path["states"])
    for boundary, separator in epistemic["separators"].items():
        if separator is None:
            continue
        if boundary == "E0_E1":
            add_path(separator["path"]["word"], separator["path"]["states"])
        else:
            add_path(separator["word"], separator["left"]["states"])
            add_path(separator["word"], separator["right"]["states"])
    for collision in epistemic["noninjective"]:
        if collision["command"] == command:
            for source in collision["pair"]:
                add(source, collision["target"])
    for wall in epistemic["walls"]:
        if wall["command"] == command:
            add(wall["state"], wall["target"])
    return [edges[index] for index in audit["states"]["legal"]]


def check_candidate(checks, candidate, audit, facts):
    cues = {row["id"]: row for row in audit["cues"]}
    modalities = {row["id"]: row for row in audit["modalities"]}
    views = {row["id"]: row for row in audit["coupling"]["views"]}
    edits = audit["coupling"]["edits"]
    base_returns = {row["start"]: row for row in audit["epistemic"]["base_returns"]}
    prefix = audit["id"] + "."
    direct = {
        "ambient_states": audit["states"]["ambient"],
        "legal_indices": audit["states"]["legal"],
        "exact_coverage": audit["coverage"]["exact"],
        "law_partition": audit["laws"]["partition"],
        "table_free": audit["laws"]["table_free"],
        "runtime_lookup_count": len(audit["laws"]["lookup_paths"]),
        "partitions": audit["epistemic"]["partitions"],
        "strict_boundaries": [boundary for boundary in BOUNDARIES if audit["epistemic"]["separators"][boundary] is not None],
        "invariant_atoms": audit["epistemic"]["invariant_atoms"],
        "observable_invariant_atoms": audit["epistemic"]["observable_invariant_atoms"],
        "reachability": [row["targets"] for row in audit["epistemic"]["reachability"]],
        "cue_warrant_failures": {key: value["warrant_bad"] for key, value in cues.items()},
        "cue_classes": {key: {str(row["state"]): row["class"] for row in value["classification"]} for key, value in cues.items()},
        "minimal_task_certificates": {str(row["state"]): row["certificates"] for row in audit["epistemic"]["minimal_cue_certificates"]},
        "cue_refutations": {key: value["refutations"] for key, value in cues.items()},
        "cue_unrefuted": {key: value["unrefuted"] for key, value in cues.items()},
        "cue_cut_edges": {key: [[row["state"], row["target"]] for row in audit["epistemic"]["walls"] if row["cue"] == key] for key in cues},
        "raw_task_collisions": modalities["observation"]["bad_pairs"],
        "snapped_task_collisions": modalities["grid"]["bad_pairs"],
        "base_return_words": {str(index): base_returns[index]["word"] if index in base_returns else None for index in audit["states"]["legal"]},
        "base_return_endpoints": {str(index): base_returns[index]["end"] if index in base_returns else None for index in audit["states"]["legal"]},
        "repair_valid": audit["repair"]["total"] and audit["repair"]["retraction"],
        "sync_sound": audit["coupling"]["sync_sound"],
        "view_commutation_failures": {key: [row["state"] for row in value["bad"]] for key, value in views.items()},
        "actual_edit_targets": {str(row["state"]): row["result"] for row in edits},
        "actual_edit_lift_counts": {str(row["state"]): str(len(row["legal_lifts"])) for row in edits},
        "stabilizer_obstructions": [row["state"] for row in edits if row["selector_obstruction"]],
        "task_separation_pair": audit["conditioning"]["task_separation"]["witness"],
        "getput_failure_starts": sorted({row["state"] for row in audit["coupling"]["lens_failures"] if row["law"] == "GetPut"}),
        "group_permutations": audit["coupling"]["group"],
    }
    for key, expected in facts.items():
        label = prefix + key
        if key in direct:
            checks.equal(direct[key], expected, label)
        elif key == "conditioning":
            for quantity, value in expected.items():
                checks.equal(audit["conditioning"][quantity]["value"], value, label + "." + quantity)
        elif key == "adequacy":
            normalized = {name: modalities[MODALITY_NAMES.get(name, name)]["adequate"] for name in expected}
            checks.equal(normalized, expected, label)
            checks.equal(sorted(modalities), sorted(MODALITY_NAMES.get(name, name) for name in expected), label + ".complete_modality_set")
        elif key == "boundary_witness":
            check_boundary(checks, candidate, audit, expected)
        elif key == "ordinary_step_targets":
            if len(candidate["gestures"]) != 1:
                raise ValueError(label + ": this fact requires exactly one named ordinary command")
            command = "g:" + candidate["gestures"][0]["id"]
            checks.equal(evidenced_step_targets(audit, command), expected, label)
        elif key == "command_collision":
            actual = [
                {"command": row["command"], "sources": row["pair"], "target": row["target"]}
                for row in audit["epistemic"]["noninjective"]
            ]
            checks.equal(actual, [] if expected is None else [expected], label)
        elif key == "lens_laws":
            actual = {
                edit["id"]: {
                    law: not any(row["edit"] == edit["id"] and row["law"] == law for row in audit["coupling"]["lens_failures"])
                    for law in ("PutGet", "GetPut", "PutPut")
                }
                for edit in candidate["coupled"]
            }
            checks.equal(actual, expected, label)
        elif key == "grid_margin_witness":
            value = facts["conditioning"]["grid_margin"]
            check_grid_witness(checks, candidate, audit, expected, value, label + ".literal")
            check_grid_witness(checks, candidate, audit, audit["conditioning"]["grid_margin"]["witness"], value, label + ".reported")
        elif key == "voronoi_witness":
            value = facts["conditioning"]["voronoi_margin"]
            check_voronoi_witness(checks, audit, expected, value, label + ".literal")
            check_voronoi_witness(checks, audit, audit["conditioning"]["voronoi_margin"]["witness"], value, label + ".reported")
        elif key == "least_commutation_failure":
            first = views[expected["view"]]["first"]
            actual = {
                "view": expected["view"], "ambient_index": first["state"],
                "ambient_state": audit["states"]["ambient"][first["state"]],
                "project_after_repair": first["left"], "repair_after_project": first["right"],
            }
            checks.equal(actual, expected, label)
        elif key == "actual_edit":
            matching = [row for row in edits if row["state"] == expected["start"]]
            checks.equal(len(matching), 1, label + ".unique")
            row = matching[0]
            actual = {
                "start": row["state"], "target": row["target"], "result": row["result"],
                "admissible_lifts": row["legal_lifts"], "fixed_lifts": row["fixed_lifts"],
                "ambiguous": row["ambiguous"], "obstruction": row["selector_obstruction"],
            }
            checks.equal(actual, expected, label)
        else:
            raise ValueError("No test mapping for literal fact " + label)


def run_process(arguments, cwd):
    result = subprocess.run(arguments, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=60, check=False)
    if result.returncode != 0:
        raise ValueError("Command failed: " + " ".join(arguments) + "\nstdout:\n" + result.stdout + "\nstderr:\n" + result.stderr)
    return result


def main():
    expectations_path = ROOT / "probes" / "expected.json"
    expectations = json.loads(expectations_path.read_text(encoding="utf-8"))
    checks = Checks()
    checks.equal(expectations["schema"], "q100.probe-expectations/1", "expectation_schema")
    input_names = sorted(expectations["pair_verdicts"]) + ["05_stabilizer_obstruction.json"]
    tracked_paths = [ROOT / "engine.py", ROOT / "checker.py", Path(__file__).resolve(), expectations_path]
    source_hashes = {path.name: digest_bytes(path.read_bytes()) for path in tracked_paths}
    entries = []
    staged = {}
    seen_candidates = set()
    literal_fact_count = 0
    comparison_count = 0
    with tempfile.TemporaryDirectory(prefix="q100-public-probes-") as temporary:
        temporary_root = Path(temporary)
        empty_cwd = temporary_root / "empty-cwd"
        empty_cwd.mkdir()
        for input_name in input_names:
            input_path = ROOT / "probes" / input_name
            document = json.loads(input_path.read_text(encoding="utf-8"))
            candidates = {candidate["id"]: candidate for candidate in document["candidates"]}
            seen_candidates.update(candidates)
            literal_fact_count += sum(len(expectations["candidates"][identifier]) for identifier in candidates)
            comparison_count += len(document["comparisons"])
            entry = {
                "input": "probes/" + input_name,
                "input_file_sha256": digest_bytes(input_path.read_bytes()),
                "input_sha256": digest_json(document),
                "report": "reports/" + input_path.stem + ".audit.json",
                "modes": [],
            }
            baseline_bytes = None
            for mode_index, mode in enumerate(MODES):
                output_path = temporary_root / (input_path.stem + ".mode" + str(mode_index) + ".json")
                run_process([sys.executable, *mode, str(ROOT / "engine.py"), str(input_path), str(output_path)], empty_cwd)
                report_bytes = output_path.read_bytes()
                report = json.loads(report_bytes)
                before = checks.count
                checks.equal(report["schema"], "q100.audit/1", input_name + ".report_schema")
                checks.equal(report["input_sha256"], entry["input_sha256"], input_name + ".input_binding")
                audits = {audit["id"]: audit for audit in report["audits"]}
                checks.equal(sorted(audits), sorted(candidates), input_name + ".candidate_ids")
                for identifier, candidate in candidates.items():
                    check_candidate(checks, candidate, audits[identifier], expectations["candidates"][identifier])
                if input_name in expectations["pair_verdicts"]:
                    checks.equal(len(report["comparisons"]), 1, input_name + ".comparison_count")
                    comparison = report["comparisons"][0]
                    checks.equal([comparison["left"], comparison["right"]], document["comparisons"][0], input_name + ".comparison_orientation")
                    checks.equal(comparison["verdict"], expectations["pair_verdicts"][input_name], input_name + ".verdict")
                    if input_name in expectations["opposing_coordinates"]:
                        opposing = expectations["opposing_coordinates"][input_name]
                        for side, expected_key in (("left", "left_better"), ("right", "right_better")):
                            expected_coordinates = sorted(COORDINATE_NAMES.get(name, name) for name in opposing[expected_key])
                            checks.equal(comparison[side + "_advantages"], expected_coordinates, input_name + "." + side + "_advantages")
                else:
                    checks.equal(report["comparisons"], [], input_name + ".no_comparison")
                run_process([sys.executable, *mode, str(ROOT / "checker.py"), str(input_path), str(output_path)], empty_cwd)
                if baseline_bytes is None:
                    baseline_bytes = report_bytes
                else:
                    checks.equal(digest_bytes(report_bytes), digest_bytes(baseline_bytes), input_name + ".optimization_independence")
                entry["modes"].append({"flags": list(mode), "engine": "pass", "checker": "pass", "fact_checks": checks.count - before})
            entry["report_sha256"] = digest_bytes(baseline_bytes)
            entries.append(entry)
            staged[input_path.stem + ".audit.json"] = baseline_bytes
        checks.equal(sorted(seen_candidates), sorted(expectations["candidates"]), "all_literal_candidates_tested")
        checks.equal([path.name for path in empty_cwd.iterdir()], [], "isolated_working_directory_stayed_empty")
    for path in tracked_paths:
        checks.equal(digest_bytes(path.read_bytes()), source_hashes[path.name], path.name + ".stable_during_test")
    summary = {
        "schema": "q100.public-probe-results/1", "status": "pass",
        "bundle_count": len(entries), "candidate_count": len(seen_candidates),
        "comparison_count": comparison_count, "mode_count": len(MODES),
        "literal_fact_keys": literal_fact_count, "fact_checks": checks.count,
        "source_sha256": source_hashes, "bundles": entries,
    }
    destination = ROOT / "reports"
    destination.mkdir(exist_ok=True)
    for name, data in staged.items():
        (destination / name).write_bytes(data)
    (destination / "public_probe_results.json").write_text(json.dumps(summary, sort_keys=True, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Public probes passed: " + str(len(entries)) + " bundles, " + str(len(seen_candidates)) + " candidates, " + str(comparison_count) + " comparisons, " + str(checks.count) + " exact checks in both isolated modes.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, IndexError, TypeError, subprocess.TimeoutExpired) as error:
        print("Public probe failure: " + str(error), file=sys.stderr)
        raise SystemExit(1)
