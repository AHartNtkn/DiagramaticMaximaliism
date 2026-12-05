#!/usr/bin/env python3
"""Price explicit family-reading protocols and strong finite-table baselines.

No empirical human times or universal algorithmic optima are claimed.  The
projection-family optimum is the compiler's exact sites+headers optimum.
An identical authored family has exactly the same use protocol.  A binary
packed record table is a stronger general fixed-device competitor to the
one-hot witness fallback and is charged for its codebook and decoding.
Native-value textual tables remain a symbolic baseline, not binary sites.

Run with no arguments to reproduce both independently selected fresh cases.
"""
from __future__ import annotations

from collections import deque
from itertools import product
import json
from pathlib import Path

from family_synthesis import read_family


ROOT = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def add(total, row):
    for key, value in row.items():
        total[key] = total.get(key, 0) + value


def native_preparation(source):
    """Independent direct baseline, exploiting an already supplied full relation."""
    names = [v["name"] for v in source["variables"]]
    domains = [v["values"] for v in source["variables"]]
    position = {name: i for i, name in enumerate(names)}
    constraints = [(tuple(position[name] for name in c["scope"]), {tuple(t) for t in c["allowed"]})
                   for c in source["constraints"]]
    full_scopes = [i for i, (scope, _) in enumerate(constraints) if set(scope) == set(range(len(names)))]
    work = {
        "source_constraint_records": len(source["constraints"]),
        "source_allowed_rows": sum(len(c["allowed"]) for c in source["constraints"]),
        "source_allowed_native_value_tokens": sum(len(c["scope"]) * len(c["allowed"]) for c in source["constraints"]),
        "source_native_step_records": len(source["variation"].get("steps", [])),
        "source_step_endpoint_native_value_tokens": 2 * len(names) * len(source["variation"].get("steps", [])),
        "candidate_legal_rows": 0, "additional_constraint_membership_tests": 0,
        "native_step_endpoint_validation_lookups": 0, "reachable_native_edge_scans": 0,
    }
    if full_scopes:
        chosen = min(full_scopes, key=lambda i: len(constraints[i][1]))
        scope, allowed = constraints[chosen]
        candidates = [tuple(row[scope.index(i)] for i in range(len(names))) for row in allowed]
        strategy = "Read the already supplied full-scope native relation; do not enumerate an artificial larger candidate product."
    else:
        chosen = None
        candidates = list(product(*domains))
        strategy = "Enumerate the native product and check the supplied constraints."
    legal = set()
    for row in candidates:
        work["candidate_legal_rows"] += 1
        good = True
        for i, (scope, allowed) in enumerate(constraints):
            if i == chosen:
                continue
            work["additional_constraint_membership_tests"] += 1
            if tuple(row[j] for j in scope) not in allowed:
                good = False
                break
        if good:
            legal.add(row)
    focus = tuple(source["focus"][name] for name in names)
    require(focus in legal, "Direct source baseline has an illegal focus")
    editable = set(source["variation"]["editable"])
    locked = [i for i, name in enumerate(names) if name not in editable]
    if source["variation"]["kind"] == "valid_replacement":
        alternatives = {row for row in legal if all(row[i] == focus[i] for i in locked)}
    else:
        adjacency = {}
        for edge in source["variation"]["steps"]:
            a = tuple(edge["from"][name] for name in names)
            b = tuple(edge["to"][name] for name in names)
            work["native_step_endpoint_validation_lookups"] += 2
            require(a in legal and b in legal and all(a[i] == b[i] for i in locked), "Invalid supplied source step")
            adjacency.setdefault(a, []).append(b)
        alternatives = {focus}
        queue = deque([focus])
        while queue:
            a = queue.popleft()
            for b in adjacency.get(a, []):
                work["reachable_native_edge_scans"] += 1
                if b not in alternatives:
                    alternatives.add(b)
                    queue.append(b)
    ordered = [row for row in product(*domains) if row in alternatives]
    work["legal_rows"] = len(legal)
    work["alternative_rows"] = len(ordered)
    return names, domains, constraints, legal, ordered, work, strategy


def contexts(names, domains):
    for values in product(*([None] + list(domain) for domain in domains)):
        yield {name: value for name, value in zip(names, values) if value is not None}


