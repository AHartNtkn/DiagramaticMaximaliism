#!/usr/bin/env python3
"""Q168 follow-up: physical transport between wire and area drawings.

Run: python3 q168_02_verify.py --output Q168-02-results.json

Standard library only. The reader consumes raw lit pixels and coordinates;
it receives no medium name, native history, or effective-response formula.
All records are exact constructed-device computations, not empirical data.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
from random import Random
from typing import Iterable, Iterator, Sequence
import xml.etree.ElementTree as ET


M = 16
H = 16
THRESHOLD = 50
Point = tuple[int, int]
Pixels = frozenset[Point]
Bits = tuple[int, ...]
Positions = tuple[int, ...]


@dataclass(frozen=True)
class History:
    u: Bits
    v: Bits

    def __post_init__(self) -> None:
        if not self.u or len(self.u) != len(self.v):
            raise ValueError("Equal nonempty stage vectors are required")
        if any(bit not in (0, 1) for bit in self.u + self.v):
            raise ValueError("Stage states must be binary")

    @property
    def x(self) -> Bits:
        return tuple(a ^ b for a, b in zip(self.u, self.v))


def gate_points(bit: int) -> Iterator[Point]:
    """Enumerate each lit pixel once, including the crossing's center."""
    if bit == 0:
        yield from ((x, y) for x in (-4, 4) for y in range(-4, 5))
    elif bit == 1:
        for y in range(-4, 5):
            for x in ((0,) if y == 0 else (-y, y)):
                yield x, y
    else:
        raise ValueError("Gate bit must be binary")


def gate(bit: int) -> Pixels:
    return frozenset(gate_points(bit))


def dilate(pixels: Iterable[Point], radius: int) -> Pixels:
    if radius not in (0, 1):
        raise ValueError("The source stroke control exposes radii zero and one")
    return frozenset((x + dx, y) for x, y in pixels for dx in range(-radius, radius + 1))


def area(bit: int, thin: bool = False) -> Pixels:
    if bit not in (0, 1):
        raise ValueError("Cell bit must be binary")
    return frozenset() if not bit else frozenset({(0, 0)} if thin else {(0, 0), (0, 1)})


def _validate_positions(n: int, z: Sequence[int]) -> None:
    if len(z) != n or any(not isinstance(p, int) for p in z):
        raise ValueError("One integer column per native panel is required")
    if any(p >= q for p, q in zip(z, z[1:])):
        raise ValueError("Native panel order must be preserved")


def render_wire(history: History, z: Sequence[int], radius: int = 0) -> Pixels:
    _validate_positions(len(history.u), z)
    pixels: set[Point] = set()
    for i, column in enumerate(z):
        for stage, bit in enumerate((history.u[i], history.v[i])):
            pixels.update((M * column + x, H * stage + y) for x, y in gate(bit))
        pixels.update((M * column + x, y) for x in (-4, 4) for y in range(5, H - 4))
    return dilate(pixels, radius)


def render_grid(history: History, z: Sequence[int], thin: bool = False) -> Pixels:
    _validate_positions(len(history.u), z)
    pixels: set[Point] = set()
    for column, endpoint, first_stage in zip(z, history.x, history.u):
        for row, bit in ((0, endpoint), (H, first_stage)):
            pixels.update((M * column + x, row + y) for x, y in area(bit, thin))
    return frozenset(pixels)


def signature(pixels: Pixels, point: Point) -> tuple[int, tuple[int, int, int]]:
    """Pull back the fixed physical tap geometry through a raster."""
    x, y = point
    central = int((x, y) in pixels)
    near = sum((x + d, y) in pixels for d in (-M, M))
    far = sum((x + d, y) in pixels for d in (-2 * M, 2 * M))
    off_row = sum((x + d, y + 1) in pixels for d in (-2 * M, 2 * M))
    return central, (near, far, off_row)


@dataclass(frozen=True)
class Device:
    a: int = 20
    b: int = 8
    d: int = 0

    def __post_init__(self) -> None:
        if not (0 <= self.a < 50 and 0 <= self.b < 50 and 0 <= self.d <= 8):
            raise ValueError("Gains outside the stated apparatus family")

    def signal(self, pixels: Pixels, point: Point) -> int:
        central, coefficients = signature(pixels, point)
        return 100 * central + sum(k * count for k, count in zip((self.a, self.b, self.d), coefficients))

    def read(self, pixels: Pixels, point: Point) -> int:
        return int(self.signal(pixels, point) >= THRESHOLD)


def rref(matrix: Sequence[Sequence[int | F]]) -> tuple[list[list[F]], list[int]]:
    a = [[F(v) for v in row] for row in matrix]
    if not a:
        return a, []
    row = 0
    pivots: list[int] = []
    for col in range(len(a[0])):
        pivot = next((i for i in range(row, len(a)) if a[i][col]), None)
        if pivot is None:
            continue
        a[row], a[pivot] = a[pivot], a[row]
        scale = a[row][col]
        a[row] = [v / scale for v in a[row]]
        for i in range(len(a)):
            if i != row and a[i][col]:
                scale = a[i][col]
                a[i] = [v - scale * w for v, w in zip(a[i], a[row])]
        pivots.append(col)
        row += 1
        if row == len(a):
            break
    return a, pivots


