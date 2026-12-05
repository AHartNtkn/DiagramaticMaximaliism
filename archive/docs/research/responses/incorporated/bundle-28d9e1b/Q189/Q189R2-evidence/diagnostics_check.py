#!/usr/bin/env python3
"""Independent finite controls for the report's separating continuations.

Run with Python 3.10 or later from any working directory. Only the standard
library and the delivered discovery engine are used.
"""

from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path

from q189_discovery import AffineRelation


ROOT = Path(__file__).resolve().parent


def interval(history):
    """Read a native duration history as its length and exact boundary set."""
    elapsed = 0
    boundaries = {0}
    for duration in history:
        if duration not in (2, 3):
            raise ValueError("The native event durations are exactly 2 and 3")
        elapsed += duration
        boundaries.add(elapsed)
    return elapsed, frozenset(boundaries)


def concatenate(left, right):
    duration, boundaries = left
    other_duration, other_boundaries = right
    return (duration + other_duration,
            boundaries | frozenset(duration + t for t in other_boundaries))


def duration_checks():
    histories = [word for n in range(6) for word in product((2, 3), repeat=n)]
    pair_checks = 0
    for left in histories:
        for right in histories:
            assert interval(left + right) == concatenate(interval(left), interval(right))
            pair_checks += 1
    first, second = interval((2, 2, 2)), interval((3, 3))
    assert first == (6, frozenset((0, 2, 4, 6)))
    assert second == (6, frozenset((0, 3, 6)))
    assert first[0] == second[0]
    assert 3 not in first[1] and 3 in second[1]
    assert 6 in first[1] and 6 in second[1]
    prefixed_first = concatenate(interval((3,)), first)
    prefixed_second = concatenate(interval((3,)), second)
    assert 6 not in prefixed_first[1] and 6 in prefixed_second[1]
    for history in histories:
        duration, boundaries = interval(history)
        ticks = sorted(boundaries)
        recovered = tuple(b - a for a, b in zip(ticks, ticks[1:]))
        assert recovered == history
        assert ticks[0] == 0 and ticks[-1] == duration
    return {"history_readbacks": len(histories),
            "concatenation_checks": pair_checks,
            "boundary_at_three": [False, True],
            "prefixed_boundary_at_six": [False, True]}


def phase_checks():
    names = ("a", "b", "c", "d", "e", "f")
    rows = tuple((a, b, c, a ^ b, b ^ c, a ^ c)
                 for a, b, c in product(range(2), repeat=3))
    source = AffineRelation.from_rows(2, names, rows)
    fixed = [AffineRelation.from_rows(2, names, (row for row in rows if row[0] == bit))
             for bit in (0, 1)]
    boundary = ("d", "e", "f")
    assert fixed[0].project(boundary).same(fixed[1].project(boundary))
    count_maps = [Counter(row[3:] for row in relation.rows()) for relation in fixed]
    assert count_maps[0] == count_maps[1]
    assert set(count_maps[0].values()) == {1}
    assert {row[0] for row in fixed[0].rows()} == {0}
    assert {row[0] for row in fixed[1].rows()} == {1}
    for bit, relation in enumerate(fixed):
        promoted = relation.promote(boundary, ("a", "b", "c"))
        assert promoted["minimum_extra_field_values"] == 0
        assert promoted["boundary_fiber_exponent"] == 0
        assert all(row[0] == bit for row in relation.rows())
    whole = source.promote(boundary, ("a", "b", "c"))
    assert whole["minimum_extra_field_values"] == 1
    assert whole["remaining_fiber_exponent"] == 0
    # No original unary or binary projection is informative.
    small_projections = 0
    for size in (1, 2):
        for indices in combinations(range(6), size):
            actual = {tuple(row[i] for i in indices) for row in rows}
            assert actual == set(product(range(2), repeat=size))
            small_projections += 1
    # These projection witnesses certify factor availability; they are not
    # private states of an authored primitive instance.
    factor_scopes = ((0, 1, 3), (1, 2, 4), (0, 2, 5))
    projection_counts = [Counter(tuple(row[i] for i in scope) for row in rows)
                         for scope in factor_scopes]
    assert all(set(counts.values()) == {2} for counts in projection_counts)
    incorrect_weights = [
        projection_counts[0][tuple(row[i] for i in factor_scopes[0])]
        * projection_counts[1][tuple(row[i] for i in factor_scopes[1])]
        * projection_counts[2][tuple(row[i] for i in factor_scopes[2])]
        for row in rows
    ]
    assert incorrect_weights == [8] * 8
    return {"same_boundary_and_count_different_probe": True,
            "source_phase_rank": 1, "restricted_phase_rank": 0,
            "full_unary_and_binary_projections": small_projections,
            "incorrect_discovery_witness_weight_per_state": 8}


def latent_checks():
    native = {row for row in product(range(2), repeat=4) if sum(row) % 2 == 0}
    first = {}
    second = {}
    for row in product(range(2), repeat=4):
        a, b, c, d = row
        lifts_first = [z for z in range(2) if (a + b + z) % 2 == 0
                       and (z + c + d) % 2 == 0]
        lifts_second = [z for z in range(2) if (a + c + z) % 2 == 0
                        and (z + b + d) % 2 == 0]
        assert bool(lifts_first) == bool(lifts_second) == (row in native)
        if row in native:
            assert lifts_first == [a ^ b]
            assert lifts_second == [a ^ c]
            first[row], second[row] = lifts_first[0], lifts_second[0]
            assert second[row] == (first[row] ^ b ^ c)
    witness = (0, 0, 1, 1)
    assert first[witness] == 0 and second[witness] == 1
    assert (1, 1, 1, 1) in native
    assert sum((1, 1, 1)) % 2 == 1
    # The native zero resource yields precisely ternary even parity.
    derived = {row[:3] for row in native if row[3] == 0}
    assert derived == {row for row in product(range(2), repeat=3) if sum(row) % 2 == 0}
    return {"native_states": len(native), "unique_lifts_per_split": 1,
            "separating_state": list(witness), "helper_values": [0, 1],
            "derived_ternary_states_with_zero_pin": len(derived)}


def unsealed_generator_check():
    generator = json.loads((ROOT / "holdout-generator.json").read_text(encoding="utf-8"))
    source = json.loads((ROOT / "holdout-source.json").read_text(encoding="utf-8"))
    p = generator["p"]
    names = source.get("variables", source.get("names"))
    assert names == generator["original_variables"]
    assert source.get("p", source.get("prime")) == p
    matrix, offset = generator["A_rows"], generator["b"]
    generated = {tuple((sum(a * value for a, value in zip(row, parameter)) + shift) % p
                       for row, shift in zip(matrix, offset))
                 for parameter in product(range(p), repeat=len(generator["parameters"]))}
    raw = {tuple(row) for row in source["rows"]}
    assert generated == raw
    return {"rows": len(raw), "generator_matches_frozen_source": True}


def main():
    result = {"status": "passed", "duration": duration_checks(),
              "phase": phase_checks(), "latent_helpers": latent_checks(),
              "unsealed_holdout_generator": unsealed_generator_check()}
    destination = ROOT / "diagnostic-results.json"
    destination.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
