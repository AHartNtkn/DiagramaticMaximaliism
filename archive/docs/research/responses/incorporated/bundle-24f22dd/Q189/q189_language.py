#!/usr/bin/env python3
"""Q189: complete finite configuration-language reference implementation.

Python 3.10+, standard library only.

  python3 q189_language.py selftest
  python3 q189_language.py demo --out-dir demo
  python3 q189_language.py build brief.json --out-dir built

A native brief has {"events": [...], "states": [[...], ...]}.
An authored drawing has {"events": [...], "edges": [[before, after], ...]}.
Either may declare "boundary": [...]. An export with both states and edges is
accepted only when they agree. Names identify events, not glyph copies.
Self-tests are finite checks; the report supplies the unbounded proofs.
"""

from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass, field
from html import escape
from itertools import combinations, permutations, product
import json
import math
from pathlib import Path
from typing import Iterable, Mapping, Sequence
import xml.etree.ElementTree as ET


Edge = tuple[str, str]
State = frozenset[str]
Family = frozenset[State]


class InvalidBrief(ValueError):
    """The supplied finite specification violates a stated native condition."""


class CycleError(ValueError):
    def __init__(self, cycle: Sequence[str]):
        self.cycle = tuple(cycle)
        super().__init__("Identified events would cease to be separable: "
                         + " -> ".join(self.cycle))


def names(values: Iterable[str]) -> tuple[str, ...]:
    result = tuple(values)
    if any(not isinstance(value, str) or not value for value in result):
        raise ValueError("Every event ID must be a nonempty string")
    if len(set(result)) != len(result):
        raise ValueError("Event IDs must be distinct")
    return tuple(sorted(result))


def powerset(events: Sequence[str]) -> tuple[State, ...]:
    return tuple(frozenset(events[i] for i in range(len(events)) if mask >> i & 1)
                 for mask in range(1 << len(events)))


def adjacency(events: Sequence[str], edges: Iterable[Edge]) -> dict[str, set[str]]:
    result = {event: set() for event in events}
    for before, after in edges:
        result[before].add(after)
    return result


def path_in(edges: Iterable[Edge], events: Sequence[str], start: str,
            finish: str) -> tuple[str, ...] | None:
    successors = adjacency(events, edges)
    queue = deque([start])
    previous: dict[str, str | None] = {start: None}
    while queue:
        node = queue.popleft()
        if node == finish:
            path: list[str] = []
            cursor: str | None = finish
            while cursor is not None:
                path.append(cursor)
                cursor = previous[cursor]
            return tuple(reversed(path))
        for successor in sorted(successors[node]):
            if successor not in previous:
                previous[successor] = node
                queue.append(successor)
    return None


def find_cycle(events: Sequence[str], edges: Iterable[Edge]) -> tuple[str, ...] | None:
    """Iterative DFS, so large valid inputs do not hit Python's recursion limit."""
    successors = {event: sorted(targets)
                  for event, targets in adjacency(events, edges).items()}
    colour = {event: 0 for event in events}
    for root in events:
        if colour[root]:
            continue
        stack = [(root, iter(successors[root]))]
        active = [root]
        position = {root: 0}
        colour[root] = 1
        while stack:
            node, iterator = stack[-1]
            successor = next(iterator, None)
            if successor is None:
                colour[node] = 2
                stack.pop()
                active.pop()
                del position[node]
                continue
            if colour[successor] == 1:
                return tuple(active[position[successor]:] + [successor])
            if colour[successor] == 0:
                colour[successor] = 1
                position[successor] = len(active)
                active.append(successor)
                stack.append((successor, iter(successors[successor])))
    return None


def strict_closure(events: Sequence[str], edges: Iterable[Edge]) -> frozenset[Edge]:
    reachable = adjacency(events, edges)
    for middle in events:
        for source in events:
            if middle in reachable[source]:
                reachable[source].update(reachable[middle])
    return frozenset((source, target) for source in events
                     for target in reachable[source])