def nullspace(matrix: Sequence[Sequence[int | F]]) -> tuple[tuple[F, ...], ...]:
    reduced, pivots = rref(matrix)
    columns = len(matrix[0])
    result = []
    for free in (j for j in range(columns) if j not in pivots):
        vector = [F(0)] * columns
        vector[free] = F(1)
        for row, pivot in enumerate(pivots):
            vector[pivot] = -reduced[row][free]
        result.append(tuple(vector))
    return tuple(result)


def finite_transport(values: Sequence[tuple[F, F, F]], coefficients: Sequence[int], central: int = 0) -> dict[str, object]:
    signals = [100 * central + sum(k * v for k, v in zip(theta, coefficients)) for theta in values]
    reports = {int(s >= THRESHOLD) for s in signals}
    return {
        "minimum_signal_units": str(min(signals)),
        "maximum_signal_units": str(max(signals)),
        "identified_report": next(iter(reports)) if len(reports) == 1 else None,
        "witnesses": {
            str(report): [str(v) for v in values[next(i for i, s in enumerate(signals) if int(s >= THRESHOLD) == report)]]
            for report in sorted(reports)
        },
    }


def derive_bridge() -> dict[str, object]:
    """Cache templates and count the declared construction primitives.

    The ledger counts pixel-insertion attempts, membership queries and bit
    comparisons. It is an abstract operation ledger, not Python bytecode
    count or a measurement of interpreter wall-clock time.
    """
    operations = {
        "base_source_pixel_insertions": 0,
        "dilation_pixel_insertions": 0,
        "area_pixel_insertions": 0,
        "membership_lookups": 0,
        "bit_comparisons": 0,
    }

    def collect(points: Iterable[Point], category: str) -> Pixels:
        pixels: set[Point] = set()
        for point in points:
            operations[category] += 1
            pixels.add(point)
        return frozenset(pixels)

    def project(pixels: Pixels) -> tuple[int, int]:
        values = []
        for point in ((0, 0), (0, 1)):
            operations["membership_lookups"] += 1
            values.append(int(point in pixels))
        return tuple(values)

    base = {
        bit: collect(gate_points(bit), "base_source_pixel_insertions")
        for bit in (0, 1)
    }
    source_templates = {
        0: base,
        1: {
            bit: collect(
                ((x + dx, y) for x, y in base[bit] for dx in (-1, 0, 1)),
                "dilation_pixel_insertions",
            )
            for bit in (0, 1)
        },
    }
    target_templates = {
        0: frozenset(),
        1: collect(((0, 0), (0, 1)), "area_pixel_insertions"),
    }
    target_projections = {bit: project(target_templates[bit]) for bit in (0, 1)}
    projection = {}
    matches = []
    for radius in (0, 1):
        same = True
        for bit in (0, 1):
            source_pair = project(source_templates[radius][bit])
            target_pair = target_projections[bit]
            projection[f"source_radius_{radius}_bit_{bit}"] = source_pair
            projection[f"area_bit_{bit}"] = target_pair
            for source_bit, target_bit in zip(source_pair, target_pair):
                operations["bit_comparisons"] += 1
                if source_bit != target_bit:
                    same = False
        if same:
            matches.append(radius)
    assert matches == [1]
    assert operations == {
        "base_source_pixel_insertions": 35,
        "dilation_pixel_insertions": 105,
        "area_pixel_insertions": 2,
        "membership_lookups": 12,
        "bit_comparisons": 8,
    }
    total = sum(operations.values())
    assert total == 162
    return {
        "pixel_projections": projection,
        "matching_source_redraw_radii": matches,
        "construction_operations": {**operations, "total_unit_operations": total},
        "operation_model": "Instrumented pixel-insertion attempts, membership queries and bit comparisons; not interpreter timing.",
    }


def source_records() -> dict[str, object]:
    known = History((0, 1), (0, 0))
    records = []
    for positions in ((0, 1), (0, 2)):
        pixels = render_wire(known, positions)
        central, coefficients = signature(pixels, (0, 0))
        observed = Device(d=1).signal(pixels, (0, 0))
        assert all(Device(d=d).signal(pixels, (0, 0)) == observed for d in range(9))
        records.append({"positions": positions, "central": central, "coefficients": coefficients,
                        "raw_signal_units": observed})
    matrix = [record["coefficients"] for record in records]
    assert matrix == [(1, 0, 0), (0, 1, 0)]
    assert nullspace(matrix) == ((F(0), F(0), F(1)),)
    bad = History((1, 1, 0, 1, 1), (0,) * 5)
    raw = render_wire(bad, (-2, -1, 0, 1, 2))
    assert Device(d=1).signal(raw, (0, 0)) == 56
    return {
        "metrology_records": records,
        "measurement_matrix": matrix,
        "nullspace_basis": [[str(v) for v in row] for row in nullspace(matrix)],
        "observed_source_failure": {"u": "11011", "v": "00000", "center_signal_units": 56, "center_report": 1},
        "historical_cost_ticks": 27,
        "cost_breakdown": {"load_two_panel_fixture": 4, "two_raw_service_reads": 16,
                           "move_one_panel": 2, "load_failure_fixture": 4, "failure_comparator_read": 1},
    }


