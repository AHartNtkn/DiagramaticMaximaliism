#!/usr/bin/env python3
"""Independently check a complete Q128-03 family certificate.

This verifier never imports or calls family_synthesis.  Mathematical truth,
product factoring, and ALL minimum chart portfolios come from reference_model's
separate full-partition and weighted-subset enumeration.  Display readback uses
only emitted tuple keys, membership marks, and native identity bindings.  It
does not use cached legal_rows or alternative_rows as a decoding oracle.

Usage: python verify_family.py SOURCE.json CERTIFICATE.json
"""
from __future__ import annotations

import argparse
from collections import deque
from hashlib import sha256
from itertools import combinations, product
import json
from math import prod
from pathlib import Path
import sys

from reference_model import (
    filter_rows, native_model, partitions, pin_contexts, project, reference,
)


SCHEMA = "q128-03.constraint-family/1"
FREEZE_SHA256 = "0adf095d65081a8ddc5a5c15b5d9ce120793a10d03b7320a24e445d1922b6fd9"


def require(value, message):
    if not value:
        raise ValueError(message)


def same(actual, expected, message):
    require(json.dumps(actual, sort_keys=True, ensure_ascii=False) ==
            json.dumps(expected, sort_keys=True, ensure_ascii=False), message)


def fields(record, expected, message):
    require(type(record) is dict and set(record) == set(expected), message)


def canonical_digest(value):
    payload = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return sha256(payload.encode("utf-8")).hexdigest()


def ordered_rows(model, rows):
    return [list(row) for row in model["universe"] if row in rows]


def ordered_projection(model, scope, rows):
    present = project(rows, scope)
    return [list(row) for row in product(*(model["domains"][i] for i in scope)) if row in present]


def read_display(certificate, pins=None, family_id=None):
    """An independent actual-marks reader, with no reference to cached S or L."""
    names, domains = certificate["variable_order"], certificate["domains"]
    pins = {} if pins is None else pins
    require(type(pins) is dict and all(name in names for name in pins), "Reader pin has an unknown native field")
    require(all(type(value) is str and value in domains[names.index(name)] for name, value in pins.items()),
            "Reader pin is outside its native domain")
    selected = certificate["display_choice"] if family_id is None else family_id
    require(selected is not None, "No adequate display was certified")
    if selected == "common-witness":
        lift = certificate["witness_lift"]
        require(type(lift) is dict, "Witness display is absent")
        observations = {}
        for incidence in lift["incidences"]:
            require(len(incidence["tuples"]) == len(incidence["marks"]), "Incidence has mismatched keys and marks")
            by_id = {}
            for key, mark in zip(incidence["tuples"], incidence["marks"]):
                require(type(mark) is int and mark in (0, 1), "Incidence mark is not binary")
                if mark:
                    by_id.setdefault(key[0], []).append(key[1])
            require(incidence["variable"] not in observations, "Witness board repeats a native field")
            observations[incidence["variable"]] = by_id
        require(set(observations) == set(names), "Witness board omits a native field")
        decoded = []
        for witness in lift["witness_ids"]:
            row = []
            for name in names:
                choices = observations[name].get(witness, [])
                require(len(choices) == 1, "A common witness does not give exactly one value per field")
                row.append(choices[0])
            decoded.append(tuple(row))
    else:
        matches = [f for f in certificate["families"] if f["id"] == selected]
        require(len(matches) == 1, "Unknown native portfolio")
        by_id = {chart["id"]: chart for chart in certificate["charts"]}
        tables = []
        for chart_id in matches[0]["chart_ids"]:
            chart = by_id[chart_id]
            require(len(chart["tuples"]) == len(chart["marks"]), "Chart has mismatched keys and marks")
            observed = set()
            for row, mark in zip(chart["tuples"], chart["marks"]):
                require(type(mark) is int and mark in (0, 1), "Chart mark is not binary")
                if mark:
                    observed.add(tuple(row))
            tables.append((tuple(names.index(name) for name in chart["scope"]), observed))
        decoded = [row for row in product(*domains)
                   if all(tuple(row[i] for i in scope) in observations for scope, observations in tables)]
    return frozenset(row for row in decoded
                     if all(row[names.index(name)] == value for name, value in pins.items()))


