#!/usr/bin/env python3
"""Independent exact adapter and checks for the supplied static native accounts.

Reads only the four authorized protocol/native files. It imports the supplied
native evaluator, derives service predicates by exhaustive native enumeration,
filters installation bijections by the supplied commissioning evidence, and
prints a complete JSON report. No third-party packages or probabilities.

Run: python3 designer_check.py > designer-results.json
"""
from __future__ import annotations

import copy
import datetime
import hashlib
import types
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NATIVE_PATH = ROOT / "inputs" / "transfer_native.py"
native = types.ModuleType("authorized_native")
native.__file__ = str(NATIVE_PATH)
exec(compile(NATIVE_PATH.read_text(), str(NATIVE_PATH), "exec"), native.__dict__)
SOURCE = native.read_source()
CLIENTS = tuple(SOURCE["staffing"]["clients"])
UNIVERSE = tuple(range(1 << len(CLIENTS)))
REQUEST_ORDER = tuple(sorted(UNIVERSE, key=lambda m: (m.bit_count(), m)))


def mask_of(names, ordered_names):
    positions = {name: index for index, name in enumerate(ordered_names)}
    return sum(1 << positions[name] for name in set(names))


def names_of(mask, ordered_names=CLIENTS):
    return [name for index, name in enumerate(ordered_names) if mask & (1 << index)]


def requests(masks):
    return [names_of(mask) for mask in REQUEST_ORDER if mask in masks]


def received_tuple(telemetry, values):
    result = native.received_bits(telemetry, values)
    return tuple(result[name] for name in telemetry["received_equations"])


def sole_test(telemetry, channel, bit=1):
    values = {name: None for name in telemetry["channels"]}
    values[channel] = bit
    return received_tuple(telemetry, values)


def analyze(source):
    staffing = source["staffing"]
    telemetry = source["telemetry"]
    channels = tuple(telemetry["channels"])
    staff_configs = list(native.staffing_configurations(staffing))
    tele_configs = list(native.telemetry_configurations(telemetry))
    served = [mask_of((client for client in cfg["worker_assignment"].values()
                       if client != staffing["idle_label"]), CLIENTS)
              for cfg in staff_configs]
    staff_relation = frozenset(q for q in UNIVERSE
                              if any((q & actual) == q for actual in served))
    # For this native account excess assignments may be changed to idle.
    assert staff_relation == frozenset(served)
    fibers = {active: {} for active in range(1 << len(channels))}
    for cfg in tele_configs:
        active = mask_of(cfg["active_channels"], channels)
        received = tuple(cfg["received"][name]
                         for name in telemetry["received_equations"])
        fibers[active].setdefault(received, []).append(cfg)
    native_tele_relation = frozenset(
        active for active, outputs in fibers.items()
        if all(len(valuations) == 1 for valuations in outputs.values()))
    evidence = source["installation_evidence"]
    assert evidence["clients_use_distinct_channels"]
    assert evidence["one_channel_per_client"]
    assert len(CLIENTS) == len(channels)
    dictionaries = []
    for channel_order in itertools.permutations(channels):
        dictionary = dict(zip(CLIENTS, channel_order))
        consistent = True
        for record in evidence["commissioning_records"]:
            obtained = sole_test(telemetry, dictionary[record["sole_active_client"]],
                                 record["known_message_bit"])
            expected = tuple(record["received"][name]
                             for name in telemetry["received_equations"])
            consistent = consistent and obtained == expected
        if consistent:
            relation = frozenset(
                q for q in UNIVERSE
                if mask_of((dictionary[c] for c in names_of(q)), channels)
                in native_tele_relation)
            dictionaries.append({"dictionary": dictionary, "relation": relation})
    assert dictionaries
    classes = {}
    for item in dictionaries:
        classes.setdefault(item["relation"], []).append(item["dictionary"])
    return {"staff_configs": staff_configs, "tele_configs": tele_configs,
            "staff_relation": staff_relation, "fibers": fibers,
            "native_tele_relation": native_tele_relation,
            "dictionaries": dictionaries, "classes": classes,
            "channels": channels}


def projection(relation, observed):
    return frozenset(q & observed for q in relation)


def licensed(relation, basis):
    projections = [(u, projection(relation, u)) for u in basis]
    return frozenset(q for q in UNIVERSE
                     if all((q & u) in values for u, values in projections))


