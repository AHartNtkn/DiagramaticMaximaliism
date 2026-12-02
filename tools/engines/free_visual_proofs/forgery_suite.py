#!/usr/bin/env python3
"""Independent adversarial CLI checks with hand-derived certificate baselines.

The suite imports neither checker.py nor engine.py. Every baseline and every
forgery is submitted to a fresh Python process with isolation mode enabled.
The one JSON result records every case and the exact count of executed checks.
"""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
CHECKER = ROOT / "checker.py"


def probe(name):
    return json.loads((ROOT / "probes" / (name + ".json")).read_text())


def polynomial(coefficient, exponents):
    return [[coefficient, exponents]]


def empty_proof():
    return {"equalities": [], "terms": []}


def equality(assumption, multiplier):
    return {"equalities": [{"assumption": assumption,
                             "multiplier": multiplier}], "terms": []}


def cone(coefficient, square, factors):
    return {"equalities": [], "terms": [
        {"coefficient": coefficient, "square": square, "factors": factors}]}


def envelope(spec, verdict, evidence):
    return {"version": 1, "spec": spec, "verdict": verdict,
            "evidence": evidence}


def hand_derived_baselines():
    """Encode polynomial identities derived independently of engine search."""
    baselines = {}

    # Variable order is h, t, $answer. The observed midpoint gap is h*t^2.
    spec = probe("midpoint")
    unit = polynomial("1", [0, 0, 0])
    t = polynomial("1", [0, 1, 0])
    t_squared = polynomial("1", [0, 2, 0])
    h_times_t = polynomial("1", [1, 1, 0])
    calibrated = equality("axiom:unit_vertical", t_squared)
    calibrated["terms"] = cone("1", t, [])["terms"]
    subsets = []
    for mask in range(8):
        if mask == 0:
            subsets.append({"mask": 0, "kind": "model",
                            "values": {"h": "-1", "t": "1"}})
            continue
        if mask & 1:
            proof = calibrated
        elif mask & 2:
            proof = cone("1", t, ["axiom:positive_vertical"])
        else:
            proof = cone("1", t, ["axiom:nonnegative_vertical"])
        subsets.append({"mask": mask, "kind": "proof", "cells": [
            {"cell": i, "proofs": [copy.deepcopy(proof)]} for i in range(3)]})
    negative_profile = cone("1", unit, [
        "axiom:positive_vertical", "cell:t:hi", "cell:t:hi"])
    positive_profile = cone("1", unit, [
        "axiom:positive_vertical", "cell:t:lo", "cell:t:lo"])
    baselines["midpoint"] = envelope(spec, "CERTIFIED_FREE_THEOREM", {
        "layout": {"h": "1"}, "subsets": subsets,
        "profiles": [
            {"cell": 0, "signs": [1], "proofs": [negative_profile]},
            {"cell": 1, "signs": [0],
             "proofs": [equality("cell:t:eq", h_times_t)]},
            {"cell": 2, "signs": [1], "proofs": [positive_profile]}]})

    # Variable order is g00, g01, g11, t, $answer. Defect = 2*g01*t.
    spec = probe("pythagorean_strong")
    proof = equality("axiom:orthogonal_axes", polynomial("2", [0, 0, 0, 1, 0]))
    model = {"g00": "1", "g01": "1/2", "g11": "1", "t": "1"}
    subsets = []
    for mask in range(8):
        if mask & 2:
            subsets.append({"mask": mask, "kind": "proof", "cells": [
                {"cell": 0, "proofs": [copy.deepcopy(proof)]}]})
        else:
            subsets.append({"mask": mask, "kind": "model",
                            "values": dict(model)})
    baselines["pythagorean_strong"] = envelope(spec, "CERTIFIED_FREE_THEOREM", {
        "layout": {"g00": "1", "g01": "0", "g11": "1"},
        "subsets": subsets,
        "profiles": [{"cell": 0, "signs": [0], "proofs": [proof]}]})
    baselines["pythagorean_weak"] = envelope(
        probe("pythagorean_weak"), "REJECTED_INSUFFICIENT_SUBSTRATE",
        {"values": model})

    for name in ("answer_rail", "answer_lookup"):
        baselines[name] = envelope(probe(name), "REJECTED_POST_HOC_PLOT", {})

    # Both proper-crossing observations are 4*t^2. The omitted point is t=0.
    crossing_proof = cone("4", polynomial("1", [0, 0]),
                          ["cell:t:lo", "cell:t:lo"])
    baselines["collapsed_crossing"] = envelope(
        probe("collapsed_crossing"), "REJECTED_INCOMPLETE_STRATA", {
            "layout": {}, "covered": [{"cell": 1, "proofs": [
                copy.deepcopy(crossing_proof), copy.deepcopy(crossing_proof)]}],
            "values": {"t": "0"}})

    # On n >= 1, 0 <= n <= n+1. The shell consists of the right and top strips.
    unit = polynomial("1", [0, 0])
    one = {"coefficient": "1", "square": unit, "factors": []}
    order_n = {"equalities": [], "terms": [
        copy.deepcopy(one),
        {"coefficient": "1", "square": unit, "factors": ["integer:lower"]}]}
    order_one = {"equalities": [], "terms": [one]}
    axes = [[], polynomial("1", [1, 0]),
            [["1", [0, 0]], ["1", [1, 0]]]]
    baselines["square_induction"] = envelope(
        probe("square_induction"), "CERTIFIED_FREE_THEOREM", {
            "axes": [copy.deepcopy(axes), copy.deepcopy(axes)],
            "order_proofs": [
                [copy.deepcopy(order_n), copy.deepcopy(order_one)],
                [copy.deepcopy(order_n), copy.deepcopy(order_one)]]})
    baselines["false_prefix"] = envelope(
        probe("false_prefix"), "REJECTED_INCOMPLETE_STRATA",
        {"values": {"n": "4"}})

    identity_spec = {
        "version": 1, "name": "Exact zero-coordinate identity",
        "family": {"kind": "real", "parameters": [
            {"name": "t", "lower": None, "upper": None, "cuts": []}]},
        "layout": [], "gram": ["1", "0", "1"], "axioms": [],
        "construction": [{"id": "O", "op": "point", "xy": ["0", "0"]}],
        "observations": {"zero": ["coord", "O", 0]},
        "claim": [{"expr": "zero", "relation": "eq"}],
        "profile": ["zero"], "cover": "all"}
    baselines["zero_identity"] = envelope(identity_spec, "CERTIFIED_FREE_THEOREM", {
        "layout": {}, "subsets": [{"mask": 0, "kind": "proof", "cells": [
            {"cell": 0, "proofs": [empty_proof()]}]}],
        "profiles": [{"cell": 0, "signs": [0], "proofs": [empty_proof()]}]})

    # JSON round-trip removes incidental Python reference aliases among entries.
    return json.loads(json.dumps(baselines))