def direct_table_read(names, rows, pins):
    """Read only needed native entries, caching already read entries in each row."""
    indices = [(names.index(name), value) for name, value in pins.items()]
    work = {"row_bindings": len(rows), "native_value_reads": 0, "pin_comparisons": 0,
            "native_coordinate_header_reads": len(names), "decoded_native_values_written": 0}
    answers = []
    for row in rows:
        read_indices = set()
        good = True
        for i, value in indices:
            read_indices.add(i)
            work["native_value_reads"] += 1
            work["pin_comparisons"] += 1
            if row[i] != value:
                good = False
                break
        if good:
            work["native_value_reads"] += len(names) - len(read_indices)
            work["decoded_native_values_written"] += len(names)
            answers.append(row)
    return answers, work


def direct_constraint_read(source, names, domains, constraints, alternatives, pins):
    """Symbolic native evaluation; cached directed reachability is priced in preparation."""
    indices = [(names.index(name), value) for name, value in pins.items()]
    work = {"native_product_candidates": 0, "pin_comparisons": 0,
            "native_constraint_membership_tests": 0, "native_constraint_coordinate_reads": 0,
            "cached_native_reachability_lookups": 0, "locked_coordinate_comparisons": 0,
            "decoded_native_values_written": 0}
    answer = []
    editable = set(source["variation"]["editable"])
    locked = [i for i, name in enumerate(names) if name not in editable]
    focus = tuple(source["focus"][name] for name in names)
    reachable = set(alternatives)
    for row in product(*domains):
        work["native_product_candidates"] += 1
        good = True
        for i, value in indices:
            work["pin_comparisons"] += 1
            if row[i] != value:
                good = False
                break
        if not good:
            continue
        for scope, allowed in constraints:
            work["native_constraint_membership_tests"] += 1
            work["native_constraint_coordinate_reads"] += len(scope)
            if tuple(row[i] for i in scope) not in allowed:
                good = False
                break
        if not good:
            continue
        if source["variation"]["kind"] == "native_steps":
            work["cached_native_reachability_lookups"] += 1
            good = row in reachable
        else:
            for i in locked:
                work["locked_coordinate_comparisons"] += 1
                if row[i] != focus[i]:
                    good = False
                    break
        if good:
            answer.append(row)
            work["decoded_native_values_written"] += len(names)
    return answer, work


def packed_records(names, domains, rows):
    widths = [(len(domain) - 1).bit_length() for domain in domains]
    codebooks, known_alphabets, codebook_ids = [], {}, []
    for domain, width in zip(domains, widths):
        alphabet = tuple(domain)
        if alphabet not in known_alphabets:
            known_alphabets[alphabet] = len(codebooks)
            codebooks.append([{"native_value": value, "bits": [(i >> shift) & 1 for shift in reversed(range(width))]}
                              for i, value in enumerate(domain)])
        codebook_ids.append(known_alphabets[alphabet])
    records = []
    for index, row in enumerate(rows):
        fields = [codebooks[codebook_ids[i]][domains[i].index(value)]["bits"] for i, value in enumerate(row)]
        records.append({"row_id": f"r{index:03d}", "fields": fields})
    return {"native_coordinates": names, "widths": widths, "codebooks": codebooks,
            "coordinate_codebook_ids": codebook_ids, "records": records,
            "construction": {"data_bit_writes": len(rows) * sum(widths),
                             "codebook_bit_writes": sum(len(entry["bits"]) for codebook in codebooks for entry in codebook),
                             "native_value_key_tokens": sum(map(len, codebooks)),
                             "record_identity_key_tokens": len(rows),
                             "native_coordinate_headers": len(names), "bit_position_headers": sum(widths),
                             "codebook_headers": len(codebooks), "coordinate_codebook_references": len(names),
                             "native_value_encodings": len(rows) * len(names)},
            "scope": "A generic same-binary-alphabet record baseline using the allowed common row identities; identical native-value alphabets reuse one explicit codebook while coordinate identities remain distinct. It is outside the projection-incidence chart grammar and makes no minimum-cost claim."}


