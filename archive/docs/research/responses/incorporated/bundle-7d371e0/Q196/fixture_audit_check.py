#!/usr/bin/env python3
"""Fixture-author audit after independent application; imports no other code.

Derives native promises directly from the frozen JSON, then checks the applying
designer's and parent's saved base-case results. Standard-library Python 3.10+.
"""
import copy
import hashlib
import itertools as it
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPECTED = {
    "PROTOCOL.md": "da4c8700d97975f5d0321acf3376e6398801bbc428d03d48dfc4b4158a565cbd",
    "inputs/transfer-native.md": "cc59c9e291598f22a8fa6001eae9ecc17c2d219aef2b935744b40c5af0cf6cd1",
    "inputs/transfer-native.json": "76458d4b3996d3d66f5c80ff2607c2c33c700000a7bec2922c5a61c3b6acba01",
    "inputs/transfer_native.py": "20832ae4ce580bf1cf163eda6c8b4d7eceefd277b80dedd959bd9a70c6461466",
}
for filename, digest in EXPECTED.items():
    assert hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() == digest
SOURCE = json.loads((ROOT / "inputs/transfer-native.json").read_text())
CLIENTS = SOURCE["staffing"]["clients"]
CHANNELS = SOURCE["telemetry"]["channels"]
QUERIES = range(1 << len(CLIENTS))


def mask(names, order=CLIENTS):
    return sum(1 << order.index(name) for name in set(names))


def members(q, order=CLIENTS):
    return [name for j, name in enumerate(order) if q & (1 << j)]


def staffing(source):
    idle = source["idle_label"]
    workers = source["workers"]
    choices = [[idle] + source["eligibility"][w] for w in workers]
    states = [assignment for assignment in it.product(*choices)
              if len([v for v in assignment if v != idle]) ==
              len({v for v in assignment if v != idle})]
    feasible = {q for q in QUERIES if any(set(members(q)) <= set(a) for a in states)}
    return states, feasible


def evaluate(values, source=SOURCE["telemetry"]):
    return tuple(sum(values.get(channel, 0) for channel in terms) % source["field"]
                 for terms in source["received_equations"].values())


def telemetry():
    feasible = set()
    configurations = 0
    atlas = {}
    for active in range(1 << len(CHANNELS)):
        names = members(active, CHANNELS)
        inputs = [dict(zip(names, bits)) for bits in it.product((0, 1), repeat=len(names))]
        outputs = [evaluate(x) for x in inputs]
        configurations += len(inputs)
        atlas[active] = {}
        for values, output in zip(inputs, outputs):
            word = "".join(str(values[name]) if name in values else "-" for name in CHANNELS)
            atlas[active].setdefault(output, set()).add(word)
        if len(set(outputs)) == len(inputs):
            feasible.add(active)
    return configurations, feasible, atlas


def compare_relation_analysis(record, relation):
    assert {mask(q) for q in record["feasible_requests"]} == relation
    projections = {u: {q & u for q in relation} for u in QUERIES}
    for item in record["all_projections"]:
        u = mask(item["observed_clients"])
        assert {mask(q) for q in item["projected_feasible_selected_clients"]} == projections[u]
    assert len(record["all_projections"]) == len(QUERIES)
    for item in record["basis_checks"].values():
        basis = [mask(u) for u in item["observed_subsets"]]
        licensed = {q for q in QUERIES if all(q & u in projections[u] for u in basis)}
        assert {mask(q) for q in item["licensed_requests"]} == licensed
        assert {mask(q) for q in item["false_positives"]} == licensed - relation
    refuters = {}
    for q in set(QUERIES) - relation:
        choices = [u for u in QUERIES if q & u not in projections[u]]
        least = min(u.bit_count() for u in choices)
        refuters[q] = {u for u in choices if u.bit_count() == least}
    assert {mask(item["false_request"]): {mask(u) for u in item["minimum_observed_sets"]}
            for item in record["all_minimum_observation_refuters"]} == refuters
    proper = list(range(1, len(QUERIES) - 1))
    for size in range(len(proper) + 1):
        solutions = set()
        for basis in it.combinations(proper, size):
            licensed = {q for q in QUERIES if all(q & u in projections[u] for u in basis)}
            if licensed == relation:
                solutions.add(frozenset(basis))
        if solutions:
            break
    assert {frozenset(mask(u) for u in basis)
            for basis in record["all_minimum_cardinality_proper_bases"]} == solutions