def derive_trials() -> dict[str, object]:
    """Enumerate legal known specimens and raster-derived report partitions."""
    partitions: dict[tuple[int, ...], dict[str, object]] = {}
    offsets = (-2, -1, 1, 2)
    for chosen in product((0, 1), repeat=4):
        occupied = sorted([0] + [p for p, present in zip(offsets, chosen) if present])
        u = tuple(int(p != 0) for p in occupied)
        fixture = History(u, (0,) * len(u))
        pixels = render_wire(fixture, occupied, radius=1)
        central, coefficients = signature(pixels, (0, 0))
        outcomes = tuple(Device(d=d).read(pixels, (0, 0)) for d in range(9))
        if len(set(outcomes)) > 1:
            candidate = {"positions": occupied, "u": u, "v": fixture.v,
                         "central": central, "coefficients": coefficients,
                         "reports_d_0_through_8": outcomes}
            if outcomes not in partitions or occupied > partitions[outcomes]["positions"]:
                partitions[outcomes] = candidate
    assert len(partitions) == 2
    # Select representatives sharing the same known four-panel history.
    fixture = History((1, 0, 1, 1), (0, 0, 0, 0))
    named = {}
    for name, z in (("D", (-2, 0, 1, 2)), ("C", (-1, 0, 1, 2))):
        pixels = render_wire(fixture, z, radius=1)
        central, coefficients = signature(pixels, (0, 0))
        outcomes = tuple(Device(d=d).read(pixels, (0, 0)) for d in range(9))
        assert outcomes in partitions
        for d in range(9):
            assert Device(d=d).signal(pixels, (0, 0)) == Device(d=d).signal(render_grid(fixture, z), (0, 0))
        named[name] = {"positions": z, "history_u": fixture.u, "history_v": fixture.v,
                       "coefficients": coefficients, "reports_d_0_through_8": outcomes,
                       "signals_d_0_through_8": [Device(d=d).signal(pixels, (0, 0)) for d in range(9)]}
    return {
        "informative_partition_count": len(partitions),
        "trials": named,
        "protocol_role": "Four-panel native-preserving move illustration; the primary calibration packs both trials into two banks.",
        "move_based_acquisition_ticks": {"first_read": 5, "two_reads_with_panel_move": 8},
    }


def packed_fixtures() -> tuple[History, History, Positions]:
    """Stack the two derived neighborhood witnesses in independent banks.

    The union of their registered columns is used. An absent column in one
    witness becomes a zero gate in that bank. The direct-area fixture is a
    different known native history whose upper and lower fields equal the
    two source-bank fields; it is not asserted to preserve the whole source
    calibration history.
    """
    trials = derive_trials()["trials"]
    columns = tuple(sorted(set(trials["D"]["positions"]) | set(trials["C"]["positions"])))

    def embed(name: str) -> Bits:
        values = dict(zip(trials[name]["positions"], trials[name]["history_u"]))
        return tuple(values.get(column, 0) for column in columns)

    d_field = embed("D")
    c_field = embed("C")
    source = History(d_field, c_field)
    direct = History(c_field, tuple(u ^ x for u, x in zip(c_field, d_field)))
    assert direct.x == d_field
    assert direct.u == c_field
    return source, direct, columns


def derive_packed_coupon() -> dict[str, object]:
    """Verify the packed source/direct reports from complete physical rasters."""
    source, direct, columns = packed_fixtures()
    source_pixels = render_wire(source, columns, radius=1)
    direct_pixels = render_grid(direct, columns)
    separate = derive_trials()["trials"]
    records = {}
    equalities = 0
    for name, point in (("D", (0, 0)), ("C", (0, H))):
        source_signature = signature(source_pixels, point)
        direct_signature = signature(direct_pixels, point)
        assert source_signature == direct_signature
        assert source_signature == (0, separate[name]["coefficients"])
        signals = []
        reports = []
        for d in range(9):
            device = Device(d=d)
            source_signal = device.signal(source_pixels, point)
            direct_signal = device.signal(direct_pixels, point)
            assert source_signal == direct_signal
            signals.append(source_signal)
            reports.append(device.read(source_pixels, point))
            equalities += 1
        records[name] = {
            "inspection_point": point,
            "source_signature": source_signature,
            "direct_grid_signature": direct_signature,
            "signals_d_0_through_8": signals,
            "reports_d_0_through_8": reports,
        }
    return {
        "construction": "Zero-fill the union of the derived C/D columns and place the fields in the two independent banks.",
        "positions": columns,
        "source_history": {"u": source.u, "v": source.v, "x": source.x},
        "direct_grid_history": {"u": direct.u, "v": direct.v, "x": direct.x},
        "specimen_relation": "Different known native histories; the measured local source/target pixel projections agree.",
        "trials": records,
        "raw_source_direct_equalities": equalities,
        "acquisition_cost_ticks": {
            "initial_fixture_load": 4,
            "first_binary_read": 1,
            "bank_switch_beyond_read": 0,
            "optional_second_binary_read": 1,
            "one_read_total": 5,
            "two_read_total": 6,
        },
    }


