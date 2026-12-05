#!/usr/bin/env python3
"""Derive coherent incidence-chart families from finite native constraints.

The contract is METHOD-FREEZE.md, frozen before the independently selected
subject.  This module dispatches on no subject, constraint, or variable name.
All mathematics uses the Python standard library.  Rendering is a separate
mechanical interpretation of the emitted tuples, marks, and equality links.

CLI: python family_synthesis.py SOURCE.json CERTIFICATE.json
API: compile_source, read_family, transport_selection, plan_edits.
"""
from __future__ import annotations

import argparse
from collections import deque
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import json
from math import prod
from pathlib import Path
import sys


SCHEMA = "q128-03.constraint-family/1"
METHOD_FREEZE_SHA256 = "0adf095d65081a8ddc5a5c15b5d9ce120793a10d03b7320a24e445d1922b6fd9"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def exact_keys(value, keys, message):
    require(type(value) is dict and set(value) == set(keys), message)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return sha256(canonical(value).encode("utf-8")).hexdigest()


def assignment_row(value, names, domains, label="assignment"):
    exact_keys(value, names, label + " must bind every native variable exactly once")
    row = tuple(value[name] for name in names)
    require(all(type(v) is str and v in domain for v, domain in zip(row, domains)),
            label + " has a value outside its native domain")
    return row


def assignment(row, names):
    return dict(zip(names, row))


def projection(row, scope):
    return tuple(row[i] for i in scope)


def validate_source(source):
    exact_keys(source, ("name", "variables", "constraints", "focus", "variation", "device"),
               "Source fields must be exactly name, variables, constraints, focus, variation, device")
    require(type(source["name"]) is str, "Source name must be a descriptive string")
    require(type(source["variables"]) is list, "variables must be an ordered list")
    names, domains = [], []
    for variable in source["variables"]:
        exact_keys(variable, ("name", "values"), "A variable needs exactly name and values")
        name, values = variable["name"], variable["values"]
        require(type(name) is str and name not in names, "Native variable names must be distinct strings")
        require(type(values) is list and bool(values) and all(type(v) is str for v in values)
                and len(set(values)) == len(values), "Native domains must be nonempty lists of distinct strings")
        names.append(name)
        domains.append(tuple(values))
    require(type(source["constraints"]) is list, "constraints must be a list")
    constraints = []
    for record in source["constraints"]:
        exact_keys(record, ("name", "scope", "allowed"), "A constraint needs exactly name, scope, allowed")
        require(type(record["name"]) is str, "Constraint name must be a string")
        scope = record["scope"]
        require(type(scope) is list and all(type(n) is str and n in names for n in scope)
                and len(set(scope)) == len(scope), "Constraint scopes must list distinct declared variables")
        indices = tuple(names.index(n) for n in scope)
        require(type(record["allowed"]) is list, "Allowed tuples must be listed")
        allowed = set()
        for row in record["allowed"]:
            require(type(row) is list and len(row) == len(indices)
                    and all(type(v) is str and v in domains[i] for v, i in zip(row, indices)),
                    "Constraint tuple has the wrong arity or a nonnative value")
            allowed.add(tuple(row))
        constraints.append((indices, allowed))
    focus = assignment_row(source["focus"], names, domains, "focus")
    variation = source["variation"]
    require(type(variation) is dict and variation.get("kind") in ("valid_replacement", "native_steps"),
            "Variation must declare valid_replacement or native_steps")
    expected = ("kind", "editable") if variation["kind"] == "valid_replacement" else ("kind", "editable", "steps")
    exact_keys(variation, expected, "Variation has missing or unsupported fields")
    editable = variation["editable"]
    require(type(editable) is list and all(type(n) is str and n in names for n in editable)
            and len(set(editable)) == len(editable), "editable must list distinct native variables")
    edits = tuple(i for i, name in enumerate(names) if name in editable)
    locked = tuple(i for i in range(len(names)) if i not in edits)
    steps = []
    if variation["kind"] == "native_steps":
        require(type(variation["steps"]) is list, "Native steps must be a list")
        for record in variation["steps"]:
            exact_keys(record, ("from", "to"), "A native step needs exactly from and to")
            a = assignment_row(record["from"], names, domains, "step source")
            b = assignment_row(record["to"], names, domains, "step target")
            require(all(a[i] == b[i] for i in locked), "A supplied step changes a noneditable variable")
            steps.append((a, b))
    exact_keys(source["device"], ("max_scope", "allow_witness_ids"), "Device needs exactly max_scope and allow_witness_ids")
    require(type(source["device"]["max_scope"]) is int and source["device"]["max_scope"] > 0,
            "max_scope must be a positive integer")
    require(type(source["device"]["allow_witness_ids"]) is bool, "allow_witness_ids must be Boolean")
    return names, domains, constraints, focus, edits, locked, steps