def expected_reader_work(certificate, pins=None, family_id=None):
    """Price the published full-scan protocol from its displayed tables only."""
    names, domains = certificate["variable_order"], certificate["domains"]
    pins = {} if pins is None else pins
    checks = [(names.index(name), value) for name, value in pins.items()]
    chosen = certificate["display_choice"] if family_id is None else family_id
    work = {"site_inspections": 0, "scope_header_reads": 0, "native_value_key_reads": 0,
            "join_membership_tests": 0, "pin_comparisons": 0, "candidate_native_rows": 0,
            "witness_id_comparisons": 0, "decoded_native_values_written": 0}
    output = 0
    if chosen == "common-witness":
        lift = certificate["witness_lift"]
        work["site_inspections"] = sum(len(i["marks"]) for i in lift["incidences"])
        work["scope_header_reads"] = len(names)
        work["native_value_key_reads"] = sum(map(len, domains))
        values = {incidence["variable"]: {w: v for (w, v), mark in zip(incidence["tuples"], incidence["marks"]) if mark}
                  for incidence in lift["incidences"]}
        for witness in lift["witness_ids"]:
            work["witness_id_comparisons"] += len(names)
            row = tuple(values[name][witness] for name in names)
            work["candidate_native_rows"] += 1
            matches = True
            for i, value in checks:
                work["pin_comparisons"] += 1
                if row[i] != value:
                    matches = False
                    break
            output += matches
    else:
        family = next(f for f in certificate["families"] if f["id"] == chosen)
        by_id = {chart["id"]: chart for chart in certificate["charts"]}
        charts = [by_id[key] for key in family["chart_ids"]]
        scopes = [tuple(names.index(name) for name in chart["scope"]) for chart in charts]
        tables = [{tuple(row) for row, mark in zip(chart["tuples"], chart["marks"]) if mark} for chart in charts]
        work["site_inspections"] = sum(len(chart["marks"]) for chart in charts)
        work["scope_header_reads"] = sum(map(len, scopes))
        work["native_value_key_reads"] = sum(len(domains[i]) for i in {j for scope in scopes for j in scope})
        for row in product(*domains):
            work["candidate_native_rows"] += 1
            matches = True
            for i, value in checks:
                work["pin_comparisons"] += 1
                if row[i] != value:
                    matches = False
                    break
            if not matches:
                continue
            for scope, table in zip(scopes, tables):
                work["join_membership_tests"] += 1
                if tuple(row[i] for i in scope) not in table:
                    matches = False
                    break
            output += matches
    work["decoded_native_values_written"] = output * len(names)
    return work


def expected_charts(model, search):
    charts = []
    for index, chart in enumerate(search["charts"]):
        scope = chart["scope"]
        tuples = list(product(*(model["domains"][i] for i in scope)))
        excluded = [g for g, row in enumerate(search["ghosts"])
                    if tuple(row[i] for i in scope) not in chart["rows"]]
        charts.append({
            "id": f"c{index:03d}", "scope": [model["names"][i] for i in scope],
            "scope_indices": list(scope), "tuples": [list(row) for row in tuples],
            "marks": [int(row in chart["rows"]) for row in tuples],
            "sites": chart["sites"], "headers": len(scope), "primary_cost": chart["price"],
            "marked_tuple_count": len(chart["rows"]), "excluded_ghost_indices": excluded,
            "visible_coordinates": [model["names"][i] for i in search["visible"] if i in scope],
            "mark_meaning": "This native tuple extends to at least one allowed alternative.",
            "drawing": "grid" if len(scope) == 2 else "lexicographic_tuple_list",
        })
    return charts