def minimum_refuters(relation, false_request):
    refuters = [u for u in UNIVERSE
                if false_request & u not in projection(relation, u)]
    assert refuters
    minimum = min(u.bit_count() for u in refuters)
    return [u for u in REQUEST_ORDER if u in refuters and u.bit_count() == minimum]


def minimal_forbidden(relation):
    return frozenset(q for q in UNIVERSE if q not in relation
                     and all(q ^ (1 << i) in relation
                             for i in range(len(CLIENTS)) if q & (1 << i)))


def minimum_proper_bases(relation):
    """All bases with minimum number of proper, nonempty observed subsets."""
    candidates = [q for q in UNIVERSE if 0 < q < (1 << len(CLIENTS)) - 1]
    for cardinality in range(len(candidates) + 1):
        answers = [basis for basis in itertools.combinations(candidates, cardinality)
                   if licensed(relation, basis) == relation]
        if answers:
            return answers
    raise AssertionError("No proper-coordinate exact basis")


def relation_report(relation):
    bases = {
        "all_singletons": [u for u in UNIVERSE if u.bit_count() == 1],
        "all_pairs": [u for u in UNIVERSE if u.bit_count() == 2],
        "all_triples": [u for u in UNIVERSE if u.bit_count() == 3],
        "minimal_forbidden_supports": sorted(minimal_forbidden(relation)),
    }
    return {
        "feasible_requests": requests(relation),
        "minimal_forbidden_requests": requests(minimal_forbidden(relation)),
        "all_projections": [
            {"observed_clients": names_of(u),
             "projected_feasible_selected_clients": requests(projection(relation, u))}
            for u in REQUEST_ORDER],
        "basis_checks": {
            name: {"observed_subsets": requests(basis),
                   "licensed_requests": requests(licensed(relation, basis)),
                   "false_positives": requests(licensed(relation, basis) - relation)}
            for name, basis in bases.items()},
        "all_minimum_observation_refuters": [
            {"false_request": names_of(q),
             "minimum_observed_sets": requests(minimum_refuters(relation, q))}
            for q in REQUEST_ORDER if q not in relation],
        "all_minimum_cardinality_proper_bases": [requests(basis)
                                                 for basis in minimum_proper_bases(relation)],
    }


def native_query_check(analysis, source, dictionary, query):
    telemetry = source["telemetry"]
    channels = analysis["channels"]
    active = mask_of((dictionary[c] for c in names_of(query)), channels)
    fibers = analysis["fibers"][active]
    accepted = active in analysis["native_tele_relation"]
    result = {"installation_dictionary": dictionary,
              "native_active_channels": names_of(active, channels),
              "telemetry_promised_service": accepted}
    if accepted:
        result["decoder_table"] = [
            {"received": dict(zip(telemetry["received_equations"], output)),
             "requested_client_bits": {c: configs[0]["channel_values"][dictionary[c]]
                                       for c in names_of(query)}}
            for output, configs in sorted(fibers.items())]
    else:
        output, configs = next((y, xs) for y, xs in sorted(fibers.items()) if len(xs) > 1)
        result["collision"] = {
            "received": dict(zip(telemetry["received_equations"], output)),
            "native_configurations": configs[:2],
            "requested_client_bits": [
                {c: cfg["channel_values"][dictionary[c]] for c in names_of(query)}
                for cfg in configs[:2]]}
    return result


def calibration_partition(analysis, source, tested_clients, query=None):
    outcomes = {}
    for item in analysis["dictionaries"]:
        dictionary, relation = item["dictionary"], item["relation"]
        outcome = tuple(sole_test(source["telemetry"], dictionary[c]) for c in tested_clients)
        claim = relation if query is None else query in relation
        outcomes.setdefault(outcome, set()).add(claim)
    return outcomes


def minimum_calibrations(analysis, source, query=None):
    for count in range(len(CLIENTS) + 1):
        answers = []
        for tested in itertools.combinations(CLIENTS, count):
            partition = calibration_partition(analysis, source, tested, query)
            if all(len(claims) == 1 for claims in partition.values()):
                answers.append(list(tested))
        if answers:
            return answers
    raise AssertionError("Allowed tests cannot resolve the requested claim")


