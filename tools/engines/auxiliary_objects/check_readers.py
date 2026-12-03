#!/usr/bin/env python3
"""Check compiled displays using only their deployed data and the fixed reader.

The verifier alone reads original relation/operation answers. It checks the
implemented local commuting equations for every source state and command.
Those equations imply all-word correctness by induction, without a word cutoff.
"""
import argparse
import itertools as it
from pathlib import Path

if __package__:
    from .read_design import Reader, frame_from_spec, read_subjects_and_decisions
else:
    from read_design import Reader, frame_from_spec, read_subjects_and_decisions


LOCAL_EFFECTS = {
    "id": (0, 1), "take": (None, 0), "put": (1, None), "nowhere": (None, None),
    "read1": (None, 1), "read0": (0, None), "zero": (0, 0), "one": (1, 1), "flip": (1, 0),
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def scalar_count(value):
    if isinstance(value, dict):
        return sum(map(scalar_count, value.values()))
    if isinstance(value, list):
        return sum(map(scalar_count, value))
    return 1


def cost_check(cost):
    names = {"field_inspections", "comparisons", "writes", "address_operations"}
    require(set(cost) == names, "Unexpected runtime counter vocabulary")
    require(all(type(x) is int and x >= 0 for x in cost.values()), "Invalid runtime count")


def check_static(spec, frame, design):
    reader = Reader(frame, design)
    graph = spec["signature"] == "symmetric_irreflexive_relation"
    if graph:
        queries = it.product(range(len(spec["states"])), repeat=2)
    else:
        queries = it.product(*(range(len(xs)) for xs in spec["sorts"]))
    positive = set(map(tuple, spec.get("true_tuples", [])))
    previous = {key: 0 for key in ("field_inspections", "comparisons", "writes", "address_operations")}
    count, maximum_reads = 0, 0
    stored = design["stored_description"]
    for query in queries:
        expected = bool(spec["matrix"][query[0]][query[1]]) if graph else query in positive
        result = reader.query(query)
        cost_check(result["cost"])
        require(result["answer"] == expected, "Reader answers a source query incorrectly")
        require(isinstance(result["witnesses"], list), "Witness result is not a list")
        require(all(result["cost"][k] >= previous[k] for k in previous), "Runtime counters are not cumulative")
        maximum_reads = max(maximum_reads, result["cost"]["field_inspections"] - previous["field_inspections"])
        previous = result["cost"]
        if design["constructor"] == "incidence_witness":
            rows = ([stored["state_to_marks"][v] for v in query] if graph else
                    [stored["role_state_to_marks"][j][v] for j, v in enumerate(query)])
            witnesses = set(stored["mark_headers"])
            for row in rows:
                witnesses.intersection_update(row)
            if graph and query[0] == query[1]:
                witnesses.clear()
            require(result["witnesses"] == sorted(witnesses), "Reader exhibits an invalid incidence witness")
            require(not expected or result["witnesses"], "Positive incidence answer has no returned witness")
            if spec.get("unique_evidence", False) and expected:
                require(len(witnesses) == 1, "Compiled unique-evidence view is ambiguous")
        if design["constructor"] == "tuple_records":
            normalized = tuple(sorted(query)) if graph else query
            valid = {header for header, projections in zip(stored["tuple_headers"], stored["projections"])
                     if tuple(projections) == normalized}
            require(set(result["witnesses"]) == valid, "Reader exhibits an invalid tuple witness")
            require(not expected or result["witnesses"], "Positive tuple answer has no returned witness")
        if design["constructor"] not in {"incidence_witness", "tuple_records"}:
            require(not result["witnesses"], "Lookup reported an auxiliary record")
        count += 1
    require(design["one_inspection_admissible"] == (graph and maximum_reads <= 1),
            "One-inspection classification disagrees with the worst query")
    return count


def check_dynamic(spec, frame, design):
    count = 0
    for start, row in enumerate(spec["delta"]):
        for command, target in enumerate(row):
            reader = Reader(frame, design)
            init = reader.initialize(start)
            cost_check(init["cost"])
            require(init["endpoint"] == (start if spec.get("identify_state", True) else None),
                    "Initialization reports an incorrect endpoint")
            before = reader.get_state()
            result = reader.step(command)
            cost_check(result["cost"])
            require(result["enabled"] == (target is not None), "Reader enabledness differs")
            require(all(result["cost"][k] >= init["cost"][k] for k in init["cost"]), "Runtime count decreased")
            mode = design["constructor"]
            if mode == "coordinate_probe":
                effects = design["stored_description"]["command_effects"][command]
                blocked = [p for p, tag in effects if LOCAL_EFFECTS[tag][before[p]] is None]
                changed_or_inspected = [p for p, _ in effects]
                require(result["blockers"] == blocked, "Reported blockers do not correspond to the failed guards")
                require(result["witnesses"] == (changed_or_inspected if target is not None else []),
                        "Reported coordinate evidence differs from the applicable effects")
            elif mode == "tuple_records":
                records = design["stored_description"]
                matching = [h for h, triple in zip(records["tuple_headers"], records["projections"])
                            if tuple(triple) == (start, command, target)]
                require(result["witnesses"] == matching and bool(matching) == (target is not None),
                        "Successful command must exhibit its transition record")
                require(not result["blockers"], "Tuple reader reported a failed coordinate")
            else:
                require(not result["witnesses"] and not result["blockers"], "A lookup reported a record")
            if target is None:
                require(reader.get_state() == before, "A failed command partly updates the display")
                require(result["endpoint"] is None, "Failed command reports a successor")
                if design["constructor"] == "coordinate_probe":
                    require(result["blockers"], "Failed coordinate command lacks a blocker")
            else:
                require(not result["blockers"], "Enabled command reports a blocker")
                reference = Reader(frame, design)
                reference.initialize(target)
                require(reader.get_state() == reference.get_state(), "Implemented update does not commute with initialization")
                require(result["endpoint"] == (target if spec.get("identify_state", True) else None),
                        "Original endpoint decoding differs from the task")
            count += 1
    return count


def verify(spec, decision):
    """Check the listed deployments and their profile comparisons against the original task.

    The structural solver and its checker establish completeness of the structural
    families. This function exhausts the actual source queries and one-step
    equations for each listed reader. It does not enumerate missing families.
    """
    require(decision["source"] == spec and decision["name"] == spec["name"]
            and decision["signature"] == spec["signature"], "Decision and source differ")
    frame = frame_from_spec(spec)
    graph = spec["signature"] == "symmetric_irreflexive_relation"
    dynamic = spec["signature"] == "partial_unary_operations"
    counts = {"designs": 0, "queries": 0, "transitions": 0}
    by_id = {}
    for d in decision["designs"]:
        name = d["id"]
        require(name not in by_id, "Duplicate deployment identifier")
        by_id[name] = d
        try:
            mode = d["constructor"]
            require(d["common_mode_tag_fields"] == 1, "Expected one mode selector")
            require(scalar_count(d["stored_description"]) == d["variable_data_fields"],
                    "Stored field count differs from its declared cost")
            require(d["auxiliary_evidence_admissible"] ==
                    (mode in {"tuple_records", "incidence_witness", "coordinate_probe"}),
                    "Evidence profile classification disagrees with the reader")
            if dynamic:
                require(not d["one_inspection_admissible"], "Symmetric inspection budget applied to commands")
                counts["transitions"] += check_dynamic(spec, frame, d)
            else:
                counts["queries"] += check_static(spec, frame, d)
        except (AssertionError, IndexError, KeyError, TypeError, ValueError) as error:
            raise AssertionError(f"{spec['name']}/{name}: {error}") from error
        counts["designs"] += 1
    require({"direct_dense", "direct_sparse", "tuple_records"} <= by_id.keys(),
            "Direct and tuple comparators are required")
    require(bool(decision["profiles"]), "No comparison profile supplied")
    for name, profile in decision["profiles"].items():
        require(name in {"data_fields", "auxiliary_evidence", "one_inspection"}, "Unknown profile")
        eligible = [d for d in by_id.values()
                    if (name != "auxiliary_evidence" or d["auxiliary_evidence_admissible"])
                    and (name != "one_inspection" or d["one_inspection_admissible"])]
        if name == "one_inspection" and not graph:
            require(profile["status"] == "not_applicable" and not profile.get("winner_ids"),
                    "One-inspection result for an unsupported subject")
            continue
        # All supported subjects have a direct or tuple reader for each applicable profile.
        require(eligible and profile["status"] == "optimal_in_declared_comparison", "Missing applicable optimum")
        best = min(d["variable_data_fields"] for d in eligible)
        winners = [d["id"] for d in eligible if d["variable_data_fields"] == best]
        eligible_ids = [d["id"] for d in eligible]
        excluded = [d["id"] for d in profile["excluded"]]
        require(len(excluded) == len(set(excluded)) and set(excluded) == set(by_id) - set(eligible_ids),
                "Excluded list differs from evaluated admissibility")
        require(sorted(eligible_ids) == sorted(profile["admissible_design_ids"])
                and best == profile["minimum_variable_data_fields"]
                and sorted(profile["winner_ids"]) == sorted(winners)
                and len(winners) == profile["number_of_winning_descriptions_over_source"],
                "Cross-constructor comparison loses an admissible design, minimum or tie")
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("decisions", type=Path)
    args = parser.parse_args()
    subjects, decisions = read_subjects_and_decisions(args.inputs, args.decisions)
    specs = {s["name"]: s for s in subjects}
    require(len(specs) == len(subjects), "Duplicate subject name")
    require(len(decisions) == len(specs) and {d["name"] for d in decisions} == set(specs),
            "Expected one decision per supplied subject")
    totals = {"designs": 0, "queries": 0, "transitions": 0}
    for decision in decisions:
        counts = verify(specs[decision["name"]], decision)
        for key in totals:
            totals[key] += counts[key]
    print(f"Verified {totals['designs']} deployed readers across {len(decisions)} subject(s), "
          f"{totals['queries']} static queries and {totals['transitions']} state/command equations.")


if __name__ == "__main__":
    main()