def verify_families(model, search, certificate, charts, demands):
    families = certificate["families"]
    require(type(families) is list, "Family collection is malformed")
    actual = []
    by_id = {chart["id"]: chart for chart in charts}
    for index, family in enumerate(families):
        fields(family, ("id", "chart_ids", "cost_vector", "primary_cost", "ablation_witnesses", "equality_links"),
               "Malformed native portfolio")
        same(family["id"], f"f{index:03d}", "Native portfolio identifiers are omitted, repeated, or reordered")
        ids = family["chart_ids"]
        require(type(ids) is list and all(type(x) is str and x in by_id for x in ids)
                and ids == sorted(set(ids)), "Portfolio chart identities are unknown, repeated, or unordered")
        selected = [by_id[x] for x in ids]
        scopes = tuple(tuple(chart["scope_indices"]) for chart in selected)
        require(scopes not in actual, "A minimum portfolio is duplicated")
        actual.append(scopes)
        sites, headers = sum(c["sites"] for c in selected), sum(c["headers"] for c in selected)
        same(family["cost_vector"], {"sites": sites, "headers": headers, "chart_count": len(selected)},
             "Wrong native portfolio cost vector")
        same(family["primary_cost"], sites + headers, "Wrong native portfolio primary cost")
        same(family["primary_cost"], search["minimum_price"], "Native portfolio is not minimum cost")
        links = [{"variable": name, "charts": [c["id"] for c in selected if name in c["scope"]]}
                 for name in model["names"] if sum(name in c["scope"] for c in selected) > 1]
        same(family["equality_links"], links, "A native identity link is omitted, invented, or weakened")
        witnesses = family["ablation_witnesses"]
        require(type(witnesses) is list and len(witnesses) == len(ids), "Ablation coverage is incomplete")
        for omitted, witness in zip(ids, witnesses):
            require(type(witness) is dict and type(witness.get("missing_demand")) is dict,
                    "Malformed ablation witness")
            demand = witness["missing_demand"]
            kind = demand.get("kind")
            require(kind in ("exclude_ghost", "show_coordinate"), "Unknown ablation demand")
            required = ["removed_chart", "missing_demand"]
            if kind == "show_coordinate":
                required += ["native_pair", "remaining_observed_coordinates"]
            fields(witness, required, "Ablation fields do not match its claim")
            same(witness["removed_chart"], omitted, "Ablation omitted or repeated a chart")
            require(demand in demands, "Ablation names a nonexistent demand")
            remaining = [c for c in selected if c["id"] != omitted]
            observed = sorted({i for c in remaining for i in c["scope_indices"]})
            if kind == "exclude_ghost":
                fields(demand, ("kind", "row"), "Malformed ghost demand")
                row = tuple(demand["row"])
                require(row in search["ghosts"], "Ablation's ghost is an admissible alternative")
                require(all(tuple(row[i] for i in c["scope_indices"]) in
                            {tuple(t) for t, mark in zip(c["tuples"], c["marks"]) if mark}
                            for c in remaining), "Ablation ghost is still excluded by another chart")
            else:
                fields(demand, ("kind", "variable"), "Malformed visibility demand")
                variable = model["names"].index(demand["variable"])
                require(variable not in observed, "Ablated native field is still directly observed")
                same(witness["remaining_observed_coordinates"], [model["names"][i] for i in observed],
                     "Ablation reports the wrong remaining field identities")
                pair = witness["native_pair"]
                require(type(pair) is list and len(pair) == 2 and all(type(row) is list for row in pair),
                        "Ablation has a malformed native pair")
                a, b = map(tuple, pair)
                require(a in model["alternatives"] and b in model["alternatives"] and a[variable] != b[variable]
                        and all(a[i] == b[i] for i in observed), "Ablation pair does not witness lost native identity")
    require(set(actual) == set(search["minimum_families"]) and len(actual) == len(search["minimum_families"]),
            "The certificate omits or invents a minimum native portfolio")


def verify_obstruction(model, search, value):
    if search["minimum_price"] is not None:
        same(value, None, "An adequate native family incorrectly reports an obstruction")
        return
    fields(value, ("surviving_ghost", "all_surviving_ghosts", "same_all_admissible_projections",
                   "least_width_exclusions", "repair_scope", "ambiguity"), "Malformed obstruction")
    same(value["all_surviving_ghosts"], [list(row) for row in search["surviving_ghosts"]],
         "Surviving ghost coverage is wrong")
    row = tuple(value["surviving_ghost"])
    require(row in search["surviving_ghosts"], "Obstruction tuple does not survive every allowed native chart")
    for chart in search["charts"]:
        require(project(model["alternatives"] | {row}, chart["scope"]) == chart["rows"],
                "Claimed indistinguishable native alternative extension differs in a chart")
    same(value["same_all_admissible_projections"], True, "Obstruction contradicts its projection witness")
    repairs = []
    n = len(model["names"])
    for width in range(model["max_scope"] + 1, n + 1):
        for scope in combinations(range(n), width):
            if tuple(row[i] for i in scope) not in project(model["alternatives"], scope):
                sites = prod(len(model["domains"][i]) for i in scope)
                repairs.append({"scope": [model["names"][i] for i in scope], "width": width,
                                "sites": sites, "headers": width, "primary_cost": sites + width})
        if repairs:
            break
    require(bool(repairs), "A full native scope cannot exclude the obstruction")
    same(value["least_width_exclusions"], repairs, "Missing, nonminimum, or false wider-scope exclusions")
    same(value["repair_scope"], "These scopes exclude this witness; resynthesis against every ghost is required before a native-family STOP.",
         "Wider-scope repair overstates its coverage")
    same(value["ambiguity"], "S and S union {ghost} have identical tables at every admissible native scope.",
         "Wrong information-loss statement")