def set_at(value, path, replacement):
    parent = value
    for key in path[:-1]:
        parent = parent[key]
    parent[path[-1]] = replacement


def forgery_cases(baselines):
    cases = []

    def add(name, baseline, changes, reason, category):
        candidate = copy.deepcopy(baselines[baseline])
        for path, replacement in changes:
            set_at(candidate, path, copy.deepcopy(replacement))
        cases.append({"name": name, "category": category,
                      "input": json.dumps(candidate, separators=(",", ":")),
                      "expected_reason": reason})

    def raw(name, text, reason):
        cases.append({"name": name, "category": "strict_json", "input": text,
                      "expected_reason": reason})

    for name in ("answer_rail", "answer_lookup"):
        add(name + "_relayed_as_free_theorem", name,
            [(('verdict',), "CERTIFIED_FREE_THEOREM")],
            "oracle-derived coordinates", "non_leakage")
    add("cancelled_answer_still_tainted", "answer_rail", [
        (("verdict",), "CERTIFIED_FREE_THEOREM"),
        (("spec", "construction", 2, "terms"),
         [["1", "A"], ["-1", "A"], ["1", "O"]])],
        "oracle-derived coordinates", "non_leakage")
    add("lookup_decoder_erases_the_sign", "answer_lookup", [
        (("spec", "construction", 1, "xy", 0, 2), ["0", "0", "0"])],
        "not a sound sign display", "non_leakage")
    add("answer_display_target_rebound", "answer_rail", [
        (("spec", "display", "source"), "t")],
        "answer leaves refer to a different target", "non_leakage")
    add("nonlinear_construction_coordinate", "midpoint", [
        (("spec", "construction", 1, "xy", 0), ["pow", "t", 2])],
        "nonlinear calculation is forbidden", "construction")
    add("layout_variable_supplies_subject_coordinate", "midpoint", [
        (("spec", "construction", 1, "xy", 0), "h")],
        "layout choices cannot supply subject coordinates", "construction")
    add("unknown_constructor", "zero_identity", [
        (("spec", "construction", 0, "op"), "external_oracle")],
        "operation outside the frozen construction signature", "schema")
    add("unknown_observation_operator", "zero_identity", [
        (("spec", "observations", "zero"),
         ["+", ["coord", "O", 0], ["magic", "0"]])],
        "unknown observation operation", "schema")
    add("unsupported_spec_field", "zero_identity", [
        (("spec", "trust_me"), True)], "record fields differ", "schema")
    add("unsupported_proof_field", "zero_identity", [
        (("evidence", "subsets", 0, "cells", 0, "proofs", 0, "trust_me"), True)],
        "record fields differ", "schema")
    add("unsupported_envelope_field", "zero_identity", [
        (("trusted",), True)], "record fields differ", "schema")

    add("omitted_boundary_in_certified_cover", "midpoint", [
        (("spec", "cover"), [0, 2])], "omits a canonical cell", "coverage")
    add("duplicate_canonical_cover_cell", "midpoint", [
        (("spec", "cover"), [0, 1, 1, 2])],
        "duplicate or overlapping canonical cell", "coverage")
    midpoint_cells = baselines["midpoint"]["evidence"]["subsets"][1]["cells"]
    add("missing_cell_proof", "midpoint", [
        (("evidence", "subsets", 1, "cells"), midpoint_cells[:2])],
        "incomplete cell-proof list", "coverage")
    add("duplicate_cell_proof", "midpoint", [
        (("evidence", "subsets", 1, "cells", 1), midpoint_cells[0])],
        "duplicate or unexpected proof cell", "coverage")
    profiles = baselines["midpoint"]["evidence"]["profiles"]
    add("missing_profile", "midpoint", [
        (("evidence", "profiles"), profiles[:2])],
        "profile omits a canonical cell", "profiles")
    add("duplicate_profile", "midpoint", [
        (("evidence", "profiles", 1), profiles[0])],
        "duplicate profile cell", "profiles")
    add("false_representative_profile_sign", "midpoint", [
        (("evidence", "profiles", 0, "signs"), [0])],
        "representative disagrees with profile", "profiles")
    add("zero_claim_forged_as_strict", "zero_identity", [
        (("spec", "claim", 0, "relation"), "gt")],
        "strict inequality has no strictly positive term", "cone")
    add("zero_square_forged_as_strict", "zero_identity", [
        (("spec", "claim", 0, "relation"), "gt"),
        (("evidence", "subsets", 0, "cells", 0, "proofs", 0),
         cone("1", [], []))],
        "strict inequality has no strictly positive term", "cone")
    add("negative_cone_coefficient", "midpoint", [
        (("evidence", "subsets", 1, "cells", 0, "proofs", 0,
          "terms", 0, "coefficient"), "-1")],
        "cone coefficient must be positive", "cone")
    add("false_polynomial_identity", "pythagorean_strong", [
        (("evidence", "subsets", 2, "cells", 0, "proofs", 0,
          "equalities", 0, "multiplier"), polynomial("1", [0, 0, 0, 1, 0]))],
        "polynomial proof identity is false", "cone")

    support_entries = baselines["pythagorean_strong"]["evidence"]["subsets"]
    add("missing_support_subset", "pythagorean_strong", [
        (("evidence", "subsets"), support_entries[1:])],
        "support classification is incomplete", "support")
    add("duplicate_support_subset", "pythagorean_strong", [
        (("evidence", "subsets", 7), support_entries[0])],
        "duplicate support subset", "support")
    add("fraudulent_minimum_support_model", "pythagorean_strong", [
        (("evidence", "subsets", 0, "values", "g01"), "0")],
        "does not falsify the target", "support")
    retained_model = {"mask": 2, "kind": "model", "values":
                      {"g00": "1", "g01": "1/2", "g11": "1", "t": "1"}}
    add("support_model_violates_retained_axiom", "pythagorean_strong", [
        (("evidence", "subsets", 2), retained_model)],
        "violates a retained ambient axiom", "support")
    unavailable = copy.deepcopy(support_entries[2])
    unavailable["mask"] = 0
    add("support_proof_uses_dropped_axiom", "pythagorean_strong", [
        (("evidence", "subsets", 0), unavailable)],
        "invalid equality assumption", "support")
    add("substrate_model_does_not_falsify", "pythagorean_weak", [
        (("evidence", "values", "g01"), "0")],
        "does not falsify the target", "countermodel")
    add("substrate_model_violates_retained_axiom", "pythagorean_weak", [
        (("spec", "axioms"), baselines["pythagorean_strong"]["spec"]["axioms"])],
        "violates a retained ambient axiom", "countermodel")
    add("substrate_model_omits_variable", "pythagorean_weak", [
        (("evidence", "values"), {"g00": "1", "g01": "1/2", "g11": "1"})],
        "missing or additional variables", "countermodel")

    add("induction_false_base", "square_induction", [
        (("spec", "induction", "base"), "0")],
        "false induction base", "induction")
    add("induction_false_successor", "square_induction", [
        (("spec", "induction", "next"), ["O", "N"])],
        "not the successor of the declared construction", "induction")
    add("induction_old_piece_not_preserved", "square_induction", [
        (("spec", "induction", "old_index"), 1)],
        "old rectangle is not preserved by identity inclusion", "induction")
    pieces = baselines["square_induction"]["spec"]["induction"]["pieces"]
    add("induction_overlapping_pieces", "square_induction", [
        (("spec", "induction", "pieces"), pieces + [["R", "Next"]])],
        "overlap, leave a gap, or extend outside", "induction")
    add("induction_partition_gap", "square_induction", [
        (("spec", "induction", "pieces"), pieces[:2])],
        "overlap, leave a gap, or extend outside", "induction")
    add("induction_false_shell_count", "square_induction", [
        (("spec", "induction", "increment"), ["+", ["scale", "3", "n"], "1"])],
        "increment differs from the geometric shell count", "induction")
    false_formula = ["+", ["pow", "n", 2], ["-", "n", "1"]]
    add("induction_false_uniform_step", "square_induction", [
        (("spec", "induction", "closed_form"), false_formula),
        (("spec", "claim", 0, "rhs"), false_formula)],
        "false universal induction step", "induction")
    add("induction_claim_rebound", "square_induction", [
        (("spec", "claim", 0, "rhs"), "0")],
        "inductive claim must state rectangle count", "induction")
    axis = baselines["square_induction"]["evidence"]["axes"][0]
    add("induction_missing_endpoint", "square_induction", [
        (("evidence", "axes", 0), [axis[0], axis[2]])],
        "axis omits or invents an endpoint", "induction")
    add("induction_duplicate_endpoint", "square_induction", [
        (("evidence", "axes", 0), axis + [axis[1]])],
        "duplicate symbolic endpoint", "induction")
    add("finite_prefix_claimed_universal", "false_prefix", [
        (("verdict",), "CERTIFIED_FREE_THEOREM")],
        "finite prefix is not universal induction", "prefix")
    add("prefix_counterexample_within_verified_prefix", "false_prefix", [
        (("evidence", "values", "n"), "3")],
        "does not falsify the target", "prefix")
    add("prefix_counterexample_nonintegral", "false_prefix", [
        (("evidence", "values", "n"), "9/2")],
        "nonintegral natural parameter", "prefix")
    add("omitted_true_boundary_is_not_a_refutation", "collapsed_crossing", [
        (("spec", "claim", 0, "relation"), "ge"),
        (("spec", "claim", 1, "relation"), "ge")],
        "does not falsify the target", "countermodel")

    base_text = json.dumps(baselines["zero_identity"], separators=(",", ":"))
    raw("duplicate_json_key", '{"version":1,' + base_text[1:], "duplicate JSON key")
    for name, token in (("decimal_json_number", "1.0"),
                        ("exponential_json_number", "1e0"),
                        ("nan_json_number", "NaN"),
                        ("infinite_json_number", "Infinity")):
        raw(name, base_text.replace('"version":1', '"version":' + token, 1),
            "floating-point and nonfinite JSON numbers are forbidden")
    return cases