@dataclass(frozen=True)
class Drawing:
    events: tuple[str, ...]
    edges: frozenset[Edge]
    order: frozenset[Edge] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        event_ids = names(self.events)
        edges = frozenset(tuple(edge) for edge in self.edges)
        if any(len(edge) != 2 for edge in edges):
            raise ValueError("Every edge has exactly two event IDs")
        if any(a not in event_ids or b not in event_ids for a, b in edges):
            raise ValueError("Every endpoint must name a declared event")
        cycle = find_cycle(event_ids, edges)
        if cycle is not None:
            raise CycleError(cycle)
        object.__setattr__(self, "events", event_ids)
        object.__setattr__(self, "edges", edges)
        object.__setattr__(self, "order", strict_closure(event_ids, edges))

    @classmethod
    def _known_valid(cls, events: tuple[str, ...], edges: frozenset[Edge],
                     order: frozenset[Edge]) -> Drawing:
        value = object.__new__(cls)
        object.__setattr__(value, "events", events)
        object.__setattr__(value, "edges", edges)
        object.__setattr__(value, "order", order)
        return value

    def add_edge(self, before: str, after: str) -> Drawing:
        """Incrementally update transitive closure; return an explicit cycle on refusal."""
        if before not in self.events or after not in self.events:
            raise ValueError("The new edge must use declared event IDs")
        reverse_path = path_in(self.edges, self.events, after, before)
        if reverse_path is not None:
            raise CycleError((before,) + reverse_path)
        predecessors = {before} | {a for a, b in self.order if b == before}
        successors = {after} | {b for a, b in self.order if a == after}
        new_order = self.order | frozenset(product(predecessors, successors))
        return Drawing._known_valid(self.events, self.edges | {(before, after)},
                                    new_order)

    def covers(self) -> frozenset[Edge]:
        return frozenset((a, b) for a, b in self.order
                         if not any((a, middle) in self.order
                                    and (middle, b) in self.order
                                    for middle in self.events))

    def normal_form(self) -> Drawing:
        return Drawing._known_valid(self.events, self.covers(), self.order)

    def same_native_family(self, other: Drawing) -> bool:
        return self.events == other.events and self.order == other.order

    def ideals(self) -> Family:
        return frozenset(state for state in powerset(self.events)
                         if all(after not in state or before in state
                                for before, after in self.order))

    def trace(self, boundary: Iterable[str]) -> Drawing:
        boundary_ids = names(boundary)
        if not set(boundary_ids) <= set(self.events):
            raise ValueError("Boundary IDs must be declared event IDs")
        order = frozenset((a, b) for a, b in self.order
                          if a in boundary_ids and b in boundary_ids)
        return Drawing._known_valid(boundary_ids, order, order).normal_form()

    def rename(self, mapping: Mapping[str, str]) -> Drawing:
        if set(mapping) != set(self.events):
            raise ValueError("Renaming must specify every event exactly once")
        event_ids = names(mapping[event] for event in self.events)
        edges = frozenset((mapping[a], mapping[b]) for a, b in self.edges)
        order = frozenset((mapping[a], mapping[b]) for a, b in self.order)
        return Drawing._known_valid(event_ids, edges, order)


def glue(left: Drawing, right: Drawing, common: Iterable[str]) -> Drawing:
    """Identify exactly the explicitly supplied common IDs; reject other collisions."""
    common_ids = set(names(common))
    intersection = set(left.events) & set(right.events)
    if intersection != common_ids:
        extra = sorted(intersection - common_ids)
        missing = sorted(common_ids - intersection)
        raise ValueError(f"Undeclared identity collisions {extra}; absent common IDs {missing}")
    return Drawing(tuple(sorted(set(left.events) | set(right.events))),
                   left.edges | right.edges)


def interface_glue_check(left_boundary: Drawing, right_boundary: Drawing) -> Drawing:
    """Decide lawful joining from previously derived boundary summaries alone.

    Both arguments name exactly the events that the join identifies. Their
    orders must have been derived by trace() from valid complete fragments.
    This routine neither receives nor traverses private fragment events.
    A cycle here lists boundary implications; expand those implications using
    the original fragments when an author requests a detailed refusal witness.
    """
    if left_boundary.events != right_boundary.events:
        raise ValueError("Join signatures must name exactly the same exposed events")
    return Drawing(left_boundary.events, left_boundary.edges | right_boundary.edges).normal_form()