def verify_lift(model, search, value):
    needed = search["minimum_price"] is None and model["allow_witness_ids"]
    if not needed:
        same(value, None, "Witness lift is absent from or additional to the frozen fallback policy")
        return
    rows = [row for row in model["universe"] if row in model["alternatives"]]
    ids = [f"w{i:03d}" for i in range(len(rows))]
    incidences = []
    for i, name in enumerate(model["names"]):
        keys = [(w, v) for w in ids for v in model["domains"][i]]
        native_by_id = dict(zip(ids, rows))
        incidences.append({"id": f"i{i:03d}", "variable": name,
                           "tuples": [list(key) for key in keys],
                           "marks": [int(native_by_id[w][i] == v) for w, v in keys],
                           "sites": len(keys),
                           "mark_meaning": "The same witness row has this native coordinate value."})
    expected = {"id": "common-witness", "witness_ids": ids,
                "decoded_key_audit": [{"id": w, "native_tuple": list(row)} for w, row in zip(ids, rows)],
                "incidences": incidences,
                "binding": "ONE common witness identifier must satisfy every selected incidence.",
                "drawing": "one coherent incidence board: rows are W, columns are (native variable, native value)",
                "cost_vector": {"incidence_sites": len(rows) * sum(map(len, model["domains"])),
                                "native_coordinate_headers": len(model["names"]),
                                "witness_header_registrations": len(model["names"]),
                                "witness_rows": len(ids), "witness_id_keys": len(ids),
                                "decoded_native_tuple_values": len(ids) * len(model["names"])},
                "minimality": "Universal fallback; no optimality among all graphics or witness encodings is claimed."}
    same(value, expected, "Witness incidence marks, row identities, tuple audit, cost, or binding contract is incorrect")


def verify_routes(model, source, certificate):
    same(certificate["native_step_edges"], [{"from": list(a), "to": list(b)} for a, b in model["edges"]],
         "Retained native-step evidence differs from the source")
    paths = certificate["variation_paths"]
    require(type(paths) is list, "Native path collection is malformed")
    if source["variation"]["kind"] == "valid_replacement":
        same(paths, [], "Native actual-step paths were invented for replacement semantics")
    else:
        targets = []
        for path in paths:
            fields(path, ("target", "step_indices", "rows"), "Malformed native path witness")
            target = tuple(path["target"])
            require(target in model["alternatives"] and target not in targets, "Native path target is unlicensed or repeated")
            targets.append(target)
            indices, rows = path["step_indices"], path["rows"]
            require(type(indices) is list and all(type(i) is int and 0 <= i < len(model["edges"]) for i in indices),
                    "Native path has an invalid step identity")
            require(type(rows) is list and len(rows) == len(indices) + 1 and all(type(row) is list for row in rows),
                    "Native path has a malformed vertex sequence")
            vertices = list(map(tuple, rows))
            require(vertices[0] == model["focus"] and vertices[-1] == target,
                    "Native route does not connect the fixed focus to its target")
            require(all((vertices[j], vertices[j + 1]) == model["edges"][edge] for j, edge in enumerate(indices)),
                    "Native route includes an unsupplied step")
        require(set(targets) == model["alternatives"], "A reachable alternative lacks route evidence")
    expected = {"kind": "retained_supplied_native_steps" if source["variation"]["kind"] == "native_steps" else "valid_replacement_law",
                "retained_step_records": len(model["edges"]),
                "native_endpoint_values": 2 * len(model["names"]) * len(model["edges"]),
                "focus_path_records": len(paths),
                "focus_path_step_references": sum(len(path["step_indices"]) for path in paths),
                "scope": "Endpoint incidence charts alone do not determine native-step permissions. Route construction reads these retained supplied step records; displayed route witnesses are generated on demand and priced separately."}
    same(certificate["route_evidence"], expected, "Wrong route evidence contract or retained-data price")


