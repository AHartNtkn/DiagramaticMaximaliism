"""Native swap-history renderers and exact registered-device constructions."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from typing import Iterable, Iterator, Sequence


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


def scan_wire(device: Device, pixels: Pixels, z: Sequence[int]) -> Bits:
    return tuple(device.read(pixels, (M * p, 0)) ^ device.read(pixels, (M * p, H)) for p in z)


def scan_grid(device: Device, pixels: Pixels, z: Sequence[int]) -> Bits:
    return tuple(device.read(pixels, (M * p, 0)) for p in z)


def hull(bits: Sequence[int]) -> tuple[int, int] | None:
    positive = [i + 1 for i, bit in enumerate(bits) if bit]
    return (positive[0], positive[-1]) if positive else None


def word(bits: Iterable[int]) -> str:
    return "".join(map(str, bits))