def derive_native(source, validated, work):
    names, domains, constraints, focus, edits, locked, steps = validated
    universe = list(product(*domains))
    legal = []
    for row in universe:
        good = True
        for scope, allowed in constraints:
            work["native_constraint_membership_tests"] += 1
            work["native_constraint_coordinate_reads"] += len(scope)
            if projection(row, scope) not in allowed:
                good = False
                break
        if good:
            legal.append(row)
    legal_set = set(legal)
    require(focus in legal_set, "The distinguished focus violates a native constraint")
    for a, b in steps:
        work["native_step_endpoint_checks"] += 2
        require(a in legal_set and b in legal_set, "A supplied native step has an illegal endpoint")
    paths = {}
    if source["variation"]["kind"] == "valid_replacement":
        alternatives = [row for row in legal if all(row[i] == focus[i] for i in locked)]
    else:
        adjacency = {}
        for index, (a, b) in enumerate(steps):
            adjacency.setdefault(a, []).append((b, index))
        paths[focus] = ([], [focus])
        queue = deque([focus])
        while queue:
            a = queue.popleft()
            for b, edge in adjacency.get(a, ()):
                work["reachable_native_step_scans"] += 1
                if b not in paths:
                    indices, vertices = paths[a]
                    paths[b] = (indices + [edge], vertices + [b])
                    queue.append(b)
        alternatives = [row for row in universe if row in paths]
    path_records = [{"target": list(row), "step_indices": paths[row][0],
                     "rows": [list(r) for r in paths[row][1]]} for row in alternatives] if paths else []
    return universe, legal, alternatives, path_records


def set_partitions(n):
    """Each partition once; blocks and entries follow native-coordinate order."""
    def visit(next_index, blocks):
        if next_index == n:
            yield tuple(tuple(block) for block in blocks)
            return
        for position in range(len(blocks)):
            blocks[position].append(next_index)
            yield from visit(next_index + 1, blocks)
            blocks[position].pop()
        blocks.append([next_index])
        yield from visit(next_index + 1, blocks)
        blocks.pop()
    yield from visit(0, [])


def derive_factors(names, alternatives, projection_cache, work):
    valid = []
    for partition in set_partitions(len(names)):
        work["factor_partition_tests"] += 1
        sizes = [len(projection_cache[block]) for block in partition]
        # S is a subset of the Cartesian product of these full projections.
        # Because the scopes partition all coordinates, equal cardinalities are
        # exactly equality of relations, not a pairwise-independence heuristic.
        if prod(sizes) == len(alternatives):
            valid.append(partition)
    greatest = max(map(len, valid))
    finest = [partition for partition in valid if len(partition) == greatest]
    require(len(finest) == 1, "The nonempty relation did not have a unique finest product partition")
    partition = finest[0]
    index = {name: i for i, name in enumerate(names)}
    return {"finest_partition": [[names[i] for i in block] for block in partition],
            "factor_rows": [{"scope": [names[i] for i in block],
                             "rows": [list(row) for row in projection_cache[block]]}
                            for block in partition],
            "valid_partitions": [[[names[i] for i in block] for block in p] for p in valid],
            "criterion": "S equals the product of its full block projections; their product cardinality equals |S|.",
            "unique_finest": True}


