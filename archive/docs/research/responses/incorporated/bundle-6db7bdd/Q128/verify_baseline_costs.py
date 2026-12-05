#!/usr/bin/env python3
"""Independently check published baseline arithmetic and native-copy ledgers.

This verifier does not import the producer or the baseline implementation.
It checks the published operation vectors, conventions, copy counts, strict
linear-price thresholds and comparison conclusions. It does not certify that
every implementation instruction has a corresponding instrumentation counter.
The separately executed baseline suite checks the six readers' native answers.
"""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def file_hash(name):
    return sha256((ROOT / name).read_bytes()).hexdigest()


def main():
    evidence = json.loads((ROOT / "baseline-costs.json").read_text())
    require(evidence["status"] == "all_baseline_answers_agree", "The baseline execution failed")
    require(evidence["baseline_implementation_sha256"] == file_hash("baseline_costs.py"),
            "The baseline artifact is from a different implementation")
    plan_ledgers = crossover_checks = return_ledgers = 0
    for case in evidence["cases"]:
        identity = case["id"]
        native_size, answer_count = len(case["assignment"]), len(case["realizations"])
        for name, plan in case["plans"].items():
            require(plan["materialized_query"]["full_assignment_field_values"] == native_size * (answer_count + 1),
                    f"{identity}/{name}: missing full answer or old-assignment copy")
            for phase in ("warm_query", "reader_preparation", "chosen_return"):
                if phase not in plan:
                    continue
                counts = plan[phase]["actions"]
                require(all(type(value) is int and value >= 0 for value in counts.values()),
                        f"{identity}/{name}: invalid action counter")
                require(plan[phase]["unit_action_total"] == sum(counts.values()),
                        f"{identity}/{name}: incorrect unit-action sum")
            require(plan["reader_preparation"]["actions"]["one_time_convention_explanations"]
                    == len(plan["charged_teaching_conventions"]),
                    f"{identity}/{name}: teaching list/count disagreement")
            if name == "symbolic_response_alias":
                require(plan["reader_preparation"]["actions"].get("binary_site_inspections", 0) == 0,
                        f"{identity}: symbolic cases are charged for unused binary marks")
            if "chosen_return" in plan:
                counts = plan["chosen_return"]["actions"]
                require(plan["materialized_return"]["full_assignment_field_values"] == 3 * native_size,
                        f"{identity}/{name}: return must retain three complete assignments")
                require(counts["assignment_value_reads"] == counts["assignment_value_writes"] == 3 * native_size,
                        f"{identity}/{name}: uncharged full native return copies")
                require(counts["selected_scope_equality_checks"] == answer_count,
                        f"{identity}/{name}: uncharged selected-realization scan")
                require(plan["warm_query_and_return_total"] == plan["warm_query"]["unit_action_total"]
                        + plan["chosen_return"]["unit_action_total"],
                        f"{identity}/{name}: query/return sum disagreement")
                return_ledgers += 1
            plan_ledgers += 1
        for name, price in case["cold_repeat_crossover"].items():
            a, b = price["switch_setup_actions"], price["stay_setup_actions"]
            u, v = price["switch_query_actions_per_use"], price["stay_query_actions_per_use"]
            first = price["first_strict_switch_saving_use"]
            if first is None:
                require(u >= v and a + u >= b + v, f"{identity}/{name}: an omitted strict crossover exists")
            else:
                require(type(first) is int and first >= 1 and a + first * u < b + first * v,
                        f"{identity}/{name}: reported crossover is not strict")
                require(first == 1 or a + (first - 1) * u >= b + (first - 1) * v,
                        f"{identity}/{name}: reported crossover is not the first")
            crossover_checks += 1
        context = case["plans"]["contextual_response_switch"]["warm_query_and_return_total"]
        rich = case["plans"]["indexed_rich_overview"]["warm_query_and_return_total"]
        symbolic = case["plans"]["symbolic_response_alias"]["warm_query_and_return_total"]
        require(context == rich + 1 == symbolic + 1, f"{identity}: claimed one-entry difference is false")
        require(case["strongest_warm_decision"] == "stay", f"{identity}: unsupported strongest switch claim")
    result = {
        "schema": "q128-04.independent-baseline-audit/1",
        "status": "all_arithmetic_copy_and_protocol_checks_passed",
        "inspected_hashes": {name: file_hash(name) for name in
                             ("baseline_costs.py", "baseline-costs.json", "BASELINE-NOTES.md", "verify_baseline_costs.py")},
        "cases": len(evidence["cases"]), "plan_ledgers": plan_ledgers,
        "chosen_return_ledgers": return_ledgers, "crossover_inequalities": crossover_checks,
        "strongest_stays": len(evidence["summary"]["strongest_stays"]),
        "restricted_warm_switches": len(evidence["summary"]["strict_restricted_warm_switches"]),
        "reviewed_corrections": [
            "All plans pay for explicit common conventions; indexed-rich teaching matches contextual teaching.",
            "Supplied symbolic cases build their own index without incidence-mark decoding.",
            "Authored current-response definitions omit unused intermediate bank maps.",
            "Chosen-return scans charge each executed scope/value comparison.",
            "The constant formula rejects an impossible target before candidate evaluation."
        ],
        "scope": [
            "The six-reader execution suite independently compares answers to native substitution semantics; this file audits its arithmetic and copy ledgers.",
            "This audit does not prove every instrumentation increment or measure processor instructions or human time.",
            "Cold thresholds refer only to the named linear stage tariff, which sums overlapping diagnostic counters.",
            "The supplied same-query answer cache and stronger rich/symbolic readers prevent a universal repeated-use or switching advantage."
        ]
    }
    (ROOT / "baseline-audit.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
