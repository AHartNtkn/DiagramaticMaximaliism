#!/usr/bin/env python3
"""Independent oracle and input-boundary audit of Q186's synthesis program.

Run with Python 3 and no third-party packages:
    python3 audit_synthesis.py

The program under audit is imported only for its outputs.  Expected scalar
predicates, stable partitions, covers, and products are computed separately.
The evidence record is written beside this script.
"""

from __future__ import annotations

import copy
import itertools
import json
from pathlib import Path

from independent_verify import all_scalar_evidence, check_action, compose, fixtures
from synthesize import minimum_cover, synthesize
from build_evidence import figure_case_from_certificate

ROOT = Path(__file__).resolve().parent


def brute_cover(candidates: list[dict], full: int):
    best = None
    for selected in itertools.product((False, True), repeat=len(candidates)):
        family = tuple(i for i, bit in enumerate(selected) if bit)
        cover = 0
        cost = 0
        for i in family:
            cover |= candidates[i]["cover"]
            cost += candidates[i]["weight"]
        if cover == full:
            proposed = (cost, family)
            if best is None or proposed < best:
                best = proposed
    return best


def independent_partitions(n: int):
    """Enumerate all n^n vectors, then retain the unique canonical labels."""
    for vector in itertools.product(range(n), repeat=n):
        seen = {}
        canonical = []
        for value in vector:
            if value not in seen:
                seen[value] = len(seen)
            canonical.append(seen[value])
        if tuple(canonical) == vector:
            yield vector


def stable_partitions(table):
    n = len(table)
    answer = []
    examined = 0
    for partition in independent_partitions(n):
        examined += 1
        stable = all(
            partition[table[a][x]] == partition[table[a][y]]
            for a in range(n)
            for x in range(n)
            for y in range(n)
            if partition[x] == partition[y]
        )
        if stable:
            k = max(partition) + 1
            representatives = [partition.index(i) for i in range(k)]
            maps = [tuple(partition[table[a][x]] for x in representatives) for a in range(n)]
            answer.append((partition, maps))
    return examined, answer


def independent_cover(maps, pairs):
    result = 0
    for i, (a, b) in enumerate(pairs):
        if maps[a] != maps[b]:
            result |= 1 << i
    return result


def verify_profile_optimum(result, stable, pairs):
    candidates = [
        {"weight": max(partition) + 1, "cover": independent_cover(maps, pairs), "partition": partition}
        for partition, maps in stable
        if independent_cover(maps, pairs)
    ]
    optimum = brute_cover(candidates, (1 << len(pairs)) - 1)
    assert optimum is not None
    assert result["minimum_ports"] == optimum[0]
    expected = [list(candidates[i]["partition"]) for i in optimum[1]]
    assert result["selected_partitions"] == expected
    return {"independent_subset_search_candidates": len(candidates), "optimum": optimum[0]}


def audit_fixture(name, table, observations=None):
    n = len(table)
    spec = {"elements": [f"opaque-{1009 + 43*i}" for i in range(n)],
            "multiplication": [list(row) for row in table]}
    if observations is not None:
        spec["observations"] = observations
    result = synthesize(spec)
    obs = observations if observations is not None else [list(range(n))]
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)
             if any(o[a] != o[b] for o in obs)]
    assert result["required_pairs"] == pairs

    oracle = all_scalar_evidence(table)
    grouped = {tuple(item["truth"]): item for item in result["scalar"]["signatures"]}
    for entry in oracle:
        masks = sorted(sum(bit << i for i, bit in enumerate(p))
                       for p in entry["nonconstant_homomorphisms"])
        assert grouped[tuple(entry["truth"])]["predicates"] == masks
    rejection_checks = 0
    for rejection in result["scalar"]["rejections"]:
        mask = rejection["predicate_mask"]
        bits = [(mask >> i) & 1 for i in range(n)]
        witness0, witness1 = rejection["opposite_output_witnesses"]
        a, b = witness0
        c, d = witness1
        assert [bits[a], bits[b]] == rejection["input_bits"] == [bits[c], bits[d]]
        assert bits[table[a][b]] == 0 and bits[table[c][d]] == 1
        rejection_checks += 1

    examined, stable = stable_partitions(table)
    assert result["profiles"]["partitions_examined"] == examined
    actual = {tuple(candidate["partition"]): [tuple(f) for f in candidate["maps"]]
              for candidate in result["profiles"]["all_left_stable_partitions"]}
    assert actual == dict(stable)
    pure = verify_profile_optimum(result["profiles"], stable, pairs)
    initial = result["scalar"]["initial"]
    residual = [(a, b) for a, b in pairs if initial["codes"][a] == initial["codes"][b]]
    assert result["repair"]["residual_required_pairs"] == residual
    repaired = verify_profile_optimum(result["repair"], stable, residual)

    maps = [tuple(f) for f in result["repair"]["maps"]]
    codes = result["repair"]["codes"]
    truth = result["repair"]["truth"]
    assert check_action(table, maps)
    for a, b in pairs:
        assert maps[a] != maps[b] or codes[a] != codes[b]
    for a, b in itertools.product(range(n), repeat=2):
        assert compose(maps[a], maps[b]) == maps[table[a][b]]
        assert [truth[2*x+y] for x, y in zip(codes[a], codes[b])] == codes[table[a][b]]

    reads = result["design_table_reads"]
    assert reads["input_entries"] == n*n
    assert reads["scalar_search"] == ((1 << n) - 2)*n*n
    assert reads["context_search"] >= examined*n*n
    assert reads["total_after_input_loading"] == sum(
        reads[key] for key in ("validation", "scalar_search", "context_search", "certificate_checks_and_group_audit"))

    return result, {
        "native_only_input_keys": sorted(spec),
        "opaque_labels_used": True,
        "order": n,
        "all_16_scalar_truth_functions_matched_independent_oracle": True,
        "rejection_witnesses_checked": rejection_checks,
        "all_set_partitions_independently_examined": examined,
        "all_left_stable_partitions_independently_matched": len(stable),
        "pure_profile_minimum": pure,
        "residual_repair_minimum": repaired,
        "retained_bits": result["repair"]["retained_bits"],
        "all_native_products_checked": n*n,
        "metered_read_record_consistent": True,
        "design_table_reads": reads,
    }


