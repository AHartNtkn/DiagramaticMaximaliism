#!/usr/bin/env python3
"""Compare displays for finite relations and partial commands under three explicit profiles.

Usage:
    python choose.py inputs.json results.json decisions.json

This is a comparison of static semantic displayed-field costs. It is not a byte count,
an unrestricted compression search, or the larger certificate-machine search.
The fixed, source-neutral reader library, the source/command address frame and
row-end conventions are charged to EVERY alternative. Each alternative also
pays one mode-tag field. Those common charges are recorded symbolically and
subtracted before comparing the variable data-field totals.

Every field inspection, identifier comparison and memory write is paid at run
time. The data_fields and auxiliary_evidence profiles place no runtime cap.
The one_inspection profile is implemented only for the symmetric-relation
reader library: an addressed answer lookup is allowed; nonempty evidence
searches and nontrivial quotients require more than one field inspection.
This is not an optimizer for arbitrary intermediate inspection budgets.

Structural alternatives use ALL minimum-data families in checked results.json.
Keeping only those families is exact for the two data profiles. Their more
expensive relatives cannot improve a data-only objective. For one_inspection,
all nonempty structural searches are excluded by the fixed reader convention,
independently of their storage price. No reader frontier is inferred from a
minimum-data family.
"""
from __future__ import annotations

import argparse
import itertools as it
import json
import math
from pathlib import Path

if __package__:
    from .check import verify as verify_structure
    from .display_json import read, write
else:
    from check import verify as verify_structure
    from display_json import read, write


