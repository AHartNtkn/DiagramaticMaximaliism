#!/usr/bin/env python3
"""Exhaustively verify the finite claims in the Q197 construction.

Run:
    python3 Q197-verify.py --output Q197-verification.json

Only the Python standard library is required.  The teaching-set calculations
concern a designer who knows the intended dictionary and selects demonstrations
for that dictionary.  They do not claim a three-query learner for every unknown
dictionary.

Optional material validation accepts a JSON file of this form:
    {
      "points": [
        {"id": "A", "x": 0, "y": 0, "value": 1},
        {"id": "B", "x": 1, "y": 0, "value": 2},
        {"id": "C", "x": 2, "y": 0, "value": 4},
        {"id": "D", "x": 0, "y": 1, "value": 3},
        {"id": "E", "x": 1, "y": 1, "value": 6},
        {"id": "F", "x": 2, "y": 1, "value": 12}
      ],
      "observations": [
        {"inputs": ["A", "B"], "output": "A"},
        {"inputs": ["C", "D"], "output": "A"},
        {"inputs": ["C", "E"], "output": "B"}
      ]
    }
All positions are logical grid coordinates; the validator compares them with
the construction, independently computes each flash, and repeats inference.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path
import time


POINTS = ("A", "B", "C", "D", "E", "F")
COORDS = ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def divisors(n: int) -> tuple[int, ...]:
    return tuple(d for d in range(1, n + 1) if n % d == 0)


def gcd_from_divisibility(a: int, b: int, domain: tuple[int, ...]) -> int:
    common = tuple(d for d in domain if a % d == 0 and b % d == 0)
    greatest = tuple(d for d in common if all(d % c == 0 for c in common))
    require(len(greatest) == 1, "The selected domain has no unique gcd.")
    return greatest[0]


def lcm_from_divisibility(a: int, b: int, domain: tuple[int, ...]) -> int:
    common = tuple(d for d in domain if d % a == 0 and d % b == 0)
    least = tuple(d for d in common if all(c % d == 0 for c in common))
    require(len(least) == 1, "The selected domain has no unique lcm.")
    return least[0]


def signature(
    values: tuple[int, ...], queries: tuple[tuple[int, int], ...]
) -> tuple[int, ...]:
    reverse = {value: index for index, value in enumerate(values)}
    return tuple(reverse[math.gcd(values[i], values[j])] for i, j in queries)


def dictionary_json(values: tuple[int, ...], names=POINTS) -> dict[str, int]:
    return dict(zip(names, values))


def observation_json(query: tuple[int, int], output: int, names=POINTS) -> dict:
    i, j = query
    return {"inputs": [names[i], names[j]], "output": names[output]}


def infer_transcript(
    hypotheses: tuple[tuple[int, ...], ...],
    observations: tuple[tuple[int, int, int], ...],
) -> tuple[list[int], tuple[tuple[int, ...], ...]]:
    survivors = hypotheses
    counts = [len(survivors)]
    for i, j, result in observations:
        survivors = tuple(
            h for h in survivors if math.gcd(h[i], h[j]) == h[result]
        )
        counts.append(len(survivors))
    return counts, survivors


def verify_domain_and_coordinate_laws() -> dict:
    domain = divisors(12)
    target = tuple(2**x * 3**y for x, y in COORDS)
    require(set(target) == set(domain), "The grid is not bijective onto D12.")
    value_to_coord = dict(zip(target, COORDS))
    coordinate_to_value = dict(zip(COORDS, target))
    counts = {"gcd": 0, "lcm": 0, "divisibility": 0}
    tables = {"gcd": [], "lcm": []}
    for a in domain:
        gcd_row, lcm_row = [], []
        for b in domain:
            native_gcd = gcd_from_divisibility(a, b, domain)
            native_lcm = lcm_from_divisibility(a, b, domain)
            require(native_gcd == math.gcd(a, b), "Independent gcd checks differ.")
            require(native_lcm == a * b // math.gcd(a, b), "Independent lcm checks differ.")
            ax, ay = value_to_coord[a]
            bx, by = value_to_coord[b]
            require(
                coordinate_to_value[(min(ax, bx), min(ay, by))] == native_gcd,
                "Coordinatewise minimum failed.",
            )
            require(
                coordinate_to_value[(max(ax, bx), max(ay, by))] == native_lcm,
                "Coordinatewise maximum failed.",
            )
            require((b % a == 0) == (ax <= bx and ay <= by), "Coordinate order failed.")
            for operation in counts:
                counts[operation] += 1
            gcd_row.append(native_gcd)
            lcm_row.append(native_lcm)
        tables["gcd"].append(gcd_row)
        tables["lcm"].append(lcm_row)
    return {
        "source": {"modulus": 12, "divisors": list(domain)},
        "intended_dictionary": dictionary_json(target),
        "logical_coordinates": {p: list(c) for p, c in zip(POINTS, COORDS)},
        "ordered_pairs_verified_per_law": counts,
        "native_tables_in_divisor_order": tables,
    }


def verify_teaching_sets() -> dict:
    domain = divisors(12)
    hypotheses = tuple(itertools.permutations(domain))
    target = tuple(2**x * 3**y for x, y in COORDS)
    queries = tuple(itertools.combinations(range(len(domain)), 2))
    target_signature = signature(target, queries)
    signatures = tuple(signature(h, queries) for h in hypotheses)
    all_mask = (1 << len(hypotheses)) - 1
    query_masks = tuple(
        sum(1 << h for h, sig in enumerate(signatures) if sig[q] == target_signature[q])
        for q in range(len(queries))
    )
    anchor_masks = tuple(
        sum(1 << h for h, values in enumerate(hypotheses) if values[i] == target[i])
        for i in range(len(domain))
    )

    transcript = ((0, 1, 0), (2, 3, 0), (2, 4, 1))
    counts, survivors = infer_transcript(hypotheses, transcript)
    require(counts == [720, 288, 28, 1], "Unexpected transcript counts.")
    require(survivors == (target,), "The intended dictionary is not uniquely inferred.")
    touched = set(itertools.chain.from_iterable(transcript))
    untouched = sorted(set(range(len(domain))) - touched)
    require(untouched == [5], "The held-out dot F was used in a demonstration.")
    full_table_survivors = tuple(h for h, sig in zip(hypotheses, signatures) if sig == target_signature)
    require(len(full_table_survivors) == 1, "D12 unexpectedly has a gcd automorphism.")

    probe_subsets = {}
    probe_records = []
    successful_minimal_sets = []
    for count in range(4):
        records = []
        successes = []
        minimum_survivors = len(hypotheses)
        for subset in itertools.combinations(range(len(queries)), count):
            mask = all_mask
            for q in subset:
                mask &= query_masks[q]
            cardinality = mask.bit_count()
            minimum_survivors = min(minimum_survivors, cardinality)
            records.append((subset, mask))
            if cardinality == 1:
                successes.append(subset)
        probe_subsets[count] = records
        probe_records.append({
            "probe_count": count,
            "subsets_checked": len(records),
            "identifying_subsets": len(successes),
            "minimum_surviving_dictionaries": minimum_survivors,
        })
        if successes and not successful_minimal_sets:
            successful_minimal_sets = successes
    require(
        [r["identifying_subsets"] for r in probe_records] == [0, 0, 0, 7],
        "The minimum teaching-set calculation differs.",
    )
    require(
        [r["minimum_surviving_dictionaries"] for r in probe_records] == [720, 36, 2, 1],
        "The probe survivor minima differ.",
    )

    feasible = []
    anchor_probe_records = []
    for anchor_count in range(7):
        for probe_count in range(4):
            success_count = 0
            first_example = None
            for anchors in itertools.combinations(range(len(domain)), anchor_count):
                anchor_mask = all_mask
                for anchor in anchors:
                    anchor_mask &= anchor_masks[anchor]
                for probes, probe_mask in probe_subsets[probe_count]:
                    if (anchor_mask & probe_mask).bit_count() == 1:
                        success_count += 1
                        if first_example is None:
                            first_example = {
                                "anchors": {POINTS[i]: target[i] for i in anchors},
                                "probes": [
                                    observation_json(queries[q], target_signature[q])
                                    for q in probes
                                ],
                            }
            record = {
                "anchor_count": anchor_count,
                "probe_count": probe_count,
                "identifying_combinations": success_count,
            }
            if first_example is not None:
                record["example"] = first_example
                feasible.append((anchor_count, probe_count))
            anchor_probe_records.append(record)
    frontier = [
        pair for pair in feasible
        if not any(
            other != pair and other[0] <= pair[0] and other[1] <= pair[1]
            for other in feasible
        )
    ]
    require(frontier == [(0, 3), (1, 2), (3, 1), (5, 0)], "The Pareto frontier differs.")
    held_out_lcm = lcm_from_divisibility(target[2], target[3], domain)
    require(held_out_lcm == target[5] == 12, "The held-out lcm response failed.")
    return {
        "scope": "Minimum teacher-selected certificates for the intended dictionary; not worst-case learner query complexity.",
        "initial_dictionary_count": len(hypotheses),
        "unordered_distinct_pair_queries": len(queries),
        "transcript": [observation_json((i, j), out) for i, j, out in transcript],
        "survivor_counts": counts,
        "surviving_dictionary": dictionary_json(survivors[0]),
        "full_gcd_table_survivors": len(full_table_survivors),
        "untouched_points": [POINTS[i] for i in untouched],
        "held_out_use": {"operation": "lcm", "inputs": ["C", "D"], "native_inputs": [4, 3], "output": "F", "native_result": held_out_lcm},
        "probe_subset_enumeration": probe_records,
        "all_minimal_three_probe_certificates": [
            [observation_json(queries[q], target_signature[q]) for q in subset]
            for subset in successful_minimal_sets
        ],
        "anchor_probe_enumeration": anchor_probe_records,
        "anchor_probe_pareto_frontier": [list(pair) for pair in frontier],
        "positive_weight_cost": "min(3*g, a+2*g, 3*a+g, 5*a)",
    }


def verify_d6_ambiguity() -> dict:
    domain = divisors(6)
    names = ("A", "B", "C", "D")
    target = (1, 2, 3, 6)
    hypotheses = tuple(itertools.permutations(domain))
    queries = tuple(itertools.combinations(range(len(domain)), 2))
    counts, survivors = infer_transcript(hypotheses, ((1, 2, 0),))
    target_signature = signature(target, queries)
    full_survivors = tuple(h for h in hypotheses if signature(h, queries) == target_signature)
    anchored = tuple(h for h in survivors if h[1] == 2)
    require(counts == [24, 2], "Unexpected D6 one-probe count.")
    require(set(survivors) == set(full_survivors), "The one flash did not determine the full visible gcd operation.")
    require(len(full_survivors) == 2, "Unexpected D6 automorphism count.")
    require(anchored == (target,), "The prime anchor did not resolve the ambiguity.")
    native_swap = {1: 1, 2: 3, 3: 2, 6: 6}
    checks = 0
    for a, b in itertools.product(domain, repeat=2):
        require(
            native_swap[math.gcd(a, b)] == math.gcd(native_swap[a], native_swap[b]),
            "The proposed native swap is not a gcd automorphism.",
        )
        require(
            native_swap[lcm_from_divisibility(a, b, domain)]
            == lcm_from_divisibility(native_swap[a], native_swap[b], domain),
            "The proposed native swap is not an lcm automorphism.",
        )
        checks += 1
    return {
        "divisors": list(domain),
        "probe": observation_json((1, 2), 0, names),
        "survivor_counts": counts,
        "surviving_dictionaries": [dictionary_json(h, names) for h in survivors],
        "full_gcd_table_survivors": len(full_survivors),
        "native_swap": native_swap,
        "swap_gcd_equations_checked": checks,
        "swap_lcm_equations_checked": checks,
        "named_prime_anchor": {"B": 2},
        "survivors_after_prime_anchor": len(anchored),
        "survivors_after_bottom_anchor": sum(h[0] == 1 for h in survivors),
        "survivors_after_top_anchor": sum(h[3] == 6 for h in survivors),
        "visible_gcd_prediction_identified_without_prime_anchor": True,
        "visible_lcm_prediction_identified_without_prime_anchor": True,
        "native_prime_identity_identified_without_prime_anchor": False,
    }


def verify_cycle_control() -> list[dict]:
    results = []
    for n in range(3, 9):
        counts = {
            "all_bijections": 0,
            "after_one_named_state": 0,
            "after_two_consecutive_named_states": 0,
            "adjacent_consistent_direction": 0,
            "structural_after_named_state": 0,
            "structural_after_direction": 0,
        }
        for permutation in itertools.permutations(range(n)):
            counts["all_bijections"] += 1
            if permutation[0] == 0:
                counts["after_one_named_state"] += 1
                if permutation[1] == 1:
                    counts["after_two_consecutive_named_states"] += 1
            steps = tuple(
                (permutation[(i + 1) % n] - permutation[i]) % n
                for i in range(n)
            )
            structural = all(step == 1 for step in steps) or all(step == n - 1 for step in steps)
            if structural:
                counts["adjacent_consistent_direction"] += 1
                if permutation[0] == 0:
                    counts["structural_after_named_state"] += 1
                    if permutation[1] == 1:
                        counts["structural_after_direction"] += 1
        require(counts["all_bijections"] == math.factorial(n), "Incorrect unrestricted cycle count.")
        require(counts["after_one_named_state"] == math.factorial(n - 1), "Incorrect single-anchor cycle count.")
        require(counts["after_two_consecutive_named_states"] == math.factorial(n - 2), "Incorrect two-anchor cycle count.")
        require(counts["adjacent_consistent_direction"] == 2 * n, "Incorrect dihedral cycle count.")
        require(counts["structural_after_named_state"] == 2, "Incorrect cycle orientation ambiguity.")
        require(counts["structural_after_direction"] == 1, "Incorrect resolved cycle count.")
        results.append({
            "n": n,
            **counts,
            "uniform_prior_information_of_structural_restriction_bits": math.log2(math.factorial(n) / (2 * n)),
            "information_warning": "This is prior-dependent event information, not a minimum literal instruction length.",
        })
    return results


def verify_rearrangements() -> dict:
    domain = divisors(12)
    hypotheses = tuple(itertools.permutations(domain))
    target = tuple(2**x * 3**y for x, y in COORDS)
    transcript = ((0, 1, 0), (2, 3, 0), (2, 4, 1))
    coordinate_index = {coord: i for i, coord in enumerate(COORDS)}
    transformations = {
        "horizontal_mirror": {
            "forward": lambda x, y: (2 - x, y),
            "inverse": lambda x, y: (2 - x, y),
            "decoder": "value(x,y) = 2**(2-x) * 3**y",
        },
        "upper_row_cyclic_shift": {
            "forward": lambda x, y: ((x + y) % 3, y),
            "inverse": lambda x, y: ((x - y) % 3, y),
            "decoder": "value(x,y) = 2**((x-y) % 3) * 3**y",
        },
    }
    output = {}
    for name, transform in transformations.items():
        sigma = tuple(coordinate_index[transform["forward"](*coord)] for coord in COORDS)
        require(sorted(sigma) == list(range(6)), "A rearrangement is not bijective.")
        values = [None] * len(target)
        for i, destination in enumerate(sigma):
            values[destination] = target[i]
        values = tuple(values)
        transformed_transcript = tuple((sigma[i], sigma[j], sigma[k]) for i, j, k in transcript)
        counts, survivors = infer_transcript(hypotheses, transformed_transcript)
        require(counts == [720, 288, 28, 1], "Rearrangement altered acquisition counts.")
        require(survivors == (values,), "Rearrangement inferred the wrong dictionary.")
        for value, coordinate in zip(values, COORDS):
            x, y = transform["inverse"](*coordinate)
            require(value == 2**x * 3**y, "The concise rearrangement decoder failed.")
        operation_checks = {"gcd": 0, "lcm": 0}
        for i, j in itertools.product(range(6), repeat=2):
            x1, y1 = transform["inverse"](*COORDS[i])
            x2, y2 = transform["inverse"](*COORDS[j])
            for operation, extremum in (("gcd", min), ("lcm", max)):
                native_coordinate = (extremum(x1, x2), extremum(y1, y2))
                display_coordinate = transform["forward"](*native_coordinate)
                result = values[coordinate_index[display_coordinate]]
                expected = (
                    math.gcd(values[i], values[j]) if operation == "gcd"
                    else values[i] * values[j] // math.gcd(values[i], values[j])
                )
                require(result == expected, "A rearranged operation law failed.")
                operation_checks[operation] += 1
        output[name] = {
            "dictionary": dictionary_json(values),
            "point_permutation": {POINTS[i]: POINTS[sigma[i]] for i in range(6)},
            "concise_decoder": transform["decoder"],
            "transcript": [observation_json((i, j), k) for i, j, k in transformed_transcript],
            "survivor_counts": counts,
            "operation_equations_checked": operation_checks,
        }
    return output


def verify_optional_materials(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    records = data["points"]
    require(len(records) == 6, "Material file must have six points.")
    by_id = {record["id"]: record for record in records}
    require(set(by_id) == set(POINTS), "Material point IDs must be A through F.")
    expected_values = tuple(2**x * 3**y for x, y in COORDS)
    for i, point in enumerate(POINTS):
        record = by_id[point]
        require((record["x"], record["y"]) == COORDS[i], "Material coordinates differ.")
        require(record["value"] == expected_values[i], "Material dictionary differs.")
    observations = tuple(
        (
            POINTS.index(record["inputs"][0]),
            POINTS.index(record["inputs"][1]),
            POINTS.index(record["output"]),
        )
        for record in data["observations"]
    )
    require(observations == ((0, 1, 0), (2, 3, 0), (2, 4, 1)), "Material transcript differs.")
    hypotheses = tuple(itertools.permutations(divisors(12)))
    counts, survivors = infer_transcript(hypotheses, observations)
    require(survivors == (expected_values,), "Material observations do not identify the grid.")
    return {"path": str(path.resolve()), "verified": True, "survivor_counts": counts}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=Path("Q197-verification.json"))
    parser.add_argument("--materials", type=Path, help="Optionally validate figure data using the documented schema.")
    args = parser.parse_args()
    started = time.perf_counter()
    result = {
        "status": "all checks passed",
        "domain_and_coordinate_laws": verify_domain_and_coordinate_laws(),
        "teaching": verify_teaching_sets(),
        "changed_source_d6": verify_d6_ambiguity(),
        "cycle_control": verify_cycle_control(),
        "rearrangements": verify_rearrangements(),
    }
    if args.materials is not None:
        result["material_validation"] = verify_optional_materials(args.materials)
    result["elapsed_seconds"] = round(time.perf_counter() - started, 6)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "output": str(args.output.resolve()),
        "elapsed_seconds": result["elapsed_seconds"],
        "survivor_counts": result["teaching"]["survivor_counts"],
        "minimum_probe_count": 3,
        "minimum_three_probe_certificates": len(result["teaching"]["all_minimal_three_probe_certificates"]),
        "anchor_probe_pareto_frontier": result["teaching"]["anchor_probe_pareto_frontier"],
    }, indent=2))


if __name__ == "__main__":
    main()
