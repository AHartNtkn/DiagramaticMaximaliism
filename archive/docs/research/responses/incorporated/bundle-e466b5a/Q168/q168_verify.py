#!/usr/bin/env python3
"""Exact, standard-library-only checks and worked records for Q168.

Run: python3 q168_verify.py --output Q168-results.json

The software devices use integer signal units: self gain 100, threshold 50.
These are constructed device observations, not human or laboratory data.
The mathematical proof covers real coefficients; the coefficient audit below
checks every compatible pair on the explicitly stated 0.01 grid.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations_with_replacement, product
from math import comb
from pathlib import Path
from random import Random
from typing import Callable, Iterable, Iterator, Sequence


Bits = tuple[int, ...]
Positions = tuple[int, ...]


@dataclass(frozen=True)
class Device:
    a: int
    b: int

    def __post_init__(self) -> None:
        if not 0 <= self.b <= self.a < 50:
            raise ValueError("Require 0 <= b <= a < 50 signal units")

    def signal(self, bits: Sequence[int], positions: Sequence[int], i: int) -> int:
        _validate(bits, positions)
        if not 0 <= i < len(bits):
            raise IndexError(i)
        q = positions[i]
        return 100 * bits[i] + sum(
            (self.a if abs(p - q) == 1 else self.b if abs(p - q) == 2 else 0)
            * bit
            for j, (p, bit) in enumerate(zip(positions, bits))
            if j != i
        )

    def read(self, bits: Sequence[int], positions: Sequence[int], i: int) -> int:
        return int(self.signal(bits, positions, i) >= 50)

    def scan(self, bits: Sequence[int], positions: Sequence[int]) -> Bits:
        _validate(bits, positions)
        at = dict(zip(positions, bits))
        return tuple(
            int(
                100 * bit
                + self.a * (at.get(p - 1, 0) + at.get(p + 1, 0))
                + self.b * (at.get(p - 2, 0) + at.get(p + 2, 0))
                >= 50
            )
            for p, bit in zip(positions, bits)
        )


def _validate(bits: Sequence[int], positions: Sequence[int]) -> None:
    if len(bits) != len(positions) or not bits:
        raise ValueError("A nonempty bit vector and one position per bit are required")
    if any(b not in (0, 1) for b in bits):
        raise ValueError("Bits must be 0 or 1")
    if any(not isinstance(p, int) for p in positions):
        raise ValueError("Positions must be integers")
    if any(p >= q for p, q in zip(positions, positions[1:])):
        raise ValueError("Positions must be strictly increasing")


def compact(n: int) -> Positions:
    if n < 1:
        raise ValueError("n must be positive")
    return tuple(range(n))


def repaired(n: int) -> Positions:
    if n < 1:
        raise ValueError("n must be positive")
    return tuple(i + i // 4 for i in range(n))


def span(positions: Sequence[int]) -> int:
    return positions[-1] - positions[0] + 1


def has_five_consecutive(positions: Sequence[int]) -> bool:
    s = set(positions)
    return any(all(p + d in s for d in range(5)) for p in positions)


def minimum_span(n: int, harmful: bool) -> int:
    return n + (n - 1) // 4 if harmful else n


def run_lengths(positions: Sequence[int]) -> tuple[int, ...]:
    lengths = [1]
    for p, q in zip(positions, positions[1:]):
        if q == p + 1:
            lengths[-1] += 1
        else:
            lengths.append(1)
    return tuple(lengths)


def optimal_layouts(n: int) -> Iterator[Positions]:
    """All harmful-regime minimum-span layouts, with first position zero."""
    if n < 1:
        raise ValueError("n must be positive")
    r = (n + 3) // 4
    deficit = 4 * r - n
    for where in combinations_with_replacement(range(r), deficit):
        lengths = [4] * r
        for j in where:
            lengths[j] -= 1
        z: list[int] = []
        start = 0
        for length in lengths:
            z.extend(range(start, start + length))
            start += length + 1
        yield tuple(z)


def tie_count(n: int) -> int:
    r = (n + 3) // 4
    deficit = 4 * r - n
    return comb(r + deficit - 1, deficit)


def hull(bits: Sequence[int]) -> tuple[int, int] | None:
    selected = [i + 1 for i, bit in enumerate(bits) if bit]
    return (selected[0], selected[-1]) if selected else None


def word(bits: Iterable[int]) -> str:
    return "".join(map(str, bits))


def use_cost(n: int, positions: Sequence[int]) -> Fraction:
    """Illustrative controller: load .20 s, read .01 s, move .01 s/unit."""
    return Fraction(1, 5) + Fraction(n, 100) + Fraction(span(positions) - 1, 100)


def new_calibration(read: Callable[[Bits, Positions, int], int]) -> int:
    """Only the permitted center report is requested; no coefficients read."""
    return read((1, 1, 0, 1, 1), (-2, -1, 0, 1, 2), 2)


def selected_layout(n: int, report: int) -> Positions:
    if report not in (0, 1):
        raise ValueError("The device must return one comparator bit")
    return repaired(n) if report else compact(n)


def audit_local_coefficients() -> dict[str, int]:
    pairs = local_cases = harmful_pairs = threshold_boundary_pairs = 0
    for a in range(50):
        for b in range(a + 1):
            if 2 * a + b >= 50:
                continue
            d = Device(a, b)
            harmful = 2 * a + 2 * b >= 50
            pairs += 1
            harmful_pairs += int(harmful)
            threshold_boundary_pairs += int(2 * a + 2 * b == 50)
            assert new_calibration(d.read) == harmful
            for x in product((0, 1), repeat=5):
                report = d.read(x, (-2, -1, 0, 1, 2), 2)
                predicted = int(x[2] == 1 or (harmful and all(x[j] for j in (0, 1, 3, 4))))
                assert report == predicted, (a, b, x, report, predicted)
                local_cases += 1
    return {
        "coefficient_pairs_on_0.01_grid": pairs,
        "harmful_pairs": harmful_pairs,
        "exact_threshold_pairs": threshold_boundary_pairs,
        "local_response_cases": local_cases,
    }


def audit_all_payloads() -> dict[str, int]:
    a, b = Device(18, 4), Device(22, 4)
    payloads = scans = 0
    for n in range(1, 14):
        dense, fixed = compact(n), repaired(n)
        assert span(fixed) == minimum_span(n, True)
        for x in product((0, 1), repeat=n):
            assert a.scan(x, dense) == x
            assert a.scan(x, fixed) == x
            assert b.scan(x, fixed) == x
            observed = b.scan(x, dense)
            assert hull(observed) == hull(x)
            assert any(observed) == any(x)
            payloads += 1
            scans += 4
    return {"all_payloads_lengths_1_through_13": payloads, "full_scans": scans}


def audit_layout_optima() -> dict[str, object]:
    best: dict[int, int] = {}
    counts: dict[int, int] = {}
    tested = 0
    for length in range(1, 19):
        middles = [()] if length == 1 else product((0, 1), repeat=max(0, length - 2))
        for middle in middles:
            occupancy = (1,) if length == 1 else (1,) + tuple(middle) + (1,)
            tested += 1
            if "11111" in word(occupancy):
                continue
            n = sum(occupancy)
            if n not in best:
                best[n] = length
                counts[n] = 1
            elif best[n] == length:
                counts[n] += 1
    for n in range(1, 16):
        assert best[n] == minimum_span(n, True), (n, best[n])
        assert counts[n] == tie_count(n), (n, counts[n], tie_count(n))
        alternatives = list(optimal_layouts(n))
        assert len(set(alternatives)) == tie_count(n)
        assert all(span(z) == best[n] and not has_five_consecutive(z) for z in alternatives)
    return {
        "anchored_occupancy_patterns_tested": tested,
        "span_and_all_ties_verified_for_n": list(range(1, 16)),
        "n13_minimum_span": best[13],
        "n13_ties": counts[13],
        "n13_optimal_run_lengths": [list(run_lengths(z)) for z in optimal_layouts(13)],
    }


def audit_unfamiliar_layouts() -> dict[str, int]:
    rng = Random(168)
    devices = (Device(18, 4), Device(22, 4))
    trials = 2000
    for _ in range(trials):
        n = rng.randrange(1, 100)
        z = [rng.randrange(-100, 101)]
        for _ in range(n - 1):
            z.append(z[-1] + rng.randrange(1, 5))
        x = tuple(rng.randrange(2) for _ in range(n))
        assert devices[0].scan(x, z) == x
        assert hull(devices[1].scan(x, z)) == hull(x)
        if not has_five_consecutive(z):
            assert devices[1].scan(x, z) == x
        else:
            pset = set(z)
            start = next(p for p in z if all(p + j in pset for j in range(5)))
            all_one = (1,) * n
            one_hole = list(all_one)
            one_hole[z.index(start + 2)] = 0
            assert devices[1].scan(all_one, z) == devices[1].scan(one_hole, z)
    return {"seed": 168, "unfamiliar_translated_irregular_layouts": trials, "maximum_n": 99}


def calibration_records() -> dict[str, object]:
    result: dict[str, object] = {}
    for name, d in (("A", Device(18, 4)), ("B", Device(22, 4))):
        singleton = d.scan((0, 0, 1, 0, 0), (-2, -1, 0, 1, 2))
        earlier_signal = d.signal((1, 1, 0, 1), (-2, -1, 0, 1), 2)
        later_signal = d.signal((1, 1, 0, 1, 1), (-2, -1, 0, 1, 2), 2)
        assert singleton == (0, 0, 1, 0, 0)
        assert earlier_signal < 50
        report = new_calibration(d.read)
        result[name] = {
            "a": str(Fraction(d.a, 100)), "b": str(Fraction(d.b, 100)),
            "earlier_singleton_scan": word(singleton),
            "earlier_three_neighbor_signal": str(Fraction(earlier_signal, 100)),
            "earlier_three_neighbor_report": int(earlier_signal >= 50),
            "new_four_neighbor_signal": str(Fraction(later_signal, 100)),
            "new_four_neighbor_report": report,
            "selected_n13_positions": list(selected_layout(13, report)),
        }
    result["cost_seconds"] = {
        "earlier_singleton_scan": "0.29", "earlier_three_neighbor_trial": "0.21",
        "additional_four_neighbor_trial": "0.21", "total": "0.71",
    }
    return result


def equal_count_example() -> dict[str, object]:
    x = (1, 1, 0, 1, 1, 1, 1, 1)
    unsafe = (0, 1, 2, 3, 4, 6, 7, 8)
    safe = (0, 1, 2, 3, 5, 6, 7, 8)
    def distance_pairs(z: Positions, distance: int) -> int:
        return sum(q - p == distance for i, p in enumerate(z) for q in z[i + 1:])
    assert sum(p != q for p, q in zip(unsafe, safe)) == 1
    assert span(unsafe) == span(safe) == 9
    for distance, expected in ((1, 6), (2, 5)):
        assert distance_pairs(unsafe, distance) == distance_pairs(safe, distance) == expected
    d = Device(22, 4)
    assert d.scan(x, unsafe) == (1,) * 8
    assert d.scan(x, safe) == x
    return {
        "native_bits": word(x), "unsafe_positions": unsafe, "safe_positions": safe,
        "glyphs": 8, "filled_glyphs": 7, "span": 9,
        "distance_1_pairs": 6, "distance_2_pairs": 5,
        "moved_native_index": 5,
        "unsafe_report_B": word(d.scan(x, unsafe)),
        "safe_report_B": word(d.scan(x, safe)),
        "acquisition_time_seconds_each": float(use_cost(8, safe)),
    }


def held_out_examples() -> list[dict[str, object]]:
    device = Device(22, 4)
    examples = ["0011011110000", "00010110111000100"]
    records = []
    for text in examples:
        x = tuple(map(int, text))
        n = len(x)
        dense, fixed = compact(n), repaired(n)
        y, repaired_y = device.scan(x, dense), device.scan(x, fixed)
        assert repaired_y == x
        records.append({
            "n": n, "native_bits": text, "compact_report": word(y),
            "repaired_report": word(repaired_y), "repaired_positions": list(fixed),
            "native_members": [i + 1 for i, bit in enumerate(x) if bit],
            "compact_incorrect_indices": [i + 1 for i in range(n) if x[i] != y[i]],
            "native_hull": hull(x), "compact_report_hull": hull(y),
            "compact_scan_seconds": float(use_cost(n, dense)),
            "repaired_exact_seconds": float(use_cost(n, fixed)),
        })
    return records


def diagnostic_probabilities() -> dict[str, object]:
    false_ordered = sum(Fraction(comb(25, k), 2**25) for k in range(19, 26))
    false_count = sum(
        Fraction(comb(25, k) * 9**k, 10**25) for k in range(19)
    )
    return {
        "all_correct_7_false_ordered": str(Fraction(1, 128)),
        "all_correct_10_false_ordered": str(Fraction(1, 1024)),
        "25_trials_threshold_19": {
            "false_ordered_exact": str(false_ordered),
            "false_ordered_decimal": float(false_ordered),
            "false_count_at_accuracy_0.9_exact": str(false_count),
            "false_count_at_accuracy_0.9_decimal": float(false_count),
        },
        "zero_errors_100_upper_bound_95_percent": 1 - 0.05 ** (1 / 100),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("Q168-results.json"))
    args = parser.parse_args()
    results = {
        "evidence_status": "Exact software device runs; no empirical human or laboratory claims.",
        "local_grid_audit": audit_local_coefficients(),
        "payload_audit": audit_all_payloads(),
        "layout_audit": audit_layout_optima(),
        "unfamiliar_layout_audit": audit_unfamiliar_layouts(),
        "calibration": calibration_records(),
        "same_counts_one_moved_glyph": equal_count_example(),
        "held_out_examples": held_out_examples(),
        "diagnostic": diagnostic_probabilities(),
        "use_cost_seconds": [
            {
                "n": n,
                "compact": float(use_cost(n, compact(n))),
                "optimal_repair": float(use_cost(n, repaired(n))),
                "uniform_pitch_2": float(use_cost(n, tuple(2 * i for i in range(n)))),
                "uniform_pitch_3": float(use_cost(n, tuple(3 * i for i in range(n)))),
            }
            for n in (5, 13, 17, 65)
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": "all checks passed",
        "result_path": str(args.output.resolve()),
        "local_grid_audit": results["local_grid_audit"],
        "payload_audit": results["payload_audit"],
        "layout_patterns": results["layout_audit"]["anchored_occupancy_patterns_tested"],
        "n13_ties": results["layout_audit"]["n13_ties"],
        "unfamiliar_layout_audit": results["unfamiliar_layout_audit"],
    }, indent=2))


if __name__ == "__main__":
    main()