def read_packed(table, pins):
    names = table["native_coordinates"]
    decoders = []
    work = {"data_site_inspections": 0, "codebook_site_inspections": 0,
            "native_value_key_reads": 0, "record_identity_reads": 0,
            "native_coordinate_header_reads": len(names), "coordinate_codebook_reference_reads": len(names),
            "decoder_lookups": 0,
            "pin_comparisons": 0, "decoded_native_values_written": 0}
    for codebook in table["codebooks"]:
        decoder = {}
        for entry in codebook:
            work["codebook_site_inspections"] += len(entry["bits"])
            work["native_value_key_reads"] += 1
            decoder[tuple(entry["bits"])] = entry["native_value"]
        decoders.append(decoder)
    answers = []
    pin_indices = [(names.index(name), value) for name, value in pins.items()]
    for record in table["records"]:
        work["record_identity_reads"] += 1
        row = []
        for codebook_id, bits in zip(table["coordinate_codebook_ids"], record["fields"]):
            decoder = decoders[codebook_id]
            work["data_site_inspections"] += len(bits)
            work["decoder_lookups"] += 1
            require(tuple(bits) in decoder, "Packed record has an invalid native code")
            row.append(decoder[tuple(bits)])
        good = True
        for i, value in pin_indices:
            work["pin_comparisons"] += 1
            if row[i] != value:
                good = False
                break
        if good:
            answers.append(tuple(row))
            work["decoded_native_values_written"] += len(names)
    return answers, work


def construction_cost(certificate):
    names, domains = certificate["variable_order"], certificate["domains"]
    if certificate["witness_lift"] is not None:
        lift = certificate["witness_lift"]
        return {"kind": "common_witness_incidence_board",
                "membership_bit_writes": lift["cost_vector"]["incidence_sites"],
                "native_coordinate_header_registrations": len(names),
                "witness_binding_registrations": len(names),
                "native_value_key_tokens": sum(map(len, domains)),
                "witness_identity_key_tokens": len(lift["witness_ids"]),
                "focus_markers": len(names), "selection_markers": len(names),
                "logical_focus_bindings": 1, "logical_selection_bindings": 1,
                "redundant_full_tuple_key_writes": 0,
                "note": "The native tuple is decoded from the incidence marks; no additional full solution table is printed."}
    family = next(f for f in certificate["families"] if f["id"] == certificate["display_choice"])
    by_id = {chart["id"]: chart for chart in certificate["charts"]}
    charts = [by_id[c] for c in family["chart_ids"]]
    return {"kind": "native_projection_family", "membership_bit_writes": family["cost_vector"]["sites"],
            "native_coordinate_header_registrations": family["cost_vector"]["headers"],
            "native_value_key_tokens": sum(sum(len(domains[names.index(name)]) for name in chart["scope"]) for chart in charts),
            "explicit_native_equality_links": sum(max(0, len(link["charts"]) - 1) for link in family["equality_links"]),
            "focus_markers": len(charts), "selection_markers": len(charts),
            "primary_sites_plus_headers": family["primary_cost"]}