def baseline_atlas(analysis, source):
    telemetry = source["telemetry"]
    channels = analysis["channels"]
    outputs = list(itertools.product((0, 1), repeat=len(telemetry["received_equations"])))
    return [
        {"active_channels": names_of(active, channels),
         "output_columns": [
             {"received": dict(zip(telemetry["received_equations"], output)),
              "native_ternary_words": [
                  "".join("-" if cfg["channel_values"][c] is None
                          else str(cfg["channel_values"][c]) for c in channels)
                  for cfg in analysis["fibers"][active].get(output, [])]}
             for output in outputs]}
        for active in sorted(analysis["fibers"], key=lambda x: (x.bit_count(), x))]


def redescription_check(original):
    transported = copy.deepcopy(SOURCE)
    worker_rename = {"Rowan": "Alder", "Sable": "Hazel"}
    channel_rename = {"copper": "t0", "silver": "t1", "gold": "t2", "iron": "t3"}
    old_staff = SOURCE["staffing"]
    transported["staffing"]["workers"] = [worker_rename[w] for w in reversed(old_staff["workers"])]
    transported["staffing"]["eligibility"] = {
        worker_rename[w]: list(reversed(eligible))
        for w, eligible in old_staff["eligibility"].items()}
    old_telemetry = SOURCE["telemetry"]
    left = set(old_telemetry["received_equations"]["L"])
    right = set(old_telemetry["received_equations"]["R"])
    transported["telemetry"]["channels"] = [channel_rename[c] for c in
                                                ("gold", "copper", "iron", "silver")]
    transported["telemetry"]["received_equations"] = {
        "U": [channel_rename[c] for c in old_telemetry["channels"] if c in left ^ right],
        "V": [channel_rename[c] for c in old_telemetry["channels"] if c in right]}
    for record in transported["installation_evidence"]["commissioning_records"]:
        left_value, right_value = record["received"]["L"], record["received"]["R"]
        record["received"] = {"U": left_value ^ right_value, "V": right_value}
    new = analyze(transported)
    assert original["staff_relation"] == new["staff_relation"]
    old_staff_states = {
        tuple(sorted((worker_rename[w], client) for w, client in cfg["worker_assignment"].items()))
        for cfg in original["staff_configs"]}
    new_staff_states = {tuple(sorted(cfg["worker_assignment"].items())) for cfg in new["staff_configs"]}
    assert old_staff_states == new_staff_states
    for cfg in original["tele_configs"]:
        values = {channel_rename[c]: value for c, value in cfg["channel_values"].items()}
        new_received = native.received_bits(transported["telemetry"], values)
        assert new_received == {"U": cfg["received"]["L"] ^ cfg["received"]["R"],
                                "V": cfg["received"]["R"]}
    new_by_dictionary = {tuple(item["dictionary"][c] for c in CLIENTS): item["relation"]
                         for item in new["dictionaries"]}
    for item in original["dictionaries"]:
        key = tuple(channel_rename[item["dictionary"][c]] for c in CLIENTS)
        assert item["relation"] == new_by_dictionary[key]
    assert set(original["classes"]) == set(new["classes"])
    return {"worker_rename": worker_rename, "channel_rename": channel_rename,
            "output_change": {"U": "L + R in F_2", "V": "R"},
            "new_native_equations": transported["telemetry"]["received_equations"],
            "transported_commissioning_records": transported["installation_evidence"]["commissioning_records"],
            "native_state_counts": [len(new["staff_configs"]), len(new["tele_configs"])],
            "all_transported_native_evaluations_and_promise_relations_agree": True}


def premise_change_check(original):
    changed_source = copy.deepcopy(SOURCE)
    changed_source["staffing"]["eligibility"]["Sable"] = ["Birch"]
    changed = analyze(changed_source)
    assert len(changed["staff_configs"]) == 9
    assert len(changed["staff_relation"]) == 8
    assert set(changed["classes"]) == set(original["classes"])
    direction_checks = []
    for relation, dictionaries in changed["classes"].items():
        assert changed["staff_relation"] < relation
        direction_checks.append({
            "representative_dictionary": dictionaries[0],
            "changed_staffing_implies_telemetry": True,
            "telemetry_implies_changed_staffing": False,
            "counterexample_requests": requests(relation - changed["staff_relation"])})
    return {"substantive_native_change": "Sable is eligible only for Birch; Rowan retains all four clients.",
            "staffing_native_configuration_count": len(changed["staff_configs"]),
            "changed_staffing_feasible_requests": requests(changed["staff_relation"]),
            "directions": direction_checks,
            "changed_staffing_equals_original_robust_telemetry_relation":
                changed["staff_relation"] == frozenset.intersection(*original["classes"])}