def native_family_ok(events: Sequence[str], states: Family) -> bool:
    universe = frozenset(events)
    if frozenset() not in states or universe not in states:
        return False
    if any(not state <= universe for state in states):
        return False
    if any(a | b not in states or a & b not in states for a in states for b in states):
        return False
    return all(any((a in state) != (b in state) for state in states)
               for a, b in combinations(events, 2))


def compile_family(events: Iterable[str], states: Iterable[Iterable[str]]) -> Drawing:
    """Derive the order from a native union/intersection-closed separating family."""
    event_ids = names(events)
    family = frozenset(frozenset(state) for state in states)
    universe = frozenset(event_ids)
    if any(not state <= universe for state in family):
        raise InvalidBrief("A feasible state names an undeclared event")
    if frozenset() not in family or universe not in family:
        raise InvalidBrief("Both the empty state and the full state must be feasible")
    for left in family:
        for right in family:
            if left | right not in family:
                raise InvalidBrief(f"Feasible states lack union {sorted(left | right)}")
            if left & right not in family:
                raise InvalidBrief(f"Feasible states lack intersection {sorted(left & right)}")
    for a, b in combinations(event_ids, 2):
        if all((a in state) == (b in state) for state in family):
            raise InvalidBrief(f"The two named events {a!r} and {b!r} are not separable")
    order = frozenset((a, b) for a in event_ids for b in event_ids if a != b
                      and all(b not in state or a in state for state in family))
    return Drawing(event_ids, order).normal_form()


def compile_lattice(elements: Iterable[str], join: Mapping[Edge, str],
                    meet: Mapping[Edge, str], bottom: str, top: str
                    ) -> tuple[Drawing, dict[str, State]]:
    """Validate complete finite bounded distributive-lattice tables and derive J(L)."""
    values = names(elements)
    pairs = set(product(values, repeat=2))
    if bottom not in values or top not in values:
        raise InvalidBrief("The declared bounds must be lattice elements")
    if set(join) != pairs or set(meet) != pairs:
        raise InvalidBrief("Join and meet must be complete tables on the declared elements")
    if any(value not in values for value in list(join.values()) + list(meet.values())):
        raise InvalidBrief("A table entry is not a declared lattice element")
    for a in values:
        if join[a, a] != a or meet[a, a] != a:
            raise InvalidBrief("Lattice idempotence fails")
        if join[a, bottom] != a or meet[a, top] != a:
            raise InvalidBrief("A declared bound fails its identity law")
        for b in values:
            if join[a, b] != join[b, a] or meet[a, b] != meet[b, a]:
                raise InvalidBrief("Lattice commutativity fails")
            if join[a, meet[a, b]] != a or meet[a, join[a, b]] != a:
                raise InvalidBrief("Lattice absorption fails")
            for c in values:
                if join[join[a, b], c] != join[a, join[b, c]]:
                    raise InvalidBrief("Join associativity fails")
                if meet[meet[a, b], c] != meet[a, meet[b, c]]:
                    raise InvalidBrief("Meet associativity fails")
                if meet[a, join[b, c]] != join[meet[a, b], meet[a, c]]:
                    raise InvalidBrief("Meet distributivity fails")
                if join[a, meet[b, c]] != meet[join[a, b], join[a, c]]:
                    raise InvalidBrief("Join distributivity fails")
    irreducibles = tuple(a for a in values if a != bottom
                        and all(join[b, c] != a or b == a or c == a
                                for b in values for c in values))
    order = frozenset((a, b) for a in irreducibles for b in irreducibles
                      if a != b and join[a, b] == b)
    drawing = Drawing(irreducibles, order).normal_form()
    readback = {a: frozenset(j for j in irreducibles if join[j, a] == a)
                for a in values}
    if len(set(readback.values())) != len(values) or set(readback.values()) != drawing.ideals():
        raise AssertionError("Finite lattice theorem failed for validated tables")
    return drawing, readback


def loop_count(first: Sequence[tuple[int, int]],
               second: Sequence[tuple[int, int]]) -> int:
    """Components of the degree-two multigraph obtained by joining two matchings."""
    ends = {value for pair in first for value in pair}
    if ends != {value for pair in second for value in pair}:
        raise ValueError("Matchings must expose the same named ends")
    for matching in (first, second):
        flat = [value for pair in matching for value in pair]
        if len(flat) != len(set(flat)) or any(a == b for a, b in matching):
            raise ValueError("Each fragment must pair every end exactly once")
    parent = {value: value for value in ends}
    def root(value: int) -> int:
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value
    for a, b in tuple(first) + tuple(second):
        parent[root(a)] = root(b)
    return len({root(value) for value in ends})