def exact_minimum_covers(cover_masks, prices, demand_count, work):
    full = (1 << demand_count) - 1
    union = 0
    for mask in cover_masks:
        union |= mask
    if union != full:
        return None, [], [i for i in range(demand_count) if not (union >> i & 1)]
    options = [[j for j, mask in enumerate(cover_masks) if mask >> i & 1]
               for i in range(demand_count)]

    @lru_cache(None)
    def solve(covered):
        work["cover_subproblems"] += 1
        if covered == full:
            return 0, ((),)
        choices = min((options[i] for i in range(demand_count) if not (covered >> i & 1)), key=len)
        best, answers = None, set()
        for candidate in choices:
            work["cover_branches"] += 1
            cost, tails = solve(covered | cover_masks[candidate])
            total = prices[candidate] + cost
            if best is None or total < best:
                best, answers = total, set()
            if total == best:
                answers.update(tuple(sorted((candidate,) + tail)) for tail in tails)
        return best, tuple(sorted(answers))

    optimum, families = solve(0)
    return optimum, list(families), []


def native_charts(names, domains, alternatives, universe, projection_cache, max_scope, work):
    native_set = set(alternatives)
    ghosts = [row for row in universe if row not in native_set]
    visible = [i for i in range(len(names)) if len({row[i] for row in alternatives}) > 1]
    demands = ([{"kind": "exclude_ghost", "row": list(row)} for row in ghosts]
               + [{"kind": "show_coordinate", "variable": names[i]} for i in visible])
    charts, covers = [], []
    for width in range(1, min(max_scope, len(names)) + 1):
        for scope in combinations(range(len(names)), width):
            tuples = list(product(*(domains[i] for i in scope)))
            projected = set(projection_cache[scope])
            marks = [int(row in projected) for row in tuples]
            excluded = []
            for g, row in enumerate(ghosts):
                work["ghost_scope_membership_tests"] += 1
                if projection(row, scope) not in projected:
                    excluded.append(g)
            shown = [i for i in visible if i in scope]
            covered = excluded + [len(ghosts) + visible.index(i) for i in shown]
            mask = sum(1 << i for i in covered)
            chart = {"id": f"c{len(charts):03d}", "scope": [names[i] for i in scope],
                     "scope_indices": list(scope), "tuples": [list(row) for row in tuples], "marks": marks,
                     "sites": len(tuples), "headers": len(scope), "primary_cost": len(tuples) + len(scope),
                     "marked_tuple_count": len(projected), "excluded_ghost_indices": excluded,
                     "visible_coordinates": [names[i] for i in shown],
                     "mark_meaning": "This native tuple extends to at least one allowed alternative.",
                     "drawing": "grid" if width == 2 else "lexicographic_tuple_list"}
            charts.append(chart)
            covers.append(mask)
    minimum, bases, uncovered = exact_minimum_covers(covers, [c["primary_cost"] for c in charts], len(demands), work)
    families = []
    for basis in bases:
        ablations = []
        for omitted in basis:
            remaining = 0
            for index in basis:
                if index != omitted:
                    remaining |= covers[index]
            missing = [i for i in range(len(demands)) if not (remaining >> i & 1)]
            require(bool(missing), "A minimum positive-cost family has a redundant chart")
            # Prefer the stronger complete-tuple legality witness when available.
            witness = demands[missing[0]]
            ablation = {"removed_chart": charts[omitted]["id"], "missing_demand": deepcopy(witness)}
            if witness["kind"] == "show_coordinate":
                variable = names.index(witness["variable"])
                observed = sorted({i for index in basis if index != omitted
                                   for i in charts[index]["scope_indices"]})
                pair = next(((a, b) for a, b in combinations(alternatives, 2)
                             if a[variable] != b[variable] and projection(a, observed) == projection(b, observed)), None)
                require(pair is not None, "A lost visibility demand lacks an indistinguishable native pair")
                ablation["native_pair"] = [list(row) for row in pair]
                ablation["remaining_observed_coordinates"] = [names[i] for i in observed]
            ablations.append(ablation)
        selected = [charts[i] for i in basis]
        sites, headers = sum(c["sites"] for c in selected), sum(c["headers"] for c in selected)
        families.append({"id": f"f{len(families):03d}", "chart_ids": [c["id"] for c in selected],
                         "cost_vector": {"sites": sites, "headers": headers, "chart_count": len(selected)},
                         "primary_cost": sites + headers, "ablation_witnesses": ablations,
                         "equality_links": [{"variable": name, "charts": [c["id"] for c in selected if name in c["scope"]]}
                                            for name in names if sum(name in c["scope"] for c in selected) > 1]})
    obstruction = None
    if not families:
        indices = [i for i in uncovered if i < len(ghosts)]
        require(bool(indices), "A failed positive-width family must have a surviving ghost")
        ghost = ghosts[indices[0]]
        repairs = []
        for width in range(max_scope + 1, len(names) + 1):
            for scope in combinations(range(len(names)), width):
                if projection(ghost, scope) not in set(projection_cache[scope]):
                    sites = prod(len(domains[i]) for i in scope)
                    repairs.append({"scope": [names[i] for i in scope], "width": width,
                                    "sites": sites, "headers": width, "primary_cost": sites + width})
            if repairs:
                break
        require(bool(repairs), "Full native scope failed to exclude a nonalternative")
        obstruction = {"surviving_ghost": list(ghost), "all_surviving_ghosts": [list(ghosts[i]) for i in indices],
                       "same_all_admissible_projections": True, "least_width_exclusions": repairs,
                       "repair_scope": "These scopes exclude this witness; resynthesis against every ghost is required before a native-family STOP.",
                       "ambiguity": "S and S union {ghost} have identical tables at every admissible native scope."}
    return charts, ghosts, demands, families, minimum, obstruction