def main():
    designer = json.loads((ROOT / "designer-results.json").read_text())
    parent = json.loads((ROOT / "results/transfer.json").read_text())
    staff_states, staff = staffing(SOURCE["staffing"])
    native_count, native_feasible, atlas = telemetry()
    assert len(staff_states) == 21 and native_count == 81
    assert len(staff) == 11 and len(native_feasible) == 10
    assert set(parent["staffing"]["feasible_requests"]) == staff
    assert set(parent["telemetry"]["feasible_active_sets"]) == native_feasible
    compare_relation_analysis(designer["staffing_relation_analysis"], staff)
    installations = {}
    for permutation in it.permutations(CHANNELS):
        dictionary = dict(zip(CLIENTS, permutation))
        if not all(evaluate({dictionary[record["sole_active_client"]]: record["known_message_bit"]}) ==
                   tuple(record["received"][name] for name in SOURCE["telemetry"]["received_equations"])
                   for record in SOURCE["installation_evidence"]["commissioning_records"]):
            continue
        relation = frozenset(q for q in QUERIES
                             if mask([dictionary[c] for c in members(q)], CHANNELS) in native_feasible)
        installations[permutation] = relation
    assert len(installations) == 6 and len(set(installations.values())) == 3
    assert all(relation < staff for relation in installations.values())
    assert {tuple(item["mapping"][c] for c in CLIENTS): frozenset(item["feasible_requests"])
            for item in parent["interpretations"]} == installations
    all_designer = {}
    for item in designer["installation_interpretation_classes"]:
        relation = {mask(q) for q in item["relation_analysis"]["feasible_requests"]}
        compare_relation_analysis(item["relation_analysis"], relation)
        for dictionary in item["consistent_installation_dictionaries"]:
            all_designer[tuple(dictionary[c] for c in CLIENTS)] = frozenset(relation)
    assert all_designer == installations
    robust = set.intersection(*(set(r) for r in installations.values()))
    possible = set.union(*(set(r) for r in installations.values()))
    assert len(robust) == 8 and possible == staff
    assert {mask(q) for q in designer["robust_telemetry_requests"]} == robust
    assert set(parent["robust_telemetry_requests"]) == robust
    target = mask(designer["selected_reader_query"])

    def smallest_test_sets(complete_policy):
        for count in range(len(CLIENTS) + 1):
            sufficient = []
            for tested in it.combinations(range(len(CLIENTS)), count):
                buckets = {}
                for dictionary, relation in installations.items():
                    outcome = tuple(evaluate({dictionary[index]: 1}) for index in tested)
                    answer = relation if complete_policy else target in relation
                    buckets.setdefault(outcome, set()).add(answer)
                if all(len(answers) == 1 for answers in buckets.values()):
                    sufficient.append(tuple(CLIENTS[index] for index in tested))
            if sufficient:
                return set(sufficient)
        raise AssertionError("No sufficient observation set")

    query_tests = smallest_test_sets(False)
    policy_tests = smallest_test_sets(True)
    assert query_tests == {("Willow",)}
    assert policy_tests == {("Maple", "Pine"), ("Maple", "Willow"), ("Pine", "Willow")}
    assert set(map(tuple, designer["all_minimum_future_test_sets_for_selected_query"])) == query_tests
    assert set(map(tuple, designer["all_minimum_future_test_sets_for_entire_promise_family"])) == policy_tests
    assert parent["query_decisions"][target]["observation_plan"]["plan"]["cost"] == 1
    assert parent["full_policy_observation_plan"]["plan"]["cost"] == 2
    baseline_states = {tuple(item["worker_assignment"][w] for w in SOURCE["staffing"]["workers"])
                       for item in designer["native_staffing_baseline_cells"]}
    assert baseline_states == set(staff_states)
    for panel in designer["native_telemetry_baseline_atlas"]:
        active = mask(panel["active_channels"], CHANNELS)
        for column in panel["output_columns"]:
            output = tuple(column["received"][name] for name in SOURCE["telemetry"]["received_equations"])
            assert set(column["native_ternary_words"]) == atlas[active].get(output, set())
    assert len(designer["native_telemetry_baseline_atlas"]) == 16
    restricted = copy.deepcopy(SOURCE["staffing"])
    restricted["eligibility"]["Sable"] = ["Birch"]
    restricted_states, restricted_requests = staffing(restricted)
    assert len(restricted_states) == 9 and restricted_requests == robust
    assert all(restricted_requests < relation for relation in installations.values())
    unavailable = copy.deepcopy(SOURCE["staffing"])
    unavailable["eligibility"]["Sable"] = []
    unavailable_states, unavailable_requests = staffing(unavailable)
    assert len(unavailable_states) == 5 and len(unavailable_requests) == 5
    unavailable_result = json.loads((ROOT / "results/worker_unavailable.json").read_text())
    assert set(unavailable_result["staffing"]["feasible_requests"]) == unavailable_requests
    assert all(unavailable_requests < relation for relation in installations.values())
    report = {
        "passed": True,
        "frozen_hashes_match": EXPECTED,
        "native_configuration_counts": [len(staff_states), native_count],
        "native_feasible_request_counts": [len(staff), len(native_feasible)],
        "installations": len(installations),
        "distinct_request_policies": len(set(installations.values())),
        "robust_telemetry_requests": len(robust),
        "minimum_tests_for_selected_query": sorted(query_tests),
        "minimum_tests_for_complete_policy": sorted(policy_tests),
        "all_coordinate_projections_and_minimum_proper_bases_checked": True,
        "complete_independent_baseline_data_checked": True,
        "designer_premise_control": {"configurations": 9, "feasible_requests": 8},
        "parent_premise_control": {"configurations": 5, "feasible_requests": 5},
        "independence": "This audit imports no native evaluator, designer adapter, parent producer, or generic comparison code."
    }
    (ROOT / "fixture-audit-check.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