def safe_five_window(word: int, a: int, c: int) -> bool:
    if not (word >> 2) & 1:
        return True
    near = ((word >> 1) & 1) + ((word >> 3) & 1)
    far = (word & 1) + ((word >> 4) & 1)
    return a * near + c * far < THRESHOLD


def layout_optimum(n: int, a: int, c: int) -> dict[str, object]:
    """Exact shortest anchored occupancy word, all tie count, one optimum.

    This DP uses the derived physical neighborhood inequality, not supplied
    labels such as 'no-five' or a supplied ranking of candidate layouts.
    """
    if n < 1:
        raise ValueError("n must be positive")
    for length in range(n, 3 * n - 1):
        # state -> (number of words, lexicographically greatest word)
        states: dict[tuple[int, int], tuple[int, str]] = {(0, 0): (1, "")}
        for position in range(length):
            nxt: dict[tuple[int, int], tuple[int, str]] = {}
            for (tail, count), (ways, prefix) in states.items():
                for bit in ((1,) if position in (0, length - 1) else (0, 1)):
                    new_count = count + bit
                    if new_count > n or new_count + length - position - 1 < n:
                        continue
                    window = (tail << 1) | bit
                    if not safe_five_window(window, a, c):
                        continue
                    key = (window & 15, new_count)
                    candidate = prefix + str(bit)
                    old_ways, old_word = nxt.get(key, (0, ""))
                    nxt[key] = (old_ways + ways, max(candidate, old_word))
            states = nxt
        total = 0
        best_word = ""
        for (tail, count), (ways, candidate) in states.items():
            if count != n:
                continue
            valid = True
            for _ in range(2):
                window = tail << 1
                if not safe_five_window(window, a, c):
                    valid = False
                    break
                tail = window & 15
            if valid:
                total += ways
                best_word = max(best_word, candidate)
        if total:
            return {"n": n, "span": length, "ties": total, "occupancy": best_word,
                    "positions": tuple(i for i, bit in enumerate(best_word) if bit == "1")}
    raise AssertionError("Pitch-three layout should always be available")


def closed_span(n: int, regime: int) -> int:
    if regime == 1:
        return n + (n - 1) // 4
    if regime == 2:
        return n + (n - 1) // 3
    if regime == 3:
        return 3 if n == 3 else n + (n - 1) // 2
    raise ValueError(regime)


def closed_ties(n: int, regime: int) -> int:
    if regime in (1, 2):
        maximum_run = 4 if regime == 1 else 3
        runs = (n + maximum_run - 1) // maximum_run
        deficit = runs * maximum_run - n
        return comb(runs + deficit - 1, deficit)
    if n <= 3:
        return 1
    if n % 2 == 0:
        return 1 + int(n == 6)
    return (n + 5) // 2 + int(n == 9)


def endpoint_cost(n: int, span: int, medium: str) -> F:
    if medium not in ("wire", "grid"):
        raise ValueError(medium)
    samples = 2 * n if medium == "wire" else n
    # XOR is charged once: at wire decoding or at grid preparation.
    return F(samples) + F(n, 10) + 7 * (span - 1)


def derive_stencil(medium: str, radius: int = 0) -> dict[str, tuple[int, tuple[int, int, int]]]:
    """Generate coefficients from a known two-panel specimen's actual pixels."""
    fixture = History((1, 0), (0, 0))
    derived = {}
    for name, distance in (("near", 1), ("far", 2)):
        z = (-distance, 0)
        pixels = render_wire(fixture, z, radius) if medium == "wire" else render_grid(fixture, z)
        derived[name] = signature(pixels, (0, 0))
    return derived


def predicted_stencil_weights(device: Device, stencil: dict[str, tuple[int, tuple[int, int, int]]]) -> tuple[int, int]:
    result = []
    for name in ("near", "far"):
        central, coefficients = stencil[name]
        result.append(100 * central + sum(k * count for k, count in zip((device.a, device.b, device.d), coefficients)))
    return tuple(result)


def action_for(n: int, device: Device) -> dict[str, object]:
    source = layout_optimum(n, *predicted_stencil_weights(device, derive_stencil("wire")))
    target = layout_optimum(n, *predicted_stencil_weights(device, derive_stencil("grid")))
    wire_cost = endpoint_cost(n, source["span"], "wire")
    grid_cost = endpoint_cost(n, target["span"], "grid")
    chosen = [name for name, cost in (("wire", wire_cost), ("grid", grid_cost)) if cost == min(wire_cost, grid_cost)]
    return {"source": source, "target": target, "wire_ticks": str(wire_cost),
            "grid_ticks": str(grid_cost), "optimal_media": chosen}


