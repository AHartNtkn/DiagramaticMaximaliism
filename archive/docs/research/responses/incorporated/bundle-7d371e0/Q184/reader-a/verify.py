#!/usr/bin/env python3
"""Offline verification using only this reader's preserved native records.

No evaluator, network, private table, or other reader is accessed. The complete
tables below are deductions from the initial 36 records and the declared laws.
Run: python3 reader-a/verify.py --output reader-a/offline-result.json
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from itertools import permutations, product
import json
from math import factorial, gcd
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def record_key(record):
    assert record["source"] == "A"
    assert set(record) == {"source", "operation", "args", "value"}
    assert len(record["args"]) == 2
    return record["operation"], *record["args"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    initial_path = ROOT / "work/states/000/state.json"
    initial = read_json(initial_path)
    current = read_json(ROOT / "work/state.json")
    assert initial["role"] == current["role"] == "reader_a"
    assert initial["source"] == current["source"] == "A"
    labels = initial["schema"]["elements"]
    assert len(labels) == len(set(labels)) == 9
    observations = {record_key(r): r["value"] for r in initial["records"]}
    assert len(observations) == len(initial["records"]) == 36

    # Identify the additive identity from an acquired full identity slice.
    zero_candidates = [
        z for z in labels
        if all(observations.get(("sum", z, x)) == x for x in labels)
    ]
    assert len(zero_candidates) == 1
    zero = zero_candidates[0]
    generator = "a4"
    assert generator != zero
    # g*u=g identifies the multiplicative unit by cancellation in the field.
    one_candidates = [
        x for x in labels if observations.get(("product", generator, x)) == generator
    ]
    assert len(one_candidates) == 1
    one = one_candidates[0]

    powers = []
    cursor = one
    while cursor not in powers:
        powers.append(cursor)
        cursor = observations["product", generator, cursor]
    assert cursor == one
    assert len(powers) == 8 and set(powers) == set(labels) - {zero}
    exponent = {x: i for i, x in enumerate(powers)}

    def mul(x: str, y: str) -> str:
        if x == zero or y == zero:
            return zero
        return powers[(exponent[x] + exponent[y]) % 8]

    def inverse(x: str) -> str:
        assert x != zero
        return powers[-exponent[x] % 8]

    def add(x: str, y: str) -> str:
        if x == zero:
            return y
        # x=s*g, hence x+y=s*(g+s^(-1)*y) by distributivity.
        scale = mul(x, inverse(generator))
        inner = mul(inverse(scale), y)
        return mul(scale, observations["sum", generator, inner])

    # Independent additive coordinates from the three acquired translation
    # cycles, using g^4=-1=2, proved in RESULT.md.
    constants = [zero, one, powers[4]]
    coordinates = {}
    from_coordinates = {}
    for c, seed in enumerate(constants):
        x = seed
        for d in range(3):
            assert x not in coordinates
            coordinates[x] = (c, d)
            from_coordinates[c, d] = x
            x = observations["sum", generator, x]
        assert x == seed
    assert set(coordinates) == set(labels)
    assert coordinates[mul(generator, generator)] == (1, 2)

    for x, y in product(labels, repeat=2):
        c, d = coordinates[x]
        e, f = coordinates[y]
        assert add(x, y) == from_coordinates[(c + e) % 3, (d + f) % 3]
        assert mul(x, y) == from_coordinates[
            (c * e + d * f) % 3, (c * f + d * e + 2 * d * f) % 3
        ]
        assert add(x, y) == add(y, x)
        assert mul(x, y) == mul(y, x)
    for x, y, z in product(labels, repeat=3):
        assert add(add(x, y), z) == add(x, add(y, z))
        assert mul(mul(x, y), z) == mul(x, mul(y, z))
        assert mul(x, add(y, z)) == add(mul(x, y), mul(x, z))
    for x in labels:
        assert add(zero, x) == x and mul(one, x) == x
        assert add(x, add(x, x)) == zero
        assert any(add(x, y) == zero for y in labels)
        if x != zero:
            assert mul(x, inverse(x)) == one

    # Retain the distinction between acquired records and the deduced tables.
    for r in current["records"]:
        operation, x, y = record_key(r)
        actual = {"sum": add, "product": mul}[operation](x, y)
        assert actual == r["value"], (r, actual)
    assert len(current["records"]) == 39

    # Unrestricted enumeration of every permutation of the nine native names.
    index = {x: i for i, x in enumerate(labels)}
    indices = tuple(range(9))
    pairs = list(product(indices, repeat=2))
    mul_table = [[index[mul(x, y)] for y in labels] for x in labels]
    add_table = [[index[add(x, y)] for y in labels] for x in labels]
    product_automorphisms = []
    arithmetic_automorphisms = []
    permutations_checked = 0
    for p in permutations(indices):
        permutations_checked += 1
        if not all(p[mul_table[i][j]] == mul_table[p[i]][p[j]] for i, j in pairs):
            continue
        native_map = {x: labels[p[index[x]]] for x in labels}
        product_automorphisms.append(native_map)
        if all(p[add_table[i][j]] == add_table[p[i]][p[j]] for i, j in pairs):
            arithmetic_automorphisms.append(native_map)
    assert permutations_checked == factorial(9)

    def power_map(k: int):
        return {
            x: zero if x == zero else powers[k * exponent[x] % 8]
            for x in labels
        }

    candidate_maps = {k: power_map(k) for k in range(8) if gcd(k, 8) == 1}
    assert len(product_automorphisms) == 4
    assert all(m in product_automorphisms for m in candidate_maps.values())
    assert len(arithmetic_automorphisms) == 2
    assert candidate_maps[1] in arithmetic_automorphisms
    assert candidate_maps[3] in arithmetic_automorphisms
    witnesses = []
    for k, mapping in candidate_maps.items():
        left = mapping[add(generator, one)]
        right = add(mapping[generator], mapping[one])
        failures = [
            (x, y) for x, y in product(labels, repeat=2)
            if mapping[add(x, y)] != add(mapping[x], mapping[y])
        ]
        witnesses.append({
            "exponent": k,
            "map": mapping,
            "preserves_sum": len(failures) == 0,
            "additivity_failure_count_among_81_ordered_pairs": len(failures),
            "witness_pair": [generator, one],
            "image_of_sum": left,
            "sum_of_images": right,
        })
    assert [w["exponent"] for w in witnesses if w["preserves_sum"]] == [1, 3]

    # Check every saved frame against its own original manifest, without
    # invoking the author renderer. Replay is separately retained.
    frame_count = 0
    for state_dir in sorted((ROOT / "work/states").iterdir()):
        if not state_dir.is_dir():
            continue
        manifest = read_json(state_dir / "manifest.json")
        for name, expected in manifest["sha256"].items():
            assert digest(state_dir / name) == expected, (state_dir, name)
        frame_count += 1

    acquisitions = []
    charged = initial["charged_requests"]
    current_by_key = {record_key(r): r["value"] for r in current["records"]}
    for acq in sorted((ROOT / "work/acquisitions").iterdir()):
        if not acq.is_dir():
            continue
        before = read_json(acq / "before-query.json")
        metadata = read_json(acq / "query-stdout.txt")
        native = [json.loads(s) for s in (acq / "native.jsonl").read_text().splitlines()]
        requests = read_json(acq / "requests.json")
        assert before["role"] == metadata["role"] == "reader_a"
        assert before["source"] == metadata["source"] == "A"
        assert before["charged_requests_before"] == charged
        assert before["requested"] == requests
        assert before["prediction"] and before["reason"]
        assert not before["explicit_repeat"]
        assert before["cached_cells_used_without_query"] == 0
        assert metadata["requests_sha256"] == digest(acq / "requests.json")
        assert metadata["records_sha256"] == digest(acq / "native.jsonl")
        assert metadata["record_count"] == metadata["charged_this_call"] == len(native) == 1
        assert metadata["status_counts"] == {"ok": 1}
        assert len(requests) == len(native)
        for request, r in zip(requests, native):
            assert request["operation"] == r["operation"]
            assert request["args"] == r["args"]
            assert current_by_key[record_key(r)] == r["value"]
        charged += metadata["charged_this_call"]
        assert metadata["budget_used"] == charged
        assert metadata["budget_remaining"] == 256 - charged
        acquisitions.append({
            "sequence": acq.name,
            "utc_before_query": before["utc"],
            "prediction": before["prediction"],
            "request": requests[0],
            "response": native[0],
            "budget_used": metadata["budget_used"],
        })
    assert len(acquisitions) == 3
    assert charged == current["charged_requests"] == 39

    result = {
        "verified_utc": datetime.now(timezone.utc).isoformat(),
        "status": "all assertions passed",
        "read_scope": "reader-a only; no native evaluator or network call",
        "initial_state_sha256": digest(initial_path),
        "initial_native_records": len(initial["records"]),
        "zero": zero,
        "one": one,
        "generator": generator,
        "powers_0_through_7": powers,
        "coordinates_c_plus_d_g": coordinates,
        "table_status": "deduced from initial 36 records and declared laws, not acquired full native tables",
        "deduced_sum_table_row_and_column_order": labels,
        "deduced_sum_table": [[add(x, y) for y in labels] for x in labels],
        "deduced_product_table_row_and_column_order": labels,
        "deduced_product_table": [[mul(x, y) for y in labels] for x in labels],
        "all_acquired_records_checked": len(current["records"]),
        "law_check_ordered_pairs": 81,
        "law_check_ordered_triples": 729,
        "permutations_checked": permutations_checked,
        "product_automorphism_count": len(product_automorphisms),
        "arithmetic_automorphism_count": len(arithmetic_automorphisms),
        "candidates_and_witnesses": witnesses,
        "frame_manifests_verified": frame_count,
        "acquisitions": acquisitions,
        "charged_requests": charged,
        "remaining_requests": 256 - charged,
    }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        key: result[key] for key in (
            "status", "initial_native_records", "all_acquired_records_checked",
            "permutations_checked", "product_automorphism_count",
            "arithmetic_automorphism_count", "frame_manifests_verified",
            "charged_requests", "remaining_requests",
        )
    }, indent=2))


if __name__ == "__main__":
    main()