def witness_lift(names, domains, alternatives):
    ids = [f"w{i:03d}" for i in range(len(alternatives))]
    incidences = []
    for i, name in enumerate(names):
        tuples = [(w, value) for w in ids for value in domains[i]]
        marks = [int(alternatives[ids.index(w)][i] == value) for w, value in tuples]
        incidences.append({"id": f"i{i:03d}", "variable": name,
                           "tuples": [list(t) for t in tuples], "marks": marks,
                           "sites": len(tuples), "mark_meaning": "The same witness row has this native coordinate value."})
    return {"id": "common-witness", "witness_ids": ids,
            "decoded_key_audit": [{"id": w, "native_tuple": list(row)} for w, row in zip(ids, alternatives)],
            "incidences": incidences,
            "binding": "ONE common witness identifier must satisfy every selected incidence.",
            "drawing": "one coherent incidence board: rows are W, columns are (native variable, native value)",
            "cost_vector": {"incidence_sites": len(alternatives) * sum(map(len, domains)),
                            "native_coordinate_headers": len(names), "witness_header_registrations": len(names),
                            "witness_rows": len(ids), "witness_id_keys": len(ids),
                            "decoded_native_tuple_values": len(ids) * len(names)},
            "minimality": "Universal fallback; no optimality among all graphics or witness encodings is claimed."}


def _reader_data(certificate, family_id):
    require(certificate.get("schema") == SCHEMA, "Unknown certificate schema")
    names, domains = certificate["variable_order"], certificate["domains"]
    families = certificate["families"]
    if family_id is None:
        family_id = certificate["display_choice"]
    if family_id == "common-witness":
        require(certificate.get("witness_lift") is not None, "No common-witness board is available")
        return names, domains, None, certificate["witness_lift"]
    matches = [f for f in families if f["id"] == family_id]
    require(len(matches) == 1, "No complete native chart family with that identifier")
    by_id = {c["id"]: c for c in certificate["charts"]}
    return names, domains, [by_id[c] for c in matches[0]["chart_ids"]], None


