#!/usr/bin/env python3
"""Independent exact checker for the Q196 revision-2 static comparison.

No producer, native adapter, or finite-relations helper is imported. Staffing
decisions use injective client-to-worker assignments; telemetry decisions use
GF(2) Gaussian elimination. Observation plans are checked against independent
depth-bounded decision-tree feasibility on correlated installation worlds.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import itertools as it
import json
import math
from functools import lru_cache
from pathlib import Path


ROOT = Path(__file__).resolve().parent
CASES = ["transfer", "redescribed", "worker_unavailable", "willow_response_01", "willow_response_10"]


class Invalid(ValueError):
    pass


def demand(condition, message):
    if not condition:
        raise Invalid(message)


def indices(mask, n):
    return tuple(j for j in range(n) if mask & (1 << j))


def members(mask, names):
    return [names[j] for j in indices(mask, len(names))]


def immutable(value):
    if isinstance(value, list):
        return tuple(immutable(x) for x in value)
    if isinstance(value, dict):
        return tuple(sorted((k, immutable(v)) for k, v in value.items()))
    return value


def gf2_rank(matrix, width):
    """Exact row elimination; no counting of receiver ambiguity fibres."""
    rows = [sum((int(x) & 1) << j for j, x in enumerate(row)) for row in matrix]
    pivot = 0
    for col in range(width):
        found = next((i for i in range(pivot, len(rows)) if rows[i] & (1 << col)), None)
        if found is None:
            continue
        rows[pivot], rows[found] = rows[found], rows[pivot]
        for j in range(len(rows)):
            if j != pivot and rows[j] & (1 << col):
                rows[j] ^= rows[pivot]
        pivot += 1
    return pivot


def matrix_times(matrix, values):
    return tuple(sum(a * b for a, b in zip(row, values)) % 2 for row in matrix)


def native_matrix(source):
    demand(source["field"] == 2, "Checker requires exact binary-field telemetry")
    channels = source["channels"]
    outputs = list(source["received_equations"])
    demand(len(set(channels)) == len(channels), "Duplicate native channel name")
    demand(all(set(term) <= set(channels) for term in source["received_equations"].values()),
           "Equation mentions an unknown channel")
    matrix = [[source["received_equations"][out].count(c) % 2 for c in channels] for out in outputs]
    return channels, outputs, matrix


def staffing_check(source, record):
    clients, workers, idle = source["clients"], source["workers"], source["idle_label"]
    n = len(clients)
    demand(len(set(clients)) == n and len(set(workers)) == len(workers), "Duplicate staffing role")
    demand(idle not in clients, "Idle label is a client name")
    demand(set(source["eligibility"]) == set(workers), "Eligibility worker set differs")
    demand(all(set(v) <= set(clients) for v in source["eligibility"].values()), "Unknown eligible client")
    eligibility = {w: set(source["eligibility"][w]) for w in workers}

    # Enumerate matchings by chosen client subsets and injective worker choices,
    # rather than by products of worker labels used by the producer.
    expected = set()
    feasible = set()
    for q in range(1 << n):
        requested = members(q, clients)
        success = False
        if len(requested) <= len(workers):
            for selected_workers in it.permutations(workers, len(requested)):
                if all(c in eligibility[w] for c, w in zip(requested, selected_workers)):
                    assignment = dict.fromkeys(workers, idle)
                    assignment.update({w: c for c, w in zip(requested, selected_workers)})
                    expected.add(tuple(assignment[w] for w in workers))
                    success = True
        if success:
            feasible.add(q)
    configurations = record["configurations"]
    actual = []
    for item in configurations:
        assignment = item["worker_assignment"]
        demand(set(assignment) == set(workers), "Staffing assignment has wrong worker labels")
        actual.append(tuple(assignment[w] for w in workers))
    demand(len(set(actual)) == len(actual) and set(actual) == expected, "Native assignment enumeration is incomplete or duplicated")
    demand(len(record["queries"]) == 1 << n, "Wrong number of staffing queries")
    for q, row in enumerate(record["queries"]):
        requested = set(members(q, clients))
        witness_ids = [j for j, assignment in enumerate(actual) if requested <= set(assignment)]
        demand(row["request"] == q and row["clients"] == sorted(requested), "Staffing query index or names differ")
        demand(row["admitted"] is (q in feasible), "Staffing answer disagrees with injective assignment existence")
        demand(row["assignment_ids"] == witness_ids, "Staffing witness list is incomplete or incorrect")
        if q in feasible:
            demand(row["witness"] is not None, "Missing staffing witness")
            witness = row["witness"]
            demand(set(witness) == set(workers), "Staffing witness has wrong worker names")
            word = tuple(witness[w] for w in workers)
            demand(word in expected and requested <= set(word), "Staffing witness does not cover the request")
        else:
            demand(row["witness"] is None, "Impossible staffing request carries a witness")
    demand(record["feasible_requests"] == sorted(feasible), "Staffing feasible-set summary is wrong")
    demand(record["counts"] == {"native_assignments": len(expected),
           "assignment_coverage_checks": len(expected) * (1 << n),
           "native_worker_labels_read": len(expected) * len(workers)}, "Staffing count ledger is wrong")
    return feasible, len(expected)


def telemetry_check(source, record):
    channels, outputs, matrix = native_matrix(source)
    n = len(channels)
    configurations = record["configurations"]
    # A distinct construction: choose the active subset, then its binary message.
    expected = set()
    for q in range(1 << n):
        active = indices(q, n)
        for bits in it.product((0, 1), repeat=len(active)):
            values = [-1] * n
            for j, bit in zip(active, bits):
                values[j] = bit
            expected.add(tuple(values))
    actual = []
    for item in configurations:
        values = item["channel_values"]
        demand(set(values) == set(channels), "Telemetry configuration has wrong channel names")
        demand(all(v is None or type(v) is int and v in (0, 1) for v in values.values()), "Invalid telemetry message label")
        word = tuple(-1 if values[c] is None else values[c] for c in channels)
        actual.append(word)
        active = [c for c in channels if values[c] is not None]
        demand(item["active_channels"] == active, "Incorrect active-channel list")
        received = matrix_times(matrix, [max(0, v) for v in word])
        demand(item["received"] == dict(zip(outputs, received)), "Native telemetry equation evaluation is incorrect")
    demand(len(set(actual)) == len(actual) and set(actual) == expected, "Telemetry enumeration is incomplete or duplicated")
    demand(len(record["queries"]) == 1 << n, "Wrong number of telemetry queries")
    feasible = set()
    collision_count = decoder_count = 0
    for q, row in enumerate(record["queries"]):
        active = indices(q, n)
        active_names = [channels[j] for j in active]
        restricted = [[values[j] for j in active] for values in matrix]
        rank = gf2_rank(restricted, len(active))
        recoverable = rank == len(active)
        if recoverable:
            feasible.add(q)
        demand(row["active_mask"] == q and row["active_channels"] == active_names, "Telemetry query identifies the wrong active set")
        demand(row["guaranteed_recovery"] is recoverable, "Recovery claim fails GF(2) rank criterion")
        demand(row["message_count"] == 2 ** len(active), "Wrong active-message count")
        demand(row["distinct_received_count"] == 2 ** rank, "Wrong image cardinality by rank")
        if recoverable:
            demand(row["first_collision"] is None, "Injective telemetry map has an alleged collision")
            decoder = row["decoder"]
            demand(isinstance(decoder, list) and len(decoder) == 2 ** len(active), "Decoder is incomplete")
            seen_outputs = set()
            for entry in decoder:
                message, response = entry["message"], entry["received"]
                demand(set(message) == set(active_names) and set(response) == set(outputs), "Decoder uses wrong native labels")
                demand(all(type(v) is int and v in (0, 1) for v in message.values()), "Decoder uses nonbinary values")
                y = matrix_times(restricted, [message[c] for c in active_names])
                demand(response == dict(zip(outputs, y)), "Decoder does not invert the native equations")
                demand(y not in seen_outputs, "Decoder repeats a received value")
                seen_outputs.add(y)
            decoder_count += 1
        else:
            demand(row["decoder"] is None, "Rank-deficient telemetry map claims a decoder")
            certificate = row["first_collision"]
            demand(isinstance(certificate, dict), "Missing native collision")
            ids, messages = certificate["configuration_ids"], certificate["messages"]
            demand(len(ids) == len(messages) == 2 and ids[0] != ids[1], "Collision must use two distinct configurations")
            demand(all(type(j) is int and 0 <= j < len(actual) for j in ids), "Collision configuration index is invalid")
            words = [actual[j] for j in ids]
            demand(words[0] != words[1], "Collision messages are equal")
            for word, message in zip(words, messages):
                demand(tuple(j for j, v in enumerate(word) if v >= 0) == active, "Collision has the wrong active set")
                expected_message = {channels[j]: word[j] for j in active}
                demand(message == expected_message, "Collision message does not match its native configuration")
                y = matrix_times(matrix, [max(v, 0) for v in word])
                demand(certificate["received"] == dict(zip(outputs, y)), "Collision outputs differ")
            collision_count += 1
    signatures = {c: dict(zip(outputs, (row[j] for row in matrix))) for j, c in enumerate(channels)}
    demand(record["single_channel_signatures"] == signatures, "One-hot response signatures are wrong")
    demand(record["feasible_active_sets"] == sorted(feasible), "Telemetry feasible-set summary differs from rank")
    expected_counts = {"native_configurations": 3 ** n, "ambiguity_fibre_insertions": 3 ** n,
                       "native_equation_evaluations": 3 ** n * len(outputs),
                       "native_xor_accumulations": 3 ** n * sum(len(x) for x in source["received_equations"].values()),
                       "one_hot_signature_evaluations": n * len(outputs)}
    demand(record["counts"] == expected_counts, "Telemetry count ledger is wrong")
    return feasible, matrix, {"native_configurations": len(expected), "collision_certificates": collision_count,
                              "complete_decoders": decoder_count}


def grounded_installations(source, matrix):
    clients = source["staffing"]["clients"]
    channels = source["telemetry"]["channels"]
    outputs = list(source["telemetry"]["received_equations"])
    evidence = source["installation_evidence"]
    demand(evidence["one_channel_per_client"] is True and evidence["clients_use_distinct_channels"] is True,
           "Unsupported installation grounding: expected distinct channels")
    domains = {}
    for client in clients:
        candidates = []
        for j in range(len(channels)):
            valid = True
            for record in evidence["commissioning_records"]:
                demand(record["sole_active_client"] in clients, "Commissioning names an unknown client")
                demand(record["known_message_bit"] in (0, 1), "Commissioning bit is not binary")
                demand(set(record["received"]) <= set(outputs), "Commissioning uses an unknown received coordinate")
                if record["sole_active_client"] == client:
                    predicted = {out: matrix[k][j] * record["known_message_bit"] for k, out in enumerate(outputs)}
                    if any(predicted[key] != value for key, value in record["received"].items()):
                        valid = False
            if valid:
                candidates.append(j)
        domains[client] = candidates
    found = set()

    def extend(prefix, used):
        if len(prefix) == len(clients):
            found.add(tuple(prefix))
            return
        for target in domains[clients[len(prefix)]]:
            if target not in used:
                extend(prefix + [target], used | {target})

    extend([], set())
    return found


def comparison(left, right):
    lonly, ronly = sorted(left - right), sorted(right - left)
    relation = ("equal" if not lonly and not ronly else "left_strict_subset" if not lonly else
                "right_strict_subset" if not ronly else "incomparable")
    return {"classification": relation, "left_implies_right": not lonly,
            "right_implies_left": not ronly, "left_only": lonly, "right_only": ronly}


def obstruction_sets(feasible, query, n):
    if query in feasible:
        return []
    masks = [mask for mask in range(1 << n)
             if not any((query & mask) == (row & mask) for row in feasible)]
    minimum = min(mask.bit_count() for mask in masks)
    return sorted([list(indices(mask, n)) for mask in masks if mask.bit_count() == minimum])


def basis_check(feasible, n, record):
    universe = set(range(1 << n))
    bad = universe - feasible
    maximum = max(map(int.bit_count, feasible), default=-1)
    nonfaces = [q for q in sorted(bad) if all(s in feasible for s in range(1 << n) if s != q and s & q == s)]
    expected = []
    capacity_rejections = {q for q in universe if q.bit_count() > maximum}
    if capacity_rejections:
        expected.append(("capacity", maximum))
    expected.extend(("forbidden_subset", q) for q in nonfaces)
    clauses = record["candidate_clauses"]
    actual = [(c["kind"], c["bound"] if c["kind"] == "capacity" else c["mask"]) for c in clauses]
    demand(len(set(actual)) == len(actual) and set(actual) == set(expected), "Candidate displayed-clause family is incomplete or wrong")
    rejected = []
    for clause in clauses:
        if clause["kind"] == "capacity":
            reject = {q for q in universe if q.bit_count() > clause["bound"]}
        else:
            reject = {q for q in universe if q & clause["mask"] == clause["mask"]}
        demand(clause["rejects"] == sorted(reject), "Clause rejection table is wrong")
        demand(reject <= bad, "Displayed clause excludes a native feasible request")
        rejected.append(reject)
    # Solve a finite hitting-set instance: each native negative row must be hit
    # by at least one chosen exact clause. No producer covering routine is used.
    coverage_masks = [sum(1 << j for j, reject in enumerate(rejected) if q in reject) for q in bad]
    solutions = [mask for mask in range(1 << len(clauses)) if all(mask & cover for cover in coverage_masks)]
    demand(solutions, "Candidate clauses cannot express the native decision table")
    least = min(mask.bit_count() for mask in solutions)
    expected_bases = {frozenset(indices(mask, len(clauses))) for mask in solutions if mask.bit_count() == least}
    actual_bases = record["all_minimum_bases"]
    demand(all(len(set(x)) == len(x) for x in actual_bases), "A basis repeats a clause")
    demand(len({frozenset(x) for x in actual_bases}) == len(actual_bases), "Repeated minimum basis")
    demand(record["minimum_clause_count"] == least and {frozenset(x) for x in actual_bases} == expected_bases,
           "Minimum exact display bases are incomplete or nonoptimal")


class ObservationOracle:
    def __init__(self, decisions, observations):
        self.decisions = {i: immutable(value) for i, value in decisions.items()}
        self.observations = observations

    def blocks(self, ids, name):
        result = {}
        for i in ids:
            result.setdefault(self.observations[name][i], []).append(i)
        return {key: tuple(sorted(value)) for key, value in result.items()}

    def constant(self, ids):
        return len({self.decisions[i] for i in ids}) <= 1

    @lru_cache(None)
    def achievable(self, ids, depth):
        if self.constant(ids):
            return True
        if depth == 0:
            return False
        for name in self.observations:
            blocks = self.blocks(ids, name)
            if len(blocks) > 1 and all(self.achievable(block, depth - 1) for block in blocks.values()):
                return True
        return False

    def optimum(self, ids):
        return next((depth for depth in range(len(self.observations) + 1) if self.achievable(ids, depth)), None)

    def verify_node(self, ids, node):
        ids = tuple(sorted(ids))
        demand(node["world_ids"] == list(ids), "Observation tree changes or decorrelates its installation worlds")
        optimum = self.optimum(ids)
        demand(node["cost"] == optimum, "Observation plan cost is not minimax optimal")
        tests = node["optimal_tests"]
        if optimum == 0:
            expected = self.decisions[ids[0]] if ids else None
            demand(immutable(node.get("decision")) == expected and tests == [], "Observation leaf is not a warranted common decision")
            return 1
        if optimum is None:
            demand(tests == [], "Impossible observation goal claims a decision plan")
            return 1
        optimal_names = []
        for name in self.observations:
            blocks = self.blocks(ids, name)
            if len(blocks) <= 1:
                continue
            child_costs = [self.optimum(block) for block in blocks.values()]
            if None not in child_costs and 1 + max(child_costs) == optimum:
                optimal_names.append(name)
        demand(len({t["test"] for t in tests}) == len(tests) and {t["test"] for t in tests} == set(optimal_names),
               "Optimal first observation choices are incomplete or incorrect")
        checked = 1
        for test in tests:
            demand(test["cost"] == optimum, "Test-specific observation cost is wrong")
            blocks = self.blocks(ids, test["test"])
            branches = {tuple(branch["answer"]): branch["continuation"] for branch in test["branches"]}
            demand(len(branches) == len(test["branches"]) and set(branches) == set(blocks), "Observation outcomes are missing, repeated, or impossible")
            for answer, block in blocks.items():
                checked += self.verify_node(block, branches[answer])
        return checked

    def reachable_subsets(self, root):
        pending, seen = [tuple(sorted(root))], set()
        while pending:
            ids = pending.pop()
            if ids in seen:
                continue
            seen.add(ids)
            if self.constant(ids):
                continue
            for name in self.observations:
                blocks = self.blocks(ids, name)
                if len(blocks) > 1:
                    pending.extend(blocks.values())
        return len(seen)

    def verify(self, root, record):
        checked = self.verify_node(root, record["plan"])
        demand(record["decision_states_solved"] == self.reachable_subsets(root), "Observation decision-state count is wrong")
        return checked


def check(data, protocol=None):
    demand(data["format"] == "Q196-r2-static-v1", "Unknown comparison format")
    source = data["source"]
    demand(data["input_sha256"] == hashlib.sha256(json.dumps(source, sort_keys=True).encode()).hexdigest(), "Input hash differs from exact embedded source")
    if protocol is not None:
        demand(data["protocol_sha256"] == hashlib.sha256(Path(protocol).read_bytes()).hexdigest(), "Frozen protocol hash differs")
    clients = source["staffing"]["clients"]
    channels = source["telemetry"]["channels"]
    outputs = list(source["telemetry"]["received_equations"])
    n = len(clients)
    demand(data["clients"] == clients, "Derived client order differs from the grounded roles")
    staff, assignment_count = staffing_check(source["staffing"], data["staffing"])
    telemetry, matrix, native_stats = telemetry_check(source["telemetry"], data["telemetry"])
    grounded = grounded_installations(source, matrix)
    records = data["interpretations"]
    actual_maps = []
    policies = {}
    observations = {c: {} for c in clients}
    for i, record in enumerate(records):
        mapping = record["mapping"]
        demand(record["id"] == i and set(mapping) == set(clients), "Interpretation IDs or native roles differ")
        demand(set(mapping.values()) <= set(channels), "Interpretation names an unknown native channel")
        mapped = tuple(channels.index(mapping[c]) for c in clients)
        actual_maps.append(mapped)
        demand(len(set(mapped)) == n and mapped in grounded, "Interpretation violates installation evidence")
        policy = set()
        expected_requests = []
        for q in range(1 << n):
            active = sum(1 << mapped[j] for j in indices(q, n))
            admitted = active in telemetry
            if admitted:
                policy.add(q)
            expected_requests.append({"request": q, "active_mask": active, "admitted": admitted})
        demand(record["requests"] == expected_requests and record["feasible_requests"] == sorted(policy), "Interpreted policy differs from independent native recovery")
        demand(record["comparison"] == comparison(staff, policy), "Directional transfer or separating requests are wrong")
        difference = staff ^ policy
        minimum = min((q.bit_count() for q in difference), default=None)
        witnesses = sorted(q for q in difference if q.bit_count() == minimum)
        demand(record["minimum_discrepancy_size"] == minimum and record["all_minimum_discrepancies"] == witnesses,
               "Smallest consequential requests are incomplete or nonminimal")
        unary = []
        for q in range(1 << n):
            if q not in policy and all(any(bool(q & (1 << j)) == bool(r & (1 << j)) for r in policy) for j in range(n)):
                unary.append(q)
        demand(record["unary_false_positives"] == unary, "Separate-attainability false positives are wrong")
        sizes = sorted({q.bit_count() for q in policy})
        demand(record["attainable_request_sizes"] == sizes, "Attainable cardinalities are wrong")
        demand(record["capacity_false_positives"] == sorted(q for q in range(1 << n) if q.bit_count() in sizes and q not in policy),
               "Aggregate-capacity false positives are wrong")
        expected_obstructions = {str(q): obstruction_sets(policy, q, n) for q in witnesses}
        demand(record["minimum_obstructions"] == expected_obstructions, "Minimum joint projection obstructions are wrong")
        basis_check(policy, n, record["exact_display_basis"])
        policies[i] = tuple(sorted(policy))
        for client in clients:
            col = channels.index(mapping[client])
            observations[client][i] = tuple(row[col] for row in matrix)
    demand(len(set(actual_maps)) == len(actual_maps) and set(actual_maps) == grounded, "Grounded interpretation family is incomplete or duplicated")
    expected_trials = math.factorial(len(channels)) // math.factorial(len(channels) - n)
    demand(data["interpretations_tested"] == expected_trials, "Candidate interpretation count is wrong")
    expected_groups = {}
    for i, policy in policies.items():
        expected_groups.setdefault(policy, []).append(i)
    actual_groups = {(tuple(g["feasible_requests"]), tuple(g["world_ids"])) for g in data["policy_classes"]}
    demand(len(actual_groups) == len(data["policy_classes"]) and actual_groups == {(p, tuple(ids)) for p, ids in expected_groups.items()},
           "Decision-equivalence classes are wrong")
    robust = set.intersection(*(set(p) for p in policies.values())) if policies else set()
    possible = set.union(*(set(p) for p in policies.values())) if policies else set()
    demand(data["robust_telemetry_requests"] == sorted(robust) and data["possible_telemetry_requests"] == sorted(possible),
           "Robust or possible decisions ignore interpretation correlation")
    basis_check(staff, n, data["staffing_display_basis"])
    demand(len(data["query_decisions"]) == 1 << n, "Wrong number of common admission queries")
    plan_nodes = 0
    root = tuple(range(len(records)))
    for q, row in enumerate(data["query_decisions"]):
        decisions = {i: q in policy for i, policy in policies.items()}
        demand(row["request"] == q and row["clients"] == members(q, clients), "Decision query has wrong clients")
        demand(row["staffing"] is (q in staff), "Decision query has wrong staffing prediction")
        demand(row["telemetry_answers"] == sorted(set(decisions.values())), "Decision query has wrong qualified telemetry predictions")
        plan_nodes += ObservationOracle(decisions, observations).verify(root, row["observation_plan"])
    plan_nodes += ObservationOracle(policies, observations).verify(root, data["full_policy_observation_plan"])
    observation_classes = {}
    for i in root:
        word = tuple(observations[c][i] for c in clients)
        observation_classes.setdefault(word, set()).add(i)
    expected_classes = {frozenset(v) for v in observation_classes.values()}
    given_classes = data["indistinguishable_installation_classes"]
    demand(len({frozenset(v) for v in given_classes}) == len(given_classes) and
           {frozenset(v) for v in given_classes} == expected_classes, "Physically indistinguishable installation classes are wrong")
    return {"valid": True, "native_staffing_assignments": assignment_count, **native_stats,
            "grounded_installations": len(records), "policy_classes": len(expected_groups),
            "client_queries": 1 << n, "checked_observation_tree_nodes": plan_nodes,
            "full_policy_minimax_cost": data["full_policy_observation_plan"]["plan"]["cost"],
            "scope": "Independent assignment existence and GF2 rank; complete grounding and policy families; all directions, shortest queries, projection obstructions, exact minimum clause bases, native witnesses/decoders, and all minimax observation choices."}


def transformed_plan(node, id_map, output_matrix):
    result = {"world_ids": sorted(id_map[i] for i in node["world_ids"]), "cost": node["cost"]}
    if "decision" in node:
        result["decision"] = immutable(node["decision"])
    result["optimal_tests"] = []
    for test in sorted(node["optimal_tests"], key=lambda t: t["test"]):
        branches = []
        for branch in test["branches"]:
            answer = matrix_times(output_matrix, branch["answer"])
            branches.append((answer, transformed_plan(branch["continuation"], id_map, output_matrix)))
        result["optimal_tests"].append({"test": test["test"], "cost": test["cost"],
                                        "branches": sorted(branches, key=lambda x: x[0])})
    return result


def verify_controls(results, transport):
    base, changed = results["transfer"], results["redescribed"]
    a, b = base["source"], changed["source"]
    demand(a == json.loads((ROOT/"inputs"/"transfer-native.json").read_text()),
           "The base result does not use the separately supplied native input")
    wm, cm = transport["worker_map"], transport["channel_map"]
    demand(set(wm) == set(a["staffing"]["workers"]) and set(wm.values()) == set(b["staffing"]["workers"]), "Worker transport is not bijective")
    demand(set(cm) == set(a["telemetry"]["channels"]) and set(cm.values()) == set(b["telemetry"]["channels"]), "Channel transport is not bijective")
    demand(a["staffing"]["clients"] == b["staffing"]["clients"], "Unspecified client re-description")
    demand(a["staffing"]["idle_label"] == b["staffing"]["idle_label"], "Unspecified idle-label change")
    for worker in wm:
        demand(set(a["staffing"]["eligibility"][worker]) == set(b["staffing"]["eligibility"][wm[worker]]), "Eligibility does not transport")
    original_assignments = {tuple(sorted((wm[w], c) for w, c in r["worker_assignment"].items())) for r in base["staffing"]["configurations"]}
    renamed_assignments = {tuple(sorted(r["worker_assignment"].items())) for r in changed["staffing"]["configurations"]}
    demand(original_assignments == renamed_assignments, "Complete native staffing configurations do not transport")
    ac, ao, am = native_matrix(a["telemetry"])
    bc, bo, bm = native_matrix(b["telemetry"])
    demand(len(ao) == len(bo), "Receiver re-description changes output dimension")
    normalized_b = [[row[bc.index(cm[c])] for c in ac] for row in bm]
    m = len(ao)
    changes = []
    for values in it.product((0, 1), repeat=m*m):
        matrix = [list(values[j*m:(j+1)*m]) for j in range(m)]
        if gf2_rank(matrix, m) != m:
            continue
        produced = [[sum(matrix[i][k]*am[k][j] for k in range(m)) % 2 for j in range(len(ac))] for i in range(m)]
        if produced == normalized_b:
            changes.append(matrix)
    demand(changes, "Receiver descriptions lack an invertible grounded coordinate transport")
    coordinate_change = changes[0]
    renamed_configs = {tuple(r["channel_values"][c] for c in bc): r for r in changed["telemetry"]["configurations"]}
    for row in base["telemetry"]["configurations"]:
        inverse = {cm[c]: value for c, value in row["channel_values"].items()}
        target = renamed_configs[tuple(inverse[c] for c in bc)]
        transported_output = matrix_times(coordinate_change, [row["received"][out] for out in ao])
        demand(target["received"] == dict(zip(bo, transported_output)), "Native telemetry outputs do not transport")
    demand(len(a["installation_evidence"]["commissioning_records"]) == len(b["installation_evidence"]["commissioning_records"]), "Redescription added grounding")
    for old, new in zip(a["installation_evidence"]["commissioning_records"], b["installation_evidence"]["commissioning_records"]):
        demand(old["sole_active_client"] == new["sole_active_client"] and old["known_message_bit"] == new["known_message_bit"], "Grounding event does not transport")
        demand(new["received"] == dict(zip(bo, matrix_times(coordinate_change, [old["received"][out] for out in ao]))), "Grounding outputs do not transport")
    new_ids = {tuple(row["mapping"][c] for c in base["clients"]): row["id"] for row in changed["interpretations"]}
    id_map = {}
    for old in base["interpretations"]:
        key = tuple(cm[old["mapping"][c]] for c in base["clients"])
        demand(key in new_ids, "An interpretation is lost under redescription")
        new = changed["interpretations"][new_ids[key]]
        id_map[old["id"]] = new["id"]
        for field in ["feasible_requests", "comparison", "minimum_discrepancy_size", "all_minimum_discrepancies", "unary_false_positives", "attainable_request_sizes", "capacity_false_positives", "minimum_obstructions", "exact_display_basis"]:
            demand(old[field] == new[field], "Native re-description changed " + field)
    demand(len(id_map) == len(changed["interpretations"]), "Redescription introduced interpretations")
    identity = [[int(i == j) for j in range(m)] for i in range(m)]
    new_id_identity = {j: j for j in new_ids.values()}
    for old, new in zip(base["query_decisions"], changed["query_decisions"]):
        demand(transformed_plan(old["observation_plan"]["plan"], id_map, coordinate_change) ==
               transformed_plan(new["observation_plan"]["plan"], new_id_identity, identity), "Full query observation plans fail redescription transport")
    demand(transformed_plan(base["full_policy_observation_plan"]["plan"], id_map, coordinate_change) ==
           transformed_plan(changed["full_policy_observation_plan"]["plan"], new_id_identity, identity), "Full policy observation plan fails transport")

    unavailable = results["worker_unavailable"]
    expected_source = copy.deepcopy(a)
    expected_source["staffing"]["eligibility"][a["staffing"]["workers"][-1]] = []
    demand(unavailable["source"] == expected_source, "Worker-unavailable case changes an extra native premise")
    demand(base["telemetry"] == unavailable["telemetry"], "Worker mutation changed the telemetry account")
    demand(all(row["comparison"]["classification"] == "right_strict_subset" for row in base["interpretations"]), "Base direction is not the stated telemetry-to-staffing transfer")
    demand(all(row["comparison"]["classification"] == "left_strict_subset" for row in unavailable["interpretations"]), "Worker mutation does not reverse the transfer direction")
    for name, y in [("willow_response_01", {"L":0,"R":1}), ("willow_response_10", {"L":1,"R":0})]:
        source = copy.deepcopy(a)
        source["installation_evidence"]["commissioning_records"].append({"sole_active_client":"Willow", "known_message_bit":1,
            "received":y, "status":"hypothetical additional grounding"})
        demand(results[name]["source"] == source, "Hypothetical calibration changes more than its stipulated observation")
    return {"valid": True, "native_staffing_and_telemetry_transport": "complete", "receiver_change_matrix": coordinate_change,
            "all_interpretations_and_optimal_plans_transported": True, "worker_unavailable_reverses_direction": True,
            "additional_grounding_remains_explicitly_hypothetical": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", nargs="*", type=Path)
    parser.add_argument("--protocol", type=Path, default=ROOT/"PROTOCOL.md")
    args = parser.parse_args()
    paths = args.results or [ROOT/"results"/(name+".json") for name in CASES]
    loaded = {}
    try:
        for path in paths:
            if path.name == "redescription-transport.json":
                continue
            data = json.loads(path.read_text())
            loaded[path.stem] = data
            print(json.dumps({"file":path.name, **check(data, args.protocol)}, sort_keys=True))
        if all(name in loaded for name in CASES):
            directory = next(path.parent for path in paths if path.stem == "transfer")
            transport = json.loads((directory/"redescription-transport.json").read_text())
            print(json.dumps({"controls":verify_controls(loaded, transport)}, sort_keys=True))
    except (Invalid, KeyError, IndexError, TypeError) as error:
        parser.exit(1, "INVALID: " + str(error) + "\n")


if __name__ == "__main__":
    main()