def cover_work(search):
    """Count the producer's declared pivot-state DAG; optimality uses subset enumeration."""
    masks = [chart["cover"] for chart in search["charts"]]
    count = len(search["ghosts"]) + len(search["visible"])
    full = (1 << count) - 1
    union = 0
    for mask in masks:
        union |= mask
    if union != full:
        return 0, 0
    options = [[j for j, mask in enumerate(masks) if mask >> i & 1] for i in range(count)]
    seen, pending, branches = {0}, [0], 0
    while pending:
        covered = pending.pop()
        if covered == full:
            continue
        choices = min((options[i] for i in range(count) if not (covered >> i & 1)), key=len)
        branches += len(choices)
        for j in choices:
            successor = covered | masks[j]
            if successor not in seen:
                seen.add(successor)
                pending.append(successor)
    return len(seen), branches


def verify_work(model, source, search, value):
    member_tests = coordinate_reads = 0
    for row in model["universe"]:
        for scope, allowed in model["constraints"]:
            member_tests += 1
            coordinate_reads += len(scope)
            if tuple(row[i] for i in scope) not in allowed:
                break
    n = len(model["names"])
    states, branches = cover_work(search)
    expected = {
        "native_constraint_membership_tests": member_tests,
        "native_constraint_coordinate_reads": coordinate_reads,
        "native_step_endpoint_checks": 2 * len(model["edges"]),
        "reachable_native_step_scans": sum(a in model["alternatives"] for a, _ in model["edges"]),
        "projection_row_visits": len(model["alternatives"]) * ((1 << n) - 1),
        "projection_coordinate_reads": len(model["alternatives"]) * (n * (1 << (n - 1)) if n else 0),
        "factor_partition_tests": sum(1 for _ in partitions(n)),
        "ghost_scope_membership_tests": len(search["ghosts"]) * len(search["charts"]),
        "cover_subproblems": states, "cover_branches": branches,
        "native_product_rows": len(model["universe"]), "legal_rows": len(model["legal"]),
        "alternative_rows": len(model["alternatives"]), "candidate_chart_scopes": len(search["charts"]),
        "candidate_chart_sites": sum(c["sites"] for c in search["charts"]),
        "native_constraint_input_rows": sum(len(c["allowed"]) for c in source["constraints"]),
        "accounting": "Named discovery-stage counts; not elapsed time, a complete CPU-operation count, or empirical human effort.",
    }
    same(value, expected, "Discovery stage counts or their accounting scope are incorrect")