def _pins(pins, names, domains):
    pins = {} if pins is None else pins
    require(type(pins) is dict and all(name in names for name in pins), "Pins must name native variables")
    require(all(type(value) is str and value in domains[names.index(name)] for name, value in pins.items()),
            "A pin uses a value outside its native domain")
    return [(names.index(name), value) for name, value in pins.items()]


def read_family(certificate, pins=None, family_id=None):
    """Read ONLY emitted display tables and keys, never cached S or constraints.

    All membership marks are inspected once.  Subsequent set membership and
    comparisons are separately counted computational work, not free hidden
    source access.  The protocol enumerates every completion compatible with
    the pins.  Removing a pin simply reruns this same finite protocol.
    """
    names, domains, charts, lift = _reader_data(certificate, family_id)
    pin_pairs = _pins(pins, names, domains)
    work = {"site_inspections": 0, "scope_header_reads": 0, "native_value_key_reads": 0,
            "join_membership_tests": 0, "pin_comparisons": 0, "candidate_native_rows": 0,
            "witness_id_comparisons": 0, "decoded_native_values_written": 0}
    rows, bindings = [], []
    if lift is not None:
        by_coordinate = {}
        work["native_value_key_reads"] = sum(map(len, domains))
        work["scope_header_reads"] = len(names)
        for incidence in lift["incidences"]:
            require(len(incidence["tuples"]) == len(incidence["marks"]), "Incidence keys and marks differ in length")
            values = {}
            for (w, value), mark in zip(incidence["tuples"], incidence["marks"]):
                require(mark in (0, 1) and type(mark) is int, "A physical site must be zero or one")
                work["site_inspections"] += 1
                if mark:
                    values.setdefault(w, []).append(value)
            by_coordinate[incidence["variable"]] = values
        require(set(by_coordinate) == set(names), "Witness incidences omit a native coordinate")
        for w in lift["witness_ids"]:
            values = []
            for name in names:
                work["witness_id_comparisons"] += 1
                choices = by_coordinate[name].get(w, [])
                require(len(choices) == 1, "Witness incidence does not decode one native value")
                values.append(choices[0])
            row = tuple(values)
            work["candidate_native_rows"] += 1
            fits = True
            for i, value in pin_pairs:
                work["pin_comparisons"] += 1
                if row[i] != value:
                    fits = False
                    break
            if fits:
                rows.append(row)
                bindings.append({"witness_id": w, "native_tuple": list(row)})
    else:
        tables = []
        used_variables = set()
        for chart in charts:
            require(len(chart["tuples"]) == len(chart["marks"]), "Chart keys and marks differ in length")
            scope = tuple(names.index(name) for name in chart["scope"])
            allowed = set()
            work["scope_header_reads"] += len(scope)
            used_variables.update(scope)
            for row, mark in zip(chart["tuples"], chart["marks"]):
                require(mark in (0, 1) and type(mark) is int, "A physical site must be zero or one")
                work["site_inspections"] += 1
                if mark:
                    allowed.add(tuple(row))
            tables.append((scope, allowed))
        work["native_value_key_reads"] = sum(len(domains[i]) for i in used_variables)
        for row in product(*domains):
            work["candidate_native_rows"] += 1
            fits = True
            for i, value in pin_pairs:
                work["pin_comparisons"] += 1
                if row[i] != value:
                    fits = False
                    break
            if not fits:
                continue
            for scope, allowed in tables:
                work["join_membership_tests"] += 1
                if projection(row, scope) not in allowed:
                    fits = False
                    break
            if fits:
                rows.append(row)
    work["decoded_native_values_written"] = len(rows) * len(names)
    return {"rows": [list(row) for row in rows], "assignments": [assignment(row, names) for row in rows],
            "witness_bindings": bindings, "work": work,
            "data_used": "Only displayed native-domain keys, chart incidence marks, and common witness identities; no saved alternative list or native membership oracle."}


