#!/usr/bin/env python3
"""Exact, dependency-free geometric controls for Q190.

Run:
    python3 geometric_controls.py --output-dir ./geometric_output

The verification uses rational coordinates.  SVG files are illustrations of
the verified data, not inputs to a computer-vision or human-response model.
The conditional error probabilities are assumptions of the reader models
specified below.  They are not measurements of human readers.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
import json
import math
from pathlib import Path
from typing import Iterable, Sequence
from xml.sax.saxutils import escape


Point = tuple[Fraction, Fraction]
Polyline = tuple[Point, ...]
Support = frozenset[str]
State = tuple[int, int]


def point(x: int | Fraction, y: int | Fraction) -> Point:
    return (Fraction(x), Fraction(y))


def path(vertices: Sequence[tuple[int, int]]) -> Polyline:
    return tuple(point(x, y) for x, y in vertices)


CROSSED = {
    "A": path(((0, 0), (1, 0), (2, 2), (3, 2), (4, 0), (5, 0))),
    "B": path(((0, 2), (1, 2), (2, 0), (3, 0), (4, 2), (5, 2))),
}
SEPARATED = {
    "A": path(((0, 0), (1, 0), (2, -2), (3, -2), (4, 0), (5, 0))),
    "B": path(((0, 2), (1, 2), (2, 4), (3, 4), (4, 2), (5, 2))),
}
ENDPOINT_MAP = {"A": "1", "B": "2"}
INDEPENDENT_STATES = tuple(product((1, 2), repeat=2))
LOCKED_STATES = ((1, 1), (2, 2))
INITIAL_STATE = (1, 1)
ROWS = ("U", "V")


def sub(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1])


def cross(a: Point, b: Point) -> Fraction:
    return a[0] * b[1] - a[1] * b[0]


def dot(a: Point, b: Point) -> Fraction:
    return a[0] * b[0] + a[1] * b[1]


def on_segment(p: Point, a: Point, b: Point) -> bool:
    return (
        cross(sub(p, a), sub(b, a)) == 0
        and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
        and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    )


@dataclass(frozen=True)
class Intersection:
    kind: str
    points: tuple[Point, ...] = ()


def segment_intersection(a: Point, b: Point, c: Point, d: Point) -> Intersection:
    """Return none, one exact point, or a nondegenerate collinear overlap."""
    if a == b:
        return Intersection("point", (a,)) if on_segment(a, c, d) else Intersection("none")
    if c == d:
        return Intersection("point", (c,)) if on_segment(c, a, b) else Intersection("none")
    r, s, delta = sub(b, a), sub(d, c), sub(c, a)
    denominator = cross(r, s)
    if denominator:
        t = cross(delta, s) / denominator
        u = cross(delta, r) / denominator
        if 0 <= t <= 1 and 0 <= u <= 1:
            p = (a[0] + t * r[0], a[1] + t * r[1])
            return Intersection("point", (p,))
        return Intersection("none")
    if cross(delta, r):
        return Intersection("none")
    candidates = sorted({p for p in (a, b, c, d) if on_segment(p, a, b) and on_segment(p, c, d)})
    if not candidates:
        return Intersection("none")
    if len(candidates) == 1:
        return Intersection("point", (candidates[0],))
    return Intersection("overlap", (candidates[0], candidates[-1]))


def path_intersections(first: Polyline, second: Polyline) -> tuple[Point, ...]:
    found: set[Point] = set()
    for a, b in zip(first, first[1:]):
        for c, d in zip(second, second[1:]):
            result = segment_intersection(a, b, c, d)
            if result.kind == "overlap":
                raise ValueError("This route model requires isolated intersections, not overlapping segments.")
            found.update(result.points)
    return tuple(sorted(found))


def squared_segment_lengths(vertices: Polyline) -> tuple[Fraction, ...]:
    return tuple(dot(sub(b, a), sub(b, a)) for a, b in zip(vertices, vertices[1:]))


def path_length(vertices: Polyline) -> float:
    return sum(math.sqrt(float(s)) for s in squared_segment_lengths(vertices))


def absolute_turn_signatures(vertices: Polyline) -> tuple[tuple[Fraction, Fraction], ...]:
    """Exact canonical (dot, |cross|) rays determine angles in [0, pi]."""
    result = []
    for a, b, c in zip(vertices, vertices[1:], vertices[2:]):
        incoming, outgoing = sub(b, a), sub(c, b)
        d, cr = dot(incoming, outgoing), abs(cross(incoming, outgoing))
        if incoming == point(0, 0) or outgoing == point(0, 0):
            raise ValueError("A zero-length segment has no turning angle.")
        normalizer = abs(d) if d else cr
        result.append((d / normalizer, cr / normalizer))
    return tuple(result)


def point_at_x(vertices: Polyline, x: Fraction) -> Point:
    if not all(a[0] < b[0] for a, b in zip(vertices, vertices[1:])):
        raise ValueError("Route interpolation requires strictly increasing x coordinates.")
    for a, b in zip(vertices, vertices[1:]):
        if a[0] <= x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0])
            return (x, a[1] + t * (b[1] - a[1]))
    raise ValueError("The requested x coordinate lies outside the path.")


def clip_path(vertices: Polyline, lo: Fraction, hi: Fraction) -> Polyline:
    if lo > hi:
        raise ValueError("The clipping interval is reversed.")
    points = (point_at_x(vertices, lo),) + tuple(p for p in vertices if lo < p[0] < hi)
    end = point_at_x(vertices, hi)
    return points if points[-1] == end else points + (end,)


def route_for_switches(start: str, switches: Sequence[bool]) -> tuple[str, Polyline]:
    junctions = path_intersections(CROSSED["A"], CROSSED["B"])
    if start not in CROSSED or len(switches) != len(junctions):
        raise ValueError("Choose A or B and exactly one switch decision per intersection.")
    current = start
    left = Fraction(0)
    result: list[Point] = []
    for (x, _), switch in zip(junctions, switches):
        part = clip_path(CROSSED[current], left, x)
        result.extend(part if not result else part[1:])
        if switch:
            current = "B" if current == "A" else "A"
        left = x
    result.extend(clip_path(CROSSED[current], left, Fraction(5))[1:])
    return ENDPOINT_MAP[current], tuple(result)


def lane_orders(paths: dict[str, Polyline], times: Iterable[Fraction]) -> list[list[str]]:
    return [sorted(paths, key=lambda name: point_at_x(paths[name], x)[1]) for x in times]


def support_of_change(before: State, after: State) -> Support:
    return frozenset(row for row, a, b in zip(ROWS, before, after) if a != b)


def elementary_updates(law: str, before: State) -> dict[Support, State]:
    """The action law is part of the native brief, not inferred from a drawing.

    Independent parameters: an elementary update changes exactly one coordinate.
    Locked parameter: an elementary update changes the single common parameter,
    hence both displayed coordinates.  A diagonal move is a legal final state in
    the independent family, but it is two elementary updates rather than one.
    """
    if law == "independent":
        states, required_size = INDEPENDENT_STATES, 1
    elif law == "locked":
        states, required_size = LOCKED_STATES, 2
    else:
        raise ValueError(f"Unknown law: {law}")
    if before not in states:
        raise ValueError("The initial state violates the native law.")
    return {
        support_of_change(before, after): after
        for after in states
        if len(support_of_change(before, after)) == required_size
    }


@dataclass(frozen=True)
class InterfaceSegment:
    """One observed straight interface, with no native labels.

    The ordered pigment pair is measured relative to the segment's canonical
    lexicographic direction.  The stored endpoint order therefore does not
    change the pair.  Equal pairs describe the same continuation type.
    """

    start: Point
    end: Point
    ordered_pigments: tuple[str, str]


def maximal_straight_interface_selections(segments: Sequence[InterfaceSegment]) -> tuple[frozenset[int], ...]:
    """Return maximal straight connected selections as segment-index sets.

    Two records can be continued together exactly when their ordered pigment
    pairs agree, their supporting lines coincide, and their closed segments
    meet or overlap.  Transitive closure supplies the complete selections.
    This operation knows neither row names nor native parameter laws.
    """
    if any(s.start == s.end for s in segments):
        raise ValueError("An interface must have positive length.")
    adjacency: list[set[int]] = [set() for _ in segments]
    for i, first in enumerate(segments):
        direction = sub(first.end, first.start)
        for j in range(i + 1, len(segments)):
            second = segments[j]
            if first.ordered_pigments != second.ordered_pigments:
                continue
            if cross(direction, sub(second.start, first.start)) != 0:
                continue
            if cross(direction, sub(second.end, first.start)) != 0:
                continue
            if segment_intersection(first.start, first.end, second.start, second.end).kind == "none":
                continue
            adjacency[i].add(j)
            adjacency[j].add(i)
    selections = []
    remaining = set(range(len(segments)))
    while remaining:
        seed = min(remaining)
        selected, pending = set(), [seed]
        while pending:
            index = pending.pop()
            if index in selected:
                continue
            selected.add(index)
            pending.extend(adjacency[index] - selected)
        remaining -= selected
        selections.append(frozenset(selected))
    return tuple(selections)


def contour_supports(
    gap: Fraction,
    minimum_resolved_gap: Fraction = Fraction(1, 5),
    cut_coordinates: tuple[Fraction | int, Fraction | int] = (1, 1),
) -> tuple[Support, ...]:
    """Generate interfaces, run the generic geometric action, then attach rows.

    Row U uses y in [0,1]; row V uses [1+gap,2+gap].  The cut coordinates
    determine their two vertical red/blue interfaces.  Outer frame edges have
    different pigment pairs and are not red/blue continuations.  Native row
    IDs enter only after the geometry operation returns selected indices.
    """
    if gap < 0:
        raise ValueError("Rows must not overlap.")
    if minimum_resolved_gap <= 0:
        raise ValueError("The resolution assumption must be positive.")
    if 0 < gap < minimum_resolved_gap:
        raise ValueError("This model makes no contour-separation claim below its stipulated resolution.")
    if len(cut_coordinates) != 2 or any(not 0 < coordinate < 3 for coordinate in cut_coordinates):
        raise ValueError("Each cut must lie strictly within its length-three row.")
    upper_x, lower_x = map(Fraction, cut_coordinates)
    interfaces = (
        InterfaceSegment(point(upper_x, 0), point(upper_x, 1), ("red", "blue")),
        InterfaceSegment(point(lower_x, 1 + gap), point(lower_x, 2 + gap), ("red", "blue")),
    )
    selections = maximal_straight_interface_selections(interfaces)
    return tuple(frozenset(ROWS[index] for index in selection) for selection in selections)


def minimal_contour_union_cost(target: Support, contours: Sequence[Support]) -> int | None:
    """A union uses one selection per chosen whole interface."""
    for k in range(1, len(contours) + 1):
        for choice in product((False, True), repeat=len(contours)):
            if sum(choice) != k:
                continue
            union = frozenset().union(*(s for s, take in zip(contours, choice) if take))
            if union == target:
                return k
    return None


def frac(value: Fraction | int) -> str:
    value = Fraction(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def point_json(p: Point) -> list[str]:
    return [frac(p[0]), frac(p[1])]


def support_json(s: Support) -> list[str]:
    return sorted(s)


def verify_traces() -> dict:
    expected_squared = (Fraction(1), Fraction(5), Fraction(1), Fraction(5), Fraction(1))
    expected_turns = ((Fraction(1), Fraction(2)),) * 4
    for drawing in (CROSSED, SEPARATED):
        for name, vertices in drawing.items():
            assert squared_segment_lengths(vertices) == expected_squared
            assert absolute_turn_signatures(vertices) == expected_turns
            assert vertices[0] == CROSSED[name][0] and vertices[-1] == CROSSED[name][-1]
            assert all(0 <= x <= 5 and -2 <= y <= 4 for x, y in vertices)
    crossings = path_intersections(CROSSED["A"], CROSSED["B"])
    assert crossings == (point(Fraction(3, 2), 1), point(Fraction(7, 2), 1))
    assert path_intersections(SEPARATED["A"], SEPARATED["B"]) == ()

    q = Fraction(1, 4)
    routes = []
    risks: dict[str, Fraction] = {}
    for start in ("A", "B"):
        risk, probability_sum = Fraction(0), Fraction(0)
        for bits in product((False, True), repeat=2):
            terminal, vertices = route_for_switches(start, bits)
            probability = q ** sum(bits) * (1 - q) ** (2 - sum(bits))
            wrong = terminal != ENDPOINT_MAP[start]
            risk += probability if wrong else 0
            probability_sum += probability
            assert wrong == (sum(bits) % 2 == 1)
            assert math.isclose(path_length(vertices), 3 + 2 * math.sqrt(5), rel_tol=1e-13)
            routes.append({
                "start": start,
                "switches": [int(bit) for bit in bits],
                "terminal": terminal,
                "forbidden_terminal": wrong,
                "probability": frac(probability),
                "vertices": [point_json(p) for p in vertices],
            })
        assert probability_sum == 1 and risk == Fraction(3, 8)
        risks[start] = risk

    sample_times = (Fraction(0), Fraction(5, 2), Fraction(5))
    crossed_history = lane_orders(CROSSED, sample_times)
    separated_history = lane_orders(SEPARATED, sample_times)
    assert crossed_history == [["A", "B"], ["B", "A"], ["A", "B"]]
    assert separated_history == [["A", "B"], ["A", "B"], ["A", "B"]]
    return {
        "endpoint_map": ENDPOINT_MAP,
        "coordinate_canvas": {"x": [0, 5], "y": [-2, 4]},
        "crossed_paths": {k: [point_json(p) for p in v] for k, v in CROSSED.items()},
        "separated_paths": {k: [point_json(p) for p in v] for k, v in SEPARATED.items()},
        "crossings": [point_json(p) for p in crossings],
        "separated_crossings": [],
        "length_of_each_prescribed_path": "3 + 2*sqrt(5)",
        "length_decimal": 3 + 2 * math.sqrt(5),
        "squared_segment_lengths": [frac(x) for x in expected_squared],
        "absolute_turn_signatures_dot_cross": [[frac(x), frac(y)] for x, y in expected_turns],
        "absolute_turn_angles_radians": [math.atan2(2, 1)] * 4,
        "matched_primary_cost_statement": "Equal Euclidean length, segment count, and absolute turn angles.",
        "switch_probability_assumption": frac(q),
        "switches_are_assumed_independent": True,
        "general_error_formula": "q1 + q2 - 2*q1*q2",
        "crossed_conditional_error": {k: frac(v) for k, v in risks.items()},
        "separated_conditional_error": "0",
        "all_route_choice_histories": routes,
        "native_history_sample_times": [frac(x) for x in sample_times],
        "crossed_native_history": crossed_history,
        "separated_native_history": separated_history,
        "history_control": "Both induce identity endpoints; only the crossed drawing realizes the two-exchange history.",
    }


def verify_seams() -> dict:
    p = Fraction(1, 4)
    initial = INITIAL_STATE
    independent = elementary_updates("independent", initial)
    locked = elementary_updates("locked", initial)
    singleton_u, singleton_v, both = frozenset(("U",)), frozenset(("V",)), frozenset(ROWS)
    assert set(independent) == {singleton_u, singleton_v}
    assert set(locked) == {both}
    assert (2, 2) in INDEPENDENT_STATES  # Legal state, but not a one-parameter elementary update.
    joined = contour_supports(Fraction(0))
    separated = contour_supports(Fraction(2, 5))
    shifted = contour_supports(Fraction(0), cut_coordinates=(1, 2))
    assert joined == (both,) and separated == (singleton_u, singleton_v)
    assert shifted == (singleton_u, singleton_v)
    for state in INDEPENDENT_STATES:
        assert state[0] + (3 - state[0]) == state[1] + (3 - state[1]) == 3
    assert initial[0] == initial[1]
    assert not all(x == y for x, y in INDEPENDENT_STATES)
    assert all(x == y for x, y in LOCKED_STATES)
    assert (2, 1) in INDEPENDENT_STATES and (2, 1) not in LOCKED_STATES

    query_row = "U"
    row_local = frozenset((query_row,))
    joined_full = next(s for s in joined if query_row in s)
    separated_full = next(s for s in separated if query_row in s)
    assert row_local in independent
    joined_risk = (1 - p) * int(row_local not in independent) + p * int(joined_full not in independent)
    separated_risk = (1 - p) * int(row_local not in independent) + p * int(separated_full not in independent)
    assert joined_risk == p and separated_risk == 0
    assert minimal_contour_union_cost(both, joined) == 1
    assert minimal_contour_union_cost(both, separated) == 2
    return {
        "states": {"independent": [list(s) for s in INDEPENDENT_STATES], "locked": [list(s) for s in LOCKED_STATES]},
        "actual_snapshot": list(initial),
        "whole_extent": 3,
        "native_elementary_updates": {
            law: [{"support": support_json(s), "after": list(after)} for s, after in updates.items()]
            for law, updates in (("independent", independent), ("locked", locked))
        },
        "scope_of_elementary_action": "Independent: change one coordinate. Locked: change the one common parameter.",
        "diagonal_independent_update": "Legal final state; two elementary parameter updates, not a forbidden native state.",
        "predicates": {
            "equal_now": {"independent": True, "locked": True},
            "forced_equal": {"independent": False, "locked": True},
            "independent_move_U": {"independent": True, "locked": False},
        },
        "countermodel_to_independent_forced_equality": [2, 1],
        "physical_interfaces": {
            "joined": {"gap": "0", "supports": [support_json(s) for s in joined]},
            "separated": {"gap": "2/5", "supports": [support_json(s) for s in separated]},
            "touching_rows_shifted_cuts": {"gap": "0", "cut_coordinates": [1, 2], "supports": [support_json(s) for s in shifted]},
            "selection_algorithm": "Transitive closure of same-pigment-pair, collinear, intersecting interface segments; native row labels are attached after the geometric selection.",
            "resolution_assumption": "The minimum resolved blank band is 1/5 unit; the constructed band is 2/5 unit. Only the straight ordered red/blue interface is continued.",
        },
        "intended_action": "Select the support of one admissible elementary update affecting queried row U.",
        "row_local_selection": {"support": support_json(row_local), "cost": 1},
        "independent_best_intended_selection_cost": {"joined": 1, "separated": 1},
        "conditional_reader_model": {
            "whole_contour_selection_probability": frac(p),
            "remaining_probability": "row-local selection",
            "joined_failure_probability": frac(joined_risk),
            "separated_failure_probability": frac(separated_risk),
            "general_joined_failure_probability": "p",
            "general_separated_failure_probability": "0",
        },
        "locked_best_contour_union_cost": {"joined": 1, "separated": 2},
        "human_response_claim": "None; probabilities and selection rules are stated conditional assumptions.",
    }


def verify_intersection_kernel() -> None:
    """Boundary cases needed to avoid silently treating overlap as a crossing."""
    assert segment_intersection(point(0, 0), point(2, 2), point(0, 2), point(2, 0)) == Intersection("point", (point(1, 1),))
    assert segment_intersection(point(0, 0), point(1, 0), point(1, 0), point(2, 0)) == Intersection("point", (point(1, 0),))
    assert segment_intersection(point(0, 0), point(3, 0), point(1, 0), point(2, 0)) == Intersection("overlap", (point(1, 0), point(2, 0)))
    assert segment_intersection(point(0, 0), point(1, 0), point(0, 1), point(1, 1)).kind == "none"
    assert segment_intersection(point(1, 1), point(1, 1), point(0, 0), point(2, 2)) == Intersection("point", (point(1, 1),))
    assert segment_intersection(point(0, 3), point(0, 0), point(0, 2), point(0, 1)) == Intersection("overlap", (point(0, 1), point(0, 2)))


def verify_interface_kernel() -> None:
    """Verify contact, overlap, corners, distinct lines and pigment types."""
    red_blue, blue_red = ("red", "blue"), ("blue", "red")
    interfaces = (
        InterfaceSegment(point(1, 0), point(1, 1), red_blue),
        InterfaceSegment(point(1, 1), point(1, 2), red_blue),
        InterfaceSegment(point(2, 1), point(2, 2), red_blue),
        InterfaceSegment(point(1, 1), point(3, 1), red_blue),
        InterfaceSegment(point(1, 2), point(1, 3), blue_red),
        InterfaceSegment(point(1, Fraction(1, 2)), point(1, Fraction(3, 2)), red_blue),
    )
    assert maximal_straight_interface_selections(interfaces) == (
        frozenset((0, 1, 5)), frozenset((2,)), frozenset((3,)), frozenset((4,))
    )
    assert maximal_straight_interface_selections(()) == ()


def verify_all() -> dict:
    verify_intersection_kernel()
    verify_interface_kernel()
    return {
        "status": "all checks passed",
        "method": "Exact rational geometry and complete enumeration of the stated finite native/action cases.",
        "trace_controls": verify_traces(),
        "seam_controls": verify_seams(),
    }


INK = "#173b58"
TEXT = "#203447"
MUTED = "#526879"
RULE = "#d8e1e8"
BG = "#ffffff"
RED = "#d77561"
BLUE = "#75a8c4"
GREEN = "#196a50"
AMBER = "#9b5926"


class Svg:
    def __init__(self, width: int, height: int, title: str, description: str):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="desc">{escape(description)}</desc>',
            '<style>text{font-family:DejaVu Sans,Arial,sans-serif} .mono{font-family:DejaVu Sans Mono,monospace}</style>',
            f'<rect width="{width}" height="{height}" fill="{BG}"/>',
        ]

    def text(self, x: float, y: float, text: str, size: int = 16, fill: str = TEXT, weight: str = "normal", anchor: str = "start", cls: str = "") -> None:
        self.parts.append(f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}" class="{cls}">{escape(text)}</text>')

    def rect(self, x: float, y: float, width: float, height: float, fill: str = "none", stroke: str = "none", sw: float = 1, radius: float = 0) -> None:
        self.parts.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{width:.3f}" height="{height:.3f}" rx="{radius:.3f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:.3f}"/>')

    def line(self, x1: float, y1: float, x2: float, y2: float, stroke: str = RULE, sw: float = 1) -> None:
        self.parts.append(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{stroke}" stroke-width="{sw:.3f}"/>')

    def polyline(self, points: Sequence[tuple[float, float]], stroke: str = INK, sw: float = 4) -> None:
        coords = " ".join(f"{x:.3f},{y:.3f}" for x, y in points)
        self.parts.append(f'<polyline points="{coords}" fill="none" stroke="{stroke}" stroke-width="{sw:.3f}" stroke-linecap="round" stroke-linejoin="round"/>')

    def circle(self, x: float, y: float, radius: float, fill: str = INK) -> None:
        self.parts.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{radius:.3f}" fill="{fill}"/>')

    def finish(self) -> str:
        return "\n".join(self.parts + ["</svg>", ""])


def trace_svg() -> str:
    svg = Svg(1240, 650, "Equal correct tracing costs, different available routes", "Two identity-correspondence drawings use exactly matched path lengths and turn angles. The first has two crossings; the second has separated excursions. Under independent branch-switch probability one quarter, endpoint error is three eighths versus zero.")
    svg.text(28, 35, "Endpoint correspondence: same correct route cost, different extra routes", 24, weight="bold")
    svg.text(28, 62, "Native relation: A ↦ 1, B ↦ 2. Both panels use the same coordinates, scale, stroke weight and canvas.", 16, MUTED)
    panels = ((20, CROSSED, "Two crossings", "Extra forward routes reach the forbidden terminal", "Conditional error: 3/8"), (640, SEPARATED, "Separated trajectories", "Every forward route reaches its native terminal", "Conditional error: 0"))
    for left, paths, title, description, risk in panels:
        svg.rect(left, 82, 580, 486, stroke=RULE, radius=9)
        svg.text(left + 22, 115, title, 21, weight="bold")
        ox, oy, scale = left + 135, 145, 54
        def screen(p: Point) -> tuple[float, float]:
            return ox + scale * float(p[0]), oy + scale * (float(p[1]) + 2)
        for name, vertices in paths.items():
            svg.polyline([screen(p) for p in vertices], sw=4.5)
            a, b = screen(vertices[0]), screen(vertices[-1])
            svg.circle(*a, 4.5)
            svg.circle(*b, 4.5)
            svg.text(a[0] - 18, a[1] + 6, name, 20, anchor="end", weight="bold")
            svg.text(b[0] + 18, b[1] + 6, ENDPOINT_MAP[name], 20, weight="bold")
        svg.text(left + 22, 504, description, 15, MUTED)
        svg.text(left + 22, 535, risk, 18, AMBER if paths is CROSSED else GREEN, weight="bold")
    svg.text(28, 600, "Each prescribed path: length 3 + 2√5; 5 segments; 4 absolute turns of arctan(2).", 17)
    svg.text(28, 627, "Conditional model: switch trajectories independently with probability q = 1/4 at each intersection. This is not a reader measurement.", 14, MUTED)
    return svg.finish()


def history_svg() -> str:
    svg = Svg(1080, 470, "Two exchanges are useful evidence when history is the task", "A three-column native-state tableau lists A over B, then B over A, then A over B. It distinguishes a two-exchange history from an empty history although both have identity endpoint correspondence.")
    svg.text(28, 38, "Changed use: recover the actual exchange history", 25, weight="bold")
    svg.text(28, 68, "Native history has two exchanges. Its endpoint permutation is still the identity.", 17, MUTED)
    xs, y_top, row_height = (350, 580, 810), 150, 84
    svg.text(96, y_top + 50, "Upper lane", 19)
    svg.text(96, y_top + row_height + 50, "Lower lane", 19)
    states = (("A", "B"), ("B", "A"), ("A", "B"))
    for index, (x, state) in enumerate(zip(xs, states)):
        svg.text(x, 125, f"t{index}", 21, anchor="middle", weight="bold")
        svg.rect(x - 73, y_top, 146, 2 * row_height, fill="#f5f8fa", stroke=RULE, radius=7)
        svg.line(x - 73, y_top + row_height, x + 73, y_top + row_height)
        for lane, name in enumerate(state):
            svg.text(x, y_top + lane * row_height + 53, name, 31, INK, weight="bold", anchor="middle")
    svg.text(465, 229, "swap", 16, MUTED, anchor="middle")
    svg.text(695, 229, "swap", 16, MUTED, anchor="middle")
    svg.text(28, 368, "Crossed trajectories: A B → B A → A B. Separated trajectories: A B → A B → A B.", 18)
    svg.text(28, 404, "Removing both crossings loses two required events under the time-and-lane convention.", 18, AMBER)
    svg.text(28, 438, "The tableau preserves those events using ordered token comparisons, with no connecting trajectories.", 17, MUTED)
    return svg.finish()


def seam_svg() -> str:
    svg = Svg(1620, 650, "Wire-free subdivisions: current equality and permitted elementary changes", "Three panels show equal current cut coordinates: independent laws with a joined red-blue interface, independent laws with a separating blank band, and locked laws with a joined interface. The joined interface selects both rows. The separated interfaces select one row each. The elementary action law, not mere equality at the snapshot, decides whether that support is admissible.")
    svg.text(28, 37, "Wire-free subdivisions: a continuous interface has different warrants under different laws", 24, weight="bold")
    svg.text(28, 66, "Snapshot in every panel: x = y = 1; each whole row has extent 3. Follow only the straight red/blue interface.", 17, MUTED)
    specs = ((20, "Independent parameters", False, "{U}, {V}", "Whole interface selects {U,V}", "Not one elementary update", "Best intended selection: 1", "Conditional failure: p"), (560, "Independent parameters", True, "{U}, {V}", "Upper interface selects {U}", "One admissible elementary update", "Best intended selection: 1", "Conditional failure: 0"), (1100, "Locked parameter", False, "{U,V}", "Whole interface selects {U,V}", "One admissible elementary update", "Best whole-interface selection: 1", "Separated counterpart needs 2 selections"))
    for left, title, separate, legal, available, verdict, best, error in specs:
        svg.rect(left, 90, 500, 464, stroke=RULE, radius=9)
        svg.text(left + 20, 125, title, 21, weight="bold")
        svg.text(left + 20, 153, "Elementary supports: " + legal, 16, MUTED)
        x, y, unit, h = left + 115, 186, 91, 70
        gap = 28 if separate else 0
        if separate:
            for top in (y, y + h + gap):
                svg.rect(x, top, unit, h, fill=RED)
                svg.rect(x + unit, top, 2 * unit, h, fill=BLUE)
                svg.rect(x, top, 3 * unit, h, stroke=TEXT, sw=1)
        else:
            svg.rect(x, y, unit, 2 * h, fill=RED)
            svg.rect(x + unit, y, 2 * unit, 2 * h, fill=BLUE)
            svg.rect(x, y, 3 * unit, 2 * h, stroke=TEXT, sw=1)
        for index, row in enumerate(ROWS):
            top = y + index * (h + gap)
            svg.text(x - 28, top + h / 2 + 6, row, 20, weight="bold", anchor="end")
            for tick_y in (top, top + h):
                svg.line(x - 10, tick_y, x - 3, tick_y, TEXT, 1.3)
            svg.text(x + unit / 2, top + h / 2 + 6, "1", 19, "#47271f", anchor="middle")
            svg.text(x + 2 * unit, top + h / 2 + 6, "2", 19, "#173b58", anchor="middle")
        svg.text(left + 20, 398, available, 17, weight="bold")
        svg.text(left + 20, 427, verdict, 16, AMBER if left == 20 else GREEN)
        svg.text(left + 20, 470, best, 16)
        svg.text(left + 20, 507, error, 16, AMBER if left == 20 else GREEN, weight="bold")
    svg.text(28, 589, "Independent law: (1,1) → (2,1) and (1,1) → (1,2) are elementary; (1,1) → (2,2) needs two elementary updates.", 16)
    svg.text(28, 616, "Locked law: only the joint change is elementary. p is an assumed chance of choosing the whole contour instead of the correct row-local selection.", 15, MUTED)
    svg.text(28, 639, "A separating blank band preserves current extent equality. It distinguishes which rows an uninterrupted interface selects.", 15, MUTED)
    return svg.finish()


def render_all(output_dir: Path) -> dict:
    checked = verify_all()
    output_dir.mkdir(parents=True, exist_ok=True)
    figures = {
        "trace_controls.svg": trace_svg(),
        "history_controls.svg": history_svg(),
        "seam_controls.svg": seam_svg(),
    }
    for filename, contents in figures.items():
        (output_dir / filename).write_text(contents, encoding="utf-8")
    json_path = output_dir / "geometric_controls.json"
    json_path.write_text(json.dumps(checked, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"status": checked["status"], "files": [str(output_dir / filename) for filename in figures] + [str(json_path)]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", type=Path, default=Path("geometric_output"), help="Write SVG figures and the complete verification JSON here.")
    args = parser.parse_args()
    print(json.dumps(render_all(args.output_dir), indent=2))


if __name__ == "__main__":
    main()