def verify_family(source, certificate, check_all_pins=True):
    """Check mathematical claims, complete candidate coverage, and actual display readback."""
    analysis = reference(source)
    model, search = analysis["model"], analysis["chart_search"]
    names, domains = model["names"], model["domains"]
    expected_fields = ("schema", "method_freeze_sha256", "compiler_sha256", "source_sha256", "source",
                       "variable_order", "domains", "focus_row", "legal_rows", "alternative_rows",
                       "variation_kind", "editable", "locked", "variation_paths", "native_step_edges", "route_evidence",
                       "factorization", "charts", "ghost_rows", "demands", "families", "minimum_native_primary_cost",
                       "obstruction", "witness_lift", "display_choice", "display_tie_rule", "stopping", "physical_contract",
                       "work", "coverage")
    fields(certificate, expected_fields, "Certificate fields are incomplete or unsupported")
    same(certificate["schema"], SCHEMA, "Unknown certificate format")
    same(certificate["method_freeze_sha256"], FREEZE_SHA256, "Certificate changes the frozen design method")
    compiler_hash = certificate["compiler_sha256"]
    require(type(compiler_hash) is str and len(compiler_hash) == 64 and all(c in "0123456789abcdef" for c in compiler_hash),
            "Malformed compiler provenance digest")
    # This reads producer bytes solely to check provenance; it does not execute,
    # import, or borrow any of their mathematical definitions.
    producer_path = Path(__file__).resolve().with_name("family_synthesis.py")
    if producer_path.exists():
        same(compiler_hash, sha256(producer_path.read_bytes()).hexdigest(), "Certificate refers to different producer bytes")
    same(certificate["source_sha256"], canonical_digest(source), "Wrong native-source digest")
    same(certificate["source"], source, "Certificate changes the native brief")
    same(certificate["variable_order"], names, "Native field identities or order changed")
    same(certificate["domains"], list(map(list, domains)), "Native domains changed")
    same(certificate["focus_row"], list(model["focus"]), "The distinguished native focus changed")
    same(certificate["legal_rows"], ordered_rows(model, model["legal"]), "Constraint-legal assignments are incomplete or false")
    same(certificate["alternative_rows"], ordered_rows(model, model["alternatives"]), "The permitted alternative space is incomplete or false")
    same(certificate["variation_kind"], source["variation"]["kind"], "Variation semantics changed")
    same(certificate["editable"], [name for i, name in enumerate(names) if i in model["editable"]], "Editable fields changed")
    same(certificate["locked"], [name for i, name in enumerate(names) if i not in model["editable"]], "Locked fields changed")
    verify_routes(model, source, certificate)
    finest = analysis["finest_partition"]
    factors = {"finest_partition": [[names[i] for i in block] for block in finest],
               "factor_rows": [{"scope": [names[i] for i in block],
                                "rows": ordered_projection(model, block, model["alternatives"])} for block in finest],
               "valid_partitions": [[[names[i] for i in block] for block in partition]
                                    for partition in analysis["independent_partitions"]],
               "criterion": "S equals the product of its full block projections; their product cardinality equals |S|.",
               "unique_finest": True}
    same(certificate["factorization"], factors, "Product factorization, uniqueness, or partition coverage is wrong")
    charts = expected_charts(model, search)
    same(certificate["charts"], charts, "Chart coverage, native tuple keys, marks, prices, or semantics are wrong")
    same(certificate["ghost_rows"], [list(row) for row in search["ghosts"]], "Ghost coverage is incomplete or false")
    demands = ([{"kind": "exclude_ghost", "row": list(row)} for row in search["ghosts"]] +
               [{"kind": "show_coordinate", "variable": names[i]} for i in search["visible"]])
    same(certificate["demands"], demands, "Native family demands changed")
    same(certificate["minimum_native_primary_cost"], search["minimum_price"], "Wrong globally minimum native-family price")
    verify_families(model, search, certificate, charts, demands)
    verify_obstruction(model, search, certificate["obstruction"])
    verify_lift(model, search, certificate["witness_lift"])
    if certificate["families"]:
        choice = min(certificate["families"], key=lambda f: (f["cost_vector"]["chart_count"], f["chart_ids"]))["id"]
        status = "STOP_NATIVE"
    elif certificate["witness_lift"] is not None:
        choice, status = "common-witness", "STOP_WITNESS"
    else:
        choice, status = None, "NEEDS_RESOURCE"
    same(certificate["display_choice"], choice, "Displayed portfolio violates the declared tie rule")
    same(certificate["display_tie_rule"], "Among every retained minimum-primary-cost native family, display one with fewest charts, then lexicographic chart IDs; all primary ties remain certified.",
         "Display tie-breaking rule changed")
    stopping = {"status": status, "complete": choice is not None,
                "pin_context_count": prod(len(values) + 1 for values in domains),
                "purpose": "All coordinate-pin contexts, compatible native alternatives, native witnesses, coherent same-assignment transfer, and declared-variation edit evidence.",
                "argument": "Exact reconstruction covers every pin context; adding/removing pins preserves the invariant by induction on any finite update sequence. Native-step routes additionally use the retained supplied-step evidence, not endpoint membership alone." if choice is not None else
                            "An explicit nonalternative survives every allowed native chart; enlarge the resource or supply witness identities.",
                "no_actual_history_claim": True}
    same(certificate["stopping"], stopping, "STOP overstates or changes its proven purpose")
    physical = {"alphabet": ["blank", "marked"], "scope_limit": model["max_scope"],
                "primary_native_chart_cost": "number of binary relation sites plus native-coordinate header registrations",
                "composition": "Natural join on identical native-coordinate bindings; common-witness lift uses ONE witness ID.",
                "keys": "Native domain values and tuple positions are explicit; all key/label reads are separate from site inspection counts.",
                "witness_layout": "One incidence board; its native tuple key is decoded from its marked incidences.",
                "membership": "A chart tuple is marked iff it extends to an allowed alternative, not merely an arbitrary legal state.",
                "selection": "A separate selection marker retains the same native assignment; it does not change membership ink."}
    same(certificate["physical_contract"], physical, "Physical interpretation or common-binding rule changed")
    same(certificate["coverage"], "All nonempty native scopes up to the device limit and all minimum sites-plus-headers covers; witness lift is a complete separately priced fallback, not a universal cost optimum.",
         "Coverage statement differs from the proved search class")
    verify_work(model, source, search, certificate["work"])
    contexts_checked = readings_checked = 0
    if choice is not None:
        ids = [family["id"] for family in certificate["families"]] or ["common-witness"]
        contexts = list(pin_contexts(model)) if check_all_pins else [{}]
        for pins in contexts:
            expected = filter_rows(model, model["alternatives"], pins)
            contexts_checked += 1
            for family_id in ids:
                require(read_display(certificate, pins, family_id) == expected,
                        "Actual chart marks do not answer the native pin context")
                readings_checked += 1
        # A selected complete assignment must retain its exact identity across
        # all panes, regardless of the order in which those panes are inspected.
        for row in model["alternatives"]:
            pins = dict(zip(names, row))
            for family_id in ids:
                require(read_display(certificate, pins, family_id) == {row},
                        "Complete native selection loses its identity")
    return {"verified": True, "status": status, "alternatives": len(model["alternatives"]),
            "candidate_charts": len(charts), "minimum_families": len(certificate["families"]),
            "minimum_native_primary_cost": search["minimum_price"],
            "native_pin_contexts_checked": contexts_checked, "portfolio_pin_readings_checked": readings_checked,
            "independent_partition_candidates": sum(1 for _ in partitions(len(names))),
            "independent_weighted_subset_states": search["subsets_considered"],
            "native_route_witnesses_checked": len(certificate["variation_paths"]),
            "reader_scope": "Emitted tuple keys and membership marks, with native equality and ONE common witness; cached alternative rows are not reader inputs."}