def transport_selection(certificate, pins=None, selected_assignments=None, chart_selection=None, family_id=None):
    """Filter one retained relation of full native assignments; never multiply marginals."""
    result = read_family(certificate, pins, family_id)
    names, domains, charts, lift = _reader_data(certificate, family_id)
    rows = [tuple(row) for row in result["rows"]]
    trace = [{"stage": "read_complete_family_with_pins", "assignments": len(rows)}]
    if selected_assignments is not None:
        require(type(selected_assignments) is list, "Retained assignments must be a list")
        retained = {assignment_row(a, names, domains, "retained selection") for a in selected_assignments}
        rows = [row for row in rows if row in retained]
        trace.append({"stage": "intersect_retained_joint_bindings", "assignments": len(rows)})
    if chart_selection is not None:
        selections = chart_selection if type(chart_selection) is list else [chart_selection]
        for selection in selections:
            require(type(selection) is dict, "Each chart selection must be a record")
            if set(selection) == {"witness_ids"}:
                require(lift is not None, "Witness selection needs the common-witness board")
                chosen = selection["witness_ids"]
                require(type(chosen) is list and all(w in lift["witness_ids"] for w in chosen), "Unknown witness identity")
                decoded = {tuple(b["native_tuple"]) for b in result["witness_bindings"] if b["witness_id"] in chosen}
                rows = [row for row in rows if row in decoded]
            else:
                exact_keys(selection, ("chart_id", "tuples"), "A chart selection needs chart_id and tuples")
                require(charts is not None, "Native chart selection is not active on the witness board")
                match = [chart for chart in charts if chart["id"] == selection["chart_id"]]
                require(len(match) == 1, "Selection refers to an undisplayed chart")
                chart = match[0]
                marked = {tuple(t) for t, mark in zip(chart["tuples"], chart["marks"]) if mark}
                require(type(selection["tuples"]) is list and all(type(t) is list for t in selection["tuples"]),
                        "Selected tuples must be listed")
                chosen = {tuple(t) for t in selection["tuples"]}
                require(chosen <= marked, "A selected native chart tuple is not marked")
                scope = tuple(names.index(name) for name in chart["scope"])
                rows = [row for row in rows if projection(row, scope) in chosen]
            trace.append({"stage": "filter_same_native_assignment_by_chart_selection", "assignments": len(rows)})
    destination = {}
    if charts is not None:
        for chart in charts:
            scope = tuple(names.index(name) for name in chart["scope"])
            present = {projection(row, scope) for row in rows}
            destination[chart["id"]] = [t for t in chart["tuples"] if tuple(t) in present]
    return {"rows": [list(row) for row in rows], "assignments": [assignment(row, names) for row in rows],
            "destination_chart_tuples": destination, "trace": trace, "reader_work": result["work"],
            "binding_rule": "Every destination tuple is evaluated on the SAME retained full native assignments."}