def expect_rejection(spec, reason):
    try:
        synthesize(spec)
    except ValueError as error:
        return {"case": reason, "rejected": True, "message": str(error)}
    raise AssertionError(f"Invalid input was accepted: {reason}")


def audit_input_boundary(table):
    n = len(table)
    base = {"elements": [f"v{i}" for i in range(n)], "multiplication": [list(row) for row in table]}
    records = []
    for forbidden in ("target_medium", "action", "group_name", "renderer", "predicates", "switch_rule"):
        altered = dict(base, **{forbidden: "not an allowed input"})
        records.append(expect_rejection(altered, "forbidden field " + forbidden))
    changed = copy.deepcopy(base)
    changed["multiplication"][1][1] = 0
    records.append(expect_rejection(changed, "nonassociative product with the identity preserved"))
    changed = copy.deepcopy(base)
    changed["multiplication"] = [[0]*n for _ in range(n)]
    records.append(expect_rejection(changed, "no monoid identity"))
    changed = copy.deepcopy(base)
    changed["multiplication"][0][0] = n
    records.append(expect_rejection(changed, "out-of-range native index"))
    changed = copy.deepcopy(base)
    changed["multiplication"][0][0] = False
    records.append(expect_rejection(changed, "Boolean is not an integer native index"))
    changed = copy.deepcopy(base)
    changed["elements"][1] = changed["elements"][0]
    records.append(expect_rejection(changed, "duplicate native labels"))
    changed = dict(base, observations=[[0]])
    records.append(expect_rejection(changed, "incorrect observation arity"))
    return records


def audit_dp():
    options = [{"cover": mask, "weight": weight} for mask in range(8) for weight in (1, 2)]
    count = 0
    for chosen in itertools.product(options, repeat=3):
        candidates = list(chosen)
        expected = brute_cover(candidates, 7)
        actual = minimum_cover(candidates, 7)
        if expected is None:
            assert actual["minimum"] is None and actual["families"] == []
        else:
            assert (actual["minimum"], tuple(actual["families"][0])) == expected
        count += 1
    empty = minimum_cover([], 0)
    assert empty["minimum"] == 0 and empty["families"] == [[]]
    return {"three_candidate_problems_exhaustively_checked": count,
            "coverage_universe_size": 3, "candidate_weights": [1, 2],
            "both_cost_and_lexicographic_witness_matched": True,
            "empty_demand_checked": True}