def verify_edit_argument(source, certificate, start, target, argument):
    """Validate a one-off edit/path argument without calling the producer."""
    model = native_model(source)
    names, rows = model["names"], model["alternatives"]

    def native_row(value):
        fields(value, names, "Edit argument assignment has different native fields")
        row = tuple(value[name] for name in names)
        require(row in rows, "Edit argument uses a nonalternative")
        return row

    a, b = native_row(start), native_row(target)
    displayed = read_display(certificate)
    require(displayed == rows, "Edit argument did not start with a complete displayed alternative relation")
    require(type(argument) is dict and "reader_work" in argument, "Edit argument omits the cost of reading its starting family")
    same(argument["reader_work"], expected_reader_work(certificate), "Edit argument's display-readback price is incorrect")
    if source["variation"]["kind"] == "native_steps":
        fields(argument, ("kind", "possible", "path", "step_indices", "edge_scans", "reader_work", "scope"),
               "Malformed native-step argument")
        same(argument["kind"], "supplied_native_step_path", "Native step permissions were replaced by validity")
        adjacency = {}
        for index, (left, right) in enumerate(model["edges"]):
            adjacency.setdefault(left, []).append((right, index))
        reached, queue, scans = {a}, deque([a]), 0
        while queue and b not in reached:
            left = queue.popleft()
            for right, _ in adjacency.get(left, ()):
                scans += 1
                if right not in reached:
                    reached.add(right)
                    queue.append(right)
        possible = b in reached
        same(argument["possible"], possible, "Native argument claims the wrong reachability answer")
        same(argument["edge_scans"], scans, "Native path-search work count is incorrect")
        if not possible:
            same(argument["path"], [], "An impossible native route has fabricated vertices")
            same(argument["step_indices"], [], "An impossible native route has fabricated steps")
        else:
            require(type(argument["path"]) is list and type(argument["step_indices"]) is list,
                    "Native path sequence is malformed")
            path = [native_row(row) for row in argument["path"]]
            indices = argument["step_indices"]
            require(len(path) == len(indices) + 1 and path[0] == a and path[-1] == b,
                    "Native path does not have the requested endpoints")
            require(all(type(edge) is int and 0 <= edge < len(model["edges"])
                        and model["edges"][edge] == (path[j], path[j+1]) for j, edge in enumerate(indices)),
                    "Native path uses an unsupplied step")
        same(argument["scope"], "A route from this selected start to this target using supplied directed steps. Reachability from focus does not imply arbitrary reverse routes or pin-preserving routes.",
             "Native path argument overstates its scope")
        return {"verified": True, "kind": argument["kind"], "possible": possible,
                "native_steps_checked": len(argument["step_indices"])}

    fields(argument, ("kind", "possible", "tree", "patches", "path", "work", "reader_work", "scope"),
           "Malformed replacement argument")
    same(argument["kind"], "valid_replacement_atomic_argument", "Wrong replacement argument kind")
    same(argument["possible"], True, "Two permitted replacement alternatives must admit a replacement")
    order = [row for row in model["universe"] if row in rows]
    leaves, total_tests = [], 0

    def check_tree(tree, left, right):
        nonlocal total_tests
        require(type(tree) is dict, "Edit proof tree is not a record")
        if left == right:
            same(tree, {"kind": "identity", "row": list(left)}, "An identity edit is not an empty argument")
            return
        interior = [row for row in order if row != left and row != right
                    and all(row[i] in (left[i], right[i]) for i in range(len(names)))]
        if interior:
            fields(tree, ("kind", "from", "via", "to", "first", "second", "candidate_tests_to_find_split"),
                   "Malformed interval split")
            same(tree["kind"], "split", "A decomposable patch was labeled atomic")
            same(tree["from"], list(left), "Edit split changes its starting tuple")
            same(tree["to"], list(right), "Edit split changes its target tuple")
            middle = tuple(tree["via"])
            require(middle in interior, "Interval split uses an invalid or unchanged middle tuple")
            # The published constructor inspects displayed rows in their native
            # key order and chooses its first valid middle. Check that count too.
            same(middle, interior[0], "Interval split is inconsistent with its stated deterministic reader")
            tests = order.index(middle) + 1
            same(tree["candidate_tests_to_find_split"], tests, "Wrong interval-search work count")
            total_tests += tests
            check_tree(tree["first"], left, middle)
            check_tree(tree["second"], middle, right)
        else:
            changed = [i for i in range(len(names)) if left[i] != right[i]]
            expected = {"kind": "atomic_monotone_patch", "from": list(left), "to": list(right),
                        "changed_coordinates": [names[i] for i in changed],
                        "patch": {names[i]: right[i] for i in changed},
                        "all_alternative_rows_checked": len(order),
                        "proof": "No other allowed alternative takes, at each coordinate, either this patch's old or final value."}
            same(tree, expected, "Atomic patch data or indivisibility proof is false")
            leaves.append(tree)
            total_tests += len(order)

    check_tree(argument["tree"], a, b)
    same(argument["patches"], leaves, "Patch list differs from the checked proof tree")
    expected_path = [a] + [tuple(leaf["to"]) for leaf in leaves]
    same(argument["path"], [dict(zip(names, row)) for row in expected_path], "Atomic path does not compose the checked leaves")
    same(argument["work"], {"interval_candidate_tests": total_tests}, "Atomic argument construction work is incorrect")
    same(argument["scope"], "Constraint-valid monotone simultaneous patches; not an inferred native timeline or actual history.",
         "Atomic patches are mislabeled as temporal or historical evidence")
    for i in range(len(names)):
        changes = sum(left[i] != right[i] for left, right in zip(expected_path, expected_path[1:]))
        require(changes == int(a[i] != b[i]), "Atomic path changes a field more than once or misses a required change")
    return {"verified": True, "kind": argument["kind"], "possible": True,
            "atomic_patches_checked": len(leaves), "interval_candidate_tests": total_tests}


def load_json(path):
    def unique(items):
        result = {}
        for key, value in items:
            require(key not in result, "Duplicate JSON key: " + key)
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("certificate", type=Path)
    args = parser.parse_args()
    try:
        result = verify_family(load_json(args.source), load_json(args.certificate))
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, TypeError, KeyError, IndexError, OSError) as error:
        print("Family verification: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