def plan_edits(certificate, a, b, family_id=None):
    """Derive an argument from the read family, respecting the variation law."""
    names, domains = certificate["variable_order"], certificate["domains"]
    start, target = assignment_row(a, names, domains), assignment_row(b, names, domains)
    reading = read_family(certificate, family_id=family_id)
    rows = [tuple(row) for row in reading["rows"]]
    require(start in rows and target in rows, "An edit endpoint is not an allowed alternative")
    if certificate["variation_kind"] == "native_steps":
        edges = [(tuple(e["from"]), tuple(e["to"])) for e in certificate["native_step_edges"]]
        adjacency = {}
        for i, (x, y) in enumerate(edges):
            adjacency.setdefault(x, []).append((y, i))
        paths = {start: ([], [start])}
        queue = deque([start])
        scans = 0
        while queue and target not in paths:
            x = queue.popleft()
            for y, i in adjacency.get(x, ()):
                scans += 1
                if y not in paths:
                    old_edges, old_rows = paths[x]
                    paths[y] = (old_edges + [i], old_rows + [y])
                    queue.append(y)
        possible = target in paths
        return {"kind": "supplied_native_step_path", "possible": possible,
                "path": [assignment(row, names) for row in paths[target][1]] if possible else [],
                "step_indices": paths[target][0] if possible else [], "edge_scans": scans,
                "reader_work": reading["work"],
                "scope": "A route from this selected start to this target using supplied directed steps. Reachability from focus does not imply arbitrary reverse routes or pin-preserving routes."}
    work = {"interval_candidate_tests": 0}
    leaves = []

    def split(left, right):
        differing = [i for i in range(len(names)) if left[i] != right[i]]
        if not differing:
            return {"kind": "identity", "row": list(left)}
        middle = None
        examined = 0
        for row in rows:
            work["interval_candidate_tests"] += 1
            examined += 1
            if row != left and row != right and all(row[i] in (left[i], right[i]) for i in range(len(names))):
                middle = row
                break
        if middle is not None:
            return {"kind": "split", "from": list(left), "via": list(middle), "to": list(right),
                    "first": split(left, middle), "second": split(middle, right),
                    "candidate_tests_to_find_split": examined}
        leaf = {"kind": "atomic_monotone_patch", "from": list(left), "to": list(right),
                "changed_coordinates": [names[i] for i in differing],
                "patch": {names[i]: right[i] for i in differing},
                "all_alternative_rows_checked": examined,
                "proof": "No other allowed alternative takes, at each coordinate, either this patch's old or final value."}
        leaves.append(leaf)
        return leaf

    tree = split(start, target)
    path = [start] + [tuple(leaf["to"]) for leaf in leaves]
    return {"kind": "valid_replacement_atomic_argument", "possible": True, "tree": tree,
            "patches": leaves, "path": [assignment(row, names) for row in path],
            "work": work, "reader_work": reading["work"],
            "scope": "Constraint-valid monotone simultaneous patches; not an inferred native timeline or actual history."}