def calibrate(device: Device, n: int = 13) -> dict[str, object]:
    """D-first, two-bank policy; one fixture load and no intervening redraw.

    The hidden device's coefficients are not inspected. The first read costs
    four load ticks plus one read tick; a second bank read adds one tick.
    """
    fixture, _, columns = packed_fixtures()
    pixels = render_wire(fixture, columns, radius=1)
    record = []
    compatible = tuple(range(9))

    def observe(name: str, point: Point, cost: int) -> int:
        nonlocal compatible
        report = device.read(pixels, point)
        # Predictions are evaluated on this trial's generated physical raster.
        # No stored regime labels or response table filter the hypotheses.
        predictions = {
            d: Device(d=d).read(pixels, point)
            for d in compatible
        }
        compatible = tuple(d for d in compatible if predictions[d] == report)
        assert compatible, "Report contradicts the apparatus family and prior metrology"
        record.append({
            "trial": name, "positions": columns, "inspection_point": point, "report": report,
            "cost_ticks": cost, "compatible_d_units_after": compatible,
            "predicted_reports_from_raster": predictions,
        })
        return report

    report_d = observe("D", (0, 0), 5)
    if not report_d:
        observe("C", (0, H), 1)
    actions = [action_for(n, Device(d=d)) for d in compatible]
    first = actions[0]
    assert all(a == first for a in actions[1:])
    return {"protocol": "Stacked source coupon; D first, then C in the other bank if needed",
            "source_history": {"u": fixture.u, "v": fixture.v, "x": fixture.x},
            "transcript": record, "compatible_d_units": compatible,
            "additional_acquisition_ticks": sum(r["cost_ticks"] for r in record),
            "action": first}


def scan_wire(device: Device, pixels: Pixels, z: Sequence[int]) -> Bits:
    return tuple(device.read(pixels, (M * p, 0)) ^ device.read(pixels, (M * p, H)) for p in z)


def scan_grid(device: Device, pixels: Pixels, z: Sequence[int]) -> Bits:
    return tuple(device.read(pixels, (M * p, 0)) for p in z)


def hull(bits: Sequence[int]) -> tuple[int, int] | None:
    positive = [i + 1 for i, bit in enumerate(bits) if bit]
    return (positive[0], positive[-1]) if positive else None


def word(bits: Iterable[int]) -> str:
    return "".join(map(str, bits))


def audit_geometry_and_local_contexts() -> dict[str, int]:
    comparisons = 0
    z = (-2, -1, 0, 1, 2)
    for bits in product((0, 1), repeat=5):
        history = History(tuple(bits), (0,) * 5)
        thin = render_wire(history, z)
        wide = render_wire(history, z, radius=1)
        target = render_grid(history, z)
        for d in range(9):
            device = Device(d=d)
            for i, p in enumerate(z):
                expected_thin = 100 * bits[i] + 20 * sum(bits[j] for j in range(5) if abs(z[j] - p) == 1) + 8 * sum(bits[j] for j in range(5) if abs(z[j] - p) == 2)
                expected_target = 100 * bits[i] + 20 * sum(bits[j] for j in range(5) if abs(z[j] - p) == 1) + (8 + d) * sum(bits[j] for j in range(5) if abs(z[j] - p) == 2)
                assert device.signal(thin, (M * p, 0)) == expected_thin
                assert device.signal(wide, (M * p, 0)) == expected_target
                assert device.signal(target, (M * p, 0)) == expected_target
                comparisons += 3
    return {"local_bit_patterns": 32, "d_settings": 9, "raw_raster_signal_equalities": comparisons}