def semantic_json(drawing: Drawing, boundary: Iterable[str]) -> dict:
    boundary_ids = names(boundary)
    summary = drawing.trace(boundary_ids)
    states = sorted((sorted(state) for state in drawing.ideals()), key=lambda x: (len(x), x))
    return {
        "mode": "distinct_named_tests",
        "events": list(drawing.events),
        "edges": [list(edge) for edge in sorted(drawing.edges)],
        "cover_edges": [list(edge) for edge in sorted(drawing.covers())],
        "strict_order": [list(edge) for edge in sorted(drawing.order)],
        "states": states,
        "boundary": list(boundary_ids),
        "boundary_strict_order": [list(edge) for edge in sorted(summary.order)],
        "boundary_states": sorted((sorted(state) for state in summary.ideals()),
                                  key=lambda x: (len(x), x)),
        "semantics": "a -> b means every feasible state with b also has a",
        "boundary_observations": "feasible subsets after projecting away private event IDs",
        "not_preserved_by_boundary_equality": ["private event identities", "number of full states"],
    }


def render_svg(drawing: Drawing, boundary: Iterable[str], title: str) -> str:
    boundary_ids = set(names(boundary))
    if not boundary_ids <= set(drawing.events):
        raise ValueError("Boundary IDs must be declared event IDs")
    predecessors = {event: {a for a, b in drawing.edges if b == event}
                    for event in drawing.events}
    remaining = set(drawing.events)
    levels: dict[str, int] = {}
    while remaining:
        available = sorted(event for event in remaining if predecessors[event] <= levels.keys())
        if not available:
            raise AssertionError("A validated DAG lost its topological order")
        for event in available:
            levels[event] = max((levels[p] + 1 for p in predecessors[event]), default=0)
        remaining.difference_update(available)
    layer_count = max(levels.values(), default=0) + 1
    layers = {rank: sorted(event for event in drawing.events if levels[event] == rank)
              for rank in range(layer_count)}
    radii = {event: max(30, 8.5 * len(event) + 14) for event in drawing.events}
    spacing = max(185, 2 * max(radii.values(), default=50) + 70)
    width = max(660, spacing * max((len(layer) for layer in layers.values()), default=1) + 100)
    height = max(330, layer_count * 140 + 160)
    positions: dict[str, tuple[float, float]] = {}
    for rank, layer in layers.items():
        for index, event in enumerate(layer):
            x = width * (index + 1) / (len(layer) + 1)
            y = height - 115 - rank * 140
            positions[event] = (x, y)

    def segment_distance(point: tuple[float, float], start: tuple[float, float],
                         finish: tuple[float, float]) -> float:
        dx, dy = finish[0] - start[0], finish[1] - start[1]
        scale = max(0.0, min(1.0, ((point[0] - start[0]) * dx
                                 + (point[1] - start[1]) * dy) / (dx * dx + dy * dy)))
        return math.hypot(point[0] - start[0] - scale * dx,
                          point[1] - start[1] - scale * dy)

    covers = drawing.covers()
    # Incidental intersections between strokes are harmless; a stroke must never
    # pass through an unrelated labelled event. If the compact layered placement
    # fails that condition, a scaled strictly convex placement guarantees it.
    unsafe = any(segment_distance(positions[event], positions[a], positions[b])
                 <= radii[event] + 10
                 for a, b in covers for event in drawing.events if event not in (a, b))
    if unsafe:
        ordered = sorted(drawing.events, key=lambda event: (levels[event], event))
        count = len(ordered)
        raw = {event: (float(index * index), float(count - 1 - index))
               for index, event in enumerate(ordered)}
        clearance = min(segment_distance(raw[event], raw[a], raw[b])
                        for a, b in covers for event in ordered if event not in (a, b))
        if clearance <= 0:
            raise AssertionError("Strictly convex placement produced a collinearity")
        factor = max(140.0, (max(radii.values()) + 14) / clearance)
        margin = max(radii.values()) + 40
        width = math.ceil(max(660, (count - 1) ** 2 * factor + 2 * margin))
        height = math.ceil(max(330, (count - 1) * factor + 210))
        positions = {event: (margin + x * factor, 95 + y * factor)
                     for event, (x, y) in raw.items()}
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<defs><marker id="arrow" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 Z" fill="#334155"/></marker></defs>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#172033}.title{font-size:22px;font-weight:600}.label{font-size:16px}.legend{font-size:14px}</style>',
        f'<text x="24" y="34" class="title">{escape(title)}</text>',
        '<text x="24" y="60" class="legend">Arrows rise from prerequisite to dependent. Crossings do not identify events.</text>',
    ]
    for a, b in sorted(covers):
        x1, y1 = positions[a]
        x2, y2 = positions[b]
        dx, dy = x2 - x1, y2 - y1
        start_ratio = 1 / math.sqrt((dx / (radii[a] + 5)) ** 2 + (dy / 25) ** 2)
        end_ratio = 1 / math.sqrt((dx / (radii[b] + 5)) ** 2 + (dy / 25) ** 2)
        lines.append(f'<line data-before="{escape(a)}" data-after="{escape(b)}" x1="{x1 + dx * start_ratio:.2f}" y1="{y1 + dy * start_ratio:.2f}" x2="{x2 - dx * end_ratio:.2f}" y2="{y2 - dy * end_ratio:.2f}" stroke="#334155" stroke-width="2" marker-end="url(#arrow)"/>')
    for event in drawing.events:
        x, y = positions[event]
        colour = "#dbeafe" if event in boundary_ids else "#e2e8f0"
        lines.append(f'<ellipse data-event="{escape(event)}" cx="{x:.2f}" cy="{y:.2f}" rx="{radii[event]:.2f}" ry="20" fill="{colour}" stroke="#1e293b" stroke-width="2"/>')
        if event in boundary_ids:
            lines.append(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{radii[event] + 4:.2f}" ry="24" fill="none" stroke="#2563eb" stroke-width="2"/>')
        lines.append(f'<text x="{x:.2f}" y="{y + 5:.2f}" class="label" text-anchor="middle">{escape(event)}</text>')
    if not drawing.events:
        lines.append('<text x="24" y="140" class="label">No events; the only feasible state is the empty set.</text>')
    lines.append(f'<text x="24" y="{height - 42}" class="legend">Double ring = exposed event. Distances and horizontal order have no native meaning.</text>')
    lines.append(f'<text x="24" y="{height - 20}" class="legend">Read a feasible state by selecting events closed under all incoming prerequisite paths.</text>')
    lines.append('</svg>')
    return "\n".join(lines) + "\n"


def all_presentations(size: int) -> Iterable[tuple[tuple[str, ...], frozenset[Edge]]]:
    events = tuple(chr(ord("a") + index) for index in range(size))
    possible = tuple((a, b) for a in events for b in events if a != b)
    for mask in range(1 << len(possible)):
        yield events, frozenset(possible[index] for index in range(len(possible)) if mask >> index & 1)


def brute_acyclic(events: tuple[str, ...], edges: frozenset[Edge]) -> bool:
    for ordering in permutations(events):
        rank = {event: index for index, event in enumerate(ordering)}
        if all(rank[a] < rank[b] for a, b in edges):
            return True
    return False


def try_drawing(events: tuple[str, ...], edges: frozenset[Edge]) -> Drawing | None:
    try:
        return Drawing(events, edges)
    except CycleError:
        return None


def try_glue(left: Drawing, right: Drawing, common: Iterable[str]) -> Drawing | None:
    try:
        return glue(left, right, common)
    except CycleError:
        return None


def selftest() -> dict:
    counts = {
        "directed_presentations_examined": 0,
        "acyclic_presentations": 0,
        "family_roundtrips": 0,
        "boundary_projection_checks": 0,
        "incremental_edge_checks": 0,
        "native_families_examined": 0,
        "native_families_accepted": 0,
        "module_pairs_examined": 0,
        "lawful_module_pairs": 0,
        "contextual_separators": 0,
        "loop_pairs_examined": 0,
        "lattice_table_roundtrips": 0,
        "renderer_obstacle_checks": 0,
    }
    orders_by_size: dict[int, dict[frozenset[Edge], Drawing]] = {}
    accepted_by_size: dict[int, int] = {}
    for size in range(5):
        orders_by_size[size] = {}
        accepted_by_size[size] = 0
        for events, edges in all_presentations(size):
            counts["directed_presentations_examined"] += 1
            drawing = try_drawing(events, edges)
            assert (drawing is not None) == brute_acyclic(events, edges)
            if drawing is None:
                continue
            counts["acyclic_presentations"] += 1
            accepted_by_size[size] += 1
            orders_by_size[size][drawing.order] = drawing
            family = drawing.ideals()
            derived = compile_family(events, family)
            assert derived.same_native_family(drawing)
            assert drawing.normal_form().same_native_family(drawing)
            counts["family_roundtrips"] += 1
            for boundary in powerset(events):
                projected = frozenset(state & boundary for state in family)
                assert drawing.trace(boundary).ideals() == projected
                counts["boundary_projection_checks"] += 1
            for a in events:
                for b in events:
                    direct = try_drawing(events, edges | {(a, b)})
                    try:
                        incremental = drawing.add_edge(a, b)
                    except CycleError as error:
                        assert direct is None
                        assert error.cycle[0] == error.cycle[-1]
                        assert all((x, y) in edges | {(a, b)}
                                   for x, y in zip(error.cycle, error.cycle[1:]))
                    else:
                        assert direct is not None
                        assert incremental.same_native_family(direct)
                    counts["incremental_edge_checks"] += 1

    for size in range(4):
        events = tuple(chr(ord("a") + index) for index in range(size))
        possible_states = powerset(events)
        for mask in range(1 << len(possible_states)):
            family = frozenset(possible_states[index] for index in range(len(possible_states))
                               if mask >> index & 1)
            counts["native_families_examined"] += 1
            expected = native_family_ok(events, family)
            try:
                derived = compile_family(events, family)
            except InvalidBrief:
                assert not expected
            else:
                assert expected and derived.ideals() == family
                counts["native_families_accepted"] += 1

    small_orders = list(orders_by_size[3].values())
    boundary = ("a", "b")
    for raw_left in small_orders:
        left = raw_left.rename({"a": "a", "b": "b", "c": "p"})
        for raw_right in small_orders:
            right = raw_right.rename({"a": "a", "b": "b", "c": "q"})
            counts["module_pairs_examined"] += 1
            joined = try_glue(left, right, boundary)
            try:
                summary_join = interface_glue_check(left.trace(boundary), right.trace(boundary))
            except CycleError:
                summary_join = None
            assert (joined is None) == (summary_join is None)
            universe = tuple(sorted(set(left.events) | set(right.events)))
            native_join = frozenset(state for state in powerset(universe)
                                    if state & set(left.events) in left.ideals()
                                    and state & set(right.events) in right.ideals())
            assert native_family_ok(universe, native_join) == (joined is not None)
            reduced_join = try_glue(left.trace(boundary), right, boundary)
            assert (joined is None) == (reduced_join is None)
            if joined is not None:
                counts["lawful_module_pairs"] += 1
                assert joined.ideals() == native_join
                assert reduced_join is not None
                assert joined.trace(right.events).same_native_family(reduced_join)

    for size in range(4):
        for left, right in combinations(orders_by_size[size].values(), 2):
            differing = left.order ^ right.order
            a, b = sorted(differing)[0]
            context = Drawing(left.events, frozenset({(b, a)}))
            left_result = try_glue(left, context, left.events)
            right_result = try_glue(right, context, right.events)
            assert (left_result is None) != (right_result is None)
            counts["contextual_separators"] += 1

    matchings = (((1, 2), (3, 4)), ((1, 3), (2, 4)), ((1, 4), (2, 3)))
    for first in matchings:
        for second in matchings:
            assert loop_count(first, second) == (2 if first == second else 1)
            counts["loop_pairs_examined"] += 1

    # An interface trace is deliberately not asserted to preserve private-state counts.
    exposed_only = Drawing(("a",), frozenset())
    private_prerequisite = Drawing(("a", "p"), frozenset({("p", "a")}))
    assert exposed_only.trace(("a",)).same_native_family(private_prerequisite.trace(("a",)))
    assert len(exposed_only.ideals()) == 2 and len(private_prerequisite.ideals()) == 3
    try:
        glue(private_prerequisite, private_prerequisite, ("a",))
    except ValueError:
        pass
    else:
        raise AssertionError("Undeclared private identity collision was accepted")

    for drawing in orders_by_size[3].values():
        states = sorted(drawing.ideals(), key=lambda state: (len(state), sorted(state)))
        ids = {state: f"s{index}" for index, state in enumerate(states)}
        join = {(ids[a], ids[b]): ids[a | b] for a in states for b in states}
        meet = {(ids[a], ids[b]): ids[a & b] for a in states for b in states}
        derived, readback = compile_lattice(ids.values(), join, meet,
                                            ids[frozenset()], ids[frozenset(drawing.events)])
        assert len(derived.events) == len(drawing.events)
        for a in states:
            for b in states:
                assert readback[ids[a | b]] == readback[ids[a]] | readback[ids[b]]
                assert readback[ids[a & b]] == readback[ids[a]] & readback[ids[b]]
        counts["lattice_table_roundtrips"] += 1

    assert accepted_by_size == {0: 1, 1: 1, 2: 3, 3: 25, 4: 543}
    unique_orders = {size: len(orders) for size, orders in orders_by_size.items()}
    assert unique_orders == {0: 1, 1: 1, 2: 3, 3: 19, 4: 219}

    # In the initial compact placement, m1 -> e0 passes through the unrelated
    # event d0. This example specifically exercises the convex fallback.
    obstacle_case = Drawing(("m0", "m1", "m2", "d0", "e0"),
                            frozenset({("m0", "d0"), ("d0", "e0"), ("m1", "e0")}))
    picture = ET.fromstring(render_svg(obstacle_case, ("m1", "e0"), "Renderer obstacle check"))
    ns = {"s": "http://www.w3.org/2000/svg"}
    event_marks = {node.attrib["data-event"]: node.attrib
                   for node in picture.findall("s:ellipse", ns) if "data-event" in node.attrib}
    drawn_edges = set()
    for stroke in picture.findall("s:line", ns):
        attrs = stroke.attrib
        before, after = attrs["data-before"], attrs["data-after"]
        drawn_edges.add((before, after))
        x1, y1, x2, y2 = (float(attrs[key]) for key in ("x1", "y1", "x2", "y2"))
        assert y2 < y1
        dx, dy = x2 - x1, y2 - y1
        for event, mark in event_marks.items():
            if event in (before, after):
                continue
            px, py = float(mark["cx"]), float(mark["cy"])
            fraction = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
            distance = math.hypot(px - x1 - fraction * dx, py - y1 - fraction * dy)
            assert distance > float(mark["rx"]) + 4
    assert drawn_edges == obstacle_case.covers()
    counts["renderer_obstacle_checks"] += 1
    return {"status": "passed", "counts": counts,
            "acyclic_presentations_by_event_count": accepted_by_size,
            "distinct_orders_by_event_count": unique_orders,
            "scope": "Exhaustive finite implementation checks, not a proof for unbounded inputs"}


def write_outputs(drawing: Drawing, boundary: Iterable[str], out_dir: Path,
                  stem: str, title: str) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{stem}.json"
    svg_path = out_dir / f"{stem}.svg"
    json_path.write_text(json.dumps(semantic_json(drawing, boundary), indent=2) + "\n", encoding="utf-8")
    svg_path.write_text(render_svg(drawing, boundary, title), encoding="utf-8")
    return {"json": str(json_path.resolve()), "svg": str(svg_path.resolve())}


def demo(out_dir: Path) -> dict:
    # The independent native input is a family of feasible states, not an arrow list.
    events = ("draft", "check", "build", "release")
    family = (
        (), ("draft",), ("draft", "check"), ("draft", "build"),
        ("draft", "check", "build"), ("draft", "check", "build", "release"),
    )
    derived = compile_family(events, family)
    boundary = ("draft", "release")
    outputs = write_outputs(derived, boundary, out_dir, "native-brief", "Derived from feasible states")
    brief_path = out_dir / "brief.json"
    brief_path.write_text(json.dumps({"events": events, "states": family,
                                     "boundary": boundary}, indent=2) + "\n", encoding="utf-8")
    author_a = Drawing(("draft", "check", "release"),
                       frozenset({("draft", "check"), ("check", "release")}))
    author_b = Drawing(("draft", "build", "release"),
                       frozenset({("draft", "build"), ("build", "release")}))
    public_join = interface_glue_check(author_a.trace(boundary), author_b.trace(boundary))
    authored_join = glue(author_a, author_b, boundary)
    assert authored_join.same_native_family(derived)
    assert public_join.same_native_family(derived.trace(boundary))
    write_outputs(author_a, boundary, out_dir, "author-a", "Author A: draft, check, release")
    write_outputs(author_b, boundary, out_dir, "author-b", "Author B: draft, build, release")
    write_outputs(authored_join, boundary, out_dir, "authors-joined", "New construction from two authors")
    left = Drawing(("a", "p", "b"), frozenset({("a", "p"), ("p", "b")}))
    independent = Drawing(("a", "p", "b"), frozenset({("a", "p")}))
    context = Drawing(("a", "b", "q"), frozenset({("b", "q"), ("q", "a")}))
    write_outputs(left, ("a", "b"), out_dir, "fragment-linked", "Exposes the derived constraint a before b")
    write_outputs(independent, ("a", "b"), out_dir, "fragment-independent", "Exposes no order between a and b")
    write_outputs(context, ("a", "b"), out_dir, "separating-context", "Context requires b before a")
    try:
        glue(left, context, ("a", "b"))
    except CycleError as error:
        rejected_cycle = list(error.cycle)
    else:
        raise AssertionError("The separating example must be rejected")
    accepted = glue(independent, context, ("a", "b"))
    write_outputs(accepted, ("a", "b"), out_dir, "accepted-join", "The same exposed names admit this lawful join")
    result = {
        "native_brief": str(brief_path.resolve()),
        "derived_drawing": outputs,
        "native_state_count": len(derived.ideals()),
        "derived_cover_edges": [list(edge) for edge in sorted(derived.covers())],
        "boundary_order": [list(edge) for edge in sorted(derived.trace(boundary).order)],
        "independent_authors": {
            "first_state_count": len(author_a.ideals()),
            "second_state_count": len(author_b.ideals()),
            "joined_state_count": len(authored_join.ideals()),
            "agrees_with_independent_native_brief": True,
        },
        "separating_context": {"rejected_cycle": rejected_cycle,
                               "alternative_join_is_lawful": True},
        "loop_control": {"same_matching_loops": loop_count(((1, 2), (3, 4)), ((1, 2), (3, 4))),
                         "cross_matching_loops": loop_count(((1, 2), (3, 4)), ((1, 3), (2, 4)))},
    }
    (out_dir / "demo-results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("selftest", help="Run exhaustive finite checks")
    demo_parser = subparsers.add_parser("demo", help="Compile an independent native brief and draw examples")
    demo_parser.add_argument("--out-dir", type=Path, default=Path("q189-demo"))
    build_parser = subparsers.add_parser("build", help="Compile a native family or an authored arrow drawing")
    build_parser.add_argument("input", type=Path)
    build_parser.add_argument("--out-dir", type=Path, default=Path("q189-built"))
    args = parser.parse_args()
    try:
        if args.command == "selftest":
            result = selftest()
        elif args.command == "demo":
            result = demo(args.out_dir)
        else:
            source = json.loads(args.input.read_text(encoding="utf-8"))
            if "states" not in source and "edges" not in source:
                raise InvalidBrief("Input must supply states or edges")
            if "states" in source:
                drawing = compile_family(source["events"], source["states"])
            if "edges" in source:
                authored = Drawing(tuple(source["events"]), frozenset(tuple(edge) for edge in source["edges"]))
                if "states" in source and not authored.same_native_family(drawing):
                    raise InvalidBrief("Supplied states and edges denote different native families")
                drawing = authored
            boundary = source.get("boundary", source["events"])
            result = write_outputs(drawing, boundary, args.out_dir, "construction", "Q189 authored construction")
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(2, f"error: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