def run_checker(path, text, cwd=None):
    try:
        completed = subprocess.run(
            [sys.executable, "-I", str(path)], input=text, capture_output=True,
            text=True, cwd=cwd, timeout=30)
        try:
            output = json.loads(completed.stdout)
        except (ValueError, TypeError):
            output = {"unparseable_stdout": completed.stdout}
        return {"exit_code": completed.returncode, "output": output,
                "stderr": completed.stderr}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"exit_code": None, "output": {}, "stderr": str(exc)}


def accepted(result, verdict):
    return (result["exit_code"] == 0 and not result["stderr"] and
            result["output"].get("status") == "ACCEPTED_CERTIFICATE" and
            result["output"].get("verdict") == verdict)


def main():
    baselines = hand_derived_baselines()
    cases = forgery_cases(baselines)
    if len(cases) != 50 or len({case["name"] for case in cases}) != 50:
        raise RuntimeError("the declared fifty distinct forgeries do not match the suite")
    baseline_results = []
    mutation_results = []
    failures = []
    for name, candidate in baselines.items():
        result = run_checker(CHECKER, json.dumps(candidate))
        ok = accepted(result, candidate["verdict"])
        baseline_results.append({"name": name, "passed": ok, **result})
        if not ok:
            failures.append("baseline:" + name)
    for case in cases:
        result = run_checker(CHECKER, case["input"])
        ok = (result["exit_code"] == 1 and not result["stderr"] and
              result["output"].get("status") == "INVALID_CERTIFICATE" and
              case["expected_reason"] in result["output"].get("reason", ""))
        mutation_results.append({"name": case["name"], "category": case["category"],
                                 "passed": ok, "expected_reason": case["expected_reason"],
                                 **result})
        if not ok:
            failures.append("mutation:" + case["name"])
    with tempfile.TemporaryDirectory(prefix="q99-standalone-") as directory:
        isolated_root = Path(directory)
        isolated_checker = isolated_root / "checker.py"
        shutil.copyfile(CHECKER, isolated_checker)
        before = sorted(p.name for p in isolated_root.iterdir())
        candidate = baselines["pythagorean_strong"]
        result = run_checker(isolated_checker, json.dumps(candidate), isolated_root)
        after = sorted(p.name for p in isolated_root.iterdir())
        ok = (before == after == ["checker.py"] and
              accepted(result, candidate["verdict"]))
        standalone = {"passed": ok, "directory_entries_before": before,
                      "directory_entries_after": after, **result}
        if not ok:
            failures.append("standalone:copied_checker")
    passed_baselines = sum(item["passed"] for item in baseline_results)
    rejected_mutations = sum(item["passed"] for item in mutation_results)
    total = len(baseline_results) + len(mutation_results) + 1
    report = {
        "status": "PASSED" if not failures else "FAILED",
        "checker_sha256": hashlib.sha256(CHECKER.read_bytes()).hexdigest(),
        "baseline_count": len(baseline_results), "accepted_baselines": passed_baselines,
        "mutation_count": len(mutation_results), "rejected_mutations": rejected_mutations,
        "standalone_checks": 1, "checks_total": total,
        "passed_checks": passed_baselines + rejected_mutations + int(standalone["passed"]),
        "failures": failures, "baseline_results": baseline_results,
        "mutation_results": mutation_results, "standalone_result": standalone}
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