def audit_access_extensions() -> dict[str, object]:
    """Check two additions to the original fixed, unit-radiance grid access.

    Thinning edits the legal target pixel profile. Nonunit radiance is a
    separate photometric counterfactual, evaluated by exact linear signals;
    it does not change the binary deployment Device.read interface.
    """
    z = (-2, -1, 0, 1, 2)
    thinning_equalities = 0
    for bits in product((0, 1), repeat=5):
        history = History(tuple(bits), (0,) * 5)
        source_pixels = render_wire(history, z)
        thinned_pixels = render_grid(history, z, thin=True)
        for d in range(9):
            device = Device(d=d)
            for column in z:
                point = (M * column, 0)
                assert device.signal(thinned_pixels, point) == device.signal(source_pixels, point)
                thinning_equalities += 1

    fixture = History((1, 0), (0, 0))
    thinned_stencil = {}
    for name, distance in (("near", 1), ("far", 2)):
        pixels = render_grid(fixture, (-distance, 0), thin=True)
        thinned_stencil[name] = signature(pixels, (0, 0))
    thinning_spans = []
    for d in range(9):
        weights = predicted_stencil_weights(Device(d=d), thinned_stencil)
        optimum = layout_optimum(13, *weights)
        assert optimum["span"] == 16
        assert optimum["ties"] == 20
        thinning_spans.append(optimum["span"])

    # An unknown target radiance cannot be learned from source geometry or
    # isolated target comparator successes. Here the physical filter is held
    # fixed and only the target emitter's radiance changes.
    fixed_device = Device(d=8)
    unit_stencil = derive_stencil("grid")
    unit_weights = predicted_stencil_weights(fixed_device, unit_stencil)
    source_optimum = layout_optimum(
        13, *predicted_stencil_weights(fixed_device, derive_stencil("wire"))
    )
    source_cost = endpoint_cost(13, source_optimum["span"], "wire")
    isolated_history = History((0,) * 5, (0, 0, 1, 0, 0))
    isolated_pixels = render_grid(isolated_history, z)
    empty_pixels = render_grid(History((0,) * 5, (0,) * 5), z)
    accounts = {}
    for radiance, expected_span, expected_medium in ((F(4, 5), 16, "grid"), (F(1), 19, "wire")):
        # This is a raw photometric law for the additional intensity fixture.
        # No gray intensity is silently passed as a binary lit-pixel value.
        raw_on = radiance * fixed_device.signal(isolated_pixels, (0, 0))
        raw_off = radiance * fixed_device.signal(empty_pixels, (0, 0))
        assert raw_on >= THRESHOLD and raw_off == 0
        isolated_reports = tuple(
            int(radiance * fixed_device.signal(isolated_pixels, (M * column, 0)) >= THRESHOLD)
            for column in z
        )
        assert isolated_reports == (0, 0, 1, 0, 0)

        near, far = (radiance * weight for weight in unit_weights)
        optimum = layout_optimum(13, near, far)
        assert optimum["span"] == expected_span
        grid_cost = endpoint_cost(13, optimum["span"], "grid")
        optimal_media = [
            name for name, cost in (("wire", source_cost), ("grid", grid_cost))
            if cost == min(source_cost, grid_cost)
        ]
        assert optimal_media == [expected_medium]
        largest_three = max(2 * near + far, near + 2 * far)
        all_four = 2 * near + 2 * far
        assert all_four >= THRESHOLD
        assert (largest_three < THRESHOLD) == (radiance == F(4, 5))

        # Check an actual nontrivial native history at the selected grid
        # layout using the scaled raw signal, independently of its decoder.
        payload = History(
            (0,) * 13, tuple(map(int, "0011011110000"))
        )
        pixels = render_grid(payload, optimum["positions"])
        observed = tuple(
            int(radiance * fixed_device.signal(pixels, (M * column, 0)) >= THRESHOLD)
            for column in optimum["positions"]
        )
        assert observed == payload.x
        accounts[str(radiance)] = {
            "raw_isolated_on_signal_units": str(raw_on),
            "raw_isolated_off_signal_units": str(raw_off),
            "isolated_comparator_reports": word(isolated_reports),
            "derived_near_and_far_signal_units": [str(near), str(far)],
            "largest_three_neighbor_signal_units": str(largest_three),
            "four_neighbor_signal_units": str(all_four),
            "n13_grid_optimum": optimum,
            "grid_endpoint_ticks": str(grid_cost),
            "wire_endpoint_ticks": str(source_cost),
            "optimal_media": optimal_media,
            "native_endpoint_bits": word(payload.x),
            "observed_endpoint_bits": word(observed),
        }
    assert accounts["4/5"]["raw_isolated_on_signal_units"] == "80"
    assert accounts["1"]["raw_isolated_on_signal_units"] == "100"
    return {
        "thinned_profile": {
            "status": "Added profile-edit capability, outside the original fixed two-pixel target family.",
            "raw_raster_signal_equalities": thinning_equalities,
            "derived_physical_stencil": thinned_stencil,
            "n13_spans_d_0_through_8": thinning_spans,
            "n13_endpoint_ticks": str(endpoint_cost(13, 16, "grid")),
        },
        "photometric_counterexample": {
            "fixed_d_units": 8,
            "status": "Separate nonunit target-radiance accounts; deployment remains a binary comparator interface.",
            "accounts": accounts,
            "distinguishing_added_measurement": {
                "kind": "Raw photometry of one isolated filled target cell",
                "raw_acquisitions": 1,
                "possible_signal_units": ["80", "100"],
            },
        },
    }


def audit_layout_formulas() -> dict[str, int]:
    checked = 0
    for n in range(1, 33):
        for regime, far in ((1, 9), (2, 12), (3, 16)):
            result = layout_optimum(n, 20, far)
            assert result["span"] == closed_span(n, regime), (n, regime, result)
            assert result["ties"] == closed_ties(n, regime), (n, regime, result)
            checked += 1
    assert layout_optimum(13, 20, 9)["ties"] == 20
    assert layout_optimum(13, 20, 12)["ties"] == 15
    assert layout_optimum(13, 20, 16)["ties"] == 9
    return {"lengths": 32, "regimes": 3, "span_and_complete_tie_checks": checked}


def audit_histories() -> dict[str, int]:
    histories = comparisons = 0
    for n in range(1, 6):
        source_z = layout_optimum(n, 20, 8)["positions"]
        target_z = {d: layout_optimum(n, 20, 8 + d)["positions"] for d in (1, 4, 8)}
        compact = tuple(range(n))
        for bits in product((0, 1), repeat=2 * n):
            h = History(tuple(bits[:n]), tuple(bits[n:]))
            source_pixels = render_wire(h, source_z)
            for d in (1, 4, 8):
                device = Device(d=d)
                assert scan_wire(device, source_pixels, source_z) == h.x
                z = target_z[d]
                assert scan_grid(device, render_grid(h, z), z) == h.x
                compact_report = scan_grid(device, render_grid(h, compact), compact)
                assert hull(compact_report) == hull(h.x)
                comparisons += 3
            histories += 1
    return {"all_histories_lengths_1_through_5": histories, "task_checks": comparisons}