def analyze(stem):
    source = json.loads((ROOT / "fresh" / (stem + ".json")).read_text())
    certificate = json.loads((ROOT / "certificates" / (stem + ".json")).read_text())
    names, domains, constraints, legal, rows, preparation, strategy = native_preparation(source)
    require(set(rows) == {tuple(row) for row in certificate["alternative_rows"]}, "Direct baseline and compiler disagree on native alternatives")
    packed = packed_records(names, domains, rows)
    totals = {name: {} for name in ("synthesized_family", "identical_authored_family", "direct_native_row_table", "direct_native_constraints", "binary_packed_records")}
    per_context = []
    for pins in contexts(names, domains):
        expected = [row for row in rows if all(row[names.index(name)] == value for name, value in pins.items())]
        reading = read_family(certificate, pins)
        table_answer, table_work = direct_table_read(names, rows, pins)
        direct_answer, direct_work = direct_constraint_read(source, names, domains, constraints, rows, pins)
        packed_answer, packed_work = read_packed(packed, pins)
        require({tuple(row) for row in reading["rows"]} == set(expected) == set(table_answer) == set(direct_answer) == set(packed_answer),
                "A baseline answers a different native pin request")
        workloads = {"synthesized_family": reading["work"], "identical_authored_family": dict(reading["work"]),
                     "direct_native_row_table": table_work, "direct_native_constraints": direct_work,
                     "binary_packed_records": packed_work}
        for name, work in workloads.items():
            add(totals[name], work)
        per_context.append({"pins": pins, "native_answers": [dict(zip(names, row)) for row in expected],
                            "work": workloads})
    require(len(per_context) == 64, "Fresh cases no longer have the promised 64 pin contexts")
    require(totals["synthesized_family"] == totals["identical_authored_family"], "An identical supplied family cannot have different use costs")
    native_optima = [{"id": f["id"], "chart_ids": f["chart_ids"], "cost_vector": f["cost_vector"],
                      "primary_cost": f["primary_cost"]} for f in certificate["families"]]
    return {"source": stem, "native_alternatives": len(rows), "pin_contexts_checked": len(per_context),
            "total_returned_native_witnesses": sum(len(r["native_answers"]) for r in per_context),
            "source_preparation": {"strategy": strategy, "work": preparation},
            "synthesis_discovery_work": certificate["work"],
            "exact_minimum_native_chart_families": native_optima,
            "authored_family_finding": {"already_supplied_verified_recipe_lookup": 1,
                                       "validation_if_not_already_verified": "Compare all printed membership bits and retained route records with the native preparation; no chart-family discovery is required."},
            "selected_family_construction": construction_cost(certificate),
            "direct_native_row_table_storage": {"native_value_entries": len(rows) * len(names),
                                                 "native_coordinate_headers": len(names), "row_bindings": len(rows),
                                                 "new_entries_needed_when_source_already_lists_S": 0 if source["variation"]["kind"] == "valid_replacement" else len(rows) * len(names),
                                                 "unit": "Native-value tokens, NOT binary membership sites."},
            "binary_packed_records": packed,
            "retained_native_route_evidence": certificate["route_evidence"],
            "query_work_totals": totals, "per_context": per_context,
            "conclusion": "The identical authored family ties use costs. The symbolic row table and binary packed table are legitimate stronger baselines; this analysis claims no universal discovery or use-cost advantage."}


def main():
    result = {
        "schema": "q128-03.explicit-cost-protocols/1",
        "tariff": {
            "binary_site_inspection_or_write": 1,
            "native_header_registration_or_read": 1,
            "native_value_key_token_read_or_write": 1,
            "native_value_comparison": 1,
            "witness_or_record_identity_read_or_comparison": 1,
            "indexed_decoding_or_membership_lookup": 1,
            "native_answer_value_emission": 1,
            "warning": "These are declared operation types, not experimentally interchangeable perceptual times. Native-value entries are never relabeled as binary sites."
        },
        "cache_contract": "Incidence and packed-bit readers scan their full displayed bit arrays anew per query; the packed reader also rereads and charges its codebook. The native-value table reads pinned columns first, caches values within each row, and reads remaining columns only for surviving rows. Native constraint evaluation filters candidates by pins before indexed constraint tests. Native source indices/reachability are prepared once and priced separately. Incremental and indexed reader improvements are not excluded or claimed optimized.",
        "finding_scope": "The compiler's exact optimum covers every native scope within max_scope. Packed records and the witness fallback are compared as explicit additional constructions, not claimed covered by that optimum.",
        "cases": [analyze(stem) for stem in ("ultrametric-replacement", "ultrametric-steps")]
    }
    target = ROOT / "baseline-costs.json"
    target.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    summary = []
    for case in result["cases"]:
        bits = case["binary_packed_records"]["construction"]
        summary.append({"source": case["source"], "contexts": case["pin_contexts_checked"],
                        "witnesses": case["total_returned_native_witnesses"],
                        "family_bit_writes": case["selected_family_construction"]["membership_bit_writes"],
                        "packed_data_bits": bits["data_bit_writes"], "packed_codebook_bits": bits["codebook_bit_writes"],
                        "site_reads_all_contexts": case["query_work_totals"]["synthesized_family"]["site_inspections"]})
    print(json.dumps({"written": str(target), "cases": summary}, indent=2))


if __name__ == "__main__":
    main()