def audit_figure_factory(certificate):
    """The adapter gets opaque names and no native type or selected-kind hint."""
    names = [f"unlisted-label-{71 + 29*i}" for i in range(len(certificate["elements"]))]
    minimal = {"elements": names, "repair": copy.deepcopy(certificate["repair"]),
               "scalar": {"initial": copy.deepcopy(certificate["scalar"]["initial"])}}
    # In particular this synthetic certificate has neither a group identifier,
    # selected_kind, multiplication table, nor the pure-profile comparison.
    drawing = figure_case_from_certificate(minimal, case_id="unlisted-use",
        title="An unnamed native computation", labels=None,
        demos=[{"left": names[0], "right": names[0], "expected": names[0]}],
        obstruction="The certificate determines all operational drawing data.")
    repair = certificate["repair"]
    ports, bits = repair["minimum_ports"], repair["retained_bits"]
    expected_mode = "hybrid" if ports and bits else "transport" if ports else "scalar"
    assert drawing["mode"] == expected_mode
    assert len(drawing["ports"]) == (ports if ports else bits)
    for i, element in enumerate(drawing["elements"]):
        assert element["id"] == names[i] == element["label"]
        if ports:
            assert element["map"] == repair["maps"][i]
            assert element["baseline"] == certificate["scalar"]["initial"]["codes"][i]
        else:
            assert "map" not in element
        if expected_mode != "transport":
            assert element["bits"] == repair["codes"][i]
            assert drawing["truth"] == repair["truth"]
        else:
            assert "bits" not in element
    assert "comparison" not in drawing
    return {"unnamed_source_and_case_id": True, "minimum_certificate_fields_only": True,
            "native_multiplication_and_selected_kind_absent": True,
            "derived_mode": expected_mode, "derived_positions": ports,
            "derived_retained_bits": bits, "all_maps_bits_and_baselines_matched": True}


def main():
    tables = fixtures()
    cases, derived = {}, {}
    for name, table in tables.items():
        derived[name], cases[name] = audit_fixture(name, table)
        saved_input = json.loads((ROOT / "inputs" / f"{name.lower()}.json").read_text())
        assert saved_input["multiplication"] == [list(row) for row in table]
        assert set(saved_input) == {"elements", "multiplication"}
    derived["S3-parity"], cases["S3-parity"] = audit_fixture(
        "S3-parity", tables["S3"], [[a//3 for a in range(6)]])

    for native in range(6):
        i, b = native % 3, native // 3
        assert derived["S3"]["repair"]["maps"][native] == [(i + (-1)**b*t) % 3 for t in range(3)]
        assert derived["C6"]["repair"]["maps"][native] == [(i+t) % 3 for t in range(3)]
        assert derived["C6"]["repair"]["codes"][native] == [b]

    expected = {"S3": (3, 0), "C6": (3, 1), "M4": (2, 0), "V4": (0, 2), "S3-parity": (0, 1)}
    for name, (ports, bits) in expected.items():
        assert derived[name]["repair"]["minimum_ports"] == ports
        assert derived[name]["repair"]["retained_bits"] == bits

    union4 = tuple(tuple(a | b for b in range(4)) for a in range(4))
    union_result, union_record = audit_fixture("union4", union4)
    action3 = ((0, 1, 2), (0, 0, 2), (0, 1, 0), (0, 0, 0))
    assert check_action(union4, action3) and len(set(action3)) == 4
    assert union_result["profiles"]["minimum_ports"] == 4
    all_two_state_maps = tuple(itertools.product(range(2), repeat=2))
    faithful_degree2 = sum(check_action(union4, ((0, 1),) + rest) and len(set(((0, 1),) + rest)) == 4
                           for rest in itertools.product(all_two_state_maps, repeat=3))
    assert faithful_degree2 == 0

    mutation = [tuple(f) for f in derived["S3"]["repair"]["maps"]]
    mutation[1] = mutation[0]
    assert not check_action(tables["S3"], mutation)
    report = {
        "status": "all synthesis audits passed",
        "fixtures": cases,
        "selected_repair_sizes": expected,
        "S3_and_C6_native_decoder_formulas_checked_for_every_element": True,
        "input_boundary_checks": audit_input_boundary(tables["S3"]),
        "dynamic_programming_audit": audit_dp(),
        "generic_figure_factory_checks": {
            name: audit_figure_factory(certificate) for name, certificate in derived.items()
        },
        "corrupted_S3_action_rejected_by_independent_product_checker": True,
        "monoid_scope_counterexample": {
            "operation": "bitwise union on 0,1,2,3",
            "pure_disjoint_cyclic_quotient_minimum": union_result["profiles"]["minimum_ports"],
            "faithful_three_state_action": action3,
            "faithful_actions_on_two_states": faithful_degree2,
            "arbitrary_faithful_action_minimum": 3,
            "selected_original_binary_sites": union_result["repair"]["retained_bits"],
            "independent_partition_audit": union_record,
        },
    }
    target = ROOT / "validator_evidence.json"
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "output": str(target),
                      "native_product_checks": sum(record["all_native_products_checked"] for record in cases.values()),
                      "input_rejections_checked": len(report["input_boundary_checks"]),
                      "DP_problems_checked": report["dynamic_programming_audit"]["three_candidate_problems_exhaustively_checked"]}, indent=2))


if __name__ == "__main__":
    main()