def audit_unfamiliar_layouts() -> dict[str, int]:
    rng = Random(16802)
    tests = 1000
    for _ in range(tests):
        n = rng.randrange(1, 41)
        z = [rng.randrange(-20, 21)]
        for _ in range(n - 1):
            z.append(z[-1] + rng.randrange(1, 4))
        u = tuple(rng.randrange(2) for _ in range(n))
        v = tuple(rng.randrange(2) for _ in range(n))
        h = History(u, v)
        d = rng.randrange(9)
        device = Device(d=d)
        output = scan_grid(device, render_grid(h, z), z)
        assert hull(output) == hull(h.x)
        safe = all(20 * sum(abs(p - q) == 1 for q in z) + (8 + d) * sum(abs(p - q) == 2 for q in z) < 50 for p in z)
        if safe:
            assert output == h.x
        else:
            bad_index = next(i for i, p in enumerate(z) if 20 * sum(abs(p - q) == 1 for q in z) + (8 + d) * sum(abs(p - q) == 2 for q in z) >= 50)
            x = [1] * n
            x[bad_index] = 0
            one_hole = History((0,) * n, tuple(x))
            all_one = History((0,) * n, (1,) * n)
            assert scan_grid(device, render_grid(one_hole, z), z) == scan_grid(device, render_grid(all_one, z), z)
    return {"seed": 16802, "translated_irregular_layouts": tests, "maximum_length": 40}


def held_out_records() -> list[dict[str, object]]:
    rng = Random(1680201)
    result = []
    for d, n in ((1, 13), (4, 13), (8, 13), (1, 17), (4, 17), (8, 17)):
        decision = calibrate(Device(d=d), n)
        # Native bits are generated only after the design has been selected.
        u = tuple(rng.randrange(2) for _ in range(n))
        v = tuple(rng.randrange(2) for _ in range(n))
        h = History(u, v)
        action = decision["action"]
        medium = action["optimal_media"][0]
        z = action["source" if medium == "wire" else "target"]["positions"]
        pixels = render_wire(h, z) if medium == "wire" else render_grid(h, z)
        output = scan_wire(Device(d=d), pixels, z) if medium == "wire" else scan_grid(Device(d=d), pixels, z)
        assert output == h.x
        result.append({"d_units": d, "n": n, "u": word(u), "v": word(v), "withheld_endpoint_bits": word(h.x),
                       "selected_medium": medium, "positions": z, "observed_answer": word(output),
                       "hull": hull(h.x)})
    return result


def source_hull_collision() -> dict[str, object]:
    a = History((1, 1, 1, 1, 1), (1, 1, 0, 1, 1))
    b = History((1,) * 5, (1,) * 5)
    z = tuple(range(5))
    device = Device(d=8)
    reports = []
    for h in (a, b):
        pixels = render_wire(h, z)
        reports.append(tuple(tuple(device.read(pixels, (M * p, stage * H)) for p in z) for stage in (0, 1)))
    assert reports[0] == reports[1]
    assert hull(a.x) != hull(b.x)
    return {"history_A": {"u": word(a.u), "v": word(a.v), "x": word(a.x), "hull": hull(a.x)},
            "history_B": {"u": word(b.u), "v": word(b.v), "x": word(b.x), "hull": hull(b.x)},
            "common_source_reports": [word(row) for row in reports[0]]}


def write_raw_svg(path: Path, pixels: Pixels) -> None:
    if not pixels:
        raise ValueError("A raw SVG needs a nonempty source or grid")
    xmin, xmax = min(x for x, _ in pixels), max(x for x, _ in pixels)
    ymin, ymax = min(y for _, y in pixels), max(y for _, y in pixels)
    pieces = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{xmin-1} {ymin-1} {xmax-xmin+3} {ymax-ymin+3}">',
              '<g fill="#087f8c" id="signal">']
    pieces += [f'<rect x="{x}" y="{y}" width="1" height="1"/>' for x, y in sorted(pixels)]
    pieces += ['</g>', '</svg>']
    path.write_text("\n".join(pieces) + "\n", encoding="utf-8")