def main():
    analysis = analyze(SOURCE)
    staff = analysis["staff_relation"]
    assert len(analysis["staff_configs"]) == 21
    assert len(analysis["tele_configs"]) == 81
    assert staff == frozenset(q for q in UNIVERSE if q.bit_count() <= 2)
    assert len(analysis["native_tele_relation"]) == 10
    assert len(analysis["dictionaries"]) == 6
    assert len(analysis["classes"]) == 3
    assert all(len(dictionaries) == 2 for dictionaries in analysis["classes"].values())
    assert all(relation < staff for relation in analysis["classes"])
    robust = frozenset.intersection(*analysis["classes"])
    possible = frozenset.union(*analysis["classes"])
    assert len(robust) == 8 and possible == staff
    query = mask_of(("Maple", "Pine"), CLIENTS)
    staff_witnesses = [cfg for cfg in analysis["staff_configs"]
                      if (query & mask_of((c for c in cfg["worker_assignment"].values()
                                           if c != SOURCE["staffing"]["idle_label"]), CLIENTS)) == query]
    assert staff_witnesses
    class_reports = []
    for relation, dictionaries in analysis["classes"].items():
        silver_clients = {next(c for c in CLIENTS if dictionary[c] == "silver")
                          for dictionary in dictionaries}
        assert len(silver_clients) == 1
        silver_client = silver_clients.pop()
        assert silver_client != "Birch"
        forbidden_pair = next(iter(staff - relation))
        assert forbidden_pair.bit_count() == 2
        class_reports.append({
            "silver_client": silver_client,
            "consistent_installation_dictionaries": dictionaries,
            "forbidden_pair": names_of(forbidden_pair),
            "staffing_implies_telemetry": False,
            "telemetry_implies_staffing": True,
            "staffing_to_telemetry_counterexamples": requests(staff - relation),
            "telemetry_to_staffing_counterexamples": requests(relation - staff),
            "relation_analysis": relation_report(relation),
            "query_native_checks": [native_query_check(analysis, SOURCE, dictionary, query)
                                     for dictionary in dictionaries],
            "predicted_future_Willow_test": list(sole_test(SOURCE["telemetry"], dictionaries[0]["Willow"]))})
    class_reports.sort(key=lambda item: CLIENTS.index(item["silver_client"]))
    file_names = ["PROTOCOL.md", "inputs/transfer-native.md", "inputs/transfer-native.json",
                  "inputs/transfer_native.py"]
    report = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "authorized_input_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                                    for name in file_names},
        "baseline_lock": {"utc": "2026-12-05T18:21:52.356623+00:00",
                          "initial_derivation_sha256": "8de38025898e270718415d8894ba3a5e84244bc415358ce624cac9dd326459dc"},
        "native_counts": {"staffing": len(analysis["staff_configs"]),
                          "telemetry": len(analysis["tele_configs"])},
        "native_singleton_receiver_signatures": {
            c: list(sole_test(SOURCE["telemetry"], c)) for c in analysis["channels"]},
        "native_telemetry_feasible_active_channel_sets": [
            names_of(mask, analysis["channels"])
            for mask in sorted(analysis["native_tele_relation"], key=lambda x: (x.bit_count(), x))],
        "staffing_relation_analysis": relation_report(staff),
        "installation_interpretation_classes": class_reports,
        "robust_telemetry_requests": requests(robust),
        "possible_telemetry_requests": requests(possible),
        "selected_reader_query": names_of(query),
        "staffing_native_query_witnesses": staff_witnesses,
        "all_minimum_future_test_sets_for_selected_query": minimum_calibrations(analysis, SOURCE, query),
        "all_minimum_future_test_sets_for_entire_promise_family": minimum_calibrations(analysis, SOURCE),
        "native_staffing_baseline_cells": analysis["staff_configs"],
        "native_telemetry_baseline_atlas": baseline_atlas(analysis, SOURCE),
        "transported_redescription_control": redescription_check(analysis),
        "substantive_premise_control": premise_change_check(analysis),
        "all_checks_passed": True,
    }
    assert report["all_minimum_future_test_sets_for_selected_query"] == [["Willow"]]
    assert report["all_minimum_future_test_sets_for_entire_promise_family"] == [
        ["Maple", "Pine"], ["Maple", "Willow"], ["Pine", "Willow"]]
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