def compile_source(source):
    validated = validate_source(source)
    names, domains, constraints, focus, editable, locked, steps = validated
    work = {"native_constraint_membership_tests": 0, "native_constraint_coordinate_reads": 0,
            "native_step_endpoint_checks": 0, "reachable_native_step_scans": 0,
            "projection_row_visits": 0, "projection_coordinate_reads": 0,
            "factor_partition_tests": 0, "ghost_scope_membership_tests": 0,
            "cover_subproblems": 0, "cover_branches": 0}
    universe, legal, alternatives, paths = derive_native(source, validated, work)
    projection_cache = {}
    for width in range(1, len(names) + 1):
        for scope in combinations(range(len(names)), width):
            projected = set()
            for row in alternatives:
                work["projection_row_visits"] += 1
                work["projection_coordinate_reads"] += width
                projected.add(projection(row, scope))
            projection_cache[scope] = [row for row in product(*(domains[i] for i in scope)) if row in projected]
    factors = derive_factors(names, alternatives, projection_cache, work)
    charts, ghosts, demands, families, minimum, obstruction = native_charts(
        names, domains, alternatives, universe, projection_cache, source["device"]["max_scope"], work)
    lift = witness_lift(names, domains, alternatives) if not families and source["device"]["allow_witness_ids"] else None
    display_family = min(families, key=lambda family: (family["cost_vector"]["chart_count"], family["chart_ids"])) if families else None
    chosen = display_family["id"] if display_family else "common-witness" if lift else None
    status = "STOP_NATIVE" if families else "STOP_WITNESS" if lift else "NEEDS_RESOURCE"
    certificate = {
        "schema": SCHEMA, "method_freeze_sha256": METHOD_FREEZE_SHA256,
        "compiler_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "source_sha256": digest(source), "source": deepcopy(source),
        "variable_order": names, "domains": [list(values) for values in domains], "focus_row": list(focus),
        "legal_rows": [list(row) for row in legal], "alternative_rows": [list(row) for row in alternatives],
        "variation_kind": source["variation"]["kind"], "editable": [names[i] for i in editable],
        "locked": [names[i] for i in locked], "variation_paths": paths,
        "native_step_edges": [{"from": list(a), "to": list(b)} for a, b in steps],
        "route_evidence": {"kind": "retained_supplied_native_steps" if source["variation"]["kind"] == "native_steps" else "valid_replacement_law",
                           "retained_step_records": len(steps), "native_endpoint_values": 2 * len(names) * len(steps),
                           "focus_path_records": len(paths), "focus_path_step_references": sum(len(path["step_indices"]) for path in paths),
                           "scope": "Endpoint incidence charts alone do not determine native-step permissions. Route construction reads these retained supplied step records; displayed route witnesses are generated on demand and priced separately."},
        "factorization": factors, "charts": charts, "ghost_rows": [list(row) for row in ghosts],
        "demands": demands, "families": families, "minimum_native_primary_cost": minimum,
        "obstruction": obstruction, "witness_lift": lift, "display_choice": chosen,
        "display_tie_rule": "Among every retained minimum-primary-cost native family, display one with fewest charts, then lexicographic chart IDs; all primary ties remain certified.",
        "stopping": {"status": status, "complete": chosen is not None,
                     "pin_context_count": prod(len(values) + 1 for values in domains),
                     "purpose": "All coordinate-pin contexts, compatible native alternatives, native witnesses, coherent same-assignment transfer, and declared-variation edit evidence.",
                     "argument": "Exact reconstruction covers every pin context; adding/removing pins preserves the invariant by induction on any finite update sequence. Native-step routes additionally use the retained supplied-step evidence, not endpoint membership alone." if chosen else
                                 "An explicit nonalternative survives every allowed native chart; enlarge the resource or supply witness identities.",
                     "no_actual_history_claim": True},
        "physical_contract": {"alphabet": ["blank", "marked"],
                              "scope_limit": source["device"]["max_scope"],
                              "primary_native_chart_cost": "number of binary relation sites plus native-coordinate header registrations",
                              "composition": "Natural join on identical native-coordinate bindings; common-witness lift uses ONE witness ID.",
                              "keys": "Native domain values and tuple positions are explicit; all key/label reads are separate from site inspection counts.",
                              "witness_layout": "One incidence board; its native tuple key is decoded from its marked incidences.",
                              "membership": "A chart tuple is marked iff it extends to an allowed alternative, not merely an arbitrary legal state.",
                              "selection": "A separate selection marker retains the same native assignment; it does not change membership ink."},
        "work": {**work, "native_product_rows": len(universe), "legal_rows": len(legal),
                 "alternative_rows": len(alternatives), "candidate_chart_scopes": len(charts),
                 "candidate_chart_sites": sum(c["sites"] for c in charts),
                 "native_constraint_input_rows": sum(len(c["allowed"]) for c in source["constraints"]),
                 "accounting": "Named discovery-stage counts; not elapsed time, a complete CPU-operation count, or empirical human effort."},
        "coverage": "All nonempty native scopes up to the device limit and all minimum sites-plus-headers covers; witness lift is a complete separately priced fallback, not a universal cost optimum."
    }
    if chosen:
        expected = set(alternatives)
        for family in families:
            require({tuple(row) for row in read_family(certificate, family_id=family["id"])["rows"]} == expected,
                    "Minimum family does not reconstruct the native alternative relation")
        if lift:
            require({tuple(row) for row in read_family(certificate)["rows"]} == expected,
                    "Witness incidence board does not reconstruct the native alternatives")
    return certificate


def load_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "Duplicate JSON field: " + key)
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        require(args.source.resolve() != args.output.resolve(), "Source and certificate paths must differ")
        certificate = compile_source(load_json(args.source))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(certificate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"written": str(args.output), "status": certificate["stopping"]["status"],
                          "legal_rows": len(certificate["legal_rows"]), "alternatives": len(certificate["alternative_rows"]),
                          "minimum_families": len(certificate["families"]),
                          "minimum_native_primary_cost": certificate["minimum_native_primary_cost"]}))
        return 0
    except (ValueError, TypeError, KeyError, IndexError, OSError) as error:
        print("Family synthesis: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