def read_raw_svg(path: Path) -> Pixels:
    root = ET.parse(path).getroot()
    rectangles = root.findall('.//{http://www.w3.org/2000/svg}rect')
    for r in rectangles:
        assert r.attrib["width"] == r.attrib["height"] == "1"
    return frozenset((int(r.attrib["x"]), int(r.attrib["y"])) for r in rectangles)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("Q168-02-results.json"))
    args = parser.parse_args()
    directory = args.output.resolve().parent
    directory.mkdir(parents=True, exist_ok=True)
    bridge = derive_bridge()
    records = source_records()
    trials = derive_trials()
    packed = derive_packed_coupon()
    calibrations = {d: calibrate(Device(d=d)) for d in range(9)}
    _, direct_fixture, packed_columns = packed_fixtures()
    direct_pixels = render_grid(direct_fixture, packed_columns)
    transcript_equalities = 0
    for d, calibration in calibrations.items():
        assert d in calibration["compatible_d_units"]
        assert calibration["action"] == action_for(13, Device(d=d))
        transcript = calibration["transcript"]
        assert len(transcript) == (1 if transcript[0]["report"] else 2)
        assert calibration["additional_acquisition_ticks"] == 4 + len(transcript)
        for read in transcript:
            assert Device(d=d).read(direct_pixels, read["inspection_point"]) == read["report"]
            transcript_equalities += 1
    distinct_actions = len({json.dumps(calibration["action"], sort_keys=True)
                            for calibration in calibrations.values()})
    binary_read_lower_bound = (distinct_actions - 1).bit_length()
    calibration_audit = {
        "apparatus_accounts_checked": len(calibrations),
        "distinct_complete_optimal_actions": distinct_actions,
        "source_direct_transcript_report_equalities": transcript_equalities,
        "worst_case_binary_reads_lower_bound": binary_read_lower_bound,
        "mandatory_initial_load_ticks": 4,
        "worst_case_acquisition_lower_bound_ticks": 4 + binary_read_lower_bound,
        "achieved_worst_case_acquisition_ticks": max(
            calibration["additional_acquisition_ticks"] for calibration in calibrations.values()),
        "acquisition_ticks_by_d_unit": {
            str(d): calibration["additional_acquisition_ticks"] for d, calibration in calibrations.items()},
        "scope": "Current registered-center binary interface; acquisition ticks exclude separately charged fixture compilation and computation.",
    }
    assert distinct_actions == 3
    assert calibration_audit["achieved_worst_case_acquisition_ticks"] == calibration_audit["worst_case_acquisition_lower_bound_ticks"] == 6
    geometry_audit = audit_geometry_and_local_contexts()
    access_extensions = audit_access_extensions()
    layout_audit = audit_layout_formulas()
    history_audit = audit_histories()
    unfamiliar_audit = audit_unfamiliar_layouts()
    held_out = held_out_records()
    sample = held_out[0]
    h = History(tuple(map(int, sample["u"])), tuple(map(int, sample["v"])))
    source_z = layout_optimum(13, 20, 8)["positions"]
    target_z = sample["positions"]
    for name, pixels in (("Q168-02-wire-raw.svg", render_wire(h, source_z)),
                         ("Q168-02-grid-raw.svg", render_grid(h, target_z))):
        path = directory / name
        write_raw_svg(path, pixels)
        assert read_raw_svg(path) == pixels
    parameters = [(F(20), F(8), F(d)) for d in range(9)]
    results = {
        "evidence_status": "Exact constructed-device records; no human or prototype measurements claimed.",
        "bridge": bridge, "earlier_evidence": records, "derived_trials": trials,
        "packed_calibration_coupon": packed, "calibration_audit": calibration_audit,
        "derived_physical_stencils": {"thin_wire": derive_stencil("wire"),
                                     "wide_wire": derive_stencil("wire", 1), "grid": derive_stencil("grid")},
        "transport_examples": {
            "two_near": finite_transport(parameters, (2, 0, 0)),
            "all_four_target": finite_transport(parameters, (2, 2, 2)),
            "C": finite_transport(parameters, (2, 1, 1)),
            "D": finite_transport(parameters, (1, 2, 2)),
        },
        "calibrated_accounts": {name: calibrations[d] for name, d in (("A", 1), ("middle", 4), ("B", 8))},
        "geometry_audit": geometry_audit, "layout_audit": layout_audit,
        "access_extension_audit": access_extensions,
        "history_audit": history_audit, "unfamiliar_layout_audit": unfamiliar_audit,
        "held_out": held_out, "source_hull_collision": source_hull_collision(),
        "n13_all_regimes": {str(d): action_for(13, Device(d=d)) for d in range(9)},
        "n7_middle_tie": action_for(7, Device(d=4)),
        "n13_hull_compact_grid_ticks": str(endpoint_cost(13, 13, "grid")),
        "thinning_extension_n13_ticks": str(endpoint_cost(13, 16, "grid")),
    }
    assert len(results["n7_middle_tie"]["optimal_media"]) == 2
    args.output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "all checks passed", "results": str(args.output.resolve()),
                      "calibration_audit": calibration_audit,
                      "geometry_audit": geometry_audit, "layout_audit": layout_audit,
                      "access_extension_checks": {
                          "thinning_raw_signal_equalities": access_extensions["thinned_profile"]["raw_raster_signal_equalities"],
                          "photometric_accounts": len(access_extensions["photometric_counterexample"]["accounts"]),
                      },
                      "history_audit": history_audit, "unfamiliar_layout_audit": unfamiliar_audit,
                      "selected_media": {k: v["action"]["optimal_media"] for k, v in results["calibrated_accounts"].items()}}, indent=2))


if __name__ == "__main__":
    main()