PROFILES = ("data_fields", "one_inspection", "auxiliary_evidence")
MAP_TAGS = {(0, 1): "id", (None, 0): "take", (1, None): "put",
            (None, None): "nowhere", (None, 1): "read1", (0, None): "read0",
            (0, 0): "zero", (1, 1): "one", (1, 0): "flip"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def design(identifier, constructor, fields, stored, reader, *, evidence=False,
           one_inspection=False, auxiliary_records=0, candidate_ids=None):
    result = {
        "id": identifier,
        "constructor": constructor,
        "variable_data_fields": fields,
        "common_mode_tag_fields": 1,
        "auxiliary_records": auxiliary_records,
        "stored_description": stored,
        "reader": reader,
        "auxiliary_evidence_admissible": evidence,
        "one_inspection_admissible": one_inspection,
    }
    if candidate_ids is not None:
        result["candidate_ids"] = candidate_ids
    return result


def partition_map(blocks, size):
    flat = [s for block in blocks for s in block]
    require(all(block for block in blocks), "A quotient has an empty class")
    require(sorted(flat) == list(range(size)), "A quotient is not a partition")
    result = [None] * size
    for i, block in enumerate(blocks):
        for s in block:
            result[s] = i
    return result


def checked_record_price(signature, record):
    if signature == "symmetric_irreflexive_relation":
        fields = 1 + len(record["support"])
    elif signature == "finite_relation":
        fields = 1 + sum(map(len, record["supports"]))
    else:
        fields = 1 + sum(record["bits"]) + 2 * sum(
            tuple(op) != (0, 1) for op in record["effects"])
    require(record["data_cells"] == fields, "A structural record has the wrong price")
    return fields


def structural_designs(spec, result):
    optimum = result["minimum_data_cells"]
    if optimum["value"] is None:
        require(not optimum["families"], "An infeasible result lists a family")
        return []
    signature = spec["signature"]
    dynamic = signature == "partial_unary_operations"
    constructor = "coordinate_probe" if dynamic else "incidence_witness"
    seen, choices = set(), []
    for family in optimum["families"]:
        key = tuple(sorted(family))
        require(len(key) == len(set(key)), "A structural family repeats a record")
        require(key not in seen, "A minimum-data family is listed twice")
        seen.add(key)
        require(all(0 <= i < len(result["candidates"]) for i in key),
                "A structural family has an invalid candidate index")
        records = [result["candidates"][i] for i in key]
        price = sum(checked_record_price(signature, p) for p in records)
        require(price == optimum["value"], "A family does not attain the reported minimum")
        if dynamic:
            stored = {
                "coordinate_headers": list(range(len(records))),
                "state_to_coordinates": [[p for p, record in enumerate(records) if record["bits"][s]]
                                         for s in range(len(spec["states"]))],
                "command_effects": [[[p, MAP_TAGS[tuple(record["effects"][a])]]
                                     for p, record in enumerate(records)
                                     if tuple(record["effects"][a]) != (0, 1)]
                                    for a in range(len(spec["commands"]))],
            }
            reader = {
                "rule": "Initialize by reading the supplied source state's incidence row; "
                        "inspect every relevant command effect and current coordinate; "
                        "check all guards before applying any writes.",
                "negative_certificate": "An undefined local map at a coordinate, at the first failed step.",
                "endpoint": "Scan and compare the stored source-state code rows to recover "
                            "the exact source identifier when identify_state is true; "
                            "these reads and comparisons are paid. No inverse lookup is supplied.",
                "identify_state": spec.get("identify_state", True),
                "defaults": "An absent state/coordinate incidence is bit 0; an absent command effect is id.",
                "runtime": "Every inspected field, comparison and write is charged; no cap in the data profiles.",
            }
        else:
            if signature == "symmetric_irreflexive_relation":
                stored = {
                    "mark_headers": list(range(len(records))),
                    "state_to_marks": [[p for p, record in enumerate(records) if s in record["support"]]
                                       for s in range(len(spec["states"]))],
                }
            else:
                stored = {
                    "mark_headers": list(range(len(records))),
                    "role_state_to_marks": [[[p for p, record in enumerate(records)
                                              if s in record["supports"][role]]
                                             for s in range(len(source_sort))]
                                            for role, source_sort in enumerate(spec["sorts"])],
                }
            reader = {
                "rule": "Search the displayed incidence lists for a record incident to every query role; "
                        "for a symmetric relation first reject equal source arguments.",
                "positive_certificate": "The selected record and its query incidences.",
                "negative_certificate": "A completed search with no qualifying record.",
                "defaults": "An absent incidence is false.",
                "runtime": "Every inspected field and identifier comparison is charged; no precomputed witness index.",
            }
        choices.append(design(
            f"{constructor}.{len(choices)}", constructor, price,
            stored, reader, evidence=True, auxiliary_records=len(records),
            one_inspection=(signature == "symmetric_irreflexive_relation" and not records), candidate_ids=list(key)))
    require(bool(choices), "A feasible optimum has no minimum-data family")
    return choices


def graph_designs(spec, result):
    matrix = spec["matrix"]
    n = len(spec["states"])
    edges = [[u, v] for u in range(n) for v in range(u + 1, n) if matrix[u][v]]
    m = len(edges)
    choices = [
        design("direct_dense", "direct_dense", n * (n - 1) // 2,
               {"upper_triangle": [matrix[u][v] for u in range(n) for v in range(u + 1, n)]},
               {"rule": "Reject equal arguments; otherwise inspect the addressed upper-triangle answer cell.",
                "worst_answer_field_inspections": int(n > 1),
                "runtime": "Addressing and source-identifier comparisons use the paid fixed reader operations."},
               one_inspection=True),
        design("direct_sparse", "direct_sparse", 2 * m,
               {"true_pairs": edges},
               {"rule": "Search the flat two-field source-pair list; complete the search before returning false.",
                "runtime": "All endpoint-field inspections and identifier comparisons are paid; no index is supplied."},
               one_inspection=(m == 0)),
        design("tuple_records", "tuple_records", 3 * m,
               {"tuple_headers": list(range(m)), "projections": edges},
               {"rule": "Search two-projection records and exhibit a matching record for a positive answer.",
                "negative_certificate": "A completed record search.",
                "runtime": "Header/projection inspections and comparisons are paid."},
               evidence=True, one_inspection=(m == 0), auxiliary_records=m),
    ]
    quotient = result["quotient"]
    blocks, table = quotient["blocks"], quotient["matrix"]
    q = partition_map(blocks, n)
    c = len(blocks)
    require(all(matrix[u][v] == table[q[u]][q[v]] for u in range(n) for v in range(n)),
            "The relational quotient does not factor the full source relation")
    inequality = all(table[i][j] == (i != j) for i in range(c) for j in range(c))
    require(inequality == quotient["inequality_decoder"], "Incorrect quotient inequality flag")
    normalizations = []
    if c == n:
        normalizations.append({"description": "Identity quotient with its dense relation table",
                               "normalized_to": "direct_dense"})
        if inequality:
            choices.append(design(
                "direct_inequality", "direct_inequality", 0, {},
                {"rule": "Return inequality of the two supplied source identifiers.",
                 "runtime": "The identifier comparison is paid; no stored answer cell is read."},
                one_inspection=True))
            normalizations.append({"description": "Identity quotient with native inequality",
                                   "normalized_to": "direct_inequality"})
    else:
        stored = {"class_headers": list(range(c)), "source_to_class": q}
        choices.append(design(
            "quotient_table", "quotient_table", n + c + c * (c - 1) // 2,
            {**stored, "quotient_upper_triangle": [table[i][j] for i in range(c) for j in range(i + 1, c)]},
            {"rule": "Read both source-to-class fields; use the stored quotient relation after equality checking.",
             "runtime": "The map reads, optional answer-cell read and comparisons are paid."},
            auxiliary_records=c))
        if inequality:
            choices.append(design(
                "quotient_inequality", "quotient_inequality", n + c, stored,
                {"rule": "Read both source-to-class fields and compare their class identifiers for inequality.",
                 "runtime": "Two map-field inspections and the comparison are paid on distinct source arguments."},
                auxiliary_records=c))
    choices += structural_designs(spec, result)
    return choices, normalizations


def relation_quotient(spec):
    sizes = [len(sort) for sort in spec["sorts"]]
    positives = set(map(tuple, spec["true_tuples"]))
    partitions, maps = [], []
    for role, size in enumerate(sizes):
        others = [i for i in range(len(sizes)) if i != role]
        contexts = list(it.product(*(range(sizes[i]) for i in others)))
        groups = {}
        for value in range(size):
            row = []
            for context in contexts:
                query = [None] * len(sizes)
                query[role] = value
                for i, x in zip(others, context):
                    query[i] = x
                row.append(tuple(query) in positives)
            groups.setdefault(tuple(row), []).append(value)
        blocks = list(groups.values())
        partitions.append(blocks)
        maps.append(partition_map(blocks, size))
    quotient_true = sorted({tuple(maps[j][x] for j, x in enumerate(t)) for t in positives})
    return partitions, maps, quotient_true


def relation_designs(spec, result):
    sizes = [len(sort) for sort in spec["sorts"]]
    positive_set = set(map(tuple, spec["true_tuples"]))
    positives = [list(row) for row in sorted(positive_set)]
    arity, m = len(sizes), len(positives)
    choices = [
        design("direct_dense", "direct_dense", math.prod(sizes),
               {"answer_cells": [tuple(t) in positive_set for t in it.product(*(range(n) for n in sizes))]},
               {"rule": "Inspect the addressed relation-answer cell.", "runtime": "The answer inspection is paid."}),
        design("direct_sparse", "direct_sparse", max(1, arity) * m,
               {"true_tuples": positives} if arity else {"nullary_presence": [True] * m},
               {"rule": "Search the flat tuple list; an occupied nullary tuple uses one presence field.",
                "runtime": "All argument-field reads and comparisons are paid."}),
        design("tuple_records", "tuple_records", (1 + arity) * m,
               {"tuple_headers": list(range(m)), "projections": positives},
               {"rule": "Search tuple-projection records and exhibit a matching record.",
                "negative_certificate": "A completed search.",
                "runtime": "All record/projection reads and comparisons are paid."},
               evidence=True, auxiliary_records=m),
    ]
    partitions, maps, quotient_true = relation_quotient(spec)
    counts = list(map(len, partitions))
    quotient_true = set(quotient_true)
    normalizations = []
    if counts == sizes:
        normalizations.append({"description": "Identity quotient in every relation role",
                               "normalized_to": "direct_dense"})
    else:
        choices.append(design(
            "quotient_table", "quotient_table", sum(sizes) + sum(counts) + math.prod(counts),
            {"class_headers_by_role": [list(range(c)) for c in counts],
             "source_to_class_by_role": maps,
             "quotient_answer_cells": [tuple(t) in quotient_true
                                       for t in it.product(*(range(c) for c in counts))]},
            {"rule": "Read the rolewise class maps and then the addressed quotient answer cell.",
             "runtime": "Every map/answer read and comparison is paid."},
            auxiliary_records=sum(counts)))
    choices += structural_designs(spec, result)
    return choices, normalizations


def transition_designs(spec, result):
    delta = spec["delta"]
    n, commands = len(spec["states"]), len(spec["commands"])
    triples = [[s, a, t] for s, row in enumerate(delta) for a, t in enumerate(row) if t is not None]
    m = len(triples)
    choices = [
        design("direct_dense", "direct_dense", n * commands, {"delta": delta},
               {"rule": "Retain the current source identifier; read its command entry; "
                        "return blocked or update to the stored source target.",
                "runtime": "The entry read and current-state write are paid; no source-name decoder is needed."}),
        design("direct_sparse", "direct_sparse", 2 * m,
               {"source_rows": [[[a, t] for a, t in enumerate(row) if t is not None] for row in delta]},
               {"rule": "Retain the current source identifier and search its command/target row; "
                        "a completed absent-command search means blocked.",
                "runtime": "Every command/target read, comparison and state write is paid; no dictionary is supplied."}),
        design("tuple_records", "tuple_records", 4 * m,
               {"tuple_headers": list(range(m)), "projections": triples},
               {"rule": "Search source/command/target records, exhibit the successful transition record, "
                        "and retain its source target as the current state.",
                "negative_certificate": "A completed search at the current source state and command.",
                "runtime": "Every record/field read, comparison and state write is paid."},
               evidence=True, auxiliary_records=m),
    ]
    require("task_quotient" in result, "Rerun synthesize.py: command result lacks task_quotient")
    blocks = result["task_quotient"]
    q = partition_map(blocks, n)
    c = len(blocks)
    if spec.get("identify_state", True):
        require(c == n, "Exact source-state identification forbids a nontrivial task quotient")
    table = [[None if t is None else q[t] for t in delta[block[0]]] for block in blocks]
    require(all([None if t is None else q[t] for t in delta[s]] == table[q[s]] for s in range(n)),
            "Task quotient fails command definedness or successor compatibility")
    normalizations = []
    if c == n:
        normalizations.append({"description": "Identity task quotient",
                               "normalized_to": "direct_dense"})
    else:
        choices.append(design(
            "quotient_table", "quotient_table", n + c + c * commands,
            {"class_headers": list(range(c)), "source_to_class": q, "quotient_delta": table},
            {"rule": "Read the initial source's class field; retain that class and use the quotient command table.",
             "endpoint": "Only the declared legality task is returned. No original source endpoint is inferred.",
             "runtime": "Initialization, command-table inspections and current-class writes are paid."},
            auxiliary_records=c))
    choices += structural_designs(spec, result)
    return choices, normalizations


def compare_profile(spec, choices, profile):
    if profile == "one_inspection" and spec["signature"] != "symmetric_irreflexive_relation":
        return {"status": "not_applicable", "reason": "This inspection profile is defined only for the symmetric-relation reader library."}
    eligible, excluded = [], []
    for choice in choices:
        if profile == "auxiliary_evidence" and not choice["auxiliary_evidence_admissible"]:
            excluded.append({"id": choice["id"], "reason": "This profile requires an explicit auxiliary witness/probe or true-tuple record."})
        elif profile == "one_inspection" and not choice["one_inspection_admissible"]:
            excluded.append({"id": choice["id"], "reason": "The fixed reader requires more than one field inspection on some query."})
        else:
            eligible.append(choice)
    if not eligible:
        return {"status": "infeasible_in_declared_comparison", "excluded": excluded, "winner_ids": []}
    best = min(choice["variable_data_fields"] for choice in eligible)
    winners = [choice for choice in eligible if choice["variable_data_fields"] == best]
    return {
        "status": "optimal_in_declared_comparison",
        "minimum_variable_data_fields": best,
        "full_static_description_cost": f"{best} + 1 + K_reader + K_frame(source)",
        "winner_ids": [choice["id"] for choice in winners],
        "number_of_winning_descriptions_over_source": len(winners),
        "admissible_design_ids": [choice["id"] for choice in eligible],
        "excluded": excluded,
    }


def stored_field_count(value):
    """Every scalar leaf is one deployed field; keys are fixed schema names."""
    if isinstance(value, dict):
        return sum(stored_field_count(item) for item in value.values())
    if isinstance(value, (tuple, list)):
        return sum(stored_field_count(item) for item in value)
    require(value is None or isinstance(value, (bool, int, str)), "Unsupported deployed field value")
    return 1


def working_memory(spec, choice):
    memory = {"coordinate_bits": 0, "source_identifier_registers": 0,
              "class_identifier_registers": 0,
              "transaction_scratch": "Temporary lists, loop indices and control state have no reported size under this static-field objective."}
    if spec["signature"] != "partial_unary_operations":
        return memory
    if choice["constructor"] == "coordinate_probe":
        memory["coordinate_bits"] = choice["auxiliary_records"]
    elif choice["constructor"] == "quotient_table":
        memory["class_identifier_registers"] = 1
        memory["class_identifier_domain_size"] = choice["auxiliary_records"]
    else:
        memory["source_identifier_registers"] = 1
        memory["source_identifier_domain_size"] = len(spec["states"])
    return memory


def choose(specs, results, profiles=PROFILES):
    require(bool(profiles) and set(profiles) <= set(PROFILES), "Unsupported comparison profile")
    by_name = {result["name"]: result for result in results}
    require(len(by_name) == len(results), "Duplicate result name")
    require(len({spec["name"] for spec in specs}) == len(specs), "Duplicate input name")
    require(set(by_name) == {spec["name"] for spec in specs}, "Input and result names differ")
    decisions = []
    generators = {
        "symmetric_irreflexive_relation": graph_designs,
        "finite_relation": relation_designs,
        "partial_unary_operations": transition_designs,
    }
    for spec in specs:
        result = by_name[spec["name"]]
        require(result["source"] == spec, f"Source and result disagree for {spec['name']}")
        structural_verification = verify_structure(spec, result)
        require(spec["signature"] in generators, "Unsupported source signature")
        choices, normalizations = generators[spec["signature"]](spec, result)
        for choice in choices:
            require(stored_field_count(choice["stored_description"]) == choice["variable_data_fields"],
                    f"Deployed field count differs for {spec['name']}/{choice['id']}")
            choice["persistent_memory_separate_axis"] = working_memory(spec, choice)
        decisions.append({
            "name": spec["name"], "signature": spec["signature"],
            "source": spec, "structural_verification": structural_verification,
            "designs": choices, "identity_normalizations": normalizations,
            "profiles": {profile: compare_profile(spec, choices, profile) for profile in profiles},
        })
    return {
        "format": "auxiliary-design-comparison/1",
        "scope": "Exact comparison of the declared direct, coarsest pure-quotient, tuple, "
                 "and minimum-data witness/probe constructors. This is not the full bounded "
                 "certificate-machine language or an arbitrary reader-budget frontier.",
        "accounting": {
            "unit": "one scalar in the deployed, row-addressable display",
            "objective": "Minimize static variable_data_fields after the profile's admissibility restriction. "
                         "Live marking/state memory is reported on a separate axis.",
            "full_static_description_cost": "variable_data_fields + 1 mode-tag field + K_reader + K_frame(source)",
            "K_reader": "The same complete fixed source-neutral reader/update library is charged to every alternative.",
            "K_frame(source)": "The same source/command address frame and row-end conventions are charged to every alternative. "
                               "Auxiliary/class headers and all source-dependent map, answer, incidence and effect fields are charged separately.",
            "runtime": "Readers report cumulative deployed/live scalar reads, identifier comparisons, live-state writes and address operations. "
                       "No runtime cap is imposed by data_fields or auxiliary_evidence.",
            "indices": "No inverse dictionary, pair-to-witness index or answer-dependent primitive is supplied. "
                       "Any added index is a different, separately charged design outside this comparison.",
            "source_access": "The original input is available to the verifier, not as an uncharged reader oracle. "
                             "Each design deploys only its stored_description and the fixed library/frame.",
            "literal_deployment": "Every scalar leaf of stored_description is one charged field; "
                                  "empty lists store no field. Row lengths and boundaries are available to the reader by convention; "
                                  "their source-dependent placement is outside this scalar-field objective. "
                                  "Schema names, proof candidate IDs and report metadata are not deployed answers. "
                                  "Candidate definitions in results.json are verifier-only references.",
            "memory": "Coordinate displays maintain one live bit per coordinate; direct/tuple command readers "
                      "maintain one source-identifier register; quotient readers maintain one class register. "
                      "These are reported separately, not treated as equally sized or free.",
        },
        "fixed_library_effect_tags": {name: list(op) for op, name in MAP_TAGS.items()},
        "profiles": {
            "data_fields": "All declared constructors compete; runtime is paid but unbounded.",
            "one_inspection": "Symmetric-relation field-inspection cap of one with the fixed readers; "
                              "comparisons and addressing still have their own paid runtime costs.",
            "auxiliary_evidence": "Restrict to witness/probe and true-tuple descriptions. Positive relation and tuple-reader transition "
                                  "answers exhibit their record. Coordinate success checks all relevant guards (possibly none); "
                                  "a blocked coordinate step exhibits a failed guard. "
                                  "Tuple-list negative answers require completed searches.",
        },
        "equivalence": "Only auxiliary-record renaming over the identity source is identified within each constructor. "
                       "Every equal minimum family from results.json is retained; source automorphisms do not merge alternatives. "
                       "Different fixed reader modes remain different descriptions.",
        "verification_dependency": "The independent checker establishes the supplied core minima. This comparison "
                                   "checks the supplied source values, family costs and quotient factorization, then compares all "
                                   "declared competitors. It does not re-prove the core minima.",
        "decisions": decisions,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--profile", action="append", choices=PROFILES,
                        help="Select a profile; repeat to select several. The default is all three.")
    args = parser.parse_args()
    try:
        specs, results = read(args.inputs), read(args.results)
        if isinstance(specs, list) != isinstance(results, list):
            raise ValueError("Supply one source and one result, or two batch lists")
        single = not isinstance(specs, list)
        output = choose([specs] if single else specs, [results] if single else results,
                        tuple(dict.fromkeys(args.profile)) if args.profile else PROFILES)
    except (AssertionError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
    write(args.output, output["decisions"][0] if single else output)
    for decision in output["decisions"]:
        print(json.dumps({"name": decision["name"], "profiles": {
            profile: {"fields": result.get("minimum_variable_data_fields"),
                      "winners": result.get("winner_ids", [])}
            for profile, result in decision["profiles"].items()}}))


if __name__ == "__main__":
    main()
